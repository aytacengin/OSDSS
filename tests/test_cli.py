import contextlib
import io
import json
import unittest

from drone_service.__main__ import main


class CliTests(unittest.TestCase):
    def run_cli(self, *arguments):
        stdout = io.StringIO()
        with contextlib.redirect_stdout(stdout):
            result = main(list(arguments))
        self.assertEqual(result, 0)
        return json.loads(stdout.getvalue())

    def test_profile_list(self):
        self.assertIn("mini-3-pro", {profile["id"] for profile in self.run_cli("profiles")})

    def test_one_profile(self):
        profile = self.run_cli("profile", "mini-4-pro")
        self.assertEqual(profile["model_code"], "WA140")
        self.assertEqual(profile["modules"]["parameters"]["write"]["status"], "planned")

    def test_module_list(self):
        self.assertEqual(len(self.run_cli("modules")), 9)

    def test_turkish_labels_keep_stable_identifiers(self):
        modules = self.run_cli("--language", "tr", "modules")
        parameters = next(module for module in modules if module["id"] == "parameters")
        self.assertEqual(parameters["title"], "Parametreler")
        profile = self.run_cli("--language", "tr", "profile", "mini-3-pro")
        reading = profile["modules"]["parameters"]["read"]
        self.assertEqual(reading["status"], "planned")
        self.assertEqual(reading["status_label"], "Planlandı")

    def test_profile_validation_reports_its_scope(self):
        output = self.run_cli("check-profiles")
        self.assertGreaterEqual(output["valid_profiles"], 8)
        self.assertIn("no hardware tests", output["scope"])

    def test_unknown_profile_has_nonzero_exit(self):
        with contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit) as error:
            main(["profile", "not-a-device"])
        self.assertEqual(error.exception.code, 2)


if __name__ == "__main__":
    unittest.main()
