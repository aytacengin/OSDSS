"""USB Bridge remains in the main workspace across navigation and language edits."""
import importlib.util
import os
from pathlib import Path
import sys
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
        self.window.select_module("parameters")
        self.app.processEvents()
        self.assertFalse(panel.isVisible())
        self.window.open_usb_bridge()
        self.app.processEvents()
        self.assertIs(self.window.usb_bridge_panel, panel)
        self.assertEqual(panel.code_edit.text(), "example-code-preserved")
        self.window.change_language(list(ui.LANGUAGES).index("ar"))
        self.assertIs(self.window.usb_bridge_panel, panel)
        self.assertEqual(panel.language, "ar")
        self.assertEqual(len(self.window.nav_buttons), 11)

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


if __name__ == "__main__":
    unittest.main()
