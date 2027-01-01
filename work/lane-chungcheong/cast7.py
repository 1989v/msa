import numpy as np, os, lakeside as L, fitpebble as F, fit3 as G
w=np.load(os.environ['S']+'/fit3.npy'); p=w[:25]; c1,c3,c7=w[25:31],w[31:37],w[38:44]
F.a=np.linspace(-.999,.999,500); n=500; old=np.linspace
np.linspace=lambda a,b,m,**k: old(a,b,720 if m==48 else m,**k); P=F.body(p); np.linspace=old
U=np.tile((F.a+1)/2,720); TH=np.repeat(np.linspace(0,2*np.pi,720,endpoint=False),n); Q=P.reshape(720,n,3); N=np.cross(np.roll(Q,-1,0)-Q,np.gradient(Q,axis=1)).reshape(-1,3); ctr=np.array([*P[:,:2].mean(0),6]); s=np.sign((N*(P-ctr)).sum(1).mean()); N*=s
def hit(pr,c,pts):
    f=((c[:3]-P)*N).sum(1)>0; d3=(P-c[:3])@np.array([np.cos(c[3]),np.sin(c[3]),0]); f&=d3>1; q=pr(c,P[f]); o=[]
    for x in pts: d=np.linalg.norm(q-x,axis=1); i=d.argmin(); o.append((round(float(U[f][i]),3),round(float(P[f][i,2]),1),'F' if np.cos(TH[f][i])>0 else 'B',round(float(d[i]),1)))
    return o
k1=lambda q:np.array(q,float)*.36875+[370,200]; k3=lambda q:(np.array(q,float)-[0,1166])*.175+[440,400]; k7=lambda q:np.array(q,float)*960/1800
print('W arch s11',hit(F.proj,c1,k1([(345,348),(368,385),(372,440),(365,500)]))); print('W arch s13',hit(F.proj,c3,k3([(435,1540),(470,1445),(600,1395),(725,1440),(740,1500),(740,1540)])))
print('SE arch s11',hit(F.proj,c1,k1([(720,585),(780,515),(860,500),(985,572),(1040,665)]))); print('SE arch s13',hit(F.proj,c3,k3([(1045,1515),(1075,1490),(1105,1482),(1140,1490),(1170,1520)])))
print('front s07',hit(G.P7,c7,k7([(165,775),(152,660),(145,570),(172,525),(350,487),(560,430),(780,393),(845,410),(905,512),(915,690),(930,880)])))
print('NW arch s07',hit(G.P7,c7,k7([(1435,895),(1440,690),(1447,552),(1555,475),(1740,600)])))
print('dark s07',hit(G.P7,c7,k7([(920,510),(1030,490),(1155,465),(1340,485),(1435,550),(1030,688),(1280,687)])))
print('dark s11',hit(F.proj,c1,k1([(1070,445),(1170,425),(1270,415),(1370,405),(1000,572),(1165,575),(1290,560),(1460,550)])))
# near walk heights again with this camera
B=L.smooth(L.BEHIND,1.); E=B+L.left(np.c_[B,0*B[:,0]])[:,:2]*.75; s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(E,axis=0),axis=1))]; k=s>45; zs=np.linspace(-1,7,321); e=E[k]; f=np.linspace(0,len(e)-1,len(e)*4); ss=np.interp(f,np.arange(len(e)),s[k]); e=np.c_[np.interp(f,np.arange(len(e)),e[:,0]),np.interp(f,np.arange(len(e)),e[:,1])]; g=np.concatenate([np.c_[e,np.full(len(e),z)] for z in zs]); q=F.proj(c1,g)
for x in [(60,615),(150,612),(280,612),(350,640),(440,668),(600,668),(740,668),(850,700),(1000,757),(1150,815),(1300,875),(1420,925)]: i=np.linalg.norm(q-k1([x])[0],axis=1).argmin(); print((round(float(np.tile(ss,321)[i]),1),round(float(np.repeat(zs,len(e))[i]),2)),end=' ')
print()
