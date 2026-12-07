# PyInstaller single-file application. Run through tools/build_windows.py.
import os
import sys
from pathlib import Path

from PyInstaller.utils.hooks import collect_data_files, collect_dynamic_libs, collect_submodules

ROOT = Path(SPECPATH).parent
UI = ROOT / "examples" / "reference-ui"
PREPARED = Path(os.environ["OSDSS_MAIN_PREPARED"]).resolve()
sys.path[:0] = [str(ROOT / "src"), str(UI)]

hidden = ["service_panel", "firmware_panel", "board_panel", "battery_panel", "usb_bridge_panel", "hid", "diagnostics_panel", "drone_service.firmware_runtime",
          "serial.tools.list_ports_windows", "Crypto.Cipher.AES", "Crypto.Cipher.DES", "PIL.Image",
          "encodings.gb18030", "encodings.gbk", "_codecs_cn", "_multibytecodec"]
hidden += collect_submodules("drone_service")
hidden += collect_submodules("usb")
hidden += collect_submodules("libusb_package")
hidden += collect_submodules("pypdfium2")
hidden += collect_submodules("pypdfium2_raw")
hidden += collect_submodules("websockets")

datas = collect_data_files("drone_service", includes=["profiles/*.json", "locales/*.json", "reference_catalog.json",
    "location_data/*.json", "location_data/*.txt", "location_data/cities/*.json.gz"])
datas += collect_data_files("pypdfium2") + collect_data_files("pypdfium2_raw")
datas += [
    (str(PREPARED / "build-manifest.json"), "."),
    (str(PREPARED / "application-source.zip"), "."),
    (str(PREPARED / "application-compliance.zip"), "."),
    (str(ROOT / "assets/branding"), "assets/branding"),
    (str(ROOT / "assets/aircraft-images"), "assets/aircraft-images"),
    (str(UI / "strings.json"), "reference-ui"),
    (str(UI / "usb_bridge_strings.json"), "reference-ui"),
    (str(ROOT / "third_party/usb-nexus"), "third_party/usb-nexus"),
    (str(ROOT / "src/drone_service/profiles"), "src/drone_service/profiles"),
    (str(ROOT / "src/drone_service/locales"), "src/drone_service/locales"),
    (str(ROOT / "src/drone_service/reference_catalog.json"), "src/drone_service"),
    (str(ROOT / "assets/gimbal-calibration-firmware/catalog.json"), "assets/gimbal-calibration-firmware"),
    (str(ROOT / "assets/board-library"), "assets/board-library"),
    (str(ROOT / "assets/battery-pinouts"), "assets/battery-pinouts"),
]
# Both roles use this single application. Build-time extraction preserves only
# the original verified service/driver payload; the upstream desktop and NSIS
# interface are not part of the distribution. Setup remains an explicit action.
sys.path.insert(0, str(ROOT / "tools"))
from prepare_usb_bridge import prepare, DEFAULT_OUTPUT
prepared = prepare(DEFAULT_OUTPUT, offline=True)
support_root = prepared["support_payload"]["root"]
datas += [
    (str(DEFAULT_OUTPUT / support_root), "usb-bridge-runtime/" + support_root),
    (str(DEFAULT_OUTPUT / "cloudflared.exe"), "usb-bridge-runtime"),
]
binaries = collect_dynamic_libs("libusb_package") + collect_dynamic_libs("pypdfium2_raw")
binaries += collect_dynamic_libs("Crypto")

a = Analysis(
    [str(UI / "main.py")], pathex=[str(ROOT / "src"), str(UI)],
    binaries=binaries, datas=datas, hiddenimports=sorted(set(hidden)),
    hookspath=[], runtime_hooks=[],
    excludes=["tkinter", "PyQt5", "PyQt6", "PySide2", "Crypto.SelfTest", "pytest"],
    noarchive=False,
)
# PyUSB discovers the optional legacy DLL through the build host's PATH.
# A 32-bit system copy cannot load into this x64 one-file application.
# The pinned native libusb-1.0 backend is bundled and audited independently.
import pefile
def compatible_usb_dll(entry):
    if Path(entry[0]).name.lower() != "libusb0.dll":
        return True
    with pefile.PE(entry[1], fast_load=True) as library:
        return library.FILE_HEADER.Machine == 0x8664

a.binaries = [entry for entry in a.binaries if compatible_usb_dll(entry)]
pyz = PYZ(a.pure)
exe = EXE(
    pyz, a.scripts, a.binaries, a.datas, [], exclude_binaries=False, name="OSDSS-Service-Test",
    debug=False, bootloader_ignore_signals=False, strip=False, upx=False,
    console=False, disable_windowed_traceback=False, uac_admin=False,
    icon=str(ROOT / "assets/branding/osdss.ico"),
)
