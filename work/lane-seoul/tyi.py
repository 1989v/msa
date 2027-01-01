import sys,os,time; import square as Q; from look import *
t=time.time(); F,N,_=Q.yi_(); print({k:sum(len(f)-2 for f in m.f) for k,m in N.m.items()},{k:sum(len(f)-2 for f in m.f) for k,m in F.m.items()},time.time()-t); sun=(-.55,-.7,.6)
m=Q.M()
for n,q in N.m.items(): m.merge(q)
for n,q in N.inst.items(): [m.merge(N.lib[n],w) for w in np.concatenate(q)]
L=Look(m); S=os.environ['S']
strip([L.shot((-1,-44,1.7),(0,0,8.2),25,(900,1000),sun),L.shot((-9,-17,1.7),(0,-2,4.6),40,(900,1000),sun),L.shot((-14,20,3),(0,0,8),40,(700,1000),(.3,.7,.7))],S+'/ck.jpg')
if len(sys.argv)>1: strip([L.shot((-4,-11,4.4),(0,-3,3.8),24,(1000,800),sun),L.shot((0,-14,6),(0,-2,7.3),25,(700,800),sun),L.shot((14,-4,5),(1.8,0,5.2),32,(800,800),(.6,-.4,.6))],S+'/ck2.jpg')
