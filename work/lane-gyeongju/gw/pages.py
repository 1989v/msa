# pages.py <htmldir> <imgdir> url...: saves each page and the larger pictures on it, for looking at only
import sys,subprocess,re,os,time,html,urllib.parse
H,D=sys.argv[1:3]; seen=set(); n=len(os.listdir(D))
def get(u,o,ref=''): return subprocess.run(['curl','-sL','--max-time','40','--max-filesize','15000000','-A','diorama-survey',*(['-e',ref] if ref else []),'-o',o,u]).returncode
for i,u in enumerate(sys.argv[3:]):
    f=f'{H}/{len(os.listdir(H)):02d}.html'; get(u,f)
    try: t=open(f,encoding='utf8',errors='ignore').read()
    except OSError: print('no page',u); continue
    L=[]
    for m in re.findall(r'''(?:src|data-src|data-original|href|content|data-lazy-src)=["']([^"']+?\.(?:jpe?g|png|webp)[^"']*)["']''',t,re.I)+re.findall(r'''(https?://[^"'\\\s<>]+?\.(?:jpe?g|png|webp)[^"'\\\s<>]*)''',t,re.I)+re.findall(r'''(?:src|content)=["'](https?://[^"']*(?:thumb|image|img)[^"']*)["']''',t):
        v=urllib.parse.urljoin(u,html.unescape(m)); L.append(v) if v not in L else None
    k=0
    for v in L:
        if v in seen or k>=28 or re.search(r'logo|icon|sprite|banner|btn|favicon|avatar|profile',v,re.I): continue
        seen.add(v); o=f'{D}/{n:03d}.img'
        if get(v,o,u) or not os.path.exists(o): continue
        if os.path.getsize(o)<25000: os.remove(o); continue
        n+=1; k+=1; time.sleep(.4)
    print(k,'of',len(L),u)
