import importlib.util
from pathlib import Path
import unittest

path = Path(__file__).resolve().parents[1] / "tools/import_reference_registry.py"
spec = importlib.util.spec_from_file_location("reference_import", path)
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)

SOURCE = '''
raise RuntimeError("the reference must never execute")
_MODEL_NAMES = {"TEST1": "Test aircraft"}
_FACTORY_MODE_UNSUPPORTED = {"TEST1"}
_ADVANCED_DEVTOOL_UNSUPPORTED = {"TEST1"}
MAVIC3_JOINT_COARSE_CODES = frozenset({"TEST1"})
PHANTOM_FIRMWARE_CODES = frozenset({"TEST1"})
FIRMWARE_PROFILE_SPECS = {"fixture": _firmware_profile("Test aircraft", ("TEST1",), (), dangerous_expression())}
_update("TEST1", connection={"preferred": "LibUSB", "out_endpoint": 1}, features={"factory_mode": False, "unrelated_value": "omit"})
'''


class ReferenceImportTests(unittest.TestCase):
    def test_metadata_extraction_does_not_execute_reference_or_export_commands(self):
        data = module.extract_registry(SOURCE)
        self.assertEqual(data["models"], {"TEST1": "Test aircraft"})
        self.assertEqual(set(data["firmware_routes"][0]), {"key", "name", "codes", "line"})
        self.assertEqual(data["explicit_updates"][0]["features"], {"factory_mode": False})
        self.assertNotIn("out_endpoint", str(data))
        self.assertNotIn("dangerous_expression", str(data))

    def test_computed_model_names_are_not_evaluated(self):
        changed = SOURCE.replace('{"TEST1": "Test aircraft"}', 'build_models()')
        with self.assertRaises(ValueError):
            module.extract_registry(changed)


if __name__ == "__main__":
    unittest.main()
