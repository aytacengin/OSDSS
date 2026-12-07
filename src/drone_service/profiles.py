"""Load explicit per-model capabilities, with no cross-model fallback."""

import json
import re
from dataclasses import dataclass
from importlib.resources import files
from types import MappingProxyType
from typing import Mapping

from .catalog import MODULES

STATUSES = frozenset({"planned", "experimental", "verified", "unsupported"})
REFERENCE_STATES = frozenset({"declared", "excluded", "unmapped"})
REQUIRED_MODES = frozenset({"unknown", "normal", "factory", "bootloader", "any"})


class ProfileError(ValueError):
    """Invalid or unknown model/capability declaration."""


def _nonempty(value: object) -> bool:
    return isinstance(value, str) and bool(value.strip())


def _strings(value: object, field: str) -> tuple[str, ...]:
    if not isinstance(value, list) or not all(_nonempty(item) for item in value):
        raise ProfileError(f"{field} must be a list of non-empty strings")
    if len(set(value)) != len(value):
        raise ProfileError(f"{field} contains duplicates")
    return tuple(value)


@dataclass(frozen=True)
class ReferenceInfo:
    state: str
    source_ids: tuple[str, ...]
    notes: str


def reference_catalog() -> dict:
    """A fresh metadata snapshot; reference declarations are not support claims."""
    path = files("drone_service").joinpath("reference_catalog.json")
    return json.loads(path.read_text(encoding="utf-8"), object_pairs_hook=_unique_keys)


def _parse_reference(value: object, known_sources: set[str]) -> ReferenceInfo:
    if not isinstance(value, dict) or not isinstance(value.get("state"), str) or value["state"] not in REFERENCE_STATES:
        raise ProfileError("Invalid reference state")
    sources = _strings(value.get("source_ids"), "reference.source_ids")
    if not set(sources) <= known_sources:
        raise ProfileError("Unknown reference source id")
    if value["state"] in {"declared", "excluded"} and not sources:
        raise ProfileError("A reference declaration or exclusion needs a source")
    if not _nonempty(value.get("notes")):
        raise ProfileError("Reference observations need explanatory notes")
    return ReferenceInfo(value["state"], sources, value["notes"])


@dataclass(frozen=True)
class Capability:
    status: str
    firmware_versions: tuple[str, ...]
    evidence: tuple[str, ...]
    notes: str
    required_mode: str
    reference: ReferenceInfo
    write_scope: str = "operator_settings"

    def verified_for(self, firmware: str) -> bool:
        """Evidence status only; this does not implement or execute an operation."""
        return self.status == "verified" and firmware in self.firmware_versions


@dataclass(frozen=True)
class DeviceProfile:
    id: str
    name: str
    model_code: str
    capabilities: Mapping[str, Mapping[str, Capability]]
    manufacturer: str
    device_kind: str
    reference_source_ids: tuple[str, ...]
    transport_hints: tuple[str, ...]
    reported_codes: tuple[str, ...] = ()
    gimbal_error_codes: tuple[str, ...] = ()

    def matches_model(self, code):
        return self.model_code == code or code in self.reported_codes

    def capability(self, module: str, operation: str) -> Capability:
        try:
            return self.capabilities[module][operation]
        except KeyError as error:
            raise ProfileError(f"{self.id}: undeclared capability {module}.{operation}") from error


