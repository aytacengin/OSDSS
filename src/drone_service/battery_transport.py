"""Read-only SBS access through an explicitly selected Silicon Labs CP2112.

Reports follow Silicon Labs AN495 (rev. 0.3), sections 5.5/5.6 and 6.
Only the register selector of a read transaction is transmitted to the battery.
There is no battery write, ManufacturerAccess, GPIO or reset API. ``hidapi`` is
optional and imported only by discovery/open. No vendor DLL is loaded here.

HID reads and SMBus transactions have deadlines. Native hidapi feature/output
calls have no portable timeout argument, so a single daemon owns the handle;
on a caller deadline the handle is retired and closed when that native call
returns. A driver that never returns cannot be forcibly closed safely.
"""
from __future__ import annotations

from dataclasses import dataclass
import importlib
import math
import queue
import threading
import time

CP2112_VID = 0x10C4
CP2112_PID = 0xEA90
SBS_ADDRESS = 0x0B
GAUGE_PROFILES = ("sbs", "bq40z50", "battery-killer-reference")
# SBS 1.1 read-word commands only. ManufacturerAccess is deliberately absent.
SBS_WORD_COMMANDS = frozenset(range(0x01, 0x1D))
SBS_BLOCK_COMMANDS = frozenset((0x20, 0x21, 0x22, 0x23))
# TI bq40z50 technical reference SLUUA43A: CellVoltage4 .. CellVoltage1.
BQ40Z50_CELL_COMMANDS = frozenset(range(0x3C, 0x40))
_ACTIVE_PATHS = set()
_PATH_LOCK = threading.Lock()


class BatteryTransportError(OSError):
    """Communication is no longer usable; reconnect explicitly."""


class BatteryTimeout(BatteryTransportError):
    pass


class BatteryCancelled(BatteryTransportError):
    pass


class SBSReadError(BatteryTransportError):
    """A completed SMBus transaction failed; another read may be attempted."""

    def __init__(self, message, *, status=None, detail=None):
        super().__init__(message)
        self.status = status
        self.detail = detail


@dataclass(frozen=True)
class CP2112Adapter:
    path: bytes
    label: str
    vid: int = CP2112_VID
    pid: int = CP2112_PID


def _timeout(value):
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError("timeout must be a finite positive number of seconds")
    if not math.isfinite(value) or not 0 < value <= 60:
        raise ValueError("timeout must be greater than zero and at most 60 seconds")
    return float(value)


def _hid(module):
    if module is not None:
        return module
    try:
        return importlib.import_module("hid")
    except (ImportError, OSError) as error:
        raise BatteryTransportError("CP2112 requires the optional hidapi package") from error


def discover_adapters(*, hid_module=None, timeout=2.0):
    """Enumerate only default-ID CP2112 bridges, without opening any device."""
    timeout = _timeout(timeout)
    module = _hid(hid_module)
    completed = threading.Event()
    result = []

    def enumerate_devices():
        try:
            result.append((True, module.enumerate(CP2112_VID, CP2112_PID)))
        except Exception as error:
            result.append((False, error))
        finally:
            completed.set()

    threading.Thread(target=enumerate_devices, daemon=True, name="osdss-hid-enumerate").start()
    if not completed.wait(timeout):
        raise BatteryTimeout("CP2112 enumeration timed out")
    success, records = result[0]
    if not success:
        raise BatteryTransportError(f"CP2112 enumeration failed: {records}") from records
    found = {}
    for record in records:
        if (record.get("vendor_id"), record.get("product_id")) != (CP2112_VID, CP2112_PID):
            continue
        path = record.get("path")
        if not isinstance(path, bytes) or not path:
            raise BatteryTransportError("CP2112 enumeration returned an invalid HID path")
        if path in found:
            raise BatteryTransportError("CP2112 enumeration returned an ambiguous duplicate path")
        found[path] = str(record.get("product_string") or "CP2112 HID SMBus")
    return tuple(CP2112Adapter(path, f"{found[path]} [{index}]")
                 for index, path in enumerate(sorted(found), 1))


