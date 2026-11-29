"""Offline complete-file Seoul license projection, without service/DB writes.
pyproj is a local tool dependency only; never add it to a running pod/image.
"""
from __future__ import annotations
import argparse, csv, gzip, hashlib, io, json, math, os, tempfile
from datetime import date, datetime, timezone
from pathlib import Path
from src import cafe_stores

FORMAT = 'seoul-cafe-license-v1'
SOURCE_URL = 'https://data.seoul.go.kr/dataList/OA-23059/S/1/datasetView.do'
SOURCE_LABEL = '서울특별시 휴게음식점 인허가'
MAX_RECORDS, MAX_GZIP_BYTES, MAX_DECODED_BYTES = 12000, 2 * 1024**2, 8 * 1024**2
CRITICAL = ('관리번호','사업장명','영업상태코드','영업상태명','상세영업상태코드','폐업일자','도로명주소','지번주소','X좌표','Y좌표','법정동코드')

def damaged(value):
    return any(0xDC80 <= ord(char) <= 0xDCFF for char in value)

def source_digest(path):
    digest = hashlib.sha256()
    with path.open('rb') as stream:
        for block in iter(lambda: stream.read(1024**2), b''): digest.update(block)
    return digest.hexdigest()

def transformer():
    from pyproj import Transformer
    projection = Transformer.from_crs('EPSG:5179', 'EPSG:4326', always_xy=True)
    return lambda x, y: projection.transform(x, y)

def collect(path, *, expected_rows, expected_bytes, expected_sha256, transform=None):
    if path.stat().st_size != expected_bytes or source_digest(path) != expected_sha256:
        raise ValueError('Complete official file bytes/hash mismatch; previous artifact retained')
    convert = transform or transformer()
    counts = dict(sourceRows=0,rawOpenRows=0,rawClosedRows=0,decodeAnomalyRows=0,rejectedCriticalEncoding=0,repeatedLicenseRows=0,rejectedDuplicateConflict=0,openRows=0,closedRows=0,rejectedMapping=0,rejectedCoordinates=0,rejectedRegion=0)
    latest, tainted = {}, set()
    with path.open(encoding='cp949', errors='surrogateescape', newline='') as stream:
        reader = csv.DictReader(stream, strict=True)
        if not reader.fieldnames or not set(CRITICAL).issubset(reader.fieldnames): raise ValueError('Official CSV columns changed')
        for raw in reader:
            counts['sourceRows'] += 1
            if None in raw or any(value is None for value in raw.values()): raise ValueError('Truncated/malformed CSV row')
            if any(damaged(value) for value in raw.values()): counts['decodeAnomalyRows'] += 1
            key=raw['관리번호'].strip()
            counts['rawOpenRows' if raw['영업상태명'].strip()=='영업/정상' else 'rawClosedRows'] += 1
            if any(damaged(raw[name]) for name in (*CRITICAL,'최종수정일자','데이터갱신일자')):
                counts['rejectedCriticalEncoding'] += 1
                if key: tainted.add(key)
                continue
            if not key: raise ValueError('Missing official license identifier')
            row={name:raw[name].strip() for name in (*CRITICAL,'최종수정일자','데이터갱신일자','업태구분명')}
            version=(row['최종수정일자'],row['데이터갱신일자'])
            prior=latest.get(key)
            if prior is not None:
                counts['repeatedLicenseRows'] += 1
                if version<prior[0]: continue
                if version==prior[0]:
                    if prior[1]!=row: latest[key]=(version,None)
                    continue
            latest[key]=(version,row)
    if counts['sourceRows'] != expected_rows: raise ValueError('Official totalCount does not match complete file')
    records, districts, brands, types = [], set(), {}, {}
    for key,(_,row) in latest.items():
        if key in tainted: continue
        if row is None:
            counts['rejectedDuplicateConflict'] += 1
            continue
        if row['영업상태코드']!='01' or row['상세영업상태코드']!='01' or row['영업상태명']!='영업/정상' or row['폐업일자']:
            counts['closedRows'] += 1
            continue
        counts['openRows'] += 1
        slug,status=cafe_stores.mapping(dict(bizesNm=row['사업장명'],brchNm='',indsSclsCd='I21201'))
        if status!='CONFIRMED' or slug not in cafe_stores.BRANDS:
            counts['rejectedMapping'] += 1
            continue
        address=row['도로명주소'] or row['지번주소']; legal=row['법정동코드']
        if not address.startswith(('서울특별시 ','서울 ')) or len(legal)!=10 or not legal.isdigit() or not legal.startswith('11'):
            counts['rejectedRegion'] += 1
            continue
        try:
            x,y=float(row['X좌표']),float(row['Y좌표'])
            if not math.isfinite(x) or not math.isfinite(y): raise ValueError()
            lng,lat=convert(x,y)
            if not (math.isfinite(lat) and math.isfinite(lng) and 37.4<=lat<=37.72 and 126.75<=lng<=127.2): raise ValueError()
        except (ValueError,OverflowError):
            counts['rejectedCoordinates'] += 1
            continue
        area=legal[:5]+'00000'
        records.append([key,slug,row['사업장명'],address,round(lat,7),round(lng,7),area,row['데이터갱신일자']])
        districts.add(area); brands[slug]=brands.get(slug,0)+1; types[row['업태구분명']]=types.get(row['업태구분명'],0)+1
    if not records or len(records)>MAX_RECORDS or len(districts)!=25: raise ValueError('Empty, over-budget or incomplete Seoul projection')
    return sorted(records),{**counts,'uniqueLicenses':len(latest),'eligibleRecords':len(records),'districts':len(districts),'brands':brands,'licenseTypes':types}

