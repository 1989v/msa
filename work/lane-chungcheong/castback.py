import numpy as np, os, lakeside as L, fitpebble as F
v=np.load(os.environ['S']+'/fitpebble.npy'); p=v[:25]; c1,c3=v[25:31],v[31:37]
F.a=np.linspace(-.999,.999,500); th=48
src=F.body
def grid(p):
    import numpy as np
    G=[]; 
    # denser ring
    old=np.linspace
    def ls(a,b,n,**k): return old(a,b,720 if n==48 else n,**k)
    np.linspace=ls
    try: P=F.body(p)
    finally: np.linspace=old
    return P
P=grid(p); n=len(F.a); U=np.tile((F.a+1)/2,720); TH=np.repeat(np.linspace(0,2*np.pi,720,endpoint=False),n)
Q=P.reshape(720,n,3); N=np.cross(np.roll(Q,-1,0)-Q,np.gradient(Q,axis=1)).reshape(-1,3); ctr=np.array([*P[:,:2].mean(0),6]); N*=np.sign((N*(P-ctr)).sum(1)).mean()/abs(np.sign((N*(P-ctr)).sum(1)).mean())
def hit(c,pts):
    f=((c[:3]-P)*N).sum(1)>0; q=F.proj(c,P[f]); o=[]
    for x in pts: d=np.linalg.norm(q-x,axis=1); i=d.argmin(); o.append((round(float(U[f][i]),3),round(float(P[f][i,2]),1),'F' if np.cos(TH[f][i])>0 else 'B',round(float(d[i]),1)))
    return o
k1=lambda q:np.array(q,float)*.36875+[370,200]; k3=lambda q:(np.array(q,float)-[0,1166])*.175+[440,400]
print('s11 left arch right edge',hit(c1,k1([(345,348),(368,385),(372,440),(365,500),(360,560)])))
print('s11 SE arch',hit(c1,k1([(720,585),(780,515),(860,500),(985,572),(1040,665)])))
print('s11 dark line',hit(c1,k1([(1070,445),(1170,425),(1270,415),(1370,405),(1460,420),(1540,435),(1000,572),(1165,575),(1290,560),(1460,550)])))
print('s13 W arch',hit(c3,k3([(435,1540),(470,1445),(600,1395),(725,1440),(740,1500),(740,1540)])))
print('s13 SE arch',hit(c3,k3([(1045,1515),(1075,1490),(1105,1482),(1140,1490),(1170,1520)])))
print('s13 bottom of glass',hit(c3,k3([(1235,1530),(1290,1500)])))
TL=L.smooth(L.BEHIND,1.); nn=L.left(np.c_[TL,0*TL[:,0]])[:,:2]; E=TL+nn*.75; s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(E,axis=0),axis=1))]; print('edge length',s[-1].round(1))
def sheet(c,pts,lab):
    zs=np.linspace(-1,7,161); G=np.concatenate([np.c_[E,np.full(len(E),z)] for z in zs]); q=F.proj(c,G); SS=np.tile(s,161); ZZ=np.repeat(zs,len(E)); d_=np.linalg.norm(G-c[:3],axis=1); o=[]
    for x in pts: d=np.linalg.norm(q-x,axis=1); j=np.flatnonzero(d<max(1.5,d.min()+.3)); i=j[d_[j].argmin()]; o.append((round(float(SS[i]),1),round(float(ZZ[i]),2)))
    print(lab,o)
sheet(c1,k1([(60,615),(150,612),(280,612),(350,640),(440,668),(600,668),(740,668),(850,700),(1000,757),(1150,815),(1300,875),(1420,925)]),'s11 top of boards')
sheet(c3,k3([(180,1562),(300,1565),(500,1562),(700,1555),(760,1548),(830,1560),(1000,1552),(1110,1548),(1200,1565),(1350,1590),(1500,1615)]),'s13 top of boards')
print('--- s11 on the near side only')
k=s>45
def near(c,pts):
    zs=np.linspace(-1,7,321); e=E[k]; f=np.linspace(0,len(e)-1,len(e)*4); e=np.c_[np.interp(f,np.arange(len(e)),e[:,0]),np.interp(f,np.arange(len(e)),e[:,1])]; ss=np.interp(f,np.arange(k.sum()),s[k]); G=np.concatenate([np.c_[e,np.full(len(e),z)] for z in zs]); q=F.proj(c,G); o=[]
    for x in pts: i=np.linalg.norm(q-x,axis=1).argmin(); o.append((round(float(np.tile(ss,321)[i]),1),round(float(np.repeat(zs,len(e))[i]),2)))
    return o
T=[(60,615),(150,612),(280,612),(350,640),(440,668),(600,668),(740,668),(850,700),(1000,757),(1150,815),(1300,875),(1420,925)]
for x,r in zip(T,near(c1,k1(T))): print(x,r)
print('skirt',near(c1,k1([(42,870),(300,890),(600,900),(900,905),(1200,930),(1500,975)])))
tl=L.terrace_line(); print('terrace line start/end in s', s[8], s[-8], 'pebble LEN',L.LEN,'x',[tuple(E[int(i)].round(1)) for i in (50,60,70,80,88,92)])
