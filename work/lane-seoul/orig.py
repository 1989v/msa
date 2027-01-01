"""orig.py out width title... : one look-only photo at a chosen width"""
import sys,json,urllib.request,urllib.parse,time
UA={'User-Agent':'diorama-survey'}; out,w,*T=sys.argv[1:]
u='https://commons.wikimedia.org/w/api.php?'+urllib.parse.urlencode(dict(action='query',format='json',titles='|'.join('File:'+t.split('=',1)[1] for t in T),prop='imageinfo',iiprop='url|size',iiurlwidth=w))
P={p['title'][5:]:p for p in json.load(urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=40))['query']['pages'].values()}
for t in T:
    k,n=t.split('=',1)
    if 'imageinfo' not in P.get(n,{}): print('missing',n); continue
    i=P[n]['imageinfo'][0]; time.sleep(5); b=urllib.request.urlopen(urllib.request.Request(i['thumburl'],headers=UA),timeout=90).read(); open(f'{out}/{k}.jpg','wb').write(b); print(k,i['width'],i['height'],len(b))
