"""Offline identity and reconnect state model; no device commands or I/O.

Future adapters must obtain fresh observations from documented identity/mode
queries. A generic USB serial, VID/PID, COM name or model alone is insufficient.
This state model checks evidence consistency; it cannot authenticate hardware.
"""

from dataclasses import dataclass
from enum import Enum

from .profiles import DeviceProfile
from .transport import Endpoint


class DeviceMode(str, Enum):
    UNKNOWN = "unknown"
    NORMAL = "normal"
    FACTORY = "factory"
    BOOTLOADER = "bootloader"


class SessionError(ValueError):
    """Missing, stale, ambiguous or inconsistent device observations."""


@dataclass(frozen=True)
class DeviceIdentity:
    model_code: str
    device_id: str
    topology: str

    def __post_init__(self):
        if not all(isinstance(x, str) and x.strip() for x in (self.model_code, self.device_id, self.topology)):
            raise SessionError("Model, corroborated device identity and topology are required")


@dataclass(frozen=True)
class ConnectionObservation:
    identity: DeviceIdentity
    endpoint: Endpoint
    mode: DeviceMode
    discovery_generation: int
    identity_evidence: str
    mode_evidence: str

    def __post_init__(self):
        if not isinstance(self.mode, DeviceMode):
            raise SessionError("Use an explicit DeviceMode")
        if type(self.discovery_generation) is not int or self.discovery_generation < 1:
            raise SessionError("A fresh discovery generation is required")
        if self.identity.topology != self.endpoint.topology:
            raise SessionError("Identity and endpoint topology disagree")
        if not self.identity_evidence.strip():
            raise SessionError("Corroborating identity evidence is required")
        if self.mode != DeviceMode.UNKNOWN and not self.mode_evidence.strip():
            raise SessionError("An observed mode needs separate evidence")


class DeviceSession:
    """Track one physical device across new USB addresses and COM locators.

    All transitions are observations supplied by the caller, never a command
    dispatcher. ``ready`` means identity/mode were observed, not that a service
    operation is supported, executed or completed.
    """

    def __init__(self, profile: DeviceProfile, identity: DeviceIdentity):
        if not profile.matches_model(identity.model_code):
            raise SessionError("Identity does not match the selected model profile")
        self.profile = profile
        self.identity = identity
        self._observation = None
        self._generation = 0
        self._expected_mode = None

    @property
    def observation(self) -> ConnectionObservation | None:
        return self._observation

    @property
    def ready(self) -> bool:
        return self._observation is not None and self._observation.mode != DeviceMode.UNKNOWN and self._expected_mode is None

    def disconnect(self) -> None:
        self._observation = None

    def expect_reconnect(self, mode: DeviceMode) -> None:
        """Invalidate the old connection before an externally managed transition."""
        if not isinstance(mode, DeviceMode) or mode == DeviceMode.UNKNOWN:
            raise SessionError("Expected mode must be explicit")
        self.disconnect()
        self._expected_mode = mode

    def reconnect(self, observations: tuple[ConnectionObservation, ...]) -> ConnectionObservation:
        """Accept exactly one fresh match; never choose the first COM/USB result."""
        self.disconnect()
        if not observations:
            raise SessionError("No device observations; rediscovery is required")
        generations = {item.discovery_generation for item in observations}
        if len(generations) != 1 or next(iter(generations)) <= self._generation:
            raise SessionError("Stale or mixed discovery results")
        self._generation = next(iter(generations))
        matches = [item for item in observations if item.identity == self.identity]
        if len(matches) != 1:
            raise SessionError("Expected one corroborated physical-device match")
        match = matches[0]
        if self._expected_mode is not None and match.mode != self._expected_mode:
            raise SessionError("Connection returned but the expected mode is not observed")
        self._observation = match
        self._expected_mode = None
        return match

    def require_ready(self, mode: DeviceMode | None = None) -> ConnectionObservation:
        if not self.ready or (mode is not None and self._observation.mode != mode):
            raise SessionError("A fresh connection in the required mode is missing")
        return self._observation
