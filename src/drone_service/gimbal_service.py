"""Normal gimbal zero-point centering from the DJI Service Tool reference.

Source: Moduller/kalibrasyon/gimbal_kalibrasyon.py,
calibrate_gimbal_zero_point; ordinary DJI Fly centering actions only.
This does not implement advanced calibration, factory access, boot workflows,
firmware changes or camera error 10016 repair. Hardware support is unverified.

The caller selects the aircraft, owns an already-open exclusive connection and
provides bounded reads/writes plus drain_input() or reset_input_buffer(). This
function cannot interrupt a blocked driver.
Adaptations: monotonic/finite timeouts, cooperative cancellation, explicit
transport errors and reporting of the final stop/cleanup outcome. The reference
rule requiring fresh active telemetry before accepting completion is retained.
"""

from collections import deque
from itertools import count
import time
from typing import Callable

from .camera_service.protocol import Dev, build_packet, parse_packet
from .camera_service.transport import CameraReadTransport, read_packet, validate_timeout

__all__ = ["center_gimbal"]

_GIMBAL = 0x04
_SEQUENCES = count(1)


class _Cancelled(Exception):
    pass


class _TransportFailure(Exception):
    pass


def center_gimbal(
    transport: CameraReadTransport,
    *,
    on_progress: Callable[[int, int], None] | None = None,
    log: Callable[[str], None] | None = None,
    enter_timeout: float = 5.0,
    active_timeout: float = 180.0,
    stop_timeout: float = 2.0,
    cancel_requested: Callable[[], bool] | None = None,
) -> dict:
    """Run ordinary zero-point centering through an existing connection.

    ``cancel_requested`` is polled between bounded I/O calls. If entry may have
    occurred, cancellation and failures trigger a best-effort stop. Its outcome
    is returned as ``stop``; a failed stop makes ``ok`` false even after a
    confirmed calibration completion. ``calibration_completed`` distinguishes
    that case. No model/firmware compatibility is inferred by this function.
    Transport failures are returned, while KeyboardInterrupt still propagates
    after the same cleanup attempt. Progress/log callback errors are ignored,
    matching the reference. The caller must not multiplex other operations on
    this connection: acknowledgment filtering follows the reference endpoints
    and command identifiers, not an independently verified sequence contract.
    """
    enter_timeout = validate_timeout(enter_timeout)
    active_timeout = validate_timeout(active_timeout)
    stop_timeout = validate_timeout(stop_timeout)
    drain_method = getattr(transport, "drain_input", None)
    if not callable(drain_method):
        drain_method = getattr(transport, "reset_input_buffer", None)
    if not callable(drain_method):
        raise TypeError("Gimbal centering requires drain_input() or reset_input_buffer().")
    started_at = time.monotonic()
    telemetry: list[dict] = []
    cleanup_required = False
    result: dict = {
        "ok": False,
        "reason": "not_started",
        "pct": 0,
        "rc": None,
        "calibration_completed": False,
        "telemetry": telemetry,
        "stop": None,
    }

    def emit(message: str) -> None:
        if log is not None:
            try:
                log(message)
            except Exception:
                pass

    def check_cancel() -> None:
        if cancel_requested is not None and cancel_requested():
            raise _Cancelled()

    def drain() -> None:
        try:
            drain_method()
        except Exception as exc:
            raise _TransportFailure(str(exc)) from exc

    def read_frame(timeout: float) -> dict | None:
        try:
            raw = read_packet(transport, timeout=timeout)
        except TimeoutError:
            return None
        except ValueError:
            return None
        except Exception as exc:
            raise _TransportFailure(str(exc)) from exc
        try:
            return parse_packet(raw)
        except ValueError:
            return None

    def is_status(frame: dict) -> bool:
        return (frame.get("sender") == _GIMBAL
                and frame.get("cmd_set") == 0x04
                and frame.get("cmd_id") == 0x30)

    def send_action(value: int, timeout: float, *, cleanup: bool = False) -> dict:
        nonlocal cleanup_required
        if not cleanup:
            check_cancel()
        packet = build_packet(
            sender=Dev.PC, receiver=_GIMBAL, cmd_set=0x04, cmd_id=0x08,
            payload=bytes((value,)), seq=next(_SEQUENCES) & 0xFFFF,
            flags=0x40, sender_index=0, receiver_index=0,
        )
        if value == 0xF1:
            # Even a lost acknowledgment can leave entry state uncertain.
            cleanup_required = True
        try:
            written = transport.write(packet)
        except Exception as exc:
            raise _TransportFailure(str(exc)) from exc
        if written is not None and written != len(packet):
            raise _TransportFailure("Incomplete centering request write.")
        deadline = time.monotonic() + timeout
        observed = []
        while time.monotonic() < deadline:
            if not cleanup:
                check_cancel()
            remaining = deadline - time.monotonic()
            if remaining <= 0:
                break
            frame = read_frame(min(0.25, remaining))
            if not cleanup:
                check_cancel()
            if frame is None:
                continue
            payload = frame.get("payload", b"")
            if is_status(frame):
                if len(payload) >= 2:
                    observed.append(bytes(payload))
                continue
            if (frame.get("sender") != _GIMBAL
                    or frame.get("cmd_set") != 0x04
                    or frame.get("cmd_id") != 0x08):
                continue
            rc = int(payload[0]) if payload else 0
            return {"ok": rc == 0,
                    "reason": "ack" if rc == 0 else "action_rejected",
                    "rc": rc, "observed": observed}
        return {"ok": False, "reason": "action_timeout",
                "rc": None, "observed": observed}

    def run() -> None:
        nonlocal cleanup_required
        check_cancel()
        drain()
        enter = send_action(0xF1, enter_timeout)
        result["enter"] = enter
        if not enter["ok"]:
            if enter["reason"] == "action_rejected":
                cleanup_required = False
            result.update(reason="zero_point_unsupported", rc=enter["rc"])
            return
        # Discard telemetry from entry/previous sessions before starting.
        drain()
        begin = send_action(0x0E, enter_timeout)
        result["start"] = begin
        if not begin["ok"]:
            result.update(reason="zero_point_start_failed", rc=begin["rc"])
            return

        pending = deque(begin["observed"])
        deadline = time.monotonic() + active_timeout
        seen_active = False
        last_pair = None
        while time.monotonic() < deadline:
            check_cancel()
            if pending:
                payload = pending.popleft()
            else:
                remaining = deadline - time.monotonic()
                if remaining <= 0:
                    break
                frame = read_frame(min(0.25, remaining))
                check_cancel()
                if frame is None or not is_status(frame):
                    continue
                payload = frame.get("payload", b"")
            if len(payload) < 2:
                continue
            pct, status = max(0, min(100, int(payload[0]))), int(payload[1])
            telemetry.append({"pct": pct, "status": status,
                              "payload": bytes(payload).hex()})
            result.update(pct=pct, rc=status)
            pair = (pct, status)
            if pair != last_pair:
                emit(f"Gimbal centering: progress={pct}, status={status}.")
                if on_progress is not None:
                    try:
                        on_progress(pct, status)
                    except Exception:
                        pass
                last_pair = pair
            if status == 0x01:
                seen_active = True
            elif status == 0x87 or status == 0x02:
                continue
            elif 0x88 <= status <= 0x8C:
                result["reason"] = "zero_point_precheck_failed"
                return
            elif status == 0:
                if not seen_active:
                    emit("Ignored completion without fresh active telemetry.")
                    continue
                result.update(ok=True, pct=100, rc=0, reason="done",
                              calibration_completed=True)
                return
            elif seen_active or status != 0xFF:
                result["reason"] = "zero_point_device_failed"
                return
        result["reason"] = "zero_point_timeout"

    try:
        run()
    except _Cancelled:
        result.update(ok=False, reason="cancelled")
    except _TransportFailure as exc:
        result.update(ok=False, reason="transport_error", error=str(exc))
    finally:
        if cleanup_required:
            try:
                stop = send_action(0xFF, stop_timeout, cleanup=True)
            except _TransportFailure as exc:
                stop = {"ok": False, "reason": "transport_error", "error": str(exc)}
            result["stop"] = stop
            if not stop["ok"]:
                emit("Centering stop was not confirmed.")
                if result["ok"]:
                    result.update(ok=False, reason="stop_failed")
        result["took"] = round(time.monotonic() - started_at, 3)
    return result
