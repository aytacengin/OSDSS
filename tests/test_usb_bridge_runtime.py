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


class SupportPayloadTests(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name)
        self.folder = self.root / ".test-output/usb-bridge-runtime/usb-nexus-support"
        self.files = []
        for name in ("usbnexus.exe", "drivers/x64/VBoxUSB.inf", "drivers/x64/VBoxUSB.sys",
                     "drivers/x64/VBoxUSB.cat", "drivers/x64/VBoxUSBMon.sys",
                     "usbip-win2/usbip-win2-setup.exe", "vc_redist.x64.exe", "LICENSE.usb-nexus.txt"):
            path = self.folder / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(name.encode())
            self.files.append({"path": name, "size_bytes": path.stat().st_size,
                               "sha256": hashlib.sha256(path.read_bytes()).hexdigest()})
        self.lock = self.root / "third_party/usb-nexus/dependency-lock.json"
        self.lock.parent.mkdir(parents=True)
        self.enterContext(patch.object(runtime, "package_root", return_value=self.root))
        self.write_lock()

    def write_lock(self):
        self.lock.write_text(json.dumps({"support_payload": {"root": "usb-nexus-support",
                              "platform": "windows-x64", "files": self.files}}), encoding="utf-8")

    def test_complete_payload_keeps_verified_digests_and_rejects_modified_driver(self):
        result = runtime.verify_support_payload()
        self.assertEqual(len(result), len(self.files))
        self.assertEqual(result.sha256["usbnexus.exe"], self.files[0]["sha256"])
        (self.folder / "drivers/x64/VBoxUSBMon.sys").write_bytes(b"changed")
        with self.assertRaises(TunnelError):
            runtime.verify_support_payload()

    def test_missing_required_component_and_duplicate_paths_are_rejected(self):
        original = list(self.files)
        self.files.pop()
        self.write_lock()
        with self.assertRaises(TunnelError):
            runtime.verify_support_payload()
        self.files = original + [dict(original[0])]
        self.write_lock()
        with self.assertRaises(TunnelError):
            runtime.verify_support_payload()

    def test_elevation_launches_own_binary_and_never_upstream_desktop_installer(self):
        with patch.object(runtime.sys, "platform", "win32"), patch.object(runtime.sys, "frozen", True, create=True), \
                patch.object(runtime, "support_payload_files"), patch.object(runtime, "_launch_elevated") as launch:
            runtime.install_support("client")
        self.assertEqual(launch.call_args.args[0], Path(runtime.sys.executable).resolve())
        self.assertEqual(launch.call_args.args[1], ["--install-usb-support", "client"])


if __name__ == "__main__":
    unittest.main()
