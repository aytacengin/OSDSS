"""OSDSS interface with explicit normal-service and local PCB controls.

The service workspace identifies DJI aircraft automatically. A remote session
uses its imported endpoint. --demo remains offline.
The window and screenshots use the same widgets. Install board-ui and transport
optional dependencies when running from a checkout.
"""
from __future__ import annotations

import argparse
import html
import json
import os
import subprocess
import threading
from datetime import datetime
from pathlib import Path
import sys

if getattr(sys, "frozen", False):
    sys._osdss_service_onefile = True
    ROOT = Path(sys._MEIPASS)
    HERE = ROOT / "reference-ui"
else:
    HERE = Path(__file__).resolve().parent
    ROOT = HERE.parents[1]
    sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(HERE))
if __name__ == "__main__":
    from drone_service.application_package import dispatch_packaged_action
    special_result = dispatch_packaged_action(sys.argv[1:], ROOT)
    if special_result is not None:
        raise SystemExit(special_result)
STRINGS = json.loads((HERE / "strings.json").read_text(encoding="utf-8"))
BRIDGE_STRINGS = json.loads((HERE / "usb_bridge_strings.json").read_text(encoding="utf-8"))
LANGUAGES = {
    "en": "English", "tr": "Türkçe", "zh": "简体中文", "hi": "हिन्दी", "ar": "العربية",
    "de": "Deutsch", "fr": "Français", "it": "Italiano", "ru": "Русский",
    "sw": "Kiswahili", "th": "ไทย", "zh_tw": "繁體中文",
}
REPOSITORY_URL = "https://github.com/aytacengin/OSDSS"
MODEL_IDS = ("mini-3-pro", "mini-4-pro", "mavic-air-2", "air-2s")
MODULE_IDS = (
    "gimbal_calibration", "advanced_gimbal_calibration", "gimbal_errors",
    "parameters", "vision_tof", "firmware", "board_schematics", "battery",
    "device_modes", "nfz_altitude", "fcc",
)

from PySide6.QtCore import QPointF, QRectF, QSize, Qt, QTimer, QThread, Signal
from PySide6.QtGui import QColor, QFont, QFontDatabase, QIcon, QLinearGradient, QPainter, QPainterPath, QPen, QPixmap
from PySide6.QtWidgets import (
    QApplication, QComboBox, QDialog, QFileDialog, QFrame, QGridLayout, QHBoxLayout,
    QLabel, QMainWindow, QMessageBox, QPushButton, QScrollArea, QSizePolicy, QTextEdit,
    QVBoxLayout, QWidget, QStyle, QStyleOptionButton, QStylePainter, QLayout,
)

STYLE = """
QWidget { color: #24343b; font-family: 'Segoe UI'; font-size: 12px; }
QMainWindow, QWidget#root { background: #f0f3f5; }
QFrame#top { background: #ffffff; border-bottom: 1px solid #dce3e7; }
QFrame#sidebar { background: #f8fafb; border-right: 1px solid #dce3e7; }
QFrame#card, QFrame#gimbalErrorCard { background: #ffffff; border: 1px solid #dce3e7; border-radius: 12px; }
QPushButton#calibrationCard { background: #e4f2ef; color: #105e56; border: 1px solid #a9d1c9; border-radius: 10px; padding: 8px 12px; font-weight: 600; }
QPushButton#calibrationCard:hover { background: #d5ebe5; border-color: #408e81; }
QPushButton#calibrationCard:focus { border: 2px solid #187d70; }
QPushButton#calibrationCard:disabled { background: #f0f3f4; color: #66767e; border-color: #dce3e7; }
QFrame#hero { background: #ffffff; border: 1px solid #d5e5e1; border-radius: 12px; }
QLabel { background: transparent; }
QLabel#brand { color: #163b3b; font-size: 23px; font-weight: 800; letter-spacing: 1.5px; }
QLabel#brandFullName { color: #5a6c74; font-size: 11px; font-weight: 500; }
QLabel#title { color: #20363e; font-size: 21px; font-weight: 700; }
QLabel#model { color: #20363e; font-size: 18px; font-weight: 650; }
QLabel#heading { color: #243d44; font-size: 14px; font-weight: 650; }
QLabel#muted { color: #60727b; }
QLabel#eyebrow { color: #60747d; font-size: 11px; font-weight: 650; letter-spacing: .5px; }
QLabel#accent { color: #0f766e; font-weight: 600; }
QLabel#badge { color: #795b17; background: #fff7e4; border: 1px solid #e9d9af; border-radius: 7px; padding: 6px 10px; font-size: 10px; font-weight: 650; letter-spacing: .8px; }
QLabel#status { color: #52646e; background: #edf2f5; border-radius: 5px; padding: 4px 8px; font-size: 11px; }
QPushButton { color: #314b54; background: #ffffff; border: 1px solid #cad6dc; border-radius: 7px; padding: 6px 11px; font-weight: 600; }
QPushButton:hover { background: #edf5f4; border-color: #8ab5ae; }
QPushButton:pressed { background: #dceeea; }
QPushButton:focus { border: 1px solid #0f8c7e; }
QPushButton:disabled { color: #8b999f; background: #f1f4f6; border-color: #e0e6e9; }
QPushButton#primary { color: #ffffff; background: #0f8074; border-color: #0f8074; padding: 8px 15px; }
QPushButton#primary:hover { background: #0b6c62; border-color: #0b6c62; }
QPushButton#primary:disabled { color: #728b87; background: #dcebe7; border-color: #dcebe7; }
QPushButton#nav { text-align: left; border: 1px solid transparent; color: #526770; background: transparent; padding: 7px 8px; font-weight: 500; font-size: 12px; }
QPushButton#nav:hover { color: #214d4b; background: #edf3f4; }
QPushButton#nav:checked { color: #0b625b; background: #e0f1ed; border: 1px solid #bfded6; font-weight: 650; }
QPushButton#nav:disabled { color: #98a4a9; background: transparent; border-color: transparent; }
QPushButton#plain { color: #0f766e; background: transparent; border: none; padding: 5px; }
QPushButton#plain:hover { background: #eaf4f1; }
QPushButton#primary:focus, QPushButton#nav:focus, QPushButton#plain:focus { border: 2px solid #075e56; }
QComboBox { background: #ffffff; border: 1px solid #c8d5db; border-radius: 6px; padding: 6px 10px; min-height: 16px; }
QComboBox:hover { border-color: #80aea5; }
QComboBox:disabled { color: #819198; background: #f1f4f6; }
QComboBox::drop-down { width: 26px; border: none; }
QComboBox QAbstractItemView { background: #ffffff; color: #24343b; selection-background-color: #dceee9; selection-color: #0c6058; border: 1px solid #c8d5db; padding: 6px; }
QLineEdit, QSpinBox, QDoubleSpinBox { background: #ffffff; color: #24343b; placeholder-text-color: #60727b; border: 1px solid #c8d5db; border-radius: 6px; padding: 5px; selection-background-color: #cce7df; selection-color: #17483f; }
QLineEdit:disabled { placeholder-text-color: #60727b; }
QLineEdit:focus, QSpinBox:focus, QDoubleSpinBox:focus { border: 1px solid #0f8c7e; }
QPlainTextEdit { background: #f7f9fa; color: #344b54; border: 1px solid #d7e1e5; border-radius: 7px; padding: 8px; font-family: 'Consolas'; }
QListWidget, QTreeWidget, QTableWidget { background: #ffffff; alternate-background-color: #f6f9fa; color: #31474f; border: 1px solid #d7e1e5; border-radius: 6px; selection-background-color: #dceee9; selection-color: #0c6058; }
QGraphicsView { background: #f3f6f7; border: 1px solid #d7e1e5; }
QTabWidget::pane { background: #ffffff; border: 1px solid #d7e1e5; border-radius: 6px; }
QTabBar::tab { background: #edf2f4; color: #425b65; border: 1px solid #d7e1e5; padding: 6px 10px; }
QTabBar::tab:selected { background: #e0f1ed; color: #0b625b; border-bottom: 2px solid #0f8074; }
QTabBar::tab:hover { background: #e7efed; }
QLabel#batteryMetric { color: #0b625b; font-size: 14px; font-weight: 600; }
QHeaderView::section { background: #edf2f4; color: #425b65; border: none; border-bottom: 1px solid #d7e1e5; padding: 7px; font-weight: 600; }
QTextEdit { background: transparent; color: #536b76; border: none; font-family: 'Consolas'; font-size: 12px; }
QScrollArea { background: transparent; border: none; }
QScrollArea > QWidget > QWidget { background: transparent; }
QScrollBar:vertical { width: 7px; background: #edf1f3; margin: 2px; }
QScrollBar::handle:vertical { background: #becbd1; border-radius: 3px; min-height: 25px; }
QScrollBar::handle:vertical:hover { background: #8ba4ad; }
QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical { height: 0; }
QScrollBar:horizontal { height: 7px; background: #edf1f3; }
QScrollBar::handle:horizontal { background: #becbd1; border-radius: 3px; min-width: 25px; }
QScrollBar::add-line:horizontal, QScrollBar::sub-line:horizontal { width: 0; }
QCheckBox { spacing: 7px; }
QDialog { background: #f5f7f8; }
QToolTip { background: #ffffff; color: #24343b; border: 1px solid #bfccd2; padding: 5px; }
"""


def label(text, name=None, *, wrap=False):
    item = QLabel(text)
    if name:
        item.setObjectName(name)
    item.setWordWrap(wrap)
    return item


def author_link():
    item = label(f'<a href="{REPOSITORY_URL}" style="color:#0f766e;text-decoration:none;">coder: aytacengin</a>', "authorLink")
    item.setTextFormat(Qt.TextFormat.RichText)
    item.setTextInteractionFlags(Qt.TextInteractionFlag.TextBrowserInteraction)
    item.setOpenExternalLinks(True)
    item.setToolTip(REPOSITORY_URL)
    item.setAccessibleName("coder: aytacengin")
    return item


