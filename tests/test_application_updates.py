"""Source-update comparison with fake HTTP only; no installer or real network."""
import io
import json
from pathlib import Path
import tempfile
import sys
import unittest
from unittest.mock import patch
from urllib.error import HTTPError

from drone_service.application_updates import API, REPOSITORY, build_identity, check_updates, customer_package_url
from drone_service.diagnostics import NoRedirect

CURRENT = 'a' * 40
LATEST = 'b' * 40


class Response(io.BytesIO):
    def __init__(self, body, *, etag='"v1"', status=200):
        super().__init__(body if isinstance(body, bytes) else json.dumps(body).encode())
        self.headers = {'ETag': etag}
        self.status = status


class Opener:
    def __init__(self, *responses):
        self.responses, self.requests = list(responses), []
    def open(self, request, timeout):
        self.requests.append((request, timeout))
        if not self.responses:
            raise AssertionError('Unexpected HTTP request')
        result = self.responses.pop(0)
        if isinstance(result, Exception):
            raise result
        return result


class ApplicationUpdateTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.cache = self.root / 'updates.json'

    def seed(self, **values):
        data = {'status': 'current', 'current_commit': CURRENT, 'latest_commit': CURRENT,
                'checked_at': 1000, 'etag': '"old"', 'url': REPOSITORY + '/commits/main', **values}
        self.cache.write_text(json.dumps(data))
        return data

    def test_customer_package_link_validates_build_and_uses_fixed_download_domain(self):
        expected = 'https://djiservicetool.com/api/download/customer.exe'
        self.assertEqual(customer_package_url(version='0.1.0-alpha.4'), expected)
        self.assertEqual(customer_package_url(), expected)
        manifest = {'application': 'OSDSS-Service-Test', 'platform': 'windows-x64',
                    'source_repository': REPOSITORY, 'version': '0.2.0-alpha.1',
                    'download_url': 'https://untrusted.invalid/file.exe'}
        (self.root / 'build-manifest.json').write_text(json.dumps(manifest))
        with patch('drone_service.application_updates.build_opener', side_effect=AssertionError('No network')):
            url = customer_package_url(self.root)
        self.assertEqual(url, expected)
        self.assertNotIn('latest', url)
        self.assertNotIn('file.exe', url)

    def test_customer_package_link_rejects_unsafe_versions_and_invalid_manifest(self):
        for version in ('../next', '1.2.3/evil', '1.2.3?x=1', 'https://other.invalid', '', 3, '1.2.3\n', 'v1.2.3'):
            with self.subTest(version=version), self.assertRaises(ValueError):
                customer_package_url(version=version)
        with self.assertRaises(ValueError):
            customer_package_url(self.root)
        for manifest in ({'version': '1.2.3'}, [], {'application': 'other', 'platform': 'windows-x64',
                                                'source_repository': REPOSITORY, 'version': '1.2.3'},
                         {'application': 'OSDSS-Service-Test', 'platform': 'windows-x64',
                          'source_repository': 'https://untrusted.invalid/OSDSS', 'version': '1.2.3'},
                         {'application': 'OSDSS-Service-Test', 'platform': 'other-platform',
                          'source_repository': REPOSITORY, 'version': '1.2.3'}):
            (self.root / 'build-manifest.json').write_text(json.dumps(manifest))
            with self.subTest(manifest=manifest), self.assertRaises(ValueError):
                customer_package_url(self.root)

    def test_missing_or_invalid_build_identity_does_not_start_network(self):
        self.assertIsNone(build_identity(self.root))
        for value in (None, '', 'not a SHA', 'A' * 40):
            with self.subTest(value=value):
                opener = Opener()
                result = check_updates(value, self.cache, opener=opener)
                self.assertEqual(result['status'], 'unknown')
                self.assertFalse(opener.requests)
        for manifest in ({}, {'source_commit': 'invalid'}, [], None):
            with self.subTest(manifest=manifest):
                (self.root / 'build-manifest.json').write_text(json.dumps(manifest))
                self.assertIsNone(build_identity(self.root))
        (self.root / 'build-manifest.json').write_text(json.dumps({'source_commit': CURRENT}))
        self.assertEqual(build_identity(self.root), CURRENT)

    def test_onefile_uses_embedded_identity_without_a_sidecar_manifest(self):
        extraction = self.root / 'extracted'
        executable_dir = self.root / 'copied-exe-only'
        extraction.mkdir()
        executable_dir.mkdir()
        manifest = {'application': 'OSDSS-Service-Test', 'platform': 'windows-x64',
                    'source_repository': REPOSITORY, 'version': '0.1.0-alpha.8', 'source_commit': CURRENT}
        (extraction / 'build-manifest.json').write_text(json.dumps(manifest))
        with patch.object(sys, 'frozen', True, create=True), \
             patch.object(sys, '_osdss_service_onefile', True, create=True), \
             patch.object(sys, '_MEIPASS', str(extraction), create=True):
            self.assertEqual(build_identity(executable_dir), CURRENT)
            self.assertEqual(customer_package_url(executable_dir), 'https://djiservicetool.com/api/download/customer.exe')
            (executable_dir / 'build-manifest.json').write_text(json.dumps({'source_commit': LATEST}))
            self.assertEqual(build_identity(executable_dir), CURRENT)

    def test_same_commit_is_current_and_cache_contains_real_checked_identity(self):
        opener = Opener(Response({'object': {'sha': CURRENT}}))
        result = check_updates(CURRENT, self.cache, opener=opener, now=1000)
        self.assertEqual(result['status'], 'current')
        self.assertEqual(result['latest_commit'], CURRENT)
        self.assertEqual(json.loads(self.cache.read_text()), result)
        self.assertEqual(opener.requests[0][0].full_url, API + '/git/ref/heads/main')
        self.assertEqual(opener.requests[0][1], 8)

    def test_ahead_source_is_available_only_after_compare_evidence(self):
        opener = Opener(Response({'object': {'sha': LATEST}}), Response({'status': 'ahead'}))
        result = check_updates(CURRENT, self.cache, opener=opener, now=1000)
        self.assertEqual(result['status'], 'available')
        self.assertEqual(result['url'], REPOSITORY + '/compare/' + CURRENT + '...' + LATEST)
        self.assertEqual(opener.requests[1][0].full_url, API + '/compare/' + CURRENT + '...' + LATEST + '?per_page=1&page=2')
        self.assertEqual(len(opener.requests), 2)

    def test_behind_or_diverged_does_not_claim_a_new_update(self):
        for relation, expected in (('behind', 'unknown'), ('diverged', 'unknown'), ('identical', 'current')):
            with self.subTest(relation=relation):
                if self.cache.exists():
                    self.cache.unlink()
                result = check_updates(CURRENT, self.cache,
                    opener=Opener(Response({'object': {'sha': LATEST}}), Response({'status': relation})), now=1000)
                self.assertEqual(result['status'], expected)

    def test_fifteen_minute_cache_avoids_network(self):
        cached = self.seed()
        opener = Opener()
        self.assertEqual(check_updates(CURRENT, self.cache, opener=opener, now=1899), cached)
        self.assertFalse(opener.requests)

    def test_expired_cache_uses_etag_and_304_refreshes_timestamp(self):
        self.seed()
        response = HTTPError(API + '/git/ref/heads/main', 304, 'Not Modified', {}, None)
        opener = Opener(response)
        result = check_updates(CURRENT, self.cache, opener=opener, now=1900)
        self.assertEqual(result['status'], 'current')
        self.assertEqual(result['checked_at'], 1900)
        self.assertEqual(opener.requests[0][0].get_header('If-none-match'), '"old"')

    def test_changed_local_identity_does_not_reuse_another_build_cache(self):
        self.seed()
        opener = Opener(Response({'object': {'sha': LATEST}}))
        result = check_updates(LATEST, self.cache, opener=opener, now=1100)
        self.assertEqual(result['status'], 'current')
        self.assertEqual(result['current_commit'], LATEST)
        self.assertIsNone(opener.requests[0][0].get_header('If-none-match'))

    def test_bad_cache_json_shape_is_ignored_and_refetched(self):
        for bad in ('not json', '[]', 'null', '42'):
            with self.subTest(bad=bad):
                self.cache.write_text(bad)
                opener = Opener(Response({'object': {'sha': CURRENT}}))
                self.assertEqual(check_updates(CURRENT, self.cache, opener=opener, now=1000)['status'], 'current')
                self.assertEqual(len(opener.requests), 1)

    def test_untrusted_cached_result_cannot_be_resurrected_by_304(self):
        for invalid in ({'url': 'https://evil.example/update'}, {'status': 'pretend-success'}, {'latest_commit': 'not-a-sha'}):
            with self.subTest(invalid=invalid):
                self.seed(**invalid)
                opener = Opener(HTTPError(API + '/git/ref/heads/main', 304, 'Not Modified', {}, None))
                with self.assertRaises(Exception):
                    check_updates(CURRENT, self.cache, opener=opener, now=2000)
                self.assertIsNone(opener.requests[0][0].get_header('If-none-match'))

    def test_bad_response_and_transient_failure_keep_previous_cache(self):
        self.seed()
        original = self.cache.read_bytes()
        for response in (Response({'object': {'sha': 'invalid'}}), Response(b'not JSON'),
                         Response(b'x' * (512 * 1024 + 1)),
                         HTTPError(API, 403, 'Rate limited', {}, None), OSError('Offline')):
            with self.subTest(response=response), self.assertRaises(Exception):
                check_updates(CURRENT, self.cache, opener=Opener(response), now=2000)
            self.assertEqual(self.cache.read_bytes(), original)

    def test_default_transport_rejects_redirects_and_never_requests_an_installer(self):
        opener = Opener(Response({'object': {'sha': CURRENT}}))
        with patch('drone_service.application_updates.build_opener', return_value=opener) as build:
            result = check_updates(CURRENT, self.cache, now=1000)
        self.assertEqual(result['status'], 'current')
        self.assertIsInstance(build.call_args.args[0], NoRedirect)
        self.assertEqual([r.full_url for r, _ in opener.requests], [API + '/git/ref/heads/main'])
        self.assertTrue(all(r.get_method() == 'GET' for r, _ in opener.requests))


if __name__ == '__main__':
    unittest.main()
