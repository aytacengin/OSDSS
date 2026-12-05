"""Optional native Qt PCB widget for embedding in a future Python application.

No QApplication, top-level window, browser, web server or device connection is
created on import. The host owns the application, layout and event loop.
"""

from collections import defaultdict
import html
import math

try:
    from PySide6.QtCore import Qt, QRectF, Signal
    from PySide6.QtGui import QColor, QBrush, QFont, QPainter, QPainterPath, QPen
    from PySide6.QtWidgets import (QWidget, QGraphicsView, QGraphicsScene, QGraphicsItem,
        QVBoxLayout, QHBoxLayout, QSplitter, QLineEdit, QPushButton, QLabel,
        QListWidget, QListWidgetItem, QTreeWidget, QTreeWidgetItem, QCheckBox)
except ImportError as error:
    raise ImportError('Native PCB viewing requires: python -m pip install ".[board-ui]"') from error

from .board_model import BoardModel

_WORDS = {
    "en": ["Search component or net", "Fit board", "Clear selection", "Layers", "All", "None",
           "Logical connection lines", "Component / pin", "Net", "Select a component or pin",
           "Layer", "Pins have unknown layers. Dashed links show logical net membership, not copper routing.",
           "No matches", "Results", "Connected pins", "Source layers; front/back identities are unverified"],
    "tr": ["Bileşen veya hat ara", "Kartı sığdır", "Seçimi temizle", "Katmanlar", "Tümü", "Hiçbiri",
           "Mantıksal bağlantı çizgileri", "Bileşen / pin", "Hat", "Bileşen veya pin seç",
           "Katman", "Pinlerin katmanı bilinmiyor. Kesikli çizgiler aynı hattaki bağlantıları gösterir; bakır güzergâhı değildir.",
           "Eşleşme yok", "Sonuç", "Bağlı pinler", "Dosyadaki katmanlar; ön/arka yüz kimliği doğrulanmadı"],
}


