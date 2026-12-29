"""Build only from previously downloaded public data. Never makes network requests.
Usage: python3 scripts/build-place-visit-extras.py /path/to/input
"""
import collections, csv, json, math, pathlib, sys
src=pathlib.Path(sys.argv[1]); out=pathlib.Path(__file__).resolve().parents[1]/'public/place-visit'
(out/'parking').mkdir(parents=True,exist_ok=True)
def load(n): return json.loads((src/(n+'.json')).read_text())
def save(p,x): p.write_text(json.dumps(x,ensure_ascii=False,separators=(',',':')))
shards=collections.defaultdict(list); seen=set()
for p in sorted(load('parking-1')+load('parking-2'),key=lambda p:p.get('REFERENCE_DATE',''),reverse=True):
 try: lat,lon=float(p['LATITUDE']),float(p['LONGITUDE'])
 except (ValueError,KeyError,TypeError): continue
 if p.get('PRKPLCE_SE')!='공영' or not (32<=lat<=39 and 124<=lon<=132): continue
 key=(p['PRKPLCE_NO'],lat,lon,p['PRKPLCE_NM'])
 if key in seen: continue
 seen.add(key)
 fields=['PRKPLCE_NM','RDNMADR','LNMADR','PARKINGCHRGE_INFO','BASIC_TIME','BASIC_CHARGE','ADD_UNIT_TIME','ADD_UNIT_CHARGE','OPER_DAY','WEEKDAY_OPER_OPEN_HHMM','WEEKDAY_OPER_COLSE_HHMM','SAT_OPER_OPER_OPEN_HHMM','SAT_OPER_CLOSE_HHMM','HOLIDAY_OPER_OPEN_HHMM','HOLIDAY_CLOSE_OPEN_HHMM','REFERENCE_DATE','PHONE_NUMBER']
 shards[f'{math.floor(lat*10)}-{math.floor(lon*10)}'].append([p['PRKPLCE_NO']+'|'+str(lat)+'|'+str(lon)+'|'+p['PRKPLCE_NM'],lat,lon,*[p.get(k,'') for k in fields]])
for key,rows in shards.items(): save(out/'parking'/(key+'.json'),rows)
trails={p['crsIdx']:p for p in load('duru-1')+load('duru-2')}
save(out/'trails.json',[{k:p.get(v,'') for k,v in dict(id='crsIdx',name='crsKorNm',region='sigun',km='crsDstnc',minutes='crsTotlRqrmHour',gpx='gpxpath',updated='modifiedtime').items()} for p in trails.values() if p.get('gpxpath','').startswith('https://www.durunubi.kr/')])
# Recommendations prefer named specific areas over broad tourism districts; ambiguous
# museum matches remain the containing area, never a claim about museum occupancy.
pref={'덕수궁':'POI009','동대문디자인플라자(DDP)':'POI083','광장시장':'POI060','남대문시장':'POI115','롯데월드타워 서울스카이':'POI120','롯데월드 어드벤처':'POI120','국립현대미술관 서울':'POI066','북촌한옥마을':'POI066'}
areas={}
for row in csv.DictReader((src/'seoul59.csv').open(encoding='utf-8-sig')):
 names=row['대표점이 들어가는 서울시 구역'].split(', '); codes=row['구역 코드'].split(', ')
 if codes==['']:continue
 code=pref.get(row['3D 명소'],codes[0]); areas[row['3D 명소']]={'code':code,'name':names[codes.index(code)],'candidates':codes}
save(out/'seoul-areas.json',areas)
save(out/'manifest.json',{'retrieved':'2026-12-29','parkingCount':len(seen),'parkingShards':list(shards),'trails':len(trails),'seoulMatchedSites':len(areas),'liveProviderEnabled':False,'sources':{'parking':'https://www.data.go.kr/data/15012896/standard.do','trails':'https://www.data.go.kr/data/15101974/openapi.do','seoul':'https://data.seoul.go.kr/dataList/OA-21285/A/1/datasetView.do'}})
print(len(seen),'public parking records;',len(shards),'shards;',len(trails),'trails;',len(areas),'Seoul matches')

import xml.etree.ElementTree as ET
(out/'routes').mkdir(exist_ok=True)
count=0
for key in trails:
 path=src/'paths'/(key+'.gpx')
 if not path.exists(): continue
 try:
  tree=ET.parse(path); pts=[(float(p.attrib['lat']),float(p.attrib['lon'])) for p in tree.iter() if p.tag.split('}')[-1] in ('trkpt','rtept') and 'lat' in p.attrib]
  pts=[p for p in pts if 32<=p[0]<=39 and 124<=p[1]<=132]
  if len(pts)<2:continue
  step=max(1,math.ceil(len(pts)/240)); reduced=pts[::step]
  if reduced[-1]!=pts[-1]:reduced.append(pts[-1])
  save(out/'routes'/(key+'.json'),[[round(a,5),round(b,5)] for a,b in reduced]);count+=1
 except (ET.ParseError,ValueError,KeyError):pass
print(count,'local route previews')
