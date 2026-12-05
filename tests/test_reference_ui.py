"""Reference-window behaviour with real profile data and offscreen Qt widgets."""
from collections import Counter
import copy
import importlib.util
import json
import os
from pathlib import Path
import subprocess
import sys
import textwrap
import unittest
from unittest.mock import patch

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

ROOT = Path(__file__).resolve().parents[1]
EXAMPLE = ROOT / "examples" / "reference-ui"
PROFILE_DIR = ROOT / "src" / "drone_service" / "profiles"
LOCALE_DIR = ROOT / "src" / "drone_service" / "locales"
MODEL_IDS = ("mini-3-pro", "mini-4-pro", "mavic-air-2", "air-2s")
AUTHOR_URL = "https://github.com/aytacengin/OSDSS"
HAS_QT = importlib.util.find_spec("PySide6") is not None


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


if HAS_QT:
    from PySide6.QtCore import QCoreApplication, QEvent, Qt
    from PySide6.QtGui import QTextDocument
    from PySide6.QtWidgets import QApplication, QDialog, QLabel, QPushButton

    spec = importlib.util.spec_from_file_location("osdss_reference_ui_test", EXAMPLE / "main.py")
    reference_ui = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(reference_ui)


class ReferenceUIDataTests(unittest.TestCase):
    def test_all_twelve_catalog_languages_have_complete_ui_captions(self):
        strings = read_json(EXAMPLE / "strings.json")
        languages = {path.stem for path in LOCALE_DIR.glob("*.json")}
        self.assertEqual(len(languages), 12)
        self.assertEqual(set(strings), languages)
        required = {"boards_short", "preview_note", "preview_detail", "unavailable"}
        for model_id in MODEL_IDS:
            for operations in read_json(PROFILE_DIR / f"{model_id}.json")["modules"].values():
                required.update("operation_inspect" if name == "inspect" else name for name in operations)
                required.update(data["status"] for data in operations.values())
        for language, captions in strings.items():
            with self.subTest(language=language):
                self.assertEqual(set(captions), set(strings["en"]))
                self.assertTrue(required <= captions.keys(), sorted(required - captions.keys()))
                self.assertTrue(all(isinstance(value, str) and value.strip() for value in captions.values()))


