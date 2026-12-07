"""Advanced entry point isolation, model gating and live orientation output."""

import contextlib
from dataclasses import dataclass
import io
import json
import unittest
from unittest.mock import Mock, patch

from drone_service.__main__ import main


@dataclass
class Result:
    ok: bool = True
    status: str = "completed"
    device_stop_confirmed: bool = False


@dataclass
class Event:
    kind: str = "orientation"
    message: str = "Reference orientation instruction"


class AdvancedServiceCliTests(unittest.TestCase):
    def setUp(self):
        self.stack = contextlib.ExitStack()
        self.addCleanup(self.stack.close)
        self.open = self.stack.enter_context(patch("drone_service.controller_relay.open_controller_relay"))
        self.engine = self.stack.enter_context(patch("drone_service.advanced_gimbal_service.calibrate_advanced_gimbal", return_value=Result()))
        self.backend = self.stack.enter_context(patch("drone_service.service_cli._backend"))
        self.identity = self.stack.enter_context(patch("drone_service.identity.read_aircraft_identity"))
        self.connection = self.open.return_value.__enter__.return_value

    def args(self, profile="mini-4-pro"):
        return ["service", "advanced-gimbal", "--profile", profile,
                "--confirm-motion", "--confirm-controller-relay"]

    def reject(self, args):
        with contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit) as error:
            main(args)
        self.assertEqual(error.exception.code, 2)
        self.open.assert_not_called()

    def test_both_confirmations_required_before_open(self):
        for option in ("--confirm-motion", "--confirm-controller-relay"):
            with self.subTest(option=option):
                self.reject([arg for arg in self.args() if arg != option])

    def test_unmapped_profile_and_invalid_timeout_rejected_before_open(self):
        self.reject(self.args("mavic-pro"))
        for timeout in ("nan", "inf", "0", "-1"):
            self.reject(self.args() + ["--timeout", timeout])

    def test_desktop_transport_flags_cannot_select_this_route(self):
        self.reject(self.args() + ["--kind", "serial", "--locator", "COM1"])

    def test_model_and_callback_go_to_advanced_engine_and_connection_closes(self):
        def run(connection, **kwargs):
            kwargs["on_event"](Event())
            return Result()
        self.engine.side_effect = run
        stdout, stderr = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(stdout), contextlib.redirect_stderr(stderr):
            code = main(self.args() + ["--timeout", "120"])
        self.assertEqual(code, 0)
        self.assertEqual(self.engine.call_args.args, (self.connection,))
        self.assertEqual(self.engine.call_args.kwargs["expected_model"], "WA140")
        self.assertEqual(self.engine.call_args.kwargs["timeout"], 120)
        self.assertEqual(json.loads(stderr.getvalue())["event"]["kind"], "orientation")
        self.assertFalse(json.loads(stdout.getvalue())["hardware_verified_in_osdss"])
        self.open.return_value.__exit__.assert_called_once()
        self.backend.assert_not_called()
        self.identity.assert_not_called()

    def test_failure_and_monitoring_cancel_have_nonzero_exit_status(self):
        for status, expected_code in (("device_failed", 3), ("cancelled", 130)):
            self.engine.return_value = Result(False, status)
            with contextlib.redirect_stdout(io.StringIO()):
                self.assertEqual(main(self.args()), expected_code)

    def test_supported_profiles_use_their_own_model(self):
        from drone_service.profiles import list_profiles
        expected = {
            "mini-4-pro", "mini-5-pro", "neo", "neo-2", "flip", "avata-2", "lito-x1", "lito-1",
            "mavic-3", "mavic-3-classic", "mavic-3-pro", "mavic-3-enterprise", "mavic-3-thermal",
            "mavic-3-multispectral", "mavic-4-pro", "air-3", "air-3s", "matrice-4t",
        }
        self.assertTrue(expected <= {p.id for p in list_profiles()})
        for entry in list_profiles():
            self.open.reset_mock()
            profile, model = entry.id, entry.model_code
            if profile not in expected:
                self.reject(self.args(profile))
                continue
            with self.subTest(profile=profile), contextlib.redirect_stdout(io.StringIO()):
                self.assertEqual(main(self.args(profile)), 0)
                self.assertEqual(self.engine.call_args.kwargs["expected_model"], model)


if __name__ == "__main__":
    unittest.main()
