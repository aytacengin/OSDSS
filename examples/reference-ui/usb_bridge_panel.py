"""Shared native customer/technician UI for explicit USB Bridge sessions."""
from __future__ import annotations

import json
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import re
import sys
import time

from drone_service.ui_progress import OperationProgress

from PySide6.QtCore import Qt, QThread, QTimer, QUrl, Signal
from PySide6.QtGui import QDesktopServices
from PySide6.QtWidgets import (
    QApplication, QComboBox, QDialog, QFrame, QHBoxLayout, QLabel, QLineEdit,
    QMessageBox, QPushButton, QScrollArea, QSizePolicy, QStackedWidget, QVBoxLayout, QWidget,
)

from drone_service.usb_bridge import UsbBridgeClient, UsbBridgeError
from drone_service.usb_bridge_codes import is_short_code
from drone_service.usb_bridge_setup import SETUP_PORT_BUSY, client_support_ready, support_restart_required
from drone_service.application_updates import customer_package_url

HERE = Path(sys._MEIPASS) / "reference-ui" if getattr(sys, "frozen", False) else Path(__file__).resolve().parent
STRINGS = json.loads((HERE / "usb_bridge_strings.json").read_text(encoding="utf-8"))
REPOSITORY = "https://github.com/aytacengin/OSDSS"
LANGUAGES = {"en": "English", "tr": "Türkçe", "zh": "简体中文", "hi": "हिन्दी", "ar": "العربية",
             "de": "Deutsch", "fr": "Français", "it": "Italiano", "ru": "Русский",
             "sw": "Kiswahili", "th": "ไทย", "zh_tw": "繁體中文"}
STYLE = """
QWidget { font-family:'Segoe UI'; font-size:12px; color:#24383f; }
QWidget#usbBridge { background:#f0f3f5; }
QFrame#bridgeCard { background:#ffffff; border:1px solid #d8e2e5; border-radius:10px; }
QLabel { background:transparent; border:none; }
QLabel#bridgeTitle { font-size:20px; font-weight:700; color:#174b49; }
QLabel#bridgeHeading { font-size:13px; font-weight:650; }
QLabel#bridgeMuted { color:#63777e; font-size:11px; }
QLabel#bridgePairCode { color:#0c7167; font-family:Consolas; font-size:24px; font-weight:600; }
QLabel#bridgeStatus { color:#0b6d62; background:#e4f1ed; border:1px solid #c8e1d9; border-radius:7px; padding:9px; }
QPushButton { background:#ffffff; border:1px solid #c5d5da; border-radius:6px; padding:7px 12px; font-weight:600; }
QPushButton:hover { background:#edf6f3; border-color:#7caea5; }
QPushButton#bridgePrimary { color:white; background:#0f8074; border-color:#0f8074; }
QPushButton#bridgePrimary:hover { background:#096b61; }
QPushButton:disabled, QPushButton#bridgePrimary:disabled { color:#78878d; background:#f0f3f4; border-color:#e0e7e9; }
QLineEdit, QComboBox { background:#f9fbfc; border:1px solid #c9d8dc; border-radius:6px; padding:7px; min-height:18px; }
QLineEdit:focus, QComboBox:focus { border-color:#0f8074; }
QComboBox::drop-down { width:24px; border:none; }
QComboBox QAbstractItemView { background:white; color:#24383f; selection-background-color:#dfefea; }
QScrollArea { background:transparent; border:none; }
QScrollArea > QWidget > QWidget { background:transparent; }
QScrollBar:vertical { width:7px; background:#edf2f3; }
QScrollBar::handle:vertical { background:#bacbd0; border-radius:3px; min-height:24px; }
QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical { height:0; }
"""


class _Worker(QThread):
    result = Signal(object)
    failed = Signal(object)

    def __init__(self, operation, parent):
        super().__init__(parent)
        self.operation = operation

    def run(self):
        try:
            self.result.emit(self.operation())
        except Exception as error:
            self.failed.emit(error)


