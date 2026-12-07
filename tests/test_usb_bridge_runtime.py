"""Only locked dependency files may be offered to the customer installer."""
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import time
import unittest
from unittest.mock import Mock, patch

from drone_service import usb_bridge_runtime as runtime
from drone_service.usb_bridge_tunnel import TunnelError


class RuntimeTests(unittest.TestCase):
    def setUp(self):
        self.directory = tempfile.TemporaryDirectory()
        self.addCleanup(self.directory.cleanup)
        self.root = Path(self.directory.name)
        self.folder = self.root / ".test-output/usb-bridge-runtime"
        self.folder.mkdir(parents=True)
        self.payload = self.folder / "fixture.exe"
        self.payload.write_bytes(b"not an executable")
        self.entry = {"id": "usb_nexus_installer", "filename": self.payload.name,
                      "size_bytes": self.payload.stat().st_size,
                      "sha256": hashlib.sha256(self.payload.read_bytes()).hexdigest()}
        self.lock_path = self.root / "third_party/usb-nexus/dependency-lock.json"
        self.lock_path.parent.mkdir(parents=True)
        self.write_lock()
        self.enterContext(patch.object(runtime, "package_root", return_value=self.root))

    def write_lock(self):
        self.lock_path.write_text(json.dumps({"artifacts": [self.entry]}), encoding="utf-8")

    def test_valid_dependency_and_modified_bytes(self):
        self.assertEqual(runtime.runtime_file("usb_nexus_installer"), self.payload)
        self.payload.write_bytes(b"changed executable")
        with self.assertRaises(TunnelError) as error:
            runtime.runtime_file("usb_nexus_installer")
        self.assertEqual(error.exception.code, "runtime_missing")

    def test_lock_path_traversal_and_unknown_component_rejected(self):
        for name in ("../fixture.exe", "other/fixture.exe", "other\\fixture.exe"):
            self.entry["filename"] = name
            self.write_lock()
            with self.assertRaises(TunnelError):
                runtime.runtime_file("usb_nexus_installer")
        with self.assertRaises(TunnelError):
            runtime.runtime_file("unlisted")


class SupportPayloadTests(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name)
        self.folder = self.root / ".test-output/usb-bridge-runtime/usb-nexus-support"
        self.files = []
        for name in ("usbnexus.exe", "drivers/x64/VBoxUSB.inf", "drivers/x64/VBoxUSB.sys",
                     "drivers/x64/VBoxUSB.cat", "drivers/x64/VBoxUSBMon.sys",
                     "usbip-win2/usbip-win2-setup.exe", "vc_redist.x64.exe", "LICENSE.usb-nexus.txt"):
            path = self.folder / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(name.encode())
            self.files.append({"path": name, "size_bytes": path.stat().st_size,
                               "sha256": hashlib.sha256(path.read_bytes()).hexdigest()})
        self.lock = self.root / "third_party/usb-nexus/dependency-lock.json"
        self.lock.parent.mkdir(parents=True)
        self.enterContext(patch.object(runtime, "package_root", return_value=self.root))
        self.write_lock()

    def write_lock(self):
        self.lock.write_text(json.dumps({"support_payload": {"root": "usb-nexus-support",
                              "platform": "windows-x64", "files": self.files}}), encoding="utf-8")

    def test_complete_payload_keeps_verified_digests_and_rejects_modified_driver(self):
        result = runtime.verify_support_payload()
        self.assertEqual(len(result), len(self.files))
        self.assertEqual(result.sha256["usbnexus.exe"], self.files[0]["sha256"])
        (self.folder / "drivers/x64/VBoxUSBMon.sys").write_bytes(b"changed")
        with self.assertRaises(TunnelError):
            runtime.verify_support_payload()

    def test_missing_required_component_and_duplicate_paths_are_rejected(self):
        original = list(self.files)
        self.files.pop()
        self.write_lock()
        with self.assertRaises(TunnelError):
            runtime.verify_support_payload()
        self.files = original + [dict(original[0])]
        self.write_lock()
        with self.assertRaises(TunnelError):
            runtime.verify_support_payload()

    def test_elevation_launches_own_binary_and_never_upstream_desktop_installer(self):
        with patch.object(runtime.sys, "platform", "win32"), patch.object(runtime.sys, "frozen", True, create=True), \
                patch.object(runtime.sys, "_osdss_customer_onefile", False, create=True), \
                patch.object(runtime, "support_payload_files"), patch.object(runtime, "_launch_elevated") as launch:
            runtime.install_support("client")
        self.assertEqual(launch.call_args.args[0], Path(runtime.sys.executable).resolve())
        self.assertEqual(launch.call_args.args[1], ["--install-usb-support", "client"])


