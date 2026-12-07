"""Explicit endpoint selection and modal target lifetime; no real device I/O."""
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
        self.generic = self.enterContext(patch("drone_service.device_detection.detect_device", side_effect=AssertionError("Generic fallback")))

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

    def choice(self, endpoint, label="Connection"):
        return SimpleNamespace(endpoint=endpoint, label=label, vendor_id=0x2CA3, product_id=0x1234, can_connect=endpoint is not None)

    def populate(self, endpoints=None):
        endpoints = endpoints if endpoints is not None else (self.local, self.remote)
        self.window._accept_endpoint_choices({"choices": tuple(self.choice(item) for item in endpoints)}, self.window._detection_generation)

    def select(self, endpoint):
        self.window.endpoint_picker.setCurrentIndex(self.window.endpoint_picker.findData(endpoint))

    def result(self, endpoint):
        return {"status": "detected", "endpoint": endpoint, "model_code": "WA140", "profile_id": "mini-4-pro",
                "firmware_version": "01.02.03.04", "baudrate": 115200, "errors": []}

    def test_refresh_lists_all_connections_without_query_or_automatic_selection(self):
        self.discovery.return_value = (self.choice(self.local, "COM7 — local"), self.choice(self.remote, "USB — imported"),
                                       self.choice(None, "USB — no bulk interface"))
        self.window.refresh_endpoint_choices()
        self.wait_idle()
        self.assertEqual(self.window.endpoint_picker.count(), 4)
        self.assertIsNone(self.window._selected_endpoint)
        self.assertIsNone(self.window.endpoint_picker.currentData())
        self.assertFalse(self.window.endpoint_picker.model().item(3).isEnabled())
        self.assertFalse(self.window.model_picker.isEnabled())
        self.detect.assert_not_called()
        self.generic.assert_not_called()

    def test_only_explicit_connect_queries_exact_selected_connection(self):
        self.populate()
        self.select(self.remote)
        self.detect.assert_not_called()
        self.detect.return_value = self.result(self.remote)
        self.window.model_picker.click()
        self.wait_idle()
        self.detect.assert_called_once_with(self.remote, baudrate=115200)
        self.assertEqual(self.window.detected["endpoint"], self.remote)
        self.generic.assert_not_called()

    def test_selection_change_ignores_late_result_and_cancels_open_dialog_context(self):
        self.populate()
        self.select(self.local)
        entered = threading.Event()
        def pending(endpoint, **_kwargs):
            entered.set()
            self.release.wait(3)
            return self.result(endpoint)
        self.detect.side_effect = pending
        self.window.start_detection()
        deadline = time.monotonic() + 2
        while not entered.is_set() and time.monotonic() < deadline:
            self.app.processEvents()
            time.sleep(.005)
        self.assertTrue(entered.is_set())
        self.select(self.remote)
        self.release.set()
        self.wait_idle()
        self.assertIsNone(self.window.detected)
        self.assertEqual(self.window._selected_endpoint, self.remote)
        self.assertEqual(self.detect.call_count, 1)
        self.generic.assert_not_called()

    def test_disappearing_selection_clears_target_without_choosing_remaining_local_port(self):
        self.populate()
        self.select(self.remote)
        self.window._accept_detection(self.result(self.remote), self.window._detection_generation, False)
        context = self.window.remote_operation_context()
        self.assertTrue(context["active"]())
        self.populate((self.local,))
        self.assertIsNone(self.window._selected_endpoint)
        self.assertIsNone(self.window.detected)
        self.assertFalse(context["active"]())
        self.window.start_detection()
        self.detect.assert_not_called()

    def test_manual_selection_remains_available_in_remote_session_without_pnp_proof(self):
        self.window.begin_remote_session()
        self.populate()
        self.select(self.remote)
        self.detect.return_value = self.result(self.remote)
        self.window.start_detection()
        self.wait_idle()
        self.assertEqual(self.window.detected["endpoint"], self.remote)
        context = self.window.remote_operation_context()
        self.window.lose_remote_attachment()
        self.assertFalse(context["active"]())
        self.assertIsNone(self.window.detected)
        self.window.start_detection()
        self.assertEqual(self.detect.call_count, 1)

    def test_guard_rechecks_exact_endpoint_and_fresh_identity_before_operation(self):
        self.populate()
        self.select(self.remote)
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
        self.populate()
        self.select(self.local)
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
        self.populate()
        self.select(self.remote)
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
        self.populate()
        self.select(self.local)
        result = self.result(self.local)
        self.window._accept_detection(result, self.window._detection_generation, False)
        context = self.window.remote_operation_context()
        self.detect.side_effect = lambda *_args, **_kwargs: (self.window.begin_remote_session(), result)[1]
        with patch("drone_service.device_selection.endpoint_present", return_value=True):
            with self.assertRaises(RuntimeError):
                context["guard"]()


if __name__ == "__main__":
    unittest.main()
