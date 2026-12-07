"""Explicit project-catalog refresh and verified firmware-file downloads.

No network access occurs on import. A download never flashes or executes a file.
The timeout applies to each network I/O operation. At most five HTTPS redirects
are followed, only to the listed GitHub asset hosts. SHA256 identifies bytes;
it does not prove vendor-signature validity, model compatibility, or ARB state.
"""
from __future__ import annotations

import hashlib
import json
import math
import os
from pathlib import Path
from urllib.error import HTTPError
from urllib.parse import urljoin, urlsplit
from urllib.request import HTTPRedirectHandler, Request, build_opener

from .calibration_firmware import (
    FirmwareCatalogError, FirmwareRecord, _unique_keys, validate_catalog,
    validate_download_url,
    DRIVE_SERVICE, DRIVE_MODELS, drive_media_model,
)

REMOTE_CATALOG_URL = "https://raw.githubusercontent.com/aytacengin/OSDSS/main/assets/gimbal-calibration-firmware/catalog.json"
ALLOWED_REDIRECT_HOSTS = frozenset({
    "github.com", "raw.githubusercontent.com", "release-assets.githubusercontent.com",
    "objects.githubusercontent.com",
})
MAX_REDIRECTS = 5
MAX_CATALOG_BYTES = 16 * 1024 * 1024
CHUNK_SIZE = 64 * 1024


class FirmwareDownloadError(OSError):
    """Download or verification failed; no destination should be trusted."""


class _NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, request, file, code, message, headers, new_url):
        return None


def _timeout(value):
    if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value) or value <= 0:
        raise ValueError("Network timeout must be positive and finite")
    return float(value)


def _redirect_url(url):
    try:
        parts = urlsplit(url)
        port = parts.port
    except ValueError as error:
        raise FirmwareDownloadError("Invalid redirect URL") from error
    if (parts.scheme != "https" or parts.hostname not in ALLOWED_REDIRECT_HOSTS
            or parts.username or parts.password or port is not None or parts.fragment
            or any(ord(char) <= 32 for char in url)):
        raise FirmwareDownloadError("Redirect is outside the permitted HTTPS GitHub asset hosts")
    return url


def _open_response(url, *, timeout, opener):
    drive = drive_media_model(url) or url == f"{DRIVE_SERVICE}?model=all" or url in {
        f"{DRIVE_SERVICE}?model={model}" for model in DRIVE_MODELS}
    if not drive:
        validate_download_url(url)
    network = build_opener(_NoRedirect()) if opener is None else opener
    open_request = getattr(network, "open", network)
    if not callable(open_request):
        raise TypeError("opener must be callable or provide open()")
    current = url
    for hop in range(MAX_REDIRECTS + 1):
        if not drive:
            _redirect_url(current)
        try:
            response = open_request(Request(current, headers={"User-Agent": "OSDSS-firmware-catalog/1"}), timeout=timeout)
        except HTTPError as error:
            if drive or error.code not in {301, 302, 303, 307, 308}:
                error.close()
                raise FirmwareDownloadError(f"Firmware service returned HTTP {error.code}") from error
            response = error
        try:
            actual_url = response.geturl() if callable(getattr(response, "geturl", None)) else current
            if drive:
                if actual_url != url or response.getcode() != 200:
                    raise FirmwareDownloadError("Unexpected Drive service response")
                return response
            _redirect_url(actual_url)
            code = response.getcode()
            if code in {301, 302, 303, 307, 308}:
                if hop == MAX_REDIRECTS:
                    raise FirmwareDownloadError("GitHub redirect limit exceeded")
                location = response.headers.get("Location")
                if not location:
                    raise FirmwareDownloadError("Redirect has no Location header")
                current = _redirect_url(urljoin(current, location))
                response.close()
                continue
            if code != 200:
                raise FirmwareDownloadError(f"GitHub download returned HTTP {code}")
            return response
        except Exception:
            response.close()
            raise
    raise FirmwareDownloadError("GitHub redirect limit exceeded")


def _content_length(response):
    value = response.headers.get("Content-Length")
    if value is None:
        return None
    try:
        length = int(value)
    except (TypeError, ValueError) as error:
        raise FirmwareDownloadError("Invalid download Content-Length") from error
    if length < 0:
        raise FirmwareDownloadError("Invalid download Content-Length")
    return length


