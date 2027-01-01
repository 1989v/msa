# usage: mh.py outdir id...   view-only article photos
import re,urllib.request,urllib.parse,os,time,sys
D=sys.argv[1]; os.makedirs(D,exist_ok=True); H={'User-Agent':'Mozilla/5.0 diorama-survey'}
for a in sys.argv[2:]:
    try: h=urllib.request.urlopen(urllib.request.Request(f'https://mediahub.seoul.go.kr/archives/{a}',headers=H),timeout=30).read().decode('utf8','ignore')
    except Exception as e: print(a,e); continue
    U=[u for u in dict.fromkeys(re.findall(r'(?:src|data-src)="([^"]+\.(?:jpg|jpeg|png|JPG)[^"]*)"',h)) if 'upload' in u]; alt=dict(re.findall(r'src="([^"]+)"[^>]*alt="([^"]*)"',h)); n=0
    for i,u in enumerate(U):
        f=f'{D}/{a}-{i:02}.jpg'
        if not os.path.exists(f):
            v=urllib.parse.quote(urllib.parse.unquote(urllib.parse.urljoin('https://mediahub.seoul.go.kr/',u)),safe=':/?=&')
            try: open(f,'wb').write(urllib.request.urlopen(urllib.request.Request(v,headers=H),timeout=30).read())
            except Exception as e: print(f,e); continue
            time.sleep(.6)
        n+=1
        if alt.get(u): print(a,i,alt[u][:90])
    print(a,n)
