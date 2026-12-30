import json
from pathlib import Path
from types import SimpleNamespace
import unittest
from export_toilets import Toilets

class ToiletTest(unittest.TestCase):
    def test_access_and_optional_fields(self):
        handler = Toilets()
        for index, access in enumerate([None, 'yes', 'public', 'private', 'customers', 'no']):
            tags = {'amenity': 'toilets'}
            if access:
                tags['access'] = access
            handler.add(SimpleNamespace(tags=tags, id=index), 37.58, 126.98, 'n')
        self.assertEqual(len(handler.rows), 3)
        self.assertNotIn('wheelchair', handler.rows[0])
        self.assertNotIn('name', handler.rows[0])
        handler.add(SimpleNamespace(tags={'amenity':'toilets','indoor':'yes'}, id=9), 37.58, 126.98, 'n')
        self.assertEqual(len(handler.rows), 3)

    def test_snapshot_regions(self):
        path = Path(__file__).resolve().parents[2] / 'public/place-osm/toilets.json'
        if not path.exists():
            self.skipTest('Generate toilets first')
        rows = json.loads(path.read_text())
        self.assertGreater(len(rows), 100)
        self.assertEqual(len(rows), len({row['id'] for row in rows}))
        for name, lon, lat, radius in [('Gyeongbokgung',126.977,37.579,0.02), ('Jeju',126.5312,33.4996,0.06), ('Busan',129.0756,35.1796,0.08)]:
            matches = [r for r in rows if abs(r['lon']-lon)<radius and abs(r['lat']-lat)<radius]
            with self.subTest(region=name):
                self.assertTrue(matches)
            print(f'{name}: {len(matches)} mapped public toilets in sample bounds')

if __name__ == '__main__':
    unittest.main()
