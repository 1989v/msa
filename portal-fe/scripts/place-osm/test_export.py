import unittest
import gzip
import json
import tempfile
import re
from pathlib import Path
from shapely.geometry import Polygon, LineString
from export import Exporter, EXTENT, WORLD, paths, project
import numpy as np

class GeometryTest(unittest.TestCase):
    def test_projection(self):
        x, y = project(np.array([[0., 0.]]))[0]
        self.assertEqual((x, y), (WORLD / 2, WORLD / 2))

    def test_cross_cell_clipping(self):
        exporter = Exporter()
        exporter.add(LineString([(EXTENT - 10, 10), (EXTENT + 10, 20)]), 'road')
        self.assertEqual(set(exporter.cells), {(0, 0), (1, 0)})
        self.assertEqual(exporter.cells[1, 0]['road'], ['M0,15L10,20'])

    def test_polygon_holes(self):
        geometry = Polygon([(0,0),(100,0),(100,100),(0,100)], [[(20,20),(80,20),(80,80),(20,80)]])
        self.assertEqual(paths(geometry, 0, 0)[0].count('Z'), 2)

    def test_osmium_area_assembly(self):
        # Exercise the real libosmium callbacks, including polygon WKB handling.
        xml = '<osm version="0.6"><node id="1" lat="37" lon="127"/><node id="2" lat="37" lon="127.001"/><node id="3" lat="37.001" lon="127.001"/><node id="4" lat="37.001" lon="127"/><way id="1"><nd ref="1"/><nd ref="2"/><nd ref="3"/><nd ref="4"/><nd ref="1"/><tag k="building" v="yes"/><tag k="historic" v="palace"/><tag k="name" v="Fixture palace"/></way></osm>'
        with tempfile.TemporaryDirectory() as directory:
            source = Path(directory) / 'fixture.osm'
            source.write_text(xml)
            exporter = Exporter()
            exporter.apply_file(str(source), locations=True)
            self.assertEqual(exporter.counts['building'], 1)
            self.assertTrue(any(cell.get('labels') for cell in exporter.cells.values()))

    def test_dense_subcells(self):
        portal = Path(__file__).resolve().parents[2]
        index = portal / 'src/pages/place/maps/osmDense.json'
        if not index.exists():
            self.skipTest('Generate dense cells first')
        dense = json.loads(index.read_text())
        root = portal / 'public/place-osm/v1'
        self.assertEqual(dense, sorted(set(dense)))
        total = 0
        for cell in dense:
            self.assertFalse((root / f'{cell}.bin').exists())
            for i in range(4):
                for j in range(4):
                    file = root / f'{cell}-{i}-{j}.bin'
                    payload = json.loads(gzip.decompress(file.read_bytes()))
                    total += 1
                    for layer, values in payload.items():
                        if layer == 'labels':
                            continue
                        for path in values:
                            for x, y in re.findall(r'(\d+),(\d+)', path):
                                self.assertTrue(i*1024 <= int(x) <= (i+1)*1024, file)
                                self.assertTrue(j*1024 <= int(y) <= (j+1)*1024, file)
        print(f'Dense split: {len(dense)} cells / {total} valid bounded subcells')

    def test_actual_nationwide_cells(self):
        root = Path(__file__).resolve().parents[2] / 'public/place-osm/v1'
        if not root.exists():
            self.skipTest('Run exporter first')
        def load(x, y):
            base = root / str(x) / f'{y}.bin'
            files = [base] if base.exists() else list(base.parent.glob(f'{y}-*-*.bin'))
            merged = {}
            for file in files:
                for key, values in json.loads(gzip.decompress(file.read_bytes())).items():
                    merged.setdefault(key, []).extend(values)
            return merged
        manifest = json.loads((root / 'manifest.json').read_text())
        self.assertLess(manifest['bytes'], 80_000_000)
        for name, lon, lat in [('Seoul',126.977,37.579),('Busan',129.0756,35.1796),('Jeju',126.5312,33.4996),('Gwangju',126.8526,35.1595),('Gangneung',128.8761,37.7519),('Daejeon',127.3845,36.3504)]:
            with self.subTest(region=name):
                x,y = project(np.array([[lon,lat]]))[0]
                payload = load(int(x//EXTENT), int(y//EXTENT))
                self.assertTrue(payload.get('major') or payload.get('road'))
                self.assertTrue(payload.get('building'))
        x,y = project(np.array([[126.977,37.579]]))[0]
        payload = load(int(x//EXTENT), int(y//EXTENT))
        labels = [label for dx in (-1,0,1) for dy in (-1,0,1)
                  for label in load(int(x//EXTENT)+dx,int(y//EXTENT)+dy).get('labels',[])]
        self.assertTrue(any(label[2] == '경복궁' for label in labels))

if __name__ == '__main__':
    unittest.main()
