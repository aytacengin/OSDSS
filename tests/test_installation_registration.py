"""Local consent/identity persistence and synthetic HTTP registration tests."""
import io
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
import uuid

from drone_service.diagnostics import NoRedirect
from drone_service.installation_registration import Registration, HEARTBEAT_INTERVAL_SECONDS, MAX_ACK_BYTES

ENDPOINT = 'https://djiservicetool.com/api/osdss-diagnostics.php'


class Response(io.BytesIO):
    def __init__(self, body, status=200):
        super().__init__(body if isinstance(body, bytes) else json.dumps(body).encode())
        self.status = status


class Opener:
    def __init__(self, callback):
        self.callback, self.requests = callback, []
    def open(self, request, timeout):
        self.requests.append((request, timeout))
        result = self.callback(request)
        if isinstance(result, Exception):
            raise result
        return result


class RegistrationTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.registration = Registration(self.root)

    def accept(self):
        self.registration.save(True, 'Teknik Servis', 'Türkiye', 'İstanbul')

    def valid_ack(self, request):
        return Response({'schema_version': 1, 'accepted': True,
                         'installation_id': json.loads(request.data)['registration']['installation_id'],
                         'server_timestamp': '2026-12-06T12:00:00Z'})

    def test_default_is_unprompted_opt_out_and_uuid_survives_reopen(self):
        identifier = self.registration.installation_id
        self.assertEqual(uuid.UUID(identifier).version, 4)
        self.assertFalse(self.registration.consented)
        self.assertFalse(self.registration.prompted)
        self.assertEqual(self.registration.computer_name, '')
        self.assertEqual(Registration(self.root).installation_id, identifier)
        self.assertEqual(HEARTBEAT_INTERVAL_SECONDS, 900)

    def test_construction_save_and_declined_send_never_open_network(self):
        with patch('drone_service.installation_registration.build_opener', side_effect=AssertionError('No network')):
            registration = Registration(self.root)
            registration.save(False, '', '', '')
            self.assertTrue(registration.prompted)
            self.assertIsNone(registration.send(ENDPOINT, 'a' * 40))
            registration.save(True, 'PC', '', '')
            self.assertIsNone(registration.send('', 'a' * 40))
            self.assertIsNone(registration.send(None))

    def test_only_consent_fields_are_sent_and_heartbeat_reuses_installation_id(self):
        self.accept()
        opener = Opener(self.valid_ack)
        first = self.registration.send(ENDPOINT, 'a' * 40, opener=opener)
        second = self.registration.send(ENDPOINT, 'a' * 40, opener=opener)
        self.assertEqual(first['installation_id'], second['installation_id'])
        request, timeout = opener.requests[0]
        self.assertEqual(request.get_method(), 'POST')
        self.assertEqual(request.full_url, ENDPOINT)
        self.assertEqual(timeout, 8)
        registration = json.loads(request.data)['registration']
        self.assertEqual(set(registration), {'installation_id', 'computer_name', 'country', 'city',
                                            'location_source', 'app_version', 'source_commit'})
        self.assertEqual(registration['country'], 'Türkiye')
        self.assertEqual(registration['city'], 'İstanbul')
        self.assertEqual(registration['location_source'], 'user')
        self.assertNotIn('timestamp', registration)  # Server owns first/last seen time.
        self.assertEqual(len(opener.requests), 2)

    def test_disabling_persisted_consent_stops_even_an_older_instance(self):
        self.accept()
        older = Registration(self.root)
        self.registration.save(False, '', '', '')
        opener = Opener(lambda request: AssertionError('Must not send'))
        self.assertIsNone(older.send(ENDPOINT, opener=opener))
        self.assertFalse(opener.requests)
        self.assertFalse(older.consented)
        self.assertEqual(older.installation_id, self.registration.installation_id)

    def test_consent_and_unicode_field_bounds_validate_before_replacing_state(self):
        original = self.registration.path.read_bytes()
        for values in (('true', '', '', ''), (True, 'x' * 121, '', ''),
                       (True, '', 'ü' * 81, ''), (True, '', '', 'x' * 121),
                       (True, 'PC\nsecret', '', ''), (True, '', '', 'X\x00Y'),
                       (True, None, '', '')):
            with self.subTest(values=values), self.assertRaises(ValueError):
                self.registration.save(*values)
            self.assertEqual(self.registration.path.read_bytes(), original)
        self.registration.save(True, ' 名称 ', ' Türkiye ', ' İstanbul ')
        reopened = Registration(self.root)
        self.assertEqual(reopened.computer_name, '名称')
        self.assertTrue(reopened.prompted)

    def test_failed_atomic_save_preserves_previous_choice_and_cleans_own_tempfile(self):
        original = self.registration.path.read_bytes()
        with patch('drone_service.installation_registration.Path.replace', side_effect=OSError('Disk unavailable')):
            with self.assertRaises(OSError):
                self.registration.save(True, 'PC', 'Country', 'City')
        self.assertEqual(self.registration.path.read_bytes(), original)
        self.assertEqual(list(self.root.glob('.registration-*.tmp')), [])
        self.assertFalse(Registration(self.root).consented)

    def test_invalid_existing_registration_is_not_replaced_or_treated_as_consent(self):
        for content in ('[]', 'null', '{bad', json.dumps({'schema_version': 1, 'installation_id': 'not-uuid'})):
            with self.subTest(content=content):
                self.registration.path.write_text(content)
                with self.assertRaises(ValueError):
                    Registration(self.root)
                self.assertEqual(self.registration.path.read_text(), content)

    def test_foreign_or_negative_ack_and_transient_failure_preserve_state(self):
        self.accept()
        original = self.registration.path.read_bytes()
        for body in ({'schema_version': 1, 'accepted': True, 'installation_id': str(uuid.uuid4())},
                     {'schema_version': 1, 'accepted': False, 'installation_id': self.registration.installation_id},
                     {'schema_version': True, 'accepted': True, 'installation_id': self.registration.installation_id},
                     {}, [], b'not json', b'x' * (MAX_ACK_BYTES + 1)):
            with self.subTest(body=str(body)[:80]), self.assertRaises(ValueError):
                self.registration.send(ENDPOINT, opener=Opener(lambda request, value=body: Response(value)))
            self.assertEqual(self.registration.path.read_bytes(), original)
        for failure in (OSError('Temporary error'), Response({}, status=503)):
            with self.assertRaises((OSError, ValueError)):
                self.registration.send(ENDPOINT, opener=Opener(lambda request, value=failure: value))
            self.assertEqual(self.registration.path.read_bytes(), original)

    def test_https_whitelist_no_redirect_and_invalid_build_hash_prevent_send(self):
        self.accept()
        opener = Opener(self.valid_ack)
        for endpoint in ('http://djiservicetool.com/api/log', 'https://evil.example/log',
                         'https://djiservicetool.com.evil.example/log'):
            with self.subTest(endpoint=endpoint), self.assertRaises(ValueError):
                self.registration.send(endpoint, opener=opener)
        with self.assertRaises(ValueError):
            self.registration.send(ENDPOINT, source_commit='not-a-hash', opener=opener)
        self.assertFalse(opener.requests)
        with patch('drone_service.installation_registration.build_opener', return_value=opener) as factory:
            self.registration.send(ENDPOINT)
        self.assertIsInstance(factory.call_args.args[0], NoRedirect)
        with self.assertRaises(ValueError):
            factory.call_args.args[0].redirect_request(None, None, 302, 'Redirect', {}, 'https://evil.example/log')


if __name__ == '__main__':
    unittest.main()
