"""Standalone desktop exports and setup dispatch; no device or network access."""
import builtins
import contextlib
import hashlib
import io
import json
from pathlib import Path
import sys
import tempfile
from types import SimpleNamespace
import unittest
import zipfile
from unittest.mock import patch

from drone_service import application_package as package


class ApplicationPackageTests(unittest.TestCase):
    def test_nested_source_is_exported_intact_and_checked(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            source = b"source snapshot"
            packed = root / "application-compliance.zip"
            with zipfile.ZipFile(packed, "w") as container:
                container.writestr("application-source.zip", source)
            metadata = {"application": "OSDSS-Service-Test", "layout": "onefile", "sidecar_files_required": False}
            for key, name, data in (("source_archive", "application-source.zip", source),
                                    ("compliance_archive", packed.name, packed.read_bytes())):
                metadata[key] = {"path": name, "size_bytes": len(data), "sha256": hashlib.sha256(data).hexdigest()}
            metadata["source_archive"]["container"] = packed.name
            manifest = root / "build-manifest.json"
            manifest.write_text(json.dumps(metadata))
            exported = root / "export.zip"
            package.export_compliance(exported, root)
            with zipfile.ZipFile(exported) as container:
                self.assertEqual(container.read("application-source.zip"), source)
            metadata["source_archive"]["sha256"] = "0" * 64
            manifest.write_text(json.dumps(metadata))
            with self.assertRaisesRegex(RuntimeError, "integrity"):
                package.packaged_metadata(root)

    def test_embedded_exports_validate_content_and_never_overwrite(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            metadata = {'application': 'OSDSS-Service-Test', 'layout': 'onefile', 'sidecar_files_required': False}
            for key, name in (('source_archive', 'application-source.zip'),
                              ('compliance_archive', 'application-compliance.zip')):
                data = name.encode()
                (root / name).write_bytes(data)
                metadata[key] = {'path': name, 'size_bytes': len(data), 'sha256': hashlib.sha256(data).hexdigest()}
            (root / 'build-manifest.json').write_text(json.dumps(metadata))
            self.assertEqual(package.packaged_metadata(root), metadata)
            output = root / 'exported.zip'
            package.export_compliance(output, root)
            self.assertEqual(output.read_bytes(), b'application-compliance.zip')
            with self.assertRaises(FileExistsError):
                package.export_compliance(output, root)
            (root / 'application-source.zip').write_bytes(b'tampered')
            with self.assertRaisesRegex(RuntimeError, 'integrity'):
                package.packaged_metadata(root)

    def test_support_dispatch_does_not_import_qt_or_enter_the_gui(self):
        original_import = builtins.__import__
        def no_qt(name, *args, **kwargs):
            if name.startswith('PySide6') or name == 'usb_bridge_panel':
                raise AssertionError('Setup must not create UI')
            return original_import(name, *args, **kwargs)
        for flag, module, function in (
            ('--install-usb-support', 'drone_service.usb_bridge_setup', 'run_support_install'),
            ('--support-install-coordinator', 'drone_service.usb_bridge_runtime', 'run_support_install_coordinator'),
        ):
            calls = []
            fake = SimpleNamespace(**{function: lambda role: calls.append(role) or 3010})
            with self.subTest(flag=flag), patch.dict(sys.modules, {module: fake}), \
                 patch('builtins.__import__', side_effect=no_qt):
                self.assertEqual(package.dispatch_packaged_action([flag, 'client'], Path('.')), 3010)
                self.assertEqual(calls, ['client'])

    def test_support_cannot_be_mixed_with_offline_or_export_modes(self):
        for flag in ('--install-usb-support', '--support-install-coordinator'):
            for extra in (['--demo'], ['--screenshot', 'unused.png'], ['--self-check', 'unused.json'],
                          ['--export-compliance', 'unused.zip']):
                with self.subTest(flag=flag, extra=extra), contextlib.redirect_stderr(io.StringIO()), \
                     self.assertRaises(SystemExit) as error:
                    package.dispatch_packaged_action([flag, 'client', *extra], Path('.'))
                self.assertEqual(error.exception.code, 2)
        self.assertIsNone(package.dispatch_packaged_action(['--language', 'tr'], Path('.')))


if __name__ == '__main__':
    unittest.main()
