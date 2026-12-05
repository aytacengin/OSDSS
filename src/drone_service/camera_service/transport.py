"""Read-only framing from Moduller/kalibrasyon/gimbal_kalibrasyon.py:read_packet.

Adaptation: monotonic deadlines, positive finite timeouts and invalid-length
rejection. No transport driver, enumeration or device-opening code is included.
The supplied transport must itself use bounded reads/writes: this reader cannot
interrupt a driver blocked inside read().
"""

import math
import time
from typing import Protocol

from .protocol import SOF


class CameraReadTransport(Protocol):
    """Legacy reference connection, already opened by the caller.

    Sending a serial-number query writes request bytes to the connection but
    does not change device state. This is not the timeout-keyword contract in
    drone_service.transport. reset_input_buffer() is optional and probed by the
    model helpers, matching the desktop reference.
    """

    def read(self, size: int) -> bytes: ...
    def write(self, data: bytes) -> int | None: ...


def validate_timeout(timeout: float) -> float:
    value = float(timeout)
    if not math.isfinite(value) or value <= 0:
        raise ValueError("Timeout must be a positive finite number of seconds.")
    return value


def read_packet(transport: CameraReadTransport, timeout: float = 3.0) -> bytes:
    """Read one framed packet; checksums are validated by parse_packet()."""
    deadline = time.monotonic() + validate_timeout(timeout)
    while time.monotonic() < deadline:
        byte = transport.read(1)
        if byte and byte[0] == SOF:
            break
    else:
        raise TimeoutError("No DUML frame start received.")
    rest = b""
    while len(rest) < 2 and time.monotonic() < deadline:
        rest += transport.read(2 - len(rest))
    if len(rest) < 2:
        raise TimeoutError("DUML length bytes not received.")
    total_len = rest[0] | ((rest[1] & 3) << 8)
    if not 13 <= total_len <= 0x3FF:
        raise ValueError("Invalid DUML encoded length.")
    frame = bytes([SOF]) + rest
    while len(frame) < total_len and time.monotonic() < deadline:
        chunk = transport.read(total_len - len(frame))
        if chunk:
            frame += chunk
    if len(frame) < total_len:
        raise TimeoutError("Incomplete DUML frame.")
    return frame[:total_len]
