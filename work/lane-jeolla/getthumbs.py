"""python -I getthumbs.py <list.json> <folder> <index>… : fetch the thumbnails of chosen files, seven seconds apart"""
import json,sys,urllib.request,time,os,urllib.error
L=list(json.load(open(sys.argv[1])).items()); o=sys.argv[2]
for i in map(int,sys.argv[3:]):
    p=f'{o}/{i:02d}.jpg'
    if os.path.exists(p): continue
    for k in range(5):
        try: b=urllib.request.urlopen(urllib.request.Request(L[i][1]['thumb'],headers={'User-Agent':'diorama-survey/1.0'}),timeout=60).read(); open(p,'wb').write(b); break
        except urllib.error.HTTPError as e: time.sleep(25*(k+1))
    time.sleep(7)
print(len(os.listdir(o)))
