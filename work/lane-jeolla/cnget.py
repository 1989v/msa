import json,urllib.request as U,urllib.parse as P,sys,time,os,re
H={'User-Agent':'diorama-survey/1.0'}; out=sys.argv[1]
def api(**k):
    for t in range(4):
        try: return json.load(U.urlopen(U.Request('https://commons.wikimedia.org/w/api.php?'+P.urlencode(dict(format='json',**k)),headers=H),timeout=40))
        except Exception as e: time.sleep(5*(t+1))
    return {}
pages={}; c={}
while True:
    r=api(action='query',prop='imageinfo',iiprop='url|extmetadata|size',iiurlwidth=960,generator='categorymembers',gcmtitle='Category:Cheongnamdae',gcmtype='file',gcmlimit=50,**c)
    pages.update(r.get('query',{}).get('pages',{})); c=r.get('continue',{})
    if not c: break
bad=re.compile('대통령관 |기념관 - |비표|대통령관 ')
L=sorted((p for p in pages.values() if not bad.search(p['title'])),key=lambda p:p['title']); print(len(pages),len(L)); ix=open(out+'/index.txt','w')
for i,p in enumerate(L):
    f=p['imageinfo'][0]; m=f['extmetadata']; v=lambda k:re.sub('<[^>]+>','',m.get(k,{}).get('value',''))[:40].strip(); o=f'{out}/{i:02d}.jpg'
    ix.write(f"{i:02d} {p['title'][5:]} | {v('LicenseShortName')} | {v('Artist')} | {v('DateTimeOriginal')[:10]} | {f['width']}x{f['height']}\n"); ix.flush()
    if os.path.exists(o): continue
    for t in range(4):
        try: open(o,'wb').write(U.urlopen(U.Request(f.get('thumburl',f['url']),headers=H),timeout=60).read()); break
        except Exception as e: time.sleep(10*(t+1))
    time.sleep(3)
