import json,sys,time,os,urllib.request as U
D=sys.argv[1]; d=list(json.load(open(D+'/deep.json')).items()); os.makedirs(D+'/deep',exist_ok=True)
for i in map(int,sys.argv[2:]):
    f=f'{D}/deep/{i:03d}.jpg'
    if os.path.exists(f): continue
    u=d[i][1]['thumb']
    for t in range(4):
        try: b=U.urlopen(U.Request(u,headers={'User-Agent':'diorama-survey/1.0'}),timeout=40).read(); open(f,'wb').write(b); print(i,len(b),flush=True); break
        except Exception as e: print(i,e,flush=True); time.sleep(20*(t+1))
    time.sleep(7)
