import sys,os,time; import square as Q; from look import *
t=time.time(); m=Q.M(); mat='warmbronze'; S=os.environ['S']
if len(sys.argv)>1 and sys.argv[1]=='full':
    F,N,_=Q.MAKE['kingstand'](); m=Q.M(); [m.merge(q) for q in N.m.values()]; [m.merge(N.lib[n][1],w) for n,q in N.inst.items() for w in np.concatenate(q)]; dz=Q.KZ
else: m.merge(Q.cast(Q.king(.024),mat,64000)); m.merge(Q.cast(Q.crowned(),mat,14000)); m.merge(Q.cast(Q.openhand(),mat,5000)); dz=0
print(time.time()-t,sum(len(f)-2 for f in m.f)); L=Look(m,None); sun=(-.5,-.75,.65); up=lambda p:(p[0],p[1],p[2]+dz)
ph=Image.open(S+'/ref/gw/k5.jpg').convert('RGB').crop((306,170,664,585)).resize((1000,1159),3)
a=L.shot(up((0,-45,-2)),up((0,0,3.25)),2*np.degrees(np.arctan(3.242/45.2)),(1000,1159),sun)
ph2=Image.open(S+'/ref/gw/mh/2014122-04.jpg').convert('RGB').crop((478,150,908,640)).resize((1017,1159),3)
strip([ph,a,ph2,L.shot(up((-19,-28,-2)),up((.1,-.4,3.2)),10.6,(1017,1159),sun)],S+'/ck.jpg')
strip([L.shot(up((-3,-16,5)),up((-.2,0,5.1)),7.5,(900,1000),sun),L.shot(up((8,-14,5)),up((.6,-.6,3.6)),16,(1000,1000),sun),L.shot(up((-10,-12,5)),up((-.6,-.4,3.6)),16,(1000,1000),sun)],S+'/ck2.jpg')
if len(sys.argv)>1 and sys.argv[1]=='full':
    from kit import M as _M
    tot=lambda q:sum(len(f)-2 for f in q.f); print({k:tot(q) for k,q in N.m.items()},{k:tot(q[1]) for k,q in N.lib.items()})
