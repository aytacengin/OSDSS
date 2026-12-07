import copy
import json
import unittest
from importlib.resources import files

from drone_service import MODULES, ProfileError, list_profiles, load_profile
from drone_service.profiles import _unique_keys, parse_profile, reference_catalog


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

    def test_hardware_verification_is_scoped_to_the_measured_operation_and_firmware(self):
        records = {(p.id, module, action, version)
                   for p in list_profiles() for module, operations in p.capabilities.items()
                   for action, cap in operations.items() if cap.status == "verified"
                   for version in cap.firmware_versions}
        self.assertEqual(records, {("spark", "gimbal_calibration", "calibrate", "01.00.1000")})

    def test_error_card_codes_follow_aircraft_and_calibration_support(self):
        cameras = {"mavic-air-2", "air-2s", "mini-3-pro", "mini-4-pro", "mini-5-pro",
                   "mavic-4-pro", "air-3", "air-3s", "flip", "neo", "neo-2", "avata-2",
                   "avata-360", "lito-1", "lito-x1"}
        aircraft = list_profiles()
        self.assertTrue(cameras.issubset({profile.id for profile in aircraft}))
        for profile in aircraft:
            with self.subTest(profile=profile.id):
                codes = set(profile.gimbal_error_codes)
                self.assertEqual("40021" in codes, profile.id not in {"spark", "mavic-pro", "mavic-air"})
                advanced = profile.capability("advanced_gimbal_calibration", "calibrate").status
                self.assertEqual("40011" in codes, profile.id != "spark" and advanced not in {"experimental", "verified"})
                for code in ("10016", "10017"):
                    self.assertEqual(code in codes, profile.id in cameras)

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
        self.assertEqual(load_profile("mini-4-pro").capability("parameters", "read").status, "experimental")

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
            data["modules"]["parameters"]["read"].update(firmware_versions=[], evidence=[])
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

    def test_all_reference_codes_are_preserved_without_aliasing(self):
        catalog = reference_catalog()
        expected = set(catalog["primary_registry"]["models"])
        expected.update(item["code"] for item in catalog["android_reference"]["models"])
        expected.update(catalog["supplemental_models"])
        actual = {profile.model_code for profile in list_profiles()}
        self.assertEqual(actual, expected)
        self.assertTrue({"WA1617", "WM1617", "WA152", "P3X", "WM323"} <= actual)

    def test_reference_declaration_does_not_verify_capability(self):
        capability = load_profile("air-3s").capability("firmware", "update")
        self.assertEqual(capability.reference.state, "declared")
        self.assertEqual(capability.status, "planned")
        self.assertFalse(capability.verified_for("reference"))

    def test_controller_profiles_are_outside_current_scope(self):
        self.assertNotIn("RC2", {profile.model_code for profile in list_profiles()})
        data = copy.deepcopy(self.data)
        data["device_kind"] = "controller"
        with self.assertRaises(ProfileError):
            parse_profile(data)

    def test_factory_exclusion_is_not_inherited_by_other_models(self):
        self.assertEqual(load_profile("mavic-air-2").capability("device_modes", "enter_factory").status, "unsupported")
        self.assertEqual(load_profile("air-3s").capability("device_modes", "enter_factory").status, "planned")

    def test_phantom_firmware_read_is_separate_from_excluded_update(self):
        phantom = load_profile("phantom-3-standard")
        self.assertEqual(phantom.capability("firmware", "update").status, "unsupported")
        self.assertEqual(phantom.capability("firmware", "read_version").status, "planned")

    def test_android_recognition_does_not_override_devtool_exclusion(self):
        cap = load_profile("mini-3-pro").capability("advanced_gimbal_calibration", "calibrate")
        self.assertEqual(cap.reference.state, "excluded")
        self.assertIn("advanced-gimbal-apk", cap.reference.source_ids)
        self.assertEqual(cap.required_mode, "unknown")
        self.assertFalse(cap.verified_for("1.21.4"))

    def test_reference_and_required_mode_fields_are_validated(self):
        for field, value in (("reference", {"state": "declared", "source_ids": [], "notes": "missing provenance"}),
                             ("reference", {"state": "declared", "source_ids": ["not-a-source"], "notes": "unknown source"}),
                             ("required_mode", "guess")):
            data = copy.deepcopy(self.data)
            data["modules"]["parameters"]["read"][field] = value
            with self.subTest(field=field, value=value), self.assertRaises(ProfileError):
                parse_profile(data)

    def test_profile_schema_version_is_explicit(self):
        for version in (1, True, "2", 999):
            data = copy.deepcopy(self.data)
            data["schema_version"] = version
            with self.subTest(version=version), self.assertRaises(ProfileError):
                parse_profile(data)

    def test_standard_and_advanced_calibration_are_independent(self):
        self.assertEqual({op.id for op in MODULES["gimbal_calibration"].operations}, {"calibrate"})
        self.assertEqual({op.id for op in MODULES["advanced_gimbal_calibration"].operations}, {"calibrate", "observe_progress", "cancel"})

    def test_experimental_access_does_not_spread_to_unmapped_profiles(self):
        focus = {"WM231", "WM232", "WM162", "WA140"}
        for profile in list_profiles():
            for operation in ("read", "write"):
                cap = profile.capability("parameters", operation)
                self.assertEqual(cap.status == "experimental", profile.model_code in focus)
                self.assertEqual(cap.firmware_versions, ())
                self.assertFalse(cap.verified_for("any-firmware"))
            for operation in ("calibrate", "observe_progress"):
                advanced = profile.capability("advanced_gimbal_calibration", operation)
                from drone_service.advanced_gimbal_service import SUPPORTED_MODEL_CODES
                self.assertEqual(advanced.status == "experimental", profile.model_code in SUPPORTED_MODEL_CODES)
                self.assertEqual(advanced.firmware_versions, ())
                self.assertFalse(advanced.verified_for("any-firmware"))
            self.assertEqual(profile.capability("advanced_gimbal_calibration", "cancel").status, "planned")


if __name__ == "__main__":
    unittest.main()
