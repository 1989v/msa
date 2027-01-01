"""look-only pictures of pages: python3 -I getimg.py <folder>/w <url>... ; finds the pictures in each page and keeps the big ones"""
import sys,re,os,time,html,urllib.request,urllib.parse,hashlib
out,*U=sys.argv[1:]; H={'User-Agent':'Mozilla/5.0 (compatible; diorama-survey)'}; os.makedirs(out,exist_ok=True); n=len(os.listdir(out)); log=open(out+'/../src.txt','a')
def get(u,ref=None,t=8):
    h=dict(H); ref and h.update(Referer=ref); return urllib.request.urlopen(urllib.request.Request(u,headers=h),timeout=t).read()
for u in U:
    try: t=get(u).decode('utf8','ignore')
    except Exception as e: print('fail',u[:80],e); continue
    S=re.findall(r'(?:src|data-src|data-original|content|data-lazy-src)=["\']([^"\']+?\.(?:jpe?g|png|webp)[^"\']*)',t,re.I); seen=set(); k=0
    for s in S:
        s=urllib.parse.urljoin(u,html.unescape(s)); s=urllib.parse.quote(s,safe=':/?&=%#+,;@~')
        if s in seen or k>11: continue
        seen.add(s)
        try: b=get(s,u)
        except Exception: continue
        if len(b)<30000: continue
        open(f'{out}/{n:03d}.img','wb').write(b); log.write(f'{n:03d} {u} {s}\n'); n+=1; k+=1; time.sleep(.5)
    print(u[:90],len(seen),'kept',k)
