"""Offline, deterministic TourAPI locale exporter. Standard library only."""
import argparse
import datetime
import html
import json
import math
import os
from pathlib import Path
import re
import tempfile
from urllib.parse import urlsplit

LOCALES = ('ja', 'zh-CN')
TYPES = {'76','78','75','79','80','82','85'}

LEGACY_REGIONS = {'1':'11','2':'28','3':'30','4':'27','5':'29','6':'26','7':'31','8':'36','31':'41','32':'51','33':'43','34':'44','35':'47','36':'48','37':'52','38':'46','39':'50'}

def region_code(row):
    region = str(row.get('lDongRegnCd') or '').strip()
    if region:
        return '36' if region.startswith('36110') else region
    return LEGACY_REGIONS.get(str(row.get('areacode') or '').strip(), '')

def clean(value, limit=20000, multiline=False):
    value = html.unescape(str(value or ''))
    value = re.sub(r'<(script|style)\b[^>]*>.*?</\1\s*>', '', value, flags=re.I|re.S)
    if multiline:
        value = re.sub(r'<br\s*/?>|</(?:p|div|li)>', '\n', value, flags=re.I)
    value = html.unescape(re.sub(r'<[^>]*>', ' ', value))
    if multiline:
        value = value.replace('\r\n','\n').replace('\r','\n')
        value = ''.join(c for c in value if ord(c)>=32 or c in '\n\t')
        value = '\n'.join(re.sub(r'[^\S\n]+',' ',line).strip() for line in value.split('\n'))
        value = re.sub(r'\n{3,}', '\n\n', value)
        return value.strip()[:limit]
    return re.sub(r'\s+', ' ', value).strip()[:limit]

def atomic(path, value):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    data = json.dumps(value, ensure_ascii=False, separators=(',', ':'), allow_nan=False) + '\n'
    if path.exists() and path.read_text() == data:
        return
    fd, tmp = tempfile.mkstemp(dir=path.parent, prefix='.'+path.name)
    try:
        with os.fdopen(fd, 'w') as stream:
            stream.write(data)
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(tmp, path)
    finally:
        if os.path.exists(tmp): os.unlink(tmp)

def read_rows(cache, lang):
    rows = {}
    for line in (cache / (lang+'.jsonl')).read_text().splitlines():
        row = json.loads(line)
        ident = str(row.get('contentid',''))
        if not ident.isdigit(): raise ValueError('Invalid content identity')
        if ident in rows and rows[ident] != row: raise ValueError('Conflicting duplicate identity')
        rows[ident] = row
    if not rows: raise ValueError('Empty locale snapshot')
    return rows

def safe_image(row):
    image = str(row.get('firstimage') or '')
    try:
        parsed = urlsplit(image)
        if row.get('cpyrhtDivCd') == 'Type1' and parsed.scheme == 'https' and parsed.netloc == 'tong.visitkorea.or.kr' and not parsed.username and not parsed.password:
            return image
    except ValueError:
        pass
    return None

def licensed_image(row, common=None):
    common = common or {}
    for source in (row, common):
        if ('cpyrhtDivCd' in source and source['cpyrhtDivCd'] != 'Type1') or ('firstimage' in source and not source['firstimage']):
            return None
    return safe_image(row) or safe_image(common)

def detail(row, cached):
    ident = str(row['contentid'])
    common, intro = cached.get('common', {}), cached.get('intro', {})
    for part in (common, intro):
        if part and str(part.get('contentid')) != ident:
            raise ValueError('Detail identity mismatch: '+ident)
    result = {'id': ident}
    fields = {'overview': ['overview'], 'hours':['usetime','opentime','opentimefood','opentimeculture','usetimeculture','usetimeleports','opentimeleports','checkintime','checkouttime'], 'closed':['restdate','restdateculture','restdatefood','restdateshopping','restdateleports'], 'fee':['usefee','usefeeculture','usefeeleports'], 'parking':['parking','parkingculture','parkingfood','parkingshopping','parkingleports','parkinglodging'], 'phone':['infocenter','infocenterculture','infocentershopping','infocenterleports','infocenterfood','infocenterlodging','tel'], 'experience':['expguide'], 'age':['expagerange'], 'duration':['spendtime'], 'parkingFee':['parkingfee'], 'modified':['modifiedtime']}
    for target, keys in fields.items():
        values = list(dict.fromkeys(clean(intro.get(k) or common.get(k), multiline=True) for k in keys if intro.get(k) or common.get(k)))
        values = [v for v in values if v]
        if values: result[target] = '\n'.join(values)
    # The latest listing can withdraw a previously licensed cached photograph.
    image = licensed_image(row, common)
    if image: result['image'] = image
    if not result.get('phone') and clean(row.get('tel')): result['phone'] = clean(row['tel'])
    return result if len(result)>1 else None

