import json
import os
from pathlib import Path
import shutil
import subprocess
import unittest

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
