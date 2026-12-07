"""Read footprints, labelled pads, nets and artwork in KiCad v4 board files."""
import hashlib
import math
import re
from collections import Counter

from .board_reader import BoardFormatError


_TOKEN = re.compile(r'\s+|\(|\)|"(?:[^"\\]|\\.)*"|[^()\s"]+')
MILS_PER_MM = 1 / 0.0254


def _tree(text):
    root = []
    stack = [root]
    cursor = 0
    for count, token in enumerate(_TOKEN.finditer(text)):
        if token.start() != cursor or count > 2_000_000 or len(stack) > 90:
            raise BoardFormatError("Invalid or oversized KiCad expression")
        cursor = token.end()
        value = token.group()
        if value.isspace():
            continue
        if value == "(":
            node = []
            stack[-1].append(node)
            stack.append(node)
        elif value == ")":
            if len(stack) == 1:
                raise BoardFormatError("Unexpected KiCad closing parenthesis")
            stack.pop()
        else:
            stack[-1].append(re.sub(r'\\(["\\])', r'\1', value[1:-1]) if value.startswith('"') else value)
    if cursor != len(text) or len(stack) != 1 or len(root) != 1 or not isinstance(root[0], list):
        raise BoardFormatError("Incomplete KiCad board")
    return root[0]


def _children(node, name):
    return (child for child in node if isinstance(child, list) and child and child[0] == name)


def _field(node, name, default=()):
    return next(_children(node, name), [name, *default])[1:]


def _num(value):
    number = float(value)
    if not math.isfinite(number) or abs(number) > 10_000_000:
        raise BoardFormatError("Invalid KiCad coordinate")
    return number


def _position(coords, origin):
    x, y = (_num(v) for v in coords[:2])
    ox, oy, cosine, sine = origin
    return ((ox + x * cosine + y * sine) * MILS_PER_MM,
            (oy + y * cosine - x * sine) * MILS_PER_MM)


def _line(a, b, layer, width, net=0):
    return dict(layer=layer, x1_mil=a[0], y1_mil=a[1], x2_mil=b[0], y2_mil=b[1], width_mil=width, net_id=net)


def _art(node, origin, layers):
    kind = node[0]
    layer = layers[_field(node, "layer")[0]]
    width = _num(_field(node, "width", ("0",))[0]) * MILS_PER_MM
    if kind in {"gr_line", "fp_line", "segment"}:
        return [_line(_position(_field(node, "start"), origin), _position(_field(node, "end"), origin),
                      layer, width, int(_field(node, "net", ("0",))[0]))]
    if kind.endswith("_poly"):
        points = [_position(v[1:], origin) for v in _children(_field(node, "pts"), "xy")]
        return [_line(a, b, layer, width) for a, b in zip(points, points[1:] + points[:1])]
    circle = kind.endswith("_circle")
    cx, cy = _position(_field(node, "center" if circle else "start"), origin)
    x, y = _position(_field(node, "end"), origin)
    sweep = 360 if circle else _num(_field(node, "angle")[0])
    count = max(1, min(360, math.ceil(abs(sweep) / 5)))
    points = [(x, y)]
    dx, dy = x - cx, y - cy
    for index in range(1, count + 1):
        angle = math.radians(sweep * index / count)
        cosine, sine = math.cos(angle), math.sin(angle)
        points.append((cx + dx * cosine - dy * sine, cy + dx * sine + dy * cosine))
    return [_line(a, b, layer, width) for a, b in zip(points, points[1:])]


_GRAPHICS = {"gr_line", "gr_circle", "gr_arc", "gr_poly", "segment", "fp_line", "fp_circle", "fp_arc", "fp_poly"}


def parse_kicad(data, include_geometry=False):
    if len(data) > 16 * 1024 * 1024:
        raise BoardFormatError("KiCad board exceeds 16 MiB")
    try:
        board = _tree(data.decode("utf-8-sig"))
        if board[:1] != ["kicad_pcb"] or _field(board, "version") != ["4"]:
            raise BoardFormatError("This reader supports KiCad PCB version 4")
        return _decode(board, data, include_geometry)
    except BoardFormatError:
        raise
    except (IndexError, KeyError, ValueError, TypeError) as exc:
        raise BoardFormatError(f"Cannot read KiCad v4 board: {exc}") from exc


def _decode(board, data, include_geometry):
    # Keep OSDSS's outline layer separate from numbered KiCad copper layers.
    layers = {name: (28 if name == "Edge.Cuts" else 100 + int(number))
              for number, name, *_ in _field(board, "layers")}
    nets = {int(node[1]): node[2] for node in _children(board, "net")}
    components, pins, lines = [], [], []
    for idx, part in enumerate(_children(board, "module"), 1):
        at = _field(part, "at")
        angle = math.radians(_num(at[2])) if len(at) > 2 else 0
        origin = (_num(at[0]), _num(at[1]), math.cos(angle), math.sin(angle))
        labels = {text[1]: text[2] for text in _children(part, "fp_text")}
        component = dict(id=idx, reference=labels.get("reference", ""), labels=[labels.get("value", "")])
        parts = [node for node in part if isinstance(node, list) and node and node[0] in _GRAPHICS]
        if include_geometry:
            body = [line for node in parts for line in _art(node, origin, layers)]
            component["body_geometry"] = {"lines": body, "arcs": []}
        component["body_record_count"] = len(parts)
        component["pin_count"] = 0
        for pad in _children(part, "pad"):
            pin_at = _field(pad, "at")
            x, y = _position(pin_at, origin)
            net = int(_field(pad, "net", ("0",))[0])
            width, height = (_num(value) * MILS_PER_MM for value in _field(pad, "size")[:2])
            shape = {"rect": "rectangle", "circle": "circle", "oval": "oval"}.get(pad[3])
            geometry = None
            if shape:
                geometry = dict(shape=shape, width_mil=width, height_mil=height,
                                rotation_degrees=-_num(pin_at[2]) if len(pin_at) > 2 else 0)
            drill = _field(pad, "drill")
            if geometry and drill and drill[0] != "oval":
                geometry["drill_mil"] = _num(drill[0]) * MILS_PER_MM
            pins.append(dict(component_id=idx, name=pad[1], net_id=net, net_name=nets.get(net),
                             net_resolved=net in nets, x_mil=x, y_mil=y, pad_geometry=geometry))
            component["pin_count"] += 1
        components.append(component)
    for node in board:
        if isinstance(node, list) and node and node[0] in _GRAPHICS:
            lines.extend(_art(node, (0, 0, 1, 0), layers))
    if not components and not lines:
        raise BoardFormatError("KiCad file contains no board layout")
    layer_counts = Counter(line["layer"] for line in lines)
    return dict(
        format="kicad-pcb-v4", sha256=hashlib.sha256(data).hexdigest(), source_bytes=len(data),
        text_encoding="utf-8", coordinate_units="mil", coordinate_frame="KiCad board coordinates",
        components=components, pins=pins, nets=[{"id": key, "name": name} for key, name in nets.items()],
        test_pads=[],
        geometry=dict(included=include_geometry, lines=lines if include_geometry else [], arcs=[],
                      layers={str(layer): count for layer, count in layer_counts.items()},
                      outline_record_count=layer_counts[28]),
        counts=dict(components=len(components), pins=len(pins), nets=len(nets), test_pads=0,
                    lines=len(lines), arcs=0, vias=sum(1 for _ in _children(board, "via")), standalone_text=0),
        coverage={"version": 4, "layer_names": {key: name for name, key in layers.items()}},
        warnings=["Lines between selected pins indicate net membership."],
    )
