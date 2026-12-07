"""Real Qt widgets/worker lifecycle; no USB, service, installer or internet."""
from __future__ import annotations

import importlib.util
import os
from pathlib import Path
import sys
import threading
import time
import unittest
from unittest.mock import Mock, patch

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
ROOT = Path(__file__).resolve().parents[1]
UI = ROOT / "examples/reference-ui"
HAS_QT = importlib.util.find_spec("PySide6") is not None
if HAS_QT:
    from PySide6.QtWidgets import QApplication, QPushButton
    from drone_service.usb_bridge import UsbBridgeError
    sys.path.insert(0, str(UI))
    import usb_bridge_panel as module


def fake_client():
    client = Mock()
    client.readiness.return_value = {"version": "1.1.3", "roles": {"server": True, "client": True}, "pair_requests": []}
    client.peers.return_value = {"clients": [], "servers": []}
    client.local_devices.return_value = []
    client.remote_devices.return_value = []
    client.attachments.return_value = []
    client.close.return_value = []
    return client


@unittest.skipUnless(HAS_QT, "Install the optional board-ui dependencies")
class UsbBridgePanelTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app = QApplication.instance() or QApplication([])

    def setUp(self):
        self.widgets = []
        self.release = threading.Event()

    def tearDown(self):
        self.release.set()
        for widget in self.widgets:
            panel = getattr(widget, "panel", widget)
            panel.timer.stop()
            self.wait_for(lambda: not panel.busy)
            if panel.active:
                panel.shutdown()
                self.wait_for(lambda: not panel.busy)
            if hasattr(widget, "allow_close"):
                widget.allow_close = True
            widget.close()
            widget.deleteLater()
        self.app.processEvents()

    def wait_for(self, predicate, timeout=4):
        deadline = time.monotonic() + timeout
        while time.monotonic() < deadline:
            self.app.processEvents()
            if predicate():
                return
            time.sleep(0.005)
        self.fail("The Qt worker did not complete before the test deadline")

    def panel(self, role="customer", offline=False, client=None):
        client = client or fake_client()
        panel = module.UsbBridgePanel(role=role, language="tr", offline=offline, client=client)
        self.widgets.append(panel)
        if not offline:
            if role == "customer":
                panel.refresh()
            self.wait_for(lambda: client.readiness.called and not panel.busy)
        return panel, client

    def test_offline_preview_has_no_service_or_network_actions(self):
        with patch.object(module, "UsbBridgeClient", side_effect=AssertionError("Unexpected service construction")):
            panel = module.UsbBridgePanel(offline=True)
            self.widgets.append(panel)
            panel.show_preview()
            panel.create_code()
            panel.connect_code()
            panel.refresh()
            self.app.processEvents()
            self.assertIsNone(panel.client)
            self.assertFalse(panel.timer.isActive())
            self.assertFalse(panel.active)
            self.assertTrue(all(not button.isEnabled() for button in panel.findChildren(QPushButton)))

    def test_every_language_uses_the_same_widgets_and_footer(self):
        panel, _ = self.panel(offline=True)
        self.assertEqual(set(module.LANGUAGES), set(module.STRINGS))
        for language in module.LANGUAGES:
            panel.set_language(language)
            self.assertEqual(panel.prepare_button.text(), module.STRINGS[language]["wizard_prepare"])
            self.assertIn("coder: aytacengin", panel.footer.text())
            self.assertIn("https://github.com/aytacengin/OSDSS", panel.footer.text())

    def test_selected_pair_request_and_device_are_explicit(self):
        panel, client = self.panel()
        panel.active = True
        panel._selected_drone = {"id": "drone", "product": "DJI USB", "present": True}
        client.peers.return_value = {"clients": [{"fingerprint": "b" * 64, "name": "Technician"}], "servers": []}
        client.share_device.return_value = {"id": "drone", "shared": True, "used_by_fingerprint": None}
        panel._apply_snapshot({
            "status": {"pair_requests": [{"id": 8, "name": "Technician", "code": "123456", "fingerprint": "b" * 64}]},
            "peers": {"clients": [{"fingerprint": "b" * 64, "name": "Technician"}]},
            "devices": [{"id": "drone", "product": "DJI USB", "present": True, "busid": "1-2"}],
        })
        self.assertEqual("123456", panel.pair_code.text())
        self.assertTrue(panel.approve_button.isEnabled())
        self.assertFalse(client.answer_pair_request.called)
        self.assertFalse(client.share_device.called)
        panel.approve_and_share()
        self.wait_for(lambda: not panel.busy)
        client.answer_pair_request.assert_called_once_with(8, True)
        client.share_device.assert_called_once_with("drone", "b" * 64)
        self.assertEqual(3, panel._wizard_step)

    def test_stop_closes_tunnel_first_and_keeps_ui_responsive(self):
        panel, client = self.panel()
        order = []
        tunnel = Mock()
        tunnel.close.side_effect = lambda: order.append("tunnel")
        panel._tunnel = tunnel
        panel.active = True
        entered = threading.Event()
        def close():
            order.append("service")
            entered.set()
            self.release.wait(3)
            return []
        client.close.side_effect = close
        results = []
        panel.shutdown(results.append)
        self.wait_for(entered.is_set)
        self.assertTrue(panel.busy)
        self.assertEqual(["tunnel", "service"], order)
        self.assertEqual([], results)
        self.release.set()
        self.wait_for(lambda: not panel.busy and bool(results))
        self.assertEqual([True], results)
        self.assertFalse(panel.active)

    def test_stop_requested_during_work_runs_after_that_worker(self):
        panel, client = self.panel()
        entered = threading.Event()
        def pending():
            entered.set()
            self.release.wait(3)
        panel._run(pending)
        self.wait_for(entered.is_set)
        results = []
        panel.shutdown(results.append)
        self.assertTrue(panel._shutdown_waiting)
        self.assertFalse(client.close.called)
        self.release.set()
        self.wait_for(lambda: bool(results))
        self.assertEqual([True], results)
        client.close.assert_called_once()

    def test_cleanup_failure_is_not_reported_as_ended(self):
        panel, client = self.panel()
        panel.active = True
        client.close.return_value = [UsbBridgeError("timeout", "sensitive detail")]
        ended = []
        results = []
        panel.session_ended.connect(lambda: ended.append(True))
        panel.shutdown(results.append)
        self.wait_for(lambda: not panel.busy and bool(results))
        self.assertEqual([False], results)
        self.assertEqual([], ended)
        self.assertTrue(panel.active)
        self.assertEqual(panel.text("cleanup_failed"), panel.status_label.text())
        client.close.return_value = []

    def test_attach_signal_requires_observed_attached_state(self):
        panel, client = self.panel(role="technician")
        panel.active = True
        panel._server = "a" * 64
        notices = []
        panel.device_attached.connect(lambda: notices.append(True))
        base = {"status": {}, "peers": {"clients": []}, "devices": [], "server": panel._server,
                "attachments": [{"server": panel._server, "device": "drone", "state": "connecting"}]}
        panel._apply_snapshot(base)
        self.assertEqual([], notices)
        base["attachments"][0]["state"] = "attached"
        panel._apply_snapshot(base)
        panel._apply_snapshot(base)
        self.assertEqual([True], notices)
        base["attachments"][0]["state"] = "retrying"
        panel._apply_snapshot(base)
        self.assertEqual(panel.text("connection_lost"), panel.status_label.text())

    def test_small_window_keeps_footer_outside_scroll_area(self):
        window = module.UsbBridgeWindow(offline=True)
        self.widgets.append(window)
        window.resize(650, 600)
        window.show()
        self.app.processEvents()
        point = window.panel.footer.mapTo(window, window.panel.footer.rect().bottomLeft())
        self.assertLess(point.y(), window.height())
        self.assertTrue(window.panel.footer.isVisible())

    def test_reopened_window_requires_new_session_cleanup(self):
        client = fake_client()
        window = module.UsbBridgeWindow(client=client)
        self.widgets.append(window)
        window.panel.refresh()
        self.wait_for(lambda: client.readiness.called and not window.panel.busy)
        window.show()
        self.app.processEvents()
        window.allow_close = True
        window.close()
        window.show()
        self.app.processEvents()
        self.assertFalse(window.allow_close)

    def test_audit_signal_contains_only_operation_and_stable_outcome(self):
        panel, _ = self.panel()
        records = []
        panel.action_recorded.connect(lambda action, outcome: records.append((action, outcome)))
        panel._run(lambda: {"state": "waiting", "code": "SECRET", "token": "PRIVATE"},
                   action="usb_bridge_request_pairing")
        self.wait_for(lambda: not panel.busy)
        self.assertEqual([("usb_bridge_request_pairing", "waiting")], records)
        def failure():
            raise UsbBridgeError("unreachable", "SECRET_HOST")
        panel._run(failure, action="usb_bridge_attach")
        self.wait_for(lambda: not panel.busy)
        self.assertEqual(("usb_bridge_attach", "error.unreachable"), records[-1])

    def test_customer_constructor_does_not_probe_or_open_anything(self):
        client = fake_client()
        panel = module.UsbBridgePanel(client=client)
        self.widgets.append(panel)
        self.app.processEvents()
        self.assertEqual([], client.mock_calls)
        self.assertEqual(0, panel.pages.currentIndex())

    def test_prepare_selects_only_a_single_present_dji_candidate(self):
        panel, client = self.panel()
        client.local_devices.return_value = [{"id": "only-drone", "present": True, "product": "DJI USB"}]
        panel.create_code = Mock()
        panel.prepare_customer()
        self.wait_for(lambda: not panel.busy and panel.create_code.called)
        self.assertEqual("only-drone", panel._selected_drone["id"])
        self.assertEqual(1, panel._wizard_step)
        self.assertFalse(panel._multiple_devices)
        self.assertFalse(client.share_device.called)

    def test_multiple_candidates_require_explicit_choice(self):
        panel, client = self.panel()
        client.local_devices.return_value = [{"id": "one", "present": True}, {"id": "two", "present": True}]
        panel.create_code = Mock()
        panel.prepare_customer()
        self.wait_for(lambda: not panel.busy)
        self.assertTrue(panel._multiple_devices)
        self.assertEqual(-1, panel.device_combo.currentIndex())
        self.assertFalse(panel.create_code.called)
        panel.prepare_customer()
        self.assertFalse(panel.busy)
        panel.device_combo.setCurrentIndex(1)
        panel.prepare_customer()
        self.wait_for(lambda: not panel.busy and panel.create_code.called)
        self.assertEqual("two", panel._selected_drone["id"])

    def test_connected_customer_state_requires_matching_active_peer(self):
        panel, client = self.panel()
        panel.active = True
        panel._wizard_shared = True
        panel._selected_drone = {"id": "drone"}
        panel._approved_fingerprint = "b" * 64
        data = {"status": {"pair_requests": []}, "peers": {"clients": []},
                "devices": [{"id": "drone", "used_by_fingerprint": "c" * 64}]}
        panel._apply_snapshot(data)
        self.assertFalse(panel._wizard_connected)
        data["devices"][0]["used_by_fingerprint"] = "b" * 64
        panel._apply_snapshot(data)
        self.assertTrue(panel._wizard_connected)

    def test_prepare_starts_setup_once_then_poll_continues(self):
        panel, client = self.panel()
        client.readiness.side_effect = UsbBridgeError("setup_required", "missing")
        with patch("drone_service.usb_bridge_runtime.install_support") as install:
            panel.prepare_customer()
            self.wait_for(lambda: not panel.busy)
            install.assert_called_once()
            self.assertTrue(panel._preparing_install)
            self.assertTrue(panel.timer.isActive())
            client.readiness.side_effect = None
            client.local_devices.return_value = [{"id": "only", "present": True}]
            panel.create_code = Mock()
            panel._poll()
            self.wait_for(lambda: not panel.busy and panel.create_code.called)
            self.assertFalse(panel._preparing_install)
            install.assert_called_once()


if __name__ == "__main__":
    unittest.main()
