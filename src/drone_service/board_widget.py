"""Optional native Qt PCB widget for embedding in a future Python application.

No QApplication, top-level window, browser, web server or device connection is
created on import. The host owns the application, layout and event loop.
"""

from collections import defaultdict
import html
import math

try:
    from PySide6.QtCore import Qt, QRectF, QPointF, Signal, QTimer
    from PySide6.QtGui import QColor, QBrush, QFont, QPainter, QPainterPath, QPen, QTransform
    from PySide6.QtWidgets import (QWidget, QGraphicsView, QGraphicsScene, QGraphicsItem, QGraphicsSimpleTextItem,
        QVBoxLayout, QHBoxLayout, QSplitter, QLineEdit, QPushButton, QLabel, QScrollArea, QFrame, QLayout,
        QListWidget, QListWidgetItem, QTreeWidget, QTreeWidgetItem, QCheckBox, QComboBox)
except ImportError as error:
    raise ImportError('Native PCB viewing requires: python -m pip install ".[board-ui]"') from error

from .board_model import BoardModel

# Scene colors are independent of the host's widget palette. Each drawing role
# stays legible on the light canvas, including selected pins and logical links.
_CANVAS = "#edf2f4"
_PIN = "#167280"
_PIN_OUTLINE = "#17434e"
_SELECTION = "#a33e12"
_LABEL = "#243b46"
_LABEL_BACKING = "#f8fafb"
_PIN_RADIUS = 1.7
_SELECTED_PIN_RADIUS = 2.5
_BODY = "#ced8d3"
_BODY_OUTLINE = "#63796e"
_PAD = "#6e858c"

_WORDS = {
    "en": ["Search component or net", "Fit board", "Clear selection", "Layers", "All", "None",
           "Logical connection lines", "Component / pin", "Net", "Select a component or pin",
           "Layer", "Pins have unknown layers. Dashed links show logical net membership, not copper routing.",
           "No matches", "Results", "Connected pins", "Source layers; front/back identities are unverified",
           "Component labels", "Auto", "Always", "Off", "View", "Assembly", "Routing",
           "Rotate left 90 degrees", "Rotate right 90 degrees"],
    "tr": ["Bileşen veya hat ara", "Kartı sığdır", "Seçimi temizle", "Katmanlar", "Tümü", "Hiçbiri",
           "Mantıksal bağlantı çizgileri", "Bileşen / pin", "Hat", "Bileşen veya pin seç",
           "Katman", "Pinlerin katmanı bilinmiyor. Kesikli çizgiler aynı hattaki bağlantıları gösterir; bakır güzergâhı değildir.",
           "Eşleşme yok", "Sonuç", "Bağlı pinler", "Dosyadaki katmanlar; ön/arka yüz kimliği doğrulanmadı",
           "Bileşen adları", "Otomatik", "Her zaman", "Kapalı", "Görünüm", "Bileşen yerleşimi", "Yollar",
           "Sola 90 derece döndür", "Sağa 90 derece döndür"],
}


def _view_scale(transform):
    # m11 alone becomes zero or negative after a quarter/half turn.
    return math.hypot(transform.m11(), transform.m12())


