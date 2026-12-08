"""Product-local, first-party native evidence regression fixtures, checked 2026-12-09."""
import json
from pathlib import Path
import unittest
from unittest.mock import patch
from src import cafe_native as native
from src.cafe_refresh import normalize_result

FIXTURES = Path(__file__).with_name('fixtures') / 'native'


class NativeEvidenceTest(unittest.TestCase):
    def setUp(self):
        self.rows = json.loads((FIXTURES / 'catalogue.json').read_text())
        self.specs = json.loads(native.MANIFEST.read_text())

    def spec(self, brand):
        return next(s for s in self.specs if s['brandSlug'] == brand)

    def parse(self, brand, html=None, rows=None):
        return native.parse_source(self.spec(brand), html or (FIXTURES / (brand + '.html')).read_text(), self.rows if rows is None else rows, '2026-12-09')

    def test_real_product_local_descriptions_and_exact_servings(self):
        expected = {'theventi': (1, 'oat'), 'mega': (2, 'almond'), 'paik': (2, 'almond'), 'coffeebean': (1, 'oat'), 'coffeebanhada': (3, 'soy')}
        for brand, (count, milk) in expected.items():
            with self.subTest(brand=brand):
                found = self.parse(brand)
                self.assertEqual(len(found), count)
                self.assertTrue(all(e['nativeMilk'] == milk and e['status'] == 'native' and not e['options'] for e in found))
        # A milk allergen is retained and does not disprove an almond recipe.
        self.assertTrue(any('우유' in (r.get('allergens') or '') for r in self.rows if r['brandSlug'] == 'paik'))
        self.assertEqual(self.parse('theventi')[0]['sizeLabel'], '라지')
        self.assertIsNone(self.parse('coffeebean')[0]['temperature'])

    def test_name_flavour_or_adjacent_description_is_not_evidence(self):
        for brand in ('mega', 'paik', 'coffeebean', 'coffeebanhada', 'theventi'):
            html = (FIXTURES / (brand + '.html')).read_text()
            phrase = self.spec(brand)['descriptionContains']
            html = html.replace(phrase, 'ordinary base') + '<p>' + phrase + '</p>'
            self.assertEqual(self.parse(brand, html), [])
        html = (FIXTURES / 'coffeebean.html').read_text().replace('바닐라빈 오트 콜드브루', '인접한 다른 메뉴')
        self.assertEqual(self.parse('coffeebean', html), [])

    def test_changed_identity_source_nutrition_and_verified_substitution_are_not_overwritten(self):
        for field, value in [('sourceUrl', 'https://example.org/other'), ('menuName', 'other'), ('volumeMl', 9999), ('kcal', 9999), ('temperature', 'HOT'), ('sizeLabel', 'other'), ('milkOptions', {'status': 'verified', 'options': ['soy']})]:
            rows = [{**r, field: value} for r in self.rows]
            self.assertEqual(self.parse('coffeebanhada', rows=rows), [])

    def test_scoped_staging_has_no_nutrition_and_keeps_evidence_only_marker(self):
        spec = self.spec('coffeebanhada')
        with patch.object(native, 'MANIFEST') as manifest:
            manifest.read_text.return_value = json.dumps([spec])
            result = native.collect('coffeebanhada', lambda url: (FIXTURES / 'coffeebanhada.html').read_bytes(), self.rows)
        payload = normalize_result('native-test', 'coffeebanhada', result)
        self.assertEqual(payload['rows'], [])
        self.assertEqual(len(payload['milk']), 3)
        self.assertTrue(payload['details']['evidenceOnly'])
        self.assertEqual(payload['milkStatus'], 'partial')


if __name__ == '__main__':
    unittest.main()
