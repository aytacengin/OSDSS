"""Firmware catalog/registration tests using small inert temporary data files."""
import hashlib
import io
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch
from urllib.error import HTTPError

from drone_service.calibration_firmware import (
    DRIVE_SERVICE, FirmwareCatalogError, firmware_for_profile, load_catalog, register_firmware,
    validate_catalog, validate_download_url,
)
from drone_service.firmware_downloads import (
    CHUNK_SIZE, REMOTE_CATALOG_URL, FirmwareDownloadError, download_firmware,
    fetch_catalog,
)

MODELS = {"mavic-air-2": "WM231", "air-2s": "WM232", "mini-3-pro": "WM162", "mini-4-pro": "WA140"}
ROOT = Path(__file__).resolve().parents[1]


def record(*, profile="mini-3-pro", arb=0, version="v1.0", identifier=None, filename="firmware.sig", content=b"inert fixture"):
    return {
        "id": identifier or f"{profile}-arb-{arb}-{version.lower()}",
        "profile_id": profile, "model_code": MODELS[profile], "arb": arb,
        "version": version, "filename": filename, "size_bytes": len(content),
        "sha256": hashlib.sha256(content).hexdigest(),
        "download_url": f"https://raw.githubusercontent.com/aytacengin/OSDSS/main/assets/gimbal-calibration-firmware/{profile}/arb-{arb}/{version}/{filename}",
        "purpose": "gimbal_calibration",
    }


def catalog(*records):
    return {"schema_version": 1, "firmware": list(records)}


