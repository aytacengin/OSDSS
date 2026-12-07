"""Build-interpreter codec discovery, independent of platform and real devices."""
import importlib.util
import json
from pathlib import Path
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import patch
import zipfile

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('osdss_windows_build_test', ROOT / 'tools/build_windows.py')
build = importlib.util.module_from_spec(spec)
spec.loader.exec_module(build)


class WindowsBuildCodecTests(unittest.TestCase):
    def test_builtin_codecs_need_no_nonexistent_external_pyd(self):
        with patch.object(build, 'find_spec', return_value=SimpleNamespace(origin='built-in')), \
             patch.object(build.sys, 'builtin_module_names', ('_codecs_cn', '_multibytecodec')):
            self.assertEqual(build.required_codec_files(), set())

    def test_external_codecs_keep_their_exact_required_binary_names(self):
        origins = {'_codecs_cn': r'C:\Python\DLLs\_codecs_cn.pyd',
                   '_multibytecodec': r'C:\Python\DLLs\_multibytecodec.cp311-win_amd64.pyd'}
        with patch.object(build, 'find_spec', side_effect=lambda name: SimpleNamespace(origin=origins[name])), \
             patch.object(build.sys, 'builtin_module_names', ()):
            self.assertEqual(build.required_codec_files(), {'_codecs_cn.pyd', '_multibytecodec.cp311-win_amd64.pyd'})

    def test_mixed_interpreter_requires_only_its_external_codec(self):
        origins = {'_codecs_cn': 'built-in', '_multibytecodec': 'C:/Python/DLLs/_multibytecodec.pyd'}
        with patch.object(build, 'find_spec', side_effect=lambda name: SimpleNamespace(origin=origins[name])), \
             patch.object(build.sys, 'builtin_module_names', ('_codecs_cn',)):
            self.assertEqual(build.required_codec_files(), {'_multibytecodec.pyd'})

    def test_missing_or_inconsistent_codec_is_not_silently_accepted(self):
        for found in (None, SimpleNamespace(origin='built-in'), SimpleNamespace(origin=None),
                      SimpleNamespace(origin='C:/Python/_codecs_cn.py')):
            with self.subTest(origin=getattr(found, 'origin', None)), \
                 patch.object(build, 'find_spec', return_value=found), \
                 patch.object(build.sys, 'builtin_module_names', ()), self.assertRaises(RuntimeError):
                build.required_codec_files()


class SourceSnapshotTests(unittest.TestCase):
    def test_archive_omits_generated_metadata_and_previews_but_keeps_real_sources(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            retained = {
                'src/drone_service/module.py': b'print("source")\n',
                'src/component.egg-info-backup/module.py': b'# legitimate directory\n',
                'docs/images/usb-bridge/customer-en.png': b'localized reference image',
                'assets/gimbal-calibration-firmware/catalog.json': b'{}',
                'assets/battery-pinouts/connection.svg': b'<svg/>',
            }
            generated = {
                'examples/reference-ui/preview-gray-tr.png': b'generated UI render',
                'docs/images/preview-generated.png': b'generated render',
                'assets/battery-pinouts/preview-render.svg': b'generated asset render',
                'src/package.egg-info/dependency_links.txt': b'local metadata',
                'src/package.egg-info/requires.txt': b'local dependencies',
                'src/package.egg-info/SOURCES.txt': b'local source listing',
                'src/package.egg-info/top_level.txt': b'local package names',
                'src/package.dist-info/nested/direct_url.json': b'private local checkout path',
                'tools/PACKAGE.DIST-INFO/METADATA.txt': b'case-insensitive metadata directory',
            }
            for name, content in {**retained, **generated}.items():
                target = root / name
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_bytes(content)
            destination = root / 'application-source.zip'
            with patch.object(build, 'ROOT', root):
                records = build.source_snapshot(destination, build.SOURCE_EPOCH)
            with zipfile.ZipFile(destination) as archive:
                self.assertEqual(set(retained), set(archive.namelist()))
                self.assertIsNone(archive.testzip())
                for name, content in retained.items():
                    self.assertEqual(content, archive.read(name))
            self.assertEqual(set(retained), {record['path'] for record in records})
            for record in records:
                self.assertEqual(build.sha256(root / record['path']), record['sha256'])


class OnefilePackageTests(unittest.TestCase):
    def test_package_embeds_source_and_licenses_with_no_runtime_sidecar(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            notices = root / 'prepared/LICENSES'
            notices.mkdir(parents=True)
            (notices / 'COPYING').write_bytes(b'Original notice')
            def snapshot(destination, epoch):
                with zipfile.ZipFile(destination, 'w') as archive:
                    archive.writestr('src/module.py', '# source')
                return [{'path': 'src/module.py', 'sha256': 'fixture'}]
            with patch.object(build, 'source_snapshot', side_effect=snapshot):
                metadata = build.create_package_metadata(root, version='0.1.0-alpha.8', source_commit='a' * 40,
                                                         versions={'PySide6-Essentials': '6.12.1'}, epoch=build.SOURCE_EPOCH)
            self.assertEqual(metadata['layout'], 'onefile')
            self.assertFalse(metadata['sidecar_files_required'])
            self.assertEqual(metadata, json.loads((root / 'prepared/build-manifest.json').read_text()))
            with zipfile.ZipFile(root / 'prepared/application-compliance.zip') as archive:
                self.assertEqual(set(archive.namelist()), {'application-source.zip', 'LICENSES/COPYING'})
                self.assertEqual(archive.read('LICENSES/COPYING'), b'Original notice')
            self.assertNotIn(str(root), json.dumps(metadata))

    def test_audit_extracts_only_payload_and_rejects_unsafe_windows_paths(self):
        with tempfile.TemporaryDirectory() as temporary:
            destination = Path(temporary) / 'payload'
            archive = SimpleNamespace(toc={'PySide6\\Qt6Core.dll': (0, 'b'),
                                          'reference-ui/strings.json': (0, 'x'), 'main': (0, 's')},
                                      extract=lambda name: b'fixture')
            build.extract_onefile_payload(archive, destination)
            self.assertEqual((destination / 'PySide6/Qt6Core.dll').read_bytes(), b'fixture')
            self.assertEqual((destination / 'reference-ui/strings.json').read_bytes(), b'fixture')
            self.assertFalse((destination / 'main').exists())
            for bad in ('../escape.dll', 'C:\\escape.dll', '/absolute.dll', 'file.dll:stream'):
                with self.subTest(path=bad), self.assertRaises(RuntimeError):
                    build.extract_onefile_payload(SimpleNamespace(toc={bad: (0, 'b')}), destination)
            with self.assertRaises(RuntimeError):
                build.extract_onefile_payload(SimpleNamespace(toc={'File.dll': (0, 'b'), 'file.dll': (0, 'b')},
                                                             extract=lambda name: b'fixture'), destination)


if __name__ == '__main__':
    unittest.main()
