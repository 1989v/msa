import unittest
from geometry import clean_feature, polygon


class CleanupTests(unittest.TestCase):
    def test_valid_holes_are_unchanged(self):
        feature = {'osm': 'test/1', 'ring': [0,0,10,0,10,10,0,10,0,0], 'holes': [[2,2,4,2,4,4,2,4,2,2]]}
        self.assertEqual(clean_feature(feature), [feature])
        self.assertEqual(polygon(feature).area, 96)

    def test_self_intersection_retains_both_lobes(self):
        parts = clean_feature({'osm': 'test/2', 'ring': [0,0,2,2,0,2,2,0,0,0]})
        self.assertEqual(len(parts), 2)
        self.assertEqual(sum(polygon(p).area for p in parts), 2)
        self.assertTrue(all(polygon(p).is_valid for p in parts))
        self.assertTrue(all(clean_feature(p) == [p] for p in parts))

    def test_only_degenerate_line_is_removed(self):
        self.assertEqual(clean_feature({'ring': [0,0,1,0,1,0,0,0]}), [])


if __name__ == '__main__':
    unittest.main()