def decode_artifact(payload):
    if len(payload)>MAX_GZIP_BYTES: raise ValueError('Compressed artifact over budget')
    with gzip.GzipFile(fileobj=io.BytesIO(payload)) as stream: decoded=stream.read(MAX_DECODED_BYTES+1)
    if len(decoded)>MAX_DECODED_BYTES: raise ValueError('Decoded artifact over budget')
    first, body = decoded.split(b'\n', 1)
    header = json.loads(first); records = [json.loads(line) for line in body.splitlines()]
    if header['format'] != FORMAT or header['recordsSha256'] != hashlib.sha256(body).hexdigest() or header['eligibleRecords'] != len(records) or not header['complete']: raise ValueError('Invalid previous-good artifact')
    return header, records

def read_artifact(path):
    return decode_artifact(path.read_bytes())

def pack(records, metrics, *, source_as_of, fetched_at, source_sha256, source_bytes):
    now = datetime.now(timezone.utc); published = date.fromisoformat(source_as_of)
    fetched = datetime.fromisoformat(fetched_at.replace('Z','+00:00'))
    if fetched.tzinfo is None or fetched > now or published > min(now.date(), fetched.date()) or (now.date()-published).days > 90: raise ValueError('Future/stale publication or collection date')
    body = b''.join((json.dumps(row,ensure_ascii=False,separators=(',',':'))+'\n').encode() for row in records)
    header = dict(format=FORMAT,complete=True,sourceId='seoul-food-license',sourceLabel=SOURCE_LABEL,sourceUrl=SOURCE_URL,sourceAsOf=source_as_of,fetchedAt=fetched.isoformat(),sourceSha256=source_sha256,sourceBytes=source_bytes,coordinateSystem='EPSG:5179 (GRS80) to EPSG:4326; new X좌표/Y좌표 only',mappingRuleVersion=cafe_stores.RULE_VERSION,recordsSha256=hashlib.sha256(body).hexdigest(),**metrics)
    decoded = (json.dumps(header,ensure_ascii=False,separators=(',',':'))+'\n').encode()+body
    compressed = gzip.compress(decoded,mtime=0)
    if len(decoded)>MAX_DECODED_BYTES or len(compressed)>MAX_GZIP_BYTES: raise ValueError('Supplement exceeds free-instance budget')
    return compressed,{**header,'decodedBytes':len(decoded),'gzipBytes':len(compressed)}

def atomic_write(path, payload):
    temp_path = None
    try:
        with tempfile.NamedTemporaryFile(dir=path.parent,prefix=path.name+'.',delete=False) as stream:
            temp_path=Path(stream.name); stream.write(payload); stream.flush(); os.fsync(stream.fileno())
        os.replace(temp_path,path)
    finally:
        if temp_path is not None and temp_path.exists(): temp_path.unlink()

def publish(path, payload):
    """One atomic LOCAL artifact switch; never a nationwide snapshot/service write."""
    current,_ = decode_artifact(payload)
    path.parent.mkdir(parents=True,exist_ok=True)
    if path.exists():
        previous,old = read_artifact(path)
        if current['sourceAsOf']<previous['sourceAsOf'] or datetime.fromisoformat(current['fetchedAt'])<datetime.fromisoformat(previous['fetchedAt']): raise ValueError('Older artifact cannot replace current')
        if not len(old)*.7 <= current['eligibleRecords'] <= len(old)*1.5: raise ValueError('Unexpected subset shrink/growth; retaining previous artifact')
        if path.read_bytes()==payload: return
        atomic_write(path.with_name(path.stem+'.previous.gz'),path.read_bytes())
    atomic_write(path,payload)

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--csv',type=Path,required=True); p.add_argument('--output',type=Path,required=True)
    p.add_argument('--expected-rows',type=int,required=True); p.add_argument('--expected-bytes',type=int,required=True)
    p.add_argument('--expected-sha256',required=True); p.add_argument('--source-as-of',required=True); p.add_argument('--fetched-at',required=True)
    a=p.parse_args()
    records,metrics=collect(a.csv,expected_rows=a.expected_rows,expected_bytes=a.expected_bytes,expected_sha256=a.expected_sha256)
    payload,audit=pack(records,metrics,source_as_of=a.source_as_of,fetched_at=a.fetched_at,source_sha256=a.expected_sha256,source_bytes=a.expected_bytes)
    publish(a.output,payload); print(json.dumps(audit,ensure_ascii=False,indent=2))

if __name__=='__main__': main()
