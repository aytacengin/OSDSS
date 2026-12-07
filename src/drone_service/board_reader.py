"""Read local XZZPCB V1.0 boardviews without a viewer or device connection.

Format reference: OpenBoardView XZZPCBFile.cpp, MIT licensed:
https://github.com/OpenBoardView/OpenBoardView/blob/cc76e697c85efd2285134dfe2df0b7809e4a49d0/src/openboardview/FileFormats/XZZPCBFile.cpp
Copyright (c) 2016 Chloridite and OpenBoardView contributors.
See THIRD_PARTY_NOTICES.md for the retained MIT notice.

This Python reader adds bounded records, signed coordinates, explicit unknown
sides, and structural pin/net linking. No FlexBV implementation is used. The
public XZZ format key is interoperability data, not a FlexBV license key.
Component labels are preserved as labels, not asserted to be BOM values.

Pad dimensions/shape/rotation are additionally checked against the independent
XZZ format notes and the supplied files (no viewer code is incorporated):
https://github.com/AlexeyInwerp/BoardRipper/blob/main/docs/formats/XZZ_FORMAT.md
Only matching, nonzero round/rectangular pad records are rendered as geometry.
"""

from collections import Counter
import hashlib
from pathlib import Path
import re
import struct

MAX_FILE_BYTES = 64 * 1024 * 1024
MAX_RECORDS = 2_000_000
MAX_TEXT_BYTES = 65_536
_MAGIC = b"XZZPCB V1.0"
_TAIL_MARKER = b"v6v6555v6v6"
_PUBLIC_FORMAT_KEY = "dcfc12ac00000000"
_SCALE = 10000


class BoardFormatError(ValueError):
    """Unsupported, truncated or inconsistent board data."""


def _need(data, offset, length, context):
    if offset < 0 or length < 0 or offset + length > len(data):
        raise BoardFormatError(f"Truncated or out-of-bounds {context}")


def _u32(data, offset, context="integer"):
    _need(data, offset, 4, context)
    return struct.unpack_from("<I", data, offset)[0]


def _i32(data, offset):
    _need(data, offset, 4, "coordinate")
    return struct.unpack_from("<i", data, offset)[0]


def _text(data, offset, size, encoding):
    if size > MAX_TEXT_BYTES:
        raise BoardFormatError("Text field exceeds the supported size limit")
    _need(data, offset, size, "text")
    try:
        return bytes(data[offset:offset + size]).decode(encoding).rstrip("\0")
    except (LookupError, UnicodeError) as error:
        raise BoardFormatError(f"Cannot decode board text using {encoding}") from error


class _Budget:
    def __init__(self):
        self.records = 0

    def consume(self):
        self.records += 1
        if self.records > MAX_RECORDS:
            raise BoardFormatError("Board exceeds the supported record limit")


def _records(data, start, end, budget):
    _need(data, start, end - start, "record region")
    cursor = start
    while cursor < end:
        budget.consume()
        if end - cursor < 5:
            raise BoardFormatError("Truncated record header")
        kind = data[cursor]
        size = _u32(data, cursor + 1)
        finish = cursor + 5 + size
        if finish > end:
            raise BoardFormatError("Record extends beyond its containing region")
        yield kind, data[cursor + 5:finish]
        cursor = finish


def _label(payload, encoding):
    return _text(payload, 30, _u32(payload, 26, "label length"), encoding)


def _geometry_record(kind, payload):
    _need(payload, 0, 28, "arc or line")
    if kind == 5:
        return {"layer": _u32(payload, 0), "x1_mil": _i32(payload, 4) / _SCALE,
                "y1_mil": _i32(payload, 8) / _SCALE, "x2_mil": _i32(payload, 12) / _SCALE,
                "y2_mil": _i32(payload, 16) / _SCALE,
                "width_mil": _u32(payload, 20) / _SCALE, "net_id": _u32(payload, 24)}
    return {"layer": _u32(payload, 0), "x_mil": _i32(payload, 4) / _SCALE,
            "y_mil": _i32(payload, 8) / _SCALE, "radius_mil": _u32(payload, 12) / _SCALE,
            "start_degrees": _i32(payload, 16) / _SCALE,
            "end_degrees": _i32(payload, 20) / _SCALE,
            "width_mil": _u32(payload, 24) / _SCALE}


