"""ids.py : names given to two different models. The detailed model is stored under its name alone, so the place baked last would overwrite the other. Run from scripts/diorama; prints CLASH lines"""
import json,glob,os,collections
D=collections.defaultdict(list); H=collections.defaultdict(list)
def walk(f,o):
    if isinstance(o,dict):
        if 'id' in o and 'make' in o: D[o['id']].append((os.path.basename(f),o['make'],json.dumps(o.get('args',{}),sort_keys=True)))
        if isinstance(o.get('halls'),dict):
            rect={x['id']:x.get('rect') for x in o.get('extra',[]) if isinstance(x,dict) and 'id' in x} if isinstance(o.get('extra'),list) else {}
            for k,v in o['halls'].items(): H[k].append((os.path.basename(f),json.dumps([v,rect.get(k)],sort_keys=True)))
        for v in o.values(): walk(f,v)
    elif isinstance(o,list):
        for v in o: walk(f,v)
for f in glob.glob('regions/*.json')+['landmarks.json']+glob.glob('sites/*.json'): walk(f,json.load(open(f)))
# A hall entered by its Korean name is stored under its map number, so only numbered entries can overwrite each other
bad={k:v for k,v in D.items() if len({(m,a) for _,m,a in v})>1}
for k,v in sorted(bad.items()): print('CLASH',k,sorted({(f,m) for f,m,_ in v}))
two={k:v for k,v in H.items() if '/' in k and len({a for _,a in v})>1}
for k,v in sorted(two.items()): print('CLASH hall',k,sorted({f for f,_ in v}))
print('ids',len(D),'clashes',len(bad),'halls',len(H),'clashes',len(two))
