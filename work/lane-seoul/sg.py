import time,sys,json; sys.path.insert(0,'.'); import parts as P; P.bracket_textures(); import landmarks as L, numpy as np
for l in json.load(open('landmarks.json')):
    if not l['id'].startswith(sys.argv[1]): continue
    t=time.time(); F,N,P_=L.MAKE[l['make']](**l['args'])
    for S in(F,N):
        if S: print(l['id'],{k:len(m.f) for k,m in S.m.items() if m.v},{k:sum(len(np.atleast_3d(a)) for a in v) for k,v in S.inst.items() if k in('bricks','comma','stud')},'top',round(max(np.concatenate(m.v)[:,2].max() for m in S.m.values() if m.v),2))
    print(round(time.time()-t,1),[p[0] for p in P_])