class UsbBridgePanel(QWidget):
    busy_changed = Signal(bool)
    attached = Signal()
    device_attached = Signal()
    session_ended = Signal()
    action_recorded = Signal(str, str)
    shutdown_finished = Signal(bool)
    customer_mode_requested = Signal()
    remote_session_started = Signal()
    remote_attachment_changed = Signal(object)
    remote_attachment_lost = Signal()

    def __init__(self, role="customer", language="tr", parent=None, client=None, offline=False):
        super().__init__(parent)
        if role not in ("customer", "technician"):
            raise ValueError("USB Bridge role must be customer or technician")
        self.role = role
        self.language = language if language in STRINGS else "en"
        self.offline = offline
        self.client = client if client is not None else (None if offline else UsbBridgeClient())
        self.busy = False
        self.active = False
        self._worker = None
        self._tunnel = None
        self._request_id = None
        self._server = None
        self._closing = False
        self._shutdown_waiting = False
        self._shutdown_result = None
        self._shutdown_callbacks = []
        self._seen_attached = set()
        self._target_device = None
        self._published_attachment = None
        self._next_action = None
        self._generation = 0
        self._wizard_step = 0
        self._selected_drone = None
        self._approved_fingerprint = None
        self._wizard_shared = False
        self._wizard_connected = False
        self._preparing_install = False
        self._setup_restart_pending = False
        self._driver_ready = False
        self._code_future = None
        self._support_install = None
        self._support_action = "usb_bridge_setup"
        self._multiple_devices = False
        self._bindings = []
        self._status_key = "idle"
        self._package_feedback_key = None
        self._customer_package_url = None
        # Only the technician distributes customer.exe. The standalone customer
        # embeds its resources and must not require a sidecar build manifest.
        if self.role == "technician":
            try:
                self._customer_package_url = customer_package_url(Path(sys.executable).parent
                                                                  if getattr(sys, "frozen", False) else None)
            except ValueError:
                self._package_feedback_key = "customer_package_unavailable"
        self.setObjectName("usbBridge")
        self.setStyleSheet(STYLE)
        self.progress = OperationProgress(self)
        self._build()
        self.timer = QTimer(self)
        self.timer.setInterval(2000)
        self.timer.timeout.connect(self._poll)
        self._translate()
        self._enable_actions()
        if not offline and self.role == "technician":
            QTimer.singleShot(0, self.refresh)

    def text(self, key):
        return STRINGS[self.language].get(key, STRINGS["en"].get(key, key))

    def _label(self, key, object_name=None, wrap=True):
        label = QLabel()
        label.setWordWrap(wrap)
        label.setTextFormat(Qt.TextFormat.PlainText)
        if object_name:
            label.setObjectName(object_name)
        self._bindings.append((label, key))
        return label

    def _button(self, key, slot, primary=False):
        button = QPushButton()
        if primary:
            button.setObjectName("bridgePrimary")
        button.clicked.connect(slot)
        self._bindings.append((button, key))
        return button

    @staticmethod
    def _card():
        frame = QFrame()
        frame.setObjectName("bridgeCard")
        layout = QVBoxLayout(frame)
        layout.setContentsMargins(16, 14, 16, 14)
        layout.setSpacing(10)
        return frame, layout

    def _build(self):
        if self.role == "customer":
            self._build_customer()
            return
        outer = QVBoxLayout(self)
        outer.setContentsMargins(18, 16, 18, 12)
        outer.setSpacing(12)
        outer.addWidget(self._label("customer_title" if self.role == "customer" else "title", "bridgeTitle"))
        outer.addWidget(self._label("customer_intro" if self.role == "customer" else "technician_intro", "bridgeMuted"))
        self.status_label = self._label("idle", "bridgeStatus")
        self.status_label.setMinimumHeight(38)
        outer.addWidget(self.status_label)
        outer.addWidget(self.progress)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        body = QWidget()
        content = QVBoxLayout(body)
        content.setContentsMargins(0, 0, 0, 0)
        content.setSpacing(12)
        setup_card, setup = self._card()
        self.setup_note = self._label("setup_note", "bridgeMuted")
        setup.addWidget(self.setup_note)
        row = QHBoxLayout()
        self.setup_button = self._button("setup", self.install_support)
        self.refresh_button = self._button("refresh", self.refresh)
        row.addWidget(self.setup_button)
        row.addWidget(self.refresh_button)
        self.customer_mode_button = self._button("customer_mode", self.customer_mode_requested.emit)
        row.addWidget(self.customer_mode_button)
        row.addStretch()
        setup.addLayout(row)
        setup.addWidget(self._label("customer_package_note", "bridgeMuted"))
        package_row = QHBoxLayout()
        self.customer_package_download_button = self._button("customer_package_download", self.open_customer_package)
        self.customer_package_copy_button = self._button("customer_package_copy_link", self.copy_customer_package_link)
        package_row.addWidget(self.customer_package_download_button)
        package_row.addWidget(self.customer_package_copy_button)
        package_row.addStretch()
        setup.addLayout(package_row)
        self.customer_package_feedback = QLabel()
        self.customer_package_feedback.setObjectName("bridgeMuted")
        self.customer_package_feedback.setTextFormat(Qt.TextFormat.PlainText)
        self.customer_package_feedback.setWordWrap(True)
        setup.addWidget(self.customer_package_feedback)
        content.addWidget(setup_card)

        connection_card, connection = self._card()
        connection.addWidget(self._label("code", "bridgeHeading"))
        self.code_edit = QLineEdit()
        self.code_edit.setMaxLength(1024)
        self.code_edit.setReadOnly(self.role == "customer")
        self.code_edit.setLayoutDirection(Qt.LayoutDirection.LeftToRight)
        self.code_edit.textChanged.connect(self._enable_actions)
        connection.addWidget(self.code_edit)
        row = QHBoxLayout()
        self.code_button = self._button("create_code" if self.role == "customer" else "connect",
                                        self.create_code if self.role == "customer" else self.connect_code, True)
        row.addWidget(self.code_button)
        self.copy_button = self._button("copy", self.copy_code)
        self.copy_button.setVisible(self.role == "customer")
        row.addWidget(self.copy_button)
        row.addStretch()
        self.stop_button = self._button("stop", self.shutdown)
        row.addWidget(self.stop_button)
        connection.addLayout(row)
        content.addWidget(connection_card)

        pairing_card, pairing = self._card()
        pairing.addWidget(self._label("pairing", "bridgeHeading"))
        self.request_combo = QComboBox()
        self.request_combo.setMinimumContentsLength(18)
        self.request_combo.setSizeAdjustPolicy(QComboBox.SizeAdjustPolicy.AdjustToMinimumContentsLengthWithIcon)
        self.request_combo.currentIndexChanged.connect(self._selected_request)
        self.request_combo.setVisible(self.role == "customer")
        pairing.addWidget(self.request_combo)
        self.pair_code = QLabel("— — —")
        self.pair_code.setObjectName("bridgePairCode")
        self.pair_code.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.pair_code.setTextFormat(Qt.TextFormat.PlainText)
        self.pair_code.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse)
        pairing.addWidget(self.pair_code)
        pairing.addWidget(self._label("pairing_note", "bridgeMuted"))
        row = QHBoxLayout()
        self.approve_button = self._button("approve", lambda: self.answer_request(True), True)
        self.reject_button = self._button("reject", lambda: self.answer_request(False))
        self.approve_button.setVisible(self.role == "customer")
        self.reject_button.setVisible(self.role == "customer")
        row.addWidget(self.approve_button)
        row.addWidget(self.reject_button)
        row.addStretch()
        pairing.addLayout(row)
        content.addWidget(pairing_card)

        device_card, device_layout = self._card()
        device_layout.addWidget(self._label("devices", "bridgeHeading"))
        self.device_combo = QComboBox()
        self.device_combo.setSizeAdjustPolicy(QComboBox.SizeAdjustPolicy.AdjustToMinimumContentsLengthWithIcon)
        self.device_combo.setMinimumContentsLength(18)
        self.device_combo.currentIndexChanged.connect(self._enable_actions)
        device_layout.addWidget(self.device_combo)
        self.peer_label = self._label("technician", "bridgeMuted")
        self.peer_label.setVisible(self.role == "customer")
        device_layout.addWidget(self.peer_label)
        self.peer_combo = QComboBox()
        self.peer_combo.currentIndexChanged.connect(self._enable_actions)
        self.peer_combo.setVisible(self.role == "customer")
        device_layout.addWidget(self.peer_combo)
        self.share_button = self._button("share" if self.role == "customer" else "attach",
                                        self.share_device if self.role == "customer" else self.attach_device, True)
        device_layout.addWidget(self.share_button)
        content.addWidget(device_card)
        content.addStretch()
        scroll.setWidget(body)
        outer.addWidget(scroll, 1)
        outer.addWidget(self._label("notice", "bridgeMuted"))
        footer_row = QHBoxLayout()
        self.footer = QLabel(f'<a href="{REPOSITORY}" style="color:#0f766e;">coder: aytacengin</a>')
        self.footer.setOpenExternalLinks(True)
        self.footer.setTextInteractionFlags(Qt.TextInteractionFlag.TextBrowserInteraction)
        footer_row.addWidget(self.footer)
        footer_row.addStretch()
        footer_row.addWidget(QLabel("OSDSS / USB Nexus"))
        outer.addLayout(footer_row)
        self._fill_combo(self.request_combo, [], "no_requests", "id", lambda r: "")
        self._fill_combo(self.device_combo, [], "no_devices", "id", lambda r: "")
        self._fill_combo(self.peer_combo, [], "no_peers", "fingerprint", lambda r: "")

    def _build_customer(self):
        outer = QVBoxLayout(self)
        outer.setContentsMargins(22, 14, 22, 14)
        outer.setSpacing(10)
        brand = QLabel("OSDSS")
        brand.setObjectName("bridgeTitle")
        outer.addWidget(brand)
        full_name = QLabel("Open Source Drone Service Software")
        full_name.setObjectName("bridgeMuted")
        outer.addWidget(full_name)
        self.step_label = QLabel()
        self.step_label.setObjectName("bridgeMuted")
        outer.addWidget(self.step_label)
        self.status_label = QLabel()
        self.status_label.setObjectName("bridgeMuted")
        self.status_label.setWordWrap(True)
        self.status_label.setTextFormat(Qt.TextFormat.PlainText)
        self.pages = QStackedWidget()
        outer.addWidget(self.pages, 1)

        page, layout = self._card()
        symbol = QLabel("USB")
        symbol.setAlignment(Qt.AlignmentFlag.AlignCenter)
        symbol.setStyleSheet("font-size:26px; font-weight:700; color:#0f8074; padding:14px; background:#e4f2ee; border-radius:12px;")
        layout.addWidget(symbol)
        layout.addWidget(self._label("wizard_title", "bridgeHeading"))
        self.early_code = QLineEdit()
        self.early_code.setReadOnly(True)
        self.early_code.setLayoutDirection(Qt.LayoutDirection.LeftToRight)
        self.early_code.setAccessibleName(self.text("code"))
        self.early_code.hide()
        layout.addWidget(self.early_code)
        layout.addWidget(self._label("wizard_prepare_intro", "bridgeMuted"))
        self.selection_note = self._label("wizard_select", "bridgeMuted")
        layout.addWidget(self.selection_note)
        self.device_combo = QComboBox()
        self.device_combo.setSizeAdjustPolicy(QComboBox.SizeAdjustPolicy.AdjustToMinimumContentsLengthWithIcon)
        self.device_combo.setMinimumContentsLength(12)
        self.device_combo.currentIndexChanged.connect(self._enable_actions)
        layout.addWidget(self.device_combo)
        self.device_refresh_button = self._button("refresh", self.refresh_customer_devices)
        layout.addWidget(self.device_refresh_button)
        layout.addStretch()
        self.prepare_button = self._button("wizard_prepare", self.prepare_customer, True)
        layout.addWidget(self.prepare_button)
        self.pages.addWidget(page)

        page, layout = self._card()
        layout.addWidget(self._label("wizard_send_title", "bridgeHeading"))
        layout.addWidget(self._label("wizard_send_intro", "bridgeMuted"))
        self.code_edit = QLineEdit()
        self.code_edit.setReadOnly(True)
        self.code_edit.setMaxLength(1024)
        self.code_edit.setLayoutDirection(Qt.LayoutDirection.LeftToRight)
        layout.addWidget(self.code_edit)
        self.copy_button = self._button("copy", self.copy_code, True)
        layout.addWidget(self.copy_button)
        layout.addStretch()
        layout.addWidget(self._label("wizard_wait_request", "bridgeMuted"))
        self.code_button = self._button("wizard_retry", self.create_code)
        layout.addWidget(self.code_button)
        self.pages.addWidget(page)

        page, layout = self._card()
        layout.addWidget(self._label("wizard_approve_title", "bridgeHeading"))
        self.request_combo = QComboBox()
        self.request_combo.currentIndexChanged.connect(self._selected_request)
        layout.addWidget(self.request_combo)
        self.technician_name = QLabel()
        self.technician_name.setTextFormat(Qt.TextFormat.PlainText)
        self.technician_name.setWordWrap(True)
        layout.addWidget(self.technician_name)
        self.pair_code = QLabel("— — —")
        self.pair_code.setObjectName("bridgePairCode")
        self.pair_code.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.pair_code.setTextFormat(Qt.TextFormat.PlainText)
        layout.addWidget(self.pair_code)
        layout.addWidget(self._label("pairing_note", "bridgeMuted"))
        layout.addStretch()
        self.approve_button = self._button("wizard_approve", self.approve_and_share, True)
        layout.addWidget(self.approve_button)
        self.reject_button = self._button("reject", lambda: self.answer_request(False))
        layout.addWidget(self.reject_button)
        self.pages.addWidget(page)

        page, layout = self._card()
        self.connected_symbol = QLabel("USB")
        self.connected_symbol.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.connected_symbol.setStyleSheet("font-size:26px; font-weight:700; color:#0f8074; padding:14px;")
        layout.addWidget(self.connected_symbol)
        self.connected_heading = self._label("wizard_wait_title", "bridgeHeading")
        layout.addWidget(self.connected_heading)
        self.connected_intro = self._label("wizard_wait_intro", "bridgeMuted")
        layout.addWidget(self.connected_intro)
        self.selected_name = QLabel()
        self.selected_name.setWordWrap(True)
        self.selected_name.setTextFormat(Qt.TextFormat.PlainText)
        layout.addWidget(self.selected_name)
        layout.addStretch()
        self.finish_button = self._button("wizard_end", self.shutdown, True)
        layout.addWidget(self.finish_button)
        self.pages.addWidget(page)

        outer.addWidget(self.status_label)
        outer.addWidget(self.progress)
        controls = QHBoxLayout()
        self.back_button = self._button("wizard_back", self._wizard_back)
        controls.addWidget(self.back_button)
        controls.addStretch()
        self.stop_button = self._button("wizard_end", self.shutdown)
        controls.addWidget(self.stop_button)
        outer.addLayout(controls)
        outer.addWidget(self._label("wizard_notice", "bridgeMuted"))
        self.footer = QLabel(f'<a href="{REPOSITORY}" style="color:#0f766e;">coder: aytacengin</a>')
        self.footer.setOpenExternalLinks(True)
        outer.addWidget(self.footer)
        # These controls retain the shared panel interface but are not part of
        # the customer flow. The technician panel keeps its detailed controls.
        self.setup_button = self._button("setup", self.install_support)
        self.refresh_button = self._button("refresh", self.refresh)
        self.peer_combo = QComboBox()
        self.share_button = self._button("share", self.share_device)
        for widget in (self.setup_button, self.refresh_button, self.peer_combo, self.share_button):
            widget.setParent(self)
            widget.hide()
        self._fill_combo(self.request_combo, [], "no_requests", "id", lambda r: "")
        self._fill_combo(self.device_combo, [], "no_devices", "id", lambda r: "")
        self._fill_combo(self.peer_combo, [], "no_peers", "fingerprint", lambda r: "")
        self._render_wizard()

    def _render_wizard(self):
        if self.role != "customer":
            return
        self.pages.setCurrentIndex(self._wizard_step)
        self.step_label.setText(self.text("wizard_step").format(number=self._wizard_step + 1))
        self.selection_note.setVisible(True)
        self.device_combo.setVisible(True)
        self.prepare_button.setText(self.text("wizard_continue" if self._multiple_devices else "wizard_prepare"))
        self.request_combo.setVisible(self.request_combo.count() > 1)
        self.back_button.setVisible(self._wizard_step > 0 and not self.active)
        self.stop_button.setVisible((self.active or self._preparing_install) and self._wizard_step != 3)
        self.code_button.setVisible(self._wizard_step == 1 and not self.active and not self.busy)
        self.connected_heading.setText(self.text("wizard_connected" if self._wizard_connected else "wizard_wait_title"))
        self.connected_intro.setText(self.text("wizard_connected_intro" if self._wizard_connected else "wizard_wait_intro"))

    def _wizard_back(self):
        if not self.active and not self.busy:
            self._wizard_step = max(0, self._wizard_step - 1)
            self._render_wizard()

    def prepare_customer(self):
        selected = self.device_combo.currentData() if self._multiple_devices else None
        if self._multiple_devices and selected is None:
            self._set_status("wizard_select")
            return
        def prepare():
            self._check_support("server")
            try:
                self.client.readiness("server")
            except UsbBridgeError as error:
                if error.code not in ("setup_required", "service_unavailable", "unsupported_version", "role_required"):
                    raise
                from drone_service.usb_bridge_runtime import install_support
                process = install_support("server")
                return {"installing": True, "process": process}
            return {"devices": self.client.local_devices(), "selected": selected}
        self._run(prepare, self._prepared, action="usb_bridge_prepare")

    def refresh_customer_devices(self):
        if self.busy or self.active or self.offline or self._preparing_install or self._closing:
            return
        self._multiple_devices = False
        self._selected_drone = None
        self.prepare_customer()

    def _prepare_probe(self):
        self._check_support("server")
        self.client.readiness("server")
        return {"devices": self.client.local_devices(), "selected": None}

    def _prepared(self, data):
        if data.get("installing"):
            self._support_install = data.get("process")
            self._support_action = "usb_bridge_prepare"
            self._preparing_install = True
            self._set_status("wizard_setup_wait")
            self.timer.start()
            self._render_wizard()
            return
        self._preparing_install = False
        self.timer.stop()
        devices = [row for row in data.get("devices", []) if row.get("present")]
        chosen = data.get("selected")
        if not devices:
            self._set_status("wizard_no_drone")
            self._multiple_devices = False
            self._selected_drone = None
            self._fill_combo(self.device_combo, [], "no_devices", "id", lambda row: "")
        elif chosen is None or not any(row["id"] == chosen["id"] for row in devices):
            self._multiple_devices = True
            self._selected_drone = None
            self._fill_combo(self.device_combo, devices, "no_devices", "id",
                             lambda row: f"{row.get('product') or 'USB'} · {row.get('busid') or row['id']}")
            self.device_combo.setCurrentIndex(-1)
            self.device_combo.setPlaceholderText(self.text("select_drone"))
            self._set_status("wizard_select")
        else:
            selected = next((row for row in devices if row["id"] == chosen["id"]), None)
            if selected is None:
                self._set_status("wizard_no_drone")
                return
            self._selected_drone = selected
            self.selected_name.setText(str(selected.get("product") or "USB"))
            self._wizard_step = 1
            self._next_action = self.create_code
            self._set_status("working")
        self._render_wizard()

    def approve_and_share(self):
        request = self.request_combo.currentData()
        if not self._selected_drone or (not request and not self._approved_fingerprint):
            return
        fingerprint = self._approved_fingerprint or request["fingerprint"]
        device_id = self._selected_drone["id"]
        def approve():
            if self._approved_fingerprint is None:
                self.client.answer_pair_request(request["id"], True)
                self._approved_fingerprint = fingerprint
            deadline = time.monotonic() + 6
            while time.monotonic() < deadline:
                if any(peer.get("fingerprint") == fingerprint for peer in self.client.peers()["clients"]):
                    return self.client.share_device(device_id, fingerprint)
                time.sleep(.15)
            raise UsbBridgeError("timeout", "Approved technician did not enter the local trust list in time.")
        def shared(device):
            self._wizard_shared = True
            self._wizard_step = 3
            self._wizard_connected = device.get("used_by_fingerprint") == fingerprint
            self._set_status("wizard_wait_intro")
            self._render_wizard()
        self._run(approve, shared, action="usb_bridge_approve_and_share")

    def set_language(self, language):
        self.language = language if language in STRINGS else "en"
        self._translate()

    def _translate(self):
        for widget, key in self._bindings:
            widget.setText(self.text(key))
        self.code_edit.setPlaceholderText(self.text("code" if self.role == "customer" else "paste"))
        self.setLayoutDirection(Qt.LayoutDirection.RightToLeft if self.language == "ar" else Qt.LayoutDirection.LeftToRight)
        self.code_edit.setLayoutDirection(Qt.LayoutDirection.LeftToRight)
        self._set_status(self._status_key)
        if self.role == "technician":
            self.customer_package_feedback.setText(self.text(self._package_feedback_key) if self._package_feedback_key else "")
        for combo, key in ((self.request_combo, "no_requests"), (self.device_combo, "no_devices"), (self.peer_combo, "no_peers")):
            if combo.count() == 1 and combo.itemData(0) is None:
                combo.setItemText(0, self.text(key))
        self._render_wizard()

    def _set_status(self, key):
        self._status_key = key
        if key in {"working", "wizard_setup_wait", "connecting", "pair_waiting", "wizard_wait_request", "retrying"}:
            self.progress.waiting()
        else:
            self.progress.hide()
        self.status_label.setText("" if self.role == "customer" and key == "idle" else self.text(key))
        if self.role == "technician":
            if key == "restart_required":
                self._setup_restart_pending = True
            if key in ("restart_required", "setup_required", "service_missing", "setup_failed", "usb_port_busy"):
                self._driver_ready = False
            if self._setup_restart_pending:
                self.setup_note.setText(self.text("setup_after_restart"))
            elif self._preparing_install:
                self.setup_note.setText(self.text("wizard_setup_wait"))
            else:
                self.setup_note.setText(self.text("setup_note"))

    def _error(self, error):
        if self.role == "technician" and self.active:
            self._publish_remote_loss()
        code = getattr(error, "code", "error")
        if self.role == "customer" and self._preparing_install and code in (
                "setup_required", "service_unavailable", "unsupported_version", "role_required"):
            self._set_status("wizard_setup_wait")
            return
        aliases = {"service_unavailable": "service_missing", "unsupported_version": "setup_required",
                   "role_required": "setup_required",
                   "timeout": "connection_lost", "unreachable": "connection_lost"}
        self._set_status(aliases.get(code, code) if aliases.get(code, code) in STRINGS["en"] else "error")
        # Stable code only: exception strings can contain connection details.
        self.status_label.setToolTip(str(code))

    def _enable_actions(self):
        if self.role == "customer":
            self._enable_wizard()
            return
        enabled = not self.busy and not self.offline and not self._closing and not self._preparing_install
        package_available = not self.offline and not self._closing and bool(self._customer_package_url)
        self.customer_package_download_button.setEnabled(package_available)
        self.customer_package_copy_button.setEnabled(package_available)
        self.setup_button.setEnabled(enabled and not self.active and not self._driver_ready)
        self.customer_mode_button.setEnabled(enabled and not self.active)
        self.refresh_button.setEnabled(enabled)
        code = self.code_edit.text().strip()
        complete_code = is_short_code(code) or re.fullmatch(r"OSDSS1\.[A-Za-z0-9_-]+", code) is not None
        self.code_button.setEnabled(enabled and not self.active and self._driver_ready
                                    and not self._setup_restart_pending and complete_code)
        self.setup_note.setVisible(not self._driver_ready or self._preparing_install)
        self.copy_button.setEnabled(enabled and bool(self.code_edit.text()) and self.active)
        self.code_edit.setEnabled(enabled or self.role == "customer")
        self.request_combo.setEnabled(enabled)
        self.device_combo.setEnabled(enabled)
        self.peer_combo.setEnabled(enabled)
        self.approve_button.setEnabled(enabled and self.active and self.request_combo.currentData() is not None)
        self.reject_button.setEnabled(enabled and self.request_combo.currentData() is not None)
        device = self.device_combo.currentData()
        peer_ready = self.peer_combo.currentData() is not None if self.role == "customer" else bool(self._server)
        self.share_button.setEnabled(enabled and self.active and device is not None and peer_ready)
        self.stop_button.setEnabled(not self.offline and (self.active or self.busy) and not self._closing)

    def open_customer_package(self):
        if self.role != "technician" or self.offline or self._closing or not self._customer_package_url:
            return
        if not QDesktopServices.openUrl(QUrl(self._customer_package_url)):
            self._package_feedback_key = "customer_package_unavailable"
            self.customer_package_feedback.setText(self.text(self._package_feedback_key))

    def copy_customer_package_link(self):
        if self.role != "technician" or self.offline or self._closing or not self._customer_package_url:
            return
        QApplication.clipboard().setText(self._customer_package_url)
        self._package_feedback_key = "customer_package_link_copied"
        self.customer_package_feedback.setText(self.text(self._package_feedback_key))

    def _enable_wizard(self):
        enabled = not self.busy and not self.offline and not self._closing
        self.prepare_button.setEnabled(enabled and not self.active and not self._preparing_install)
        self.device_refresh_button.setEnabled(enabled and not self.active and not self._preparing_install)
        self.device_combo.setEnabled(enabled and self._multiple_devices)
        self.copy_button.setEnabled(enabled and self.active and bool(self.code_edit.text()))
        self.code_button.setEnabled(enabled and not self.active)
        self.request_combo.setEnabled(enabled and not self._approved_fingerprint)
        self.approve_button.setEnabled(enabled and self.active and self._selected_drone is not None and
                                       (self.request_combo.currentData() is not None or self._approved_fingerprint is not None))
        self.reject_button.setEnabled(enabled and self.request_combo.currentData() is not None and not self._approved_fingerprint)
        self.finish_button.setEnabled(enabled and self.active)
        self.stop_button.setEnabled(not self.offline and not self._closing and (self.active or self._preparing_install or self.busy))
        self.back_button.setEnabled(enabled and not self.active)
        for hidden in (self.setup_button, self.refresh_button, self.peer_combo, self.share_button):
            hidden.setEnabled(False)
        self._render_wizard()

    def _run(self, operation, success=None, *, quiet=False, stopping=False, action=None, failure=None):
        if self.offline or self.busy:
            return False
        self.busy = True
        self.busy_changed.emit(True)
        if not quiet:
            self._set_status("working")
        self._enable_actions()
        worker = self._worker = _Worker(operation, self)
        generation = self._generation
        def complete(data):
            if not stopping and (generation != self._generation or self._closing):
                return
            if success is not None:
                success(data)
            if action:
                outcome = "cleanup_failed" if stopping and data else "completed"
                if isinstance(data, dict) and data.get("installing"):
                    outcome = "installing"
                elif isinstance(data, dict) and data.get("state") in (
                        "waiting", "accepted", "failed", "connecting", "attached", "retrying", "queued"):
                    outcome = data["state"]
                self.action_recorded.emit(action, outcome)
        def failed(error):
            if not stopping and (generation != self._generation or self._closing):
                return
            (failure or (self._stop_failed if stopping else self._error))(error)
            if action:
                code = str(getattr(error, "code", "error"))
                if not re.fullmatch(r"[a-z][a-z0-9_]{0,63}", code):
                    code = "error"
                self.action_recorded.emit(action, "error." + code)
        worker.result.connect(complete)
        worker.failed.connect(failed)
        worker.finished.connect(self._worker_finished)
        worker.start()
        return True

    def _worker_finished(self):
        worker, self._worker = self._worker, None
        if worker:
            worker.deleteLater()
        self.busy = False
        self.busy_changed.emit(False)
        self._enable_actions()
        if self._shutdown_result is not None:
            success, self._shutdown_result = self._shutdown_result, None
            callbacks, self._shutdown_callbacks = self._shutdown_callbacks, []
            self.shutdown_finished.emit(success)
            if success:
                self.session_ended.emit()
            for callback in callbacks:
                callback(success)
        elif self._shutdown_waiting:
            self._shutdown_waiting = False
            self.shutdown()
        elif self._next_action is not None:
            action, self._next_action = self._next_action, None
            generation = self._generation
            QTimer.singleShot(0, lambda: action() if generation == self._generation else None)

    def install_support(self):
        if self.role == "technician" and self._setup_restart_pending:
            QMessageBox.information(self, self.text("setup"), self.text("setup_after_restart"))
            return
        def install():
            if support_restart_required():
                raise UsbBridgeError("restart_required", "Restart Windows to complete support setup.")
            from drone_service.usb_bridge_runtime import install_support
            return {"installing": True, "process": install_support("server" if self.role == "customer" else "client")}
        def started(data):
            self._support_install = data["process"]
            self._support_action = "usb_bridge_setup"
            self._preparing_install = True
            self._set_status("wizard_setup_wait")
            self.timer.start()
        self._run(install, started, action="usb_bridge_setup")

    def _check_support(self, role):
        if support_restart_required():
            raise UsbBridgeError("restart_required", "Restart Windows to complete support setup.")
        if role == "client" and not client_support_ready():
            raise UsbBridgeError("setup_required", "The Windows USB import driver is not ready.")

    def _read_snapshot(self):
        role = "server" if self.role == "customer" else "client"
        self._check_support(role)
        data = {"status": self.client.readiness(role),
                "peers": self.client.peers()}
        if self.role == "customer":
            data["devices"] = self.client.local_devices()
        else:
            server = self._server
            if self._request_id is not None:
                data["pair"] = self.client.pairing_progress(self._request_id)
                if data["pair"].get("state") == "accepted":
                    server = data["pair"]["peer"]["fingerprint"]
            data["server"] = server
            data["devices"] = self.client.remote_devices(server) if server else []
            data["attachments"] = self.client.attachments()
        return data

    def refresh(self):
        def failed(error):
            if self.role == "technician":
                self._setup_restart_pending = getattr(error, "code", None) == "restart_required"
            self._error(error)
        self._run(self._read_snapshot, self._apply_snapshot, failure=failed, quiet=True)

    def _poll(self):
        if self.offline or self.busy or self._closing:
            return
        if self._support_install is not None:
            try:
                code = self._support_install.poll()
            except Exception:
                code = 1
            if code is None:
                return
            try:
                self._support_install.close()
            except Exception:
                code = 1
            self._support_install = None
            self._preparing_install = False
            self.timer.stop()
            if code != 0:
                key = {3010: "restart_required", SETUP_PORT_BUSY: "usb_port_busy"}.get(code, "setup_failed")
                self._set_status(key)
                self.action_recorded.emit(self._support_action, key if code == 3010 else "error." + key)
                self._enable_actions()
                return
            if self.role == "customer":
                self._run(self._prepare_probe, self._prepared, quiet=True, action=self._support_action)
            else:
                self.timer.stop()
                self._run(self._read_snapshot, self._apply_snapshot, quiet=True, action=self._support_action)
            return
        if self.role == "customer" and self._preparing_install:
            self._run(self._prepare_probe, self._prepared, quiet=True)
            return
        if not self.active:
            return
        if self._tunnel is not None and not self._tunnel.active:
            self._error(type("SessionError", (), {"code": self._tunnel.error_code or "connection_lost"})())
            return
        self.refresh()

    def _fill_combo(self, combo, rows, empty_key, identity, caption):
        previous = combo.currentData()
        selected = previous.get(identity) if isinstance(previous, dict) else None
        combo.blockSignals(True)
        combo.clear()
        for row in rows:
            combo.addItem(caption(row), row)
        if not rows:
            combo.addItem(self.text(empty_key), None)
        elif selected is not None:
            for i, row in enumerate(rows):
                if row.get(identity) == selected:
                    combo.setCurrentIndex(i)
                    break
        combo.blockSignals(False)

    def _apply_snapshot(self, data):
        if self.role == "customer":
            self._apply_customer_snapshot(data)
            return
        status = data["status"]
        self._setup_restart_pending = False
        self._driver_ready = True
        if self._status_key in ("idle", "service_missing", "setup_required", "wizard_setup_wait", "error", "restart_required", "usb_port_busy", "setup_failed") and not self.active:
            self._set_status("ready")
        if self.role == "customer":
            self._fill_combo(self.request_combo, status.get("pair_requests", []), "no_requests", "id",
                             lambda r: str(r.get("name", "")))
            self._fill_combo(self.peer_combo, data["peers"].get("clients", []), "no_peers", "fingerprint",
                             lambda r: str(r.get("name") or r.get("hostname") or "USB Nexus"))
            self._selected_request()
        else:
            pair = data.get("pair")
            if pair:
                self.pair_code.setText(str(pair.get("code") or "— — —"))
                if pair.get("state") == "accepted":
                    self._server = data["server"]
                    self._request_id = None
                    self._set_status("pair_accepted")
                elif pair.get("state") == "failed":
                    self._request_id = None
                    self.action_recorded.emit("usb_bridge_request_pairing", "error.pair_transport_failed")
                    self._set_status("pair_transport_failed")
                    self.shutdown(lambda ok: self._set_status("pair_transport_failed") if ok else None)
                    return
                else:
                    self._set_status("pair_waiting")
            current = set()
            selected_attachments = []
            for record in data.get("attachments", []):
                if record.get("server") != self._server or record.get("device") != self._target_device:
                    continue
                if record.get("state") == "attached":
                    key = (record["server"], record["device"])
                    current.add(key)
                    selected_attachments.append(record)
                    self._set_status("attached")
                    if key not in self._seen_attached:
                        self.attached.emit()
                        self.device_attached.emit()
                elif record.get("state") in ("retrying", "waiting", "failed", "stopped"):
                    self._set_status("connection_lost")
            self._seen_attached = current
            if len(selected_attachments) == 1:
                self._publish_remote_attachment(selected_attachments[0])
            else:
                self._publish_remote_loss()
        self._fill_combo(self.device_combo, [row for row in data.get("devices", []) if row.get("present")],
                         "no_devices", "id", lambda r: f"{r.get('product') or 'DJI USB'} · {r.get('busid') or 'USB'}")
        self._enable_actions()

    def _apply_customer_snapshot(self, data):
        requests = data["status"].get("pair_requests", [])
        self._fill_combo(self.request_combo, requests, "no_requests", "id", lambda row: str(row.get("name", "")))
        self._fill_combo(self.peer_combo, data["peers"].get("clients", []), "no_peers", "fingerprint",
                         lambda row: str(row.get("name") or "USB Nexus"))
        if self.active and not self._wizard_shared:
            if requests and self._approved_fingerprint is None:
                self._wizard_step = 2
                self._set_status("pairing_note")
            elif not requests and self._approved_fingerprint is None and self._wizard_step == 2:
                self._wizard_step = 1
                self._set_status("wizard_wait_request")
        if self._wizard_shared and self._selected_drone:
            device = next((row for row in data.get("devices", []) if row.get("id") == self._selected_drone["id"]), None)
            connected = bool(device and device.get("used_by_fingerprint") == self._approved_fingerprint)
            if self._wizard_connected and not connected:
                self._set_status("connection_lost")
            elif connected:
                self._set_status("wizard_connected")
            self._wizard_connected = connected
        self._selected_request()
        self._enable_actions()

    def _selected_request(self):
        data = self.request_combo.currentData()
        self.pair_code.setText(str(data.get("code") or "— — —") if isinstance(data, dict) else "— — —")
        if self.role == "customer":
            self.technician_name.setText(str(data.get("name") or "") if isinstance(data, dict) else "")
        self._enable_actions()

    def prepare_customer_code(self):
        if self.offline or self.role != "customer" or self._code_future is not None:
            return
        from drone_service.usb_bridge_codes import Rendezvous
        executor = ThreadPoolExecutor(max_workers=1)
        self._code_future = executor.submit(Rendezvous.reserve)
        executor.shutdown(wait=False)
        def display():
            if self._closing or self._code_future is None:
                return
            if not self._code_future.done():
                QTimer.singleShot(150, self, display)
                return
            try:
                entry = self._code_future.result()
            except Exception:
                return
            self.early_code.setText(entry.short)
            self.early_code.show()
            QTimer.singleShot(max(1, int((entry.expires - time.time()) * 1000)), self, self.early_code.hide)
        display()

    def create_code(self):
        def start():
            from drone_service.usb_bridge_codes import Rendezvous
            from drone_service.usb_bridge_reverse import CustomerLink
            self._check_support("server")
            self.client.readiness("server")
            entry = self._code_future.result() if self._code_future is not None else None
            if entry is None or entry.expires <= time.time() + 10:
                entry = Rendezvous.reserve()
            self._tunnel = CustomerLink(entry)
            return self._tunnel.start()
        def ready(code):
            self.code_edit.setText(code)
            self.active = True
            self.timer.start()
            self._set_status("wizard_wait_request" if self.role == "customer" else "code_ready")
            self._render_wizard()
        def failed(error):
            self._code_future = None
            self.early_code.hide()
            self._error(error)
        self._run(start, ready, action="usb_bridge_create_session", failure=failed)

    def connect_code(self):
        if self.offline or self.busy or self._closing or self.active or not self.code_edit.text().strip():
            return
        self._generation += 1
        self.active = True
        self._target_device = None
        self._published_attachment = None
        self.remote_session_started.emit()
        code = self.code_edit.text().strip()
        def start():
            from drone_service.usb_bridge_tunnel import TechnicianTunnel
            self._check_support("client")
            self.client.readiness("client")
            self._tunnel = TechnicianTunnel()
            try:
                endpoint = self._tunnel.start(code)
                pair = self.client.request_pairing(endpoint)
                if pair.get("state") == "failed":
                    raise UsbBridgeError("pair_transport_failed", "USB Nexus pairing failed")
                return pair
            except Exception:
                self._tunnel.close()
                self._tunnel = None
                raise
        def requested(pair):
            self.active = True
            self._request_id = pair["id"]
            self.pair_code.setText(str(pair.get("code") or "— — —"))
            self.timer.start()
            self._set_status("pair_waiting")
        def failed(error):
            # A readiness failure has created no session. A failed tunnel or
            # pairing request is also recoverable after its tunnel closes.
            # Retain active state if cleanup failed so Stop can retry it.
            if self._tunnel is None and self._request_id is None:
                self.active = False
                self.timer.stop()
                self.session_ended.emit()
            self._error(error)
        self._run(start, requested, action="usb_bridge_request_pairing", failure=failed)

    def copy_code(self):
        if self.active and not self.offline:
            QApplication.clipboard().setText(self.code_edit.text())

    def answer_request(self, accept):
        request = self.request_combo.currentData()
        if not request:
            return
        self._run(lambda: self.client.answer_pair_request(request["id"], accept),
                  lambda _: self._set_status("pair_accepted" if accept else "idle"),
                  action="usb_bridge_approve" if accept else "usb_bridge_reject")

    def share_device(self):
        device, peer = self.device_combo.currentData(), self.peer_combo.currentData()
        if not device or not peer:
            self._set_status("select_drone" if not device else "select_peer")
            return
        self._run(lambda: self.client.share_device(device["id"], peer["fingerprint"]),
                  lambda _: self._set_status("shared"), action="usb_bridge_share")

    def attach_device(self):
        if self.offline or self.busy or self._closing or not self.active:
            return
        device = self.device_combo.currentData()
        if not device or not self._server:
            self._set_status("select_drone")
            return
        self._publish_remote_loss()
        self._target_device = device["id"]
        server = self._server
        def attached(record):
            self._set_status("attached" if record.get("state") == "attached" else "connecting")
            if record.get("state") == "attached":
                self._seen_attached.add((server, device["id"]))
                self.attached.emit()
                self.device_attached.emit()
                self._publish_remote_attachment(record)
        self._run(lambda: self.client.attach(server, device["id"]), attached, action="usb_bridge_attach")

    def _publish_remote_attachment(self, record):
        if (self.role != "technician" or not self.active or self._closing
                or record.get("state") != "attached" or record.get("server") != self._server
                or not self._target_device or record.get("device") != self._target_device):
            self._publish_remote_loss()
            return
        # Preserve the actual native attachment metadata for the Windows port
        # resolver. A VID or model name is never enough to select a local device.
        attachment = dict(record)
        if attachment != self._published_attachment:
            self._published_attachment = attachment
            self.remote_attachment_changed.emit(attachment)

    def _publish_remote_loss(self):
        if self._published_attachment is not None:
            self._published_attachment = None
            self.remote_attachment_lost.emit()

    def shutdown(self, callback=None):
        # clicked(bool) is not a shutdown callback.
        if callable(callback):
            self._shutdown_callbacks.append(callback)
        self.timer.stop()
        self._generation += 1
        if self.role == "technician":
            self._published_attachment = None
            self.remote_attachment_lost.emit()
        self._preparing_install = False
        if self._support_install is not None:
            try:
                self._support_install.close()  # Release observation; never abort a Windows driver installation.
            except Exception:
                pass
            self.action_recorded.emit(self._support_action, "monitoring_stopped")
            self._support_install = None
        self._next_action = None
        if self.busy:
            self._shutdown_waiting = True
            self._closing = True
            self._enable_actions()
            return
        if self.offline:
            self.active = False
            self.shutdown_finished.emit(True)
            self.session_ended.emit()
            callbacks, self._shutdown_callbacks = self._shutdown_callbacks, []
            for item in callbacks:
                item(True)
            return
        self._closing = True
        def stop():
            errors = []
            try:
                if self._tunnel:
                    self._tunnel.close()  # Close the public path before API cleanup.
            except Exception as error:
                errors.append(error)
            errors.extend(self.client.close())
            return errors
        self._run(stop, self._stopped, stopping=True, action="usb_bridge_stop")

    def _stop_failed(self, error):
        self._stopped([error])

    def _stopped(self, errors):
        self.active = bool(errors)
        self._closing = False
        if not errors:
            self._tunnel = None
        self._request_id = None
        self._server = None
        self._seen_attached.clear()
        self._target_device = None
        self._published_attachment = None
        own_code = self.code_edit.text()
        if own_code and QApplication.clipboard().text() == own_code:
            QApplication.clipboard().clear()
        self.code_edit.clear()
        self.pair_code.setText("— — —")
        self._set_status("cleanup_failed" if errors else "idle")
        if self.role == "customer" and not errors:
            self._code_future = None
            self.early_code.clear()
            self.early_code.hide()
            self._wizard_step = 0
            self._selected_drone = None
            self._approved_fingerprint = None
            self._wizard_shared = False
            self._wizard_connected = False
            self._multiple_devices = False
            self._render_wizard()
        self._shutdown_result = not errors

    def show_preview(self, step=0):
        """Populate inert example widgets; never create a service or tunnel."""
        if not self.offline:
            raise RuntimeError("Preview requires offline mode")
        self.code_edit.setText("••••••••")
        self._fill_combo(self.request_combo, [{"id": 1, "name": "Service team", "code": "483 921"}],
                         "no_requests", "id", lambda row: row["name"])
        self._fill_combo(self.device_combo, [{"id": "demo", "product": "DJI USB", "busid": "1-2", "present": True}],
                         "no_devices", "id", lambda row: "DJI USB · 1-2")
        self._fill_combo(self.peer_combo, [{"fingerprint": "demo", "name": "Service team"}],
                         "no_peers", "fingerprint", lambda row: row["name"])
        if self.role == "customer":
            self._wizard_step = min(3, max(0, step))
            if step == 0:
                self._multiple_devices = True
                self.device_combo.setCurrentIndex(-1)
                self.device_combo.setPlaceholderText(self.text("select_drone"))
            self.active = step > 0  # Inert preview state; offline blocks every action.
            self._selected_drone = {"id": "demo", "product": "DJI USB", "present": True}
            self.selected_name.setText("DJI USB")
            self._wizard_connected = step == 3
            self._set_status(("idle", "wizard_wait_request", "pairing_note", "wizard_connected")[self._wizard_step])
        self._selected_request()
        self._enable_actions()


