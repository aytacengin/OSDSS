"""Pinned support extraction must not run installers or admit altered files."""
from __future__ import annotations

import hashlib
import importlib.util
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
import zipfile


ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location("usb_bridge_build_preparer", ROOT / "tools/prepare_usb_bridge.py")
preparer = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(preparer)


def checksum(data):
    return hashlib.sha256(data).hexdigest()


class SupportPackagingTests(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory()
        self.addCleanup(self.temporary.cleanup)
        self.root = Path(self.temporary.name)
        self.license = b"Original upstream license\n"
        self.prerequisite = b"fixed prerequisite test bytes"
        (self.root / "prerequisite.exe").write_bytes(self.prerequisite)
        with zipfile.ZipFile(self.root / "source.zip", "w") as archive:
            archive.writestr("source/LICENSE", self.license)
        self.lock = {
            "artifacts": [
                {"id": "usb_nexus_source", "filename": "source.zip"},
                {"id": "microsoft_vc_redist", "filename": "prerequisite.exe"},
            ],
            "support_payload": {"root": "usb-nexus-support", "files": [
                {"path": "LICENSE.usb-nexus.txt", "source_artifact": "usb_nexus_source",
                 "archive_path": "source/LICENSE", "size_bytes": len(self.license), "sha256": checksum(self.license)},
                {"path": "vc_redist.x64.exe", "source_artifact": "microsoft_vc_redist",
                 "archive_path": None, "size_bytes": len(self.prerequisite), "sha256": checksum(self.prerequisite)},
            ]},
        }

    def test_copy_and_source_license_extraction_never_execute_payload(self):
        with patch.object(preparer.subprocess, "run", side_effect=AssertionError("Unexpected execution")):
            result = preparer.prepare_support_payload(self.root, self.lock)
            preparer.prepare_support_payload(self.root, self.lock)
        self.assertFalse(result["executed"])
        self.assertFalse(result["installed"])
        self.assertEqual(self.license, (self.root / "usb-nexus-support/LICENSE.usb-nexus.txt").read_bytes())

    def test_corrupt_source_component_does_not_publish_partial_payload(self):
        self.lock["support_payload"]["files"][1]["sha256"] = "0" * 64
        with self.assertRaisesRegex(ValueError, "integrity mismatch"):
            preparer.prepare_support_payload(self.root, self.lock)
        self.assertFalse(any((self.root / "usb-nexus-support").rglob("*")))

    def test_tampered_cached_component_is_not_silently_replaced(self):
        preparer.prepare_support_payload(self.root, self.lock)
        (self.root / "usb-nexus-support/vc_redist.x64.exe").write_bytes(b"tampered")
        with self.assertRaisesRegex(ValueError, "integrity mismatch"):
            preparer.prepare_support_payload(self.root, self.lock)

    def test_extra_desktop_or_installer_cannot_enter_payload(self):
        preparer.prepare_support_payload(self.root, self.lock)
        (self.root / "usb-nexus-support/usbnexus-desktop.exe").write_bytes(b"unwanted")
        with self.assertRaisesRegex(ValueError, "unexpected"):
            preparer.prepare_support_payload(self.root, self.lock)

    def test_path_traversal_and_windows_alternate_streams_are_rejected(self):
        for value in ("../escape", "/escape", "C:/escape", "x\\y", "x:stream", "x/*", "x//y", "./x"):
            with self.subTest(value=value), self.assertRaises(ValueError):
                preparer.safe_relative(value)

    def test_nsis_extraction_uses_only_pinned_member_names(self):
        payload = b"the original service binary"
        self.lock["artifacts"].append({"id": "usb_nexus_installer", "filename": "source-installer.exe"})
        self.lock["support_payload"]["files"].append({
            "path": "usbnexus.exe", "source_artifact": "usb_nexus_installer", "archive_path": "usbnexus.exe",
            "size_bytes": len(payload), "sha256": checksum(payload),
        })
        observed = []

        def fake_extractor(command, **kwargs):
            observed.append(command)
            staging = Path(next(value[2:] for value in command if value.startswith("-o")))
            (staging / "usbnexus.exe").write_bytes(payload)

        with patch.object(preparer, "find_seven_zip", return_value=Path("verified-7z.exe")), patch.object(preparer.subprocess, "run", side_effect=fake_extractor):
            preparer.prepare_support_payload(self.root, self.lock)
        self.assertEqual(1, len(observed))
        self.assertEqual("verified-7z.exe", observed[0][0])
        self.assertEqual("usbnexus.exe", observed[0][-1])
        self.assertNotIn("usbnexus-desktop.exe", observed[0])


if __name__ == "__main__":
    unittest.main()