class OnefileCoordinatorTests(unittest.TestCase):
    def setUp(self):
        self.enterContext(patch.object(runtime.sys, "platform", "win32"))
        self.enterContext(patch.object(runtime.sys, "frozen", True, create=True))
        self.enterContext(patch.object(runtime.sys, "_osdss_customer_onefile", True, create=True))
        self.payload = self.enterContext(patch.object(runtime, "support_payload_files"))

    def test_customer_setup_gets_fresh_extraction_without_mutating_gui_environment(self):
        original = {**os.environ, "PYINSTALLER_RESET_ENVIRONMENT": "0", "OSDSS_TEST_ENV": "preserved"}
        process, observer = Mock(), Mock()
        process._handle.Detach.return_value = 123
        with patch.dict(os.environ, original, clear=True), \
                patch.object(runtime.subprocess, "Popen", return_value=process) as popen, \
                patch.object(runtime, "SupportInstallProcess", return_value=observer) as observe, \
                patch.object(runtime, "_launch_elevated") as elevate:
            self.assertIs(runtime.install_support("server"), observer)
            self.assertEqual(dict(os.environ), original)
        args, kwargs = popen.call_args
        executable = Path(runtime.sys.executable).resolve()
        self.assertEqual(args[0], [str(executable), "--support-install-coordinator", "server"])
        self.assertEqual(kwargs["env"]["PYINSTALLER_RESET_ENVIRONMENT"], "1")
        self.assertEqual(kwargs["env"]["OSDSS_TEST_ENV"], "preserved")
        self.assertEqual(kwargs["cwd"], str(executable.parent))
        self.assertEqual(kwargs["creationflags"], getattr(subprocess, "CREATE_NO_WINDOW", 0))
        self.assertFalse(kwargs["shell"])
        observe.assert_called_once_with(123)
        self.assertFalse(process._child_created)
        elevate.assert_not_called()
        process.terminate.assert_not_called()
        process.kill.assert_not_called()

    def test_main_onefile_uses_the_same_independent_setup_coordinator(self):
        with patch.object(runtime.sys, '_osdss_customer_onefile', False), \
             patch.object(runtime.sys, '_osdss_service_onefile', True, create=True), \
             patch.object(runtime, '_start_support_coordinator') as coordinate, \
             patch.object(runtime, '_launch_elevated') as elevate:
            self.assertIs(runtime.install_support('client'), coordinate.return_value)
            coordinate.assert_called_once_with(Path(runtime.sys.executable).resolve(), 'client')
            elevate.assert_not_called()
            observer = Mock()
            observer.poll.return_value = 0
            elevate.return_value = observer
            self.assertEqual(runtime.run_support_install_coordinator('client'), 0)
            elevate.assert_called_once()

    def test_coordinator_waits_and_propagates_restart_without_using_gui_temp_directory(self):
        observer = Mock()
        observer.poll.side_effect = [None, None, 3010]
        observed_environment = []
        def launch(*args):
            observed_environment.append(os.environ.get("PYINSTALLER_RESET_ENVIRONMENT"))
            return observer
        with patch.dict(os.environ, {"PYINSTALLER_RESET_ENVIRONMENT": "0"}), \
                patch.object(runtime, "_launch_elevated", side_effect=launch) as elevate, \
                patch.object(runtime.time, "sleep") as sleep:
            self.assertEqual(runtime.run_support_install_coordinator("server"), 3010)
            self.assertEqual(os.environ["PYINSTALLER_RESET_ENVIRONMENT"], "0")
        executable = Path(runtime.sys.executable).resolve()
        elevate.assert_called_once_with(executable, ["--install-usb-support", "server"], executable.parent)
        self.assertEqual(observed_environment, ["1"])
        self.assertEqual(sleep.call_count, 2)
        observer.close.assert_called_once()
        observer.terminate.assert_not_called()
        observer.kill.assert_not_called()

    def test_cancelled_elevation_restores_coordinator_environment_and_reports_failure(self):
        original = {key: value for key, value in os.environ.items() if key != "PYINSTALLER_RESET_ENVIRONMENT"}
        with patch.dict(os.environ, original, clear=True), \
                patch.object(runtime, "_launch_elevated", side_effect=TunnelError("setup_cancelled")):
            self.assertEqual(runtime.run_support_install_coordinator("server"), 1)
            self.assertEqual(dict(os.environ), original)

    def test_payload_validation_failure_never_spawns_or_elevates(self):
        self.payload.side_effect = TunnelError("runtime_missing")
        with patch.object(runtime.subprocess, "Popen") as popen, patch.object(runtime, "_launch_elevated") as elevate:
            with self.assertRaises(TunnelError):
                runtime.install_support("server")
            self.assertEqual(runtime.run_support_install_coordinator("server"), 1)
        popen.assert_not_called()
        elevate.assert_not_called()

    def test_invalid_role_and_non_onefile_coordinator_never_elevate(self):
        with patch.object(runtime, "_launch_elevated") as elevate:
            self.assertEqual(runtime.run_support_install_coordinator("other"), 1)
            with patch.object(runtime.sys, "_osdss_customer_onefile", False):
                self.assertEqual(runtime.run_support_install_coordinator("server"), 1)
        elevate.assert_not_called()

    def test_failed_observation_does_not_terminate_independently_extracted_helper(self):
        observer = Mock()
        observer.poll.side_effect = TunnelError("setup_failed")
        with patch.object(runtime, "_launch_elevated", return_value=observer):
            self.assertEqual(runtime.run_support_install_coordinator("server"), 1)
        observer.close.assert_called_once()
        observer.terminate.assert_not_called()
        observer.kill.assert_not_called()


