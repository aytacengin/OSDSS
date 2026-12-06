"""SBS diagnostics and a narrowly gated TI reset through a selected CP2112.

Reports follow Silicon Labs AN495 (rev. 0.3), sections 5.5/5.6 and 6.
Normal SBS reads transmit only a register selector. The separate bq40z50-R2
reset method permits documented identity queries and one Device Reset after
fresh identity/access checks; no general write, key, unseal, PF or GPIO API.
``hidapi`` is
optional and imported only by discovery/open. No vendor DLL is loaded here.

HID reads and SMBus transactions have deadlines. Native hidapi feature/output
calls have no portable timeout argument, so a single daemon owns the handle;
on a caller deadline the handle is retired and closed when that native call
returns. A driver that never returns cannot be forcibly closed safely.
"""
from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timezone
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
_TI_R2_REFERENCE = "https://www.ti.com/lit/ug/sluubk0b/sluubk0b.pdf"
_TI_R2_RELEASE = "https://www.ti.com/lit/an/slua880a/slua880a.pdf"
# TI SLUUBK0B sections 14.1.2/3/35; SLUA880A identifies 4500_2_11 as R2.
# FirmwareVersion is BIG endian in this R2 document; DeviceType is LITTLE
# endian. Earlier revisions have a different documented layout: no fallback.
_TI_DEVICE_TYPE = 0x4500
_TI_IDENTITY_QUERIES = frozenset((0x0001, 0x0002))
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


