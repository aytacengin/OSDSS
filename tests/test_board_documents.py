import tempfile
import unittest
from pathlib import Path

from drone_service.modules.board_schematics import index_documents


class BoardDocumentTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        (self.root / "Example model").mkdir()
        (self.root / "Example model" / "PP003675.04 image.PDF").write_bytes(b"synthetic metadata fixture")
        (self.root / "Example model" / "PP003675.04 layout.pcb").write_bytes(b"synthetic metadata fixture")
        (self.root / "viewer.exe").write_bytes(b"not an executable")
        (self.root / "private.txt").write_text("synthetic excluded file")

    def test_indexes_documents_without_executables_or_text(self):
        result = index_documents(self.root)
        self.assertEqual(len(result), 2)
        self.assertEqual({item["format_hint"] for item in result}, {"pdf", "pcb"})

    def test_code_and_revision_remain_unverified_hints(self):
        for item in index_documents(self.root):
            self.assertEqual(item["board_code_hint"], "PP003675")
            self.assertEqual(item["revision_hint"], "04")
            self.assertEqual(item["mapping_status"], "unverified")
            self.assertFalse(Path(item["path"]).is_absolute())

    def test_query_is_case_insensitive(self):
        self.assertEqual(len(index_documents(self.root, "IMAGE")), 1)
        self.assertEqual(index_documents(self.root, "not-present"), [])

    def test_missing_directory_is_not_an_empty_success(self):
        with self.assertRaises(FileNotFoundError):
            index_documents(self.root / "absent")

    def test_file_as_root_is_rejected(self):
        with self.assertRaises(ValueError):
            index_documents(self.root / "viewer.exe")

    def test_document_content_is_not_decoded_or_rewritten(self):
        path = self.root / "Example model" / "PP003675.04 layout.pcb"
        before = path.read_bytes()
        index_documents(self.root)
        self.assertEqual(path.read_bytes(), before)
