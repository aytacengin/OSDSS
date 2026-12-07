"""End-to-end CLI routing with explicit in-memory device substitutes."""

import contextlib
import argparse
from dataclasses import dataclass
import io
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import Mock, patch

from drone_service.__main__ import main
from drone_service.identity import AircraftIdentity, IdentityError
from drone_service.transport import Endpoint
from drone_service.service_cli import add_parser, dispatch


@dataclass(frozen=True)
class Record:
    value: int


class Connection:
    def __init__(self):
        self.closed = False

    def __enter__(self):
        return self

    def __exit__(self, *ignored):
        self.close()

    def close(self):
        self.closed = True


class ServiceCliTests(unittest.TestCase):
    def setUp(self):
        self.stack = contextlib.ExitStack()
        self.addCleanup(self.stack.close)
        self.connection = Connection()
        self.backend = Mock()
        self.backend.discover.return_value = (Endpoint("serial", "TEST-PORT", "synthetic:1"),)
        self.backend.open.return_value = self.connection
        self.make_backend = self.stack.enter_context(patch("drone_service.service_cli._backend", return_value=self.backend))
        self.identity = self.stack.enter_context(patch(
            "drone_service.identity.read_aircraft_identity",
            return_value=AircraftIdentity("WM231", b"synthetic", b"frame")))
        self.firmware = self.stack.enter_context(patch(
            "drone_service.firmware_identity.read_firmware_identity",
            return_value={"firmware_version": "01.01.0610", "firmware_status": "read",
                          "firmware_source": "duml:00/4f:firmware@formal",
                          "firmware_components": [], "firmware_diagnostics": []}))
        self.client = Mock()
        self.client_factory = self.stack.enter_context(patch(
            "drone_service.parameter_service.ParameterClient", return_value=self.client))
        self.gimbal_presence = self.stack.enter_context(patch("drone_service.classic_gimbal_service.check_gimbal_presence"))
        self.classic = self.stack.enter_context(patch(
            "drone_service.classic_gimbal_service.calibrate_classic_gimbal",
            return_value={"ok": False, "status": "unverified",
                          "reason": "reference_observation_complete",
                          "completion_verified": False}))

    def args(self, action, *extra, profile="mavic-air-2"):
        return ["service", action, "--kind", "serial", "--locator", "TEST-PORT",
                "--profile", profile, *extra]

    def invoke(self, arguments):
        stream = io.StringIO()
        with contextlib.redirect_stdout(stream):
            status = main(arguments)
        return status, json.loads(stream.getvalue())

    def rejects(self, arguments):
        with contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit) as result:
            main(arguments)
        self.assertEqual(result.exception.code, 2)

    def test_listing_does_not_open_any_connection(self):
        status, data = self.invoke(["service", "devices", "--kind", "serial"])
        self.assertEqual(status, 0)
        self.assertFalse(data["device_opened"])
        self.assertEqual(data["endpoints"][0]["locator"], "TEST-PORT")
        self.backend.open.assert_not_called()
        self.identity.assert_not_called()

    def test_model_query_uses_selected_profile_and_closes_connection(self):
        status, data = self.invoke(self.args("info"))
        self.assertEqual(status, 0)
        self.assertEqual(data["result"]["model_code"], "WM231")
        self.assertFalse(data["hardware_verified_in_osdss"])
        self.assertEqual(self.identity.call_args.kwargs["expected_model"], "WM231")
        self.assertTrue(self.connection.closed)
        self.assertEqual(data['device_context']['firmware_version'], '01.01.0610')
        self.assertIs(self.firmware.call_args.args[0].transport, self.connection)

    def parsed(self, *arguments):
        parser = argparse.ArgumentParser()
        add_parser(parser.add_subparsers(dest='command', required=True))
        return parser.parse_args(self.args(*arguments))

    def test_failed_operation_carries_fresh_context_and_callback_precedes_action(self):
        observed = []
        def fail(index):
            self.assertEqual(observed[0]['firmware_version'], '01.01.0610')
            raise OSError('Disconnected after identity')
        self.client.read.side_effect = fail
        with self.assertRaises(OSError) as caught:
            dispatch(self.parsed('parameters-read', '1'), context_callback=observed.append)
        self.assertEqual(caught.exception.device_context, observed[0])
        self.assertEqual(observed[0]['model_code'], 'WM231')
        self.assertTrue(self.connection.closed)

    def test_firmware_error_is_explicit_but_does_not_prevent_normal_read(self):
        self.firmware.side_effect = OSError('No version response')
        self.client.count.return_value = 10
        status, data = self.invoke(self.args('parameters-count'))
        self.assertEqual(status, 0)
        self.assertEqual(data['device_context']['firmware_status'], 'error')
        self.assertIsNone(data['device_context']['firmware_version'])
        self.assertEqual(data['result']['parameter_count'], 10)

    def test_model_mismatch_prevents_parameter_operations(self):
        self.identity.side_effect = IdentityError("Wrong model")
        self.rejects(self.args("parameters-count"))
        self.client_factory.assert_not_called()
        self.firmware.assert_not_called()
        self.assertTrue(self.connection.closed)

    def test_parameter_write_uses_the_checked_snapshot(self):
        before = Record(5)
        self.client.read.return_value = before
        self.client.write.return_value = Record(7)
        status, data = self.invoke(self.args("parameters-write", "10", "7", "--expected", "5", "--confirm-write"))
        self.assertEqual(status, 0)
        self.client.write.assert_called_once_with(10, 7, expected=before)
        self.assertEqual(data["result"]["value"], 7)
        self.assertTrue(self.connection.closed)

    def test_expected_value_mismatch_does_not_write(self):
        self.client.read.return_value = Record(4)
        self.rejects(self.args("parameters-write", "10", "7", "--expected", "5", "--confirm-write"))
        self.client.write.assert_not_called()
        self.assertTrue(self.connection.closed)

    def test_missing_confirmation_is_rejected_before_discovery(self):
        self.rejects(self.args("parameters-write", "10", "7", "--expected", "5"))
        self.make_backend.assert_not_called()

    def test_invalid_numeric_values_are_rejected_before_discovery(self):
        for value in ("true", "NaN", "1e999", "\"text\""):
            with self.subTest(value=value):
                self.rejects(self.args("parameters-write", "10", value, "--expected", "5", "--confirm-write"))
        self.make_backend.assert_not_called()

    def test_invalid_request_bounds_are_rejected_before_discovery(self):
        for extra in (("-1",), ("65536",), ("1", "--timeout", "0"), ("1", "--timeout", "nan")):
            with self.subTest(args=extra):
                self.rejects(self.args("parameters-read", *extra))
        self.make_backend.assert_not_called()

    def test_additional_profile_reads_actual_table_and_verifies_an_operator_setting_write(self):
        self.identity.return_value = AircraftIdentity("WA234", b"synthetic", b"frame")
        self.client.count.return_value = 42
        status, data = self.invoke(self.args("parameters-count", profile="air-3s"))
        self.assertEqual((status, data["result"]["parameter_count"]), (0, 42))
        snapshot = Mock(value=5)
        snapshot.definition.name = "g_config.mode_normal_cfg.tilt_exp_mid_point"
        self.client.read.return_value = snapshot
        self.client.write.return_value = Record(7)
        args = self.args("parameters-write", "10", "7", "--expected", "5", "--confirm-write", profile="air-3s")
        self.assertEqual(self.invoke(args)[0], 0)
        self.client.write.assert_called_once_with(10, 7, expected=snapshot)
        snapshot.definition.name = "unmapped_service_field"
        self.rejects(args)
        self.assertEqual(self.client.write.call_count, 1)

    def test_unknown_locator_never_opens_or_falls_back(self):
        self.backend.discover.return_value = (Endpoint("serial", "ANOTHER-PORT", "synthetic:2"),)
        self.rejects(self.args("info"))
        self.backend.open.assert_not_called()

    def test_removed_centering_command_is_rejected_before_connecting(self):
        self.rejects(self.args("gimbal-center", "--confirm-motion", profile="mini-3-pro"))
        self.backend.open.assert_not_called()

    def test_classic_preserves_unverified_result_and_closes_connection(self):
        status, data = self.invoke(self.args("gimbal-classic", "--selection", "linear", "--confirm-motion"))
        self.assertEqual(status, 3)
        self.assertEqual(data["result"]["status"], "unverified")
        self.assertFalse(data["result"]["completion_verified"])
        self.assertEqual(self.identity.call_args.kwargs["expected_model"], "WM231")
        self.assertEqual(self.classic.call_args.kwargs,
                         {"expected_model": "WM231", "selection": "linear", "usb_pid": None, "timeout": 80.0, "on_observation": None})
        self.assertTrue(self.connection.closed)

    def test_classic_motion_consent_and_timeout_validate_before_discovery(self):
        self.rejects(self.args("gimbal-classic"))
        self.rejects(self.args("gimbal-classic", "--selection", "unknown", "--confirm-motion"))
        self.rejects(self.args("gimbal-classic", "--calibration-timeout", "nan", "--confirm-motion"))
        self.make_backend.assert_not_called()
        self.classic.assert_not_called()

    def test_classic_model_mismatch_never_starts_motion(self):
        self.identity.side_effect = IdentityError("Wrong model")
        self.rejects(self.args("gimbal-classic", "--confirm-motion"))
        self.classic.assert_not_called()
        self.assertTrue(self.connection.closed)

    def test_classic_unknown_model_is_rejected_before_discovery(self):
        self.rejects(self.args("gimbal-classic", "--confirm-motion", profile="unknown-aircraft"))
        self.make_backend.assert_not_called()
        self.classic.assert_not_called()

    def test_backup_refuses_existing_file_before_connection(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "backup.json"
            path.write_text("keep", encoding="utf-8")
            self.rejects(self.args("parameters-backup", str(path)))
            self.assertEqual(path.read_text(encoding="utf-8"), "keep")
        self.make_backend.assert_not_called()

    def test_failed_operation_closes_connection(self):
        self.client.read.side_effect = OSError("Disconnected")
        self.rejects(self.args("parameters-read", "1"))
        self.assertTrue(self.connection.closed)


if __name__ == "__main__":
    unittest.main()