class UsbBridgeWindow(QDialog):
    """Modeless USB Bridge window opened by the same main OSDSS application."""

    def __init__(self, role="customer", language="tr", parent=None, offline=False, client=None):
        super().__init__(parent)
        self.allow_close = offline
        self.setWindowTitle("OSDSS · USB Bridge")
        self.resize(560, 520) if role == "customer" else self.resize(880, 940)
        self.setMinimumSize(480, 500) if role == "customer" else self.setMinimumSize(650, 600)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        row = QHBoxLayout()
        row.setContentsMargins(18, 10, 18, 0)
        row.addStretch()
        self.languages = QComboBox()
        for code, label in LANGUAGES.items():
            self.languages.addItem(label, code)
        self.languages.setCurrentIndex(list(LANGUAGES).index(language if language in LANGUAGES else "en"))
        row.addWidget(self.languages)
        layout.addLayout(row)
        self.panel = UsbBridgePanel(role=role, language=language, offline=offline, client=client)
        layout.addWidget(self.panel)
        self.languages.currentIndexChanged.connect(lambda _: self.panel.set_language(self.languages.currentData()))

    def showEvent(self, event):
        # OSDSS caches this modeless window. A previous successful close must
        # never grant future sessions permission to bypass their cleanup.
        self.allow_close = self.panel.offline
        super().showEvent(event)

    def closeEvent(self, event):
        if self.allow_close or (not self.panel.active and not self.panel.busy and not self.panel._preparing_install):
            self.panel._generation += 1
            self.panel.timer.stop()
            self.panel._next_action = None
            event.accept()
            return
        event.ignore()
        if self.panel._closing:
            return
        if not self.panel.active:
            self.panel.shutdown(self._after_shutdown)
            return
        answer = QMessageBox.question(self, "USB Bridge", self.panel.text("end_confirm"),
                                      QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No)
        if answer == QMessageBox.StandardButton.Yes:
            self.panel.shutdown(self._after_shutdown)

    def _after_shutdown(self, success):
        if success:
            self.allow_close = True
            self.close()
        else:
            QMessageBox.warning(self, "USB Bridge", self.panel.text("cleanup_failed"))
