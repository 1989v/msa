import parts,sys; parts.bracket_textures()
import landmarks as L, time, numpy as np
for n in sys.argv[1:]:
    t=time.time(); F,N,P=L.MAKE[n](); print(n,round(time.time()-t,1),{k:len(m.f) for k,m in F.m.items()},{k:len(m.f) for k,m in N.m.items()},[p[0] for p in P][-6:])
    v=np.concatenate([np.asarray(a,float).reshape(-1,3) for m in N.m.values() for a in m.v]); print(v.min(0).round(2),v.max(0).round(2),'nan',np.isnan(v).any())
