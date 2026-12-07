"""Embedded model/ARB firmware catalog with explicit download and update actions.

Construction reads only the supplied local catalog. Refresh, downloads, endpoint
search and firmware execution require separate user actions. GUI worker threads
are never terminated; the host must honor busy_changed and is_busy before closing.
"""
from __future__ import annotations

import json
from pathlib import Path

from drone_service.ui_progress import OperationProgress

from PySide6.QtCore import QObject, QStandardPaths, QThread, Qt, Signal, Slot
from PySide6.QtWidgets import (
    QCheckBox, QComboBox, QDialog, QDoubleSpinBox, QFileDialog, QFormLayout,
    QHBoxLayout, QHeaderView, QLabel, QPlainTextEdit, QPushButton,
    QSpinBox, QTreeWidget, QTreeWidgetItem, QVBoxLayout, QWidget,
)

from drone_service.calibration_firmware import load_catalog, firmware_for_profile
from drone_service.firmware_downloads import fetch_catalog, download_firmware
from drone_service.firmware_runtime import flash_catalog_firmware
from drone_service.live_transport import LibUSBBackend, SerialBackend
from drone_service.profiles import load_profile
from drone_service.service_cli import json_value

DEFAULT_WORDS = {
    "fw_title": "Calibration firmware", "fw_description": "Select the calibration package for your device model and ARB level.",
    "fw_arb_label": "ARB level", "fw_all_arb": "All ARB levels", "fw_version": "Version",
    "fw_file": "File", "fw_size": "Size", "fw_download": "Download", "fw_flash": "Flash",
    "fw_empty": "No firmware has been added for this model yet.", "fw_refresh": "Refresh catalog",
    "fw_downloaded": "File verified and saved",
    "fw_confirm": "I have confirmed that the device model and ARB level match this package.",
    "fw_ready": "Select a firmware file.", "fw_busy": "A firmware operation is in progress.",
    "fw_complete": "Firmware operation completed", "fw_failed": "Firmware operation failed",
    "service_kind": "Connection", "service_discover": "Discover", "service_endpoint": "Device endpoint",
    "service_select_endpoint": "Select an endpoint", "service_timeout": "Request timeout (seconds)",
    "service_baudrate": "Serial baud rate", "service_close": "Close", "service_no_endpoints": "No endpoints found.",
    "service_discovered": "Discovery completed. Select the exact endpoint.",
}


def _footer(layout):
    label = QLabel('<a href="https://github.com/aytacengin/OSDSS" style="color:#0f766e;text-decoration:none;">coder: aytacengin</a>')
    label.setObjectName("authorLink")
    label.setTextFormat(Qt.TextFormat.RichText)
    label.setOpenExternalLinks(True)
    layout.addWidget(label)


class _Task(QObject):
    completed = Signal(object)
    failed = Signal(str, object)
    progress = Signal(int, str)
    logged = Signal(str)
    finished = Signal()

    def __init__(self, function):
        super().__init__()
        self.function = function

    @Slot()
    def run(self):
        try:
            self.completed.emit(self.function(self.progress.emit, self.logged.emit))
        except Exception as error:
            self.failed.emit(f"{type(error).__name__}: {error}", getattr(error, "result", None))
        finally:
            self.finished.emit()


class _Runner(QObject):
    busy_changed = Signal(bool)
    completed = Signal(object)
    failed = Signal(str, object)
    progress = Signal(int, str)
    logged = Signal(str)

    def __init__(self, parent):
        super().__init__(parent)
        self.busy = False
        self.thread = self.worker = None

    def start(self, function):
        if self.busy:
            return
        self.busy = True
        self.busy_changed.emit(True)
        self.thread = thread = QThread(self)
        self.worker = worker = _Task(function)
        worker.moveToThread(thread)
        thread.started.connect(worker.run)
        worker.completed.connect(self.completed)
        worker.failed.connect(self.failed)
        worker.progress.connect(self.progress)
        worker.logged.connect(self.logged)
        worker.finished.connect(thread.quit)
        worker.finished.connect(worker.deleteLater)
        thread.finished.connect(self._finished)
        thread.finished.connect(thread.deleteLater)
        thread.start()

    @Slot()
    def _finished(self):
        self.thread = self.worker = None
        self.busy = False
        self.busy_changed.emit(False)


