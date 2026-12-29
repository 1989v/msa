#!/usr/bin/env python3
"""Bounded official jp/cn1 import; offline by default, keyed fetch explicit.
Only previously reviewed site/theme identities and exact stable story IDs bind
map points. Other official stories remain destination-level text.
"""
import argparse
import hashlib
import json
import os
from pathlib import Path
import time
from urllib.parse import urlencode, unquote, parse_qs, urlsplit
from urllib.request import Request, build_opener
from odii import SOURCE, IngestionError, clean_text, write_json, NoRedirect
ROOT = Path(__file__).resolve().parents[2]
# Individually reviewed official cn1 palace titles in theme 2573; stable map
# points already exist. Do not reuse these title bindings across other themes.
PALACE_CN = {'光化门':'way-170199440','景福宫勤政殿':'way-170199428',
 '思政殿':'way-170199423','景福宫康宁殿':'way-170199477',
 '景福宫交泰殿':'way-279961704','景福宫香远亭':'way-842192001'}

PALACE_CN.update({'勤政门': 'way-279958876', '勤政殿朝廷': 'odii-5382', '景福宫勤政殿月台': 'odii-5383', '景福宫钦敬阁': 'way-170199447', '景福宫含元殿': 'way-170199463', '景福宫慈庆殿': 'way-170199400', '景福宫乾清宫': 'way-279961004', '景福宫集玉斋': 'way-224707447', '神武门': 'way-279963625', '景福宫泰元殿': 'way-279963612', '景福宫庆会楼莲池': 'odii-5399', '庆会楼': 'way-170199469', '景福宫修政殿': 'way-170199467', '景福宫迎秋门': 'relation-18542359', '景福宫烧厨房': 'relation-6647165', '景福宫东宫一带': 'way-170199448', '景福宫建春门': 'way-279963624', '东十字阁': 'way-236942291'})

REVIEWED_CN_STID = {'tour-127642': {'3087': 'way-170199455', '3098': 'way-380863259', '3099': 'way-787987125', '3089': 'way-432721335', '3090': 'way-170199421', '3094': 'way-895432665', '3096': 'way-894448271', '3097': 'way-894448260', '3101': 'way-612979907', '3102': 'way-612979921', '3103': 'way-170199412', '3104': 'way-612979917', '3105': 'way-612979926', '3107': 'way-787987137'}, 'tour-126511': {'3115': 'way-380863258', '3118': 'way-380863260', '3133': 'way-170403825', '3119': 'way-613371843', '3120': 'way-380863266', '3121': 'way-613392450', '3122': 'way-613392451', '3123': 'way-613392452', '3124': 'way-170199411', '3125': 'way-170199436', '3126': 'way-170199402', '3127': 'relation-2264939'}, 'tour-126509': {'3139': 'way-377289797', '3142': 'way-181574577', '3144': 'relation-19357693', '3149': 'way-381755270', '3141': 'way-181574580', '3145': 'way-181574572', '3146': 'way-181574578', '3147': 'way-181574567', '3148': 'way-381755268', '3150': 'way-181574569', '3151': 'way-377289803'}, 'tour-126484': {'2834': 'way-196071778', '2835': 'way-196072052', '2836': 'way-555488614', '2837': 'way-196072049'}, 'tour-126650': {'513': 'way-860922356'}}


