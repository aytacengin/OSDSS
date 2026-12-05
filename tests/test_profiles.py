import copy
import json
import unittest
from importlib.resources import files

from drone_service import MODULES, ProfileError, list_profiles, load_profile
from drone_service.profiles import _unique_keys, parse_profile


class ProfileTests(unittest.TestCase):
    def setUp(self):
        self.data = json.loads(files("drone_service").joinpath("profiles/mini-3-pro.json").read_text(encoding="utf-8"))

    def test_every_device_has_explicit_modules_and_operations(self):
        profiles = list_profiles()
        self.assertGreaterEqual(len(profiles), 8)
        self.assertEqual(len({p.id for p in profiles}), len(profiles))
        for profile in profiles:
            self.assertEqual(set(profile.capabilities), set(MODULES))
            for key, module in MODULES.items():
                self.assertEqual(set(profile.capabilities[key]), {op.id for op in module.operations})

    def test_initial_profiles_do_not_claim_hardware_verification(self):
        # Update this assertion only alongside reviewed public hardware evidence.
        for profile in list_profiles():
            for operations in profile.capabilities.values():
                for capability in operations.values():
                    self.assertEqual(capability.status, "planned")
                    self.assertFalse(capability.verified_for("01.00.0000"))

    def test_read_and_write_are_separate(self):
        self.data["modules"]["parameters"]["read"].update(
            status="verified", firmware_versions=["test-firmware"], evidence=["synthetic unit-test fixture"]
        )
        profile = parse_profile(self.data)
        self.assertTrue(profile.capability("parameters", "read").verified_for("test-firmware"))
        self.assertFalse(profile.capability("parameters", "write").verified_for("test-firmware"))
        self.assertFalse(profile.capability("parameters", "read").verified_for("other-firmware"))

    def test_profiles_do_not_share_mutable_capabilities(self):
        profile = load_profile("mini-3-pro")
        with self.assertRaises(TypeError):
            profile.capabilities["parameters"]["read"] = None
        self.assertEqual(load_profile("mini-4-pro").capability("parameters", "read").status, "planned")

    def test_unknown_models_do_not_fall_back_to_another_model(self):
        for value in ("mini-3-pro-unknown", "WM162", "../mini-3-pro", "MINI-3-PRO", "", None):
            with self.subTest(value=value), self.assertRaises(ProfileError):
                load_profile(value)

    def test_unknown_operation_is_rejected(self):
        with self.assertRaises(ProfileError):
            load_profile("air-3s").capability("vision_tof", "calibrate_everything")

    def test_verified_needs_evidence_and_exact_firmware(self):
        for change in (
            {"status": "verified"},
            {"status": "verified", "firmware_versions": ["01.00.0000"]},
            {"status": "verified", "evidence": ["a report"]},
            {"status": "verified", "firmware_versions": ["*"], "evidence": ["a report"]},
        ):
            data = copy.deepcopy(self.data)
            data["modules"]["parameters"]["read"].update(change)
            with self.subTest(change=change), self.assertRaises(ProfileError):
                parse_profile(data)

    def test_missing_operation_or_module_is_not_implicitly_supported(self):
        for remove_module in (True, False):
            data = copy.deepcopy(self.data)
            if remove_module:
                del data["modules"]["fcc"]
            else:
                del data["modules"]["parameters"]["write"]
            with self.assertRaises(ProfileError):
                parse_profile(data)

    def test_malformed_capabilities_are_rejected(self):
        for field, value in (("status", True), ("status", []), ("status", "working"), ("evidence", "text"), ("notes", ""), ("firmware_versions", ["v1", "v1"])):
            data = copy.deepcopy(self.data)
            data["modules"]["parameters"]["read"][field] = value
            with self.subTest(field=field, value=value), self.assertRaises(ProfileError):
                parse_profile(data)

    def test_duplicate_json_keys_are_rejected(self):
        with self.assertRaises(ProfileError):
            json.loads('{"status":"planned","status":"verified"}', object_pairs_hook=_unique_keys)

    def test_vision_and_tof_are_distinct_operations(self):
        operations = {operation.id for operation in MODULES["vision_tof"].operations}
        self.assertEqual(operations, {"calibrate_vision", "calibrate_tof"})

    def test_mutating_operations_are_explicit(self):
        self.assertFalse(MODULES["parameters"].operation("read").changes_device)
        self.assertTrue(MODULES["parameters"].operation("write").changes_device)


if __name__ == "__main__":
    unittest.main()