def _pin(payload, encoding):
    size = _u32(payload, 20, "pin name length")
    name = _text(payload, 24, size, encoding)
    geometry_start = 24 + size
    _need(payload, geometry_start, 36, "pin geometry and net")
    # The surveyed XZZ variant has three nine-byte pad records, then five
    # zero terminator bytes. Reject other layouts instead of guessing a net.
    if bytes(payload[geometry_start + 27:geometry_start + 32]) != b"\0" * 5:
        raise BoardFormatError("Unsupported pin geometry record layout")
    net_offset = geometry_start + 32
    shapes = [struct.unpack_from("<IIB", payload, geometry_start + 9 * index) for index in range(3)]
    width, height, shape = shapes[0]
    # The format stores counter-clockwise pad rotation, in 1/10000 degrees.
    # These three records are identical in the supplied collection. They are
    # not proof of top/inner/bottom identity; disagreeing variants stay unknown.
    supported = len(set(shapes)) == 1 and width > 0 and height > 0 and shape in (1, 2)
    pad = ({"width_mil": width / _SCALE, "height_mil": height / _SCALE,
            "shape": "round" if shape == 1 else "rectangle",
            "rotation_degrees": _u32(payload, 16) / _SCALE,
            "drill_mil": _u32(payload, 12) / _SCALE,
            "source": "xzz_pin_record"} if supported else None)
    return {
        "name": name,
        "x_mil": _i32(payload, 4) / _SCALE,
        "y_mil": _i32(payload, 8) / _SCALE,
        "net_id": _u32(payload, net_offset),
        "side": "unknown",
        "pad_geometry": pad,
        "pad_geometry_records": [{"width_mil": w / _SCALE, "height_mil": h / _SCALE,
                                  "shape_code": s} for w, h, s in shapes],
    }


def _part(payload, encoding, cipher, budget, component_id, include_geometry=False):
    if not payload or len(payload) % 8:
        raise BoardFormatError("Encrypted component block is not DES-block aligned")
    decoded = memoryview(cipher.decrypt(bytes(payload)))
    end = 4 + _u32(decoded, 0, "component length")
    if end > len(decoded) or len(decoded) - end > 7:
        raise BoardFormatError("Invalid component length or incorrect format key")
    group_size = _u32(decoded, 22, "component group length")
    group = _text(decoded, 26, group_size, encoding)
    cursor = 26 + group_size
    if cursor >= end:
        raise BoardFormatError("Component has no reference label")
    records = iter(_records(decoded, cursor, end, budget))
    try:
        first_kind, first = next(records)
    except StopIteration as error:
        raise BoardFormatError("Component has no reference label") from error
    if first_kind != 6:
        raise BoardFormatError("Component does not begin with a reference label")
    component = {
        "id": component_id, "reference": _label(first, encoding),
        "group": group, "side": "unknown", "labels": [], "pin_count": 0,
        "body_geometry": {"included": bool(include_geometry), "lines": [], "arcs": []},
        "body_record_count": 0,
    }
    if not component["reference"]:
        raise BoardFormatError("Component reference is empty")
    pins = []
    unknown = Counter()
    for kind, body in records:
        if kind == 9:
            pins.append({"component_id": component_id, **_pin(body, encoding)})
        elif kind == 6:
            label = _label(body, encoding)
            if label and label != component["reference"]:
                component["labels"].append(label)
        elif kind in (1, 5):
            geometry = _geometry_record(kind, body)
            component["body_record_count"] += 1
            if include_geometry:
                component["body_geometry"]["lines" if kind == 5 else "arcs"].append(geometry)
        else:
            unknown[kind] += 1
    component["pin_count"] = len(pins)
    return component, pins, unknown


