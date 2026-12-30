import json
from pathlib import Path
import tempfile
import unittest
from odii import IngestionError
from odii_national import build, LANGS

class NationalTests(unittest.TestCase):
    def fixture(self,p):
        (p/'reviewed.json').write_text(json.dumps({'site-a':{'title':'A','tids':['1','2']},'site-b':{'title':'B','tids':['1']}}))
        for lang in LANGS:
            themes=[dict(langCode=lang,tid=t,tlid=t) for t in ('1','2')]
            stories=[dict(x,stid='10',stlid='100',title='Title',script='Safe transcript') for x in themes]
            stories.append(dict(langCode=lang,tid='1',tlid='1',stid='11',stlid='101',title='Bad',script='<script>bad</script>'))
            for prefix,rows in [('themeBasedList',themes),('storyBasedList',stories)]:
                (p/f'{prefix}-{lang}.jsonl').write_text(''.join(json.dumps(r)+'\n' for r in rows))

    def test_dedup_is_per_site_and_locale_and_bad_scripts_skipped(self):
        with tempfile.TemporaryDirectory() as t:
            p=Path(t);self.fixture(p)
            stats=build(p,p/'reviewed.json',p/'out',p/'manifest.json')
            self.assertEqual(stats['omittedUnsafeOrMissing'],8)
            self.assertEqual(stats['ko'],2)
            self.assertEqual(stats['documents'],8)
            self.assertEqual(len(json.loads((p/'out/site-a-ja.json').read_text())['stories']),1)
            first=(p/'manifest.json').read_bytes()
            build(p,p/'reviewed.json',p/'out',p/'manifest.json')
            self.assertEqual(first,(p/'manifest.json').read_bytes())

    def test_exact_tuple_duplicate_fails_before_publication(self):
        with tempfile.TemporaryDirectory() as t:
            p=Path(t);self.fixture(p)
            path=p/'storyBasedList-ko.jsonl'
            with path.open('a') as f:f.write(path.read_text().splitlines()[0]+'\n')
            with self.assertRaises(IngestionError):build(p,p/'reviewed.json',p/'out',p/'manifest.json')
            self.assertFalse((p/'out').exists())

if __name__=='__main__':unittest.main()
