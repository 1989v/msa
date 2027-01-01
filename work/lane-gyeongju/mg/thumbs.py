import sys,json,urllib.request,urllib.parse,time,os,re
UA={'User-Agent':'diorama-survey'}
out=sys.argv[1]; titles=sys.argv[2:]
u='https://commons.wikimedia.org/w/api.php?'+urllib.parse.urlencode(dict(action='query',format='json',titles='|'.join(titles),prop='imageinfo',iiprop='url|size|extmetadata',iiurlwidth=1280))
d=json.load(urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=40))
for p in d['query']['pages'].values():
    if 'imageinfo' not in p: print('none',p.get('title')); continue
    i=p['imageinfo'][0]; m=i['extmetadata']
    n=re.sub(r'[^A-Za-z0-9]+','_',p['title'][5:])[:70]+'.jpg'
    time.sleep(8)
    try: b=urllib.request.urlopen(urllib.request.Request(i['thumburl'],headers=UA),timeout=60).read(); open(os.path.join(out,n),'wb').write(b)
    except Exception as e: print('fail',n,e); continue
    print(n,i['width'],i['height'],m.get('LicenseShortName',{}).get('value'),m.get('DateTimeOriginal',{}).get('value'),re.sub('<[^>]+>','',m.get('ImageDescription',{}).get('value',''))[:120])