def _normalise(data):
    if len(data) > MAX_FILE_BYTES:
        raise BoardFormatError("Board exceeds the 64 MiB file limit")
    if len(data) < 44:
        raise BoardFormatError("File is too short for an XZZPCB header")
    tail = data.find(_TAIL_MARKER)
    boundary = len(data) if tail < 0 else tail
    key = data[0x10]
    if data.startswith(_MAGIC):
        decoded = data
        obfuscated = False
    elif key:
        decoded = data[:boundary].translate(bytes(x ^ key for x in range(256))) + data[boundary:]
        obfuscated = True
    else:
        raise BoardFormatError("Unsupported board format; expected XZZPCB V1.0")
    if not decoded.startswith(_MAGIC):
        raise BoardFormatError("Unsupported board format; expected XZZPCB V1.0")
    return memoryview(decoded)[:boundary], len(data) - boundary, obfuscated


def parse_board(data: bytes, *, key_hex=None, include_geometry=False, text_encoding="gb18030") -> dict:
    """Decode an XZZ boardview into components, pins, nets and optional geometry.

    Strings default to the legacy Chinese encoding used by the supplied archive;
    callers can explicitly select UTF-8 for other exports. Coordinates remain in
    the original file frame, in mils (1 mil = 0.0254 mm). Side, mirroring and
    split-board pairing are deliberately not inferred. Embedded images and
    post-marker annotations are counted but not decoded.
    """
    if not isinstance(data, bytes):
        raise TypeError("Board data must be bytes")
    key_text = _PUBLIC_FORMAT_KEY if key_hex is None else key_hex
    if not isinstance(key_text, str) or not re.fullmatch(r"[0-9a-fA-F]{16}", key_text):
        raise BoardFormatError("Format key must contain exactly 16 hexadecimal digits")
    decoded, tail_bytes, obfuscated = _normalise(data)
    budget = _Budget()

    def region(header_offset, label):
        start = 32 + _u32(decoded, header_offset, label + " offset")
        size = _u32(decoded, start, label + " length")
        _need(decoded, start + 4, size, label)
        return start, start + 4 + size

    main_start, main_end = region(0x20, "main data")
    net_start, net_end = region(0x28, "net data")
    if main_start < 44 or net_start < main_end:
        raise BoardFormatError("Overlapping or invalid main/net regions")
    image_start = 32 + _u32(decoded, 0x24, "image offset")
    if not main_end <= image_start <= net_start:
        raise BoardFormatError("Invalid image region")

    net_map = {}
    cursor = net_start + 4
    while cursor < net_end:
        budget.consume()
        size = _u32(decoded, cursor, "net record length")
        if size < 8 or cursor + size > net_end:
            raise BoardFormatError("Invalid net record size")
        net_id = _u32(decoded, cursor + 4, "net id")
        if net_id in net_map:
            raise BoardFormatError("Duplicate net id")
        net_map[net_id] = _text(decoded, cursor + 8, size - 8, text_encoding)
        cursor += size

    components, pins, test_pads = [], [], []
    block_counts, layers, unknown_parts = Counter(), Counter(), Counter()
    lines, arcs = [], []
    cipher = None
    outline_records = 0
    for kind, payload in _records(decoded, main_start + 4, main_end, budget):
        block_counts[kind] += 1
        if kind == 7:
            if cipher is None:
                try:
                    from Crypto.Cipher import DES
                except ImportError as error:
                    raise BoardFormatError("XZZ component decoding requires the optional 'boards' dependencies") from error
                cipher = DES.new(bytes.fromhex(key_text), DES.MODE_ECB)
            component, part_pins, unknown = _part(payload, text_encoding, cipher, budget, len(components) + 1, include_geometry)
            components.append(component)
            pins.extend(part_pins)
            unknown_parts.update(unknown)
        elif kind == 9:
            test_pads.append(_pin(payload, text_encoding))
        elif kind in (1, 5):
            _need(payload, 0, 28, "arc or line")
            layer = _u32(payload, 0)
            layers[layer] += 1
            outline_records += layer == 28
            if include_geometry and kind == 5:
                lines.append(_geometry_record(kind, payload))
            elif include_geometry:
                arcs.append(_geometry_record(kind, payload))

    unresolved = Counter()
    for pin in pins + test_pads:
        pin["net_name"] = net_map.get(pin["net_id"])
        pin["net_resolved"] = pin["net_id"] in net_map
        if not pin["net_resolved"] and pin["net_id"] != 0:
            unresolved[pin["net_id"]] += 1
    duplicate_refs = {name: count for name, count in Counter(x["reference"] for x in components).items() if count > 1}
    unknown_blocks = {str(kind): count for kind, count in block_counts.items() if kind not in (1, 2, 5, 6, 7, 9)}
    warnings = ["Component and pin sides are unknown; coordinates are not mirrored or paired across board views.",
                "Component body labels are preserved text, not verified component values."]
    if block_counts[2] or block_counts[6]:
        warnings.append("Via and standalone text records are counted but not decoded.")
    if tail_bytes:
        warnings.append("Post-marker annotations are present but not decoded.")
    if unknown_blocks or unknown_parts:
        warnings.append("Unknown typed records were skipped using their declared lengths.")
    if unresolved:
        warnings.append("Some nonzero pin net ids do not resolve in this file's net table.")
    if duplicate_refs:
        warnings.append("Repeated component references are retained with distinct component ids.")
    if any(pin["pad_geometry"] is None for pin in pins + test_pads):
        warnings.append("Unsupported or inconsistent pad shapes use symbolic pin markers, not inferred footprints.")
    return {
        "format": "xzzpcb-v1", "sha256": hashlib.sha256(data).hexdigest(),
        "source_bytes": len(data), "text_encoding": text_encoding,
        "coordinate_units": "mil", "coordinate_frame": "original file coordinates",
        "components": components, "pins": pins,
        "nets": [{"id": key, "name": value} for key, value in net_map.items()],
        "test_pads": test_pads,
        "geometry": {"included": bool(include_geometry), "lines": lines, "arcs": arcs,
                     "layers": {str(k): v for k, v in sorted(layers.items())}, "outline_record_count": outline_records},
        "counts": {"components": len(components), "pins": len(pins), "nets": len(net_map),
                   "test_pads": len(test_pads), "lines": block_counts[5], "arcs": block_counts[1],
                   "vias": block_counts[2], "standalone_text": block_counts[6]},
        "coverage": {"xor_normalized": obfuscated, "decoded_component_blocks": block_counts[7],
                     "annotation_tail_bytes": tail_bytes, "image_region_bytes": net_start - image_start,
                     "unresolved_net_ids": dict(unresolved), "duplicate_references": duplicate_refs,
                     "unknown_block_types": unknown_blocks,
                     "unknown_component_record_types": {str(k): v for k, v in unknown_parts.items()}},
        "warnings": warnings,
    }


