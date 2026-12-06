"""Offline HID doubles only: these tests never import/open real hidapi devices."""
from collections import deque
import threading
import time
import unittest
from unittest.mock import patch

from drone_service.battery_transport import (
    BatteryCancelled, BatteryTimeout, BatteryTransportError, CP2112Adapter,
    CP2112_PID, CP2112_VID, SBSReadError, discover_adapters, open_adapter,
)


class FakeHIDDevice:
    def __init__(self):
        self.opened = None
        self.closed = 0
        self.part = 0x0C
        self.config = b""
        self.reports = deque()
        self.writes = []
        self.features = []
        self.words = {0x09: 12345, 0x3F: 4111}
        self.blocks = {0x20: b"ACME", 0x23: bytes(range(32))}
        self.blocks.update({0x21: b"Test pack", 0x22: b"LION"})
        self.pending = b""
        self.status = (2, 5)
        self.short_write = False
        self.short_count = None
        self.bad_part_report = False
        self.bad_config = False
        self.disconnect = False
        self.no_status = False
        self.chunks = 61
        self.block_gate = None
        self.block_started = threading.Event()

    def open_path(self, path):
        self.opened = path

    def get_feature_report(self, report_id, length):
        if report_id == 5:
            return [5, self.part] if self.bad_part_report else [5, self.part, 2]
        if self.bad_config:
            return bytes(length)
        return self.config

    def send_feature_report(self, data):
        self.features.append(bytes(data))
        self.config = bytes(data)
        return len(data)

    def write(self, data):
        self.writes.append(bytes(data))
        if self.disconnect:
            raise OSError("unplugged")
        if self.block_gate is not None:
            self.block_started.set()
            self.block_gate.wait(2)
        if self.short_write:
            return len(data) - 1
        if data[0] == 0x11:
            count, command = int.from_bytes(data[2:4], "big"), data[5]
            if command in self.blocks:
                content = self.blocks[command]
                self.pending = (bytes((len(content),)) + content)[:count]
            else:
                self.pending = self.words.get(command, 100).to_bytes(2, "little")[:count]
        elif data[0] == 0x15 and not self.no_status:
            count = len(self.pending) if self.short_count is None else self.short_count
            self.reports.append(bytes((0x16, *self.status, 0, 0)) + count.to_bytes(2, "big"))
        elif data[0] == 0x12:
            for offset in range(0, len(self.pending), self.chunks):
                chunk = self.pending[offset:offset + self.chunks]
                # Reading the complete status resets status; idle is legitimate.
                self.reports.append(bytes((0x13, 0, len(chunk))) + chunk)
        return len(data)

    def read(self, length, timeout):
        if self.disconnect:
            raise OSError("unplugged")
        if self.reports:
            return self.reports.popleft()
        return []

    def close(self):
        self.closed += 1


class FakeHID:
    def __init__(self, device=None):
        self.handle = device or FakeHIDDevice()
        self.records = [dict(path=b"selected", vendor_id=CP2112_VID,
                             product_id=CP2112_PID, product_string="CP2112")]
        self.enumerations = []
        self.opens = 0

    def enumerate(self, vid, pid):
        self.enumerations.append((vid, pid))
        return self.records

    def device(self):
        self.opens += 1
        return self.handle


class FakeTIHIDDevice(FakeHIDDevice):
    """Document-shaped R2 identity; not a captured or hardware-verified pack."""

    def __init__(self):
        super().__init__()
        self.device_type = b"\x00\x45"
        self.firmware = bytes.fromhex("4500 0211 1234 00 0567 0000")
        self.words[0] = 0x0200
        self.mac_requests = []
        self.reset_count = 0
        self.bad_echo = False
        self.reset_short = False
        self.reset_no_status = False
        self.reset_gate = None
        self.reset_started = threading.Event()

    def write(self, data):
        if data[0] != 0x14:
            return super().write(data)
        self.writes.append(bytes(data))
        self.assert_packet(data)
        command = int.from_bytes(data[5:7], "little")
        self.mac_requests.append(command)
        self.pending = b""
        if command == 0x0001:
            echo = b"\xff\xff" if self.bad_echo else command.to_bytes(2, "little")
            self.blocks[0x44] = echo + self.device_type
        elif command == 0x0002:
            self.blocks[0x44] = command.to_bytes(2, "little") + self.firmware
        elif command == 0x0041:
            self.reset_count += 1
            self.reset_started.set()
            if self.reset_gate is not None:
                self.reset_gate.wait(2)
            if self.reset_short:
                return len(data) - 1
            if self.reset_no_status:
                self.no_status = True
        else:
            raise AssertionError("Unexpected state-changing MAC request")
        return len(data)

    @staticmethod
    def assert_packet(data):
        if len(data) != 64 or data[1:5] != b"\x16\x04\x44\x02" or any(data[7:]):
            raise AssertionError("Unexpected CP2112/MAC framing")


