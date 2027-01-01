"""python -I imgs.py <folder> <url...>: save the pictures of a page for looking at only"""
import sys,re,os,urllib.request,urllib.parse,time,html
out=sys.argv[1]; os.makedirs(out,exist_ok=True); H={'User-Agent':'diorama-survey'}; n=0
for u in sys.argv[2:]:
    try: s=urllib.request.urlopen(urllib.request.Request(u,headers=H),timeout=30).read().decode('utf8','replace')
    except Exception as e: print('fail',u,e); continue
    L=[]
    for m in re.findall(r'(?:src|data-src|content|data-lazy-src|href)=["\']([^"\']+)["\']',s)+re.findall(r'https?:[^"\'\s)<>\\]+?\.(?:jpg|jpeg|png|webp)',s,re.I):
        m=html.unescape(m); m=urllib.parse.urljoin(u,m)
        if re.search(r'\.(jpe?g|png|webp)(\?|$)',m,re.I) or 'daumcdn' in m or 'pstatic' in m: m not in L and L.append(m)
    print(u,len(s),len(L))
    for m in L[:45]:
        try: b=urllib.request.urlopen(urllib.request.Request(m,headers={**H,'Referer':u}),timeout=20).read()
        except Exception as e: continue
        if len(b)<15000: continue
        n+=1; open(f'{out}/{n:02d}.jpg','wb').write(b); print(n,len(b),m[:150]); time.sleep(.4)
