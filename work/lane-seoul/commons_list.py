"""list photographs of Wikimedia categories: commons_list.py category [limit]"""
import sys,json,time,urllib.parse,urllib.request
def api(**k):
    k.update(format='json',formatversion=2); r=urllib.request.Request('https://commons.wikimedia.org/w/api.php?'+urllib.parse.urlencode(k),headers={'User-Agent':'diorama-survey'}); return json.load(urllib.request.urlopen(r,timeout=40))
c=sys.argv[1]; n=int(sys.argv[2]) if len(sys.argv)>2 else 200
j=api(action='query',generator='categorymembers',gcmtitle='Category:'+c,gcmlimit=n,prop='imageinfo',iiprop='size|extmetadata|url',iiextmetadatafilter='LicenseShortName|DateTimeOriginal',iiurlwidth=320)
for p in sorted(j.get('query',{}).get('pages',[]),key=lambda p:p['title']):
    i=p.get('imageinfo')
    if not i: print('CAT',p['title']); continue
    i=i[0]; m=i.get('extmetadata',{}); print(p['title'][5:],i['width'],i['height'],m.get('LicenseShortName',{}).get('value'),m.get('DateTimeOriginal',{}).get('value','')[:10])
