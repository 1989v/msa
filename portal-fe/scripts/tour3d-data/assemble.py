#!/usr/bin/env python3
"""Publish only source-matched points; unsupported places remain map-only."""
import json,math,re
from pathlib import Path
from shapely.geometry import shape
ROOT=Path(__file__).resolve().parents[2];HERE=Path(__file__).parent;LOCAL=Path('/tmp/kr-travel-1228/tour3d')
def norm(v):return re.sub(r'[^가-힣a-z0-9]','',v.lower())
sites=json.loads((LOCAL/'selected.json').read_text());titles=json.loads((HERE/'titles-en.json').read_text());curated=json.loads((HERE/'curated-points.json').read_text());missing=[];report=[]
for s in sites:
 if s['id']=='gyeongbokgung':
  s.update(json.loads((HERE/'gyeongbokgung.site.json').read_text()));continue
 s['titleEn']=titles[s['aliases'][0]]
 evidence=json.loads((LOCAL/f"{s['id']}-evidence.json").read_text());features=evidence['features'];sx=111320*math.cos(math.radians(s['lat']))
 for row in [p for p in curated if p['contentId'] in s['contentIds']]:
  target=norm(row['title']);matches=[]
  aliases={'북촌1경': ['북촌1경창덕궁전경'],'석가탑':['삼층석탑'],'함인정':['창경궁함인정']}
  names={target,*aliases.get(target,[])}
  for f in features:
   if norm(f['tags'].get('name','')) in names and (f['tags'].get('building') or (row.get('kind')=='feature' and f['tags'].get('natural')=='water')):
    pt=shape(f['geometry']).representative_point();matches.append({'id':f['osm'].replace('/','-'),'lat':s['lat']-pt.y/110574,'lon':s['lon']+pt.x/sx})
  for f in evidence['pois']:
   if norm(f['name']) in names:matches.append({'id':f['osm'].replace('/','-'),'lat':f['lat'],'lon':f['lon']})
  if not matches:missing.append({'site':s['title'],'point':row['title'],'reason':'No exact named OSM geometry or POI in crop; ODII listener coordinates not substituted'});continue
  point=matches[0];point['kind']='feature' if point['id'].startswith('node-') else 'building';point.update({k:v for k,v in row.items() if k!='contentId'});s['points'].append(point)
 data=json.loads((ROOT/f"public/dioramas/tours/{s['id']}.json").read_text())
 report.append({'id':s['id'],'title':s['title'],'region':s['region'],'points':len(s['points']),'buildings':len(data['buildings']),'paths':len(data['paths']),'areas':len(data['areas'])})
catalogue={}
for path in (LOCAL/'queries').glob('*.json'):
 for a in json.loads(path.read_text())['data']['attractions']:catalogue[a['contentId']]=a
for site in sites:
 a=catalogue[site['contentIds'][0]];site['attractionId']=str(a['id'])
 if a.get('alternateId'):site['alternateId']=str(a['alternateId'])
(ROOT/'src/pages/place/tour3d/sites.json').write_text(json.dumps(sites,ensure_ascii=False,indent=2)+'\n');(HERE/'coverage-report.json').write_text(json.dumps({'sites':report,'unmatchedPoints':missing},ensure_ascii=False,indent=2)+'\n');print('ASSEMBLED',len(sites),'sites;',sum(len(s['points']) for s in sites),'points;',len(missing),'unmatched source points')
