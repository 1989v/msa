#!/usr/bin/env python3
"""Publish only source-matched points; unsupported places remain map-only."""
import argparse,json,math,re
from pathlib import Path
from shapely.geometry import shape
ROOT=Path(__file__).resolve().parents[2];HERE=Path(__file__).parent;LOCAL=Path('/tmp/kr-travel-1228/tour3d')
def norm(v):return re.sub(r'[^가-힣a-z0-9]','',v.lower())
parser=argparse.ArgumentParser();parser.add_argument('--only', nargs='+', help='Update only these site IDs, preserving all other published records');parser.add_argument('--rebuild-node-evidence', metavar='PBF', help='Rebuild named guide-node evidence from a local OSM PBF before assembly');args=parser.parse_args()
published=json.loads((ROOT/'src/pages/place/tour3d/sites.json').read_text())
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
   if (f['osm']==row['osm'] if row.get('osm') else norm(f['tags'].get('name','')) in names and (f['tags'].get('building') or (row.get('kind')=='feature' and f['tags'].get('natural')=='water'))):
    pt=shape(f['geometry']).representative_point();matches.append({'id':f['osm'].replace('/','-'),'lat':s['lat']-pt.y/110574,'lon':s['lon']+pt.x/sx})
  for f in evidence['pois']:
   if (f['osm']==row['osm'] if row.get('osm') else norm(f['name']) in names):matches.append({'id':f['osm'].replace('/','-'),'lat':f['lat'],'lon':f['lon']})
  if row.get('osmLocation'):
   matches=[{'id':row['osm'].replace('/','-'),**row['osmLocation']}]
  if not matches:missing.append({'site':s['title'],'point':row['title'],'reason':'No exact named OSM geometry or POI in crop; ODII listener coordinates not substituted'});continue
  point=matches[0];point['kind']='feature' if point['id'].startswith('node-') else 'building';point.update({k:v for k,v in row.items() if k not in ('contentId','osm','osmLocation')});s['points'].append(point)
new_rows=[]
for guide_path in sorted(HERE.glob('guide-*.json')):
 new_rows.extend(json.loads(guide_path.read_text()))
if args.rebuild_node_evidence:
 import osmium
 needed={int(row['osm'].split('/')[1]):row for row in new_rows if row.get('osmLocation') and row['osm'].startswith('node/')}
 records=[];found=set()
 for node in osmium.FileProcessor(args.rebuild_node_evidence,osmium.osm.NODE).with_filter(osmium.filter.IdFilter(list(needed))):
  row=needed[node.id];index=next(i for i,site in enumerate(sites,1) if row['contentId'] in site['contentIds'])
  assert node.tags.get('name'), ('Unnamed PBF node',node.id)
  lat,lon=node.location.lat,node.location.lon
  assert all(abs(row['osmLocation'][k]-v)<0.00001 for k,v in [('lat',lat),('lon',lon)]), ('PBF/manifest coordinate mismatch',node.id)
  records.append([index,0,node.id,lat,lon,node.tags['name'],node.tags.get('amenity') or node.tags.get('shop') or node.tags.get('tourism') or 'named'])
  found.add(node.id)
 assert found==set(needed), ('Missing PBF guide nodes',set(needed)-found)
 destination=LOCAL.parent/'guide-depth/markets.json';destination.parent.mkdir(parents=True,exist_ok=True)
 destination.write_text(json.dumps(sorted(records),ensure_ascii=False,indent=2)+'\n')
 print('REBUILT',len(records),'named node records from local PBF')
