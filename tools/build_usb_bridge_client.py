"""Build customer.exe with locked USB Nexus setup/cloudflared; no service is installed."""
from __future__ import annotations

import argparse
import importlib.metadata as metadata
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import zipfile

from prepare_usb_bridge import DEFAULT_OUTPUT, LOCK_PATH, ROOT, load_lock, prepare, sha256


def source_archive(target: Path) -> None:
    """Include OSDSS source used for this customer launcher alongside the executable."""
    files = set()
    for folder in ("apps/usb-bridge-client", "examples/reference-ui", "src/drone_service", "tools", "third_party/usb-nexus", "docs", ".github", "tests"):
        for path in (ROOT / folder).rglob("*"):
            if path.is_file() and "__pycache__" not in path.parts and path.suffix in {".py", ".spec", ".json", ".txt", ".md", ".yml", ".yaml", ".png"}:
                files.add(path)
    # The language check used by the build needs every registered document and
    # its localized screenshot, including asset documentation (not firmware).
    files.update((ROOT / "assets").rglob("*.md"))
    files.update(ROOT.glob("*.md"))
    files.update(path for path in (ROOT / "LICENSE", ROOT / "pyproject.toml") if path.is_file())
    with zipfile.ZipFile(target, "w", compression=zipfile.ZIP_DEFLATED) as archive:
        for path in sorted(files):
            entry = zipfile.ZipInfo(path.relative_to(ROOT).as_posix(), date_time=(2026, 12, 7, 0, 0, 0))
            entry.compress_type = zipfile.ZIP_DEFLATED
            archive.writestr(entry, path.read_bytes())


