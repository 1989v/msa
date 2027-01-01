import json,os,sys,time,urllib.request
d=json.load(open(os.environ['S']+'/ref-sc/list.json')); k=list(d); UA={'User-Agent':'diorama-survey'}
for a in sys.argv[1:]:
    i=int(a); p=f"{os.environ['S']}/ref-sc/b/{i:02d}.jpg"
    if os.path.exists(p): continue
    u=d[k[i]]['thumb'].split('?')[0].replace('/960px-','/1920px-')
    try: open(p,'wb').write(urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=60).read()); print(i,os.path.getsize(p),flush=True)
    except Exception as e: print(i,'fail',e,flush=True)
    time.sleep(8)
