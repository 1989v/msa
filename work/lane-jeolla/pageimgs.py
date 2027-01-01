import sys,re,urllib.request,urllib.parse,os,time
o=sys.argv[1]; n=len(os.listdir(o))
for u in sys.argv[2:]:
    try: t=urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'Mozilla/5.0 diorama-survey'}),timeout=30).read().decode('utf8','ignore')
    except Exception as e: print(u,e); continue
    L=[]
    for m in re.findall(r'''(?:src|data-src|content|href)=["']([^"']+?\.(?:jpe?g|png|webp)[^"']*)["']''',t,re.I):
        v=urllib.parse.urljoin(u,m.replace('&amp;','&'))
        if v not in L and not re.search(r'logo|icon|btn|banner|sns|/ad',v,re.I): L.append(v)
    print(u,len(L))
    for v in L[:14]:
        try: b=urllib.request.urlopen(urllib.request.Request(v,headers={'User-Agent':'Mozilla/5.0 diorama-survey','Referer':u}),timeout=30).read()
        except Exception as e: continue
        if len(b)>25000: open(f'{o}/{n:02d}.jpg','wb').write(b); print(n,len(b),v[:120]); n+=1
        time.sleep(1)
