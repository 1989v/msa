import sys,os,json,numpy as np; import tilemuseum as Q; from look import *
which=sys.argv[1]; a=json.loads(sys.argv[2]) if len(sys.argv)>2 else {}; views=json.loads(sys.argv[3]); S=os.environ['S']; F,N,_=Q.MAKE[which](**a)
c=lambda K:(lambda m:([m.merge(q) for q in K.m.values()],[m.merge(K.lib[n][1],w) for n,q in K.inst.items() for w in np.concatenate(q)],m)[-1])(Q.M()); cnt=lambda K:({k:sum(len(f)-2 for f in q.f) for k,q in K.m.items()},{k:(sum(len(f)-2 for f in q[1].f),len(np.concatenate(K.inst[k]))) for k,q in K.lib.items()})
print(cnt(F)); N and print(cnt(N)); L=Look(c(N if N and len(sys.argv)<5 else F),ground=-1.); sun=(.45,-.7,.6)
strip([L.shot(a,b,f,(1250,850),sun,ao=8) for a,b,f in views],S+'/ck.jpg')
