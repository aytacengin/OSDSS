"""Measurement interpretation and partial snapshots; no hardware or network."""
import csv
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from drone_service.battery_service import export_battery_csv, export_battery_report, read_battery, reset_battery_chip
from drone_service.battery_transport import BatteryCancelled, BatteryTransportError, CP2112Adapter, SBSReadError


class FakeReader:
    def __init__(self):
        self.words = {command: 100 for command in range(1, 0x1D)}
        self.words.update({3: 0, 0x1A: 0x31, 0x08: 2681, 0x09: 15432,
                           0x0A: 65536 - 1200, 0x0B: 65536 - 900, 0x0F: 3000,
                           0x10: 4500, 0x14: 50000, 0x15: 16800,
                           0x16: 0x00C0, 0x17: 251, 0x18: 5000,
                           0x1B: ((2024 - 1980) << 9) | (12 << 5) | 5,
                           0x1C: 45678, 0x3F: 4100, 0x3E: 4090, 0x3D: 4080, 0x3C: 4070})
        self.blocks = {0x20: b"ACME", 0x21: b"Test pack", 0x22: b"LION", 0x23: b"\x00\xff\x10"}
        self.errors = {}
        self.calls = []
        self.closed = False
        self.cleanup_pending = False

    def __enter__(self):
        return self

    def __exit__(self, *_):
        self.closed = True

    def read_word(self, command, **kwargs):
        self.calls.append(("word", command, kwargs.get("gauge_profile")))
        if command in self.errors:
            raise self.errors[command]
        return self.words[command]

    def read_block(self, command, **kwargs):
        self.calls.append(("block", command, None))
        if command in self.errors:
            raise self.errors[command]
        return self.blocks[command]


