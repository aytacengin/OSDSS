"""Validate the published reference archives without opening any device."""

import hashlib
import json
from pathlib import Path
import shutil
import tempfile
import unittest
import zipfile

from drone_service.camera_service import air2, air2s


ASSETS = Path(__file__).resolve().parents[1] / "assets" / "camera-service"
REFERENCES = {
    "WM231": (air2, "factory.img", 17563648,
              "d295992743e40f0788952552e9bb842d1d4da07668d5ae9fd304a0ba88632a27"),
    "WM232": (air2s, "cali.img", 67108864,
              "d16c82fcd66ee9302fd6ee6df4fa07bd3fce5d94748fbfb759a92edbb4bb89de"),
}


class CameraAssetTests(unittest.TestCase):
    def test_downloads_preserve_original_images_and_model_assignments(self):
        manifest = json.loads((ASSETS / "manifest.json").read_text(encoding="utf-8"))
        records = {row["model_code"]: row for row in manifest["assets"]}
        self.assertEqual(set(records), set(REFERENCES))
        self.assertEqual(len(manifest["assets"]), len(records))
        for code, (module, name, size, expected_hash) in REFERENCES.items():
            with self.subTest(model=code):
                row = records[code]
                archive = ASSETS / row["archive_filename"]
                self.assertEqual(row["image_filename"], name)
                self.assertEqual(row["image_sha256"], expected_hash)
                self.assertEqual(row["image_size"], size)
                self.assertFalse(row["device_write_supported"])
                self.assertTrue(row["contains_original_template_camera_identity"])
                self.assertEqual(archive.stat().st_size, row["archive_size"])
                with archive.open("rb") as archive_stream:
                    self.assertEqual(hashlib.file_digest(archive_stream, "sha256").hexdigest(),
                                     row["archive_sha256"])
                with zipfile.ZipFile(archive) as package, tempfile.TemporaryDirectory() as directory:
                    self.assertEqual(set(package.namelist()), {name, "manifest.json"})
                    inner = json.loads(package.read("manifest.json"))
                    self.assertEqual(inner["model_code"], code)
                    self.assertEqual(inner["image_sha256"], expected_hash)
                    path = Path(directory) / name
                    with package.open(name) as source, path.open("wb") as target:
                        shutil.copyfileobj(source, target)
                    self.assertEqual(path.stat().st_size, size)
                    with path.open("rb") as image:
                        self.assertEqual(hashlib.file_digest(image, "sha256").hexdigest(), expected_hash)
                        image.seek(1080)
                        self.assertEqual(image.read(2), b"\x53\xef")
                    serial = module.packaged_camera_serial(path)
                    self.assertEqual(len(serial), 14)
                    self.assertEqual(module.MODEL_CODE, code)
                    self.assertEqual(module.IMAGE_NAME, name)


if __name__ == "__main__":
    unittest.main()
