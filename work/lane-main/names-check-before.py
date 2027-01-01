import json,os,pickle,numpy as np
S,W=os.environ['S'],os.environ['DIORAMA_WORK']; N=json.load(open(S+'/names-before.json')); R=set(json.load(open(S+'/atrisk.json'))); C={}; bad=[]; n=0; gone=0
def baked(i):
    if i not in C:
        f=f'{W}/near/{i}.pkl'
        if not os.path.exists(f): C[i]=None
        else: D=pickle.load(open(f,'rb')); C[i]={D['mats'][int(u)] for g in('mesh','lib') for k,L in D[g].items() for u in np.unique(np.asarray(L['m']).astype(int))}
    return C[i]
for s,H in N.items():
    for i,a in H.items():
        b=baked(i)
        if b is None: gone+=1; continue
        n+=1
        if not set(a)<=b: bad.append((s,i,sorted(set(a)-b)[:4]))
print('building views compared',n,'in',len(N),'places; no baked source',gone,'; with a material it was not baked with',len(bad)); [print(*x) for x in bad[:20]]
