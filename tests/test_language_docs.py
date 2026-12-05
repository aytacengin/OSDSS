import importlib.util
import json
from pathlib import Path
import tempfile
import unittest

module_path = Path(__file__).resolve().parents[1]/'tools/check_languages.py'
spec = importlib.util.spec_from_file_location('check_languages', module_path)
checker = importlib.util.module_from_spec(spec)
spec.loader.exec_module(checker)


class LanguageDocumentationTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        (self.root/'docs').mkdir()
        (self.root/'.github/ISSUE_TEMPLATE').mkdir(parents=True)
        self.paths = {lang:'guide'+('' if lang=='en' else '.'+lang)+'.md' for lang in checker.LANGUAGES}
        for lang,path in self.paths.items():
            (self.root/path).write_text('# Guide\n\n'+checker.navigation(self.paths,lang)+'\n\nText.\n\nMore text.\n',encoding='utf-8')
        self.save_manifest()

    def save_manifest(self):
        en_hash=checker.digest(self.root/self.paths['en'])
        self.manifest={'pages':[{'id':'guide','paths':self.paths,'review':{lang:{'content_sha256':checker.digest(self.root/path),'source_sha256':en_hash} for lang,path in self.paths.items()}}], 'issue_forms':[]}
        (self.root/'docs/translation-status.json').write_text(json.dumps(self.manifest),encoding='utf-8')

    def test_complete_reviewed_family_passes(self):
        self.assertEqual(checker.check(self.root),[])

    def test_reviewed_screenshot_from_another_language_is_rejected(self):
        page = self.root / self.paths['en']
        page.write_text(page.read_text(encoding='utf-8') + '\n![Interface](preview-tr.png)\n', encoding='utf-8')
        (self.root / 'preview-tr.png').write_bytes(b'test image placeholder')
        self.save_manifest()
        self.assertTrue(any('screenshot language must be en, found tr' in error for error in checker.check(self.root)))

    def test_localized_screenshots_pass_and_missing_image_is_reported(self):
        for language, relative in self.paths.items():
            page = self.root / relative
            page.write_text(page.read_text(encoding='utf-8') + f'\n![Interface](preview-{language}.png)\n', encoding='utf-8')
            (self.root / f'preview-{language}.png').write_bytes(b'test image placeholder')
        self.save_manifest()
        self.assertEqual(checker.check(self.root), [])
        (self.root / 'preview-ar.png').unlink()
        self.assertTrue(any('missing screenshot preview-ar.png' in error for error in checker.check(self.root)))

    def test_missing_translation_is_reported(self):
        (self.root/self.paths['ar']).unlink()
        self.assertTrue(any('missing translation' in e for e in checker.check(self.root)))

    def test_changed_source_invalidates_other_language_reviews(self):
        p=self.root/self.paths['en'];p.write_text(p.read_text(encoding='utf-8')+'Changed meaning.\n',encoding='utf-8')
        errors=checker.check(self.root)
        self.assertTrue(any('guide.tr.md: translation review is stale' in e for e in errors))

    def test_missing_navigation_fails_even_with_current_hashes(self):
        p=self.root/self.paths['hi'];p.write_text('# Guide\n\nText\n\nMore\n\nText\n',encoding='utf-8')
        self.save_manifest()
        self.assertTrue(any('navigation' in e for e in checker.check(self.root)))

    def test_new_unregistered_page_is_not_skipped(self):
        (self.root/'docs/new-guide.md').write_text('# New\n',encoding='utf-8')
        self.assertTrue(any('no five-language manifest entry' in e for e in checker.check(self.root)))

    def test_broken_document_link_fails_even_after_review(self):
        p=self.root/self.paths['tr'];p.write_text(p.read_text(encoding='utf-8')+'[Missing](docs/missing.md)\n',encoding='utf-8')
        self.save_manifest()
        self.assertTrue(any('missing documentation link' in e for e in checker.check(self.root)))

    def test_new_asset_readme_requires_all_five_languages(self):
        page = self.root/'assets/camera-service/new-model/README.md'
        page.parent.mkdir(parents=True)
        page.write_text('# New model\n', encoding='utf-8')
        self.assertIn('assets/camera-service/new-model/README.md: document has no five-language manifest entry',
                      checker.check(self.root))

    def test_unregistered_issue_form_is_not_skipped(self):
        (self.root/'.github/ISSUE_TEMPLATE/new.yml').write_text('name: New\n',encoding='utf-8')
        self.assertTrue(any('issue form has no five-language' in e for e in checker.check(self.root)))

    def test_example_readme_requires_all_five_documentation_languages(self):
        page = self.root/'examples/new-interface/README.md'
        page.parent.mkdir(parents=True)
        page.write_text('# Interface\n', encoding='utf-8')
        self.assertIn('examples/new-interface/README.md: document has no five-language manifest entry',
                      checker.check(self.root))


if __name__=='__main__':
    unittest.main()
