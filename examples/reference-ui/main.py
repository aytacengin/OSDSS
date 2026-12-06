"""OSDSS interface with explicit normal-service and local PCB controls.

DJI endpoints are detected and their model queried automatically. Device-changing
service operations still require explicit action. --demo remains offline.
The window and screenshots use the same widgets. Install board-ui and transport
optional dependencies when running from a checkout.
"""
from __future__ import annotations

import argparse
import html
import json
import os
from datetime import datetime
from pathlib import Path
import sys

if getattr(sys, "frozen", False):
    ROOT = Path(sys._MEIPASS)
    HERE = ROOT / "reference-ui"
else:
    HERE = Path(__file__).resolve().parent
    ROOT = HERE.parents[1]
    sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(HERE))
STRINGS = json.loads((HERE / "strings.json").read_text(encoding="utf-8"))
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
from PySide6.QtGui import QColor, QFont, QIcon, QLinearGradient, QPainter, QPainterPath, QPen, QPixmap
from PySide6.QtWidgets import (
    QApplication, QComboBox, QDialog, QFileDialog, QFrame, QHBoxLayout,
    QLabel, QMainWindow, QMessageBox, QPushButton, QScrollArea, QSizePolicy, QTextEdit,
    QVBoxLayout, QWidget, QStyle, QStyleOptionButton, QStylePainter,
)

STYLE = """
QWidget { color: #f2f2f2; font-family: 'Segoe UI'; font-size: 13px; }
QMainWindow, QWidget#root { background: #2b2b2b; }
QFrame#top { background: #303030; border-bottom: 1px solid #484848; }
QFrame#sidebar { background: #303030; border-right: 1px solid #484848; }
QFrame#card { background: #363636; border: 1px solid #515151; border-radius: 14px; }
QFrame#hero { background: #3b3b3b; border: 1px solid #555555; border-radius: 14px; }
QLabel { background: transparent; }
QLabel#brand { font-size: 26px; font-weight: 800; letter-spacing: 2px; }
QLabel#title { font-size: 28px; font-weight: 700; }
QLabel#model { font-size: 25px; font-weight: 650; }
QLabel#heading { font-size: 17px; font-weight: 650; }
QLabel#muted { color: #bdbdbd; }
QLabel#eyebrow { color: #b5b5b5; font-size: 10px; font-weight: 700; letter-spacing: 1.5px; }
QLabel#accent { color: #61ddca; font-weight: 600; }
QLabel#badge { color: #edc583; background: #332c21; border: 1px solid #574832; border-radius: 6px; padding: 6px 10px; font-size: 10px; font-weight: 700; letter-spacing: 1px; }
QLabel#status { color: #dddddd; background: #464646; border-radius: 5px; padding: 4px 8px; font-size: 11px; }
QPushButton { background: #424242; border: 1px solid #626262; border-radius: 7px; padding: 8px 14px; font-weight: 600; }
QPushButton:hover { background: #505050; border-color: #858585; }
QPushButton:focus { border: 1px solid #61ddca; }
QPushButton#primary { color: #092620; background: #65dcc7; border-color: #65dcc7; padding: 11px 19px; }
QPushButton#primary:hover { background: #8ae9d7; }
QPushButton#nav { text-align: left; border: 1px solid transparent; color: #c7c7c7; background: transparent; padding: 10px 9px; font-weight: 400; font-size: 12px; }
QPushButton#nav:hover { color: #f5f5f5; background: #414141; }
QPushButton#nav:checked { color: #72e1d0; background: #183831; border: 1px solid #2e5e53; font-weight: 600; }
QPushButton#plain { background: transparent; border: none; color: #bcbcbc; padding: 4px; }
QComboBox { background: #404040; border: 1px solid #646464; border-radius: 7px; padding: 8px 12px; min-height: 18px; }
QComboBox:hover { border-color: #61ddca; }
QComboBox::drop-down { width: 26px; border: none; }
QComboBox QAbstractItemView { background: #404040; color: #f2f2f2; selection-background-color: #285044; border: 1px solid #646464; padding: 6px; }
QLineEdit, QSpinBox, QDoubleSpinBox { background: #404040; color: #f2f2f2; border: 1px solid #646464; border-radius: 5px; padding: 6px; }
QPlainTextEdit { background: #2b2b2b; color: #e5e5e5; border: 1px solid #515151; border-radius: 5px; padding: 7px; font-family: 'Consolas'; }
QListWidget, QTreeWidget { background: #333333; color: #f2f2f2; border: 1px solid #515151; selection-background-color: #285044; }
QHeaderView::section { background: #404040; color: #f2f2f2; border: 1px solid #515151; padding: 5px; }
QTextEdit { background: transparent; color: #c3c3c3; border: none; font-family: 'Consolas'; font-size: 12px; }
QScrollArea { background: transparent; border: none; }
QScrollArea > QWidget > QWidget { background: transparent; }
QScrollBar:vertical { width: 7px; background: #333333; margin: 2px; }
QScrollBar::handle:vertical { background: #636363; border-radius: 3px; min-height: 25px; }
QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical { height: 0; }
QDialog { background: #363636; }
"""


