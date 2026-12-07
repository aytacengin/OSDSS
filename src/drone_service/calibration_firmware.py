"""Model-isolated download metadata and local firmware registration.

This module never flashes a device, changes ARB, executes a file, or infers a
model/ARB from a filename. The maintainer supplies those declarations. SHA256
checks identify bytes; they do not validate a vendor signature or compatibility.

Ordering is ascending numeric ARB, then case-insensitive natural version order
(digit runs compare numerically; a leading 'v' before a digit is ignored), then
filename and id. Equal file hashes do not transfer compatibility between models.
"""
from __future__ import annotations

from dataclasses import asdict, dataclass
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import re
import tempfile
from urllib.parse import quote, unquote, urlsplit

from .profiles import list_profiles, load_profile

DRIVE_SERVICE = "https://djiservicetool.com/api/firmware-drive.php"
DRIVE_MODELS = frozenset(p.model_code for p in list_profiles() if p.device_kind == "aircraft")
_DRIVE_MEDIA = re.compile(re.escape(DRIVE_SERVICE) + r"\?model=([A-Z0-9]+)&file=([A-Za-z0-9_-]{10,128})")


def drive_media_model(url):
    match = _DRIVE_MEDIA.fullmatch(url) if isinstance(url, str) else None
    return match[1] if match and match[1] in DRIVE_MODELS else None

GIT_FILE_LIMIT = 100 * 1024 * 1024
ASSET_PREFIX = PurePosixPath("assets/gimbal-calibration-firmware")
SUPPORTED_SUFFIXES = frozenset({".sig", ".bin", ".fw", ".img", ".enc", ".gz", ".zip", ".tar", ".tgz"})
_RESERVED_NAMES = {"CON", "PRN", "AUX", "NUL"} | {f"{prefix}{number}" for prefix in ("COM", "LPT") for number in range(1, 10)}


class FirmwareCatalogError(ValueError):
    """Invalid or conflicting download metadata; no compatibility is inferred."""


def _component(value, field):
    if not isinstance(value, str) or not value or value in {".", ".."}:
        raise FirmwareCatalogError(f"{field} must be a nonempty filename component")
    if value[-1] in {" ", "."} or any(ord(char) < 32 or char in '<>:"/\\|?*' for char in value):
        raise FirmwareCatalogError(f"{field} contains an unsafe path component")
    if value.split(".", 1)[0].upper() in _RESERVED_NAMES:
        raise FirmwareCatalogError(f"{field} is a reserved filename")
    return value


def _version(value):
    _component(value, "version")
    if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._+\-]{0,127}", value):
        raise FirmwareCatalogError("version must use letters, digits, dots, underscores, plus or hyphens")
    return value


def _arb(value):
    if type(value) is not int or value < 0:
        raise FirmwareCatalogError("ARB must be a nonnegative integer")
    return value


def _profile(profile_id):
    try:
        profile = load_profile(profile_id)
    except (ValueError, TypeError, OSError) as error:
        raise FirmwareCatalogError(f"Unknown aircraft profile: {profile_id!r}") from error
    if profile.device_kind != "aircraft":
        raise FirmwareCatalogError("Only aircraft profiles are supported")
    return profile


