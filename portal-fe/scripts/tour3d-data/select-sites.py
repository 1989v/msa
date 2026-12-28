#!/usr/bin/env python3
"""Resolve an explicit curated denominator against real public service records.
Full responses remain local. Missing/ambiguous matches are reported, not invented.
"""
import concurrent.futures,json,re,subprocess
from pathlib import Path
from urllib.parse import urlencode
ROOT=Path(__file__).resolve().parents[2]
CACHE=Path('/tmp/kr-travel-1228/tour3d/queries');CACHE.mkdir(parents=True,exist_ok=True)
regions={'11':('서울','경복궁|창덕궁과 후원|창경궁|덕수궁|경희궁|종묘|서울 운현궁|북촌한옥마을|남산서울타워|남산공원|청계천|동대문디자인플라자|국립중앙박물관|국립현대미술관 서울|서울시립미술관|전쟁기념관|롯데월드타워 서울스카이|롯데월드 어드벤처|명동거리|인사동|광장시장|남대문시장|망원시장|통인시장|홍대|성수동|서울숲|여의도한강공원|반포한강공원|뚝섬한강공원|선유도공원|서울식물원|하늘공원|월드컵공원|올림픽공원|서대문형무소역사관|서대문독립공원|이화벽화마을|낙산공원|정동길|광화문광장|조계사|봉은사|길상사|서울 암사동 유적|서울 어린이대공원|국립민속박물관|국립한글박물관|서울역사박물관|국립고궁박물관|경의선숲길|북악산|인왕산|보라매공원|양재시민의숲|동대문|숭례문|남산골한옥마을|성균관|세빛섬'), '26':('부산','해운대해수욕장|해동용궁사|감천문화마을'),'27':('대구','동화사|서문시장|수성못'),'28':('인천','송도 센트럴파크|인천 차이나타운|월미공원'),'29':('광주','국립아시아문화전당|무등산국립공원|양림동 펭귄마을'),'30':('대전','한밭수목원|엑스포과학공원|우암사적공원'),'31':('울산','대왕암공원|간절곶|태화강 국가정원'),'36':('세종','세종호수공원|국립세종수목원|베어트리파크'),'41':('경기','수원 화성|한국민속촌|남한산성'),'51':('강원','경포대|낙산사|설악산국립공원'),'43':('충북','법주사|단양 도담삼봉|청남대'),'44':('충남','공주 공산성|부여 정림사지|해미읍성'),'52':('전북','전주한옥마을|경기전|광한루원'),'46':('전남','순천만습지|담양 죽녹원|여수 오동도'),'47':('경북','불국사|경주 동궁과 월지|안동 하회마을'),'48':('경남','진주성|통영 동피랑마을|합천 해인사'),'50':('제주','성산일출봉|제주 천지연폭포|제주 정방폭포')}
def norm(x):return re.sub(r'[^가-힣a-z0-9]','',x.lower())
def fetch(item):
 code,region,target=item;path=CACHE/(code+'-'+target+'.json')
 query={'lang':'ko','size':30,'keyword':target}
 if code in ('29','46'):query['areaCode']={'29':'5','46':'38'}[code]
 else:query['sidoCode']=code
 url='https://place.1989v.com/api/search/attractions?'+urlencode(query)
 if not path.exists():path.write_bytes(subprocess.check_output(['curl','-fsS','--max-time','40',url]))
 data=json.loads(path.read_text())['data']['attractions']
 overrides={'종묘':'126510','동대문':'126514','감천문화마을':'1997221','수원 화성':'125555','전주한옥마을':'264284','불국사':'126166','안동 하회마을':'894027','성균관':'126517','남한산성':'125449','창덕궁과 후원':'127642','동대문디자인플라자':'2470006','서울시립미술관':'130071','성수동':'2930901','국립민속박물관':'2608977','수성못':'1115613','양림동 펭귄마을':'2603494','공주 공산성':'125949','부여 정림사지':'126650','성산일출봉':'126435','명동거리':'264311','양재시민의숲':'1131275','서문시장':'132532','엑스포과학공원':'125994','경포대':'125790','법주사':'125906','단양 도담삼봉':'125913','해미읍성':'125990','경기전':'147656','담양 죽녹원':'128834','통영 동피랑마을':'753306','합천 해인사':'126175','제주 천지연폭포':'126438','제주 정방폭포':'126437'}
 if target in overrides:data=[a for a in data if a['contentId']==overrides[target]]
 matches=[a for a in data if norm(a['title'])==norm(target)]
 if target in overrides:matches=data
 exact=[a for a in matches if norm(a['title'])==norm(target)];matches=exact or matches
 matches.sort(key=lambda a:len(norm(a['title'])))
 if not matches:return None,{'region':region,'target':target,'reason':'no reviewed exact service identity'}
 a=matches[0]
 if not a.get('latitude') or not a.get('longitude'):return None,{'region':region,'target':target,'reason':'no coordinates'}
 # Retain only a reproducible identity, not catalogue responses or overviews.
 site={'id':'gyeongbokgung' if a['contentId']=='126508' else 'tour-'+a['contentId'],'title':a['title'],'region':region,'sidoCode':code,'lat':a['latitude'],'lon':a['longitude'],'radius':450,'aliases':[target],'contentIds':[a['contentId']],'points':[],'level':'map'}
 if a['contentId']=='125555':site.update(lat=37.2845,lon=127.016,radius=750)
 return site,None
if __name__=='__main__':
 items=[(code,region,target) for code,(region,names) in regions.items() for target in names.split('|')]
 with concurrent.futures.ThreadPoolExecutor(max_workers=3) as pool:results=list(pool.map(fetch,items))
 sites=[a for a,b in results if a];omissions=[b for a,b in results if b]
 old=json.loads((ROOT/'src/pages/place/tour3d/sites.json').read_text());byid={s['id']:s for s in sites}
 byid['gyeongbokgung']=json.loads(Path(__file__).with_name('gyeongbokgung.site.json').read_text())
 Path('/tmp/kr-travel-1228/tour3d/selected.json').write_text(json.dumps(list(byid.values()),ensure_ascii=False,indent=2)+'\n')
 report={'denominator':len(items),'matched':len(byid),'omissions':omissions,'method':'Explicit representative list resolved by exact title or individually reviewed service content ID within region; not a popularity ranking or exhaustive Seoul coverage.'}
 Path(__file__).with_name('selection-report.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n');print(json.dumps(report,ensure_ascii=False))
