"""Normal parameter service tests: all device replies are synthetic in memory."""

from contextlib import ExitStack
import json
from pathlib import Path
import struct
import tempfile
import unittest
from unittest.mock import patch

from drone_service import parameter_service as service
from drone_service.camera_service import transport as framing
from drone_service.camera_service.protocol import build_packet, parse_packet


class Clock:
    def __init__(self):
        self.value = 0.0

    def monotonic(self):
        self.value += 0.0001
        return self.value


def definition_payload(index, type_id=1, size=2, default=5, minimum=0, maximum=10,
                       name="service_test", fmt="H"):
    def slot(value):
        return struct.pack("<" + fmt, value).ljust(4, b"\0")[:4]
    return (struct.pack("<IHHH", 0, index, type_id, size) + slot(default) +
            slot(minimum) + slot(maximum) + name.encode("ascii") + b"\0")


class FakeDevice:
    """An in-memory request/reply peer, with no filesystem or hardware connection."""

    def __init__(self):
        self.definitions = {0: definition_payload(0), 1: definition_payload(1, name="service_test_2")}
        self.values = {0: struct.pack("<H", 5), 1: struct.pack("<H", 4)}
        self.rx = bytearray()
        self.requests = []
        self.write_status = 0
        self.apply_write = True
        self.ack_override = None
        self.reply_override = None
        self.prepend_unrelated = False
        self.short_write = False
        self.silent = False

    @property
    def write_requests(self):
        return [packet for packet in self.requests if packet["cmd_id"] == 0xE3]

    def read(self, size):
        count = min(size, 4, len(self.rx))
        result = bytes(self.rx[:count])
        del self.rx[:count]
        return result

    def _response(self, request, payload, *, sequence=None):
        return build_packet(sender=3, receiver=request["sender"],
                            receiver_index=request["sender_index"], cmd_set=3,
                            cmd_id=request["cmd_id"], payload=payload,
                            seq=request["seq"] if sequence is None else sequence, flags=0x80)

    def write(self, raw):
        request = parse_packet(raw)
        self.requests.append(request)
        if self.short_write:
            return len(raw) - 1
        if self.silent:
            return len(raw)
        command, payload = request["cmd_id"], request["payload"]
        if command == 0xE0:
            result = struct.pack("<III", 0, 0x12345678, len(self.definitions))
        elif command == 0xE1:
            result = self.definitions[int.from_bytes(payload[2:4], "little")]
        elif command == 0xE2:
            index = int.from_bytes(payload[4:6], "little")
            result = struct.pack("<IH", 0, index) + self.values[index]
        elif command == 0xE3:
            index = int.from_bytes(payload[4:6], "little")
            if self.write_status == 0 and self.apply_write:
                self.values[index] = payload[6:]
            result = struct.pack("<IH", self.write_status, index) + payload[6:]
            if self.ack_override is not None:
                result = self.ack_override
        else:
            raise AssertionError("Unexpected device operation in a normal parameter test")
        if self.reply_override is not None:
            result = self.reply_override(command, result)
        if self.prepend_unrelated:
            self.rx.extend(self._response(request, result, sequence=(request["seq"] - 1) & 0xFFFF))
        self.rx.extend(self._response(request, result))
        return len(raw)