def folder_archive(folder: Path, target: Path) -> None:
    with zipfile.ZipFile(target, "w", compression=zipfile.ZIP_DEFLATED) as archive:
        for path in sorted(folder.rglob("*")):
            if path.is_file():
                entry = zipfile.ZipInfo(path.relative_to(folder).as_posix(), date_time=(2026, 12, 7, 0, 0, 0))
                entry.compress_type = zipfile.ZIP_DEFLATED
                archive.writestr(entry, path.read_bytes())


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--runtime", type=Path, default=DEFAULT_OUTPUT)
    parser.add_argument("--output", type=Path, default=ROOT / ".test-output/usb-bridge-client")
    parser.add_argument("--offline", action="store_true")
    parser.add_argument("--prepare-only", action="store_true")
    parser.add_argument("--source-commit", help="Published 40-character OSDSS source commit for release provenance")
    args = parser.parse_args()
    if args.source_commit is not None and not re.fullmatch(r"[0-9a-fA-F]{40}", args.source_commit):
        parser.error("--source-commit must be a complete 40-character hexadecimal commit")
    lock = load_lock()
    if sys.platform != "win32" or sys.maxsize <= 2**32:
        raise RuntimeError("customer.exe must be built with Windows x64 Python")
    for name, expected in {"PyInstaller": "6.22.3", "PySide6-Essentials": "6.12.1", "shiboken6": "6.12.1", "websockets": "17.4"}.items():
        if metadata.version(name) != expected:
            raise RuntimeError(f"Build requires {name}=={expected}")
    dependencies = prepare(args.runtime, offline=args.offline)
    if args.prepare_only:
        print(json.dumps(dependencies, indent=2))
        return 0
    output = args.output.resolve()
    output.mkdir(parents=True, exist_ok=True)
    subprocess.run([sys.executable, str(ROOT / "tools/check_languages.py")], cwd=ROOT, check=True)
    environment = os.environ.copy()
    environment["OSDSS_USB_BRIDGE_RUNTIME"] = str(args.runtime.resolve())
    subprocess.run([
        sys.executable, "-m", "PyInstaller", "--noconfirm", "--clean",
        "--distpath", str(output), "--workpath", str(ROOT / ".test-output/usb-bridge-client-build"),
        str(ROOT / "tools/usb_bridge_client.spec"),
    ], cwd=ROOT, env=environment, check=True)
    executable = output / "customer.exe"
    if not executable.is_file():
        raise RuntimeError("PyInstaller did not produce customer.exe")
    sources = output / "corresponding-source"
    sources.mkdir(exist_ok=True)
    licenses = output / "licenses"
    licenses.mkdir(exist_ok=True)
    for entry in lock["artifacts"]:
        if entry["id"] == "usb_nexus_source":
            shutil.copyfile(args.runtime / entry["filename"], sources / entry["filename"])
    source_archive(sources / "OSDSS-USB-Bridge-source.zip")
    for path in LOCK_PATH.parent.glob("*.txt"):
        shutil.copyfile(path, licenses / path.name)
    shutil.copyfile(ROOT / "LICENSE", licenses / "OSDSS-LICENSE.txt")
    python_license = Path(sys.base_prefix) / "LICENSE.txt"
    if not python_license.is_file():
        raise RuntimeError("The CPython distribution's LICENSE.txt was not found")
    shutil.copyfile(python_license, licenses / "Python-LICENSE.txt")
    # Preserve installed Python/Qt/WebSocket notices with the customer package.
    for name in ("PySide6-Essentials", "shiboken6", "websockets"):
        distribution = metadata.distribution(name)
        for item in distribution.files or ():
            if any(word in str(item).lower() for word in ("license", "copying", "notice")) and Path(str(item)).suffix.lower() in {".txt", ".md", "", ".rst"}:
                source = Path(distribution.locate_file(item))
                if source.is_file():
                    destination = licenses / name / str(item).replace("..", "_")
                    destination.parent.mkdir(parents=True, exist_ok=True)
                    shutil.copyfile(source, destination)
    shutil.copyfile(LOCK_PATH, output / "dependency-lock.json")
    (licenses / "component-sources.json").write_text(json.dumps({
        "application": "https://github.com/aytacengin/OSDSS",
        "usb_nexus": "https://github.com/inversa-bilisim/usb-nexus/tree/" + lock["upstream"]["commit"],
        "cloudflared": lock["cloudflared"]["source"],
        "cpython": "https://github.com/python/cpython/tree/v" + sys.version.split()[0],
        "pyside_shiboken": "https://github.com/pyside/pyside-setup/tree/v6.12.1",
        "qtbase": "https://code.qt.io/cgit/qt/qtbase.git/tree/?h=v6.12.1",
        "websockets": "https://github.com/python-websockets/websockets/tree/17.4",
    }, indent=2) + "\n", encoding="utf-8")
    license_archive = output / "OSDSS-USB-Bridge-licenses.zip"
    folder_archive(licenses, license_archive)
    public_dependencies = {
        **dependencies,
        "artifacts": [{**item, "path": Path(item["path"]).name} for item in dependencies["artifacts"]],
    }
    result = {
        "schema_version": 1, "executable": executable.name, "sha256": sha256(executable),
        "size_bytes": executable.stat().st_size, "dependencies": public_dependencies,
        "source_commit": args.source_commit.lower() if args.source_commit else None,
        "source_repository": "https://github.com/aytacengin/OSDSS",
        "source_archive": "corresponding-source/OSDSS-USB-Bridge-source.zip",
        "licenses_archive": license_archive.name,
        "hardware_verified": False, "internet_transfer_verified": False,
        "service_installed_by_build": False,
    }
    manifest = json.dumps(result, indent=2) + "\n"
    (output / "build-manifest.json").write_text(manifest, encoding="utf-8")
    (output / "customer-build-manifest.json").write_text(manifest, encoding="utf-8")
    release_files = [executable, license_archive, output / "customer-build-manifest.json", output / "dependency-lock.json"]
    release_files.extend(sorted(sources.glob("*.zip")))
    (output / "SHA256SUMS.txt").write_text("".join(f"{sha256(path)}  {path.name}\n" for path in release_files), encoding="utf-8")
    print(json.dumps(result, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