class BatteryServiceTests(unittest.TestCase):
    def setUp(self):
        self.adapter = CP2112Adapter(b"not-a-real-device", "Fake adapter")
        self.reader = FakeReader()
        self.open = patch("drone_service.battery_service.open_adapter", return_value=self.reader)
        self.opener = self.open.start()
        self.addCleanup(self.open.stop)

    def test_complete_standard_values_are_real_signed_and_preserve_raw(self):
        progress = []
        result = read_battery(self.adapter, on_progress=lambda *args: progress.append(args))
        self.assertTrue(result["ok"])
        self.assertEqual(result["status"], "success")
        values = result["measurements"]
        self.assertEqual(values["temperature"]["value"], -5.05)
        self.assertEqual(values["current"]["value"], -1200)
        self.assertEqual(values["current"]["raw"], 64336)
        self.assertEqual(values["charging_current"]["value"], 50000)
        self.assertEqual(values["remaining_capacity"]["unit"], "mAh")
        self.assertEqual(values["manufacture_date"]["value"], "2024-12-05")
        self.assertEqual(values["manufacturer_data"]["value"], "00ff10")
        self.assertEqual(result["raw_words"]["serial_number"], 45678)
        self.assertEqual(result["raw_blocks"]["manufacturer_name"], b"ACME".hex())
        self.assertEqual(result["cell_voltages_mv"], [])
        self.assertIsNone(result["firmware_version"])
        self.assertEqual(result["firmware_status"], "unavailable")
        self.assertFalse(result["hardware_verified"])
        self.assertEqual(result["battery_status_flags"], ["initialized", "discharging"])
        self.assertEqual(progress[-1][:2], (32, 32))
        self.assertTrue(self.reader.closed)
        self.assertNotIn(0x00, [call[1] for call in self.reader.calls])
        self.assertNotIn(0x3C, [call[1] for call in self.reader.calls])

    def test_capacity_mode_energy_and_scaling_are_not_assumed_mAh(self):
        self.reader.words[3] = 0x8000
        self.reader.words[0x1A] = 0x2131  # voltage x10, current/capacity x100
        self.reader.words[4] = 65535
        result = read_battery(self.adapter)
        values = result["measurements"]
        self.assertEqual(result["capacity_mode"], "energy")
        self.assertEqual(values["remaining_capacity"]["unit"], "10mWh")
        self.assertEqual(values["remaining_capacity"]["value"], 300000)
        self.assertEqual(values["current"]["value"], -120000)
        self.assertEqual(values["voltage"]["value"], 154320)
        self.assertEqual(values["at_rate"]["value"], -1000)
        self.assertEqual(values["at_rate"]["unit"], "10mW")
        self.assertEqual(values["charging_current"]["value"], 50000)
        self.assertEqual(values["charging_voltage"]["value"], 16800)

    def test_missing_mode_retains_raw_without_inventing_capacity_units(self):
        self.reader.errors[3] = SBSReadError("NACK")
        result = read_battery(self.adapter)
        self.assertEqual(result["status"], "partial")
        self.assertFalse(result["ok"])
        self.assertIsNone(result["capacity_mode"])
        measurement = result["measurements"]["remaining_capacity"]
        self.assertIsNone(measurement["unit"])
        self.assertEqual(measurement["raw"], 3000)
        self.assertIn("unit is unknown", measurement["note"])
        self.assertEqual(result["errors"][0]["field"], "battery_mode")

    def test_missing_scaling_retains_raw_instead_of_wrong_voltage(self):
        self.reader.errors[0x1A] = SBSReadError("NACK")
        result = read_battery(self.adapter)
        self.assertIsNone(result["measurements"]["voltage"]["value"])
        self.assertEqual(result["measurements"]["voltage"]["raw"], 15432)

    def test_unknown_time_and_invalid_date_are_not_real_zero_values(self):
        self.reader.words[0x11] = 0xFFFF
        self.reader.words[0x1B] = 0
        result = read_battery(self.adapter)
        self.assertIsNone(result["measurements"]["run_time_to_empty"]["value"])
        self.assertIsNone(result["measurements"]["manufacture_date"]["value"])
        self.assertEqual(result["raw_words"]["run_time_to_empty"], 65535)

    def test_explicit_cell_profiles_use_documented_reverse_register_order(self):
        for profile in ("bq40z50", "battery-killer-reference"):
            with self.subTest(profile=profile):
                self.reader.calls.clear()
                result = read_battery(self.adapter, gauge_profile=profile)
                self.assertEqual(result["cell_voltages_mv"], [4100, 4090, 4080, 4070])
                self.assertEqual([call[1] for call in self.reader.calls[-4:]], [0x3F, 0x3E, 0x3D, 0x3C])
                self.assertNotIn("aircraft_model", result)

    def test_one_missing_cell_is_none_and_does_not_invent_cell_count(self):
        self.reader.errors[0x3D] = SBSReadError("unsupported")
        result = read_battery(self.adapter, gauge_profile="bq40z50")
        self.assertEqual(result["cell_voltages_mv"], [4100, 4090, None, 4070])
        self.assertEqual(result["status"], "partial")
        self.assertFalse(result["ok"])
        self.assertNotIn("cell_count", result)

    def test_fatal_disconnect_stops_and_closes_with_partial_actual_values(self):
        self.reader.errors[9] = BatteryTransportError("unplugged")
        result = read_battery(self.adapter)
        self.assertEqual(result["status"], "partial")
        self.assertEqual(result["errors"][-1]["field"], "voltage")
        self.assertNotIn("voltage", result["measurements"])
        self.assertNotIn("current", result["measurements"])
        self.assertTrue(self.reader.closed)

    def test_all_completed_nacks_report_failed_not_empty_success(self):
        self.reader.errors = {command: SBSReadError("NACK") for command in (*range(1, 0x1D), *range(0x20, 0x24))}
        result = read_battery(self.adapter)
        self.assertEqual(result["status"], "failed")
        self.assertFalse(result["ok"])
        self.assertEqual(len(result["errors"]), 32)
        self.assertEqual(result["measurements"], {})

    def test_cancellation_preserves_partial_data_and_closes(self):
        result = read_battery(self.adapter, cancelled=lambda: len(self.reader.calls) >= 3)
        self.assertEqual(result["status"], "cancelled")
        self.assertTrue(result["cancelled"])
        self.assertFalse(result["ok"])
        self.assertEqual(len(result["measurements"]), 3)
        self.assertTrue(self.reader.closed)

    def test_cancel_before_open_and_during_native_read(self):
        result = read_battery(self.adapter, cancelled=lambda: True)
        self.opener.assert_not_called()
        self.assertEqual(result["status"], "cancelled")
        self.reader.errors[3] = BatteryCancelled("cancelled")
        result = read_battery(self.adapter)
        self.assertEqual(result["status"], "cancelled")
        self.assertEqual(result["errors"], [])
        self.assertTrue(self.reader.closed)

    def test_invalid_profile_or_open_failure_never_claims_snapshot(self):
        with self.assertRaises(ValueError):
            read_battery(self.adapter, gauge_profile="mini-3-pro")
        self.opener.assert_not_called()
        self.opener.side_effect = BatteryTransportError("not present")
        with self.assertRaisesRegex(BatteryTransportError, "not present"):
            read_battery(self.adapter)

    def test_progress_callback_exception_still_closes(self):
        def broken(*_):
            raise RuntimeError("callback failed")
        with self.assertRaisesRegex(RuntimeError, "callback failed"):
            read_battery(self.adapter, on_progress=broken)
        self.assertTrue(self.reader.closed)

    def test_report_has_actual_timestamp_raw_units_and_never_overwrites(self):
        result = read_battery(self.adapter)
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "battery.json"
            self.assertEqual(export_battery_report(result, path), path)
            saved = json.loads(path.read_text(encoding="utf-8"))
            self.assertEqual(saved, result)
            self.assertIn("+00:00", saved["observed_at"])
            before = path.read_bytes()
            with self.assertRaises(FileExistsError):
                export_battery_report(result, path)
            self.assertEqual(path.read_bytes(), before)
            with self.assertRaises(ValueError):
                export_battery_report({"operation": "other"}, Path(directory) / "invalid.json")
            self.assertFalse((Path(directory) / "invalid.json").exists())

    def test_analysis_is_a_reported_ratio_and_signed_power_without_health_label(self):
        result = read_battery(self.adapter)
        analysis = result["analysis"]
        self.assertEqual(analysis["capacity_ratio_percent"], 90.0)
        self.assertEqual(analysis["reported_power_w"], -18.5184)
        self.assertIsNone(analysis["reported_cell_spread_mv"])
        self.assertEqual(analysis["cell_register_count"], 0)
        self.assertNotIn("healthy", analysis)
        self.assertNotIn("safe", analysis)
        # A reported FCC above design is retained, not clamped to a health score.
        self.reader.words[0x10] = 6000
        result = read_battery(self.adapter)
        self.assertEqual(result["analysis"]["capacity_ratio_percent"], 120.0)

    def test_analysis_does_not_divide_by_zero_or_assume_unread_units(self):
        self.reader.words[0x18] = 0
        self.assertIsNone(read_battery(self.adapter)["analysis"]["capacity_ratio_percent"])
        self.reader.words[0x18] = 5000
        self.reader.errors[3] = SBSReadError("NACK")
        self.assertIsNone(read_battery(self.adapter)["analysis"]["capacity_ratio_percent"])
        self.reader.errors[0x1A] = SBSReadError("NACK")
        self.assertIsNone(read_battery(self.adapter)["analysis"]["reported_power_w"])

    def test_cell_spread_distinguishes_missing_and_inactive_registers(self):
        self.reader.words[0x3D] = 0
        self.reader.errors[0x3C] = SBSReadError("NACK")
        result = read_battery(self.adapter, gauge_profile="bq40z50")
        analysis = result["analysis"]
        self.assertEqual(result["cell_voltages_mv"], [4100, 4090, 0, None])
        self.assertEqual(analysis["reported_cell_spread_mv"], 10)
        self.assertEqual(analysis["valid_cell_count"], 2)
        self.assertEqual(analysis["inactive_cell_count"], 1)
        self.assertEqual(analysis["missing_cell_count"], 1)
        self.assertEqual(analysis["cell_register_count"], 4)
        self.reader.words[0x3E] = 0
        self.assertIsNone(read_battery(self.adapter, gauge_profile="bq40z50")["analysis"]["reported_cell_spread_mv"])

    def test_status_flags_decode_only_reported_bits_and_keep_error_code(self):
        self.reader.words[0x16] = 0xDBF7
        result = read_battery(self.adapter)
        self.assertEqual(result["battery_status_flags"], [
            "over_charged_alarm", "terminate_charge_alarm", "over_temperature_alarm",
            "terminate_discharge_alarm", "remaining_capacity_alarm", "remaining_time_alarm",
            "initialized", "discharging", "fully_charged", "fully_discharged",
        ])
        self.assertEqual(result["battery_status_error_code"], 7)
        self.reader.words[0x16] = 0
        self.assertEqual(read_battery(self.adapter)["battery_status_flags"], [])

    def test_csv_preserves_numbers_raw_units_and_defuses_formula_text(self):
        self.reader.blocks[0x20] = b" =HYPERLINK(\"x\")"
        result = read_battery(self.adapter)
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "battery.csv"
            self.assertEqual(export_battery_csv(result, path), path)
            with path.open(encoding="utf-8-sig", newline="") as handle:
                rows = {row["field"]: row for row in csv.DictReader(handle)}
            self.assertEqual(rows["current"]["value"], "-1200")
            self.assertEqual(rows["current"]["raw"], "64336")
            self.assertEqual(rows["current"]["unit"], "mA")
            self.assertEqual(rows["current"]["observed_at"], result["observed_at"])
            self.assertEqual(rows["manufacturer_name"]["value"], "' =HYPERLINK(\"x\")")
            self.assertEqual(rows["analysis.reported_power_w"]["unit"], "W")
            self.assertEqual(rows["firmware_version"]["value"], "")
            before = path.read_bytes()
            with self.assertRaises(FileExistsError):
                export_battery_csv(result, path)
            self.assertEqual(path.read_bytes(), before)


