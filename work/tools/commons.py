"""commons.py <out dir> <n> <query>... : look-only reference photos from Wikimedia Commons, with licence and author"""
import sys,json,urllib.request,urllib.parse,os,time
out,n,*Q=sys.argv[1:]; n=int(n); UA={'User-Agent':'diorama-survey'}
for q in Q:
    u='https://commons.wikimedia.org/w/api.php?'+urllib.parse.urlencode(dict(action='query',format='json',generator='search',gsrsearch=q+' filetype:bitmap',gsrnamespace=6,gsrlimit=n,prop='imageinfo',iiprop='url|extmetadata|size',iiurlwidth=1000))
    d=json.load(urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=40)); P=sorted(d.get('query',{}).get('pages',{}).values(),key=lambda p:p['index'])
    print('##',q,len(P))
    for k,p in enumerate(P):
        i=p['imageinfo'][0]; m=i['extmetadata']; f=f"{out}/{q.split()[0]}-{k}.jpg"
        try: open(f,'wb').write(urllib.request.urlopen(urllib.request.Request(i['thumburl'],headers=UA),timeout=40).read())
        except Exception as e: print('  fail',e); continue
        print(' ',os.path.basename(f),p['title'][5:80],'|',m.get('LicenseShortName',{}).get('value'),'|',(m.get('DateTimeOriginal',{}).get('value') or '')[:20]); time.sleep(.6)
