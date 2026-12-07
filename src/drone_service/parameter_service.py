"""Ordinary indexed parameter service extracted from DJI Service Tool.

Provenance:
* Moduller/editor/parametre_editor.py: count/definition/value requests, listing,
  backups and the ordinary single-parameter write request.
* tools/mavic2_certificate_test/parameters.py: strict definition/value response
  layout, fresh metadata checks, explicit write acknowledgement and readback.
* tools/mavic3_enterprise_patch/parameter_values.py: DJI numeric type IDs.

Adaptations: package-local codec, finite timeouts, strict status/index/sequence
checks and writes restricted to metadata whose numeric width and bounds are
understood. No CSV fallback IDs, inferred types, bulk writes, automatic restore,
device opening, factory/debug mode or firmware operations are included.
This protocol implementation does not establish model/firmware compatibility.
The caller must select the intended aircraft and exclusively own its connection.
"""

from dataclasses import dataclass
import json
import math
from pathlib import Path
import struct
import time

from .camera_service.protocol import Dev, build_packet, parse_packet
from .camera_service.transport import CameraReadTransport, read_packet, validate_timeout


_TYPE_FORMATS = {
    0: ("uint8", "B"), 1: ("uint16", "H"), 2: ("uint32", "I"),
    3: ("uint64", "Q"), 4: ("int8", "b"), 5: ("int16", "h"),
    6: ("int32", "i"), 7: ("int64", "q"), 8: ("float32", "f"),
    9: ("float64", "d"), 10: ("bytes", None), 11: ("string", None),
}
_WRITABLE_TYPES = frozenset((0, 1, 2, 4, 5, 6, 8))

# Operator settings present in the reference editor's parameter dictionary.
# Names and aliases vary by firmware. Never reuse an index from another aircraft.
_OPERATOR_SETTINGS = frozenset({
    "g_config.control.tilt_exp_mid_point", "g_config.control.yaw_exp_mid_point",
    "rc_throttle_sensitivity", "tilt_sensitive_gain", "g_config.control.rc_tilt_sensitivity",
    "mode_manual_cfg_rot_camera_roll_en",
    *(f"g_config.mode_{mode}_cfg.{axis}_exp_mid_point"
      for mode in ("normal", "sport", "gentle", "atti_normal") for axis in ("lift", "tilt", "tors")),
    *(f"mode_tripod_cfg_{axis}_exp_mid_point" for axis in ("lift", "tilt", "tors")),
})


def is_operator_setting(name):
    return any(alias in _OPERATOR_SETTINGS for alias in name.split("|"))


class ParameterError(RuntimeError):
    """Parameter service operation failed; no success should be inferred."""


class ParameterProtocolError(ParameterError):
    """The response does not match the supported indexed-parameter schema."""


class ParameterDeviceError(ParameterError):
    """The device returned a nonzero status."""

    def __init__(self, status: int):
        self.status = status
        super().__init__(f"Device rejected the parameter request (status {status}).")


class UnsupportedParameterType(ParameterError):
    """Metadata does not establish a supported type, width or numeric range."""


class ParameterReadbackError(ParameterError):
    """A write was acknowledged but the resulting value was not verified."""


class ParameterChangedError(ParameterError):
    """Metadata or value changed since the caller's expected snapshot."""


@dataclass(frozen=True)
class ParameterDefinition:
    index: int
    name: str
    type_id: int
    size: int
    default: int | float | None
    minimum: int | float | None
    maximum: int | float | None
    raw_response: bytes

    @property
    def type_name(self) -> str:
        return _TYPE_FORMATS.get(self.type_id, ("unknown", None))[0]

    @property
    def writable_numeric_metadata(self) -> bool:
        fmt = _TYPE_FORMATS.get(self.type_id, ("unknown", None))[1]
        return (
            self.type_id in _WRITABLE_TYPES
            and fmt is not None
            and self.size == struct.calcsize("<" + fmt)
            and self.minimum is not None and self.maximum is not None
            and self.minimum <= self.maximum
        )

    def to_dict(self) -> dict:
        return {
            "index": self.index, "name": self.name, "type_id": self.type_id,
            "type_name": self.type_name, "size": self.size,
            "default": self.default, "minimum": self.minimum, "maximum": self.maximum,
            "definition_hex": self.raw_response.hex(),
            "default_slot_hex": self.raw_response[10:14].hex(),
            "minimum_slot_hex": self.raw_response[14:18].hex(),
            "maximum_slot_hex": self.raw_response[18:22].hex(),
            "writable_numeric_metadata": self.writable_numeric_metadata,
        }


@dataclass(frozen=True)
class ParameterRecord:
    definition: ParameterDefinition
    raw_value: bytes
    value: int | float | str | None

    def to_dict(self) -> dict:
        return {**self.definition.to_dict(), "value_hex": self.raw_value.hex(),
                "value": self.value}


def _index(index: int) -> int:
    if isinstance(index, bool) or not isinstance(index, int) or not 0 <= index <= 0xFFFF:
        raise ValueError("Parameter index must be an integer from 0 to 65535.")
    return index


