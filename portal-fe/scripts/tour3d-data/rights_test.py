import unittest
from rights import photo_review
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
if __name__=='__main__': unittest.main()
