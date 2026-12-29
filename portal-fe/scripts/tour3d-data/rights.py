#!/usr/bin/env python3
"""Offline metadata review. Never fetches or copies photographs; no rights grant."""
import json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
OUT=ROOT/'public/dioramas/tours/rights'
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
    if any(not isinstance(item,dict) for item in images): images=[]; result['status']='malformed-images'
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

def load_captures(sites, capture_dir):
    expected=[(site,str(aid)) for site in sites for aid in [site.get('attractionId'),site.get('alternateId')] if aid]
    if len(sites)!=105 or len(expected)!=159:
        raise ValueError('Expected 105 maps and 159 language records; review the coverage contract before updating')
    records={}
    for site,aid in expected:
        record=json.loads((capture_dir/f'{aid}.json').read_text())
        expected_lang='en' if str(site.get('alternateId'))==aid else 'ko'
        if not isinstance(record,dict) or record.get('lang')!=expected_lang or not str(record.get('contentId') or '').isdigit():
            raise ValueError(f'Invalid identity or language: {aid}')
        if photo_review(record,site,aid)['status']!='metadata-only':
            raise ValueError(f'Invalid capture: {aid}')
        records[aid]=record
    return records

def generate(capture_dir, review_date):
    from datetime import date
    date.fromisoformat(review_date)
    sites=json.loads((ROOT/'src/pages/place/tour3d/sites.json').read_text()); rows=[]
    records=load_captures(sites, capture_dir)
    pending=[]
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
        public={'siteId':site['id'],'title':site['title'],'reviewDate':review_date,'mapDataSource':'https://www.openstreetmap.org/copyright','mapDataLicence':'https://opendatacommons.org/licenses/odbl/1-0/','scope':'OSM geometry licence only. Architectural design, trademarks, text and photographs have separate rights. No photographs are included in this summary.','permissionFor3DSale':False,'knownArchitecturalReferences':known,'namedModeledBuildings':buildings,'unknowns':'Unnamed and other buildings have no individual architectural rights clearance. Historic age alone does not establish rights in reconstructions or restoration designs.'}
        pending.append((OUT/f"{site['id']}.json",json.dumps(public,ensure_ascii=False,indent=2)+'\n'))
        photo=[]
        for aid in filter(None,[site.get('attractionId'),site.get('alternateId')]):
            photo.append(photo_review(records[str(aid)],site,str(aid)))
        rows.append({'siteId':site['id'],'architectureSummary':f"/dioramas/tours/rights/{site['id']}.json",'photoReviews':photo})
    ledger={'reviewDate':review_date,'scope':'Offline per-image metadata review; URLs only, no photo redistribution. Type codes are source metadata, not independent rights verification. No 3D sale approval.','sites':rows,'counts':{'sites':len(rows),'languageRecords':sum(len(r['photoReviews']) for r in rows),'availableRecords':sum(p['status']!='missing-record' for r in rows for p in r['photoReviews'])}}
    pending.append((Path(__file__).with_name('rights-ledger.json'),json.dumps(ledger,ensure_ascii=False,indent=2)+'\n'))
    # All captures and scenes have been validated before the first output changes.
    OUT.mkdir(parents=True,exist_ok=True)
    for path,text in pending: path.write_text(text)
    print(ledger['counts'])
if __name__=='__main__':
    import argparse
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--capture-dir',type=Path,required=True)
    parser.add_argument('--review-date',required=True,help='ISO date YYYY-MM-DD')
    args=parser.parse_args()
    try: generate(args.capture_dir,args.review_date)
    except (ValueError,OSError,TypeError) as error: parser.exit(1,f'No outputs updated: {error}\n')
