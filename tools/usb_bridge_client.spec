# Single-file customer launcher. The service installer runs only on user action.
import os
from pathlib import Path
from PyInstaller.utils.hooks import collect_submodules

ROOT = Path(SPECPATH).parent
UI = ROOT / "examples/reference-ui"
RUNTIME = Path(os.environ["OSDSS_USB_BRIDGE_RUNTIME"])
datas = [
    (str(UI / "usb_bridge_strings.json"), "reference-ui"),
    (str(ROOT / "third_party/usb-nexus"), "third_party/usb-nexus"),
    (str(ROOT / "LICENSE"), "."),
    (str(RUNTIME / "USB.Nexus_1.1.3_x64-setup.exe"), "usb-bridge-runtime"),
    (str(RUNTIME / "cloudflared.exe"), "usb-bridge-runtime"),
]
hidden = ["usb_bridge_panel"] + collect_submodules("websockets")
a = Analysis(
    [str(ROOT / "apps/usb-bridge-client/main.py")],
    pathex=[str(ROOT / "src"), str(UI)],
    binaries=[], datas=datas, hiddenimports=hidden,
    hookspath=[], runtime_hooks=[],
    excludes=["tkinter", "PyQt5", "PyQt6", "PySide2", "pytest"],
    noarchive=False,
)
pyz = PYZ(a.pure)
exe = EXE(
    pyz, a.scripts, a.binaries, a.datas, [],
    name="customer", debug=False, bootloader_ignore_signals=False,
    strip=False, upx=False, console=False,
    disable_windowed_traceback=False, uac_admin=False,
)