def run(cache, fetch=False, max_requests=100):
    remaining = max_requests
    def get(endpoint, **args):
        nonlocal remaining
        params = dict(MobileOS='ETC', MobileApp='TourGuide', _type='json', numOfRows=1000, **args)
        path = cache / (hashlib.sha256(json.dumps([endpoint, params], sort_keys=True).encode()).hexdigest()+'.json')
        if path.exists():
            return json.loads(path.read_text())
        if not fetch or remaining <= 0:
            raise IngestionError('Offline snapshot unavailable or request budget exhausted')
        remaining -= 1
        params['serviceKey'] = unquote(os.environ.get('ODII_API_KEY', ''))
        if not params['serviceKey']:
            raise IngestionError('ODII_API_KEY required')
        try:
            with build_opener(NoRedirect()).open(Request('https://apis.data.go.kr/B551011/Odii/'+endpoint+'?'+urlencode(params)), timeout=25) as response:
                raw = response.read(8000001)
            if len(raw)>8000000:
                raise IngestionError('Oversized API response')
            data = json.loads(raw)['response']
            if data['header']['resultCode'] not in ('0000','00'):
                raise IngestionError('API returned error')
            body = data['body']
        except Exception:
            raise IngestionError('Official API request failed') from None
        time.sleep(.3)
        write_json(path, body)
        return body
    sites = json.loads((ROOT/'src/pages/place/tour3d/sites.json').read_text())
    manifest_path = ROOT/'src/pages/place/odii-site-stories.json'
    manifest = json.loads(manifest_path.read_text())
    # Existing official destination snapshots and reviewed point URLs determine eligible themes.
    bindings = {}
    for site in sites:
        tids = set()
        for point in site['points']:
            for field in ('audioUrl','audioUrlEn'):
                u = urlsplit(point.get(field,''));q=parse_qs(u.query)
                if u.hostname == 'www.odii.kr' and len(q.get('tid',[]))==1:
                    tids.add(q['tid'][0])
        snapshot=ROOT/f'public/destination-stories/{site["id"]}-ko.json'
        if snapshot.exists():
            d=json.loads(snapshot.read_text())
            if d.get('source')==SOURCE:
                tids.update(s['tid'] for s in d['stories'])
        if len(tids)==1:
            bindings[site['id']] = next(iter(tids))
    reports=[]
    for api,lang in [('jp','ja'),('cn1','zh-CN')]:
        themes=[]
        for page in (1,2):
            body=get('themeBasedList',langCode=api,pageNo=page)
            items=body.get('items') or {}; batch=items.get('item',[]); batch=batch if isinstance(batch,list) else [batch]
            themes+=batch
            if len(themes)>=int(body['totalCount']): break
        if len(themes)!=int(body['totalCount']): raise IngestionError('Incomplete bounded themes')
        for site in sites:
            tid=bindings.get(site['id']); matches=[t for t in themes if str(t['tid'])==tid]
            if len(matches)!=1: continue
            theme=matches[0];body=get('storyBasedList',langCode=api,tid=tid,tlid=theme['tlid'],pageNo=1)
            items=(body.get('items') or {}).get('item',[]);items=items if isinstance(items,list) else [items]
            if len(items)!=int(body['totalCount']): raise IngestionError('Incomplete bounded stories')
            stories=[];points=[];seen=set()
            for item in items:
                if item['langCode']!=api or str(item['tid'])!=tid or str(item['tlid'])!=str(theme['tlid']):raise IngestionError('Locale mismatch')
                if not all(str(item[k]).isdigit() for k in ('tid','tlid','stid','stlid')):raise IngestionError('Invalid identity')
                identity=tuple(str(item[k]) for k in ('tid','tlid','stid','stlid'))
                if identity in seen:raise IngestionError('Duplicate identity')
                seen.add(identity)
                if not item.get('script') or not (item.get('storyTitle') or item.get('title')):continue
                try:
                    text=clean_text(item['script']); title=clean_text(item.get('storyTitle') or item.get('title'))
                except IngestionError:
                    # Unsupported markup is excluded, never injected into published text.
                    continue
                stories.append(dict(lang=lang,**dict(zip(('tid','tlid','stid','stlid'),identity)),title=title,text=text))
                for point in site['points']:
                    qs=[parse_qs(urlsplit(point.get(f,'')).query) for f in ('audioUrl','audioUrlEn')]
                    if (lang == 'zh-CN' and REVIEWED_CN_STID.get(site['id'], {}).get(str(item['stid'])) == point['id']) or any(q.get('sid')==[str(item['stid'])] and q.get('tid')==[tid] for q in qs) or (lang == 'zh-CN' and site['id'] == 'gyeongbokgung' and tid == '2573' and PALACE_CN.get(title) == point['id']):
                        points.append(dict(pointId=point['id'],lang=lang,tlid=str(item['tlid']),slid=str(item['stlid']),text=text,title=title,published=True))
            # Some reviewed ko/en URLs refer to different nearby stories. Prefer
            # the existing English binding for these locales; never publish two
            # competing identities for one point/language.
            unique = {}
            for entry in points:
                point = next(p for p in site['points'] if p['id'] == entry['pointId'])
                preferred = parse_qs(urlsplit(point.get('audioUrlEn', '')).query).get('sid', [''])[0]
                candidate = next((i for i in items if str(i['stlid']) == entry['slid']), {})
                if entry['pointId'] not in unique or str(candidate.get('stid')) == preferred:
                    unique[entry['pointId']] = entry
            points = list(unique.values())
            if not stories:continue
            write_json(ROOT/f'public/destination-stories/{site["id"]}-{lang}.json',dict(siteId=site['id'],lang=lang,association='theme',source=SOURCE,stories=stories))
            manifest.setdefault(site['id'],{})[lang]=len(stories)
            pointpath=ROOT/f'public/dioramas/odii/{site["id"]}.json'
            if pointpath.exists():
                d=json.loads(pointpath.read_text()); d['stories']=[s for s in d['stories'] if s['lang']!=lang]+points;write_json(pointpath,d)
            reports.append(dict(site=site['id'],lang=lang,stories=len(stories),points=len(points)))
    title_index = {}
    for path in (ROOT/'public/dioramas/odii').glob('*.json'):
        for story in json.loads(path.read_text())['stories']:
            if story.get('published') is True and story['lang'] in ('ja', 'zh-CN'):
                title_index.setdefault(story['pointId'], {})[story['lang']] = story['title']
    write_json(ROOT/'src/pages/place/tour3d/point-titles.json', title_index)
    write_json(manifest_path,manifest)
    return reports


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--cache',type=Path,required=True)
    parser.add_argument('--fetch',action='store_true')
    parser.add_argument('--max-requests',type=int,default=100)
    args=parser.parse_args()
    try: print(json.dumps(run(args.cache,args.fetch,args.max_requests)))
    except IngestionError as error: raise SystemExit(str(error))
