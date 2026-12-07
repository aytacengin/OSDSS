"""Explicit CP2112 reads, identity-gated restart and connector drawings."""
from __future__ import annotations

import copy
import hashlib
import html
import json
import math
from pathlib import Path
import threading
from urllib.parse import urlsplit

from drone_service.ui_progress import OperationProgress

from PySide6.QtCore import QObject, QSignalBlocker, QThread, QTimer, Qt, Signal, Slot
from PySide6.QtGui import QPixmap, QPainter
from PySide6.QtSvgWidgets import QGraphicsSvgItem
from PySide6.QtWidgets import (
    QAbstractItemView, QComboBox, QFileDialog, QGraphicsScene, QGraphicsView,
    QGridLayout, QHBoxLayout, QHeaderView, QLabel, QMessageBox, QPushButton, QScrollArea, QSizePolicy, QTableWidget,
    QTableWidgetItem, QTabWidget, QVBoxLayout, QWidget,
)

DEFAULT_WORDS = {
    "battery_adapter": "CP2112 adapter", "battery_discover": "Find adapters",
    "battery_select_adapter": "Select an adapter", "battery_profile": "Battery profile",
    "battery_profile_sbs": "Standard SBS",
    "battery_profile_bq40z50": "TI bq40z50 (chip profile)",
    "battery_profile_reference": "Extended SMBus (experimental)",
    "battery_read": "Read battery", "battery_cancel": "Cancel reading",
    "battery_export": "Save JSON report", "battery_measurements": "Measurements",
    "battery_pinouts": "Battery connections", "battery_select_pinout": "Select a battery model",
    "battery_fit": "Fit image", "battery_parameter": "Parameter",
    "battery_value": "Value", "battery_unit": "Unit", "battery_raw": "Raw value",
    "battery_idle": "Connect a CP2112 adapter, then find adapters to read a battery.",
    "battery_no_adapters": "No CP2112 adapter found.",
    "battery_ready": "Select the connected adapter and the appropriate read profile.",
    "battery_reading": "Reading battery: {percent}",
    "battery_discovering": "Looking for CP2112 adapters…",
    "battery_success": "Battery information read.",
    "battery_partial": "Some fields could not be read. Check the results below.",
    "battery_failed": "Battery information could not be read.",
    "battery_cancelled": "Battery reading cancelled.",
    "battery_unknown": "Unavailable", "battery_error": "Error",
    "battery_saved": "Report saved: {path}",
    "battery_pinout_note": "Battery-side view, connector at the top. Read the labelled contacts from left to right.",
    "battery_pinout_empty": "Select a model to view its reference connector drawing.",
    "battery_scope": "Reads battery data through CP2112. Experimental restart requires a matching TI bq40z50 identity and existing service access. Unseal and PF clearing are not implemented.",
    "battery_reset_chip": "Restart BMS chip",
    "battery_reset_title": "Restart battery controller?",
    "battery_reset_confirm": "Disconnect the battery from the aircraft and charger. The selected TI bq40z50 profile must match the connected controller. The controller must already permit service access. This sends a restart request; it does not unseal the chip or clear PF. Continue?",
    "battery_resetting": "Checking BMS identity and requesting restart…",
    "battery_reset_sent": "Restart request sent. The controller restart has not been independently verified.",
    "battery_reset_unsupported": "The connected BMS/firmware is not supported for this restart.",
    "battery_reset_failed": "The restart request could not be completed.",
    "battery_reset_cancelled": "Cancelled before sending the restart request.",
    "battery_reset_uncertain": "The restart result is unknown. The request will not be repeated automatically.",
    "battery_reset_hint": "Experimental restart for the supported TI bq40z50 identity only.",
    "battery_reset_locked": "The controller is sealed or its access state is unknown. No restart request was sent.",
    "battery_firmware": "Firmware version",
    "battery_export_csv": "Save CSV report",
    "battery_history": "Reading history", "battery_clear_history": "Clear history",
    "battery_history_note": "Last 200 readings in this session. Adapter or read-profile changes clear the history; a disconnected battery may have been replaced.",
    "battery_time": "Time (UTC)", "battery_status": "Read result",
    "battery_capacity_ratio": "Reported capacity ratio",
    "battery_capacity_note": "Reported full-charge capacity / design capacity. This ratio is not a measured health guarantee.",
    "battery_power": "Reported power", "battery_cell_spread": "Cell voltage spread",
    "battery_cell_count": "Valid cell readings: {valid}/{total}",
    "battery_flags": "Battery status", "battery_no_flags": "No listed status flags set",
    "battery_flag_over_charged_alarm": "Overcharge alarm",
    "battery_flag_terminate_charge_alarm": "Stop-charging alarm",
    "battery_flag_over_temperature_alarm": "Overtemperature alarm",
    "battery_flag_terminate_discharge_alarm": "Stop-discharging alarm",
    "battery_flag_remaining_capacity_alarm": "Remaining-capacity alarm",
    "battery_flag_remaining_time_alarm": "Remaining-time alarm",
    "battery_flag_initialized": "Initialized", "battery_flag_discharging": "Discharging",
    "battery_flag_fully_charged": "Fully charged", "battery_flag_fully_discharged": "Fully discharged",
    "battery_yes": "Yes", "battery_no": "No",
    "battery_connection_guide": "CP2112 connection guide",
    "battery_connection_note": "Schematic illustration. Verify the actual pin positions on your adapter and the selected battery diagram. SDA/SCL pull-up voltage must match the battery interface. Do not connect adapter VCC to battery positive. This diagram does not specify an external power supply.",
    "battery_spec_model": "Battery variant",
    "battery_spec_select": "Select a battery variant for voltage specifications",
    "battery_nominal_voltage": "Nominal battery voltage",
    "battery_charge_limit": "Manufacturer charging voltage limit",
    "battery_supply_setting": "External power supply setting",
    "battery_supply_unverified": "No verified service setting available",
    "battery_spec_note": "These are battery specifications, not power-supply settings. Match the exact battery label and revision; do not apply the charging limit directly to the battery terminals.",
    "battery_spec_conflict": "DJI sources differ for Mini 2: this product page lists 8.8 V, while some manuals list 8.7 V. Verify the exact battery revision.",
    "battery_source": "Manufacturer source",
    "battery_field_battery_mode": "Battery mode",
    "battery_field_remaining_capacity_alarm": "Remaining capacity alarm",
    "battery_field_remaining_time_alarm": "Remaining time alarm",
    "battery_field_at_rate": "Requested rate",
    "battery_field_at_rate_time_to_full": "Time to full at requested rate",
    "battery_field_at_rate_time_to_empty": "Time to empty at requested rate",
    "battery_field_at_rate_ok": "Requested rate available",
    "battery_field_temperature": "Temperature", "battery_field_voltage": "Voltage",
    "battery_field_current": "Current", "battery_field_average_current": "Average current",
    "battery_field_max_error": "Maximum error",
    "battery_field_relative_state_of_charge": "Relative state of charge",
    "battery_field_absolute_state_of_charge": "Absolute state of charge",
    "battery_field_remaining_capacity": "Remaining capacity",
    "battery_field_full_charge_capacity": "Full charge capacity",
    "battery_field_run_time_to_empty": "Run time to empty",
    "battery_field_average_time_to_empty": "Average time to empty",
    "battery_field_average_time_to_full": "Average time to full",
    "battery_field_charging_current": "Requested charging current",
    "battery_field_charging_voltage": "Requested charging voltage",
    "battery_field_battery_status": "Battery status", "battery_field_cycle_count": "Cycle count",
    "battery_field_design_capacity": "Design capacity", "battery_field_design_voltage": "Design voltage",
    "battery_field_specification_info": "Specification information",
    "battery_field_manufacture_date": "Manufacture date", "battery_field_serial_number": "Serial number",
    "battery_field_manufacturer_name": "Manufacturer", "battery_field_device_name": "Reported device name",
    "battery_field_device_chemistry": "Chemistry", "battery_field_manufacturer_data": "Manufacturer data",
    "battery_field_cell_1_voltage": "Cell 1 voltage", "battery_field_cell_2_voltage": "Cell 2 voltage",
    "battery_field_cell_3_voltage": "Cell 3 voltage", "battery_field_cell_4_voltage": "Cell 4 voltage",
}


