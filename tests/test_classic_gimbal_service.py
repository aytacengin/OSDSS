"""Offline classic-calibration tests. No device discovery, open or driver calls."""

import unittest
from unittest.mock import patch

from drone_service.camera_service.protocol import Dev, build_packet, parse_packet
from drone_service.classic_gimbal_service import (
    CLASSIC_MODEL_STEPS, calibrate_classic_gimbal, classic_steps_for,
)


class Clock:
    def __init__(self):
        self.now = 0.0

    def __call__(self):
        self.now += 0.005
        return self.now


def reply(*, command=8, payload=b"\x00", sender=4, receiver=Dev.PC,
          receiver_index=0):
    return build_packet(sender=sender, receiver=receiver, receiver_index=receiver_index,
                        cmd_set=4, cmd_id=command, payload=payload, flags=0x80)


class FakeTransport:
    def __init__(self, responses=None, *, stale=b"", write_result="complete",
                 write_error=None, read_error=None, drain_error=None):
        self.responses = [[reply()]] if responses is None else responses
        self.buffer = bytearray(stale)
        self.writes = []
        self.drains = 0
        self.closes = 0
        self.write_result = write_result
        self.write_error, self.read_error, self.drain_error = write_error, read_error, drain_error
        self.on_read = None

    def drain_input(self):
        self.drains += 1
        if self.drain_error:
            raise self.drain_error
        self.buffer.clear()

    def write(self, packet):
        self.writes.append(packet)
        if self.write_error:
            raise self.write_error
        index = len(self.writes) - 1
        if index < len(self.responses):
            for response in self.responses[index]:
                self.buffer.extend(response)
        return len(packet) if self.write_result == "complete" else self.write_result

    def read(self, size):
        if self.read_error:
            raise self.read_error
        result = bytes(self.buffer[:size])
        del self.buffer[:size]
        if self.on_read:
            self.on_read()
        return result

    def close(self):
        self.closes += 1


