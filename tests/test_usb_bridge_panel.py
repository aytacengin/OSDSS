"""Real Qt widgets/worker lifecycle; no USB, service, installer or internet."""
from __future__ import annotations

import importlib.util
import json
import os
from pathlib import Path
import sys
import tempfile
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
        self.restart_required = self.enterContext(patch.object(module, "support_restart_required", return_value=False))
        self.driver_ready = self.enterContext(patch.object(module, "client_support_ready", return_value=True))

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

    def test_customer_package_browser_and_clipboard_require_explicit_clicks(self):
        clipboard = Mock()
        with patch.object(module.QDesktopServices, "openUrl", return_value=True) as browser, \
             patch.object(module.QApplication, "clipboard", return_value=clipboard):
            panel, _ = self.panel(role="technician")
            browser.assert_not_called()
            clipboard.setText.assert_not_called()
            panel.customer_package_download_button.click()
            browser.assert_called_once()
            url = browser.call_args.args[0].toString()
            self.assertEqual(url, module.customer_package_url())
            self.assertEqual(url, 'https://djiservicetool.com/api/download/customer.exe')
            clipboard.setText.assert_not_called()
            panel.customer_package_copy_button.click()
            clipboard.setText.assert_called_once_with(url)
            self.assertEqual(panel.customer_package_feedback.text(), panel.text("customer_package_link_copied"))
            for language in module.LANGUAGES:
                panel.set_language(language)
                self.assertTrue({"customer_package_download", "customer_package_copy_link", "customer_package_note",
                                 "customer_package_link_copied", "customer_package_unavailable"}.issubset(module.STRINGS[language]))
                self.assertEqual(panel.customer_package_download_button.text(), panel.text("customer_package_download"))
                self.assertEqual(panel.customer_package_copy_button.text(), panel.text("customer_package_copy_link"))

    def test_standalone_customer_does_not_read_a_sidecar_manifest(self):
        with patch.object(module.sys, "frozen", True, create=True), \
             patch.object(module, "customer_package_url", side_effect=AssertionError("No sidecar manifest")) as url:
            panel, _ = self.panel(role="customer", offline=True)
            self.assertIsNone(panel._customer_package_url)
            self.assertIsNone(panel._package_feedback_key)
            url.assert_not_called()

    def test_frozen_technician_validates_manifest_and_uses_the_branded_route(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "build-manifest.json").write_text(json.dumps({
                "application": "OSDSS-Service-Test", "platform": "windows-x64",
                "source_repository": "https://github.com/aytacengin/OSDSS", "version": "0.2.0-alpha.1",
            }), encoding="utf-8")
            with patch.object(module.sys, "frozen", True, create=True), \
                 patch.object(module.sys, "executable", str(root / "OSDSS-Service-Test.exe")):
                panel, _ = self.panel(role="technician", offline=True)
            self.assertEqual(panel._customer_package_url,
                             "https://djiservicetool.com/api/download/customer.exe")

    def test_package_preview_and_invalid_manifest_cannot_open_or_copy(self):
        with patch.object(module.QDesktopServices, "openUrl") as browser, \
             patch.object(module.QApplication, "clipboard") as clipboard:
            panel, _ = self.panel(role="technician", offline=True)
            panel.open_customer_package()
            panel.copy_customer_package_link()
            self.assertFalse(panel.customer_package_download_button.isEnabled())
            with patch.object(module, "customer_package_url", side_effect=ValueError("Invalid manifest")):
                invalid, _ = self.panel(role="technician")
            self.assertFalse(invalid.customer_package_copy_button.isEnabled())
            invalid.open_customer_package()
            invalid.copy_customer_package_link()
            browser.assert_not_called()
            clipboard.assert_not_called()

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
        panel._target_device = "drone"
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

    def test_attachment_metadata_requires_exact_selected_device_and_unique_record(self):
        panel, _ = self.panel(role="technician")
        panel.active = True
        panel._server, panel._target_device = "a" * 64, "remote-drone"
        published, lost = [], []
        panel.remote_attachment_changed.connect(published.append)
        panel.remote_attachment_lost.connect(lambda: lost.append(True))
        record = {"server": panel._server, "device": "remote-drone", "state": "attached", "port": 2}
        data = {"status": {}, "peers": {"clients": []}, "devices": [], "attachments": [
            {**record, "device": "other-drone"}, record]}
        panel._apply_snapshot(data)
        self.assertEqual(published, [record])
        data["attachments"] = [record, {**record, "port": 3}]
        panel._apply_snapshot(data)
        self.assertEqual(lost, [True])
        self.assertIsNone(panel._published_attachment)
        data["attachments"] = [record]
        panel._apply_snapshot(data)
        data["attachments"] = []
        panel._apply_snapshot(data)
        self.assertEqual(len(lost), 2)

    def test_stop_invalidates_target_before_waiting_for_pending_attach(self):
        panel, _ = self.panel(role="technician")
        panel.active = True
        panel._server, panel._target_device = "a" * 64, "remote-drone"
        record = {"server": panel._server, "device": "remote-drone", "state": "attached", "port": 2}
        published, lost = [], []
        panel.remote_attachment_changed.connect(published.append)
        panel.remote_attachment_lost.connect(lambda: lost.append(True))
        entered = threading.Event()
        def pending():
            entered.set()
            self.release.wait(3)
            return record
        panel._run(pending, panel._publish_remote_attachment)
        self.wait_for(entered.is_set)
        results = []
        panel.shutdown(results.append)
        self.assertEqual(lost, [True])
        self.release.set()
        self.wait_for(lambda: bool(results))
        self.assertEqual(published, [])
        self.assertEqual(results, [True])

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

    def test_single_usb_device_also_requires_explicit_choice(self):
        panel, client = self.panel()
        client.local_devices.return_value = [{"id": "only-drone", "present": True, "product": "DJI USB"}]
        panel.create_code = Mock()
        panel.prepare_customer()
        self.wait_for(lambda: not panel.busy)
        self.assertIsNone(panel._selected_drone)
        self.assertEqual(-1, panel.device_combo.currentIndex())
        self.assertFalse(panel.create_code.called)
        panel.device_combo.setCurrentIndex(0)
        panel.prepare_customer()
        self.wait_for(lambda: not panel.busy and panel.create_code.called)
        self.assertEqual("only-drone", panel._selected_drone["id"])
        self.assertEqual(1, panel._wizard_step)
        self.assertTrue(panel._multiple_devices)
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

    def test_removed_selection_does_not_fall_back_to_another_device(self):
        panel, client = self.panel()
        original = {"id": "usb-adapter", "present": True, "vendor_id": 0x0403}
        client.local_devices.return_value = [original]
        panel.create_code = Mock()
        panel.prepare_customer()
        self.wait_for(lambda: not panel.busy)
        panel.device_combo.setCurrentIndex(0)
        client.local_devices.return_value = [{"id": "replacement", "present": True}]
        panel.prepare_customer()
        self.wait_for(lambda: not panel.busy)
        self.assertIsNone(panel._selected_drone)
        self.assertEqual(-1, panel.device_combo.currentIndex())
        self.assertFalse(panel.create_code.called)
        self.assertFalse(client.share_device.called)

    def test_refresh_removes_disconnected_items_and_resets_selection(self):
        panel, client = self.panel()
        client.local_devices.return_value = [{"id": "adapter", "present": True}]
        panel.prepare_customer()
        self.wait_for(lambda: not panel.busy)
        panel.device_combo.setCurrentIndex(0)
        client.local_devices.return_value = []
        panel.refresh_customer_devices()
        self.wait_for(lambda: not panel.busy)
        self.assertIsNone(panel.device_combo.currentData())
        self.assertIsNone(panel._selected_drone)
        self.assertEqual("wizard_no_drone", panel._status_key)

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
            install.return_value.poll.return_value = None
            panel.prepare_customer()
            self.wait_for(lambda: not panel.busy)
            install.assert_called_once_with("server")
            self.assertTrue(panel._preparing_install)
            self.assertTrue(panel.timer.isActive())
            client.readiness.side_effect = None
            client.local_devices.return_value = [{"id": "only", "present": True}]
            panel.create_code = Mock()
            install.return_value.poll.return_value = 0
            panel._poll()
            self.wait_for(lambda: not panel.busy)
            self.assertFalse(panel.create_code.called)
            self.assertEqual(-1, panel.device_combo.currentIndex())
            self.assertFalse(panel._preparing_install)
            install.assert_called_once_with("server")

    def test_setup_failure_does_not_wait_forever_or_share_a_device(self):
        panel, client = self.panel()
        client.readiness.side_effect = UsbBridgeError("setup_required", "missing")
        with patch("drone_service.usb_bridge_runtime.install_support") as install:
            install.return_value.poll.return_value = 1
            panel.prepare_customer()
            self.wait_for(lambda: not panel.busy)
            panel._poll()
            self.assertFalse(panel._preparing_install)
            self.assertFalse(panel.timer.isActive())
            self.assertTrue(panel.prepare_button.isEnabled())
            self.assertEqual("setup_failed", panel._status_key)
            self.assertFalse(client.share_device.called)

    def test_setup_restart_is_reported_without_starting_connection(self):
        panel, client = self.panel()
        panel._preparing_install = True
        panel._support_install = Mock()
        panel._support_install.poll.return_value = 3010
        panel.create_code = Mock()
        panel._poll()
        self.assertEqual("restart_required", panel._status_key)
        self.assertFalse(panel._preparing_install)
        self.assertFalse(panel.create_code.called)

    def test_technician_setup_prepares_client_role_and_observes_completion(self):
        panel, client = self.panel(role="technician")
        with patch("drone_service.usb_bridge_runtime.install_support") as install:
            install.return_value.poll.return_value = None
            panel.install_support()
            self.wait_for(lambda: not panel.busy)
            install.assert_called_once_with("client")
            self.assertFalse(panel.setup_button.isEnabled())
            panel._poll()
            self.assertTrue(panel._preparing_install)
            install.return_value.poll.return_value = 0
            panel._poll()
            self.wait_for(lambda: not panel.busy)
            self.assertFalse(panel._preparing_install)
            self.assertFalse(panel.setup_button.isEnabled())
            self.assertEqual("ready", panel._status_key)

    def test_request_requires_a_complete_code_and_a_ready_driver(self):
        panel, client = self.panel(role="technician")
        self.assertFalse(panel.setup_button.isEnabled())
        for locale in module.LANGUAGES:
            panel.set_language(locale)
            self.assertIn("USB Bridge Driver", panel.status_label.text())
        for value, enabled in (("", False), ("ABC", False), ("acde2345", True), (" ", False)):
            panel.code_edit.setText(value)
            self.assertEqual(enabled, panel.code_button.isEnabled())
        panel.code_edit.setText("ACDE2345")
        client.readiness.side_effect = UsbBridgeError("service_unavailable", "fixture")
        panel.refresh()
        self.wait_for(lambda: not panel.busy)
        self.assertTrue(panel.setup_button.isEnabled())
        self.assertFalse(panel.code_button.isEnabled())

    def test_technician_setup_click_explains_pending_restart_and_refresh_recovers(self):
        panel, client = self.panel(role="technician")
        self.assertFalse(panel.setup_button.isEnabled())
        panel.client.readiness.side_effect = UsbBridgeError("service_unavailable", "fixture")
        panel.refresh_button.click()
        self.wait_for(lambda: not panel.busy)
        self.assertTrue(panel.setup_button.isEnabled())
        self.restart_required.return_value = True
        with patch("drone_service.usb_bridge_runtime.install_support") as install:
            panel.setup_button.click()
            self.wait_for(lambda: not panel.busy)
            self.assertEqual(panel._status_key, "restart_required")
            self.assertTrue(panel.setup_button.isEnabled())
            self.assertFalse(panel.code_button.isEnabled())
            for language in module.LANGUAGES:
                panel.set_language(language)
                self.assertEqual(panel.setup_note.text(), module.STRINGS[language]["setup_after_restart"])
            self.assertTrue(panel.refresh_button.isEnabled())
            with patch.object(module.QMessageBox, "information") as info:
                panel.setup_button.click()
                info.assert_called_once()
            install.assert_not_called()
            self.restart_required.return_value = False
            client.readiness.side_effect = UsbBridgeError("service_unavailable", "fixture")
            panel.refresh_button.click()
            self.wait_for(lambda: not panel.busy)
            self.assertTrue(panel.setup_button.isEnabled())
            self.assertEqual(panel.setup_note.text(), panel.text("setup_note"))

    def test_closing_setup_monitor_never_terminates_windows_installer(self):
        panel, _ = self.panel()
        handle = Mock()
        panel._support_install = handle
        panel._preparing_install = True
        panel.shutdown()
        self.wait_for(lambda: not panel.busy)
        handle.close.assert_called_once()
        self.assertFalse(handle.terminate.called)

    def test_pending_restart_blocks_prepare_probe_and_customer_tunnel(self):
        panel, client = self.panel()
        client.reset_mock()
        self.restart_required.return_value = True
        with patch("drone_service.usb_bridge_runtime.install_support") as install, \
                patch("drone_service.usb_bridge_tunnel.CustomerTunnel") as tunnel:
            panel.prepare_customer()
            self.wait_for(lambda: not panel.busy)
            self.assertEqual("restart_required", panel._status_key)
            panel.create_code()
            self.wait_for(lambda: not panel.busy)
            install.assert_not_called()
            tunnel.assert_not_called()
        for operation in (panel._prepare_probe, panel._read_snapshot):
            with self.assertRaises(UsbBridgeError) as caught:
                operation()
            self.assertEqual("restart_required", caught.exception.code)
        client.readiness.assert_not_called()
        client.local_devices.assert_not_called()

    def test_unloaded_vhci_blocks_connect_even_when_nexus_role_is_enabled(self):
        panel, client = self.panel(role="technician")
        client.reset_mock()
        self.driver_ready.return_value = False
        panel.code_edit.setText("fixture-connection-code")
        sessions = []
        panel.remote_session_started.connect(lambda: sessions.append("started"))
        panel.session_ended.connect(lambda: sessions.append("ended"))
        with patch("drone_service.usb_bridge_tunnel.TechnicianTunnel") as tunnel:
            panel.connect_code()
            self.wait_for(lambda: not panel.busy)
            tunnel.assert_not_called()
        self.assertEqual("setup_required", panel._status_key)
        self.assertFalse(panel.active)
        self.assertTrue(panel.setup_button.isEnabled())
        self.assertFalse(panel.code_button.isEnabled())
        self.assertFalse(panel.timer.isActive())
        self.assertEqual("fixture-connection-code", panel.code_edit.text())
        self.assertEqual(["started", "ended"], sessions)
        client.request_pairing.assert_not_called()
        client.readiness.assert_not_called()
        with self.assertRaises(UsbBridgeError) as caught:
            panel._read_snapshot()
        self.assertEqual("setup_required", caught.exception.code)

    def test_failed_connection_recovers_after_tunnel_cleanup(self):
        for failure_point in ("tunnel", "pairing"):
            with self.subTest(failure_point=failure_point):
                panel, client = self.panel(role="technician")
                panel.code_edit.setText("ACDE2345")
                ended, records = [], []
                panel.session_ended.connect(lambda: ended.append(True))
                panel.action_recorded.connect(lambda action, outcome: records.append((action, outcome)))
                error = UsbBridgeError("unreachable", "private connection detail")
                with patch("drone_service.usb_bridge_tunnel.TechnicianTunnel") as tunnel_type:
                    tunnel = tunnel_type.return_value
                    tunnel.start.return_value = "127.0.0.1:45678"
                    if failure_point == "tunnel":
                        tunnel.start.side_effect = error
                    else:
                        client.request_pairing.side_effect = error
                    panel.connect_code()
                    self.wait_for(lambda: not panel.busy)
                    tunnel.close.assert_called_once()
                self.assertIsNone(panel._tunnel)
                self.assertFalse(panel.active)
                self.assertFalse(panel.timer.isActive())
                self.assertFalse(panel.setup_button.isEnabled())
                self.assertTrue(panel.code_button.isEnabled())
                self.assertEqual("ACDE2345", panel.code_edit.text())
                self.assertEqual("connection_lost", panel._status_key)
                self.assertEqual([True], ended)
                self.assertEqual([("usb_bridge_request_pairing", "error.unreachable")], records)
                client.attach.assert_not_called()
                client.answer_pair_request.assert_not_called()

    def test_failed_connection_cleanup_keeps_stop_available(self):
        panel, client = self.panel(role="technician")
        panel.code_edit.setText("ACDE2345")
        ended = []
        panel.session_ended.connect(lambda: ended.append(True))
        with patch("drone_service.usb_bridge_tunnel.TechnicianTunnel") as tunnel_type:
            tunnel = tunnel_type.return_value
            tunnel.start.side_effect = UsbBridgeError("unreachable", "fixture")
            tunnel.close.side_effect = UsbBridgeError("timeout", "fixture cleanup")
            panel.connect_code()
            self.wait_for(lambda: not panel.busy)
        self.assertTrue(panel.active)
        self.assertIs(panel._tunnel, tunnel)
        self.assertFalse(panel.setup_button.isEnabled())
        self.assertTrue(panel.stop_button.isEnabled())
        self.assertEqual([], ended)
        tunnel.close.side_effect = None
        panel.shutdown()
        self.wait_for(lambda: not panel.busy)
        self.assertFalse(panel.active)
        self.assertEqual([True], ended)

    def test_stop_during_failed_connection_owns_final_cleanup(self):
        panel, client = self.panel(role="technician")
        panel.code_edit.setText("ACDE2345")
        entered = threading.Event()
        def pending_readiness(role):
            entered.set()
            self.release.wait(3)
            raise UsbBridgeError("service_unavailable", "fixture")
        client.readiness.side_effect = pending_readiness
        ended, results = [], []
        panel.session_ended.connect(lambda: ended.append(True))
        with patch("drone_service.usb_bridge_tunnel.TechnicianTunnel") as tunnel_type:
            panel.connect_code()
            self.wait_for(entered.is_set)
            panel.shutdown(results.append)
            self.release.set()
            self.wait_for(lambda: bool(results) and not panel.busy)
            tunnel_type.assert_not_called()
        self.assertEqual([True], results)
        self.assertEqual([True], ended)
        self.assertEqual("idle", panel._status_key)
        self.assertFalse(panel.active)
        client.close.assert_called_once()
        client.request_pairing.assert_not_called()

    def test_setup_audit_is_installing_until_exit_and_readiness_are_observed(self):
        panel, _ = self.panel(role="technician")
        records = []
        panel.action_recorded.connect(lambda action, outcome: records.append((action, outcome)))
        with patch("drone_service.usb_bridge_runtime.install_support") as install:
            install.return_value.poll.return_value = None
            panel.install_support()
            self.wait_for(lambda: not panel.busy)
            self.assertEqual(records, [("usb_bridge_setup", "installing")])
            panel._poll()
            self.assertEqual(records, [("usb_bridge_setup", "installing")])
            install.return_value.poll.return_value = 0
            panel._poll()
            self.wait_for(lambda: not panel.busy)
            self.assertEqual(records[-1], ("usb_bridge_setup", "completed"))

    def test_customer_prepare_does_not_log_completion_for_failed_install(self):
        panel, client = self.panel()
        records = []
        panel.action_recorded.connect(lambda action, outcome: records.append((action, outcome)))
        client.readiness.side_effect = UsbBridgeError("setup_required", "fixture")
        with patch("drone_service.usb_bridge_runtime.install_support") as install:
            install.return_value.poll.return_value = None
            panel.prepare_customer()
            self.wait_for(lambda: not panel.busy)
            self.assertEqual(records, [("usb_bridge_prepare", "installing")])
            install.return_value.poll.return_value = 1
            panel._poll()
            self.assertEqual(records[-1], ("usb_bridge_prepare", "error.setup_failed"))
            self.assertFalse(any(outcome == "completed" for _, outcome in records))

    def test_zero_setup_exit_does_not_log_completion_when_driver_is_still_missing(self):
        panel, _ = self.panel(role="technician")
        records = []
        panel.action_recorded.connect(lambda action, outcome: records.append((action, outcome)))
        with patch("drone_service.usb_bridge_runtime.install_support") as install:
            install.return_value.poll.return_value = None
            panel.install_support()
            self.wait_for(lambda: not panel.busy)
            self.driver_ready.return_value = False
            install.return_value.poll.return_value = 0
            panel._poll()
            self.wait_for(lambda: not panel.busy)
            self.assertEqual(records[-1], ("usb_bridge_setup", "error.setup_required"))
            self.assertFalse(any(outcome == "completed" for _, outcome in records))
            self.assertFalse(panel.timer.isActive())

    def test_setup_observer_failure_releases_handle_and_reports_failure(self):
        panel, _ = self.panel()
        handle = Mock()
        handle.poll.side_effect = OSError("fixture process handle unavailable")
        panel._support_install = handle
        panel._preparing_install = True
        panel.timer.start()
        records = []
        panel.action_recorded.connect(lambda action, outcome: records.append((action, outcome)))
        panel._poll()
        handle.close.assert_called_once()
        handle.terminate.assert_not_called()
        self.assertFalse(panel._preparing_install)
        self.assertFalse(panel.timer.isActive())
        self.assertEqual("setup_failed", panel._status_key)
        self.assertEqual(records, [("usb_bridge_setup", "error.setup_failed")])


if __name__ == "__main__":
    unittest.main()
