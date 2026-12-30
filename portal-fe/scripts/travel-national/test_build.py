import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
from build import export, clean, detail, region_code, licensed_image
from refresh import Budget, run
from types import SimpleNamespace

class CatalogTests(unittest.TestCase):
    def fixture(self, root):
        row={'contentid':'123','contenttypeid':'76','title':'<script>bad()</script>Palace','addr1':'Address','mapx':'127','mapy':'37','lDongRegnCd':'36110'}
        for lang in ('ja','zh-CN'):
            (root/(lang+'.jsonl')).write_text(json.dumps(row)+'\n')
        return row

    def test_export_links_details_and_is_idempotent(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp); self.fixture(root)
            (root/'reviewed-sites.json').write_text(json.dumps({'ja':{'123':'palace'},'zh-CN':{'123':'palace'}}))
            p=root/'details/ja';p.mkdir(parents=True)
            (p/'123.json').write_text(json.dumps({'common':{'contentid':'123','overview':'<p>Visit</p><script>x</script>'},'intro':{}}))
            out=root/'out'
            self.assertEqual(export(root,out,'2026-12-30'),{'ja':1,'zh-CN':1})
            index=json.loads((out/'ja/index.json').read_text()); item=index['items'][0]
            self.assertEqual((item['title'],item['region'],item['otherId']),('Palace','36','123'))
            self.assertTrue(item['detail'])
            self.assertEqual(json.loads((out/'ja/details/123.json').read_text())['overview'],'Visit')
            before=(out/'ja/index.json').stat().st_mtime_ns
            export(root,out,'2026-12-30')
            self.assertEqual(before,(out/'ja/index.json').stat().st_mtime_ns)

    def test_shards_include_only_licensed_listing_image_and_phone(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp);row=self.fixture(root)
            row.update(firstimage='https://tong.visitkorea.or.kr/a.jpg',cpyrhtDivCd='Type1',tel='<b>123</b>')
            for lang in ('ja','zh-CN'):
                (root/(lang+'.jsonl')).write_text(json.dumps(row)+'\n')
            export(root,root/'out','2026-12-30')
            shard=json.loads((root/'out/ja/places/23.json').read_text())
            self.assertEqual(shard['items'][0]['image'],row['firstimage'])
            self.assertEqual(shard['items'][0]['phone'],'123')
            self.assertEqual(len(list((root/'out/ja/places').glob('*.json'))),100)
            self.assertNotIn('image',json.loads((root/'out/ja/index.json').read_text())['items'][0])
            self.assertEqual(json.loads((root/'out/ja/places/99.json').read_text())['items'],[])

    def test_conflicting_and_withdrawn_licenses_suppress_images(self):
        allowed={'firstimage':'https://tong.visitkorea.or.kr/a.jpg','cpyrhtDivCd':'Type1'}
        for conflict in ({'cpyrhtDivCd':'Type3'},{'cpyrhtDivCd':''},{'firstimage':''}):
            self.assertIsNone(licensed_image(allowed,conflict))
            self.assertIsNone(licensed_image(conflict,allowed))

    def test_failure_does_not_publish_partial_output(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp);self.fixture(root)
            p=root/'details/zh-CN';p.mkdir(parents=True)
            (p/'123.json').write_text(json.dumps({'common':{'contentid':'999'}}))
            with self.assertRaises(ValueError):export(root,root/'out','2026-12-30')
            self.assertFalse((root/'out').exists())

    def test_official_intro_fields_and_multiline_sanitization(self):
        result=detail({'contentid':'123'},{'common':{'contentid':'123','tel':'Other phone'},'intro':{'contentid':'123','infocenterculture':'Desk: +82 2 123<br>Second desk','expguide':'<p>Tour</p><script>bad()</script>Workshop\nClass','expagerange':'All ages','spendtime':'2 hours','parkingfee':'Free'}})
        self.assertEqual(result['phone'],'Desk: +82 2 123\nSecond desk\nOther phone')
        self.assertEqual(result['experience'],'Tour\nWorkshop\nClass')
        self.assertEqual((result['age'],result['duration'],result['parkingFee']),('All ages','2 hours','Free'))
        self.assertEqual(clean('First\r\nSecond<br/>Third',multiline=True),'First\nSecond\nThird')

    def test_region_fallback_only_for_known_legacy_codes(self):
        for source,target in [('1','11'),('6','26'),('32','51'),('35','47'),('39','50')]:
            self.assertEqual(region_code({'areacode':source}),target)
        self.assertEqual(region_code({'areacode':'999'}),'')
        self.assertEqual(region_code({'lDongRegnCd':'12','areacode':'38'}),'12')
        self.assertEqual(region_code({'lDongRegnCd':'36110'}),'36')

    def test_image_rights_and_exact_https_host(self):
        common={'contentid':'123','cpyrhtDivCd':'Type1','firstimage':'https://tong.visitkorea.or.kr/cms/image.jpg'}
        self.assertIn('image',detail({'contentid':'123'},{'common':common}))
        for image in ('http://tong.visitkorea.or.kr/a','https://tong.visitkorea.or.kr.evil.test/a','https://user:password@tong.visitkorea.or.kr/a'):
            common['firstimage']=image
            self.assertIsNone(detail({'contentid':'123'},{'common':common}))
        common.update(firstimage='https://tong.visitkorea.or.kr/a',cpyrhtDivCd='Type3')
        self.assertIsNone(detail({'contentid':'123'},{'common':common}))

    def test_encoded_markup_is_removed(self):
        self.assertEqual(clean('&lt;script&gt;bad()&lt;/script&gt;&lt;b&gt;Safe&lt;/b&gt;'),'Safe')

    def test_invalid_coords_are_skipped(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp);row=self.fixture(root)
            row.update(contentid='456',mapx='NaN')
            with (root/'ja.jsonl').open('a') as f:f.write(json.dumps(row)+'\n')
            self.assertEqual(export(root,root/'out','2026-12-30')['ja'],2)
            self.assertNotIn('lat',json.loads((root/'out/ja/index.json').read_text())['items'][1])

    def test_partial_refresh_preserves_published_snapshot(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp); self.fixture(root)
            original=(root/'ja.jsonl').read_bytes()
            args=SimpleNamespace(cache=root,fetch=True,max_requests=1,delay=1,list_pages=1,detail_days=30)
            with patch.dict('os.environ',{'TOUR_API_KEY':'secret'}),patch.object(Budget,'get',return_value=({'totalCount':2},[{'contentid':'2'}])):
                with self.assertRaisesRegex(RuntimeError,'Incomplete page'): run(args)
            self.assertEqual(original,(root/'ja.jsonl').read_bytes())

    def test_daily_refresh_alternates_and_removes_only_complete_snapshot_ids(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp);self.fixture(root)
            args=SimpleNamespace(cache=root,fetch=True,max_requests=2,delay=1,list_pages=2,detail_days=30,detail_requests=0,locale='both')
            calls=[]
            def fake(client,service,endpoint,params):
                calls.append((service,params.copy()))
                return {'totalCount':1,'pageNo':1},[{'contentid':'999','contenttypeid':'76','title':'New'}]
            with patch.dict('os.environ',{'TOUR_API_KEY':'secret'}),patch.object(Budget,'get',new=fake):run(args)
            self.assertEqual([c[0] for c in calls],['JpnService2','ChsService2'])
            self.assertTrue(all(c[1]['arrange']=='A' for c in calls))
            for lang in ('ja','zh-CN'):
                self.assertEqual(json.loads((root/(lang+'.jsonl')).read_text())['contentid'],'999')

    def test_details_prioritize_sightseeing_and_alternate_locales(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp);row=self.fixture(root)
            for lang in ('ja','zh-CN'):
                shopping=dict(row,contentid='1',contenttypeid='82')
                with (root/(lang+'.jsonl')).open('a') as f:f.write(json.dumps(shopping)+'\n')
            args=SimpleNamespace(cache=root,fetch=True,max_requests=4,delay=1,list_pages=0,detail_days=30,detail_requests=4,locale='both')
            calls=[]
            def fake(client,service,endpoint,params):
                client.left-=1;calls.append((service,endpoint,params['contentId']))
                return {},[dict(contentid=params['contentId'])]
            with patch.dict('os.environ',{'TOUR_API_KEY':'secret'}),patch.object(Budget,'get',new=fake):run(args)
            self.assertEqual([(x[0],x[2]) for x in calls],[('JpnService2','123'),('JpnService2','123'),('ChsService2','123'),('ChsService2','123')])

    def test_encoded_key_is_decoded_once_and_redirects_refused(self):
        from refresh import NoRedirect
        with patch('urllib.request.build_opener') as opener,patch('time.sleep'),patch.dict('os.environ',{'TOUR_API_KEY':'fake%2Bkey%3D'}):
            opener.return_value.open.side_effect=OSError('stop')
            with self.assertRaises(RuntimeError):Budget(1,1).get('JpnService2','areaBasedList2',{})
            url=opener.return_value.open.call_args.args[0]
            self.assertIn('serviceKey=fake%2Bkey%3D',url)
            self.assertNotIn('%252B',url)
            with self.assertRaises(RuntimeError):NoRedirect().redirect_request(None,None,None,None,None,None)

    def test_budget_stops_before_network_and_errors_hide_key(self):
        with patch('urllib.request.build_opener') as opener,patch('time.sleep'),patch.dict('os.environ',{'TOUR_API_KEY':'secret'}):
            opener.return_value.open.side_effect=OSError('secret')
            budget=Budget(1,1)
            with self.assertRaisesRegex(RuntimeError,'Official API request failed'):budget.get('JpnService2','areaBasedList2',{})
            with self.assertRaisesRegex(RuntimeError,'budget exhausted'):budget.get('JpnService2','areaBasedList2',{})

if __name__=='__main__': unittest.main()
