"""look-only: search Wikimedia Commons for file names, or fetch named files at 1280 px: find.py list <words> | find.py get <folder> <name>..."""
import sys,json,time,urllib.request,urllib.parse
H={'User-Agent':'diorama-survey'}; api='https://commons.wikimedia.org/w/api.php?'
def ask(**k): return json.load(urllib.request.urlopen(urllib.request.Request(api+urllib.parse.urlencode(dict(format='json',action='query',**k)),headers=H),timeout=40))
if sys.argv[1]=='list':
    for q in sys.argv[2:]:
        d=ask(generator='search',gsrsearch=q,gsrnamespace=6,gsrlimit=50,prop='imageinfo',iiprop='size|extmetadata'); time.sleep(8)
        for p in sorted(d.get('query',{}).get('pages',{}).values(),key=lambda p:p['index']): i=p['imageinfo'][0]; m=i['extmetadata']; print(p['title'][5:],i['width'],i['height'],m.get('DateTimeOriginal',{}).get('value','')[:10],m.get('GPSLatitude',{}).get('value',''),m.get('GPSLongitude',{}).get('value',''))
        print('--',q)
else:
    out=sys.argv[2]
    for n,t in enumerate(sys.argv[3:]):
        d=ask(titles='File:'+t,prop='imageinfo',iiprop='url',iiurlwidth=1280); time.sleep(8); p=next(iter(d['query']['pages'].values()))
        if 'imageinfo' not in p: print('missing',t); continue
        try: b=urllib.request.urlopen(urllib.request.Request(p['imageinfo'][0]['thumburl'],headers=H),timeout=60).read(); open(f'{out}/c{n:02d}.img','wb').write(b); print(f'c{n:02d}',t,len(b))
        except Exception as e: print('fail',t,e)
        time.sleep(8)
