"""Prepare/build the Windows x64 onedir test ZIP without operating a device.

Install tools/windows-build-requirements.txt in a CPython 3.11 x64 environment.
--prepare-only collects license/metadata and validates the build environment;
it never invokes PyInstaller. Actual builds first run the language checker.
Output files live under .test-output/windows-release by default. Dependencies
are pinned and ZIP timestamps/order normalized; binary bit-for-bit identity
across different toolchains/machines is not asserted.
"""
from __future__ import annotations

import argparse
import hashlib
import importlib.metadata as metadata
from importlib.util import find_spec
import json
import os
from pathlib import Path, PurePosixPath, PureWindowsPath
import platform
import re
import shutil
import struct
import subprocess
import sys
import time
import zipfile

ROOT = Path(__file__).resolve().parents[1]
APP_NAME = "OSDSS-Service-Test"
DEFAULT_VERSION = "0.1.0-alpha.5"
SOURCE_EPOCH = 315532800  # 1980-01-01; ZIP's minimum representable timestamp.


def sha256(path):
    digest = hashlib.sha256()
    with Path(path).open("rb") as source:
        for chunk in iter(lambda: source.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def write_json(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def required_versions():
    values = {}
    for line in (ROOT / "tools/windows-build-requirements.txt").read_text(encoding="utf-8").splitlines():
        line = line.partition("#")[0].strip()
        if line:
            name, version = line.split("==", 1)
            values[name] = version
    return values


def verify_environment():
    if sys.platform != "win32" or struct.calcsize("P") != 8 or sys.version_info[:2] != (3, 11):
        raise RuntimeError("Build requires Windows x64 and CPython 3.11")
    versions = required_versions()
    for name, required in versions.items():
        actual = metadata.version(name)
        if actual != required:
            raise RuntimeError(f"Pinned build dependency mismatch: {name} requires {required}, installed {actual}")
    return versions


def collect_licenses(destination):
    destination.mkdir(parents=True, exist_ok=True)
    distributions = []
    for distribution in sorted(metadata.distributions(), key=lambda item: item.metadata["Name"].casefold()):
        name, version = distribution.metadata["Name"], distribution.version
        folder = destination / "distributions" / (re.sub(r"[^A-Za-z0-9_.-]", "-", name) + "-" + version)
        copied = []
        for item in distribution.files or ():
            parts = PurePosixPath(str(item).replace("\\", "/")).parts
            index = next((i for i, part in enumerate(parts) if part.endswith(".dist-info")), None)
            if index is None:
                continue
            relative = PurePosixPath(*parts[index + 1:])
            if ".." in relative.parts:
                raise RuntimeError("Unsafe installed metadata path")
            lower = str(relative).lower()
            is_notice = any(token in lower for token in ("license", "licence", "copying", "copyright", "notice"))
            if not (relative.name == "METADATA" or is_notice):
                continue
            if relative.suffix.lower() in {".py", ".pyc", ".pyd", ".dll", ".exe"}:
                continue
            source = Path(distribution.locate_file(item))
            if not source.is_file():
                continue
            target = folder / Path(*relative.parts)
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(source, target)
            copied.append({"path": target.relative_to(destination).as_posix(), "sha256": sha256(target), "size_bytes": target.stat().st_size})
        distributions.append({
            "name": name, "version": version,
            "license_expression": distribution.metadata.get("License-Expression"),
            "license_field": distribution.metadata.get("License"),
            "project_urls": distribution.metadata.get_all("Project-URL") or [],
            "home_page": distribution.metadata.get("Home-page"),
            "distribution_url": f"https://pypi.org/project/{name}/{version}/",
            "metadata_and_notice_files": copied,
        })
    supplemental = ROOT / "tools/build-licenses"
    provenance = json.loads((supplemental / "sources.json").read_text(encoding="utf-8"))
    for item in provenance["upstream_license_texts"]:
        source = supplemental / item["path"]
        if sha256(source) != item["sha256"] or source.stat().st_size != item["size_bytes"]:
            raise RuntimeError(f"Supplemental vendor notice changed: {item['path']}")
        target = destination / "upstream" / item["path"]
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(source, target)
    shutil.copyfile(supplemental / "sources.json", destination / "upstream-sources.json")
    python_notice = Path(sys.base_prefix) / "LICENSE.txt"
    if not python_notice.is_file():
        raise RuntimeError("The CPython distribution's LICENSE.txt was not found")
    shutil.copyfile(python_notice, destination / "Python-LICENSE.txt")
    shutil.copyfile(ROOT / "LICENSE", destination / "OSDSS-GPL-3.0.txt")
    for source in ROOT.glob("THIRD_PARTY_NOTICES*.md"):
        shutil.copyfile(source, destination / source.name)
    location_notices = destination / "location-data"
    location_notices.mkdir(exist_ok=True)
    for source in (ROOT / "src/drone_service/location_data").glob("*.txt"):
        shutil.copyfile(source, location_notices / source.name)
    shutil.copyfile(ROOT / "src/drone_service/location_data/provenance.json", location_notices / "provenance.json")
    from prepare_usb_bridge import prepare, DEFAULT_OUTPUT
    prepare(DEFAULT_OUTPUT, offline=True)
    bridge_notices = destination / "usb-bridge"
    shutil.copytree(ROOT / "third_party/usb-nexus", bridge_notices, dirs_exist_ok=True)
    bridge_lock = json.loads((bridge_notices / "dependency-lock.json").read_text(encoding="utf-8"))
    bridge_source = next(item for item in bridge_lock["artifacts"] if item["id"] == "usb_nexus_source")
    shutil.copyfile(DEFAULT_OUTPUT / bridge_source["filename"], bridge_notices / bridge_source["filename"])
    support = bridge_lock["support_payload"]
    for item in support["files"]:
        relative = Path(item["path"])
        if relative.name.endswith(".license") or relative.name.startswith("LICENSE") or relative.name == "README.md":
            target = bridge_notices / "support-components" / relative
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(DEFAULT_OUTPUT / support["root"] / relative, target)
    information = {
        "schema_version": 1,
        "scope": "Installed build-environment license metadata; listing includes build tools and does not assert every listed package is runtime code.",
        "distributions": distributions,
        "supplemental_upstream_notices": provenance["upstream_license_texts"],
        "source_references": {
            "application": "https://github.com/aytacengin/OSDSS",
            "cpython": f"https://github.com/python/cpython/tree/v{platform.python_version()}",
            "pyside_shiboken": "https://github.com/pyside/pyside-setup/tree/v6.12.1",
            "qtbase": "https://code.qt.io/cgit/qt/qtbase.git/tree/?h=v6.12.1",
            "qtsvg": "https://code.qt.io/cgit/qt/qtsvg.git/tree/?h=v6.12.1",
            "libusb": "https://github.com/libusb/libusb/tree/v1.0.30",
            "pyserial": "https://github.com/pyserial/pyserial/tree/v3.5",
        },
        "python_license": {"sha256": sha256(python_notice), "size_bytes": python_notice.stat().st_size},
    }
    write_json(destination / "license-inventory.json", information)
    return information


def deterministic_zip(path, entries, epoch):
    timestamp = time.gmtime(max(SOURCE_EPOCH, epoch))[:6]
    with zipfile.ZipFile(path, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=9) as archive:
        for source, name in sorted(entries, key=lambda item: item[1]):
            entry = zipfile.ZipInfo(name, date_time=timestamp)
            entry.compress_type = zipfile.ZIP_DEFLATED
            entry.external_attr = 0o644 << 16
            entry.create_system = 3
            with Path(source).open("rb") as incoming, archive.open(entry, "w") as output:
                shutil.copyfileobj(incoming, output, length=1024 * 1024)


def source_snapshot(path, epoch):
    files = set()
    for folder in (ROOT / "src", ROOT / "tests", ROOT / "tools", ROOT / "examples/reference-ui",
                   ROOT / "apps", ROOT / "third_party", ROOT / "docs", ROOT / ".github"):
        for source in folder.rglob("*"):
            if source.is_file() and "__pycache__" not in source.parts and source.suffix.lower() in {".py", ".json", ".spec", ".txt", ".md", ".png", ".yml"}:
                files.add(source)
    for pattern in ("LICENSE", "pyproject.toml", "*.md"):
        files.update(ROOT.glob(pattern))
    files.add(ROOT / "assets/gimbal-calibration-firmware/catalog.json")
    files.update(path for path in (ROOT / "assets/branding").glob("*") if path.is_file())
    files.update(path for path in (ROOT / "assets/battery-pinouts").rglob("*") if path.is_file())
    files.update((ROOT / "src/drone_service/location_data/cities").glob("*.json.gz"))
    files = {
        source for source in files
        if not source.name.casefold().startswith("preview-")
        and not any(part.casefold().endswith((".egg-info", ".dist-info"))
                    for part in source.relative_to(ROOT).parts)
    }
    deterministic_zip(path, [(source, source.relative_to(ROOT).as_posix()) for source in files], epoch)
    return [{"path": source.relative_to(ROOT).as_posix(), "sha256": sha256(source)} for source in sorted(files)]


def required_codec_files():
    """External codec binaries needed by this exact build interpreter.

    Windows CPython can compile these modules into python311.dll. That DLL is
    already mandatory; a built-in codec has no separate .pyd to collect. Keep
    explicit file requirements for interpreters that ship extension modules.
    """
    required = set()
    for name in ("_codecs_cn", "_multibytecodec"):
        spec = find_spec(name)
        if spec is None:
            raise RuntimeError(f"Required PCB codec is missing from the build interpreter: {name}")
        if spec.origin == "built-in" and name in sys.builtin_module_names:
            continue
        origin = PureWindowsPath(spec.origin or "")
        if origin.suffix.lower() != ".pyd":
            raise RuntimeError(f"Required PCB codec has an unsupported build origin: {name}: {spec.origin}")
        required.add(origin.name.casefold())
    return required


def verify_bundle(bundle):
    import pefile
    files = list(bundle.rglob("*"))
    names = {path.name.casefold() for path in files if path.is_file()}
    required = {"osdss-service-test.exe", "python311.dll", "qt6core.dll", "qt6gui.dll", "qt6widgets.dll", "qwindows.dll", "shiboken6.abi3.dll", "libusb-1.0.dll", "pdfium.dll"}
    required.update(required_codec_files())
    hid_origin = find_spec("hid")
    if hid_origin is None or not hid_origin.origin:
        raise RuntimeError("The CP2112 HID backend is missing from the build environment")
    required.add(Path(hid_origin.origin).name.casefold())
    missing = sorted(required - names)
    if missing:
        raise RuntimeError(f"Required bundled native files are missing: {missing}")
    resources = ["reference-ui/strings.json", "src/drone_service/profiles/mini-3-pro.json",
                 "drone_service/profiles/mini-3-pro.json", "src/drone_service/locales/ar.json",
                 "assets/gimbal-calibration-firmware/catalog.json", "assets/board-library/manifest.json",
                 "assets/battery-pinouts/manifest.json", "assets/battery-pinouts/battery-specs.json",
                 "assets/battery-pinouts/cp2112-connection.svg",
                 "drone_service/location_data/countries.json", "drone_service/location_data/provenance.json"]
    for relative in resources:
        if not (bundle / "_internal" / relative).is_file():
            raise RuntimeError(f"Frozen application data is missing: {relative}")
    library = bundle / "_internal/assets/board-library"
    board_manifest = json.loads((library / "manifest.json").read_text(encoding="utf-8"))
    if not board_manifest.get("files"):
        raise RuntimeError("The bundled board library is empty")
    for record in board_manifest["files"]:
        relative = PurePosixPath(record["path"])
        if relative.is_absolute() or ".." in relative.parts or "\\" in record["path"] or ":" in record["path"]:
            raise RuntimeError("Invalid bundled board-library path")
        board_file = library.joinpath(*relative.parts).resolve()
        if not board_file.is_relative_to(library.resolve()) or not board_file.is_file():
            raise RuntimeError(f"Bundled board document is missing: {relative}")
        if board_file.stat().st_size != record["size_bytes"] or sha256(board_file) != record["sha256"]:
            raise RuntimeError(f"Bundled board document does not match its manifest: {relative}")
    locations = bundle / "_internal/drone_service/location_data"
    battery_library = bundle / "_internal/assets/battery-pinouts"
    battery_manifest = json.loads((battery_library / "manifest.json").read_text(encoding="utf-8"))
    for record in battery_manifest["files"]:
        source = (battery_library / record["path"]).resolve()
        if not source.is_relative_to(battery_library.resolve()) or not source.is_file():
            raise RuntimeError("Bundled battery pinout is missing or has an invalid path")
        if source.stat().st_size != record["size_bytes"] or sha256(source) != record["sha256"]:
            raise RuntimeError("Bundled battery pinout integrity check failed")
    location_manifest = json.loads((locations / "provenance.json").read_text(encoding="utf-8"))
    for record in location_manifest["files"]:
        source = locations / record["path"]
        if not source.resolve().is_relative_to(locations.resolve()) or not source.is_file():
            raise RuntimeError(f"Bundled location data is missing: {record['path']}")
        if source.stat().st_size != record["size_bytes"] or sha256(source) != record["sha256"]:
            raise RuntimeError(f"Bundled location data does not match its provenance: {record['path']}")
    bridge_lock = json.loads((ROOT / "third_party/usb-nexus/dependency-lock.json").read_text(encoding="utf-8"))
    support = bridge_lock["support_payload"]
    cloudflared = next(item for item in bridge_lock["artifacts"] if item["id"] == "cloudflared")
    bridge_files = {cloudflared["filename"]: cloudflared}
    bridge_files.update({support["root"] + "/" + item["path"]: item for item in support["files"]})
    bridge_root = bundle / "_internal/usb-bridge-runtime"
    actual_bridge = {path.relative_to(bridge_root).as_posix() for path in bridge_root.rglob("*") if path.is_file()}
    if actual_bridge != set(bridge_files):
        raise RuntimeError("USB support payload does not match the exact locked component set")
    for relative, item in bridge_files.items():
        path = bridge_root / relative
        if path.stat().st_size != item["size_bytes"] or sha256(path) != item["sha256"]:
            raise RuntimeError(f"USB support component integrity mismatch: {relative}")
    system = Path(os.environ.get("SystemRoot", r"C:\Windows")) / "System32"
    unresolved, native = [], []
    for path in files:
        if path.suffix.lower() not in {".dll", ".pyd", ".exe"}:
            continue
        if path.is_relative_to(bridge_root):
            # Original support installers may be x86 bootstrappers deploying
            # signed x64 drivers/runtime. They run only through explicit setup,
            # and the service's VC++ prerequisite is included separately.
            native.append({"path": path.relative_to(bundle).as_posix(),
                           "kind": "hash-verified unmodified upstream USB support component"})
            continue
        pe = pefile.PE(str(path), fast_load=True)
        try:
            if pe.FILE_HEADER.Machine != 0x8664:
                raise RuntimeError(f"A bundled native file is not x64: {path.name}")
            pe.parse_data_directories(directories=[pefile.DIRECTORY_ENTRY["IMAGE_DIRECTORY_ENTRY_IMPORT"], pefile.DIRECTORY_ENTRY["IMAGE_DIRECTORY_ENTRY_DELAY_IMPORT"]])
            imports = {entry.dll.decode("ascii").casefold() for field in ("DIRECTORY_ENTRY_IMPORT", "DIRECTORY_ENTRY_DELAY_IMPORT") for entry in getattr(pe, field, [])}
            for dependency in imports:
                if dependency in names or dependency.startswith(("api-ms-win-", "ext-ms-win-")) or (system / dependency).is_file():
                    continue
                unresolved.append({"file": path.relative_to(bundle).as_posix(), "dependency": dependency})
            native.append({"path": path.relative_to(bundle).as_posix(), "imports": sorted(imports)})
        finally:
            pe.close()
    if unresolved:
        raise RuntimeError("Unresolved native dependencies: " + json.dumps(unresolved))
    return {"method": "Static PE import audit for application binaries; unmodified USB support components are checked against pinned sizes/hashes and carry their setup prerequisites. Windows system DLLs/API sets are external. This does not validate OS USB driver binding or hardware compatibility.", "files": native, "unresolved": unresolved}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--prepare-only", action="store_true")
    parser.add_argument("--output-dir", type=Path, default=ROOT / ".test-output/windows-release")
    parser.add_argument("--version", default=DEFAULT_VERSION)
    parser.add_argument("--source-commit", "--source-revision", dest="source_commit", help="Exact 40-character published source commit; otherwise read this checkout's HEAD")
    parser.add_argument("--release-notes", type=Path, help="Optional reviewed multilingual release notes to include")
    options = parser.parse_args(argv)
    if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._-]*", options.version):
        parser.error("Version must be a safe filename component")
    output = options.output_dir.resolve()
    if output == ROOT or output == Path(output.anchor) or any(output.is_relative_to(ROOT / name) for name in ("src", "tools", "assets", ".git")):
        parser.error("Choose a separate generated-artifact directory")
    for derived in (output / "dist", output / "work", output / "prepared", output / "dist" / APP_NAME):
        if not derived.resolve().is_relative_to(output):
            parser.error("Generated-artifact path resolves outside the selected output directory")
    versions = verify_environment()
    output.mkdir(parents=True, exist_ok=True)
    license_info = collect_licenses(output / "prepared/LICENSES")
    write_json(output / "build-preparation.json", {"python": platform.python_version(), "platform": platform.platform(), "dependencies": versions, "license_distribution_count": len(license_info["distributions"]), "built": False})
    if options.prepare_only:
        print(f"Prepared metadata and licenses: {output}; no executable was built.")
        return 0
    source_commit = options.source_commit
    if source_commit is None and (ROOT / ".git").exists():
        source_commit = subprocess.check_output(["git", "-C", str(ROOT), "rev-parse", "HEAD"], text=True).strip()
    if not source_commit or not re.fullmatch(r"[0-9a-fA-F]{40}", source_commit):
        parser.error("Build from a Git checkout or pass --source-commit with the exact published 40-character commit")
    source_commit = source_commit.lower()
    required_sources = ["examples/reference-ui/main.py", "examples/reference-ui/service_panel.py", "examples/reference-ui/firmware_panel.py", "examples/reference-ui/board_panel.py", "src/drone_service/firmware_runtime.py", "assets/gimbal-calibration-firmware/catalog.json", "assets/board-library/manifest.json"]
    for relative in required_sources:
        if not (ROOT / relative).is_file():
            raise RuntimeError(f"Required final application source is not ready: {relative}")
    subprocess.run([sys.executable, str(ROOT / "tools/check_languages.py")], cwd=ROOT, check=True)
    epoch = int(os.environ.get("SOURCE_DATE_EPOCH", SOURCE_EPOCH))
    environment = {**os.environ, "PYTHONHASHSEED": "0", "SOURCE_DATE_EPOCH": str(epoch)}
    subprocess.run([
        sys.executable, "-m", "PyInstaller", str(ROOT / "tools/windows_service.spec"),
        "--distpath", str(output / "dist"), "--workpath", str(output / "work"),
        "--noconfirm", "--clean",
    ], cwd=ROOT, env=environment, check=True)
    bundle = output / "dist" / APP_NAME
    native_audit = verify_bundle(bundle)
    # A portable sibling launcher avoids a second customer EXE or a shortcut
    # whose absolute target points back to the developer's build directory.
    (bundle / "OSDSS Customer Mode.cmd").write_text(
        '@echo off\nstart "" "%~dp0' + APP_NAME + '.exe" --customer\n',
        encoding="ascii", newline="\r\n",
    )
    shutil.copytree(output / "prepared/LICENSES", bundle / "LICENSES", dirs_exist_ok=True)
    sources = source_snapshot(bundle / "application-source.zip", epoch)
    if options.release_notes:
        shutil.copyfile(options.release_notes, bundle / "RELEASE-NOTES.txt")
    records = [{"path": path.relative_to(bundle).as_posix(), "size_bytes": path.stat().st_size, "sha256": sha256(path)} for path in sorted(bundle.rglob("*")) if path.is_file()]
    manifest = {
        "schema_version": 1, "application": APP_NAME, "version": options.version,
        "source_commit": source_commit, "source_repository": "https://github.com/aytacengin/OSDSS",
        "python": platform.python_version(), "platform": "windows-x64", "qt_version": versions["PySide6-Essentials"],
        "dependencies": versions, "layout": "onedir", "entry_point": APP_NAME + ".exe",
        "customer_mode": {"entry_point": APP_NAME + ".exe", "arguments": ["--customer"],
                          "portable_launcher": "OSDSS Customer Mode.cmd", "separate_executable": False},
        "customer_distribution": {"entry_point": "customer.exe", "layout": "onefile",
                                  "download_url": "https://github.com/aytacengin/OSDSS/releases/download/v" + options.version + "/customer.exe"},
        "source_date_epoch": epoch, "native_dependency_audit": native_audit,
        "source_snapshot_files": sources, "files": records,
        "hardware_verified": False, "startup_device_operations": False,
        "startup_device_writes": False,
        "startup_operation": "COM/USB descriptor inventory after required registration; aircraft identification requires explicit connection selection and Connect",
        "required_registration": True,
        "reference_helper_executables_included": False,
        "source_snapshot_scope": "Application Python/UI/build sources and tests; the complete repository also contains documentation and separate reference assets.",
    }
    write_json(bundle / "build-manifest.json", manifest)
    shutil.copyfile(bundle / "build-manifest.json", output / "build-manifest.json")
    archive = output / f"{APP_NAME}-{options.version}-windows-x64.zip"
    deterministic_zip(archive, [(path, APP_NAME + "/" + path.relative_to(bundle).as_posix()) for path in bundle.rglob("*") if path.is_file()], epoch)
    (output / "SHA256SUMS.txt").write_text("\n".join(f"{sha256(path)}  {path.name}" for path in (archive, output / "build-manifest.json")) + "\n", encoding="ascii")
    print(json.dumps({"archive": str(archive), "size_bytes": archive.stat().st_size, "sha256": sha256(archive), "manifest": str(output / "build-manifest.json")}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
