"""Offscreen firmware UI checks with fake network/device functions only."""
from contextlib import ExitStack
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import tempfile
import threading
import time
import unittest
from unittest.mock import Mock, patch

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
HAS_QT = importlib.util.find_spec("PySide6") is not None
ROOT = Path(__file__).resolve().parents[1]
if HAS_QT:
    from PySide6.QtCore import QCoreApplication, QEvent
    from PySide6.QtWidgets import QApplication, QWidget
    from drone_service.calibration_firmware import FirmwareRecord
    from drone_service.diagnostics import Journal
    from drone_service.transport import Endpoint
    spec = importlib.util.spec_from_file_location("osdss_firmware_panel_test", ROOT / "examples/reference-ui/firmware_panel.py")
    panel = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(panel)


@unittest.skipUnless(HAS_QT, "Install optional board-ui dependencies")
class FirmwarePanelTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app = QApplication.instance() or QApplication([])

    def setUp(self):
        self.stack = ExitStack()
        self.temp = self.stack.enter_context(tempfile.TemporaryDirectory())
        self.catalog = Path(self.temp) / "catalog.json"
        self.widgets = []
        self.release = threading.Event()
        self.fetch = self.stack.enter_context(patch.object(panel, "fetch_catalog"))
        self.download = self.stack.enter_context(patch.object(panel, "download_firmware", return_value=Path(self.temp) / "verified.fw.sig"))
        self.flash = self.stack.enter_context(patch.object(panel, "flash_catalog_firmware", return_value={"result": {"ok": True, "installation_completed": True}}))
        self.backend = Mock()
        self.backend.discover.return_value = (Endpoint("serial", "TEST-COM", "serial-location:synthetic"),)
        self.serial = self.stack.enter_context(patch.object(panel, "SerialBackend", return_value=self.backend))
        self.usb = self.stack.enter_context(patch.object(panel, "LibUSBBackend", return_value=self.backend))
        self.stack.enter_context(patch.object(panel, "_cache_path", return_value=Path(self.temp) / "cache.fw.sig"))

    def tearDown(self):
        self.release.set()
        for widget in self.widgets:
            self.wait_idle(widget)
            widget.close()
            widget.deleteLater()
        self.app.processEvents()
        QCoreApplication.sendPostedEvents(None, QEvent.Type.DeferredDelete)
        self.stack.close()

    def record(self, *, arb=2, version="1.0", profile="mini-4-pro", model="WA140"):
        name = model.lower() + "_0400.fw.sig"
        return FirmwareRecord(f"{profile}-{arb}-{version}", profile, model, arb, version, name,
                              3, hashlib.sha256(b"abc").hexdigest(),
                              f"https://github.com/aytacengin/OSDSS/releases/download/test/{name}")

    def write_catalog(self, records):
        self.catalog.write_text(json.dumps({"schema_version": 1, "firmware": [r.to_dict() for r in records]}), encoding="utf-8")

    def make_panel(self, records=()):
        self.write_catalog(records)
        widget = panel.FirmwarePanel("mini-4-pro", {}, self.catalog)
        self.widgets.append(widget)
        widget.show()
        self.app.processEvents()
        return widget

    def make_dialog(self, parent=None):
        dialog = panel.FlashDialog(self.record(), {}, parent)
        self.widgets.append(dialog)
        dialog.show()
        self.app.processEvents()
        return dialog

    def make_logged_dialog(self):
        host = QWidget()
        self.addCleanup(host.deleteLater)
        host.journal = Journal(Path(self.temp) / "diagnostics")
        return self.make_dialog(host), host.journal

    @staticmethod
    def events(journal):
        return [json.loads(line) for line in journal.path.read_text(encoding="utf-8").splitlines()]

    def wait_idle(self, widget):
        deadline = time.monotonic() + 5
        while widget.runner.busy and time.monotonic() < deadline:
            self.app.processEvents()
            time.sleep(0.005)
        self.app.processEvents()
        self.assertFalse(widget.runner.busy)

    def select_endpoint(self, dialog):
        dialog.discover_button.click()
        self.wait_idle(dialog)
        self.assertIsNone(dialog.endpoint_picker.currentData())
        dialog.endpoint_picker.setCurrentIndex(1)

    def test_startup_empty_catalog_has_no_network_or_device_io(self):
        widget = self.make_panel()
        self.assertEqual(widget.tree.topLevelItemCount(), 0)
        self.assertEqual(widget.status.text(), panel.DEFAULT_WORDS["fw_empty"])
        self.fetch.assert_not_called()
        self.download.assert_not_called()
        self.flash.assert_not_called()
        self.backend.discover.assert_not_called()

    def test_model_bound_row_and_local_button_use_same_route(self):
        from drone_service.profiles import list_profiles
        self.write_catalog([])
        with patch.object(panel, "FlashDialog") as dialog:
            for profile in list_profiles():
                if profile.device_kind != "aircraft":
                    continue
                with self.subTest(model=profile.model_code):
                    widget = panel.FirmwarePanel(profile.id, {}, self.catalog)
                    self.widgets.append(widget)
                    record = self.record(profile=profile.id, model=profile.model_code)
                    widget._operation = "refresh"
                    widget._completed((record,))
                    available = profile.model_code in panel.FIRMWARE_MODELS
                    self.assertEqual(widget.local_button.isEnabled(), available)
                    flash = widget.tree.itemWidget(widget.tree.topLevelItem(0), 6)
                    self.assertEqual(flash.isEnabled(), available)
                    if not available:
                        widget.flash(record)
                        dialog.assert_not_called()

    def test_disconnected_download_and_connected_flash_are_independent(self):
        records = (self.record(), self.record(profile="mini-2", model="WM161"))
        self.write_catalog([])
        for connected in (None, "mini-4-pro"):
            widget = panel.FirmwarePanel(connected, {}, self.catalog)
            self.widgets.append(widget)
            widget.model_picker.blockSignals(True)
            widget.model_picker.setCurrentIndex(0)
            widget.model_picker.blockSignals(False)
            self.fetch.return_value = records
            widget._change_model()
            self.wait_idle(widget)
            self.fetch.assert_called_with(model="all", timeout=90)
            self.assertEqual(len(widget.row_buttons), 2)
            for record, download, flash in widget.row_buttons:
                self.assertTrue(download.isEnabled())
                self.assertEqual(flash is not None, record.profile_id == connected)
            with patch.object(panel, "FlashDialog") as dialog:
                widget.flash(records[1])
                dialog.assert_not_called()

    def remote_context(self, *, active=lambda: True, guard=None):
        return {"endpoint": Endpoint("serial", "REMOTE-COM", "imported-controller:1"),
                "baudrate": 57600, "active": active, "guard": guard or Mock(return_value=True),
                "profile_id": "mini-4-pro"}

    def test_remote_flash_dialog_locks_discovery_and_checks_live_binding_twice(self):
        dialog = self.make_dialog()
        context = self.remote_context()
        dialog.bind_remote_endpoint(context)
        self.assertTrue(all(not control.isEnabled() for control in
                            (dialog.kind_picker, dialog.baudrate, dialog.endpoint_picker, dialog.discover_button)))
        dialog.discover()
        self.backend.discover.assert_not_called()
        dialog.confirm.setChecked(True)
        dialog.flash()
        self.wait_idle(dialog)
        self.assertEqual(context["guard"].call_count, 2)
        self.assertEqual(self.flash.call_args.kwargs["endpoint"], context["endpoint"])
        self.assertFalse(dialog.discover_button.isEnabled())

    def test_remote_disconnect_during_download_prevents_flash(self):
        dialog = self.make_dialog()
        cancelled = threading.Event()
        context = self.remote_context(active=lambda: not cancelled.is_set())
        dialog.bind_remote_endpoint(context)
        def download(*_args):
            cancelled.set()
            return Path(self.temp) / "verified.fw.sig"
        self.download.side_effect = download
        dialog.confirm.setChecked(True)
        dialog.flash()
        self.wait_idle(dialog)
        self.flash.assert_not_called()
        self.assertIn("session ended", dialog.last_error)
        self.assertFalse(dialog.flash_button.isEnabled())

    def test_remote_rebinding_before_flash_prevents_dispatch(self):
        dialog = self.make_dialog()
        context = self.remote_context(guard=Mock(side_effect=[True, RuntimeError("USB instance changed")]))
        dialog.bind_remote_endpoint(context)
        dialog.confirm.setChecked(True)
        dialog.flash()
        self.wait_idle(dialog)
        self.download.assert_called_once()
        self.flash.assert_not_called()
        self.assertIn("USB instance changed", dialog.last_error)

    def test_unresolved_remote_target_clears_local_prefill_and_stays_disabled(self):
        dialog = self.make_dialog()
        self.select_endpoint(dialog)
        context = {**self.remote_context(), "endpoint": None}
        dialog.bind_remote_endpoint(context)
        self.assertIsNone(dialog.endpoint_picker.currentData())
        dialog.confirm.setChecked(True)
        dialog.flash()
        self.download.assert_not_called()
        self.flash.assert_not_called()
        self.assertFalse(dialog.discover_button.isEnabled())

    def test_local_picker_adds_row_and_only_flash_click_starts_it(self):
        widget = self.make_panel()
        record = panel.LocalFirmware(Path(self.temp) / "chosen.bin", widget.profile_id, "WA140",
                                     "1.0", 2, 3, hashlib.sha256(b"abc").hexdigest())
        with patch.object(panel.QFileDialog, "getOpenFileName", return_value=("chosen.bin", "")), \
             patch.object(panel, "inspect_local_firmware", return_value=record) as inspect, \
             patch.object(widget, "flash") as review:
            widget.local_button.click()
            self.wait_idle(widget)
            inspect.assert_called_once_with("chosen.bin", widget.profile_id)
            review.assert_not_called()
            added, download, button = widget.row_buttons[0]
            self.assertEqual(added, record)
            self.assertTrue(download.isEnabled())
            button.click()
            review.assert_called_once_with(record)
        self.download.assert_not_called()
        self.flash.assert_not_called()

    def test_connected_flash_uses_compact_dialog_percent_and_done(self):
        host = QWidget()
        self.addCleanup(host.deleteLater)
        endpoint, = self.backend.discover.return_value
        host.detected = {"profile_id": "mini-4-pro", "endpoint": endpoint}
        dialog = self.make_dialog(host)
        self.assertFalse(dialog.inputs.isVisible())
        self.assertFalse(dialog.log_view.isVisible())
        self.assertTrue(dialog.flash_button.isEnabled())
        observations = []
        def update(*args, **kwargs):
            self.assertTrue(kwargs["require_arb_check"])
            kwargs["progress"](42, "transfer")
            self.release.wait(3)
            return {"result": {"ok": True, "installation_completed": True}}
        self.flash.side_effect = update
        dialog.progress.valueChanged.connect(observations.append)
        dialog.flash_button.click()
        deadline = time.monotonic() + 2
        while 42 not in observations and time.monotonic() < deadline:
            self.app.processEvents()
            time.sleep(.005)
        self.assertEqual(dialog.progress.text(), "42%")
        self.assertFalse(dialog.close_button.isEnabled())
        self.release.set()
        self.wait_idle(dialog)
        self.assertEqual(dialog.progress.text(), "100%")
        self.assertEqual(dialog.close_button.text(), "Done")
        dialog.close_button.click()
        self.assertFalse(dialog.isVisible())
        self.assertEqual(dialog.result(), dialog.DialogCode.Accepted)

    def test_model_isolation_arb_order_and_two_real_buttons_per_row(self):
        records = [self.record(arb=10, version="1.10"), self.record(arb=2, version="1.10"),
                   self.record(arb=2, version="1.2"), self.record(profile="air-2s", model="WM232")]
        widget = self.make_panel(records)
        self.assertEqual([widget.arb_picker.itemData(i) for i in range(widget.arb_picker.count())], [None, 2, 10])
        self.assertEqual([(r.arb, r.version) for r, _, _ in widget.row_buttons], [(2, "1.2"), (2, "1.10"), (10, "1.10")])
        self.assertTrue(all(d.text() == "Download" and f.text() == "Flash" for _, d, f in widget.row_buttons))
        widget.arb_picker.setCurrentIndex(widget.arb_picker.findData(10))
        self.assertEqual(len(widget.row_buttons), 1)
        self.assertEqual(widget.row_buttons[0][0].arb, 10)

    def test_refresh_requires_click_and_filters_remote_catalog(self):
        widget = self.make_panel()
        self.fetch.return_value = (self.record(), self.record(profile="air-2s", model="WM232"))
        widget.refresh_button.click()
        self.wait_idle(widget)
        self.fetch.assert_called_once_with(model="WA140", timeout=60)
        self.assertEqual(widget.tree.topLevelItemCount(), 1)
        self.assertEqual(widget.row_buttons[0][0].model_code, "WA140")

    def test_category_column_and_filter_preserve_unknown_arb_without_enabling_flash(self):
        from dataclasses import replace
        from drone_service.calibration_firmware import DRIVE_SERVICE
        widget = self.make_panel()
        cal = self.record()
        standard = replace(cal, id="regular", purpose="system_firmware", arb=None, model_arb_basis="unavailable",
                           filename="standard.bin", download_url=DRIVE_SERVICE+"?model=WA140&file=regular00001")
        widget._operation = "refresh"
        widget._completed((standard, cal))
        self.assertEqual(widget.tree.topLevelItem(0).text(2), "Gimbal calibration")
        widget.category_picker.setCurrentIndex(widget.category_picker.findData("system_firmware"))
        self.assertEqual(widget.tree.topLevelItemCount(), 1)
        self.assertEqual(widget.tree.topLevelItem(0).text(3), "Unknown")
        _, download, flash = widget.row_buttons[0]
        self.assertTrue(download.isEnabled())
        self.assertFalse(flash.isEnabled())

    def test_drive_flash_download_then_upload_share_one_progress_bar(self):
        from dataclasses import replace
        from drone_service.calibration_firmware import DRIVE_SERVICE
        host = QWidget()
        self.addCleanup(host.deleteLater)
        endpoint, = self.backend.discover.return_value
        host.detected = {"profile_id": "mini-4-pro", "endpoint": endpoint}
        record = replace(self.record(), download_url=DRIVE_SERVICE + "?model=WA140&file=drivefile001")
        dialog = panel.FlashDialog(record, {}, host)
        self.widgets.append(dialog)
        dialog.show()
        def download(_record, target, *, progress):
            for percent in (0, 50, 100):
                progress(percent)
            return target
        def install(*args, **kwargs):
            for percent in (0, 80, 99, 100):
                kwargs["progress"](percent, "aircraft")
            return {"result": {"ok": True, "installation_completed": True}}
        self.download.side_effect = download
        self.flash.side_effect = install
        values = []
        dialog.progress.valueChanged.connect(values.append)
        dialog.flash_button.click()
        self.wait_idle(dialog)
        self.assertEqual(sorted(values), values)
        self.assertIn(15, values)
        self.assertIn(86, values)
        self.assertEqual(values[-1], 100)
        self.assertEqual(dialog.close_button.text(), "Done")

    def test_download_click_passes_selected_record_and_explicit_destination(self):
        record = self.record()
        widget = self.make_panel([record])
        destination = str(Path(self.temp) / "selected.fw.sig")
        with patch.object(panel.QFileDialog, "getSaveFileName", return_value=(destination, "")):
            widget.row_buttons[0][1].click()
        self.wait_idle(widget)
        self.download.assert_called_once_with(record, destination)
        self.flash.assert_not_called()
        self.assertIn(panel.DEFAULT_WORDS["fw_downloaded"], widget.status.text())

    def test_panel_busy_signal_blocks_close_until_worker_finishes(self):
        widget = self.make_panel()
        states = []
        widget.busy_changed.connect(states.append)
        self.fetch.side_effect = lambda **_: self.release.wait(3) and ()
        widget.refresh_button.click()
        self.app.processEvents()
        self.assertTrue(widget.is_busy)
        widget.close()
        self.assertTrue(widget.isVisible())
        self.assertFalse(widget.refresh_button.isEnabled())
        self.release.set()
        self.wait_idle(widget)
        self.assertEqual(states, [True, False])

    def test_flash_dialog_has_no_startup_discovery_and_requires_exact_endpoint_and_consent(self):
        dialog = self.make_dialog()
        self.backend.discover.assert_not_called()
        dialog.flash()
        self.download.assert_not_called()
        self.select_endpoint(dialog)
        dialog.flash()
        self.download.assert_not_called()
        dialog.confirm.setChecked(True)
        dialog.flash_button.click()
        self.wait_idle(dialog)
        self.download.assert_called_once()
        self.assertEqual(self.flash.call_args.args[0], dialog.record)
        self.assertEqual(self.flash.call_args.kwargs["endpoint"].locator, "TEST-COM")
        self.assertIs(self.flash.call_args.kwargs["confirm_model_arb"], True)
        self.assertFalse(dialog.confirm.isChecked())
        self.assertTrue(dialog.last_result["result"]["ok"])

    def test_discovery_records_correlated_start_and_success_without_stale_firmware(self):
        dialog, journal = self.make_logged_dialog()
        journal.context = {"profile_id": "air-2s", "firmware_status": "read",
                           "firmware_version": "STALE-FIRMWARE"}
        self.assertFalse(journal.path.exists())
        endpoints = self.backend.discover.return_value
        observed_at_discovery = []

        def discover():
            observed_at_discovery.extend(self.events(journal))
            return endpoints

        self.backend.discover.side_effect = discover
        dialog.discover_button.click()
        self.wait_idle(dialog)
        start, finish = self.events(journal)
        self.assertEqual([entry["event"] for entry in observed_at_discovery], ["operation_started"])
        self.assertEqual([start["event"], finish["event"]], ["operation_started", "operation_finished"])
        self.assertEqual(start["operation_id"], finish["operation_id"])
        self.assertEqual(start["started_at"], finish["started_at"])
        self.assertEqual(finish["operation"], "firmware-devices")
        self.assertEqual(finish["status"], "success")
        self.assertEqual(finish["model_code"], "WA140")
        self.assertGreaterEqual(finish["duration_ms"], 0)
        self.assertIsNone(finish["firmware_version"])
        self.assertEqual(finish["firmware_status"], "unavailable")
        self.assertNotIn("TEST-COM", journal.path.read_text())
        self.assertNotIn("STALE-FIRMWARE", journal.path.read_text())
        self.assertIsNone(dialog.endpoint_picker.currentData())
        self.assertEqual(dialog.endpoint_picker.itemData(1), endpoints[0])
        self.backend.open.assert_not_called()
        self.download.assert_not_called()
        self.flash.assert_not_called()

    def test_discovery_failure_records_error_and_reaches_existing_error_display(self):
        dialog, journal = self.make_logged_dialog()
        self.backend.discover.side_effect = OSError("Enumeration failed; token=PRIVATE_TOKEN")
        dialog.discover_button.click()
        self.wait_idle(dialog)
        start, finish = self.events(journal)
        self.assertEqual(start["operation_id"], finish["operation_id"])
        self.assertEqual(finish["status"], "failed")
        self.assertEqual(finish["error"]["type"], "OSError")
        self.assertIn("Enumeration failed", finish["error"]["message"])
        self.assertNotIn("PRIVATE_TOKEN", journal.path.read_text())
        self.assertIn("Enumeration failed", dialog.last_error)
        self.assertEqual(dialog.endpoint_picker.count(), 1)
        self.assertFalse(dialog.flash_button.isEnabled())
        self.assertTrue(dialog.inputs.isEnabled())
        self.backend.open.assert_not_called()
        self.flash.assert_not_called()

    def test_empty_discovery_is_completed_search_without_device_success_claim(self):
        dialog, journal = self.make_logged_dialog()
        self.backend.discover.return_value = ()
        dialog.discover_button.click()
        self.wait_idle(dialog)
        finish = self.events(journal)[-1]
        self.assertEqual(finish["event"], "operation_finished")
        self.assertEqual(finish["operation"], "firmware-devices")
        self.assertEqual(finish["status"], "success")
        self.assertIsNone(finish["device_session_id"])
        self.assertIsNone(finish["firmware_version"])
        self.assertEqual(dialog.status.text(), panel.DEFAULT_WORDS["service_no_endpoints"])
        self.assertIsNone(dialog.endpoint_picker.currentData())
        self.backend.open.assert_not_called()

    def test_failed_download_never_invokes_flasher(self):
        dialog = self.make_dialog()
        self.select_endpoint(dialog)
        self.download.side_effect = ValueError("SHA256 mismatch")
        dialog.confirm.setChecked(True)
        dialog.flash_button.click()
        self.wait_idle(dialog)
        self.flash.assert_not_called()
        self.assertIn("SHA256 mismatch", dialog.last_error)
        self.assertEqual(dialog.status.text(), panel.DEFAULT_WORDS["fw_failed"])

    def test_connection_change_invalidates_confirmation_and_endpoint(self):
        dialog = self.make_dialog()
        self.select_endpoint(dialog)
        dialog.confirm.setChecked(True)
        dialog.kind_picker.setCurrentIndex(1)
        self.assertFalse(dialog.confirm.isChecked())
        self.assertIsNone(dialog.endpoint_picker.currentData())
        self.assertFalse(dialog.flash_button.isEnabled())

    def test_real_progress_and_failure_evidence_do_not_turn_into_success(self):
        dialog = self.make_dialog()
        self.select_endpoint(dialog)
        class Failure(RuntimeError):
            result = {"ok": False, "transfer_completed": True, "installation_completed": False}
        def update(*_args, **kwargs):
            kwargs["progress"](96, "Transferred; waiting for device final")
            kwargs["log"]("source evidence")
            raise Failure("Device final missing")
        self.flash.side_effect = update
        dialog.confirm.setChecked(True)
        dialog.flash_button.click()
        self.wait_idle(dialog)
        self.assertTrue(dialog.last_result["transfer_completed"])
        self.assertFalse(dialog.last_result["installation_completed"])
        self.assertEqual(dialog.progress.value(), 96)
        self.assertIn("source evidence", dialog.log_view.toPlainText())
        self.assertEqual(dialog.status.text(), panel.DEFAULT_WORDS["fw_failed"])

    def test_flash_busy_blocks_dialog_close_and_waits_for_cleanup(self):
        dialog = self.make_dialog()
        self.select_endpoint(dialog)
        self.flash.side_effect = lambda *_args, **_kwargs: (self.release.wait(3) and {"result": {"ok": True}})
        dialog.confirm.setChecked(True)
        dialog.flash_button.click()
        self.app.processEvents()
        dialog.reject()
        dialog.close()
        self.assertTrue(dialog.isVisible())
        self.assertTrue(dialog.runner.busy)
        self.release.set()
        self.wait_idle(dialog)
        self.assertFalse(dialog.runner.busy)

    def test_main_window_honors_embedded_panel_busy_lifecycle(self):
        main_spec = importlib.util.spec_from_file_location("firmware_main_integration", ROOT / "examples/reference-ui/main.py")
        main = importlib.util.module_from_spec(main_spec)
        main_spec.loader.exec_module(main)
        window = main.ReferenceWindow("en", auto_detect=False)
        from drone_service.device_selection import EndpointChoice
        endpoint = Endpoint("serial", "TEST-COM", "serial-location:synthetic")
        window._selected_endpoint = endpoint
        window.apply_detection({"status": "detected", "profile_id": "mini-4-pro", "model_code": "WA140",
                                "endpoint": endpoint,
                                "baudrate": 115200, "errors": []})
        try:
            window.select_module("firmware")
            window.show()
            self.app.processEvents()
            widget = window.firmware_panel
            import firmware_panel as embedded
            with patch.object(embedded, "fetch_catalog", side_effect=lambda **_: self.release.wait(3) and ()):
                widget.refresh_button.click()
                self.app.processEvents()
                self.assertTrue(window.firmware_busy)
                self.assertIsNone(window.model_picker)
                self.assertFalse(window.language_picker.isEnabled())
                self.assertFalse(window.service_button.isEnabled())
                state = (window.model_id, window.language, window.module_id)
                window.change_model(1)
                window.change_language(1)
                window.select_module("parameters")
                window.close()
                self.assertEqual((window.model_id, window.language, window.module_id), state)
                self.assertTrue(window.isVisible())
                self.release.set()
                self.wait_idle(widget)
                self.assertFalse(window.firmware_busy)
                self.assertTrue(window.language_picker.isEnabled())
        finally:
            self.release.set()
            if window.firmware_panel is not None:
                self.wait_idle(window.firmware_panel)
            window.close()
            window.deleteLater()
            self.app.processEvents()


if __name__ == "__main__":
    unittest.main()
