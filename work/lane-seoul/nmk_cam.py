# cameras of the museum photographs; frame: x along the front wall to the east from its corner with the terrace, y into the building, z from the upper plaza
import numpy as np
from scipy.optimize import least_squares
O_=np.array([12.23,283.65]); t=np.arctan2(266.42-283.65,271.63-12.23); X_=np.array([np.cos(t),np.sin(t)]); Y_=np.array([-np.sin(t),np.cos(t)])
loc=lambda p:np.array([(np.array(p[:2],float)-O_)@X_,(np.array(p[:2],float)-O_)@Y_]); glob=lambda q:O_+X_*q[0]+Y_*q[1]
PAV=loc((34.2,151.1)); TWR=loc((804.6,3334.))
U=dict(xL=-16.,xa=18.,xb=76.,xw0=92.,xw1=101.,hw=17.,xg0=140.,xg1=145.,hg=19.,xf0=176.,xf1=214.,xs0=208.,xs1=222.,hs=11.,xd0=238.,xd1=248.,hd=14.,xR=255.,H=27.,ho=19.,hf=8.,zt=450.,zb=213.,th=3.,xj=14.,wb=12.)
K=list(U)
def pts(u): return dict(L=(u['xL'],0,u['H']),Lb=(u['xL'],u['th'],u['H']),J=(u['xj'],0,u['H']),at=(u['xa'],0,u['ho']),a0=(u['xa'],0,0),bt=(u['xb'],0,u['ho']),b0=(u['xb'],0,0),w0=(u['xw0'],0,u['hw']),w1=(u['xw1'],0,u['hw']),g0=(u['xg0'],0,u['hg']),g1=(u['xg1'],0,u['hg']),
  f0=(u['xf0'],0,u['H']),f1=(u['xf1'],0,u['H']),s0=(u['xs0'],0,u['hs']),s1=(u['xs1'],0,u['hs']),d0=(u['xd0'],0,u['hd']),d1=(u['xd1'],0,u['hd']),d10=(u['xd1'],0,0),R=(u['xR'],0,u['H']),R0=(u['xR'],0,0),fin=(*PAV,u['hf']),T=(*TWR,u['zt']),Tb=(*TWR,u['zb']))
W=dict(c=(1920,1280),f=(1920,1440),i=(1920,1078),d=(1920,1078),n=(1920,1278),b=(1920,1211),g=(1920,1078),k=(1920,1280),p=(1920,1080))
OB=dict(
 c=dict(bt=(797,424),b0=(788,957),w0=(1010,622),w1=(1147,657),g0=(1460,627),f0=(1619,651),f1=(1723,699),s0=(1747,817),s1=(1781,823),d0=(1805,829),R=(1809,738)),
 f=dict(at=(215,746),a0=(118,1232),bt=(1609,474),b0=(1784,1285)),
 i=dict(bt=(1378,435),b0=(1444,951),w0=(1622,596),w1=(1783,611),T=(627,745),Tb=(627,827)),
 d=dict(L=(490,592),at=(700,641),bt=(1084,648),w0=(1172,691),w1=(1240,692),g0=(1482,643),g1=(1513,643),f0=(1717,622),fin=(1117,672)),
 n=dict(L=(36,197),J=(508,212),at=(552,314),bt=(1443,329),w0=(1628,425),w1=(1804,426),Tb=(968,540)),
 b=dict(L=(523,473),J=(695,484),at=(710,522),bt=(1017,542),w0=(1081,577),w1=(1127,578),g0=(1295,549),g1=(1314,549),fin=(1532,493),Tb=(827,608)),
 g=dict(L=(943,344),J=(1421,157),at=(1495,292),a0=(1519,930)),
 k=dict(L=(337,525),Lb=(326,535),at=(763,689),bt=(1257,760),f0=(1722,787),f1=(1826,807)),
 p=dict(d0=(706,530),d1=(858,442),s0=(445,665),s1=(550,617),g0=(243,694),g1=(258,693),f0=(333,590),f1=(452,457)))
VX=dict(d=dict(T=951),n=dict(T=968)) # bearing only
LN=dict(c=[('H',(55,0))],f=[('H',(0,686)),('H',(1920,210))],i=[('H',(0,17)),('H',(1405,310)),('ho',(0,218))],p=[('xR',(907,100)),('xR',(893,400))],k=[('xL',(312,730))],g=[('xL',(931,520))]) # points on the top edge or on the upright edges
def proj(c,P,wh):
    P=np.atleast_2d(np.array(P,float)); d=P-np.array(c[:3]); s,k=np.sin(c[3]),np.cos(c[3]); f=np.exp(c[6]); r=d[:,0]*k-d[:,1]*s; fw=d[:,0]*s+d[:,1]*k; sp,cp=np.sin(c[4]),np.cos(c[4]); z=fw*cp+d[:,2]*sp; u=-fw*sp+d[:,2]*cp
    z=np.maximum(z,.1); x,y=f*r/z,-f*u/z; a=c[5]; return np.stack([wh[0]/2+x*np.cos(a)-y*np.sin(a),wh[1]/2+x*np.sin(a)+y*np.cos(a)],1)
