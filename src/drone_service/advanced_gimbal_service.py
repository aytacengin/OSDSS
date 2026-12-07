"""Android advanced gimbal calibration through an already authorized relay.

Ported from digitech-gimbal MainActivity.runWorker/detect and CalibrationPackets.
The active MainActivity.smali SHA-256 is
9ce3b73d92efb9fd9912d900cde19ec5e8e9e865e838c2f1efbbd445a5e03bf4.
No Android application, native library, factory/debug access or boot workflow is
needed by this module. Recognition codes are not hardware compatibility claims.

The caller owns an exclusive, open raw-DUML relay transport with bounded
read(size), write(frame), and drain_input() or reset_input_buffer(). Local TCP
envelopes belong to the transport adapter, never to this engine. Direct aircraft
COM/USB compatibility has not been established by the Android reference.

Adaptations: explicit model/motion gates, error propagation, bounded buffering,
monotonic overall deadline, correlated acknowledgments, and completion only
after a running state. Unlike the reference, movement or idle alone cannot count
as successful progress. Cancellation only stops monitoring: the reference has
no device abort command. The caller closes the transport after every outcome.
"""

from dataclasses import asdict, dataclass
import re
import time
from typing import Callable

from .camera_service.protocol import build_packet, crc8, parse_packet
from .camera_service.transport import CameraReadTransport, validate_timeout

__all__ = ["AdvancedGimbalEvent", "AdvancedGimbalResult", "RECOGNIZED_MODEL_CODES", "SUPPORTED_MODEL_CODES",
           "calibrate_advanced_gimbal"]

# Names intentionally omitted: this is the source's recognition set, not a
# per-model operation allowlist or a hardware/firmware support matrix.
RECOGNIZED_MODEL_CODES = frozenset({
    "WM160", "WM231", "WM232", "WM161", "WM260", "WM1605", "WM162",
    "WM2605", "WM261", "WM163", "WM1615", "WM1617", "WA233", "WA234",
    "WA140", "WA150", "WA151", "WA152", "WA341", "WA521", "WA141",
    "WA020", "WA530",
})
# Maintainer's service list. The Android detection list above has a different purpose.
SUPPORTED_MODEL_CODES = frozenset({
    "WA140", "WA150", "WA521", "WA020", "WA141", "WA520", "WA151", "WA152",
    "WM260", "WM2605", "WM261", "WM265E", "WM265T", "WM265M", "WA341",
    "WA233", "WA234", "WA345T",
})
_MODEL = re.compile(rb"(?<![A-Z0-9])W[AM][0-9]{3,4}[A-Z]?(?![A-Z0-9])", re.I)
_REASONS = {4: "timed out", 10: "aircraft moved / not static",
            11: "aircraft not level", 17: "save failed", 21: "gimbal was touched",
            22: "motors running", 23: "low battery"}
_IDENTITY_TIMEOUT = 2.5
_START_TIMEOUT = 5.0
_LINK_TIMEOUT = 8.0
_MOVEMENT_TIMEOUT = 6.0
_KEEPALIVE = 0.5


@dataclass(frozen=True)
class AdvancedGimbalEvent:
    kind: str
    message: str
    stage: int | None = None
    state: int | None = None
    progress_percent: int | None = None


@dataclass
class AdvancedGimbalResult:
    ok: bool = False
    status: str = "not_started"
    expected_model: str = ""
    model_code: str | None = None
    trigger_sent: bool = False
    ack_received: bool = False
    ack_code: int | None = None
    calibration_completed: bool = False
    device_stop_confirmed: bool = False
    calibration_may_continue: bool = False
    progress_percent: int = 0
    stage: int | None = None
    state: int | None = None
    message: str = ""
    elapsed_seconds: float = 0.0
    identity_payload_hex: str = ""
    identity_frame_hex: str = ""
    last_state_payload_hex: str = ""

    def to_dict(self) -> dict:
        return asdict(self)


class _Cancelled(Exception):
    pass


class _TransportFailure(Exception):
    pass


class _CallbackFailure(Exception):
    pass


class _FrameStream:
    """Resynchronize fragmented relay traffic while retaining bounded state."""

    def __init__(self):
        self.pending = bytearray()

    def feed(self, data: bytes) -> list[tuple[bytes, dict]]:
        if len(self.pending) + len(data) > 131072:
            raise _TransportFailure("Relay receive buffer exceeded its limit.")
        self.pending.extend(data)
        frames = []
        while len(self.pending) >= 4:
            size = self.pending[1] | ((self.pending[2] & 3) << 8)
            if (self.pending[0] != 0x55 or not 13 <= size <= 1023
                    or crc8(self.pending[:3]) != self.pending[3]):
                del self.pending[0]
                continue
            if len(self.pending) < size:
                break
            raw = bytes(self.pending[:size])
            try:
                frame = parse_packet(raw)
            except ValueError:
                del self.pending[0]
                continue
            del self.pending[:size]
            frames.append((raw, frame))
        return frames


