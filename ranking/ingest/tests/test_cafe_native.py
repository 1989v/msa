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

    def test_starbucks_requires_the_same_sku_url_description_and_size(self):
        html = (FIXTURES / 'starbucks.html').read_text()
        self.assertEqual(len(self.parse('starbucks')), 1)
        self.assertEqual(self.parse('starbucks')[0]['volumeMl'], 355)
        for old, new in [('9200000003285', '9200000009999'), ('175kcal', '176kcal'), ("ml_standard : 355", "ml_standard : 356")]:
            self.assertIn(old, html)
            self.assertEqual(self.parse('starbucks', html.replace(old, new)), [])
        phrase = self.spec('starbucks')['descriptionContains']
        self.assertEqual(self.parse('starbucks', html.replace(phrase, 'ordinary base') + '<p>' + phrase + '</p>'), [])
        import re
        graph = json.loads(re.search(r'<script type="application/ld\+json">(.*?)</script>', html, re.S)[1])
        graph['@graph'][1]['description'] = 'ordinary base'
        # A same-page WebPage statement counts only when linked to this exact product.
        graph['@graph'][0]['mainEntity']['@id'] = 'https://www.starbucks.co.kr/menu/other#product'
        changed = re.sub(r'(<script type="application/ld\+json">).*?(</script>)', lambda m: m[1] + json.dumps(graph) + m[2], html, count=1, flags=re.S)
        self.assertEqual(self.parse('starbucks', changed), [])

    def test_dunkin_description_and_gram_serving_are_exact_per_variant(self):
        from html import escape
        data = native.a._inertia((FIXTURES / 'dunkin.html').read_text())
        detail = data['productCategory']['data']
        self.assertEqual(len(self.parse('dunkin')), 4)
        self.assertFalse(any('IB' in r['menuName'] for r in self.rows if r['drinkKey'] in {m['drinkKey'] for m in self.parse('dunkin')}))
        def page():
            return '<div data-page="' + escape(json.dumps({'props': data}), quote=True) + '"></div>'
        # Category-wide oat wording must not grant an item whose own description is missing.
        detail['PRODUCTS'][0]['EXPLAIN'] = 'ordinary latte'
        self.assertEqual(len(self.parse('dunkin', page())), 3)
        detail['PRODUCTS'][1]['NUTRITION_SERVING'] = '999'
        self.assertEqual(len(self.parse('dunkin', page())), 2)
        detail['id'] = 999
        self.assertEqual(self.parse('dunkin', page()), [])
        rows = [{**r, 'servingBasis': None} for r in self.rows]
        self.assertEqual(self.parse('dunkin', rows=rows), [])

    def test_venti_explicit_base_and_temperature_specific_nutrition(self):
        cases = {'432': 1, '501': 1, '502': 2}
        for uid, count in cases.items():
            spec = next(s for s in self.specs if s['brandSlug'] == 'theventi' and s['sourceUrl'].endswith('uid=' + uid))
            html = (FIXTURES / ('theventi-' + uid + '.html')).read_text()
            found = native.parse_source(spec, html, self.rows, '2026-12-09')
            self.assertEqual(len(found), count)
            self.assertTrue(all(e['sizeLabel'] == '라지' and e['volumeMl'] == 600 for e in found))
            self.assertEqual(native.parse_source(spec, html.replace(spec['descriptionContains'], 'oat flavour'), self.rows, '2026-12-09'), [])
            self.assertEqual(native.parse_source(spec, html + '<table><tr><td>adjacent product</td></tr></table>', self.rows, '2026-12-09'), [])
            if uid == '502':
                self.assertEqual({(e['temperature'], e['kcal'], e['sugarG']) for e in found}, {('HOT', 355, 28), ('ICE', 315, 27)})
                self.assertEqual(native.parse_source(spec, html.replace('(Iced)', '(unknown)'), self.rows, '2026-12-09'), [])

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