class CalibrationFirmwareCatalogTests(unittest.TestCase):
    def test_empty_catalog_contains_no_invented_firmware(self):
        self.assertEqual(validate_catalog(catalog()), ())
        self.assertEqual(firmware_for_profile((), "mini-3-pro"), ())

    def test_four_models_are_isolated_even_when_the_same_bytes_are_declared(self):
        values = validate_catalog(catalog(*(record(profile=profile) for profile in MODELS)))
        self.assertEqual(len({item.sha256 for item in values}), 1)
        for profile, model in MODELS.items():
            with self.subTest(profile=profile):
                selected = firmware_for_profile(values, profile)
                self.assertEqual(len(selected), 1)
                self.assertEqual((selected[0].profile_id, selected[0].model_code), (profile, model))
                self.assertEqual(selected[0].model_arb_basis, "user_declared")
                self.assertFalse(selected[0].vendor_signature_verified)

    def test_arb_and_versions_sort_numerically_and_exact_arb_filter_keeps_zero(self):
        values = validate_catalog(catalog(
            record(arb=10, version="v2.0"), record(arb=2, version="v10.0"),
            record(arb=0, version="v3.0"), record(arb=2, version="v2.10"),
            record(arb=2, version="v2.2"), record(arb=2, version="v1.0"),
        ))
        selected = firmware_for_profile(values, "mini-3-pro")
        self.assertEqual([(item.arb, item.version) for item in selected], [(0, "v3.0"), (2, "v1.0"), (2, "v2.2"), (2, "v2.10"), (2, "v10.0"), (10, "v2.0")])
        self.assertEqual([item.arb for item in firmware_for_profile(values, "mini-3-pro", arb=0)], [0])
        self.assertEqual(firmware_for_profile(values, "mini-3-pro", arb=3), ())

    def test_exact_model_binding_and_aircraft_profiles_are_required(self):
        for changes in ({"model_code": "WA140"}, {"profile_id": "rc2", "model_code": "RC2"}, {"profile_id": "../mini-3-pro"}):
            with self.subTest(changes=changes), self.assertRaises(FirmwareCatalogError):
                validate_catalog(catalog({**record(), **changes}))

    def test_invalid_paths_types_hashes_and_verification_claims_are_rejected(self):
        changes = [
            {"filename": "../firmware.img"}, {"filename": "C:\\firmware.img"},
            {"filename": "sub/firmware.img"}, {"filename": "firmware.img:stream"},
            {"filename": "CON.bin"}, {"filename": "firmware.img."},
            {"filename": "program.exe"}, {"version": "../v1"}, {"version": ".."},
            {"arb": True}, {"arb": -1}, {"arb": "2"}, {"size_bytes": True},
            {"size_bytes": 0}, {"sha256": "g" * 64}, {"sha256": "a" * 63},
            {"purpose": "unrelated"}, {"vendor_signature_verified": True},
            {"model_arb_basis": "inferred_from_filename"}, {"compatibility_source": ""},
        ]
        for change in changes:
            with self.subTest(change=change), self.assertRaises(FirmwareCatalogError):
                validate_catalog(catalog({**record(), **change}))
        for arb in (True, -1, "0"):
            with self.assertRaises(FirmwareCatalogError):
                firmware_for_profile((), "mini-3-pro", arb=arb)

    def test_project_release_and_both_raw_url_forms_are_accepted(self):
        paths = (
            "https://github.com/aytacengin/OSDSS/releases/download/firmware-v1/firmware.sig",
            "https://github.com/aytacengin/OSDSS/raw/main/assets/a/firmware.sig",
            "https://github.com/aytacengin/OSDSS/raw/refs/heads/main/assets/a/firmware.sig",
            "https://raw.githubusercontent.com/aytacengin/OSDSS/main/assets/a/firmware.sig",
        )
        for url in paths:
            with self.subTest(url=url):
                self.assertEqual(validate_download_url(url, filename="firmware.sig"), url)

    def test_untrusted_or_ambiguous_urls_are_rejected(self):
        urls = (
            "http://github.com/aytacengin/OSDSS/releases/download/v1/firmware.sig",
            "https://github.com/another/OSDSS/releases/download/v1/firmware.sig",
            "https://github.com/aytacengin/another/releases/download/v1/firmware.sig",
            "https://github.com.attacker.invalid/aytacengin/OSDSS/releases/download/v1/firmware.sig",
            "https://github.com@attacker.invalid/aytacengin/OSDSS/releases/download/v1/firmware.sig",
            "https://attacker@github.com/aytacengin/OSDSS/releases/download/v1/firmware.sig",
            "https://github.com:443/aytacengin/OSDSS/releases/download/v1/firmware.sig",
            "https://raw.githubusercontent.com/aytacengin/OSDSS/dev/assets/firmware.sig",
            "https://raw.githubusercontent.com/aytacengin/OSDSS/main/assets/../firmware.sig",
            "https://raw.githubusercontent.com/aytacengin/OSDSS/main/assets/%2e%2e/firmware.sig",
            "https://raw.githubusercontent.com/aytacengin/OSDSS/main/assets/%252e%252e/firmware.sig",
            "https://raw.githubusercontent.com/aytacengin/OSDSS/main/assets//firmware.sig",
            "https://github.com/aytacengin/OSDSS/blob/main/assets/firmware.sig",
            "https://github.com/aytacengin/OSDSS/releases/download/v1/firmware.sig?redirect=elsewhere",
            "https://github.com/aytacengin/OSDSS/releases/download/v1/firmware.sig#fragment",
        )
        for url in urls:
            with self.subTest(url=url), self.assertRaises(FirmwareCatalogError):
                validate_download_url(url)
        with self.assertRaises(FirmwareCatalogError):
            validate_download_url(record()["download_url"], filename="other.sig")

    def test_duplicate_ids_paths_and_inconsistent_hash_metadata_are_rejected(self):
        first = record()
        duplicate_id = {**record(version="v2.0"), "id": first["id"]}
        duplicate_path = {**first, "id": "second"}
        same_hash_wrong_size = {**record(version="v2.0"), "size_bytes": first["size_bytes"] + 1}
        same_url_different_hash = {**record(version="v2.0", content=b"other"), "download_url": first["download_url"]}
        alias_url_different_hash = {**record(version="v2.0", content=b"other"), "download_url": first["download_url"].replace("https://raw.githubusercontent.com/aytacengin/OSDSS/main/", "https://github.com/aytacengin/OSDSS/raw/refs/heads/main/")}
        for second in (duplicate_id, duplicate_path, same_hash_wrong_size, same_url_different_hash, alias_url_different_hash):
            with self.subTest(second=second), self.assertRaises(FirmwareCatalogError):
                validate_catalog(catalog(first, second))

    def test_schema_and_duplicate_json_keys_fail_cleanly(self):
        for data in ({}, {"schema_version": True, "firmware": []}, {"schema_version": 2, "firmware": []}, {"schema_version": 1, "firmware": {}}):
            with self.assertRaises(FirmwareCatalogError):
                validate_catalog(data)
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "catalog.json"
            path.write_text('{"schema_version":1,"schema_version":1,"firmware":[]}', encoding="utf-8")
            with self.assertRaises(FirmwareCatalogError):
                load_catalog(path)


class CalibrationFirmwareRegistrationTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.source = self.root / "provided firmware.sig"
        self.content = b"inert bytes for an offline registration test\x00\xff"
        self.source.write_bytes(self.content)
        self.catalog = self.root / "repo/assets/gimbal-calibration-firmware/catalog.json"

    def register(self, **changes):
        values = {"profile_id": "mini-3-pro", "arb": 0, "version": "v1.2.3", "catalog_path": self.catalog}
        values.update(changes)
        return register_firmware(self.source, **values)

    def test_small_file_is_copied_unchanged_and_catalog_is_readable(self):
        item = self.register(compatibility_source="Maintainer-supplied model and ARB")
        target = self.catalog.parent / "mini-3-pro/arb-0/v1.2.3" / self.source.name
        self.assertEqual(target.read_bytes(), self.content)
        self.assertEqual(self.source.read_bytes(), self.content)
        self.assertEqual(item.size_bytes, len(self.content))
        self.assertEqual(item.sha256, hashlib.sha256(self.content).hexdigest())
        self.assertIn("provided%20firmware.sig", item.download_url)
        self.assertEqual(load_catalog(self.catalog), (item,))
        self.assertFalse(item.vendor_signature_verified)
        self.assertEqual(item.model_arb_basis, "user_declared")
        self.assertFalse(self.catalog.with_name("catalog.json.lock").exists())

    def test_existing_asset_and_repeat_registration_are_never_overwritten(self):
        self.register()
        before = self.catalog.read_bytes()
        target = self.catalog.parent / "mini-3-pro/arb-0/v1.2.3" / self.source.name
        self.source.write_bytes(b"changed source")
        with self.assertRaises(FileExistsError):
            self.register()
        self.assertEqual(target.read_bytes(), self.content)
        self.assertEqual(self.catalog.read_bytes(), before)

    def test_version_build_suffix_round_trips_without_changing_display_version(self):
        item = self.register(version="v1.2.3+build2")
        self.assertEqual(load_catalog(self.catalog)[0].version, "v1.2.3+build2")
        self.assertIn("v1.2.3%2Bbuild2", item.download_url)

    def test_duplicate_content_id_at_another_filename_leaves_no_extra_copy(self):
        self.register()
        before = self.catalog.read_bytes()
        other = self.root / "another.sig"
        other.write_bytes(self.content)
        with self.assertRaises(FirmwareCatalogError):
            register_firmware(other, profile_id="mini-3-pro", arb=0, version="v1.2.3", catalog_path=self.catalog)
        self.assertEqual(self.catalog.read_bytes(), before)
        self.assertFalse((self.catalog.parent / "mini-3-pro/arb-0/v1.2.3/another.sig").exists())

    def test_failed_atomic_catalog_update_preserves_old_catalog_and_removes_new_copy(self):
        self.register()
        before = self.catalog.read_bytes()
        with patch("drone_service.calibration_firmware.os.replace", side_effect=OSError("disk failure")):
            with self.assertRaises(OSError):
                self.register(version="v2.0")
        self.assertEqual(self.catalog.read_bytes(), before)
        self.assertFalse((self.catalog.parent / "mini-3-pro/arb-0/v2.0" / self.source.name).exists())
        self.assertEqual(list(self.catalog.parent.glob(".catalog-*.tmp")), [])
        self.assertFalse(self.catalog.with_name("catalog.json.lock").exists())

    def test_existing_lock_prevents_lost_updates(self):
        self.catalog.parent.mkdir(parents=True)
        lock = self.catalog.with_name("catalog.json.lock")
        lock.write_text("other registration", encoding="utf-8")
        with self.assertRaises(FileExistsError):
            self.register()
        self.assertEqual(lock.read_text(encoding="utf-8"), "other registration")
        self.assertFalse(self.catalog.exists())

    def test_large_file_requires_release_url_and_is_not_copied(self):
        # Lower the boundary for this test; no large artifact or network is used.
        url = "https://github.com/aytacengin/OSDSS/releases/download/calibration-v1/provided%20firmware.sig"
        with patch("drone_service.calibration_firmware.GIT_FILE_LIMIT", len(self.content)):
            with self.assertRaises(FirmwareCatalogError):
                self.register()
            with self.assertRaises(FirmwareCatalogError):
                self.register(download_url="https://raw.githubusercontent.com/aytacengin/OSDSS/main/assets/provided%20firmware.sig")
            item = self.register(download_url=url)
        self.assertEqual(item.download_url, url)
        self.assertEqual(item.sha256, hashlib.sha256(self.content).hexdigest())
        self.assertEqual(load_catalog(self.catalog), (item,))
        self.assertFalse((self.catalog.parent / "mini-3-pro").exists())

    def test_registration_rejects_executables_and_path_traversal_before_copying(self):
        executable = self.root / "tool.exe"
        executable.write_bytes(b"inert")
        with self.assertRaises(FirmwareCatalogError):
            register_firmware(executable, profile_id="mini-3-pro", arb=0, version="v1", catalog_path=self.catalog)
        for version in ("../escape", "..\\escape", "C:\\escape"):
            with self.assertRaises(FirmwareCatalogError):
                self.register(version=version)
        self.assertFalse(self.catalog.exists())

    def test_cli_records_explicit_model_arb_and_does_not_require_network(self):
        result = subprocess.run([
            sys.executable, str(ROOT / "tools/register_calibration_firmware.py"),
            "--file", str(self.source), "--profile", "air-2s", "--arb", "2",
            "--version", "v10.2", "--catalog", str(self.catalog),
        ], capture_output=True, text=True, timeout=15)
        self.assertEqual(result.returncode, 0, result.stderr)
        saved = json.loads(result.stdout)
        self.assertEqual((saved["profile_id"], saved["model_code"], saved["arb"]), ("air-2s", "WM232", 2))
        self.assertEqual(load_catalog(self.catalog)[0].sha256, hashlib.sha256(self.content).hexdigest())


