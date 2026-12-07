"""Shared Qt/Windows identity for both desktop applications."""
from pathlib import Path
import sys

def configure_application_icon(application, root, *, customer=False):
    from PySide6.QtGui import QIcon
    icon = QIcon(str(Path(root) / "assets/branding/osdss.ico"))
    if icon.isNull():
        raise RuntimeError("The OSDSS application icon is missing")
    application.setWindowIcon(icon)
    if sys.platform == "win32":
        import ctypes
        identity = "OSDSS.Customer" if customer else "OSDSS.Service"
        ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID(identity)
    return icon