def validate_download_url(url: str, *, filename: str | None = None, release_only=False) -> str:
    """Accept the configured model-specific Drive service and project assets.

    This validates the address, not the existence or current content of a remote
    asset. Registration does not contact GitHub or publish/upload any file.
    """
    if not release_only and drive_media_model(url):
        return url
    if not isinstance(url, str) or not url or any(ord(char) <= 32 for char in url):
        raise FirmwareCatalogError("A project HTTPS download URL is required")
    try:
        parsed = urlsplit(url)
        port = parsed.port
    except ValueError as error:
        raise FirmwareCatalogError("Invalid download URL") from error
    if (parsed.scheme != "https" or parsed.username or parsed.password or port is not None
            or parsed.query or parsed.fragment):
        raise FirmwareCatalogError("Download URLs must be plain HTTPS without credentials, ports, query or fragment")
    decoded = unquote(parsed.path)
    parts = decoded.split("/")
    if not parts or parts[0] != "" or any(not part or part in {".", ".."} for part in parts[1:]):
        raise FirmwareCatalogError("Download URL contains an invalid path")
    if "\\" in decoded or "%" in decoded or any(ord(char) < 32 for char in decoded):
        raise FirmwareCatalogError("Download URL contains an unsafe encoded path")
    parts = parts[1:]
    prefix = ["aytacengin", "OSDSS"]
    release = (parsed.hostname == "github.com" and parts[:4] == prefix + ["releases", "download"] and len(parts) == 6)
    github_raw = (parsed.hostname == "github.com" and (
        (parts[:5] == prefix + ["raw", "main", "assets"] and len(parts) > 5)
        or (parts[:7] == prefix + ["raw", "refs", "heads", "main", "assets"] and len(parts) > 7)))
    raw_host = (parsed.hostname == "raw.githubusercontent.com" and parts[:4] == prefix + ["main", "assets"] and len(parts) > 4)
    if not (release if release_only else release or github_raw or raw_host):
        raise FirmwareCatalogError("Download URL must belong to aytacengin/OSDSS main assets or a release asset")
    if filename is not None and parts[-1] != filename:
        raise FirmwareCatalogError("Download URL filename differs from the record filename")
    return url


@dataclass(frozen=True)
class FirmwareRecord:
    id: str
    profile_id: str
    model_code: str
    arb: int | None
    version: str
    filename: str
    size_bytes: int
    sha256: str
    download_url: str
    purpose: str = "gimbal_calibration"
    compatibility_source: str | None = None
    model_arb_basis: str = "user_declared"
    vendor_signature_verified: bool = False

    @property
    def relative_path(self) -> PurePosixPath:
        return ASSET_PREFIX / self.profile_id / f"arb-{self.arb}" / self.version / self.filename

    def to_dict(self) -> dict:
        value = asdict(self)
        if self.compatibility_source is None:
            del value["compatibility_source"]
        return value


def _record(value):
    if not isinstance(value, dict):
        raise FirmwareCatalogError("Each firmware record must be an object")
    required = {"id", "profile_id", "model_code", "arb", "version", "filename", "size_bytes", "sha256", "download_url", "purpose"}
    optional = {"compatibility_source", "model_arb_basis", "vendor_signature_verified"}
    if not required <= value.keys() or value.keys() - required - optional:
        raise FirmwareCatalogError("Firmware record has missing or unknown fields")
    if not isinstance(value["id"], str) or not re.fullmatch(r"[a-z0-9][a-z0-9._+\-]{0,239}", value["id"]):
        raise FirmwareCatalogError("Invalid firmware record id")
    profile = _profile(value["profile_id"])
    if value["model_code"] != profile.model_code:
        raise FirmwareCatalogError("Firmware model_code does not match its aircraft profile")
    drive_model = drive_media_model(value["download_url"])
    basis = value.get("model_arb_basis", "user_declared")
    if not (drive_model and basis == "unavailable" and value["arb"] is None):
        _arb(value["arb"])
    _version(value["version"])
    filename = _component(value["filename"], "filename")
    if Path(filename).suffix.lower() not in SUPPORTED_SUFFIXES:
        raise FirmwareCatalogError("Unsupported firmware data-file suffix")
    if type(value["size_bytes"]) is not int or value["size_bytes"] <= 0:
        raise FirmwareCatalogError("size_bytes must be a positive integer")
    if not isinstance(value["sha256"], str) or not re.fullmatch(r"[0-9a-fA-F]{64}", value["sha256"]):
        raise FirmwareCatalogError("sha256 must contain exactly 64 hexadecimal characters")
    if value["purpose"] != "gimbal_calibration" and not (drive_model and value["purpose"] == "system_firmware"):
        raise FirmwareCatalogError("Unsupported firmware purpose")
    source = value.get("compatibility_source")
    if source is not None and (not isinstance(source, str) or not source.strip()):
        raise FirmwareCatalogError("compatibility_source must be a nonempty description")
    allowed_bases = {"user_declared", "package_manifest", "unavailable"} if drive_model else {"user_declared"}
    if basis not in allowed_bases or value.get("vendor_signature_verified", False) is not False:
        raise FirmwareCatalogError("Unsupported metadata source or signature claim")
    if drive_model and basis == "unavailable" and value["arb"] is not None:
        raise FirmwareCatalogError("An unknown ARB must not have a numeric value")
    validate_download_url(value["download_url"], filename=filename)
    if drive_model and drive_model != profile.model_code:
        raise FirmwareCatalogError("Drive file and aircraft model differ")
    return FirmwareRecord(**{**value, "sha256": value["sha256"].lower()})