@unittest.skipUnless(HAS_QT, "Install the optional board-ui dependencies")
class ReferenceUIWidgetTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app = QApplication.instance() or QApplication([])

    def setUp(self):
        self.window = reference_ui.ReferenceWindow("en", demo_only=True)
        self.window.show()
        self.flush_events()

    def tearDown(self):
        self.window.close()
        self.window.deleteLater()
        self.flush_events()

    def flush_events(self):
        self.app.processEvents()
        QCoreApplication.sendPostedEvents(None, QEvent.Type.DeferredDelete)
        self.app.processEvents()

    def labels(self, parent=None):
        parent = self.window.centralWidget() if parent is None else parent
        return [item.text() for item in parent.findChildren(QLabel)]

    def assert_author_link(self, parent):
        links = parent.findChildren(QLabel, "authorLink")
        self.assertEqual(len(links), 1)
        link = links[0]
        self.assertEqual(link.textFormat(), Qt.TextFormat.RichText)
        self.assertTrue(link.openExternalLinks())
        self.assertIn(f'href="{AUTHOR_URL}"', link.text())
        plain = QTextDocument()
        plain.setHtml(link.text())
        self.assertEqual(plain.toPlainText(), "coder: aytacengin")

    def assert_profile_operations(self, profile, module_id):
        operations = profile["modules"][module_id]
        self.assertEqual(len(self.window.operation_buttons), len(operations))
        captions = self.labels()
        for operation_id in operations:
            self.assertIn(operation_id, captions)
            caption_key = "operation_inspect" if operation_id == "inspect" else operation_id
            self.assertIn(self.window.words[caption_key], captions)
        rendered = Counter(item.text() for item in self.window.centralWidget().findChildren(QLabel, "status"))
        expected = Counter(self.window.words[data["status"]] for data in operations.values())
        self.assertEqual(rendered, expected)

    def test_model_picker_uses_real_profile_states_and_resets_demo(self):
        self.assertEqual(self.window.model_picker.count(), 4)
        self.assertEqual(tuple(self.window.model_picker.itemData(i) for i in range(4)), MODEL_IDS)
        # End with the initial profile too, so every selection is a real change.
        for model_id in MODEL_IDS[1:] + MODEL_IDS[:1]:
            with self.subTest(model_id=model_id):
                self.window.toggle_demo()
                self.assertTrue(self.window.demo)
                self.window.model_picker.setCurrentIndex(self.window.model_picker.findData(model_id))
                self.flush_events()
                profile = read_json(PROFILE_DIR / f"{model_id}.json")
                self.assertEqual(self.window.profile_data, profile)
                self.assertEqual(self.window.model_id, model_id)
                self.assertFalse(self.window.demo)
                self.assertIn(profile["name"], self.labels())
                self.assertIn(profile["model_code"], self.labels())
                self.assertIn(str(len(profile["modules"])), self.labels())
                self.assert_profile_operations(profile, "gimbal_calibration")

    def test_twelve_language_switches_preserve_selection_and_arabic_direction(self):
        self.window.model_picker.setCurrentIndex(self.window.model_picker.findData("air-2s"))
        self.window.nav_buttons["board_schematics"].click()
        self.window.toggle_demo()
        self.assertEqual(set(reference_ui.LANGUAGES), {path.stem for path in LOCALE_DIR.glob("*.json")})
        self.assertEqual(self.window.language_picker.count(), 12)
        for language in reference_ui.LANGUAGES:
            with self.subTest(language=language):
                self.window.language_picker.setCurrentIndex(self.window.language_picker.findData(language))
                self.flush_events()
                self.assertEqual(self.window.language, language)
                self.assertEqual(self.window.model_id, "air-2s")
                self.assertEqual(self.window.model_picker.currentData(), "air-2s")
                self.assertEqual(self.window.module_id, "board_schematics")
                self.assertTrue(self.window.demo)
                self.assertEqual([key for key, button in self.window.nav_buttons.items() if button.isChecked()], ["board_schematics"])
                direction = Qt.LayoutDirection.RightToLeft if language == "ar" else Qt.LayoutDirection.LeftToRight
                self.assertEqual(self.window.centralWidget().layoutDirection(), direction)
                self.assertIn(self.window.catalog["modules"]["board_schematics"], self.labels())
                self.assertEqual(self.window.nav_buttons["board_schematics"].text(), self.window.words["boards_short"])
                self.assert_profile_operations(self.window.profile_data, "board_schematics")

    def test_all_menus_show_profile_operations_and_open_the_selected_details(self):
        self.assertEqual(len(self.window.nav_buttons), 11)
        self.assertEqual(set(self.window.nav_buttons), set(self.window.profile_data["modules"]))
        captured = []

        def inspect_dialog(dialog):
            captured.append({
                "labels": self.labels(dialog),
                "title": dialog.windowTitle(),
                "direction": dialog.layoutDirection(),
                "dialog": dialog,
            })
            close = next(button for button in dialog.findChildren(QPushButton) if button.text() == self.window.words["return_workspace"])
            close.click()
            captured[-1]["result"] = dialog.result()
            return dialog.result()

        for module_id in reference_ui.MODULE_IDS:
            with self.subTest(module_id=module_id):
                self.window.nav_buttons[module_id].click()
                self.flush_events()
                self.assertEqual(self.window.module_id, module_id)
                self.assertEqual([key for key, button in self.window.nav_buttons.items() if button.isChecked()], [module_id])
                self.assert_profile_operations(self.window.profile_data, module_id)
                operation_id = list(self.window.profile_data["modules"][module_id])[-1]
                before = len(captured)
                with patch.object(QDialog, "exec", inspect_dialog):
                    self.window.operation_buttons[-1].click()
                self.assertEqual(len(captured), before + 1)
                details = captured[-1]
                self.assert_author_link(details["dialog"])
                self.assertEqual(details["title"], self.window.words["details"])
                self.assertEqual(details["direction"], self.window.centralWidget().layoutDirection())
                self.assertEqual(details["result"], QDialog.DialogCode.Accepted)
                self.assertIn(f"WM162 / {module_id}.{operation_id}", details["labels"])
                status = self.window.profile_data["modules"][module_id][operation_id]["status"]
                self.assertIn(self.window.words["implementation"] + ": " + self.window.words[status], details["labels"])
                self.assertIn(self.window.words["preview_detail"], details["labels"])
                self.assertEqual(self.window.events[-1][1:], ("detail_opened", operation_id))

    def test_demo_toggle_changes_presentation_without_inventing_live_state(self):
        profile = copy.deepcopy(self.window.profile_data)
        for enabled in (True, False):
            self.window.centralWidget().findChild(QPushButton, "primary").click()
            self.flush_events()
            self.assertEqual(self.window.demo, enabled)
            self.assertEqual(self.window.profile_data, profile)
            captions = self.labels()
            self.assertIn("●  " + self.window.words["demo_connected" if enabled else "disconnected"], captions)
            self.assertIn(self.window.words["demo_hint" if enabled else "connection_hint"], captions)
            self.assertEqual(captions.count(self.window.words["unavailable"]), 2)
            self.assertEqual(captions.count("—"), 3)
            self.assertIn(self.window.words["angle_note"], captions)
            self.assert_profile_operations(profile, self.window.module_id)

    def test_author_link_survives_all_window_rebuild_routes(self):
        self.assert_author_link(self.window.centralWidget())
        changes = (
            lambda: self.window.nav_buttons["parameters"].click(),
            lambda: self.window.model_picker.setCurrentIndex(1),
            lambda: self.window.language_picker.setCurrentIndex(self.window.language_picker.findData("ar")),
            self.window.toggle_demo,
            self.window.build,
        )
        for change in changes:
            change()
            self.flush_events()
            self.assert_author_link(self.window.centralWidget())

    def test_unknown_language_is_rejected_with_a_clear_error(self):
        with self.assertRaisesRegex(ValueError, "[Ll]anguage"):
            reference_ui.ReferenceWindow("not-a-language")

    def test_invalid_picker_indices_leave_existing_selection_intact(self):
        state = (self.window.language, self.window.model_id, self.window.module_id)
        root = self.window.centralWidget()
        self.window.change_language(-1)
        self.window.change_model(-1)
        self.assertEqual((self.window.language, self.window.model_id, self.window.module_id), state)
        self.assertIs(self.window.centralWidget(), root)

    def use_live_window(self, language="en"):
        replacement = reference_ui.ReferenceWindow(language)
        self.window.close()
        self.window.deleteLater()
        self.flush_events()
        self.window = replacement
        self.window.show()
        self.flush_events()

    def test_live_default_top_button_opens_explicit_service_controls(self):
        opened = []

        def fake_dialog(profile_id, action, words, parent):
            opened.append((profile_id, action, words, parent))
            return QDialog(parent)

        with patch("service_panel.ServiceDialog", fake_dialog), patch.object(QDialog, "exec", lambda dialog: 0):
            self.use_live_window()
            self.assertEqual(opened, [], "Starting the interface must not open device controls or query devices")
            self.assertFalse(self.window.demo_only)
            self.assertFalse(self.window.demo)
            primary = self.window.centralWidget().findChild(QPushButton, "primary")
            self.assertEqual(primary.text(), self.window.words["service_title"])
            primary.click()
            self.assertEqual(opened[-1][:2], ("mini-3-pro", "info"))
            self.assertIs(opened[-1][2], self.window.words)
            self.assertIs(opened[-1][3], self.window)
            self.assertFalse(self.window.demo)
            for language in reference_ui.LANGUAGES:
                self.window.language_picker.setCurrentIndex(self.window.language_picker.findData(language))
                self.flush_events()
                self.assertIn("●  " + self.window.words["live_note"], self.labels())
                self.assertNotIn("●  " + self.window.words["preview_note"], self.labels())

    def test_live_profile_operations_route_only_implemented_actions(self):
        opened = []

        def fake_dialog(profile_id, action, words, parent):
            opened.append((profile_id, action))
            return QDialog(parent)

        with patch("service_panel.ServiceDialog", fake_dialog), patch.object(QDialog, "exec", lambda dialog: 0):
            self.use_live_window()
            for model_id in MODEL_IDS:
                with self.subTest(model_id=model_id):
                    self.window.model_picker.setCurrentIndex(self.window.model_picker.findData(model_id))
                    self.window.select_module("parameters")
                    for operation_id in ("read", "write"):
                        index = list(self.window.profile_data["modules"]["parameters"]).index(operation_id)
                        button = self.window.operation_buttons[index]
                        self.assertEqual(button.text(), self.window.words["service_open"])
                        button.click()
                        self.assertEqual(opened[-1], (model_id, "parameters-" + operation_id))
                    self.window.select_module("gimbal_calibration")
                    index = list(self.window.profile_data["modules"]["gimbal_calibration"]).index("center")
                    if model_id == "mini-3-pro":
                        self.window.operation_buttons[index].click()
                        self.assertEqual(opened[-1], (model_id, "gimbal-center"))
                    else:
                        before = len(opened)
                        with patch.object(self.window, "show_details") as details:
                            self.window.operation_buttons[index].click()
                        details.assert_called_once_with("center")
                        self.assertEqual(len(opened), before)

    def test_live_pcb_actions_embed_native_widget_with_explicit_language_scope(self):
        from drone_service.board_widget import BoardWidget
        opened = []

        def inspect_board_dialog(dialog):
            widget = dialog.findChild(BoardWidget)
            opened.append((dialog, widget))
            return 0

        self.use_live_window("fr")
        self.window.select_module("board_schematics")
        with patch.object(reference_ui.QFileDialog, "getOpenFileName", return_value=("selected-board.pcb", "PCB (*.pcb)")), \
                patch.object(BoardWidget, "load_file") as load, \
                patch.object(QDialog, "exec", inspect_board_dialog):
            for operation in ("read_document", "search_components"):
                index = list(self.window.profile_data["modules"]["board_schematics"]).index(operation)
                self.window.operation_buttons[index].click()
                dialog, widget = opened[-1]
                self.assertIsNotNone(widget)
                self.assertEqual(widget.words[0], "Search component or net")
                self.assertIn(self.window.words["board_controls_note"], self.labels(dialog))
                self.assert_author_link(dialog)
                load.assert_called_with("selected-board.pcb")
        self.assertEqual(len(opened), 2)

    def test_pcb_cancel_and_load_failure_do_not_open_an_empty_view(self):
        from drone_service.board_widget import BoardWidget
        self.use_live_window()
        with patch.object(reference_ui.QFileDialog, "getOpenFileName", return_value=("", "")), \
                patch.object(BoardWidget, "load_file") as load:
            self.window.open_board()
            load.assert_not_called()
        with patch.object(reference_ui.QFileDialog, "getOpenFileName", return_value=("bad.pcb", "PCB (*.pcb)")), \
                patch.object(BoardWidget, "load_file", side_effect=ValueError("Invalid board data")), \
                patch.object(reference_ui.QMessageBox, "warning") as warning, \
                patch.object(QDialog, "exec") as show:
            self.window.open_board()
            show.assert_not_called()
            self.assertIn("Invalid board data", warning.call_args.args[2])

    def test_ui_actions_work_in_a_fresh_process_with_transport_imports_blocked(self):
        script = textwrap.dedent("""
            import importlib.abc
            import importlib.util
            import sys

            blocked = (
                "serial", "usb", "libusb_package",
                "drone_service.live_transport", "drone_service.transport_backends",
                "drone_service.controller_relay", "drone_service.device_session",
                "drone_service.service_cli", "drone_service.camera_service",
                "drone_service.parameter_service", "drone_service.gimbal_service",
                "drone_service.advanced_gimbal_service",
            )

            class DenyDeviceImports(importlib.abc.MetaPathFinder):
                def find_spec(self, fullname, path=None, target=None):
                    if any(fullname == name or fullname.startswith(name + ".") for name in blocked):
                        raise AssertionError("Preview attempted device import: " + fullname)

            sys.meta_path.insert(0, DenyDeviceImports())
            spec = importlib.util.spec_from_file_location("reference_ui_isolated", sys.argv[1])
            module = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(module)
            app = module.QApplication([])
            window = module.ReferenceWindow("en", demo_only=True)
            window.toggle_demo()
            window.change_model(1)
            for module_id in module.MODULE_IDS:
                window.select_module(module_id)
            for language in module.LANGUAGES:
                window.change_language(window.language_picker.findData(language))
            module.QDialog.exec = lambda dialog: 0
            window.show_details(next(iter(window.profile_data["modules"][window.module_id])))
            assert not any(name == prefix or name.startswith(prefix + ".") for name in sys.modules for prefix in blocked)
            window.close()
        """)
        result = subprocess.run(
            [sys.executable, "-c", script, str(EXAMPLE / "main.py")],
            cwd=ROOT, env={**os.environ, "QT_QPA_PLATFORM": "offscreen"},
            capture_output=True, text=True, timeout=60,
        )
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
