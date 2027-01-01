import json,sys,urllib.request,urllib.parse,time
out=sys.argv[1]; D={}
for q in sys.argv[2:]:
    u='https://commons.wikimedia.org/w/api.php?'+urllib.parse.urlencode(dict(action='query',format='json',generator='search',gsrnamespace=6,gsrlimit=30,gsrsearch=q,prop='imageinfo',iiprop='url|size|extmetadata',iiurlwidth=960,iiextmetadatafilter='LicenseShortName|Artist|DateTimeOriginal'))
    for k in range(4):
        try: r=json.load(urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'diorama-survey/1.0'}),timeout=60)); break
        except urllib.error.HTTPError as e: time.sleep(20*(k+1)); r={}
    P=r.get('query',{}).get('pages',{}); print('##',q,len(P))
    for p in sorted(P.values(),key=lambda p:p['index']):
        i=p['imageinfo'][0]; m=i.get('extmetadata',{}); D.setdefault(p['title'],dict(w=i['width'],h=i['height'],url=i['url'],thumb=i.get('thumburl',''),cat=q,lic=m.get('LicenseShortName',{}).get('value',''),by=m.get('Artist',{}).get('value','')[:80],date=m.get('DateTimeOriginal',{}).get('value','')[:10]))
    time.sleep(6)
json.dump(D,open(out,'w'),ensure_ascii=False)
for i,(k,x) in enumerate(D.items()): print(i,k[5:70],x['w'],x['date'],x['lic'],x['cat'][:20])