class _HandleWorker:
    """Serialize all native calls and defer close after an uninterruptible call."""

    def __init__(self, module, released):
        self._module = module
        self._released = released
        self._jobs = queue.Queue()
        self._closing = False
        self._closed = threading.Event()
        self.close_error = None
        threading.Thread(target=self._run, daemon=True, name="osdss-cp2112").start()

    def _run(self):
        device = None
        try:
            while True:
                job = self._jobs.get()
                if job is None:
                    break
                method, args, done, result = job
                try:
                    if device is None:
                        device = self._module.device()
                    result.append((True, getattr(device, method)(*args)))
                except Exception as error:
                    result.append((False, error))
                finally:
                    done.set()
        finally:
            if device is not None:
                try:
                    device.close()
                except Exception as error:
                    self.close_error = error
            self._released()
            self._closed.set()

    def call(self, method, args, deadline, cancelled):
        if self._closing:
            raise BatteryTransportError("CP2112 handle is closed or retired")
        if time.monotonic() >= deadline:
            self.request_close()
            raise BatteryTimeout(f"CP2112 {method} deadline expired; no new call sent")
        if cancelled and cancelled():
            self.request_close()
            raise BatteryCancelled("Battery reading cancelled")
        done, result = threading.Event(), []
        self._jobs.put((method, args, done, result))
        while not done.is_set():
            remaining = deadline - time.monotonic()
            if remaining <= 0:
                self.request_close()
                raise BatteryTimeout(f"CP2112 {method} timed out; handle retired")
            if cancelled and cancelled():
                self.request_close()
                raise BatteryCancelled("Battery reading cancelled; handle retired")
            done.wait(min(remaining, 0.05))
        success, value = result[0]
        if not success:
            self.request_close()
            raise BatteryTransportError(f"CP2112 {method} failed: {value}") from value
        return value

    def request_close(self):
        if not self._closing:
            self._closing = True
            self._jobs.put(None)

    def close(self, timeout):
        self.request_close()
        return self._closed.wait(timeout)


class CP2112BatteryTransport:
    """One exclusively owned bridge; only allowlisted battery reads are public."""

    def __init__(self, adapter, worker, timeout, version):
        self.adapter = adapter
        self.timeout = timeout
        self.device_version = version
        self._worker = worker
        self._closed = False
        self._lock = threading.Lock()

    @property
    def cleanup_pending(self):
        return self._closed and not self._worker._closed.is_set()

    def close(self):
        self._closed = True
        self._worker.close(min(self.timeout, 0.1))
        if self._worker.close_error is not None:
            raise BatteryTransportError(f"CP2112 close failed: {self._worker.close_error}")

    def __enter__(self):
        if self._closed:
            raise BatteryTransportError("CP2112 handle is closed")
        return self

    def __exit__(self, exc_type, exc, traceback):
        try:
            self.close()
        except BatteryTransportError as close_error:
            if exc is None:
                raise
            exc.add_note(str(close_error))

    def _call(self, method, args, deadline, cancelled):
        if self._closed:
            raise BatteryTransportError("CP2112 handle is closed")
        return self._worker.call(method, args, deadline, cancelled)

    def _write(self, payload, deadline, cancelled):
        # HIDAPI accepts the report ID as byte zero. CP2112 output reports
        # are 64 bytes; all unused bytes are zero, never arbitrary data.
        report = payload.ljust(64, b"\0")
        count = self._call("write", (report,), deadline, cancelled)
        if count != len(report):
            self._worker.request_close()
            raise BatteryTransportError(f"CP2112 short HID write: {count}/{len(report)}")

    def _read_report(self, deadline, cancelled):
        while True:
            remaining = deadline - time.monotonic()
            if remaining <= 0:
                self._worker.request_close()
                raise BatteryTimeout("CP2112 response timed out; handle retired")
            report = bytes(self._call("read", (64, max(1, min(50, int(remaining * 1000)))),
                                      deadline, cancelled))
            if report:
                return report

    def _drain(self, deadline, cancelled):
        # Report IDs have no transaction IDs. Discard a bounded amount of
        # already queued data before a new transaction; never accept it as new.
        for _ in range(16):
            report = self._call("read", (64, 1), deadline, cancelled)
            if not report:
                return
        self._worker.request_close()
        raise BatteryTransportError("CP2112 input did not become quiet")

    def _transaction(self, command, length, cancelled):
        deadline = time.monotonic() + self.timeout
        self._drain(deadline, cancelled)
        self._write(bytes((0x11, SBS_ADDRESS << 1)) + length.to_bytes(2, "big")
                    + bytes((1, command)), deadline, cancelled)
        while True:
            self._write(b"\x15\x01", deadline, cancelled)
            status = self._read_report(deadline, cancelled)
            if len(status) < 7 or status[0] != 0x16:
                self._worker.request_close()
                raise BatteryTransportError("Invalid CP2112 transfer status report")
            state, detail = status[1:3]
            if state == 3 or (state == 2 and detail != 5):
                reasons = {0: "address NACK/timeout", 1: "bus not free",
                           2: "arbitration lost", 3: "incomplete read", 4: "incomplete write"}
                raise SBSReadError(f"SMBus {reasons.get(detail, 'transfer error')} (status={state}, detail={detail})",
                                   status=state, detail=detail)
            if state == 2:
                received = int.from_bytes(status[5:7], "big")
                if received != length:
                    raise SBSReadError(f"SMBus short/long transfer: {received}/{length}", status=state, detail=detail)
                break
            if state not in (0, 1):
                self._worker.request_close()
                raise BatteryTransportError(f"Unknown CP2112 transfer state: {state}")
            # Idle/busy responses can arrive faster than the SMBus operation.
            # A finite wait prevents a tight USB polling loop.
            time.sleep(min(0.005, max(0, deadline - time.monotonic())))
        self._write(b"\x12" + length.to_bytes(2, "big"), deadline, cancelled)
        data = bytearray()
        while len(data) < length:
            report = self._read_report(deadline, cancelled)
            if len(report) < 3 or report[0] != 0x13 or report[1] not in (0, 1, 2):
                self._worker.request_close()
                raise BatteryTransportError("Invalid/error CP2112 read response")
            count = report[2]
            if not 1 <= count <= 61 or len(report) < count + 3 or len(data) + count > length:
                self._worker.request_close()
                raise BatteryTransportError("CP2112 read response has invalid length")
            data.extend(report[3:3 + count])
        return bytes(data)

    def read_word(self, command, *, gauge_profile="sbs", cancelled=None):
        if gauge_profile not in GAUGE_PROFILES:
            raise ValueError("Unknown gauge profile")
        allowed = SBS_WORD_COMMANDS | (BQ40Z50_CELL_COMMANDS if gauge_profile != "sbs" else frozenset())
        if isinstance(command, bool) or not isinstance(command, int) or command not in allowed:
            raise ValueError("Command is not an allowed read-only word register")
        if not self._lock.acquire(blocking=False):
            raise BatteryTransportError("Concurrent battery transactions are not supported")
        try:
            return int.from_bytes(self._transaction(command, 2, cancelled), "little")
        finally:
            self._lock.release()

    def read_block(self, command, *, cancelled=None):
        if isinstance(command, bool) or not isinstance(command, int) or command not in SBS_BLOCK_COMMANDS:
            raise ValueError("Command is not an allowed read-only block register")
        if not self._lock.acquire(blocking=False):
            raise BatteryTransportError("Concurrent battery transactions are not supported")
        try:
            # CP2112 requests a fixed count. First read the SBS count byte,
            # then repeat this read-only command for exactly count+1 bytes.
            count = self._transaction(command, 1, cancelled)[0]
            if not 1 <= count <= 32:
                raise SBSReadError(f"Invalid SBS block length: {count}")
            data = self._transaction(command, count + 1, cancelled)
            if data[0] != count:
                raise SBSReadError("SBS block length changed between reads")
            return data[1:]
        finally:
            self._lock.release()


