"""Explicit normal-device operations for the reference Qt interface.

Opening this dialog performs no device I/O. Each requested discovery/operation
uses the existing CLI parser and dispatcher on one worker thread. The dispatcher
owns and closes each operation's connection; this dialog never invokes a shell.
"""
from __future__ import annotations

import argparse
import json
import math
from pathlib import Path

from PySide6.QtCore import QObject, QThread, Qt, Signal, Slot
from PySide6.QtWidgets import (
    QCheckBox, QComboBox, QDialog, QDoubleSpinBox, QFileDialog, QFormLayout,
    QHBoxLayout, QLabel, QLineEdit, QPlainTextEdit, QPushButton, QSpinBox,
    QVBoxLayout, QWidget, QTreeWidget, QTreeWidgetItem,
)

from drone_service.ui_progress import OperationProgress, style_operation_dialog
from drone_service.gimbal_orientation import OrientationGuide
from drone_service.profiles import load_profile
from drone_service.parameter_service import is_operator_setting
from drone_service.service_cli import add_parser, dispatch, json_value

DEFAULT_WORDS = {
    "service_title": "Device service",
    "service_notice": "Real device operations. Model and firmware compatibility remains experimental.",
    "service_kind": "Connection",
    "service_discover": "Discover",
    "service_endpoint": "Device endpoint",
    "service_select_endpoint": "Select an endpoint",
    "service_timeout": "Request timeout (seconds)",
    "service_baudrate": "Serial baud rate",
    "service_action": "Operation",
    "service_index": "Parameter index",
    "service_limit": "Maximum records",
    "service_value": "New numeric value",
    "service_expected": "Current numeric value (read first)",
    "service_confirm_write": "I confirm writing this parameter",
    "service_live_phase": "{phase} \u00b7 {seconds} s \u00b7 {reports} replies",
    "service_no_gimbal": "The gimbal did not reply to the connection check.",
    "service_no_confirmation": "The gimbal did not confirm completion.",
    "service_start_calibration": "Start calibration",
    "service_advanced_gimbal": "Advanced gimbal calibration",
    "advanced_vertical_required": "Stand the aircraft upright and hold it still.",
    "advanced_setup": "Start the local controller relay (127.0.0.1:40007), close DJI Fly and stop the motors. Keep the aircraft level and the gimbal free.",
    "service_output": "Backup JSON file",
    "service_browse": "Choose file",
    "service_run": "Run operation",
    "service_close": "Close",
    "service_done": "Done",
    "service_idle": "Select a connection and discover endpoints.",
    "service_busy": "Operation in progress; wait before closing.",
    "service_success": "Completed",
    "service_failure": "Operation failed",
    "service_discovered": "Discovery completed. Select the exact endpoint.",
    "service_required": "Select an endpoint and complete required inputs.",
    "service_backup_exists": "Backup file already exists; choose another path.",
    "service_no_endpoints": "No endpoints found.",
    "service_info": "Read aircraft model",
    "service_camera_serial": "Read camera serial",
    "service_parameters_count": "Read parameter count",
    "service_parameters_read": "Read parameter",
    "service_parameters_list": "List parameters",
    "service_parameters_backup": "Save parameter backup",
    "service_parameters_write": "Write parameter",
    "service_gimbal_classic": "Classic gimbal calibration",
    "service_calibration_selection": "Calibration steps",
    "service_joint": "Joint",
    "service_linear": "Linear",
    "service_both": "Joint + Linear",
    "service_unverified": "Observation completed; calibration is not verified",
}


def available_actions(profile_id: str) -> tuple[str, ...]:
    """Existing normal implementations only; this is not hardware verification."""
    profile = load_profile(profile_id)
    actions = ["info"]
    enabled = {"experimental", "verified"}
    if profile.model_code in {"WM231", "WM232"}:
        actions.append("camera-serial")
    if profile.device_kind == "aircraft":
        actions.extend(("parameters-count", "parameters-read", "parameters-list", "parameters-backup", "parameters-write"))
    if (profile.capability("gimbal_calibration", "calibrate").status in enabled
            and profile.capability("advanced_gimbal_calibration", "calibrate").status not in enabled):
        actions.append("gimbal-classic")
    return tuple(actions)


