import unittest

from drone_service import MODULES
from drone_service.localization import SUPPORTED_LANGUAGES, catalog_labels
from drone_service.profiles import STATUSES


class LocalizationTests(unittest.TestCase):
    def test_reference_language_set_is_preserved(self):
        self.assertEqual(set(SUPPORTED_LANGUAGES), {"tr", "en", "ru", "hi", "ar", "de", "zh", "fr", "it", "sw", "zh_tw", "th"})

    def test_all_languages_cover_every_module_and_status(self):
        for language in SUPPORTED_LANGUAGES:
            with self.subTest(language=language):
                labels = catalog_labels(language)
                self.assertEqual(set(labels["modules"]), set(MODULES))
                self.assertEqual(set(labels["statuses"]), STATUSES)
                self.assertTrue(all(isinstance(text, str) and text.strip() for section in labels.values() for text in section.values()))

    def test_unknown_language_is_explicitly_rejected(self):
        with self.assertRaises(ValueError):
            catalog_labels("../../unknown")

    def test_catalog_reads_are_independent(self):
        catalog_labels("tr")["modules"]["parameters"] = "changed"
        self.assertEqual(catalog_labels("tr")["modules"]["parameters"], "Parametreler")