class ParameterServiceTests(unittest.TestCase):
    def setUp(self):
        self.clock = Clock()
        self.patches = ExitStack()
        self.addCleanup(self.patches.close)
        self.patches.enter_context(patch.object(service, "time", self.clock))
        self.patches.enter_context(patch.object(framing, "time", self.clock))
        self.device = FakeDevice()
        self.client = service.ParameterClient(self.device, timeout=0.1)

    def test_count_and_exact_definition_fields(self):
        self.assertEqual(self.client.count(), 2)
        record = self.client.read(0)
        self.assertEqual(record.value, 5)
        self.assertEqual(record.definition.type_name, "uint16")
        self.assertEqual((record.definition.default, record.definition.minimum,
                          record.definition.maximum), (5, 0, 10))
        self.assertEqual(record.definition.raw_response, self.device.definitions[0])
        self.assertEqual(record.raw_value, self.device.values[0])
        self.assertEqual(self.device.write_requests, [])

    def test_progress_uses_completed_table_reads_and_device_acknowledgement(self):
        events = []
        def observe(done, total):
            events.append((done, total))
        with tempfile.TemporaryDirectory() as directory:
            self.client.backup_json(Path(directory) / "snapshot.json", progress=observe)
        self.assertEqual(events, [(1, 2), (2, 2)])
        events.clear()
        snapshot = self.client.read(0)
        verified = self.client.write(0, 7, expected=snapshot, progress=observe)
        self.assertEqual(verified.value, 7)
        self.assertEqual(events, [(2, 4), (3, 4)])

    def test_float_metadata_uses_type_id_and_correct_slot_order(self):
        self.device.definitions[0] = definition_payload(0, type_id=8, size=4, fmt="f",
                                                       default=1.5, minimum=-2.0, maximum=8.0)
        self.device.values[0] = struct.pack("<f", 1.5)
        record = self.client.read(0)
        self.assertEqual((record.definition.default, record.definition.minimum,
                          record.definition.maximum), (1.5, -2.0, 8.0))
        result = self.client.write(0, 2.25, expected=record)
        self.assertEqual(result.raw_value, struct.pack("<f", 2.25))
        self.assertEqual(result.value, 2.25)

    def test_list_and_backup_never_send_write_requests(self):
        self.assertEqual([item.value for item in self.client.read_all()], [5, 4])
        with tempfile.TemporaryDirectory() as directory:
            path = self.client.backup_json(Path(directory) / "parameters.json", limit=1)
            backup = json.loads(path.read_text(encoding="utf-8"))
        self.assertFalse(backup["complete_table"])
        self.assertEqual(len(backup["parameters"]), 1)
        self.assertEqual(backup["parameters"][0]["definition_hex"], self.device.definitions[0].hex())
        self.assertEqual(backup["parameters"][0]["value_hex"], self.device.values[0].hex())
        self.assertEqual(self.device.write_requests, [])
        self.assertTrue(all(request["cmd_id"] in (0xE0, 0xE1, 0xE2) for request in self.device.requests))

    def test_backup_does_not_overwrite_a_file_created_during_device_reads(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "parameters.json"
            self.assertFalse(path.exists())

            def another_writer(command, payload):
                if command == 0xE2 and not path.exists():
                    path.write_text("another process owns this file", encoding="utf-8")
                return payload

            self.device.reply_override = another_writer
            with self.assertRaises(FileExistsError):
                self.client.backup_json(path, limit=1)
            self.assertEqual(path.read_text(encoding="utf-8"), "another process owns this file")
        self.assertEqual(self.device.write_requests, [])

    def test_backup_serialization_failure_does_not_create_an_empty_file(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "parameters.json"
            with patch.object(service.json, "dumps", side_effect=ValueError("Serialization failed")):
                with self.assertRaises(ValueError):
                    self.client.backup_json(path, limit=1)
            self.assertFalse(path.exists())
        self.assertEqual(self.device.write_requests, [])

    def test_successful_single_write_requires_readback(self):
        current = self.client.read(0)
        result = self.client.write(0, 7, expected=current)
        self.assertEqual(result.value, 7)
        self.assertEqual(len(self.device.write_requests), 1)
        self.assertEqual(self.device.requests[-1]["cmd_id"], 0xE2)

    def test_no_change_does_not_send_write_request(self):
        self.assertEqual(self.client.write(0, 5).value, 5)
        self.assertEqual(self.device.write_requests, [])

    def test_negative_ack_with_matching_sequence_is_a_device_error(self):
        self.device.write_status = 3
        with self.assertRaises(service.ParameterDeviceError) as failure:
            self.client.write(0, 7)
        self.assertEqual(failure.exception.status, 3)
        self.assertEqual(self.device.values[0], struct.pack("<H", 5))
        self.assertEqual(len(self.device.write_requests), 1)

    def test_ack_without_parameter_index_is_not_success(self):
        self.device.ack_override = b"\0" * 4
        with self.assertRaises(service.ParameterProtocolError):
            self.client.write(0, 7)
        self.assertEqual(len(self.device.write_requests), 1)

    def test_ack_for_wrong_index_is_not_success(self):
        self.device.ack_override = struct.pack("<IH", 0, 1)
        with self.assertRaises(service.ParameterProtocolError):
            self.client.write(0, 7)

    def test_ack_with_wrong_value_is_not_success(self):
        self.device.ack_override = struct.pack("<IHH", 0, 0, 8)
        with self.assertRaises(service.ParameterProtocolError):
            self.client.write(0, 7)

    def test_readback_mismatch_does_not_retry_or_report_success(self):
        self.device.apply_write = False
        with self.assertRaises(service.ParameterReadbackError):
            self.client.write(0, 7)
        self.assertEqual(len(self.device.write_requests), 1)
        self.assertEqual(self.device.requests[-1]["cmd_id"], 0xE2)

    def test_out_of_range_and_wrong_numeric_input_never_write(self):
        for value in (-1, 11, 3.5, True, "not a number"):
            with self.subTest(value=value):
                with self.assertRaises(ValueError):
                    self.client.write(0, value)
        self.assertEqual(self.device.write_requests, [])

    def test_nonfinite_float_input_never_writes(self):
        self.device.definitions[0] = definition_payload(0, type_id=8, size=4, fmt="f")
        self.device.values[0] = struct.pack("<f", 5)
        for value in (float("nan"), float("inf"), "-inf"):
            with self.subTest(value=value):
                with self.assertRaises(ValueError):
                    self.client.write(0, value)
        self.assertEqual(self.device.write_requests, [])

    def test_unknown_types_remain_readable_raw_but_cannot_be_written(self):
        for type_id in (10, 11, 99):
            with self.subTest(type_id=type_id):
                self.device.definitions[0] = definition_payload(0, type_id=type_id)
                record = self.client.read(0)
                self.assertIsNone(record.definition.minimum)
                self.assertIsNone(record.definition.maximum)
                self.assertEqual(record.raw_value, self.device.values[0])
                with self.assertRaises(service.UnsupportedParameterType):
                    self.client.write(0, 7)
        self.assertEqual(self.device.write_requests, [])

    def test_wide_numeric_types_have_unknown_limits_and_cannot_be_written(self):
        for type_id, fmt in ((3, "Q"), (7, "q"), (9, "d")):
            with self.subTest(type_id=type_id):
                self.device.definitions[0] = definition_payload(0, type_id=type_id, size=8)
                self.device.values[0] = struct.pack("<" + fmt, 5)
                record = self.client.read(0)
                self.assertEqual(record.value, 5)
                self.assertIsNone(record.definition.minimum)
                self.assertIsNone(record.definition.maximum)
                with self.assertRaises(service.UnsupportedParameterType):
                    self.client.write(0, 7)
        self.assertEqual(self.device.write_requests, [])

    def test_mismatched_type_width_and_invalid_bounds_cannot_be_written(self):
        definitions = (
            definition_payload(0, type_id=2, size=2),
            definition_payload(0, minimum=8, maximum=2),
            definition_payload(0, type_id=8, size=4, fmt="f", minimum=float("nan")),
        )
        for definition in definitions:
            with self.subTest(definition=definition.hex()):
                self.device.definitions[0] = definition
                size = int.from_bytes(definition[8:10], "little")
                self.device.values[0] = bytes(size)
                with self.assertRaises(service.UnsupportedParameterType):
                    self.client.write(0, 7)
        self.assertEqual(self.device.write_requests, [])

    def test_stale_value_or_metadata_snapshot_blocks_write(self):
        current = self.client.read(0)
        self.device.values[0] = struct.pack("<H", 6)
        with self.assertRaises(service.ParameterChangedError):
            self.client.write(0, 7, expected=current)
        self.device.values[0] = current.raw_value
        self.device.definitions[0] = definition_payload(0, name="changed_name")
        with self.assertRaises(service.ParameterChangedError):
            self.client.write(0, 7, expected=current)
        self.assertEqual(self.device.write_requests, [])

    def test_device_error_during_read_propagates(self):
        self.device.reply_override = lambda command, payload: struct.pack("<I", 9)
        with self.assertRaises(service.ParameterDeviceError):
            self.client.read(0)
        self.assertEqual(self.device.write_requests, [])

    def test_bad_count_schema_does_not_fall_back_to_guessed_ids(self):
        self.device.reply_override = lambda command, payload: payload[:10]
        with self.assertRaises(service.ParameterProtocolError):
            self.client.read_all()
        self.assertEqual(len(self.device.requests), 1)

    def test_wrong_value_size_and_wrong_definition_index_are_rejected(self):
        self.device.reply_override = lambda command, payload: payload + b"x" if command == 0xE2 else payload
        with self.assertRaises(service.ParameterProtocolError):
            self.client.read(0)
        self.device.reply_override = None
        self.device.definitions[0] = definition_payload(1)
        with self.assertRaises(service.ParameterProtocolError):
            self.client.read(0)

    def test_unrelated_sequence_is_ignored(self):
        self.device.prepend_unrelated = True
        self.assertEqual(self.client.read(0).value, 5)

    def test_timeout_and_short_write_propagate(self):
        self.device.silent = True
        with self.assertRaises(TimeoutError):
            self.client.read(0)
        self.device.silent = False
        self.device.short_write = True
        with self.assertRaises(OSError):
            self.client.read(0)

    def test_invalid_options_fail_before_device_queries(self):
        for timeout in (0, -1, float("inf"), float("nan")):
            with self.assertRaises(ValueError):
                service.ParameterClient(self.device, timeout=timeout)
        for index in (-1, 65536, True, 1.5):
            with self.assertRaises(ValueError):
                self.client.read(index)
        for limit in (-1, True, 1.5):
            with self.assertRaises(ValueError):
                self.client.read_all(limit=limit)
        self.assertEqual(self.device.requests, [])


if __name__ == "__main__":
    unittest.main()
