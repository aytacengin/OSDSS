"""Check the generic tool's files and native dependencies without running it."""
import hashlib
import json
from pathlib import Path
import struct
import unittest


TOOLS = Path(__file__).resolve().parents[1] / "assets/tools/windows-x86/fastboot"


class ToolAssetTests(unittest.TestCase):
    def test_air_reference_bundle_preserves_files_and_model_links(self):
        root = TOOLS.parents[3]
        bundle = TOOLS.parent / "air-camera-service"
        manifest = json.loads((bundle / "manifest.json").read_text(encoding="utf-8"))
        records = {row["path"]: row for row in manifest["files"]}
        binaries = {name for name in records if Path(name).suffix.lower() in {".exe", ".dll"}}
        self.assertEqual(binaries, {"libusbex.exe", "fastboot.exe", "libusb0.dll", "AdbWinApi.dll", "AdbWinUsbApi.dll"})
        self.assertEqual(records["libusbex.exe"]["sha256"],
                         "ab941bb09aa98fe34cdf265fa888a88e1bfb05e10c027098fa24b08166e1b706")
        self.assertEqual(records["fastboot.exe"]["sha256"],
                         "3b14a75b128a2064c59e865929a6ebc7e973319f851e8c1c3968c2a5b256e4a1")
        for name, row in records.items():
            with self.subTest(file=name):
                data = (bundle / name).read_bytes()
                self.assertEqual(len(data), row["size_bytes"])
                self.assertEqual(hashlib.sha256(data).hexdigest(), row["sha256"])
                if name in binaries:
                    self.assertEqual(data[:2], b"MZ")
                    offset = struct.unpack_from("<I", data, 0x3C)[0]
                    self.assertEqual(data[offset:offset + 4], b"PE\0\0")
                    self.assertEqual(struct.unpack_from("<H", data, offset + 4)[0], 0x14C)
        assets = root / "assets/camera-service"
        index = json.loads((assets / "manifest.json").read_text(encoding="utf-8"))
        shared = index["tool_bundles"][0]
        self.assertEqual(shared["reference_models"], ["WM231", "WM232"])
        self.assertEqual((root / shared["manifest"]).resolve(), (bundle / "manifest.json").resolve())
        for folder in ("dji-air-2", "dji-air-2s"):
            model = json.loads((assets / folder / "manifest.json").read_text(encoding="utf-8"))
            self.assertEqual(model["tool_bundle"], shared)
        for folder in ("dji-mini-3-pro", "dji-mini-4-pro"):
            model = json.loads((assets / folder / "manifest.json").read_text(encoding="utf-8"))
            self.assertNotIn("tool_bundle", model)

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
