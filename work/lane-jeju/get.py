"""get.py <name> <key=title>... : fetch chosen look-only photos of a listing, 8 s apart"""
import sys,json,time,urllib.request,os
n=sys.argv[1]; A=json.load(open(f"{os.environ['S']}/ref/{n}.json")); os.makedirs(f"{os.environ['S']}/ref/{n}",exist_ok=True)
for t in sys.argv[2:]:
    k,v=t.split('=',1); m=[x for x in A if x.startswith(v)]
    if not m: print('none',v); continue
    try: b=urllib.request.urlopen(urllib.request.Request(A[m[0]]['url'],headers={'User-Agent':'diorama-survey'}),timeout=60).read(); open(f"{os.environ['S']}/ref/{n}/{k}.jpg",'wb').write(b); print(k,m[0],A[m[0]]['lic'],A[m[0]]['page'])
    except Exception as e: print(k,'fail',e)
    time.sleep(8)