class NavigationButton(QPushButton):
    """Keep the full accessible label; elide only the painted caption."""

    def paintEvent(self, event):
        option = QStyleOptionButton()
        self.initStyleOption(option)
        available = max(20, self.width() - self.iconSize().width() - 30)
        caption = option.fontMetrics.elidedText(self.text(), Qt.TextElideMode.ElideRight, available)
        option.text = caption.replace("&", "&&")
        painter = QStylePainter(self)
        painter.drawControl(QStyle.ControlElement.CE_PushButton, option)


class ElidedLabel(QLabel):
    """Render one plain-text line; retain its full accessible value and tooltip."""
    def __init__(self, text="", name=None):
        super().__init__()
        self.setTextFormat(Qt.TextFormat.PlainText)
        self.setSizePolicy(QSizePolicy.Policy.Ignored, QSizePolicy.Policy.Fixed)
        self.setMinimumWidth(0)
        if name:
            self.setObjectName(name)
        self.setText(text)

    def setText(self, text):
        if text == self.text():
            return
        super().setText(text)
        self.setAccessibleName(text)
        self.setToolTip("<qt>" + html.escape(text) + "</qt>")

    def sizeHint(self):
        return QSize(0, self.fontMetrics().height() + 3)

    def minimumSizeHint(self):
        return self.sizeHint()

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setPen(self.palette().color(self.foregroundRole()))
        text = self.fontMetrics().elidedText(self.text(), Qt.TextElideMode.ElideRight,
                                            max(0, self.contentsRect().width()))
        alignment = QStyle.visualAlignment(self.layoutDirection(), self.alignment() | Qt.AlignmentFlag.AlignVCenter)
        painter.drawText(self.contentsRect(), alignment, text)


def box(name="card", margins=16, spacing=8):
    frame = QFrame()
    frame.setObjectName(name)
    layout = QVBoxLayout(frame)
    layout.setContentsMargins(margins, margins, margins, margins)
    layout.setSpacing(spacing)
    return frame, layout


def line():
    result = QFrame()
    result.setFixedHeight(1)
    result.setStyleSheet("background: #dde5e9;")
    return result


def icon(index=0, color="#6b858c"):
    pix = QPixmap(24, 24)
    pix.fill(Qt.GlobalColor.transparent)
    p = QPainter(pix)
    p.setRenderHint(QPainter.RenderHint.Antialiasing)
    p.setPen(QPen(QColor(color), 1.45))
    if index in (0, 1, 2):
        p.drawRoundedRect(QRectF(5, 5, 14, 14), 4, 4)
        p.drawEllipse(QRectF(9, 9, 6, 6))
        p.drawLine(2, 12, 5, 12)
        p.drawLine(19, 12, 22, 12)
    elif index == 3:
        for x, y in ((5, 7), (12, 16), (19, 10)):
            p.drawLine(x, 3, x, 21)
            p.setBrush(QColor("#f8fafb"))
            p.drawEllipse(QRectF(x - 2, y - 2, 4, 4))
    elif index == 7:
        p.drawRoundedRect(QRectF(3, 7, 17, 11), 2, 2)
        p.drawLine(22, 10, 22, 15)
        p.drawLine(7, 10, 7, 15)
        p.drawLine(11, 10, 11, 15)
    elif index == 6:
        p.drawRect(QRectF(6, 6, 12, 12))
        for pos in (8, 12, 16):
            p.drawLine(pos, 2, pos, 6)
            p.drawLine(pos, 18, pos, 22)
            p.drawLine(2, pos, 6, pos)
            p.drawLine(18, pos, 22, pos)
    else:
        p.drawRoundedRect(QRectF(4, 4, 16, 16), 4, 4)
        p.drawLine(8, 12, 16, 12)
        p.drawLine(12, 8, 12, 16)
    p.end()
    return QIcon(pix)


def refresh_icon():
    pix = QPixmap(48, 48)
    pix.setDevicePixelRatio(2)
    pix.fill(Qt.GlobalColor.transparent)
    painter = QPainter(pix)
    painter.setRenderHint(QPainter.RenderHint.Antialiasing)
    painter.setPen(QPen(QColor("#167c72"), 1.9, Qt.PenStyle.SolidLine,
                        Qt.PenCapStyle.RoundCap, Qt.PenJoinStyle.RoundJoin))
    painter.drawArc(QRectF(4, 4, 16, 16), -15 * 16, -309 * 16)
    tip = QPainterPath(QPointF(18.5, 3))
    tip.lineTo(18.5, 7.4)
    tip.lineTo(14.1, 7.4)
    painter.drawPath(tip)
    painter.end()
    return QIcon(pix)


class AircraftDrawing(QWidget):
    """Show the detected model, or the connection illustration while waiting."""

    def __init__(self, profile_id=None):
        super().__init__()
        self.setFixedSize(144, 80)
        path = ROOT / "assets/aircraft-images" / f"{profile_id}.png" if profile_id else None
        self.photo = QPixmap(str(path)) if path and path.is_file() else QPixmap()
        self.has_profile = profile_id is not None

    def paintEvent(self, event):
        p = QPainter(self)
        if self.has_profile:
            if not self.photo.isNull():
                size = self.photo.size().scaled(self.size(), Qt.AspectRatioMode.KeepAspectRatio)
                target = QRectF((self.width() - size.width()) / 2, (self.height() - size.height()) / 2,
                                size.width(), size.height())
                p.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform)
                p.drawPixmap(target, self.photo, QRectF(self.photo.rect()))
            p.end()
            return
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        p.translate(self.width() / 2, self.height() / 2)
        s = min(self.width() / 340, self.height() / 190)
        p.scale(s, s)
        p.setPen(QPen(QColor("#e2eaec"), .7))
        for x in range(-160, 161, 20):
            p.drawLine(x, -80, x, 80)
        for y in range(-80, 81, 20):
            p.drawLine(-160, y, 160, y)
        p.setPen(QPen(QColor("#b8d5cd"), .9))
        p.drawEllipse(QRectF(-97, -67, 194, 134))
        p.drawLine(-167, 0, -138, 0)
        p.drawLine(138, 0, 167, 0)
        p.drawLine(0, -91, 0, -72)
        # Four arms and propellers; view is deliberately generic across models.
        for side in (-1, 1):
            for depth in (-1, 1):
                start = QPointF(side * 24, depth * 14)
                end = QPointF(side * 99, depth * 44)
                p.setPen(QPen(QColor("#707070"), 15, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap))
                p.drawLine(start, end)
                p.setPen(QPen(QColor("#b7b7b7"), 3, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap))
                p.drawLine(start + QPointF(0, -3), end + QPointF(0, -3))
                p.setPen(QPen(QColor("#4f8c89"), 1))
                p.setBrush(QColor("#3e4c49"))
                p.drawEllipse(QRectF(end.x() - 41, end.y() - 10, 82, 20))
                p.setPen(QPen(QColor("#b2b2b2"), 5, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap))
                p.drawLine(end + QPointF(-35, -6), end + QPointF(35, 6))
                p.setBrush(QColor("#dddddd"))
                p.setPen(Qt.PenStyle.NoPen)
                p.drawEllipse(end, 6, 6)
        body = QPainterPath()
        body.moveTo(-30, -40)
        body.cubicTo(-18, -51, 18, -51, 30, -40)
        body.lineTo(38, 27)
        body.quadTo(0, 48, -38, 27)
        body.closeSubpath()
        grad = QLinearGradient(-32, -40, 40, 50)
        grad.setColorAt(0, QColor("#c7c7c7"))
        grad.setColorAt(.5, QColor("#919191"))
        grad.setColorAt(1, QColor("#525252"))
        p.setBrush(grad)
        p.setPen(QPen(QColor("#c4c4c4"), 1.3))
        p.drawPath(body)
        p.setPen(QPen(QColor("#555555"), 2))
        p.drawLine(-20, -31, -25, 18)
        p.drawLine(20, -31, 25, 18)
        p.setBrush(QColor("#2c2c2c"))
        p.drawRoundedRect(QRectF(-17, 28, 34, 24), 5, 5)
        p.setPen(QPen(QColor("#74e0cd"), 2))
        p.drawEllipse(QRectF(-8, 31, 16, 16))
        p.setPen(QPen(QColor("#62d6c4"), 3, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap))
        p.drawLine(-8, -22, 8, -22)
        p.end()


class DetectionWorker(QThread):
    result_ready = Signal(object)

    def __init__(self, parent=None, *, detector=None):
        super().__init__(parent)
        self.detector = detector

    def run(self):
        try:
            from drone_service.device_detection import detect_device
            result = self.detector() if self.detector is not None else detect_device()
        except Exception as error:
            result = {"status": "waiting", "errors": [str(error)]}
        self.result_ready.emit(result)


