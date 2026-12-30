"""Bounded, resumable local refresh. Network is disabled unless --fetch is set."""
import argparse
import fcntl
import json
import os
from pathlib import Path
import time
import urllib.parse
import urllib.request
from build import atomic, read_rows, LOCALES, export
import datetime

SERVICES = {'ja':'JpnService2','zh-CN':'ChsService2'}
class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):
        raise RuntimeError('Official API redirect refused')

class Budget:
    def __init__(self, limit, delay): self.left, self.delay = limit, delay
    def get(self, service, endpoint, params):
        if self.left<=0: raise RuntimeError('Request budget exhausted; resume next run')
        self.left-=1
        params.update(serviceKey=urllib.parse.unquote(os.environ['TOUR_API_KEY']),MobileOS='ETC',MobileApp='TravelCatalog',_type='json')
        url='https://apis.data.go.kr/B551011/'+service+'/'+endpoint+'?'+urllib.parse.urlencode(params)
        time.sleep(self.delay)
        try:
            with urllib.request.build_opener(NoRedirect()).open(url,timeout=30) as response:
                raw=response.read(8_000_001)
            if len(raw)>8_000_000: raise RuntimeError('Response too large')
            data=json.loads(raw)
        except Exception:
            # urllib exceptions can contain the credential-bearing URL.
            raise RuntimeError('Official API request failed; no automatic retry') from None
        try:
            response=data['response']
            if str(response['header']['resultCode']) not in ('0000','00'): raise ValueError()
            body=response['body']
            items=body.get('items') or {}
            rows=items.get('item',[]) if isinstance(items,dict) else []
            if isinstance(rows,dict): rows=[rows]
            return body,rows
        except (KeyError,TypeError,ValueError): raise RuntimeError('Invalid official API response') from None

def run(args):
    if not args.fetch:
        print('Offline mode: no network requests. Use build.py to export cached snapshots.')
        return
    if not os.environ.get('TOUR_API_KEY'): raise RuntimeError('TOUR_API_KEY is required')
    budget=Budget(args.max_requests,args.delay)
    args.cache.mkdir(parents=True,exist_ok=True)
    state_path=args.cache/'refresh-state-v2.json'
    state=json.loads(state_path.read_text()) if state_path.exists() else {'next':0,'locales':{lang:{'page':1,'total':None} for lang in LOCALES}}
    selection=getattr(args,'locale','both')
    chosen=list(LOCALES) if selection=='both' else [selection]
    for _ in range(args.list_pages):
        lang=chosen[state['next']%len(chosen)]
        current=state['locales'][lang]
        pending=args.cache/'pending-v2'/lang
        page=current['page']
        body,rows=budget.get(SERVICES[lang],'areaBasedList2',dict(pageNo=page,numOfRows=1000,arrange='A'))
        total=int(body['totalCount'])
        if total<=0 or not rows or int(body.get('pageNo',page))!=page: raise RuntimeError('Incomplete official listing; previous snapshot preserved')
        if current['total'] is not None and current['total']!=total:
            current.update(page=1,total=None)
            atomic(state_path,state)
            raise RuntimeError('Listing changed during scan; restart scan next run')
        if len(rows)!=min(1000,total-(page-1)*1000): raise RuntimeError('Incomplete page; previous snapshot preserved')
        if any(not str(r.get('contentid','')).isdigit() for r in rows): raise RuntimeError('Invalid listing identity')
        atomic(pending/(str(page)+'.json'),rows)
        current.update(total=total,page=page+1)
        if page*1000>=total:
            all_rows=[]
            for n in range(1,page+1): all_rows.extend(json.loads((pending/(str(n)+'.json')).read_text()))
            ids=[str(r.get('contentid','')) for r in all_rows]
            if len(ids)!=total or len(set(ids))!=total: raise RuntimeError('Incomplete or duplicate listing; previous snapshot preserved')
            # Only a verified complete snapshot may remove a provider-deleted record.
            path=args.cache/(lang+'.jsonl')
            temp=path.with_suffix('.jsonl.tmp')
            temp.write_text(''.join(json.dumps(r,ensure_ascii=False,separators=(',',':'))+'\n' for r in sorted(all_rows,key=lambda r:str(r['contentid']))))
            os.replace(temp,path)
            current.update(page=1,total=None)
        state['next']=(state['next']+1)%len(chosen)
        atomic(state_path,state)
    # Interleave locales; prioritize sightseeing/culture before food/shopping.
    candidates={}
    priority={'76':0,'78':1,'75':2,'85':3,'80':4,'79':5,'82':6}
    for lang in chosen:
        candidates[lang]=[]
        if not (args.cache/(lang+'.jsonl')).exists(): continue
        for ident,row in read_rows(args.cache,lang).items():
            p=args.cache/'details'/lang/(ident+'.json')
            if not p.exists() or time.time()-p.stat().st_mtime>args.detail_days*86400:
                candidates[lang].append((priority.get(str(row.get('contenttypeid')),9),p.stat().st_mtime if p.exists() else 0,ident,row,p))
        candidates[lang].sort()
    remaining=min(budget.left,getattr(args,'detail_requests',4))
    turn=state.get('detailNext',0)
    while remaining>=2 and any(candidates.values()):
        lang=chosen[turn%len(chosen)];turn+=1
        if not candidates[lang]: continue
        _,_,ident,row,p=candidates[lang].pop(0)
        _,common=budget.get(SERVICES[lang],'detailCommon2',dict(contentId=ident))
        _,intro=budget.get(SERVICES[lang],'detailIntro2',dict(contentId=ident,contentTypeId=row['contenttypeid']))
        remaining-=2
        if len(common)!=1 or str(common[0].get('contentid'))!=ident or any(str(x.get('contentid'))!=ident for x in intro): raise RuntimeError('Detail identity mismatch; cache preserved')
        atomic(p,{'common':common[0],'intro':intro[0] if intro else {}})
    state['detailNext']=turn%len(chosen)
    atomic(state_path,state)
    if getattr(args,'output',None):
        export(args.cache,args.output,args.as_of)
    print('Refresh complete; remaining request budget:',budget.left)

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--cache',type=Path,required=True)
    p.add_argument('--fetch',action='store_true')
    p.add_argument('--max-requests',type=int,default=6)
    p.add_argument('--output',type=Path)
    p.add_argument('--as-of',default=datetime.date.today().isoformat(),type=lambda s:datetime.date.fromisoformat(s).isoformat())
    p.add_argument('--locale',choices=['both',*LOCALES],default='both')
    p.add_argument('--detail-requests',type=int,default=4)
    p.add_argument('--list-pages',type=int,default=2)
    p.add_argument('--delay',type=float,default=1.0)
    p.add_argument('--detail-days',type=int,default=30)
    args=p.parse_args()
    if not 1<=args.max_requests<=100 or not 1<=args.list_pages<=args.max_requests or not 0<=args.detail_requests<=args.max_requests or args.delay<0.5 or args.detail_days<1: p.error('Invalid bounded refresh settings')
    try:
        if args.fetch:
            args.cache.mkdir(parents=True,exist_ok=True)
            with (args.cache/'refresh.lock').open('a') as lock:
                fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
                run(args)
        else: run(args)
    except Exception:
        p.exit(1,'Refresh stopped; cache preserved. Check local snapshot/state and provider availability.\n')
