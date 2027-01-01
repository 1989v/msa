"""python bring.py <lane>=<site>,<site> … : copy the models of accepted places from the lanes' bake folders into the main one"""
import sys,os,pickle,shutil,collections
B=os.path.expanduser('~/.cache/msa-diorama'); W=f'{B}/work'; seen=collections.defaultdict(list)
for a in sys.argv[1:]:
    lane,s=a.split('='); L=f'{B}/work-{lane}'; t0=float(open(f'{B}/lane-{lane}/started').read())
    for i in s.split(','):
        for n in {n['id'] for n in pickle.load(open(f'{L}/{i}/site.pkl','rb'))['nodes']}:
            p=f'{L}/near/{n}.pkl'
            if os.path.exists(p) and os.path.getmtime(p)>t0: seen[n].append((lane,p))
# a lane numbers its new materials from 184 on: its own list is read from its parts.py and turned into the numbers of the merged list
import re,numpy as np
mats=lambda f:[x for g in re.findall(r"^MATS(?:\+)?=\[(.*?)\]",open(f).read(),re.S|re.M) for x in re.findall(r"'(\w+)'",g)]
H=os.path.expanduser('~/IdeaProjects/msa-diorama'); main=mats(f'{H}/portal-fe/scripts/diorama/parts.py')
def copy(lane,p,q):
    m=mats(f'{H}-{lane}/portal-fe/scripts/diorama/parts.py'); t=np.array([main.index(x) if x in main else -9 for x in m])
    if (t[t>=0]==np.arange(len(t))[t>=0]).all() and (t>=0).all(): shutil.copy2(p,q); return 0
    d=pickle.load(open(p,'rb')); c=0
    def walk(o):
        nonlocal c
        if isinstance(o,dict):
            for k,v in o.items():
                if k=='m' and isinstance(v,np.ndarray): c+=int((t[v]!=v).any()); o[k]=t[v].astype(v.dtype); assert (o[k]>=0).all(),(lane,p,'has a material the merged list does not know')
                else: walk(v)
        elif isinstance(o,(list,tuple)): [walk(x) for x in o]
    walk(d); pickle.dump(d,open(q,'wb')); return int(c>0)
moved=0
new=old=0
# a model baked before its lane took a new list of materials still carries the old numbers
late=[(lane,n) for n,l in seen.items() for lane,p in [max(l,key=lambda x:os.path.getmtime(x[1]))] if os.path.getmtime(p)<os.path.getmtime(f'{H}-{lane}/portal-fe/scripts/diorama/parts.py')]
if late: sys.exit(f'baked before the lane changed its list of materials, bake again first: {late}')
for n,l in seen.items():
    lanes={x for x,_ in l}
    if len(lanes)>1: print('in more than one lane',n,sorted(lanes))
    lane,p=max(l,key=lambda x:os.path.getmtime(x[1])); new+=not os.path.exists(f'{W}/near/{n}.pkl'); old+=os.path.exists(f'{W}/near/{n}.pkl'); moved+=copy(lane,p,f'{W}/near/{n}.pkl')
print('halls',len(seen),'new',new,'replaced',old,'renumbered',moved)
