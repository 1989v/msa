import json,os,sys,pickle,zlib,numpy as np
D=pickle.load(open(f"{os.environ['DIORAMA_WORK']}/{sys.argv[1]}/site.pkl",'rb')); sys.path.insert(0,os.getcwd()); import pack
out=[]
def go(n,L,T=None):
    p=L['p']; B=pack.Pack(); lo=np.floor(p.min(0)*100)/100; k=B.scale(float((p.max(0)-lo).max())); w,ix=B.weld(B.verts(L,lo,k)); out.append((len(zlib.compress(w.tobytes()))+len(zlib.compress(ix.astype('<u4').tobytes())),n,len(w),len(ix),0 if T is None else len(T)))
for n,L in D['o']['mesh'].items(): go(n,L)
for n,T in D['o']['inst'].items(): out.append((len(T)*14,n+'*',0,0,len(T)))
for nd in D['nodes']:
    for n,L in nd['far']['mesh'].items(): go(nd['id']+'/'+n,L)
for r in sorted(out,reverse=True)[:14]: print(r)
