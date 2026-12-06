"""Offscreen local-document integration; no device or network is accessed."""
import hashlib
import importlib.util
import json
import math
import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
HAS_QT = importlib.util.find_spec("PySide6") is not None
HAS_PDF = importlib.util.find_spec("pypdfium2") is not None
HAS_CRYPTO = importlib.util.find_spec("Crypto") is not None
ROOT = Path(__file__).resolve().parents[1]

if HAS_QT:
    from PySide6.QtWidgets import QApplication
    spec = importlib.util.spec_from_file_location("osdss_board_panel_test", ROOT / "examples/reference-ui/board_panel.py")
    panel_module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(panel_module)


@unittest.skipUnless(HAS_QT, "Install optional board-ui dependencies")
class BoardPanelTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app = QApplication.instance() or QApplication([])

    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        self.widgets = []
        self.records = [self.record("air/a.pcb", b"not opened automatically", ["air-2s"]),
                        self.record("mini/b.pcb", b"not opened automatically", ["mini-3-pro"]),
                        self.record("mini/b.pdf", b"not opened automatically", ["mini-3-pro"]),
                        self.record("other/c.pdf", b"not opened automatically", [])]
        self.write_manifest()

    def tearDown(self):
        for widget in self.widgets:
            widget.close()
            widget.deleteLater()
        self.app.processEvents()
        self.temp.cleanup()

    def record(self, relative, data, profiles):
        path = self.root / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)
        return {"path": relative, "filename": path.name, "kind": path.suffix[1:],
                "model_label": path.parent.name, "profile_ids": profiles,
                "size_bytes": len(data), "sha256": hashlib.sha256(data).hexdigest()}

    def write_manifest(self):
        (self.root / "manifest.json").write_text(json.dumps({"schema_version": 1, "files": self.records}), encoding="utf-8")

    def panel(self, profile=None):
        widget = panel_module.BoardPanel(profile, {}, self.root)
        self.widgets.append(widget)
        return widget

    def test_startup_requires_model_selection_and_does_not_parse_documents(self):
        with patch.object(panel_module, "render_pdf_page", side_effect=AssertionError("unexpected render")), \
             patch.object(panel_module, "verify_library_file", side_effect=AssertionError("unexpected board read")):
            widget = self.panel()
            self.assertEqual(widget.file_list.count(), 0)
            self.assertIsNone(widget.filter_picker.currentData())
            self.assertEqual(widget.filter_picker.currentText(), "Select a model")
            self.assertEqual([widget.filter_picker.itemData(i) for i in range(1, widget.filter_picker.count())],
                             ["air", "mini", "other"])
            self.assertEqual(widget.kind_tabs.tabData(widget.kind_tabs.currentIndex()), "pcb")
            self.assertIsNone(widget.current_path)
            self.assertIsNone(widget.board_widget)
            widget.filter_picker.setCurrentIndex(widget.filter_picker.findData("mini"))
            self.assertEqual(widget.file_list.count(), 1)
            self.assertIn("b.pcb", widget.file_list.item(0).text())
            widget.kind_tabs.setCurrentIndex(1)
            self.assertEqual(widget.file_list.count(), 1)
            self.assertIn("b.pdf", widget.file_list.item(0).text())

    def test_profile_preselection_user_browsing_and_unmapped_collection_are_independent(self):
        widget = self.panel("air-2s")
        self.assertEqual(widget.filter_picker.currentData(), "air")
        self.assertEqual(widget.file_list.count(), 1)
        widget.set_profile("mini-3-pro")
        self.assertEqual(widget.file_list.count(), 1)
        self.assertIn("b.pcb", widget.file_list.item(0).text())
        widget.filter_picker.setCurrentIndex(widget.filter_picker.findData("other"))
        self.assertEqual(widget.file_list.count(), 0)
        self.assertIn("No PCB", widget.empty_label.text())
        widget.kind_tabs.setCurrentIndex(1)
        self.assertEqual(widget.file_list.count(), 1)
        self.assertIn("c.pdf", widget.file_list.item(0).text())
        widget.set_profile("air-2s")
        self.assertEqual(widget.profile_id, "air-2s")
        self.assertEqual(widget.filter_picker.currentData(), "other")
        widget.set_profile(None)
        self.assertEqual(widget.filter_picker.currentData(), "other")
        self.assertEqual(widget.file_list.count(), 1)

    def test_ambiguous_or_unknown_profile_does_not_guess_a_collection(self):
        self.records.append(self.record("other-air/d.pcb", b"unused", ["air-2s"]))
        self.write_manifest()
        for profile in ("air-2s", "unknown"):
            widget = self.panel(profile)
            self.assertIsNone(widget.filter_picker.currentData())
            self.assertEqual(widget.file_list.count(), 0)

    @unittest.skipUnless(HAS_CRYPTO, "Install optional board crypto dependency")
    def test_model_or_type_change_clears_document_and_detection_preserves_browsing(self):
        from test_board_reader import board_fixture
        self.records[0] = self.record("air/a.pcb", board_fixture(), ["air-2s"])
        self.write_manifest()
        widget = self.panel("air-2s")
        widget.file_list.itemClicked.emit(widget.file_list.item(0))
        previous = widget.board_widget
        self.assertTrue(widget.file_list.isHidden())
        self.assertFalse(widget.files_toggle.isChecked())
        widget.set_profile("mini-3-pro")
        self.assertIs(widget.board_widget, previous)
        self.assertEqual(widget.filter_picker.currentData(), "air")
        widget.kind_tabs.setCurrentIndex(1)
        self.assertFalse(widget.file_list.isHidden())
        self.assertTrue(widget.files_toggle.isChecked())
        self.assertIsNone(widget.current_path)
        self.assertIsNone(widget.board_widget)
        self.assertIsNone(widget._pdf_path)
        self.assertIs(widget.stack.currentWidget(), widget.empty_label)
        self.assertEqual(widget.file_list.count(), 0)
        self.assertIn("No PDF", widget.status.text())
        self.assertFalse(widget.next_button.isEnabled())
        widget.filter_picker.setCurrentIndex(widget.filter_picker.findData("mini"))
        self.assertEqual(widget.file_list.count(), 1)
        self.assertIsNone(widget.current_path)

    def test_restored_selection_filters_metadata_without_reopening_file(self):
        widget = self.panel("air-2s")
        widget.filter_picker.setCurrentIndex(widget.filter_picker.findData("other"))
        widget.kind_tabs.setCurrentIndex(1)
        replacement = self.panel("mini-3-pro")
        with patch.object(panel_module, "render_pdf_page", side_effect=AssertionError("unexpected render")):
            replacement.restore_browsing_selection(widget.browsing_selection())
        self.assertEqual(replacement.filter_picker.currentData(), "other")
        self.assertEqual(replacement.file_list.count(), 1)
        self.assertIsNone(replacement.current_path)

    def test_manifest_rejects_traversal_absolute_paths_and_duplicate_case_paths(self):
        for name in ("../outside.pcb", "/outside.pcb", "C:/outside.pcb", "air\\a.pcb", "air/./a.pcb"):
            with self.subTest(name=name), self.assertRaises(ValueError):
                panel_module.library_path(self.root, name)
        self.records.append({**self.records[0], "path": "AIR/A.PCB", "filename": "A.PCB"})
        self.write_manifest()
        with self.assertRaisesRegex(ValueError, "Duplicate"):
            panel_module.read_library(self.root)

    def test_bad_manifest_is_visible_and_local_open_remains_available(self):
        (self.root / "manifest.json").write_text("{bad json", encoding="utf-8")
        widget = self.panel()
        self.assertEqual(widget.file_list.count(), 0)
        self.assertIn("Document could not be opened", widget.status.text())
        self.assertTrue(widget.open_button.isEnabled())

    def test_integrity_error_prevents_parser_and_keeps_previous_view(self):
        widget = self.panel()
        record = self.records[0]
        (self.root / record["path"]).write_bytes(b"x" * record["size_bytes"])
        with patch.object(panel_module, "render_pdf_page", side_effect=AssertionError("not reached")):
            self.assertFalse(widget.load_file(self.root / record["path"], record=record))
        self.assertIn("SHA256", widget.status.text())
        self.assertIsNone(widget.current_path)
        self.assertTrue(widget.open_button.isEnabled())
        self.assertFalse(widget._busy)

    @unittest.skipUnless(HAS_CRYPTO, "Install optional board crypto dependency")
    def test_explicit_list_selection_loads_real_pcb_and_relationships(self):
        from test_board_reader import board_fixture
        self.records = [self.record("mini/real.pcb", board_fixture(), ["mini-3-pro"])]
        self.write_manifest()
        widget = self.panel("mini-3-pro")
        widget.file_list.itemClicked.emit(widget.file_list.item(0))
        self.assertIsNotNone(widget.board_widget)
        self.assertEqual(widget.current_path.name, "real.pcb")
        self.assertIs(widget.stack.currentWidget(), widget.board_widget)
        self.assertTrue(widget.file_list.isHidden())
        widget.files_toggle.click()
        self.assertFalse(widget.file_list.isHidden())
        self.assertIs(widget.stack.currentWidget(), widget.board_widget)
        widget.board_widget.select_net(7)
        self.assertTrue(widget.board_widget.selection["pin_ids"])
        previous = widget.board_widget
        bad = self.root / "bad.pcb"
        bad.write_bytes(b"bad")
        self.assertFalse(widget.load_file(bad))
        self.assertIs(widget.board_widget, previous)
        self.assertIs(widget.stack.currentWidget(), previous)

    def test_local_picker_is_explicit_cancel_is_noop_and_rejects_other_formats(self):
        widget = self.panel()
        with patch.object(panel_module.QFileDialog, "getOpenFileName", return_value=("", "")):
            widget.open_button.click()
        self.assertIsNone(widget.current_path)
        with patch.object(panel_module.QFileDialog, "getOpenFileName", return_value=(str(self.root / "bad.exe"), "")):
            widget.open_button.click()
        self.assertIn("Only PCB and PDF", widget.status.text())

    def test_pixel_budget_handles_huge_pages_and_rejects_invalid_sizes(self):
        for width, height in ((612, 792), (100000, 100000), (1, 10_000_000)):
            scale = panel_module.pdf_render_scale(width, height)
            self.assertLessEqual(math.ceil(width * scale) * math.ceil(height * scale), panel_module.MAX_PDF_PIXELS)
        for size in ((0, 10), (-1, 10), (math.inf, 10), (math.nan, 10)):
            with self.subTest(size=size), self.assertRaises(ValueError):
                panel_module.pdf_render_scale(*size)

    @unittest.skipUnless(HAS_PDF, "Install optional PDF dependency")
    def test_real_pdf_page_navigation_is_embedded_and_resources_close(self):
        import pypdfium2 as pdfium
        path = self.root / "two-pages.pdf"
        document = pdfium.PdfDocument.new()
        try:
            for size in ((100, 100), (120, 90)):
                page = document.new_page(*size)
                page.close()
            document.save(str(path))
        finally:
            document.close()
        widget = self.panel()
        self.assertTrue(widget.load_file(path))
        self.assertTrue(widget.file_list.isHidden())
        widget.files_toggle.click()
        self.assertFalse(widget.file_list.isHidden())
        self.assertIs(widget.stack.currentWidget(), widget.pdf_view)
        self.assertEqual(widget.kind_tabs.tabData(widget.kind_tabs.currentIndex()), "pdf")
        self.assertIsNone(widget.filter_picker.currentData())
        self.assertIn("Local file", widget.status.text())
        self.assertIs(widget.stack.currentWidget(), widget.pdf_view)
        self.assertEqual(widget.page_total.text(), "/ 2")
        self.assertFalse(widget.previous_button.isEnabled())
        self.assertTrue(widget.next_button.isEnabled())
        widget.next_button.click()
        self.assertEqual(widget.page_picker.value(), 2)
        self.assertFalse(widget.next_button.isEnabled())
        self.assertTrue(widget.previous_button.isEnabled())
        self.assertFalse(widget.pdf_image.pixmap().isNull())
        path.unlink()  # No live PDF handle keeps the Windows file locked.
        widget.previous_button.click()
        self.assertIn("Document could not be opened", widget.status.text())
        self.assertEqual(widget.page_picker.value(), 2)
        self.assertTrue(widget.open_button.isEnabled())


if __name__ == "__main__":
    unittest.main()
