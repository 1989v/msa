import copy
import json
import unittest
from pathlib import Path
from suwon_guides import HERE, ROOT, SITE_ID, points_for
from odii import targets


class SuwonGuideTest(unittest.TestCase):
    def setUp(self):
        self.site = next(s for s in json.loads((ROOT / 'src/pages/place/tour3d/sites.json').read_text()) if s['id'] == SITE_ID)
        self.model = json.loads((ROOT / f'public/dioramas/tours/{SITE_ID}.json').read_text())
        self.evidence = json.loads(Path(f'/tmp/kr-travel-1228/tour3d/{SITE_ID}-evidence.json').read_text())
        self.rows = json.loads((HERE / 'guide-suwon.json').read_text())

    def test_reviewed_guides_have_unique_footprints_and_bilingual_transcripts(self):
        points = points_for(self.site, self.model, self.evidence, self.rows)
        self.assertEqual(len(points), 19)
        for point in points:
            self.assertIn(point, self.site['points'])
        stories = json.loads((ROOT / f'public/dioramas/odii/{SITE_ID}.json').read_text())['stories']
        for point in points:
            matched = [s for s in stories if s['pointId'] == point['id']]
            self.assertEqual({s['lang'] for s in matched}, {'ko', 'en'})
            self.assertTrue(all(s['text'].strip() for s in matched))
        bindings = targets([self.site])
        self.assertEqual(len(bindings), 62)
        self.assertEqual(len({(b['lang'], b['sid']) for b in bindings}), 62)

    def test_duplicate_or_missing_footprint_fails_closed(self):
        model = copy.deepcopy(self.model)
        model['buildings'].append(next(b for b in model['buildings'] if b['osm'] == self.rows[0]['osm']))
        with self.assertRaises(AssertionError):
            points_for(self.site, model, self.evidence, self.rows)
        with self.assertRaises(AssertionError):
            points_for(self.site, dict(buildings=[]), self.evidence, self.rows)

    def test_wrong_language_binding_fails_closed(self):
        rows = copy.deepcopy(self.rows)
        rows[0]['audioUrlEn'] = rows[0]['audioUrl']
        with self.assertRaises(AssertionError):
            points_for(self.site, self.model, self.evidence, rows)
