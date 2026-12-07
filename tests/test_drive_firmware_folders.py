import json
import base64
import gzip
import io
import os
from pathlib import Path
import shutil
import subprocess
import unittest
import zipfile

from drone_service.profiles import list_profiles


PHP = os.getenv("OSDSS_PHP_BINARY") or shutil.which("php")
ENDPOINT = Path(__file__).resolve().parents[1] / "server/firmware/firmware-drive.php"


@unittest.skipUnless(PHP, "PHP is required for the server tests")
class DriveFirmwareFolderTests(unittest.TestCase):
    def php(self, code):
        result = subprocess.run([PHP, "-r", "require $argv[1]; " + code, str(ENDPOINT)],
                                text=True, capture_output=True, check=True)
        return json.loads(result.stdout)

    def test_server_model_codes_and_profiles_match_aircraft_catalog(self):
        actual = self.php("echo json_encode(array_map(fn($row) => $row[0], MODELS));")
        self.assertEqual(actual, {p.model_code: p.id for p in list_profiles() if p.device_kind == "aircraft"})

    def test_all_models_reads_root_once_and_retains_the_file_owner(self):
        result = self.php("""
            $seen = [];
            $children = function ($folder) use (&$seen) {
                $seen[] = $folder;
                if ($folder === DRIVE_ROOT) {
                    return [['name'=>'Mini 2','id'=>'mini2','mimeType'=>FOLDER_TYPE],
                            ['name'=>'Mini 3 Pro','id'=>'mini3p','mimeType'=>FOLDER_TYPE]];
                }
                return [['id'=>'file_000000_'.$folder, 'name'=>'firmware.bin', 'size'=>'100',
                    'mimeType'=>'application/octet-stream', 'sha256Checksum'=>str_repeat('a',64),
                    'capabilities'=>['canDownload'=>true]]];
            };
            echo json_encode([array_column(all_drive_packages($children),'model_code'),count($seen)]);
        """)
        self.assertEqual(set(result[0]), {"WM161", "WM162"})
        self.assertEqual(result[1], 3)

    def test_manifest_selects_the_formal_release_in_plain_gzip_and_zip(self):
        xml = (b'<dji><device id="wm163"/><firmware formal="20.00.0100"/>'
               b'<release version="19.00.0100" antirollback="9"/>'
               b'<release version="20.00.0100" antirollback="0"/></dji>')
        zipped = io.BytesIO()
        with zipfile.ZipFile(zipped, 'w', zipfile.ZIP_DEFLATED) as archive:
            archive.writestr('config.cfg.sig', xml)
        for data in [b'padding' + xml, gzip.compress(xml), zipped.getvalue()]:
            with self.subTest(header=data[:4]):
                encoded = base64.b64encode(data).decode()
                result = self.php(f"echo json_encode(firmware_header(base64_decode('{encoded}')));")
                self.assertEqual(result, {'models':['WM163'], 'version':'20.00.0100', 'arb':0})

    def test_missing_and_conflicting_release_levels_do_not_produce_a_guess(self):
        self.assertIsNone(self.php("echo json_encode(firmware_header('my-firmware_ARB7.bin'));"))
        result = self.php("""$xml = '<dji><device id="wm163"/><firmware formal="1.2.3"/>
                <release version="1.2.3" antirollback="2"/><release version="1.2.3" antirollback="3"/></dji>';
                echo json_encode(firmware_header($xml));""")
        self.assertIsNone(result["arb"])

    def test_similarly_named_folders_and_nested_models_stay_separate(self):
        rows = self.php("""
            function folder($id, $name) { return ['id'=>$id, 'name'=>$name, 'mimeType'=>FOLDER_TYPE]; }
            function file_row($id) {
                return ['id'=>$id, 'name'=>'V20.00.0100_systemARB1.bin', 'size'=>'100', 'mimeType'=>'application/octet-stream',
                        'sha256Checksum'=>str_repeat('a',64), 'capabilities'=>['canDownload'=>true]];
            }
            $tree = [DRIVE_ROOT=>[folder('mini','Mini3'),folder('pro','DJI Mini 3 Pro'),folder('se','Mini SE')],
                     'mini'=>[folder('arb','ARB 1'),folder('nested','Mini 3 Pro')], 'arb'=>[file_row('file_for_mini3')],
                     'pro'=>[file_row('file_for_mini3pro')], 'nested'=>[file_row('wrong_nested_file')], 'se'=>[]];
            foreach (['WM163','WM162','WM1605','WM1615'] as $model) {
                $results[$model] = array_keys(drive_catalog($model, fn($id) => $tree[$id]));
            }
            echo json_encode($results);
        """)
        self.assertEqual(rows, {"WM163": ["file_for_mini3"], "WM162": ["file_for_mini3pro"],
                                "WM1605": [], "WM1615": []})
