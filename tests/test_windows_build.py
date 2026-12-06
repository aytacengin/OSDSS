"""Build-interpreter codec discovery, independent of platform and real devices."""
import importlib.util
from pathlib import Path
from types import SimpleNamespace
import unittest
from unittest.mock import patch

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


if __name__ == '__main__':
    unittest.main()