class ReferenceWindow(QMainWindow):
    remote_binding_invalidated = Signal()
    def __init__(self, language="tr", *, demo_only=False, auto_detect=True, journal=None, registration=None,
                 require_registration=False):
        super().__init__()
        if language not in LANGUAGES:
            raise ValueError(f"Unknown interface language: {language}")
        self.language = language
        self.require_registration = bool(require_registration and not demo_only)
        self.journal = journal
        self.uploader = None
        self._registration_location_cache = {}
        if journal is not None:
            from diagnostics_panel import UploadController
            self.uploader = UploadController(journal, self, registration)
        self.demo_only = bool(demo_only)
        self.live_catalog_enabled = auto_detect and not self.demo_only
        self.firmware_busy = False
        self.firmware_panel = None
        self._local_firmware_records = {}
        self.board_panel = None
        self.battery_panel = None
        self.usb_bridge_panel = None
        self._bridge_selected = False
        self._bridge_offline = self.demo_only
        self._battery_session = None
        self._board_browsing_selection = None
        self._board_expanded = False
        self.detected = None
        self.detection_status = "waiting"
        self._detection_thread = None
        self._discovery_thread = None
        self._selected_endpoint = None
        self._selection_baudrate = 115200
        self._missing_endpoint = None
        self._detection_generation = 0
        self._remote_scope = False
        self._remote_attachment = None
        self._remote_binding = None
        self._remote_cancelled = threading.Event()
        self._deferred_detection_build = False
        self._service_active = False
        self._closing = False
        self.model_id = MODEL_IDS[0]
        self.module_id = MODULE_IDS[0]
        self.demo = False
        self.events = []
        self.setWindowTitle("OSDSS · Reference interface")
        self.setMinimumSize(1100, 700)
        self.resize(1440, 940)
        self.setStyleSheet(STYLE)
        self.build()
        self.add_log("ready")
        self.registration_card_timer = QTimer(self)
        self.registration_card_timer.setInterval(1000)
        self.registration_card_timer.timeout.connect(self.refresh_registration_card)
        self.registration_card_timer.start()
        self.detection_timer = QTimer(self)
        self.detection_timer.setInterval(3000)
        self.detection_timer.timeout.connect(self.check_connection)
        if auto_detect and not self.demo_only and self.registration_ready:
            self.detection_timer.start()
            QTimer.singleShot(250, self.start_detection)

    def text(self, key):
        return self.words[key]

    @property
    def registration_ready(self):
        return not self.require_registration or bool(self.uploader and self.uploader.registration_ready)

    def operation_text(self, operation_id):
        return self.text("operation_inspect" if operation_id == "inspect" else operation_id)

    def _create_header(self):
        top = QFrame()
        self.brand_bar = top
        top.setObjectName("top")
        top.setFixedHeight(80)
        bar = QHBoxLayout(top)
        bar.setContentsMargins(20, 9, 22, 9)
        logo = label("✣", "accent")
        logo.setStyleSheet("font-size: 32px; color: #0f8074;")
        bar.addWidget(logo)
        bar.addSpacing(5)
        brand = QVBoxLayout()
        brand.setSpacing(1)
        brand.addWidget(label("OSDSS", "brand"))
        self.brand_full_name = label(self.text("brand_full_name"), "brandFullName", wrap=True)
        self.brand_full_name.setLayoutDirection(Qt.LayoutDirection.LeftToRight)
        self.brand_full_name.setFixedWidth(244)
        brand.addWidget(self.brand_full_name)
        bar.addLayout(brand)
        bar.addStretch()
        self.connection_status = label("", "accent")
        bar.addWidget(self.connection_status)
        if not self.demo_only:
            self.redetect_button = QPushButton()
            self.redetect_button.setIcon(refresh_icon())
            self.redetect_button.setIconSize(QSize(19, 19))
            self.redetect_button.setFixedSize(36, 34)
            self.redetect_button.setAccessibleName(self.text("device_refresh"))
            self.redetect_button.setToolTip(self.text("device_refresh"))
            self.redetect_button.clicked.connect(self.start_detection)
            bar.addWidget(self.redetect_button)
            self.mode_buttons = {}
            for operation in ("enter_factory", "exit_factory"):
                button = QPushButton(self.text(operation))
                button.setAccessibleName(self.text(operation))
                button.clicked.connect(lambda checked=False, op=operation: self.open_service(op.replace("_", "-")))
                self.mode_buttons[operation] = button
                bar.addWidget(button)
        bar.addSpacing(12)
        if self.demo_only:
            bar.addWidget(label(self.text("preview"), "badge"))
        self.language_picker = QComboBox()
        self.language_picker.setAccessibleName(self.text("language"))
        for code, name in LANGUAGES.items():
            self.language_picker.addItem(name, code)
        self.language_picker.setCurrentIndex(list(LANGUAGES).index(self.language))
        self.language_picker.setMinimumWidth(133)
        self.language_picker.currentIndexChanged.connect(self.change_language)
        bar.addWidget(self.language_picker)
        self.setMenuWidget(top)
        self._header_language = self.language

    def _update_header(self):
        key = ("demo_connected" if self.demo else "disconnected") if self.demo_only else (
            "disconnected" if self.detection_status == "waiting" else "auto_" + self.detection_status)
        self.connection_status.setText(self._connection_caption(key))

    def build(self):
        if self.usb_bridge_panel is not None:
            # A USB session outlives navigation and language changes. Reparent
            # the same panel before disposing the old page, never recreate it.
            self.usb_bridge_panel.hide()
            self.usb_bridge_panel.setParent(self)
        if self.board_panel is not None:
            self._board_browsing_selection = self.board_panel.browsing_selection()
        if self.battery_panel is not None:
            self._battery_session = self.battery_panel.session_state()
        self.board_panel = None
        self.battery_panel = None
        self.words = STRINGS[self.language]
        self.setWindowTitle("OSDSS · " + self.text("preview") if self.demo_only else "OSDSS")
        self.catalog = json.loads((ROOT / "src/drone_service/locales" / f"{self.language}.json").read_text(encoding="utf-8"))
        self.profile_data = json.loads((ROOT / "src/drone_service/profiles" / f"{self.model_id}.json").read_text(encoding="utf-8"))
        if self.module_id == "gimbal_errors":
            self.module_id = self.gimbal_module_for_profile() if self.detected or self.demo_only else "gimbal_calibration"
        if self.detected and not self.module_enabled(self.module_id):
            self.module_id = self.gimbal_module_for_profile()
        root = QWidget()
        root.setObjectName("root")
        self.setLayoutDirection(Qt.LayoutDirection.RightToLeft if self.language == "ar" else Qt.LayoutDirection.LeftToRight)
        root.setLayoutDirection(self.layoutDirection())
        if self.language == "ar":
            root.setStyleSheet("QPushButton#nav { text-align: right; }")
        outer = QVBoxLayout(root)
        outer.setContentsMargins(0, 0, 0, 0)
        outer.setSpacing(0)
        if getattr(self, "_header_language", None) != self.language:
            self._create_header()
        self._update_header()
        body = QHBoxLayout()
        body.setSpacing(0)
        sidebar = QFrame()
        self.service_sidebar = sidebar
        sidebar.setObjectName("sidebar")
        sidebar.setFixedWidth(238)
        rail = QVBoxLayout(sidebar)
        rail.setContentsMargins(14, 18, 14, 12)
        rail.setSpacing(4)
        rail.addWidget(label(self.text("module_label"), "eyebrow"))
        rail.addSpacing(10)
        nav_scroll = QScrollArea()
        nav_scroll.setWidgetResizable(True)
        nav_scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        nav_content = QWidget()
        nav_layout = QVBoxLayout(nav_content)
        nav_layout.setContentsMargins(0, 0, 0, 0)
        nav_layout.setSpacing(4)
        self.nav_buttons = {}
        for i, module in enumerate(MODULE_IDS):
            if module in ("gimbal_errors", "device_modes"):
                continue
            title = self.catalog["modules"][module]
            button = NavigationButton(self.text("boards_short") if module == "board_schematics" else title)
            button.setObjectName("nav")
            button.setIcon(icon(i, "#0f766e" if module == self.module_id else "#6b858c"))
            button.setIconSize(QSize(21, 21))
            button.setCheckable(True)
            button.setChecked(module == self.module_id and not self._bridge_selected)
            button.setToolTip(title)
            button.setEnabled(self.module_enabled(module))
            button.setAccessibleName(title)
            button.clicked.connect(lambda checked=False, m=module: self.select_module(m))
            button.setFixedHeight(38)
            self.nav_buttons[module] = button
            nav_layout.addWidget(button)
        nav_layout.addStretch()
        nav_scroll.setWidget(nav_content)
        rail.addWidget(nav_scroll, 1)
        rail.addWidget(line())
        rail.addSpacing(8)
        rail.addWidget(label("OSDSS / 0.1", "accent"))
        rail.addWidget(label(self.text("footer"), "muted", wrap=True))
        self.usb_bridge_button = QPushButton(BRIDGE_STRINGS[self.language]["title"])
        self.usb_bridge_button.setObjectName("usbBridgeButton")
        self.usb_bridge_button.setCheckable(True)
        self.usb_bridge_button.setChecked(self._bridge_selected)
        self.usb_bridge_button.clicked.connect(self.open_usb_bridge)
        rail.addWidget(self.usb_bridge_button)
        self.diagnostics_button = QPushButton(self.text("diagnostics_title"))
        self.diagnostics_button.clicked.connect(self.open_diagnostics)
        self.diagnostics_button.setEnabled(self.journal is not None)
        rail.addWidget(self.diagnostics_button)
        self.registration_card, registration_box = box("card", 10, 4)
        self.registration_card.setAccessibleName(self.text("registration_card_title"))
        self.registration_title = ElidedLabel(self.text("registration_card_title"), "eyebrow")
        self.registration_name = ElidedLabel()
        self.registration_location = ElidedLabel(name="muted")
        self.registration_sharing = ElidedLabel(name="muted")
        self.registration_edit = QPushButton(self.text("registration_card_edit"))
        self.registration_edit.setObjectName("plain")
        self.registration_edit.clicked.connect(self.edit_registration)
        for item in (self.registration_title, self.registration_name, self.registration_location,
                     self.registration_sharing, self.registration_edit):
            registration_box.addWidget(item)
        rail.addWidget(self.registration_card)
        self.refresh_registration_card()
        body.addWidget(sidebar)
        page = QWidget()
        content = QVBoxLayout(page)
        content.setContentsMargins(20, 16, 20, 10)
        content.setSpacing(12)
        content.setSizeConstraint(QLayout.SizeConstraint.SetMinimumSize)
        self.workspace_header = QWidget()
        head = QHBoxLayout(self.workspace_header)
        head.setContentsMargins(0, 0, 0, 0)
        titles = QVBoxLayout()
        titles.setSpacing(4)
        titles.addWidget(label(self.text("workspace"), "eyebrow"))
        titles.addWidget(label(self.catalog["modules"][self.module_id], "title", wrap=True))
        titles.addWidget(label("CP2112 / SMBus" if self.module_id == "battery" and not self.demo_only else self.text("subtitle"), "muted"))
        head.addLayout(titles, 1)
        action_caption = ("close_demo" if self.demo else "open_demo") if self.demo_only else "service_title"
        demo_btn = QPushButton(self.text(action_caption))
        self.service_button = demo_btn
        demo_btn.setObjectName("primary")
        demo_btn.setVisible(self.demo_only)
        if self.demo_only:
            demo_btn.clicked.connect(self.toggle_demo)
        head.addWidget(demo_btn, 0, Qt.AlignmentFlag.AlignVCenter)
        content.addWidget(self.workspace_header)
        overview = QHBoxLayout()
        overview.setSpacing(12)
        hero, hero_box = box("hero", 16, 6)
        hero.setFixedHeight(166)
        hero_row = QHBoxLayout()
        aircraft = QVBoxLayout()
        aircraft.setSpacing(6)
        aircraft.addWidget(label(self.text("selected_model" if self.demo_only else "auto_device"), "eyebrow"))
        has_profile = self.demo_only or self.detected is not None
        aircraft.addWidget(label(self.profile_data["name"] if has_profile else self.text("auto_waiting"), "model", wrap=True))
        aircraft.addWidget(label(f'{self.profile_data["model_code"] if has_profile else "—"}   /   {self.text("aircraft_family")}', "accent"))
        aircraft.addStretch()
        if self.demo_only:
            self.model_picker = QComboBox()
            self.model_picker.setAccessibleName(self.text("selected_model"))
            for model_id in MODEL_IDS:
                data = json.loads((ROOT / "src/drone_service/profiles" / f"{model_id}.json").read_text(encoding="utf-8"))
                self.model_picker.addItem(data["name"], model_id)
            self.model_picker.setCurrentIndex(MODEL_IDS.index(self.model_id))
            self.model_picker.currentIndexChanged.connect(self.change_model)
            aircraft.addWidget(self.model_picker)
        else:
            self.model_picker = None
        hero_row.addLayout(aircraft, 1)
        hero_row.addWidget(AircraftDrawing(self.model_id if has_profile else None), 0, Qt.AlignmentFlag.AlignVCenter)
        hero_box.addLayout(hero_row)
        overview.addWidget(hero, 2)
        connection, connection_box = box(margins=16, spacing=8)
        connection.setMinimumWidth(250)
        connection.setMinimumHeight(166)
        connection_box.addWidget(label(self.text("connection"), "eyebrow"))
        self.connection_detail = label(self.text("demo_hint" if self.demo else "connection_hint") if self.demo_only else self.text("auto_device"), "muted", wrap=True)
        connection_box.addWidget(self.connection_detail)
        connection_box.addWidget(line())
        for key, field in (("firmware", "firmware_version"), ("fw_arb_label", "arb_version"), ("serial", "serial_number")):
            row = QHBoxLayout()
            row.addWidget(label(self.text(key), "muted"))
            row.addStretch()
            value = (self.detected or {}).get(field)
            row.addWidget(label(str(value) if value is not None else self.text("unavailable")))
            connection_box.addLayout(row)
        overview.addWidget(connection, 1)
        content.addLayout(overview)
        middle = QHBoxLayout()
        middle.setSpacing(12)
        operations, operations_box = box(margins=16, spacing=8)
        operations_box.setAlignment(Qt.AlignmentFlag.AlignTop)
        operations_box.addWidget(label(self.text("operation_title"), "heading"))
        if self.module_id == "vision_tof":
            operations_box.addWidget(label(self.text("vision_tof_in_progress"), "muted", wrap=True))
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        rows = QWidget()
        rows_box = QVBoxLayout(rows)
        rows_box.setContentsMargins(0, 0, 2, 0)
        rows_box.setSpacing(6)
        self.operation_buttons = []
        gimbal_page = self.module_id in ("gimbal_calibration", "advanced_gimbal_calibration")
        if gimbal_page:
            cards = QGridLayout()
            cards.setObjectName("gimbalCards")
            cards.setColumnStretch(0, 1)
            cards.setColumnStretch(1, 1)
            cards.setSpacing(6)
            rows_box.addLayout(cards)
        for operation_id in self.profile_data["modules"][self.module_id]:
            if self.detected and not self.demo_only and not self.service_action_for(operation_id):
                continue
            if not has_profile and gimbal_page and operation_id != "calibrate":
                continue
            if gimbal_page and operation_id == "calibrate":
                title = self.text("service_gimbal_classic" if self.module_id == "gimbal_calibration" else "service_advanced_gimbal")
                view = QPushButton(title)
                view.setObjectName("calibrationCard")
                view.setMinimumHeight(52)
                view.setIcon(icon(0, "#187c70"))
                view.clicked.connect(lambda: self.activate_operation("calibrate"))
                self.operation_buttons.append(view)
                cards.addWidget(view, 0, 0, 1, 2)
                continue
            item = QFrame()
            item.setMinimumHeight(50)
            row = QHBoxLayout(item)
            row.setContentsMargins(0, 5, 0, 5)
            names = QVBoxLayout()
            names.setSpacing(4)
            operation_caption = label(self.operation_text(operation_id), wrap=True)
            operation_caption.setToolTip(operation_id)
            names.addWidget(operation_caption)
            machine_name = label(operation_id, "muted")
            machine_name.setStyleSheet("font-family: Consolas; font-size: 10px; color: #60727b;")
            names.addWidget(machine_name)
            machine_name.hide()
            row.addLayout(names, 1)
            view = QPushButton(self.text("details" if self.demo_only else "service_open"))
            view.clicked.connect(lambda checked=False, op=operation_id: self.activate_operation(op))
            self.operation_buttons.append(view)
            row.addWidget(view)
            rows_box.addWidget(item)
        if self.detected and not self.operation_buttons and self.module_id != "vision_tof":
            rows_box.addWidget(label(self.text("service_empty"), "muted", wrap=True))
        if gimbal_page:
            profile_codes = self.profile_data.get("gimbal_error_codes", ()) if has_profile else (
                ("40021", "40011", "10016", "10017") if self.module_id == "gimbal_calibration"
                else ("40021", "10016", "10017"))
            for position, code in enumerate(c for c in ("40021", "40011", "10016") if c in profile_codes):
                card, details = box(margins=10, spacing=3)
                card.setObjectName("gimbalErrorCard")
                caption = "10016 / 10017" if code == "10016" and "10017" in profile_codes else code
                details.addWidget(label(caption, "accent"))
                details.addWidget(label(self.text("gimbal_error_" + code), "muted", wrap=True))
                cards.addWidget(card, 1 + position // 2, position % 2)
        rows_box.addStretch()
        scroll.setWidget(rows)
        operations_box.addWidget(scroll, 1)
        middle.addWidget(operations, 2)
        context, context_box = box(margins=16, spacing=8)
        context.setMinimumWidth(250)
        context_box.addWidget(label(self.text("profile"), "heading"))
        context_box.addWidget(label(self.text("local_profile"), "muted"))
        context_box.addWidget(line())
        model_row = QHBoxLayout()
        model_row.addWidget(label(self.text("model_code"), "muted"))
        model_row.addStretch()
        model_row.addWidget(label(self.profile_data["model_code"], "accent"))
        context_box.addLayout(model_row)
        context_box.addStretch()
        context_box.addWidget(label(self.text("axis"), "eyebrow"))
        axes = QHBoxLayout()
        for key in ("yaw", "pitch", "roll"):
            col = QVBoxLayout()
            col.addWidget(label(self.text(key), "muted"))
            value = label("—", "heading")
            col.addWidget(value)
            axes.addLayout(col)
        context_box.addLayout(axes)
        context_box.addWidget(label(self.text("angle_note"), "muted"))
        middle.addWidget(context, 1)
        if not self.demo_only and not self.detected:
            context.hide()
        self.firmware_panel = None
        if self.module_id in {"firmware", "board_schematics", "battery"} and not self.demo_only:
            self.operation_buttons = []
            while middle.count():
                item = middle.takeAt(0)
                if item.widget() is not None:
                    item.widget().deleteLater()
            firmware_card, firmware_box = box(margins=16, spacing=8)
            if self.module_id == "board_schematics":
                from board_panel import BoardPanel
                self.board_panel = BoardPanel(self.model_id if self.detected else None, self.words,
                                             ROOT / "assets/board-library", firmware_card, language=self.language)
                if self._board_browsing_selection is not None:
                    self.board_panel.restore_browsing_selection(self._board_browsing_selection)
                self.board_panel.expanded_view_changed.connect(self.set_board_expanded)
                firmware_box.addWidget(self.board_panel)
                self.service_button.hide()
                hero.hide()
                connection.hide()
            elif self.module_id == "battery":
                from battery_panel import BatteryPanel
                self.battery_panel = BatteryPanel(self.words, ROOT / "assets/battery-pinouts",
                                                  firmware_card, journal=self.journal)
                self.battery_panel.busy_changed.connect(self.set_firmware_busy)
                if self._battery_session is not None:
                    self.battery_panel.restore_session(self._battery_session)
                firmware_box.addWidget(self.battery_panel)
                hero.hide()
                connection.hide()
                self.service_button.hide()
            elif self.detected:
                from firmware_panel import FirmwarePanel
                self.firmware_panel = FirmwarePanel(
                    self.model_id, self.words,
                    ROOT / "assets/gimbal-calibration-firmware/catalog.json", firmware_card,
                    local_records=self._local_firmware_records)
                self.firmware_panel.busy_changed.connect(self.set_firmware_busy)
                firmware_box.addWidget(self.firmware_panel)
                if self.live_catalog_enabled and self.firmware_panel.supports_drive:
                    QTimer.singleShot(0, self.firmware_panel, self.firmware_panel.refresh)
            else:
                firmware_box.addWidget(label(self.text("auto_waiting"), "heading", wrap=True))
            middle.addWidget(firmware_card)
        content.addLayout(middle, 1)
        log_frame, log_box = box(margins=12, spacing=6)
        log_frame.setFixedHeight(120)
        log_header = QHBoxLayout()
        log_header.addWidget(label(self.text("log"), "heading"))
        log_header.addStretch()
        clear = QPushButton(self.text("clear_log"))
        clear.setObjectName("plain")
        clear.clicked.connect(self.clear_log)
        log_header.addWidget(clear)
        log_box.addLayout(log_header)
        self.log = QTextEdit()
        self.log.setReadOnly(True)
        log_box.addWidget(self.log)
        content.addWidget(log_frame)
        if self.module_id in {"board_schematics", "battery"} and not self.demo_only:
            log_frame.hide()
        foot = QHBoxLayout()
        foot.addWidget(label(self.text("boards_short") if self.module_id == "board_schematics" and not self.demo_only else
                             "CP2112 / SMBus" if self.module_id == "battery" and not self.demo_only else
                             "●  " + self.text("preview_note" if self.demo_only else "live_note"), "muted", wrap=True), 1)
        foot.addWidget(author_link())
        foot.addSpacing(16)
        foot.addWidget(label("PYTHON / Qt", "eyebrow"))
        page_shell = QWidget()
        page_shell_box = QVBoxLayout(page_shell)
        page_shell_box.setContentsMargins(0, 0, 0, 0)
        page_shell_box.setSpacing(0)
        self.workspace_scroll = None
        if self.module_id in {"board_schematics", "battery"} and not self.demo_only:
            # The embedded viewer owns its scrolling and must fit the available
            # canvas instead of propagating table size hints to an outer scroll.
            content.setSizeConstraint(QLayout.SizeConstraint.SetNoConstraint)
            page.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Ignored)
            page_shell_box.addWidget(page, 1)
        else:
            self.workspace_scroll = QScrollArea()
            self.workspace_scroll.setWidgetResizable(True)
            self.workspace_scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
            self.workspace_scroll.setWidget(page)
            page_shell_box.addWidget(self.workspace_scroll, 1)
        foot.setContentsMargins(20, 6, 20, 10)
        page_shell_box.addLayout(foot)
        if self._bridge_selected:
            page_shell.setParent(root)
            page_shell.hide()
            from usb_bridge_panel import UsbBridgePanel
            if self.usb_bridge_panel is None:
                self.usb_bridge_panel = UsbBridgePanel(role="technician", language=self.language,
                                                       offline=self._bridge_offline)
                self.usb_bridge_panel.remote_session_started.connect(self.begin_remote_session)
                self.usb_bridge_panel.remote_attachment_changed.connect(self.bind_remote_attachment)
                self.usb_bridge_panel.remote_attachment_lost.connect(self.lose_remote_attachment)
                self.usb_bridge_panel.session_ended.connect(self.end_remote_session)
                self.usb_bridge_panel.customer_mode_requested.connect(self.open_customer_mode)
                self.usb_bridge_panel.action_recorded.connect(self.record_bridge_action)
            self.usb_bridge_panel.set_language(self.language)
            body.addWidget(self.usb_bridge_panel, 1)
            self.usb_bridge_panel.show()
        else:
            body.addWidget(page_shell, 1)
        outer.addLayout(body, 1)
        old = self.takeCentralWidget()
        self.setCentralWidget(root)
        if old is not None:
            old.deleteLater()
        self.render_log()
        if not self.demo_only:
            self._update_detection_controls()
        self.centralWidget().setEnabled(self.registration_ready)
        self.brand_bar.setEnabled(self.registration_ready)
        self.set_board_expanded(self._board_expanded)

    def set_board_expanded(self, expanded):
        self._board_expanded = bool(expanded and self.board_panel is not None)
        for widget in (self.service_sidebar, self.workspace_header):
            widget.setVisible(not self._board_expanded)
        if self.board_panel is not None:
            self.board_panel.set_expanded_view(self._board_expanded)
            self.board_panel.schedule_view_fit()

    def add_log(self, key, extra=""):
        self.events.append((datetime.now().strftime("%H:%M:%S"), key, extra))
        self.render_log()

    def render_log(self):
        self.log.setPlainText("\n".join(f"{time}   ›   {self.text(key)}{(' · ' + extra) if extra else ''}" for time, key, extra in self.events[-100:]))
        scrollbar = self.log.verticalScrollBar()
        scrollbar.setValue(scrollbar.maximum())

    def clear_log(self):
        self.events.clear()
        self.render_log()

    def open_usb_bridge(self):
        if self.firmware_busy or not self.registration_ready:
            return
        self._bridge_selected = True
        self.build()

    def open_customer_mode(self):
        """Open the same application in its small customer connection mode."""
        arguments = [sys.executable]
        if not getattr(sys, "frozen", False):
            arguments.append(str(HERE / "main.py"))
        arguments.extend(["--customer", "--language", self.language])
        if self._bridge_offline:
            arguments.append("--demo")
        launch_options = {}
        if getattr(sys, "frozen", False):
            # A standalone customer window owns its extraction even after the
            # technician window exits. Never change the running GUI's environment.
            launch_options = {"env": {**os.environ, "PYINSTALLER_RESET_ENVIRONMENT": "1"},
                              "cwd": str(Path(sys.executable).parent)}
        try:
            subprocess.Popen(arguments, shell=False,
                             creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0), **launch_options)
        except OSError:
            QMessageBox.warning(self, "OSDSS", BRIDGE_STRINGS[self.language]["customer_mode_launch_error"])

    def record_bridge_action(self, action, outcome):
        if self.journal is not None:
            self.journal.record("usb_bridge_activity", operation=action,
                                status="failed" if outcome.startswith("error.") or outcome == "failed" else "info",
                                summary={"stage": action, "status": outcome})

    def _bridge_shutdown_finished(self, success):
        if success:
            QTimer.singleShot(0, self.close)
        else:
            self._closing = False
            if not self.demo_only and self.registration_ready:
                self.detection_timer.start()
            QMessageBox.warning(self, "USB Bridge", BRIDGE_STRINGS[self.language]["cleanup_failed"])

    def open_diagnostics(self):
        if self.journal is None or self.firmware_busy or not self.registration_ready:
            return
        from diagnostics_panel import DiagnosticsDialog
        dialog = DiagnosticsDialog(self.journal, self.uploader, self.words, self)
        try:
            dialog.exec()
        finally:
            dialog.deleteLater()
            self.refresh_registration_card()

    def _registration_location(self, registration):
        key = (registration.country, registration.city, self.language)
        if key not in self._registration_location_cache:
            country_name = registration.country
            if country_name:
                try:
                    from drone_service.locations import LocationCatalog, normalize_search
                    query = normalize_search(country_name)
                    matches = [country for country in LocationCatalog().countries(self.language)
                               if query in {normalize_search(name) for name in
                                            (country.code, country.name, country.native, *country.aliases,
                                             *country.translations.values())}]
                    if len(matches) == 1:
                        country_name = matches[0].display_name(self.language)
                except (OSError, ValueError):
                    pass  # Retain saved text when optional offline display data is unavailable.
            self._registration_location_cache[key] = " · ".join(
                part for part in (country_name, registration.city) if part)
        return self._registration_location_cache[key]

    def refresh_registration_card(self):
        """Refresh saved local preferences only; do not probe or contact a server."""
        registration = self.uploader.registration if self.uploader is not None else None
        available = self.journal is not None and registration is not None
        self.registration_location.setVisible(available)
        self.registration_sharing.setVisible(available)
        if available:
            self.registration_name.setText(registration.computer_name or self.text("registration_card_unnamed"))
            self.registration_location.setText(self._registration_location(registration)
                                               or self.text("registration_card_no_location"))
            self.registration_sharing.setText(self.text(
                "registration_card_on" if registration.required_registration_complete else "registration_card_off"))
        else:
            self.registration_name.setText(self.text("registration_card_unavailable"))
        self.registration_edit.setEnabled(bool(available and not self.firmware_busy and not self._service_active
                                               and self.uploader.worker is None))
        if self.centralWidget() is not None:
            self.centralWidget().setEnabled(self.registration_ready)

    def edit_registration(self):
        if (self.journal is None or self.uploader is None or self.uploader.registration is None
                or self.firmware_busy or self._service_active or self.uploader.worker is not None):
            return
        from diagnostics_panel import RegistrationDialog
        dialog = RegistrationDialog(self.uploader.registration, self.journal, self.uploader, self.words, self)
        try:
            dialog.exec()
        finally:
            dialog.deleteLater()
            self.refresh_registration_card()

    def first_registration(self):
        from diagnostics_panel import RegistrationDialog, PRODUCTION_ENDPOINT
        if self.uploader is None or self.uploader.registration is None or self.journal is None:
            QMessageBox.critical(self, self.text("registration_title"), self.text("registration_error"))
            self.close()
            return False
        if self.uploader.registration.required_registration_complete:
            try:
                self.journal.configure_sharing(True, PRODUCTION_ENDPOINT)
                self.journal.installation_id = self.uploader.registration.installation_id
                self.refresh_registration_card()
                return True
            except (OSError, ValueError) as error:
                self.journal.last_error = str(error)
        dialog = RegistrationDialog(self.uploader.registration, self.journal, self.uploader, self.words, self)
        try:
            dialog.exec()
        finally:
            dialog.deleteLater()
            self.refresh_registration_card()
        ready = self.uploader.registration_ready
        if not ready:
            self.close()
        return ready

    def change_model(self, index):
        if not self.demo_only or index < 0 or self.firmware_busy or not self.registration_ready:
            return
        self.model_id = self.model_picker.itemData(index)
        self.demo = False
        self.build()
        self.add_log("selected", self.profile_data["name"])

    def change_language(self, index):
        if index < 0 or self.firmware_busy:
            return
        self.language = self.language_picker.itemData(index)
        if self.journal is not None:
            self.journal.language = self.language
        self.build()

    def gimbal_module_for_profile(self):
        status = self.profile_data["modules"]["advanced_gimbal_calibration"]["calibrate"]["status"]
        return "advanced_gimbal_calibration" if status in {"experimental", "verified"} else "gimbal_calibration"

    def gimbal_menu_enabled(self, module_id):
        return self.demo_only or not self.detected or module_id == self.gimbal_module_for_profile()

    def module_enabled(self, module_id):
        if self.demo_only or not self.detected:
            return True
        if module_id in ("board_schematics", "battery", "firmware", "vision_tof"):
            return True  # These pages also provide a local library, a guide or a separate adapter.
        if module_id in ("gimbal_calibration", "advanced_gimbal_calibration"):
            return self.gimbal_menu_enabled(module_id)
        return any(
            item["status"] in {"experimental", "verified"}
            for item in self.profile_data["modules"][module_id].values()
        )

    def select_module(self, module_id):
        if module_id == "usb_bridge":
            self.open_usb_bridge()
            return
        if self.firmware_busy or not self.registration_ready:
            return
        if not self.module_enabled(module_id):
            return
        self._bridge_selected = False
        self.module_id = module_id
        self.build()
        self.add_log("module_selected", self.catalog["modules"][module_id])

    def set_firmware_busy(self, busy):
        self.firmware_busy = busy
        for control in (self.model_picker, self.language_picker, self.service_button,
                        *self.nav_buttons.values()):
            if control is not None:
                control.setEnabled(not busy)
        if not self.demo_only:
            self._update_detection_controls()
        self.refresh_registration_card()
        if not busy and self._deferred_detection_build:
            QTimer.singleShot(0, self._finish_detection_build)

    def closeEvent(self, event):
        if self.firmware_busy:
            event.ignore()
            return
        if self.usb_bridge_panel is not None:
            panel = self.usb_bridge_panel
            if panel.active or panel.busy:
                if not self._closing:
                    answer = QMessageBox.question(self, "USB Bridge", BRIDGE_STRINGS[self.language]["end_confirm"],
                                                  QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No)
                    if answer == QMessageBox.StandardButton.Yes:
                        self._closing = True
                        self.detection_timer.stop()
                        panel.shutdown(self._bridge_shutdown_finished)
                event.ignore()
                return
        if self._detection_thread is not None or self._discovery_thread is not None:
            self._closing = True
            self.detection_timer.stop()
            event.ignore()
            return
        if self.uploader is not None and self.uploader.worker is not None:
            self._closing = True
            self.detection_timer.stop()
            self.uploader.timer.stop()
            event.ignore()
            return
        self.detection_timer.stop()
        self.registration_card_timer.stop()
        if self.uploader is not None:
            self.uploader.timer.stop()
        super().closeEvent(event)

    def _update_detection_controls(self):
        probing = self._detection_thread is not None
        idle = not probing and not self.firmware_busy and not self._service_active
        if self.model_picker is not None:
            self.model_picker.setEnabled(idle)
        if not self.demo_only:
            self.redetect_button.setEnabled(idle and self.registration_ready and self._discovery_thread is None)
            for op, button in self.mode_buttons.items():
                action = self.profile_data["modules"]["device_modes"][op]
                connected = self.detected is not None and self.detected["profile_id"] == self.profile_data["id"]
                implemented = action["status"] in {"experimental", "verified"}
                supported = action["reference"]["state"] == "declared" or implemented
                button.setVisible(connected and supported and action["status"] != "unsupported")
                runnable = connected and implemented
                if runnable:
                    from service_panel import available_actions
                    runnable = op.replace("_", "-") in available_actions(self.model_id)
                button.setEnabled(bool(runnable and idle and self.registration_ready))
                reason = "unsupported" if action["status"] == "unsupported" else "factory_unavailable"
                button.setToolTip(self.text(op if runnable else reason if self.detected else "auto_waiting"))
        self.service_button.setEnabled(idle and bool(self.detected))
        self.service_button.setText(self.text("service_title"))
        for module_id, button in self.nav_buttons.items():
            button.setEnabled(not self.firmware_busy and self.module_enabled(module_id))
        if self.firmware_panel is not None:
            self.firmware_panel.setEnabled(not probing)
        for button in self.operation_buttons:
            button.setEnabled(not self.firmware_busy and not self._service_active and (not self.detected or not probing))

    def _connection_caption(self, key):
        if self.detected:
            endpoint = self.detected["endpoint"]
            transport = endpoint.locator if endpoint.kind == "serial" else "libusb"
            return f"●  {self.profile_data['name']} · {transport}"
        return "●  " + self.text(key)

    def _finish_detection_build(self):
        if self._deferred_detection_build and not self._service_active and not self.firmware_busy:
            self._deferred_detection_build = False
            self.build()

    def _clear_remote_detection(self):
        self._detection_generation += 1
        self._invalidate_remote_operations()
        self._remote_binding = None
        self.apply_detection({"status": "waiting", "errors": []}, remote=True)

    def _invalidate_remote_operations(self):
        self._remote_cancelled.set()
        self._remote_cancelled = threading.Event()
        self.remote_binding_invalidated.emit()

    def begin_remote_session(self):
        self._remote_scope = True
        self._remote_attachment = None
        self._selected_endpoint = None
        self._clear_remote_detection()

    def bind_remote_attachment(self, attachment):
        if not self._remote_scope:
            return
        self._selected_endpoint = None
        self._clear_remote_detection()
        self._remote_attachment = dict(attachment)
        self.start_detection()

    def lose_remote_attachment(self):
        if self._remote_scope:
            self._remote_attachment = None
            self._selected_endpoint = None
            self._clear_remote_detection()

    def end_remote_session(self):
        self._remote_attachment = None
        self._selected_endpoint = None
        self._clear_remote_detection()
        self._remote_scope = False
        # Local discovery may resume only after explicit session cleanup, never
        # as a fallback while a remote connection is pending or lost.

    def remote_operation_context(self):
        """Capture the user's exact target and cancellation token for a dialog.

        The blocking live check runs in its operation worker, not the UI thread.
        It rechecks endpoint presence and device identity before service I/O.
        """
        if self._selected_endpoint is None and not self._remote_scope:
            return None
        cancelled = self._remote_cancelled
        endpoint = self._selected_endpoint
        detected = dict(self.detected or {})

        def active():
            return not cancelled.is_set() and endpoint is not None and detected.get("endpoint") == endpoint

        def guard():
            from drone_service.device_selection import detect_selected_device, endpoint_present
            if not active() or not endpoint_present(endpoint):
                raise RuntimeError("Selected connection is no longer available")
            current = detect_selected_device(endpoint, baudrate=detected.get("baudrate", 115200),
                                             expected_identity=detected)
            if current.get("status") != "detected" or current.get("endpoint") != endpoint or not active():
                raise RuntimeError("Selected device identity is no longer valid")
            return True

        return {"endpoint": detected.get("endpoint"), "baudrate": detected.get("baudrate", 115200),
                "profile_id": detected.get("profile_id"), "guard": guard, "active": active}

    def check_connection(self):
        """Poll Windows for presence without reopening an identified aircraft."""
        if self._closing or self.demo_only or not self.registration_ready or self._service_active or self.firmware_busy:
            return
        if self._discovery_thread is not None or self._detection_thread is not None:
            return
        if not self.detected:
            self.start_detection()
            return
        from drone_service.device_selection import endpoint_present
        endpoint = self.detected["endpoint"]
        generation, remote = self._detection_generation, self._remote_scope
        worker = DetectionWorker(self, detector=lambda: endpoint_present(endpoint, raise_errors=True))
        self._discovery_thread = worker
        self.redetect_button.setEnabled(False)

        def observed(present):
            if generation != self._detection_generation or endpoint != self._selected_endpoint or remote != self._remote_scope:
                return
            if present is False and self._missing_endpoint == endpoint:
                self._accept_detection({"status": "waiting", "errors": []}, generation, remote)
            else:
                self._missing_endpoint = endpoint if present is False else None

        def finished():
            self._discovery_thread = None
            if self._closing:
                self.close()
            else:
                self._update_detection_controls()

        worker.result_ready.connect(observed)
        worker.finished.connect(finished)
        worker.finished.connect(worker.deleteLater)
        worker.start()

    def start_detection(self):
        if (not self.registration_ready or self.demo_only or self._closing or self._detection_thread is not None
                or self._service_active or self.firmware_busy or self._discovery_thread is not None):
            return
        generation, remote = self._detection_generation, self._remote_scope
        attachment = dict(self._remote_attachment or {})
        if remote and not attachment:
            return

        def detector():
            if not remote:
                from drone_service.device_detection import detect_device
                return detect_device()
            from drone_service.usb_bridge_binding import resolve_imported_endpoint
            from drone_service.device_selection import detect_selected_device
            binding = resolve_imported_endpoint(attachment)
            if binding.status != "resolved":
                return {"status": "waiting", "errors": []}
            result = detect_selected_device(binding.endpoint, baudrate=binding.baudrate)
            if result.get("endpoint") != binding.endpoint:
                return {"status": "waiting", "errors": []}
            return result
        worker = DetectionWorker(self, detector=detector)
        self._detection_thread = worker
        worker.result_ready.connect(lambda result: self._accept_detection(result, generation, remote))
        worker.finished.connect(lambda: self._detection_finished(worker, generation))
        worker.finished.connect(worker.deleteLater)
        self._update_detection_controls()
        worker.start()

    def _accept_detection(self, result, generation, remote):
        if self._closing or generation != self._detection_generation or remote != self._remote_scope:
            return
        endpoint = result.get("endpoint") if result.get("status") == "detected" else None
        if self._selected_endpoint != endpoint:
            self._invalidate_remote_operations()
        self._selected_endpoint = endpoint
        self.apply_detection(result, remote=remote)

    def _displayed_identity(self):
        seen = self.detected or {}
        return (self.detection_status, seen.get("profile_id"), seen.get("endpoint"),
                seen.get("firmware_version"), seen.get("serial_number"), seen.get("arb_version"))

    def apply_detection(self, result, *, remote=False):
        if self._remote_scope and not remote:
            return
        status = result.get("status", "waiting")
        previous = self._displayed_identity()
        self._missing_endpoint = None
        self.detection_status = status
        self.detected = result if status == "detected" else None
        if self.journal is not None:
            self.journal.set_device(self.detected)
            errors = result.get("errors") or []
            error_key = repr(errors)
            if errors and error_key != getattr(self, "_last_detection_error", None):
                self.journal.record("device_detection_failed", status="failed", error="; ".join(map(str, errors)))
            self._last_detection_error = error_key
        if self.detected:
            self.model_id = self.detected["profile_id"]
        current = self._displayed_identity()
        if previous != current:
            if self._service_active or self.firmware_busy:
                self._deferred_detection_build = True
                self._update_detection_controls()
            elif self.board_panel is not None or self.battery_panel is not None:
                # Library browsing is independent of the connected aircraft.
                # Keep the current document and the user's collection selection.
                self.profile_data = json.loads((ROOT / "src/drone_service/profiles" / f"{self.model_id}.json").read_text(encoding="utf-8"))
                if self.board_panel is not None:
                    self.board_panel.set_profile(self.model_id if self.detected else None)
                self._update_detection_controls()
            else:
                self.build()
        self._update_header()
        if self.detected:
            version = self.detected.get("firmware_version") or self.text("diagnostics_firmware_unknown")
            self.connection_detail.setText(self.detected["endpoint"].locator + " · " + version)
        elif result.get("model_code"):
            self.connection_detail.setText(result["model_code"])
        else:
            self.connection_detail.setText(self.text("auto_waiting"))

    def _detection_finished(self, worker=None, generation=None):
        if worker is not None and self._detection_thread is not worker:
            return
        self._detection_thread = None
        self._update_detection_controls()
        if self._closing:
            self.close()

    def toggle_demo(self):
        if not self.demo_only:
            return
        self.demo = not self.demo
        self.build()
        self.add_log("demo_opened" if self.demo else "demo_closed")

    def service_action_for(self, operation_id):
        data = self.profile_data["modules"][self.module_id][operation_id]
        if data["status"] not in {"experimental", "verified"}:
            return None
        code = self.profile_data["model_code"]
        if self.module_id == "parameters" and code in {"WM231", "WM232", "WM162", "WA140"}:
            return {"read": "parameters-read", "write": "parameters-write"}.get(operation_id)
        if self.module_id == "gimbal_calibration" and operation_id == "calibrate":
            return "gimbal-classic"
        if self.module_id == "advanced_gimbal_calibration" and operation_id == "calibrate" and not self._remote_scope and self.gimbal_menu_enabled(self.module_id):
            return "advanced-gimbal"
        return None

    def activate_operation(self, operation_id):
        if not self.registration_ready:
            return
        if not self.demo_only:
            if not self.detected:
                return
            action = self.service_action_for(operation_id)
            if action:
                self.open_service(action)
                return
            if self.module_id == "board_schematics" and operation_id in {"read_document", "search_components"}:
                self.open_board()
                return
        if self.demo_only:
            self.show_details(operation_id)

    def open_service(self, action="info"):
        if not self.registration_ready or self._service_active:
            return
        if self.demo_only:
            return
        if not self.detected:
            self.start_detection()
            return
        if self._detection_thread is not None:
            return
        from service_panel import ServiceDialog
        dialog = ServiceDialog(self.model_id, action, self.words, self)
        context = self.remote_operation_context()
        if context is not None:
            dialog.bind_remote_endpoint(**{key: context[key] for key in ("endpoint", "baudrate", "guard", "active")})
            self.remote_binding_invalidated.connect(dialog.invalidate_remote_binding)
        elif callable(getattr(dialog, "use_detected_endpoint", None)):
            dialog.use_detected_endpoint(self.detected["endpoint"], self.detected.get("baudrate", 115200))
        self.add_log("service_open", action)
        self._service_active = True
        try:
            if action == "gimbal-classic":
                dialog.run_operation()
            dialog.exec()
        finally:
            self._service_active = False
            dialog.deleteLater()
            self._finish_detection_build()

    def open_board(self):
        if self.demo_only or not self.registration_ready:
            return
        path, _ = QFileDialog.getOpenFileName(self, self.text("read_document"), "", "PCB (*.pcb *.kicad_pcb)")
        if not path:
            return
        dialog = None
        operation = self.journal.begin("board-open") if self.journal is not None else None
        try:
            if Path(path).suffix.lower() not in {".pcb", ".kicad_pcb"}:
                raise ValueError("Select a PCB board file.")
            from drone_service.board_widget import BoardWidget
            dialog = QDialog(self)
            dialog.setWindowTitle(self.text("boards_short"))
            dialog.setLayoutDirection(self.centralWidget().layoutDirection())
            dialog.resize(1180, 760)
            layout = QVBoxLayout(dialog)
            layout.addWidget(label(self.text("board_controls_note"), "muted", wrap=True))
            board = BoardWidget(dialog, language="tr" if self.language == "tr" else "en")
            board.setLayoutDirection(Qt.LayoutDirection.LeftToRight)
            board.load_file(path)
            if operation is not None:
                operation.finish()
            layout.addWidget(board, 1)
            footer = QHBoxLayout()
            footer.addWidget(author_link())
            footer.addStretch()
            done = QPushButton(self.text("return_workspace"))
            done.clicked.connect(dialog.accept)
            footer.addWidget(done)
            layout.addLayout(footer)
            self.add_log("detail_opened", Path(path).name)
            dialog.exec()
        except Exception as error:
            if operation is not None:
                operation.finish(error=error)
            QMessageBox.warning(self, self.text("boards_short"), f"{type(error).__name__}: {error}")
        finally:
            if dialog is not None:
                dialog.deleteLater()

    def show_details(self, operation_id):
        self.add_log("detail_opened", operation_id)
        dialog = QDialog(self)
        dialog.setWindowTitle(self.text("details"))
        dialog.setMinimumWidth(500)
        dialog.setLayoutDirection(self.centralWidget().layoutDirection())
        layout = QVBoxLayout(dialog)
        layout.setContentsMargins(28, 28, 28, 28)
        layout.setSpacing(18)
        layout.addWidget(label(self.text("selected_operation"), "eyebrow"))
        layout.addWidget(label(self.operation_text(operation_id), "title", wrap=True))
        layout.addWidget(label(f"{self.profile_data['model_code']} / {self.module_id}.{operation_id}", "accent", wrap=True))
        state = self.profile_data["modules"][self.module_id][operation_id]["status"]
        layout.addWidget(label(self.text("implementation") + ": " + self.text(state)))
        layout.addWidget(label(self.text("preview_detail"), "muted", wrap=True))
        done = QPushButton(self.text("return_workspace"))
        done.setObjectName("primary")
        done.clicked.connect(dialog.accept)
        layout.addWidget(done)
        layout.addWidget(author_link())
        dialog.exec()