def _cache_path(record):
    location = QStandardPaths.writableLocation(QStandardPaths.StandardLocation.CacheLocation)
    if not location:
        raise OSError("No writable application cache location is available")
    base = Path(location).resolve() / "firmware"
    target = base / record.model_code / f"arb-{record.arb}" / record.version / record.filename
    if not target.resolve().is_relative_to(base.resolve()):
        raise ValueError("Firmware cache path leaves the application cache")
    return target


class FlashDialog(QDialog):
    """Explicit connection, model/ARB consent and one ordinary update at a time."""
    def __init__(self, record, words, parent=None):
        super().__init__(parent)
        self.record = record
        self.words = {**DEFAULT_WORDS, **words}
        self.last_result = self.last_error = None
        self._operation = None
        self._remote_context = None
        self.setWindowTitle(self.words["fw_flash"])
        self.resize(800, 640)
        if parent is not None:
            self.setLayoutDirection(parent.layoutDirection())
        layout = QVBoxLayout(self)
        label = QLabel(f"{record.model_code} / ARB {record.arb} / {record.version}\n{record.filename}")
        label.setWordWrap(True)
        layout.addWidget(label)
        self.inputs = QWidget()
        form = QFormLayout(self.inputs)
        self.kind_picker = QComboBox()
        self.kind_picker.addItem("Serial / COM", "serial")
        self.kind_picker.addItem("LibUSB", "libusb")
        form.addRow(self.words["service_kind"], self.kind_picker)
        self.baudrate = QSpinBox()
        self.baudrate.setRange(1, 4000000)
        self.baudrate.setValue(115200)
        form.addRow(self.words["service_baudrate"], self.baudrate)
        self.timeout = QDoubleSpinBox()
        self.timeout.setRange(0.1, 60)
        self.timeout.setValue(2.0)
        form.addRow(self.words["service_timeout"], self.timeout)
        self.endpoint_picker = QComboBox()
        self.discover_button = QPushButton(self.words["service_discover"])
        row = QHBoxLayout()
        row.addWidget(self.endpoint_picker, 1)
        row.addWidget(self.discover_button)
        form.addRow(self.words["service_endpoint"], row)
        self.confirm = QCheckBox(self.words["fw_confirm"])
        form.addRow(self.confirm)
        layout.addWidget(self.inputs)
        self.status = QLabel(self.words["fw_ready"])
        self.status.setWordWrap(True)
        layout.addWidget(self.status)
        self.progress = OperationProgress()
        self.progress.setRange(0, 100)
        self.progress.setValue(0)
        layout.addWidget(self.progress)
        self.log_view = QPlainTextEdit()
        self.log_view.setReadOnly(True)
        self.log_view.setLayoutDirection(Qt.LayoutDirection.LeftToRight)
        layout.addWidget(self.log_view, 1)
        row = QHBoxLayout()
        row.addStretch()
        self.flash_button = QPushButton(self.words["fw_flash"])
        self.flash_button.setAutoDefault(False)
        self.close_button = QPushButton(self.words["service_close"])
        row.addWidget(self.flash_button)
        row.addWidget(self.close_button)
        layout.addLayout(row)
        _footer(layout)
        self.runner = _Runner(self)
        self.runner.busy_changed.connect(self._busy)
        self.runner.completed.connect(self._completed)
        self.runner.failed.connect(self._failed)
        self.runner.progress.connect(self._progress)
        self.runner.logged.connect(self.log_view.appendPlainText)
        self.kind_picker.currentIndexChanged.connect(self._clear_endpoints)
        self.baudrate.valueChanged.connect(self._clear_endpoints)
        self.endpoint_picker.currentIndexChanged.connect(self._endpoint_changed)
        self.confirm.toggled.connect(self._enabled)
        self.discover_button.clicked.connect(self.discover)
        self.flash_button.clicked.connect(self.flash)
        self.close_button.clicked.connect(self.reject)
        self._clear_endpoints()
        detected = getattr(parent.window(), "detected", None) if parent is not None else None
        if detected and detected.get("profile_id") == record.profile_id:
            endpoint = detected["endpoint"]
            self.kind_picker.setCurrentIndex(self.kind_picker.findData(endpoint.kind))
            self.baudrate.setValue(detected.get("baudrate", 115200))
            self._clear_endpoints()
            self.endpoint_picker.addItem(endpoint.locator, endpoint)
            self.endpoint_picker.setCurrentIndex(1)
        owner = parent.window() if parent is not None else None
        context_provider = getattr(owner, "remote_operation_context", None)
        if callable(context_provider):
            context = context_provider()
            if context is not None:
                if context.get("profile_id") != record.profile_id:
                    context = {**context, "endpoint": None}
                self.bind_remote_endpoint(context)
                invalidated = getattr(owner, "remote_binding_invalidated", None)
                if invalidated is not None:
                    invalidated.connect(self.invalidate_remote_binding)

    def _backend(self):
        return SerialBackend(baudrate=self.baudrate.value()) if self.kind_picker.currentData() == "serial" else LibUSBBackend()

    def _clear_endpoints(self, *_):
        if self._remote_context is not None:
            return
        self.endpoint_picker.clear()
        self.endpoint_picker.addItem(self.words["service_select_endpoint"], None)
        self.baudrate.setEnabled(self.kind_picker.currentData() == "serial")
        self._endpoint_changed()

    def _endpoint_changed(self, *_):
        self.confirm.setChecked(False)
        self._enabled()

    def _enabled(self, *_):
        self.flash_button.setEnabled(not self.runner.busy and self.confirm.isChecked()
                                     and self.endpoint_picker.currentData() is not None
                                     and self._remote_valid())

    def _remote_valid(self):
        context = self._remote_context
        if context is None:
            return True
        endpoint = context["endpoint"]
        return bool(endpoint is not None and context["active"]()
                    and self.endpoint_picker.currentData() == endpoint
                    and self.kind_picker.currentData() == endpoint.kind
                    and self.baudrate.value() == context["baudrate"])

    def bind_remote_endpoint(self, context):
        if self.runner.busy:
            raise RuntimeError("Cannot replace a running firmware target")
        endpoint = context["endpoint"]
        if endpoint is not None:
            self.kind_picker.setCurrentIndex(self.kind_picker.findData(endpoint.kind))
            self.baudrate.setValue(context["baudrate"])
            self._clear_endpoints()
            self.endpoint_picker.addItem(endpoint.locator, endpoint)
            self.endpoint_picker.setCurrentIndex(1)
        else:
            self._clear_endpoints()
        self._remote_context = context
        for control in (self.kind_picker, self.baudrate, self.endpoint_picker, self.discover_button):
            control.setEnabled(False)
        self._enabled()

    def invalidate_remote_binding(self):
        if self._remote_context is not None:
            self.confirm.setChecked(False)
            self.flash_button.setEnabled(False)
            if not self.runner.busy:
                self.status.setText(self.words["service_required"])

    def _busy(self, busy):
        self.inputs.setEnabled(not busy)
        self.close_button.setEnabled(not busy)
        if busy:
            self.progress.waiting()
            self.status.setText(self.words["fw_busy"])
        elif self._operation == "discover":
            self.progress.hide()
        self._enabled()

    def discover(self):
        if self.runner.busy or self._remote_context is not None:
            return
        self._clear_endpoints()
        backend = self._backend()
        self._operation = "discover"
        journal = getattr(self.parent().window(), "journal", None) if self.parent() else None
        profile_id = self.record.profile_id

        def execute(_progress, _log):
            # Enumeration has not identified an aircraft or read its firmware.
            # Do not attach a previous connection's firmware to this operation.
            operation = journal.begin("firmware-devices", context={"profile_id": profile_id}) if journal else None
            try:
                endpoints = backend.discover()
                if operation:
                    operation.finish()
                return endpoints
            except Exception as error:
                if operation:
                    operation.finish(error=error)
                raise

        self.runner.start(execute)

    def flash(self):
        if self.runner.busy or not self.confirm.isChecked() or not self._remote_valid():
            return
        endpoint = self.endpoint_picker.currentData()
        if endpoint is None:
            return
        backend, timeout, record = self._backend(), self.timeout.value(), self.record
        self.last_result = self.last_error = None
        self.log_view.clear()
        self._operation = "flash"
        self.progress.waiting()
        journal = getattr(self.parent().window(), "journal", None) if self.parent() else None
        context = self._remote_context
        def execute(progress, log):
            operation = journal.begin("firmware-flash", context={"profile_id": record.profile_id}) if journal else None
            try:
                if context is not None:
                    if not context["active"]():
                        raise RuntimeError("Remote USB target is no longer valid")
                    context["guard"]()
                target = download_firmware(record, _cache_path(record))
                log(self.words["fw_downloaded"] + ": " + str(target))
                kwargs = {"context_callback": operation.set_context} if operation else {}
                if context is not None:
                    if not context["active"]():
                        raise RuntimeError("Remote USB session ended while preparing firmware")
                    context["guard"]()
                result = flash_catalog_firmware(record, target, backend=backend, endpoint=endpoint,
                                                confirm_model_arb=True, timeout=timeout,
                                                progress=progress, log=log, **kwargs)
                if operation:
                    operation.finish(result)
                return result
            except Exception as error:
                if operation:
                    operation.finish(error=error)
                raise
        self.runner.start(execute)

    @Slot(int, str)
    def _progress(self, percent, message):
        self.progress.counted(percent, 100, percent=True)
        self.status.setText(message)

    @Slot(object)
    def _completed(self, result):
        if self._operation == "discover":
            for endpoint in result:
                self.endpoint_picker.addItem(f"{endpoint.locator} / {endpoint.topology}", endpoint)
            self.status.setText(self.words["service_discovered" if result else "service_no_endpoints"])
            return
        self.last_result = result
        self.progress.setRange(0, 100)
        ok = bool(isinstance(result, dict) and isinstance(result.get("result"), dict)
                  and result["result"].get("ok"))
        if ok:
            self.progress.counted(100, 100, percent=True)
        else:
            self.progress.hide()
        self.status.setText(self.words["fw_complete" if ok else "fw_failed"])
        self.log_view.appendPlainText(json.dumps(result, ensure_ascii=False, indent=2, default=json_value))
        self.confirm.setChecked(False)

    @Slot(str, object)
    def _failed(self, message, evidence):
        self.last_error, self.last_result = message, evidence
        self.progress.hide()
        self.status.setText(self.words["fw_failed"])
        self.log_view.appendPlainText(message)
        if evidence is not None:
            self.log_view.appendPlainText(json.dumps(evidence, ensure_ascii=False, indent=2, default=json_value))
        self.confirm.setChecked(False)

    def reject(self):
        if self.runner.busy:
            self.status.setText(self.words["fw_busy"])
            return
        super().reject()

    def closeEvent(self, event):
        if self.runner.busy:
            event.ignore()
            return
        super().closeEvent(event)


