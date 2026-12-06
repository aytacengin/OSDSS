"""Synthetic XZZ fixtures: no third-party board data is embedded here."""

import hashlib
import struct
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

try:
    from Crypto.Cipher import DES
except ImportError:
    DES = None

from drone_service.board_reader import BoardFormatError, parse_board, read_board, search_board


def u32(value):
    return struct.pack("<I", value)


def block(kind, payload):
    return bytes([kind]) + u32(len(payload)) + payload


def label(value, encoding="gb18030"):
    text = value.encode(encoding)
    return bytes(26) + u32(len(text)) + text


def pin(name, x, y, net_id, suffix=b"", *, width=120000, height=120000, shape=1, angle=0):
    text = name.encode("ascii")
    geometry = (struct.pack("<IIB", width, height, shape) * 3) + bytes(5)
    return struct.pack("<IiiIII", 1, x, y, 0, angle, len(text)) + text + geometry + u32(net_id) + suffix


def part(reference="C1", extra=b"", *, key="dcfc12ac00000000"):
    group = b"0603"
    body = (bytes(22) + u32(len(group)) + group + block(6, label(reference))
            + block(9, pin("1", -10000, 25000, 7))
            + block(9, pin("2", 10000, 25000, 8))
            + block(6, label("100nF")) + extra)
    body = u32(len(body) - 4) + body[4:]
    body += bytes((-len(body)) % 8)
    return DES.new(bytes.fromhex(key), DES.MODE_ECB).encrypt(body)


def board_fixture(*, include_part=True, xor_key=0, tail=b"", extra=b"", part_extra=b"", duplicate_net=False, key="dcfc12ac00000000"):
    main = block(5, struct.pack("<IiiiiII", 28, -10000, 0, 10000, 0, 10000, 0))
    main += block(1, struct.pack("<IiiIIII", 28, 0, 0, 10000, 0, 900000, 10000))
    if include_part:
        main += block(7, part(extra=part_extra, key=key))
    # A trailing annotation follows the true net id: the last u32 is NOT the net.
    main += block(9, pin("TP1", 0, 50000, 7, u32(2) + b"OL" + bytes(4))) + extra
    net_records = b""
    for net_id, name in [(7, b"GND"), (8, b"VCC")] + ([(7, b"OTHER")] if duplicate_net else []):
        net_records += u32(8 + len(name)) + u32(net_id) + name
    header = bytearray(80)  # Deliberately not the usual main offset of 0x40.
    header[:11] = b"XZZPCB V1.0"
    main_start = len(header)
    image_start = main_start + 4 + len(main)
    net_start = image_start + 4
    struct.pack_into("<III", header, 0x20, main_start - 32, image_start - 32, net_start - 32)
    result = bytes(header) + u32(len(main)) + main + u32(0) + u32(len(net_records)) + net_records
    if xor_key:
        result = result.translate(bytes(n ^ xor_key for n in range(256)))
    if tail:
        result += b"v6v6555v6v6" + tail
    return result


class BoardEnvelopeTests(unittest.TestCase):
    def test_offsets_and_geometry_without_crypto_dependency(self):
        result = parse_board(board_fixture(include_part=False), include_geometry=True)
        self.assertEqual(result["geometry"]["lines"][0]["x1_mil"], -1)
        self.assertEqual(result["geometry"]["arcs"][0]["end_degrees"], 90)
        self.assertEqual(result["test_pads"][0]["net_name"], "GND")
        self.assertEqual(result["test_pads"][0]["side"], "unknown")

    def test_truncation_and_region_overruns_are_rejected(self):
        source = board_fixture(include_part=False)
        for end in (0, 10, 43, 80, 84, len(source) - 1):
            with self.subTest(end=end), self.assertRaises(BoardFormatError):
                parse_board(source[:end])
        malformed = bytearray(source)
        struct.pack_into("<I", malformed, 80, len(source) * 2)
        with self.assertRaises(BoardFormatError):
            parse_board(bytes(malformed))

    def test_block_cannot_escape_its_main_region(self):
        source = bytearray(board_fixture(include_part=False))
        struct.pack_into("<I", source, 85, 0xFFFFFFFF)
        with self.assertRaises(BoardFormatError):
            parse_board(bytes(source))

    def test_invalid_duplicate_and_tiny_net_records_are_rejected(self):
        with self.assertRaisesRegex(BoardFormatError, "Duplicate net"):
            parse_board(board_fixture(include_part=False, duplicate_net=True))
        source = bytearray(board_fixture(include_part=False))
        net_start = 32 + struct.unpack_from("<I", source, 40)[0]
        struct.pack_into("<I", source, net_start + 4, 7)
        with self.assertRaisesRegex(BoardFormatError, "net record size"):
            parse_board(bytes(source))

    def test_unknown_record_is_reported_in_coverage(self):
        result = parse_board(board_fixture(include_part=False, extra=block(0x42, b"synthetic")))
        self.assertEqual(result["coverage"]["unknown_block_types"], {"66": 1})
        self.assertTrue(any("Unknown typed records" in message for message in result["warnings"]))

    def test_resource_limits_reject_large_or_excessively_fragmented_input(self):
        source = board_fixture(include_part=False)
        with patch("drone_service.board_reader.MAX_FILE_BYTES", 100):
            with self.assertRaisesRegex(BoardFormatError, "file limit"):
                parse_board(source)
        with patch("drone_service.board_reader.MAX_RECORDS", 2):
            with self.assertRaisesRegex(BoardFormatError, "record limit"):
                parse_board(source)

    def test_unknown_formats_and_invalid_keys_are_rejected(self):
        with self.assertRaisesRegex(BoardFormatError, "Unsupported board format"):
            parse_board(b"Not an XZZ boardview" + bytes(100))
        for key in ("", "bad", "g" * 16, 42):
            with self.subTest(key=key), self.assertRaises(BoardFormatError):
                parse_board(board_fixture(include_part=False), key_hex=key)


