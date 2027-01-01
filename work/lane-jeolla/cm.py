import json,urllib.request,urllib.parse,sys
for q in sys.argv[1:]:
    u='https://commons.wikimedia.org/w/api.php?'+urllib.parse.urlencode(dict(action='query',format='json',generator='search',gsrsearch=q,gsrnamespace=6,gsrlimit=30,prop='imageinfo',iiprop='url|extmetadata|size',iiurlwidth=960))
    r=json.load(urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'diorama-survey/1.0'}),timeout=30))
    for p in (r.get('query') or {}).get('pages',{}).values(): print(q,'|',p['title'],p['imageinfo'][0]['width'],p['imageinfo'][0]['extmetadata'].get('LicenseShortName',{}).get('value'))