def _status(payload: bytes) -> None:
    # A short, nonzero status is an error, not an alternative success schema.
    if len(payload) == 2 and int.from_bytes(payload, "little"):
        raise ParameterDeviceError(int.from_bytes(payload, "little"))
    if len(payload) < 4:
        raise ParameterProtocolError("Parameter response has no complete status.")
    status = int.from_bytes(payload[:4], "little")
    if status:
        raise ParameterDeviceError(status)


def _decode_number(type_id: int, raw: bytes) -> int | float | None:
    fmt = _TYPE_FORMATS.get(type_id, ("unknown", None))[1]
    if fmt is None or len(raw) != struct.calcsize("<" + fmt):
        return None
    value = struct.unpack("<" + fmt, raw)[0]
    if isinstance(value, float) and not math.isfinite(value):
        return None
    return value


def _decode_definition(index: int, payload: bytes) -> ParameterDefinition:
    _status(payload)
    if len(payload) < 24 or int.from_bytes(payload[4:6], "little") != index:
        raise ParameterProtocolError("Parameter definition index/length mismatch.")
    type_id, size = struct.unpack_from("<HH", payload, 6)
    if not 1 <= size <= 256:
        raise ParameterProtocolError("Parameter definition has an unsupported size.")
    name, terminator, _trailing = payload[22:].partition(b"\0")
    if not terminator or not name or not name.isascii() or not name.decode("ascii").isprintable():
        raise ParameterProtocolError("Parameter definition has no valid terminated name.")
    # The reference layout has three four-byte slots: default, minimum, maximum.
    # Wider numbers and unknown types retain raw slots instead of invented limits.
    numbers = [None, None, None]
    if type_id < 10 and size <= 4:
        numbers = [_decode_number(type_id, payload[offset:offset + size])
                   for offset in (10, 14, 18)]
    return ParameterDefinition(index, name.decode("ascii"), type_id, size,
                               numbers[0], numbers[1], numbers[2], bytes(payload))


def _decode_value(definition: ParameterDefinition, raw: bytes) -> int | float | str | None:
    if definition.type_id == 11:
        try:
            return raw.rstrip(b"\0").decode("utf-8")
        except UnicodeDecodeError:
            return None
    return _decode_number(definition.type_id, raw)


def _encode_value(definition: ParameterDefinition, value: int | float | str) -> bytes:
    if not definition.writable_numeric_metadata:
        raise UnsupportedParameterType(
            "Writing requires a supported numeric type, exact width and decoded bounds.")
    if isinstance(value, bool):
        raise ValueError("Use an explicit numeric value, not a Boolean.")
    fmt = _TYPE_FORMATS[definition.type_id][1]
    if fmt == "f":
        try:
            number = float(value)
        except (TypeError, ValueError, OverflowError) as exc:
            raise ValueError("Expected a finite numeric parameter value.") from exc
        if not math.isfinite(number):
            raise ValueError("Parameter value must be finite.")
    else:
        if isinstance(value, int):
            number = value
        elif isinstance(value, str):
            try:
                text = value.strip()
                number = int(text, 16 if text.lower().startswith(("0x", "-0x", "+0x")) else 10)
            except ValueError as exc:
                raise ValueError("Expected an integer parameter value.") from exc
        else:
            raise ValueError("An integer parameter cannot be written from a floating value.")
    if not definition.minimum <= number <= definition.maximum:
        raise ValueError("Parameter value is outside the device-reported bounds.")
    try:
        encoded = struct.pack("<" + fmt, number)
    except (struct.error, OverflowError) as exc:
        raise ValueError("Parameter value does not fit the device-reported type.") from exc
    represented = _decode_number(definition.type_id, encoded)
    if represented is None or not definition.minimum <= represented <= definition.maximum:
        raise ValueError("Encoded parameter value is outside the device-reported bounds.")
    return encoded


