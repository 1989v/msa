"""commons_get.py outdir width title [title ...] : reduced copies of Wikimedia photographs, looked at only"""
import sys,json,time,re,urllib.parse,urllib.request
U={'User-Agent':'diorama-survey'}; out,w=sys.argv[1],int(sys.argv[2])
for t in sys.argv[3:]:
    k=dict(action='query',titles='File:'+t,prop='imageinfo',iiprop='url|size|extmetadata',iiurlwidth=w,format='json',formatversion=2)
    j=json.load(urllib.request.urlopen(urllib.request.Request('https://commons.wikimedia.org/w/api.php?'+urllib.parse.urlencode(k),headers=U),timeout=40)); i=j['query']['pages'][0].get('imageinfo')
    if not i: print('none',t); continue
    i=i[0]; u=i.get('thumburl') or i['url']; n=re.sub(r'[^0-9A-Za-z가-힣]+','_',t)[:50]; time.sleep(3)
    try: b=urllib.request.urlopen(urllib.request.Request(u,headers=U),timeout=90).read(); open(f'{out}/w_{n}.jpg','wb').write(b); print(n,len(b),i['extmetadata'].get('LicenseShortName',{}).get('value'),i['extmetadata'].get('Artist',{}).get('value','')[:60])
    except Exception as e: print(n,'failed',e)
    time.sleep(7)
