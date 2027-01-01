import sys,numpy as np,importlib; m=importlib.import_module(sys.argv[1])
for a in sys.argv[2:]:
    r=m.MAKE[a]() ; n_=('far','near')
    for S,q in zip(r[:2],n_):
        if S is None: continue
        t=0; lo=[];hi=[]
        for g in (list(S.g_.values()) if hasattr(S,'g_') else [x for x in vars(S).values() if isinstance(x,dict)][0].values()):
            if not hasattr(g,'f'): continue
            t+=sum(len(f)-2 for f in g.f); v=np.concatenate([np.atleast_2d(x) for x in g.v]) if len(g.v) else np.zeros((1,3)); lo.append(v.min(0)); hi.append(v.max(0)); assert np.isfinite(v).all(),(a,q)
        print(a,q,'tris',t,np.min(lo,0).round(2),np.max(hi,0).round(2),'shared',{k:len(v) for k,v in S.inst.items()} if hasattr(S,'inst') else '')
