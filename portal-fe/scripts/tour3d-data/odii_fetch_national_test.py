import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
from odii import IngestionError
from odii_fetch_national import fetch, Client

class FetchTests(unittest.TestCase):
    class Fake:
        def page(self,endpoint,lang,page):
            row=dict(langCode=lang,tid='1',tlid='2',title='Title')
            if endpoint=='storyBasedList':row.update(stid='3',stlid='4',script='Text')
            return dict(totalCount=1,pageNo=page,items={'item':[row]})
    def test_all_four_locales_complete(self):
        with tempfile.TemporaryDirectory() as t:
            counts=fetch(Path(t),self.Fake(),1)
            self.assertEqual(len(counts),8)
            self.assertTrue(all(x==1 for x in counts.values()))
    def test_budget_failure_keeps_old_snapshots(self):
        with tempfile.TemporaryDirectory() as t:
            path=Path(t)/'themeBasedList-ko.jsonl';path.write_text('old snapshot')
            fake=self.Fake();base=fake.page
            def fail(endpoint,lang,page):
                if lang=='jp':raise IngestionError('budget')
                return base(endpoint,lang,page)
            fake.page=fail
            with self.assertRaises(IngestionError):fetch(Path(t),fake,1)
            self.assertEqual(path.read_text(),'old snapshot')
            self.assertEqual(len(list(Path(t).iterdir())),1)
    def test_incomplete_and_duplicate_pages_rejected(self):
        for duplicate in (False,True):
            with tempfile.TemporaryDirectory() as t:
                fake=self.Fake();base=fake.page
                def invalid(endpoint,lang,page):
                    body=base(endpoint,lang,page)
                    body['totalCount']=2
                    if duplicate:body['items']['item']*=2
                    return body
                fake.page=invalid
                with self.assertRaises(IngestionError):fetch(Path(t),fake,1)
                self.assertEqual(list(Path(t).iterdir()),[])

    def test_transport_failure_hides_key(self):
        with patch('odii_fetch_national.build_opener') as opener,patch('odii_fetch_national.time.sleep'),patch.dict('os.environ',{'ODII_API_KEY':'fake%2Bsecret'}):
            opener.return_value.open.side_effect=OSError('fake+secret')
            with self.assertRaisesRegex(IngestionError,'Official Odii request failed'):Client(1,1).page('themeBasedList','ko',1)
            with self.assertRaisesRegex(IngestionError,'budget exhausted'):Client(0,1).page('themeBasedList','ko',1)

if __name__=='__main__':unittest.main()
