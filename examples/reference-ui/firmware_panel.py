"""Embedded model/ARB firmware catalog with explicit download and update actions.

Production loads the connected profile's current Drive folder on page entry.
Flash downloads the selected package before starting the device update.
The host must honor busy_changed and is_busy before closing.
"""
from __future__ import annotations

import json
from pathlib import Path

from drone_service.ui_progress import OperationProgress, style_operation_dialog

from PySide6.QtCore import QObject, QStandardPaths, QThread, Qt, Signal, Slot
from PySide6.QtWidgets import (
    QCheckBox, QComboBox, QDialog, QDoubleSpinBox, QFileDialog, QFormLayout,
    QHBoxLayout, QHeaderView, QLabel, QPlainTextEdit, QPushButton,
    QSpinBox, QTreeWidget, QTreeWidgetItem, QVBoxLayout, QWidget,
)

from drone_service.calibration_firmware import DRIVE_MODELS, drive_media_model, load_catalog, firmware_for_profile
from drone_service.firmware_downloads import fetch_catalog, download_firmware
from drone_service.firmware_runtime import LocalFirmware, flash_catalog_firmware, inspect_local_firmware
from drone_service.firmware_profiles import FIRMWARE_MODELS
from drone_service.live_transport import LibUSBBackend, SerialBackend
from drone_service.profiles import list_profiles, load_profile
from drone_service.service_cli import json_value

