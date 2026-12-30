#!/usr/bin/env python3
"""Functional dataset checks, not a claim of independent survey accuracy."""
import json, math, sys
try:
    from geometry import polygon
except ImportError:
    raise SystemExit('Strict geometry gate requires Shapely 2.x. Use a Python environment with Shapely installed; see README.md.')
from pathlib import Path
root=Path(__file__).resolve().parents[2]
sites=json.loads((root/'src/pages/place/tour3d/sites.json').read_text())
assert len({s['id'] for s in sites})==len(sites)
# New enrichment rows must remain traceable to exact named OSM evidence.
from shapely.geometry import shape
here=Path(__file__).parent
local=Path('/tmp/kr-travel-1228/tour3d')
guide_keys=set();guide_copy=set()
for path in sorted(here.glob('guide-*.json')):
    for row in json.loads(path.read_text()):
        site=next(s for s in sites if row['contentId'] in s['contentIds'])
        key=(site['id'],row['osm']);assert key not in guide_keys,key
        guide_keys.add(key)
        copy=(site['id'],row['description'],row['descriptionEn']);assert copy not in guide_copy,key
        guide_copy.add(copy)
        evidence=json.loads((local/f"{site['id']}-evidence.json").read_text())
        pois=[f for f in evidence.get('pois',[]) if f['osm']==row['osm']]
        features=[f for f in evidence['features'] if f['osm']==row['osm']]
        if not features and not pois and row.get('osmLocation'):
            records=json.loads((local.parent/'guide-depth/markets.json').read_text())
            records=[r for r in records if row['osm']==f'node/{r[2]}' and sites[r[0]-1]['id']==site['id']]
            assert len(records)==1,('Missing named PBF record',key)
            r=records[0];pois=[{'name':r[5],'lat':r[3],'lon':r[4]}]
        assert any(f.get('name') or f.get('tags',{}).get('name') for f in pois+features),('Missing/stale named evidence',key)
        if pois:
            lat,lon=pois[0]['lat'],pois[0]['lon']
        else:
            pt=shape(features[0]['geometry']).representative_point()
            lat=site['lat']-pt.y/110574
            lon=site['lon']+pt.x/(111320*math.cos(math.radians(site['lat'])))
        point=next(p for p in site['points'] if p['id']==row['osm'].replace('/','-'))
        assert abs(point['lat']-lat)<0.00001 and abs(point['lon']-lon)<0.00001,('Coordinate mismatch',key)
        for field in ('title','titleEn','description','descriptionEn','sourceUrl'):
            assert point[field]==row[field] and row[field].strip(),(key,field)
        assert not any(p['id']!=point['id'] and abs(p['lat']-lat)<1e-7 and abs(p['lon']-lon)<1e-7 for p in site['points']),('Duplicate anchor location',key)
audit=[]
for site in sites:
    middle=site.get('center') or {'lat':site['lat'],'lon':site['lon']}
    assert site.get('attractionId') and site.get('titleEn')
    assert len({p['id'] for p in site['points']}) == len(site['points']), site['id']
    for point in site['points']:
        assert point.get('kind') in ('building','feature'), (site['id'],point['title'],point.get('kind'))
        assert all(math.isfinite(point[k]) for k in ['lat', 'lon'])
        assert abs((point['lat']-middle['lat'])*110574) <= site['radius']+.1, (site['id'],point['title'])
        assert abs((point['lon']-middle['lon'])*111320*math.cos(math.radians(middle['lat']))) <= site['radius']+.1, (site['id'],point['title'])
        assert point.get('descriptionEn') and point.get('titleEn') and point['sourceUrl'].startswith('https://')
    data=json.loads((root/f"public/dioramas/tours/{site['id']}.json").read_text())
    assert data['origin']==middle
    for key,coords,minpairs in [('buildings','ring',4),('areas','ring',4),('paths','line',2)]:
        for f in data[key]:
            c=f[coords];assert len(c)%2==0 and len(c)>=minpairs*2
            assert all(math.isfinite(v) and abs(v)<=site['radius']+.02 for v in c)
            if coords=='ring':
                assert c[:2]==c[-2:]
                for hole in f.get('holes', []):
                    assert len(hole)>=8 and len(hole)%2==0 and hole[:2]==hole[-2:]
                    assert all(math.isfinite(v) and abs(v)<=site['radius']+.02 for v in hole)
                geom=polygon(f)
                assert geom.is_valid and geom.area>0, (site['id'],f.get('osm'),'invalid or empty polygon')
    if site['id']=='gyeongbokgung':
        named={}
        for b in data['buildings']:
            if b.get('name') in ['광화문','흥례문','근정문','근정전','경회루']:named.setdefault(b['name'],[]).append(b)
        assert all(len(v)==1 for v in named.values()) and len(named)==5,named.keys()
        z=lambda name:sum(named[name][0]['ring'][1:-2:2])/((len(named[name][0]['ring'])-2)/2)
        assert z('광화문')>z('흥례문')>z('근정문')>z('근정전')
        assert any(a.get('osm')=='relation/4005465' and len(a.get('holes',[]))>=1 for a in data['areas'])
        assert len(site['points'])>=10
    audit.append({'id':site['id'], 'region':site['region'],
        'pointsKo':sum(bool(p.get('title') and p.get('description')) for p in site['points']),
        'pointsEn':sum(bool(p.get('titleEn') and p.get('descriptionEn')) for p in site['points']),
        'guidesKo':sum(bool(p.get('audioUrl')) for p in site['points']),
        'guidesEn':sum(bool(p.get('audioUrlEn')) for p in site['points']),
        'mapOnly':not bool(site['points']),
        'shapeCoverage':{k:len(data[k]) for k in ['buildings','paths','areas']}})
    assert sum(len(data[k]) for k in ['buildings','paths','areas'])>0
print(f"PASS {len(sites)} sites: bounded finite geometry, closed rings, service IDs, bilingual sourced points, Gyeongbokgung order and pond holes")

if '--audit' in sys.argv:
    print(json.dumps({'sites':audit,'summary':{'sites':len(audit),'pointsKo':sum(s['pointsKo'] for s in audit),'pointsEn':sum(s['pointsEn'] for s in audit),'mapOnly':sum(s['mapOnly'] for s in audit),'withoutGuideKo':sum(s['guidesKo']==0 for s in audit),'withoutGuideEn':sum(s['guidesEn']==0 for s in audit),'shapeCoverage':{k:sum(s['shapeCoverage'][k] for s in audit) for k in ['buildings','paths','areas']}}}, ensure_ascii=False, indent=2))

# Public derivative delivery is checked independently of source evidence.
import runpy
runpy.run_path(str(here/"license-data.py"))["verify"]()
