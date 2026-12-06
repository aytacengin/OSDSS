"""Explicitly consented installation registration; no automatic network work.

An installation is identified by a locally generated UUID, never a hardware
fingerprint. Computer name/country/city are supplied by the host's consent UI;
this module does not inspect the hostname, GPS, public IP or location services.
The host schedules optional heartbeats while open. Disabling consent prevents
subsequent sends; it does not delete records already accepted by the server.
"""
from __future__ import annotations

import json
import os
from pathlib import Path
import re
import tempfile
import threading
from urllib.request import Request, build_opener
import uuid

from .diagnostics import APP_VERSION, NoRedirect, validate_endpoint

HEARTBEAT_INTERVAL_SECONDS = 15 * 60
REQUIRED_NOTICE_VERSION = 1
MAX_STATE_BYTES = 8 * 1024
MAX_ACK_BYTES = 16 * 1024
_LIMITS = {"computer_name": 120, "country": 80, "city": 120}


def _text(name, value):
    if not isinstance(value, str):
        raise ValueError(f"{name} must be text")
    if re.search(r"[\x00-\x1f\x7f]", value):
        raise ValueError(f"{name} must be a single line without control characters")
    value = value.strip()
    if len(value) > _LIMITS[name]:
        raise ValueError(f"{name} exceeds {_LIMITS[name]} characters")
    return value


def _identifier(value):
    try:
        parsed = uuid.UUID(value)
    except (ValueError, TypeError, AttributeError) as error:
        raise ValueError("Invalid installation identifier") from error
    if parsed.version != 4 or str(parsed) != value:
        raise ValueError("Installation identifier must be a canonical UUIDv4")
    return value


def _notice_version(value):
    if type(value) is not int or value < 0:
        raise ValueError("Notice version must be a nonnegative integer")
    return value


class Registration:
    """Persisted opt-in state. Construction/save never send a request.

    Invalid or unreadable existing state raises rather than silently granting
    consent or replacing the installation identity. The host can report this
    local configuration error without preventing offline service use.
    """
    def __init__(self, root):
        self.root = Path(root)
        self.path = self.root / "installation-registration.json"
        self._lock = threading.RLock()
        self.root.mkdir(parents=True, exist_ok=True)
        if not self.path.exists():
            initial = {"schema_version": 1, "installation_id": str(uuid.uuid4()),
                       "consented": False, "prompted": False, "notice_version": 0,
                       "computer_name": "", "country": "", "city": ""}
            try:
                self._write(initial, exclusive=True)
            except FileExistsError:
                pass  # A concurrent application instance created the identity.
        self._reload()

    def _write(self, value, *, exclusive=False):
        encoded = (json.dumps(value, ensure_ascii=False, allow_nan=False) + "\n").encode("utf-8")
        if len(encoded) > MAX_STATE_BYTES:
            raise ValueError("Installation registration exceeds its size limit")
        descriptor, name = tempfile.mkstemp(prefix=".registration-", suffix=".tmp", dir=self.root)
        temporary = Path(name)
        try:
            with os.fdopen(descriptor, "wb") as stream:
                stream.write(encoded)
                stream.flush()
                os.fsync(stream.fileno())
            if exclusive:
                # Publishing a complete file without replacing another instance's
                # UUID is atomic on the local Windows/Linux filesystems we use.
                os.link(temporary, self.path)
            else:
                temporary.replace(self.path)
        finally:
            temporary.unlink(missing_ok=True)

    def _reload(self):
        if self.path.stat().st_size > MAX_STATE_BYTES:
            raise ValueError("Installation registration exceeds its size limit")
        value = json.loads(self.path.read_text(encoding="utf-8"))
        if not isinstance(value, dict) or value.get("schema_version") != 1:
            raise ValueError("Unsupported installation registration")
        identifier = _identifier(value.get("installation_id"))
        if type(value.get("consented")) is not bool or type(value.get("prompted")) is not bool:
            raise ValueError("Installation consent must be an explicit boolean")
        notice_version = _notice_version(value.get("notice_version", 0))
        fields = {field: _text(field, value.get(field)) for field in _LIMITS}
        self.installation_id = identifier
        self.consented, self.prompted = value["consented"], value["prompted"]
        self.notice_version = notice_version
        self.computer_name, self.country, self.city = (fields[name] for name in _LIMITS)

    @property
    def required_registration_complete(self):
        """Whether the loaded state records acceptance of the current notice.

        Legacy consent alone is insufficient. The host separately validates its
        city selection and controls whether service use requires registration.
        This local marker is not part of the server registration payload.
        """
        return bool(self.consented and self.notice_version >= REQUIRED_NOTICE_VERSION
                    and self.computer_name.strip() and self.country.strip())

    def save(self, consented, computer_name, country, city, *, notice_version=0):
        """Record a decision atomically, with the explicitly accepted notice.

        Callers using the original four arguments retain generic consent without
        implying that the application's current required notice was accepted.
        """
        if type(consented) is not bool:
            raise ValueError("Installation consent must be an explicit boolean")
        notice_version = _notice_version(notice_version)
        fields = {name: _text(name, value) for name, value in
                  (("computer_name", computer_name), ("country", country), ("city", city))}
        with self._lock:
            self._reload()
            record = {"schema_version": 1, "installation_id": self.installation_id,
                      "consented": consented, "prompted": True,
                      "notice_version": notice_version, **fields}
            self._write(record)
            self._reload()

    def send(self, endpoint, source_commit=None, *, opener=None):
        """Send one registration/heartbeat, returning its validated ACK or None.

        None means consent is absent or no endpoint is configured. Network and
        invalid acknowledgements raise without altering the saved choice/UUID.
        A previously started HTTP request can finish while consent is disabled;
        each subsequent call reloads persistent consent before sending.
        """
        with self._lock:
            self._reload()
            if not self.consented or not endpoint or not str(endpoint).strip():
                return None
            endpoint = validate_endpoint(endpoint.strip())
            if source_commit is not None and (not isinstance(source_commit, str) or
                    re.fullmatch(r"[0-9a-f]{40}", source_commit) is None):
                raise ValueError("Source commit must be a lowercase 40-character hash or None")
            registration = {"installation_id": self.installation_id,
                            "computer_name": self.computer_name, "country": self.country,
                            "city": self.city, "location_source": "user",
                            "app_version": APP_VERSION, "source_commit": source_commit}
        body = json.dumps({"schema_version": 1, "registration": registration},
                          ensure_ascii=False, allow_nan=False).encode("utf-8")
        request = Request(endpoint, data=body, method="POST",
                          headers={"Content-Type": "application/json", "User-Agent": "OSDSS/" + APP_VERSION})
        transport = opener or build_opener(NoRedirect())
        with transport.open(request, timeout=8) as response:
            if response.status not in {200, 201, 202}:
                raise ValueError("Registration server did not accept the request")
            data = response.read(MAX_ACK_BYTES + 1)
        if len(data) > MAX_ACK_BYTES:
            raise ValueError("Registration acknowledgement exceeds its size limit")
        acknowledgement = json.loads(data)
        if (not isinstance(acknowledgement, dict)
                or type(acknowledgement.get("schema_version")) is not int
                or acknowledgement["schema_version"] != 1
                or acknowledgement.get("installation_id") != registration["installation_id"]
                or acknowledgement.get("accepted") is not True):
            raise ValueError("Invalid registration acknowledgement")
        return acknowledgement
