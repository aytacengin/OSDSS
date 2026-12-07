# Single-file customer wizard; build through build_usb_bridge_customer.py.
import os
import sys
from pathlib import Path

ROOT = Path(SPECPATH).parent
UI = ROOT / "examples/reference-ui"
PREPARED = Path(os.environ["OSDSS_CUSTOMER_PREPARED"]).resolve()
sys.path[:0] = [str(ROOT / "src"), str(UI), str(ROOT / "tools")]
from prepare_usb_bridge import prepare, DEFAULT_OUTPUT
prepared = prepare(DEFAULT_OUTPUT, offline=True)
support_root = prepared["support_payload"]["root"]
datas = [
    (str(ROOT / "assets/branding"), "assets/branding"),
    (str(UI / "usb_bridge_strings.json"), "reference-ui"),
    (str(ROOT / "third_party/usb-nexus"), "third_party/usb-nexus"),
    (str(DEFAULT_OUTPUT / support_root), "usb-bridge-runtime/" + support_root),
    (str(DEFAULT_OUTPUT / "cloudflared.exe"), "usb-bridge-runtime"),
    (str(PREPARED / "customer-package.json"), "."),
    (str(PREPARED / "customer-compliance.zip"), "."),
]
a = Analysis(
    [str(ROOT / "apps/usb-bridge-customer/main.py")],
    pathex=[str(ROOT / "src"), str(UI)], binaries=[], datas=datas,
    hiddenimports=["usb_bridge_panel", "websockets.asyncio.client", "websockets.asyncio.server"],
    hookspath=[], runtime_hooks=[],
    excludes=["tkinter", "PyQt5", "PyQt6", "PySide2", "pytest", "numpy", "PIL", "Crypto",
              "pypdfium2", "pypdfium2_raw", "serial", "hid", "usb", "libusb_package",
              "board_panel", "battery_panel", "service_panel", "firmware_panel", "diagnostics_panel"],
    noarchive=False,
)
pyz = PYZ(a.pure)
exe = EXE(
    pyz, a.scripts, a.binaries, a.datas, [], name="customer", exclude_binaries=False,
    debug=False, bootloader_ignore_signals=False, strip=False, upx=False,
    console=False, disable_windowed_traceback=False, uac_admin=False,
    icon=str(ROOT / "assets/branding/osdss.ico"),
)
