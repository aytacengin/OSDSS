"""Narrow aircraft model query from the desktop read_ac_model implementation.

Source: DJI Service Tool / Moduller/kalibrasyon/gimbal_kalibrasyon.py.
This reads a model response only. It does not authenticate a physical aircraft,
change mode, enable debug access or establish firmware compatibility.
"""

from dataclasses import dataclass
import re
import time

from .camera_service.protocol import Dev, build_packet, parse_packet
from .camera_service.transport import read_packet, validate_timeout


class IdentityError(ConnectionError):
    """The aircraft did not supply a unique matching model response."""


@dataclass(frozen=True)
class AircraftIdentity:
    model_code: str
    raw_payload: bytes
    raw_frame: bytes

    def to_dict(self) -> dict[str, str]:
        return {"model_code": self.model_code,
                "raw_payload_hex": self.raw_payload.hex(),
                "raw_frame_hex": self.raw_frame.hex()}


_MODEL = re.compile(rb"(?<![A-Z0-9])(?:W[AM][0-9]{3,4}[A-Z]?|MG1S?|MAT(?:100|200|600)|P3[SCX])(?![A-Z0-9])", re.I)


def read_aircraft_identity(transport, *, expected_model: str, timeout: float = 3.0) -> AircraftIdentity:
    """Read and require the caller's exact aircraft model, using an open connection.

    The caller selects the physical endpoint. This result is not corroborated
    device identity for DeviceSession. The supplied transport needs bounded I/O.
    Unrelated and corrupt responses are ignored; mismatched models fail closed.
    """
    timeout = validate_timeout(timeout)
    if not isinstance(expected_model, str):
        raise ValueError("An explicit expected aircraft model is required")
    expected_model = expected_model.upper().strip()
    try:
        expected_bytes = expected_model.encode("ascii")
    except UnicodeEncodeError as exc:
        raise ValueError("Expected aircraft model must be an ASCII model code") from exc
    if _MODEL.fullmatch(expected_bytes) is None:
        raise ValueError("Expected aircraft model must be an exact aircraft model code")
    return _query_aircraft_identity(transport, expected_model=expected_model, timeout=timeout)


def detect_aircraft_identity(transport, *, timeout=1.2):
    """Read the model reported by a selected DJI endpoint, without choosing it."""
    return _query_aircraft_identity(transport, expected_model=None, timeout=validate_timeout(timeout))


def _query_aircraft_identity(transport, *, expected_model, timeout):
    sequence = 1
    packet = build_packet(sender=Dev.PC, sender_index=1, receiver=0,
                          cmd_set=0, cmd_id=1, payload=b"\x00", seq=sequence, flags=0x40)
    reset = getattr(transport, "reset_input_buffer", None)
    if reset is not None:
        reset()
    deadline = time.monotonic() + timeout
    written = transport.write(packet)
    if written is not None and written != len(packet):
        raise OSError("Incomplete aircraft model query write")
    while time.monotonic() < deadline:
        remaining = deadline - time.monotonic()
        if remaining <= 0:
            break
        try:
            raw = read_packet(transport, timeout=min(0.8, remaining))
            decoded = parse_packet(raw)
        except (TimeoutError, ValueError):
            continue
        if (decoded["cmd_set"], decoded["cmd_id"]) != (0, 1):
            continue
        if (decoded["receiver"], decoded["receiver_index"]) != (Dev.PC, 1):
            continue
        payload = decoded["payload"]
        models = {match.group().decode("ascii").upper() for match in _MODEL.finditer(payload)}
        if not models:
            continue
        if len(models) != 1 or (expected_model is not None and models != {expected_model}):
            raise IdentityError("Aircraft model response differs from the expected model or is ambiguous")
        return AircraftIdentity(next(iter(models)), payload, bytes(raw))
    raise IdentityError("No matching aircraft model response was received")



def read_aircraft_serial(transport, *, timeout=3.0):
    """Read the aircraft identifier, with the reference flight-controller fallback."""
    from .common_queries import send_common_query, read_common_reply
    deadline = time.monotonic() + validate_timeout(timeout)
    # Read the full aircraft number first. Some older aircraft (including
    # Spark) publish it in the flight controller's GetVersion response instead.
    routes = ((3, 6), (8, 3), (3, 0), (8, 0), (1, 0))
    for sequence, (peer, index) in enumerate(routes, start=0x5201):
        route = (Dev.PC, 1, peer, index)
        send_common_query(transport, route, 0x51, sequence, b"\x04")
        payload = read_common_reply(transport, route, 0x51, sequence,
                                    min(deadline, time.monotonic() + timeout / 8))
        if payload and len(payload) > 3 and payload[0] == 0:
            length = int.from_bytes(payload[1:3], "little")
            value = payload[3:3 + length]
            if len(value) == length and re.fullmatch(rb"[A-Za-z0-9]{8,32}", value):
                return value.decode("ascii")
        if time.monotonic() >= deadline:
            return None
    route = (Dev.PC, 0, 3, 0)
    send_common_query(transport, route, 1, 0x5210, b"")
    payload = read_common_reply(transport, route, 1, 0x5210, deadline)
    if payload and payload[0] == 0:
        # The flight controller's 16-byte identification field follows the
        # status byte. Never substitute a USB descriptor or a gimbal serial.
        found = re.search(rb"(?<![A-Za-z0-9])[A-Za-z0-9]{8,16}(?![A-Za-z0-9])", payload[1:17])
        if found and re.search(rb"[0-9]", found.group()) and re.search(rb"[A-Za-z]", found.group()):
            return found.group().decode("ascii")
    return None
