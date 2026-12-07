"""Firmware runtime model/hash binding and cleanup without device or network I/O."""
from contextlib import ExitStack
import hashlib
from pathlib import Path
import tempfile
import unittest
import zipfile
from unittest.mock import Mock, patch

from drone_service.calibration_firmware import FirmwareRecord
from drone_service.firmware_runtime import flash_catalog_firmware, FirmwareUpdateError
from drone_service.firmware_service import FirmwareFlasher
from drone_service.identity import IdentityError
from drone_service.live_transport import SelectionError
from drone_service.transport import Endpoint


class Connection:
    def __init__(self):
        self.closed = False

    def __enter__(self):
        return self

    def __exit__(self, *_):
        self.close()

    def close(self):
        self.closed = True


class FirmwareRuntimeTests(unittest.TestCase):
    def setUp(self):
        self.stack = ExitStack()
        self.addCleanup(self.stack.close)
        self.temp = self.stack.enter_context(tempfile.TemporaryDirectory())
        self.path = Path(self.temp) / "wa140_0400.fw.sig"
        self.path.write_bytes(b"synthetic firmware")
        self.record = FirmwareRecord("test", "mini-4-pro", "WA140", 2, "1.2.3.4",
                                     self.path.name, self.path.stat().st_size,
                                     hashlib.sha256(self.path.read_bytes()).hexdigest(),
                                     "https://github.com/aytacengin/OSDSS/releases/download/test/" + self.path.name)
        self.endpoint = Endpoint("serial", "TEST-COM", "serial-location:synthetic-1")
        self.backend = Mock()
        self.backend.discover.return_value = (self.endpoint,)
        self.connections = []
        def open_connection(*_args, **_kwargs):
            result = Connection()
            self.connections.append(result)
            return result
        self.backend.open.side_effect = open_connection
        self.identity = self.stack.enter_context(patch("drone_service.firmware_runtime.read_aircraft_identity"))
        self.stack.enter_context(patch("drone_service.firmware_runtime.LegacyTransportAdapter", side_effect=lambda connection, **_: connection))
        self.planner = Mock()
        self.planner.flash.return_value = {"version_verification_required": True}
        self.flasher = Mock()
        self.flasher.flash.return_value = {"ok": True, "installation_completed": True, "version_verified": True}
        self.factory = Mock(side_effect=[self.planner, self.flasher])

    def run_update(self, **kwargs):
        return flash_catalog_firmware(self.record, self.path, backend=self.backend,
                                      endpoint=self.endpoint, confirm_model_arb=True,
                                      flasher_factory=self.factory, **kwargs)

    def test_hash_mismatch_stops_before_any_discovery_or_factory(self):
        self.path.write_bytes(b"x" * self.record.size_bytes)
        with self.assertRaisesRegex(ValueError, "SHA256"):
            self.run_update()
        self.backend.discover.assert_not_called()
        self.factory.assert_not_called()

    def test_consent_missing_stops_before_discovery(self):
        with self.assertRaisesRegex(ValueError, "Confirm"):
            flash_catalog_firmware(self.record, self.path, backend=self.backend,
                                   endpoint=self.endpoint, confirm_model_arb=False)
        self.backend.discover.assert_not_called()

    def test_invalid_timeout_rejects_before_discovery(self):
        with self.assertRaises(ValueError):
            self.run_update(timeout=float("nan"))
        self.backend.discover.assert_not_called()

    def test_bound_ui_rejects_unknown_or_newer_device_arb_before_transfer(self):
        for arb in (None, self.record.arb + 1):
            with self.subTest(arb=arb), patch("drone_service.firmware_identity.read_firmware_identity",
                                              return_value={"arb_version": arb}):
                self.factory.side_effect = [self.planner]
                with self.assertRaisesRegex(ValueError, "ARB"):
                    self.run_update(require_arb_check=True)
                self.flasher.flash.assert_not_called()
                self.assertTrue(self.connections[-1].closed)

    def test_preflight_plans_and_passes_exact_catalog_declaration(self):
        result = self.run_update()
        declaration = self.planner.flash.call_args.kwargs["raw_model_declarations"]
        self.assertEqual(declaration, {str(self.path.resolve()): {
            "model_code": "WA140", "sha256": self.record.sha256}})
        self.assertEqual(self.identity.call_args.kwargs["expected_model"], "WA140")
        self.assertEqual(result["catalog_arb"], 2)
        self.assertEqual(result["arb_confirmation"], "user_confirmed")
        self.assertTrue(all(connection.closed for connection in self.connections))

    def test_real_engine_planner_accepts_catalog_raw_declaration_without_transport(self):
        self.factory.side_effect = [FirmwareFlasher(None, "WA140"), self.flasher]
        result = self.run_update()
        self.assertTrue(result["result"]["ok"])
        self.assertEqual(self.factory.call_args.kwargs["reconnect"].__name__, "reconnect")
        self.assertEqual(self.identity.call_count, 1)
        self.assertTrue(all(connection.closed for connection in self.connections))

    def test_preflight_failure_never_opens_device(self):
        self.planner.flash.side_effect = ValueError("Wrong package model")
        with self.assertRaisesRegex(ValueError, "Wrong package"):
            self.run_update()
        self.backend.open.assert_not_called()

    def test_changed_endpoint_fails_before_open(self):
        self.backend.discover.return_value = (Endpoint("serial", "TEST-COM", "serial-location:different"),)
        with self.assertRaisesRegex(SelectionError, "changed"):
            self.run_update()
        self.backend.open.assert_not_called()

    def test_missing_stable_location_rejects_version_update_before_open(self):
        self.endpoint = Endpoint("serial", "TEST-COM", "serial-port:TEST-COM")
        self.backend.discover.return_value = (self.endpoint,)
        with self.assertRaisesRegex(SelectionError, "stable physical"):
            self.run_update()
        self.backend.open.assert_not_called()

    def test_wrong_device_identity_closes_connection_and_never_flashes(self):
        self.identity.side_effect = IdentityError("Model mismatch")
        with self.assertRaises(IdentityError):
            self.run_update()
        self.flasher.flash.assert_not_called()
        self.assertTrue(all(connection.closed for connection in self.connections))

    def test_runtime_error_retains_evidence_and_closes_connection(self):
        self.flasher.flash.side_effect = TimeoutError("No installation final")
        self.flasher.last_result = {"ok": False, "transfer_completed": True, "installation_completed": False}
        with self.assertRaises(FirmwareUpdateError) as error:
            self.run_update()
        self.assertTrue(error.exception.result["transfer_completed"])
        self.assertFalse(error.exception.result["installation_completed"])
        self.assertTrue(all(connection.closed for connection in self.connections))

    def test_reconnect_requires_same_topology_then_rechecks_model_and_closes_all(self):
        reconnect_seen = []
        def execute(*_args, **_kwargs):
            callback = self.factory.call_args.kwargs["reconnect"]
            new_endpoint = Endpoint("serial", "TEST-COM-NEW", self.endpoint.topology)
            self.backend.discover.return_value = (new_endpoint,)
            reconnect_seen.append(callback(0.5))
            return {"ok": True, "installation_completed": True, "version_verified": True}
        self.flasher.flash.side_effect = execute
        self.run_update()
        self.assertEqual(len(reconnect_seen), 1)
        self.assertEqual(self.identity.call_count, 2)
        self.assertEqual(len(self.connections), 2)
        self.assertTrue(all(connection.closed for connection in self.connections))
        self.assertLessEqual(self.backend.open.call_args.kwargs["timeout"], 0.5)


class LocalPackageTests(unittest.TestCase):
    def test_nested_dji_manifest_is_read_without_a_catalog_or_usb_connection(self):
        from drone_service.firmware_runtime import inspect_local_firmware
        with tempfile.TemporaryDirectory() as folder:
            archive = Path(folder) / "firmware.bin"
            with zipfile.ZipFile(archive, "w") as output:
                output.writestr("wm163.cfg.sig", b'prefix<dji><device id="wm163"><firmware formal="30.00.0100">'
                                b'<release version="30.00.0100" antirollback="0"/></firmware></device></dji>')
                output.writestr("wm163_0306.fw.sig", b"fixture")
            record = inspect_local_firmware(archive, "mini-3")
            self.assertEqual((record.model_code, record.version, record.arb), ("WM163", "30.00.0100", 0))
            with self.assertRaises(ValueError):
                inspect_local_firmware(archive, "air-2s")


if __name__ == "__main__":
    unittest.main()