def read_board(path, *, key_hex=None, include_geometry=False, text_encoding="gb18030") -> dict:
    """Read one local file, without modifying it or uploading its content."""
    source = Path(path)
    if not source.is_file():
        raise BoardFormatError("Board path must identify a regular file")
    with source.open("rb") as stream:
        data = stream.read(MAX_FILE_BYTES + 1)
    if source.suffix.lower() == ".kicad_pcb":
        from .kicad_reader import parse_kicad
        result = parse_kicad(data, include_geometry=include_geometry)
    else:
        result = parse_board(data, key_hex=key_hex, include_geometry=include_geometry, text_encoding=text_encoding)
    return {"filename": source.name, **result}


def search_board(board: dict, query: str, *, limit: int = 100) -> dict:
    """Search component references/labels, pin names and net names locally."""
    if not isinstance(query, str) or not query.strip():
        raise ValueError("Provide a nonempty board search query")
    if type(limit) is not int or limit < 1 or limit > 10000:
        raise ValueError("Search limit must be between 1 and 10000")
    term = query.casefold()
    references = {part["id"]: part["reference"] for part in board["components"]}
    matches = {
        "components": [p for p in board["components"] if any(term in s.casefold() for s in [p["reference"], *p["labels"]])],
        "pins": [p for p in board["pins"] if any(term in s.casefold() for s in
                  [p["name"], p["net_name"] or "", references[p["component_id"]]])],
        "nets": [n for n in board["nets"] if term in n["name"].casefold()],
        "test_pads": [p for p in board["test_pads"] if any(term in s.casefold() for s in [p["name"], p["net_name"] or ""])],
    }
    return {"query": query, "counts": {k: len(v) for k, v in matches.items()},
            "truncated": {k: len(v) > limit for k, v in matches.items()},
            **{k: v[:limit] for k, v in matches.items()}}