def parse_profile(data: object) -> DeviceProfile:
    if not isinstance(data, dict) or type(data.get("schema_version")) is not int or data["schema_version"] != 2:
        raise ProfileError("Expected profile schema_version 2")
    for field in ("id", "name", "model_code"):
        if not _nonempty(data.get(field)):
            raise ProfileError(f"Missing or invalid {field}")
    if not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", data["id"]):
        raise ProfileError("Profile id must be a lowercase hyphenated identifier")
    if not _nonempty(data.get("manufacturer")) or data.get("device_kind") != "aircraft":
        raise ProfileError("Manufacturer is required; current profile scope is aircraft only")
    known_sources = set(reference_catalog()["sources"])
    source_ids = _strings(data.get("reference_source_ids"), "reference_source_ids")
    if not source_ids or not set(source_ids) <= known_sources:
        raise ProfileError("Model metadata needs known reference sources")
    transport_hints = _strings(data.get("transport_hints"), "transport_hints")
    if not set(transport_hints) <= {"libusb", "serial"}:
        raise ProfileError("Transport hints must be libusb or serial")
    declared = data.get("modules")
    if not isinstance(declared, dict) or set(declared) != set(MODULES):
        raise ProfileError("A profile must explicitly declare every catalog module")
    capabilities = {}
    for module_id, module in MODULES.items():
        operations = declared[module_id]
        if not isinstance(operations, dict) or set(operations) != {op.id for op in module.operations}:
            raise ProfileError(f"{module_id}: declare each operation explicitly")
        parsed = {}
        for operation_id, item in operations.items():
            if not isinstance(item, dict) or not isinstance(item.get("status"), str) or item["status"] not in STATUSES:
                raise ProfileError(f"{module_id}.{operation_id}: invalid status")
            versions = _strings(item.get("firmware_versions"), "firmware_versions")
            evidence = _strings(item.get("evidence"), "evidence")
            if any(version in ("*", "all", "unknown") for version in versions):
                raise ProfileError("Firmware versions must be explicit; wildcards are not verification")
            if item["status"] == "verified" and (not versions or not evidence):
                raise ProfileError("Verified capabilities require firmware versions and evidence")
            if not _nonempty(item.get("notes")):
                raise ProfileError("Each capability needs explanatory notes")
            if not isinstance(item.get("required_mode"), str) or item["required_mode"] not in REQUIRED_MODES:
                raise ProfileError("An explicit required_mode is required; use unknown until reviewed")
            reference = _parse_reference(item.get("reference"), known_sources)
            scope = item.get("write_scope", "operator_settings")
            if scope not in {"operator_settings", "typed_numeric"}:
                raise ProfileError("Unknown parameter write scope")
            parsed[operation_id] = Capability(item["status"], versions, evidence, item["notes"], item["required_mode"], reference, scope)
        capabilities[module_id] = MappingProxyType(parsed)
    return DeviceProfile(data["id"], data["name"], data["model_code"], MappingProxyType(capabilities),
                         data["manufacturer"], data["device_kind"], source_ids, transport_hints,
                         _strings(data.get("reported_codes", []), "reported_codes"),
                         _strings(data.get("gimbal_error_codes", []), "gimbal_error_codes"))


def _unique_keys(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ProfileError(f"Duplicate JSON key: {key}")
        result[key] = value
    return result


def _profile_files():
    return files("drone_service").joinpath("profiles")


def load_profile(profile_id: str) -> DeviceProfile:
    if not isinstance(profile_id, str) or not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", profile_id):
        raise ProfileError("Use an exact profile id from list_profiles()")
    path = _profile_files().joinpath(f"{profile_id}.json")
    if not path.is_file():
        raise ProfileError(f"Unknown device profile: {profile_id}")
    try:
        data = json.loads(path.read_text(encoding="utf-8"), object_pairs_hook=_unique_keys)
    except json.JSONDecodeError as error:
        raise ProfileError(f"Invalid JSON in {profile_id}: {error}") from error
    profile = parse_profile(data)
    if profile.id != profile_id:
        raise ProfileError("Profile id must match its filename")
    return profile


def list_profiles() -> tuple[DeviceProfile, ...]:
    profiles = tuple(
        load_profile(path.name[:-5])
        for path in sorted(_profile_files().iterdir(), key=lambda item: item.name)
        if path.name.endswith(".json")
    )
    codes = [code for p in profiles for code in (p.model_code, *p.reported_codes)]
    if len(set(codes)) != len(codes):
        raise ProfileError("Model codes must be unique; variants require explicit records")
    return profiles
