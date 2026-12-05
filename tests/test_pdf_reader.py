import hashlib
import importlib.util
from pathlib import Path
import tempfile
import unittest

from drone_service.board_documents import read_document, select_linked_records
from drone_service.pdf_reader import read_pdf, render_pdf


def synthetic_pdf():
    stream = b"BT /F1 12 Tf 20 80 Td (Synthetic board reference R1) Tj ET"
    objects = [b"<< /Type /Catalog /Pages 2 0 R >>",
               b"<< /Type /Pages /Kids [3 0 R] /Count 1 >>",
               b"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 240 120] /Resources << /Font << /F1 4 0 R >> >> /Contents 5 0 R >>",
               b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>",
               b"<< /Length " + str(len(stream)).encode() + b" >>\nstream\n" + stream + b"\nendstream"]
    output = b"%PDF-1.4\n"
    offsets = [0]
    for number, obj in enumerate(objects, 1):
        offsets.append(len(output))
        output += str(number).encode() + b" 0 obj\n" + obj + b"\nendobj\n"
    xref = len(output)
    output += b"xref\n0 6\n0000000000 65535 f \n"
    output += b"".join(f"{offset:010d} 00000 n \n".encode() for offset in offsets[1:])
    return output + b"trailer\n<< /Size 6 /Root 1 0 R >>\nstartxref\n" + str(xref).encode() + b"\n%%EOF\n"


@unittest.skipUnless(importlib.util.find_spec("pypdfium2"), "Install the boards extra for PDF tests")
class PdfReaderTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.source = self.root / "synthetic.pdf"
        self.source.write_bytes(synthetic_pdf())

    def test_text_dimensions_and_source_are_preserved(self):
        before = self.source.read_bytes()
        result = read_pdf(self.source)
        self.assertEqual(result["page_count"], 1)
        self.assertIn("Synthetic board reference R1", result["text"])
        self.assertEqual((result["width_points"], result["height_points"]), (240, 120))
        self.assertEqual(result["sha256"], hashlib.sha256(before).hexdigest())
        self.assertEqual(self.source.read_bytes(), before)

    def test_png_export_is_nonblank_and_does_not_overwrite(self):
        from PIL import Image
        destination = self.root / "preview.png"
        result = render_pdf(self.source, destination, scale=2)
        self.assertEqual((result["width_pixels"], result["height_pixels"]), (480, 240))
        with Image.open(destination) as image:
            low, high = image.convert("L").getextrema()
            self.assertLess(low, high)
        with self.assertRaises(ValueError):
            render_pdf(self.source, destination)

    def test_invalid_page_scale_and_format_fail_explicitly(self):
        for page in (0, 2, True):
            with self.subTest(page=page), self.assertRaises(ValueError):
                read_pdf(self.source, page=page)
        for scale in (0, -1, float("inf"), float("nan"), 99):
            with self.subTest(scale=scale), self.assertRaises(ValueError):
                render_pdf(self.source, self.root / "invalid.png", scale=scale)
        fake = self.root / "fake.pdf"
        fake.write_text("not a PDF", encoding="utf-8")
        with self.assertRaises(ValueError):
            read_pdf(fake)

    def test_pdf_dispatch_search_does_not_invent_connectivity(self):
        result = read_document(self.source, query="R1")
        self.assertEqual(len(result["text_matches"]), 1)
        self.assertNotIn("nets", result)


class BoardSearchTests(unittest.TestCase):
    def test_matching_net_retains_linked_components_and_pins(self):
        board = {"components": [{"id": 1, "reference": "R1"}, {"id": 2, "reference": "C2"}],
                 "nets": [{"id": 5, "name": "GND"}, {"id": 6, "name": "VCC"}],
                 "pins": [{"component_id": 1, "net_id": 5, "name": "1"},
                          {"component_id": 2, "net_id": 6, "name": "2"}]}
        selected = select_linked_records(board, "gnd")
        self.assertEqual([item["reference"] for item in selected["components"]], ["R1"])
        self.assertEqual(len(selected["pins"]), 1)
        self.assertEqual(len(board["pins"]), 2)
        self.assertEqual(select_linked_records(board, "absent")["pins"], [])


if __name__ == "__main__":
    unittest.main()