def read_pinout_catalog(root):
    root = Path(root).resolve()
    manifest = json.loads((root / "manifest.json").read_text(encoding="utf-8"))
    if manifest.get("schema_version") != 1 or not isinstance(manifest.get("files"), list):
        raise ValueError("Invalid battery pinout catalog")
    result, seen = [], set()
    for item in manifest["files"]:
        path = (root / item["path"]).resolve()
        if not path.is_relative_to(root) or path.suffix.lower() != ".png" or item["id"] in seen:
            raise ValueError("Invalid battery pinout path or identity")
        if not isinstance(item["model_label"], str) or not item["model_label"].strip():
            raise ValueError("Invalid battery pinout model label")
        if type(item["size_bytes"]) is not int or not 0 < item["size_bytes"] <= 8 * 1024 * 1024:
            raise ValueError("Invalid battery pinout size")
        seen.add(item["id"])
        result.append(dict(item))
    return result


def read_battery_specs(root):
    catalog = json.loads((Path(root) / "battery-specs.json").read_text(encoding="utf-8"))
    if catalog.get("schema_version") != 1 or not isinstance(catalog.get("batteries"), list):
        raise ValueError("Invalid battery specifications catalog")
    seen = set()
    for record in catalog["batteries"]:
        if not isinstance(record.get("id"), str) or record["id"] in seen or not record.get("label"):
            raise ValueError("Invalid battery specification identity")
        seen.add(record["id"])
        for field in ("nominal_v", "max_charge_v"):
            value = record.get(field)
            if type(value) not in (int, float) or not math.isfinite(value) or value <= 0:
                raise ValueError("Invalid battery voltage specification")
        if record["max_charge_v"] < record["nominal_v"] or record.get("external_supply_v") is not None:
            raise ValueError("Unverified supply settings are not supported")
        source = urlsplit(record.get("source_url", ""))
        if source.scheme != "https" or source.hostname not in ("www.dji.com", "store.dji.com", "support.dji.com"):
            raise ValueError("Invalid manufacturer source URL")
    return catalog["batteries"]


