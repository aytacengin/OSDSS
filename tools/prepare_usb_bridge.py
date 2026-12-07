"""Download or verify locked USB Bridge dependencies; never install or execute them."""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path, PurePosixPath
import os
import re
import shutil
import subprocess
import tempfile
import zipfile
from urllib.parse import urlsplit
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parents[1]
LOCK_PATH = ROOT / "third_party/usb-nexus/dependency-lock.json"
DEFAULT_OUTPUT = ROOT / ".test-output/usb-bridge-runtime"
DOWNLOAD_HOSTS = {"github.com", "codeload.github.com", "download.visualstudio.microsoft.com"}


def safe_relative(value: str) -> PurePosixPath:
    if not isinstance(value, str) or not value or any(char in value for char in "\\:*?\x00"):
        raise ValueError("Unsafe support payload path")
    path = PurePosixPath(value)
    if path.is_absolute() or any(part in {"", ".", ".."} for part in value.split("/")):
        raise ValueError("Unsafe support payload path")
    return path


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as source:
        for chunk in iter(lambda: source.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def load_lock() -> dict:
    lock = json.loads(LOCK_PATH.read_text(encoding="utf-8"))
    if lock.get("schema_version") != 1:
        raise ValueError("Unsupported USB Bridge dependency lock")
    names, identifiers = set(), set()
    for entry in lock["artifacts"]:
        name = entry["filename"]
        if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._-]*", name) or name in names:
            raise ValueError("Unsafe or duplicate locked artifact filename")
        names.add(name)
        if entry["id"] in identifiers:
            raise ValueError("Duplicate dependency identifier")
        identifiers.add(entry["id"])
        url = urlsplit(entry["url"])
        if url.scheme != "https" or url.hostname not in DOWNLOAD_HOSTS or url.username or url.password:
            raise ValueError("Artifact URL is not an approved HTTPS upstream")
        if not re.fullmatch(r"[0-9a-f]{64}", entry["sha256"]) or not 0 < entry["size_bytes"] < 200_000_000:
            raise ValueError("Invalid artifact size or digest")
    for entry in lock["licenses"]:
        name = entry["filename"]
        if Path(name).name != name or "/" in name or "\\" in name:
            raise ValueError("Unsafe license filename")
        path = LOCK_PATH.parent / name
        if not path.is_file() or sha256(path) != entry["sha256"]:
            raise ValueError(f"Bundled license integrity mismatch: {name}")
    payload = lock["support_payload"]
    if len(safe_relative(payload["root"]).parts) != 1 or payload["platform"] != "windows-x64":
        raise ValueError("Invalid support payload root or platform")
    paths = set()
    for entry in payload["files"]:
        name = safe_relative(entry["path"]).as_posix()
        if name.casefold() in paths or entry["source_artifact"] not in identifiers:
            raise ValueError("Duplicate support path or unknown source")
        paths.add(name.casefold())
        if entry.get("archive_path") is not None:
            safe_relative(entry["archive_path"])
        if not re.fullmatch(r"[0-9a-f]{64}", entry["sha256"]) or not 0 < entry["size_bytes"] < 200_000_000:
            raise ValueError("Invalid support component size or digest")
    if not paths:
        raise ValueError("Empty support payload")
    return lock


def verify_artifact(path: Path, entry: dict) -> None:
    if not path.is_file() or path.stat().st_size != entry["size_bytes"] or sha256(path) != entry["sha256"]:
        raise ValueError(f"Dependency integrity mismatch: {entry.get('filename', entry.get('path'))}")


def download_artifact(destination: Path, entry: dict) -> None:
    """An interrupted/unverified download never replaces an existing artifact."""
    request = Request(entry["url"], headers={"User-Agent": "OSDSS-USB-Bridge-build/1"})
    temporary = None
    try:
        with urlopen(request, timeout=60) as response:
            if urlsplit(response.geturl()).scheme != "https":
                raise ValueError("Refused non-HTTPS download redirect")
            with tempfile.NamedTemporaryFile(dir=destination.parent, suffix=".partial", delete=False) as output:
                temporary = Path(output.name)
                count = 0
                while chunk := response.read(1024 * 1024):
                    count += len(chunk)
                    if count > entry["size_bytes"]:
                        raise ValueError(f"Dependency exceeds its locked size: {entry['filename']}")
                    output.write(chunk)
        verify_artifact(temporary, entry)
        temporary.replace(destination)
    finally:
        if temporary is not None:
            temporary.unlink(missing_ok=True)


