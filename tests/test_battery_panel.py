"""Real Qt worker/lifecycle tests with fake battery I/O; no USB or network."""
from contextlib import ExitStack
import csv
import copy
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
ROOT = Path(__file__).resolve().parents[1]
EXAMPLE = ROOT / "examples/reference-ui"
HAS_QT = importlib.util.find_spec("PySide6") is not None

if HAS_QT:
    from PySide6.QtCore import QCoreApplication, QEvent, QPoint, Qt
    from PySide6.QtGui import QImage, QColor
    from PySide6.QtWidgets import QApplication, QAbstractItemView, QLabel
    from drone_service.battery_transport import CP2112Adapter
    from drone_service.diagnostics import Journal
    spec = importlib.util.spec_from_file_location("osdss_battery_panel_test", EXAMPLE / "battery_panel.py")
    panel = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(panel)


def snapshot(status="success"):
    return {
        "schema_version": 1, "operation": "battery-read", "status": status,
        "ok": status == "success", "observed_at": "2026-12-06T12:00:00+00:00",
        "gauge_profile": "sbs", "adapter": {"label": "PRIVATE_ADAPTER", "vid": 4292, "pid": 60048},
        "measurements": {
            "voltage": {"value": 15432, "unit": "mV", "raw": 15432, "command": "0x09"},
            "current": {"value": -1200, "unit": "mA", "raw": 64336, "command": "0x0a"},
            "serial_number": {"value": 54321, "unit": None, "raw": 54321, "command": "0x1c"},
        },
        "firmware_version": None, "firmware_status": "unavailable", "errors": [],
        "raw_words": {"voltage": 15432, "serial_number": 54321}, "raw_blocks": {},
        "hardware_verified": False, "cell_voltages_mv": [],
        "analysis": {"capacity_ratio_percent": None, "reported_power_w": -18.5184,
                     "reported_cell_spread_mv": None, "valid_cell_count": 0,
                     "missing_cell_count": 0, "inactive_cell_count": 0, "cell_register_count": 0},
        "battery_status_flags": [], "battery_status_error_code": 0,
    }


