import json
import tempfile
import unittest
from pathlib import Path
from odii import IngestionError
from odii_site_stories import build


class DestinationStoriesTest(unittest.TestCase):
    def test_offline_build_requires_exact_identity_and_rejects_markup(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / 'sites.json').write_text(json.dumps([{'id': 'test-site', 'title': 'Test'}]))
            (root / 'bindings.csv').write_text('3D 명소,한국어 테마 ID\nTest,123\n')
            item = dict(langCode='ko', tid='123', tlid='456', stid='789', stlid='101', title='Test', script='Plain source')
            snapshot = root / 'ko-123-456.json'
            snapshot.write_text(json.dumps([item]))
            def run():
                return build(root / 'bindings.csv', root, root / 'sites.json', root / 'output', root / 'index.json')
            self.assertEqual(run(), {'sites': 1, 'ko': 1, 'en': 0})
            output = json.loads((root / 'output/test-site-ko.json').read_text())
            self.assertEqual(output['association'], 'theme')
            self.assertNotIn('pointId', output['stories'][0])
            snapshot.write_text(json.dumps([{**item, 'tid': '999'}]))
            with self.assertRaises(IngestionError):
                run()
            self.assertEqual(json.loads((root / 'output/test-site-ko.json').read_text()), output)
            snapshot.write_text(json.dumps([{**item, 'script': '<script>bad</script>'}]))
            with self.assertRaises(IngestionError):
                run()

    def test_reviewed_poem_title_normalization(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / 'sites.json').write_text(json.dumps([{'id': 'seongsan', 'title': 'Test'}]))
            (root / 'bindings.csv').write_text('3D 명소,한국어 테마 ID\nTest,233\n')
            (root / 'en-233-650.json').write_text(json.dumps([dict(langCode='en', tid='233', tlid='650', stid='969', stlid='970', title='Title', script='Poem <The Good Old Seongsanpo Sea>')]))
            self.assertEqual(build(root / 'bindings.csv', root, root / 'sites.json', root / 'out', root / 'index.json')['en'], 1)
            self.assertIn('〈The Good Old Seongsanpo Sea〉', (root / 'out/seongsan-en.json').read_text())


if __name__ == '__main__':
    unittest.main()
