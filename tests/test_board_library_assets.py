import hashlib
import json
from pathlib import Path
import unittest

from drone_service.profiles import load_profile


class BoardLibraryAssetsTests(unittest.TestCase):
    def test_catalog_files_preserve_exact_bytes_and_model_declarations(self):
        root = Path(__file__).resolve().parents[1] / 'assets/board-library'
        manifest = json.loads((root / 'manifest.json').read_text(encoding='utf-8'))
        self.assertEqual(manifest['schema_version'], 1)
        paths = set()
        for item in manifest['files']:
            path = (root / item['path']).resolve()
            self.assertTrue(path.is_relative_to(root.resolve()))
            self.assertNotIn(item['path'], paths)
            paths.add(item['path'])
            self.assertIn(item['kind'], ('pcb', 'pdf'))
            self.assertEqual(path.suffix.lower(), '.' + item['kind'])
            self.assertEqual(path.stat().st_size, item['size_bytes'])
            self.assertEqual(hashlib.sha256(path.read_bytes()).hexdigest(), item['sha256'])
            for profile_id in item['profile_ids']:
                self.assertEqual(load_profile(profile_id).device_kind, 'aircraft')
        actual = {path.relative_to(root).as_posix() for path in root.rglob('*') if path.suffix.lower() in {'.pcb', '.pdf'}}
        self.assertEqual(paths, actual)
        self.assertTrue(any(item['profile_ids'] == ['mini-3-pro'] for item in manifest['files']))
