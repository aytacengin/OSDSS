"""Only locked dependency files may be offered to the customer installer."""
import hashlib
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from drone_service import usb_bridge_runtime as runtime
from drone_service.usb_bridge_tunnel import TunnelError


class RuntimeTests(unittest.TestCase):
    def setUp(self):
        self.directory = tempfile.TemporaryDirectory()
        self.addCleanup(self.directory.cleanup)
        self.root = Path(self.directory.name)
        self.folder = self.root / ".test-output/usb-bridge-runtime"
        self.folder.mkdir(parents=True)
        self.payload = self.folder / "fixture.exe"
        self.payload.write_bytes(b"not an executable")
        self.entry = {"id": "usb_nexus_installer", "filename": self.payload.name,
                      "size_bytes": self.payload.stat().st_size,
                      "sha256": hashlib.sha256(self.payload.read_bytes()).hexdigest()}
        self.lock_path = self.root / "third_party/usb-nexus/dependency-lock.json"
        self.lock_path.parent.mkdir(parents=True)
        self.write_lock()
        self.enterContext(patch.object(runtime, "package_root", return_value=self.root))

    def write_lock(self):
        self.lock_path.write_text(json.dumps({"artifacts": [self.entry]}), encoding="utf-8")

    def test_valid_dependency_and_modified_bytes(self):
        self.assertEqual(runtime.runtime_file("usb_nexus_installer"), self.payload)
        self.payload.write_bytes(b"changed executable")
        with self.assertRaises(TunnelError) as error:
            runtime.runtime_file("usb_nexus_installer")
        self.assertEqual(error.exception.code, "runtime_missing")

    def test_lock_path_traversal_and_unknown_component_rejected(self):
        for name in ("../fixture.exe", "other/fixture.exe", "other\\fixture.exe"):
            self.entry["filename"] = name
            self.write_lock()
            with self.assertRaises(TunnelError):
                runtime.runtime_file("usb_nexus_installer")
        with self.assertRaises(TunnelError):
            runtime.runtime_file("unlisted")


if __name__ == "__main__":
    unittest.main()
