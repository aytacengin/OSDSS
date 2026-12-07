"""Offscreen GUI tests using an injected dispatcher; never operate a device."""
import importlib.util
import os
from pathlib import Path
import tempfile
import threading
import time
import unittest
from unittest.mock import Mock

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
HAS_QT = importlib.util.find_spec("PySide6") is not None
ROOT = Path(__file__).resolve().parents[1]

if HAS_QT:
    from PySide6.QtCore import QCoreApplication, QEvent
    from PySide6.QtWidgets import QApplication
    from drone_service.transport import Endpoint

    spec = importlib.util.spec_from_file_location("osdss_service_panel_test", ROOT / "examples/reference-ui/service_panel.py")
    panel = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(panel)


@unittest.skipUnless(HAS_QT, "Install the optional board-ui dependencies")
class ServicePanelTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app = QApplication.instance() or QApplication([])

    def setUp(self):
        self.calls = []
        self.thread_ids = []
        self.dialogs = []
        self.release = threading.Event()

    def tearDown(self):
        self.release.set()
        for dialog in self.dialogs:
            self.wait_idle(dialog)
            dialog.close()
            dialog.deleteLater()
        self.app.processEvents()
        QCoreApplication.sendPostedEvents(None, QEvent.Type.DeferredDelete)

    def dispatcher(self, args):
        self.calls.append(args)
        self.thread_ids.append(threading.get_ident())
        if args.service_action == "devices":
            return {"endpoints": (
                Endpoint(args.kind, "selected-1", "physical-port-1"),
                Endpoint(args.kind, "selected-2", "physical-port-2"),
            ), "device_opened": False}, 0
        return {"model_code": "WM162", "result": {"ok": True}}, 0

    def make_dialog(self, action="info", *, profile="mini-3-pro", dispatcher=None):
        dialog = panel.ServiceDialog(profile, action, {}, dispatcher=dispatcher or self.dispatcher)
        self.dialogs.append(dialog)
        dialog.show()
        self.app.processEvents()
        return dialog

    def wait_idle(self, dialog):
        deadline = time.monotonic() + 5
        while dialog.busy and time.monotonic() < deadline:
            self.app.processEvents()
            time.sleep(0.005)
        self.app.processEvents()
        self.assertFalse(dialog.busy, "Injected service worker did not finish")

    def select_endpoint(self, dialog, index=2):
        dialog.discover_button.click()
        self.wait_idle(dialog)
        self.assertIsNone(dialog.endpoint_picker.currentData())
        dialog.endpoint_picker.setCurrentIndex(index)

    def test_opening_performs_no_io_and_discovery_requires_explicit_selection(self):
        dialog = self.make_dialog()
        self.assertEqual(self.calls, [])
        self.assertFalse(dialog.run_button.isEnabled())
        dialog.run_operation()
        self.assertEqual(self.calls, [])
        dialog.discover_button.click()
        self.wait_idle(dialog)
        self.assertEqual([call.service_action for call in self.calls], ["devices"])
        self.assertFalse(hasattr(self.calls[0], "locator"))
        self.assertIsNone(dialog.endpoint_picker.currentData())
        self.assertFalse(dialog.run_button.isEnabled())
        dialog.endpoint_picker.setCurrentIndex(2)
        self.assertTrue(dialog.run_button.isEnabled())
        dialog.run_button.click()
        self.wait_idle(dialog)
        args = self.calls[-1]
        self.assertEqual((args.service_action, args.locator, args.profile), ("info", "selected-2", "mini-3-pro"))
        self.assertEqual((args.timeout, args.baudrate), (2.0, 115200))
        self.assertTrue(all(worker_id != threading.get_ident() for worker_id in self.thread_ids))

    def test_remote_dialog_locks_discovery_and_dispatches_only_bound_endpoint(self):
        dialog = self.make_dialog()
        endpoint = Endpoint("serial", "REMOTE-COM", "imported-controller:1")
        guard = Mock(return_value=True)
        dialog.bind_remote_endpoint(endpoint=endpoint, baudrate=57600, guard=guard, active=lambda: True)
        self.assertTrue(all(not control.isEnabled() for control in
                            (dialog.kind_picker, dialog.baudrate, dialog.endpoint_picker, dialog.discover_button)))
        dialog.discover()
        dialog.use_detected_endpoint(Endpoint("serial", "LOCAL-COM", "local"))
        self.assertEqual(self.calls, [])
        dialog.run_operation()
        self.wait_idle(dialog)
        guard.assert_called_once_with()
        self.assertEqual(len(self.calls), 1)
        self.assertEqual((self.calls[0].locator, self.calls[0].baudrate), ("REMOTE-COM", 57600))
        self.assertFalse(dialog.discover_button.isEnabled())

    def test_remote_live_guard_failure_prevents_dispatch_after_click(self):
        dialog = self.make_dialog()
        guard = Mock(side_effect=RuntimeError("Imported device disappeared"))
        dialog.bind_remote_endpoint(endpoint=Endpoint("serial", "REMOTE-COM", "imported-controller:1"),
                                    guard=guard, active=lambda: True)
        dialog.run_operation()
        self.wait_idle(dialog)
        self.assertEqual(self.calls, [])
        self.assertIn("Imported device disappeared", dialog.last_error)

    def test_remote_session_cancelled_with_dialog_open_cannot_restart(self):
        dialog = self.make_dialog()
        cancelled = threading.Event()
        guard = Mock(return_value=True)
        dialog.bind_remote_endpoint(endpoint=Endpoint("serial", "REMOTE-COM", "imported-controller:1"),
                                    guard=guard, active=lambda: not cancelled.is_set())
        cancelled.set()
        dialog.invalidate_remote_binding()
        self.assertFalse(dialog.run_button.isEnabled())
        dialog.run_operation()
        self.assertEqual(self.calls, [])
        guard.assert_not_called()

    def test_kind_change_invalidates_old_endpoint_and_discovers_the_new_backend(self):
        dialog = self.make_dialog()
        self.select_endpoint(dialog)
        dialog.kind_picker.setCurrentIndex(dialog.kind_picker.findData("libusb"))
        self.assertIsNone(dialog.endpoint_picker.currentData())
        self.assertEqual(dialog.endpoint_picker.count(), 1)
        self.assertFalse(dialog.run_button.isEnabled())
        dialog.discover_button.click()
        self.wait_idle(dialog)
        self.assertEqual(self.calls[-1].kind, "libusb")
        self.assertIsNone(dialog.endpoint_picker.currentData())

    def test_classic_calibration_uses_both_phases_without_a_picker(self):
        dialog = self.make_dialog("gimbal-classic")
        self.select_endpoint(dialog)
        self.assertTrue(dialog.inputs.isHidden())
        self.assertTrue(dialog.run_button.isHidden())
        self.assertFalse(hasattr(dialog, "calibration_selection"))
        self.assertEqual(len(self.calls), 1)
        dialog.run_operation()
        self.wait_idle(dialog)
        self.assertEqual(self.calls[-1].service_action, "gimbal-classic")
        self.assertEqual(self.calls[-1].selection, "both")
        self.assertTrue(self.calls[-1].confirm_motion)

    def test_spark_progress_uses_worker_reports_and_marks_confirmed_steps(self):
        dialog = self.make_dialog("gimbal-classic", profile="spark")
        dialog.use_detected_endpoint(Endpoint("serial", "COM5", "fixture"))
        self.assertFalse(dialog.result_view.isVisible())
        self.assertFalse(dialog.progress_bar.isVisible())
        dialog._pending_action = "gimbal-classic"
        dialog.progress_bar.show()
        dialog._progress({"phase": "linear", "index": 1, "total": 2, "elapsed": 7,
                          "completed": 1, "reports": 73})
        self.assertNotIn("73", dialog.status.text())
        self.assertEqual(dialog.progress_bar.text(), "50%")
        dialog._completed({"result": {"completion_verified": True, "steps": [
            {"phase": "joint", "completion_verified": True}, {"phase": "linear", "completion_verified": True}]}}, 0)
        self.assertEqual(dialog.progress_bar.text(), "100%")
        dialog._finished()
        self.assertEqual(dialog.close_button.text(), "Done")
        dialog.close_button.click()
        self.assertFalse(dialog.isVisible())
        self.assertEqual(dialog.status.text(), panel.DEFAULT_WORDS["service_success"])

    def test_spark_parameter_editor_prepares_the_selected_value_and_shows_percent(self):
        dialog = self.make_dialog("parameters-list", profile="spark")
        dialog._pending_action = "parameters-list"
        dialog._progress({"completed": 2, "total": 5})
        self.assertEqual(dialog.progress_bar.text(), "40%")
        row = {"index": 7, "name": "g_config.mode_normal_cfg.tilt_exp_mid_point", "value": 0.4,
               "writable_numeric_metadata": True, "definition_hex": "0102"}
        dialog._completed({"result": [row]}, 0)
        self.assertEqual(dialog.progress_bar.text(), "100%")
        item = dialog.parameter_rows.topLevelItem(0)
        self.assertEqual(item.text(1), row["name"])
        dialog._edit_parameter(item, 1)
        self.assertEqual(dialog.action, "parameters-write")
        self.assertEqual(dialog.expected.text(), "0.4")
        self.assertEqual(dialog.index.value(), 7)
        self.assertEqual(dialog._selected_definition, "0102")

    def test_orientation_guide_is_bound_to_device_state(self):
        from drone_service.advanced_gimbal_service import AdvancedGimbalEvent
        dialog = self.make_dialog("advanced-gimbal", profile="mini-4-pro")
        self.assertFalse(dialog.orientation.isVisible())
        dialog._progress(AdvancedGimbalEvent("vertical_required", "upright", 2, 2, 7))
        self.assertTrue(dialog.orientation.isVisible())
        self.assertTrue(dialog.orientation.timer.isActive())
        self.assertEqual(dialog.progress_bar.value(), 7)
        dialog._progress(AdvancedGimbalEvent("running", "keep still", 3, 129, 10))
        self.assertFalse(dialog.orientation.isVisible())
        self.assertFalse(dialog.orientation.timer.isActive())
        dialog._progress(AdvancedGimbalEvent("completed", "complete", 4, 0, 100))
        self.assertEqual(dialog.progress_bar.value(), 100)

    def test_classic_observation_displays_unverified_separately_from_error(self):
        dialog = self.make_dialog("gimbal-classic")
        dialog._pending_action = "gimbal-classic"
        result = {"result": {"ok": False, "status": "unverified",
                             "reason": "reference_observation_complete",
                             "completion_verified": False}}
        dialog._completed(result, 3)
        self.assertIn(panel.DEFAULT_WORDS["service_unverified"], dialog.status.text())
        result["result"]["error"] = "Disconnected"
        dialog._completed(result, 3)
        self.assertIn(panel.DEFAULT_WORDS["service_failure"], dialog.status.text())

    def test_write_requires_finite_values_current_value_and_new_confirmation(self):
        dialog = self.make_dialog("parameters-write")
        self.select_endpoint(dialog)
        dialog.value.setText("-1e-3")
        dialog.expected.setText("-2e-3")
        dialog.run_operation()
        self.assertEqual(len(self.calls), 1)
        self.assertFalse(dialog.run_button.isEnabled())
        for invalid in ("NaN", "Infinity", "true", '"3"', "", "1e1000"):
            with self.subTest(value=invalid):
                dialog.value.setText(invalid)
                dialog.confirm_write.setChecked(True)
                self.assertFalse(dialog.run_button.isEnabled())
                dialog.run_operation()
                self.assertEqual(len(self.calls), 1)
        dialog.value.setText("-1e-3")
        self.assertFalse(dialog.confirm_write.isChecked())
        dialog.confirm_write.setChecked(True)
        self.assertTrue(dialog.run_button.isEnabled())
        dialog.run_button.click()
        self.wait_idle(dialog)
        args = self.calls[-1]
        self.assertEqual(args.service_action, "parameters-write")
        self.assertEqual(args.value, "-1e-3")
        self.assertEqual(args.expected, "-2e-3")
        self.assertTrue(args.confirm_write)
        self.assertEqual(dialog.last_exit_code, 0)
        dialog.index.setValue(1)
        self.assertEqual(dialog.expected.text(), "")
        self.assertFalse(dialog.confirm_write.isChecked())

    def test_centering_is_absent_and_classic_picker_matches_the_connected_model(self):
        for model, classic in (("spark", True), ("air-2s", True), ("mini-4-pro", False)):
            with self.subTest(model=model):
                self.assertNotIn("gimbal-center", panel.available_actions(model))
                self.assertEqual("gimbal-classic" in panel.available_actions(model), classic)

    def test_bound_calibration_hides_manual_settings_and_waits_for_click(self):
        for profile, action in (("spark", "gimbal-classic"), ("mini-4-pro", "advanced-gimbal")):
            dialog = self.make_dialog(action, profile=profile)
            dialog.use_detected_endpoint(Endpoint("serial", "COM5", "fixture"))
            self.assertFalse(dialog.kind_picker.isVisible())
            self.assertFalse(dialog.timeout.isVisible())
            self.assertFalse(dialog.baudrate.isVisible())
            self.assertFalse(dialog.discover_button.isVisible())
            self.assertTrue(dialog.run_button.isEnabled())
            self.assertFalse(hasattr(dialog, "confirm_motion"))
            dialog.run_operation()
            self.wait_idle(dialog)
            self.assertEqual(self.calls[-1].service_action, action)
            self.assertEqual(self.calls[-1].profile, profile)
            self.assertTrue(self.calls[-1].confirm_motion)

    def test_actions_do_not_expand_camera_or_parameter_profile_scope(self):
        for profile in ("mavic-air-2", "air-2s"):
            self.assertIn("camera-serial", panel.available_actions(profile))
        for profile in ("mini-3-pro", "mini-4-pro"):
            self.assertNotIn("camera-serial", panel.available_actions(profile))
        for profile in ("mavic-air-2", "air-2s", "mini-3-pro", "mini-4-pro"):
            self.assertIn("parameters-write", panel.available_actions(profile))
        from drone_service.profiles import list_profiles
        for aircraft in list_profiles():
            actions = panel.available_actions(aircraft.id)
            self.assertIn("parameters-list", actions)
            self.assertIn("parameters-write", actions)

    def test_backup_refuses_existing_file_and_passes_an_explicit_output_and_limit(self):
        dialog = self.make_dialog("parameters-backup")
        self.select_endpoint(dialog)
        with tempfile.TemporaryDirectory() as folder:
            existing = Path(folder) / "existing.json"
            existing.write_text("keep", encoding="utf-8")
            dialog.output_path.setText(str(existing))
            dialog.run_operation()
            self.assertEqual(len(self.calls), 1)
            self.assertFalse(dialog.run_button.isEnabled())
            self.assertEqual(existing.read_text(encoding="utf-8"), "keep")
            output = Path(folder) / "new backup.json"
            dialog.output_path.setText(str(output))
            dialog.limit.setValue(17)
            dialog.run_button.click()
            self.wait_idle(dialog)
            self.assertEqual(self.calls[-1].output, output)
            self.assertEqual(self.calls[-1].limit, 17)
            self.assertFalse(output.exists(), "Fake dispatcher must not write backup/device data")

    def test_read_count_and_list_use_the_existing_parser_contract(self):
        dialog = self.make_dialog("parameters-read")
        self.select_endpoint(dialog)
        dialog.index.setValue(42)
        dialog.run_button.click()
        self.wait_idle(dialog)
        self.assertEqual((self.calls[-1].service_action, self.calls[-1].index), ("parameters-read", 42))
        for action in ("parameters-count", "parameters-list"):
            dialog.action_picker.setCurrentIndex(dialog.action_picker.findData(action))
            dialog.limit.setValue(9)
            dialog.run_button.click()
            self.wait_idle(dialog)
            self.assertEqual(self.calls[-1].service_action, action)
            if action == "parameters-list":
                self.assertEqual(self.calls[-1].limit, 9)

    def test_dispatch_exception_is_visible_and_does_not_report_success(self):
        def failing(args):
            if args.service_action == "devices":
                return self.dispatcher(args)
            raise OSError("connection disconnected")
        dialog = self.make_dialog(dispatcher=failing)
        self.select_endpoint(dialog)
        dialog.run_button.click()
        self.wait_idle(dialog)
        self.assertEqual(dialog.last_exit_code, 1)
        self.assertEqual(dialog.last_error, "OSError: connection disconnected")
        self.assertIn("connection disconnected", dialog.result_view.toPlainText())
        self.assertEqual(dialog.status.text(), dialog.words["service_failure"])
        self.assertTrue(dialog.inputs.isEnabled())

    def test_nonzero_result_preserves_stop_failure_and_exit_status(self):
        def failure_result(args):
            if args.service_action == "devices":
                return self.dispatcher(args)
            return {"result": {"ok": False, "calibration_completed": True, "reason": "stop_failed"}}, 3
        dialog = self.make_dialog("gimbal-classic", dispatcher=failure_result)
        self.select_endpoint(dialog)
        dialog.run_button.click()
        self.wait_idle(dialog)
        self.assertEqual(dialog.last_exit_code, 3)
        self.assertIn("stop_failed", dialog.result_view.toPlainText())
        self.assertIn(dialog.words["service_failure"], dialog.status.text())
        self.assertNotIn(dialog.words["service_success"], dialog.status.text())

    def test_busy_disables_inputs_prevents_duplicate_work_and_blocks_close(self):
        def held(args):
            if args.service_action == "devices":
                return self.dispatcher(args)
            self.calls.append(args)
            if not self.release.wait(3):
                raise TimeoutError("Test did not release fake worker")
            return {"result": "done"}, 0
        dialog = self.make_dialog(dispatcher=held)
        self.select_endpoint(dialog)
        dialog.run_button.click()
        self.assertTrue(dialog.busy)
        self.assertFalse(dialog.inputs.isEnabled())
        self.assertFalse(dialog.run_button.isEnabled())
        dialog.discover()
        dialog.run_operation()
        dialog.reject()
        dialog.close()
        self.assertTrue(dialog.isVisible())
        self.assertEqual(dialog.status.text(), dialog.words["service_busy"])
        self.release.set()
        self.wait_idle(dialog)
        self.assertEqual([call.service_action for call in self.calls], ["devices", "info"])
        self.assertTrue(dialog.inputs.isEnabled())
        dialog.close()
        self.assertFalse(dialog.isVisible())