class _ArgumentParser(argparse.ArgumentParser):
    def error(self, message):
        raise ValueError(message)


def _parse(arguments):
    parser = _ArgumentParser(prog="OSDSS")
    add_parser(parser.add_subparsers(dest="command", required=True))
    return parser.parse_args(arguments)


def _numeric(text):
    try:
        value = json.loads(text)
    except (TypeError, json.JSONDecodeError) as error:
        raise ValueError("Enter a finite JSON number.") from error
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError("Enter a finite JSON number.")
    if isinstance(value, float) and not math.isfinite(value):
        raise ValueError("Enter a finite JSON number.")
    return value


class _Worker(QObject):
    progress = Signal(object)
    completed = Signal(object, int)
    failed = Signal(str)
    finished = Signal()

    def __init__(self, dispatcher, arguments, journal=None, preflight=None):
        super().__init__()
        self.dispatcher = dispatcher
        self.arguments = arguments
        self.journal = journal
        self.preflight = preflight

    @Slot()
    def run(self):
        operation = None
        try:
            if (self.arguments.service_action in {"advanced-gimbal", "gimbal-classic"}
                    or self.arguments.service_action.startswith("parameters-")):
                self.arguments.progress_listener = self.progress.emit
            if self.journal is not None:
                # A manually selected endpoint may differ from auto-detection.
                # Until this operation reads identity, its installed firmware is unknown.
                operation = self.journal.begin(self.arguments.service_action,
                                               context={"profile_id": getattr(self.arguments, "profile", None)})
            if self.preflight is not None:
                self.preflight()
            if self.dispatcher is dispatch and operation is not None:
                result, exit_code = self.dispatcher(self.arguments, context_callback=operation.set_context)
            else:
                result, exit_code = self.dispatcher(self.arguments)
            if type(exit_code) is not int:
                raise TypeError("Service dispatcher returned an invalid exit status")
            if operation is not None:
                operation.finish(result, exit_code)
            self.completed.emit(result, exit_code)
        except Exception as error:
            if operation is not None:
                operation.finish(error=error)
            self.failed.emit(f"{type(error).__name__}: {error}")
        finally:
            self.finished.emit()


