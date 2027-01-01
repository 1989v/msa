import sys,time; sys.path.insert(0,'.')
import importlib
m=importlib.import_module(sys.argv[1]); t=time.time(); a,b,p=getattr(m,sys.argv[2])(); print(round(time.time()-t,1),len(p),'parts')
for n,S in(('far',a),('near',b)):
    if S is None: continue
    print(n,{k:len(m.f) for k,m in S.m.items()},{k:(len(v[1].f),len(S.inst[k])) for k,v in S.lib.items() if k in S.inst})
