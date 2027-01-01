# Commons file search -> thumbnails contact sheet: csearch.py outdir prefix limit query…
import sys,json,urllib.request,urllib.parse,time,os
UA={'User-Agent':'diorama-survey'}; out,pre,lim=sys.argv[1:4]; n=0
get=lambda u:urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=40).read()
f=open(f'{out}/list.txt','a'); seen=set(l.split('\t')[1] for l in open(f'{out}/list.txt').read().split('\n') if '\t' in l)
for query in sys.argv[4:]:
    time.sleep(7); k=dict(action='query',format='json',prop='imageinfo',iiprop='url|extmetadata|size',iiurlwidth=640)
    k|=dict(generator='categorymembers',gcmtitle=query,gcmtype='file',gcmlimit=lim) if query.startswith('Category:') else dict(generator='search',gsrsearch=query+' filetype:bitmap',gsrnamespace=6,gsrlimit=lim)
    for w in (0,20,40,60):
        time.sleep(w); d=json.loads(get('https://commons.wikimedia.org/w/api.php?'+urllib.parse.urlencode(k)))
        if 'error' not in d: break
        print('error',query,d['error'].get('code'))
    for p in sorted(d.get('query',{}).get('pages',{}).values(),key=lambda p:p.get('index',0)):
        t=p['title'][5:]; i=p['imageinfo'][0]
        if t in seen or t.lower().endswith(('.webm','.svg','.pdf')): continue
        seen.add(t); time.sleep(6.2)
        try: b=get(i['thumburl'])
        except Exception as e: print('fail',t,e); continue
        name=f'{pre}{n:03d}'; n+=1; open(f'{out}/{name}.jpg','wb').write(b); f.write(f"{name}\t{t}\t{i['width']}x{i['height']}\t{i['extmetadata'].get('LicenseShortName',{}).get('value')}\n"); f.flush()
print(n)
