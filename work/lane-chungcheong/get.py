"""get.py <out dir> key=Title...  or  get.py cat:<Category> / q:<search> : look-only photos, retried politely"""
import sys,json,time,urllib.request,urllib.parse,urllib.error
UA={'User-Agent':'diorama-survey'}
def go(u):
    for w in (0,20,45,90,120):
        time.sleep(w)
        try: return urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=60).read()
        except urllib.error.HTTPError as e:
            if e.code!=429: raise
    raise SystemExit('still limited')
api=lambda **k:json.loads(go('https://commons.wikimedia.org/w/api.php?'+urllib.parse.urlencode(dict(action='query',format='json',**k))))
if sys.argv[1][:2]=='q:' or sys.argv[1][:4]=='cat:':
    for a in sys.argv[1:]:
        if a[:2]=='q:': r=[x['title'] for x in api(list='search',srsearch=a[2:],srnamespace='6|14',srlimit=30)['query']['search']]
        else: r=[x['title'] for x in api(list='categorymembers',cmtitle='Category:'+a[4:],cmlimit=200)['query']['categorymembers']]
        print('##',a,[x.replace('File:','') for x in r]); time.sleep(8)
else:
    out,*T=sys.argv[1:]; P={p['title'][5:]:p for p in api(titles='|'.join('File:'+t.split('=',1)[1] for t in T),prop='imageinfo',iiprop='url|extmetadata',iiurlwidth=960)['query']['pages'].values()}
    for t in T:
        k,n=t.split('=',1); p=P.get(n)
        if not p or 'imageinfo' not in p: print('missing',n); continue
        i=p['imageinfo'][0]; time.sleep(5)
        try: open(f'{out}/{k}.jpg','wb').write(go(i['thumburl'])); print(k,n,'|',i['extmetadata'].get('LicenseShortName',{}).get('value'))
        except Exception as e: print(k,'fail',e)