@unittest.skipUnless(HAS_QT, "Install optional board-ui dependencies")
class BatteryPanelTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app = QApplication.instance() or QApplication([])

    def setUp(self):
        self.stack = ExitStack()
        self.directory = Path(self.stack.enter_context(tempfile.TemporaryDirectory()))
        self.root = self.directory / "pinouts"
        self.root.mkdir()
        self.png = self.root / "battery.png"
        image = QImage(64, 32, QImage.Format.Format_RGB32)
        image.fill(QColor("#147a70"))
        self.assertTrue(image.save(str(self.png), "PNG"))
        data = self.png.read_bytes()
        self.record = {"id": "fixture-pack", "model_label": "Fixture battery", "path": self.png.name,
                       "size_bytes": len(data), "sha256": hashlib.sha256(data).hexdigest()}
        (self.root / "cp2112-connection.svg").write_bytes((ROOT / "assets/battery-pinouts/cp2112-connection.svg").read_bytes())
        (self.root / "battery-specs.json").write_bytes((ROOT / "assets/battery-pinouts/battery-specs.json").read_bytes())
        self.write_manifest([self.record])
        self.adapters = (CP2112Adapter(b"FAKE-HID-PATH-ONE", "Adapter one"),
                         CP2112Adapter(b"FAKE-HID-PATH-TWO", "Adapter two"))
        self.discover = Mock(return_value=self.adapters)
        self.reader = Mock(side_effect=lambda *args, **kwargs: snapshot())
        self.resetter = Mock(return_value={"operation": "battery-reset", "status": "unverified",
                                          "request_sent": True, "reset_verified": False,
                                          "reason_code": "request_completed"})
        self.widgets = []
        self.release = threading.Event()
        self.real_discover = self.stack.enter_context(patch("drone_service.battery_transport.discover_adapters",
                                                          side_effect=AssertionError("Unexpected USB enumeration")))
        self.real_reader = self.stack.enter_context(patch("drone_service.battery_service.read_battery",
                                                         side_effect=AssertionError("Unexpected hardware read")))

    def tearDown(self):
        self.release.set()
        for widget in reversed(self.widgets):
            battery = widget if hasattr(widget, "busy") else getattr(widget, "battery_panel", None)
            if battery is not None:
                battery._cancel.set()
                self.wait_idle(battery)
            widget.close()
            widget.deleteLater()
        self.flush()
        QCoreApplication.sendPostedEvents(None, QEvent.Type.DeferredDelete)
        self.stack.close()

    def flush(self):
        self.app.processEvents()

    def wait_for(self, condition, timeout=4):
        deadline = time.monotonic() + timeout
        while not condition() and time.monotonic() < deadline:
            self.flush()
            time.sleep(0.003)
        self.flush()
        self.assertTrue(condition(), "Qt worker did not finish within the test deadline")

    def wait_idle(self, widget):
        self.wait_for(lambda: not widget.busy)
        self.assertIsNone(widget._thread)

    def write_manifest(self, records):
        (self.root / "manifest.json").write_text(json.dumps({"schema_version": 1, "files": records}), encoding="utf-8")

    def make_panel(self, **kwargs):
        widget = panel.BatteryPanel(kwargs.pop("words", {}), self.root, discover=self.discover, reader=self.reader,
                                    resetter=kwargs.pop("resetter", self.resetter), **kwargs)
        self.widgets.append(widget)
        widget.resize(1000, 600)
        widget.show()
        self.flush()
        return widget

    def select_adapter(self, widget):
        widget.discover_button.click()
        self.wait_idle(widget)
        self.assertIsNone(widget.adapter_picker.currentData())
        widget.adapter_picker.setCurrentIndex(1)
        self.assertEqual(widget.adapter_picker.currentData(), self.adapters[0])

    def read_once(self, widget):
        widget.read_button.click()
        self.wait_idle(widget)

    @staticmethod
    def table_rows(widget):
        return {widget.table.item(row, 0).data(Qt.ItemDataRole.UserRole):
                tuple(widget.table.item(row, column) for column in range(widget.table.columnCount()))
                for row in range(widget.table.rowCount())}

    def test_reset_needs_adapter_supported_profile_and_explicit_confirmation(self):
        widget = self.make_panel()
        self.assertTrue(widget.reset_button.isHidden())
        widget._start("reset", confirmed=True)
        self.select_adapter(widget)
        widget._start("reset", confirmed=True)
        self.resetter.assert_not_called()
        widget.profile_picker.setCurrentIndex(widget.profile_picker.findData("bq40z50"))
        self.assertTrue(widget.reset_button.isEnabled())
        widget._start("reset")
        self.resetter.assert_not_called()
        self.read_once(widget)
        previous = widget.result
        with patch.object(panel.QMessageBox, "question", return_value=panel.QMessageBox.StandardButton.No) as question:
            widget.reset_button.click()
        self.assertEqual(question.call_args.args[-1], panel.QMessageBox.StandardButton.No)
        self.resetter.assert_not_called()
        self.assertIs(widget.result, previous)
        self.assertFalse(widget.busy)

    def test_reset_runs_in_worker_once_and_does_not_export_old_read_as_new_result(self):
        widget = self.make_panel()
        self.select_adapter(widget)
        widget.profile_picker.setCurrentIndex(widget.profile_picker.findData("bq40z50"))
        self.read_once(widget)
        ui_thread = threading.get_ident()
        called = []
        receipt = copy.deepcopy(self.resetter.return_value)

        def reset(adapter, **kwargs):
            called.append((threading.get_ident(), adapter, kwargs))
            self.release.wait(3)
            return receipt

        self.resetter.side_effect = reset
        with patch.object(panel.QMessageBox, "question", return_value=panel.QMessageBox.StandardButton.Yes):
            widget.reset_button.click()
        self.wait_for(lambda: bool(called))
        self.assertNotEqual(called[0][0], ui_thread)
        self.assertEqual(called[0][1], self.adapters[0])
        self.assertEqual(called[0][2]["gauge_profile"], "bq40z50")
        self.assertIs(called[0][2]["confirmed"], True)
        self.assertFalse(widget.read_button.isEnabled())
        self.assertFalse(widget.reset_button.isEnabled())
        self.assertFalse(widget.profile_picker.isEnabled())
        self.assertFalse(widget.export_button.isEnabled())
        self.assertFalse(widget.cancel_button.isEnabled())
        widget._start("reset", confirmed=True)
        self.release.set()
        self.wait_idle(widget)
        self.resetter.assert_called_once()
        self.assertIsNone(widget.result)
        self.assertEqual(widget.reset_result, receipt)
        self.assertEqual(widget.status.text(), widget.words["battery_reset_sent"])
        self.assertFalse(widget.export_button.isEnabled())
        self.assertFalse(widget.csv_button.isEnabled())
        self.assertEqual(len(widget.history), 1)

    def test_reset_outcomes_do_not_claim_success_for_sealed_unknown_or_failed_device(self):
        widget = self.make_panel()
        self.select_adapter(widget)
        widget.profile_picker.setCurrentIndex(widget.profile_picker.findData("bq40z50"))
        cases = (("blocked", False, "sealed", "locked"),
                 ("blocked", False, "access_unknown", "locked"),
                 ("blocked", False, "unsupported_firmware", "unsupported"),
                 ("failed", False, "transport_error", "failed"),
                 ("cancelled", False, "cancelled_before_request", "cancelled"),
                 ("unknown", None, "transport_error", "uncertain"),
                 ("unknown", True, "transport_error", "uncertain"))
        for status, sent, reason, text_key in cases:
            with self.subTest(status=status, sent=sent, reason=reason):
                self.resetter.return_value = {"operation": "battery-reset", "status": status,
                                             "request_sent": sent, "reason_code": reason}
                widget._start("reset", confirmed=True)
                self.wait_idle(widget)
                self.assertEqual(widget.status.text(), widget.words["battery_reset_" + text_key])
                self.assertIsNone(widget.result)
        self.assertEqual(self.resetter.call_count, len(cases))

    def test_unexpected_reset_exception_is_unknown_and_never_retried(self):
        widget = self.make_panel()
        self.select_adapter(widget)
        widget.profile_picker.setCurrentIndex(widget.profile_picker.findData("bq40z50"))
        self.resetter.side_effect = RuntimeError("connection lost at unknown stage")
        widget._start("reset", confirmed=True)
        self.wait_idle(widget)
        self.resetter.assert_called_once()
        self.assertEqual(widget.status.text(), widget.words["battery_reset_uncertain"])
        self.assertIsNone(widget.reset_result["request_sent"])
        self.assertFalse(widget.export_button.isEnabled())

    def test_reset_log_uses_observed_bms_firmware_and_unverified_outcome(self):
        journal = Journal(self.directory / "reset-journal")
        journal.context = {"profile_id": "air-2s", "firmware_version": "STALE_AIRCRAFT_FW"}
        self.resetter.return_value = {**self.resetter.return_value,
            "post_reset_observation": {"status": "unavailable", "error": "BMS post-read timed out"}, "device_context": {
            "model_name": "TI bq40z50", "model_code": "4500", "profile_id": None,
            "firmware_version": "observed-test-firmware", "firmware_status": "read",
            "firmware_source": "fixture-identity", "firmware_observed_at": "2026-12-06T12:00:00+00:00"}}
        widget = self.make_panel(journal=journal)
        self.select_adapter(widget)
        widget.profile_picker.setCurrentIndex(widget.profile_picker.findData("bq40z50"))
        widget._start("reset", confirmed=True)
        self.wait_idle(widget)
        raw = journal.path.read_text(encoding="utf-8")
        records = [json.loads(line) for line in raw.splitlines()]
        resets = [entry for entry in records if entry.get("operation") == "battery-reset"]
        self.assertEqual(len(resets), 2)
        self.assertEqual(resets[-1]["status"], "unverified")
        self.assertEqual(resets[-1]["firmware_version"], "observed-test-firmware")
        self.assertEqual(resets[-1]["model_name"], "TI bq40z50")
        self.assertIn("BMS post-read timed out", resets[-1]["error"]["message"])
        self.assertNotIn("STALE_AIRCRAFT_FW", raw)
        self.assertNotIn("FAKE-HID-PATH-ONE", raw)

    def test_reset_receipt_survives_language_rebuild_without_repeating_operation(self):
        widget = self.make_panel()
        self.select_adapter(widget)
        widget.profile_picker.setCurrentIndex(widget.profile_picker.findData("bq40z50"))
        widget._start("reset", confirmed=True)
        self.wait_idle(widget)
        state = widget.session_state()
        words = json.loads((EXAMPLE / "strings.json").read_text(encoding="utf-8"))["tr"]
        restored = self.make_panel(words=words)
        restored.restore_session(state)
        self.assertEqual(restored.status.text(), words["battery_reset_sent"])
        self.assertEqual(restored.reset_result, widget.reset_result)
        self.resetter.assert_called_once()
        self.assertFalse(restored.export_button.isEnabled())
        restored.profile_picker.setCurrentIndex(restored.profile_picker.findData("sbs"))
        self.assertIsNone(restored.reset_result)
        self.assertTrue(restored.reset_button.isHidden())
        self.assertEqual(restored.status.text(), words["battery_ready"])

    def test_reset_status_does_not_follow_selection_to_a_different_adapter(self):
        widget = self.make_panel()
        self.select_adapter(widget)
        widget.profile_picker.setCurrentIndex(widget.profile_picker.findData("bq40z50"))
        widget._start("reset", confirmed=True)
        self.wait_idle(widget)
        self.assertEqual(widget.status.text(), widget.words["battery_reset_sent"])
        widget.adapter_picker.setCurrentIndex(2)
        self.assertIsNone(widget.reset_result)
        self.assertEqual(widget.status.text(), widget.words["battery_ready"])
        widget.adapter_picker.setCurrentIndex(0)
        self.assertEqual(widget.status.text(), widget.words["battery_idle"])

    def test_opening_panel_is_offline_and_needs_explicit_adapter_selection(self):
        widget = self.make_panel()
        self.assertEqual(widget.adapter_picker.count(), 1)
        self.assertEqual(widget.profile_picker.currentData(), "sbs")
        self.assertIsNone(widget.result)
        self.assertFalse(widget.read_button.isEnabled())
        self.assertFalse(widget.cancel_button.isEnabled())
        self.assertFalse(widget.export_button.isEnabled())
        self.assertEqual(widget.table.editTriggers(), QAbstractItemView.EditTrigger.NoEditTriggers)
        widget._start("read")
        self.discover.assert_not_called()
        self.reader.assert_not_called()
        self.real_discover.assert_not_called()
        self.real_reader.assert_not_called()

    def test_discovery_runs_on_worker_thread_and_never_auto_selects_first_device(self):
        thread_ids = []
        self.discover.side_effect = lambda: thread_ids.append(threading.get_ident()) or self.adapters
        widget = self.make_panel()
        states = []
        widget.busy_changed.connect(states.append)
        widget.discover_button.click()
        self.wait_idle(widget)
        self.assertEqual(widget.adapter_picker.count(), 3)
        self.assertEqual(widget.adapter_picker.itemData(2), self.adapters[1])
        self.assertIsNone(widget.adapter_picker.currentData())
        self.assertFalse(widget.read_button.isEnabled())
        self.assertEqual(states, [True, False])
        self.assertNotEqual(thread_ids, [threading.get_ident()])
        self.reader.assert_not_called()

    def test_empty_and_failed_discovery_are_observable_and_not_success(self):
        widget = self.make_panel()
        self.discover.return_value = ()
        widget.discover_button.click()
        self.wait_idle(widget)
        self.assertEqual(widget.status.text(), widget.words["battery_no_adapters"])
        self.assertEqual(widget.adapter_picker.count(), 1)
        self.discover.side_effect = OSError("HID enumeration unavailable")
        widget.discover_button.click()
        self.wait_idle(widget)
        self.assertIn("HID enumeration unavailable", widget.status.text())
        self.assertIsNone(widget.result)
        self.assertFalse(widget.read_button.isEnabled())
        self.assertTrue(widget.discover_button.isEnabled())

    def test_discovery_journal_records_start_then_count_without_private_identity(self):
        journal = Journal(self.directory / "journal")
        journal.context = {"profile_id": "air-2s", "firmware_version": "STALE_AIRCRAFT_FW"}
        at_discovery = []

        def discover():
            at_discovery.extend(json.loads(line) for line in journal.path.read_text(encoding="utf-8").splitlines())
            return self.adapters

        self.discover.side_effect = discover
        widget = self.make_panel(journal=journal)
        widget.discover_button.click()
        self.wait_idle(widget)
        start, finish = [json.loads(line) for line in journal.path.read_text(encoding="utf-8").splitlines()]
        self.assertEqual([entry["event"] for entry in at_discovery], ["operation_started"])
        self.assertEqual(start["operation"], "battery-discover")
        self.assertEqual(start["operation_id"], finish["operation_id"])
        self.assertEqual(finish["status"], "success")
        self.assertEqual(finish["summary"].get("reason"), "adapters_found: 2")
        self.assertNotIn("count", finish["summary"])
        self.assertIsNone(finish["firmware_version"])
        self.assertIsNone(finish["model_code"])
        content = journal.path.read_text(encoding="utf-8")
        for private in ("FAKE-HID-PATH", "Adapter one", "Adapter two", "STALE_AIRCRAFT_FW"):
            self.assertNotIn(private, content)

    def test_discovery_error_is_logged_redacted_and_keeps_reader_idle(self):
        journal = Journal(self.directory / "journal")
        self.discover.side_effect = OSError("Enumeration failed; token=PRIVATE_TOKEN")
        widget = self.make_panel(journal=journal)
        widget.discover_button.click()
        self.wait_idle(widget)
        start, finish = [json.loads(line) for line in journal.path.read_text(encoding="utf-8").splitlines()]
        self.assertEqual(start["operation_id"], finish["operation_id"])
        self.assertEqual(finish["operation"], "battery-discover")
        self.assertEqual(finish["status"], "failed")
        self.assertEqual(finish["error"]["type"], "OSError")
        self.assertNotIn("PRIVATE_TOKEN", journal.path.read_text(encoding="utf-8"))
        self.assertIn("Enumeration failed", widget.status.text())
        self.reader.assert_not_called()

    def test_read_uses_exact_selection_and_profile_with_real_worker_locking(self):
        widget = self.make_panel()
        self.select_adapter(widget)
        widget.profile_picker.setCurrentIndex(widget.profile_picker.findData("bq40z50"))
        started = threading.Event()
        thread_ids = []

        def read(adapter, **kwargs):
            thread_ids.append(threading.get_ident())
            kwargs["on_progress"](1, 36, "voltage")
            started.set()
            self.release.wait(3)
            return snapshot()

        self.reader.side_effect = read
        widget.read_button.click()
        self.wait_for(started.is_set)
        self.assertTrue(widget.busy)
        for control in (widget.adapter_picker, widget.profile_picker, widget.read_button, widget.discover_button):
            self.assertFalse(control.isEnabled())
        self.assertTrue(widget.cancel_button.isEnabled())
        self.assertFalse(widget.export_button.isEnabled())
        widget._start("read")
        self.assertEqual(self.reader.call_count, 1)
        widget.close()
        self.assertTrue(widget.isVisible())
        self.release.set()
        self.wait_idle(widget)
        self.assertNotEqual(thread_ids, [threading.get_ident()])
        call = self.reader.call_args
        self.assertEqual(call.args, (self.adapters[0],))
        self.assertEqual(call.kwargs["gauge_profile"], "bq40z50")
        self.assertEqual(call.kwargs["timeout"], 2.0)
        self.assertTrue(callable(call.kwargs["cancelled"]))
        self.assertEqual(widget.status.text(), widget.words["battery_success"])
        self.assertTrue(widget.export_button.isEnabled())

    def test_partial_values_and_errors_remain_partial_and_firmware_unknown(self):
        result = snapshot("partial")
        del result["measurements"]["current"]
        result["errors"] = [{"field": "current", "error": "SMBus address NACK", "command": "0x0a"}]
        self.reader.side_effect = lambda *args, **kwargs: result
        widget = self.make_panel()
        self.select_adapter(widget)
        self.read_once(widget)
        self.assertIs(widget.result, result)
        self.assertEqual(widget.status.text(), widget.words["battery_partial"])
        rows = self.table_rows(widget)
        self.assertEqual(rows["voltage"][1].text(), "15432")
        self.assertEqual(rows["current"][1].text(), widget.words["battery_unknown"])
        self.assertIn("NACK", rows["current"][1].toolTip())
        self.assertEqual(rows["firmware"][1].text(), widget.words["battery_unknown"])
        self.assertFalse(widget.result["ok"])

    def test_metric_cards_show_actual_values_and_status_flags_without_health_claim(self):
        result = snapshot()
        result["analysis"].update(capacity_ratio_percent=120.5, reported_power_w=-18.5,
                                  reported_cell_spread_mv=17, valid_cell_count=2, cell_register_count=4)
        result["measurements"]["battery_status"] = {"value": 0x1040, "unit": "bitfield", "raw": 0x1040}
        result["battery_status_flags"] = ["over_temperature_alarm", "discharging"]
        self.reader.side_effect = lambda *args, **kwargs: result
        widget = self.make_panel()
        self.select_adapter(widget)
        self.read_once(widget)
        self.assertEqual(widget.metric_labels["capacity_ratio_percent"].text(), "120.5 %")
        self.assertEqual(widget.metric_labels["reported_power_w"].text(), "-18.5 W")
        self.assertEqual(widget.metric_labels["reported_cell_spread_mv"].text(), "17 mV")
        self.assertEqual(widget.metric_labels["capacity_ratio_percent"].toolTip(), widget.words["battery_capacity_note"])
        self.assertIn("2/4", widget.metric_labels["reported_cell_spread_mv"].toolTip())
        self.assertIn(widget.words["battery_flag_over_temperature_alarm"], widget.flags.text())
        self.assertIn(widget.words["battery_flag_discharging"], widget.flags.text())
        self.assertNotIn("healthy", widget.flags.text().lower())
        widget.profile_picker.setCurrentIndex(1)
        self.assertTrue(all(label.text() == "—" for label in widget.metric_labels.values()))
        self.assertEqual(widget.flags.text(), widget.words["battery_flags"] + ": —")

    def test_unknown_status_is_not_shown_as_no_flags_and_unknown_metrics_are_dashes(self):
        widget = self.make_panel()
        self.select_adapter(widget)
        self.read_once(widget)
        self.assertIn(widget.words["battery_unknown"], widget.flags.text())
        self.assertNotIn(widget.words["battery_no_flags"], widget.flags.text())
        self.assertEqual(widget.metric_labels["capacity_ratio_percent"].text(), "—")
        self.assertEqual(widget.metric_labels["reported_cell_spread_mv"].text(), "—")
        result = snapshot()
        result["measurements"]["battery_status"] = {"value": 0, "unit": "bitfield", "raw": 0}
        self.reader.side_effect = lambda *args, **kwargs: result
        self.read_once(widget)
        self.assertIn(widget.words["battery_no_flags"], widget.flags.text())

    def test_failed_second_read_does_not_leave_previous_result_exportable(self):
        widget = self.make_panel()
        self.select_adapter(widget)
        self.read_once(widget)
        self.assertIsNotNone(widget.result)
        self.reader.side_effect = OSError("Adapter disconnected")
        self.read_once(widget)
        self.assertIsNone(widget.result)
        self.assertEqual(widget.table.rowCount(), 0)
        self.assertFalse(widget.export_button.isEnabled())
        self.assertIn("Adapter disconnected", widget.status.text())

    def test_adapter_or_profile_change_invalidates_old_measurements(self):
        widget = self.make_panel()
        self.select_adapter(widget)
        self.read_once(widget)
        widget.adapter_picker.setCurrentIndex(2)
        self.assertIsNone(widget.result)
        self.assertEqual(widget.table.rowCount(), 0)
        self.assertFalse(widget.export_button.isEnabled())
        self.assertEqual(widget.history, [])
        self.assertEqual(widget.history_table.rowCount(), 0)
        self.read_once(widget)
        widget.profile_picker.setCurrentIndex(widget.profile_picker.findData("battery-killer-reference"))
        self.assertIsNone(widget.result)
        self.assertEqual(widget.table.rowCount(), 0)
        self.assertFalse(widget.export_button.isEnabled())
        self.assertEqual(widget.history, [])
        self.assertEqual(widget.history_table.rowCount(), 0)

    def test_new_read_clears_current_values_but_retains_session_history(self):
        widget = self.make_panel()
        self.select_adapter(widget)
        self.read_once(widget)
        self.assertEqual(len(widget.history), 1)
        first = list(widget.history[0])
        started = threading.Event()

        def reading(*args, **kwargs):
            started.set()
            self.release.wait(3)
            result = snapshot("partial")
            result["observed_at"] = "2026-12-06T12:01:00+00:00"
            result["measurements"]["voltage"]["value"] = 15500
            return result

        self.reader.side_effect = reading
        widget.read_button.click()
        self.wait_for(started.is_set)
        self.assertIsNone(widget.result)
        self.assertEqual(widget.table.rowCount(), 0)
        self.assertEqual(widget.history, [first])
        self.assertFalse(widget.csv_button.isEnabled())
        self.release.set()
        self.wait_idle(widget)
        self.assertEqual(len(widget.history), 2)
        self.assertEqual(widget.history[0], first)
        self.assertEqual(widget.history[1][0], "2026-12-06T12:01:00+00:00")
        self.assertEqual(widget.history[1][1], "15500 mV")
        self.assertEqual(widget.history[1][-1], widget.words["battery_partial"])
        widget.clear_history_button.click()
        self.assertEqual(widget.history, [])
        self.assertEqual(widget.history_table.rowCount(), 0)
        self.assertIsNotNone(widget.result)
        self.assertTrue(widget.csv_button.isEnabled())

    def test_history_keeps_latest_two_hundred_rows_and_failure_does_not_invent_reading(self):
        widget = self.make_panel()
        self.select_adapter(widget)
        for index in range(205):
            result = snapshot()
            result["observed_at"] = f"2026-12-06T12:00:00.{index:06d}+00:00"
            widget._append_history(result)
        self.assertEqual(len(widget.history), 200)
        self.assertEqual(widget.history_table.rowCount(), 200)
        self.assertEqual(widget.history[0][0], "2026-12-06T12:00:00.000005+00:00")
        self.assertEqual(widget.history[-1][0], "2026-12-06T12:00:00.000204+00:00")
        self.assertEqual(widget.history_table.item(199, 0).text(), widget.history[-1][0])
        self.reader.side_effect = OSError("Unplugged")
        self.read_once(widget)
        self.assertEqual(len(widget.history), 200)
        self.assertIsNone(widget.result)
        self.assertFalse(widget.csv_button.isEnabled())

    def test_cancel_is_forwarded_to_reader_and_finishes_without_thread_termination(self):
        started = threading.Event()

        def reading(adapter, **kwargs):
            started.set()
            while not kwargs["cancelled"]() and not self.release.wait(0.01):
                pass
            result = snapshot("cancelled")
            result["cancelled"] = True
            return result

        self.reader.side_effect = reading
        widget = self.make_panel()
        self.select_adapter(widget)
        widget.read_button.click()
        self.wait_for(started.is_set)
        widget.cancel_button.click()
        self.wait_idle(widget)
        self.assertEqual(widget.result["status"], "cancelled")
        self.assertEqual(widget.status.text(), widget.words["battery_cancelled"])
        self.assertFalse(widget.result["ok"])
        self.assertFalse(widget.cancel_button.isEnabled())

    def test_read_logs_outcome_counts_without_adapter_serial_or_raw_measurements(self):
        journal = Journal(self.directory / "journal")
        journal.context = {"profile_id": "air-2s", "firmware_version": "STALE_AIRCRAFT_FW"}
        widget = self.make_panel(journal=journal)
        self.select_adapter(widget)
        self.reader.side_effect = lambda *args, **kwargs: snapshot("partial")
        self.read_once(widget)
        entries = [json.loads(line) for line in journal.path.read_text(encoding="utf-8").splitlines()]
        entries = [entry for entry in entries if entry["operation"] == "battery-read"]
        self.assertEqual(len(entries), 2)
        self.assertEqual(entries[0]["operation_id"], entries[1]["operation_id"])
        self.assertEqual(entries[1]["status"], "unverified")
        self.assertEqual(entries[1]["summary"].get("reason"), "measurements_read: 3")
        content = journal.path.read_text(encoding="utf-8")
        for private in ("PRIVATE_ADAPTER", "FAKE-HID-PATH", "54321", "15432", "64336", "STALE_AIRCRAFT_FW"):
            self.assertNotIn(private, content)

    def test_reader_exception_logs_failure_and_restores_controls(self):
        journal = Journal(self.directory / "journal")
        widget = self.make_panel(journal=journal)
        self.select_adapter(widget)
        self.reader.side_effect = OSError("Battery transport unplugged; token=PRIVATE_TOKEN")
        self.read_once(widget)
        entries = [json.loads(line) for line in journal.path.read_text(encoding="utf-8").splitlines()]
        entries = [entry for entry in entries if entry["operation"] == "battery-read"]
        self.assertEqual(entries[0]["operation_id"], entries[1]["operation_id"])
        self.assertEqual(entries[1]["status"], "failed")
        self.assertEqual(entries[1]["error"]["type"], "OSError")
        self.assertNotIn("PRIVATE_TOKEN", journal.path.read_text(encoding="utf-8"))
        self.assertIn("unplugged", widget.status.text())
        self.assertIsNone(widget.result)
        self.assertTrue(widget.read_button.isEnabled())
        self.assertFalse(widget.export_button.isEnabled())

    def test_pinout_selection_checks_bytes_and_rejects_changed_image(self):
        widget = self.make_panel()
        self.assertEqual(widget.pinout_view.scene().items(), [])
        widget.pinout_picker.setCurrentIndex(1)
        self.assertEqual(len(widget.pinout_view.scene().items()), 1)
        self.assertEqual(widget.pinout_view.scene().itemsBoundingRect().width(), 64)
        widget.pinout_picker.setCurrentIndex(0)
        self.assertEqual(widget.pinout_view.scene().items(), [])
        data = self.png.read_bytes()
        self.png.write_bytes(data[:-1] + bytes((data[-1] ^ 1,)))
        widget.pinout_picker.setCurrentIndex(1)
        self.assertEqual(widget.pinout_view.scene().items(), [])
        self.assertIn("integrity", widget.pinout_note.text())
        self.discover.assert_not_called()
        self.reader.assert_not_called()

    def test_pinout_catalog_rejects_escape_duplicate_and_oversized_records(self):
        bad_records = [dict(self.record, path="../outside.png"),
                       dict(self.record, path="not-a-png.exe"),
                       dict(self.record, size_bytes=8 * 1024 * 1024 + 1)]
        for record in bad_records:
            with self.subTest(record=record):
                self.write_manifest([record])
                with self.assertRaises(ValueError):
                    panel.read_pinout_catalog(self.root)
        self.write_manifest([self.record, self.record])
        with self.assertRaisesRegex(ValueError, "identity"):
            panel.read_pinout_catalog(self.root)

    def test_bundled_five_pinouts_match_manifest_and_decode(self):
        root = ROOT / "assets/battery-pinouts"
        records = panel.read_pinout_catalog(root)
        self.assertEqual(len(records), 5)
        for record in records:
            with self.subTest(record=record["id"]):
                data = (root / record["path"]).read_bytes()
                self.assertEqual(len(data), record["size_bytes"])
                self.assertEqual(hashlib.sha256(data).hexdigest(), record["sha256"])
                image = QImage.fromData(data, "PNG")
                self.assertFalse(image.isNull())
                self.assertEqual((image.width(), image.height()), (record["width"], record["height"]))

    def test_json_save_uses_explicit_path_and_preserves_existing_file(self):
        widget = self.make_panel()
        self.select_adapter(widget)
        self.read_once(widget)
        destination = self.directory / "report.json"
        with patch.object(panel.QFileDialog, "getSaveFileName", return_value=(str(destination), "")):
            widget.export_button.click()
            self.assertEqual(json.loads(destination.read_text(encoding="utf-8")), widget.result)
            original = destination.read_bytes()
            widget.save_report()
        self.assertEqual(destination.read_bytes(), original)
        self.assertIn(widget.words["battery_error"], widget.status.text())

    def test_csv_button_exports_current_actual_values_with_formula_text_escaped(self):
        result = snapshot()
        result["measurements"]["manufacturer_name"] = {"value": "=1+1", "unit": None, "raw": "3d312b31"}
        self.reader.side_effect = lambda *args, **kwargs: result
        widget = self.make_panel()
        self.select_adapter(widget)
        self.read_once(widget)
        destination = self.directory / "report.csv"
        with patch.object(panel.QFileDialog, "getSaveFileName", return_value=(str(destination), "")) as picker:
            widget.csv_button.click()
            self.assertEqual(picker.call_args.args[-1], "CSV (*.csv)")
            with destination.open(encoding="utf-8-sig", newline="") as handle:
                rows = {row["field"]: row for row in csv.DictReader(handle)}
            self.assertEqual(rows["current"]["value"], "-1200")
            self.assertEqual(rows["current"]["raw"], "64336")
            self.assertEqual(rows["manufacturer_name"]["value"], "'=1+1")
            self.assertEqual(rows["voltage"]["observed_at"], result["observed_at"])
            original = destination.read_bytes()
            widget.csv_button.click()
        self.assertEqual(destination.read_bytes(), original)
        self.assertIn(widget.words["battery_error"], widget.status.text())

    def test_connection_svg_loads_offline_in_fourth_tab_and_fits_inside_view(self):
        widget = self.make_panel()
        self.assertEqual(widget.tabs.count(), 4)
        self.assertEqual(widget.tabs.tabText(3), widget.words["battery_connection_guide"])
        widget.tabs.setCurrentIndex(3)
        self.flush()
        self.assertEqual(len(widget.connection_view.scene().items()), 1)
        item = widget.connection_view.scene().items()[0]
        self.assertTrue(item.renderer().isValid())
        self.assertEqual((item.boundingRect().width(), item.boundingRect().height()), (1280, 440))
        widget.connection_fit_button.click()
        self.flush()
        bounds = widget.connection_view.mapFromScene(item.sceneBoundingRect()).boundingRect()
        self.assertLessEqual(bounds.width(), widget.connection_view.viewport().width())
        self.assertLessEqual(bounds.height(), widget.connection_view.viewport().height())
        self.discover.assert_not_called()
        self.reader.assert_not_called()

    def test_all_twelve_ui_languages_cover_battery_labels_and_stable_field_names(self):
        strings = json.loads((EXAMPLE / "strings.json").read_text(encoding="utf-8"))
        self.assertEqual(len(strings), 12)
        for language, words in strings.items():
            with self.subTest(language=language):
                self.assertTrue(set(panel.DEFAULT_WORDS) <= words.keys(), sorted(set(panel.DEFAULT_WORDS) - words.keys()))
                self.assertTrue(all(isinstance(words[key], str) and words[key].strip() for key in panel.DEFAULT_WORDS))
                self.assertIn("{done}", words["battery_reading"])
                self.assertIn("{total}", words["battery_reading"])
                self.assertIn("{valid}", words["battery_cell_count"])
                self.assertIn("{total}", words["battery_cell_count"])

    def test_bundled_voltage_catalog_has_eight_distinct_variants_and_no_supply_setpoints(self):
        records = panel.read_battery_specs(ROOT / "assets/battery-pinouts")
        self.assertEqual(len(records), 8)
        self.assertEqual(len({record["id"] for record in records}), 8)
        for record in records:
            with self.subTest(variant=record["id"]):
                self.assertIsNone(record["external_supply_v"])
                self.assertGreater(record["nominal_v"], 0)
                self.assertGreaterEqual(record["max_charge_v"], record["nominal_v"])
                self.assertTrue(record["source_url"].startswith("https://"))
        variants = {record["id"]: record for record in records}
        self.assertNotEqual(variants["mavic-mini-1100"]["nominal_v"], variants["mavic-mini-2400"]["nominal_v"])
        self.assertIn("8.7", variants["mini-2-bwx161"]["source_note"])
        self.assertIn("8.8", variants["mini-2-bwx161"]["source_note"])

    def test_voltage_catalog_rejects_unverified_supply_settings_invalid_numbers_and_untrusted_urls(self):
        original = panel.read_battery_specs(self.root)[0]
        changes = ({"external_supply_v": 12}, {"nominal_v": -1}, {"nominal_v": True},
                   {"nominal_v": float("nan")}, {"max_charge_v": float("inf")},
                   {"max_charge_v": 1}, {"source_url": "http://www.dji.com/specs"},
                   {"source_url": "https://untrusted.example/specs"})
        path = self.root / "battery-specs.json"
        for change in changes:
            with self.subTest(change=change):
                path.write_text(json.dumps({"schema_version": 1, "batteries": [{**original, **change}]}), encoding="utf-8")
                with self.assertRaises(ValueError):
                    panel.read_battery_specs(self.root)
        path.write_text(json.dumps({"schema_version": 1, "batteries": [original, original]}), encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "identity"):
            panel.read_battery_specs(self.root)

    def test_variant_selection_is_offline_and_never_presents_charge_limit_as_supply_setting(self):
        widget = self.make_panel()
        self.assertEqual(widget.spec_picker.count(), 9)
        self.assertIsNone(widget.spec_picker.currentData())
        self.assertEqual(widget.spec_details.text(), "")
        widget.spec_picker.setCurrentIndex(1)
        record = widget.spec_picker.currentData()
        details = widget.spec_details.text()
        self.assertIn(f"{widget.words['battery_nominal_voltage']}: {record['nominal_v']:g} V", details)
        self.assertIn(f"{widget.words['battery_charge_limit']}: {record['max_charge_v']:g} V", details)
        supply_line = next(line for line in details.splitlines() if line.startswith(widget.words["battery_supply_setting"] + ":"))
        self.assertEqual(supply_line, widget.words["battery_supply_setting"] + ": " + widget.words["battery_supply_unverified"])
        self.assertIn(record["source_url"], widget.spec_source.text())
        self.assertTrue(widget.spec_source.openExternalLinks())
        self.assertEqual(widget.profile_picker.currentData(), "sbs")
        self.assertIsNone(widget.adapter_picker.currentData())
        self.assertIsNone(widget.result)
        self.discover.assert_not_called()
        self.reader.assert_not_called()
        self.real_discover.assert_not_called()
        self.real_reader.assert_not_called()

    def test_mini_two_source_disagreement_is_visible_and_placeholder_clears_details(self):
        widget = self.make_panel()
        index = next(index for index in range(1, widget.spec_picker.count())
                     if widget.spec_picker.itemData(index)["id"] == "mini-2-bwx161")
        widget.spec_picker.setCurrentIndex(index)
        self.assertIn(widget.words["battery_spec_conflict"], widget.spec_details.text())
        self.assertIn("8.7", widget.spec_details.text())
        self.assertIn("8.8", widget.spec_details.text())
        widget.spec_picker.setCurrentIndex(0)
        self.assertEqual(widget.spec_details.text(), "")
        self.assertEqual(widget.spec_source.text(), "")

    def test_session_restore_preserves_selection_and_raw_history_in_new_language_without_io(self):
        strings = json.loads((EXAMPLE / "strings.json").read_text(encoding="utf-8"))
        first = self.make_panel(words=strings["en"])
        self.select_adapter(first)
        first.profile_picker.setCurrentIndex(first.profile_picker.findData("battery-killer-reference"))
        self.reader.side_effect = lambda *args, **kwargs: snapshot("partial")
        self.read_once(first)
        first.pinout_picker.setCurrentIndex(1)
        first.spec_picker.setCurrentIndex(1)
        first.tabs.setCurrentIndex(3)
        state = first.session_state()
        self.discover.reset_mock()
        self.reader.reset_mock()
        second = self.make_panel(words=strings["tr"])
        second.restore_session(state)
        self.flush()
        self.assertEqual(second.adapter_picker.currentData(), self.adapters[0])
        self.assertEqual(second.profile_picker.currentData(), "battery-killer-reference")
        self.assertEqual(second.result, first.result)
        self.assertEqual(second._history_records, first._history_records)
        self.assertEqual(second.history[-1][-1], strings["tr"]["battery_partial"])
        self.assertNotEqual(second.history[-1][-1], first.history[-1][-1])
        self.assertEqual(self.table_rows(second)["voltage"][0].text(), strings["tr"]["battery_field_voltage"])
        self.assertEqual(second.pinout_picker.currentData()["id"], self.record["id"])
        self.assertEqual(second.spec_picker.currentData()["id"], first.spec_picker.currentData()["id"])
        self.assertEqual(second.tabs.currentIndex(), 3)
        self.assertTrue(second.export_button.isEnabled())
        self.assertTrue(second.read_button.isEnabled())
        self.discover.assert_not_called()
        self.reader.assert_not_called()
        self.real_discover.assert_not_called()
        self.real_reader.assert_not_called()
        # Snapshot mutation or subsequent UI edits cannot mutate the old panel.
        state["result"]["measurements"]["voltage"]["value"] = 1
        state["history_records"][0]["measurements"]["voltage"]["value"] = 2
        self.assertEqual(first.result["measurements"]["voltage"]["value"], 15432)
        self.assertEqual(second.result["measurements"]["voltage"]["value"], 15432)
        second.profile_picker.setCurrentIndex(0)
        self.assertEqual(second._history_records, [])
        self.assertEqual(second.history, [])
        self.assertIsNone(second.result)

    def test_raw_history_restore_is_bounded_and_clear_removes_saved_rows(self):
        widget = self.make_panel()
        state = widget.session_state()
        state["history_records"] = []
        for index in range(205):
            result = snapshot()
            result["observed_at"] = f"2026-12-06T12:00:00.{index:06d}+00:00"
            state["history_records"].append(result)
        widget.restore_session(state)
        self.assertEqual(len(widget.history), 200)
        self.assertEqual(len(widget._history_records), 200)
        self.assertEqual(widget.history[0][0], "2026-12-06T12:00:00.000005+00:00")
        self.assertEqual(len(widget.session_state()["history_records"]), 200)
        widget.clear_history_button.click()
        self.assertEqual(widget.session_state()["history_records"], [])

    def test_busy_session_cannot_be_rebuilt_or_restored_and_no_selection_is_invented(self):
        widget = self.make_panel()
        state = widget.session_state()
        self.assertIsNone(state["selected_adapter_path"])
        widget.restore_session(state)
        self.assertIsNone(widget.adapter_picker.currentData())
        self.assertFalse(widget.read_button.isEnabled())
        widget.busy = True
        try:
            with self.assertRaisesRegex(RuntimeError, "active"):
                widget.session_state()
            with self.assertRaisesRegex(RuntimeError, "operation"):
                widget.restore_session(state)
        finally:
            widget.busy = False

    def test_main_twelve_languages_fit_small_window_and_preserve_battery_session_on_rebuild(self):
        main_spec = importlib.util.spec_from_file_location("osdss_battery_layout_test", EXAMPLE / "main.py")
        main = importlib.util.module_from_spec(main_spec)
        main_spec.loader.exec_module(main)
        window = main.ReferenceWindow("en", auto_detect=False)
        self.widgets.append(window)
        window.resize(1100, 700)
        window.show()
        window.select_module("battery")
        self.flush()
        battery = window.battery_panel
        battery._discover, battery._reader = self.discover, self.reader
        self.select_adapter(battery)
        self.reader.side_effect = lambda *args, **kwargs: snapshot("partial")
        self.read_once(battery)
        expected = copy.deepcopy(battery.result)
        window.select_module("parameters")
        window.select_module("battery")
        self.flush()
        self.assertEqual(window.battery_panel.result, expected)
        self.assertEqual(len(window.battery_panel.history), 1)
        self.discover.reset_mock()
        self.reader.reset_mock()
        for language in main.LANGUAGES:
            with self.subTest(language=language):
                window.language_picker.setCurrentIndex(window.language_picker.findData(language))
                self.flush()
                window.resize(1100, 700)
                self.flush()
                battery = window.battery_panel
                self.assertIsNone(window.workspace_scroll)
                self.assertEqual(window.width(), 1100)
                self.assertEqual(window.height(), 700)
                self.assertEqual(battery.result, expected)
                self.assertEqual(battery.history[0][-1], main.STRINGS[language]["battery_partial"])
                self.assertEqual(battery.adapter_picker.currentData(), self.adapters[0])
                panel_bottom = battery.mapTo(window, QPoint(0, battery.height())).y()
                status_bottom = battery.status.mapTo(window, QPoint(0, battery.status.height())).y()
                footer = window.centralWidget().findChild(QLabel, "authorLink")
                self.assertIsNotNone(footer)
                footer_top = footer.mapTo(window, QPoint(0, 0)).y()
                self.assertLessEqual(status_bottom, panel_bottom)
                self.assertLessEqual(panel_bottom, footer_top)
                self.assertLessEqual(status_bottom, window.height())
                for control in (battery.read_button, battery.cancel_button, battery.export_button, battery.csv_button):
                    position = control.mapTo(window, QPoint(0, 0))
                    self.assertGreaterEqual(position.x(), 0)
                    self.assertLessEqual(position.x() + control.width(), window.width())
                self.assertLess(battery.read_button.geometry().top(), battery.csv_button.geometry().top())
                self.assertTrue(battery.tabs.tabBar().usesScrollButtons())
                self.assertGreaterEqual(battery.table.viewport().height(), 70)
                battery.tabs.setCurrentIndex(3)
                battery.spec_picker.setCurrentIndex(1)
                self.flush()
                self.assertEqual(battery.connection_view.height(), 180)
                scrollbar = battery.connection_scroll.verticalScrollBar()
                self.assertGreater(scrollbar.maximum(), 0)
                scrollbar.setValue(scrollbar.maximum())
                self.flush()
                bottom = battery.connection_fit_button.mapTo(battery.connection_scroll.viewport(), QPoint(0, 0)).y() + battery.connection_fit_button.height()
                self.assertLessEqual(bottom, battery.connection_scroll.viewport().height())
                battery.tabs.setCurrentIndex(0)
        self.discover.assert_not_called()
        self.reader.assert_not_called()
        self.real_discover.assert_not_called()
        self.real_reader.assert_not_called()

    def test_main_opens_real_battery_panel_without_aircraft_or_usb_probe(self):
        main_spec = importlib.util.spec_from_file_location("osdss_battery_main_test", EXAMPLE / "main.py")
        main = importlib.util.module_from_spec(main_spec)
        main_spec.loader.exec_module(main)
        detector = self.stack.enter_context(patch("drone_service.device_detection.detect_device",
                                                 side_effect=AssertionError("Unexpected aircraft probe")))
        window = main.ReferenceWindow("en", auto_detect=False)
        self.widgets.append(window)
        window.show()
        window.select_module("battery")
        self.flush()
        self.assertIsNotNone(window.battery_panel)
        self.assertEqual(window.module_id, "battery")
        self.assertIsNone(window.detected)
        self.assertFalse(window.battery_panel.read_button.isEnabled())
        self.assertEqual(window.battery_panel.pinout_picker.count(), 6)
        detector.assert_not_called()
        self.real_discover.assert_not_called()
        self.real_reader.assert_not_called()
        battery = window.battery_panel
        battery._discover = self.discover
        battery._reader = self.reader
        self.select_adapter(battery)
        started = threading.Event()

        def reading(*args, **kwargs):
            started.set()
            self.release.wait(3)
            return snapshot()

        self.reader.side_effect = reading
        battery.read_button.click()
        self.wait_for(started.is_set)
        self.assertTrue(window.firmware_busy)
        self.assertFalse(window.language_picker.isEnabled())
        self.assertTrue(all(not button.isEnabled() for button in window.nav_buttons.values()))
        window.select_module("parameters")
        self.assertEqual(window.module_id, "battery")
        window.close()
        self.assertTrue(window.isVisible())
        self.release.set()
        self.wait_idle(battery)
        self.assertFalse(window.firmware_busy)
        self.assertTrue(window.language_picker.isEnabled())


if __name__ == "__main__":
    unittest.main()
