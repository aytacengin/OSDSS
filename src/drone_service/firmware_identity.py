"""Read the aircraft's reported package version without changing device state.

Protocol source: DJI Service Tool, Moduller/kalibrasyon/gimbal_kalibrasyon.py,
read_firmware_arb: ordinary 00/4F configuration-block reads and its OSD 00/01
primer. Only the XML firmware@formal attribute is an aggregate package version.
GetVersion's component bytes, filenames and model names are never substituted.

The caller owns the already-open, exclusive transport and bounded driver I/O.
The total query deadline is finite; it cannot interrupt a blocked driver call.
No ARB change, mode switch, update, authentication or device restart occurs.
"""
from __future__ import annotations

import re
import struct
import time
from datetime import datetime, timezone

from .common_queries import send_common_query as _request, read_common_reply as _reply
from .profiles import list_profiles
from .camera_service.transport import validate_timeout

FIRMWARE_SOURCE = "duml:00/4f:firmware@formal"
_ROUTES = ((0x0A, 1, 0x08, 2), (0x0A, 1, 0x08, 1),
           (0x0A, 0, 0x01, 0), (0x0A, 0, 0x08, 1),
           (0x0A, 0, 0x02, 0), (0x0A, 0, 0x03, 0))
_CHUNK_PREFIX = b"\x00\x00\x01\x00\x00\x80"
_MAX_BYTES = 64 * 1024
_FORMAL = re.compile(rb'<firmware\b[^<>]{0,1024}?\bformal\s*=\s*[\"\']([^\"\'<>]{1,64})[\"\']', re.I)
_MODEL = re.compile(rb'<device\b[^<>]{0,512}?\bid\s*=\s*[\"\']([^\"\'<>]{1,64})[\"\']', re.I)
_VERSION = re.compile(r"[0-9][A-Za-z0-9._+\-]{0,63}")


def unavailable_firmware(*, error=None, diagnostics=None):
    messages = list(diagnostics or ())
    if error is not None:
        messages.append(str(error))
    return {"firmware_version": None, "arb_version": None,
            "firmware_status": "error" if error is not None else "unavailable",
            "firmware_source": None, "firmware_components": [],
            "firmware_observed_at": datetime.now(timezone.utc).isoformat(timespec="milliseconds"),
            "firmware_diagnostics": messages}


def endpoint_usb_pid(endpoint):
    """Read an enumerated USB locator's PID; never infer it from the model."""
    if getattr(endpoint, "kind", None) != "libusb":
        return None
    parts = str(getattr(endpoint, "locator", "")).split(":")
    if len(parts) >= 3 and parts[0] == "usb" and re.fullmatch(r"[0-9a-fA-F]{4}", parts[2]):
        return int(parts[2], 16)
    return None


def parse_firmware_block(data, *, expected_model=None):
    """Read a complete attribute from a bounded XML fragment, without XML entities."""
    data = bytes(data)
    if len(data) > _MAX_BYTES:
        raise ValueError("Firmware configuration exceeds the read limit")
    models = {item.decode("ascii").upper() for item in _MODEL.findall(data)}
    if expected_model and models and models != {expected_model.upper()}:
        profile = next((p for p in list_profiles() if p.matches_model(expected_model.upper())), None)
        if len(models) != 1 or profile is None or not profile.matches_model(next(iter(models))):
            raise ValueError("Firmware configuration reports a different or ambiguous aircraft model")
    versions = {item.decode("ascii") for item in _FORMAL.findall(data)}
    if len(versions) > 1:
        raise ValueError("Firmware configuration reports conflicting package versions")
    if not versions:
        return None
    version = next(iter(versions))
    if _VERSION.fullmatch(version) is None:
        raise ValueError("Firmware configuration contains an invalid version attribute")
    return version


class _Fragments:
    def __init__(self):
        self.indexed = {}
        self.plain = bytearray()
        self.total = 0

    def add(self, payload):
        if payload.startswith(_CHUNK_PREFIX) and len(payload) >= 9:
            index, content = payload[6], payload[9:]
            if index in self.indexed:
                if self.indexed[index] != content:
                    raise ValueError("Conflicting firmware configuration chunk")
                return
            self.indexed[index] = content
        else:
            content = payload
            self.plain.extend(content)
        self.total += len(content)
        if self.total > _MAX_BYTES:
            raise ValueError("Firmware configuration exceeds the read limit")

    def segments(self):
        # Never bridge a missing indexed chunk to invent an XML attribute.
        if self.indexed:
            previous, run = None, bytearray()
            for index, content in sorted(self.indexed.items()):
                if previous is not None and index != previous + 1:
                    yield bytes(run)
                    run.clear()
                run.extend(content)
                previous = index
            if run:
                yield bytes(run)
        if self.plain:
            yield bytes(self.plain)


_RELEASE = re.compile(rb"<release\b[^<>]{0,2048}(?:>|\Z)", re.I)
_RELEASE_ATTR = re.compile(rb"""\s(version|antirollback|antirollback_ext)\s*=\s*(["'])([^"'<>]{0,64})\2""", re.I)


