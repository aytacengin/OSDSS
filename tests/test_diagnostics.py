"""Persisted diagnostics/consent tests with local temp files and fake HTTPS only."""
from datetime import datetime
import io
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import Mock, patch
import zipfile

from drone_service.diagnostics import Journal, NoRedirect, outcome, redact, validate_endpoint
from drone_service.installation_registration import Registration

ENDPOINT = 'https://djiservicetool.com/api/osdss-diagnostics.php'
PRODUCTION_ENDPOINT = 'https://djiservicetool.com/api/osdss/diagnostics'
CONTEXT = {'profile_id': 'mini-3-pro', 'model_code': 'WM162',
           'firmware_version': '01.00.0700', 'firmware_status': 'read',
           'firmware_source': 'duml:00/4f:firmware@formal',
           'firmware_observed_at': '2026-12-06T12:00:00.000+00:00'}


class Response(io.BytesIO):
    def __init__(self, body, status=200):
        super().__init__(json.dumps(body).encode() if not isinstance(body, bytes) else body)
        self.status = status


class Opener:
    def __init__(self, handler):
        self.handler, self.requests = handler, []
    def open(self, request, timeout):
        self.requests.append((request, timeout))
        result = self.handler(request)
        if isinstance(result, Exception):
            raise result
        return result


class DiagnosticTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.journal = Journal(self.root, source_commit='a' * 40, language='tr')

    def events(self, journal=None):
        return [json.loads(line) for line in (journal or self.journal).path.read_text(encoding='utf-8').splitlines()]

    def queue(self, count=2):
        self.journal.configure_sharing(True, ENDPOINT)
        return [self.journal.record('test', context=CONTEXT) for _ in range(count)]

    def test_default_endpoint_prefills_new_settings_without_enabling_either_consent(self):
        with patch('drone_service.diagnostics.build_opener', side_effect=AssertionError('No network')), \
             patch('drone_service.installation_registration.build_opener', side_effect=AssertionError('No network')):
            journal = Journal(self.root, default_endpoint=PRODUCTION_ENDPOINT)
            registration = Registration(self.root)
            self.assertEqual(journal.endpoint, PRODUCTION_ENDPOINT)
            self.assertFalse(journal.sharing)
            self.assertFalse(registration.consented)
            journal.record('new_installation')
            self.assertEqual(journal.pending_count, 0)
            self.assertEqual(journal.send_pending(), 0)
            self.assertIsNone(registration.send(journal.endpoint))
        self.assertFalse((self.root / 'diagnostics-settings.json').exists())
        self.assertEqual(Journal(self.root).endpoint, '')

    def test_default_does_not_replace_saved_custom_blank_or_enabled_preferences(self):
        path = self.root / 'diagnostics-settings.json'
        for sharing, endpoint in ((False, ENDPOINT), (False, ''), (True, ENDPOINT)):
            with self.subTest(sharing=sharing, endpoint=endpoint):
                original = json.dumps({'sharing': sharing, 'endpoint': endpoint}).encode()
                path.write_bytes(original)
                journal = Journal(self.root, default_endpoint=PRODUCTION_ENDPOINT)
                self.assertEqual(journal.endpoint, endpoint)
                self.assertEqual(journal.sharing, sharing)
                self.assertEqual(path.read_bytes(), original)

    def test_default_does_not_hide_invalid_or_unreadable_settings(self):
        path = self.root / 'diagnostics-settings.json'
        for content in ('not json', '[]', '{"sharing": "yes", "endpoint": ""}',
                        '{"sharing": true, "endpoint": "https://evil.example/collect"}'):
            with self.subTest(content=content):
                path.write_text(content)
                journal = Journal(self.root, default_endpoint=PRODUCTION_ENDPOINT)
                self.assertEqual(journal.endpoint, '')
                self.assertFalse(journal.sharing)
                self.assertIsNotNone(journal.last_error)
                self.assertEqual(path.read_text(), content)
        with patch.object(Path, 'read_text', side_effect=PermissionError('Settings unavailable')):
            journal = Journal(self.root, default_endpoint=PRODUCTION_ENDPOINT)
        self.assertEqual(journal.endpoint, '')
        self.assertFalse(journal.sharing)
        self.assertIsNotNone(journal.last_error)

    def test_invalid_default_address_is_rejected_without_enabling_sharing(self):
        journal = Journal(self.root, default_endpoint='http://djiservicetool.com/api/osdss/diagnostics')
        self.assertEqual(journal.endpoint, '')
        self.assertFalse(journal.sharing)
        self.assertIsNotNone(journal.last_error)

    def test_operation_start_and_finish_persist_correlated_identity_and_duration(self):
        with patch('drone_service.diagnostics.time.monotonic', side_effect=[10., 10.125]):
            operation = self.journal.begin('parameters-read', context=CONTEXT)
            operation.finish({'result': {'ok': True, 'value': 123}})
        start, finish = self.events()
        self.assertEqual([start['event'], finish['event']], ['operation_started', 'operation_finished'])
        self.assertEqual(start['operation_id'], finish['operation_id'])
        self.assertEqual(start['started_at'], finish['started_at'])
        self.assertEqual(finish['duration_ms'], 125)
        self.assertEqual(finish['status'], 'success')
        self.assertEqual(start['model_code'], 'WM162')
        self.assertEqual(finish['firmware_version'], CONTEXT['firmware_version'])
        self.assertEqual(finish['firmware_observed_at'], CONTEXT['firmware_observed_at'])
        self.assertIsNotNone(datetime.fromisoformat(finish['timestamp']).tzinfo)
        operation.finish({'ok': False})
        self.assertEqual(len(self.events()), 2)

    def test_unverified_and_cancelled_are_never_success_or_failed_observations(self):
        for result, code, expected in [
            ({'status': 'unverified', 'ok': False}, 3, 'unverified'),
            ({'status': 'unknown'}, 0, 'unverified'),
            ({'status': 'cancelled', 'ok': False}, 130, 'cancelled'),
            ({'ok': False, 'reason': 'cancelled'}, 3, 'cancelled'),
            ({'ok': False, 'reason': 'stop_failed'}, 3, 'failed'),
        ]:
            with self.subTest(result=result):
                self.assertEqual(outcome({'result': result}, code), expected)

    def test_exception_uses_refreshed_firmware_context_without_serial_or_raw_result(self):
        operation = self.journal.begin('parameters-write', context={**CONTEXT, 'firmware_version': '01.00.0600'})
        try:
            raise OSError('Disconnected; camera_serial: SERIAL_SECRET token=TOKEN_SECRET')
        except OSError as error:
            error.device_context = {**CONTEXT, 'serial_number': 'SN_SECRET', 'raw_payload': 'RAW_SECRET'}
            operation.finish(error=error)
        finish = self.events()[-1]
        self.assertEqual(finish['status'], 'failed')
        self.assertEqual(finish['firmware_version'], '01.00.0700')
        self.assertEqual(finish['error']['type'], 'OSError')
        self.assertTrue(finish['error']['stack'])
        self.assertEqual(finish['error']['stack'][-1]['file'], Path(__file__).name)
        text = json.dumps(finish)
        for secret in ('SERIAL_SECRET', 'TOKEN_SECRET', 'SN_SECRET', 'RAW_SECRET'):
            self.assertNotIn(secret, text)

    def test_summary_excludes_parameter_values_raw_packets_sn_and_local_paths(self):
        operation = self.journal.begin('parameters-read', context=CONTEXT)
        operation.finish({'result': {'status': 'ok', 'ok': True,
            'parameter_count': 12, 'value': 'PARAMETER_SECRET',
            'raw_frame': 'PACKET_SECRET', 'camera_serial': 'SERIAL_SECRET',
            'output': r'C:\private\FILE_SECRET.json', 'data': {'secret': 'DATA_SECRET'}}})
        finish = self.events()[-1]
        self.assertEqual(finish['summary'], {'status': 'ok', 'ok': True, 'parameter_count': 12})
        self.assertNotIn('_SECRET', json.dumps(finish))

    def test_failed_version_read_does_not_keep_a_previous_version(self):
        entry = self.journal.record('observation', context={**CONTEXT, 'firmware_status': 'unavailable'})
        self.assertIsNone(entry['firmware_version'])

    def test_redaction_limits_errors_and_removes_common_secrets(self):
        message = ('token=TOKEN_SECRET password=PASSWORD_SECRET serial_number=SN_SECRET '
                   'mail@example.com https://example.com/PRIVATE_PATH '
                   '0123456789abcdef0123456789abcdef C:\\Users\\private\\record.txt')
        result = redact(message)
        for item in ('TOKEN_SECRET', 'PASSWORD_SECRET', 'SN_SECRET', 'mail@example.com',
                     'example.com', '0123456789abcdef0123456789abcdef', 'private'):
            self.assertNotIn(item, result)
        self.assertLessEqual(len(redact('x' * 10000)), 700)

    def test_rotation_is_bounded_export_is_readable_and_does_not_clobber(self):
        journal = Journal(self.root / 'rotation', max_bytes=4096)
        for _ in range(60):
            journal.record('observation', context=CONTEXT)
        files = list(journal.log_dir.iterdir())
        self.assertLessEqual(len(files), 5)
        self.assertTrue(any(p.name.endswith('.4') for p in files))
        self.assertTrue(all(path.stat().st_size <= 4096 for path in files))
        output = self.root / 'report.zip'
        journal.export(output)
        with zipfile.ZipFile(output) as archive:
            self.assertIn('report.json', archive.namelist())
            self.assertEqual(json.loads(archive.read('report.json'))['session_id'], journal.session_id)
            for name in archive.namelist():
                self.assertNotIn('/', name)
                if name != 'report.json':
                    self.assertTrue(all(json.loads(line)['session_id'] == journal.session_id for line in archive.read(name).splitlines()))
        original = output.read_bytes()
        with self.assertRaises(FileExistsError):
            journal.export(output)
        self.assertEqual(output.read_bytes(), original)

    def test_no_network_or_upload_queue_before_explicit_opt_in(self):
        with patch('drone_service.diagnostics.build_opener', side_effect=AssertionError('No network allowed')):
            self.journal.record('operation', context=CONTEXT)
            self.assertEqual(self.journal.pending_count, 0)
            self.assertEqual(self.journal.send_pending(), 0)
            self.journal.configure_sharing(True, ENDPOINT)
            self.journal.record('operation', context=CONTEXT)
            self.assertEqual(self.journal.pending_count, 1)
            self.journal.configure_sharing(False, ENDPOINT)
            self.assertEqual(self.journal.send_pending(), 0)
            self.assertEqual(self.journal.pending_count, 1)

    def test_pending_reports_survive_reopen_without_automatic_sending(self):
        self.queue(2)
        with patch('drone_service.diagnostics.build_opener', side_effect=AssertionError('No network allowed')):
            reopened = Journal(self.root)
        self.assertTrue(reopened.sharing)
        self.assertEqual(reopened.pending_count, 2)
        self.assertNotEqual(reopened.session_id, self.journal.session_id)

    def test_partial_ack_deletes_only_acknowledged_ids(self):
        items = self.queue(2)
        accepted = items[0]['event_id']
        opener = Opener(lambda request: Response({'accepted_event_ids': [accepted]}))
        self.assertEqual(self.journal.send_pending(opener=opener), 1)
        self.assertEqual(self.journal.pending_count, 1)
        request, timeout = opener.requests[0]
        self.assertEqual(request.full_url, ENDPOINT)
        self.assertEqual(request.get_method(), 'POST')
        self.assertEqual(timeout, 8)
        sent = json.loads(request.data)['events']
        self.assertEqual({event['event_id'] for event in sent}, {item['event_id'] for item in items})
        remaining = json.loads(next((self.root / 'outbox').glob('*.json')).read_text())
        self.assertNotEqual(remaining['event_id'], accepted)
        opener = Opener(lambda request: Response({'accepted_event_ids': [event['event_id'] for event in json.loads(request.data)['events']]}))
        self.assertEqual(self.journal.send_pending(opener=opener), 1)
        self.assertEqual(self.journal.pending_count, 0)

    def test_invalid_ack_and_transient_failures_retain_the_whole_queue(self):
        self.queue(2)
        original = {path.name: path.read_bytes() for path in (self.root / 'outbox').glob('*.json')}
        for response in (Response(b'not JSON'), Response({'accepted_event_ids': ['not-sent']}),
                         Response({'accepted_event_ids': 'wrong type'}), Response({}, status=503),
                         OSError('Temporary connection failure')):
            with self.subTest(response=response):
                with self.assertRaises(Exception):
                    self.journal.send_pending(opener=Opener(lambda request, value=response: value))
                self.assertEqual({path.name: path.read_bytes() for path in (self.root / 'outbox').glob('*.json')}, original)
                self.assertIsNotNone(self.journal.last_share_error)

    def test_endpoint_whitelist_https_and_redirect_denial(self):
        self.assertEqual(validate_endpoint(ENDPOINT), ENDPOINT)
        for endpoint in ('http://djiservicetool.com/api/log', 'https://evil.example/api/log',
                         'https://djiservicetool.com.evil.example/api/log',
                         'https://user:pw@djiservicetool.com/api/log',
                         'https://djiservicetool.com:444/api/log',
                         'https://djiservicetool.com/api/log?token=secret'):
            with self.subTest(endpoint=endpoint), self.assertRaises(ValueError):
                validate_endpoint(endpoint)
        with self.assertRaises(ValueError):
            NoRedirect().redirect_request(None, None, 302, 'Moved', {}, 'https://djiservicetool.com/other')
        self.queue(1)
        transport = Opener(lambda request: Response({'accepted_event_ids': []}))
        with patch('drone_service.diagnostics.build_opener', return_value=transport) as build:
            self.assertEqual(self.journal.send_pending(), 0)
        self.assertIsInstance(build.call_args.args[0], NoRedirect)
        self.assertEqual(self.journal.pending_count, 1)


if __name__ == '__main__':
    unittest.main()