def calibrate_advanced_gimbal(
    transport: CameraReadTransport,
    *,
    expected_model: str,
    confirm_motion: bool = False,
    on_event: Callable[[AdvancedGimbalEvent], None] | None = None,
    cancelled: Callable[[], bool] | None = None,
    timeout: float = 180.0,
) -> AdvancedGimbalResult:
    """Run the source's multi-stage calibration and report physical prompts.

    Requires an aircraft linked to an authorized controller relay, with DJI Fly
    closed and the aircraft initially flat, level and still. The operator must
    observe ``on_event`` (especially ``vertical_required``), keep the gimbal
    clear and keep motors stopped. Reads, writes, drains and callbacks must
    return promptly; this function cannot interrupt a blocked driver/callback.

    Exact model recognition is a precondition, not verified hardware support.
    Source status messages do not carry a verified session identifier: use an
    exclusive relay and never run another calibration concurrently. ACK alone,
    vertical-only telemetry, movement and initial idle are not completion.

    ``cancelled()`` and KeyboardInterrupt stop observation without issuing any
    device stop command. Transport/callback failures are returned with uncertain
    device state after a trigger attempt. No transport is opened or closed here.
    """
    timeout = validate_timeout(timeout)
    if confirm_motion is not True:
        raise ValueError("Advanced gimbal motion must be explicitly confirmed.")
    if not isinstance(expected_model, str):
        raise ValueError("An explicit source-recognized aircraft model is required.")
    expected_model = expected_model.strip().upper()
    if expected_model not in SUPPORTED_MODEL_CODES:
        raise ValueError("Advanced calibration is unavailable for this aircraft model.")
    for callback in (on_event, cancelled):
        if callback is not None and not callable(callback):
            raise TypeError("Event and cancellation callbacks must be callable.")
    drain = getattr(transport, "drain_input", None)
    if not callable(drain):
        drain = getattr(transport, "reset_input_buffer", None)
    if not callable(drain):
        raise TypeError("Advanced calibration requires drain_input() or reset_input_buffer().")

    result = AdvancedGimbalResult(expected_model=expected_model)
    began = time.monotonic()
    deadline = began + timeout
    sequence = 0x4000
    stream = _FrameStream()
    trigger_attempted = False

    def finish(status: str, message: str) -> None:
        result.status, result.message = status, message

    def emit(kind: str, message: str, *, stage=None, state=None, progress=None):
        if on_event is not None:
            try:
                on_event(AdvancedGimbalEvent(kind, message, stage, state, progress))
            except Exception as exc:
                raise _CallbackFailure(str(exc)) from exc

    def check_cancel():
        if cancelled is not None:
            try:
                requested = cancelled()
            except Exception as exc:
                raise _CallbackFailure(str(exc)) from exc
            if requested:
                raise _Cancelled()

    def fresh_input():
        try:
            drain()
        except Exception as exc:
            raise _TransportFailure(str(exc)) from exc
        stream.pending.clear()

    def send(receiver, cmd_set, cmd_id, payload=b"") -> int:
        nonlocal sequence, trigger_attempted
        check_cancel()
        sequence = (sequence + 1) & 0xFFFF
        packet = build_packet(2, receiver, cmd_set, cmd_id, payload,
                              seq=sequence, flags=0x40)
        if (receiver, cmd_set, cmd_id) == (4, 4, 8):
            # A driver failure can occur after transmitting bytes, so retain
            # uncertainty from the actual write attempt onward.
            trigger_attempted = True
        try:
            written = transport.write(packet)
        except Exception as exc:
            raise _TransportFailure(str(exc)) from exc
        if written is not None and written != len(packet):
            raise _TransportFailure("Incomplete relay request write.")
        return sequence

    def receive():
        try:
            data = transport.read(65536)
        except TimeoutError:
            data = b""
        except Exception as exc:
            raise _TransportFailure(str(exc)) from exc
        if not isinstance(data, (bytes, bytearray, memoryview)):
            raise _TransportFailure("Relay read did not return bytes.")
        check_cancel()
        return bool(data), stream.feed(bytes(data))

    def identify() -> bool:
        emit("detecting", "Detecting the aircraft on the selected controller relay.")
        fresh_input()
        ident_end = min(deadline, time.monotonic() + _IDENTITY_TIMEOUT)
        next_query = 0.0
        while time.monotonic() < ident_end:
            check_cancel()
            now = time.monotonic()
            if now >= next_query:
                # The Android source probes these read-only relay destinations.
                for command in (1, 130):
                    for receiver in (3, 1, 0, 4):
                        send(receiver, 0, command)
                next_query = now + 1.0
            _, frames = receive()
            if time.monotonic() >= ident_end:
                break
            observed = set()
            for raw, frame in frames:
                if frame["cmd_set"] != 0 or frame["cmd_id"] not in (1, 129, 130):
                    continue
                payload = frame["payload"]
                printable = bytes(value for value in payload if 32 <= value < 127).strip()
                if frame["cmd_id"] == 1 and printable.lower().startswith(b"rc"):
                    continue
                codes = {match.group().decode("ascii").upper()
                         for match in _MODEL.finditer(payload)}
                if codes:
                    observed.update(codes)
                    result.identity_payload_hex = payload.hex()
                    result.identity_frame_hex = raw.hex()
            if observed:
                result.model_code = next(iter(observed)) if len(observed) == 1 else None
                if observed != {expected_model}:
                    finish("model_mismatch", "Relay aircraft identity differs from the selected model or is ambiguous.")
                    return False
                return True
        finish("identity_timeout", "No exact aircraft model response was received before the deadline.")
        return False

    def run():
        check_cancel()
        if not identify():
            return
        # A fresh boundary prevents queued identity-phase states being accepted
        # as progress of this operation. It cannot authenticate telemetry.
        fresh_input()
        check_cancel()
        if time.monotonic() >= deadline:
            finish("timeout", "Calibration deadline expired before the trigger.")
            return
        trigger_sequence = send(4, 4, 8, b"\x71")
        result.trigger_sent = True
        started = time.monotonic()
        last_bytes = last_keepalive = started
        movement_since = None
        meaningful_state = False
        seen_running = False
        stages = set()
        last_event = None
        emit("starting", "Calibration started; keep the aircraft flat, level and still.", progress=0)
        while True:
            check_cancel()
            now = time.monotonic()
            if now >= deadline:
                finish("timeout", "Advanced calibration exceeded the overall deadline.")
                return
            if now - last_bytes >= _LINK_TIMEOUT:
                finish("link_lost", "No relay traffic was received within the link deadline.")
                return
            if movement_since is not None and now - movement_since >= _MOVEMENT_TIMEOUT:
                finish("movement_timeout", "Aircraft movement did not clear; calibration completion is unconfirmed.")
                return
            if not meaningful_state and now - started >= _START_TIMEOUT:
                suffix = f" (acknowledgment code {result.ack_code})" if result.ack_received else ""
                finish("start_timeout", "The gimbal did not report active calibration" + suffix + ".")
                return
            if now - last_keepalive >= _KEEPALIVE:
                send(3, 0, 1)
                last_keepalive = now
            received, frames = receive()
            now = time.monotonic()
            if received:
                last_bytes = now
            if now >= deadline:
                finish("timeout", "Advanced calibration exceeded the overall deadline.")
                return
            for _, frame in frames:
                check_cancel()
                if frame["cmd_set"] != 4:
                    continue
                payload = frame["payload"]
                if (frame["cmd_id"] == 8 and frame["flags"] & 0x80
                        and frame["sender"] == 4 and frame["sender_index"] == 0
                        and frame["receiver"] == 2 and frame["receiver_index"] == 0
                        and frame["seq"] == trigger_sequence and not result.ack_received):
                    result.ack_received = True
                    result.ack_code = payload[0] if payload else None
                    continue
                # Source accepts broadcast/alternate sender status frames on
                # the exclusive controller channel; no extra ID is invented.
                if frame["cmd_id"] != 48 or len(payload) < 2:
                    continue
                stage, state = payload[:2]
                result.stage, result.state = stage, state
                result.last_state_payload_hex = payload.hex()
                if state == 3:
                    reason = next((_REASONS[value] for value in payload if value in _REASONS), "device reported failure")
                    finish("device_failed", "Calibration failed: " + reason + ".")
                    return
                kind, message = "", ""
                if state == 2:
                    meaningful_state = True
                    movement_since = None
                    kind, message = "vertical_required", "Stand the aircraft UP vertically, then hold it still."
                elif state == 1 or 129 <= state <= 134:
                    meaningful_state = seen_running = True
                    movement_since = None
                    stages.add(stage)
                    result.progress_percent = min(95, int(len(stages) * 95 / 28 + 0.5))
                    kind, message = "running", "Calibrating; keep the aircraft still."
                elif state == 0:
                    if seen_running:
                        result.ok = result.calibration_completed = True
                        result.progress_percent = 100
                        finish("completed", "Advanced gimbal calibration completed.")
                        emit("completed", result.message, stage=stage, state=state, progress=100)
                        return
                    # An idle/completed state before running is not success.
                    continue
                else:
                    meaningful_state = True
                    if movement_since is None:
                        movement_since = now
                    kind, message = "keep_still", "Aircraft moved or reported an unrecognized state; keep it still."
                event = (kind, stage, state)
                if event != last_event:
                    emit(kind, message, stage=stage, state=state, progress=result.progress_percent)
                    last_event = event

    try:
        run()
    except (_Cancelled, KeyboardInterrupt):
        finish("cancelled", "Monitoring stopped; a device-side calibration stop was not requested or confirmed.")
    except _TransportFailure as exc:
        finish("transport_error", str(exc))
    except _CallbackFailure as exc:
        finish("callback_error", str(exc))
    finally:
        result.ok = result.calibration_completed and result.status == "completed"
        result.calibration_may_continue = trigger_attempted and not result.calibration_completed
        result.elapsed_seconds = round(time.monotonic() - began, 3)
    return result
