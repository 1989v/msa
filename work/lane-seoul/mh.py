# pictures of news articles of the city: mh.py outdir id…
import sys,re,time,urllib.request
UA={'User-Agent':'diorama-survey'}; o=sys.argv[1]
def get(u): time.sleep(2); return urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=40).read()
for a in sys.argv[2:]:
    try: h=get(f'https://mediahub.seoul.go.kr/archives/{a}').decode('utf8','replace')
    except Exception as e: print(a,e); continue
    t=re.search('<title>(.*?)</title>',h,re.S); print(a,t and t.group(1).strip()[:70]); seen=[]
    for m in re.finditer(r'<img[^>]+src="([^"]+)"[^>]*?(?:alt="([^"]*)")?[^>]*>',h):
        u=m.group(1); 
        if 'upload' not in u or u in seen: continue
        seen.append(u); u='https:'+u if u.startswith('//') else 'https://mediahub.seoul.go.kr'+u if u.startswith('/') else u
        try: b=get(u)
        except Exception as e: print('fail',u[:80],e); continue
        if len(b)<25000: continue
        k=f'{a}_{len(seen):02d}'; open(f'{o}/{k}.jpg','wb').write(b); print(k,len(b)//1024,(m.group(2) or '')[:70])
        if len(seen)>14: break