def ray(c,px,wh):
    x,y=px[0]-wh[0]/2,px[1]-wh[1]/2; a=-c[5]; x,y=x*np.cos(a)-y*np.sin(a),x*np.sin(a)+y*np.cos(a); f=np.exp(c[6]); s,k=np.sin(c[3]),np.cos(c[3]); sp,cp=np.sin(c[4]),np.cos(c[4]); r,u,z=x/f,-y/f,1.; fw=z*cp-u*sp; return np.array([r*k+fw*s,-r*s+fw*k,z*sp+u*cp])
def onwall(c,px,wh): d=ray(c,px,wh); q=-c[1]/d[1]; return c[0]+d[0]*q,c[2]+d[2]*q
m=lambda p:[*loc(p)]
C0=dict(c=[*m((52,235)),1.6,.8,.15,0,np.log(1350)],f=[*m((85,235)),1.6,-.35,.25,0,np.log(1000)],i=[*m((45,232)),1.6,.35,.15,0,np.log(1250)],d=[*m((20,108)),-5,.25,.05,0,np.log(1300)],n=[*m((0,115)),-5,.24,.05,0,np.log(2200)],b=[*m((-5,108)),-5,.3,.05,0,np.log(1500)],g=[*m((60,235)),1.6,-.6,.15,0,np.log(1250)],k=[*m((-35,200)),-4,.5,.1,0,np.log(1500)],p=[*m((300,245)),0,-.9,.3,0,np.log(1500)])
N=list(C0); nk=len(K)
def un(v): return dict(zip(K,v)),{n:v[nk+7*i:nk+7*i+7] for i,n in enumerate(N)}
def res(v,sig=3.):
    u,C=un(v); q=pts(u); out=[]
    for n in N:
        c=C[n]; k=list(OB[n]); out.append((proj(c,[q[a] for a in k],W[n])-np.array([OB[n][a] for a in k])).ravel()/sig)
        for a,x in VX.get(n,{}).items(): out.append([(proj(c,[q[a]],W[n])[0,0]-x)/sig])
        for a,px in LN.get(n,[]):
            x,z=onwall(c,px,W[n]); D=np.hypot(x-c[0],c[1]); g=np.exp(c[6])/max(D,1)
            out.append([((z if a in('H','ho') else x)-u[a])*min(g,60)/sig])
        out.append([c[5]/.02])
    for n in 'cfig': out.append([(C[n][2]-1.6)/.15])
    for n in 'bn': out.append([(C[n][2]+3)/.5])
    for n,f in(('d',1),('i',1),('g',1)): out.append([(C[n][6]-np.log(1290))/.05])
    out.append([(u['th']-3)/3,(u['zt']-450)/15,(u['zt']-u['zb']-236.7)/3,(u['hf']-3)/10]); return np.concatenate(out)
if __name__=='__main__':
    import sys; rng=np.random.default_rng(1); best=None
    for it in range(int(sys.argv[1]) if len(sys.argv)>1 else 12):
        u0=dict(U); cc={n:list(C0[n]) for n in N}
        if it==0 and len(sys.argv)>1: u0,cc=un(np.load('~/.cache/msa-diorama/lane-seoul/nmk_cam.npy')); cc={n:list(a) for n,a in cc.items()}
        if it:
            for n in N: cc[n][0]+=rng.normal()*12; cc[n][1]+=rng.normal()*10; cc[n][3]+=rng.normal()*.12
        v=np.r_[list(u0.values()),*[cc[n] for n in N]]
        try: s=least_squares(res,v,loss='soft_l1',x_scale='jac',max_nfev=400)
        except Exception as e: continue
        if best is None or s.cost<best.cost-.01: best=s; print(it,round(s.cost,2),flush=True)
    v=best.x; u,C=un(v); print({k:round(float(a),2) for k,a in u.items()}); q=pts(u)
    for n in N:
        k=list(OB[n]); d=proj(C[n],[q[a] for a in k],W[n])-np.array([OB[n][a] for a in k]); print(n,np.round(C[n][:6],3),'map',glob(C[n][:2]).round(1),'f',round(float(np.exp(C[n][6])))); print('   ',{a:tuple(np.round(b).astype(int).tolist()) for a,b in zip(k,d)})
    np.save('~/.cache/msa-diorama/lane-seoul/nmk_cam.npy',v)
