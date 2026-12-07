# Board schematics and PCB references

<div dir="ltr">

**English** · [Türkçe](https://github.com/aytacengin/OSDSS/blob/main/docs/board-documents.tr.md) · [简体中文](https://github.com/aytacengin/OSDSS/blob/main/docs/board-documents.zh.md) · [हिन्दी](https://github.com/aytacengin/OSDSS/blob/main/docs/board-documents.hi.md) · [العربية](https://github.com/aytacengin/OSDSS/blob/main/docs/board-documents.ar.md)

</div>

The PCB module provides a model selector, separate PCB and PDF tabs, and an embedded viewer for 51 supplied files (32 PCB, 19 PDF). Model selection filters documents only; it does not change the connected aircraft’s service profile. Local-file opening and PDF paging remain available. Folder labels are source-collection hints; board-revision compatibility is not verified. [Library and files](../assets/board-library/README.md)

In the application’s PCB module, successfully opening a file hides the file list to give the document more space. Files shows or hides the list; changing the model or PCB/PDF tab shows it again. Expand view hides the main top bar, service menu and general heading. The board model/type controls, Files and Restore view buttons, and coder footer remain visible; Restore view returns to the normal layout. The PCB canvas uses a light gray background with contrasting component, pin and connection highlights.

The maintainer identified the original `DJI 4P IMU` PCB/PDF pair as **DJI Phantom 4 Pro — IMU (P02073.05)**. The manifest records `source_model_label`, `model_basis: maintainer_identified`, `board_code: P02073.05` and the `phantom-4-professional` association for document filtering. Original paths, filenames and SHA-256 values are unchanged.

The library reads local **XZZPCB V1.0 boardviews and PDF pages**. It does not require FlexBV, an Android app, a GUI or a device connection. Filename/model/revision hints remain separate from document-content decoding.

## Install the reader

```bash
python -m pip install ".[boards]"
```

The optional dependencies provide the XZZ format cipher, PDFium rendering and PNG output. The basic profile catalog still has no runtime dependencies. See [third-party notices](../THIRD_PARTY_NOTICES.md).

## Find local documents

```bash
python -m drone_service board-index "path/to/your/board-collection"
python -m drone_service board-index "path/to/your/board-collection" --query PP003675
```

Documents stay on the user's computer. The command does not upload them, launch a viewer or change their contents. It excludes executables and reports relative paths.

## Read and search PCB records

```bash
python -m drone_service board-read "my-boards/board.pcb"
python -m drone_service board-read "my-boards/board.pcb" --query GND
python -m drone_service board-read "my-boards/board.pcb" --geometry
```

Output is JSON with components, pin names and coordinates, net IDs/names, test pads, source SHA-256, counts, coverage and warnings. Optional geometry includes supported line/arc records. A query selects matching component/pin/net names and linked records. Counts/coverage describe the original file; `selection` describes the filtered result.

Python API:

```python
from drone_service.board_reader import read_board, search_board

board = read_board("my-boards/board.pcb")
print(board["counts"])
matches = search_board(board, "GND", limit=20)
print(matches["counts"], matches["truncated"])
```

The extension `.pcb` is not a universal format. Unsupported headers/layouts fail explicitly. Coordinates preserve the source frame in mils. Component/pin sides, mirroring and split-board pairing are unknown. Body labels are text, not verified BOM values. Vias, embedded images and annotation tails are counted but not fully decoded. These limitations are present in output; the reader does not invent missing fields.

## Export PCB previews

```bash
python -m drone_service board-render "my-boards/board.pcb" "board-preview.svg" --query GND
```

This writes a static SVG using decoded line/arc/pin coordinates and component labels. The optional query highlights component or net matches without changing the view scale. Use `from drone_service.board_preview import render_board` for the same Python API. Existing outputs are never overwritten.

The preview preserves the original coordinate frame with all decoded layers overlaid. Sides and mirroring remain unknown. Pin markers and strokes are display symbols, not manufacturing dimensions. No missing wiring, pad sizes or component outlines are inferred. This is a boardview preview, not an electrical schematic or an interactive viewer.

## Read PDF pages and export images

```bash
python -m drone_service board-read "my-boards/board.pdf" --page 1
python -m drone_service board-read "my-boards/board.pdf" --page 1 --query R1
python -m drone_service board-render "my-boards/board.pdf" "preview.png" --page 1 --scale 2
```

Page numbers start at 1. PNG export refuses to overwrite an existing output. For very large pages, reduce the scale. PDF text extraction is not OCR or electrical-connectivity inference; image-only PDFs still render normally even when text is empty.

The implementation uses the documented [PDFium Python API](https://pypdfium2.readthedocs.io/en/stable/python_api.html) to read and render local pages. It does not launch a viewer process or upload documents.

## Optional native interaction

The optional [Python PCB widget](pcb-widget.md) adds clickable components/pins, shared-net links and source-layer switches. It is embedded in the reference interface; it is separate from the static SVG/PNG exports and does not launch a browser.

## Verification and limits

On 2026-12-05 the reader was checked against the maintainer's local collection: **29 XZZ PCB files** decoded, with **51,204 component records, 170,779 pins and 28,137 nets** across the files. Nonzero pin-net IDs resolved within each file. Duplicate/alternate board files can repeat the same physical parts; these are record counts, not counts of distinct real components. All **19 one-page PDFs** were read and rendered to PNG. Eighteen had no extractable text. Source files were unchanged.

This establishes parsing/rendering for that collection, not universal PCB support or correctness of the original drawings. Initial reader tests use synthetic files; the supplied 48-file collection is now also included in the repository.

## Different kinds of evidence

A PDF may be a board photo, a repair note or an electrical schematic. A PCB boardview is not automatically an electrical schematic. Successful decoding does not prove the correct model, hardware revision or electrical interpretation.

The next step is a reviewed document catalog recording aircraft model, board identifier, hardware revision, document type, author/source, license and permitted distribution. Incorrect board revision matches must remain unresolved rather than silently selecting a nearby match.

The supplied collection is included in `assets/board-library`, with unchanged file hashes and original folder paths. The library displays readable aircraft model names, including the maintainer-identified Phantom 4 Pro IMU. No external viewer EXE is included. Users can also read their own local collections.

PCB viewing now defaults to Assembly, drawing source component-body lines/arcs, supported round/rectangular pads with their recorded size/rotation, and a closed layer-28 board outline where present. Routing shows the numeric source-layer paths. Unsupported pad shapes retain a small screen marker. Original coordinates and dashed logical net links remain; photos, component values/BOM and front/back identities are not inferred. Viewer controls remain English/Turkish.

Rotate left/right turns the PCB view by 90° and fits it; Fit preserves the chosen angle. Source coordinates and net relationships do not change. Assembly/Routing switches preserve rotation; successfully opening a new PCB resets it to 0°.