class FirmwarePanel(QWidget):
    busy_changed = Signal(bool)

    def __init__(self, profile_id, words, catalog_path, parent=None):
        super().__init__(parent)
        self.profile = load_profile(profile_id)
        self.profile_id = self.profile.id
        self.words = {**DEFAULT_WORDS, **words}
        self.catalog_path = Path(catalog_path)
        self.records = ()
        self._modal_active = False
        self._operation = None
        self.last_error = None
        self.row_buttons = []
        layout = QVBoxLayout(self)
        title = QLabel(self.words["fw_title"])
        title.setObjectName("sectionTitle")
        layout.addWidget(title)
        description = QLabel(self.words["fw_description"])
        description.setWordWrap(True)
        layout.addWidget(description)
        layout.addWidget(QLabel(f"{self.profile.name} / {self.profile.model_code}"))
        row = QHBoxLayout()
        row.addWidget(QLabel(self.words["fw_arb_label"]))
        self.arb_picker = QComboBox()
        row.addWidget(self.arb_picker)
        row.addStretch()
        self.refresh_button = QPushButton(self.words["fw_refresh"])
        row.addWidget(self.refresh_button)
        layout.addLayout(row)
        self.tree = QTreeWidget()
        self.tree.setRootIsDecorated(False)
        self.tree.setAlternatingRowColors(True)
        self.tree.setHeaderLabels([self.words[key] for key in
                                   ("fw_version", "fw_file", "fw_size", "fw_arb_label", "fw_download", "fw_flash")])
        self.tree.header().setSectionResizeMode(1, QHeaderView.ResizeMode.Stretch)
        layout.addWidget(self.tree, 1)
        self.status = QLabel(self.words["fw_ready"])
        self.status.setWordWrap(True)
        layout.addWidget(self.status)
        self.catalog_progress = OperationProgress()
        layout.addWidget(self.catalog_progress)
        _footer(layout)
        self.runner = _Runner(self)
        self.runner.busy_changed.connect(self._busy)
        self.runner.completed.connect(self._completed)
        self.runner.failed.connect(self._failed)
        self.refresh_button.clicked.connect(self.refresh)
        self.arb_picker.currentIndexChanged.connect(self._render)
        if self.catalog_path.is_file():
            try:
                self.records = load_catalog(self.catalog_path)
            except (OSError, ValueError) as error:
                self.last_error = str(error)
        self._arb_options()
        if self.last_error:
            self.status.setText(self.words["fw_failed"] + ": " + self.last_error)

    @property
    def is_busy(self):
        return self.runner.busy or self._modal_active

    def _busy(self, _busy=None):
        busy = self.is_busy
        self.refresh_button.setEnabled(not busy)
        self.arb_picker.setEnabled(not busy)
        self.tree.setEnabled(not busy)
        if busy:
            self.catalog_progress.waiting()
            self.status.setText(self.words["fw_busy"])
        else:
            self.catalog_progress.hide()
        self.busy_changed.emit(busy)

    def _arb_options(self):
        previous = self.arb_picker.currentData()
        self.arb_picker.blockSignals(True)
        self.arb_picker.clear()
        self.arb_picker.addItem(self.words["fw_all_arb"], None)
        for arb in sorted({r.arb for r in firmware_for_profile(self.records, self.profile_id)}):
            self.arb_picker.addItem(str(arb), arb)
        index = self.arb_picker.findData(previous)
        self.arb_picker.setCurrentIndex(max(0, index))
        self.arb_picker.blockSignals(False)
        self._render()

    def _render(self, *_):
        self.tree.clear()
        self.row_buttons.clear()
        records = firmware_for_profile(self.records, self.profile_id, arb=self.arb_picker.currentData())
        for record in records:
            item = QTreeWidgetItem([record.version, record.filename, f"{record.size_bytes:,} B", str(record.arb), "", ""])
            item.setData(0, Qt.ItemDataRole.UserRole, record)
            self.tree.addTopLevelItem(item)
            download = QPushButton(self.words["fw_download"])
            flash = QPushButton(self.words["fw_flash"])
            flash.setEnabled(self.profile.model_code in {"WM231", "WM232", "WM162", "WA140"})
            download.clicked.connect(lambda _checked=False, r=record: self.download(r))
            flash.clicked.connect(lambda _checked=False, r=record: self.flash(r))
            self.tree.setItemWidget(item, 4, download)
            self.tree.setItemWidget(item, 5, flash)
            self.row_buttons.append((record, download, flash))
        self.status.setText(self.words["fw_ready" if records else "fw_empty"])

    def refresh(self):
        if self.is_busy:
            return
        self._operation = "refresh"
        self.journal = getattr(self.window(), "journal", None)
        self.runner.start(lambda _progress, _log: self._logged("firmware-catalog-refresh", fetch_catalog))

    def download(self, record):
        if self.is_busy or record.profile_id != self.profile_id:
            return
        path, _ = QFileDialog.getSaveFileName(self, self.words["fw_download"], record.filename)
        if not path:
            return
        self._operation = "download"
        self.journal = getattr(self.window(), "journal", None)
        self.runner.start(lambda _progress, _log: self._logged("firmware-download", lambda: download_firmware(record, path)))

    def _logged(self, name, function):
        journal = self.journal
        operation = journal.begin(name, context={"profile_id": self.profile_id}) if journal else None
        try:
            result = function()
            if operation:
                operation.finish()
            return result
        except Exception as error:
            if operation:
                operation.finish(error=error)
            raise

    def flash(self, record):
        if self.is_busy or record.profile_id != self.profile_id:
            return
        self._modal_active = True
        self._busy()
        dialog = None
        try:
            dialog = FlashDialog(record, self.words, self)
            dialog.exec()
        finally:
            if dialog is not None:
                dialog.deleteLater()
            self._modal_active = False
            self._busy()

    @Slot(object)
    def _completed(self, result):
        self.last_error = None
        if self._operation == "refresh":
            self.records = result
            self._arb_options()
        else:
            self.status.setText(self.words["fw_downloaded"] + ": " + str(result))

    @Slot(str, object)
    def _failed(self, message, _evidence):
        self.last_error = message
        self.status.setText(self.words["fw_failed"] + ": " + message)

    def closeEvent(self, event):
        if self.is_busy:
            event.ignore()
            return
        super().closeEvent(event)
