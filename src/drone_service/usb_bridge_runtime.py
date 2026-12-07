"""Verified packaged dependencies for USB Bridge; installation is explicit."""
from __future__ import annotations

import hashlib
import json
import os
from pathlib import Path
import shutil
import sys

from .usb_bridge_tunnel import TunnelError


def package_root() -> Path:
    if getattr(sys, "frozen", False):
        return Path(sys._MEIPASS)
    return Path(__file__).resolve().parents[2]


def runtime_file(artifact_id: str) -> Path:
    """Resolve only a locked, size/hash-verified dependency, never arbitrary PATH."""
    root = package_root()
    try:
        lock = json.loads((root / "third_party/usb-nexus/dependency-lock.json").read_text(encoding="utf-8"))
        entry = next(item for item in lock["artifacts"] if item["id"] == artifact_id)
        name = entry["filename"]
        if Path(name).name != name or "/" in name or "\\" in name:
            raise ValueError("Invalid dependency name")
        folder = root / ("usb-bridge-runtime" if getattr(sys, "frozen", False)
                         else ".test-output/usb-bridge-runtime")
        path = folder / name
        if path.stat().st_size != entry["size_bytes"]:
            raise ValueError("Dependency size mismatch")
        digest = hashlib.sha256()
        with path.open("rb") as stream:
            for chunk in iter(lambda: stream.read(1024 * 1024), b""):
                digest.update(chunk)
        if digest.hexdigest() != entry["sha256"]:
            raise ValueError("Dependency hash mismatch")
        return path
    except (OSError, ValueError, KeyError, StopIteration, TypeError):
        raise TunnelError("runtime_missing") from None


def install_support() -> None:
    """Open the original interactive installer only after the user presses setup.

    Keep its verified executable outside PyInstaller's temporary directory so
    closing the customer application cannot remove the installer mid-setup.
    """
    if sys.platform != "win32":
        raise TunnelError("setup_required")
    source = runtime_file("usb_nexus_installer")
    folder = Path(os.environ.get("LOCALAPPDATA", str(Path.home() / "AppData/Local"))) / "OSDSS/usb-bridge/setup"
    folder.mkdir(parents=True, exist_ok=True)
    target = folder / source.name
    shutil.copyfile(source, target)
    # Windows presents its own elevation prompt. No silent install or reboot.
    os.startfile(str(target), "runas")
