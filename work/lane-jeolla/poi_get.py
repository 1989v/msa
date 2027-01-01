import json,sys,urllib.request,urllib.parse,time
L=json.load(open(sys.argv[1]))['data']; out=sys.argv[2]
W={'완향루':'w','평석교':'p','제주목교':'j','후원길':'h','전시가옥':'e','전통민속관':'m','장터':'t','한국관':'k','염색천거리':'d','공방거리':'g','세계민속관':'s','전통생활 체험':'l'}
for p in L:
    k=W.get(p['title'])
    if not k or p['type'] in('CONVENIENCE_FACILITY',): continue
    for i,f in enumerate((p['file'] or [])[:2 if k not in 'we' else 3]):
        u='https://pub.koreanfolk.co.kr/uploads/'+urllib.parse.quote(f['key'])
        try: b=urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'diorama-survey'}),timeout=40).read(); open(f'{out}/{k}{i}.jpg','wb').write(b); print(k,i,p['title'],len(b))
        except Exception as e: print(k,i,'fail',e)
        time.sleep(1.5)
