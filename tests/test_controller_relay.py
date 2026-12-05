"""Relay framing and bounded failure behavior without network or devices."""

import struct
import unittest
from unittest.mock import Mock

from drone_service.camera_service.protocol import build_packet
from drone_service.controller_relay import open_controller_relay


class ControllerRelayTests(unittest.TestCase):
    def setUp(self):
        self.socket = Mock()
        self.factory = Mock(return_value=self.socket)
        self.connection = open_controller_relay(socket_factory=self.factory)
        self.frame = build_packet(sender=2, receiver=4, cmd_set=4, cmd_id=8)

    def test_only_reference_local_endpoint_is_opened(self):
        self.factory.assert_called_once_with(("127.0.0.1", 40007), timeout=3.0)
        self.socket.sendall.assert_not_called()

    def test_frame_is_enveloped_once_without_modifying_payload(self):
        self.assertEqual(self.connection.write(self.frame), len(self.frame))
        data = self.socket.sendall.call_args.args[0]
        self.assertEqual(data[:4], b"\x55\xcc\x49\x57")
        self.assertEqual(struct.unpack("<I", data[4:8])[0], len(self.frame))
        self.assertEqual(data[8:], self.frame)

    def test_corrupt_extra_and_already_enveloped_writes_send_nothing(self):
        for data in (b"invalid", self.frame + b"extra", b"\x55\xcc\x49\x57" + self.frame,
                     self.frame[:-1] + bytes([self.frame[-1] ^ 1])):
            with self.subTest(data=data), self.assertRaises(ValueError):
                self.connection.write(data)
        self.socket.sendall.assert_not_called()

    def test_read_preserves_stream_and_timeout_is_empty_poll(self):
        self.socket.recv.side_effect = [b"prefix" + self.frame[:6], TimeoutError()]
        self.assertEqual(self.connection.read(1024), b"prefix" + self.frame[:6])
        self.assertEqual(self.connection.read(1024), b"")

    def test_disconnect_is_not_silenced_as_empty_poll(self):
        self.socket.recv.return_value = b""
        with self.assertRaises(ConnectionError):
            self.connection.read(1024)
        with self.assertRaises(ConnectionError):
            self.connection.write(self.frame)
        self.socket.sendall.assert_not_called()

    def test_write_timeout_prevents_automatic_retry(self):
        self.socket.sendall.side_effect = TimeoutError("partial delivery possible")
        with self.assertRaises(TimeoutError):
            self.connection.write(self.frame)
        with self.assertRaises(ConnectionError):
            self.connection.write(self.frame)
        self.assertEqual(self.socket.sendall.call_count, 1)

    def test_drain_discards_stale_bytes_until_quiet(self):
        self.socket.recv.side_effect = [b"stale", TimeoutError(), self.frame]
        self.connection.drain_input()
        self.assertEqual(self.connection.read(1024), self.frame)
        self.socket.sendall.assert_not_called()

    def test_continuous_input_hits_bound_and_poisoned_session_cannot_write(self):
        self.socket.recv.return_value = b"x" * 4096
        with self.assertRaises(TimeoutError):
            self.connection.drain_input()
        self.assertLessEqual(self.socket.recv.call_count, 16)
        with self.assertRaises(ConnectionError):
            self.connection.write(self.frame)

    def test_context_preserves_original_error_and_closes(self):
        self.socket.close.side_effect = OSError("closing")
        with self.assertRaisesRegex(RuntimeError, "operation"):
            with self.connection:
                raise RuntimeError("operation")
        self.socket.close.assert_called_once()

    def test_open_failure_closes_socket(self):
        self.socket.settimeout.side_effect = OSError("setup failed")
        with self.assertRaisesRegex(OSError, "setup failed"):
            open_controller_relay(socket_factory=self.factory)
        self.socket.close.assert_called_once()

    def test_invalid_timeouts_do_not_connect(self):
        for value in (0, -1, float("nan"), float("inf")):
            factory = Mock()
            with self.subTest(value=value), self.assertRaises(ValueError):
                open_controller_relay(timeout=value, socket_factory=factory)
            factory.assert_not_called()


if __name__ == "__main__":
    unittest.main()