class ParameterClient:
    """Indexed parameter operations over an already-open, exclusively owned link.

    The reference editor uses host sender_index=1. Other established profiles
    can explicitly provide a different host index; this class never probes or
    switches modes. timeout applies to each request, not an entire table scan.
    Driver reads and writes must themselves be bounded by the supplied backend.
    No automatic writes occur during reading, listing or backing up parameters.
    """

    def __init__(self, transport: CameraReadTransport, timeout: float = 1.0,
                 *, sender_index: int = 1):
        self.transport = transport
        self.timeout = validate_timeout(timeout)
        if isinstance(sender_index, bool) or not isinstance(sender_index, int) or not 0 <= sender_index <= 7:
            raise ValueError("Host sender index must be an integer from 0 to 7.")
        self.sender_index = sender_index
        self._sequence = 0x3000
        self.last_table_response: bytes | None = None

    def _exchange(self, command: int, payload: bytes) -> bytes:
        self._sequence = (self._sequence + 1) & 0xFFFF
        sequence = self._sequence
        request = build_packet(
            sender=Dev.PC, sender_index=self.sender_index, receiver=3,
            receiver_index=0, cmd_set=3, cmd_id=command, payload=payload,
            seq=sequence, flags=0x40)
        written = self.transport.write(request)
        if written is not None and written != len(request):
            raise OSError("Incomplete parameter request write.")
        deadline = time.monotonic() + self.timeout
        while True:
            remaining = deadline - time.monotonic()
            if remaining <= 0:
                raise TimeoutError("Parameter response timed out.")
            try:
                response = parse_packet(read_packet(self.transport, timeout=remaining))
            except (ValueError, TimeoutError):
                continue
            if (response["cmd_set"], response["cmd_id"], response["seq"]) != (3, command, sequence):
                continue
            if (response["sender"], response["sender_index"], response["receiver"],
                    response["receiver_index"]) != (3, 0, Dev.PC, self.sender_index):
                continue
            payload = response["payload"]
            _status(payload)
            return payload

    def count(self) -> int:
        """Read table zero's count; reject unsupported responses without fallback IDs."""
        payload = self._exchange(0xE0, b"\0\0")
        if len(payload) != 12:
            raise ParameterProtocolError("Unsupported parameter-count response layout.")
        count = int.from_bytes(payload[8:12], "little")
        if not 1 <= count <= 8000:
            raise ParameterProtocolError("Device parameter count is outside the supported range.")
        self.last_table_response = bytes(payload)
        return count

    def definition(self, index: int) -> ParameterDefinition:
        index = _index(index)
        payload = self._exchange(0xE1, struct.pack("<HH", 0, index))
        return _decode_definition(index, payload)

    def _read_value(self, definition: ParameterDefinition) -> ParameterRecord:
        payload = self._exchange(0xE2, struct.pack("<HHH", 0, 1, definition.index))
        if len(payload) != 6 + definition.size or int.from_bytes(payload[4:6], "little") != definition.index:
            raise ParameterProtocolError("Parameter value index/length mismatch.")
        raw = bytes(payload[6:])
        return ParameterRecord(definition, raw, _decode_value(definition, raw))

    def read(self, index: int, *, progress=None) -> ParameterRecord:
        """Read fresh metadata and value; unknown types remain available as raw bytes."""
        definition = self.definition(index)
        if progress:
            progress(1, 2)
        return self._read_value(definition)

    def read_all(self, limit: int | None = None, *, progress=None) -> list[ParameterRecord]:
        """Read the reported table sequentially; fail on incomplete records."""
        if limit is not None and (isinstance(limit, bool) or not isinstance(limit, int) or limit < 0):
            raise ValueError("Limit must be a nonnegative integer or None.")
        count = self.count()
        if limit is not None:
            count = min(count, limit)
        records = []
        for index in range(count):
            records.append(self.read(index))
            if progress:
                progress(index + 1, count)
        return records

    def backup_json(self, path: str | Path, limit: int | None = None, *, progress=None) -> Path:
        """Read parameters and exclusively create a local JSON snapshot.

        Existing files are never overwritten, including a file created by
        another process while device reads are in progress. No restore occurs.
        """
        records = self.read_all(limit=limit, progress=progress)
        backup = {
            "schema_version": 1,
            "scope": "indexed_parameter_table_zero",
            "table_response_hex": self.last_table_response.hex() if self.last_table_response else None,
            "complete_table": len(records) == int.from_bytes(self.last_table_response[8:12], "little"),
            "parameters": [record.to_dict() for record in records],
        }
        target = Path(path)
        content = json.dumps(backup, ensure_ascii=False, indent=2, allow_nan=False) + "\n"
        with target.open("x", encoding="utf-8") as stream:
            stream.write(content)
        return target

    def write(self, index: int, value: int | float | str,
              *, expected: ParameterRecord | None = None, progress=None) -> ParameterRecord:
        """Write one ordinary numeric parameter and verify its readback.

        Reads fresh metadata/current value first. If expected is supplied, both
        must still match that snapshot. Unknown type/size/bounds are never guessed.
        A timeout, device error or mismatched readback raises; it is not success
        and does not imply that a previous write was rolled back. No retries,
        automatic rollback, bulk write or restore are performed.
        """
        current = self.read(index)
        if expected is not None and (
            expected.definition.index != index
            or expected.definition.raw_response != current.definition.raw_response
            or expected.raw_value != current.raw_value
        ):
            raise ParameterChangedError("Parameter metadata or value changed since the snapshot.")
        desired = _encode_value(current.definition, value)
        if progress:
            progress(2, 4)
        if desired == current.raw_value:
            return current
        payload = self._exchange(0xE3, struct.pack("<HHH", 0, 1, index) + desired)
        expected_ack = struct.pack("<HHH", 0, 0, index)
        if payload not in (expected_ack, expected_ack + desired):
            raise ParameterProtocolError("Device write acknowledgement did not match the parameter/value.")
        if progress:
            progress(3, 4)
        verified = self._read_value(current.definition)
        if verified.raw_value != desired:
            raise ParameterReadbackError("Device readback differs from the requested parameter value.")
        return verified
