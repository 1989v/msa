import json,urllib.request as U,urllib.parse as P,time
H={'User-Agent':'diorama-survey'}
for q in ('Seomun Market Station Daegu','서문시장역','Seomun Market Daegu','대구 서문시장','Daegu Metro Line 3 Seomun'):
    u='https://commons.wikimedia.org/w/api.php?'+P.urlencode(dict(action='query',format='json',generator='search',gsrsearch=q,gsrnamespace=6,gsrlimit=40,prop='imageinfo',iiprop='url|size',iiurlwidth=1280))
    d=json.load(U.urlopen(U.Request(u,headers=H),timeout=30)); print('##',q)
    for p in d.get('query',{}).get('pages',{}).values():
        i=p['imageinfo'][0]; t=p['title']
        if t.lower().endswith(('.jpg','.jpeg','.png','.webp')): print(t[:110],i['width'],i['height'],i['thumburl'])
    time.sleep(8)
