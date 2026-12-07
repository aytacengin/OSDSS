"""Embedded desktop package provenance and explicit non-GUI entry points."""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
import shutil
import sys
import zipfile


def packaged_metadata(root):
    root = Path(root)
    data = json.loads((root / "build-manifest.json").read_text(encoding="utf-8"))
    if (not isinstance(data, dict) or data.get("application") != "OSDSS-Service-Test"
            or data.get("layout") != "onefile" or data.get("sidecar_files_required") is not False):
        raise RuntimeError("Invalid embedded application metadata")
    for key, name in (("compliance_archive", "application-compliance.zip"),
                      ("source_archive", "application-source.zip")):
        record = data[key]
        if record["path"] != name:
            raise RuntimeError("Invalid embedded archive path")
        if "container" in record:
            if key != "source_archive" or record["container"] != "application-compliance.zip":
                raise RuntimeError("Invalid embedded archive container")
            with zipfile.ZipFile(root / record["container"]) as container:
                member = container.getinfo(name)
                size = member.file_size
                with container.open(member) as stream:
                    digest = hashlib.file_digest(stream, "sha256").hexdigest()
        else:
            archive = root / name
            size = archive.stat().st_size
            with archive.open("rb") as stream:
                digest = hashlib.file_digest(stream, "sha256").hexdigest()
        if size != record["size_bytes"] or digest != record["sha256"]:
            raise RuntimeError("Embedded source or license archive integrity failed")
    return data


def export_compliance(destination, root):
    packaged_metadata(root)
    destination = Path(destination)
    destination.parent.mkdir(parents=True, exist_ok=True)
    with (Path(root) / "application-compliance.zip").open("rb") as incoming, destination.open("xb") as outgoing:
        shutil.copyfileobj(incoming, outgoing)


def dispatch_packaged_action(argv, root):
    """Return None for UI actions; setup/export dispatches without loading Qt."""
    flags = ("--install-usb-support", "--support-install-coordinator", "--export-compliance")
    if not any(argument.split("=", 1)[0] in flags for argument in argv):
        return None
    parser = argparse.ArgumentParser(description=__doc__)
    actions = parser.add_mutually_exclusive_group(required=True)
    actions.add_argument("--install-usb-support", choices=("server", "client"))
    actions.add_argument("--support-install-coordinator", choices=("server", "client"))
    actions.add_argument("--export-compliance", type=Path)
    options = parser.parse_args(argv)
    if options.install_usb_support:
        from .usb_bridge_setup import run_support_install
        return run_support_install(options.install_usb_support)
    if options.support_install_coordinator:
        from .usb_bridge_runtime import run_support_install_coordinator
        return run_support_install_coordinator(options.support_install_coordinator)
    if not getattr(sys, "frozen", False):
        parser.error("Compliance export is available from the packaged application")
    export_compliance(options.export_compliance, root)
    return 0
