"""Local controller relay used by the Android advanced-calibration reference.

Provenance: digitech-gimbal MainActivity.open/wrap/send and ControllerSocket.java.
This route exists in the reference controller environment. It is not a generic
desktop aircraft USB connection and does not install or expose a relay. The
Android USB-host/RC-N1 adapter is a separate implementation, not ported here.
"""

import math
import socket
import struct
import time

from .camera_service.protocol import parse_packet


RELAY_ADDRESS = ("127.0.0.1", 40007)


def _positive(value):
    value = float(value)
    if not math.isfinite(value) or value <= 0:
        raise ValueError("Timeout must be positive and finite")
    return value


def open_controller_relay(*, timeout=0.12, connect_timeout=3.0, socket_factory=None):
    """Open only the reference's existing local relay; never scan or redirect.

    The caller must run in an environment already providing that authorized
    relay. ``socket_factory`` is dependency injection for offline tests.
    """
    timeout, connect_timeout = _positive(timeout), _positive(connect_timeout)
    factory = socket.create_connection if socket_factory is None else socket_factory
    stream = factory(RELAY_ADDRESS, timeout=connect_timeout)
    try:
        stream.settimeout(timeout)
    except BaseException:
        try:
            stream.close()
        except Exception:
            pass
        raise
    return ControllerRelayConnection(stream, timeout=timeout)


class ControllerRelayConnection:
    """Exclusive, bounded raw-DUML interface over the local TCP envelope.

    Writes validate one complete DUML frame and add exactly one source envelope.
    Reads preserve the incoming stream; the calibration engine scans DUML frames.
    A timed-out write has an unknown delivery outcome and cannot be retried here.
    """

    def __init__(self, stream, *, timeout=0.12):
        self.timeout = _positive(timeout)
        self._stream = stream
        self._closed = False
        self._failed = False

    def _ensure_open(self):
        if self._closed or self._failed:
            raise ConnectionError("Controller relay is closed or failed")

    def read(self, size):
        self._ensure_open()
        if type(size) is not int or size < 0:
            raise ValueError("Read size must be a nonnegative integer")
        if size == 0:
            return b""
        return self._read(size, self.timeout)

    def _read(self, size, timeout):
        try:
            self._stream.settimeout(timeout)
            data = self._stream.recv(size)
            if not data:
                raise ConnectionError("Controller relay disconnected")
            return data
        except TimeoutError:
            return b""
        except OSError:
            self._failed = True
            raise

    def write(self, frame):
        self._ensure_open()
        frame = bytes(frame)
        parse_packet(frame)
        if len(frame) != (frame[1] | ((frame[2] & 3) << 8)):
            raise ValueError("Write requires exactly one complete DUML frame")
        envelope = b"\x55\xcc\x49\x57" + struct.pack("<I", len(frame)) + frame
        try:
            self._stream.settimeout(self.timeout)
            self._stream.sendall(envelope)
        except OSError:
            self._failed = True
            raise
        return len(frame)

    def drain_input(self):
        """Discard pre-session input until quiet, with a time and byte bound."""
        self._ensure_open()
        deadline = time.monotonic() + 0.5
        consumed = 0
        while time.monotonic() < deadline and consumed < 65536:
            remaining = deadline - time.monotonic()
            if remaining <= 0:
                break
            data = self._read(min(4096, 65536 - consumed), min(0.02, remaining))
            if not data:
                return
            consumed += len(data)
        self._failed = True
        raise TimeoutError("Controller relay input did not become quiet before calibration")

    def reset_input_buffer(self):
        self.drain_input()

    def close(self):
        if not self._closed:
            self._closed = True
            self._stream.close()

    def __enter__(self):
        self._ensure_open()
        return self

    def __exit__(self, exc_type, exc, traceback):
        if exc_type is None:
            self.close()
        else:
            try:
                self.close()
            except Exception:
                pass
