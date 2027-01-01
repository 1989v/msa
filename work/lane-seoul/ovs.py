# Openverse photo search -> thumbnails: ovs.py outdir prefix pages query…
import sys,json,urllib.request,urllib.parse,time
UA={'User-Agent':'diorama-survey'}; out,pre,pg=sys.argv[1:4]; n=0; seen=set(); f=open(f'{out}/list.txt','a')
for q in sys.argv[4:]:
    for p in range(1,int(pg)+1):
        time.sleep(4)
        try: d=json.load(urllib.request.urlopen(urllib.request.Request('https://api.openverse.org/v1/images/?'+urllib.parse.urlencode(dict(q=q,page_size=20,page=p)),headers=UA),timeout=40))
        except Exception as e: print('error',q,p,e); break
        print(q,p,d['result_count'])
        for r in d['results']:
            if r['id'] in seen or r['source']=='wikimedia': continue
            seen.add(r['id']); time.sleep(1.2)
            try: b=urllib.request.urlopen(urllib.request.Request(r['thumbnail'],headers=UA),timeout=40).read()
            except Exception as e: print('fail',r['title'],e); continue
            k=f'{pre}{n:03d}'; n+=1; open(f'{out}/{k}.jpg','wb').write(b); f.write('\t'.join(map(str,(k,r['title'],f"{r['width']}x{r['height']}",r['license'],r['url'],r['foreign_landing_url'])))+'\n'); f.flush()
print(n)
