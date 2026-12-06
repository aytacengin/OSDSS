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
from unittest.mock import Mock, patch

from drone_service.diagnostics import Journal
from drone_service.installation_registration import Registration

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
HAS_QT = importlib.util.find_spec("PySide6") is not None
UI = Path(__file__).resolve().parents[1] / "examples/reference-ui"
if HAS_QT:
    sys.path.insert(0, str(UI))
    from PySide6.QtWidgets import QApplication, QWidget
    from PySide6.QtCore import QCoreApplication, QEvent
    from service_panel import ServiceDialog
    from diagnostics_panel import DiagnosticsDialog, RegistrationDialog, UploadController


@unittest.skipUnless(HAS_QT, "Optional Qt dependency")
class DiagnosticsPanelTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app = QApplication.instance() or QApplication([])

    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.journal = Journal(self.temp.name, source_commit="a" * 40)
        self.parent = QWidget()
        self.parent.journal = self.journal
        self.dialogs = []
        self.controllers = []
        self.words = json.loads((UI / 'strings.json').read_text(encoding='utf-8'))['tr']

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
                self.assertFalse(dialog.sharing.isChecked())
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
        self.assertFalse(dialog.sharing.isChecked())
        self.assertFalse(registration.consented)
        self.assertFalse(dialog.send_button.isEnabled())

    def test_background_request_failure_keeps_logs_and_backs_off(self):
        self.journal.configure_sharing(True, "https://djiservicetool.com/api/osdss/diagnostics")
        self.journal.record("test")
        controller = UploadController(self.journal, self.parent)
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
        self.assertFalse(dialog.consent.isChecked())
        self.assertEqual(dialog.name.text(), 'TEST-PC')
        self.assertEqual(dialog.country.text(), '')
        self.assertEqual(dialog.city.text(), '')
        self.assertFalse(registration.prompted)
        with patch.object(registration, 'send') as send, patch.object(self.journal, 'send_pending') as pending:
            controller.send()
            send.assert_not_called()
            pending.assert_not_called()

    def test_saving_consent_without_endpoint_persists_choice_but_never_sends(self):
        registration, controller, dialog = self.registration_controls()
        dialog.consent.setChecked(True)
        dialog.name.setText('Service PC')
        dialog.country.setText('Türkiye')
        dialog.city.setText('İstanbul')
        with patch.object(registration, 'send') as send, patch.object(self.journal, 'send_pending') as pending:
            dialog.save()
            self.assertTrue(registration.consented)
            self.assertTrue(registration.prompted)
            self.assertEqual(self.journal.installation_id, registration.installation_id)
            self.assertIsNone(controller.worker)
            send.assert_not_called()
            pending.assert_not_called()
        reopened = Registration(self.temp.name)
        self.assertEqual((reopened.computer_name, reopened.country, reopened.city), ('Service PC', 'Türkiye', 'İstanbul'))

    def test_revoke_clears_installation_id_from_all_subsequent_events(self):
        registration, controller, dialog = self.registration_controls()
        registration.save(True, 'PC', 'Country', 'City')
        self.journal.installation_id = registration.installation_id
        before = self.journal.record('before_revoke')
        with patch.object(registration, 'send') as send:
            dialog.skip()
            controller.send()
            send.assert_not_called()
        after = self.journal.record('after_revoke')
        self.assertEqual(before['installation_id'], registration.installation_id)
        self.assertIsNone(after['installation_id'])
        self.assertFalse(Registration(self.temp.name).consented)
        lines = [json.loads(line) for line in self.journal.path.read_text(encoding='utf-8').splitlines()]
        self.assertTrue(all(item['installation_id'] is None for item in lines[1:]))

    def test_registration_heartbeat_runs_every_900_seconds_only_after_consent(self):
        registration, controller, _ = self.registration_controls()
        self.journal.configure_sharing(False, 'https://djiservicetool.com/api/osdss/diagnostics')
        clock = [1000.]
        with patch('diagnostics_panel.time.monotonic', side_effect=lambda: clock[0]), \
             patch.object(registration, 'send', return_value={'accepted': True}) as send, \
             patch.object(self.journal, 'send_pending', return_value=0) as pending:
            controller.send()
            send.assert_not_called()
            registration.save(True, 'PC', '', '')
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
        registration.save(True, 'PC', '', '')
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

    def test_first_prompt_reject_declines_and_does_not_repeat(self):
        registration, _, dialog = self.registration_controls()
        dialog.reject()
        self.assertTrue(registration.prompted)
        self.assertFalse(registration.consented)
        self.assertIsNone(self.journal.installation_id)

    def test_first_prompt_can_close_after_preference_file_failure(self):
        registration, _, dialog = self.registration_controls()
        dialog.show()
        self.app.processEvents()
        with patch.object(registration, 'save', side_effect=OSError('Preferences cannot be saved')):
            dialog.reject()
        self.assertFalse(dialog.isVisible())
        self.assertFalse(registration.consented)
        self.assertIsNone(self.journal.installation_id)

    def test_main_prompts_once_without_starting_detection(self):
        from main import ReferenceWindow
        registration = Registration(self.temp.name)
        with patch('drone_service.device_detection.detect_device', side_effect=AssertionError('No hardware query')):
            window = ReferenceWindow('tr', auto_detect=False, journal=self.journal, registration=registration)
            self.dialogs.append(window)
            self.controllers.append(window.uploader)
            fake = Mock()
            fake.exec.side_effect = lambda: registration.save(False, '', '', '')
            with patch('diagnostics_panel.RegistrationDialog', return_value=fake) as constructor:
                window.first_registration()
                window.first_registration()
            self.assertEqual(constructor.call_count, 1)
            fake.deleteLater.assert_called_once()
            self.assertFalse(window.detection_timer.isActive())

    def test_main_close_waits_for_upload_worker_then_closes(self):
        from main import ReferenceWindow
        registration = Registration(self.temp.name)
        registration.save(True, 'PC', '', '')
        self.journal.configure_sharing(False, 'https://djiservicetool.com/api/osdss/diagnostics')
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