def open_adapter(adapter, *, timeout=2.0, hid_module=None, cancelled=None):
    """Open exactly a currently enumerated bridge and verify its part number."""
    timeout = _timeout(timeout)
    if not isinstance(adapter, CP2112Adapter) or (adapter.vid, adapter.pid) != (CP2112_VID, CP2112_PID):
        raise ValueError("An explicitly selected CP2112 adapter is required")
    if cancelled and cancelled():
        raise BatteryCancelled("Battery reading cancelled before opening")
    module = _hid(hid_module)
    candidates = discover_adapters(hid_module=module, timeout=timeout)
    if not any(item.path == adapter.path for item in candidates):
        raise BatteryTransportError("Selected CP2112 adapter is no longer present")
    with _PATH_LOCK:
        if adapter.path in _ACTIVE_PATHS:
            raise BatteryTransportError("Selected CP2112 adapter is already open or awaiting cleanup")
        _ACTIVE_PATHS.add(adapter.path)

    def release_path():
        with _PATH_LOCK:
            _ACTIVE_PATHS.discard(adapter.path)

    try:
        worker = _HandleWorker(module, release_path)
    except BaseException:
        release_path()
        raise
    try:
        deadline = time.monotonic() + timeout
        worker.call("open_path", (adapter.path,), deadline, cancelled)
        version = bytes(worker.call("get_feature_report", (0x05, 3), deadline, cancelled))
        if len(version) < 3 or version[0] != 0x05 or version[1] != 0x0C:
            raise BatteryTransportError("Selected HID device is not a CP2112 (part 0x0C)")
        # 100 kHz, bridge own address 0x02, manual read delivery, finite bus
        # timeouts, SCL-low timeout and one retry. These configure bridge RAM,
        # not battery settings; no GPIO/USB identity/PROM is changed.
        bus_ms = max(1, min(1000, int(timeout * 250)))
        config = (b"\x06" + (100000).to_bytes(4, "big") + b"\x02\x00"
                  + bus_ms.to_bytes(2, "big") * 2 + b"\x01\x00\x01")
        written = worker.call("send_feature_report", (config,), deadline, cancelled)
        if written != len(config):
            raise BatteryTransportError("Incomplete CP2112 bus configuration write")
        actual = bytes(worker.call("get_feature_report", (0x06, len(config)), deadline, cancelled))
        if actual[:len(config)] != config:
            raise BatteryTransportError("CP2112 bus configuration readback mismatch")
        return CP2112BatteryTransport(adapter, worker, timeout, version[2])
    except BaseException:
        worker.close(min(timeout, 0.1))
        raise