class _PinoutView(QGraphicsView):
    def __init__(self):
        super().__init__()
        self.setScene(QGraphicsScene(self))
        self.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform)
        self.setDragMode(QGraphicsView.DragMode.ScrollHandDrag)
        self.setTransformationAnchor(QGraphicsView.ViewportAnchor.AnchorUnderMouse)

    def wheelEvent(self, event):
        scale = self.transform().m11()
        factor = 1.2 if event.angleDelta().y() > 0 else 1 / 1.2
        if .1 <= scale * factor <= 12:
            self.scale(factor, factor)
        event.accept()

    def fit_image(self):
        if not self.scene().itemsBoundingRect().isEmpty():
            self.fitInView(self.scene().itemsBoundingRect(), Qt.AspectRatioMode.KeepAspectRatio)


class _BatteryWorker(QObject):
    completed = Signal(object)
    failed = Signal(object)
    progress = Signal(int, int, str)
    finished = Signal()

    def __init__(self, action, adapter, profile, journal, cancel, discover, reader, resetter=None):
        super().__init__()
        self.action, self.adapter, self.profile = action, adapter, profile
        self.journal, self.cancel = journal, cancel
        self.discover, self.reader = discover, reader
        self.resetter = resetter

    @Slot()
    def run(self):
        operation = None
        try:
            if self.journal is not None:
                operation = self.journal.begin({"discover": "battery-discover", "read": "battery-read", "reset": "battery-reset"}[self.action], context={})
            if self.action == "discover":
                adapters = self.discover()
                if operation is not None:
                    operation.finish({"status": "success", "reason": f"adapters_found: {len(adapters)}"}, status="success")
                self.completed.emit(adapters)
                return
            if self.action == "reset":
                if self.resetter is None:
                    from drone_service.battery_service import reset_battery_chip
                    resetter = reset_battery_chip
                else:
                    resetter = self.resetter
                result = resetter(self.adapter, gauge_profile=self.profile, confirmed=True,
                                  timeout=2.0, cancelled=self.cancel.is_set)
                if operation is not None:
                    operation.set_context(result.get("device_context") or {})
                    state = result.get("status", "unknown")
                    outcome = "cancelled" if state == "cancelled" else (
                        "failed" if state in ("failed", "blocked") else "unverified")
                    errors = [str(entry.get("error", "")) for entry in result.get("errors", [])[:4]]
                    observation_error = result.get("post_reset_observation", {}).get("error")
                    if observation_error:
                        errors.append(str(observation_error))
                    operation.finish({"status": state, "ok": False,
                                      "reason": result.get("reason_code", "restart_not_verified")},
                                     status=outcome, error="; ".join(errors) or None)
                self.completed.emit(result)
                return
            result = self.reader(self.adapter, gauge_profile=self.profile, timeout=2.0,
                                 cancelled=self.cancel.is_set, on_progress=self.progress.emit)
            if operation is not None:
                state = result.get("status", "failed")
                outcome = {"success": "success", "partial": "unverified", "cancelled": "cancelled"}.get(state, "failed")
                operation.finish({"status": state, "ok": result.get("ok", False),
                                  "reason": f"measurements_read: {len(result.get('measurements', {}))}"}, status=outcome,
                                 error="; ".join(str(e.get("error", "")) for e in result.get("errors", [])[:4]) or None)
            self.completed.emit(result)
        except Exception as error:
            if operation is not None:
                operation.finish(error=error, status="unverified" if self.action == "reset" else "failed")
            self.failed.emit(error)
        finally:
            self.finished.emit()