class _BoardView(QGraphicsView):
    picked = Signal(str, object)

    def __init__(self, scene, parent=None):
        super().__init__(scene, parent)
        self.setRenderHint(QPainter.RenderHint.Antialiasing)
        self.setBackgroundBrush(QColor("#101820"))
        self.setDragMode(QGraphicsView.DragMode.ScrollHandDrag)
        self.setTransformationAnchor(QGraphicsView.ViewportAnchor.AnchorUnderMouse)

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
        scale = self.transform().m11() * factor
        if 0.0001 <= scale <= 10000:
            self.scale(factor, factor)
        event.accept()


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
        self._links = None
        layout = QVBoxLayout(self)
        toolbar = QHBoxLayout()
        self.search = QLineEdit()
        self.search.setPlaceholderText(self.words[0])
        self.search.setMaxLength(200)
        toolbar.addWidget(self.search, 1)
        for caption, callback in ((self.words[1], self.fit_board), (self.words[2], self.clear_selection)):
            button = QPushButton(caption)
            button.clicked.connect(callback)
            toolbar.addWidget(button)
        layout.addLayout(toolbar)
        splitter = QSplitter()
        panel = QWidget()
        sidebar = QVBoxLayout(panel)
        self.results = QListWidget()
        self.results.setMaximumHeight(160)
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
        self.layer_list.setMaximumHeight(190)
        sidebar.addWidget(self.layer_list)
        self.show_links = QCheckBox(self.words[6])
        self.show_links.setChecked(True)
        sidebar.addWidget(self.show_links)
        self.details = QTreeWidget()
        self.details.setHeaderLabels([self.words[7], self.words[8]])
        self.details.setMinimumWidth(260)
        sidebar.addWidget(self.details, 1)
        splitter.addWidget(panel)
        self.scene = QGraphicsScene(self)
        self.view = _BoardView(self.scene)
        splitter.addWidget(self.view)
        splitter.setStretchFactor(1, 1)
        splitter.setSizes([280, 900])
        layout.addWidget(splitter, 1)
        self.status = QLabel(self.words[9])
        self.status.setTextFormat(Qt.TextFormat.PlainText)
        layout.addWidget(self.status)
        legend = QLabel(self.words[11])
        legend.setWordWrap(True)
        layout.addWidget(legend)
        self.view.picked.connect(self._pick)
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
        self.scene.clear()
        self._layer_items, self._pin_items, self._component_items = {}, {}, {}
        self._links = None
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
            color = QColor.fromHsv((layer * 47) % 360, 95, 155)
            pen = QPen(color, 1)
            pen.setCosmetic(True)
            item = self.scene.addPath(path, pen)
            item.setAcceptedMouseButtons(Qt.MouseButton.NoButton)
            item.setVisible(layer in model.visible_layers)
            self._layer_items[layer] = item
            row = QListWidgetItem(f"{self.words[10]} {layer}")
            row.setData(Qt.ItemDataRole.UserRole, layer)
            row.setFlags(row.flags() | Qt.ItemFlag.ItemIsUserCheckable)
            row.setCheckState(Qt.CheckState.Checked if layer in model.visible_layers else Qt.CheckState.Unchecked)
            row.setForeground(color)
            self.layer_list.addItem(row)
        self.layer_list.blockSignals(False)
        coordinates = [(p["x_mil"], p["y_mil"]) for p in model.pins.values()]
        bounds = self.scene.itemsBoundingRect()
        for x, y in coordinates:
            bounds = bounds.united(QRectF(x, y, 0.01, 0.01))
        span = max(bounds.width(), bounds.height(), 1)
        unit = span / 800
        pen = QPen(QColor("#101820"), 0.3)
        pen.setCosmetic(True)
        for pin_id, pin in model.pins.items():
            item = self.scene.addEllipse(-2 * unit, -2 * unit, 4 * unit, 4 * unit, pen, QBrush(QColor("#78bdc8")))
            item.setPos(pin["x_mil"], pin["y_mil"])
            item.setZValue(10)
            item.setData(0, "pin")
            item.setData(1, pin_id)
            reference = model.components.get(pin.get("component_id"), {}).get("reference", "TP")
            item.setToolTip(html.escape(f"{reference}:{pin['name']} | {pin['net_name'] or '?'}"))
            self._pin_items[pin_id] = item
        for component_id, component in model.components.items():
            pins = [model.pins[p] for p in model.component_pins.get(component_id, [])]
            if not pins:
                continue
            x = math.fsum(p["x_mil"] for p in pins) / len(pins)
            y = math.fsum(p["y_mil"] for p in pins) / len(pins)
            font = QFont(self.font())
            font.setPointSizeF(7)
            item = self.scene.addSimpleText(component["reference"], font)
            item.setBrush(QBrush(QColor("#d5e3eb")))
            item.setScale(unit)
            item.setPos(x - item.boundingRect().width() * unit / 2, y - 12 * unit)
            item.setZValue(20)
            item.setData(0, "component")
            item.setData(1, component_id)
            self._component_items[component_id] = item
        self._links = self.scene.addPath(QPainterPath())
        self._links.setAcceptedMouseButtons(Qt.MouseButton.NoButton)
        self._links.setZValue(5)
        self.scene.setSceneRect(bounds.adjusted(-span * .04, -span * .04, span * .04, span * .04))
        self.clear_selection()
        self._search(self.search.text())
        self.fit_board()

    def fit_board(self):
        if self.model is not None:
            self.view.fitInView(self.scene.sceneRect(), Qt.AspectRatioMode.KeepAspectRatio)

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
            item.setBrush(QBrush(QColor("#ffd166" if pin_id in selected_pins else "#78bdc8")))
        for identifier, item in self._component_items.items():
            item.setBrush(QBrush(QColor("#ffd166" if identifier in components else "#d5e3eb")))
        path = QPainterPath()
        for link in selection["links"]:
            a, b = self.model.pins[link["from_pin"]], self.model.pins[link["to_pin"]]
            path.moveTo(a["x_mil"], a["y_mil"])
            path.lineTo(b["x_mil"], b["y_mil"])
        self._links.setPath(path)
        pen = QPen(QColor("#f2b84b"), 1.2, Qt.PenStyle.DashLine)
        pen.setCosmetic(True)
        self._links.setPen(pen)
        self._links.setVisible(self.show_links.isChecked())
        self.details.clear()
        if selection["kind"] == "component":
            self._add_pin_group(selection["component"]["reference"], selection["own_pin_ids"])
        self._add_pin_group(self.words[14], selection["pin_ids"])
        self.status.setText(f"{len(components)} {self.words[7]} · {len(selected_pins)} pin · {len(selection['links'])} link")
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
            item.setBrush(QBrush(QColor("#78bdc8")))
        for item in self._component_items.values():
            item.setBrush(QBrush(QColor("#d5e3eb")))
        if self._links:
            self._links.setPath(QPainterPath())
        self.status.setText(self.words[9])
        self.selection_changed.emit({})

    def set_layer_visible(self, layer, visible):
        if self.model is None:
            raise ValueError("Load a board first")
        self.model.set_layer_visible(layer, visible)
        self._layer_items[layer].setVisible(visible)
        self.layer_list.blockSignals(True)
        for i in range(self.layer_list.count()):
            row = self.layer_list.item(i)
            if row.data(Qt.ItemDataRole.UserRole) == layer:
                row.setCheckState(Qt.CheckState.Checked if visible else Qt.CheckState.Unchecked)
        self.layer_list.blockSignals(False)

    def _layer_changed(self, row):
        self.set_layer_visible(row.data(Qt.ItemDataRole.UserRole), row.checkState() == Qt.CheckState.Checked)

    def _all_layers(self, visible):
        if self.model:
            for layer in self.model.layers:
                self.set_layer_visible(layer, visible)

    def _search(self, query):
        self.results.clear()
        if not self.model:
            return
        result = self.model.search(query)
        for record in result["items"]:
            row = QListWidgetItem(f"{record['label']} [{record['kind']} #{record['id']}]")
            row.setData(Qt.ItemDataRole.UserRole, record)
            self.results.addItem(row)
        if query.strip():
            self.status.setText(f"{self.words[13]}: {len(result['items'])}/{result['total']}" if result["total"] else self.words[12])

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
