# PyInstaller onedir bundle. Run through tools/build_windows.py.
import sys
from pathlib import Path

from PyInstaller.utils.hooks import collect_data_files, collect_dynamic_libs, collect_submodules

ROOT = Path(SPECPATH).parent
UI = ROOT / "examples" / "reference-ui"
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
# Dependencies are downloaded and hash-verified by the build preparer, never
# retrieved by the running application. Include the same interactive setup on
# the technician side; cloudflared is used only by the customer side.
sys.path.insert(0, str(ROOT / "tools"))
from prepare_usb_bridge import prepare, DEFAULT_OUTPUT
prepare(DEFAULT_OUTPUT, offline=True)
datas += [(str(DEFAULT_OUTPUT / "USB.Nexus_1.1.3_x64-setup.exe"), "usb-bridge-runtime")]
binaries = collect_dynamic_libs("libusb_package") + collect_dynamic_libs("pypdfium2_raw")
binaries += collect_dynamic_libs("Crypto")

a = Analysis(
    [str(UI / "main.py")], pathex=[str(ROOT / "src"), str(UI)],
    binaries=binaries, datas=datas, hiddenimports=sorted(set(hidden)),
    hookspath=[], runtime_hooks=[],
    excludes=["tkinter", "PyQt5", "PyQt6", "PySide2", "Crypto.SelfTest", "pytest"],
    noarchive=False,
)
pyz = PYZ(a.pure)
exe = EXE(
    pyz, a.scripts, [], exclude_binaries=True, name="OSDSS-Service-Test",
    debug=False, bootloader_ignore_signals=False, strip=False, upx=False,
    console=False, disable_windowed_traceback=False, uac_admin=False,
    contents_directory="_internal",
)
coll = COLLECT(exe, a.binaries, a.datas, strip=False, upx=False, name="OSDSS-Service-Test")
