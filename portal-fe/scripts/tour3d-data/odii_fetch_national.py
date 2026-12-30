"""Explicit bounded fetch of complete public Odii snapshots; never publishes artifacts."""
import argparse
import json
import os
from pathlib import Path
import time
from urllib.parse import urlencode, unquote
from urllib.request import Request, build_opener
from odii import NoRedirect, IngestionError
from odii_national import LANGS

class Client:
    def __init__(self,limit,delay): self.remaining,self.delay=limit,delay
    def page(self,endpoint,lang,page):
        if self.remaining<=0: raise IngestionError('Request budget exhausted; snapshots unchanged')
        self.remaining-=1
        key=os.environ.get('ODII_API_KEY','')
        if not key: raise IngestionError('ODII_API_KEY required')
        params=dict(serviceKey=unquote(key),langCode=lang,pageNo=page,numOfRows=1000,MobileOS='ETC',MobileApp='TravelCatalog',_type='json')
        time.sleep(self.delay)
        try:
            request=Request('https://apis.data.go.kr/B551011/Odii/'+endpoint+'?'+urlencode(params))
            with build_opener(NoRedirect()).open(request,timeout=30) as response: raw=response.read(8_000_001)
            if len(raw)>8_000_000: raise ValueError()
            data=json.loads(raw)['response']
            if str(data['header']['resultCode']) not in ('0000','00'): raise ValueError()
            return data['body']
        except Exception: raise IngestionError('Official Odii request failed; snapshots unchanged') from None

def gather(client,max_pages):
    result={}
    for lang in LANGS:
        for endpoint in ('themeBasedList','storyBasedList'):
            records=[];seen=set();expected=None
            fields=('langCode','tid','tlid') if endpoint=='themeBasedList' else ('langCode','tid','tlid','stid','stlid')
            for page in range(1,max_pages+1):
                body=client.page(endpoint,lang,page)
                total=int(body['totalCount'])
                if total<=0 or (expected is not None and total!=expected) or int(body['pageNo'])!=page: raise IngestionError('Inconsistent pagination')
                expected=total
                container=body.get('items') or {}
                rows=container.get('item',[]) if isinstance(container,dict) else []
                if isinstance(rows,dict): rows=[rows]
                if len(rows)!=min(1000,total-(page-1)*1000): raise IngestionError('Incomplete snapshot page')
                for row in rows:
                    identity=tuple(str(row.get(k,'')) for k in fields)
                    if identity[0]!=lang or not all(x.isdigit() for x in identity[1:]) or identity in seen: raise IngestionError('Invalid exact compound identity')
                    # Raw source may contain an orphan story. Preserve it for exporter omission stats.
                    seen.add(identity);records.append(row)
                if len(records)==total: break
            if len(records)!=expected or len(seen)!=expected: raise IngestionError('Incomplete snapshot; page budget exhausted')
            result[f'{endpoint}-{lang}.jsonl']=records
    return result

def fetch(cache,client,max_pages):
    snapshots=gather(client,max_pages)
    # No old source snapshots are touched until every requested locale is complete.
    cache.mkdir(parents=True,exist_ok=True)
    staged=[]
    for name,rows in snapshots.items():
        temp=cache/('.'+name+'.tmp')
        temp.write_text(''.join(json.dumps(r,ensure_ascii=False,separators=(',',':'))+'\n' for r in rows))
        staged.append((temp,cache/name))
    for temp,path in staged: os.replace(temp,path)
    return {name:len(rows) for name,rows in snapshots.items()}

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--cache',type=Path,required=True)
    p.add_argument('--fetch',action='store_true')
    p.add_argument('--max-requests',type=int,default=64)
    p.add_argument('--max-pages',type=int,default=30)
    p.add_argument('--delay',type=float,default=1)
    a=p.parse_args()
    if not 1<=a.max_requests<=200 or not 1<=a.max_pages<=100 or a.delay<0.5:p.error('Invalid request/page budget or delay')
    if not a.fetch:p.exit(0,'Offline mode: no network or snapshot changes.\n')
    try:print(json.dumps(fetch(a.cache,Client(a.max_requests,a.delay),a.max_pages)))
    except Exception:p.exit(1,'Odii refresh stopped; previous source snapshots retained unless local publication itself failed.\n')
