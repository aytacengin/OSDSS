"""Deterministic, local-only SVG previews of decoded XZZ board records.

No component outlines, wiring or pad dimensions are inferred. Arc endpoints use
the shortest-arc convention of the MIT OpenBoardView XZZ reader referenced in
board_reader.py and THIRD_PARTY_NOTICES.md. Strokes and pin markers are display
symbols; their sizes do not represent manufacturing dimensions.
"""

from collections import defaultdict
import hashlib
import math
from pathlib import Path
import xml.etree.ElementTree as ET

from .board_reader import BoardFormatError, read_board

MAX_SVG_ELEMENTS = 500_000
MAX_SVG_BYTES = 64 * 1024 * 1024
MAX_QUERY_LENGTH = 200
_NS = "http://www.w3.org/2000/svg"


def _number(value):
    if not math.isfinite(value):
        raise BoardFormatError("Cannot render non-finite coordinates")
    return format(0 if abs(value) < 0.00000005 else value, ".7f").rstrip("0").rstrip(".") or "0"


def _xml_text(value):
    # XML 1.0 excludes control characters even when text is properly escaped.
    return "".join(c if c in "\t\n\r" or 0x20 <= ord(c) <= 0xD7FF
                   or 0xE000 <= ord(c) <= 0xFFFD or 0x10000 <= ord(c) <= 0x10FFFF
                   else "\ufffd" for c in str(value))


def _arc_path(arc):
    radius = arc["radius_mil"]
    start, end = sorted((arc["start_degrees"], arc["end_degrees"]))
    if radius <= 0 or start == end:
        return None
    # XZZ's published reader interprets a pair as the shorter circular arc.
    if end - start > 180:
        start += 360
    span = end - start
    if abs(span) > 180:
        raise BoardFormatError("Arc angles exceed the supported XZZ range")
    x, y = arc["x_mil"], arc["y_mil"]
    a, b = math.radians(start), math.radians(end)
    point1 = (_number(x + radius * math.cos(a)), _number(y + radius * math.sin(a)))
    point2 = (_number(x + radius * math.cos(b)), _number(y + radius * math.sin(b)))
    return f"M {point1[0]} {point1[1]} A {_number(radius)} {_number(radius)} 0 0 {int(span > 0)} {point2[0]} {point2[1]}"


