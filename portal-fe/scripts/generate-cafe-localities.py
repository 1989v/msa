#!/usr/bin/env python3
"""Rebuild the offline picker from the official KMA workbook (stdlib only).
Usage: python3 scripts/generate-cafe-localities.py /path/to/download-or.xlsx
Accepts either the data.go.kr ZIP wrapper or the original XLSX. No network calls.
"""
import hashlib
import io
import json
from pathlib import Path
import sys
import xml.etree.ElementTree as ET
import zipfile

ROOT = Path(__file__).resolve().parents[1]
PROVENANCE = json.loads((ROOT / 'scripts/cafe-localities.provenance.json').read_text())
WORKBOOK_SHA256 = PROVENANCE['workbookSha256']
OVERRIDES = {item['code']: (item['latitude'], item['longitude']) for item in PROVENANCE['overrides']}
NS = {'m': 'http://schemas.openxmlformats.org/spreadsheetml/2006/main'}

def generate(source):
    raw = Path(source).read_bytes()
    archive = zipfile.ZipFile(io.BytesIO(raw))
    if 'xl/workbook.xml' not in archive.namelist():
        raw = archive.read(next(n for n in archive.namelist() if n.endswith('.xlsx')))
        archive = zipfile.ZipFile(io.BytesIO(raw))
    assert hashlib.sha256(raw).hexdigest() == WORKBOOK_SHA256, 'Unreviewed source: verify release and update provenance first'
    strings = [''.join(si.itertext()) for si in ET.fromstring(archive.read('xl/sharedStrings.xml')).findall('m:si', NS)]
    rows = []
    for row in ET.fromstring(archive.read('xl/worksheets/sheet1.xml')).findall('.//m:sheetData/m:row', NS):
        cells = {}
        for cell in row:
            value = cell.find('m:v', NS)
            if value is not None:
                cells[''.join(filter(str.isalpha, cell.attrib['r']))] = strings[int(value.text)] if cell.attrib.get('t') == 's' else value.text
        if cells.get('A') == 'kor':
            rows.append(cells)
    provinces = []
    districts = []
    places = []
    excluded = []
    for row in rows:
        province, district, name = (row.get(col, '') for col in ('C', 'D', 'E'))
        # Published decimal lon/lat fields only. Never inverse-project grid F/G.
        longitude, latitude = float(row.get('N', 0)), float(row.get('O', 0))
        if not (33 <= latitude <= 39 and 124 <= longitude <= 132):
            excluded.append(row['B'])
            continue
        if province not in provinces:
            provinces.append(province)
        if not district and not name:
            continue
        parent = [provinces.index(province), district]
        if parent not in districts:
            districts.append(parent)
        latitude, longitude = OVERRIDES.get(row['B'], (latitude, longitude))
        places.append([row['B'], districts.index(parent), name, latitude, longitude])
    assert len({row[0] for row in places}) == len(places), 'Duplicate locality codes'
    output = {'provinces': provinces, 'districts': districts, 'places': places}
    payload = (json.dumps(output, ensure_ascii=False, separators=(',', ':')) + '\n').encode()
    destination = ROOT / 'public/data/cafe-localities-20261019.json'
    destination.write_bytes(payload)
    print(json.dumps({'places': len(places), 'neighborhoods': sum(bool(r[2]) for r in places), 'districts': sum(not r[2] for r in places), 'provinces': len(provinces), 'bytes': len(payload), 'sha256': hashlib.sha256(payload).hexdigest(), 'excludedInvalidCoordinates': excluded}, ensure_ascii=False))

if __name__ == '__main__':
    generate(sys.argv[1])