class BatteryPanel(QWidget):
    busy_changed = Signal(bool)

    def __init__(self, words, pinout_root, parent=None, *, journal=None, discover=None, reader=None, resetter=None):
        super().__init__(parent)
        from drone_service.battery_transport import discover_adapters
        from drone_service.battery_service import read_battery
        self.words = {**DEFAULT_WORDS, **words}
        self.journal = journal
        self.pinout_root = Path(pinout_root)
        self._discover = discover or discover_adapters
        self._reader = reader or read_battery
        self._resetter = resetter
        self._thread = None
        self._worker = None
        self._cancel = threading.Event()
        self._action = None
        self.result = None
        self.reset_result = None
        self.history = []
        self._history_records = []
        self._last_error = None
        self.busy = False
        self.setMinimumWidth(0)
        self.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(5)
        connection = QHBoxLayout()
        connection.addWidget(QLabel(self.words["battery_adapter"]))
        self.adapter_picker = QComboBox()
        self.adapter_picker.setMinimumContentsLength(14)
        self.adapter_picker.setSizeAdjustPolicy(QComboBox.SizeAdjustPolicy.AdjustToMinimumContentsLengthWithIcon)
        self.adapter_picker.setMinimumWidth(0)
        self.adapter_picker.setSizePolicy(QSizePolicy.Policy.Ignored, QSizePolicy.Policy.Fixed)
        self.adapter_picker.addItem(self.words["battery_select_adapter"], None)
        connection.addWidget(self.adapter_picker, 1)
        self.discover_button = QPushButton(self.words["battery_discover"])
        connection.addWidget(self.discover_button)
        layout.addLayout(connection)
        actions = QHBoxLayout()
        actions.addWidget(QLabel(self.words["battery_profile"]))
        self.profile_picker = QComboBox()
        for profile, key in (("sbs", "sbs"), ("battery-killer-reference", "reference"), ("bq40z50", "bq40z50")):
            self.profile_picker.addItem(self.words["battery_profile_" + key], profile)
        self.profile_picker.setMinimumContentsLength(14)
        self.profile_picker.setSizeAdjustPolicy(QComboBox.SizeAdjustPolicy.AdjustToMinimumContentsLengthWithIcon)
        self.profile_picker.setMinimumWidth(0)
        self.profile_picker.setSizePolicy(QSizePolicy.Policy.Ignored, QSizePolicy.Policy.Fixed)
        actions.addWidget(self.profile_picker, 1)
        layout.addLayout(actions)
        actions = QGridLayout()
        self.read_button = QPushButton(self.words["battery_read"])
        self.cancel_button = QPushButton(self.words["battery_cancel"])
        self.export_button = QPushButton(self.words["battery_export"])
        self.csv_button = QPushButton(self.words["battery_export_csv"])
        for index, widget in enumerate((self.read_button, self.cancel_button, self.export_button, self.csv_button)):
            actions.addWidget(widget, index // 2, index % 2)
        self.reset_button = QPushButton(self.words["battery_reset_chip"])
        self.reset_button.setToolTip(self.words["battery_reset_hint"])
        actions.addWidget(self.reset_button, 2, 0, 1, 2)
        actions.setColumnStretch(0, 1)
        actions.setColumnStretch(1, 1)
        layout.addLayout(actions)
        self.notice = QLabel(self.words["battery_scope"])
        self.notice.setWordWrap(True)
        layout.addWidget(self.notice)
        summary = QGridLayout()
        self.metric_labels = {}
        for column, (metric, key) in enumerate((("capacity_ratio_percent", "capacity_ratio"),
                                               ("reported_power_w", "power"),
                                               ("reported_cell_spread_mv", "cell_spread"))):
            title = QLabel(self.words["battery_" + key])
            title.setWordWrap(True)
            value = QLabel("—")
            value.setObjectName("batteryMetric")
            summary.addWidget(title, 0, column)
            summary.addWidget(value, 1, column)
            summary.setColumnStretch(column, 1)
            self.metric_labels[metric] = value
        self.metric_labels["capacity_ratio_percent"].setToolTip(self.words["battery_capacity_note"])
        layout.addLayout(summary)
        self.flags = QLabel(self.words["battery_flags"] + ": —")
        self.flags.setWordWrap(True)
        self.flags.setTextFormat(Qt.TextFormat.PlainText)
        layout.addWidget(self.flags)
        self.tabs = QTabWidget()
        self.tabs.setMinimumWidth(0)
        self.tabs.setSizePolicy(QSizePolicy.Policy.Ignored, QSizePolicy.Policy.Expanding)
        self.tabs.tabBar().setUsesScrollButtons(True)
        self.tabs.tabBar().setMinimumWidth(0)
        self.tabs.tabBar().setSizePolicy(QSizePolicy.Policy.Ignored, QSizePolicy.Policy.Fixed)
        self.table = QTableWidget(0, 4)
        self.table.setHorizontalHeaderLabels([self.words["battery_" + key] for key in ("parameter", "value", "unit", "raw")])
        self.table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self.table.verticalHeader().hide()
        self.table.horizontalHeader().setSectionResizeMode(0, QHeaderView.ResizeMode.Stretch)
        for column in range(1, 4):
            self.table.horizontalHeader().setSectionResizeMode(column, QHeaderView.ResizeMode.ResizeToContents)
        self.table.setMinimumHeight(130)
        self.tabs.addTab(self.table, self.words["battery_measurements"])
        history_page = QWidget()
        history_layout = QVBoxLayout(history_page)
        history_note = QLabel(self.words["battery_history_note"])
        history_note.setWordWrap(True)
        history_layout.addWidget(history_note)
        self.history_table = QTableWidget(0, 7)
        self.history_table.setHorizontalHeaderLabels([self.words[key] for key in (
            "battery_time", "battery_field_voltage", "battery_field_current", "battery_field_temperature",
            "battery_capacity_ratio", "battery_cell_spread", "battery_status")])
        self.history_table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.history_table.verticalHeader().hide()
        self.history_table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.ResizeToContents)
        self.history_table.setMinimumHeight(120)
        history_layout.addWidget(self.history_table, 1)
        self.clear_history_button = QPushButton(self.words["battery_clear_history"])
        self.clear_history_button.clicked.connect(self.clear_history)
        history_layout.addWidget(self.clear_history_button)
        self.tabs.addTab(history_page, self.words["battery_history"])
        pinouts = QWidget()
        drawings = QVBoxLayout(pinouts)
        drawing_toolbar = QHBoxLayout()
        self.pinout_picker = QComboBox()
        self.pinout_picker.setMinimumWidth(0)
        self.pinout_picker.setSizePolicy(QSizePolicy.Policy.Ignored, QSizePolicy.Policy.Fixed)
        self.pinout_picker.addItem(self.words["battery_select_pinout"], None)
        drawing_toolbar.addWidget(self.pinout_picker, 1)
        self.fit_button = QPushButton(self.words["battery_fit"])
        drawing_toolbar.addWidget(self.fit_button)
        drawings.addLayout(drawing_toolbar)
        self.pinout_view = _PinoutView()
        self.pinout_view.setMinimumHeight(130)
        drawings.addWidget(self.pinout_view, 1)
        self.pinout_note = QLabel(self.words["battery_pinout_note"])
        self.pinout_note.setWordWrap(True)
        drawings.addWidget(self.pinout_note)
        self.tabs.addTab(pinouts, self.words["battery_pinouts"])
        connection_page = QWidget()
        connection_layout = QVBoxLayout(connection_page)
        self.connection_view = _PinoutView()
        self.connection_view.setFixedHeight(180)
        connection_layout.addWidget(self.connection_view, 1)
        connection_note = QLabel(self.words["battery_connection_note"])
        connection_note.setWordWrap(True)
        connection_layout.addWidget(connection_note)
        self.spec_picker = QComboBox()
        self.spec_picker.setMinimumContentsLength(20)
        self.spec_picker.setSizeAdjustPolicy(QComboBox.SizeAdjustPolicy.AdjustToMinimumContentsLengthWithIcon)
        self.spec_picker.setMinimumWidth(0)
        self.spec_picker.setSizePolicy(QSizePolicy.Policy.Ignored, QSizePolicy.Policy.Fixed)
        self.spec_picker.addItem(self.words["battery_spec_select"], None)
        connection_layout.addWidget(QLabel(self.words["battery_spec_model"]))
        connection_layout.addWidget(self.spec_picker)
        self.spec_details = QLabel()
        self.spec_details.setWordWrap(True)
        self.spec_details.setTextFormat(Qt.TextFormat.PlainText)
        connection_layout.addWidget(self.spec_details)
        self.spec_source = QLabel()
        self.spec_source.setWordWrap(True)
        self.spec_source.setOpenExternalLinks(True)
        connection_layout.addWidget(self.spec_source)
        spec_note = QLabel(self.words["battery_spec_note"])
        spec_note.setWordWrap(True)
        connection_layout.addWidget(spec_note)
        try:
            for record in read_battery_specs(self.pinout_root):
                self.spec_picker.addItem(record["label"], record)
        except (OSError, ValueError, KeyError, TypeError) as error:
            self.spec_details.setText(f"{self.words['battery_error']}: {error}")
        self.spec_picker.currentIndexChanged.connect(self._show_specs)
        self.connection_fit_button = QPushButton(self.words["battery_fit"])
        self.connection_fit_button.clicked.connect(self.connection_view.fit_image)
        connection_layout.addWidget(self.connection_fit_button)
        diagram = QGraphicsSvgItem(str(self.pinout_root / "cp2112-connection.svg"))
        if diagram.renderer().isValid():
            self.connection_view.scene().addItem(diagram)
            self.connection_view.scene().setSceneRect(diagram.boundingRect())
        else:
            connection_note.setText(self.words["battery_error"] + ": " + self.words["battery_connection_guide"])
        self.connection_scroll = QScrollArea()
        self.connection_scroll.setWidgetResizable(True)
        self.connection_scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.connection_scroll.setMinimumSize(0, 0)
        self.connection_scroll.setSizePolicy(QSizePolicy.Policy.Ignored, QSizePolicy.Policy.Ignored)
        self.connection_scroll.setWidget(connection_page)
        self.tabs.addTab(self.connection_scroll, self.words["battery_connection_guide"])
        self._drawing_fit_timer = QTimer(self)
        self._drawing_fit_timer.setSingleShot(True)
        self._drawing_fit_timer.timeout.connect(self._fit_drawings_now)
        self._connection_fit_timer = QTimer(self)
        self._connection_fit_timer.setSingleShot(True)
        self._connection_fit_timer.timeout.connect(self.connection_view.fit_image)
        self.tabs.currentChanged.connect(self._fit_drawings)
        layout.addWidget(self.tabs, 1)
        self.status = QLabel(self.words["battery_idle"])
        self.status.setWordWrap(True)
        self.status.setTextFormat(Qt.TextFormat.PlainText)
        layout.addWidget(self.status)
        self.progress = OperationProgress()
        layout.addWidget(self.progress)
        try:
            for record in read_pinout_catalog(self.pinout_root):
                self.pinout_picker.addItem(record["model_label"], record)
        except (OSError, ValueError, KeyError, TypeError) as error:
            self.pinout_note.setText(f"{self.words['battery_error']}: {error}")
        self.adapter_picker.currentIndexChanged.connect(self._invalidate_result)
        self.profile_picker.currentIndexChanged.connect(self._invalidate_result)
        self.pinout_picker.currentIndexChanged.connect(self._show_pinout)
        self.fit_button.clicked.connect(self.pinout_view.fit_image)
        self.discover_button.clicked.connect(lambda: self._start("discover"))
        self.read_button.clicked.connect(lambda: self._start("read"))
        self.reset_button.clicked.connect(self._confirm_reset)
        self.cancel_button.clicked.connect(self._cancel.set)
        self.export_button.clicked.connect(self.save_report)
        self.csv_button.clicked.connect(lambda: self.save_report(csv=True))
        self._refresh_controls()

    def _invalidate_result(self):
        self.clear_history()
        self._clear_result()
        self.status.setText(self.words["battery_ready" if self.adapter_picker.currentData() is not None else "battery_idle"])

    def _clear_result(self):
        self.result = None
        self.reset_result = None
        self._last_error = None
        self.table.setRowCount(0)
        for label in self.metric_labels.values():
            label.setText("—")
        self.flags.setText(self.words["battery_flags"] + ": —")
        self._refresh_controls()

    def clear_history(self):
        self.history.clear()
        self._history_records.clear()
        self.history_table.setRowCount(0)

    def session_state(self):
        """Copy this session in memory; never serialize it into telemetry/settings.

        Cached adapter paths are selections, not evidence of a live connection.
        A subsequent explicit read revalidates the selected path in the backend.
        """
        if self.busy:
            raise RuntimeError("Cannot rebuild the battery panel while an operation is active")
        selected = self.adapter_picker.currentData()
        pinout, specification = self.pinout_picker.currentData(), self.spec_picker.currentData()
        return {
            "schema_version": 1,
            "adapters": tuple(self.adapter_picker.itemData(index) for index in range(1, self.adapter_picker.count())),
            "selected_adapter_path": selected.path if selected is not None else None,
            "profile": self.profile_picker.currentData(), "result": copy.deepcopy(self.result),
            "reset_result": copy.deepcopy(self.reset_result),
            "history_records": copy.deepcopy(self._history_records[-200:]),
            "last_error": self._last_error, "last_action": self._action,
            "pinout_id": pinout["id"] if pinout else None,
            "specification_id": specification["id"] if specification else None,
            "tab": self.tabs.currentIndex(),
        }

    def restore_session(self, state):
        """Restore an in-process snapshot and translate it using current words."""
        if state is None:
            return
        if self.busy:
            raise RuntimeError("Cannot restore a battery session during an operation")
        if not isinstance(state, dict) or state.get("schema_version") != 1:
            raise ValueError("Invalid battery session state")
        # Block selection signals so restoring a cached selection does not
        # invoke the user-change invalidation path or discard its history.
        blockers = [QSignalBlocker(widget) for widget in (self.adapter_picker, self.profile_picker,
                                                          self.pinout_picker, self.spec_picker, self.tabs)]
        try:
            self.adapter_picker.clear()
            self.adapter_picker.addItem(self.words["battery_select_adapter"], None)
            selected_index = 0
            for adapter in state.get("adapters", ()):
                self.adapter_picker.addItem(adapter.label, adapter)
                if adapter.path == state.get("selected_adapter_path"):
                    selected_index = self.adapter_picker.count() - 1
            self.adapter_picker.setCurrentIndex(selected_index)
            profile_index = self.profile_picker.findData(state.get("profile"))
            self.profile_picker.setCurrentIndex(max(0, profile_index))
            for picker, key in ((self.pinout_picker, "pinout_id"), (self.spec_picker, "specification_id")):
                index = next((index for index in range(1, picker.count())
                              if picker.itemData(index)["id"] == state.get(key)), 0)
                picker.setCurrentIndex(index)
            tab = state.get("tab", 0)
            self.tabs.setCurrentIndex(tab if type(tab) is int and 0 <= tab < self.tabs.count() else 0)
        finally:
            for blocker in blockers:
                blocker.unblock()
        self._clear_result()
        self._history_records = copy.deepcopy(state.get("history_records", [])[-200:])
        self._render_history()
        self.result = copy.deepcopy(state.get("result"))
        self.reset_result = copy.deepcopy(state.get("reset_result"))
        self._last_error = state.get("last_error")
        self._action = state.get("last_action")
        self._show_pinout()
        self._show_specs()
        if self.reset_result is not None:
            self._render_reset_result()
        elif self.result is not None:
            self._render_result()
            self.status.setText(self.words.get("battery_" + self.result.get("status", "failed"), self.words["battery_failed"]))
        elif self._last_error:
            self.status.setText(f"{self.words['battery_error']}: {self._last_error}")
        elif self.adapter_picker.count() > 1:
            self.status.setText(self.words["battery_ready"])
        else:
            self.status.setText(self.words["battery_no_adapters" if self._action == "discover" else "battery_idle"])
        self._refresh_controls()

    def _refresh_controls(self):
        self.adapter_picker.setEnabled(not self.busy)
        self.profile_picker.setEnabled(not self.busy)
        self.discover_button.setEnabled(not self.busy)
        self.read_button.setEnabled(not self.busy and self.adapter_picker.currentData() is not None)
        reset_profile = self.profile_picker.currentData() == "bq40z50"
        self.reset_button.setVisible(reset_profile)
        self.reset_button.setEnabled(reset_profile and not self.busy and self.adapter_picker.currentData() is not None)
        self.cancel_button.setEnabled(self.busy and self._action == "read")
        self.export_button.setEnabled(not self.busy and self.result is not None)
        self.csv_button.setEnabled(not self.busy and self.result is not None)

    def _confirm_reset(self):
        if not self.reset_button.isEnabled():
            return
        answer = QMessageBox.question(self, self.words["battery_reset_title"], self.words["battery_reset_confirm"],
                                      QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
                                      QMessageBox.StandardButton.No)
        if answer == QMessageBox.StandardButton.Yes:
            self._start("reset", confirmed=True)

    def _start(self, action, *, confirmed=False):
        if action not in ("discover", "read", "reset"):
            raise ValueError("Unknown battery action")
        if self.busy or (action != "discover" and self.adapter_picker.currentData() is None):
            return
        if action == "reset" and (confirmed is not True or self.profile_picker.currentData() != "bq40z50"):
            return
        self._clear_result()
        self._cancel.clear()
        self._action, self.busy = action, True
        self.progress.waiting()
        self.status.setText(self.words["battery_resetting"] if action == "reset" else (
            self.words["battery_discovering"] if action == "discover" else self.words["battery_reading"].format(percent="…")))
        self._refresh_controls()
        self.busy_changed.emit(True)
        self._thread = QThread(self)
        self._worker = _BatteryWorker(action, self.adapter_picker.currentData(), self.profile_picker.currentData(),
                                      self.journal, self._cancel, self._discover, self._reader, self._resetter)
        self._worker.moveToThread(self._thread)
        self._thread.started.connect(self._worker.run)
        self._worker.completed.connect(self._completed)
        self._worker.failed.connect(self._failed)
        self._worker.progress.connect(self._progress)
        self._worker.finished.connect(self._thread.quit)
        self._worker.finished.connect(self._worker.deleteLater)
        self._thread.finished.connect(self._finished)
        self._thread.start()

    @Slot(int, int, str)
    def _progress(self, done, total, field):
        self.progress.counted(done, total)
        self.status.setText(self.words["battery_reading"].format(percent=f"{100 * done // total}%" if total else "…"))

    @Slot(object)
    def _completed(self, result):
        self.progress.hide()
        if self._action == "discover":
            self.adapter_picker.clear()
            self.adapter_picker.addItem(self.words["battery_select_adapter"], None)
            for adapter in result:
                self.adapter_picker.addItem(adapter.label, adapter)
            self.status.setText(self.words["battery_ready" if result else "battery_no_adapters"])
            return
        if self._action == "reset":
            self.reset_result = copy.deepcopy(result)
            self._render_reset_result()
            return
        self.result = result
        self._render_result()
        self._append_history(result)
        self.status.setText(self.words.get("battery_" + result.get("status", "failed"), self.words["battery_failed"]))

    @Slot(object)
    def _failed(self, error):
        self.progress.hide()
        self._last_error = str(error)
        if self._action == "reset":
            self.reset_result = {"operation": "battery-reset", "status": "unknown", "request_sent": None}
            self._render_reset_result()
        else:
            self.status.setText(f"{self.words['battery_error']}: {error}")

    def _render_reset_result(self):
        result = self.reset_result
        state, sent = result.get("status", "unknown"), result.get("request_sent")
        if state == "unknown" or sent is None:
            key = "uncertain"
        elif sent is True:
            key = "sent"
        elif state == "cancelled":
            key = "cancelled"
        elif state == "blocked":
            key = "locked" if result.get("reason_code") in ("sealed", "access_unknown") else "unsupported"
        else:
            key = "failed"
        self.status.setText(self.words["battery_reset_" + key])

    @Slot()
    def _finished(self):
        thread, self._thread = self._thread, None
        self._worker = None
        self.busy = False
        thread.deleteLater()
        self._refresh_controls()
        self.busy_changed.emit(False)

    def _render_result(self):
        fields = list(self.result.get("measurements", {}).items())
        error_fields = {item.get("field"): item.get("error", "") for item in self.result.get("errors", [])}
        known = {key for key, _ in fields}
        fields.extend((key, {"value": None}) for key in error_fields if key not in known)
        fields.append(("firmware", {"value": self.result.get("firmware_version"), "unit": "", "raw": None}))
        self.table.setRowCount(len(fields))
        for row, (field, entry) in enumerate(fields):
            name = self.words["battery_firmware"] if field == "firmware" else self.words.get("battery_field_" + field, field.replace("_", " "))
            value = entry.get("value")
            rendered = self.words["battery_unknown"] if value is None else (
                self.words["battery_yes" if value else "battery_no"] if isinstance(value, bool) else str(value))
            raw = entry.get("raw")
            values = (name, rendered, str(entry.get("unit") or ""), "" if raw is None else str(raw))
            for column, text in enumerate(values):
                item = QTableWidgetItem(text)
                item.setData(Qt.ItemDataRole.UserRole, field)
                if field in error_fields:
                    item.setToolTip(str(error_fields[field]))
                self.table.setItem(row, column, item)
        analysis = self.result.get("analysis", {})
        for metric, unit in (("capacity_ratio_percent", "%"), ("reported_power_w", "W"), ("reported_cell_spread_mv", "mV")):
            value = analysis.get(metric)
            self.metric_labels[metric].setText("—" if value is None else f"{value:g} {unit}")
        self.metric_labels["reported_cell_spread_mv"].setToolTip(self.words["battery_cell_count"].format(
            valid=analysis.get("valid_cell_count", 0), total=analysis.get("cell_register_count", 0)))
        if "battery_status" not in self.result.get("measurements", {}):
            flags = self.words["battery_unknown"]
        else:
            flags = " · ".join(self.words.get("battery_flag_" + key, key) for key in self.result.get("battery_status_flags", [])) or self.words["battery_no_flags"]
        self.flags.setText(self.words["battery_flags"] + ": " + flags)

    def _append_history(self, result):
        self._history_records.append(copy.deepcopy(result))
        values = self._history_row(result)
        self.history.append(values)
        if len(self._history_records) > 200:
            del self._history_records[0]
            del self.history[0]
            self.history_table.removeRow(0)
        row = self.history_table.rowCount()
        self.history_table.insertRow(row)
        for column, value in enumerate(values):
            self.history_table.setItem(row, column, QTableWidgetItem(value))
        self.history_table.scrollToBottom()

    def _history_row(self, result):
        fields, analysis = result.get("measurements", {}), result.get("analysis", {})
        def measurement(field):
            entry = fields.get(field, {})
            value = entry.get("value")
            return "—" if value is None else f"{value} {entry.get('unit') or ''}".strip()
        values = [str(result.get("observed_at", "—")), measurement("voltage"), measurement("current"), measurement("temperature")]
        for metric, unit in (("capacity_ratio_percent", "%"), ("reported_cell_spread_mv", "mV")):
            value = analysis.get(metric)
            values.append("—" if value is None else f"{value:g} {unit}")
        values.append(self.words.get("battery_" + result.get("status", "failed"), self.words["battery_failed"]))
        return values

    def _render_history(self):
        self.history[:] = [self._history_row(record) for record in self._history_records]
        self.history_table.setRowCount(len(self.history))
        for row, record in enumerate(self.history):
            for column, value in enumerate(record):
                self.history_table.setItem(row, column, QTableWidgetItem(value))
        self.history_table.scrollToBottom()

    def _fit_drawings(self):
        self._drawing_fit_timer.start(0)

    def _fit_drawings_now(self):
        self.pinout_view.fit_image()
        self.connection_view.fit_image()

    def resizeEvent(self, event):
        super().resizeEvent(event)
        if hasattr(self, "_connection_fit_timer"):
            # Only the fixed overview follows resizing; preserve PCB-pinout
            # zoom/pan until the user requests Fit or changes its tab.
            self._connection_fit_timer.start(0)

    def _show_specs(self):
        record = self.spec_picker.currentData()
        self.spec_details.clear()
        self.spec_source.clear()
        if record is None:
            return
        lines = [f"{self.words['battery_nominal_voltage']}: {record['nominal_v']:g} V",
                 f"{self.words['battery_charge_limit']}: {record['max_charge_v']:g} V",
                 f"{self.words['battery_supply_setting']}: {self.words['battery_supply_unverified']}"]
        if record["id"] == "mini-2-bwx161":
            lines.append(self.words["battery_spec_conflict"])
        self.spec_details.setText("\n".join(lines))
        self.spec_source.setText(f'<a style="color:#0f766e" href="{html.escape(record["source_url"], quote=True)}">{html.escape(self.words["battery_source"])}</a>')

    def _show_pinout(self):
        self.pinout_view.scene().clear()
        record = self.pinout_picker.currentData()
        if record is None:
            return
        try:
            path = (self.pinout_root / record["path"]).resolve()
            if not path.is_relative_to(self.pinout_root.resolve()):
                raise ValueError("Invalid pinout path")
            data = path.read_bytes()
            if len(data) != record["size_bytes"] or hashlib.sha256(data).hexdigest() != record["sha256"]:
                raise ValueError("Pinout image integrity check failed")
            image = QPixmap()
            if not image.loadFromData(data, "PNG"):
                raise ValueError("Cannot read pinout PNG")
            item = self.pinout_view.scene().addPixmap(image)
            self.pinout_view.scene().setSceneRect(item.boundingRect())
            self.pinout_view.fit_image()
            self.pinout_note.setText(self.words["battery_pinout_note"])
        except (OSError, ValueError, KeyError) as error:
            self.pinout_note.setText(f"{self.words['battery_error']}: {error}")

    def save_report(self, *, csv=False):
        if self.busy or self.result is None:
            return
        suffix = "csv" if csv else "json"
        path, _ = QFileDialog.getSaveFileName(self, self.words["battery_export_csv" if csv else "battery_export"],
                                             "battery-report." + suffix, f"{suffix.upper()} (*.{suffix})")
        if not path:
            return
        try:
            from drone_service.battery_service import export_battery_report, export_battery_csv
            (export_battery_csv if csv else export_battery_report)(self.result, path)
            self.status.setText(self.words["battery_saved"].format(path=path))
        except (OSError, ValueError) as error:
            self.status.setText(f"{self.words['battery_error']}: {error}")

    def closeEvent(self, event):
        if self.busy:
            event.ignore()
        else:
            super().closeEvent(event)
