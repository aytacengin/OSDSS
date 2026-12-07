"""Classic Joint/Linear service steps from the maintainer's desktop reference.

Sources (unchanged source hashes, not hardware verification):
* Moduller/kalibrasyon/gimbal_kalibrasyon.py:2180-2315,
  calib_steps_for / calibrate_joint;
  SHA256 6ea5733dd189961540a19e7a934b6a4f6e4f29f6fcc6a8fbf81779439ea9e23f.
* uygulama.py:10890-10961, _classic_gimbal_calibration_execute;
  SHA256 272623796ea81c5d61ecc673aadc44c1f0093d1e62b6996110e4dbecefcd4a20.

The source's elapsed-time/packet-count criterion advances the selected steps;
it does NOT prove successful calibration. Except for Spark, this port reports
completion_verified=False and ok=False: no terminal-result decoder for this
classic protocol is established by these sources. A completed observation has
status='unverified', not a calibration-success status.

Spark uses its model-specific JointCoarse/LinearHall commands and two-byte
terminal reports documented in o-gs/dji-firmware-tools, comm_og_service_tool.py.

Ordinary service packet fields and phase selection are preserved. Adaptations:
profile-based step selection, finite monotonic deadlines, mandatory fresh input,
endpoint filtering, checked writes and cooperative cancellation. A failed or
partial write is never retried because device execution may already have begun.
No factory/boot workflow, firmware operation or device-stop command is included.
"""

from itertools import count
import time
from types import MappingProxyType
from typing import Callable

from .camera_service.protocol import Dev, build_packet, parse_packet
from .camera_service.transport import CameraReadTransport, read_packet, validate_timeout
from .profiles import list_profiles

__all__ = ["CLASSIC_MODEL_STEPS", "classic_steps_for", "calibrate_classic_gimbal"]

# (Joint, Linear) action values. These are reference routing contexts, not a
# model/firmware support claim. The explicit source USB-product rule is below.
CLASSIC_MODEL_STEPS = MappingProxyType({
    profile.model_code: (1, 2) if profile.model_code in {"WM100", "WA140", "WA150"} else (0, 1)
    for profile in list_profiles() if profile.device_kind == "aircraft"
    and profile.capability("gimbal_calibration", "calibrate").status in {"experimental", "verified"}
})
_SEQUENCES = count(1)
_GIMBAL = 4


def check_gimbal_presence(transport, *, expected_model=None):
    """Use the desktop reference's health telemetry or read-only identity reply before motion."""
    def observe(command, duration):
        deadline = time.monotonic() + duration
        while (remaining := deadline - time.monotonic()) > 0:
            try:
                data = parse_packet(read_packet(transport, timeout=min(remaining, 0.55)))
            except (ValueError, TimeoutError):
                continue
            if (data["sender"], data["cmd_set"], data["cmd_id"]) != (_GIMBAL, 4, command):
                continue
            payload = data["payload"]
            if command == 5 and len(payload) > 2 and not (payload[2] & 1):
                return True
            if command == 0x1D and data["receiver"] == Dev.PC and payload:
                return True
        return False

    transport.drain_input()
    if expected_model == "WM100":
        # Spark responds to a direct gimbal GetVersion even when no 04/05
        # telemetry is broadcast and its 04/1D identity request is unsupported.
        from .common_queries import send_common_query, read_common_reply
        route = (Dev.PC, 0, _GIMBAL, 0)
        sequence = next(_SEQUENCES) & 0xFFFF
        send_common_query(transport, route, 1, sequence, b"")
        version = read_common_reply(transport, route, 1, sequence, time.monotonic() + 1.0)
        if version and len(version) >= 29 and version[0] == 0:
            return
    if observe(5, 3):
        return
    request = build_packet(Dev.PC, _GIMBAL, 4, 0x1D, b"\x43", seq=1, flags=0x40)
    if transport.write(request) != len(request) or not observe(0x1D, 2.5):
        raise ValueError("Gimbal did not answer its presence check")


def classic_steps_for(expected_model: str, *, selection: str = "both",
                      usb_pid: int | None = None) -> tuple[tuple[str, int], ...]:
    """Select the reference Joint/Linear steps for a catalogued aircraft.

    A known USB product ID of 0x0020 selects the source's newer two-step table.
    Other product IDs do not override the model table. The caller must supply
    the selected endpoint's real PID, never a guessed value, and independently
    verify that its aircraft identity matches expected_model before execution.
    """
    if not isinstance(expected_model, str) or expected_model.upper() not in CLASSIC_MODEL_STEPS:
        raise ValueError("Classic calibration requires an enabled aircraft profile")
    if selection not in {"joint", "linear", "both"}:
        raise ValueError("Select joint, linear or both")
    if usb_pid is not None and (type(usb_pid) is not int or not 0 <= usb_pid <= 0xFFFF):
        raise ValueError("USB product ID must be an unsigned 16-bit integer or None")
    actions = (1, 2) if usb_pid == 0x0020 else CLASSIC_MODEL_STEPS[expected_model.upper()]
    steps = tuple(zip(("joint", "linear"), actions))
    return steps if selection == "both" else tuple(step for step in steps if step[0] == selection)


