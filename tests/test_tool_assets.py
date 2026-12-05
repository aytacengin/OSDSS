"""Check the generic tool's files and native dependencies without running it."""
import hashlib
import json
from pathlib import Path
import struct
import unittest


TOOLS = Path(__file__).resolve().parents[1] / "assets/tools/windows-x86/fastboot"


class ToolAssetTests(unittest.TestCase):
    def test_official_fastboot_files_preserve_hashes_and_matching_architectures(self):
        manifest = json.loads((TOOLS / "manifest.json").read_text(encoding="utf-8"))
        records = {row["path"]: row for row in manifest["files"]}
        self.assertEqual(set(records), {"fastboot.exe", "AdbWinApi.dll", "AdbWinUsbApi.dll", "NOTICE.txt", "source.properties"})
        self.assertEqual(records["fastboot.exe"]["sha256"],
                         "0fcd728122cfd2ed6ab2baaf98070ab484c1d55a4b4b20f6ae663ec3837801fb")
        self.assertEqual(set(manifest["dependencies"]["bundled"]), {"AdbWinApi.dll", "AdbWinUsbApi.dll"})
        for name, row in records.items():
            with self.subTest(file=name):
                data = (TOOLS / name).read_bytes()
                self.assertEqual(len(data), row["size_bytes"])
                self.assertEqual(hashlib.sha256(data).hexdigest(), row["sha256"])
                if row["kind"] in {"executable", "library"}:
                    self.assertEqual(data[:2], b"MZ")
                    offset = struct.unpack_from("<I", data, 0x3C)[0]
                    self.assertEqual(data[offset:offset + 4], b"PE\0\0")
                    self.assertEqual(struct.unpack_from("<H", data, offset + 4)[0], 0x14C)
                    self.assertEqual(row["pe_bitness"], 32)
        self.assertFalse(manifest["reference_comparison"]["matches_official_fastboot"])
        self.assertFalse(manifest["runtime_adapter"])
        self.assertFalse(manifest["hardware_verified"])


if __name__ == "__main__":
    unittest.main()