def _version_key(version):
    normalized = re.sub(r"^v(?=\d)", "", version, flags=re.I).casefold()
    return tuple((0, int(part)) if part.isdigit() else (1, part) for part in re.findall(r"\d+|\D+", normalized))


def _sort_key(record):
    return record.arb is None, record.arb or 0, _version_key(record.version), record.filename.casefold(), record.id


def _download_identity(url):
    if drive_media_model(url):
        return url
    parsed = urlsplit(url)
    parts = unquote(parsed.path).strip("/").split("/")
    if parsed.hostname == "raw.githubusercontent.com":
        return "raw:" + "/".join(parts[3:])
    if parts[2:4] == ["releases", "download"]:
        return "release:" + "/".join(parts[4:])
    return "raw:" + "/".join(parts[6:] if parts[3:6] == ["refs", "heads", "main"] else parts[4:])


def validate_catalog(data) -> tuple[FirmwareRecord, ...]:
    if (not isinstance(data, dict) or set(data) != {"schema_version", "firmware"}
            or type(data["schema_version"]) is not int or data["schema_version"] != 1
            or not isinstance(data["firmware"], list)):
        raise FirmwareCatalogError("Expected schema_version 1 and a firmware list")
    records = tuple(_record(value) for value in data["firmware"])
    ids, paths, hashes, urls = set(), set(), {}, {}
    for record in records:
        if record.id in ids:
            raise FirmwareCatalogError(f"Duplicate firmware id: {record.id}")
        ids.add(record.id)
        path = str(record.relative_path).casefold()
        if path in paths:
            raise FirmwareCatalogError(f"Conflicting firmware path: {record.relative_path}")
        paths.add(path)
        if record.sha256 in hashes and hashes[record.sha256] != record.size_bytes:
            raise FirmwareCatalogError("The same SHA256 cannot have conflicting file sizes")
        hashes[record.sha256] = record.size_bytes
        decoded_url = _download_identity(record.download_url)
        identity = record.sha256, record.size_bytes
        if decoded_url in urls and urls[decoded_url] != identity:
            raise FirmwareCatalogError("The same download path cannot identify conflicting file content")
        urls[decoded_url] = identity
    return tuple(sorted(records, key=lambda record: (record.profile_id, _sort_key(record))))


