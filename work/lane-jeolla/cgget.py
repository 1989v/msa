import json,subprocess,time,os,sys
L=json.load(open('cg/list.json')); K=list(L)
ids=[0,2,3,5,6,7,8,12,13,15,16,17,18,41,42,43,45,47,49,64,66,68,70,72,77,81,97,99,104,106,113,114,150,151,152,158,160,185,186,191,194,196,202,279,281,284,286,288,302,304,306]
for i in ids:
    o=f'ref-cg/cm/{i:03d}.jpg'
    if os.path.exists(o) and os.path.getsize(o)>20000: continue
    u=L[K[i]]['thumb'].split('?')[0]
    for t in range(3):
        r=subprocess.run(['curl','-sS','-A','diorama-survey/1.0 (look-only reference)','-o',o,'-w','%{http_code}',u],capture_output=True,text=True).stdout
        if r=='200': break
        time.sleep(40)
    print(i,r,os.path.getsize(o),flush=True); time.sleep(7)