def export(cache, output, as_of):
    reviewed_path = cache/'reviewed-sites.json'
    if not reviewed_path.exists(): reviewed_path = Path(__file__).with_name('reviewed-sites.json')
    reviewed = json.loads(reviewed_path.read_text()) if reviewed_path.exists() else {}
    center_path = Path(__file__).resolve().parents[2]/'src/data/placeCenters.json'
    centers = {row['siteId']: row for row in json.loads(center_path.read_text())}
    indexes, details, basics = {}, {}, {}
    for lang in LOCALES:
        items = []
        for ident, row in sorted(read_rows(cache, lang).items(), key=lambda x:int(x[0])):
            try: lat, lon = float(row['mapy']), float(row['mapx'])
            except (KeyError, TypeError, ValueError): lat, lon = None, None
            valid_coords = lat is not None and lon is not None and math.isfinite(lat) and math.isfinite(lon) and 32<=lat<=39.5 and 124<=lon<=132
            kind = str(row.get('contenttypeid',''))
            if kind not in TYPES: continue
            title = clean(row.get('title'), 500)
            if not title: continue
            region = region_code(row)
            item = dict(id=ident,title=title,type=kind,region=region,address=clean(' '.join(str(row.get(k) or '') for k in ('addr1','addr2')),1000))
            if valid_coords: item.update(lat=round(lat,7),lon=round(lon,7))
            site = reviewed.get(lang,{}).get(ident)
            if site:
                item['siteId'] = site
                if center := centers.get(site): item.update(lat=center['lat'],lon=center['lon'])
            p = cache/'details'/lang/(ident+'.json')
            cached = json.loads(p.read_text()) if p.exists() else {}
            if cached:
                d = detail(row,cached)
                if d:
                    details[(lang,ident)] = d
                    item['detail'] = True
            basic = dict(item)
            image = licensed_image(row, cached.get('common'))
            if image: basic['image'] = image
            if phone := clean(row.get('tel')): basic['phone'] = phone
            basics[(lang, ident)] = basic
            items.append(item)
        if not items: raise ValueError('No valid items: '+lang)
        indexes[lang] = items
    # Link only reviewed identities; heuristic transliteration matches remain unverified.
    for lang in LOCALES:
        other = LOCALES[1] if lang == LOCALES[0] else LOCALES[0]
        mapping = {}
        for item in indexes[other]:
            if item.get('siteId'): mapping.setdefault(item['siteId'],[]).append(item['id'])
        for item in indexes[lang]:
            matches = mapping.get(item.get('siteId'),[])
            if len(matches)==1: item['otherId'] = matches[0]
    # Validate every input before publishing anything. Detail files precede indexes.
    for (lang,ident), value in details.items(): atomic(output/lang/'details'/(ident+'.json'),value)
    for lang, items in indexes.items():
        shards = {f'{n:02d}': [] for n in range(100)}
        for item in items:
            shards[item['id'][-2:].zfill(2)].append({**basics[(lang,item['id'])], **item})
        for suffix, records in shards.items(): atomic(output/lang/'places'/(suffix+'.json'),dict(asOf=as_of,items=records))
    for lang, items in indexes.items(): atomic(output/lang/'index.json',dict(asOf=as_of,items=items))
    return {lang:len(items) for lang,items in indexes.items()}

if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--cache',type=Path,required=True)
    parser.add_argument('--output',type=Path,default=Path(__file__).resolve().parents[2]/'public/travel-national')
    parser.add_argument('--as-of',required=True,type=lambda s:datetime.date.fromisoformat(s).isoformat())
    args=parser.parse_args()
    print(json.dumps(export(args.cache,args.output,args.as_of)))
