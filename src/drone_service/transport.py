"""Common I/O contracts for future LibUSB and serial/COM drivers.

No driver is opened by this module. A locator is temporary, not device identity.
Timeouts use seconds; read may return fewer bytes than requested. Drivers must
raise on disconnection and report partial writes instead of assuming success.
Protocol framing and service commands belong above this layer.
"""

from dataclasses import dataclass
from typing import Literal, Protocol

TransportKind = Literal["libusb", "serial", "simulated"]


@dataclass(frozen=True)
class Endpoint:
    kind: TransportKind
    locator: str
    topology: str

    def __post_init__(self):
        if self.kind not in {"libusb", "serial", "simulated"}:
            raise ValueError("Unknown transport kind")
        if not self.locator.strip() or not self.topology.strip():
            raise ValueError("A current locator and physical topology are required")


class Transport(Protocol):
    """One explicitly opened endpoint; this interface does not define packets."""

    def read(self, size: int, *, timeout: float) -> bytes: ...
    def write(self, data: bytes, *, timeout: float) -> int: ...
    def close(self) -> None: ...


class TransportBackend(Protocol):
    """Fresh discovery on every connection attempt; no cached address fallback."""

    def discover(self) -> tuple[Endpoint, ...]: ...
    def open(self, endpoint: Endpoint, *, timeout: float) -> Transport: ...
