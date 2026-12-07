"""USB Bridge remains in the main workspace across navigation and language edits."""
import importlib.util
import os
from pathlib import Path
import sys
import json
import subprocess
import tempfile
import unittest
from unittest.mock import Mock, patch

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
ROOT = Path(__file__).resolve().parents[1]
HAS_QT = importlib.util.find_spec("PySide6") is not None
if HAS_QT:
    from PySide6.QtCore import QCoreApplication, QEvent
    from PySide6.QtWidgets import QApplication, QMessageBox
    spec = importlib.util.spec_from_file_location("osdss_bridge_main_test", ROOT / "examples/reference-ui/main.py")
    ui = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(ui)


@unittest.skipUnless(HAS_QT, "Install the board-ui/bridge extra")
class EmbeddedBridgeTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app = QApplication.instance() or QApplication([])

    def setUp(self):
        self.window = ui.ReferenceWindow("tr", demo_only=True, auto_detect=False)
        self.window.show()

    def tearDown(self):
        if self.window.usb_bridge_panel:
            self.window.usb_bridge_panel.active = False
        self.window.close()
        self.window.deleteLater()
        self.app.processEvents()
        QCoreApplication.sendPostedEvents(None, QEvent.Type.DeferredDelete)

    def test_embedded_session_survives_navigation_and_language_change(self):
        self.window.open_usb_bridge()
        self.app.processEvents()
        panel = self.window.usb_bridge_panel
        self.assertTrue(panel.isVisible())
        self.assertFalse(panel.isWindow())
        self.assertIsNone(panel.client)  # Offline previews never discover USB.
        panel.code_edit.setText("example-code-preserved")
        original_set_parent = panel.setParent
        reparented_states = []
        def track_parent(parent):
            self.assertFalse(panel.isVisible(), "Hide the embedded panel before changing its parent")
            original_set_parent(parent)
            reparented_states.append((parent, panel.isWindow(), panel.window()))
        with patch.object(panel, "setParent", side_effect=track_parent):
            self.window.select_module("parameters")
        self.app.processEvents()
        self.assertFalse(panel.isVisible())
        self.assertTrue(reparented_states)
        self.assertTrue(all(parent is not None and not top_level and owner is self.window
                            for parent, top_level, owner in reparented_states))
        self.window.open_usb_bridge()
        self.app.processEvents()
        self.assertIs(self.window.usb_bridge_panel, panel)
        self.assertEqual(panel.code_edit.text(), "example-code-preserved")
        with patch.object(panel, "setParent", side_effect=track_parent):
            self.window.change_language(list(ui.LANGUAGES).index("ar"))
        self.assertIs(self.window.usb_bridge_panel, panel)
        self.assertEqual(panel.language, "ar")
        self.assertFalse(panel.isWindow())
        self.assertTrue(all(parent is not None and not top_level and owner is self.window
                            for parent, top_level, owner in reparented_states))
        self.assertEqual(len(self.window.nav_buttons), 10)

    def test_declining_shutdown_keeps_application_usable(self):
        self.window.open_usb_bridge()
        panel = self.window.usb_bridge_panel
        panel.active = True
        with patch.object(QMessageBox, "question", return_value=QMessageBox.StandardButton.No):
            self.window.close()
        self.assertFalse(self.window._closing)
        self.assertTrue(self.window.isVisible())
        self.assertTrue(panel.active)

    def test_journal_contains_action_outcome_not_connection_codes(self):
        self.window.journal = Mock()
        self.window.record_bridge_action("usb_bridge_attach", "connecting")
        self.window.journal.record.assert_called_once_with(
            "usb_bridge_activity", operation="usb_bridge_attach", status="info",
            summary={"stage": "usb_bridge_attach", "status": "connecting"})
        self.window.journal = None

    def test_customer_mode_opens_same_program_with_selected_language(self):
        self.window.language = "tr"
        with patch.object(ui.subprocess, "Popen") as launch:
            self.window.open_customer_mode()
        arguments = launch.call_args.args[0]
        self.assertEqual(arguments[0], sys.executable)
        self.assertIn(str(ROOT / "examples/reference-ui/main.py"), arguments)
        self.assertIn("--customer", arguments)
        self.assertIn("--demo", arguments)
        self.assertFalse(launch.call_args.kwargs["shell"])
        self.assertFalse(any("customer.exe" in value for value in arguments))


@unittest.skipUnless(HAS_QT, "Install the board-ui/bridge extra")
class MainCustomerEntryTests(unittest.TestCase):
    def test_main_executable_customer_entry_has_offline_self_check(self):
        with tempfile.TemporaryDirectory(prefix="osdss-main-customer-") as temporary:
            output = Path(temporary) / "result.json"
            result = subprocess.run([sys.executable, str(ROOT / "examples/reference-ui/main.py"),
                                     "--customer", "--self-check", str(output), "--language", "ar"],
                                    capture_output=True, text=True, timeout=30,
                                    env={**os.environ, "QT_QPA_PLATFORM": "offscreen"})
            self.assertEqual(result.returncode, 0, result.stderr[-2000:])
            report = json.loads(output.read_text(encoding="utf-8"))
            self.assertTrue(report["ok"])
            self.assertEqual(report["mode"], "customer")
            self.assertEqual(report["ui_languages"], 12)
            self.assertFalse(report["network_used"])
            self.assertFalse(report["device_opened"])


if __name__ == "__main__":
    unittest.main()
