"""Download or verify locked USB Bridge dependencies; never install or execute them."""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
import re
import tempfile
from urllib.parse import urlsplit
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parents[1]
LOCK_PATH = ROOT / "third_party/usb-nexus/dependency-lock.json"
DEFAULT_OUTPUT = ROOT / ".test-output/usb-bridge-runtime"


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
    names = set()
    for entry in lock["artifacts"]:
        name = entry["filename"]
        if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._-]*", name) or name in names:
            raise ValueError("Unsafe or duplicate locked artifact filename")
        names.add(name)
        url = urlsplit(entry["url"])
        if url.scheme != "https" or url.hostname not in {"github.com", "codeload.github.com"} or url.username or url.password:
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
    return lock


def verify_artifact(path: Path, entry: dict) -> None:
    if not path.is_file() or path.stat().st_size != entry["size_bytes"] or sha256(path) != entry["sha256"]:
        raise ValueError(f"Dependency integrity mismatch: {entry['filename']}")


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


def prepare(output: Path, *, offline: bool = False) -> dict:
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
    result = {"schema_version": 1, "lock_sha256": sha256(LOCK_PATH), "artifacts": verified, "executed": False, "installed": False}
    (output / "verified-dependencies.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    return result


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT)
    parser.add_argument("--offline", action="store_true", help="Verify the existing dependency cache without network access")
    args = parser.parse_args()
    print(json.dumps(prepare(args.output, offline=args.offline), indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
