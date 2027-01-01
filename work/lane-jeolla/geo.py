"""geo.py <list.json> <lat0> <lon0>: where the photos of a list were taken, in metres east and north of a point, as recorded on their Commons pages"""
import json,sys,urllib.request,urllib.parse,time,math
UA={'User-Agent':'diorama-survey/1.0'}; L=list(json.load(open(sys.argv[1]))); la,lo=map(float,sys.argv[2:4]); out={}
for i in range(0,len(L),40):
    u='https://commons.wikimedia.org/w/api.php?'+urllib.parse.urlencode(dict(format='json',action='query',titles='|'.join('File:'+t for t in L[i:i+40]),prop='coordinates',coprop='type|name|dim',coprimary='all',colimit=500))
    r=json.load(urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=40)); n={x['to']:x['from'] for x in r['query'].get('normalized',[])}
    for p in r['query']['pages'].values():
        for c in p.get('coordinates',[]): t=n.get(p['title'],p['title'])[5:]; out[t]=(round((c['lon']-lo)*111320*math.cos(math.radians(la))),round((c['lat']-la)*110990),c.get('type'),c.get('primary') is not None)
    time.sleep(7)
for i,t in enumerate(L):
    if t in out: print(i,out[t],t[:80])
