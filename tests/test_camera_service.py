"""Offline tests for the extracted normal camera-identification helpers."""

from contextlib import ExitStack
import tempfile
from pathlib import Path
import unittest
from unittest.mock import patch

from drone_service.camera_service import air2, air2s
from drone_service.camera_service import transport as framing
from drone_service.camera_service.protocol import build_packet, parse_packet, crc8


# Deliberately fictional identifiers; no device/customer evidence is published.
AIR2_TEST_SERIAL = "1TCLTEST000001"
AIR2S_TEST_SERIAL = "42UQTEST000002"


class Clock:
    def __init__(self):
        self.value = 0.0

    def monotonic(self):
        self.value += 0.002
        return self.value

    def sleep(self, seconds):
        self.value += seconds


class FakeTransport:
    """Only in-memory bytes; never opens a port or discovers a device."""

    def __init__(self, responses=b"", chunk_size=3, short_write=False):
        self.response = bytearray(responses)
        self.chunk_size = chunk_size
        self.short_write = short_write
        self.writes = []
        self.resets = 0

    def read(self, size):
        length = min(size, self.chunk_size, len(self.response))
        chunk = bytes(self.response[:length])
        del self.response[:length]
        return chunk

    def write(self, data):
        self.writes.append(bytes(data))
        return len(data) - 1 if self.short_write else len(data)

    def reset_input_buffer(self):
        self.resets += 1


def reply(serial, cmd_id=0xB5):
    return build_packet(
        sender=1, receiver=0x0A, receiver_index=1,
        cmd_set=2, cmd_id=cmd_id, payload=b"\x00\x00\x00" + serial.encode("ascii"),
        flags=0, seq=1)