@unittest.skipUnless(sys.platform == "win32", "Windows process handles")
class WindowsObservationTests(unittest.TestCase):
    def test_closing_observation_does_not_kill_a_live_benign_child(self):
        with tempfile.TemporaryDirectory() as directory:
            marker = Path(directory) / "finished.txt"
            process = subprocess.Popen(
                [sys.executable, "-c", "import pathlib,sys,time; time.sleep(.2); pathlib.Path(sys.argv[1]).write_text('finished')", str(marker)],
                stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                creationflags=subprocess.CREATE_NO_WINDOW)
            observer = runtime._observe_child(process)
            observer.close()
            deadline = time.monotonic() + 5
            while not marker.exists() and time.monotonic() < deadline:
                time.sleep(.02)
            self.assertEqual(marker.read_text(), "finished")

    def test_native_poll_preserves_installer_restart_exit_code(self):
        process = subprocess.Popen([sys.executable, "-c", "import sys; sys.exit(3010)"],
                                   stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                                   creationflags=subprocess.CREATE_NO_WINDOW)
        observer = runtime._observe_child(process)
        try:
            deadline = time.monotonic() + 5
            code = observer.poll()
            while code is None and time.monotonic() < deadline:
                time.sleep(.02)
                code = observer.poll()
            self.assertEqual(code, 3010)
        finally:
            observer.close()


if __name__ == "__main__":
    unittest.main()
