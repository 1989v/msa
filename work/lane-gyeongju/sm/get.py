import sys,re,os,time,html,urllib.request as U,urllib.parse as P,hashlib
d=sys.argv[1]; L=sys.argv[2:]; H={'User-Agent':'Mozilla/5.0 (compatible; diorama-survey)'}; seen=set()
def get(u,ref=None):
    u=P.quote(u,safe=':/?&=%#+,;@~!$()*'); return U.urlopen(U.Request(u,headers={**H,**({'Referer':ref} if ref else {})}),timeout=25).read(12_000_000)
k=len(os.listdir(d))
for u in L:
    try: t=get(u).decode('utf8','ignore')
    except Exception as e: print('fail',u,e); continue
    q=set(re.findall(r'(?:src|data-src|content|data-original)=["\']([^"\']+?\.(?:jpe?g|png|webp)[^"\']*)["\']',t,re.I)); n=0
    for s in q:
        s=P.urljoin(u,html.unescape(s))
        if s in seen or re.search(r'logo|icon|btn|banner|sns|thumb/s|profile',s,re.I): continue
        seen.add(s); time.sleep(.4)
        try: b=get(s,u)
        except Exception: continue
        if len(b)<25000: continue
        h=hashlib.md5(b).hexdigest()
        if h in seen: continue
        seen.add(h); open(f'{d}/{k:03d}.img','wb').write(b); print(k,u[-40:],s[-60:],len(b)//1024); k+=1; n+=1
        if n>14: break
    time.sleep(1.5)