class CameraServiceTests(unittest.TestCase):
    def setUp(self):
        self.clock = Clock()
        self.patches = ExitStack()
        self.addCleanup(self.patches.close)
        for module in (air2, air2s, framing):
            self.patches.enter_context(patch.object(module, "time", self.clock))

    def assert_identification_requests_only(self, transport):
        for raw in transport.writes:
            packet = parse_packet(raw)
            self.assertEqual((packet["cmd_set"], packet["cmd_id"]), (2, 0xB5))
            self.assertEqual(packet["payload"], b"\x00\x00\x00\x00")
            self.assertEqual(packet["receiver"], 1)
            self.assertEqual(packet["sender"], 0x0A)

    def test_both_models_query_their_camera_with_fragmented_responses(self):
        for module, serial, sequence in (
            (air2, AIR2_TEST_SERIAL, 0x66),
            (air2s, AIR2S_TEST_SERIAL, 1),
        ):
            with self.subTest(model=module.MODEL_CODE):
                transport = FakeTransport(b"noise" + reply(serial), chunk_size=2)
                self.assertEqual(module.read_camera_serial(transport), serial)
                self.assertEqual(len(transport.writes), 1)
                self.assert_identification_requests_only(transport)
                self.assertEqual(parse_packet(transport.writes[0])["seq"], sequence)

    def test_unrelated_and_corrupt_responses_are_skipped(self):
        for module, serial in ((air2, AIR2_TEST_SERIAL), (air2s, AIR2S_TEST_SERIAL)):
            with self.subTest(model=module.MODEL_CODE):
                corrupt = bytearray(reply(serial))
                corrupt[-1] ^= 0xFF
                transport = FakeTransport(reply(serial, cmd_id=1) + corrupt + reply(serial))
                self.assertEqual(module.read_camera_serial(transport), serial)
                self.assert_identification_requests_only(transport)

    def test_wrong_model_prefix_is_not_returned_as_success(self):
        for module, other_serial in ((air2, AIR2S_TEST_SERIAL), (air2s, AIR2_TEST_SERIAL)):
            with self.subTest(model=module.MODEL_CODE):
                transport = FakeTransport(reply(other_serial))
                with self.assertRaises(RuntimeError):
                    module.read_camera_serial(transport, timeout=0.08)
                self.assertEqual(len(transport.writes), 3)
                self.assert_identification_requests_only(transport)

    def test_no_response_exhausts_only_three_identification_attempts(self):
        for module in (air2, air2s):
            with self.subTest(model=module.MODEL_CODE):
                transport = FakeTransport()
                with self.assertRaises(RuntimeError):
                    module.read_camera_serial(transport, timeout=0.05)
                self.assertEqual(len(transport.writes), 3)
                self.assert_identification_requests_only(transport)

    def test_invalid_timeouts_fail_before_sending_any_request(self):
        for module in (air2, air2s):
            for timeout in (0, -1, float("inf"), float("nan")):
                with self.subTest(model=module.MODEL_CODE, timeout=timeout):
                    transport = FakeTransport()
                    with self.assertRaises(ValueError):
                        module.read_camera_serial(transport, timeout=timeout)
                    self.assertEqual(transport.writes, [])

    def test_partial_request_write_is_reported(self):
        for module in (air2, air2s):
            with self.subTest(model=module.MODEL_CODE):
                transport = FakeTransport(short_write=True)
                with self.assertRaises(OSError):
                    module.read_camera_serial(transport)
                self.assertEqual(len(transport.writes), 1)

    def test_disconnection_is_not_converted_into_success_or_timeout(self):
        transport = FakeTransport()
        transport.read = lambda size: (_ for _ in ()).throw(OSError("Disconnected"))
        for module in (air2, air2s):
            with self.subTest(model=module.MODEL_CODE):
                with self.assertRaisesRegex(OSError, "Disconnected"):
                    module.read_camera_serial(transport)

    def test_reference_image_serial_readers_do_not_modify_files(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            for module, serial in ((air2, AIR2_TEST_SERIAL), (air2s, AIR2S_TEST_SERIAL)):
                with self.subTest(model=module.MODEL_CODE):
                    path = root / module.IMAGE_NAME
                    original = b"\x00" + serial.encode("ascii") + b"\x00" * 40
                    path.write_bytes(original)
                    self.assertEqual(module.packaged_camera_serial(path), serial)
                    self.assertEqual(path.read_bytes(), original)

    def test_reference_image_readers_reject_the_other_model_prefix(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "fixture.img"
            for module, wrong_serial in ((air2, AIR2S_TEST_SERIAL), (air2s, AIR2_TEST_SERIAL)):
                with self.subTest(model=module.MODEL_CODE):
                    path.write_bytes(b"\x00" + wrong_serial.encode("ascii") + b"\x00")
                    with self.assertRaises(ValueError):
                        module.packaged_camera_serial(path)

    def test_air2_rejects_ambiguous_reference_identity(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "factory.img"
            path.write_bytes(b"\x00" + AIR2_TEST_SERIAL.encode("ascii") + b"\x00" +
                             b"1TCLTEST000003\x00")
            with self.assertRaises(ValueError):
                air2.packaged_camera_serial(path)

    def test_air2s_streaming_scan_handles_a_chunk_boundary(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "cali.img"
            path.write_bytes(b"\x00" * (1024 * 1024 - 6) +
                             AIR2S_TEST_SERIAL.encode("ascii") + b"\x00")
            self.assertEqual(air2s.packaged_camera_serial(path), AIR2S_TEST_SERIAL)

    def test_known_reference_response_validates_framing_without_transmission(self):
        # Existing reference codec self-test response, containing no serial.
        raw = bytes.fromhex("550f04a2040a719200040801112c70")
        decoded = parse_packet(raw)
        self.assertEqual(decoded["payload"], b"\x01\x11")
        self.assertEqual(decoded["seq"], 0x9271)

    def test_framing_rejects_invalid_lengths_and_truncation(self):
        bad_length = bytearray(reply(AIR2_TEST_SERIAL))
        bad_length[1:3] = b"\x01\x04"
        bad_length[3] = crc8(bad_length[:3])
        with self.assertRaises(ValueError):
            parse_packet(bad_length)
        with self.assertRaises(ValueError):
            framing.read_packet(FakeTransport(bad_length))
        with self.assertRaises(TimeoutError):
            framing.read_packet(FakeTransport(reply(AIR2_TEST_SERIAL)[:-4]), timeout=0.05)


if __name__ == "__main__":
    unittest.main()
