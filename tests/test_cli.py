import contextlib
import io
import json
import unittest
import tempfile
from pathlib import Path

from test_board_preview import raw_board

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
        self.assertEqual(profile["modules"]["parameters"]["write"]["status"], "experimental")

    def test_module_list(self):
        self.assertEqual(len(self.run_cli("modules")), 11)

    def test_matrix_separates_reference_and_implementation(self):
        rows = self.run_cli("matrix", "device_modes")
        row = next(row for row in rows if row["profile"] == "air-3s" and row["operation"] == "enter_factory")
        self.assertEqual(row["reference_state"], "declared")
        self.assertEqual(row["status"], "planned")

    def test_references_explain_android_version_difference(self):
        catalog = self.run_cli("references")
        reference = catalog["android_reference"]
        self.assertNotEqual(reference["apk"]["version_name"], reference["source_manifest"]["version_name"])
        self.assertFalse(reference["source_manifest"]["same_version_as_supplied_apk"])

    def test_turkish_labels_keep_stable_identifiers(self):
        modules = self.run_cli("--language", "tr", "modules")
        parameters = next(module for module in modules if module["id"] == "parameters")
        self.assertEqual(parameters["title"], "Parametreler")
        profile = self.run_cli("--language", "tr", "profile", "mini-3-pro")
        reading = profile["modules"]["parameters"]["read"]
        self.assertEqual(reading["status"], "experimental")
        self.assertEqual(reading["status_label"], "Deneysel")

    def test_profile_validation_reports_its_scope(self):
        output = self.run_cli("check-profiles")
        self.assertGreaterEqual(output["valid_profiles"], 8)
        self.assertIn("no hardware tests", output["scope"])

    def test_unknown_profile_has_nonzero_exit(self):
        with contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit) as error:
            main(["profile", "not-a-device"])
        self.assertEqual(error.exception.code, 2)

    def test_board_render_dispatches_pcb_and_preserves_source(self):
        with tempfile.TemporaryDirectory() as directory:
            source = Path(directory) / "sample.pcb"
            target = Path(directory) / "preview.svg"
            original = raw_board()
            source.write_bytes(original)
            result = self.run_cli("board-render", str(source), str(target), "--query", "GND")
            self.assertEqual(result["format"], "svg")
            self.assertEqual(result["counts"]["lines"], 1)
            self.assertTrue(target.is_file())
            self.assertEqual(source.read_bytes(), original)

    def test_render_rejects_inapplicable_options_before_opening_file(self):
        for args in (("sample.pcb", "preview.svg", "--page", "2"),
                     ("sample.pdf", "preview.png", "--query", "GND"),
                     ("sample.exe", "preview.png")):
            with self.subTest(args=args), contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit) as error:
                main(["board-render", *args])
            self.assertEqual(error.exception.code, 2)


if __name__ == "__main__":
    unittest.main()
