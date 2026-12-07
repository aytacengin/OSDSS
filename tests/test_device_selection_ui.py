"""Automatic aircraft selection and modal target lifetime; no real device I/O."""
import importlib.util
import os
from pathlib import Path
import threading
import time
from types import SimpleNamespace
import unittest
from unittest.mock import Mock, patch

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
ROOT = Path(__file__).resolve().parents[1]
HAS_QT = importlib.util.find_spec("PySide6") is not None
if HAS_QT:
    from PySide6.QtCore import QCoreApplication, QEvent
    from PySide6.QtWidgets import QApplication
    from drone_service.transport import Endpoint
    spec = importlib.util.spec_from_file_location("osdss_selection_ui_test", ROOT / "examples/reference-ui/main.py")
    ui = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(ui)


@unittest.skipUnless(HAS_QT, "Install the optional board-ui dependencies")
class DeviceSelectionTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app = QApplication.instance() or QApplication([])

    def setUp(self):
        self.window = ui.ReferenceWindow("tr", auto_detect=False)
        self.window.show()
        self.release = threading.Event()
        self.local = Endpoint("serial", "COM7", "serial-location:local")
        self.remote = Endpoint("libusb", "usb:2ca3:1234:1:3:1:0:1:129", "usb-port:2:1")
        self.discovery = self.enterContext(patch("drone_service.device_selection.discover_device_endpoints", return_value=()))
        self.detect = self.enterContext(patch("drone_service.device_selection.detect_selected_device"))
        self.generic = self.enterContext(patch("drone_service.device_detection.detect_device", return_value={"status":"waiting","errors":[]}))

    def tearDown(self):
        self.release.set()
        self.wait_idle()
        if self.window.usb_bridge_panel is not None:
            self.window.usb_bridge_panel.active = False
        self.window.close()
        self.window.deleteLater()
        self.app.processEvents()
        QCoreApplication.sendPostedEvents(None, QEvent.Type.DeferredDelete)

    def wait_idle(self):
        deadline = time.monotonic() + 5
        while (self.window._detection_thread is not None or self.window._discovery_thread is not None) and time.monotonic() < deadline:
            self.app.processEvents()
            time.sleep(.005)
        self.app.processEvents()
        self.assertIsNone(self.window._detection_thread)
        self.assertIsNone(self.window._discovery_thread)

    def result(self, endpoint):
        return {"status": "detected", "endpoint": endpoint, "model_code": "WA140", "profile_id": "mini-4-pro",
                "firmware_version": "01.02.03.04", "baudrate": 115200, "errors": []}

    def test_auto_detects_local_aircraft_without_a_port_picker(self):
        self.generic.return_value = self.result(self.local)
        self.window.start_detection()
        self.wait_idle()
        self.assertFalse(hasattr(self.window, "endpoint_picker"))
        self.assertEqual(self.window.detected["endpoint"], self.local)
        self.assertTrue(self.window.brand_bar.isAncestorOf(self.window.connection_status))
        self.assertIn("COM7", self.window.connection_status.text())
        self.detect.assert_not_called()

    def test_module_navigation_keeps_header_and_never_reprobes_aircraft(self):
        result = self.result(self.local)
        self.window._accept_detection(result, self.window._detection_generation, False)
        header = self.window.brand_bar
        for module in ("parameters", "board_schematics", "battery", "advanced_gimbal_calibration"):
            self.window.select_module(module)
            self.assertIs(self.window.brand_bar, header)
            self.assertIs(self.window.detected, result)
            self.assertIn("COM7", self.window.connection_status.text())
            self.assertNotIn(result["firmware_version"], self.window.connection_status.text())
        self.generic.assert_not_called()
        self.detect.assert_not_called()

    def test_remote_pending_does_not_probe_local_aircraft(self):
        self.window.begin_remote_session()
        self.window.start_detection()
        self.wait_idle()
        self.generic.assert_not_called()
        self.detect.assert_not_called()

    def test_factory_controls_follow_connected_model_and_disconnect(self):
        buttons = tuple(self.window.mode_buttons.values())
        self.assertEqual(len(buttons), 2)
        self.assertTrue(all(button.isHidden() for button in buttons))
        for profile, code, visible in (
            ("mini-4-pro", "WA140", True), ("spark", "WM100A", False),
            ("matrice-4t", "WA345T", True), ("mini-4k", "WA1617", False),
            ("lito-1", "WA152", True), ("mini-4k-wm1617", "WM1617", False),
            ("mini-3-pro", "WM162", True),
        ):
            with self.subTest(profile=profile):
                device = dict(self.result(self.local), profile_id=profile, model_code=code)
                self.window.apply_detection(device)
                self.assertEqual([button.isVisible() for button in buttons], [visible, visible])
        self.window.apply_detection({"status": "waiting", "errors": []})
        self.assertTrue(all(button.isHidden() for button in buttons))

    def test_header_can_explicitly_redetect_from_board_page(self):
        self.window.select_module("board_schematics")
        self.generic.return_value = self.result(self.local)
        self.assertFalse(self.window.redetect_button.icon().isNull())
        self.window.redetect_button.click()
        self.wait_idle()
        self.generic.assert_called_once_with()
        self.assertIn("COM7", self.window.connection_status.text())
        self.assertEqual(self.window.module_id, "board_schematics")

    def test_vision_page_explains_availability_with_and_without_an_aircraft(self):
        from PySide6.QtWidgets import QLabel
        self.window.select_module("vision_tof")
        for result in (None, self.result(self.local)):
            if result:
                self.window._accept_detection(result, self.window._detection_generation, False)
            self.app.processEvents()
            note = self.window.text("vision_tof_in_progress")
            self.assertTrue(any(label.isVisible() and label.text() == note
                                for label in self.window.findChildren(QLabel)))

    def test_remote_requires_resolved_imported_endpoint(self):
        self.window.begin_remote_session()
        self.detect.return_value = self.result(self.remote)
        with patch("drone_service.usb_bridge_binding.resolve_imported_endpoint",
                   return_value=SimpleNamespace(status="resolved", endpoint=self.remote, baudrate=115200)):
            self.window.bind_remote_attachment({"device":"fixture"})
            self.wait_idle()
        self.assertEqual(self.window.detected["endpoint"], self.remote)
        self.generic.assert_not_called()

    def test_battery_and_pcb_have_no_drone_selection(self):
        for module in ("battery", "board_schematics"):
            self.window.select_module(module)
            self.assertFalse(hasattr(self.window, "endpoint_picker"))
            self.assertIsNone(self.window.model_picker)
        self.generic.assert_not_called()

    def test_new_aircraft_is_detected_while_browsing_battery(self):
        self.window.select_module("battery")
        panel = self.window.battery_panel
        self.generic.return_value = self.result(self.local)
        self.window.check_connection()
        self.wait_idle()
        self.assertIs(self.window.battery_panel, panel)
        self.assertIn("COM7", self.window.connection_status.text())

    def test_poll_preserves_detected_drone_and_controls_until_unplugged(self):
        result = self.result(self.local)
        self.window._accept_detection(result, self.window._detection_generation, False)
        with patch("drone_service.device_selection.endpoint_present", side_effect=[False, True, False, OSError(), False, False]):
            for _ in range(5):
                self.window.check_connection()
                self.wait_idle()
                self.assertIs(self.window.detected, result)
                self.assertTrue(self.window.connection_status.isVisible())
            self.window.check_connection()
            self.wait_idle()
        self.assertIsNone(self.window.detected)
        self.generic.assert_not_called()

    def test_guard_rechecks_exact_endpoint_and_fresh_identity_before_operation(self):
        result = self.result(self.remote)
        self.window._accept_detection(result, self.window._detection_generation, False)
        context = self.window.remote_operation_context()
        self.detect.return_value = result
        with patch("drone_service.device_selection.endpoint_present", return_value=True) as present:
            self.assertTrue(context["guard"]())
        present.assert_called_once_with(self.remote)
        self.detect.assert_called_once_with(self.remote, baudrate=115200, expected_identity=result)
        self.detect.return_value = {"status": "waiting"}
        with patch("drone_service.device_selection.endpoint_present", return_value=True):
            with self.assertRaises(RuntimeError):
                context["guard"]()

    def test_session_generation_change_rejects_old_detection_and_guard(self):
        generation = self.window._detection_generation
        self.window._accept_detection(self.result(self.local), generation, False)
        context = self.window.remote_operation_context()
        self.window.begin_remote_session()
        self.window._accept_detection(self.result(self.local), generation, False)
        self.assertIsNone(self.window.detected)
        self.assertFalse(context["active"]())
        with self.assertRaises(RuntimeError):
            context["guard"]()
        self.detect.assert_not_called()

    def test_stale_worker_finished_cannot_clear_new_worker(self):
        newer = object()
        self.window._detection_thread = newer
        self.window._detection_finished(object(), -1)
        self.assertIs(self.window._detection_thread, newer)
        self.window._detection_thread = None

    def test_session_loss_invalidates_modal_without_destroying_busy_dialog_parent(self):
        self.window.begin_remote_session()
        self.window._accept_detection(self.result(self.remote), self.window._detection_generation, True)
        context = self.window.remote_operation_context()
        self.window._service_active = True
        with patch.object(self.window, "build") as rebuild:
            self.window.lose_remote_attachment()
            self.assertFalse(context["active"]())
            self.assertTrue(self.window._deferred_detection_build)
            rebuild.assert_not_called()
            self.window._service_active = False
            self.window._finish_detection_build()
            rebuild.assert_called_once_with()

    def test_guard_rejects_session_change_during_identity_read(self):
        result = self.result(self.local)
        self.window._accept_detection(result, self.window._detection_generation, False)
        context = self.window.remote_operation_context()
        self.detect.side_effect = lambda *_args, **_kwargs: (self.window.begin_remote_session(), result)[1]
        with patch("drone_service.device_selection.endpoint_present", return_value=True):
            with self.assertRaises(RuntimeError):
                context["guard"]()


if __name__ == "__main__":
    unittest.main()
