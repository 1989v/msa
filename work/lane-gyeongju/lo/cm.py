# cm.py <out list> <search> ... : titles of free pictures on Commons, 8 s apart
import sys,json,time,urllib.request as U,urllib.parse as P
o=open(sys.argv[1],'a'); seen=set()
for q in sys.argv[2:]:
    k=dict(generator='categorymembers',gcmtitle=q,gcmlimit=200,gcmtype='file') if q.startswith('Category:') else dict(generator='search',gsrsearch=q,gsrnamespace=6,gsrlimit=60)
    u='https://commons.wikimedia.org/w/api.php?'+P.urlencode(dict(action='query',format='json',prop='imageinfo',iiprop='size|extmetadata',**k))
    try: d=json.load(U.urlopen(U.Request(u,headers={'User-Agent':'diorama-survey'}),timeout=30))
    except Exception as e: print(q,'fail',e); time.sleep(8); continue
    R=d.get('query',{}).get('pages',{}).values(); print('##',q,len(R))
    for p in R:
        if p['title'] in seen: continue
        seen.add(p['title']); i=p['imageinfo'][0]; m=i['extmetadata']; l=f"{p['title'][5:]} | {i['width']}x{i['height']} | {m.get('LicenseShortName',{}).get('value')} | {m.get('DateTimeOriginal',{}).get('value','')[:16]}"; print(l); o.write(l+'\n')
    time.sleep(8)