def render_board(path, output, *, query="") -> dict:
    """Write a new static .svg, retaining all original geometry during searches.

    Pin circles and label positions are visual annotations. A component label is
    placed at the mean of that component's actual pin coordinates. Components
    without pins are not positioned. All decoded layers are overlaid, with no
    mirroring, side assignment, external resources, scripts or inferred wiring.
    Existing outputs (including symlinks) are never overwritten.
    """
    if not isinstance(query, str) or len(query) > MAX_QUERY_LENGTH:
        raise ValueError(f"Query must be text of at most {MAX_QUERY_LENGTH} characters")
    source = Path(path).resolve()
    target = Path(output)
    if source == target.resolve():
        raise ValueError("Preview output must differ from its source")
    if target.suffix.lower() != ".svg":
        raise ValueError("Board preview output must have a .svg extension")
    if target.exists() or target.is_symlink():
        raise FileExistsError("Preview output already exists; choose a new filename")
    board = read_board(source, include_geometry=True)
    term = query.strip().casefold()
    parts = {part["id"]: part for part in board["components"]}
    pins_by_part = defaultdict(list)
    for pin in board["pins"]:
        pins_by_part[pin["component_id"]].append(pin)
    matched_parts = {part["id"] for part in board["components"] if term and
                     any(term in text.casefold() for text in [part["reference"], *part["labels"]])}

    def matches(pin):
        return bool(term and (pin.get("component_id") in matched_parts or
                             term in (pin.get("net_name") or "").casefold()))

    pin_matches = [matches(pin) for pin in board["pins"]]
    pad_matches = [bool(matches(pin) or (term and term in pin["name"].casefold()))
                   for pin in board["test_pads"]]
    highlighted_labels = matched_parts | {pin["component_id"] for pin, match in
                                          zip(board["pins"], pin_matches) if match}
    lines = board["geometry"]["lines"]
    arcs = board["geometry"]["arcs"]
    positions = []
    for line in lines:
        positions.extend(((line["x1_mil"], line["y1_mil"]), (line["x2_mil"], line["y2_mil"])))
    for arc in arcs:
        x, y, r = arc["x_mil"], arc["y_mil"], arc["radius_mil"]
        positions.extend(((x - r, y - r), (x + r, y + r)))
    positions.extend((pin["x_mil"], pin["y_mil"]) for pin in board["pins"] + board["test_pads"])
    if positions and not all(math.isfinite(value) for point in positions for value in point):
        raise BoardFormatError("Cannot render non-finite coordinates")
    empty = not positions
    xmin, ymin = (min(point[i] for point in positions) for i in (0, 1)) if positions else (0, 0)
    xmax, ymax = (max(point[i] for point in positions) for i in (0, 1)) if positions else (100, 100)
    span = max(xmax - xmin, ymax - ymin, 1)
    unit = span / 1000
    margin, header = 50 * unit, 130 * unit
    width, height = span + margin * 2, max(ymax - ymin, span * 0.25) + margin * 2 + header
    view = (xmin - margin, ymin - margin - header, width, height)
    count = 1
    root = ET.Element("svg", {"xmlns": _NS, "viewBox": " ".join(_number(n) for n in view),
                              "width": "1200", "height": _number(1200 * height / width),
                              "role": "img", "aria-labelledby": "preview-title preview-description"})

    def add(parent, tag, attributes=None, text=None):
        nonlocal count
        count += 1
        if count > MAX_SVG_ELEMENTS:
            raise BoardFormatError("Preview exceeds the SVG element limit")
        node = ET.SubElement(parent, tag, {key: _xml_text(value) for key, value in (attributes or {}).items()})
        if text is not None:
            node.text = _xml_text(text)
        return node

    add(root, "title", {"id": "preview-title"}, "PCB boardview preview: " + board["filename"])
    add(root, "desc", {"id": "preview-description"},
        "Raw original coordinate frame in mils; X right, Y down. Component and pin sides unknown. "
        "All decoded layers overlaid. Not an electrical schematic. Pin markers and line strokes are display symbols. "
        "Component labels are at the mean of actual pin positions. No inferred wiring or component outlines.")
    add(root, "rect", {"x": _number(view[0]), "y": _number(view[1]), "width": _number(width),
                       "height": _number(height), "fill": "#101820"})
    heading = add(root, "g", {"fill": "#e8edf2", "font-family": "sans-serif", "font-size": _number(12 * unit)})
    header_lines = ["PCB BOARDVIEW | " + board["filename"][:100],
                    "Raw coordinates (mil): X right, Y down | sides unknown | all layers overlaid",
                    "Not an electrical schematic. Markers / strokes are display symbols, not pad / trace dimensions.",
                    "Component labels: mean of actual pin positions. No inferred wiring.",
                    "Highlight: " + ((query[:100] + ("..." if len(query) > 100 else "")) if term else "none")]
    for index, text in enumerate(header_lines):
        add(heading, "text", {"x": _number(xmin), "y": _number(ymin - header + index * 20 * unit)}, text)
    geometry = add(root, "g", {"id": "geometry", "fill": "none", "stroke-width": _number(unit), "stroke-linecap": "round"})
    for line in lines:
        add(geometry, "line", {"x1": _number(line["x1_mil"]), "y1": _number(line["y1_mil"]),
                               "x2": _number(line["x2_mil"]), "y2": _number(line["y2_mil"]),
                               "stroke": "#a7bfd2" if line["layer"] == 28 else "#44596c",
                               "data-layer": str(line["layer"])})
    omitted_arcs = 0
    for arc in arcs:
        d = _arc_path(arc)
        if d is None:
            omitted_arcs += 1
            continue
        add(geometry, "path", {"d": d, "stroke": "#a7bfd2" if arc["layer"] == 28 else "#44596c",
                               "data-layer": str(arc["layer"])})
    pin_group = add(root, "g", {"id": "pins", "stroke": "#101820", "stroke-width": _number(unit * 0.4)})
    for collection, flags, kind in ((board["pins"], pin_matches, "pin"), (board["test_pads"], pad_matches, "test-pad")):
        for pin, match in zip(collection, flags):
            circle = add(pin_group, "circle", {"cx": _number(pin["x_mil"]), "cy": _number(pin["y_mil"]),
                                              "r": _number(2.4 * unit), "fill": "#ffcc55" if match else "#76bbc6",
                                              "class": kind + (" matched" if match else "")})
            reference = parts[pin["component_id"]]["reference"] + ":" if "component_id" in pin else ""
            add(circle, "title", text=reference + pin["name"] + " | net: " + (pin.get("net_name") or "unresolved")
                + " | (" + _number(pin["x_mil"]) + ", " + _number(pin["y_mil"]) + ") mil | side unknown")
    labels = add(root, "g", {"id": "component-labels", "font-family": "sans-serif", "font-size": _number(7 * unit),
                              "text-anchor": "middle", "stroke": "#101820", "stroke-width": _number(unit * 0.5),
                              "paint-order": "stroke fill"})
    positioned = 0
    for part in board["components"]:
        actual = pins_by_part[part["id"]]
        if not actual:
            continue
        positioned += 1
        x = math.fsum(pin["x_mil"] for pin in actual) / len(actual)
        y = math.fsum(pin["y_mil"] for pin in actual) / len(actual)
        add(labels, "text", {"x": _number(x), "y": _number(y), "dy": _number(-4 * unit),
                             "data-component-id": str(part["id"]),
                             "fill": "#ffcc55" if part["id"] in highlighted_labels else "#dce7f0"}, part["reference"])
    if empty:
        add(root, "text", {"x": "0", "y": "50", "fill": "#e8edf2", "font-size": "5"}, "No decoded drawable geometry or pins.")
    data = ET.tostring(root, encoding="utf-8", xml_declaration=True) + b"\n"
    if len(data) > MAX_SVG_BYTES:
        raise BoardFormatError("Preview exceeds the 64 MiB SVG file limit")
    # Exclusive creation also closes the preflight race with other writers.
    with target.open("xb") as stream:
        stream.write(data)
    warnings = [*board["warnings"], "SVG is a raw boardview, not an electrical schematic; all decoded layers are overlaid.",
                "Pin markers and line strokes use display sizes, not manufacturing dimensions."]
    if board.get("format") != "kicad-pcb-v4":
        warnings.append("Arc pairs use the published XZZ shortest-arc convention; bounding boxes conservatively include their full circles.")
    missing = len(board["components"]) - positioned
    if missing:
        warnings.append(f"{missing} components have no decoded pins and therefore no positioned label.")
    if omitted_arcs:
        warnings.append(f"{omitted_arcs} degenerate arcs have no drawable span and were omitted.")
    if empty:
        warnings.append("No decoded drawable geometry or pins; an empty-state preview was written.")
    return {"output": str(target.resolve()), "format": "svg", "bytes": len(data),
            "sha256": hashlib.sha256(data).hexdigest(), "source_sha256": board["sha256"],
            "coordinate_units": "mil", "coordinate_frame": "original file coordinates; X right, Y down; sides unknown",
            "bounds_mil": {"min_x": xmin, "min_y": ymin, "max_x": xmax, "max_y": ymax},
            "query": query, "counts": {"lines": len(lines), "arcs": len(arcs) - omitted_arcs,
                                          "pins": len(board["pins"]), "test_pads": len(board["test_pads"]),
                                          "component_labels": positioned, "unpositioned_components": missing,
                                          "svg_elements": count},
            "highlight_counts": {"components": len(highlighted_labels), "pins": sum(pin_matches), "test_pads": sum(pad_matches)},
            "warnings": warnings}