def label(text, name=None, *, wrap=False):
    item = QLabel(text)
    if name:
        item.setObjectName(name)
    item.setWordWrap(wrap)
    return item


def author_link():
    item = label(f'<a href="{REPOSITORY_URL}" style="color:#65dcc7;text-decoration:none;">coder: aytacengin</a>', "authorLink")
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


def box(name="card", margins=20, spacing=12):
    frame = QFrame()
    frame.setObjectName(name)
    layout = QVBoxLayout(frame)
    layout.setContentsMargins(margins, margins, margins, margins)
    layout.setSpacing(spacing)
    return frame, layout


def line():
    result = QFrame()
    result.setFixedHeight(1)
    result.setStyleSheet("background: #545454;")
    return result


def icon(index=0, color="#bcbcbc"):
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
            p.setBrush(QColor("#303030"))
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


class AircraftDrawing(QWidget):
    """Original vector illustration; schematic artwork, not a product photograph."""

    def __init__(self):
        super().__init__()
        self.setMinimumSize(230, 130)
        self.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)

    def paintEvent(self, event):
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        p.translate(self.width() / 2, self.height() / 2)
        s = min(self.width() / 340, self.height() / 190)
        p.scale(s, s)
        p.setPen(QPen(QColor("#484848"), .7))
        for x in range(-160, 161, 20):
            p.drawLine(x, -80, x, 80)
        for y in range(-80, 81, 20):
            p.drawLine(-160, y, 160, y)
        p.setPen(QPen(QColor("#65847e"), .9))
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

    def run(self):
        try:
            from drone_service.device_detection import detect_device
            result = detect_device()
        except Exception as error:
            result = {"status": "waiting", "errors": [str(error)]}
        self.result_ready.emit(result)


