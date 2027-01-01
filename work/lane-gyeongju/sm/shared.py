# which of the market's shared makers now give other shapes than before the market was rebuilt
import sys,os,importlib.util,numpy as np
sys.path.insert(0,'.')
import seomun as new, landmarks
def load(f):
    s=importlib.util.spec_from_file_location('seomun_old',f); m=importlib.util.module_from_spec(s); s.loader.exec_module(m); return m
old=load(os.environ['S']+'/sm/seomun.b6.py'); import parts
def sig(m): 
    out=[]
    for k in ('v','f','m','r','rnd','mat'):
        if hasattr(m,k): out.append(repr(getattr(m,k)))
    np.set_printoptions(threshold=10**9); return hash(''.join(out)),sum(len(v) for v in m.v)
for k in 'cbsfpjt':
    for v in range(4):
        for fine in(0,1):
            a,b=sig(old.stall(k,v,fine)),sig(new.stall(k,v,fine))
            if a!=b: print('stall',k,v,fine,a[1],b[1])
I4=np.eye(4)
for nm,call in {'front':lambda Q,g,f:Q.front(g,I4,21.,3.2,f,np.random.default_rng(3)),'front0':lambda Q,g,f:Q.front(g,I4,21.,3.,f,np.random.default_rng(3),awn=0,signs=False,unit=4.),'word':lambda Q,g,f:Q.word(g,I4,'시장',0,1,.5,'postred'),'gable':lambda Q,g,f:None}.items():
    for f in(0,1):
        a,b=parts.M(),parts.M(); call(old,a,f); call(new,b,f); print(nm,f,'same' if sig(a)==sig(b) else ('DIFFERENT',sig(a)[1],sig(b)[1]))