class ClassicGimbalTests(unittest.TestCase):
    def run_service(self, transport, **options):
        defaults = {"expected_model": "WM162", "selection": "joint", "timeout": 40.0,
                    "initial_timeout": 2.0, "joint_duration": 12.0, "linear_duration": 12.0}
        defaults.update(options)
        with patch("drone_service.classic_gimbal_service.time.monotonic", side_effect=Clock()):
            return calibrate_classic_gimbal(transport, **defaults)

    def test_spark_requires_specific_completion_for_each_phase(self):
        updates = []
        transport = FakeTransport([[reply(payload=b"\x10\x07"), reply(payload=b"\x10\x01")],
                                   [reply(payload=b"\x28\x0d"), reply(payload=b"\x28\x01")]])
        result = self.run_service(transport, expected_model="WM100", selection="both",
                                  on_observation=updates.append)
        self.assertTrue(result["completion_verified"])
        self.assertTrue(result["ok"])
        self.assertEqual([parse_packet(p)["payload"] for p in transport.writes], [b"\x01", b"\x02"])
        self.assertEqual([u["completed"] for u in updates if u["completed"] > u["index"]], [1, 2])
        wrong = FakeTransport([[reply(payload=b"\x28\x01")]])
        result = self.run_service(wrong, expected_model="WM100", selection="both")
        self.assertFalse(result["ok"])
        self.assertFalse(result["completion_verified"])
        self.assertEqual(len(wrong.writes), 1)

    def test_explicit_model_mapping_and_source_pid_override(self):
        for model in ("WM231", "WM232", "WM162", "WM260"):
            self.assertEqual(classic_steps_for(model), (("joint", 0), ("linear", 1)))
            self.assertEqual(classic_steps_for(model, usb_pid=0x0020), (("joint", 1), ("linear", 2)))
        self.assertEqual(classic_steps_for("WM100"), (("joint", 1), ("linear", 2)))
        self.assertEqual(classic_steps_for("WA140"), (("joint", 1), ("linear", 2)))
        self.assertEqual(classic_steps_for("WA150"), (("joint", 1), ("linear", 2)))
        self.assertEqual(classic_steps_for("wm162", selection="linear"), (("linear", 1),))
        with self.assertRaises(TypeError):
            CLASSIC_MODEL_STEPS["WM162"] = (1, 2)

    def test_invalid_context_and_options_cannot_write(self):
        invalid = [{"expected_model": value} for value in ("", "WM9999", "RC2", "Mini 3 Pro", None)]
        invalid += [{"selection": "automatic"}, {"usb_pid": True}, {"usb_pid": -1},
                    {"usb_pid": 65536}, {"on_progress": 3}]
        for key in ("timeout", "initial_timeout", "joint_duration", "linear_duration"):
            invalid.extend({key: value} for value in (0, -1, float("inf"), float("nan")))
        for options in invalid:
            transport = FakeTransport()
            with self.subTest(options=options), self.assertRaises((ValueError, TypeError)):
                self.run_service(transport, **options)
            self.assertEqual(transport.writes, [])
            self.assertEqual(transport.drains, 0)

    def test_missing_fresh_input_boundary_is_rejected(self):
        transport = FakeTransport()
        transport.drain_input = None
        with self.assertRaises(TypeError):
            self.run_service(transport)
        self.assertEqual(transport.writes, [])

    def test_reference_observation_models_emit_only_selected_steps(self):
        # Spark has its own terminal-report tests above.
        for model in CLASSIC_MODEL_STEPS.keys() - {"WM100"}:
            for selection in ("joint", "linear", "both"):
                with self.subTest(model=model, selection=selection):
                    selected = classic_steps_for(model, selection=selection)
                    transport = FakeTransport(responses=[[reply()] for _ in selected])
                    result = self.run_service(transport, expected_model=model, selection=selection)
                    frames = [parse_packet(packet) for packet in transport.writes]
                    self.assertEqual([frame["payload"][0] for frame in frames], [step[1] for step in selected])
                    self.assertTrue(all((frame["sender"], frame["receiver"], frame["cmd_set"],
                                         frame["cmd_id"], frame["flags"]) == (Dev.PC, 4, 4, 8, 0x20)
                                        for frame in frames))
                    self.assertEqual(result["status"], "unverified")
                    self.assertTrue(result["reference_heuristic_met"])
                    self.assertTrue(result["command_sent"])
                    self.assertFalse(result["completion_verified"])
                    self.assertFalse(result["ok"])
                    self.assertEqual(transport.drains, len(selected))
                    self.assertEqual(transport.closes, 0)

    def test_twenty_fresh_stream_frames_meet_observation_but_never_verify_completion(self):
        transport = FakeTransport(responses=[[reply(command=5) for _ in range(20)]])
        result = self.run_service(transport)
        self.assertTrue(result["telemetry_observed"])
        self.assertEqual(result["steps"][0]["stream_packets"], 20)
        self.assertFalse(result["response_observed"])
        self.assertEqual(result["status"], "unverified")
        self.assertFalse(result["ok"])
        self.assertFalse(result["completion_verified"])
        self.assertTrue(result["calibration_may_continue"])

    def test_arbitrary_reply_payload_is_not_interpreted_as_success(self):
        result = self.run_service(FakeTransport(responses=[[reply(payload=b"\xff")]]))
        self.assertTrue(result["response_observed"])
        self.assertFalse(result["completion_verified"])
        self.assertFalse(result["ok"])

    def test_too_few_packets_stop_before_the_second_step(self):
        transport = FakeTransport(responses=[[reply(command=5) for _ in range(19)], [reply()]])
        result = self.run_service(transport, selection="both")
        self.assertEqual(result["reason"], "insufficient_reference_traffic")
        self.assertEqual(len(transport.writes), 1)
        self.assertEqual(result["steps"][1]["reason"], "not_started")

    def test_stale_or_unrelated_frames_cannot_establish_observation(self):
        corrupt = reply()[:-1] + bytes([reply()[-1] ^ 0xFF])
        cases = [[], [reply(sender=3)], [reply(receiver=3)], [reply(receiver_index=1)],
                 [reply(command=0x30, payload=b"\x64\x00")], [corrupt]]
        for frames in cases:
            with self.subTest(frames=frames):
                transport = FakeTransport(responses=[frames, [reply()]], stale=reply())
                result = self.run_service(transport, selection="both")
                self.assertEqual(result["reason"], "no_stream")
                self.assertFalse(result["telemetry_observed"])
                self.assertFalse(result["response_observed"])
                self.assertEqual(len(transport.writes), 1)

    def test_transport_failures_and_unconfirmed_writes_are_not_retried(self):
        cases = [(FakeTransport(write_error=OSError("unplugged")), "transport_error"),
                 (FakeTransport(read_error=OSError("read failed")), "transport_error"),
                 (FakeTransport(write_result=1), "write_unconfirmed"),
                 (FakeTransport(write_result=None), "write_unconfirmed")]
        for transport, reason in cases:
            with self.subTest(reason=reason):
                result = self.run_service(transport, selection="both")
                self.assertEqual(result["reason"], reason)
                self.assertEqual(len(transport.writes), 1)
                self.assertTrue(result["command_may_have_been_sent"])
                self.assertTrue(result["calibration_may_continue"])
                self.assertFalse(result["device_stop_confirmed"])

    def test_failed_drain_or_precancel_does_not_send_a_command(self):
        transport = FakeTransport(drain_error=OSError("cannot drain"))
        result = self.run_service(transport)
        self.assertEqual(result["reason"], "transport_error")
        self.assertEqual(transport.writes, [])
        transport = FakeTransport()
        result = self.run_service(transport, cancel_requested=lambda: True)
        self.assertEqual(result["status"], "cancelled")
        self.assertEqual(transport.writes, [])
        self.assertFalse(result["calibration_may_continue"])

    def test_cancellation_during_read_cannot_start_next_step_or_accept_completion(self):
        cancelled = [False]
        transport = FakeTransport(responses=[[reply()], [reply()]])
        transport.on_read = lambda: cancelled.__setitem__(0, True)
        result = self.run_service(transport, selection="both", cancel_requested=lambda: cancelled[0])
        self.assertEqual(result["status"], "cancelled")
        self.assertEqual(len(transport.writes), 1)
        self.assertFalse(result["reference_heuristic_met"])
        self.assertFalse(result["device_stop_confirmed"])

    def test_cancellation_between_observation_windows_prevents_second_write(self):
        cancelled = [False]
        transport = FakeTransport(responses=[[reply()], [reply()]])
        def progress(percent, phase):
            if percent == 50:
                cancelled[0] = True
        result = self.run_service(transport, selection="both", on_progress=progress,
                                  cancel_requested=lambda: cancelled[0])
        self.assertEqual(result["status"], "cancelled")
        self.assertEqual(len(transport.writes), 1)
        self.assertFalse(result["ok"])

    def test_overall_deadline_bounds_an_otherwise_active_observation(self):
        result = self.run_service(FakeTransport(), timeout=1.0)
        self.assertEqual(result["reason"], "timeout")
        self.assertFalse(result["reference_heuristic_met"])
        self.assertTrue(result["command_sent"])

    def test_progress_is_explicit_observation_and_callback_failure_stops_sequence(self):
        progress = []
        result = self.run_service(FakeTransport(), on_progress=lambda pct, phase: progress.append((pct, phase)))
        self.assertEqual(progress[-1], (100, "joint"))
        self.assertFalse(result["completion_verified"])
        transport = FakeTransport(responses=[[reply()], [reply()]])
        def failing_progress(*args):
            raise RuntimeError("UI callback failed")
        result = self.run_service(transport, selection="both", on_progress=failing_progress)
        self.assertEqual(result["reason"], "callback_error")
        self.assertEqual(len(transport.writes), 1)
        self.assertTrue(result["calibration_may_continue"])


if __name__ == "__main__":
    unittest.main()