class _StopObservation(Exception):
    def __init__(self, reason: str, message: str = ""):
        self.reason, self.message = reason, message


def calibrate_classic_gimbal(
    transport: CameraReadTransport,
    *,
    expected_model: str,
    selection: str = "both",
    usb_pid: int | None = None,
    timeout: float = 80.0,
    initial_timeout: float = 10.0,
    joint_duration: float = 25.0,
    linear_duration: float = 30.0,
    on_progress: Callable[[int, str], None] | None = None,
    log: Callable[[str], None] | None = None,
    on_observation: Callable[[dict], None] | None = None,
    cancel_requested: Callable[[], bool] | None = None,
) -> dict:
    """Run selected classic steps on a caller-owned exclusive connection.

    The caller verifies aircraft identity, obtains motion consent, and closes
    the connection after every outcome. This function neither opens nor closes
    it. read/write and input-drain calls must already have finite driver bounds.

    on_progress(percent, phase) reports *elapsed observation* progress, never a
    device-reported calibration percentage. The source's 12-second minimum per
    step is retained. 'both' advances only when the previous step's reference
    observation criterion is met. Matching replies are counted without guessing
    their payload semantics; none is treated as a successful terminal result.

    command_sent means at least one complete frame write was reported by the
    transport. command_may_have_been_sent also covers partial/failed writes.
    Cancellation stops observation and further steps, not device motion.
    device_stop_confirmed stays False; a sent command may still be running even
    when its observation window has finished. No firmware support is verified.
    """
    selected = classic_steps_for(expected_model, selection=selection, usb_pid=usb_pid)
    spark = expected_model.upper() == "WM100"
    timeout, initial_timeout = validate_timeout(timeout), validate_timeout(initial_timeout)
    durations = {"joint": max(12.0, validate_timeout(joint_duration)),
                 "linear": max(12.0, validate_timeout(linear_duration))}
    for callback in (on_progress, on_observation, log, cancel_requested):
        if callback is not None and not callable(callback):
            raise TypeError("Progress, log and cancellation callbacks must be callable")
    for method in ("read", "write"):
        if not callable(getattr(transport, method, None)):
            raise TypeError("Classic calibration requires bounded read() and write()")
    drain = getattr(transport, "drain_input", None)
    if not callable(drain):
        drain = getattr(transport, "reset_input_buffer", None)
    if not callable(drain):
        raise TypeError("Classic calibration requires drain_input() or reset_input_buffer()")

    started = time.monotonic()
    deadline = started + timeout
    steps = [{"phase": phase, "calibration_type": action,
              "observation_duration_seconds": durations[phase],
              "command_sent": False, "command_may_have_been_sent": False,
              "telemetry_observed": False, "response_observed": False,
              "stream_packets": 0, "response_packets": 0,
              "reference_heuristic_met": False, "completion_verified": False,
              "reason": "not_started", "elapsed_seconds": 0.0}
             for phase, action in selected]
    result = {"ok": False, "status": "not_started", "reason": "not_started",
              "expected_model": expected_model.upper(), "selection": selection,
              "usb_pid": usb_pid, "command_sent": False,
              "command_may_have_been_sent": False, "telemetry_observed": False,
              "response_observed": False, "reference_heuristic_met": False,
              "completion_verified": False, "device_stop_confirmed": False,
              "calibration_may_continue": False, "hardware_verified_in_osdss": False,
              "steps": steps, "elapsed_seconds": 0.0}

    def callback(fn, *args):
        if fn is not None:
            try:
                return fn(*args)
            except Exception as exc:
                raise _StopObservation("callback_error", str(exc)) from exc

    def check():
        if callback(cancel_requested):
            raise _StopObservation("cancelled")
        if time.monotonic() >= deadline:
            raise _StopObservation("timeout")

    def io(fn, *args):
        try:
            return fn(*args)
        except Exception as exc:
            raise _StopObservation("transport_error", str(exc)) from exc

    current = None
    step_started = None
    try:
        for index, step in enumerate(steps):
            current, step_started = step, None
            check()
            io(drain)
            check()
            packet = build_packet(sender=Dev.PC, receiver=_GIMBAL,
                                  cmd_set=4, cmd_id=8,
                                  payload=bytes((step["calibration_type"],)),
                                  seq=next(_SEQUENCES) & 0xFFFF, flags=0x20)
            step_started = time.monotonic()
            step["reason"] = "observing"
            step["command_may_have_been_sent"] = True
            written = io(transport.write, packet)
            if type(written) is not int or written != len(packet):
                raise _StopObservation("write_unconfirmed", "Transport did not confirm a full frame write")
            step["command_sent"] = True
            check()
            callback(log, f"Classic {step['phase']} command sent; observing reference traffic.")
            duration = step["observation_duration_seconds"] * (1.5 if spark else 1.0)
            last_progress = -1
            next_update = 0.0

            while True:
                check()
                now = time.monotonic()
                elapsed = now - step_started
                if on_observation and now >= next_update:
                    callback(on_observation, {"phase": step["phase"], "index": index, "total": len(steps),
                                              "elapsed": elapsed, "reports": step["response_packets"],
                                              "completed": index})
                    next_update = now + .25
                traffic = step["stream_packets"] > 0 or step["response_packets"] > 0
                if not traffic and elapsed >= initial_timeout:
                    raise _StopObservation("no_stream")
                if elapsed >= duration:
                    if spark:
                        raise _StopObservation("missing_completion_report")
                    if step["response_packets"] >= 1 or step["stream_packets"] >= 20:
                        step["reference_heuristic_met"] = True
                        step["reason"] = "reference_observation_complete"
                        step["elapsed_seconds"] = round(elapsed, 3)
                        callback(on_progress, int(100 * (index + 1) / len(steps)), step["phase"])
                        check()
                        callback(log, f"Classic {step['phase']} observation complete; calibration remains unverified.")
                        break
                    raise _StopObservation("insufficient_reference_traffic")

                if traffic:
                    percent = int((index * 100 + min(99, 100 * elapsed / duration)) / len(steps))
                    if percent != last_progress:
                        last_progress = percent
                        callback(on_progress, percent, step["phase"])
                        check()
                remaining = min(deadline - time.monotonic(), duration - elapsed)
                if not traffic:
                    remaining = min(remaining, initial_timeout - elapsed)
                if remaining <= 0:
                    continue
                try:
                    raw = read_packet(transport, timeout=min(0.25, remaining))
                except TimeoutError:
                    continue
                except ValueError:
                    continue  # Invalid framing cannot establish service evidence.
                except Exception as exc:
                    raise _StopObservation("transport_error", str(exc)) from exc
                check()  # Cancellation/deadline wins over data arriving in the same read.
                try:
                    frame = parse_packet(raw)
                except ValueError:
                    continue
                if (frame.get("sender") != _GIMBAL or frame.get("receiver") != Dev.PC
                        or frame.get("sender_index") != 0 or frame.get("receiver_index") != 0
                        or frame.get("cmd_set") != 4):
                    continue
                if frame.get("cmd_id") == 5:
                    step["stream_packets"] += 1
                    step["telemetry_observed"] = True
                elif frame.get("cmd_id") == 8:
                    step["response_packets"] += 1
                    step["response_observed"] = True
                    if spark:
                        terminal = b"\x10\x01" if step["phase"] == "joint" else b"\x28\x01"
                        if frame["payload"] == terminal:
                            step.update(completion_verified=True, reason="device_completed",
                                        elapsed_seconds=round(elapsed, 3))
                            callback(on_progress, int(100 * (index + 1) / len(steps)), step["phase"])
                            break

            callback(on_observation, {"phase": step["phase"], "index": index, "total": len(steps),
                                      "elapsed": step["elapsed_seconds"], "reports": step["response_packets"],
                                      "completed": index + 1})
        check()
        if all(step["completion_verified"] for step in steps):
            result.update(ok=True, status="completed", reason="device_completed", completion_verified=True)
        else:
            result.update(status="unverified", reason="reference_observation_complete")
    except _StopObservation as exc:
        result["status"] = "cancelled" if exc.reason == "cancelled" else "failed"
        result["reason"] = exc.reason
        if exc.message:
            result["error"] = exc.message
        if current is not None:
            current["reason"] = exc.reason
    finally:
        now = time.monotonic()
        if current is not None and step_started is not None:
            current["elapsed_seconds"] = round(now - step_started, 3)
        result["elapsed_seconds"] = round(now - started, 3)
        for field in ("command_sent", "command_may_have_been_sent",
                      "telemetry_observed", "response_observed"):
            result[field] = any(step[field] for step in steps)
        result["reference_heuristic_met"] = all(step["reference_heuristic_met"] for step in steps)
        result["calibration_may_continue"] = result["command_may_have_been_sent"] and not result["completion_verified"]
    return result
