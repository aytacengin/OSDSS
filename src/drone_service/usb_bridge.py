"""Explicit DJI USB sharing through the installed USB Nexus 1.1 service.

This adapter uses USB Nexus's documented-in-source ``api`` CLI command. The
command talks to a *local* named pipe (Windows) or Unix socket; USB Nexus owns
the authenticated TLS connection and the USB drivers. No device is shared,
paired or attached on import, construction, discovery or status inspection.

Wire contract: USB Nexus v1.1.3, commit
5607c00f30049df88dad6d1fbc92449eb50ff681, crates/usbnexus-core/src/api.rs and
crates/usbnexus-cli/src/main.rs. This module is an independent API client, not
decompiled AirForge code. A DJI vendor ID identifies a USB candidate, not its
aircraft model; the normal OSDSS detector still identifies an attached drone.
"""
from __future__ import annotations

import ipaddress
import json
import os
from pathlib import Path
import re
import subprocess
import sys
from typing import Any, Callable


DJI_VENDOR_ID = 0x2CA3
MINIMUM_NEXUS_VERSION = (1, 1, 3)
NEXUS_SOURCE_COMMIT = "5607c00f30049df88dad6d1fbc92449eb50ff681"
NEXUS_RELEASE_URL = "https://github.com/inversa-bilisim/usb-nexus/releases/tag/v1.1.3"
MAX_RESPONSE_BYTES = 2 * 1024 * 1024


class UsbBridgeError(RuntimeError):
    """Stable error code plus a technical detail suitable for a details view."""

    def __init__(self, code: str, message: str):
        self.code = code
        self.message = message
        super().__init__(message)


def find_nexus_executable() -> Path | None:
    """Locate an explicitly configured or installed service binary, not PATH."""
    configured = os.environ.get("OSDSS_USBNEXUS_EXE")
    if configured:
        path = Path(configured).expanduser()
        return path.resolve() if path.is_absolute() and path.is_file() else None
    candidates: list[Path] = []
    if sys.platform == "win32":
        # The official installer supports a custom install directory. Its
        # service ImagePath is the authoritative location in that case.
        try:
            import winreg
            with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE,
                                r"SYSTEM\CurrentControlSet\Services\usbnexus") as key:
                image_path, _ = winreg.QueryValueEx(key, "ImagePath")
            match = re.match(r'^\s*"([^"]+\.exe)"(?:\s|$)', image_path, re.I)
            if not match:
                match = re.match(r'^\s*([^\s]+\.exe)(?:\s|$)', image_path, re.I)
            if match:
                candidates.append(Path(os.path.expandvars(match.group(1))))
        except (OSError, ImportError, TypeError):
            pass
        for variable in ("ProgramW6432", "ProgramFiles", "ProgramFiles(x86)"):
            base = os.environ.get(variable)
            if base:
                candidates.extend(Path(base) / folder / "usbnexus.exe"
                                  for folder in ("USB Nexus", "USB.Nexus"))
        local = os.environ.get("LOCALAPPDATA")
        if local:
            candidates.append(Path(local) / "Programs" / "USB Nexus" / "usbnexus.exe")
    else:
        candidates.extend(Path(path) for path in
                          ("/usr/bin/usbnexus", "/usr/local/bin/usbnexus", "/opt/homebrew/bin/usbnexus"))
    return next((path.resolve() for path in candidates
                 if path.is_absolute() and path.is_file()), None)


def validate_peer_address(address: str) -> str:
    """Accept a host[:port] (including the local internet tunnel endpoint)."""
    if not isinstance(address, str):
        raise UsbBridgeError("invalid_address", "Enter a host name or IP address, optionally followed by a port.")
    address = address.strip()
    if not address or len(address) > 300 or re.search(r"[\s/\\?#@\x00-\x1f]", address):
        raise UsbBridgeError("invalid_address", "Enter a host name or IP address, not a URL or command.")
    port = None
    if address.startswith("["):
        match = re.fullmatch(r"\[([^]]+)\](?::([0-9]{1,5}))?", address)
        if not match:
            raise UsbBridgeError("invalid_address", "Invalid bracketed IPv6 address.")
        try:
            ipaddress.IPv6Address(match.group(1))
        except ValueError as exc:
            raise UsbBridgeError("invalid_address", "Invalid IPv6 address.") from exc
        port = match.group(2)
    elif address.count(":") > 1:
        try:
            ipaddress.IPv6Address(address)
        except ValueError as exc:
            raise UsbBridgeError("invalid_address", "Invalid IPv6 address.") from exc
    else:
        host, separator, value = address.partition(":")
        if separator:
            port = value
        if len(host) > 253 or not re.fullmatch(r"[A-Za-z0-9](?:[A-Za-z0-9.\-]*[A-Za-z0-9])?", host):
            raise UsbBridgeError("invalid_address", "Invalid host name.")
        if any(not part or len(part) > 63 or part.startswith("-") or part.endswith("-")
               for part in host.split(".")):
            raise UsbBridgeError("invalid_address", "Invalid host name.")
    if port is not None and (not port.isascii() or not port.isdigit() or not 1 <= int(port) <= 65535):
        raise UsbBridgeError("invalid_address", "The port must be between 1 and 65535.")
    return address