def main():
    from drone_service.application_package import dispatch_packaged_action
    special_result = dispatch_packaged_action(sys.argv[1:], ROOT)
    if special_result is not None:
        return special_result
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--language", choices=LANGUAGES, default="tr")
    parser.add_argument("--customer", action="store_true", help="Open the integrated customer connection mode")
    parser.add_argument("--preview-step", type=int, choices=range(4), default=0,
                        help="Customer screenshot/demo step; never connects a device")
    parser.add_argument("--install-usb-support", choices=("server", "client"), help=argparse.SUPPRESS)
    parser.add_argument("--screenshot", type=Path)
    parser.add_argument("--demo", action="store_true", help="Keep service actions offline and enable the demo session toggle")
    parser.add_argument("--module", choices=(*MODULE_IDS, "usb_bridge"), default=MODULE_IDS[0])
    parser.add_argument("--self-check", type=Path, help="Write an offline packaging check report; never open a device")
    parser.add_argument("--check-board", type=Path, help="Load a PCB during the offline packaging self-check")
    parser.add_argument("--board", type=Path, help="Open a local PCB/PDF in the board workspace")
    options = parser.parse_args()
    if options.install_usb_support:
        if options.customer or options.demo or options.screenshot or options.self_check:
            parser.error("Support installation cannot be combined with an application or offline mode")
        from drone_service.usb_bridge_setup import run_support_install
        return run_support_install(options.install_usb_support)
    if options.screenshot and sys.platform != "win32":
        os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
    app = QApplication(sys.argv[:1])
    from drone_service.ui_branding import configure_application_icon
    configure_application_icon(app, ROOT, customer=options.customer)
    if options.screenshot and sys.platform == "win32" and os.environ.get("QT_QPA_PLATFORM") == "offscreen":
        font_root = Path(os.environ.get("WINDIR", r"C:\Windows")) / "Fonts"
        for font_name in ("segoeui.ttf", "segoeuib.ttf", "seguisym.ttf", "consola.ttf", "msyh.ttc", "Nirmala.ttc", "LeelawUI.ttf"):
            font_path = font_root / font_name
            if font_path.is_file():
                QFontDatabase.addApplicationFont(str(font_path))
    app.setOrganizationName("OSDSS")
    app.setApplicationName("OSDSS-Service-Test")
    app.setStyle("Fusion")
    app.setFont(QFont("Segoe UI", 10))
    if options.customer:
        from usb_bridge_panel import UsbBridgeWindow
        offline = bool(options.demo or options.screenshot or options.self_check)
        window = UsbBridgeWindow(role="customer", language=options.language, offline=offline)
        if options.self_check:
            report = {"ok": False, "mode": "customer", "device_opened": False, "network_used": False}
            try:
                if window.panel.client is not None or window.panel.timer.isActive():
                    raise RuntimeError("Customer packaging checks must remain offline")
                for language in LANGUAGES:
                    window.panel.set_language(language)
                    if set(BRIDGE_STRINGS[language]) != set(BRIDGE_STRINGS["en"]):
                        raise RuntimeError("Incomplete customer interface translation")
                if getattr(sys, "frozen", False):
                    from drone_service.usb_bridge_runtime import runtime_file, verify_support_payload
                    runtime_file("cloudflared")
                    verify_support_payload()
                report.update(ok=True, ui_languages=len(LANGUAGES))
            except Exception as error:
                report["error"] = f"{type(error).__name__}: {error}"
            options.self_check.parent.mkdir(parents=True, exist_ok=True)
            options.self_check.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
            return 0 if report["ok"] else 1
        if offline:
            window.panel.show_preview(step=options.preview_step)
        else:
            window.panel.prepare_customer_code()
        window.show()
        if options.screenshot:
            def capture_customer():
                options.screenshot.parent.mkdir(parents=True, exist_ok=True)
                app.exit(0 if window.grab().save(str(options.screenshot)) else 1)
            QTimer.singleShot(250, capture_customer)
        return app.exec()
    if options.self_check:
        report = {"ok": False, "device_opened": False, "network_used": False}
        try:
            from Crypto.Cipher import AES
            import pypdfium2
            import serial
            import hid
            import hashlib
            from drone_service.transport_backends import get_usb_backend
            from drone_service.profiles import load_profile
            from drone_service.board_widget import BoardWidget
            from drone_service.calibration_firmware import load_catalog
            from service_panel import ServiceDialog
            from firmware_panel import FlashDialog
            from battery_panel import read_pinout_catalog
            b'GND'.decode('gb18030')
            AES.new(bytes(16), AES.MODE_ECB).encrypt(bytes(16))
            pdf = pypdfium2.PdfDocument.new()
            pdf.close()
            if get_usb_backend() is None:
                raise RuntimeError("Bundled USB backend could not load")
            profiles = [load_profile(path.stem) for path in (ROOT / "src/drone_service/profiles").glob("*.json")]
            records = load_catalog(ROOT / "assets/gimbal-calibration-firmware/catalog.json")
            library = json.loads((ROOT / "assets/board-library/manifest.json").read_text(encoding="utf-8"))
            board_path = options.check_board
            if board_path is None:
                first_board = next(item for item in library["files"] if item["kind"] == "pcb" and "mini-3-pro" in item["profile_ids"])
                board_path = ROOT / "assets/board-library" / first_board["path"]
            checked_board = BoardWidget(language="tr")
            checked_board.load_file(board_path)
            component = next(key for key, pins in checked_board.model.component_pins.items() if pins)
            checked_board.select_component(component)
            report["pcb"] = {"components": len(checked_board.model.components), "pins": len(checked_board.model.pins),
                             "nets": len(checked_board.model.nets), "selection": checked_board.selection["kind"]}
            checked_board.close()
            checked_board.deleteLater()
            for language in LANGUAGES:
                checked = ReferenceWindow(language, auto_detect=False)
                checked.select_module("firmware")
                checked.select_module("board_schematics")
                checked.select_module("battery")
                if checked.battery_panel.busy or checked.battery_panel.adapter_picker.count() != 1:
                    raise RuntimeError("Battery panel must not probe hardware during packaging checks")
                checked.battery_panel.tabs.setCurrentIndex(3)
                if not checked.battery_panel.connection_view.scene().items():
                    raise RuntimeError("Bundled CP2112 diagram is missing")
                checked._bridge_offline = True
                checked.select_module("usb_bridge")
                bridge_panel = checked.usb_bridge_panel
                if bridge_panel is None or bridge_panel.client is not None or bridge_panel.timer.isActive():
                    raise RuntimeError("Bundled USB Bridge must open offline during packaging checks")
                checked.close()
                checked.deleteLater()
            from drone_service.usb_bridge_runtime import runtime_file, verify_support_payload
            from websockets.asyncio.client import connect as bridge_websocket_connect
            if getattr(sys, "frozen", False):
                from drone_service.application_package import packaged_metadata
                from drone_service.application_updates import customer_package_url
                metadata = packaged_metadata(ROOT)
                customer_package_url(Path(sys.executable).parent)
                report.update(source_commit=metadata["source_commit"], version=metadata["version"],
                              layout=metadata["layout"], sidecar_files_required=False,
                              embedded_source_and_licenses=True)
                verify_support_payload()
                runtime_file("cloudflared")
            report["usb_bridge"] = {"embedded_technician_panel": True, "ui_languages": len(LANGUAGES),
                                    "websocket_loaded": callable(bridge_websocket_connect),
                                    "device_opened": False, "network_used": False}
            pinout_root = ROOT / "assets/battery-pinouts"
            pinouts = read_pinout_catalog(pinout_root)
            for pinout in pinouts:
                data = (pinout_root / pinout["path"]).read_bytes()
                if len(data) != pinout["size_bytes"] or hashlib.sha256(data).hexdigest() != pinout["sha256"]:
                    raise RuntimeError("Bundled battery pinout integrity check failed")
            report["battery"] = {"hid_loaded": True, "pinout_images": len(pinouts),
                                 "connection_diagram": True, "adapter_enumerated": False, "device_opened": False}
            import tempfile
            from drone_service.diagnostics import Journal
            from drone_service.installation_registration import Registration
            from diagnostics_panel import DiagnosticsDialog, RegistrationDialog, UploadController
            with tempfile.TemporaryDirectory(prefix="osdss-self-check-") as diagnostic_root:
                checked_journal = Journal(diagnostic_root)
                checked_registration = Registration(diagnostic_root)
                checked_operation = checked_journal.begin("offline-packaging-check")
                checked_operation.finish(status="unverified")
                recorded = [json.loads(item) for item in checked_journal.path.read_text(encoding="utf-8").splitlines()]
                if recorded[-1]["status"] != "unverified" or checked_registration.consented:
                    raise RuntimeError("Diagnostic packaging check failed")
                checked_host = ReferenceWindow("tr", auto_detect=False, journal=checked_journal, registration=checked_registration)
                for language in LANGUAGES:
                    checked_location = RegistrationDialog(checked_registration, checked_journal, checked_host.uploader,
                                                          STRINGS[language], language=language)
                    if checked_location._location_error or checked_location.country.count() < 200:
                        raise RuntimeError("Bundled country catalog is missing or incomplete")
                    checked_country_count = checked_location.country.count()
                    checked_location.country.setCurrentIndex(checked_location.country.findData("TR"))
                    if checked_location._location_error or checked_location.city.count() == 0:
                        raise RuntimeError("Bundled city catalog did not load")
                    for checked_dialog in (DiagnosticsDialog(checked_journal, checked_host.uploader, STRINGS[language]),
                                           checked_location):
                        checked_dialog.deleteLater()
                checked_host.close()
                checked_host.deleteLater()
                report["diagnostics"] = {"local_journal": True, "registration_default_off": True,
                                          "dialog_languages": len(LANGUAGES), "network_used": False,
                                          "offline_location_pickers": True,
                                          "country_count": checked_country_count}
            report.update(ok=True, ui_languages=len(LANGUAGES), profiles=len(profiles), board_files=len(library["files"]),
                          catalog_records=len(records), native_dependencies_loaded=True)
        except Exception as error:
            report["error"] = f"{type(error).__name__}: {error}"
        options.self_check.parent.mkdir(parents=True, exist_ok=True)
        options.self_check.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
        return 0 if report["ok"] else 1
    from drone_service.diagnostics import Journal
    from drone_service.application_updates import build_identity
    journal = None
    registration = None
    if not options.screenshot and not options.demo:
        journal = Journal(source_commit=build_identity(Path(sys.executable).parent if getattr(sys, "frozen", False) else ROOT),
                          language=options.language,
                          default_endpoint="https://djiservicetool.com/api/osdss/diagnostics")
        journal.install_exception_hooks()
        try:
            from drone_service.installation_registration import Registration
            registration = Registration(journal.root)
            journal.installation_id = registration.installation_id if registration.required_registration_complete else None
        except (OSError, ValueError) as error:
            journal.record("registration_settings_error", status="failed", error=error)
            journal.last_error = str(error)
        journal.record("application_started")
        app.aboutToQuit.connect(lambda: journal.record("application_stopped"))
    production = not options.demo and not options.screenshot
    window = ReferenceWindow(options.language, demo_only=options.demo, auto_detect=False, journal=journal,
                             registration=registration, require_registration=production)
    window.show()
    window._bridge_offline = bool(options.demo or options.screenshot)
    if production:
        if not window.first_registration():
            return 0
        window.live_catalog_enabled = True
        window.detection_timer.start()
        QTimer.singleShot(250, window.start_detection)
    selected_module = "board_schematics" if options.board and not options.demo else options.module
    if selected_module != window.module_id:
        window.select_module(selected_module)
    if options.board and window.board_panel is not None:
        window.board_panel.load_file(options.board)
        if options.screenshot and window.board_panel.current_path is None:
            return 1
    if options.screenshot:
        def capture():
            try:
                options.screenshot.parent.mkdir(parents=True, exist_ok=True)
                saved = window.grab().save(str(options.screenshot))
            except OSError:
                saved = False
            app.exit(0 if saved else 1)
        QTimer.singleShot(150, capture)
    return app.exec()


if __name__ == "__main__":
    raise SystemExit(main())
