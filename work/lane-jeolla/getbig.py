"""python -I getbig.py <list.json> <folder> <width> <index>… : fetch chosen files at a larger width, seven seconds apart"""
import json,sys,urllib.request,time,os,urllib.error,re
L=list(json.load(open(sys.argv[1])).items()); o=sys.argv[2]; w=int(sys.argv[3])
for i in map(int,sys.argv[4:]):
    p=f'{o}/{i:02d}.jpg'; m=L[i][1]
    if os.path.exists(p): continue
    u=m['url'] if m['w']<=w else re.sub(r'/\d+px-',f'/{w}px-',m['thumb'])
    for k in range(4):
        try: b=urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'diorama-survey/1.0'}),timeout=60).read(); open(p,'wb').write(b); break
        except urllib.error.HTTPError as e: print(i,e.code); time.sleep(25*(k+1))
    time.sleep(7)