def _source_paths(geometry):
    """Draw source strokes and fill only closed chains, never a bounding box.

    Endpoint matching rounds to 0.01 mil solely to join exported arc/line
    rounding; path coordinates themselves remain unchanged. Branched or open
    chains remain strokes. Odd-even filling preserves nested board cutouts.
    """
    segments = []
    for line in geometry.get("lines", []):
        path = QPainterPath()
        path.moveTo(line["x1_mil"], line["y1_mil"])
        path.lineTo(line["x2_mil"], line["y2_mil"])
        segments.append(path)
    for arc in geometry.get("arcs", []):
        radius = arc["radius_mil"]
        start, end = sorted((arc["start_degrees"], arc["end_degrees"]))
        if end - start > 180:
            start += 360
        if radius <= 0 or start == end:
            continue
        rect = QRectF(arc["x_mil"] - radius, arc["y_mil"] - radius, 2 * radius, 2 * radius)
        path = QPainterPath()
        path.arcMoveTo(rect, -start)
        path.arcTo(rect, -start, start - end)
        segments.append(path)
    strokes, closed = QPainterPath(), QPainterPath()
    closed.setFillRule(Qt.FillRule.OddEvenFill)
    nodes, ends = defaultdict(list), []
    def key(point):
        return (round(point.x(), 2), round(point.y(), 2))
    for index, path in enumerate(segments):
        strokes.addPath(path)
        pair = (key(path.pointAtPercent(0)), key(path.currentPosition()))
        ends.append(pair)
        for endpoint in pair:
            nodes[endpoint].append(index)
    remaining = set(range(len(segments)))
    while remaining:
        first = min(remaining)
        start, cursor = ends[first]
        chain = QPainterPath(segments[first])
        remaining.remove(first)
        valid = len(nodes[start]) == 2
        while cursor != start:
            candidates = [index for index in nodes[cursor] if index in remaining]
            if len(nodes[cursor]) != 2 or len(candidates) != 1:
                valid = False
                break
            index = candidates[0]
            remaining.remove(index)
            a, b = ends[index]
            chain.connectPath(segments[index] if a == cursor else segments[index].toReversed())
            cursor = b if a == cursor else a
        if valid and cursor == start:
            chain.closeSubpath()
            closed.addPath(chain)
    return strokes, closed


def _pad_path(geometry):
    width, height = geometry["width_mil"], geometry["height_mil"]
    rect = QRectF(-width / 2, -height / 2, width, height)
    path = QPainterPath()
    if geometry["shape"] == "rectangle":
        path.addRect(rect)
    else:
        radius = min(width, height) / 2
        path.addRoundedRect(rect, radius, radius, Qt.SizeMode.AbsoluteSize)
    drill = geometry.get("drill_mil", 0)
    if 0 < drill < min(width, height) and width == height:
        path.setFillRule(Qt.FillRule.OddEvenFill)
        path.addEllipse(QRectF(-drill / 2, -drill / 2, drill, drill))
    return QTransform().rotate(-geometry["rotation_degrees"]).map(path)


class _ComponentLabel(QGraphicsSimpleTextItem):
    def paint(self, painter, option, widget=None):
        # A neutral backing keeps a selected name readable over highlighted pins.
        painter.fillRect(self.boundingRect(), QColor(_LABEL_BACKING))
        super().paint(painter, option, widget)


class _BoardView(QGraphicsView):
    picked = Signal(str, object)
    hovered = Signal(str, object)
    zoomed = Signal()
    viewport_resized = Signal()

    def __init__(self, scene, parent=None):
        super().__init__(scene, parent)
        self.setRenderHint(QPainter.RenderHint.Antialiasing)
        self.setBackgroundBrush(QColor(_CANVAS))
        self.setDragMode(QGraphicsView.DragMode.ScrollHandDrag)
        self.setTransformationAnchor(QGraphicsView.ViewportAnchor.AnchorUnderMouse)
        self.setMouseTracking(True)
        self.viewport().setMouseTracking(True)

    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            item = self.itemAt(event.position().toPoint())
            if item is not None and item.data(0) in {"pin", "component"}:
                self.picked.emit(item.data(0), item.data(1))
                event.accept()
                return
        super().mousePressEvent(event)

    def wheelEvent(self, event):
        factor = 1.25 if event.angleDelta().y() > 0 else 0.8
        scale = _view_scale(self.transform()) * factor
        if 0.0001 <= scale <= 10000:
            self.scale(factor, factor)
            self.zoomed.emit()
        event.accept()

    def mouseMoveEvent(self, event):
        item = self.itemAt(event.position().toPoint())
        if item is not None and item.data(0) in {"pin", "component"}:
            self.hovered.emit(item.data(0), item.data(1))
        else:
            self.hovered.emit("", None)
        super().mouseMoveEvent(event)

    def leaveEvent(self, event):
        self.hovered.emit("", None)
        super().leaveEvent(event)

    def resizeEvent(self, event):
        super().resizeEvent(event)
        self.viewport_resized.emit()


