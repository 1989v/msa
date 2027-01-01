import parts; parts.bracket_textures()
import landmarks as L, time, numpy as np
A=dict(whitehall=dict(ring=[(-16,-16),(16,-16),(16,16),(-16,16)]),carpark=dict(rows=[[0,0,0,30,0,0,5,2.5,.7,'car',1],[0,20,0,30,20,0,12,4.3,.8,'coach',1]],solar=[[0,40,0,40,40,0,10]]))
for n in('bunker131','tourcentre','cablestation','whitehall','kiosk_','carpark'):
    t=time.time(); F,N,P=L.MAKE[n](**A.get(n,{})); v=np.concatenate([np.asarray(a,float).reshape(-1,3) for m in N.m.values() for a in m.v]); print(n,round(time.time()-t,1),{k:len(m.f) for k,m in F.m.items()},{k:len(m.f) for k,m in N.m.items()},{k:len(q) for k,q in N.inst.items()},v.min(0).round(1),v.max(0).round(1),np.isnan(v).any())
