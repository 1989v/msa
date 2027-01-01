import sys,json,urllib.request,urllib.parse
UA={'User-Agent':'diorama-survey'}; out,t,w=sys.argv[1:4]
u='https://commons.wikimedia.org/w/api.php?'+urllib.parse.urlencode(dict(action='query',format='json',titles='File:'+t,prop='imageinfo',iiprop='url|size|extmetadata',iiurlwidth=w))
i=list(json.load(urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=40))['query']['pages'].values())[0]['imageinfo'][0]; m=i['extmetadata']; print(i['width'],i['height'],m.get('LicenseShortName',{}).get('value'),m.get('Artist',{}).get('value','')[:200],i['descriptionurl'])
open(out,'wb').write(urllib.request.urlopen(urllib.request.Request(i['thumburl'] if int(w)<i['width'] else i['url'],headers=UA),timeout=120).read())
