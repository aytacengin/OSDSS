"""Build the single-file customer wizard with embedded USB support and sources.

The customer's only required download is dist/customer.exe. Source, compliance
and provenance files next to the build output are release/audit artifacts, not
runtime sidecars. This build tool never installs drivers or starts USB sharing.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
from build_windows import (SOURCE_EPOCH, collect_licenses, deterministic_zip,
                           sha256, source_snapshot, verify_environment, write_json)
from prepare_usb_bridge import DEFAULT_OUTPUT, load_lock, prepare

DEFAULT_VERSION = "0.1.0-alpha.10"


def validate_output(path):
    output = Path(path).resolve()
    protected = ("src", "tools", "assets", "apps", "examples", "third_party", ".git")
    if output == ROOT or output == Path(output.anchor) or any(output.is_relative_to(ROOT / name) for name in protected):
        raise ValueError("Choose a separate generated-artifact directory")
    for name in ("dist", "work", "prepared"):
        if not (output / name).resolve().is_relative_to(output):
            raise ValueError("Build output resolves outside its intended directory")
    return output


def create_compliance(output, *, version, source_commit, smoke, epoch):
    prepared = output / "prepared"
    license_info = collect_licenses(prepared / "LICENSES")
    source = output / "customer-source.zip"
    records = source_snapshot(source, epoch)
    entries = [(path, "LICENSES/" + path.relative_to(prepared / "LICENSES").as_posix())
               for path in (prepared / "LICENSES").rglob("*") if path.is_file()]
    entries.append((source, "application-source.zip"))
    compliance = output / "customer-compliance.zip"
    deterministic_zip(compliance, entries, epoch)
    shutil.copyfile(compliance, prepared / compliance.name)
    metadata = {
        "schema_version": 1, "application": "OSDSS-Customer", "entry_point": "customer.exe",
        "version": version, "source_commit": source_commit, "layout": "onefile",
        "source_repository": "https://github.com/aytacengin/OSDSS", "publication_ready": not smoke,
        "source_archive": {"path": source.name, "sha256": sha256(source), "size_bytes": source.stat().st_size},
        "compliance_archive": {"path": compliance.name, "sha256": sha256(compliance), "size_bytes": compliance.stat().st_size},
        "startup_mode": "customer wizard; setup and sharing require explicit action",
        "sidecar_files_required": False, "hardware_verified": False,
        "source_snapshot_files": records,
        "license_distribution_count": len(license_info["distributions"]),
    }
    write_json(prepared / "customer-package.json", metadata)
    return metadata


def verify_onefile(executable, lock, metadata):
    """Inspect embedded assets and native imports; execute no bundled payload."""
    import pefile
    from PyInstaller.archive.readers import CArchiveReader
    archive = CArchiveReader(executable)
    names = {name.replace("\\", "/"): name for name in archive.toc}
    required = {"customer-package.json", "customer-compliance.zip", "reference-ui/usb_bridge_strings.json",
                "third_party/usb-nexus/dependency-lock.json", "python311.dll", "PySide6/Qt6Core.dll",
                "PySide6/Qt6Gui.dll", "PySide6/Qt6Widgets.dll", "PySide6/plugins/platforms/qwindows.dll"}
    if not required <= names.keys():
        raise RuntimeError("Missing onefile resources: " + repr(sorted(required - names.keys())))
    if json.loads(archive.extract(names["customer-package.json"])) != metadata:
        raise RuntimeError("Embedded customer package metadata mismatch")
    compliance = archive.extract(names["customer-compliance.zip"])
    if hashlib.sha256(compliance).hexdigest() != metadata["compliance_archive"]["sha256"]:
        raise RuntimeError("Embedded source/license archive mismatch")
    support = lock["support_payload"]
    cloudflared = next(item for item in lock["artifacts"] if item["id"] == "cloudflared")
    expected = {cloudflared["filename"]: cloudflared}
    expected.update({support["root"] + "/" + item["path"]: item for item in support["files"]})
    actual = {name.removeprefix("usb-bridge-runtime/") for name in names if name.startswith("usb-bridge-runtime/")}
    if actual != expected.keys():
        raise RuntimeError("Onefile USB runtime is not the exact verified payload")
    for relative, entry in expected.items():
        data = archive.extract(names["usb-bridge-runtime/" + relative])
        if len(data) != entry["size_bytes"] or hashlib.sha256(data).hexdigest() != entry["sha256"]:
            raise RuntimeError("Onefile USB runtime integrity mismatch: " + relative)
    pyz = archive.open_embedded_archive(next(name for name in archive.toc if name.endswith(".pyz")))
    forbidden = {"service_panel", "board_panel", "battery_panel", "firmware_panel", "diagnostics_panel",
                 "drone_service.firmware_runtime", "drone_service.board_widget"}
    if forbidden & pyz.toc.keys():
        raise RuntimeError("Standalone customer unexpectedly includes the service workspace")
    native_names = {Path(name).name.casefold() for name in names}
    system = Path(os.environ.get("SystemRoot", r"C:\Windows")) / "System32"
    unresolved = []
    checked = 0
    for name in names:
        if name.startswith("usb-bridge-runtime/") or Path(name).suffix.lower() not in {".dll", ".pyd"}:
            continue
        pe = pefile.PE(data=archive.extract(names[name]), fast_load=True)
        try:
            if pe.FILE_HEADER.Machine != 0x8664:
                raise RuntimeError("Customer native component is not x64: " + name)
            pe.parse_data_directories(directories=[pefile.DIRECTORY_ENTRY["IMAGE_DIRECTORY_ENTRY_IMPORT"],
                                                   pefile.DIRECTORY_ENTRY["IMAGE_DIRECTORY_ENTRY_DELAY_IMPORT"]])
            imports = {entry.dll.decode("ascii").casefold() for field in ("DIRECTORY_ENTRY_IMPORT", "DIRECTORY_ENTRY_DELAY_IMPORT")
                       for entry in getattr(pe, field, [])}
            for dependency in imports:
                if (dependency not in native_names and not dependency.startswith(("api-ms-win-", "ext-ms-win-"))
                        and not (system / dependency).is_file()):
                    unresolved.append({"file": name, "dependency": dependency})
            checked += 1
        finally:
            pe.close()
    if unresolved:
        raise RuntimeError("Unresolved customer native dependencies: " + json.dumps(unresolved))
    return {"native_application_files_checked": checked, "unresolved": [], "verified_runtime_files": len(expected),
            "service_workspace_modules_included": False, "embedded_source_and_licenses": True}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--offline", action="store_true", help="Require already cached pinned dependencies")
    parser.add_argument("--smoke", action="store_true", help="Build unpublished working sources, marked not for release")
    parser.add_argument("--source-commit", help="Exact published 40-character source commit for a release build")
    parser.add_argument("--version", default=DEFAULT_VERSION)
    parser.add_argument("--output-dir", type=Path, default=ROOT / ".test-output/usb-bridge-customer")
    options = parser.parse_args(argv)
    if not re.fullmatch(r"[0-9]+\.[0-9]+\.[0-9]+(?:-[A-Za-z0-9]+(?:[.-][A-Za-z0-9]+)*)?", options.version):
        parser.error("Version must be a safe semantic version")
    if options.smoke and options.source_commit:
        parser.error("A smoke build cannot claim a published source commit")
    if not options.smoke and not re.fullmatch(r"[0-9a-f]{40}", options.source_commit or ""):
        parser.error("Pass --source-commit with the exact published revision, or use --smoke")
    try:
        output = validate_output(options.output_dir)
    except ValueError as error:
        parser.error(str(error))
    versions = verify_environment()
    prepare(DEFAULT_OUTPUT, offline=options.offline)
    subprocess.run([sys.executable, str(ROOT / "tools/check_languages.py")], cwd=ROOT, check=True)
    output.mkdir(parents=True, exist_ok=True)
    epoch = int(os.environ.get("SOURCE_DATE_EPOCH", SOURCE_EPOCH))
    metadata = create_compliance(output, version=options.version, source_commit=options.source_commit,
                                 smoke=options.smoke, epoch=epoch)
    environment = {**os.environ, "PYTHONHASHSEED": "0", "SOURCE_DATE_EPOCH": str(epoch),
                   "OSDSS_CUSTOMER_PREPARED": str(output / "prepared")}
    subprocess.run([sys.executable, "-m", "PyInstaller", str(ROOT / "tools/usb_bridge_customer.spec"),
                    "--distpath", str(output / "dist"), "--workpath", str(output / "work"),
                    "--noconfirm", "--clean"], cwd=ROOT, env=environment, check=True)
    executable = output / "dist/customer.exe"
    audit = verify_onefile(executable, load_lock(), metadata)
    manifest = {**metadata, "executable": {"path": "customer.exe", "sha256": sha256(executable),
                                          "size_bytes": executable.stat().st_size},
                "build_dependencies": versions, "native_audit": audit}
    manifest_path = output / "customer-build-manifest.json"
    write_json(manifest_path, manifest)
    assets = [executable, manifest_path, output / "customer-source.zip", output / "customer-compliance.zip"]
    (output / "SHA256SUMS.txt").write_text("\n".join(f"{sha256(path)}  {path.name}" for path in assets) + "\n", encoding="ascii")
    print(json.dumps({"executable": str(executable), "sha256": manifest["executable"]["sha256"],
                      "size_bytes": executable.stat().st_size, "manifest": str(manifest_path),
                      "publication_ready": not options.smoke}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
