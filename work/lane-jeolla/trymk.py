import sys,json,time,numpy as np; import parts; parts.bracket_textures(); import importlib
m=importlib.import_module(sys.argv[1])
for n in sys.argv[2:]:
    n,_,a=n.partition('='); t=time.time(); F,N,P=m.MAKE[n](**(json.loads(a) if a else {}))
    for tag,S in(('far',F),('near',N)):
        if S is None: continue
        v=[np.asarray(q,float).reshape(-1,3) for k in S.m.values() for q in k.v]; v=np.concatenate(v) if v else np.zeros((1,3)); print(n,tag,'faces',{k:len(k_.f) for k,k_ in S.m.items()},'inst',{k:len(q) for k,q in S.inst.items()},v.min(0).round(2),v.max(0).round(2),'nan',bool(np.isnan(v).any()),round(time.time()-t,1),'s')
