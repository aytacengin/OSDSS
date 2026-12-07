"""Reference-window behaviour with real profile data and offscreen Qt widgets."""
import copy
import importlib.util
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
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
        required = {"boards_short", "preview_note", "preview_detail", "unavailable",
                    "brand_full_name",
                    "registration_card_title", "registration_card_on", "registration_card_off",
                    "registration_card_unavailable", "registration_card_unnamed",
                    "registration_card_no_location", "registration_card_edit"}
        for model_id in MODEL_IDS:
            for operations in read_json(PROFILE_DIR / f"{model_id}.json")["modules"].values():
                required.update("operation_inspect" if name == "inspect" else name for name in operations)
                required.update(data["status"] for data in operations.values())
        for language, captions in strings.items():
            with self.subTest(language=language):
                self.assertEqual(set(captions), set(strings["en"]))
                self.assertTrue(required <= captions.keys(), sorted(required - captions.keys()))
                self.assertTrue(all(isinstance(value, str) and value.strip() for value in captions.values()))
                self.assertEqual(captions["brand_full_name"], "Open Source Drone Service Software")


@unittest.skipUnless(HAS_QT, "Install the optional board-ui dependencies")
class ReferenceUIWidgetTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app = QApplication.instance() or QApplication([])

    def setUp(self):
        from drone_service.diagnostics import Journal
        from drone_service.installation_registration import Registration
        self.enterContext(patch.object(Registration, 'send', return_value={'accepted': True}))
        self.enterContext(patch.object(Journal, 'send_pending', return_value=0))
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
        parent = self.window if parent is None else parent
        return [item.text() for item in parent.findChildren(QLabel)]

    def test_frozen_customer_window_has_independent_extraction(self):
        original = dict(os.environ)
        with patch.object(reference_ui.sys, 'frozen', True, create=True), \
             patch.object(reference_ui.subprocess, 'Popen') as launch:
            self.window.open_customer_mode()
        arguments, options = launch.call_args
        self.assertEqual(arguments[0][0], sys.executable)
        self.assertIn('--customer', arguments[0])
        self.assertEqual(options['env']['PYINSTALLER_RESET_ENVIRONMENT'], '1')
        self.assertEqual(options['cwd'], str(Path(sys.executable).parent))
        self.assertEqual(dict(os.environ), original)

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
            if operation_id == "calibrate" and module_id in ("gimbal_calibration", "advanced_gimbal_calibration"):
                key = "service_gimbal_classic" if module_id == "gimbal_calibration" else "service_advanced_gimbal"
                button = self.window.operation_buttons[0]
                self.assertEqual(button.objectName(), "calibrationCard")
                self.assertEqual(button.text(), self.window.words[key])
                continue
            self.assertIn(operation_id, captions)
            caption_key = "operation_inspect" if operation_id == "inspect" else operation_id
            self.assertIn(self.window.words[caption_key], captions)
        self.assertEqual(self.window.centralWidget().findChildren(QLabel, "status"), [])

    def test_model_picker_uses_real_profile_states_and_resets_demo(self):
        picker = self.window.model_picker
        self.assertEqual({picker.itemData(i) for i in range(picker.count())},
                         {path.stem for path in PROFILE_DIR.glob("*.json")})
        for model_id in ("spark", "mavic-pro", "mini-5-pro", "mini-3-pro"):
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
                self.assertNotIn(self.window.words["module_count"], self.labels())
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
        self.assertEqual(len(self.window.nav_buttons), 9)
        self.assertIn("gimbal_errors", self.window.profile_data["modules"])
        self.assertEqual(set(self.window.nav_buttons), set(self.window.profile_data["modules"]) - {"gimbal_errors", "device_modes"})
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

        for module_id in tuple(self.window.nav_buttons):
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
            self.assertEqual(captions.count(self.window.words["unavailable"]), 3)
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

    def use_live_window(self, language="en", *, detected=True):
        replacement = reference_ui.ReferenceWindow(language, auto_detect=False)
        self.window.close()
        self.window.deleteLater()
        self.flush_events()
        self.window = replacement
        if detected:
            self.apply_detected_model("mini-3-pro")
        self.window.show()
        self.flush_events()

    def apply_detected_model(self, model_id):
        from drone_service.transport import Endpoint
        profile = read_json(PROFILE_DIR / f"{model_id}.json")
        self.window.apply_detection({"status": "detected", "profile_id": model_id,
                                     "model_code": profile["model_code"],
                                     "endpoint": Endpoint("serial", "TEST-COM", "serial-location:synthetic"),
                                     "baudrate": 115200, "errors": []})
        self.flush_events()

    def test_connected_photo_and_advanced_menu_follow_model_changes(self):
        self.use_live_window(detected=False)
        for model, supported in (("spark", False), ("mini-4-pro", True), ("matrice-4t", True), ("mini-3-pro", False)):
            with self.subTest(model=model):
                self.apply_detected_model(model)
                drawing = self.window.centralWidget().findChild(reference_ui.AircraftDrawing)
                self.assertIsNotNone(drawing)
                self.assertFalse(drawing.photo.isNull())
                self.assertTrue(drawing.has_profile)
                self.assertLessEqual(drawing.width(), 144)
                self.assertLessEqual(drawing.height(), 80)
                self.assertEqual(self.window.nav_buttons["advanced_gimbal_calibration"].isEnabled(), supported)
                self.assertEqual(self.window.nav_buttons["gimbal_calibration"].isEnabled(), not supported)
                self.assertEqual("40021" in self.labels(), model != "spark")
                self.assertEqual("40011" in self.labels(), model != "spark" and not supported)
                self.assertNotIn(self.window.text("module_count"), self.labels())
                self.assertEqual("10016 / 10017" in self.labels(), model in {"mini-4-pro","mini-3-pro"})
                self.assertNotIn("center", self.labels())
                self.window.select_module("advanced_gimbal_calibration")
                self.assertEqual(self.window.module_id == "advanced_gimbal_calibration", supported)
        self.assertEqual(self.window.module_id, "gimbal_calibration")

    def use_registration_window(self, *, language='en', consented=True, computer_name='SERVICE-TEST-PC',
                                country='TR', city='Istanbul', prompted=True):
        from drone_service.diagnostics import Journal
        from drone_service.installation_registration import Registration, REQUIRED_NOTICE_VERSION
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        journal = Journal(folder.name, language=language)
        registration = Registration(folder.name)
        if prompted:
            registration.save(consented, computer_name, country, city,
                              notice_version=REQUIRED_NOTICE_VERSION if consented else 0)
        self.window.close()
        self.window.deleteLater()
        self.flush_events()
        self.window = reference_ui.ReferenceWindow(language, auto_detect=False, journal=journal, registration=registration)
        self.window.resize(1100, 700)
        self.window.show()
        self.flush_events()
        return registration, journal

    def test_demo_registration_card_has_no_invented_user_and_cannot_edit(self):
        self.assertEqual(self.window.registration_name.text(), self.window.words['registration_card_unavailable'])
        self.assertFalse(self.window.registration_edit.isEnabled())
        self.assertTrue(self.window.registration_location.isHidden())
        self.assertTrue(self.window.registration_sharing.isHidden())
        with patch('diagnostics_panel.RegistrationDialog') as dialog:
            self.window.edit_registration()
            dialog.assert_not_called()
        self.assert_author_link(self.window.centralWidget())

    def test_registration_card_localizes_captions_and_country_in_all_twelve_languages(self):
        from drone_service.locations import LocationCatalog
        registration, journal = self.use_registration_window()
        journal.last_share_error = 'Synthetic offline response'
        before = registration.path.read_bytes()
        country = LocationCatalog().country('TR')
        with patch.object(registration, 'send') as send, patch.object(journal, 'send_pending') as logs:
            for language in reference_ui.LANGUAGES:
                with self.subTest(language=language):
                    self.window.language_picker.setCurrentIndex(self.window.language_picker.findData(language))
                    self.flush_events()
                    self.window.refresh_registration_card()
                    words = self.window.words
                    self.assertEqual(self.window.registration_title.text(), words['registration_card_title'])
                    self.assertEqual(self.window.registration_name.text(), 'SERVICE-TEST-PC')
                    self.assertEqual(self.window.registration_location.text(), country.display_name(language) + ' · Istanbul')
                    self.assertEqual(self.window.registration_sharing.text(), words['registration_card_on'])
                    self.assertEqual(self.window.registration_edit.text(), words['registration_card_edit'])
                    sidebar = self.window.registration_card.parentWidget()
                    self.assertTrue(sidebar.rect().contains(self.window.registration_card.geometry()))
                    self.assert_author_link(self.window.centralWidget())
            send.assert_not_called()
            logs.assert_not_called()
        self.assertEqual(registration.path.read_bytes(), before)

    def test_registration_edit_opens_after_prompted_and_refreshes_without_rebuilding_workspace(self):
        registration, journal = self.use_registration_window()
        self.assertTrue(registration.prompted)
        root = self.window.centralWidget()
        opened = []
        def edit(dialog):
            from diagnostics_panel import RegistrationDialog
            self.assertIsInstance(dialog, RegistrationDialog)
            opened.append(dialog)
            dialog.name.setText('UPDATED-TEST-PC')
            self.assertTrue(dialog.save())
            return dialog.result()
        with patch.object(self.window, 'build', side_effect=AssertionError('Do not rebuild service workspace')), \
             patch.object(QDialog, 'exec', edit), patch.object(self.window.uploader, 'send'):
            self.window.registration_edit.click()
            self.flush_events()
        self.assertEqual(len(opened), 1)
        self.assertIs(self.window.centralWidget(), root)
        self.assertEqual(self.window.registration_name.text(), 'UPDATED-TEST-PC')
        self.assertEqual(self.window.registration_sharing.text(), self.window.words['registration_card_on'])
        self.assertEqual(journal.installation_id, registration.installation_id)
        with patch('diagnostics_panel.RegistrationDialog') as constructor:
            self.window.first_registration()
            constructor.assert_not_called()

    def test_nested_diagnostics_registration_edit_refreshes_card_before_diagnostics_closes(self):
        from diagnostics_panel import DiagnosticsDialog, RegistrationDialog
        self.use_registration_window()
        root = self.window.centralWidget()
        def edit(dialog):
            if isinstance(dialog, RegistrationDialog):
                dialog.name.setText('NESTED-EDIT-PC')
                self.assertTrue(dialog.save())
            else:
                self.assertIsInstance(dialog, DiagnosticsDialog)
                dialog.manage_registration()
                self.assertEqual(self.window.registration_name.text(), 'NESTED-EDIT-PC')
                self.assertIs(self.window.centralWidget(), root)
            return QDialog.DialogCode.Accepted
        with patch.object(QDialog, 'exec', edit), patch.object(self.window.uploader, 'send'), \
             patch.object(self.window, 'build', side_effect=AssertionError('Do not rebuild service workspace')):
            self.window.open_diagnostics()
        self.assertEqual(self.window.registration_name.text(), 'NESTED-EDIT-PC')

    def test_first_registration_refreshes_card_but_does_not_change_prompt_guard(self):
        registration, _ = self.use_registration_window(prompted=False)
        self.assertEqual(self.window.registration_name.text(), self.window.words['registration_card_unnamed'])
        opened = []
        def edit(dialog):
            opened.append(dialog)
            dialog.name.setText('FIRST-CHOICE-PC')
            from drone_service.locations import LocationCatalog
            dialog.country.setCurrentIndex(dialog.country.findData('TR'))
            city = next(city for city in LocationCatalog().cities('TR') if city.name == 'İstanbul')
            dialog.city.setCurrentIndex(dialog.city.findData(city.id))
            self.assertTrue(dialog.save())
            return dialog.result()
        with patch.object(QDialog, 'exec', edit), patch.object(self.window.uploader, 'send'):
            self.window.first_registration()
            self.window.first_registration()
        self.assertEqual(len(opened), 1)
        self.assertTrue(registration.prompted)
        self.assertEqual(self.window.registration_name.text(), 'FIRST-CHOICE-PC')
        self.assertEqual(self.window.registration_sharing.text(), self.window.words['registration_card_on'])
        self.assertIn('İstanbul', self.window.registration_location.text())

    def test_arabic_first_registration_inherits_rtl_without_preview_overrides(self):
        from diagnostics_panel import RegistrationDialog
        self.use_registration_window(language='ar', prompted=False)
        opened = []
        def dismiss(dialog):
            self.assertIsInstance(dialog, RegistrationDialog)
            opened.append(dialog)
            self.assertEqual(self.window.layoutDirection(), Qt.LayoutDirection.RightToLeft)
            self.assertEqual(dialog.layoutDirection(), Qt.LayoutDirection.RightToLeft)
            self.assertEqual(dialog.country.layoutDirection(), Qt.LayoutDirection.RightToLeft)
            dialog.reject()
            return QDialog.DialogCode.Rejected
        with patch.object(QDialog, 'exec', dismiss), patch.object(self.window.uploader, 'send') as send:
            self.assertFalse(self.window.first_registration())
        self.assertEqual(len(opened), 1)
        send.assert_not_called()

    def test_long_legacy_registration_text_is_plain_elided_and_fits_minimum_window(self):
        name = '<b>' + 'LONG-NAME-' * 10 + '</b>'
        country, city = '<img src="unknown">', '<script>' + 'LONG-CITY-' * 8 + '</script>'
        self.use_registration_window(consented=False, computer_name=name, country=country, city=city)
        expected = ((self.window.registration_name, name),
                    (self.window.registration_location, country + ' · ' + city))
        for item, text in expected:
            self.assertEqual(item.textFormat(), Qt.TextFormat.PlainText)
            self.assertEqual(item.text(), text)
            self.assertEqual(item.accessibleName(), text)
            tooltip = QTextDocument()
            tooltip.setHtml(item.toolTip())
            self.assertEqual(tooltip.toPlainText(), text)
            self.assertGreater(item.fontMetrics().horizontalAdvance(text), item.contentsRect().width())
            self.assertLessEqual(item.width(), self.window.registration_card.width())
        sidebar = self.window.registration_card.parentWidget()
        self.assertTrue(sidebar.rect().contains(self.window.registration_card.geometry()))
        self.assertEqual(self.window.size().width(), 1100)
        self.assertEqual(self.window.size().height(), 700)

    def test_registration_card_refresh_respects_busy_state_without_server_calls(self):
        registration, journal = self.use_registration_window()
        root = self.window.centralWidget()
        with patch.object(registration, 'send') as send, patch.object(journal, 'send_pending') as logs, \
             patch('diagnostics_panel.RegistrationDialog') as dialog:
            self.window.set_firmware_busy(True)
            self.assertFalse(self.window.registration_edit.isEnabled())
            self.window.edit_registration()
            dialog.assert_not_called()
            self.window.set_firmware_busy(False)
            self.assertTrue(self.window.registration_edit.isEnabled())
            registration.save(False, 'CHANGED-LOCAL-PC', '', '')
            self.window.registration_card_timer.timeout.emit()
            self.assertEqual(self.window.registration_name.text(), 'CHANGED-LOCAL-PC')
            self.assertEqual(self.window.registration_sharing.text(), self.window.words['registration_card_off'])
            self.assertIs(self.window.centralWidget(), root)
            send.assert_not_called()
            logs.assert_not_called()

    def test_legacy_board_open_failure_records_error_and_operation_identity(self):
        _, journal = self.use_registration_window()
        with patch.object(reference_ui.QFileDialog, 'getOpenFileName', return_value=('synthetic.pcb', 'PCB')), \
             patch('drone_service.board_widget.BoardWidget.load_file', side_effect=ValueError('Synthetic PCB read failure')), \
             patch.object(reference_ui.QMessageBox, 'warning') as warning:
            self.window.open_board()
        warning.assert_called_once()
        events = [json.loads(line) for line in journal.path.read_text(encoding='utf-8').splitlines()]
        self.assertEqual([item['status'] for item in events], ['started', 'failed'])
        self.assertTrue(all(item['operation'] == 'board-open' for item in events))
        self.assertEqual(events[0]['operation_id'], events[1]['operation_id'])
        self.assertEqual(events[1]['error']['type'], 'ValueError')
        self.assertIn('Synthetic PCB read failure', events[1]['error']['message'])

    def test_waiting_offers_automatic_detection_before_service_operations(self):
        from PySide6.QtWidgets import QComboBox
        self.use_live_window(detected=False)
        self.assertIsNone(self.window.detected)
        self.assertFalse(self.window.detection_timer.isActive())
        self.assertNotIsInstance(self.window.model_picker, QComboBox)
        self.assertFalse(hasattr(self.window, "endpoint_picker"))
        self.assertIsNone(self.window.model_picker)
        self.assertTrue(self.window.operation_buttons)
        self.assertTrue(all(button.isVisible() and button.isEnabled() for button in self.window.operation_buttons))
        with patch.object(self.window, "open_service") as service, patch.object(self.window, "start_detection") as detect:
            self.window.operation_buttons[0].click()
        service.assert_not_called()
        detect.assert_not_called()
        self.assertEqual(self.window.service_button.text(), self.window.words["service_title"])
        with patch.object(self.window, "start_detection") as detect:
            self.window.service_button.click()
        detect.assert_not_called()
        self.apply_detected_model("mini-4-pro")
        self.assertEqual(self.window.model_id, "mini-4-pro")
        self.window.apply_detection({"status": "waiting", "errors": []})
        self.flush_events()
        self.assertIsNone(self.window.detected)
        self.assertTrue(self.window.operation_buttons)
        self.assertTrue(all(button.isVisible() and button.isEnabled() for button in self.window.operation_buttons))
        with patch.object(self.window, "open_service") as service, patch.object(self.window, "start_detection") as detect:
            self.window.operation_buttons[0].click()
        service.assert_not_called()
        detect.assert_not_called()

    def test_service_navigation_tracks_profile_and_unplug(self):
        self.use_live_window(detected=False)
        self.assertNotIn("device_modes", self.window.nav_buttons)
        for module in ("advanced_gimbal_calibration", "parameters"):
            self.window.select_module(module)
            self.assertEqual(self.window.module_id, module)
            self.assertTrue(self.window.operation_buttons)
            with patch.object(self.window, "open_service") as dispatch:
                for button in self.window.operation_buttons:
                    self.assertTrue(button.isEnabled())
                    button.click()
                dispatch.assert_not_called()
        self.apply_detected_model("spark")
        self.assertTrue(self.window.nav_buttons["parameters"].isEnabled())
        self.assertFalse(self.window.nav_buttons["advanced_gimbal_calibration"].isEnabled())
        self.assertTrue(self.window.nav_buttons["board_schematics"].isEnabled())
        self.apply_detected_model("mini-4-pro")
        self.assertTrue(self.window.nav_buttons["parameters"].isEnabled())
        self.assertNotIn("device_modes", self.window.nav_buttons)
        self.assertFalse(self.window.nav_buttons["gimbal_calibration"].isEnabled())
        self.window.apply_detection({"status":"waiting"})
        self.assertTrue(all(b.isEnabled() for b in self.window.nav_buttons.values()))

    def test_live_workspace_opens_only_selected_service(self):
        self.use_live_window()
        self.apply_detected_model("mini-3-pro")
        self.assertFalse(self.window.service_button.isVisible())
        with patch.object(self.window, "open_service") as dispatch:
            self.window.activate_operation("calibrate")
            dispatch.assert_called_once_with("gimbal-classic")


    def test_live_profile_operations_route_only_implemented_actions(self):
        opened = []
        started = []

        def fake_dialog(profile_id, action, words, parent):
            opened.append((profile_id, action))
            dialog = QDialog(parent)
            dialog.run_operation = lambda: started.append((profile_id, action))
            return dialog

        with patch("service_panel.ServiceDialog", fake_dialog), patch.object(QDialog, "exec", lambda dialog: 0):
            self.use_live_window()
            for model_id in MODEL_IDS:
                with self.subTest(model_id=model_id):
                    self.apply_detected_model(model_id)
                    self.window.select_module("parameters")
                    for operation_id in ("read", "write"):
                        index = list(self.window.profile_data["modules"]["parameters"]).index(operation_id)
                        button = self.window.operation_buttons[index]
                        self.assertEqual(button.text(), self.window.words["service_open"])
                        button.click()
                        expected = "parameters-list" if operation_id == "read" else "parameters-write"
                        self.assertEqual(opened[-1], (model_id, expected))
                    self.window.select_module("gimbal_calibration")
                    expected = "advanced-gimbal" if model_id == "mini-4-pro" else "gimbal-classic"
                    self.window.select_module("advanced_gimbal_calibration" if model_id == "mini-4-pro" else "gimbal_calibration")
                    self.assertEqual(len(self.window.operation_buttons), 1)
                    self.window.operation_buttons[0].click()
                    self.assertEqual(opened[-1], (model_id, expected))
        self.assertEqual(started, [item for item in opened if item[1] == "gimbal-classic"])

    def test_live_pcb_module_embeds_library_without_requiring_a_drone(self):
        from drone_service.board_widget import BoardWidget
        self.use_live_window("fr", detected=False)
        self.window.select_module("board_schematics")
        self.flush_events()
        panel = self.window.board_panel
        self.assertIsNotNone(panel)
        self.assertIsNone(panel.profile_id)
        self.assertEqual(self.window.operation_buttons, [])
        self.assertIsNone(panel.board_widget)
        self.assertEqual(panel.open_button.text(), self.window.words["board_open"])
        with patch("board_panel.QFileDialog.getOpenFileName", return_value=("selected-board.pcb", "")), \
                patch.object(BoardWidget, "load_file") as load, \
                patch.object(QDialog, "exec") as modal:
            panel.open_button.click()
            self.flush_events()
            self.assertIsNotNone(panel.board_widget)
            self.assertEqual(panel.board_widget.words[0], "Search component or net")
            self.assertEqual(panel.controls_note.text(), self.window.words["board_controls_note"])
            # Keep the working canvas free of the former instructional footer.
            self.assertTrue(panel.controls_note.isHidden())
            self.assertEqual(load.call_args.args[0].name, "selected-board.pcb")
            self.assertIs(panel.stack.currentWidget(), panel.board_widget)
            modal.assert_not_called()
        self.assertIsNone(self.window.workspace_scroll, "PCB widgets own their scrolling")
        self.assertTrue(panel.file_list.isHidden())
        old_size = panel.size()
        profile_id = self.window.model_id
        panel.expand_button.click()
        self.flush_events()
        self.assertTrue(self.window.brand_bar.isVisible())
        self.assertTrue(self.window.service_sidebar.isHidden())
        self.assertTrue(self.window.workspace_header.isHidden())
        self.assertGreater(panel.width(), old_size.width())
        self.assertGreater(panel.height(), old_size.height())
        self.assertTrue(panel.expand_button.isVisible())
        self.assertEqual(panel.expand_button.text(), self.window.words["board_restore_view"])
        author = self.window.findChild(QLabel, "authorLink")
        self.assertTrue(author.isVisible())
        self.assertTrue(self.window.rect().contains(author.mapTo(self.window, author.rect().bottomRight())))
        self.assertEqual(self.window.model_id, profile_id)
        panel.expand_button.click()
        self.flush_events()
        self.assertFalse(self.window.service_sidebar.isHidden())
        self.assertFalse(self.window.brand_bar.isHidden())
        self.assertTrue(self.window.workspace_header.isVisible())
        self.assertIs(self.window.board_panel, panel)
        self.assertTrue(self.window.rect().contains(panel.status.mapTo(
            self.window, panel.status.rect().bottomRight())))
        self.assert_author_link(self.window.centralWidget())

    def test_library_selection_does_not_change_aircraft_and_survives_detection_and_language(self):
        self.use_live_window(detected=False)
        self.window.select_module("board_schematics")
        panel = self.window.board_panel
        self.assertIsNone(panel.filter_picker.currentData())
        self.assertEqual(panel.file_list.count(), 0)
        collection = "DJI Phantom 4 Pro — IMU (P02073.05)"
        index = panel.filter_picker.findData(collection)
        self.assertGreater(index, 0)
        original_model = self.window.model_id
        panel.filter_picker.setCurrentIndex(index)
        panel.kind_tabs.setCurrentIndex(1)
        self.assertEqual(self.window.model_id, original_model)
        self.assertIsNone(self.window.detected)
        self.apply_detected_model("mini-4-pro")
        self.assertIs(self.window.board_panel, panel)
        self.assertEqual(panel.filter_picker.currentData(), collection)
        self.assertEqual(self.window.model_id, "mini-4-pro")
        self.window.apply_detection({"status": "waiting", "errors": []})
        self.assertIs(self.window.board_panel, panel)
        self.assertEqual(panel.filter_picker.currentData(), collection)
        self.window.language_picker.setCurrentIndex(self.window.language_picker.findData("tr"))
        self.flush_events()
        self.assertEqual(self.window.board_panel.filter_picker.currentData(), collection)
        self.assertEqual(self.window.board_panel.kind_tabs.currentIndex(), 1)
        self.assertEqual(self.window.model_id, "mini-4-pro")
        self.assertIsNone(self.window.board_panel.current_path)

    def test_pcb_cancel_and_load_failure_preserve_embedded_empty_state(self):
        from drone_service.board_widget import BoardWidget
        self.use_live_window(detected=False)
        self.window.select_module("board_schematics")
        panel = self.window.board_panel
        with patch("board_panel.QFileDialog.getOpenFileName", return_value=("", "")), \
                patch.object(BoardWidget, "load_file") as load:
            panel.open_button.click()
            load.assert_not_called()
        with patch("board_panel.QFileDialog.getOpenFileName", return_value=("bad.pcb", "")), \
                patch.object(BoardWidget, "load_file", side_effect=ValueError("Invalid board data")), \
                patch.object(QDialog, "exec") as modal:
            panel.open_button.click()
            modal.assert_not_called()
            self.assertIsNone(panel.board_widget)
            self.assertIs(panel.stack.currentWidget(), panel.empty_label)
            self.assertIn("Invalid board data", panel.status.text())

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