class BatteryTransportTests(unittest.TestCase):
    def setUp(self):
        self.hid = FakeHID()
        self.adapter = CP2112Adapter(b"selected", "CP2112 [1]")

    def test_discovery_is_filtered_immutable_and_does_not_open(self):
        self.hid.records += [dict(path=b"other", vendor_id=1, product_id=2)]
        found = discover_adapters(hid_module=self.hid)
        self.assertIsInstance(found, tuple)
        self.assertEqual([item.path for item in found], [b"selected"])
        self.assertEqual(self.hid.opens, 0)
        self.assertEqual(self.hid.enumerations, [(0x10C4, 0xEA90)])
        with self.assertRaises(AttributeError):
            found[0].path = b"other"

    def test_dependency_is_optional_and_missing_error_is_clear(self):
        with patch("drone_service.battery_transport.importlib.import_module", side_effect=ImportError):
            with self.assertRaisesRegex(BatteryTransportError, "hidapi"):
                discover_adapters()

    def test_no_target_switch_for_stale_or_wrong_adapter(self):
        with self.assertRaisesRegex(BatteryTransportError, "no longer present"):
            open_adapter(CP2112Adapter(b"missing", "old"), hid_module=self.hid)
        with self.assertRaises(ValueError):
            open_adapter(CP2112Adapter(b"selected", "wrong", 1, 2), hid_module=self.hid)
        self.assertEqual(self.hid.opens, 0)

    def test_duplicate_paths_are_rejected(self):
        self.hid.records.append(self.hid.records[0])
        with self.assertRaisesRegex(BatteryTransportError, "duplicate"):
            discover_adapters(hid_module=self.hid)

    def test_part_and_config_readback_verified_with_cleanup(self):
        for bad in ("part", "bad_part_report", "bad_config"):
            with self.subTest(bad=bad):
                hid = FakeHID()
                setattr(hid.handle, bad, 1 if bad == "part" else True)
                with self.assertRaises(BatteryTransportError):
                    open_adapter(self.adapter, hid_module=hid)
                self.assertEqual(hid.handle.closed, 1)

    def test_word_uses_standard_register_read_and_no_battery_write(self):
        with open_adapter(self.adapter, hid_module=self.hid) as transport:
            self.assertEqual(transport.read_word(0x09), 12345)
            self.assertEqual(self.hid.handle.opened, b"selected")
        self.assertEqual(self.hid.handle.closed, 1)
        self.assertEqual([r[0] for r in self.hid.handle.writes], [0x11, 0x15, 0x12])
        self.assertEqual(self.hid.handle.writes[0][:6], b"\x11\x16\x00\x02\x01\x09")
        self.assertTrue(all(len(report) == 64 for report in self.hid.handle.writes))
        self.assertEqual([r[0] for r in self.hid.handle.features], [6])
        cfg = self.hid.handle.config
        self.assertEqual(int.from_bytes(cfg[1:5], "big"), 100000)
        self.assertTrue(0 < int.from_bytes(cfg[7:9], "big") <= 1000)
        self.assertTrue(0 < int.from_bytes(cfg[9:11], "big") <= 1000)
        self.assertGreater(int.from_bytes(cfg[12:14], "big"), 0)

    def test_block_length_probe_exact_second_read_and_reassembly(self):
        self.hid.handle.chunks = 1
        with open_adapter(self.adapter, hid_module=self.hid) as transport:
            self.assertEqual(transport.read_block(0x20), b"ACME")
            self.assertEqual(transport.read_block(0x23), bytes(range(32)))
        requests = [r for r in self.hid.handle.writes if r[0] == 0x11]
        self.assertEqual([int.from_bytes(r[2:4], "big") for r in requests], [1, 5, 1, 33])

    def test_unbounded_block_and_unknown_commands_never_sent(self):
        with open_adapter(self.adapter, hid_module=self.hid) as transport:
            for command in (0x00, 0x44, 0xD8, True, 256):
                with self.assertRaises(ValueError):
                    transport.read_word(command)
            with self.assertRaises(ValueError):
                transport.read_block(0xD8)
            self.assertEqual(self.hid.handle.writes, [])
            self.hid.handle.blocks[0x20] = b"x" * 33
            with self.assertRaisesRegex(SBSReadError, "block length"):
                transport.read_block(0x20)

    def test_cells_require_explicit_gauge_or_reference_selection(self):
        with open_adapter(self.adapter, hid_module=self.hid) as transport:
            with self.assertRaises(ValueError):
                transport.read_word(0x3F)
            self.assertEqual(transport.read_word(0x3F, gauge_profile="bq40z50"), 4111)
            self.assertEqual(transport.read_word(0x3F, gauge_profile="battery-killer-reference"), 4111)

    def test_completed_nack_is_explicit_and_later_reads_can_work(self):
        with open_adapter(self.adapter, hid_module=self.hid) as transport:
            self.hid.handle.status = (3, 0)
            with self.assertRaisesRegex(SBSReadError, "NACK"):
                transport.read_word(0x09)
            self.hid.handle.status = (2, 5)
            self.assertEqual(transport.read_word(0x09), 12345)

    def test_short_bus_read_is_not_a_valid_measurement(self):
        self.hid.handle.short_count = 1
        with open_adapter(self.adapter, hid_module=self.hid) as transport:
            with self.assertRaisesRegex(SBSReadError, "short/long"):
                transport.read_word(0x09)
        self.assertNotIn(0x12, [r[0] for r in self.hid.handle.writes])

    def test_partial_hid_write_retires_connection(self):
        with open_adapter(self.adapter, hid_module=self.hid) as transport:
            self.hid.handle.short_write = True
            with self.assertRaisesRegex(BatteryTransportError, "short HID write"):
                transport.read_word(0x09)
            with self.assertRaises(BatteryTransportError):
                transport.read_word(0x09)
        self.assertEqual(self.hid.handle.closed, 1)

    def test_disconnect_is_visible_and_closes(self):
        with open_adapter(self.adapter, hid_module=self.hid) as transport:
            self.hid.handle.disconnect = True
            with self.assertRaisesRegex(BatteryTransportError, "unplugged"):
                transport.read_word(0x09)
        self.assertEqual(self.hid.handle.closed, 1)

    def test_response_timeout_is_bounded_and_handle_retired(self):
        self.hid.handle.no_status = True
        with open_adapter(self.adapter, timeout=0.04, hid_module=self.hid) as transport:
            start = time.monotonic()
            with self.assertRaises(BatteryTimeout):
                transport.read_word(0x09)
            self.assertLess(time.monotonic() - start, 0.5)
            with self.assertRaises(BatteryTransportError):
                transport.read_word(0x09)

    def test_blocked_native_write_returns_deadline_then_eventually_closes(self):
        gate = threading.Event()
        transport = open_adapter(self.adapter, timeout=0.04, hid_module=self.hid)
        self.hid.handle.block_gate = gate
        try:
            start = time.monotonic()
            with self.assertRaises(BatteryTimeout):
                transport.read_word(0x09)
            transport.close()
            self.assertLess(time.monotonic() - start, 0.5)
            self.assertTrue(transport.cleanup_pending)
            with self.assertRaisesRegex(BatteryTransportError, "awaiting cleanup"):
                open_adapter(self.adapter, hid_module=FakeHID())
        finally:
            gate.set()
            self.assertTrue(transport._worker._closed.wait(1))
        self.assertEqual(self.hid.handle.closed, 1)

    def test_same_path_cannot_be_opened_twice_and_is_released_after_close(self):
        second = FakeHID()
        with open_adapter(self.adapter, hid_module=self.hid):
            with self.assertRaisesRegex(BatteryTransportError, "already open"):
                open_adapter(self.adapter, hid_module=second)
            self.assertEqual(second.opens, 0)
        with open_adapter(self.adapter, hid_module=second):
            self.assertEqual(second.opens, 1)
        self.assertEqual(second.handle.closed, 1)

    def test_cancel_before_open_performs_no_discovery_or_open(self):
        with self.assertRaises(BatteryCancelled):
            open_adapter(self.adapter, hid_module=self.hid, cancelled=lambda: True)
        self.assertEqual(self.hid.enumerations, [])
        self.assertEqual(self.hid.opens, 0)

    def test_old_input_is_discarded_before_a_fresh_read(self):
        with open_adapter(self.adapter, hid_module=self.hid) as transport:
            self.hid.handle.reports.append(b"\x13\x02\x02\x01\x00")
            self.assertEqual(transport.read_word(0x09), 12345)

    def test_continuous_stale_input_refuses_to_send_new_request(self):
        with open_adapter(self.adapter, hid_module=self.hid) as transport:
            self.hid.handle.reports.extend([b"\x13\x00\x01x"] * 17)
            with self.assertRaisesRegex(BatteryTransportError, "quiet"):
                transport.read_word(0x09)
            self.assertEqual(self.hid.handle.writes, [])

    def test_malformed_read_response_retires_instead_of_returning_data(self):
        original = self.hid.handle.write

        def bad_length(data):
            written = original(data)
            if data[0] == 0x12:
                self.hid.handle.reports.clear()
                self.hid.handle.reports.append(b"\x13\x02\x03\x01\x02")
            return written

        self.hid.handle.write = bad_length
        with open_adapter(self.adapter, hid_module=self.hid) as transport:
            with self.assertRaisesRegex(BatteryTransportError, "invalid length"):
                transport.read_word(0x09)
            with self.assertRaises(BatteryTransportError):
                transport.read_word(0x09)

    def test_cancellation_while_native_write_waits_retires_then_closes(self):
        gate = threading.Event()
        transport = open_adapter(self.adapter, timeout=1, hid_module=self.hid)
        self.hid.handle.block_gate = gate
        try:
            with self.assertRaises(BatteryCancelled):
                transport.read_word(0x09, cancelled=self.hid.handle.block_started.is_set)
            transport.close()
            self.assertTrue(transport.cleanup_pending)
            self.assertEqual(len(self.hid.handle.writes), 1)
        finally:
            gate.set()
            self.assertTrue(transport._worker._closed.wait(1))

    def test_service_end_to_end_uses_real_backend_against_fake_hid(self):
        from drone_service.battery_service import read_battery
        self.hid.handle.words[0x1A] = 0x31
        self.hid.handle.words[0x0A] = 65536 - 250
        result = read_battery(self.adapter, hid_module=self.hid)
        self.assertEqual(result["status"], "success")
        self.assertEqual(result["measurements"]["voltage"]["value"], 12345)
        self.assertEqual(result["measurements"]["current"]["value"], -250)
        self.assertEqual(result["measurements"]["manufacturer_name"]["value"], "ACME")
        self.assertEqual(self.hid.handle.closed, 1)
        self.assertEqual(len([r for r in self.hid.handle.writes if r[0] == 0x11]), 36)
        self.assertTrue(all(r[0] in (0x11, 0x12, 0x15) for r in self.hid.handle.writes))

    def test_timeout_validation_precedes_any_device_work(self):
        for timeout in (0, -1, float("inf"), float("nan"), True, 61):
            with self.subTest(timeout=timeout), self.assertRaises(ValueError):
                open_adapter(self.adapter, timeout=timeout, hid_module=self.hid)
        self.assertEqual(self.hid.opens, 0)


