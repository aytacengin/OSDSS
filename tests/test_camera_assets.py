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
    def test_external_firmware_downloads_match_model_manifests_and_catalog(self):
        manifest = json.loads((ASSETS / "manifest.json").read_text(encoding="utf-8"))
        catalog_path = ASSETS.parents[1] / "src/drone_service/reference_catalog.json"
        catalog = json.loads(catalog_path.read_text(encoding="utf-8"))
        release = catalog["camera_service_assets"]["mini_firmware_release"]
        records = manifest["release_assets"]
        self.assertEqual({row["model_code"] for row in records}, {"WM162", "WA140"})
        self.assertEqual(len(records), 2)
        for row in records:
            with self.subTest(model=row["model_code"]):
                local = json.loads((ASSETS / row["model_folder"] / "manifest.json").read_text(encoding="utf-8"))
                self.assertEqual(local["model_code"], row["model_code"])
                self.assertEqual(local["release_assets"], [row])
                self.assertTrue(row["filename"].startswith(row["model_code"].lower() + "_"))
                self.assertTrue(row["filename"].endswith(".fw.sig"))
                self.assertGreater(row["bytes"], 100 * 1024 * 1024)
                self.assertRegex(row["sha256"], r"^[0-9a-f]{64}$")
                self.assertEqual(row["download_url"], "https://github.com/aytacengin/OSDSS/releases/download/"
                                 + release["tag"] + "/" + row["filename"])
                self.assertEqual(row["release_url"], release["url"])
                self.assertEqual(row["storage"], "github_release")
                self.assertEqual(release["assets"][row["model_code"]],
                                 {key: row[key] for key in ("filename", "bytes", "sha256", "download_url")})
                self.assertFalse(row["source_executed_for_extraction"])
                self.assertFalse(row["device_write_supported"])
                self.assertFalse(row["hardware_verified_in_osdss"])
                self.assertFalse(row["manufacturer_signature_verified"])
                self.assertFalse((ASSETS / row["model_folder"] / row["filename"]).exists())

    def test_model_folders_preserve_service_reference_files(self):
        manifest = json.loads((ASSETS / "manifest.json").read_text(encoding="utf-8"))
        expected = {
            "WM231": ("dji-air-2", "e1e-bootarea.img.pro.enc", "96ff0da46fe56e7ebdafe349b00a09cb8373c042923a61e7f862c85b01409fdb"),
            "WM232": ("dji-air-2s", "e1e-bootarea.img.pro.enc", "96ff0da46fe56e7ebdafe349b00a09cb8373c042923a61e7f862c85b01409fdb"),
            "WM162": ("dji-mini-3-pro", "mini3p.cali", "9ffd22a92cf241965719c5efa3264983bda71f81eb7320a664d2135cf9c0d1ed"),
            "WA140": ("dji-mini-4-pro", "mini4p.cali", "478ad835f3bfe11add9bcb744627e46db0e213f4c10b4cdb723d04ac4be00c99"),
        }
        records = {row["model_code"]: row for row in manifest["service_references"]}
        self.assertEqual(set(records), set(expected))
        self.assertEqual(len(records), len(manifest["service_references"]))
        for model, (folder, filename, digest) in expected.items():
            with self.subTest(model=model):
                row = records[model]
                self.assertEqual(row["path"], f"{folder}/{filename}")
                data = (ASSETS / row["path"]).read_bytes()
                self.assertEqual(hashlib.sha256(data).hexdigest(), digest)
                self.assertEqual(row["sha256"], digest)
                self.assertEqual(row["bytes"], len(data))
                self.assertFalse(row["hardware_verified_in_osdss"])
                self.assertFalse(row["device_write_supported"])
                local = json.loads((ASSETS / folder / "manifest.json").read_text(encoding="utf-8"))
                self.assertEqual(local["model_code"], model)
                self.assertEqual(local["files"], [row])
                if filename.endswith(".cali"):
                    self.assertIsInstance(json.loads(data), dict)
                    self.assertEqual(row["kind"], "camera_calibration_template_json")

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
