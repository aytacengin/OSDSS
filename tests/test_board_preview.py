"""Synthetic board preview tests; no archive documents are embedded."""

import copy
import hashlib
import math
from pathlib import Path
import struct
import tempfile
import unittest
from unittest.mock import patch
import xml.etree.ElementTree as ET

from drone_service.board_preview import render_board
from drone_service.board_reader import BoardFormatError

NS = {"s": "http://www.w3.org/2000/svg"}


def raw_board(empty=False):
    main = b""
    if not empty:
        line = struct.pack("<IiiiiII", 28, -100000, -200000, 100000, 200000, 10000, 0)
        main = bytes([5]) + struct.pack("<I", len(line)) + line
    header = bytearray(64)
    header[:11] = b"XZZPCB V1.0"
    image_start = len(header) + 4 + len(main)
    struct.pack_into("<III", header, 32, len(header) - 32, image_start - 32, image_start - 32 + 4)
    return bytes(header) + struct.pack("<I", len(main)) + main + bytes(8)


def decoded_board():
    return {"filename": "synthetic.pcb", "sha256": "a" * 64, "warnings": [],
            "components": [{"id": 1, "reference": "C1", "labels": ["100nF"]},
                           {"id": 2, "reference": "NO_PINS", "labels": []}],
            "pins": [{"component_id": 1, "name": "1", "net_name": "GND", "x_mil": -10, "y_mil": -5},
                     {"component_id": 1, "name": "2", "net_name": "VCC", "x_mil": 10, "y_mil": -5}],
            "test_pads": [{"name": "TP1", "net_name": "GND", "x_mil": -3, "y_mil": 12}],
            "geometry": {"lines": [{"layer": 28, "x1_mil": -20, "y1_mil": -10, "x2_mil": 20, "y2_mil": -10}],
                         "arcs": [{"layer": 28, "x_mil": 0, "y_mil": 0, "radius_mil": 20,
                                   "start_degrees": 270, "end_degrees": 0}]}}


class BoardPreviewTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.directory = Path(self.temp.name)
        self.source = self.directory / "sample.pcb"
        self.source.write_bytes(raw_board())

    def render(self, board=None, name="preview.svg", query=""):
        target = self.directory / name
        if board is None:
            result = render_board(self.source, target, query=query)
        else:
            with patch("drone_service.board_preview.read_board", return_value=copy.deepcopy(board)):
                result = render_board(self.source, target, query=query)
        return result, ET.parse(target).getroot(), target

    def test_real_reader_integration_retains_coordinates_and_source(self):
        before = self.source.read_bytes()
        result, svg, _ = self.render()
        line = svg.find(".//s:line", NS)
        self.assertEqual((line.get("x1"), line.get("y1"), line.get("x2"), line.get("y2")), ("-10", "-20", "10", "20"))
        self.assertEqual(result["source_sha256"], hashlib.sha256(before).hexdigest())
        self.assertEqual(self.source.read_bytes(), before)
        self.assertIn("Not an electrical schematic", " ".join(svg.itertext()))

    def test_output_is_deterministic_across_destinations(self):
        first, _, a = self.render(name="first.svg")
        second, _, b = self.render(name="second.svg")
        self.assertEqual(a.read_bytes(), b.read_bytes())
        self.assertEqual(first["sha256"], second["sha256"])

    def test_component_labels_use_only_actual_pins(self):
        result, svg, _ = self.render(decoded_board())
        labels = svg.findall(".//s:g[@id='component-labels']/s:text", NS)
        self.assertEqual([(label.text, label.get("x"), label.get("y")) for label in labels], [("C1", "0", "-5")])
        self.assertEqual(result["counts"]["unpositioned_components"], 1)
        self.assertEqual(len(svg.findall(".//s:line", NS)), 1)  # No net connections invented.

    def test_query_highlights_component_or_net_without_rescaling(self):
        board = decoded_board()
        plain, a, _ = self.render(board, name="plain.svg")
        found, b, _ = self.render(board, name="net.svg", query="gnd")
        self.assertEqual(plain["bounds_mil"], found["bounds_mil"])
        self.assertEqual(a.get("viewBox"), b.get("viewBox"))
        self.assertEqual(found["highlight_counts"], {"components": 1, "pins": 1, "test_pads": 1})
        self.assertEqual([(c.get("cx"), c.get("cy")) for c in a.findall(".//s:circle", NS)],
                         [(c.get("cx"), c.get("cy")) for c in b.findall(".//s:circle", NS)])
        part, _, _ = self.render(board, name="part.svg", query="C1")
        self.assertEqual(part["highlight_counts"]["pins"], 2)

    def test_short_arc_and_conservative_negative_bounds(self):
        result, svg, _ = self.render(decoded_board())
        self.assertEqual(svg.find(".//s:path", NS).get("d"), "M 20 0 A 20 20 0 0 0 0 -20")
        self.assertEqual(result["bounds_mil"], {"min_x": -20, "min_y": -20, "max_x": 20, "max_y": 20})

    def test_degenerate_arcs_are_disclosed(self):
        board = decoded_board()
        board["geometry"]["arcs"][0]["start_degrees"] = 0
        result, svg, _ = self.render(board)
        self.assertIsNone(svg.find(".//s:path", NS))
        self.assertTrue(any("degenerate arcs" in value for value in result["warnings"]))

    def test_xml_text_is_inert_and_invalid_controls_are_replaced(self):
        board = decoded_board()
        dangerous = '<script onload="bad()">&\x00'
        board["components"][0]["reference"] = dangerous
        result, svg, target = self.render(board, query='<image href="https://example.invalid/">')
        self.assertEqual(svg.find(".//s:g[@id='component-labels']/s:text", NS).text, dangerous.replace("\x00", "\ufffd"))
        self.assertFalse(svg.findall(".//s:script", NS))
        self.assertFalse(svg.findall(".//s:image", NS))
        self.assertIn(b"&lt;script", target.read_bytes())
        self.assertTrue(all(not any(key.lower().startswith("on") or "href" in key for key in node.attrib) for node in svg.iter()))

    def test_existing_output_source_and_wrong_extension_are_rejected(self):
        target = self.directory / "existing.svg"
        target.write_text("existing", encoding="utf-8")
        with self.assertRaises(FileExistsError):
            render_board(self.source, target)
        self.assertEqual(target.read_text(encoding="utf-8"), "existing")
        with self.assertRaisesRegex(ValueError, "differ"):
            render_board(self.source, self.source)
        with self.assertRaisesRegex(ValueError, "extension"):
            render_board(self.source, self.directory / "preview.html")

    def test_empty_and_single_position_previews_have_finite_viewboxes(self):
        self.source.write_bytes(raw_board(empty=True))
        result, svg, _ = self.render()
        self.assertTrue(any("empty-state" in warning for warning in result["warnings"]))
        self.assertTrue(all(math.isfinite(float(value)) for value in svg.get("viewBox").split()))
        board = decoded_board()
        board["geometry"] = {"lines": [], "arcs": []}
        board["components"], board["pins"] = [], []
        _, svg, _ = self.render(board, name="single.svg")
        self.assertTrue(all(float(value) > 0 for value in svg.get("viewBox").split()[2:]))

    def test_limits_and_corrupt_source_fail_before_output_creation(self):
        target = self.directory / "large.svg"
        for variable, limit in [("MAX_SVG_ELEMENTS", 3), ("MAX_SVG_BYTES", 50)]:
            with patch("drone_service.board_preview." + variable, limit):
                with self.assertRaises(BoardFormatError):
                    render_board(self.source, target)
            self.assertFalse(target.exists())
        self.source.write_bytes(b"truncated")
        with self.assertRaises(BoardFormatError):
            render_board(self.source, target)
        self.assertFalse(target.exists())
        for query in (None, "x" * 201):
            with self.assertRaises(ValueError):
                render_board(self.source, target, query=query)

    def test_nonfinite_geometry_is_rejected(self):
        board = decoded_board()
        board["pins"][0]["x_mil"] = float("nan")
        with self.assertRaisesRegex(BoardFormatError, "non-finite"):
            self.render(board)


if __name__ == "__main__":
    unittest.main()
