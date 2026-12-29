#!/usr/bin/env python3
"""Offline metadata review. Never fetches or copies photographs; no rights grant."""
import json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
OUT=ROOT/'public/dioramas/tours/rights'
PHOTO=Path('/tmp/kr-travel-1228/landmarks/rights')
KNOWN=[(['동대문디자인플라자','DDP'],'Dongdaemun Design Plaza','Zaha Hadid','https://english.seoul.go.kr/dongdaemun-design-plaza-unveils-its-futuristic-design/'),(['롯데월드타워','Lotte World Tower'],'Lotte World Tower','Kohn Pedersen Fox (KPF)','https://www.kpf.com/project/lotte-world-tower'),(['남산서울타워','N서울타워','N Seoul Tower'],'N Seoul Tower','Jang Jong-ryul (장종률)','https://mediahub.seoul.go.kr/archives/2011655')]
def photo_review(record, site, attraction_id):
    result={'attractionId':attraction_id,'status':'missing-record','photos':[]}
    if not record: return result
    linked_alternate=str(site.get('alternateId'))==str(attraction_id) and record.get('lang')=='en'
    valid=record.get('source')=='TOURAPI' and record.get('lang') in ('ko','en') and (str(record.get('contentId','')) in site.get('contentIds',[]) or linked_alternate)
    result['linkageBasis']='registered English alternate; linkage assumed from sites.json, image content IDs checked against returned record' if linked_alternate else 'registered Korean source content ID'
    result.update(source=record.get('source'),contentId=record.get('contentId'),language=record.get('lang'),status='metadata-only' if valid else 'site-content-id-unverified',sourceModifiedAt=record.get('sourceModifiedAt'))
    try: images=json.loads(record.get('imagesRaw') or '[]')
    except (ValueError,TypeError): images=[]; result['status']='malformed-images'
    if not isinstance(images,list): images=[]; result['status']='malformed-images'
    for item in images:
        from urllib.parse import urlparse
        image_url=urlparse(item.get('originimgurl') or '')
        exact=valid and image_url.hostname=='tong.visitkorea.or.kr' and image_url.scheme in ('http','https') and str(item.get('contentid',''))==str(record.get('contentId')) and bool(item.get('originimgurl'))
        code=item.get('cpyrhtDivCd')
        result['photos'].append({'sourceUrl':item.get('originimgurl'),'thumbnailUrl':item.get('smallimageurl'),'serial':item.get('serialnum'),'contentId':item.get('contentid'),'copyrightCode':code,'identityStatus':'exact-content-id' if exact else 'unverified-site-or-image-identity','rightsStatus':'metadata-type-'+str(code) if exact and code in ['Type1','Type2','Type3','Type4'] else 'unknown','copyrightHolder':'not-supplied','permissionFor3DSale':False})
    for field in ['imageUrl','thumbnailUrl']:
        url=record.get(field)
        if url:
            normalize=lambda value: (value or '').replace('http://tong.visitkorea.or.kr/','https://tong.visitkorea.or.kr/')
            matches=[i for i in result['photos'] if normalize(url) in (normalize(i['sourceUrl']),normalize(i['thumbnailUrl']))]
            result[field]={'sourceUrl':url,'exactImageMatch':len(matches)==1,'rightsStatus':matches[0]['rightsStatus'] if len(matches)==1 else 'unknown-unmatched-representative-image','parentCopyrightCode':record.get('copyrightDivCd')}
    return result

def generate():
    sites=json.loads((ROOT/'src/pages/place/tour3d/sites.json').read_text()); rows=[]; OUT.mkdir(parents=True,exist_ok=True)
    for site in sites:
        scene=json.loads((ROOT/f"public/dioramas/tours/{site['id']}.json").read_text())
        buildings=[]
        for building in scene.get('buildings',[]):
            if not building.get('name'): continue
            row={'projectName':building['name'],'osmId':building.get('osm'),'geometryBasis':'OpenStreetMap footprint; application simplification; no architectural drawing licensed','designer':None,'architectureSources':[],'designCopyrightStatus':'unverified; ODbL does not license the building design','permissionFor3DSale':False}
            for names,project,designer,url in KNOWN:
                if building['name'] in names: row.update(projectName=project,designer=designer,architectureSources=[url],designCopyrightStatus='designer attribution verified; copyright owner, term and reproduction permission unverified')
            buildings.append(row)
        known=[{'projectName':p,'designer':d,'sourceUrl':u,'status':'attribution verified; no design rights clearance'} for names,p,d,u in KNOWN if any(n in site['title'] for n in names)]
        public={'siteId':site['id'],'title':site['title'],'reviewDate':'2026-12-29','mapDataSource':'https://www.openstreetmap.org/copyright','mapDataLicence':'https://opendatacommons.org/licenses/odbl/1-0/','scope':'OSM geometry licence only. Architectural design, trademarks, text and photographs have separate rights. No photographs are included in this summary.','permissionFor3DSale':False,'knownArchitecturalReferences':known,'namedModeledBuildings':buildings,'unknowns':'Unnamed and other buildings have no individual architectural rights clearance. Historic age alone does not establish rights in reconstructions or restoration designs.'}
        (OUT/f"{site['id']}.json").write_text(json.dumps(public,ensure_ascii=False,indent=2)+'\n')
        photo=[]
        for aid in filter(None,[site.get('attractionId'),site.get('alternateId')]):
            path=PHOTO/f'{aid}.json'; photo.append(photo_review(json.loads(path.read_text()) if path.exists() else None,site,aid))
        rows.append({'siteId':site['id'],'architectureSummary':f"/dioramas/tours/rights/{site['id']}.json",'photoReviews':photo})
    ledger={'reviewDate':'2026-12-29','scope':'Offline per-image metadata review; URLs only, no photo redistribution. Type codes are source metadata, not independent rights verification. No 3D sale approval.','sites':rows,'counts':{'sites':len(rows),'languageRecords':sum(len(r['photoReviews']) for r in rows),'availableRecords':sum(p['status']!='missing-record' for r in rows for p in r['photoReviews'])}}
    (Path(__file__).with_name('rights-ledger.json')).write_text(json.dumps(ledger,ensure_ascii=False,indent=2)+'\n'); print(ledger['counts'])
if __name__=='__main__': generate()