class BoardWidget(QWidget):
    """Embed this QWidget in a host layout; call load_file(path) explicitly.

    selection_changed emits a JSON-compatible BoardModel selection. Component
    clicks show all its distinct nets; pin clicks isolate exactly one net.
    Numeric source layer switches affect geometry, never unknown pin sides.
    """
    selection_changed = Signal(dict)

    def __init__(self, parent=None, *, language="en"):
        super().__init__(parent)
        if language not in _WORDS:
            raise ValueError("The PCB widget currently supports en or tr")
        self.words = _WORDS[language]
        self.model = None
        self.selection = None
        self._layer_items, self._pin_items, self._component_items = {}, {}, {}
        self._pad_items, self._body_items = {}, {}
        self._board_fill = None
        self._links = None
        self._component_anchors, self._component_spans, self._component_heights = {}, {}, {}
        self._hovered_component = None
        self._rotation_degrees = 0
        self._fit_scale = 1.0
        self._keep_fit, self._fit_pending = True, False
        layout = QVBoxLayout(self)
        layout.setContentsMargins(6, 6, 6, 6)
        layout.setSpacing(5)
        toolbar = QHBoxLayout()
        self.search = QLineEdit()
        self.search.setPlaceholderText(self.words[0])
        self.search.setMaxLength(200)
        self.search.setMinimumWidth(120)
        toolbar.addWidget(self.search, 1)
        for caption, callback in ((self.words[1], self.fit_board), (self.words[2], self.clear_selection)):
            button = QPushButton(caption)
            button.clicked.connect(callback)
            toolbar.addWidget(button)
        layout.addLayout(toolbar)
        label_toolbar = QHBoxLayout()
        label_toolbar.addWidget(QLabel(self.words[16]))
        self.label_mode = QComboBox()
        for caption, mode in zip(self.words[17:20], ("auto", "always", "off")):
            self.label_mode.addItem(caption, mode)
        label_toolbar.addWidget(self.label_mode)
        label_toolbar.addWidget(QLabel(self.words[20]))
        self.view_mode = QComboBox()
        self.view_mode.addItem(self.words[21], "assembly")
        self.view_mode.addItem(self.words[22], "routing")
        self.view_mode.currentIndexChanged.connect(self._view_mode_changed)
        label_toolbar.addWidget(self.view_mode)
        self.rotate_left_button = QPushButton("↶ 90°")
        self.rotate_right_button = QPushButton("↷ 90°")
        for button, tooltip, callback in ((self.rotate_left_button, self.words[23], self.rotate_left),
                                           (self.rotate_right_button, self.words[24], self.rotate_right)):
            button.setToolTip(tooltip)
            button.setAccessibleName(tooltip)
            button.setEnabled(False)
            button.clicked.connect(callback)
            label_toolbar.addWidget(button)
        label_toolbar.addStretch(1)
        layout.addLayout(label_toolbar)
        splitter = QSplitter()
        panel = QWidget()
        sidebar = QVBoxLayout(panel)
        sidebar.setContentsMargins(4, 4, 4, 4)
        sidebar.setSpacing(5)
        # Preserve useful control sizes inside a scrolling column instead of
        # forcing the host window or the separate PCB viewport to grow taller.
        sidebar.setSizeConstraint(QLayout.SizeConstraint.SetMinimumSize)
        self.results = QListWidget()
        self.results.setMinimumHeight(72)
        self.results.setMaximumHeight(120)
        self.results.hide()
        sidebar.addWidget(self.results)
        layer_title = QLabel(self.words[3])
        layer_title.setToolTip(self.words[15])
        sidebar.addWidget(layer_title)
        buttons = QHBoxLayout()
        for caption, visible in ((self.words[4], True), (self.words[5], False)):
            button = QPushButton(caption)
            button.clicked.connect(lambda checked=False, value=visible: self._all_layers(value))
            buttons.addWidget(button)
        sidebar.addLayout(buttons)
        self.layer_list = QListWidget()
        self.layer_list.setMinimumHeight(96)
        self.layer_list.setMaximumHeight(190)
        sidebar.addWidget(self.layer_list)
        self.show_links = QCheckBox(self.words[6])
        self.show_links.setChecked(True)
        sidebar.addWidget(self.show_links)
        self.details = QTreeWidget()
        self.details.setHeaderLabels([self.words[7], self.words[8]])
        self.details.setMinimumWidth(180)
        self.details.setMinimumHeight(128)
        sidebar.addWidget(self.details, 1)
        self.controls_scroll = QScrollArea()
        self.controls_scroll.setWidgetResizable(True)
        self.controls_scroll.setFrameShape(QFrame.Shape.NoFrame)
        self.controls_scroll.setMinimumWidth(190)
        self.controls_scroll.setWidget(panel)
        splitter.addWidget(self.controls_scroll)
        splitter.setChildrenCollapsible(False)
        self.scene = QGraphicsScene(self)
        self.view = _BoardView(self.scene)
        splitter.addWidget(self.view)
        splitter.setStretchFactor(1, 1)
        splitter.setSizes([210, 900])
        layout.addWidget(splitter, 1)
        self.status = QLabel(self.words[9])
        self.status.setTextFormat(Qt.TextFormat.PlainText)
        layout.addWidget(self.status)
        legend = QLabel(self.words[11])
        legend.setWordWrap(True)
        layout.addWidget(legend)
        self.view.picked.connect(self._pick)
        self.view.hovered.connect(self._hover)
        self.view.zoomed.connect(self._zoom_changed)
        self.view.viewport_resized.connect(self._viewport_resized)
        self.view.horizontalScrollBar().valueChanged.connect(self._refresh_labels)
        self.view.verticalScrollBar().valueChanged.connect(self._refresh_labels)
        self.label_mode.currentIndexChanged.connect(self._refresh_labels)
        self.search.textChanged.connect(self._search)
        self.results.itemClicked.connect(self._result_pick)
        self.details.itemClicked.connect(self._detail_pick)
        self.layer_list.itemChanged.connect(self._layer_changed)
        self.show_links.toggled.connect(lambda value: self._links.setVisible(value) if self._links else None)

    def load_file(self, path):
        """Parse before replacing the current board, so a failed load preserves it."""
        self.load_model(BoardModel.from_file(path))

    def load_model(self, model):
        if not isinstance(model, BoardModel):
            raise TypeError("Expected a BoardModel")
        self.model = model
        self.selection = None
        self._layer_items, self._pin_items, self._component_items = {}, {}, {}
        self._pad_items, self._body_items = {}, {}
        self._board_fill = None
        self.scene.clear()
        self._links = None
        self._component_anchors, self._component_spans, self._component_heights = {}, {}, {}
        self._hovered_component = None
        self._rotation_degrees = 0
        self.view.resetTransform()
        self.rotate_left_button.setEnabled(True)
        self.rotate_right_button.setEnabled(True)
        self._keep_fit = True
        self.layer_list.blockSignals(True)
        self.layer_list.clear()
        paths = {layer: QPainterPath() for layer in model.layers}
        for line in model.board["geometry"]["lines"]:
            path = paths[line["layer"]]
            path.moveTo(line["x1_mil"], line["y1_mil"])
            path.lineTo(line["x2_mil"], line["y2_mil"])
        for arc in model.board["geometry"]["arcs"]:
            radius = arc["radius_mil"]
            start, end = sorted((arc["start_degrees"], arc["end_degrees"]))
            if end - start > 180:
                start += 360
            if radius <= 0 or start == end or abs(end - start) > 180:
                continue
            rect = QRectF(arc["x_mil"] - radius, arc["y_mil"] - radius, 2 * radius, 2 * radius)
            path = paths[arc["layer"]]
            path.arcMoveTo(rect, -start)
            path.arcTo(rect, -start, start - end)
        for layer, path in paths.items():
            color = QColor.fromHsv((layer * 47) % 360, 150, 120)
            pen = QPen(color, 1.1)
            pen.setCosmetic(True)
            item = self.scene.addPath(path, pen)
            item.setAcceptedMouseButtons(Qt.MouseButton.NoButton)
            item.setVisible(layer in model.visible_layers)
            self._layer_items[layer] = item
            layer_name = model.board.get("coverage", {}).get("layer_names", {}).get(layer)
            row = QListWidgetItem(layer_name or f"{self.words[10]} {layer}")
            row.setData(Qt.ItemDataRole.UserRole, layer)
            row.setFlags(row.flags() | Qt.ItemFlag.ItemIsUserCheckable)
            row.setCheckState(Qt.CheckState.Checked if layer in model.visible_layers else Qt.CheckState.Unchecked)
            row.setForeground(color)
            self.layer_list.addItem(row)
        self.layer_list.blockSignals(False)
        outline = {kind: [item for item in model.board["geometry"][kind] if item["layer"] == 28]
                   for kind in ("lines", "arcs")}
        _, board_shape = _source_paths(outline)
        if not board_shape.isEmpty():
            self._board_fill = self.scene.addPath(board_shape, QPen(Qt.PenStyle.NoPen), QBrush(QColor("#e0e7e6")))
            self._board_fill.setZValue(-5)
            self._board_fill.setAcceptedMouseButtons(Qt.MouseButton.NoButton)
        body_bounds = {}
        for component_id in model.components:
            strokes, shape = _source_paths(model.component_geometry(component_id))
            items = []
            for path, filled in ((shape, True), (strokes, False)):
                if path.isEmpty():
                    continue
                pen = QPen(QColor(_BODY_OUTLINE), .7)
                pen.setCosmetic(True)
                item = self.scene.addPath(path, pen, QBrush(QColor(_BODY)) if filled else QBrush(Qt.BrushStyle.NoBrush))
                item.setData(0, "component")
                item.setData(1, component_id)
                item.setToolTip(html.escape(model.components[component_id]["reference"]))
                item.setZValue(2)
                items.append(item)
            if items:
                self._body_items[component_id] = items
                body_bounds[component_id] = strokes.boundingRect()
        coordinates = [(p["x_mil"], p["y_mil"]) for p in model.pins.values()]
        bounds = self.scene.itemsBoundingRect()
        for x, y in coordinates:
            bounds = bounds.united(QRectF(x, y, 0.01, 0.01))
        span = max(bounds.width(), bounds.height(), 1)
        pen = QPen(QColor(_PIN_OUTLINE), 0.6)
        pen.setCosmetic(True)
        for pin_id, pin in model.pins.items():
            # Symbolic pin markers, not measured pad outlines. Their coordinates
            # remain in the board model; only drawing size is in viewport pixels.
            item = self.scene.addEllipse(-_PIN_RADIUS, -_PIN_RADIUS,
                                         2 * _PIN_RADIUS, 2 * _PIN_RADIUS, pen, QBrush(QColor(_PIN)))
            item.setFlag(QGraphicsItem.GraphicsItemFlag.ItemIgnoresTransformations, True)
            item.setPos(pin["x_mil"], pin["y_mil"])
            item.setZValue(10)
            item.setData(0, "pin")
            item.setData(1, pin_id)
            reference = model.components.get(pin.get("component_id"), {}).get("reference", "TP")
            item.setToolTip(html.escape(f"{reference}:{pin['name']} | {pin['net_name'] or '?'}"))
            self._pin_items[pin_id] = item
            geometry = pin.get("pad_geometry")
            if geometry is not None:
                pad_pen = QPen(QColor(_PIN_OUTLINE), .5)
                pad_pen.setCosmetic(True)
                pad = self.scene.addPath(_pad_path(geometry), pad_pen, QBrush(QColor(_PAD)))
                pad.setPos(pin["x_mil"], pin["y_mil"])
                pad.setRotation(geometry.get("rotation_degrees", 0))
                pad.setData(0, "pin")
                pad.setData(1, pin_id)
                pad.setZValue(9)
                pad.setToolTip(item.toolTip())
                self._pad_items[pin_id] = pad
        for component_id, component in model.components.items():
            pins = [model.pins[p] for p in model.component_pins.get(component_id, [])]
            if not pins and component_id not in body_bounds:
                continue
            body = body_bounds.get(component_id)
            x = body.center().x() if body is not None else math.fsum(p["x_mil"] for p in pins) / len(pins)
            y = body.center().y() if body is not None else math.fsum(p["y_mil"] for p in pins) / len(pins)
            font = QFont(self.font())
            font.setPixelSize(12)
            item = _ComponentLabel(component["reference"])
            item.setFont(font)
            self.scene.addItem(item)
            item.setBrush(QBrush(QColor(_LABEL)))
            self._component_anchors[component_id] = (x, y)
            self._component_spans[component_id] = body.width() if body is not None else max(
                max(p["x_mil"] for p in pins) - min(p["x_mil"] for p in pins),
                max(p["y_mil"] for p in pins) - min(p["y_mil"] for p in pins))
            self._component_heights[component_id] = body.height() if body is not None else self._component_spans[component_id]
            item.setZValue(20)
            item.setData(0, "component")
            item.setData(1, component_id)
            self._component_items[component_id] = item
        self._links = self.scene.addPath(QPainterPath())
        self._links.setAcceptedMouseButtons(Qt.MouseButton.NoButton)
        self._links.setZValue(5)
        self.scene.setSceneRect(bounds.adjusted(-span * .04, -span * .04, span * .04, span * .04))
        self.clear_selection()
        self._view_mode_changed()
        self._search(self.search.text())
        self.fit_board()
        self._schedule_fit()

    @property
    def rotation_degrees(self):
        """Clockwise viewport rotation, independent of source coordinates."""
        return self._rotation_degrees

    def rotate_left(self):
        self._rotate(-90)

    def rotate_right(self):
        self._rotate(90)

    def _rotate(self, degrees):
        if self.model is None:
            return
        self._rotation_degrees = (self._rotation_degrees + degrees) % 360
        self.view.setTransform(QTransform().rotate(self._rotation_degrees))
        self.fit_board()
        self._schedule_fit()

    def fit_board(self):
        if self.model is not None:
            self._keep_fit = True
            self.view.fitInView(self.scene.sceneRect(), Qt.AspectRatioMode.KeepAspectRatio)
            self._fit_scale = _view_scale(self.view.transform())
            self._refresh_labels()

    def _schedule_fit(self):
        if self.model is not None and self._keep_fit and not self._fit_pending:
            self._fit_pending = True
            QTimer.singleShot(0, self._deferred_fit)

    def _deferred_fit(self):
        self._fit_pending = False
        if self._keep_fit:
            self.fit_board()

    def showEvent(self, event):
        super().showEvent(event)
        self._schedule_fit()

    def _viewport_resized(self):
        self._schedule_fit()
        self._refresh_labels()

    def _zoom_changed(self):
        self._keep_fit = False
        self._refresh_labels()

    def _hover(self, kind, identifier):
        if self.model is None:
            return
        component = (identifier if kind == "component" else
                     self.model.pins.get(identifier, {}).get("component_id") if kind == "pin" else None)
        if component != self._hovered_component:
            self._hovered_component = component
            self._refresh_labels()

    def _refresh_labels(self, *_):
        """Keep text at 12 screen pixels; Auto avoids a full-board text cloud.

        Automatic labels require enough projected component space; assembly
        bodies may show labels at overview scale when they already fit.
        Hovered/selected components remain identifiable even at overview scale.
        Labels never join nets or change the board's physical layer geometry.
        """
        if self.model is None or not self._component_items:
            return
        scale = max(0.000001, _view_scale(self.view.transform()))
        selected = None
        if self.selection:
            if self.selection["kind"] == "component":
                selected = self.selection["component"]["id"]
            elif self.selection["kind"] == "pin":
                selected = self.selection["pin"].get("component_id")
        priority = {identifier for identifier in (selected, self._hovered_component) if identifier is not None}
        mode = self.label_mode.currentData()
        viewport = QRectF(self.view.viewport().rect())
        to_view = self.view.viewportTransform()
        to_scene, invertible = to_view.inverted()
        if not invertible:
            return
        occupied = []
        ordered = sorted(self._component_items, key=lambda identifier: identifier not in priority)
        for identifier in ordered:
            item = self._component_items[identifier]
            x, y = self._component_anchors[identifier]
            bounds = item.boundingRect()
            item.setScale(1.0 / scale)
            item.setRotation(-self._rotation_degrees)
            anchor = to_view.map(QPointF(x, y))
            item.setPos(to_scene.map(anchor + QPointF(-bounds.width() / 2, -bounds.height() - 3)))
            rect = item.deviceTransform(to_view).mapRect(bounds).adjusted(-3, -2, 3, 2)
            visible = mode == "always"
            if mode == "auto":
                visible = identifier in priority or (
                    (scale >= self._fit_scale * 2.5 or
                     (self.view_mode.currentData() == "assembly" and identifier in self._body_items))
                    and (self._component_heights if self._rotation_degrees % 180 else
                         self._component_spans)[identifier] * scale >= max(36, bounds.width()))
                visible = visible and viewport.intersects(rect)
                if visible and identifier not in priority and any(rect.intersects(other) for other in occupied):
                    visible = False
            item.setVisible(visible)
            if visible:
                occupied.append(rect)

    def select_component(self, component_id):
        self._apply_selection(self.model.select_component(component_id))

    def select_pin(self, pin_id):
        self._apply_selection(self.model.select_pin(pin_id))

    def select_net(self, net_id):
        self._apply_selection(self.model.select_net(net_id))

    def _pick(self, kind, identifier):
        if kind == "pin":
            self.select_pin(identifier)
        elif kind == "component":
            self.select_component(identifier)

    def _apply_selection(self, selection):
        self.selection = selection
        selected_pins, components = set(selection["pin_ids"]), set(selection["component_ids"])
        for pin_id, item in self._pin_items.items():
            self._style_pin(item, pin_id in selected_pins)
        for pin_id, item in self._pad_items.items():
            item.setBrush(QBrush(QColor(_SELECTION if pin_id in selected_pins else _PAD)))
        for component_id, items in self._body_items.items():
            for item in items:
                pen = QPen(QColor(_SELECTION if component_id in components else _BODY_OUTLINE), 1.4 if component_id in components else .7)
                pen.setCosmetic(True)
                item.setPen(pen)
        for identifier, item in self._component_items.items():
            item.setBrush(QBrush(QColor(_SELECTION if identifier in components else _LABEL)))
        path = QPainterPath()
        for link in selection["links"]:
            a, b = self.model.pins[link["from_pin"]], self.model.pins[link["to_pin"]]
            path.moveTo(a["x_mil"], a["y_mil"])
            path.lineTo(b["x_mil"], b["y_mil"])
        self._links.setPath(path)
        pen = QPen(QColor(_SELECTION), 1.6, Qt.PenStyle.DashLine)
        pen.setCosmetic(True)
        self._links.setPen(pen)
        self._links.setVisible(self.show_links.isChecked())
        self.details.clear()
        if selection["kind"] == "component":
            self._add_pin_group(selection["component"]["reference"], selection["own_pin_ids"])
        self._add_pin_group(self.words[14], selection["pin_ids"])
        self.status.setText(f"{len(components)} {self.words[7]} · {len(selected_pins)} pin · {len(selection['links'])} link")
        self._refresh_labels()
        self.selection_changed.emit(selection)

    def _add_pin_group(self, label, pin_ids):
        group = QTreeWidgetItem([label, ""])
        self.details.addTopLevelItem(group)
        for pin_id in pin_ids:
            pin = self.model.pins[pin_id]
            ref = self.model.components.get(pin.get("component_id"), {}).get("reference", "TP")
            item = QTreeWidgetItem([f"{ref}:{pin['name']}", pin["net_name"] or "?"])
            item.setData(0, Qt.ItemDataRole.UserRole, pin_id)
            group.addChild(item)
        group.setExpanded(True)

    def clear_selection(self):
        self.selection = None
        self.details.clear()
        for item in self._pin_items.values():
            self._style_pin(item, False)
        for item in self._pad_items.values():
            item.setBrush(QBrush(QColor(_PAD)))
        for items in self._body_items.values():
            for item in items:
                pen = QPen(QColor(_BODY_OUTLINE), .7)
                pen.setCosmetic(True)
                item.setPen(pen)
        for item in self._component_items.values():
            item.setBrush(QBrush(QColor(_LABEL)))
        if self._links:
            self._links.setPath(QPainterPath())
        self.status.setText(self.words[9])
        self._refresh_labels()
        self.selection_changed.emit({})

    @staticmethod
    def _style_pin(item, selected):
        radius = _SELECTED_PIN_RADIUS if selected else _PIN_RADIUS
        item.setRect(-radius, -radius, 2 * radius, 2 * radius)
        item.setBrush(QBrush(QColor(_SELECTION if selected else _PIN)))

    def set_layer_visible(self, layer, visible):
        if self.model is None:
            raise ValueError("Load a board first")
        self.model.set_layer_visible(layer, visible)
        self._view_mode_changed()
        self.layer_list.blockSignals(True)
        for i in range(self.layer_list.count()):
            row = self.layer_list.item(i)
            if row.data(Qt.ItemDataRole.UserRole) == layer:
                row.setCheckState(Qt.CheckState.Checked if visible else Qt.CheckState.Unchecked)
        self.layer_list.blockSignals(False)

    def _view_mode_changed(self, *_):
        if self.model is None:
            return
        assembly = self.view_mode.currentData() == "assembly"
        for layer, item in self._layer_items.items():
            item.setVisible(layer in self.model.visible_layers and (not assembly or layer in (17, 28)))
        for items in self._body_items.values():
            for item in items:
                item.setVisible(assembly)
        for pin_id, item in self._pad_items.items():
            item.setVisible(assembly)
        for pin_id, item in self._pin_items.items():
            item.setVisible(not assembly or pin_id not in self._pad_items)
        if self._board_fill is not None:
            self._board_fill.setVisible(assembly and 28 in self.model.visible_layers)
        self._refresh_labels()

    def _layer_changed(self, row):
        self.set_layer_visible(row.data(Qt.ItemDataRole.UserRole), row.checkState() == Qt.CheckState.Checked)

    def _all_layers(self, visible):
        if self.model:
            for layer in self.model.layers:
                self.set_layer_visible(layer, visible)

    def _search(self, query):
        self.results.clear()
        self.results.hide()
        if not self.model:
            return
        result = self.model.search(query)
        for record in result["items"]:
            row = QListWidgetItem(f"{record['label']} [{record['kind']} #{record['id']}]")
            row.setData(Qt.ItemDataRole.UserRole, record)
            self.results.addItem(row)
        self.results.setVisible(bool(result["items"]))
        if query.strip():
            self.status.setText(f"{self.words[13]}: {len(result['items'])}/{result['total']}" if result["total"] else self.words[12])
        elif self.selection is None:
            self.status.setText(self.words[9])

    def _result_pick(self, row):
        record = row.data(Qt.ItemDataRole.UserRole)
        if record["kind"] == "component":
            self.select_component(record["id"])
        else:
            self.select_net(record["id"])

    def _detail_pick(self, item, column):
        pin_id = item.data(0, Qt.ItemDataRole.UserRole)
        if pin_id:
            self.select_pin(pin_id)
