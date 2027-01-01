import sys,json,urllib.request,urllib.parse,time
UA={'User-Agent':'diorama-survey'}; out=sys.argv[1]; T=sys.argv[2:]
u='https://commons.wikimedia.org/w/api.php?'+urllib.parse.urlencode(dict(action='query',format='json',titles='|'.join('File:'+t.split('=',1)[1] for t in T),prop='imageinfo',iiprop='url|extmetadata',iiurlwidth=1920))
d=json.load(urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=40)); P={p['title'][5:]:p for p in d['query']['pages'].values()}
for t in T:
    k,n=t.split('=',1); p=P.get(n)
    if not p or 'imageinfo' not in p: print('missing',n); continue
    i=p['imageinfo'][0]; m=i['extmetadata']; time.sleep(6)
    try: b=urllib.request.urlopen(urllib.request.Request(i['thumburl'],headers=UA),timeout=60).read(); open(f'{out}/{k}.jpg','wb').write(b); print(k,n,'|',m.get('LicenseShortName',{}).get('value'),'|',len(b))
    except Exception as e: print(k,'fail',e)
