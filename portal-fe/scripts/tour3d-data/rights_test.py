import unittest
from rights import photo_review, generate, ROOT
from pathlib import Path
import tempfile
from unittest.mock import patch
class RightsTest(unittest.TestCase):
    def test_exact_image_metadata(self):
        import json
        site={'contentIds':['123']}
        row={'source':'TOURAPI','contentId':'123','lang':'ko','imageUrl':'a','copyrightDivCd':'Type1','imagesRaw':json.dumps([{'contentid':'123','originimgurl':'https://tong.visitkorea.or.kr/b','cpyrhtDivCd':'Type1'}])}
        result=photo_review(row,site,'1')
        self.assertEqual(result['imageUrl']['rightsStatus'],'unknown-unmatched-representative-image')
        self.assertEqual(result['photos'][0]['identityStatus'],'exact-content-id')
        self.assertFalse(result['photos'][0]['permissionFor3DSale'])
        row['contentId']='999'
        self.assertEqual(photo_review(row,site,'1')['photos'][0]['identityStatus'],'unverified-site-or-image-identity')
    def test_absent(self):
        self.assertEqual(photo_review(None,{},'1')['status'],'missing-record')
    def test_missing_captures_preserve_existing_outputs(self):
        ledger=Path(__file__).with_name('rights-ledger.json')
        before=ledger.read_bytes()
        with tempfile.TemporaryDirectory() as directory:
            with self.assertRaises(FileNotFoundError): generate(Path(directory),'2026-12-29')
        self.assertEqual(ledger.read_bytes(),before)
    def test_capture_opt_in_and_sanitization_without_network(self):
        import importlib.util
        spec=importlib.util.spec_from_file_location('capture',Path(__file__).with_name('rights-capture.py'))
        module=importlib.util.module_from_spec(spec); spec.loader.exec_module(module)
        with patch.object(module.subprocess,'run') as network:
            with tempfile.TemporaryDirectory() as directory:
                with self.assertRaises(ValueError): module.capture(Path(directory))
            network.assert_not_called()
        result=module.sanitize({'data':{'source':'TOURAPI','title':'Test','secret':'discard','imageUrl':'https://example.test/image'}})
        self.assertNotIn('secret',result)
        self.assertEqual(set(result),set(module.FIELDS))
    def test_invalid_capture_fails_before_mutation(self):
        import json
        sites=json.loads((ROOT/'src/pages/place/tour3d/sites.json').read_text())
        with tempfile.TemporaryDirectory() as directory:
            first=sites[0]['attractionId']
            (Path(directory)/f'{first}.json').write_text(json.dumps({'source':'TOURAPI','contentId':'126508','lang':'en'}))
            with self.assertRaises(ValueError): generate(Path(directory),'2026-12-29')
if __name__=='__main__': unittest.main()
