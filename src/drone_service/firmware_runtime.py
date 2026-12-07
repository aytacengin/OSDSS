"""Explicit normal firmware service with model checks and connection cleanup."""
from __future__ import annotations

from contextlib import ExitStack
from dataclasses import dataclass
import hashlib
import time
import tarfile
import zipfile
from pathlib import Path

from .calibration_firmware import drive_media_model, validate_catalog
from .camera_service.transport import validate_timeout
from .firmware_service import FirmwareFlasher, inspect_firmware_package
from .profiles import load_profile
from .identity import read_aircraft_identity
from .live_transport import LegacyTransportAdapter, select_endpoint, SelectionError


class FirmwareUpdateError(RuntimeError):
    """Runtime failure retaining truthful transfer/install/version evidence."""
    def __init__(self, message, result):
        super().__init__(message)
        self.result = result


@dataclass(frozen=True)
class LocalFirmware:
    path: Path
    profile_id: str
    model_code: str
    version: str
    arb: int
    size_bytes: int
    sha256: str

    @property
    def filename(self):
        return self.path.name

    @property
    def id(self):
        return self.sha256

    @property
    def purpose(self):
        return "gimbal_calibration" if "calibration" in self.filename.casefold() else "system_firmware"


def inspect_local_firmware(path, profile_id):
    path = Path(path).resolve(strict=True)
    profile = load_profile(profile_id)
    if not (zipfile.is_zipfile(path) or tarfile.is_tarfile(path)):
        raise ValueError("Select a complete firmware archive with a package manifest")
    info = inspect_firmware_package(path)
    if not any(profile.matches_model(str(code).upper()) for code in info["embedded_models"]):
        raise ValueError("The package manifest does not identify this aircraft")
    versions = set(info.get("package_versions", ()))
    if len(versions) != 1:
        raise ValueError("The package must report one firmware version")
    version, = versions
    levels = {level for release, level in info.get("release_levels", ()) if release == version}
    if len(levels) != 1:
        raise ValueError("The package must report an ARB level for its firmware version")
    binding = FirmwareFlasher(None, profile.model_code)
    binding.validate_files([str(path)])
    with path.open("rb") as stream:
        checksum = hashlib.file_digest(stream, "sha256").hexdigest()
    return LocalFirmware(path, profile.id, profile.model_code, version, levels.pop(), path.stat().st_size, checksum)


def flash_catalog_firmware(record, path, *, backend, endpoint, confirm_model_arb,
                           timeout=2.0, log=None, progress=None, flasher_factory=FirmwareFlasher,
                           context_callback=None, require_arb_check=False):
    """Flash one verified catalog file through a caller-selected endpoint.

    Local packages and the connected-device UI require a live ARB check.
    Automatic reconnect requires an unchanged stable physical USB location and a
    matching model response. Every connection is closed, including failed ones.
    The injected factory is for offline tests; production uses FirmwareFlasher.
    """
    timeout = validate_timeout(timeout)
    local = isinstance(record, LocalFirmware)
    drive = not local and bool(drive_media_model(record.download_url))
    if not local:
        record, = validate_catalog({"schema_version": 1, "firmware": [record.to_dict()]})
    if confirm_model_arb is not True:
        raise ValueError("Confirm the device model and ARB level before flashing")
    path = Path(path).resolve(strict=True)
    if local and (path != record.path or inspect_local_firmware(path, record.profile_id) != record):
        raise ValueError("Local firmware package changed after selection")
    if not path.is_file() or path.stat().st_size != record.size_bytes:
        raise ValueError("Firmware file size differs from the catalog")
    with path.open("rb") as stream:
        if hashlib.file_digest(stream, "sha256").hexdigest() != record.sha256:
            raise ValueError("Firmware file SHA256 differs from the catalog")
    if drive:
        if record.arb is None:
            raise ValueError("The package ARB level is unavailable")
        package = inspect_local_firmware(path, record.profile_id)
        if (package.arb, package.version, package.sha256) != (record.arb, record.version, record.sha256):
            raise ValueError("Firmware package version, ARB or content differs from the Drive listing")
    declarations = None if local or drive else {str(path): {"model_code": record.model_code, "sha256": record.sha256}}
    # Validate package structure and model binding before opening the device.
    planner = flasher_factory(None, record.model_code)
    plan = planner.flash([str(path)], dry_run=True, raw_model_declarations=declarations)
    selected = select_endpoint(backend.discover(), endpoint.locator)
    if selected != endpoint:
        raise SelectionError("Selected endpoint changed; rediscover the device")
    if (plan.get("version_verification_required") and
            not selected.topology.startswith(("usb-port:", "serial-location:"))):
        raise SelectionError("Version verification requires a stable physical endpoint location")
    with ExitStack() as connections:
        active = []

        def open_checked(candidate, operation_timeout=timeout):
            connection = connections.enter_context(backend.open(candidate, timeout=operation_timeout))
            legacy = LegacyTransportAdapter(connection, timeout=min(operation_timeout, 0.5))
            try:
                read_aircraft_identity(legacy, expected_model=record.model_code, timeout=operation_timeout)
            except Exception:
                connection.close()
                raise
            active[:] = [connection]
            return legacy

        transport = open_checked(selected)
        check_arb = local or drive or require_arb_check
        if context_callback is not None or check_arb:
            from .firmware_identity import read_firmware_identity, unavailable_firmware, endpoint_usb_pid
            try:
                firmware = read_firmware_identity(
                    LegacyTransportAdapter(active[0], timeout=min(timeout, .1)),
                    expected_model=record.model_code, usb_pid=endpoint_usb_pid(selected), timeout=min(timeout * 4, 5.0))
            except Exception as error:
                firmware = unavailable_firmware(error=error)
            if context_callback is not None:
                context_callback({"profile_id": record.profile_id, "model_code": record.model_code, **firmware})
            if check_arb and (firmware.get("arb_version") is None or record.arb < firmware["arb_version"]):
                raise ValueError("The connected aircraft's ARB level could not be confirmed as compatible")

        def reconnect(seconds):
            for connection in active:
                connection.close()
            active.clear()
            if not selected.topology.startswith(("usb-port:", "serial-location:")):
                raise SelectionError("This endpoint has no stable physical location for automatic reconnect")
            deadline = time.monotonic() + validate_timeout(seconds)
            last_error = None
            while time.monotonic() < deadline:
                candidates = [item for item in backend.discover()
                              if item.kind == selected.kind and item.topology == selected.topology]
                if len(candidates) > 1:
                    raise SelectionError("Reconnect location is ambiguous")
                if candidates:
                    try:
                        remaining = deadline - time.monotonic()
                        if remaining <= 0:
                            break
                        return open_checked(candidates[0], min(timeout, remaining))
                    except (ConnectionError, OSError, TimeoutError) as error:
                        last_error = error
                time.sleep(min(0.25, max(0, deadline - time.monotonic())))
            raise TimeoutError("Selected aircraft did not return at its physical location") from last_error

        flasher = flasher_factory(transport, record.model_code, log=log, progress=progress,
                                  reconnect=reconnect)
        try:
            result = flasher.flash([str(path)], raw_model_declarations=declarations)
        except Exception as error:
            raise FirmwareUpdateError(str(error), flasher.last_result) from error
        source = "local" if local else "drive" if drive else "catalog"
        return {"profile": record.profile_id, "catalog_arb": record.arb, "package_source": source,
                "arb_confirmation": "device_checked" if check_arb else "user_confirmed", "result": result}