def _unique_keys(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise FirmwareCatalogError(f"Duplicate JSON key: {key}")
        result[key] = value
    return result


def load_catalog(path: str | Path) -> tuple[FirmwareRecord, ...]:
    with Path(path).open(encoding="utf-8") as source:
        return validate_catalog(json.load(source, object_pairs_hook=_unique_keys))


def firmware_for_profile(records, profile_id: str, *, arb: int | None = None) -> tuple[FirmwareRecord, ...]:
    profile = _profile(profile_id)
    if arb is not None:
        _arb(arb)
    selected = (record for record in records if record.profile_id == profile.id and record.model_code == profile.model_code and (arb is None or record.arb == arb))
    return tuple(sorted(selected, key=_sort_key))


def _atomic_catalog(path, records):
    temporary = None
    try:
        with tempfile.NamedTemporaryFile("w", encoding="utf-8", dir=path.parent, prefix=".catalog-", suffix=".tmp", delete=False) as output:
            temporary = Path(output.name)
            json.dump({"schema_version": 1, "firmware": [record.to_dict() for record in records]}, output, ensure_ascii=False, indent=2, allow_nan=False)
            output.write("\n")
            output.flush()
            os.fsync(output.fileno())
        os.replace(temporary, path)
    finally:
        if temporary is not None:
            temporary.unlink(missing_ok=True)


def register_firmware(file: str | Path, *, profile_id: str, arb: int, version: str,
                      catalog_path: str | Path, download_url: str | None = None,
                      compatibility_source: str | None = None) -> FirmwareRecord:
    """Register unchanged local data; never upload it or operate a device.

    Files smaller than 100 MiB are copied beside the catalog under
    profile/arb-N/version/filename. Larger files need an already-published release
    asset URL and are only hashed locally. Remote existence/content is not
    checked. The catalog's parent is the chosen local asset root; generated raw
    URLs use the canonical repository ASSET_PREFIX. A per-catalog exclusive lock
    prevents lost updates; existing asset files are never overwritten.
    """
    profile = _profile(profile_id)
    arb, version = _arb(arb), _version(version)
    source = Path(file).resolve(strict=True)
    if not source.is_file():
        raise FirmwareCatalogError("Firmware source must be a regular data file")
    filename = _component(source.name, "filename")
    if source.suffix.lower() not in SUPPORTED_SUFFIXES:
        raise FirmwareCatalogError("Unsupported firmware data-file suffix")
    original = source.stat()
    if original.st_size <= 0:
        raise FirmwareCatalogError("Firmware source is empty")
    large = original.st_size >= GIT_FILE_LIMIT
    if large and download_url is None:
        raise FirmwareCatalogError("Files of 100 MiB or larger require an existing GitHub release download URL")
    relative = ASSET_PREFIX / profile.id / f"arb-{arb}" / version / filename
    if download_url is None:
        download_url = "https://raw.githubusercontent.com/aytacengin/OSDSS/main/" + quote(str(relative), safe="/")
    validate_download_url(download_url, filename=filename, release_only=large)
    catalog = Path(catalog_path).resolve()
    catalog.parent.mkdir(parents=True, exist_ok=True)
    lock = catalog.with_name(catalog.name + ".lock")
    lock_descriptor = os.open(lock, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600)
    target, created, committed = None, False, False
    try:
        os.close(lock_descriptor)
        records = load_catalog(catalog) if catalog.exists() else ()
        if not large:
            target = catalog.parent / profile.id / f"arb-{arb}" / version / filename
            if not target.resolve().is_relative_to(catalog.parent):
                raise FirmwareCatalogError("Firmware destination escapes the catalog asset directory")
            target.parent.mkdir(parents=True, exist_ok=True)
            if not target.resolve().is_relative_to(catalog.parent):
                raise FirmwareCatalogError("Firmware destination escapes the catalog asset directory")
        digest, size = hashlib.sha256(), 0
        output = target.open("xb") if target is not None else None
        created = output is not None
        try:
            with source.open("rb") as incoming:
                while chunk := incoming.read(1024 * 1024):
                    size += len(chunk)
                    digest.update(chunk)
                    if output is not None:
                        output.write(chunk)
            if output is not None:
                output.flush()
                os.fsync(output.fileno())
        finally:
            if output is not None:
                output.close()
        current = source.stat()
        if size != original.st_size or (current.st_size, current.st_mtime_ns) != (original.st_size, original.st_mtime_ns):
            raise FirmwareCatalogError("Firmware source changed while it was being registered")
        checksum = digest.hexdigest()
        record = FirmwareRecord(
            id=f"{profile.id}-arb-{arb}-{version.lower()}-{checksum[:12]}",
            profile_id=profile.id, model_code=profile.model_code, arb=arb, version=version,
            filename=filename, size_bytes=size, sha256=checksum, download_url=download_url,
            compatibility_source=compatibility_source,
        )
        updated = validate_catalog({"schema_version": 1, "firmware": [item.to_dict() for item in (*records, record)]})
        _atomic_catalog(catalog, updated)
        committed = True
        return record
    finally:
        if created and not committed and target is not None:
            target.unlink(missing_ok=True)
        lock.unlink(missing_ok=True)