class ReferenceWindow(QMainWindow):
    def __init__(self, language="tr", *, demo_only=False, auto_detect=True, journal=None, registration=None):
        super().__init__()
        if language not in LANGUAGES:
            raise ValueError(f"Unknown interface language: {language}")
        self.language = language
        self.journal = journal
        self.uploader = None
        self._registration_location_cache = {}
        if journal is not None:
            from diagnostics_panel import UploadController
            self.uploader = UploadController(journal, self, registration)
        self.demo_only = bool(demo_only)
        self.firmware_busy = False
        self.firmware_panel = None
        self.board_panel = None
        self.detected = None
        self.detection_status = "waiting"
        self._detection_thread = None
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
        self.detection_timer.timeout.connect(self.start_detection)
        if auto_detect and not self.demo_only:
            self.detection_timer.start()
            QTimer.singleShot(250, self.start_detection)

    def text(self, key):
        return self.words[key]

    def operation_text(self, operation_id):
        return self.text("operation_inspect" if operation_id == "inspect" else operation_id)

    def build(self):
        self.board_panel = None
        self.words = STRINGS[self.language]
        self.setWindowTitle("OSDSS · " + self.text("preview" if self.demo_only else "test_build"))
        self.catalog = json.loads((ROOT / "src/drone_service/locales" / f"{self.language}.json").read_text(encoding="utf-8"))
        self.profile_data = json.loads((ROOT / "src/drone_service/profiles" / f"{self.model_id}.json").read_text(encoding="utf-8"))
        root = QWidget()
        root.setObjectName("root")
        root.setLayoutDirection(Qt.LayoutDirection.RightToLeft if self.language == "ar" else Qt.LayoutDirection.LeftToRight)
        if self.language == "ar":
            root.setStyleSheet("QPushButton#nav { text-align: right; }")
        outer = QVBoxLayout(root)
        outer.setContentsMargins(0, 0, 0, 0)
        outer.setSpacing(0)
        top = QFrame()
        top.setObjectName("top")
        top.setFixedHeight(78)
        bar = QHBoxLayout(top)
        bar.setContentsMargins(26, 12, 28, 12)
        logo = label("✣", "accent")
        logo.setStyleSheet("font-size: 37px; color: #65dcc7;")
        bar.addWidget(logo)
        bar.addSpacing(5)
        bar.addWidget(label("OSDSS", "brand"))
        bar.addSpacing(20)
        bar.addWidget(label(self.text("brand_sub"), "muted"))
        bar.addStretch()
        preview_badge = label(self.text("preview" if self.demo_only else "test_build"), "badge")
        preview_badge.setFixedHeight(32)
        bar.addWidget(preview_badge)
        bar.addSpacing(13)
        self.language_picker = QComboBox()
        self.language_picker.setAccessibleName(self.text("language"))
        for code, name in LANGUAGES.items():
            self.language_picker.addItem(name, code)
        self.language_picker.setCurrentIndex(list(LANGUAGES).index(self.language))
        self.language_picker.setMinimumWidth(133)
        self.language_picker.currentIndexChanged.connect(self.change_language)
        bar.addWidget(self.language_picker)
        outer.addWidget(top)
        body = QHBoxLayout()
        body.setSpacing(0)
        sidebar = QFrame()
        sidebar.setObjectName("sidebar")
        sidebar.setFixedWidth(246)
        rail = QVBoxLayout(sidebar)
        rail.setContentsMargins(18, 29, 18, 22)
        rail.setSpacing(5)
        rail.addWidget(label(self.text("module_label"), "eyebrow"))
        rail.addSpacing(16)
        nav_scroll = QScrollArea()
        nav_scroll.setWidgetResizable(True)
        nav_scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        nav_content = QWidget()
        nav_layout = QVBoxLayout(nav_content)
        nav_layout.setContentsMargins(0, 0, 0, 0)
        nav_layout.setSpacing(5)
        self.nav_buttons = {}
        for i, module in enumerate(MODULE_IDS):
            title = self.catalog["modules"][module]
            button = NavigationButton(self.text("boards_short") if module == "board_schematics" else title)
            button.setObjectName("nav")
            button.setIcon(icon(i, "#72e1d0" if module == self.module_id else "#bcbcbc"))
            button.setIconSize(QSize(21, 21))
            button.setCheckable(True)
            button.setChecked(module == self.module_id)
            button.setToolTip(title)
            button.setAccessibleName(title)
            button.clicked.connect(lambda checked=False, m=module: self.select_module(m))
            button.setFixedHeight(44)
            self.nav_buttons[module] = button
            nav_layout.addWidget(button)
        nav_layout.addStretch()
        nav_scroll.setWidget(nav_content)
        rail.addWidget(nav_scroll, 1)
        rail.addWidget(line())
        rail.addSpacing(12)
        rail.addWidget(label("OSDSS / 0.1", "accent"))
        rail.addWidget(label(self.text("footer"), "muted", wrap=True))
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
        content.setContentsMargins(29, 25, 29, 17)
        content.setSpacing(18)
        head = QHBoxLayout()
        titles = QVBoxLayout()
        titles.setSpacing(7)
        titles.addWidget(label(self.text("workspace"), "eyebrow"))
        titles.addWidget(label(self.catalog["modules"][self.module_id], "title", wrap=True))
        titles.addWidget(label(self.text("subtitle"), "muted"))
        head.addLayout(titles, 1)
        action_caption = ("close_demo" if self.demo else "open_demo") if self.demo_only else "service_title"
        demo_btn = QPushButton(self.text(action_caption))
        self.service_button = demo_btn
        demo_btn.setObjectName("primary")
        demo_btn.clicked.connect(self.toggle_demo if self.demo_only else lambda: self.open_service("info"))
        head.addWidget(demo_btn, 0, Qt.AlignmentFlag.AlignVCenter)
        content.addLayout(head)
        overview = QHBoxLayout()
        overview.setSpacing(17)
        hero, hero_box = box("hero", 21, 8)
        hero.setFixedHeight(198)
        hero_row = QHBoxLayout()
        aircraft = QVBoxLayout()
        aircraft.setSpacing(9)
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
        else:
            self.model_picker = QPushButton(self.text("auto_retry"))
            self.model_picker.setObjectName("detectDevice")
            self.model_picker.clicked.connect(self.start_detection)
        aircraft.addWidget(self.model_picker)
        hero_row.addLayout(aircraft, 1)
        hero_row.addWidget(AircraftDrawing(), 1)
        hero_box.addLayout(hero_row)
        overview.addWidget(hero, 2)
        connection, connection_box = box(margins=21, spacing=12)
        connection.setMinimumWidth(280)
        connection.setFixedHeight(198)
        connection_box.addWidget(label(self.text("connection"), "eyebrow"))
        state_key = ("demo_connected" if self.demo else "disconnected") if self.demo_only else "auto_" + self.detection_status
        self.connection_status = label("●  " + self.text(state_key), "accent" if self.detected or self.demo else "heading", wrap=True)
        connection_box.addWidget(self.connection_status)
        self.connection_detail = label(self.text("demo_hint" if self.demo else "connection_hint") if self.demo_only else self.text("auto_device"), "muted", wrap=True)
        connection_box.addWidget(self.connection_detail)
        connection_box.addWidget(line())
        for key in ("firmware", "serial"):
            row = QHBoxLayout()
            row.addWidget(label(self.text(key), "muted"))
            row.addStretch()
            row.addWidget(label(self.text("unavailable")))
            connection_box.addLayout(row)
        overview.addWidget(connection, 1)
        content.addLayout(overview)
        middle = QHBoxLayout()
        middle.setSpacing(17)
        operations, operations_box = box(margins=21, spacing=12)
        operations_box.addWidget(label(self.text("operation_title"), "heading"))
        operations_box.addWidget(label(self.text("operation_subtitle"), "muted", wrap=True))
        operations_box.addWidget(line())
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        rows = QWidget()
        rows_box = QVBoxLayout(rows)
        rows_box.setContentsMargins(0, 0, 2, 0)
        rows_box.setSpacing(9)
        self.operation_buttons = []
        for operation_id, data in self.profile_data["modules"][self.module_id].items():
            item = QFrame()
            item.setMinimumHeight(63)
            row = QHBoxLayout(item)
            row.setContentsMargins(0, 5, 0, 5)
            names = QVBoxLayout()
            names.setSpacing(4)
            names.addWidget(label(self.operation_text(operation_id), wrap=True))
            machine_name = label(operation_id, "muted")
            machine_name.setStyleSheet("font-family: Consolas; font-size: 10px; color: #b0b0b0;")
            names.addWidget(machine_name)
            row.addLayout(names, 1)
            status = label(self.text(data["status"]), "status")
            status.setFixedHeight(28)
            if data["status"] == "experimental":
                status.setStyleSheet("color: #e5bf7c; background: #342d22; border-radius: 5px; padding: 4px 8px; font-size: 11px;")
            row.addWidget(status)
            row.addSpacing(9)
            live_action = None if self.demo_only else self.service_action_for(operation_id)
            view = QPushButton(self.text("service_open" if live_action else "inspect"))
            view.clicked.connect(lambda checked=False, op=operation_id: self.activate_operation(op))
            self.operation_buttons.append(view)
            if not self.demo_only and not self.detected:
                view.setEnabled(False)
            row.addWidget(view)
            rows_box.addWidget(item)
        rows_box.addStretch()
        scroll.setWidget(rows)
        operations_box.addWidget(scroll, 1)
        if not self.demo_only and not self.detected:
            scroll.hide()
            operations_box.addWidget(label(self.text("auto_waiting"), "heading", wrap=True))
        middle.addWidget(operations, 2)
        context, context_box = box(margins=21, spacing=13)
        context.setMinimumWidth(280)
        context_box.addWidget(label(self.text("profile"), "heading"))
        context_box.addWidget(label(self.text("local_profile"), "muted"))
        context_box.addWidget(line())
        for key, value in (("model_code", self.profile_data["model_code"]), ("module_count", str(len(self.profile_data["modules"])))):
            row = QHBoxLayout()
            row.addWidget(label(self.text(key), "muted"))
            row.addStretch()
            row.addWidget(label(value, "accent"))
            context_box.addLayout(row)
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
        if self.module_id in {"firmware", "board_schematics"} and not self.demo_only:
            self.operation_buttons = []
            while middle.count():
                item = middle.takeAt(0)
                if item.widget() is not None:
                    item.widget().deleteLater()
            firmware_card, firmware_box = box(margins=21, spacing=12)
            if self.module_id == "board_schematics":
                from board_panel import BoardPanel
                self.board_panel = BoardPanel(self.model_id if self.detected else None, self.words,
                                             ROOT / "assets/board-library", firmware_card)
                firmware_box.addWidget(self.board_panel)
                hero.hide()
                connection.hide()
            elif self.detected:
                from firmware_panel import FirmwarePanel
                self.firmware_panel = FirmwarePanel(
                    self.model_id, self.words,
                    ROOT / "assets/gimbal-calibration-firmware/catalog.json", firmware_card)
                self.firmware_panel.busy_changed.connect(self.set_firmware_busy)
                firmware_box.addWidget(self.firmware_panel)
            else:
                firmware_box.addWidget(label(self.text("auto_waiting"), "heading", wrap=True))
            middle.addWidget(firmware_card)
        content.addLayout(middle, 1)
        log_frame, log_box = box(margins=16, spacing=8)
        log_frame.setFixedHeight(143)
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
        if self.module_id == "board_schematics" and not self.demo_only:
            log_frame.hide()
        foot = QHBoxLayout()
        foot.addWidget(label("●  " + self.text("preview_note" if self.demo_only else "live_note"), "muted", wrap=True), 1)
        foot.addWidget(author_link())
        foot.addSpacing(16)
        foot.addWidget(label("PYTHON / Qt", "eyebrow"))
        content.addLayout(foot)
        body.addWidget(page, 1)
        outer.addLayout(body, 1)
        old = self.takeCentralWidget()
        self.setCentralWidget(root)
        if old is not None:
            old.deleteLater()
        self.render_log()
        if not self.demo_only:
            self._update_detection_controls()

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

    def open_diagnostics(self):
        if self.journal is None or self.firmware_busy:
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
                "registration_card_on" if registration.consented else "registration_card_off"))
        else:
            self.registration_name.setText(self.text("registration_card_unavailable"))
        self.registration_edit.setEnabled(bool(available and not self.firmware_busy and not self._service_active
                                               and self.uploader.worker is None))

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
        if self.uploader is None or self.uploader.registration is None or self.uploader.registration.prompted:
            return
        from diagnostics_panel import RegistrationDialog
        dialog = RegistrationDialog(self.uploader.registration, self.journal, self.uploader, self.words, self)
        try:
            dialog.exec()
        finally:
            dialog.deleteLater()
            self.refresh_registration_card()

    def change_model(self, index):
        if not self.demo_only or index < 0 or self.firmware_busy:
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

    def select_module(self, module_id):
        if self.firmware_busy:
            return
        self.module_id = module_id
        self.build()
        self.add_log("module_selected", self.catalog["modules"][module_id])

    def set_firmware_busy(self, busy):
        self.firmware_busy = busy
        for control in (self.model_picker, self.language_picker, self.service_button,
                        *self.nav_buttons.values()):
            control.setEnabled(not busy)
        if not self.demo_only:
            self._update_detection_controls()
        self.refresh_registration_card()

    def closeEvent(self, event):
        if self.firmware_busy:
            event.ignore()
            return
        if self._detection_thread is not None:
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
        self.model_picker.setEnabled(not probing and not self.firmware_busy)
        self.service_button.setEnabled(not probing and not self.firmware_busy)
        self.service_button.setText(self.text("service_title" if self.detected else "auto_retry"))
        if self.firmware_panel is not None:
            self.firmware_panel.setEnabled(not probing)
        for button in self.operation_buttons:
            button.setEnabled(bool(self.detected) and not probing and not self.firmware_busy)

    def start_detection(self):
        if self.demo_only or self._closing or self._detection_thread is not None or self._service_active or self.firmware_busy:
            return
        worker = DetectionWorker(self)
        self._detection_thread = worker
        worker.result_ready.connect(self.apply_detection)
        worker.finished.connect(self._detection_finished)
        worker.finished.connect(worker.deleteLater)
        self.connection_status.setText(self.text("auto_detecting"))
        self._update_detection_controls()
        worker.start()

    def apply_detection(self, result):
        status = result.get("status", "waiting")
        previous = (self.detection_status, (self.detected or {}).get("profile_id"), (self.detected or {}).get("endpoint"))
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
        current = (self.detection_status, (self.detected or {}).get("profile_id"), (self.detected or {}).get("endpoint"))
        if previous != current:
            self.build()
        self.connection_status.setText("●  " + self.text("auto_" + status))
        if self.detected:
            version = self.detected.get("firmware_version") or self.text("diagnostics_firmware_unknown")
            self.connection_detail.setText(self.detected["endpoint"].locator + " · " + version)
        elif result.get("model_code"):
            self.connection_detail.setText(result["model_code"])

    def _detection_finished(self):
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
        if self.module_id == "gimbal_calibration" and operation_id == "center" and code == "WM162":
            return "gimbal-center"
        if self.module_id == "gimbal_calibration" and operation_id == "calibrate" and code in {"WM231", "WM232", "WM162", "WA140"}:
            return "gimbal-classic"
        return None

    def activate_operation(self, operation_id):
        if not self.demo_only:
            action = self.service_action_for(operation_id)
            if action:
                self.open_service(action)
                return
            if self.module_id == "board_schematics" and operation_id in {"read_document", "search_components"}:
                self.open_board()
                return
        self.show_details(operation_id)

    def open_service(self, action="info"):
        if self.demo_only:
            return
        if not self.detected:
            self.start_detection()
            return
        if self._detection_thread is not None:
            return
        # Loading controls is harmless; only their explicit buttons dispatch I/O.
        from service_panel import ServiceDialog
        dialog = ServiceDialog(self.model_id, action, self.words, self)
        if callable(getattr(dialog, "use_detected_endpoint", None)):
            dialog.use_detected_endpoint(self.detected["endpoint"], self.detected.get("baudrate", 115200))
        self.add_log("service_open", action)
        self._service_active = True
        try:
            dialog.exec()
        finally:
            self._service_active = False
            dialog.deleteLater()

    def open_board(self):
        if self.demo_only:
            return
        path, _ = QFileDialog.getOpenFileName(self, self.text("read_document"), "", "PCB (*.pcb)")
        if not path:
            return
        dialog = None
        try:
            if Path(path).suffix.lower() != ".pcb":
                raise ValueError("Select a .pcb board file.")
            from drone_service.board_widget import BoardWidget
            dialog = QDialog(self)
            dialog.setWindowTitle(self.text("boards_short"))
            dialog.setLayoutDirection(self.centralWidget().layoutDirection())
            dialog.resize(1180, 760)
            layout = QVBoxLayout(dialog)
            layout.addWidget(label(self.text("board_controls_note"), "muted", wrap=True))
            board = BoardWidget(dialog, language="tr" if self.language == "tr" else "en")
            board.setLayoutDirection(Qt.LayoutDirection.LeftToRight)
            board.view.setBackgroundBrush(QColor("#2b2b2b"))
            board.load_file(path)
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
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--language", choices=LANGUAGES, default="tr")
    parser.add_argument("--screenshot", type=Path)
    parser.add_argument("--demo", action="store_true", help="Keep service actions offline and enable the demo session toggle")
    parser.add_argument("--module", choices=MODULE_IDS, default=MODULE_IDS[0])
    parser.add_argument("--self-check", type=Path, help="Write an offline packaging check report; never open a device")
    parser.add_argument("--check-board", type=Path, help="Load a PCB during the offline packaging self-check")
    parser.add_argument("--board", type=Path, help="Open a local PCB/PDF in the board workspace")
    options = parser.parse_args()
    if options.screenshot and sys.platform != "win32":
        os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
    app = QApplication(sys.argv[:1])
    app.setOrganizationName("OSDSS")
    app.setApplicationName("OSDSS-Service-Test")
    app.setStyle("Fusion")
    app.setFont(QFont("Segoe UI", 10))
    if options.self_check:
        report = {"ok": False, "device_opened": False, "network_used": False}
        try:
            from Crypto.Cipher import AES
            import pypdfium2
            import serial
            from drone_service.transport_backends import get_usb_backend
            from drone_service.profiles import load_profile
            from drone_service.board_widget import BoardWidget
            from drone_service.calibration_firmware import load_catalog
            from service_panel import ServiceDialog
            from firmware_panel import FlashDialog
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
                checked.close()
                checked.deleteLater()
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
            journal.installation_id = registration.installation_id if registration.consented else None
        except (OSError, ValueError) as error:
            journal.record("registration_settings_error", status="failed", error=error)
            journal.last_error = str(error)
        journal.record("application_started")
        app.aboutToQuit.connect(lambda: journal.record("application_stopped"))
    window = ReferenceWindow(options.language, demo_only=options.demo, auto_detect=not options.screenshot, journal=journal,
                             registration=registration)
    selected_module = "board_schematics" if options.board and not options.demo else options.module
    if selected_module != window.module_id:
        window.select_module(selected_module)
    window.show()
    if registration is not None and not registration.prompted:
        QTimer.singleShot(0, window.first_registration)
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
