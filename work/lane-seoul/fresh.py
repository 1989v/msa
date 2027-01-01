"""fresh.py <region file> [ids...] : drop the detailed models of one region so that they are baked again"""
import sys,json,os
r=json.load(open(f'regions/{sys.argv[1]}.json')); r=r if isinstance(r,list) else [r]; want=[a.replace('extra-','extra/') for a in sys.argv[2:]]; n=0
for x in r:
    for k in list(x['halls'])+[w['id'] for w in x.get('works',[])]:
        f=f"{os.environ['DIORAMA_WORK']}/near/{k.replace('/','-')}.pkl"
        if (not want or any(w in k for w in want)) and os.path.exists(f): os.remove(f); n+=1
print('dropped',n)
