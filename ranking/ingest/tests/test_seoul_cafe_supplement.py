import csv,tempfile,unittest
from datetime import datetime,timezone,timedelta
from pathlib import Path
from src import seoul_cafe_supplement as s
class SeoulSupplementTests(unittest.TestCase):
 def rows(self):
  rows=[]
  for n in range(25):
   row={k:'' for k in (*s.CRITICAL,'최종수정일자','데이터갱신일자','업태구분명')}
   row.update({'관리번호':str(n),'사업장명':'우지커피 테스트점','영업상태코드':'01','상세영업상태코드':'01','영업상태명':'영업/정상','도로명주소':'서울특별시 구로구 서해안로 2118, 105호','X좌표':'940296','Y좌표':'1942662','법정동코드':f'11{n:03d}00000','최종수정일자':'20260101','데이터갱신일자':'2026-01-01','업태구분명':'커피숍'});rows.append(row)
  return rows
 def collect(self,path,rows):
  with path.open('w',encoding='cp949',newline='') as f:
   w=csv.DictWriter(f,fieldnames=rows[0]);w.writeheader();w.writerows(rows)
  return s.collect(path,expected_rows=len(rows),expected_bytes=path.stat().st_size,expected_sha256=s.source_digest(path),transform=lambda x,y:(126.824717,37.4812699))
 def test_latest_closed_and_invalid_brand(self):
  with tempfile.TemporaryDirectory() as d:
   rows=self.rows();rows += [dict(rows[0],관리번호='closed'),dict(rows[0],관리번호='closed',최종수정일자='20260201',영업상태코드='03',폐업일자='20260201'),dict(rows[0],관리번호='bad',사업장명='우지커피머신')]
   records,m=self.collect(Path(d)/'source.csv',rows)
   self.assertEqual(25,len(records));self.assertEqual(1,m['closedRows']);self.assertEqual(1,m['repeatedLicenseRows']);self.assertEqual(1,m['rejectedMapping'])
 def test_complete_source_guards(self):
  with tempfile.TemporaryDirectory() as d:
   p=Path(d)/'source.csv';self.collect(p,self.rows())
   with self.assertRaises(ValueError):s.collect(p,expected_rows=25,expected_bytes=p.stat().st_size,expected_sha256='bad')
   with self.assertRaises(ValueError):s.collect(p,expected_rows=26,expected_bytes=p.stat().st_size,expected_sha256=s.source_digest(p),transform=lambda x,y:(126.8,37.5))
   with self.assertRaises(ValueError):self.collect(p,self.rows()[:24])
 def test_corrupt_critical_field_is_rejected_without_losing_valid_districts(self):
  with tempfile.TemporaryDirectory() as d:
   p=Path(d)/'source.csv';rows=self.rows();rows.append(dict(rows[0],관리번호='corrupt',사업장명='CORRUPT'));self.collect(p,rows)
   p.write_bytes(p.read_bytes().replace(b'CORRUPT',b'\xff'))
   records,m=s.collect(p,expected_rows=26,expected_bytes=p.stat().st_size,expected_sha256=s.source_digest(p),transform=lambda x,y:(126.8,37.5))
   self.assertEqual(25,len(records));self.assertEqual(1,m['rejectedCriticalEncoding'])
 def payload(self,rows,date=None):
  now=datetime.now(timezone.utc)
  return s.pack(rows,dict(eligibleRecords=len(rows),districts=25,sourceRows=149015),source_as_of=date or now.date().isoformat(),fetched_at=now.isoformat(),source_sha256='a'*64,source_bytes=69606839)[0]
 def test_atomic_invalid_shrink_stale_retains_good(self):
  with tempfile.TemporaryDirectory() as d:
   p=Path(d)/'snapshot.gz';rows=[[str(i)] for i in range(25)];good=self.payload(rows);s.publish(p,good)
   for bad in (b'broken',self.payload(rows[:1])):
    with self.assertRaises(Exception):s.publish(p,bad)
    self.assertEqual(good,p.read_bytes())
   with self.assertRaises(ValueError):self.payload(rows,(datetime.now(timezone.utc).date()-timedelta(days=91)).isoformat())
 def test_control_point(self):
  try:convert=s.transformer()
  except ImportError:self.skipTest('optional local pyproj tool')
  lng,lat=convert(940296.419275,1942662.458206)
  self.assertAlmostEqual(37.4812699,lat,places=6);self.assertAlmostEqual(126.824717,lng,places=6)
if __name__=='__main__':unittest.main()
