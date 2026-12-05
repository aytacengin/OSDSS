"""Offline Android calibration protocol/state-machine tests; no device I/O."""

import json
import unittest
from unittest.mock import patch

from drone_service.advanced_gimbal_service import (
    RECOGNIZED_MODEL_CODES, calibrate_advanced_gimbal,
)
from drone_service.camera_service.protocol import build_packet, parse_packet


def state(stage, value, extra=b"", **options):
    defaults = dict(sender=4, receiver=2, cmd_set=4, cmd_id=48,
                    payload=bytes((stage, value)) + extra)
    defaults.update(options)
    return build_packet(**defaults)


def identity(payload=b"WM162", *, cmd_id=130):
    return build_packet(3, 2, 0, cmd_id, payload=payload, flags=0x80)


class Clock:
    def __init__(self):
        self.now = 0.0

    def __call__(self):
        return self.now


class FakeRelay:
    def __init__(self, clock, *, frames=None, model_response=None, ack=True):
        self.clock = clock
        self.frames = [state(1, 1), state(28, 0)] if frames is None else frames
        self.model_response = identity() if model_response is None else model_response
        self.ack = ack
        self.ack_code = 0
        self.ack_options = {}
        self.writes = []
        self.queue = []
        self.drains = 0
        self.sent_identity = False
        self.partial_trigger = False
        self.trigger_error = None
        self.drain_error_at = None
        self.closed = False

    def drain_input(self):
        self.drains += 1
        if self.drain_error_at == self.drains:
            raise OSError("cannot drain selected relay")
        self.queue.clear()

    def write(self, raw):
        frame = parse_packet(raw)
        self.writes.append(frame)
        if (frame["cmd_set"], frame["cmd_id"]) == (0, 1) and not self.sent_identity:
            self.sent_identity = True
            self.queue.append(self.model_response)
        if (frame["cmd_set"], frame["cmd_id"]) == (4, 8):
            if self.trigger_error:
                raise self.trigger_error
            if self.partial_trigger:
                return len(raw) - 1
            if self.ack:
                defaults = dict(sender=4, receiver=2, cmd_set=4, cmd_id=8,
                                seq=frame["seq"], flags=0x80,
                                payload=bytes((self.ack_code,)))
                defaults.update(self.ack_options)
                self.queue.append(build_packet(**defaults))
            self.queue.extend(self.frames)
        return len(raw)

    def read(self, size):
        item = self.queue.pop(0) if self.queue else b""
        delay = 0.1
        if isinstance(item, tuple):
            delay, item = item
        self.clock.now += delay
        if isinstance(item, BaseException):
            raise item
        if isinstance(item, bytes) and len(item) > size:
            self.queue.insert(0, (0.0, item[size:]))
            item = item[:size]
        return item

    @property
    def triggers(self):
        return [item for item in self.writes if item["cmd_set"] == 4]