def _identifier(value: str, label: str = "device") -> str:
    if not isinstance(value, str) or not value or len(value) > 512 or any(ord(c) < 32 for c in value):
        raise UsbBridgeError("invalid", f"Invalid {label} identifier.")
    return value


def _fingerprint(value: str) -> str:
    if not isinstance(value, str) or not re.fullmatch(r"[0-9a-f]{64}", value):
        raise UsbBridgeError("invalid", "Choose a paired computer with a full certificate fingerprint.")
    return value


def _request_id(value: int) -> int:
    if isinstance(value, bool) or not isinstance(value, int) or not 0 < value < 2**64:
        raise UsbBridgeError("invalid", "Invalid pairing request identifier.")
    return value


class UsbBridgeClient:
    """Control the local USB Nexus service without changing unrelated devices.

    The customer is the Nexus server; the technician is the Nexus client.
    ``attach`` returns the observed attachment state, not an assertion that
    USB enumeration or a drone service operation has completed. Check
    ``attachments`` and then use the normal OSDSS device detector.
    """

    def __init__(self, executable: str | Path | None = None, *, timeout: float = 15,
                 runner: Callable[..., subprocess.CompletedProcess] | None = None):
        if not 0 < timeout <= 60:
            raise ValueError("USB Bridge timeout must be between 0 and 60 seconds")
        self.executable = Path(executable).expanduser() if executable else find_nexus_executable()
        self.timeout = timeout
        self._runner = runner or subprocess.run
        self._owned_shares: set[str] = set()
        self._owned_attachments: set[tuple[str, str]] = set()
        self._owned_pair_requests: set[int] = set()

    def _call(self, command: str, **values: Any) -> Any:
        executable = self.executable
        if executable is None:
            # An installer may have completed after this panel was constructed.
            executable = self.executable = find_nexus_executable()
        if executable is None or not executable.is_absolute() or not executable.is_file():
            raise UsbBridgeError("setup_required", "Install USB Nexus 1.1.3 or configure its installed executable.")
        request = json.dumps({"cmd": command, **values}, ensure_ascii=True, separators=(",", ":"))
        args = [str(executable), "--lang", "en", "api", request]
        try:
            result = self._runner(args, stdin=subprocess.DEVNULL, capture_output=True,
                                  text=True, encoding="utf-8", errors="replace", timeout=self.timeout,
                                  shell=False, creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
        except subprocess.TimeoutExpired as exc:
            # Do not include command arguments (pair codes / peer information)
            # in logs or exception messages.
            raise UsbBridgeError("timeout", "USB Nexus did not answer before the deadline. Refresh its state before retrying.") from exc
        except OSError as exc:
            raise UsbBridgeError("service_unavailable", "The installed USB Nexus command could not be started.") from exc
        if result.returncode:
            detail = re.sub(r"\x1b\[[0-9;]*m", "", result.stderr or "").strip()
            # The upstream CLI prints ApiError as `code: message`, sometimes
            # inside translated context. Preserve codes, not stderr contents.
            known = ("pairing_required", "pairing_rejected", "pairing_timeout", "not_trusted",
                     "permission_denied", "access_denied", "device_busy", "not_found", "no_such_device",
                     "approval_unsupported", "unreachable", "try_later", "invalid", "busy")
            code = next((item for item in known if re.search(r"\b" + item + r":", detail)),
                        "service_unavailable")
            raise UsbBridgeError(code, f"USB Nexus rejected {command.replace('_', ' ')} ({code}). Check the service and its activity log.")
        output = result.stdout or ""
        if len(output.encode("utf-8")) > MAX_RESPONSE_BYTES:
            raise UsbBridgeError("protocol", "USB Nexus returned an oversized response.")
        try:
            return json.loads(output)
        except (ValueError, TypeError) as exc:
            raise UsbBridgeError("protocol", "USB Nexus returned invalid JSON. Check the installed version.") from exc

    @staticmethod
    def _object(data: Any) -> dict:
        if not isinstance(data, dict):
            raise UsbBridgeError("protocol", "USB Nexus returned an unexpected object.")
        return data

    @staticmethod
    def _records(data: Any) -> list[dict]:
        if not isinstance(data, list) or any(not isinstance(item, dict) for item in data):
            raise UsbBridgeError("protocol", "USB Nexus returned an unexpected device list.")
        return data

    def status(self) -> dict:
        return self._object(self._call("status"))

    def _require_ready(self, role: str) -> dict:
        status = self.status()
        match = re.fullmatch(r"(\d+)\.(\d+)\.(\d+)(?:[-+].+)?", str(status.get("version", "")))
        version = tuple(map(int, match.groups())) if match else ()
        if not version or version < MINIMUM_NEXUS_VERSION or version[0] != 1:
            raise UsbBridgeError("unsupported_version", "USB Bridge requires USB Nexus 1.1.3 or a compatible newer 1.x version.")
        if status.get("reboot_required"):
            raise UsbBridgeError("restart_required", "Restart Windows to finish USB Nexus driver installation.")
        if status.get("setup_issues"):
            raise UsbBridgeError("setup_required", "USB Nexus reports missing setup requirements. Complete its driver setup first.")
        roles = status.get("roles")
        if not isinstance(roles, dict) or roles.get(role) is not True:
            raise UsbBridgeError("role_required", f"Enable the USB Nexus {role} role in its installer.")
        return status

    def readiness(self, role: str) -> dict:
        """Check version, drivers and role before opening a sharing session."""
        if role not in ("server", "client"):
            raise UsbBridgeError("invalid", "The USB Nexus role must be server or client.")
        return self._require_ready(role)

    def peers(self) -> dict:
        data = self._object(self._call("peers"))
        for role in ("servers", "clients"):
            self._records(data.get(role))
        return data

    def local_devices(self) -> list[dict]:
        return [row for row in self._records(self._call("local_devices"))
                if row.get("vendor_id") == DJI_VENDOR_ID]

    def discover(self, seconds: int = 3) -> list[dict]:
        if isinstance(seconds, bool) or not isinstance(seconds, int) or not 1 <= seconds <= 5:
            raise UsbBridgeError("invalid", "Discovery duration must be between 1 and 5 seconds.")
        return self._records(self._call("discover", seconds=seconds))

    def request_pairing(self, address: str) -> dict:
        address = validate_peer_address(address)
        self._require_ready("client")
        response = self._object(self._call("request_pairing", address=address))
        request_id = _request_id(response.get("id"))
        self._owned_pair_requests.add(request_id)
        return response

    def pairing_progress(self, request_id: int) -> dict:
        response = self._object(self._call("pairing_progress", id=_request_id(request_id)))
        if response.get("state") in ("accepted", "failed"):
            self._owned_pair_requests.discard(request_id)
        return response

    def answer_pair_request(self, request_id: int, accept: bool) -> None:
        request_id = _request_id(request_id)
        if not isinstance(accept, bool):
            raise UsbBridgeError("invalid", "An explicit accept or reject decision is required.")
        self._require_ready("server")
        self._call("answer_pair_request", id=request_id, answer="accept" if accept else "reject")

    def cancel_pairing(self, request_id: int) -> None:
        self._call("cancel_pairing", id=_request_id(request_id))
        self._owned_pair_requests.discard(request_id)

    def share_device(self, device_id: str, technician_fingerprint: str) -> dict:
        device_id, technician_fingerprint = _identifier(device_id), _fingerprint(technician_fingerprint)
        self._require_ready("server")
        if not any(p.get("fingerprint") == technician_fingerprint for p in self.peers()["clients"]):
            raise UsbBridgeError("not_trusted", "Pair and approve the technician before sharing the drone.")
        current = next((d for d in self.local_devices() if d.get("id") == device_id), None)
        if current is None or current.get("present") is not True:
            raise UsbBridgeError("not_found", "The selected DJI USB device is not connected.")
        if current.get("shared") is True and device_id not in self._owned_shares:
            raise UsbBridgeError("already_shared", "This device is already shared by another session. Stop that share explicitly before starting a new one.")
        if current.get("used_by_fingerprint") not in (None, technician_fingerprint):
            raise UsbBridgeError("device_busy", "The selected device is in use by another paired computer.")
        # Mark ownership before the command: a timed-out reply is not proof
        # that the service did not apply the mutation. close() will revoke it.
        self._owned_shares.add(device_id)
        if current.get("shared") is True:
            # Upstream share_with is a no-op for an already shared device;
            # changing its ACL needs the separate set_device_access command.
            self._call("set_device_access", device=device_id, mode="selected",
                       allowed=[technician_fingerprint])
        else:
            self._call("set_shared", device=device_id, shared=True,
                       access="selected", allowed=[technician_fingerprint])
        observed = next((d for d in self.local_devices() if d.get("id") == device_id), None)
        access = observed.get("access", {}) if observed else {}
        if not observed or observed.get("shared") is not True or not isinstance(access, dict) or \
                access.get("mode") != "selected" or access.get("allowed") != [technician_fingerprint]:
            # Do not leave a broadened ACL if an incompatible service ignored
            # selected access. The ownership record remains if revocation fails.
            self.stop_sharing(device_id)
            raise UsbBridgeError("verification_failed", "The service did not confirm access for the selected technician.")
        return observed

    def stop_sharing(self, device_id: str) -> None:
        device_id = _identifier(device_id)
        # Stopping is allowed even when unplugged or setup/version is broken.
        # Prevent a generic identifier from revoking unrelated non-DJI shares.
        if device_id not in self._owned_shares and not any(d.get("id") == device_id for d in self.local_devices()):
            raise UsbBridgeError("not_found", "The selected DJI USB share was not found.")
        self._call("set_shared", device=device_id, shared=False, access="selected", allowed=[])
        observed = next((d for d in self.local_devices() if d.get("id") == device_id), None)
        if observed and observed.get("shared") is True:
            raise UsbBridgeError("verification_failed", "The service still reports this device as shared.")
        self._owned_shares.discard(device_id)

    def remote_devices(self, server_fingerprint: str) -> list[dict]:
        server_fingerprint = _fingerprint(server_fingerprint)
        self._require_ready("client")
        return [row for row in self._records(self._call("remote_devices", server=server_fingerprint))
                if row.get("vendor_id") == DJI_VENDOR_ID]

    def attach(self, server_fingerprint: str, device_id: str) -> dict:
        server_fingerprint, device_id = _fingerprint(server_fingerprint), _identifier(device_id)
        device = next((row for row in self.remote_devices(server_fingerprint) if row.get("id") == device_id), None)
        if device is None or device.get("present") is not True:
            raise UsbBridgeError("not_found", "The selected remote DJI USB device is not connected.")
        if device.get("allowed") is not True:
            raise UsbBridgeError("access_denied", "The customer must share this drone with this technician.")
        if device.get("attached_here") is True and (server_fingerprint, device_id) not in self._owned_attachments:
            raise UsbBridgeError("already_attached", "This device is already attached by another session. Detach it explicitly before starting a new one.")
        self._owned_attachments.add((server_fingerprint, device_id))
        self._call("attach", server=server_fingerprint, device=device_id)
        return next((row for row in self.attachments()
                     if row.get("server") == server_fingerprint and row.get("device") == device_id),
                    {"server": server_fingerprint, "device": device_id, "state": "connecting"})

    def attachments(self) -> list[dict]:
        return [row for row in self._records(self._call("attachments"))
                if row.get("vendor_id") == DJI_VENDOR_ID or
                (row.get("server"), row.get("device")) in self._owned_attachments]

    def detach(self, server_fingerprint: str, device_id: str) -> None:
        server_fingerprint, device_id = _fingerprint(server_fingerprint), _identifier(device_id)
        key = (server_fingerprint, device_id)
        if key not in self._owned_attachments and not any(
                (row.get("server"), row.get("device")) == key for row in self.attachments()):
            raise UsbBridgeError("not_found", "The selected DJI USB attachment was not found.")
        self._call("detach", server=server_fingerprint, device=device_id)
        if any((row.get("server"), row.get("device")) == key for row in self.attachments()):
            raise UsbBridgeError("verification_failed", "The service still reports this USB attachment. Refresh and detach it again.")
        self._owned_attachments.discard(key)

    def close(self) -> list[UsbBridgeError]:
        """Best-effort cleanup of changes initiated by this client instance.

        Unrelated existing shares/attachments are preserved. Return every
        failure so the UI can tell the user that a share may still be active;
        a terminated process cannot promise to stop a persistent service.
        """
        errors: list[UsbBridgeError] = []
        for request_id in list(self._owned_pair_requests):
            try:
                self.cancel_pairing(request_id)
            except UsbBridgeError as exc:
                errors.append(exc)
        for server, device in list(self._owned_attachments):
            try:
                self.detach(server, device)
            except UsbBridgeError as exc:
                errors.append(exc)
        for device in list(self._owned_shares):
            try:
                self.stop_sharing(device)
            except UsbBridgeError as exc:
                errors.append(exc)
        return errors
