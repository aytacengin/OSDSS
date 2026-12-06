"""Actual Qt service workers persist observations without device/network access."""
import importlib.util
import json
import os
from pathlib import Path
import sys
import tempfile
import threading
import time
import unittest
import unicodedata
from unittest.mock import Mock, patch

from drone_service.diagnostics import Journal
from drone_service.installation_registration import Registration, REQUIRED_NOTICE_VERSION

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
HAS_QT = importlib.util.find_spec("PySide6") is not None
UI = Path(__file__).resolve().parents[1] / "examples/reference-ui"
if HAS_QT:
    sys.path.insert(0, str(UI))
    from PySide6.QtWidgets import QApplication, QWidget, QComboBox, QCheckBox, QDialog
    from PySide6.QtCore import QCoreApplication, QEvent, Qt
    from PySide6.QtTest import QTest
    from service_panel import ServiceDialog
    from diagnostics_panel import DiagnosticsDialog, RegistrationDialog, UploadController, PRODUCTION_ENDPOINT


@unittest.skipUnless(HAS_QT, "Optional Qt dependency")
class DiagnosticsPanelTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app = QApplication.instance() or QApplication([])

    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.journal = Journal(self.temp.name, source_commit="a" * 40)
        self.journal.language = 'tr'
        self.parent = QWidget()
        self.parent.journal = self.journal
        self.dialogs = []
        self.controllers = []
        self.words = json.loads((UI / 'strings.json').read_text(encoding='utf-8'))['tr']
        self.fake_registration_send = self.enterContext(patch.object(Registration, 'send', return_value={'accepted': True}))
        self.fake_diagnostics_send = self.enterContext(patch.object(Journal, 'send_pending', return_value=0))

    def tearDown(self):
        for controller in self.controllers:
            controller.timer.stop()
            if controller.worker is not None:
                controller.worker.wait(3000)
        self.app.processEvents()
        for dialog in self.dialogs:
            dialog.close()
            dialog.deleteLater()
        self.parent.close()
        self.parent.deleteLater()
        self.app.processEvents()
        QCoreApplication.sendPostedEvents(None, QEvent.Type.DeferredDelete)
        self.temp.cleanup()

    def wait_for(self, predicate):
        deadline = time.perf_counter() + 3
        while not predicate() and time.perf_counter() < deadline:
            self.app.processEvents()
            time.sleep(.005)
        self.assertTrue(predicate(), 'Qt worker did not reach its expected state')

    def registration_controls(self):
        registration = Registration(self.temp.name)
        controller = UploadController(self.journal, self.parent, registration)
        controller.timer.stop()  # Tests explicitly advance the scheduler.
        self.controllers.append(controller)
        with patch('diagnostics_panel.platform.node', return_value='TEST-PC'):
            dialog = RegistrationDialog(registration, self.journal, controller, self.words, self.parent)
        self.dialogs.append(dialog)
        return registration, controller, dialog

    def accept_fixture(self, registration, *, sharing=True):
        registration.save(True, 'TEST-PC', 'Turkey', 'İstanbul', notice_version=REQUIRED_NOTICE_VERSION)
        self.journal.configure_sharing(sharing, PRODUCTION_ENDPOINT)
        self.journal.installation_id = registration.installation_id

    def select_country(self, dialog, code):
        index = dialog.country.findData(code)
        self.assertGreaterEqual(index, 0, f'Country {code} is missing')
        dialog.country.setCurrentIndex(index)
        self.assertEqual(dialog.country.selected_key(), code)

    def select_city(self, dialog, name):
        def normalized(value):
            return ''.join(character for character in unicodedata.normalize('NFKD', value.casefold())
                           if not unicodedata.combining(character))
        candidates = [index for index in range(dialog.city.count())
                      if normalized(dialog.city.itemText(index)).split(' — ', 1)[0] == normalized(name)]
        self.assertEqual(len(candidates), 1, f'Expected an unambiguous city named {name}')
        dialog.city.setCurrentIndex(candidates[0])
        self.assertIsNotNone(dialog.city.selected_key())
        return dialog.city.currentText()

    def type_picker_text(self, picker, text):
        self.assertTrue(picker.isEditable())
        self.assertEqual(picker.insertPolicy(), QComboBox.InsertPolicy.NoInsert)
        editor = picker.lineEdit()
        editor.setFocus()
        QTest.keyClick(editor, Qt.Key.Key_A, Qt.KeyboardModifier.ControlModifier)
        QTest.keyClicks(editor, text)
        self.app.processEvents()
        self.assertEqual(editor.text(), text)

    def run_service(self, function):
        dialog = ServiceDialog("mini-3-pro", "info", {}, self.parent, dispatcher=function)
        self.dialogs.append(dialog)
        dialog.endpoint_picker.addItem("test", "test")
        dialog.endpoint_picker.setCurrentIndex(1)
        dialog.run_operation()
        deadline = time.monotonic() + 3
        while dialog.busy and time.monotonic() < deadline:
            self.app.processEvents()
            time.sleep(.005)
        self.assertFalse(dialog.busy)
        return [json.loads(line) for line in self.journal.path.read_text(encoding="utf-8").splitlines()]

    def test_worker_result_preserves_firmware_and_excludes_raw_response(self):
        def dispatch(_args):
            return {"device_context": {"profile_id": "mini-3-pro", "firmware_status": "read", "firmware_version": "01.02.0003"},
                    "result": {"ok": True, "camera_serial": "PRIVATE_CAMERA_SERIAL", "raw_payload": "SECRET_PACKET"}}, 0
        events = self.run_service(dispatch)
        self.assertEqual([i["status"] for i in events], ["started", "success"])
        self.assertEqual(events[-1]["firmware_version"], "01.02.0003")
        self.assertNotIn("PRIVATE_CAMERA_SERIAL", self.journal.path.read_text())
        self.assertNotIn("SECRET_PACKET", self.journal.path.read_text())

    def test_worker_exception_retains_verified_device_context_and_stack(self):
        def dispatch(_args):
            error = TimeoutError("No response")
            error.device_context = {"profile_id": "mini-3-pro", "firmware_status": "read", "firmware_version": "01.00.0001"}
            raise error
        events = self.run_service(dispatch)
        self.assertEqual(events[-1]["status"], "failed")
        self.assertEqual(events[-1]["error"]["type"], "TimeoutError")
        self.assertTrue(events[-1]["error"]["stack"])
        self.assertEqual(events[-1]["firmware_version"], "01.00.0001")

    def test_unverified_result_is_persisted_as_unverified(self):
        events = self.run_service(lambda _: ({"result": {"status": "unverified", "reason": "reference_observation_complete", "ok": False}}, 3))
        self.assertEqual(events[-1]["status"], "unverified")

    def test_open_diagnostics_and_timer_do_not_send_without_optin(self):
        words = json.loads((UI / "strings.json").read_text(encoding="utf-8"))["tr"]
        controller = UploadController(self.journal, self.parent)
        try:
            with patch.object(self.journal, "send_pending") as send:
                dialog = DiagnosticsDialog(self.journal, controller, words)
                self.dialogs.append(dialog)
                controller.send()
                self.assertFalse(dialog.send_button.isEnabled())
                self.assertFalse(dialog.findChildren(QCheckBox))
                self.assertTrue(dialog.endpoint.isReadOnly())
                send.assert_not_called()
        finally:
            controller.timer.stop()

    def test_prefilled_production_endpoint_does_not_start_either_upload_without_consent(self):
        self.journal = Journal(self.temp.name, default_endpoint='https://djiservicetool.com/api/osdss/diagnostics')
        self.parent.journal = self.journal
        registration, controller, _ = self.registration_controls()
        dialog = DiagnosticsDialog(self.journal, controller, self.words)
        self.dialogs.append(dialog)
        with patch.object(self.journal, 'send_pending') as logs, patch.object(registration, 'send') as register:
            controller.send()
            controller.timer.timeout.emit()
            self.assertIsNone(controller.worker)
            logs.assert_not_called()
            register.assert_not_called()
        self.assertEqual(dialog.endpoint.text(), 'https://djiservicetool.com/api/osdss/diagnostics')
        self.assertFalse(dialog.findChildren(QCheckBox))
        self.assertFalse(registration.consented)
        self.assertFalse(dialog.send_button.isEnabled())

    def test_background_request_failure_keeps_logs_and_backs_off(self):
        self.journal.configure_sharing(True, "https://djiservicetool.com/api/osdss/diagnostics")
        self.journal.record("test")
        registration = Registration(self.temp.name)
        self.accept_fixture(registration)
        controller = UploadController(self.journal, self.parent, registration)
        try:
            with patch.object(self.journal, "send_pending", side_effect=OSError("offline")) as send:
                controller.send()
                deadline = time.monotonic() + 3
                while controller.worker is not None and time.monotonic() < deadline:
                    self.app.processEvents()
                    time.sleep(.005)
                self.assertIsNone(controller.worker)
                controller.send()
                self.assertEqual(send.call_count, 1)
                self.assertGreater(controller.next_try, time.monotonic() + 290)
                self.assertEqual(self.journal.pending_count, 1)
        finally:
            controller.timer.stop()

    def test_registration_starts_unchecked_and_no_location_is_inferred(self):
        registration, controller, dialog = self.registration_controls()
        self.assertFalse(dialog.findChildren(QCheckBox))
        self.assertFalse(registration.required_registration_complete)
        self.assertEqual(dialog.name.text(), 'TEST-PC')
        self.assertIsNone(dialog.country.selected_key())
        self.assertIsNone(dialog.city.selected_key())
        self.assertFalse(dialog.city.isEnabled())
        self.assertFalse(registration.prompted)
        with patch.object(registration, 'send') as send, patch.object(self.journal, 'send_pending') as pending:
            controller.send()
            send.assert_not_called()
            pending.assert_not_called()

    def test_explicit_acceptance_persists_notice_and_reporting_before_first_send(self):
        registration, controller, dialog = self.registration_controls()
        dialog.name.setText('Service PC')
        self.select_country(dialog, 'TR')
        selected_city = self.select_city(dialog, 'Istanbul')
        with patch.object(registration, 'send') as send, patch.object(self.journal, 'send_pending') as pending:
            self.assertTrue(dialog.save())
            self.assertTrue(registration.consented)
            self.assertTrue(registration.prompted)
            self.assertEqual(self.journal.installation_id, registration.installation_id)
            self.wait_for(lambda: controller.worker is None)
            self.assertTrue(self.journal.sharing)
            self.assertEqual(self.journal.endpoint, PRODUCTION_ENDPOINT)
            self.assertTrue(registration.required_registration_complete)
            send.assert_called_once()
            pending.assert_called_once()
        reopened = Registration(self.temp.name)
        from drone_service.locations import LocationCatalog
        self.assertEqual((reopened.computer_name, reopened.country, reopened.city),
                         ('Service PC', LocationCatalog().country('TR').name, selected_city))

    def test_invalid_typed_country_cannot_reuse_stale_selected_country(self):
        registration, controller, dialog = self.registration_controls()
        self.select_country(dialog, 'TR')
        self.select_city(dialog, 'Istanbul')
        before = registration.path.read_bytes()
        self.type_picker_text(dialog.country, 'Not a real country')
        self.assertIsNone(dialog.country.selected_key())
        with patch.object(controller, 'send') as send:
            self.assertFalse(dialog.save())
            send.assert_not_called()
        self.assertEqual(registration.path.read_bytes(), before)
        self.assertFalse(registration.consented)
        self.assertIsNone(self.journal.installation_id)

    def test_invalid_typed_city_cannot_reuse_stale_selected_city(self):
        registration, controller, dialog = self.registration_controls()
        self.select_country(dialog, 'TR')
        self.select_city(dialog, 'Istanbul')
        before = registration.path.read_bytes()
        self.type_picker_text(dialog.city, 'Not a real city')
        self.assertIsNone(dialog.city.selected_key())
        with patch.object(controller, 'send') as send:
            self.assertFalse(dialog.save())
            send.assert_not_called()
        self.assertEqual(registration.path.read_bytes(), before)

    def test_country_change_discards_previous_city_and_limits_new_choices(self):
        from drone_service.locations import LocationCatalog
        _, _, dialog = self.registration_controls()
        self.select_country(dialog, 'TR')
        old_label = self.select_city(dialog, 'Istanbul')
        old_id = dialog.city.selected_key()
        self.select_country(dialog, 'DE')
        self.assertIsNone(dialog.city.selected_key())
        self.assertNotEqual(dialog.city.currentText(), old_label)
        self.assertEqual(dialog.city.findData(old_id), -1)
        allowed = {city.id for city in LocationCatalog().cities('DE')}
        choices = {dialog.city.itemData(index) for index in range(dialog.city.count())} - {None}
        self.assertTrue(choices)
        self.assertLessEqual(choices, allowed)
        self.select_city(dialog, 'Berlin')

    def test_duplicate_city_names_are_distinct_and_saved_label_restores_exact_choice(self):
        from drone_service.locations import LocationCatalog
        registration, _, dialog = self.registration_controls()
        self.select_country(dialog, 'US')
        records = [city for city in LocationCatalog().cities('US') if city.name == 'Springfield']
        first = next(city for city in records if city.region == 'Colorado')
        chosen = next(city for city in records if city.region == 'Illinois')
        self.assertNotEqual(first.label, chosen.label)
        self.assertIn('Colorado', dialog.city.itemText(dialog.city.findData(first.id)))
        selected_index = dialog.city.findData(chosen.id)
        self.assertGreaterEqual(selected_index, 0)
        self.assertIn('Illinois', dialog.city.itemText(selected_index))
        dialog.city.setCurrentIndex(selected_index)
        self.assertTrue(dialog.save())
        self.assertEqual(registration.city, chosen.label)
        reopened, _, restored = self.registration_controls()
        self.assertEqual(reopened.installation_id, registration.installation_id)
        self.assertEqual(restored.country.selected_key(), 'US')
        self.assertEqual(restored.city.selected_key(), chosen.id)

    def test_legacy_native_country_and_unambiguous_city_restore_without_rewriting(self):
        previous = Registration(self.temp.name)
        previous.save(True, 'Service PC', 'Türkiye', 'İstanbul')
        before = previous.path.read_bytes()
        registration, _, dialog = self.registration_controls()
        self.assertEqual(dialog.country.selected_key(), 'TR')
        self.assertIsNotNone(dialog.city.selected_key())
        self.assertFalse(registration.required_registration_complete, 'Legacy consent is not the new notice acceptance')
        self.assertEqual(dialog.name.text(), 'Service PC')
        self.assertEqual(registration.path.read_bytes(), before)

    def test_turkish_province_labels_restore_but_districts_require_review(self):
        previous = Registration(self.temp.name)
        previous.save(False, 'Service PC', 'Turkey', 'Istanbul — İstanbul')
        registration, _, dialog = self.registration_controls()
        self.assertEqual(dialog.city.count(), 81)
        self.assertEqual(dialog.city.currentText(), 'İstanbul')
        self.assertIsNotNone(dialog.city.selected_key())
        self.assertEqual(registration.city, 'Istanbul — İstanbul')
        previous.save(False, 'Service PC', 'Turkey', 'Kadıköy — İstanbul')
        registration, _, district_dialog = self.registration_controls()
        self.assertIsNone(district_dialog.city.selected_key())
        self.assertEqual(district_dialog.city.currentText(), 'Kadıköy — İstanbul')
        self.assertFalse(district_dialog.save())
        self.assertEqual(registration.city, 'Kadıköy — İstanbul')

    def test_ambiguous_legacy_city_requires_selection_instead_of_first_match(self):
        previous = Registration(self.temp.name)
        previous.save(True, 'Service PC', 'US', 'Springfield')
        before = previous.path.read_bytes()
        registration, controller, dialog = self.registration_controls()
        self.assertEqual(dialog.country.selected_key(), 'US')
        self.assertIsNone(dialog.city.selected_key())
        self.assertEqual(dialog.city.currentText(), 'Springfield')
        self.assertTrue(dialog.status.text())
        with patch.object(controller, 'send') as send:
            self.assertFalse(dialog.save())
            send.assert_not_called()
        self.assertEqual(registration.path.read_bytes(), before)

    def test_unknown_legacy_location_is_visible_but_never_silently_reassigned(self):
        previous = Registration(self.temp.name)
        previous.save(True, 'Service PC', 'Legacy Country', 'Legacy City')
        before = previous.path.read_bytes()
        registration, _, dialog = self.registration_controls()
        self.assertIsNone(dialog.country.selected_key())
        self.assertEqual(dialog.country.currentText(), 'Legacy Country')
        self.assertIsNone(dialog.city.selected_key())
        self.assertTrue(dialog.status.text())
        self.assertFalse(dialog.save())
        self.assertEqual(registration.path.read_bytes(), before)
        dialog.reject()
        saved = Registration(self.temp.name)
        self.assertTrue(saved.consented)
        self.assertEqual((saved.country, saved.city), ('Legacy Country', 'Legacy City'))

    def test_country_without_city_data_disables_city_and_saves_only_country(self):
        from drone_service.locations import LocationCatalog
        registration, _, dialog = self.registration_controls()
        self.select_country(dialog, 'AQ')
        self.assertEqual(LocationCatalog().cities('AQ'), ())
        self.assertFalse(dialog.city.isEnabled())
        self.assertIsNone(dialog.city.selected_key())
        self.assertEqual(dialog.city.lineEdit().placeholderText(), self.words['registration_no_cities'])
        self.assertTrue(dialog.save())
        self.assertEqual(registration.country, LocationCatalog().country('AQ').name)
        self.assertEqual(registration.city, '')

    def test_required_fields_block_empty_name_country_and_city(self):
        registration, _, dialog = self.registration_controls()
        self.assertFalse(dialog.save())
        self.select_country(dialog, 'TR')
        self.assertFalse(dialog.save())
        self.select_city(dialog, 'Istanbul')
        dialog.name.setText('  ')
        self.assertFalse(dialog.save())
        self.assertFalse(registration.required_registration_complete)
        self.assertEqual((registration.country, registration.city), ('', ''))

    def test_browsing_location_catalog_never_opens_network_or_geolocates(self):
        with patch('socket.create_connection', side_effect=AssertionError('No location network lookup')) as connect, \
             patch('urllib.request.urlopen', side_effect=AssertionError('No remote location service')) as urlopen, \
             patch('drone_service.installation_registration.build_opener', side_effect=AssertionError('No registration request')) as register, \
             patch('drone_service.diagnostics.build_opener', side_effect=AssertionError('No diagnostic request')) as diagnostic:
            registration, controller, dialog = self.registration_controls()
            self.select_country(dialog, 'TR')
            self.select_city(dialog, 'Istanbul')
            self.select_country(dialog, 'DE')
            self.select_city(dialog, 'Berlin')
            controller.timer.timeout.emit()
            self.assertFalse(registration.consented)
            self.assertIsNone(controller.worker)
            for mock in (connect, urlopen, register, diagnostic):
                mock.assert_not_called()

    def test_missing_location_catalog_blocks_acceptance_but_exit_remains_available(self):
        with patch('diagnostics_panel.LocationCatalog', side_effect=OSError('Offline location data unavailable')):
            registration, _, dialog = self.registration_controls()
        self.assertFalse(dialog.country.isEnabled())
        self.assertFalse(dialog.city.isEnabled())
        self.assertTrue(dialog.status.text())
        dialog.reject()
        self.assertFalse(registration.prompted)
        self.assertFalse(registration.consented)

    def test_keyboard_search_selects_canonical_country_and_city_without_free_text_save(self):
        registration, _, dialog = self.registration_controls()
        dialog.show()
        self.app.processEvents()
        self.type_picker_text(dialog.country, 'turkiye')
        self.assertIsNone(dialog.country.selected_key())
        self.wait_for(lambda: dialog.country.completer().popup().isVisible())
        QTest.keyClick(dialog.country.completer().popup(), Qt.Key.Key_Down)
        QTest.keyClick(dialog.country.completer().popup(), Qt.Key.Key_Return)
        self.app.processEvents()
        self.assertEqual(dialog.country.selected_key(), 'TR')
        self.type_picker_text(dialog.city, 'istanbul')
        self.wait_for(lambda: dialog.city.completer().popup().isVisible())
        QTest.keyClick(dialog.city.completer().popup(), Qt.Key.Key_Down)
        QTest.keyClick(dialog.city.completer().popup(), Qt.Key.Key_Return)
        self.app.processEvents()
        self.assertIsNotNone(dialog.city.selected_key())
        self.assertFalse(registration.consented)

    def test_legacy_consent_cannot_send_even_when_old_log_sharing_was_enabled(self):
        registration, controller, dialog = self.registration_controls()
        registration.save(True, 'PC', 'Country', 'City')
        self.journal.configure_sharing(True, PRODUCTION_ENDPOINT)
        self.journal.record('queued_legacy')
        with patch.object(registration, 'send') as send, patch.object(self.journal, 'send_pending') as pending:
            controller.send()
            send.assert_not_called()
            pending.assert_not_called()
        self.assertFalse(controller.registration_ready)
        self.assertFalse(hasattr(dialog, 'skip'))
        self.assertFalse(dialog.findChildren(QCheckBox))
        self.assertIn('djiservicetool.com', dialog.notice.text())

    def test_registration_heartbeat_runs_every_900_seconds_only_after_consent(self):
        registration, controller, _ = self.registration_controls()
        self.journal.configure_sharing(False, 'https://djiservicetool.com/api/osdss/diagnostics')
        clock = [1000.]
        with patch('diagnostics_panel.time.monotonic', side_effect=lambda: clock[0]), \
             patch.object(registration, 'send', return_value={'accepted': True}) as send, \
             patch.object(self.journal, 'send_pending', return_value=0) as pending:
            controller.send()
            send.assert_not_called()
            self.accept_fixture(registration)
            controller.send()
            self.wait_for(lambda: controller.worker is None)
            self.assertEqual(send.call_count, 1)
            self.assertEqual(controller.registration_due, 1900)
            clock[0] = 1899
            controller.send()
            self.assertEqual(send.call_count, 1)
            clock[0] = 1900
            controller.send()
            self.wait_for(lambda: controller.worker is None)
            self.assertEqual(send.call_count, 2)
            self.assertEqual(pending.call_count, 2)
            registration.save(False, '', '', '')
            clock[0] = 3000
            controller.send()
            self.assertEqual(send.call_count, 2)

    def test_failed_registration_backs_off_without_sending_event_queue(self):
        registration, controller, _ = self.registration_controls()
        self.accept_fixture(registration)
        self.journal.configure_sharing(True, 'https://djiservicetool.com/api/osdss/diagnostics')
        self.journal.record('queued')
        clock = [1000.]
        with patch('diagnostics_panel.time.monotonic', side_effect=lambda: clock[0]), \
             patch.object(registration, 'send', side_effect=OSError('Temporary failure')) as send, \
             patch.object(self.journal, 'send_pending') as pending:
            controller.send()
            self.wait_for(lambda: controller.worker is None)
            self.assertEqual(controller.next_try, 1300)
            self.assertEqual(controller.registration_due, 0)
            self.assertEqual(self.journal.pending_count, 1)
            pending.assert_not_called()
            clock[0] = 1299
            controller.send()
            self.assertEqual(send.call_count, 1)
            clock[0] = 1300
            controller.send()
            self.wait_for(lambda: controller.worker is None)
            self.assertEqual(send.call_count, 2)

    def test_first_prompt_x_and_escape_are_no_answer_and_do_not_change_consent(self):
        for action in ('close', 'escape'):
            with self.subTest(action=action):
                registration, _, dialog = self.registration_controls()
                original = registration.path.read_bytes()
                dialog.show()
                self.app.processEvents()
                with patch.object(registration, 'save') as save:
                    if action == 'close':
                        dialog.close()
                    else:
                        QTest.keyClick(dialog, Qt.Key.Key_Escape)
                    self.app.processEvents()
                    save.assert_not_called()
                self.assertFalse(dialog.isVisible())
                self.assertFalse(registration.prompted)
                self.assertFalse(registration.consented)
                self.assertFalse(Registration(self.temp.name).prompted)
                self.assertEqual(registration.path.read_bytes(), original)
                self.assertIsNone(self.journal.installation_id)

    def test_reporting_configuration_failure_never_records_notice_or_sends(self):
        registration, controller, dialog = self.registration_controls()
        self.select_country(dialog, 'TR')
        self.select_city(dialog, 'Istanbul')
        before = registration.path.read_bytes()
        with patch.object(self.journal, 'configure_sharing', side_effect=OSError('Settings unavailable')), \
             patch.object(registration, 'save') as save, patch.object(controller, 'send') as send:
            self.assertFalse(dialog.save())
            save.assert_not_called()
            send.assert_not_called()
        self.assertEqual(registration.path.read_bytes(), before)
        self.assertFalse(controller.registration_ready)
        self.assertIsNone(self.journal.installation_id)

    def test_registration_write_failure_after_reporting_configuration_remains_blocked(self):
        registration, controller, dialog = self.registration_controls()
        self.select_country(dialog, 'TR')
        self.select_city(dialog, 'Istanbul')
        dialog.show()
        self.app.processEvents()
        with patch.object(registration, 'save', side_effect=OSError('Preferences cannot be saved')) as save:
            self.assertFalse(dialog.save())
            save.assert_called_once()
            controller.send()
        self.fake_registration_send.assert_not_called()
        self.fake_diagnostics_send.assert_not_called()
        self.assertTrue(self.journal.sharing)
        self.assertFalse(controller.registration_ready)
        self.assertFalse(registration.required_registration_complete)
        self.assertTrue(dialog.isVisible())
        dialog.reject()
        self.assertFalse(dialog.isVisible())
        self.assertFalse(registration.consented)
        self.assertIsNone(self.journal.installation_id)

    def test_dismissing_existing_registration_preserves_saved_consent_and_location(self):
        registration, _, dialog = self.registration_controls()
        registration.save(True, 'Existing PC', 'Turkey', 'İstanbul — İstanbul', notice_version=REQUIRED_NOTICE_VERSION)
        self.journal.installation_id = registration.installation_id
        original = registration.path.read_bytes()
        dialog.name.setText('UNSAVED-EDIT')
        dialog.reject()
        self.assertEqual(registration.path.read_bytes(), original)
        self.assertTrue(registration.consented)
        self.assertTrue(registration.prompted)
        self.assertEqual(self.journal.installation_id, registration.installation_id)

    def test_diagnostics_refreshes_parent_registration_card_after_management(self):
        _, controller, _ = self.registration_controls()
        self.parent.refresh_registration_card = Mock()
        diagnostics = DiagnosticsDialog(self.journal, controller, self.words)
        diagnostics.setParent(self.parent)
        self.dialogs.append(diagnostics)
        fake = Mock()
        with patch('diagnostics_panel.RegistrationDialog', return_value=fake):
            diagnostics.manage_registration()
        fake.exec.assert_called_once()
        fake.deleteLater.assert_called_once()
        self.parent.refresh_registration_card.assert_called_once()

    def test_main_prompts_once_without_starting_detection(self):
        from main import ReferenceWindow
        registration = Registration(self.temp.name)
        with patch('drone_service.device_detection.detect_device', side_effect=AssertionError('No hardware query')):
            window = ReferenceWindow('tr', auto_detect=False, journal=self.journal, registration=registration, require_registration=True)
            self.dialogs.append(window)
            self.controllers.append(window.uploader)
            fake = Mock()
            fake.exec.side_effect = lambda: self.accept_fixture(registration)
            with patch('diagnostics_panel.RegistrationDialog', return_value=fake) as constructor:
                self.assertTrue(window.first_registration())
                self.assertTrue(window.first_registration())
            self.assertEqual(constructor.call_count, 1)
            fake.deleteLater.assert_called_once()
            self.assertFalse(window.detection_timer.isActive())

    def test_production_blocks_device_and_module_actions_then_exits_when_notice_is_dismissed(self):
        from main import ReferenceWindow
        registration = Registration(self.temp.name)
        registration.save(False, 'OLD-PC', 'Turkey', 'İstanbul')  # Previously answered is not accepted now.
        window = ReferenceWindow('tr', journal=self.journal, registration=registration, require_registration=True)
        self.dialogs.append(window)
        self.controllers.append(window.uploader)
        window.show()
        self.assertFalse(window.centralWidget().isEnabled())
        self.assertFalse(window.detection_timer.isActive())
        with patch('main.DetectionWorker') as detect, patch('service_panel.ServiceDialog') as service:
            window.start_detection()
            window.open_service()
            window.activate_operation('center')
            window.select_module('firmware')
            detect.assert_not_called()
            service.assert_not_called()
            self.assertEqual(window.module_id, 'gimbal_calibration')
        with patch.object(QDialog, 'exec', return_value=QDialog.DialogCode.Rejected):
            self.assertFalse(window.first_registration())
        self.assertFalse(window.isVisible())
        self.assertFalse(registration.required_registration_complete)
        self.fake_registration_send.assert_not_called()

    def test_acceptance_notice_discloses_recipient_in_every_language_without_technical_fields(self):
        strings = json.loads((UI / 'strings.json').read_text(encoding='utf-8'))
        registration, controller, _ = self.registration_controls()
        for language, words in strings.items():
            with self.subTest(language=language):
                dialog = RegistrationDialog(registration, self.journal, controller, words, self.parent, language=language)
                self.dialogs.append(dialog)
                self.assertIn('djiservicetool.com', dialog.notice.text())
                self.assertFalse(hasattr(dialog, 'endpoint'))
                self.assertFalse(dialog.findChildren(QCheckBox))
                self.assertEqual(dialog.accept_button.text(), words['registration_accept'])
                self.assertEqual(dialog.cancel_button.text(), words['registration_exit'])

    def test_main_close_waits_for_upload_worker_then_closes(self):
        from main import ReferenceWindow
        registration = Registration(self.temp.name)
        self.accept_fixture(registration)
        window = ReferenceWindow('tr', auto_detect=False, journal=self.journal, registration=registration)
        self.dialogs.append(window)
        self.controllers.append(window.uploader)
        entered, release = threading.Event(), threading.Event()
        def send(*_):
            entered.set()
            if not release.wait(2):
                raise TimeoutError('Test did not release synthetic request')
            return {'accepted': True}
        window.show()
        with patch.object(registration, 'send', side_effect=send):
            try:
                window.uploader.send()
                self.wait_for(entered.is_set)
                self.assertFalse(window.close())
                self.assertTrue(window._closing)
                self.assertFalse(window.uploader.timer.isActive())
            finally:
                release.set()
            self.wait_for(lambda: window.uploader.worker is None)
            self.wait_for(lambda: not window.isVisible())
