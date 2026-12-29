#!/usr/bin/env python3
"""Explicit opt-in metadata capture. No image requests, credentials or redirects."""
import argparse
import json
from pathlib import Path
import subprocess
import time
ROOT=Path(__file__).resolve().parents[2]
FIELDS=('source','title','lang','contentId','imageUrl','thumbnailUrl','copyrightDivCd','imagesRaw','sourceModifiedAt')
def sanitize(payload):
    record=payload.get('data',payload)
    if not isinstance(record,dict) or record.get('source')!='TOURAPI': raise ValueError('Not a TOURAPI attraction record')
    return {key:record.get(key) for key in FIELDS}
def capture(directory, fetch=False):
    if not fetch: raise ValueError('Live capture requires explicit --fetch')
    sites=json.loads((ROOT/'src/pages/place/tour3d/sites.json').read_text())
    ids=sorted({str(aid) for site in sites for aid in (site.get('attractionId'),site.get('alternateId')) if aid})
    if any(not aid.isdigit() for aid in ids): raise ValueError('Invalid attraction ID')
    directory.mkdir(parents=True,exist_ok=True)
    for index,aid in enumerate(ids):
        url=f'https://place.1989v.com/api/search/attractions/{aid}'
        # No -L: redirects fail validation and are never followed.
        response=subprocess.run(['curl','--compressed','-fsS','--proto','=https','--max-time','30','-w','\n%{http_code}',url],check=True,capture_output=True,text=True).stdout
        body,status=response.rsplit('\n',1)
        if status!='200': raise ValueError(f'{aid}: HTTP {status}')
        record=sanitize(json.loads(body))
        (directory/f'{aid}.json').write_text(json.dumps(record,ensure_ascii=False)+'\n')
        print(f'{index+1}/{len(ids)} {aid}: HTTP {status}',flush=True)
        time.sleep(.3)
if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--capture-dir',type=Path,required=True)
    parser.add_argument('--fetch',action='store_true',help='Explicitly authorize live metadata GET requests')
    args=parser.parse_args()
    try: capture(args.capture_dir,args.fetch)
    except (ValueError,OSError,subprocess.CalledProcessError) as error: parser.exit(1,f'{error}\n')
