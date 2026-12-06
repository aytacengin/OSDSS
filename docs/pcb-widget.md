# Embeddable Python PCB viewer / Python PCB bileşeni

<div dir="ltr">

**English** · [Türkçe](https://github.com/aytacengin/OSDSS/blob/main/docs/pcb-widget.tr.md) · [简体中文](https://github.com/aytacengin/OSDSS/blob/main/docs/pcb-widget.zh.md) · [हिन्दी](https://github.com/aytacengin/OSDSS/blob/main/docs/pcb-widget.hi.md) · [العربية](https://github.com/aytacengin/OSDSS/blob/main/docs/pcb-widget.ar.md)

</div>

The PCB module provides a model selector, separate PCB and PDF tabs, and an embedded viewer for 48 supplied files (29 PCB, 19 PDF). Model selection filters documents only; it does not change the connected aircraft’s service profile. Local-file opening and PDF paging remain available. Folder labels are source-collection hints; board-revision compatibility is not verified. [Library and files](../assets/board-library/README.md)

In the application’s PCB module, successfully opening a file hides the file list to give the document more space. Files shows or hides the list; changing the model or PCB/PDF tab shows it again. Expand view hides the main top bar, service menu and general heading. The board model/type controls, Files and Restore view buttons, and coder footer remain visible; Restore view returns to the normal layout. The PCB canvas uses a light gray background with contrasting component, pin and connection highlights.

Component labels default to Auto: at overview scale they stay hidden, then non-overlapping labels appear as you zoom in. Always/Off can show or hide all labels; hovered or selected component names remain readable. Text keeps its display size instead of enlarging with zoom. The board fits the available area when opened; resizing preserves a user-selected zoom.

OSDSS now includes an optional **native PySide6 QWidget** for PCB viewing. The reference interface embeds this library component directly in its PCB module; it remains reusable in other Python hosts. There is no browser, HTML export, local web server or FlexBV dependency.

## Install the optional component

```bash
python -m pip install ".[board-ui]"
```

This installs the XZZ decoder dependency and PySide6 Essentials. PDF tools are a separate optional extra; install `.[boards,board-ui]` for both. The basic catalog and `BoardModel` do not import Qt. The widget currently provides **English and Turkish** controls; the 12-language catalog does not imply 12-language widget coverage.

On minimal Debian/Ubuntu systems, Qt also needs the system runtime libraries `libegl1` and `libopengl0`, including for offscreen tests. Install them using the distribution's package manager. A real desktop host additionally needs its normal display environment; setting `QT_QPA_PLATFORM=offscreen` is for headless tests, not interactive use.

## Embed in a host application

```python
from drone_service.board_widget import BoardWidget

# The host already owns QApplication, its main window and layout.
viewer = BoardWidget(parent=your_panel, language="tr")
your_layout.addWidget(viewer)
viewer.load_file("local-boards/board.pcb")
viewer.selection_changed.connect(handle_board_selection)
```

Importing the module does not launch a window or create an application/event loop. File loading is explicit and synchronous: a large file can briefly block the host's GUI thread. `load_file` parses before replacing the current board, so invalid input preserves the previous board. The host should handle errors and call `fit_board()` after its initial layout has a usable size. QWidget operations belong on the GUI thread.

The implementation uses the documented Qt [QGraphicsView](https://doc.qt.io/qtforpython-6/PySide6/QtWidgets/QGraphicsView.html) and [QGraphicsItem](https://doc.qt.io/qtforpython-6/PySide6/QtWidgets/QGraphicsItem.html) APIs. The reference interface supplies the host layout; the component can also be embedded independently.

## Interaction contract

- Click a component label to select that component and its separate nets. A component body is not assumed to short different nets together.
- Click a pin, or a pin in the detail list, to isolate its exact net. Connected pins and component labels are highlighted. Dashed lines show shared net membership.
- Search component references, stored labels or net names. Duplicate reference/name strings remain separate records with distinct IDs. Results are limited to 100 and show the total count.
- Toggle numeric source layers separately. **Layer numbers are not verified front/back names.** Pins remain visible because their layer/side is unknown.
- Drag empty board space to pan; use the mouse wheel to zoom. Fit and clear controls are provided. Selection does not reset zoom.
- Turn logical links off to inspect the source geometry alone.

`select_component(component_id)`, `select_pin("pin:0")`, `select_net(net_id)` and `set_layer_visible(layer_id, bool)` also support host-driven interaction. IDs are scoped to the current source file; do not retain them as identities after loading another board. Unassigned net 0 and unresolved nets produce no inferred links.

## Reuse the data model without Qt

```python
from drone_service.board_model import BoardModel

model = BoardModel.from_file("local-boards/board.pcb")
print(model.layers)
result = model.search("GND")
net = next(item for item in result["items"] if item["kind"] == "net")
selection = model.select_net(net["id"])
print(selection["component_ids"], selection["links"])
```

Each link contains source/target pin IDs and the exact net ID. It is an abstract relationship, **not a recovered copper route**. Geometry retains original coordinates. Component labels use the mean of actual pin positions; components without pins have no fabricated position. Unknown sides, mirroring, vias and annotation decoding retain the [reader's limits](board-documents.md).

## Verification

Synthetic tests cover actual offscreen Qt clicks on pin markers and component labels, layer controls, search/detail selection, reloading and invalid input. Relationship tests cover duplicate names, distinct net IDs, test pads and unassigned/unresolved pins. A maintainer-local IMU board with 805 pins/8 layer IDs and a Mavic 3 board with 11,898 pins/14 layer IDs were loaded into the widget. Source documents are unchanged; the supplied collection is now included in the repository.

These checks validate the component and data relationships; they do not establish electrical correctness, board revision compatibility, a completed application interface or a tested EXE distribution.

PCB viewing now defaults to Assembly, drawing source component-body lines/arcs, supported round/rectangular pads with their recorded size/rotation, and a closed layer-28 board outline where present. Routing shows the numeric source-layer paths. Unsupported pad shapes retain a small screen marker. Original coordinates and dashed logical net links remain; photos, component values/BOM and front/back identities are not inferred. Viewer controls remain English/Turkish.

Rotate left/right turns the PCB view by 90° and fits it; Fit preserves the chosen angle. Source coordinates and net relationships do not change. Assembly/Routing switches preserve rotation; successfully opening a new PCB resets it to 0°.