class BatteryResetTransportTests(unittest.TestCase):
    def setUp(self):
        self.device = FakeTIHIDDevice()
        self.hid = FakeHID(self.device)
        self.adapter = CP2112Adapter(b"selected", "Test CP2112")

    def test_identity_uses_r2_mixed_endian_layout_and_preserves_observation(self):
        with open_adapter(self.adapter, hid_module=self.hid) as transport:
            identity = transport.read_bq40z50_identity()
        self.assertEqual(identity["device_type"], 0x4500)
        self.assertEqual(identity["firmware_device_number"], 0x4500)
        self.assertEqual(identity["firmware_version"], "0x0211")
        self.assertEqual(identity["firmware_build"], 0x1234)
        self.assertEqual(identity["impedance_track_version"], "0x0567")
        self.assertEqual(identity["raw_firmware"], self.device.firmware.hex())
        self.assertEqual(identity["reported_family"], "bq40z50-R2")
        self.assertEqual(self.device.mac_requests, [1, 2])
        self.assertFalse(identity["hardware_verified"])

    def test_no_confirmation_or_early_cancel_sends_no_identity_selector(self):
        with open_adapter(self.adapter, hid_module=self.hid) as transport:
            for confirmation in (False, 1, "yes", None):
                result = transport.reset_bq40z50_r2(confirmed=confirmation)
                self.assertEqual(result["reason_code"], "confirmation_required")
            result = transport.reset_bq40z50_r2(confirmed=True, cancelled=lambda: True)
        self.assertEqual(result["status"], "cancelled")
        self.assertIs(result["request_sent"], False)
        self.assertEqual(self.device.writes, [])

    def test_one_normal_reset_and_fresh_observation_never_claim_verified_reboot(self):
        with open_adapter(self.adapter, hid_module=self.hid) as transport:
            result = transport.reset_bq40z50_r2(confirmed=True)
        self.assertEqual(self.device.mac_requests, [1, 2, 0x41])
        self.assertEqual(self.device.reset_count, 1)
        self.assertEqual(result["status"], "unverified")
        self.assertEqual(result["transport_status"], "completed")
        self.assertIs(result["request_sent"], True)
        self.assertEqual(result["post_reset_observation"]["status"], "responsive")
        self.assertFalse(result["reset_verified"])
        self.assertEqual(self.device.closed, 1)
        self.assertTrue(all(record[0] in (0x11, 0x12, 0x14, 0x15)
                            for record in self.device.writes))
        # Bridge policy is one attempt, not zero (which means unlimited).
        self.assertEqual(self.device.config[-2:], b"\x00\x01")

    def test_mismatched_device_or_firmware_number_and_wrong_major_block_reset(self):
        for change, value, reason in (
            ("device_type", b"\x55\x40", "unsupported_identity"),
            ("firmware", bytes.fromhex("4600 0211 1234 00 0567 0000"), "unsupported_identity"),
            ("firmware", bytes.fromhex("4500 0106 1234 00 0567 0000"), "unsupported_firmware"),
            ("firmware", bytes.fromhex("4500 0505 1234 00 0567 0000"), "unsupported_firmware"),
            ("firmware", bytes.fromhex("0045 1102 3412 00 6705 0000"), "unsupported_identity"),
        ):
            with self.subTest(change=change, value=value):
                device = FakeTIHIDDevice()
                setattr(device, change, value)
                with open_adapter(self.adapter, hid_module=FakeHID(device)) as transport:
                    result = transport.reset_bq40z50_r2(confirmed=True)
                self.assertEqual(result["status"], "blocked")
                self.assertEqual(result["reason_code"], reason)
                self.assertIs(result["request_sent"], False)
                self.assertEqual(device.reset_count, 0)
                if change == "device_type":
                    self.assertEqual(device.mac_requests, [1])
                    self.assertIsNone(result["identity"]["raw_firmware"])
                self.assertEqual(result["identity"]["firmware_status"], "unavailable")

    def test_public_reset_service_runs_real_transport_with_fake_hid_and_closes(self):
        from drone_service.battery_service import reset_battery_chip
        result = reset_battery_chip(self.adapter, confirmed=True, hid_module=self.hid)
        self.assertEqual(result["status"], "unverified")
        self.assertEqual(result["device_context"]["firmware_version"], "0x0211")
        self.assertEqual(result["device_context"]["model_name"], "bq40z50-R2")
        self.assertEqual(self.hid.opens, 1)
        self.assertEqual(self.device.closed, 1)
        self.assertEqual(self.device.reset_count, 1)
        self.assertFalse(result["ok"])

    def test_wrong_echo_or_block_length_never_reaches_reset(self):
        for fault in ("bad_echo", "firmware"):
            device = FakeTIHIDDevice()
            setattr(device, fault, True if fault == "bad_echo" else b"\x45\x00")
            with open_adapter(self.adapter, hid_module=FakeHID(device)) as transport:
                result = transport.reset_bq40z50_r2(confirmed=True)
            self.assertEqual(result["reason_code"], "unsupported_identity")
            self.assertEqual(device.reset_count, 0)
            self.assertIsNone(result["identity"])

    def test_sealed_and_reserved_access_do_not_reset_or_change_access(self):
        for word, reason in ((0x0300, "sealed"), (0x0000, "access_unknown")):
            device = FakeTIHIDDevice()
            device.words[0] = word
            with open_adapter(self.adapter, hid_module=FakeHID(device)) as transport:
                result = transport.reset_bq40z50_r2(confirmed=True)
            self.assertEqual(result["reason_code"], reason)
            self.assertEqual(result["status"], "blocked")
            self.assertEqual(device.mac_requests, [1, 2])

    def test_full_access_is_observed_not_created(self):
        self.device.words[0] = 0x0100
        with open_adapter(self.adapter, hid_module=self.hid) as transport:
            result = transport.reset_bq40z50_r2(confirmed=True)
        self.assertEqual(result["identity"]["access_state"], "full_access")
        self.assertEqual(self.device.mac_requests, [1, 2, 0x41])

    def test_short_reset_hid_write_is_uncertain_and_is_not_retried(self):
        self.device.reset_short = True
        with open_adapter(self.adapter, hid_module=self.hid) as transport:
            result = transport.reset_bq40z50_r2(confirmed=True)
        self.assertEqual(result["status"], "unknown")
        self.assertIsNone(result["request_sent"])
        self.assertEqual(self.device.reset_count, 1)
        self.assertFalse(result["reset_verified"])

    def test_reset_status_timeout_keeps_submission_distinct_from_bus_ack(self):
        self.device.reset_no_status = True
        with open_adapter(self.adapter, timeout=0.03, hid_module=self.hid) as transport:
            result = transport.reset_bq40z50_r2(confirmed=True)
        self.assertIs(result["request_sent"], True)
        self.assertEqual(result["transport_status"], "unknown")
        self.assertEqual(result["status"], "unknown")
        self.assertEqual(self.device.reset_count, 1)

    def test_cancel_native_reset_wait_is_not_device_abort_or_unsent_claim(self):
        gate = threading.Event()
        self.device.reset_gate = gate
        transport = open_adapter(self.adapter, timeout=1, hid_module=self.hid)
        try:
            result = transport.reset_bq40z50_r2(
                confirmed=True, cancelled=self.device.reset_started.is_set)
            transport.close()
            self.assertEqual(result["status"], "unknown")
            self.assertIsNone(result["request_sent"])
            self.assertFalse(result["cancelled"])
            self.assertTrue(result["observation_cancelled"])
            self.assertTrue(transport.cleanup_pending)
            self.assertEqual(self.device.reset_count, 1)
        finally:
            gate.set()
            self.assertTrue(transport._worker._closed.wait(1))

    def test_cancel_only_post_observation_keeps_ack_and_reset_uncertainty(self):
        with open_adapter(self.adapter, hid_module=self.hid) as transport:
            transaction = transport._transaction

            def stop_observation(*args):
                if self.device.reset_count:
                    raise BatteryCancelled("Observation stopped")
                return transaction(*args)

            transport._transaction = stop_observation
            result = transport.reset_bq40z50_r2(confirmed=True)
        self.assertEqual(result["status"], "unverified")
        self.assertEqual(result["transport_status"], "completed")
        self.assertEqual(result["post_reset_observation"]["status"], "cancelled")
        self.assertFalse(result["cancelled"])
        self.assertTrue(result["observation_cancelled"])
        self.assertEqual(self.device.reset_count, 1)


if __name__ == "__main__":
    unittest.main()
