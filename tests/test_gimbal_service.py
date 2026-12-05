"""Offline centering tests derived from test_wm162_advanced_gimbal.py.

All connections and clocks here are simulated; no hardware driver is opened.
"""

import unittest
from unittest.mock import patch

from drone_service.camera_service.protocol import Dev, build_packet, parse_packet
from drone_service.camera_service.transport import read_packet
from drone_service.gimbal_service import center_gimbal


class Clock:
    def __init__(self):
        self.now = 0.0

    def __call__(self):
        self.now += 0.001
        return self.now


def frame(payload, *, status=False, sender=4, command_id=None):
    return build_packet(sender=sender, receiver=Dev.PC, cmd_set=4,
                        cmd_id=(0x30 if status else 8) if command_id is None else command_id,
                        payload=payload, flags=0 if status else 0x80)


class FakeTransport:
    def __init__(self, *, states=((50, 1), (100, 0)), before_start_ack=(),
                 enter_rc=0, start_rc=0, stop_rc=0, enter_ack=True,
                 start_ack=True, stop_ack=True, extra_frames=()):
        self.buffer = bytearray()
        self.writes = []
        self.states = states
        self.before_start_ack = before_start_ack
        self.rc = {0xF1: enter_rc, 0x0E: start_rc, 0xFF: stop_rc}
        self.ack = {0xF1: enter_ack, 0x0E: start_ack, 0xFF: stop_ack}
        self.extra_frames = extra_frames
        self.drains = 0

    def reset_input_buffer(self):
        self.buffer.clear()
        self.drains += 1

    def write(self, packet):
        decoded = parse_packet(packet)
        self.writes.append(decoded)
        action = decoded["payload"][0]
        if action == 0x0E:
            for pair in self.before_start_ack:
                self.buffer.extend(frame(bytes(pair), status=True))
        if self.ack[action]:
            self.buffer.extend(frame(bytes((self.rc[action],))))
        if action == 0x0E:
            for item in self.extra_frames:
                self.buffer.extend(item)
            for pair in self.states:
                self.buffer.extend(frame(bytes(pair), status=True))
        return len(packet)

    def read(self, size):
        result = bytes(self.buffer[:size])
        del self.buffer[:size]
        return result

    @property
    def actions(self):
        return [item["payload"][0] for item in self.writes]


