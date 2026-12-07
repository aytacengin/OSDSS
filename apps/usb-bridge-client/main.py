"""OSDSS native customer launcher; screenshot/self-check are entirely offline."""
from __future__ import annotations

import argparse
import os
from pathlib import Path
import sys

if getattr(sys, "frozen", False):
    ROOT = Path(sys._MEIPASS)
    UI = ROOT / "reference-ui"
else:
    ROOT = Path(__file__).resolve().parents[2]
    UI = ROOT / "examples/reference-ui"
    sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(UI))

LANGUAGES = {"en": "English", "tr": "Türkçe", "zh": "简体中文", "hi": "हिन्दी", "ar": "العربية",
             "de": "Deutsch", "fr": "Français", "it": "Italiano", "ru": "Русский",
             "sw": "Kiswahili", "th": "ไทย", "zh_tw": "繁體中文"}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--language", choices=LANGUAGES, default="tr")
    parser.add_argument("--role", choices=("customer", "technician"), default="customer")
    parser.add_argument("--self-check", action="store_true")
    parser.add_argument("--screenshot", type=Path)
    parser.add_argument("--preview-step", type=int, choices=(0, 1, 2, 3), default=0)
    args = parser.parse_args()
    offline = bool(args.self_check or args.screenshot)
    if offline:
        os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
    from PySide6.QtCore import QTimer
    from PySide6.QtGui import QFont, QFontDatabase
    from PySide6.QtWidgets import QApplication
    from usb_bridge_panel import STRINGS, UsbBridgeWindow

    app = QApplication.instance() or QApplication(sys.argv[:1])
    if offline and sys.platform == "win32":
        # Qt's offscreen platform does not enumerate Windows font fallbacks.
        # Register installed fonts so screenshots contain actual glyphs.
        fonts = Path(os.environ.get("WINDIR", r"C:\Windows")) / "Fonts"
        for name in ("segoeui.ttf", "segoeuib.ttf", "consola.ttf", "msyh.ttc", "Nirmala.ttf", "Nirmala.ttc", "LeelawUI.ttf"):
            path = fonts / name
            if path.is_file():
                QFontDatabase.addApplicationFont(str(path))
        app.setFont(QFont("Segoe UI", 9))
    window = UsbBridgeWindow(role=args.role, language=args.language, offline=offline)
    if args.screenshot:
        window.setWindowTitle("OSDSS · USB Bridge · DEMO")
        window.panel.show_preview(step=args.preview_step)
    if args.self_check:
        assert set(STRINGS) == set(LANGUAGES)
        assert all(set(value) == set(STRINGS["en"]) for value in STRINGS.values())
        assert window.panel.client is None and not window.panel.timer.isActive()
        if getattr(sys, "frozen", False):
            from drone_service.usb_bridge_runtime import runtime_file
            assert runtime_file("usb_nexus_installer").is_file()
            assert runtime_file("cloudflared").is_file()
        print("USB Bridge offline UI self-check passed (12 languages).")
        return 0
    window.show()
    if args.screenshot:
        def capture():
            args.screenshot.parent.mkdir(parents=True, exist_ok=True)
            success = window.grab().save(str(args.screenshot))
            app.exit(0 if success else 1)
        QTimer.singleShot(250, capture)
    return app.exec()


if __name__ == "__main__":
    raise SystemExit(main())