class AdvancedGimbalTests(unittest.TestCase):
    def setUp(self):
        self.clock = Clock()
        self.patcher = patch("drone_service.advanced_gimbal_service.time.monotonic", self.clock)
        self.patcher.start()
        self.addCleanup(self.patcher.stop)

    def run_service(self, relay, **options):
        defaults = dict(expected_model="WM162", confirm_motion=True)
        defaults.update(options)
        return calibrate_advanced_gimbal(relay, **defaults)

    def test_actual_trigger_and_multistage_completion(self):
        relay = FakeRelay(self.clock, frames=[state(1, 1), state(2, 2), state(3, 129), state(4, 0)])
        events = []
        result = self.run_service(relay, on_event=events.append)
        self.assertTrue(result.ok)
        self.assertTrue(result.calibration_completed)
        self.assertTrue(result.ack_received)
        self.assertEqual(result.model_code, "WM162")
        self.assertEqual(result.status, "completed")
        self.assertEqual(result.progress_percent, 100)
        self.assertFalse(result.calibration_may_continue)
        self.assertFalse(result.device_stop_confirmed)
        self.assertEqual(relay.drains, 2)
        self.assertEqual(len(relay.triggers), 1)
        trigger = relay.triggers[0]
        self.assertEqual((trigger["sender"], trigger["receiver"], trigger["cmd_id"], trigger["payload"]),
                         (2, 4, 8, b"\x71"))
        self.assertEqual([event.kind for event in events],
                         ["detecting", "starting", "running", "vertical_required", "running", "completed"])
        self.assertIn("vertically", events[3].message)
        self.assertEqual(json.loads(json.dumps(result.to_dict()))["status"], "completed")
        self.assertFalse(relay.closed, "Caller owns and closes the relay.")

    def test_confirmation_and_model_validation_happen_before_io(self):
        for options in ({"confirm_motion": False}, {"confirm_motion": 1},
                        {"expected_model": "WA1617"}, {"expected_model": None},
                        {"timeout": float("nan")}, {"timeout": 0},
                        {"on_event": "not callable"}):
            relay = FakeRelay(self.clock)
            with self.subTest(options=options), self.assertRaises((TypeError, ValueError)):
                self.run_service(relay, **options)
            self.assertEqual(relay.writes, [])
            self.assertEqual(relay.drains, 0)
        self.assertEqual(len(RECOGNIZED_MODEL_CODES), 23)

    def test_missing_freshness_method_is_rejected_before_io(self):
        relay = FakeRelay(self.clock)
        relay.drain_input = None
        with self.assertRaises(TypeError):
            self.run_service(relay)
        self.assertEqual(relay.writes, [])

    def test_reset_input_buffer_is_supported(self):
        relay = FakeRelay(self.clock)
        relay.reset_input_buffer = relay.drain_input
        relay.drain_input = None
        self.assertTrue(self.run_service(relay).ok)

    def test_exact_model_mismatch_and_ambiguous_codes_never_trigger(self):
        for response in (identity(b"WM231"), identity(b"WM162 WM231"),
                         identity() + identity(b"WM232")):
            relay = FakeRelay(self.clock, model_response=response)
            result = self.run_service(relay)
            self.assertEqual(result.status, "model_mismatch")
            self.assertFalse(result.trigger_sent)
            self.assertFalse(result.calibration_may_continue)
            self.assertEqual(relay.triggers, [])
            self.assertTrue(result.identity_frame_hex)

    def test_prefix_is_not_an_exact_model_match(self):
        relay = FakeRelay(self.clock, model_response=identity(b"WM1617"))
        result = self.run_service(relay, expected_model="WM161")
        self.assertEqual(result.status, "model_mismatch")
        self.assertEqual(relay.triggers, [])

    def test_no_identity_or_controller_version_never_triggers(self):
        for response in (b"", identity(b"RC WM162", cmd_id=1), state(1, 1),
                         identity(b"prefixWM162suffix")):
            relay = FakeRelay(self.clock, model_response=response)
            self.assertEqual(self.run_service(relay).status, "identity_timeout")
            self.assertEqual(relay.triggers, [])

    def test_alternate_source_identity_response_and_case_are_recognized(self):
        relay = FakeRelay(self.clock, model_response=identity(b"model=wm162", cmd_id=129))
        self.assertTrue(self.run_service(relay, expected_model=" wm162 ").ok)

    def test_fragmented_noisy_and_corrupt_packets_resynchronize(self):
        active = state(1, 1)
        corrupt = bytearray(state(2, 0))
        corrupt[-1] ^= 1
        relay = FakeRelay(self.clock, frames=[b"relay noise" + active[:3],
                        active[3:8], active[8:] + bytes(corrupt), state(3, 0)], ack=False)
        result = self.run_service(relay)
        self.assertTrue(result.ok)
        self.assertFalse(result.ack_received)
        self.assertEqual(result.stage, 3)

    def test_ack_is_correlated_but_not_a_completion(self):
        for overrides in ({"seq": 99}, {"sender": 3}, {"receiver": 3},
                          {"sender_index": 1}, {"receiver_index": 1}, {"flags": 0}):
            relay = FakeRelay(self.clock, frames=[])
            relay.ack_options = overrides
            result = self.run_service(relay)
            self.assertEqual(result.status, "start_timeout")
            self.assertFalse(result.ack_received)
            self.assertFalse(result.ok)
        relay = FakeRelay(self.clock, frames=[])
        result = self.run_service(relay)
        self.assertTrue(result.ack_received)
        self.assertEqual(result.status, "start_timeout")
        self.assertTrue(result.calibration_may_continue)

    def test_nonzero_ack_is_reported_on_start_failure(self):
        relay = FakeRelay(self.clock, frames=[])
        relay.ack_code = 23
        result = self.run_service(relay)
        self.assertEqual(result.status, "start_timeout")
        self.assertEqual(result.ack_code, 23)
        self.assertIn("23", result.message)

    def test_initial_done_and_vertical_only_never_mean_success(self):
        relay = FakeRelay(self.clock, frames=[state(0, 0)] * 60)
        result = self.run_service(relay)
        self.assertEqual(result.status, "start_timeout")
        self.assertFalse(result.calibration_completed)
        relay = FakeRelay(self.clock, frames=[state(1, 2), state(2, 0)])
        result = self.run_service(relay, timeout=2)
        self.assertEqual(result.status, "timeout")
        self.assertFalse(result.calibration_completed)

    def test_movement_then_done_cannot_falsely_complete(self):
        relay = FakeRelay(self.clock, frames=[state(1, 10), state(2, 0)])
        result = self.run_service(relay)
        self.assertEqual(result.status, "movement_timeout")
        self.assertFalse(result.ok)

    def test_failure_reports_raw_device_state(self):
        relay = FakeRelay(self.clock, frames=[state(1, 3, bytes((23,)))])
        result = self.run_service(relay)
        self.assertEqual(result.status, "device_failed")
        self.assertIn("low battery", result.message)
        self.assertEqual(result.last_state_payload_hex, "010317")
        self.assertFalse(result.ok)

    def test_progress_counts_unique_stages_and_is_capped(self):
        frames = [state(1, 1), state(1, 129)] + [state(i, 1) for i in range(2, 40)]
        frames.append(state(40, 0))
        events = []
        result = self.run_service(FakeRelay(self.clock, frames=frames), on_event=events.append)
        self.assertTrue(result.ok)
        running = [event for event in events if event.kind == "running"]
        self.assertEqual(running[0].progress_percent, running[1].progress_percent)
        self.assertEqual(max(event.progress_percent for event in running), 95)

    def test_keepalive_and_hard_deadline_with_continuing_states(self):
        relay = FakeRelay(self.clock, frames=[state(1, 1)] * 100)
        result = self.run_service(relay, timeout=2)
        self.assertEqual(result.status, "timeout")
        self.assertLessEqual(result.elapsed_seconds, 2.2)
        self.assertTrue(any(frame["cmd_set"] == 0 and frame["cmd_id"] == 1
                            for frame in relay.writes[9:]))
        self.assertEqual(len(relay.triggers), 1)

    def test_link_loss_after_activity(self):
        relay = FakeRelay(self.clock, frames=[state(1, 1)])
        result = self.run_service(relay)
        self.assertEqual(result.status, "link_lost")
        self.assertTrue(result.calibration_may_continue)

    def test_cancellation_before_trigger_and_after_running_does_not_send_stop(self):
        relay = FakeRelay(self.clock)
        result = self.run_service(relay, cancelled=lambda: True)
        self.assertEqual(result.status, "cancelled")
        self.assertFalse(result.calibration_may_continue)
        self.assertEqual(relay.writes, [])
        cancelled = [False]
        def event(value):
            if value.kind == "running":
                cancelled[0] = True
        relay = FakeRelay(self.clock)
        result = self.run_service(relay, on_event=event, cancelled=lambda: cancelled[0])
        self.assertEqual(result.status, "cancelled")
        self.assertTrue(result.calibration_may_continue)
        self.assertFalse(result.device_stop_confirmed)
        self.assertEqual(len(relay.triggers), 1)

    def test_keyboard_interrupt_returns_uncertain_device_state(self):
        relay = FakeRelay(self.clock, frames=[KeyboardInterrupt()])
        result = self.run_service(relay)
        self.assertEqual(result.status, "cancelled")
        self.assertTrue(result.calibration_may_continue)
        self.assertEqual(len(relay.triggers), 1)

    def test_cancel_from_event_wins_over_done_in_the_same_read(self):
        cancellation = [False]
        def event(value):
            if value.kind == "running":
                cancellation[0] = True
        relay = FakeRelay(self.clock, frames=[state(1, 1) + state(2, 0)])
        result = self.run_service(relay, on_event=event, cancelled=lambda: cancellation[0])
        self.assertEqual(result.status, "cancelled")
        self.assertFalse(result.calibration_completed)

    def test_late_identity_cannot_start_calibration(self):
        relay = FakeRelay(self.clock, model_response=(3.0, identity()))
        result = self.run_service(relay)
        self.assertEqual(result.status, "identity_timeout")
        self.assertEqual(relay.triggers, [])

    def test_partial_write_and_disconnect_do_not_report_success(self):
        relay = FakeRelay(self.clock)
        relay.partial_trigger = True
        result = self.run_service(relay)
        self.assertEqual(result.status, "transport_error")
        self.assertFalse(result.trigger_sent)
        self.assertTrue(result.calibration_may_continue)
        relay = FakeRelay(self.clock, frames=[OSError("relay disconnected")])
        result = self.run_service(relay)
        self.assertEqual(result.status, "transport_error")
        self.assertIn("disconnected", result.message)

    def test_drain_failure_never_triggers(self):
        for occurrence in (1, 2):
            relay = FakeRelay(self.clock)
            relay.drain_error_at = occurrence
            result = self.run_service(relay)
            self.assertEqual(result.status, "transport_error")
            self.assertEqual(relay.triggers, [])

    def test_identity_phase_state_is_discarded_before_trigger(self):
        relay = FakeRelay(self.clock, model_response=identity() + state(1, 1),
                         frames=[state(28, 0)])
        result = self.run_service(relay)
        self.assertEqual(result.status, "start_timeout")
        self.assertFalse(result.ok)

    def test_callback_failure_is_observable(self):
        def broken(event):
            if event.kind == "vertical_required":
                raise RuntimeError("operator prompt unavailable")
        relay = FakeRelay(self.clock, frames=[state(2, 2)])
        result = self.run_service(relay, on_event=broken)
        self.assertEqual(result.status, "callback_error")
        self.assertIn("prompt unavailable", result.message)
        self.assertTrue(result.calibration_may_continue)

    def test_bad_crc_and_wrong_commands_do_not_supply_activity(self):
        raw = bytearray(state(1, 1))
        raw[-2] ^= 1
        relay = FakeRelay(self.clock, frames=[bytes(raw), state(2, 1, cmd_set=3),
                                            state(3, 1, cmd_id=49), state(28, 0)])
        result = self.run_service(relay)
        self.assertEqual(result.status, "start_timeout")
        self.assertFalse(result.calibration_completed)

    def test_alternate_status_sender_follows_source_relay_contract(self):
        relay = FakeRelay(self.clock, frames=[state(1, 1, sender=12), state(2, 0, sender=12)])
        self.assertTrue(self.run_service(relay).ok)

    def test_read_timeout_is_waited_but_invalid_read_type_fails(self):
        relay = FakeRelay(self.clock, frames=[TimeoutError(), state(1, 1), state(2, 0)])
        self.assertTrue(self.run_service(relay).ok)
        relay = FakeRelay(self.clock, frames=[None])
        self.assertEqual(self.run_service(relay).status, "transport_error")


if __name__ == "__main__":
    unittest.main()