DEFAULT_WORDS = {
    "fw_title": "Firmware", "fw_description": "Browse and download firmware for any model. Connect an aircraft to flash a matching package.",
    "fw_all_models": "All aircraft models", "fw_model": "Aircraft model",
    "fw_arb_label": "ARB level", "fw_all_arb": "All ARB levels", "fw_version": "Version",
    "fw_file": "File", "fw_size": "Size", "fw_download": "Download", "fw_flash": "Flash",
    "fw_category": "Category", "fw_gimbal_package": "Gimbal calibration", "fw_system_package": "Standard firmware",
    "fw_arb_unknown": "Unknown", "fw_all_categories": "All categories",
    "fw_empty": "No firmware has been added for this model yet.", "fw_refresh": "Refresh catalog",
    "fw_downloaded": "File verified and saved",
    "fw_local": "Choose firmware from this computer",
    "fw_transfer_phase": "Transferring firmware", "fw_install_phase": "Installing on the aircraft",
    "service_done": "Done",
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
    target = base / record.model_code / record.sha256 / record.filename
    if not target.resolve().is_relative_to(base.resolve()):
        raise ValueError("Firmware cache path leaves the application cache")
    return target


class FlashDialog(QDialog):
    """Explicit connection, model/ARB consent and one ordinary update at a time."""
    def __init__(self, record, words, parent=None):
        super().__init__(parent)
        self.record = record
        self._drive_download = bool(drive_media_model(getattr(record, "download_url", None)))
        self.words = {**DEFAULT_WORDS, **words}
        self.last_result = self.last_error = None
        self._operation = None
        self._remote_context = None
        self._bound_ui = False
        self._succeeded = False
        self.setWindowTitle(self.words["fw_flash"])
        self.resize(800, 640)
        if parent is not None:
            self.setLayoutDirection(parent.layoutDirection())
        layout = QVBoxLayout(self)
        label = QLabel(f"{load_profile(record.profile_id).name} / {record.model_code}\n{record.filename} · {record.version} · ARB {record.arb}")
        label.setTextFormat(Qt.TextFormat.PlainText)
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
        self.progress.setAccessibleName(self.windowTitle())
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
        self.close_button.clicked.connect(self._close_result)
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
        self._bound_ui = bool(detected or self._remote_context is not None)
        if self._bound_ui:
            style_operation_dialog(self, layout, self.flash_button)
            self.inputs.hide()
            self.log_view.hide()
            self.status.setText(self.words["fw_flash"] if self.endpoint_picker.currentData() is not None
                                else self.words.get("service_required", self.words["service_select_endpoint"]))
            self._enabled()

    def _close_result(self):
        if self._succeeded and not self.runner.busy:
            self.accept()
        else:
            self.reject()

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
        self.flash_button.setEnabled(not self.runner.busy and not self._succeeded
                                     and (self._bound_ui or self.confirm.isChecked())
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
            if self._operation == "flash":
                self.progress.counted(0, 100)
            else:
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
        if (self.runner.busy or self._succeeded or not (self._bound_ui or self.confirm.isChecked())
                or not self._remote_valid()):
            return
        endpoint = self.endpoint_picker.currentData()
        if endpoint is None:
            return
        backend, timeout, record = self._backend(), self.timeout.value(), self.record
        self.last_result = self.last_error = None
        self.log_view.clear()
        self._operation = "flash"
        self.log_view.setVisible(not self._bound_ui)
        journal = getattr(self.parent().window(), "journal", None) if self.parent() else None
        context = self._remote_context
        def execute(progress, log):
            operation = journal.begin("firmware-flash", context={"profile_id": record.profile_id}) if journal else None
            try:
                if context is not None:
                    if not context["active"]():
                        raise RuntimeError("Remote USB target is no longer valid")
                    context["guard"]()
                if isinstance(record, LocalFirmware):
                    target = record.path
                    log(str(target))
                elif self._drive_download:
                    progress(0, "drive-download")
                    target = download_firmware(record, _cache_path(record),
                                               progress=lambda pct: progress(pct, "drive-download"))
                    log(self.words["fw_downloaded"] + ": " + str(target))
                else:
                    target = download_firmware(record, _cache_path(record))
                    log(self.words["fw_downloaded"] + ": " + str(target))
                kwargs = {"context_callback": operation.set_context} if operation else {}
                if self._bound_ui:
                    kwargs["require_arb_check"] = True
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
        if message == "drive-download":
            self.progress.counted(30 * percent // 100, 100)
            self.status.setText(f"{self.words['fw_download']} · {percent}%")
        else:
            overall = 30 + 70 * percent // 100 if self._drive_download else percent
            self.progress.counted(min(99, overall), 100)
            self.status.setText(self.words["fw_transfer_phase" if percent < 80 else "fw_install_phase"])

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
            self.progress.counted(100, 100)
            self._succeeded = True
            self.flash_button.hide()
            self.close_button.setText(self.words["service_done"])
        else:
            self.log_view.show()
        self.status.setText(self.words["fw_complete" if ok else "fw_failed"])
        self.log_view.appendPlainText(json.dumps(result, ensure_ascii=False, indent=2, default=json_value))
        self.confirm.setChecked(False)

    @Slot(str, object)
    def _failed(self, message, evidence):
        self.last_error, self.last_result = message, evidence
        self.log_view.show()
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

    def __init__(self, profile_id, words, catalog_path, parent=None, *, local_records=None):
        super().__init__(parent)
        self.profiles = {p.id: p for p in list_profiles() if p.device_kind == "aircraft"}
        self.connected_profile_id = profile_id
        self.profile_id = profile_id
        self.profile = self.profiles[profile_id] if profile_id else None
        self.supports_drive = True
        self._probe_active = False
        self.words = {**DEFAULT_WORDS, **words}
        self.catalog_path = Path(catalog_path)
        self.records = ()
        self.drive_records = ()
        self._modal_active = False
        self.local_records = {} if local_records is None else local_records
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
        self.model_picker = QComboBox()
        self.model_picker.setAccessibleName(self.words["fw_model"])
        self.model_picker.addItem(self.words["fw_all_models"], None)
        for item in sorted(self.profiles.values(), key=lambda p: (p.name.casefold(), p.model_code)):
            self.model_picker.addItem(f"{item.name} / {item.model_code}", item.id)
        self.model_picker.setCurrentIndex(self.model_picker.findData(profile_id) if profile_id else 0)
        layout.addWidget(self.model_picker)
        row = QHBoxLayout()
        row.addWidget(QLabel(self.words["fw_arb_label"]))
        self.arb_picker = QComboBox()
        row.addWidget(self.arb_picker)
        self.category_picker = QComboBox()
        self.category_picker.setAccessibleName(self.words["fw_category"])
        self.category_picker.addItem(self.words["fw_all_categories"], None)
        self.category_picker.addItem(self.words["fw_gimbal_package"], "gimbal_calibration")
        self.category_picker.addItem(self.words["fw_system_package"], "system_firmware")
        row.addWidget(self.category_picker)
        row.addStretch()
        self.local_button = QPushButton(self.words["fw_local"])
        self.local_button.setEnabled(self.profile is not None and self.profile.model_code in FIRMWARE_MODELS)
        row.addWidget(self.local_button)
        self.refresh_button = QPushButton(self.words["fw_refresh"])
        row.addWidget(self.refresh_button)
        layout.addLayout(row)
        self.tree = QTreeWidget()
        self.tree.setRootIsDecorated(False)
        self.tree.setAlternatingRowColors(True)
        self.tree.setHeaderLabels([self.words[key] for key in
                                   ("fw_version", "fw_file", "fw_category", "fw_arb_label", "fw_size", "fw_download", "fw_flash", "fw_model")])
        self.tree.header().moveSection(7, 0)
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
        self.runner.progress.connect(self._download_progress)
        self.refresh_button.clicked.connect(self.refresh)
        self.local_button.clicked.connect(self.choose_local)
        self.arb_picker.currentIndexChanged.connect(self._render)
        self.category_picker.currentIndexChanged.connect(self._render)
        self.model_picker.currentIndexChanged.connect(self._change_model)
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
        self.model_picker.setEnabled(not busy)
        self.local_button.setEnabled(not busy and self.profile is not None and self.profile.model_code in FIRMWARE_MODELS)
        self.refresh_button.setEnabled(not busy)
        self.arb_picker.setEnabled(not busy)
        self.category_picker.setEnabled(not busy)
        self.tree.setEnabled(not busy)
        if busy:
            self.catalog_progress.waiting()
            self.status.setText(self.words["fw_busy"])
        else:
            self.catalog_progress.hide()
        self.busy_changed.emit(busy)

    def _packages(self, arb=None):
        packages = list((*self.records, *self.drive_records))
        online = {(r.profile_id, r.sha256) for r in packages}
        packages.extend(r for key, r in self.local_records.items() if key not in online)
        if self.profile_id:
            return firmware_for_profile(packages, self.profile_id, arb=arb)
        return sorted((r for r in packages if arb is None or r.arb == arb),
                      key=lambda r: (self.profiles[r.profile_id].name.casefold(), r.arb is None, r.arb or 0, r.filename.casefold()))

    def _change_model(self):
        self.profile_id = self.model_picker.currentData()
        self.profile = self.profiles.get(self.profile_id)
        self.drive_records = ()
        self._arb_options()
        self.refresh()

    def _connected(self, record):
        live = getattr(self.window(), "detected", {"profile_id": self.connected_profile_id})
        return bool(live and live.get("profile_id") == record.profile_id == self.connected_profile_id)

    def set_probe_active(self, active):
        self._probe_active = active
        for record, _, button in self.row_buttons:
            if button is not None:
                button.setEnabled(not active and self._connected(record) and record.arb is not None
                                  and record.model_code in FIRMWARE_MODELS)

    def _arb_options(self):
        previous = self.arb_picker.currentData()
        self.arb_picker.blockSignals(True)
        self.arb_picker.clear()
        self.arb_picker.addItem(self.words["fw_all_arb"], None)
        for arb in sorted({r.arb for r in self._packages() if r.arb is not None}):
            self.arb_picker.addItem(str(arb), arb)
        index = self.arb_picker.findData(previous)
        self.arb_picker.setCurrentIndex(max(0, index))
        self.arb_picker.blockSignals(False)
        self._render()

    def _render(self, *_):
        self.tree.clear()
        self.row_buttons.clear()
        records = self._packages(arb=self.arb_picker.currentData())
        for record in records:
            purpose = record.purpose
            if self.category_picker.currentData() not in (None, purpose):
                continue
            category = self.words["fw_gimbal_package" if purpose == "gimbal_calibration" else "fw_system_package"]
            arb = str(record.arb) if record.arb is not None else self.words["fw_arb_unknown"]
            version = "—" if record.version == "unknown" else record.version
            item = QTreeWidgetItem([version, record.filename, category, arb, f"{record.size_bytes:,} B", "", "",
                                    self.profiles[record.profile_id].name])
            item.setData(0, Qt.ItemDataRole.UserRole, record)
            self.tree.addTopLevelItem(item)
            download = QPushButton(self.words["fw_download"])
            download.clicked.connect(lambda _checked=False, r=record: self.download(r))
            self.tree.setItemWidget(item, 5, download)
            if isinstance(record, LocalFirmware):
                item.setToolTip(1, str(record.path))
            flash = None
            if self._connected(record):
                flash = QPushButton(self.words["fw_flash"])
                flash.setEnabled(not self._probe_active and record.arb is not None and record.model_code in FIRMWARE_MODELS)
                flash.clicked.connect(lambda _checked=False, r=record: self.flash(r))
                self.tree.setItemWidget(item, 6, flash)
            self.row_buttons.append((record, download, flash))
        self.tree.setColumnHidden(6, all(button is None for _, _, button in self.row_buttons))
        self.tree.setColumnHidden(7, self.profile_id is not None)
        self.tree.resizeColumnToContents(2)
        self.status.setText(self.words["fw_ready" if self.row_buttons else "fw_empty"])

    def choose_local(self):
        if self.is_busy or self.profile is None or self.profile.model_code not in FIRMWARE_MODELS:
            return
        filename, _ = QFileDialog.getOpenFileName(self, self.words["fw_local"])
        if filename:
            self._operation = "local"
            self.runner.start(lambda _progress, _log: inspect_local_firmware(filename, self.profile_id))

    def refresh(self):
        if self.is_busy:
            return
        self._operation = "refresh"
        self.journal = getattr(self.window(), "journal", None)
        model = self.profile.model_code if self.profile else "all"
        self.runner.start(lambda _progress, _log: self._logged(
            "firmware-catalog-refresh",
            lambda: fetch_catalog(model=model, timeout=90 if model == "all" else 60)))

    @Slot(int, str)
    def _download_progress(self, percent, _message):
        self.catalog_progress.counted(percent, 100)
        self.status.setText(f"{self.words['fw_download']} · {percent}%")

    def download(self, record):
        if self.is_busy or self.profile_id is not None and record.profile_id != self.profile_id:
            return
        path, _ = QFileDialog.getSaveFileName(self, self.words["fw_download"], record.filename)
        if not path:
            return
        self._operation = "download"
        self.journal = getattr(self.window(), "journal", None)
        def execute(progress, _log):
            options = {"progress": lambda pct: progress(pct, "")} if isinstance(record, LocalFirmware) or drive_media_model(record.download_url) else {}
            return self._logged("firmware-download", lambda: download_firmware(record, path, **options))
        self.runner.start(execute)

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
        if (self.is_busy or self._probe_active or not self._connected(record) or record.arb is None
                or self.profile_id not in (None, record.profile_id) or record.model_code not in FIRMWARE_MODELS):
            return
        self._modal_active = True
        self._busy()
        dialog = None
        try:
            dialog = FlashDialog(record, self.words, self)
            if dialog._bound_ui and dialog.flash_button.isEnabled():
                dialog.flash_button.hide()
                dialog.flash()
            dialog.exec()
        finally:
            if dialog is not None:
                dialog.deleteLater()
            self._modal_active = False
            self._busy()

    @Slot(object)
    def _completed(self, result):
        self.last_error = None
        if self._operation == "local":
            self.local_records[(result.profile_id, result.sha256)] = result
            self._arb_options()
            if self.arb_picker.currentData() not in (None, result.arb):
                self.arb_picker.setCurrentIndex(self.arb_picker.findData(result.arb))
        elif self._operation == "refresh":
            self.drive_records = result
            self._arb_options()
        else:
            self.status.setText(self.words["fw_downloaded"] + ": " + str(result))

    @Slot(str, object)
    def _failed(self, message, _evidence):
        if self._operation == "refresh":
            self.drive_records = ()
            self._arb_options()
        self.last_error = message
        self.status.setText(self.words["fw_failed"] + ": " + message)

    def closeEvent(self, event):
        if self.is_busy:
            event.ignore()
            return
        super().closeEvent(event)
