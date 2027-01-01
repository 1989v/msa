import landmarks as L,time,sys
for n in sys.argv[1:]:
    t=time.time(); r=L.MAKE[n](); print(n,[ (sum(len(f) for g in S.m.values() for f in g.f), sum(len(v) for v in S.inst.values()), int(sum(len(v)*sum(len(f) for f in S.lib[k][1].f) for k,v in S.inst.items()))) if S else None for S in r[:2]],round(time.time()-t,1))
