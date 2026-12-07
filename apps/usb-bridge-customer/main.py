"""Standalone customer connection wizard; packaged as a single customer.exe."""
from __future__ import annotations

import argparse
import hashlib
import json
import os
from pathlib import Path
import shutil
import sys

FROZEN = bool(getattr(sys, "frozen", False))
if FROZEN:
    sys._osdss_customer_onefile = True
ROOT = Path(sys._MEIPASS) if FROZEN else Path(__file__).resolve().parents[2]
UI = ROOT / "reference-ui" if FROZEN else ROOT / "examples/reference-ui"
if not FROZEN:
    sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(UI))
LANGUAGES = ("en", "tr", "zh", "hi", "ar", "de", "fr", "it", "ru", "sw", "th", "zh_tw")


def packaged_metadata():
    """Metadata is embedded in onefile extraction, never required beside the EXE."""
    data = json.loads((ROOT / "customer-package.json").read_text(encoding="utf-8"))
    if data.get("application") != "OSDSS-Customer" or data.get("layout") != "onefile":
        raise RuntimeError("Invalid customer package metadata")
    archive = ROOT / "customer-compliance.zip"
    with archive.open("rb") as stream:
        digest = hashlib.file_digest(stream, "sha256").hexdigest()
    if archive.stat().st_size != data["compliance_archive"]["size_bytes"] or digest != data["compliance_archive"]["sha256"]:
        raise RuntimeError("Embedded source and license archive integrity failed")
    return data


def export_compliance(destination):
    packaged_metadata()
    destination = Path(destination)
    destination.parent.mkdir(parents=True, exist_ok=True)
    # Exclusive creation preserves any user file already at the chosen path.
    with (ROOT / "customer-compliance.zip").open("rb") as incoming, destination.open("xb") as outgoing:
        shutil.copyfileobj(incoming, outgoing)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--language", choices=LANGUAGES, default="tr")
    parser.add_argument("--demo", action="store_true", help="Show the wizard without USB or network activity")
    parser.add_argument("--preview-step", type=int, choices=range(4), default=0)
    parser.add_argument("--screenshot", type=Path)
    parser.add_argument("--self-check", type=Path, help="Validate the bundled customer UI and payload without USB or network activity")
    parser.add_argument("--export-compliance", type=Path, help="Export embedded sources and license notices to a new ZIP file")
    parser.add_argument("--install-usb-support", choices=("server", "client"), help=argparse.SUPPRESS)
    parser.add_argument("--support-install-coordinator", choices=("server", "client"), help=argparse.SUPPRESS)
    options = parser.parse_args(argv)
    if options.install_usb_support or options.support_install_coordinator:
        if options.demo or options.screenshot or options.self_check or options.export_compliance:
            parser.error("Support setup cannot be combined with an offline or export action")
        if options.install_usb_support and options.support_install_coordinator:
            parser.error("Choose one support setup entry")
        if options.support_install_coordinator:
            from drone_service.usb_bridge_runtime import run_support_install_coordinator
            return run_support_install_coordinator(options.support_install_coordinator)
        # The elevated bootstrap owns its extraction lifetime and waits for
        # prerequisite/service setup. Import no Qt before this return path.
        from drone_service.usb_bridge_setup import run_support_install
        return run_support_install(options.install_usb_support)
    if options.export_compliance:
        if not FROZEN:
            parser.error("Compliance export is available from the packaged customer.exe")
        export_compliance(options.export_compliance)
        return 0
    if options.self_check:
        os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
    from PySide6.QtCore import QTimer
    from PySide6.QtGui import QFont, QFontDatabase
    from PySide6.QtWidgets import QApplication
    from usb_bridge_panel import UsbBridgeWindow, STRINGS
    app = QApplication(sys.argv[:1])
    from drone_service.ui_branding import configure_application_icon
    configure_application_icon(app, ROOT, customer=True)
    app.setOrganizationName("OSDSS")
    app.setApplicationName("OSDSS-Customer")
    app.setStyle("Fusion")
    app.setFont(QFont("Segoe UI", 10))
    if options.screenshot and sys.platform == "win32" and os.environ.get("QT_QPA_PLATFORM") == "offscreen":
        font_root = Path(os.environ.get("WINDIR", r"C:\Windows")) / "Fonts"
        for name in ("segoeui.ttf", "segoeuib.ttf", "seguisym.ttf", "msyh.ttc", "Nirmala.ttc", "LeelawUI.ttf"):
            if (font_root / name).is_file():
                QFontDatabase.addApplicationFont(str(font_root / name))
    offline = bool(options.demo or options.screenshot or options.self_check)
    window = UsbBridgeWindow(role="customer", language=options.language, offline=offline)
    if options.self_check:
        report = {"ok": False, "mode": "customer", "frozen": FROZEN, "selected_language": options.language,
                  "device_opened": False, "network_used": False, "sidecar_required": False}
        try:
            if window.panel.client is not None or window.panel.timer.isActive():
                raise RuntimeError("Customer self-check started service or network activity")
            for language in LANGUAGES:
                window.panel.set_language(language)
                if set(STRINGS[language]) != set(STRINGS["en"]):
                    raise RuntimeError("Incomplete customer UI translation")
                if "coder: aytacengin" not in window.panel.footer.text():
                    raise RuntimeError("Customer author footer is missing")
            if FROZEN:
                from drone_service.usb_bridge_runtime import runtime_file, verify_support_payload
                runtime_file("cloudflared")
                payload = verify_support_payload()
                metadata = packaged_metadata()
                report.update(source_commit=metadata["source_commit"], version=metadata["version"],
                              embedded_source_and_licenses=True, verified_support_files=len(payload),
                              layout=metadata["layout"])
            report.update(ok=True, ui_languages=len(LANGUAGES), application_icon=not app.windowIcon().isNull())
        except Exception as error:
            report["error"] = f"{type(error).__name__}: {error}"
        options.self_check.parent.mkdir(parents=True, exist_ok=True)
        options.self_check.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
        return 0 if report["ok"] else 1
    if offline:
        window.panel.show_preview(step=options.preview_step)
    window.show()
    if options.screenshot:
        def capture():
            options.screenshot.parent.mkdir(parents=True, exist_ok=True)
            app.exit(0 if window.grab().save(str(options.screenshot)) else 1)
        QTimer.singleShot(250, capture)
    return app.exec()


if __name__ == "__main__":
    raise SystemExit(main())