class FakeResetter(FakeReader):
    def __init__(self):
        super().__init__()
        self.close_error = False
        self.reset_result = {
            "status": "unverified", "reason_code": "request_completed",
            "request_sent": True, "transport_status": "completed", "reset_verified": False,
            "identity": {"reported_family": "bq40z50-R2", "device_type": 0x4500,
                         "identity_status": "matched_r2",
                         "firmware_version": "0x0211", "source": "https://www.ti.com/lit/ug/sluubk0b/sluubk0b.pdf",
                         "observed_at": "2026-12-06T00:00:00+00:00"},
            "post_reset_observation": {"status": "responsive"}, "errors": [],
            "cancelled": False, "observation_cancelled": False,
        }

    def reset_bq40z50_r2(self, **kwargs):
        self.calls.append(kwargs)
        return self.reset_result

    def __exit__(self, *_):
        self.closed = True
        if self.close_error:
            raise BatteryTransportError("Close failed")


class BatteryResetServiceTests(unittest.TestCase):
    def setUp(self):
        self.adapter = CP2112Adapter(b"private-selected-path", "local-adapter-label")
        self.transport = FakeResetter()
        self.patch = patch("drone_service.battery_service.open_adapter", return_value=self.transport)
        self.open = self.patch.start()
        self.addCleanup(self.patch.stop)

    def test_profile_and_explicit_confirmation_gate_before_any_io(self):
        for profile in ("sbs", "battery-killer-reference", "mini-3-pro"):
            result = reset_battery_chip(self.adapter, gauge_profile=profile, confirmed=True)
            self.assertEqual(result["reason_code"], "unsupported_profile")
            self.assertEqual(result["status"], "blocked")
        for confirmed in (False, 1, "yes", None):
            result = reset_battery_chip(self.adapter, confirmed=confirmed)
            self.assertEqual(result["reason_code"], "confirmation_required")
        self.open.assert_not_called()

    def test_cancel_before_open_is_definitely_unsent(self):
        result = reset_battery_chip(self.adapter, confirmed=True, cancelled=lambda: True)
        self.assertEqual(result["status"], "cancelled")
        self.assertIs(result["request_sent"], False)
        self.assertTrue(result["cancelled"])
        self.open.assert_not_called()

    def test_observed_firmware_context_and_single_dispatch_with_cleanup(self):
        result = reset_battery_chip(self.adapter, confirmed=True, timeout=3.0)
        self.open.assert_called_once_with(self.adapter, timeout=3.0, hid_module=None, cancelled=None)
        self.assertEqual(self.transport.calls, [{"confirmed": True, "cancelled": None}])
        self.assertEqual(result["operation"], "battery-reset")
        self.assertEqual(result["status"], "unverified")
        self.assertFalse(result["ok"])
        self.assertFalse(result["reset_verified"])
        self.assertEqual(result["device_context"]["model_code"], "0x4500")
        self.assertEqual(result["device_context"]["firmware_version"], "0x0211")
        self.assertEqual(result["device_context"]["firmware_observed_at"], self.transport.reset_result["identity"]["observed_at"])
        self.assertIsNone(result["device_context"]["profile_id"])
        context = json.dumps(result["device_context"])
        self.assertNotIn("private-selected-path", context)
        self.assertNotIn("local-adapter-label", context)
        self.assertTrue(self.transport.closed)
        json.dumps(result, allow_nan=False)

    def test_ambiguous_native_submission_is_preserved_not_cancelled_or_retried(self):
        self.transport.reset_result.update(status="unknown", reason_code="transport_error",
                                           request_sent=None, transport_status="unknown")
        result = reset_battery_chip(self.adapter, confirmed=True)
        self.assertIsNone(result["request_sent"])
        self.assertEqual(result["status"], "unknown")
        self.assertFalse(result["cancelled"])
        self.assertEqual(len(self.transport.calls), 1)

    def test_unsupported_raw_identity_is_not_valid_firmware_telemetry(self):
        self.transport.reset_result.update(status="blocked", reason_code="unsupported_firmware", request_sent=False)
        self.transport.reset_result["identity"].update(identity_status="unsupported_firmware",
                                                      reported_family=None, raw_firmware="45000106")
        result = reset_battery_chip(self.adapter, confirmed=True)
        self.assertEqual(result["device_context"], {"firmware_status": "unavailable"})
        self.assertEqual(result["identity"]["raw_firmware"], "45000106")

    def test_open_failure_has_no_invented_identity(self):
        self.open.side_effect = BatteryTransportError("USB absent")
        result = reset_battery_chip(self.adapter, confirmed=True)
        self.assertEqual(result["status"], "failed")
        self.assertEqual(result["device_context"], {})
        self.assertIs(result["request_sent"], False)
        self.assertIn("USB absent", result["errors"][0]["error"])

    def test_close_error_does_not_erase_request_or_observed_identity(self):
        self.transport.close_error = True
        result = reset_battery_chip(self.adapter, confirmed=True)
        self.assertIs(result["request_sent"], True)
        self.assertEqual(result["status"], "unverified")
        self.assertEqual(result["device_context"]["firmware_status"], "read")
        self.assertIn("Close failed", result["errors"][0]["error"])


if __name__ == "__main__":
    unittest.main()