def find_seven_zip(explicit: Path | None = None) -> Path:
    candidates = [explicit] if explicit is not None else [
        Path(os.environ.get(variable, r"C:\Program Files")) / "7-Zip/7z.exe"
        for variable in ("ProgramW6432", "ProgramFiles")
    ]
    if os.name != "nt" and explicit is None:
        found = shutil.which("7z")
        candidates = [Path(found)] if found else []
    for candidate in candidates:
        if candidate is not None and candidate.is_absolute() and candidate.is_file():
            return candidate.resolve()
    raise FileNotFoundError("Install 7-Zip for build-time NSIS extraction, or pass --seven-zip with its absolute executable path.")


def prepare_support_payload(output: Path, lock: dict, *, seven_zip: Path | None = None) -> dict:
    """Extract only pinned original payloads; never run any supplied installer."""
    payload = lock["support_payload"]
    root = output / payload["root"]
    if not root.resolve().is_relative_to(output.resolve()):
        raise ValueError("Support payload root escaped its cache")
    root.mkdir(parents=True, exist_ok=True)
    artifacts = {entry["id"]: entry for entry in lock["artifacts"]}
    missing = []
    for entry in payload["files"]:
        target = root.joinpath(*safe_relative(entry["path"]).parts)
        if not target.resolve().is_relative_to(root.resolve()):
            raise ValueError("Support target escaped its directory")
        if target.exists():
            verify_artifact(target, entry)
        else:
            missing.append(entry)
    if missing:
        with tempfile.TemporaryDirectory(prefix="support-extract-", dir=output) as temporary:
            staging = Path(temporary)
            nsis_entries = [entry for entry in missing if entry["source_artifact"] == "usb_nexus_installer"]
            if nsis_entries:
                executable = find_seven_zip(seven_zip)
                source = output / artifacts["usb_nexus_installer"]["filename"]
                subprocess.run([
                    str(executable), "x", "-y", "-bd", "-o" + str(staging), str(source),
                    *(entry["archive_path"].replace("/", "\\") if os.name == "nt" else entry["archive_path"] for entry in nsis_entries),
                ], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE, timeout=120)
            for entry in missing:
                artifact = artifacts[entry["source_artifact"]]
                source = output / artifact["filename"]
                staged = staging / "verified" / entry["path"]
                staged.parent.mkdir(parents=True, exist_ok=True)
                if entry["archive_path"] is None:
                    shutil.copyfile(source, staged)
                elif entry["source_artifact"] == "usb_nexus_installer":
                    extracted = staging.joinpath(*safe_relative(entry["archive_path"]).parts)
                    shutil.copyfile(extracted, staged)
                elif entry["source_artifact"] == "usb_nexus_source":
                    with zipfile.ZipFile(source) as archive:
                        info = archive.getinfo(entry["archive_path"])
                        if info.file_size != entry["size_bytes"]:
                            raise ValueError("Source archive component size mismatch")
                        staged.write_bytes(archive.read(info))
                else:
                    raise ValueError("Unsupported support component archive")
                verify_artifact(staged, entry)
            # No partial or unverified extracted file is exposed to the build.
            for entry in missing:
                target = root / entry["path"]
                target.parent.mkdir(parents=True, exist_ok=True)
                (staging / "verified" / entry["path"]).replace(target)
    expected = {entry["path"] for entry in payload["files"]}
    actual = {path.relative_to(root).as_posix() for path in root.rglob("*") if path.is_file()}
    if actual != expected:
        raise ValueError("Support payload contains unexpected or missing files")
    return {"root": payload["root"], "files": payload["files"], "executed": False, "installed": False}


def prepare(output: Path, *, offline: bool = False, seven_zip: Path | None = None) -> dict:
    lock = load_lock()
    output = output.resolve()
    output.mkdir(parents=True, exist_ok=True)
    verified = []
    for entry in lock["artifacts"]:
        path = output / entry["filename"]
        if path.exists():
            verify_artifact(path, entry)
        elif offline:
            raise FileNotFoundError(f"Missing dependency: {path}. Run without --offline to download it.")
        else:
            download_artifact(path, entry)
        verified.append({"id": entry["id"], "path": str(path), "sha256": entry["sha256"], "size_bytes": entry["size_bytes"]})
    support = prepare_support_payload(output, lock, seven_zip=seven_zip)
    result = {"schema_version": 1, "lock_sha256": sha256(LOCK_PATH), "artifacts": verified,
              "support_payload": support, "executed": False, "installed": False}
    (output / "verified-dependencies.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    return result


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT)
    parser.add_argument("--offline", action="store_true", help="Verify the existing dependency cache without network access")
    parser.add_argument("--seven-zip", type=Path, help="Absolute 7-Zip path for build-time extraction only")
    args = parser.parse_args()
    print(json.dumps(prepare(args.output, offline=args.offline, seven_zip=args.seven_zip), indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