def fetch_catalog(*, model=None, timeout: float = 15.0, opener=None) -> tuple[FirmwareRecord, ...]:
    """Read the live Drive list for one aircraft, or the original project catalog."""
    timeout = _timeout(timeout)
    if model not in (None, "all") and model not in DRIVE_MODELS:
        raise FirmwareCatalogError("Unknown Drive catalog model")
    url = f"{DRIVE_SERVICE}?model={model}" if model else REMOTE_CATALOG_URL
    response = _open_response(url, timeout=timeout, opener=opener)
    try:
        advertised = _content_length(response)
        if advertised is not None and advertised > MAX_CATALOG_BYTES:
            raise FirmwareDownloadError("Remote catalog exceeds the size limit")
        data = bytearray()
        while chunk := response.read(min(CHUNK_SIZE, MAX_CATALOG_BYTES - len(data) + 1)):
            data.extend(chunk)
            if len(data) > MAX_CATALOG_BYTES:
                raise FirmwareDownloadError("Remote catalog exceeds the size limit")
        if advertised is not None and len(data) != advertised:
            raise FirmwareDownloadError("Remote catalog length differs from Content-Length")
        try:
            records = validate_catalog(json.loads(data.decode("utf-8"), object_pairs_hook=_unique_keys))
            if model and any((model != "all" and r.model_code != model)
                             or drive_media_model(r.download_url) != r.model_code for r in records):
                raise FirmwareCatalogError("Unexpected aircraft or file source in Drive catalog")
            return records
        except (UnicodeDecodeError, ValueError) as error:
            raise FirmwareCatalogError(f"Invalid remote firmware catalog: {error}") from error
    finally:
        response.close()


def _matches(path, record):
    if not path.is_file() or path.stat().st_size != record.size_bytes:
        return False
    digest = hashlib.sha256()
    with path.open("rb") as source:
        while chunk := source.read(CHUNK_SIZE):
            digest.update(chunk)
    return digest.hexdigest() == record.sha256


def download_firmware(record: FirmwareRecord, destination: str | Path, *,
                      timeout: float = 15.0, opener=None, progress=None) -> Path:
    """Download to an explicit new path, verifying exact size and SHA256.

    An existing matching cache file is reused without network access; an invalid
    existing file is never overwritten. An exclusively created sibling .part is
    removed on failure. Verified bytes are published by atomic no-clobber link
    and unlink (unlike POSIX rename, this cannot replace a concurrent file).
    No unverified partial content is exposed as the requested destination.
    """
    from .firmware_runtime import LocalFirmware
    local = isinstance(record, LocalFirmware)
    if not local and not isinstance(record, FirmwareRecord):
        raise TypeError("A validated FirmwareRecord is required")
    if not local:
        record = validate_catalog({"schema_version": 1, "firmware": [record.to_dict()]})[0]
    timeout = _timeout(timeout)
    target = Path(destination).absolute()
    if target.is_symlink():
        raise FirmwareDownloadError("Download destination must not be a symbolic link")
    if target.exists():
        if _matches(target, record):
            if progress:
                progress(100)
            return target
        raise FileExistsError("Existing destination does not match the selected firmware; choose another path")
    target.parent.mkdir(parents=True, exist_ok=True)
    partial = target.with_name(target.name + ".part")
    created = False
    response = None
    try:
        with partial.open("xb") as output:
            created = True
            response = record.path.open("rb") if local else _open_response(record.download_url, timeout=timeout, opener=opener)
            advertised = os.fstat(response.fileno()).st_size if local else _content_length(response)
            if advertised is not None and advertised != record.size_bytes:
                raise FirmwareDownloadError("Download Content-Length differs from the catalog size")
            digest, count = hashlib.sha256(), 0
            last_percent = -1
            while chunk := response.read(min(CHUNK_SIZE, record.size_bytes - count + 1)):
                count += len(chunk)
                if count > record.size_bytes:
                    raise FirmwareDownloadError("Downloaded file exceeds the catalog size")
                digest.update(chunk)
                output.write(chunk)
                percent = min(99, count * 100 // record.size_bytes)
                if progress and percent != last_percent:
                    progress(percent)
                    last_percent = percent
            if count != record.size_bytes:
                raise FirmwareDownloadError("Downloaded file is shorter than the catalog size")
            if digest.hexdigest() != record.sha256:
                raise FirmwareDownloadError("Downloaded file SHA256 differs from the catalog hash")
            output.flush()
            os.fsync(output.fileno())
        try:
            os.link(partial, target)
        except FileExistsError:
            if target.is_symlink() or not _matches(target, record):
                raise FileExistsError("Destination changed during download; it was not overwritten")
        if progress:
            progress(100)
        return target
    finally:
        try:
            if response is not None:
                response.close()
        finally:
            if created:
                partial.unlink(missing_ok=True)