class BatteryIdentityError(ValueError):
    """An identity response does not match the restricted documented layout."""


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

    def call(self, method, args, deadline, cancelled, on_submitted=None):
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
        if on_submitted:
            on_submitted()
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
    """One bridge with allowlisted reads and a confirmed, identity-gated reset."""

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

    def _call(self, method, args, deadline, cancelled, on_submitted=None):
        if self._closed:
            raise BatteryTransportError("CP2112 handle is closed")
        return self._worker.call(method, args, deadline, cancelled, on_submitted)

    def _write(self, payload, deadline, cancelled, on_submitted=None):
        # HIDAPI accepts the report ID as byte zero. CP2112 output reports
        # are 64 bytes; all unused bytes are zero, never arbitrary data.
        report = payload.ljust(64, b"\0")
        count = self._call("write", (report,), deadline, cancelled, on_submitted)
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

    def _finish_write(self, deadline, cancelled):
        """Observe one already submitted transaction; never retransmit it."""
        while True:
            self._write(b"\x15\x01", deadline, cancelled)
            report = self._read_report(deadline, cancelled)
            if len(report) < 7 or report[0] != 0x16:
                self._worker.request_close()
                raise BatteryTransportError("Invalid CP2112 write status report")
            state, detail = report[1:3]
            if state == 2 and detail == 5:
                return
            if state == 3 or (state == 2 and detail != 5):
                raise SBSReadError("SMBus write transaction did not complete",
                                   status=state, detail=detail)
            if state not in (0, 1):
                self._worker.request_close()
                raise BatteryTransportError("Unknown CP2112 write transfer state")
            time.sleep(min(0.005, max(0, deadline - time.monotonic())))

    def _select_identity_query(self, command, cancelled):
        if command not in _TI_IDENTITY_QUERIES:
            raise ValueError("Not an allowed TI identity query")
        deadline = time.monotonic() + self.timeout
        self._drain(deadline, cancelled)
        # Only the two read-only MAC selectors; never arbitrary caller data.
        data = b"\x44\x02" + command.to_bytes(2, "little")
        self._write(bytes((0x14, SBS_ADDRESS << 1, len(data))) + data,
                    deadline, cancelled)
        self._finish_write(deadline, cancelled)

    def _identity_query(self, command, expected_length, cancelled):
        self._select_identity_query(command, cancelled)
        count = self._transaction(0x44, 1, cancelled)[0]
        # The block response includes the MAC echo followed by the payload.
        if count != expected_length + 2:
            raise BatteryIdentityError("TI identity block has an unexpected length")
        block = self._transaction(0x44, count + 1, cancelled)
        if block[0] != count or block[1:3] != command.to_bytes(2, "little"):
            raise BatteryIdentityError("TI identity block count/command echo mismatch")
        return block[3:]

    def _read_r2_identity(self, cancelled):
        device = self._identity_query(0x0001, 2, cancelled)
        device_type = int.from_bytes(device, "little")
        identity = {
            "observed_at": datetime.now(timezone.utc).isoformat(),
            "device_type": device_type, "firmware_device_number": None,
            "firmware_version": None, "firmware_status": "unavailable",
            "firmware_major": None, "firmware_minor_hex": None,
            "firmware_build": None, "firmware_type": None,
            "impedance_track_version": None, "reserved": None,
            "raw_device_type": device.hex(), "raw_firmware": None,
            "reported_family": None, "identity_status": "unsupported_device",
            "source": _TI_R2_REFERENCE, "release_source": _TI_R2_RELEASE,
            "layout": "TI SLUUBK0B R2; DeviceType LE; FirmwareVersion fields BE",
            "compatibility_basis": "Reported R2 family identity; not firmware authentication or hardware validation",
            "hardware_verified": False,
        }
        if device_type != _TI_DEVICE_TYPE:
            # Do not send a second vendor query to an already unmatched chip.
            return identity
        firmware = self._identity_query(0x0002, 11, cancelled)
        firmware_device = int.from_bytes(firmware[0:2], "big")
        version = int.from_bytes(firmware[2:4], "big")
        r2_reported = (device_type == firmware_device == _TI_DEVICE_TYPE
                       and firmware[2] == 2)
        identity.update({
            "observed_at": datetime.now(timezone.utc).isoformat(),
            "firmware_device_number": firmware_device,
            "firmware_version": f"0x{version:04x}" if r2_reported else None,
            "firmware_status": "read" if r2_reported else "unavailable",
            "firmware_major": firmware[2], "firmware_minor_hex": f"0x{firmware[3]:02x}",
            "firmware_build": int.from_bytes(firmware[4:6], "big"),
            "firmware_type": firmware[6],
            "impedance_track_version": f"0x{int.from_bytes(firmware[7:9], 'big'):04x}",
            "reserved": firmware[9:11].hex(),
            "raw_device_type": device.hex(), "raw_firmware": firmware.hex(),
            "reported_family": "bq40z50-R2" if r2_reported else None,
            "identity_status": "matched_r2" if r2_reported else "unsupported_firmware",
            "interpretation": "R2 fields" if r2_reported else
                "Raw response interpreted with the R2 layout only; unsupported identity, not a known firmware version",
        })
        return identity

    def read_bq40z50_identity(self, *, cancelled=None):
        """Read only documented DeviceType/FirmwareVersion using the R2 layout."""
        if not self._lock.acquire(blocking=False):
            raise BatteryTransportError("Concurrent battery transactions are not supported")
        try:
            return self._read_r2_identity(cancelled)
        finally:
            self._lock.release()

    def reset_bq40z50_r2(self, *, confirmed=False, cancelled=None):
        """One normal reset on freshly identified R2 in existing service access.

        The R2 family/major gate is documented, not a per-minor compatibility
        certification. Sealed/reserved access blocks the request; no access
        transition or key handling exists. A responsive post-read is not proof
        of reboot, so ``reset_verified`` remains false even after transfer ACK.
        """
        result = {"status": "blocked", "reason_code": "confirmation_required",
                  "request_sent": False, "transport_status": "not_started",
                  "reset_verified": False, "identity": None,
                  "post_reset_observation": {"status": "not_attempted"},
                  "cancelled": False, "observation_cancelled": False, "errors": []}
        if confirmed is not True:
            return result
        if not self._lock.acquire(blocking=False):
            raise BatteryTransportError("Concurrent battery transactions are not supported")
        try:
            if cancelled and cancelled():
                result.update(status="cancelled", reason_code="cancelled_before_request", cancelled=True)
                return result
            identity = self._read_r2_identity(cancelled)
            result["identity"] = identity
            if not (identity["device_type"] == identity["firmware_device_number"] == _TI_DEVICE_TYPE):
                result["reason_code"] = "unsupported_identity"
                return result
            if identity["firmware_major"] != 2:
                result["reason_code"] = "unsupported_firmware"
                return result
            # SLUUBK0B 14.1.1: a read word of ManufacturerAccess returns the
            # low OperationStatus bits. This is a read, not an access command.
            access_word = int.from_bytes(self._transaction(0x00, 2, cancelled), "little")
            access = (access_word >> 8) & 3
            identity["operation_status_low"] = access_word
            identity["access_state"] = {0: "unknown", 1: "full_access", 2: "unsealed", 3: "sealed"}[access]
            if access in (0, 3):
                result["reason_code"] = "sealed" if access == 3 else "access_unknown"
                return result
            deadline = time.monotonic() + self.timeout
            self._drain(deadline, cancelled)

            def submitted():
                # A native call may time out after submission. Never turn
                # that uncertainty into False or retry the reset.
                result["request_sent"] = None
                result["transport_status"] = "unknown"

            # TI SLUUBK0B 14.1.35 Device Reset through ManufacturerBlockAccess.
            # No general MAC write API and no other state-changing command.
            self._write(b"\x14" + bytes((SBS_ADDRESS << 1, 4)) + b"\x44\x02\x41\x00",
                        deadline, cancelled, submitted)
            result["request_sent"] = True
            self._finish_write(deadline, cancelled)
            result.update(status="unverified", reason_code="request_completed", transport_status="completed")
            try:
                word = int.from_bytes(self._transaction(0x00, 2, cancelled), "little")
                result["post_reset_observation"] = {
                    "status": "responsive", "operation_status_low": word,
                    "observed_at": datetime.now(timezone.utc).isoformat(),
                    "note": "A fresh response does not independently prove a restart",
                }
            except BatteryCancelled:
                result["observation_cancelled"] = True
                result["reason_code"] = "reset_observation_cancelled"
                result["post_reset_observation"] = {"status": "cancelled"}
            except BatteryTransportError as error:
                result["post_reset_observation"] = {"status": "unavailable", "error": str(error)}
        except BatteryIdentityError as error:
            result.update(status="blocked", reason_code="unsupported_identity")
            result["errors"].append({"type": type(error).__name__, "error": str(error)})
        except BatteryCancelled as error:
            if result["request_sent"] is False:
                result.update(status="cancelled", reason_code="cancelled_before_request", cancelled=True)
            else:
                result.update(status="unknown", reason_code="reset_observation_cancelled", observation_cancelled=True)
            result["errors"].append({"type": type(error).__name__, "error": str(error)})
        except BatteryTransportError as error:
            result.update(status="failed" if result["request_sent"] is False else "unknown",
                          reason_code="transport_error")
            if isinstance(error, SBSReadError) and result["request_sent"] is True:
                result["transport_status"] = "error"
            result["errors"].append({"type": type(error).__name__, "error": str(error)})
        finally:
            self._lock.release()
        return result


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
        # timeouts, SCL-low timeout and one attempt (AN495 section 5.6).
        # These configure bridge RAM,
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
