"""Offline bundled location data, stable labels and Unicode search integration."""
from dataclasses import FrozenInstanceError
import gzip
import hashlib
import json
from pathlib import Path
import tempfile
import tomllib
import unittest

from drone_service.locations import City, Country, LocationCatalog, normalize_search

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / 'src/drone_service/location_data'
LANGUAGES = {'en', 'tr', 'zh', 'hi', 'ar', 'de', 'fr', 'it', 'ru', 'sw', 'th', 'zh_tw'}


class LocationCatalogTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.catalog = LocationCatalog()
        cls.provenance = json.loads((DATA / 'provenance.json').read_text(encoding='utf-8'))

    def test_snapshot_count_unique_ids_country_isolation_and_registration_limits(self):
        countries = self.catalog.countries()
        self.assertEqual(len(countries), 250)
        self.assertEqual(len({country.code for country in countries}), 250)
        city_ids, count = set(), 0
        for country in countries:
            with self.subTest(country=country.code):
                self.assertLessEqual(len(country.name), 80)
                cities = self.catalog.cities(country.code)
                self.assertEqual(len(cities), country.city_count)
                self.assertEqual(len({normalize_search(city.label) for city in cities}), len(cities))
                for city in cities:
                    self.assertIsInstance(city, City)
                    self.assertEqual(city.country_code, country.code)
                    self.assertNotIn(city.id, city_ids)
                    city_ids.add(city.id)
                    self.assertTrue(city.name)
                    self.assertLessEqual(len(city.label), 120)
                count += len(cities)
        self.assertEqual(count, 155262)
        self.assertEqual(count, self.provenance['city_count'])
        self.assertLessEqual(self.catalog._city_records.cache_info().currsize, 8)

    def test_turkey_contains_only_81_provinces_with_stable_ids_and_clean_labels(self):
        choices = self.catalog.cities('TR')
        self.assertEqual(len(choices), 81)
        self.assertEqual({city.region_code for city in choices}, {f'{number:02}' for number in range(1, 82)})
        self.assertTrue(all(city.id < 0 for city in choices))
        self.assertTrue(all(city.label == city.name == city.region for city in choices))
        names = {city.name for city in choices}
        self.assertTrue({'İstanbul', 'Ankara', 'İzmir', 'Iğdır', 'Düzce'} <= names)
        self.assertFalse({'Kadıköy', 'Esenyurt', 'Silivri', 'Alanya', 'Pendik'} & names)
        istanbul = self.catalog.cities('TR', 'istanbul')
        self.assertEqual(len(istanbul), 1)
        self.assertEqual((istanbul[0].id, istanbul[0].label), (-2170, 'İstanbul'))
        reloaded = next(city for city in LocationCatalog().cities('TR') if city.id == istanbul[0].id)
        self.assertEqual(reloaded.label, istanbul[0].label)
        override = self.provenance['country_choice_overrides']['TR']
        self.assertEqual(override['selection_kind'], 'province')
        self.assertEqual(override['source_city_records_replaced'], 988)

    def test_twelve_localized_country_names_and_canonical_name_remain_separate(self):
        turkey = self.catalog.country('tr')
        self.assertIsInstance(turkey, Country)
        self.assertEqual(turkey.code, 'TR')
        self.assertEqual(turkey.name, 'Turkey')
        self.assertEqual(turkey.display_name('tr'), 'Türkiye')
        self.assertEqual(turkey.display_name('ar'), 'تركيا')
        self.assertEqual(turkey.display_name('missing-locale'), turkey.name)
        self.assertIn('Türkiye', turkey.aliases)
        self.assertIn('TR', turkey.aliases)
        for country in self.catalog.countries():
            with self.subTest(country=country.code):
                self.assertEqual(set(country.translations), LANGUAGES)
                self.assertTrue(all(country.translations.values()))
        self.assertTrue(all(not codes for codes in self.provenance['country_label_fallbacks'].values()))

    def test_region_and_source_id_disambiguate_duplicate_city_names(self):
        springfields = [city for city in self.catalog.cities('US', 'Springfield') if city.name == 'Springfield']
        self.assertGreater(len(springfields), 2)
        colorado = next(city for city in springfields if city.id == 126906)
        illinois = next(city for city in springfields if city.id == 126890)
        self.assertEqual(colorado.label, 'Springfield — Colorado')
        self.assertEqual(illinois.label, 'Springfield — Illinois')
        duplicate = [city for city in self.catalog.cities('AO', 'Sumbe') if city.name == 'Sumbe']
        self.assertGreaterEqual(len(duplicate), 2)
        self.assertTrue(all(f'[#{city.id}]' in city.label for city in duplicate))

    def test_unicode_search_is_case_width_and_latin_accent_tolerant(self):
        self.assertEqual(normalize_search('  İSTANBUL  '), normalize_search('istanbul'))
        self.assertEqual(normalize_search('Iğdır'), normalize_search('igdir'))
        self.assertEqual(normalize_search('São Paulo'), normalize_search('Sao Paulo'))
        self.assertEqual(normalize_search('Ｓｐｒｉｎｇｆｉｅｌｄ'), 'springfield')
        self.assertIn('ि', normalize_search('हिन्दी'))  # Do not strip non-Latin vowel marks.
        self.assertEqual(normalize_search('北京'), '北京')
        result = self.catalog.cities('TR', 'istanbul', limit=20)
        self.assertTrue(result)
        self.assertTrue(all('istanbul' in normalize_search(city.label) for city in result))
        self.assertEqual(self.catalog.cities('US', 'Springfield Colorado')[0].id, 126906)

    def test_missing_country_does_not_read_a_path_and_empty_country_is_explicit(self):
        self.assertEqual(self.catalog.cities('AQ'), ())
        self.assertIn('AQ', self.provenance['countries_without_cities'])
        self.assertEqual(len(self.provenance['countries_without_cities']), 26)
        for code in ('../TR', '/TR', 'unknown', None):
            with self.subTest(code=code), self.assertRaises(KeyError):
                self.catalog.cities(code)
        for limit in (-1, True, 1.5):
            with self.subTest(limit=limit), self.assertRaises(ValueError):
                self.catalog.cities('TR', limit=limit)
        self.assertEqual(self.catalog.cities('TR', limit=0), ())

    def test_country_direct_cities_are_retained_without_inventing_a_region(self):
        cities = self.catalog.cities('EH')
        city = next(city for city in cities if city.id == 67127)
        self.assertEqual(city.name, 'Gueltat Zemmour')
        self.assertEqual(city.region, '')
        self.assertEqual(city.region_code, '')
        self.assertEqual(city.label, 'Gueltat Zemmour')

    def test_records_and_country_translation_mapping_cannot_be_mutated(self):
        country = self.catalog.country('TR')
        with self.assertRaises(FrozenInstanceError):
            country.name = 'Changed'
        with self.assertRaises(TypeError):
            country.translations['tr'] = 'Changed'
        self.assertIsInstance(self.catalog.cities('TR'), tuple)
        with self.assertRaises(FrozenInstanceError):
            self.catalog.cities('TR')[0].label = 'Changed'

    def test_package_files_and_original_notices_match_recorded_hashes(self):
        for record in self.provenance['files']:
            path = DATA / record['path']
            with self.subTest(path=record['path']):
                content = path.read_bytes()
                self.assertEqual(len(content), record['size_bytes'])
                self.assertEqual(hashlib.sha256(content).hexdigest(), record['sha256'])
        self.assertEqual(self.provenance['database_license'], 'ODbL-1.0')
        self.assertEqual(self.provenance['country_labels_license'], 'Unicode-3.0')
        self.assertEqual(len(list((DATA / 'cities').glob('*.json.gz'))), 250)
        self.assertEqual(len(list(DATA.glob('NOTICE-*.txt'))), 5)
        self.assertTrue((DATA / 'LICENSE-ODbL-1.0.txt').is_file())
        self.assertTrue((DATA / 'LICENSE-Unicode-3.0.txt').is_file())

    def test_wheel_package_data_patterns_cover_every_catalog_file(self):
        config = tomllib.loads((ROOT / 'pyproject.toml').read_text(encoding='utf-8'))
        patterns = config['tool']['setuptools']['package-data']['drone_service']
        matched = {path.resolve() for pattern in patterns for path in (ROOT / 'src/drone_service').glob(pattern) if path.is_file()}
        self.assertTrue({path.resolve() for path in DATA.rglob('*') if path.is_file()} <= matched)

    def test_country_file_mismatch_is_rejected_when_selected(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / 'cities').mkdir()
            country = {'code': 'AA', 'name': 'Fixture', 'native': '', 'translations': {}, 'city_count': 0}
            (root / 'countries.json').write_text(json.dumps({'schema_version': 1, 'countries': [country]}))
            (root / 'cities/AA.json.gz').write_bytes(gzip.compress(json.dumps({'schema_version': 1,
                'country_code': 'BB', 'regions': [], 'cities': []}).encode()))
            catalog = LocationCatalog(root)  # Metadata can be opened without parsing city files.
            with self.assertRaisesRegex(ValueError, 'does not match'):
                catalog.cities('AA')


if __name__ == '__main__':
    unittest.main()
