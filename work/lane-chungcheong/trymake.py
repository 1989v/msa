import json,sys,importlib,numpy as np,time
d=json.load(open('regions/gwangjang.json')); names=sys.argv[1:]
import gwangjang as G, cityroads as C, seomun as Q
for w in d['works']:
    if w['id'] in names or w['id'].replace('gwj-','') in names:
        f=G.MAKE.get(w['make']) or C.MAKE.get(w["make"]) or Q.MAKE.get(w["make"]); t=time.time(); o=f(**w['args']); r=[]
        for S in o[:2]:
            if S is None: r.append(None); continue
            n=sum(len(x) for m in S.m.values() for x in [m.f]); k={a:(len(b[1].f),sum(len(v) for v in S.inst.get(a,[]))) for a,b in S.lib.items()}; r.append((n,sum(a for a,_ in k.values()),sum(a*b for a,b in k.values())))
        print(w['id'],w['make'],r,round(time.time()-t,1))