@unittest.skipIf(DES is None, "Install the optional boards dependencies")
class BoardComponentTests(unittest.TestCase):
    def test_component_geometry_is_source_strokes_not_a_box_inferred_from_pins(self):
        source_lines = [(-40000, -30000, 50000, -30000), (50000, -30000, 50000, 60000),
                        (50000, 60000, -40000, 60000), (-40000, 60000, -40000, -30000)]
        extra = b"".join(block(5, struct.pack("<IiiiiII", 17, *line, 10000, 0)) for line in source_lines)
        result = parse_board(board_fixture(part_extra=extra), include_geometry=True)
        component = result["components"][0]
        lines = component["body_geometry"]["lines"]
        self.assertEqual(component["body_record_count"], 4)
        self.assertEqual([(line["x1_mil"], line["y1_mil"], line["x2_mil"], line["y2_mil"]) for line in lines],
                         [tuple(value / 10000 for value in line) for line in source_lines])
        self.assertTrue(all(line["layer"] == 17 for line in lines))
        self.assertEqual(component["side"], "unknown")
        without_geometry = parse_board(board_fixture(part_extra=extra))["components"][0]
        self.assertEqual(without_geometry["body_record_count"], 4)
        self.assertEqual(without_geometry["body_geometry"]["lines"], [])

    def test_pad_dimensions_rotation_and_unknown_shape_are_kept_separate(self):
        extra = block(9, pin("RECT", 30000, 40000, 7, width=50000, height=110000, shape=2, angle=900000))
        extra += block(9, pin("UNKNOWN", 30000, 50000, 7, shape=3))
        pads = parse_board(board_fixture(extra=extra))["test_pads"]
        rectangle = next(pad for pad in pads if pad["name"] == "RECT")
        self.assertEqual(rectangle["pad_geometry"]["width_mil"], 5)
        self.assertEqual(rectangle["pad_geometry"]["height_mil"], 11)
        self.assertEqual(rectangle["pad_geometry"]["rotation_degrees"], 90)
        self.assertEqual(rectangle["pad_geometry"]["shape"], "rectangle")
        self.assertEqual(rectangle["side"], "unknown")
        unknown = next(pad for pad in pads if pad["name"] == "UNKNOWN")
        self.assertIsNone(unknown["pad_geometry"])
        self.assertEqual(unknown["pad_geometry_records"][0]["shape_code"], 3)

    def test_decodes_components_and_links_pins_to_named_nets(self):
        result = parse_board(board_fixture())
        component = result["components"][0]
        self.assertEqual(component["reference"], "C1")
        self.assertEqual(component["group"], "0603")
        self.assertEqual(component["labels"], ["100nF"])
        self.assertEqual(component["pin_count"], 2)
        self.assertEqual([p["net_name"] for p in result["pins"]], ["GND", "VCC"])
        self.assertTrue(all(p["component_id"] == component["id"] for p in result["pins"]))
        self.assertEqual(result["pins"][0]["x_mil"], -1)
        self.assertEqual(result["coverage"]["unresolved_net_ids"], {})

    def test_disagreeing_pad_records_do_not_select_a_shape_or_guess_a_face(self):
        source = bytearray(pin("DIFF", 30000, 40000, 7))
        struct.pack_into("<I", source, 24 + len("DIFF") + 9, 90000)
        result = parse_board(board_fixture(extra=block(9, bytes(source))))
        pad = next(p for p in result["test_pads"] if p["name"] == "DIFF")
        self.assertIsNone(pad["pad_geometry"])
        self.assertEqual(pad["side"], "unknown")
        self.assertEqual(pad["pad_geometry_records"][1]["width_mil"], 9)
        self.assertTrue(any("symbolic pin markers" in message for message in result["warnings"]))

    def test_xor_prefix_and_untouched_annotation_tail(self):
        result = parse_board(board_fixture(xor_key=0x38, tail=b"synthetic annotation"))
        self.assertEqual(result["components"][0]["reference"], "C1")
        self.assertTrue(result["coverage"]["xor_normalized"])
        self.assertEqual(result["coverage"]["annotation_tail_bytes"], 11 + len(b"synthetic annotation"))

    def test_wrong_key_and_invalid_decrypted_length_fail_closed(self):
        with self.assertRaises(BoardFormatError):
            parse_board(board_fixture(), key_hex="0101010101010101")
        result = parse_board(board_fixture(key="133457799bbcdff1"), key_hex="133457799bbcdff1")
        self.assertEqual(result["components"][0]["reference"], "C1")

    def test_search_includes_net_pins_and_respects_limits(self):
        result = parse_board(board_fixture())
        search = search_board(result, "gnd", limit=1)
        self.assertEqual(search["nets"][0]["name"], "GND")
        self.assertEqual(search["pins"][0]["name"], "1")
        self.assertEqual(search["test_pads"][0]["name"], "TP1")
        search = search_board(result, "C1", limit=1)
        self.assertEqual(search["counts"]["pins"], 2)
        self.assertTrue(search["truncated"]["pins"])
        with self.assertRaises(ValueError):
            search_board(result, "")

    def test_local_read_preserves_the_original_file(self):
        source = board_fixture(xor_key=0x62)
        digest = hashlib.sha256(source).hexdigest()
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "synthetic.pcb"
            path.write_bytes(source)
            result = read_board(path)
            self.assertEqual(result["filename"], "synthetic.pcb")
            self.assertEqual(result["sha256"], digest)
            self.assertEqual(hashlib.sha256(path.read_bytes()).hexdigest(), digest)


if __name__ == "__main__":
    unittest.main()