new_keys=set()
for row in new_rows:
 assert re.fullmatch(r'(node|way|relation)/[0-9]+',row.get('osm','')), row
 candidates=[s for s in sites if row['contentId'] in s['contentIds']]
 assert len(candidates)==1, ('Unknown or ambiguous contentId',row)
 site=candidates[0]; key=(site['id'],row['osm'])
 assert key not in new_keys, ('Duplicate guide identity',key)
 new_keys.add(key)
 assert all(isinstance(row.get(k),str) and row[k].strip() for k in ('title','titleEn','description','descriptionEn','sourceUrl')), key
 assert row['sourceUrl'].startswith('https://'), key
 evidence=json.loads((LOCAL/f"{site['id']}-evidence.json").read_text())
 features=[f for f in evidence['features'] if f['osm']==row['osm']]
 pois=[f for f in evidence.get('pois',[]) if f['osm']==row['osm']]
 if not features and not pois and row.get('osmLocation'):
  records=json.loads((LOCAL.parent/'guide-depth/markets.json').read_text())
  records=[r for r in records if row['osm']==f'node/{r[2]}' and sites[r[0]-1]['id']==site['id']]
  assert len(records)==1, ('Missing named PBF record',key)
  r=records[0];pois=[{'osm':row['osm'],'name':r[5],'lat':r[3],'lon':r[4]}]
 assert features or pois, ('Missing/stale exact OSM evidence',key)
 named=[f for f in features+pois if f.get('name') or f.get('tags',{}).get('name')]
 assert named, ('Unnamed guide anchor',key)
 if pois:
  point={k:pois[0][k] for k in ('lat','lon')}
 else:
  pt=shape(features[0]['geometry']).representative_point()
  point={'lat':site['lat']-pt.y/110574,'lon':site['lon']+pt.x/(111320*math.cos(math.radians(site['lat'])))}
 if row.get('osmLocation'):
  assert all(abs(row['osmLocation'][k]-point[k])<0.00001 for k in ('lat','lon')), ('Unverified coordinate override',key)
 point.update({k:v for k,v in row.items() if k not in ('contentId','osm','osmLocation')})
 point['id']=row['osm'].replace('/','-')
 point.setdefault('kind','feature' if row['osm'].startswith('node/') else 'building')
 assert point['kind'] in ('building','feature'), ('Unsupported point kind',key)
 existing=next((p for p in site['points'] if p['id']==point['id']),None)
 if existing:
  assert existing==point, ('Refusing to replace published guide',key)
 else:
  assert not any(abs(p['lat']-point['lat'])<1e-7 and abs(p['lon']-point['lon'])<1e-7 for p in site['points']), ('Duplicate coordinates',key)
  assert not any(p['description']==point['description'] or p['descriptionEn']==point['descriptionEn'] for p in site['points']), ('Repeated guide copy',key)
  site['points'].append(point)
if args.only:
 selected=set(args.only);generated={s['id']:s for s in sites}
 assert selected <= generated.keys(), 'Unknown targeted site ID'
 sites=[generated[s['id']] if s['id'] in selected else s for s in published]
# Shared summit guide keeps its verified original GPS anchor in both crops.
tower=next(s for s in sites if s['id']=='tour-126535')
park=next(s for s in sites if s['id']=='tour-126485')
park['radius']=json.loads((ROOT/'public/dioramas/tours/tour-126485.json').read_text())['radius']
point=next(p for p in tower['points'] if p['id']=='relation-16474080')
park['points']=[p for p in park['points'] if p['id']!=point['id']]+[dict(point)]
catalogue={}
for path in (LOCAL/'queries').glob('*.json'):
 for a in json.loads(path.read_text())['data']['attractions']:catalogue[a['contentId']]=a
for site in sites:
 a=catalogue[site['contentIds'][0]];site['attractionId']=str(a['id'])
 if a.get('alternateId'):site['alternateId']=str(a['alternateId'])
for s in sites:
 data=json.loads((ROOT/f"public/dioramas/tours/{s['id']}.json").read_text())
 report.append({'id':s['id'],'title':s['title'],'region':s['region'],'points':len(s['points']),'buildings':len(data['buildings']),'paths':len(data['paths']),'areas':len(data['areas'])})
(ROOT/'src/pages/place/tour3d/sites.json').write_text(json.dumps(sites,ensure_ascii=False,indent=2)+'\n');(HERE/'coverage-report.json').write_text(json.dumps({'sites':report,'unmatchedPoints':missing,'guideBatch':{'rows':len(new_rows),'sources':sorted({r['sourceUrl'] for r in new_rows}),'singlePointSites':sum(len(s['points'])==1 for s in sites),'totalPoints':sum(len(s['points']) for s in sites)}},ensure_ascii=False,indent=2)+'\n');print('ASSEMBLED',len(sites),'sites;',sum(len(s['points']) for s in sites),'points;',len(missing),'unmatched source points')

# Refresh the independently downloadable coordinate database after guide assembly.
import runpy
runpy.run_path(str(HERE/"license-data.py"))["publish"]()