class GimbalCenteringTests(unittest.TestCase):
    def run_service(self, transport, **options):
        defaults = dict(enter_timeout=0.2, active_timeout=0.3, stop_timeout=0.2)
        defaults.update(options)
        with patch("drone_service.gimbal_service.time.monotonic", side_effect=Clock()):
            return center_gimbal(transport, **defaults)

    def test_fresh_progress_complete_and_stop_are_required(self):
        transport = FakeTransport()
        progress = []
        result = self.run_service(transport, on_progress=lambda pct, rc: progress.append((pct, rc)))
        self.assertTrue(result["ok"])
        self.assertTrue(result["calibration_completed"])
        self.assertTrue(result["stop"]["ok"])
        self.assertEqual(result["reason"], "done")
        self.assertEqual(progress, [(50, 1), (100, 0)])
        self.assertEqual(transport.actions, [0xF1, 0x0E, 0xFF])
        self.assertEqual(transport.drains, 2)

    def test_stale_complete_does_not_finish_until_new_progress(self):
        transport = FakeTransport(states=((100, 0), (70, 1), (100, 0)))
        result = self.run_service(transport)
        self.assertTrue(result["ok"])
        self.assertEqual([(x["pct"], x["status"]) for x in result["telemetry"]],
                         [(100, 0), (70, 1), (100, 0)])

    def test_complete_and_wait_states_without_activity_time_out(self):
        transport = FakeTransport(states=((100, 0), (100, 0x87), (100, 2)))
        result = self.run_service(transport)
        self.assertFalse(result["ok"])
        self.assertFalse(result["calibration_completed"])
        self.assertEqual(result["reason"], "zero_point_timeout")
        self.assertTrue(result["stop"]["ok"])

    def test_start_telemetry_received_before_ack_is_preserved(self):
        transport = FakeTransport(before_start_ack=((20, 1), (100, 0)), states=())
        result = self.run_service(transport)
        self.assertTrue(result["ok"])
        self.assertEqual(len(result["telemetry"]), 2)

    def test_precheck_failure_is_not_treated_as_completion(self):
        transport = FakeTransport(states=((10, 0x88), (100, 0)))
        result = self.run_service(transport)
        self.assertFalse(result["ok"])
        self.assertEqual(result["reason"], "zero_point_precheck_failed")
        self.assertEqual(result["rc"], 0x88)
        self.assertEqual(transport.actions[-1], 0xFF)

    def test_terminal_device_error_after_progress_is_reported(self):
        transport = FakeTransport(states=((20, 1), (60, 3)))
        result = self.run_service(transport)
        self.assertEqual(result["reason"], "zero_point_device_failed")
        self.assertFalse(result["ok"])
        self.assertEqual(result["rc"], 3)

    def test_rejected_entry_never_sends_start(self):
        transport = FakeTransport(enter_rc=2)
        result = self.run_service(transport)
        self.assertEqual(result["reason"], "zero_point_unsupported")
        self.assertEqual(transport.actions, [0xF1])
        self.assertIsNone(result["stop"])

    def test_rejected_start_still_stops_entered_session(self):
        transport = FakeTransport(start_rc=3)
        result = self.run_service(transport)
        self.assertEqual(result["reason"], "zero_point_start_failed")
        self.assertEqual(transport.actions, [0xF1, 0x0E, 0xFF])

    def test_lost_entry_ack_attempts_cleanup_without_starting(self):
        transport = FakeTransport(enter_ack=False)
        result = self.run_service(transport)
        self.assertFalse(result["ok"])
        self.assertEqual(result["enter"]["reason"], "action_timeout")
        self.assertEqual(transport.actions, [0xF1, 0xFF])

    def test_cancel_before_entry_sends_nothing(self):
        transport = FakeTransport()
        result = self.run_service(transport, cancel_requested=lambda: True)
        self.assertEqual(result["reason"], "cancelled")
        self.assertEqual(transport.actions, [])

    def test_cancel_during_action_wait_still_attempts_stop(self):
        transport = FakeTransport(enter_ack=False)
        result = self.run_service(transport, cancel_requested=lambda: bool(transport.writes))
        self.assertEqual(result["reason"], "cancelled")
        self.assertEqual(transport.actions, [0xF1, 0xFF])

    def test_cancel_after_progress_stops_instead_of_accepting_complete(self):
        cancelled = []
        transport = FakeTransport()
        result = self.run_service(transport,
            on_progress=lambda pct, status: cancelled.append(True),
            cancel_requested=lambda: bool(cancelled))
        self.assertFalse(result["ok"])
        self.assertEqual(result["reason"], "cancelled")
        self.assertTrue(result["stop"]["ok"])

    def test_cancellation_during_final_read_is_observed_before_success(self):
        cancelled = []

        def read_and_cancel(transport, timeout):
            packet = read_packet(transport, timeout)
            decoded = parse_packet(packet)
            if decoded["cmd_id"] == 0x30 and decoded["payload"] == b"\x64\x00":
                cancelled.append(True)
            return packet

        transport = FakeTransport()
        with patch("drone_service.gimbal_service.read_packet", side_effect=read_and_cancel):
            result = self.run_service(transport, cancel_requested=lambda: bool(cancelled))
        self.assertFalse(result["ok"])
        self.assertEqual(result["reason"], "cancelled")
        self.assertTrue(result["stop"]["ok"])

    def test_stop_failure_does_not_claim_clean_success(self):
        transport = FakeTransport(stop_ack=False)
        result = self.run_service(transport)
        self.assertTrue(result["calibration_completed"])
        self.assertFalse(result["ok"])
        self.assertEqual(result["reason"], "stop_failed")
        self.assertEqual(result["stop"]["reason"], "action_timeout")

    def test_foreign_and_corrupt_status_frames_cannot_complete(self):
        corrupt = bytearray(frame(b"\x32\x01", status=True))
        corrupt[-1] ^= 1
        transport = FakeTransport(states=((100, 0),), extra_frames=(
            frame(b"\x32\x01", status=True, sender=3), bytes(corrupt),
            frame(b"\x32\x01", status=True, command_id=0x31),
        ))
        result = self.run_service(transport)
        self.assertEqual(result["reason"], "zero_point_timeout")
        self.assertFalse(result["calibration_completed"])

    def test_callback_errors_do_not_interrupt_cleanup(self):
        def broken(*args):
            raise RuntimeError("UI callback failed")
        transport = FakeTransport()
        result = self.run_service(transport, on_progress=broken, log=broken)
        self.assertTrue(result["ok"])
        self.assertTrue(result["stop"]["ok"])

    def test_invalid_timeouts_are_rejected_before_io(self):
        for value in [0, -1, float("nan"), float("inf")]:
            with self.subTest(timeout=value):
                transport = FakeTransport()
                with self.assertRaises(ValueError):
                    self.run_service(transport, active_timeout=value)
                self.assertEqual(transport.actions, [])

    def test_short_write_reports_transport_error_and_attempts_cleanup(self):
        class ShortWrite(FakeTransport):
            def write(self, packet):
                count = super().write(packet)
                return count - 1 if len(self.writes) == 1 else count
        transport = ShortWrite()
        result = self.run_service(transport)
        self.assertFalse(result["ok"])
        self.assertEqual(result["reason"], "transport_error")
        self.assertEqual(transport.actions, [0xF1, 0xFF])

    def test_disconnect_is_reported_and_cleanup_is_attempted(self):
        class Disconnected(FakeTransport):
            failed = False

            def read(self, size):
                if self.actions == [0xF1, 0x0E] and not self.failed:
                    self.failed = True
                    raise OSError("Connection lost")
                return super().read(size)
        transport = Disconnected()
        result = self.run_service(transport)
        self.assertFalse(result["ok"])
        self.assertEqual(result["reason"], "transport_error")
        self.assertEqual(result["error"], "Connection lost")
        self.assertEqual(transport.actions, [0xF1, 0x0E, 0xFF])

    def test_keyboard_interrupt_propagates_after_cleanup(self):
        class Interrupted(FakeTransport):
            interrupted = False

            def read(self, size):
                if self.actions == [0xF1, 0x0E] and not self.interrupted:
                    self.interrupted = True
                    raise KeyboardInterrupt()
                return super().read(size)
        transport = Interrupted()
        with self.assertRaises(KeyboardInterrupt):
            self.run_service(transport)
        self.assertEqual(transport.actions, [0xF1, 0x0E, 0xFF])

    def test_buffer_drain_failure_prevents_entry(self):
        class DrainFailure(FakeTransport):
            def reset_input_buffer(self):
                raise OSError("Cannot discard stale frames")
        transport = DrainFailure()
        result = self.run_service(transport)
        self.assertEqual(result["reason"], "transport_error")
        self.assertEqual(transport.actions, [])

    def test_transport_without_buffer_reset_is_rejected_before_io(self):
        transport = FakeTransport()
        transport.reset_input_buffer = None
        with self.assertRaisesRegex(TypeError, "drain_input"):
            self.run_service(transport)
        self.assertEqual(transport.actions, [])


if __name__ == "__main__":
    unittest.main()
