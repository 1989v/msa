"""Offline Seoul public amenity builder. Raw files stay in the supplied cache.
Sources: OA-22501 Metro toilets (row dates 2024); OA-21065 shelters (2026-12-29).
Both official source pages state unrestricted reuse. Nationwide 15012892/15013199
snapshots were rejected because their coordinates and records date to 2017–2020.
"""
import collections,csv,json,math,pathlib,sys

def build(src,out):
 out.mkdir(parents=True,exist_ok=True);manifest={'retrieved':'2026-12-30','datasets':{}}
 for kind in ['toilet','shelter']:
  folder=out/kind;folder.mkdir(exist_ok=True)
  for old in folder.glob('*.json'): old.unlink()
  shards=collections.defaultdict(list)
  data=json.loads((src/'seoul-download.json').read_text())['DATA'] if kind=='toilet' else list(csv.DictReader((src/'seoul-heat.csv').open(encoding='cp949')))
  for i,p in enumerate(data):
   def v(key):return str(p.get(key) or '').strip()
   try:lat,lon=float(v('latitude' if kind=='toilet' else '위도')),float(v('longitude' if kind=='toilet' else '경도'))
   except ValueError:continue
   if not (32<=lat<=39 and 124<=lon<=132):continue
   row={'id':str(i),'lat':lat,'lon':lon,'phone':'','date':'2026-12-29'}
   if kind=='toilet':
    def count(a,b):return int(v(a))+int(v(b)) if v(a).isdigit() and v(b).isdigit() else None
    row.update(name=v('line_name')+' '+v('station_name'),address=' · '.join(filter(None,[v('road_address'),v('gate_type'),v('detail_location')])),hours=v('opening_hours'),phone=v('phone'),date=v('data_date'),accessible=count('male_disabled_toilet_count','female_disabled_toilet_count'),children=count('male_child_toilet_count','female_child_toilet_count'))
   else:row.update(name=v('쉼터명칭'),address=v('도로명주소'),hours=' '.join([v('기본운영_요일'),v('기본운영_시작시간')+'–'+v('기본운영_종료시간')]),note=v('비고'))
   shards[f'{math.floor(lat*10)}-{math.floor(lon*10)}'].append(row)
  for k,rows in shards.items():(folder/f'{k}.json').write_text(json.dumps(rows,ensure_ascii=False,separators=(',',':')))
  manifest['datasets'][kind]={'shards':sorted(shards),'count':sum(map(len,shards.values())),'source':'https://data.seoul.go.kr/dataList/'+('OA-22501' if kind=='toilet' else 'OA-21065')+'/S/1/datasetView.do','license':'Unrestricted reuse'}
 (out/'manifest.json').write_text(json.dumps(manifest,separators=(',',':')))
 print(json.dumps(manifest,ensure_ascii=False))
if __name__=='__main__':build(pathlib.Path(sys.argv[1]),pathlib.Path(__file__).resolve().parents[1]/'public/place-visit/amenities')
