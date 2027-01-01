import json,sys,urllib.request,urllib.parse
c=sys.argv[1]; u='https://commons.wikimedia.org/w/api.php?'+urllib.parse.urlencode(dict(action='query',format='json',generator='categorymembers',gcmtitle=c,gcmlimit=60,gcmtype='file',prop='imageinfo',iiprop='extmetadata|size'))
d=json.load(urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'diorama-survey'})))
for p in d.get('query',{}).get('pages',{}).values():
    i=p['imageinfo'][0]; m=i['extmetadata']; print(p['title'],i['width'],i['height'],m.get('LicenseShortName',{}).get('value'),m.get('DateTimeOriginal',{}).get('value','')[:20],m.get('GPSLatitude',{}).get('value',''),m.get('GPSLongitude',{}).get('value',''))