class ServiceDialog(QDialog):
    """One selected profile, explicit endpoint and one operation at a time.

    ``dispatcher`` is an optional test/application injection. Production uses
    service_cli.dispatch. Closing while work is active is deliberately blocked:
    terminating a thread could skip the service's connection/Stop cleanup.
    """

    def __init__(self, profile_id, action, words, parent=None, *, dispatcher=None):
        super().__init__(parent)
        actions = available_actions(profile_id)
        if action.startswith("parameters-"):
            actions = tuple(item for item in actions if item.startswith("parameters-"))
        if action == "advanced-gimbal" and not getattr(parent, "_remote_scope", False):
            profile = load_profile(profile_id)
            if profile.capability("advanced_gimbal_calibration", "calibrate").status in {"experimental", "verified"}:
                actions = (action,)
        if action not in actions:
            raise ValueError(f"Normal service action {action!r} is unavailable for {profile_id}")
        self.profile_id = profile_id
        self.words = {**DEFAULT_WORDS, **words}
        self._dispatcher = dispatch if dispatcher is None else dispatcher
        self.journal = getattr(parent, "journal", None)
        self.busy = False
        self.last_result = None
        self.last_exit_code = None
        self.last_error = None
        self._thread = None
        self._worker = None
        self._pending_action = None
        self._remote_context = None
        self.setWindowTitle(self.words["service_title"])
        self.compact = action in {"gimbal-classic", "advanced-gimbal"}
        if not self.compact:
            self.resize(760, 700)
        if parent is not None:
            self.setLayoutDirection(parent.layoutDirection())
            if callable(getattr(parent, "centralWidget", None)) and parent.centralWidget() is not None:
                self.setLayoutDirection(parent.centralWidget().layoutDirection())
        layout = QVBoxLayout(self)
        profile = load_profile(profile_id)
        layout.addWidget(QLabel(f"{profile.name} / {profile.model_code}"))
        self.setup_note = None
        if action == "advanced-gimbal":
            notice = QLabel(self.words["advanced_setup"])
            notice.setWordWrap(True)
            layout.addWidget(notice)
            self.setup_note = notice

        self.inputs = QWidget()
        form = QFormLayout(self.inputs)
        self.action_picker = QComboBox()
        for name in actions:
            self.action_picker.addItem(self.words["service_" + name.replace("-", "_")], name)
        self.action_picker.setCurrentIndex(self.action_picker.findData(action))
        form.addRow(self.words["service_action"], self.action_picker)
        self.kind_picker = QComboBox()
        self.kind_picker.addItem("Serial / COM", "serial")
        self.kind_picker.addItem("LibUSB", "libusb")
        form.addRow(self.words["service_kind"], self.kind_picker)
        self.baudrate = QSpinBox()
        self.baudrate.setRange(1, 4000000)
        self.baudrate.setValue(115200)
        form.addRow(self.words["service_baudrate"], self.baudrate)
        self.timeout = QDoubleSpinBox()
        self.timeout.setRange(0.1, 60.0)
        self.timeout.setDecimals(1)
        self.timeout.setValue(2.0)
        form.addRow(self.words["service_timeout"], self.timeout)
        self.endpoint_picker = QComboBox()
        self.endpoint_picker.setMinimumContentsLength(22)
        self.discover_button = QPushButton(self.words["service_discover"])
        endpoints = QHBoxLayout()
        endpoints.addWidget(self.endpoint_picker, 1)
        endpoints.addWidget(self.discover_button)
        form.addRow(self.words["service_endpoint"], endpoints)
        self._connection_rows = (self.kind_picker, self.baudrate, self.timeout, endpoints)
        if action in ("gimbal-classic", "advanced-gimbal"):
            self.setWindowTitle(self.action_picker.currentText())
            form.setRowVisible(self.action_picker, False)

        self.index = QSpinBox()
        self.index.setRange(0, 65535)
        self.limit = QSpinBox()
        self.limit.setRange(1, 8000)
        self.limit.setValue(self.limit.maximum())
        self.value = QLineEdit()
        self.expected = QLineEdit()
        self.output_path = QLineEdit()
        self.browse_button = QPushButton(self.words["service_browse"])
        output_row = QWidget()
        output_layout = QHBoxLayout(output_row)
        output_layout.setContentsMargins(0, 0, 0, 0)
        output_layout.addWidget(self.output_path, 1)
        output_layout.addWidget(self.browse_button)
        self._rows = {}
        for name, widget in (("index", self.index), ("limit", self.limit), ("value", self.value), ("expected", self.expected), ("output", output_row)):
            caption = QLabel(self.words["service_" + name])
            form.addRow(caption, widget)
            self._rows[name] = (caption, widget)
        self.confirm_write = QCheckBox(self.words["service_confirm_write"])
        form.addRow(self.confirm_write)
        layout.addWidget(self.inputs)
        self.status = QLabel(self.words["service_idle"])
        self.status.setWordWrap(True)
        layout.addWidget(self.status)
        self.progress_bar = OperationProgress()
        self.progress_bar.setTextVisible(True)
        self.progress_bar.setAccessibleName(self.windowTitle())
        self.progress_bar.hide()
        layout.addWidget(self.progress_bar)
        self.orientation = OrientationGuide(self) if action == "advanced-gimbal" else None
        if self.orientation is not None:
            self.orientation.setAccessibleName(self.words["advanced_vertical_required"])
            layout.addWidget(self.orientation)
        self.result_view = QPlainTextEdit()
        self.result_view.setReadOnly(True)
        self.result_view.setLayoutDirection(Qt.LayoutDirection.LeftToRight)
        layout.addWidget(self.result_view, 1)
        self.result_view.setVisible(not self.compact)
        self.parameter_rows = QTreeWidget()
        self.parameter_rows.setRootIsDecorated(False)
        self.parameter_rows.setHeaderLabels([self.words["service_index"], self.words.get("battery_parameter", "Parameter"),
                                            self.words.get("service_current_value", "Current value")])
        self.parameter_rows.setColumnWidth(1, 360)
        self.parameter_rows.hide()
        layout.addWidget(self.parameter_rows, 1)
        self.parameter_rows.itemActivated.connect(self._edit_parameter)
        self._selected_definition = None
        buttons = QHBoxLayout()
        buttons.addStretch()
        self.run_button = QPushButton(self.words["service_start_calibration" if action in {"gimbal-classic", "advanced-gimbal"} else "service_run"])
        if self.compact:
            style_operation_dialog(self, layout, self.run_button)
        self.close_button = QPushButton(self.words["service_close"])
        self.run_button.setDefault(False)
        self.run_button.setAutoDefault(False)
        if action == "gimbal-classic":
            self.inputs.hide()
            self.run_button.hide()
        buttons.addWidget(self.run_button)
        buttons.addWidget(self.close_button)
        layout.addLayout(buttons)
        author = QLabel('<a href="https://github.com/aytacengin/OSDSS">coder: aytacengin</a>')
        author.setObjectName("authorLink")
        author.setTextFormat(Qt.TextFormat.RichText)
        author.setOpenExternalLinks(True)
        layout.addWidget(author)

        self.discover_button.clicked.connect(self.discover)
        self.run_button.clicked.connect(self.run_operation)
        self.close_button.clicked.connect(self._close_result)
        self.action_picker.currentIndexChanged.connect(self._action_changed)
        self.kind_picker.currentIndexChanged.connect(self._clear_endpoints)
        self.baudrate.valueChanged.connect(self._clear_endpoints)
        self.endpoint_picker.currentIndexChanged.connect(self._selection_changed)
        self.index.valueChanged.connect(self._index_changed)
        self.value.textChanged.connect(self._reset_write_confirmation)
        self.expected.textChanged.connect(self._reset_write_confirmation)
        self.output_path.textChanged.connect(self._refresh_enabled)
        self.confirm_write.toggled.connect(self._refresh_enabled)
        self.browse_button.clicked.connect(self.choose_backup)
        self._clear_endpoints()
        self._action_changed()

    @property
    def action(self):
        return self.action_picker.currentData()

    def _clear_endpoints(self, *_):
        if self._remote_context is not None:
            return
        self.endpoint_picker.clear()
        self.endpoint_picker.addItem(self.words["service_select_endpoint"], None)
        self.baudrate.setEnabled(self.kind_picker.currentData() == "serial")
        self._selection_changed()

    def _selection_changed(self, *_):
        self.parameter_rows.clear()
        self.parameter_rows.hide()
        self._selected_definition = None
        self.expected.clear()
        self.result_view.setVisible(not self.compact)
        self.confirm_write.setChecked(False)
        self._refresh_enabled()

    def _index_changed(self, *_):
        self._selected_definition = None
        self.expected.clear()
        self._reset_write_confirmation()

    def _reset_write_confirmation(self, *_):
        self.confirm_write.setChecked(False)
        self._refresh_enabled()

    def _edit_parameter(self, item, _column):
        row = item.data(0, Qt.ItemDataRole.UserRole)
        if self.busy or not row or not row.get("writable_numeric_metadata"):
            return
        if (load_profile(self.profile_id).capability("parameters", "write").write_scope == "operator_settings"
                and not is_operator_setting(row["name"])):
            return
        self.action_picker.setCurrentIndex(self.action_picker.findData("parameters-write"))
        self.index.setValue(row["index"])
        self.expected.setText(str(row["value"]))
        self.value.setText(str(row["value"]))
        self._selected_definition = row["definition_hex"]
        self.value.selectAll()
        self.value.setFocus()

    def _action_changed(self, *_):
        action = self.action
        shown = {
            "index": action in {"parameters-read", "parameters-write"},
            "limit": action in {"parameters-list", "parameters-backup"},
            "value": action == "parameters-write", "expected": action == "parameters-write",
            "output": action == "parameters-backup",
        }
        for name, widgets in self._rows.items():
            for widget in widgets:
                widget.setVisible(shown[name])
        self.confirm_write.setVisible(action == "parameters-write")
        self._selection_changed()

    def _validation_error(self):
        if self._remote_context is not None:
            context = self._remote_context
            endpoint = context["endpoint"]
            if (endpoint is None or not context["active"]()
                    or self.endpoint_picker.currentData() != endpoint.locator
                    or self.kind_picker.currentData() != endpoint.kind
                    or self.baudrate.value() != context["baudrate"]):
                return self.words["service_required"]
        if not self.endpoint_picker.currentData():
            return self.words["service_required"]
        if self.action == "parameters-write":
            if not self.confirm_write.isChecked():
                return self.words["service_confirm_write"]
            try:
                _numeric(self.value.text())
                _numeric(self.expected.text())
            except ValueError as error:
                return str(error)
        if self.action == "parameters-backup":
            if not self.output_path.text().strip():
                return self.words["service_required"]
            if Path(self.output_path.text()).exists():
                return self.words["service_backup_exists"]
        return None

    def _refresh_enabled(self, *_):
        self.run_button.setEnabled(not self.busy and self._validation_error() is None)

    def choose_backup(self):
        path, _ = QFileDialog.getSaveFileName(self, self.words["service_output"], "", "JSON (*.json)")
        if path:
            self.output_path.setText(path)
            if Path(path).exists():
                self.status.setText(self.words["service_backup_exists"])

    def discover(self):
        if self.busy or self._remote_context is not None:
            return
        self._clear_endpoints()
        arguments = ["service", "devices", "--kind", self.kind_picker.currentData(), "--baudrate", str(self.baudrate.value())]
        self._start(_parse(arguments))

    def use_detected_endpoint(self, endpoint, baudrate=115200):
        """Prefill the exact auto-detected transport; execution still rechecks it."""
        if self.busy or self._remote_context is not None:
            return
        self.kind_picker.setCurrentIndex(self.kind_picker.findData(endpoint.kind))
        self.baudrate.setValue(baudrate)
        self._clear_endpoints()
        self.endpoint_picker.addItem(endpoint.locator, endpoint.locator)
        self.endpoint_picker.setCurrentIndex(1)
        self.status.setText(endpoint.locator)
        for field in self._connection_rows:
            self.inputs.layout().setRowVisible(field, False)

    def bind_remote_endpoint(self, *, endpoint, baudrate=115200, guard, active):
        """Lock this dialog to a single remote session; never offer local discovery."""
        if self.busy:
            raise RuntimeError("Cannot replace a running service target")
        if endpoint is not None:
            self.use_detected_endpoint(endpoint, baudrate)
        else:
            self._clear_endpoints()
        self._remote_context = {"endpoint": endpoint, "baudrate": baudrate, "guard": guard, "active": active}
        for control in (self.kind_picker, self.baudrate, self.endpoint_picker, self.discover_button):
            control.setEnabled(False)
        self._refresh_enabled()

    def invalidate_remote_binding(self):
        if self._remote_context is not None:
            self.confirm_write.setChecked(False)
            self.run_button.setEnabled(False)
            if not self.busy:
                self.status.setText(self.words["service_required"])

    def run_operation(self):
        if self.busy:
            return
        error = self._validation_error()
        if error:
            self.status.setText(error)
            return
        arguments = ["service", self.action, "--kind", self.kind_picker.currentData(),
                     "--locator", self.endpoint_picker.currentData(), "--profile", self.profile_id,
                     "--timeout", str(self.timeout.value()), "--baudrate", str(self.baudrate.value())]
        if self.action == "advanced-gimbal":
            arguments = ["service", self.action, "--profile", self.profile_id, "--confirm-controller-relay", "--confirm-motion"]
        if self.action in {"parameters-list", "parameters-backup"}:
            arguments.extend(("--limit", str(self.limit.value())))
        if self.action == "parameters-backup":
            arguments.extend(("--", self.output_path.text()))
        elif self.action == "parameters-write":
            arguments.extend(("--expected=" + self.expected.text(), "--confirm-write", "--", str(self.index.value()), self.value.text()))
        elif self.action == "parameters-read":
            arguments.append(str(self.index.value()))
        elif self.action == "gimbal-classic":
            arguments.extend(("--confirm-motion", "--selection", "both"))
        try:
            parsed = _parse(arguments)
            if self.action == "parameters-write":
                parsed.expected_definition_hex = self._selected_definition
        except ValueError as error:
            self._failed(f"ValueError: {error}")
            return
        self._start(parsed)

    def _start(self, arguments):
        context = self._remote_context
        preflight = None
        if context is not None:
            def preflight():
                endpoint = context["endpoint"]
                if (endpoint is None or not context["active"]() or arguments.service_action == "devices"
                        or (arguments.service_action != "advanced-gimbal" and
                            (arguments.kind != endpoint.kind or arguments.locator != endpoint.locator
                             or arguments.baudrate != context["baudrate"]))):
                    raise RuntimeError("Remote USB target is no longer valid")
                context["guard"]()
        self.busy = True
        self.close_button.setText(self.words["service_close"])
        self.close_button.setEnabled(False)
        self.last_result = self.last_exit_code = self.last_error = None
        self._pending_action = arguments.service_action
        self.inputs.setEnabled(False)
        self.run_button.setEnabled(False)
        self.status.setText(self.words["service_busy"])
        self.result_view.clear()
        if arguments.service_action == "gimbal-classic" or arguments.service_action.startswith("parameters-"):
            self.progress_bar.counted(0, 100)
        else:
            self.progress_bar.waiting()
        if self.compact:
            self.result_view.hide()
        thread = QThread(self)
        worker = _Worker(self._dispatcher, arguments, self.journal, preflight=preflight)
        self._thread, self._worker = thread, worker
        worker.moveToThread(thread)
        thread.started.connect(worker.run)
        worker.completed.connect(self._completed)
        worker.progress.connect(self._progress)
        worker.failed.connect(self._failed)
        worker.finished.connect(thread.quit)
        worker.finished.connect(worker.deleteLater)
        thread.finished.connect(self._finished)
        thread.finished.connect(thread.deleteLater)
        thread.start()

    @Slot(object)
    def _progress(self, event):
        if isinstance(event, dict):
            if event["total"] > 0:
                self.progress_bar.counted(min(99, 100 * event["completed"] // event["total"]), 100)
            return
        if self.orientation is not None:
            self.setup_note.setVisible(event.kind in {"detecting", "starting"})
            self.orientation.guide(event.kind == "vertical_required")
        if event.progress_percent is not None:
            # Android progress is inferred from distinct reported stages.
            self.progress_bar.counted(event.progress_percent, 100)
            if 0 < event.progress_percent < 100:
                self.progress_bar.setFormat("≈ %p%")
        self.status.setText(self.words.get("advanced_" + event.kind, event.message))
        self.result_view.appendPlainText(self.status.text())

    @Slot(object, int)
    def _completed(self, result, exit_code):
        if self.orientation is not None:
            self.orientation.guide(False)
        if exit_code == 0:
            self.progress_bar.counted(100, 100)
        else:
            self.progress_bar.hide()
        self.last_result = result
        self.last_exit_code = exit_code
        try:
            self.result_view.setPlainText(json.dumps(result, ensure_ascii=False, indent=2, default=json_value, allow_nan=False))
            if exit_code == 0 and self._pending_action in {"parameters-list", "parameters-read", "parameters-write"}:
                values = result.get("result", [])
                self.parameter_rows.clear()
                for record in values if isinstance(values, list) else [values]:
                    row = record.to_dict() if hasattr(record, "to_dict") else record
                    if not isinstance(row, dict) or not {"index", "name", "value"} <= row.keys():
                        continue
                    item = QTreeWidgetItem([str(row["index"]), row["name"], str(row["value"])])
                    item.setData(0, Qt.ItemDataRole.UserRole, row)
                    self.parameter_rows.addTopLevelItem(item)
                if self.parameter_rows.topLevelItemCount():
                    self.result_view.hide()
                    self.parameter_rows.show()
            if self._pending_action == "devices" and exit_code == 0:
                for endpoint in result["endpoints"]:
                    locator = endpoint["locator"] if isinstance(endpoint, dict) else endpoint.locator
                    topology = endpoint["topology"] if isinstance(endpoint, dict) else endpoint.topology
                    self.endpoint_picker.addItem(f"{locator} / {topology}", locator)
                self.status.setText(self.words["service_discovered" if self.endpoint_picker.count() > 1 else "service_no_endpoints"])
            else:
                detail = result.get("result") if isinstance(result, dict) else None
                unverified = (exit_code == 3 and isinstance(detail, dict)
                              and detail.get("status") == "unverified"
                              and detail.get("reason") == "reference_observation_complete"
                              and not detail.get("error"))
                key = "service_unverified" if unverified else "service_success" if exit_code == 0 else "service_failure"
                if self._pending_action == "gimbal-classic" and isinstance(detail, dict):
                    self.status.setText(self.words[key])
                    if key == "service_failure":
                        self.result_view.setPlainText(detail.get("error") or self.words.get(
                            "service_" + str(detail.get("reason")), str(detail.get("reason") or self.words["service_no_confirmation"])))
                        self.result_view.show()
                else:
                    self.status.setText(self.words[key])
        except Exception as error:
            self._failed(f"{type(error).__name__}: {error}")

    @Slot(str)
    def _failed(self, message):
        self.parameter_rows.hide()
        if self.orientation is not None:
            self.orientation.guide(False)
        self.last_error = message
        self.last_exit_code = 1
        self.status.setText(self.words["service_failure"])
        self.progress_bar.hide()
        self.result_view.setPlainText(self.words["service_no_gimbal"] if
                                      "Gimbal did not answer its presence check" in message else message)
        self.result_view.show()

    @Slot()
    def _finished(self):
        self.busy = False
        self._thread = self._worker = None
        self.inputs.setEnabled(True)
        self._refresh_enabled()
        self.close_button.setEnabled(True)
        if self.last_exit_code == 0 and self._pending_action != "devices":
            self.close_button.setText(self.words["service_done"])
            self.close_button.setDefault(True)
            self.close_button.setFocus()
            if self.compact:
                self.run_button.hide()
                self.inputs.setEnabled(False)

    def _close_result(self):
        if not self.busy and self.last_exit_code == 0 and self._pending_action != "devices":
            self.accept()
        else:
            self.reject()

    def reject(self):
        if self.busy:
            self.status.setText(self.words["service_busy"])
            return
        super().reject()

    def closeEvent(self, event):
        if self.busy:
            self.status.setText(self.words["service_busy"])
            event.ignore()
            return
        super().closeEvent(event)
