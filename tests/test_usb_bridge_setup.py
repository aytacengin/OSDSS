"""Installer control-flow tests: no elevation, service, driver or real EXE runs."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import time
import unittest
from unittest.mock import patch

from drone_service import usb_bridge_setup as setup
from drone_service.usb_bridge import UsbBridgeError
from drone_service.usb_bridge_runtime import VerifiedSupportPayload


class FakeClient:
    def __init__(self, state):
        self.state = state

    def status(self):
        if self.state["status"] is None:
            raise UsbBridgeError("service_unavailable", "fixture unavailable")
        return self.state["status"]

    def readiness(self, role):
        value = self.status()
        if value.get("setup_issues") or not value["roles"][role]:
            raise UsbBridgeError("setup_required", "fixture not ready")
        return value


class SetupTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)
        self.program_files = self.root / "ProgramFiles"
        self.program_data = self.root / "ProgramData"
        self.program_files.mkdir()
        self.program_data.mkdir()
        self.payload = VerifiedSupportPayload()
        for name in ("usbnexus.exe", "vc_redist.x64.exe", "usbip-win2/usbip-win2-setup.exe",
                     "drivers/x64/VBoxUSB.inf", "drivers/x64/VBoxUSB.sys", "drivers/x64/VBoxUSB.cat",
                     "drivers/x64/VBoxUSBMon.sys", "LICENSE.usb-nexus.txt"):
            path = self.root / "payload" / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(("fixture: " + name).encode())
            self.payload[name] = path
            self.payload.sha256[name] = hashlib.sha256(path.read_bytes()).hexdigest()
        self.state = {"registered": None, "status": None}
        self.commands = []
        self.command_options = []
        self.vc_exit = 0
        self.service_exit = 0
        self.service_becomes_ready = True
        self.client = FakeClient(self.state)
        self.now = 0
        self.coordinator = setup.SupportSetup(self.program_files, self.program_data,
            runner=self.runner, client_factory=lambda *a, **kw: self.client,
            service_lookup=lambda: self.state["registered"], clock=lambda: self.now, sleep=self.sleep)
        self.enterContext(patch.object(setup, "support_restart_required", return_value=False))
        self.port_busy = self.enterContext(patch.object(setup, "nexus_port_busy", return_value=False))
        self.enterContext(patch.object(setup, "_boot_started", return_value=123456.0))
        self.enterContext(patch.object(setup, "_known_folder", return_value=self.root / "System32"))
        self.usbip_ready = self.enterContext(patch.object(setup, "_usbip_ready", return_value=True))

    def sleep(self, seconds):
        self.now += seconds

    def runner(self, args, **kwargs):
        self.commands.append(args)
        self.command_options.append(kwargs)
        if args[0].endswith("vc_redist.x64.exe"):
            return subprocess.CompletedProcess(args, self.vc_exit, "", "")
        if "--version" in args:
            return subprocess.CompletedProcess(args, 0, "usbnexus 1.1.3\n", "")
        if "install" in args:
            self.state["registered"] = Path(args[0])
            if self.service_becomes_ready:
                self.state["status"] = {"version": "1.1.3", "roles": {
                    "server": "--no-server" not in args, "client": "--no-client" not in args}}
            return subprocess.CompletedProcess(args, self.service_exit, "", "")
        if "api" in args:
            request = json.loads(args[-1])
            self.state["status"]["roles"] = {name: request[name] for name in ("server", "client")}
            self.state["status"].pop("setup_issues", None)
            return subprocess.CompletedProcess(args, 0, '{"reboot_required":false}', "")
        return subprocess.CompletedProcess(args, 0, "", "")

    def existing(self, *, server=True, client=False, version="1.1.3"):
        path = self.program_files / "Original Nexus/usbnexus.exe"
        path.parent.mkdir()
        path.write_bytes(b"original service binary")
        self.state["registered"] = path
        self.state["status"] = {"version": version, "roles": {"server": server, "client": client},
                                "fixture_shared_devices": ["must remain"]}
        return path

    def test_clean_customer_install_uses_only_cli_and_observed_readiness(self):
        self.assertEqual(self.coordinator.install("server", self.payload), 0)
        install = next(args for args in self.commands if "install" in args)
        self.assertIn("--no-client", install)
        self.assertEqual(install[-2:], ["--web", "off"])
        self.assertTrue(self.commands[0][0].endswith("vc_redist.x64.exe"))
        # Clean Windows may spend over three minutes installing both VC runtime
        # MSI packages; keep a finite ten-minute budget for this prerequisite.
        self.assertEqual(self.command_options[0]["timeout"], 600)
        self.assertFalse(any("USB.Nexus_" in arg or "usb-nexus.exe" in arg for args in self.commands for arg in args))

    def test_busy_port_identified_before_running_installers(self):
        self.port_busy.return_value = True
        with self.assertRaises(setup.SetupFailure) as caught:
            self.coordinator.install("client", self.payload)
        self.assertEqual(caught.exception.exit_code, setup.SETUP_PORT_BUSY)
        self.assertEqual(self.commands, [])

    def test_compatible_existing_service_is_reused_without_install_or_config_change(self):
        path = self.existing()
        self.assertEqual(self.coordinator.install("server", self.payload), 0)
        self.assertEqual(self.commands, [])
        self.assertEqual(path.read_bytes(), b"original service binary")
        self.assertEqual(self.state["status"]["fixture_shared_devices"], ["must remain"])

    def test_adding_client_role_preserves_existing_server_and_service_path(self):
        path = self.existing(server=True, client=False)
        self.assertEqual(self.coordinator.install("client", self.payload), 0)
        self.assertEqual(self.state["registered"], path)
        self.assertFalse(any("install" in args for args in self.commands))
        request = json.loads(next(args[-1] for args in self.commands if "api" in args))
        self.assertEqual(request, {"cmd": "set_roles", "server": True, "client": True})
        self.assertEqual(self.state["status"]["fixture_shared_devices"], ["must remain"])

    def test_incompatible_existing_service_is_never_overwritten(self):
        path = self.existing(version="2.0.0")
        with self.assertRaises(setup.SetupFailure) as caught:
            self.coordinator.install("client", self.payload)
        self.assertEqual(caught.exception.exit_code, setup.SETUP_CONFLICT)
        self.assertEqual(self.commands, [])
        self.assertEqual(path.read_bytes(), b"original service binary")

    def test_restart_code_does_not_create_service_or_reboot_windows(self):
        self.vc_exit = 3010
        self.assertEqual(self.coordinator.install("server", self.payload), 3010)
        self.assertIsNone(self.state["registered"])
        self.assertEqual(len(self.commands), 1)
        self.assertIn("/norestart", self.commands[0])
        marker = self.coordinator.logs / "restart-required.json"
        self.assertEqual(json.loads(marker.read_text())["boot_started"], 123456.0)

    def test_prerequisite_failure_stops_before_service_install(self):
        self.vc_exit = 1603
        with self.assertRaisesRegex(setup.SetupFailure, "vc_runtime_failed"):
            self.coordinator.install("server", self.payload)
        self.assertIsNone(self.state["registered"])

    def test_zero_installer_exit_without_running_api_is_a_bounded_failure(self):
        self.service_becomes_ready = False
        with self.assertRaisesRegex(setup.SetupFailure, "service_start_timeout"):
            self.coordinator.install("server", self.payload)
        self.assertLessEqual(self.now, 76)

    def test_slow_initial_start_must_be_observed_ready_before_accepting_error_exit(self):
        self.service_exit = 1
        self.assertEqual(self.coordinator.install("server", self.payload), 0)
        self.assertTrue(self.client.readiness("server"))

    def test_changed_payload_after_verification_is_not_installed(self):
        self.payload["usbnexus.exe"].write_bytes(b"changed after verification")
        with self.assertRaisesRegex(setup.SetupFailure, "payload_changed_after_verification"):
            self.coordinator.install("server", self.payload)
        self.assertEqual(self.commands, [])

    def test_unowned_destination_is_not_overwritten(self):
        self.coordinator.destination.mkdir(parents=True)
        other = self.coordinator.destination / "unrelated.txt"
        other.write_text("keep")
        with self.assertRaises(setup.SetupFailure) as caught:
            self.coordinator.install("server", self.payload)
        self.assertEqual(caught.exception.exit_code, setup.SETUP_CONFLICT)
        self.assertEqual(other.read_text(), "keep")
        self.assertEqual(self.commands, [])

    def test_setup_ignores_test_pipe_and_uses_protected_working_directory(self):
        with patch.dict("os.environ", {"USBNEXUS_SOCKET": r"\\.\pipe\fixture", "ProgramData": "untrusted"}):
            self.coordinator.install("server", self.payload)
        for options in self.command_options:
            self.assertEqual(options["env"]["USBNEXUS_SOCKET"], r"\\.\pipe\usbnexus")
            self.assertEqual(options["env"]["ProgramData"], str(self.program_data))
            self.assertEqual(options["cwd"], str(self.program_files))

    def test_client_driver_runs_without_a_window_or_automatic_reboot(self):
        self.usbip_ready.side_effect = [False, True]
        self.assertEqual(self.coordinator.install("client", self.payload), 0)
        arguments = next(args for args in self.commands if args[0].endswith("usbip-win2-setup.exe"))
        self.assertIn("/VERYSILENT", arguments)
        self.assertIn("/NORESTART", arguments)
        self.assertIn("/RESTARTEXITCODE=3010", arguments)
        install = next(args for args in self.commands if "install" in args)
        self.assertIn("--no-server", install)

    def test_existing_client_role_with_unloaded_vhci_is_repaired_not_reported_ready(self):
        self.existing(server=True, client=True)
        self.usbip_ready.side_effect = [False, False, True]
        self.assertEqual(self.coordinator.install("client", self.payload), 0)
        self.assertTrue(any(args[0].endswith("usbip-win2-setup.exe") for args in self.commands))
        self.assertFalse(any("install" in args for args in self.commands))

    def test_unresponsive_incompatible_service_is_rejected_before_prerequisites(self):
        self.existing()
        self.state["status"] = None
        calls = []
        def incompatible(args, **kwargs):
            calls.append(args)
            return subprocess.CompletedProcess(args, 0, "usbnexus 2.0.0\n", "")
        self.coordinator.runner = incompatible
        with self.assertRaisesRegex(setup.SetupFailure, "unsupported_existing_version"):
            self.coordinator.install("client", self.payload)
        self.assertEqual(len(calls), 1)
        self.assertIn("--version", calls[0])
        self.assertFalse(self.coordinator.destination.exists())


class NativeObservationTests(unittest.TestCase):
    def test_installer_observation_timeout_does_not_kill_the_running_child(self):
        with tempfile.TemporaryDirectory() as temporary:
            marker = Path(temporary) / "child-finished.txt"
            script = "import pathlib,sys,time; time.sleep(0.4); pathlib.Path(sys.argv[1]).write_text('finished')"
            with self.assertRaises(subprocess.TimeoutExpired):
                setup._run_setup_process([sys.executable, "-c", script, str(marker)], timeout=.03,
                                         stdin=subprocess.DEVNULL, shell=False,
                                         creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
            deadline = time.monotonic() + 10
            while not marker.exists() and time.monotonic() < deadline:
                time.sleep(.05)
            self.assertEqual(marker.read_text(), "finished")

    def test_installed_executable_is_not_ready_when_vhci_query_fails(self):
        executable = Path("fixture-usbip.exe")
        with patch.object(setup, "_usbip_executable", return_value=executable):
            runner = lambda args, **kw: subprocess.CompletedProcess(args, 1, "", "error: VHCI device not found, driver not loaded?")
            self.assertFalse(setup._usbip_ready(Path("unused"), runner=runner))
            runner = lambda args, **kw: subprocess.CompletedProcess(args, 0, "", "")
            self.assertTrue(setup._usbip_ready(Path("unused"), runner=runner))


if __name__ == "__main__":
    unittest.main()
