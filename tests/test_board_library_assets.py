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
            self.assertIn(path.suffix.lower(), {'.pcb', '.kicad_pcb'} if item['kind'] == 'pcb' else {'.pdf'})
            self.assertEqual(path.stat().st_size, item['size_bytes'])
            self.assertEqual(hashlib.sha256(path.read_bytes()).hexdigest(), item['sha256'])
            for profile_id in item['profile_ids']:
                self.assertEqual(load_profile(profile_id).device_kind, 'aircraft')
        actual = {path.relative_to(root).as_posix() for path in root.rglob('*') if path.suffix.lower() in {'.pcb', '.kicad_pcb', '.pdf'}}
        self.assertEqual(paths, actual)
        self.assertTrue(any(item['profile_ids'] == ['mini-3-pro'] for item in manifest['files']))

    def test_phantom_kicad_files_load_components_pads_and_nets(self):
        from drone_service.board_model import BoardModel
        folder = Path(__file__).resolve().parents[1] / 'assets/board-library/DJI Phantom 3 Professional'
        boards = {p.stem: p for p in folder.glob('*.kicad_pcb')}
        expected = {'esc_center_board': (543, 1134), 'flight_ctrl_board': (39, 464),
                    'gimbal_top_board': (668, 2492)}
        self.assertEqual(len(boards), len(expected))
        for board, counts in expected.items():
            model = BoardModel.from_file(boards['phantom_3_pro_' + board])
            self.assertEqual((len(model.components), len(model.pins)), counts)
            self.assertTrue(model.layers)
            net = next(net for net, pads in model.net_pins.items() if len(pads) > 1)
            self.assertTrue(model.select_net(net)['links'])
