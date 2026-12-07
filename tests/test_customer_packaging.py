"""Customer bootstrap and distributable provenance, without USB or network."""
import builtins
import contextlib
import hashlib
import importlib.util
import io
import json
from pathlib import Path
import sys
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import patch
import zipfile

ROOT = Path(__file__).resolve().parents[1]


def load(name, relative):
    spec = importlib.util.spec_from_file_location(name, ROOT / relative)
    module = importlib.util.module_from_spec(spec)
    with patch.object(sys, 'path', list(sys.path)):
        spec.loader.exec_module(module)
    return module


entry = load('customer_bootstrap_test', 'apps/usb-bridge-customer/main.py')
build = load('customer_packaging_test', 'tools/build_usb_bridge_customer.py')


class CustomerBootstrapTests(unittest.TestCase):
    def test_support_bootstraps_dispatch_without_loading_qt(self):
        real_import = builtins.__import__
        def no_qt(name, *args, **kwargs):
            if name.startswith('PySide6') or name == 'usb_bridge_panel':
                raise AssertionError('Setup must not create the UI')
            return real_import(name, *args, **kwargs)
        for flag, module, function in (
            ('--install-usb-support', 'drone_service.usb_bridge_setup', 'run_support_install'),
            ('--support-install-coordinator', 'drone_service.usb_bridge_runtime', 'run_support_install_coordinator'),
        ):
            calls = []
            fake = SimpleNamespace(**{function: lambda role: calls.append(role) or 37})
            with self.subTest(flag=flag), patch.dict(sys.modules, {module: fake}), \
                 patch('builtins.__import__', side_effect=no_qt):
                self.assertEqual(entry.main([flag, 'server']), 37)
                self.assertEqual(calls, ['server'])

    def test_setup_cannot_be_triggered_by_offline_or_export_invocation(self):
        for flag in ('--install-usb-support', '--support-install-coordinator'):
            for offline in (['--demo'], ['--screenshot', 'unused.png'], ['--self-check', 'unused.json'],
                            ['--export-compliance', 'unused.zip']):
                with self.subTest(flag=flag, offline=offline), contextlib.redirect_stderr(io.StringIO()), \
                     self.assertRaises(SystemExit) as error:
                    entry.main([flag, 'server', *offline])
                self.assertEqual(error.exception.code, 2)

    def test_metadata_and_export_use_embedded_root_and_preserve_existing_file(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            payload = b'corresponding sources and original notices'
            (root / 'customer-compliance.zip').write_bytes(payload)
            metadata = {'application': 'OSDSS-Customer', 'layout': 'onefile',
                        'compliance_archive': {'size_bytes': len(payload), 'sha256': hashlib.sha256(payload).hexdigest()}}
            (root / 'customer-package.json').write_text(json.dumps(metadata), encoding='utf-8')
            target = root / 'export' / 'compliance.zip'
            with patch.object(entry, 'ROOT', root):
                self.assertEqual(entry.packaged_metadata(), metadata)
                entry.export_compliance(target)
                self.assertEqual(target.read_bytes(), payload)
                with self.assertRaises(FileExistsError):
                    entry.export_compliance(target)
                self.assertEqual(target.read_bytes(), payload)
                (root / 'customer-compliance.zip').write_bytes(b'changed')
                with self.assertRaisesRegex(RuntimeError, 'integrity'):
                    entry.packaged_metadata()


class CustomerBuildTests(unittest.TestCase):
    def test_build_output_cannot_overwrite_source_directories(self):
        for folder in (ROOT, Path(ROOT.anchor), ROOT / 'src', ROOT / 'apps/nested', ROOT / 'tools'):
            with self.subTest(folder=folder), self.assertRaises(ValueError):
                build.validate_output(folder)
        self.assertEqual(build.validate_output(ROOT / '.test-output/customer'),
                         (ROOT / '.test-output/customer').resolve())

    def test_release_requires_exact_revision_and_smoke_cannot_claim_it(self):
        for args in ([], ['--source-commit', 'main'], ['--source-commit', 'a' * 39],
                     ['--smoke', '--source-commit', 'a' * 40], ['--smoke', '--version', '../bad']):
            with self.subTest(args=args), patch.object(build, 'verify_environment') as environment, \
                 contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit):
                build.main(args)
            environment.assert_not_called()

    def test_compliance_contains_sources_and_notices_and_no_private_paths(self):
        with tempfile.TemporaryDirectory() as temporary:
            output = Path(temporary)
            def licenses(destination):
                destination.mkdir(parents=True)
                (destination / 'COPYING').write_text('Original license', encoding='utf-8')
                return {'distributions': [{'name': 'fixture'}]}
            def sources(destination, epoch):
                with zipfile.ZipFile(destination, 'w') as archive:
                    archive.writestr('apps/usb-bridge-customer/main.py', '# source')
                return [{'path': 'apps/usb-bridge-customer/main.py', 'sha256': 'fixture'}]
            with patch.object(build, 'collect_licenses', side_effect=licenses), \
                 patch.object(build, 'source_snapshot', side_effect=sources):
                metadata = build.create_compliance(output, version='0.1.0-alpha.4', source_commit=None,
                                                   smoke=True, epoch=build.SOURCE_EPOCH)
            self.assertFalse(metadata['publication_ready'])
            self.assertFalse(metadata['sidecar_files_required'])
            self.assertNotIn(str(output), json.dumps(metadata))
            self.assertEqual(metadata, json.loads((output / 'prepared/customer-package.json').read_text('utf-8')))
            self.assertEqual(build.sha256(output / 'customer-compliance.zip'),
                             metadata['compliance_archive']['sha256'])
            with zipfile.ZipFile(output / 'customer-compliance.zip') as archive:
                self.assertEqual(set(archive.namelist()), {'application-source.zip', 'LICENSES/COPYING'})
                self.assertEqual(archive.read('LICENSES/COPYING'), b'Original license')


if __name__ == '__main__':
    unittest.main()