class FakeResponse:
    def __init__(self, data=b"", *, code=200, headers=None, url=None):
        self.stream = io.BytesIO(data)
        self.code, self.headers, self.url = code, headers or {}, url
        self.closed = False
        self.read_sizes = []

    def read(self, size):
        self.read_sizes.append(size)
        return self.stream.read(size)

    def getcode(self):
        return self.code

    def geturl(self):
        return self.url

    def close(self):
        self.closed = True
        self.stream.close()


class FakeOpener:
    def __init__(self, *responses):
        self.responses = list(responses)
        self.calls = []

    def open(self, request, *, timeout):
        self.calls.append((request.full_url, timeout))
        response = self.responses.pop(0)
        if isinstance(response, Exception):
            raise response
        if response.url is None:
            response.url = request.full_url
        return response


class FirmwareDownloadTests(unittest.TestCase):
    def test_drive_listing_reloads_and_is_bound_to_requested_model(self):
        first = record(arb=10)
        first["download_url"] = DRIVE_SERVICE + "?model=WM162&file=drivefile001"
        second = record(arb=2)
        second["download_url"] = DRIVE_SERVICE + "?model=WM162&file=drivefile002"
        network = FakeOpener(*(FakeResponse(json.dumps(catalog(*rows)).encode())
                               for rows in ([first, second], [second], [first])))
        self.assertEqual([r.arb for r in fetch_catalog(model="WM162", opener=network)], [2, 10])
        self.assertEqual([r.arb for r in fetch_catalog(model="WM162", opener=network)], [2])
        with self.assertRaises(FirmwareCatalogError):
            fetch_catalog(model="WM163", opener=network)

    def test_all_catalog_needs_no_aircraft_and_checks_the_download_owner(self):
        row = record(arb=1)
        row["download_url"] = DRIVE_SERVICE + "?model=WM162&file=drivefile001"
        second = dict(row, download_url=DRIVE_SERVICE + "?model=WM163&file=drivefile001")
        network = FakeOpener(*(FakeResponse(json.dumps(catalog(r)).encode()) for r in (row, second)))
        self.assertEqual(fetch_catalog(model="all", opener=network)[0].model_code, "WM162")
        with self.assertRaises(FirmwareCatalogError):
            fetch_catalog(model="all", opener=network)

    def test_drive_download_reports_verified_completion_and_rejects_redirects(self):
        row = record(content=self.content)
        url = DRIVE_SERVICE + "?model=WM162&file=drivefile001"
        row["download_url"] = url
        selected, = validate_catalog(catalog(row))
        steps = []
        with self.assertRaises(FirmwareDownloadError):
            download_firmware(selected, self.target, progress=steps.append,
                              opener=FakeOpener(FakeResponse(code=302, headers={"Location":"https://example.com/"})))
        self.assertFalse(self.target.exists())
        download_firmware(selected, self.target, progress=steps.append, opener=FakeOpener(FakeResponse(self.content)))
        self.assertEqual(steps, [99, 100])
        self.assertEqual(self.target.read_bytes(), self.content)

    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.target = Path(self.temp.name) / "cache" / "firmware.sig"
        self.content = b"inert fixture"
        self.record = validate_catalog(catalog(record(content=self.content)))[0]

    def test_explicit_refresh_uses_fixed_project_catalog_and_returns_validated_records(self):
        body = json.dumps(catalog(record())).encode("utf-8")
        response = FakeResponse(body, headers={"Content-Length": str(len(body))})
        opener = FakeOpener(response)
        records = fetch_catalog(opener=opener)
        self.assertEqual(records, (self.record,))
        self.assertEqual(opener.calls, [(REMOTE_CATALOG_URL, 15.0)])
        self.assertTrue(response.closed)
        empty = fetch_catalog(opener=FakeOpener(FakeResponse(b'{"schema_version":1,"firmware":[]}')))
        self.assertEqual(empty, ())

    def test_remote_catalog_rejects_untrusted_records_and_oversize_response(self):
        invalid = record()
        invalid["download_url"] = "https://untrusted.invalid/firmware.sig"
        response = FakeResponse(json.dumps(catalog(invalid)).encode())
        with self.assertRaises(FirmwareCatalogError):
            fetch_catalog(opener=FakeOpener(response))
        self.assertTrue(response.closed)
        for headers in ({}, {"Content-Length": "20"}):
            response = FakeResponse(b"x" * 20, headers=headers)
            with patch("drone_service.firmware_downloads.MAX_CATALOG_BYTES", 16):
                with self.assertRaises(FirmwareDownloadError):
                    fetch_catalog(opener=FakeOpener(response))
            self.assertTrue(response.closed)

    def test_verified_stream_is_published_and_read_sizes_are_bounded(self):
        content = b"x" * (CHUNK_SIZE * 2 + 5)
        selected = validate_catalog(catalog(record(content=content)))[0]
        response = FakeResponse(content, headers={"Content-Length": str(len(content))})
        result = download_firmware(selected, self.target, opener=FakeOpener(response))
        self.assertEqual(result, self.target)
        self.assertEqual(self.target.read_bytes(), content)
        self.assertFalse(self.target.with_name("firmware.sig.part").exists())
        self.assertTrue(response.closed)
        self.assertGreater(len(response.read_sizes), 2)
        self.assertTrue(all(0 < size <= CHUNK_SIZE for size in response.read_sizes))

    def test_hash_short_extra_and_header_mismatch_clean_only_the_owned_partial(self):
        cases = [
            FakeResponse(b"different!!!!"), FakeResponse(self.content[:-1]),
            FakeResponse(self.content + b"extra"),
            FakeResponse(self.content, headers={"Content-Length": "999"}),
        ]
        for response in cases:
            with self.subTest(response=response), self.assertRaises(FirmwareDownloadError):
                download_firmware(self.record, self.target, opener=FakeOpener(response))
            self.assertFalse(self.target.exists())
            self.assertFalse(self.target.with_name("firmware.sig.part").exists())
            self.assertTrue(response.closed)

    def test_existing_valid_cache_is_reused_and_invalid_cache_is_not_overwritten(self):
        self.target.parent.mkdir()
        self.target.write_bytes(self.content)
        opener = FakeOpener()
        self.assertEqual(download_firmware(self.record, self.target, opener=opener), self.target)
        self.assertEqual(opener.calls, [])
        self.target.write_bytes(b"keep existing invalid data")
        with self.assertRaises(FileExistsError):
            download_firmware(self.record, self.target, opener=opener)
        self.assertEqual(self.target.read_bytes(), b"keep existing invalid data")
        self.assertEqual(opener.calls, [])

    def test_existing_partial_and_concurrent_destination_are_not_clobbered(self):
        self.target.parent.mkdir()
        partial = self.target.with_name("firmware.sig.part")
        partial.write_bytes(b"another download")
        opener = FakeOpener()
        with self.assertRaises(FileExistsError):
            download_firmware(self.record, self.target, opener=opener)
        self.assertEqual(partial.read_bytes(), b"another download")
        self.assertEqual(opener.calls, [])
        partial.unlink()

        def concurrent(request, *, timeout):
            self.target.write_bytes(b"concurrent file")
            return FakeResponse(self.content, url=request.full_url)

        with self.assertRaises(FileExistsError):
            download_firmware(self.record, self.target, opener=concurrent)
        self.assertEqual(self.target.read_bytes(), b"concurrent file")
        self.assertFalse(partial.exists())

    def test_allowed_asset_redirect_preserves_timeout_and_verifies_bytes(self):
        signed = "https://release-assets.githubusercontent.com/github-production-release-asset/fixture?signature=test"
        redirect = HTTPError(self.record.download_url, 302, "Found", {"Location": signed}, io.BytesIO())
        response = FakeResponse(self.content)
        opener = FakeOpener(redirect, response)
        download_firmware(self.record, self.target, timeout=3.5, opener=opener)
        self.assertEqual(opener.calls, [(self.record.download_url, 3.5), (signed, 3.5)])
        self.assertTrue(response.closed)

    def test_untrusted_redirect_is_rejected_before_contacting_its_host(self):
        for url in ("https://attacker.invalid/firmware.sig", "http://github.com/file", "file:///firmware.sig", "https://github.com.attacker.invalid/file"):
            response = FakeResponse(code=302, headers={"Location": url})
            opener = FakeOpener(response)
            with self.subTest(url=url), self.assertRaises(FirmwareDownloadError):
                download_firmware(self.record, self.target, opener=opener)
            self.assertEqual(len(opener.calls), 1)
            self.assertFalse(self.target.exists())
            self.assertFalse(self.target.with_name("firmware.sig.part").exists())
            self.assertTrue(response.closed)

    def test_redirect_count_is_bounded_and_network_errors_remove_partial(self):
        responses = [FakeResponse(code=302, headers={"Location": "https://objects.githubusercontent.com/loop"}) for _ in range(6)]
        opener = FakeOpener(*responses)
        with self.assertRaises(FirmwareDownloadError):
            download_firmware(self.record, self.target, opener=opener)
        self.assertEqual(len(opener.calls), 6)
        self.assertTrue(all(response.closed for response in responses))
        self.assertFalse(self.target.with_name("firmware.sig.part").exists())
        with self.assertRaises(TimeoutError):
            download_firmware(self.record, self.target, opener=FakeOpener(TimeoutError("offline timeout")))
        self.assertFalse(self.target.with_name("firmware.sig.part").exists())

    def test_invalid_timeout_prevents_network_and_filesystem_mutation(self):
        opener = FakeOpener()
        for timeout in (True, 0, -1, float("nan"), float("inf")):
            with self.assertRaises(ValueError):
                download_firmware(self.record, self.target, timeout=timeout, opener=opener)
            with self.assertRaises(ValueError):
                fetch_catalog(timeout=timeout, opener=opener)
        self.assertEqual(opener.calls, [])
        self.assertFalse(self.target.parent.exists())


if __name__ == "__main__":
    unittest.main()