def _package_fields(fragments, expected_model):
    segments = list(fragments.segments())
    versions = {v for part in segments if (v := parse_firmware_block(part, expected_model=expected_model))}
    if len(versions) > 1:
        raise ValueError("Firmware chunks report conflicting package versions")
    version = next(iter(versions), None)
    levels = set()
    complete = False
    for part in segments:
        complete |= bool(_FORMAL.search(part)) and (b"</firmware>" in part or b"</dji>" in part)
        for tag in _RELEASE.findall(part):
            attrs = {key.lower(): value for key, _, value in _RELEASE_ATTR.findall(tag)}
            # The current release tag can span several USB reports. A complete
            # quoted value is usable early if its release version already matches.
            if not tag.endswith(b">") and (not version or attrs.get(b"version") != version.encode()):
                continue
            if version and attrs.get(b"version", version.encode()) != version.encode():
                continue
            level = attrs.get(b"antirollback")
            if level is None and tag.endswith(b">"):
                match = re.fullmatch(rb"(?:[A-Za-z]+:)?([0-9]{1,9})", attrs.get(b"antirollback_ext", b""))
                level = match[1] if match else None
            if level is not None and re.fullmatch(rb"[0-9]{1,9}", level):
                levels.add(int(level))
    return version, next(iter(levels)) if len(levels) == 1 else None, complete


def read_firmware_identity(transport, *, expected_model=None, usb_pid=None, timeout=1.2):
    """Return aggregate firmware metadata or an explicit unavailable/error result.

    Uses only the source's six read-only routes (PID0020 uses OSD index2 only).
    The OSD GetVersion primer is not interpreted as aggregate firmware. Route
    replies require address/command/sequence correlation and valid checksums.
    At most eight source-defined 256-byte offsets are requested per route.
    Spark returns a single length-prefixed page per requested offset. Other
    aircraft can stream several chunks in response to one request.
    """
    timeout = validate_timeout(timeout)
    if expected_model is not None and (not isinstance(expected_model, str) or not expected_model.strip()):
        raise ValueError("Expected model must be a nonempty aircraft model code")
    if usb_pid is not None and (type(usb_pid) is not int or not 0 <= usb_pid <= 0xFFFF):
        raise ValueError("USB PID must be an observed unsigned 16-bit integer")
    deadline = time.monotonic() + timeout
    routes = _ROUTES[:1] if usb_pid == 0x0020 else _ROUTES
    diagnostics = []
    sequence = 0x7100
    try:
        reset = getattr(transport, "reset_input_buffer", None)
        if callable(reset):
            reset()
        for number, route in enumerate(routes):
            remaining = deadline - time.monotonic()
            if remaining <= 0:
                break
            route_deadline = time.monotonic() + remaining / (len(routes) - number)
            if route[2] == 0x08:
                sequence += 1
                _request(transport, route, 0x01, sequence, b"")
                _reply(transport, route, 0x01, sequence,
                       min(route_deadline, time.monotonic() + min(.15, remaining / 8)))
            fragments = _Fragments()
            version, arb, complete = None, None, False
            for block in range(8):
                if time.monotonic() >= route_deadline:
                    break
                sequence += 1
                _request(transport, route, 0x4F, sequence,
                         b"\x01" + struct.pack("<I", block * 256) + b"\xff" * 4)
                received = False
                while time.monotonic() < route_deadline:
                    payload = _reply(transport, route, 0x4F, sequence,
                                     min(route_deadline, time.monotonic() + (.4 if received else .15)))
                    if payload is None:
                        break
                    if len(payload) <= 16:
                        continue  # ACK/status bytes contain no version evidence.
                    received = True
                    spark_page = (expected_model and expected_model.upper() in ("WM100", "WM100A")
                                  and len(payload) <= 265 and payload[0] == 0
                                  and int.from_bytes(payload[1:5], "little") == len(payload) - 9)
                    # On Spark the nine-byte envelope gives the page size and
                    # bytes remaining. XML may begin only on the third page.
                    fragments.add(payload[9:] if spark_page else payload)
                    version, arb, complete = _package_fields(fragments, expected_model)
                    if version and arb is None and not complete:
                        route_deadline = deadline
                    if complete or (version and arb is not None):
                        break
                    if spark_page:
                        route_deadline = deadline
                        break
                if not received or complete or (version and arb is not None):
                    break
            if version or arb is not None:
                result = unavailable_firmware(diagnostics=diagnostics + [
                    f"response {route[2]:02x}.{route[3]}; {fragments.total} bytes"])
                result["arb_version"] = arb
                if version:
                    result.update(firmware_version=version, firmware_status="read", firmware_source=FIRMWARE_SOURCE)
                return result
            diagnostics.append(f"no aggregate package version from {route[2]:02x}.{route[3]}")
    except (OSError, ValueError, UnicodeError, NotImplementedError) as error:
        return unavailable_firmware(error=error, diagnostics=diagnostics)
    return unavailable_firmware(diagnostics=diagnostics)
