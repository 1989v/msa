"""한빛탑 비례: 사진 석 장(남쪽 정면)에서 카메라와 옆모습을 함께 푼다. 값은 화소, 왼쪽 끝과 오른쪽 끝"""
import numpy as np
from scipy.optimize import least_squares
F=['tip','bA','bB','bC','bD','bE','ring','gtop','s1','s2','s3','foot','win']   # 옆모습의 특징
P={ # 사진: (f 기댓값, f 오차, cx, cy, 특징: (y, xl, xr))
 'c1':(9516,.03,1205,587.,dict(tip=(28,283.3,283.3),bA=(142,265.5,302),bB=(246,254,313.5),bC=(352,241,323.5),bD=(456,229,334),bE=(557,217,346),ring=(650,87,472.5),gtop=(717,190,367),s1=(821,177,377),s2=(935,167,388))),
 'a1':(700,.5,600,337.5,dict(tip=(18,598.7,598.7),bA=(51,591,608),bB=(85,586,614.5),bC=(122,580,621),bD=(163,574.5,627),ring=(238,492.5,712),s1=(338,542.5,664),s2=(402,533,675),foot=(546,518,692))),
 'b1':(500,.5,470,313.5,dict(tip=(108,467.5,467.5),bA=(134,461.5,473.5),bB=(161,457.5,477.5),bC=(191,452,482),bD=(223,447,486.5),ring=(284,386.5,546),s1=(359,422.5,509.5),s2=(406,415.5,517),s3=(455,408,523),foot=(505,402.5,526)))}
K=list(P); n=len(F)
def unpack(p):
    z=dict(zip(F,p[:n])); r=dict(zip(F,p[n:2*n])); c={k:p[2*n+6*i:2*n+6*i+6] for i,k in enumerate(K)}; return z,r,c
def proj(k,c,X):
    f,D,h,pi,ro,x0=c; cx,cy=P[k][2],P[k][3]; X=np.asarray(X,float); x,y,z=X[...,0]-x0,X[...,1]+D,X[...,2]-h   # 카메라는 -y 쪽 D m
    zc=y*np.cos(pi)+z*np.sin(pi); yc=-(z*np.cos(pi)-y*np.sin(pi)); u,v=f*x/zc,f*yc/zc; return np.stack([cx+u*np.cos(ro)-v*np.sin(ro),cy+u*np.sin(ro)+v*np.cos(ro)],-1)
def edge(k,c,R,z):   # 옆모습 접점: 원뿔대의 좌우 접선 자리
    D=c[1]; a=np.arcsin(min(R/D,.9)); return [(s*R*np.cos(a)+0*z,-R*np.sin(a),z) for s in(-1,1)]
def res(p,full=False):
    z,r,c=unpack(p); o=[]; names=[]
    for k in K:
        for f,(y,xl,xr) in P[k][4].items():
            q=proj(k,c[k],edge(k,c[k],abs(r[f]),z[f])); w=(P[k][2]*2)/1200 if k!='c1' else 1.; w=1.
            e=[q[0][0]-xl,q[1][0]-xr,(q[0][1]+q[1][1])/2-y]; o+=[v/ (1. if k!='c1' else 1.5) for v in e]; names.append((k,f,np.round(e,1).tolist()))
        o.append((c[k][0]/P[k][0]-1)/P[k][1]); o.append(c[k][4]/.02)
    o+=[(z['tip']-93)/.01,z['foot']/.01,r['tip']/.01]
    if RING: o.append((r['ring']-15.6)/.25)
    return (np.array(o),names) if full else np.array(o)
if __name__=='__main__':
    for RING in(0,1):
        s=93/1100; z0=dict(tip=93,bA=84,bB=75,bC=67,bD=58,bE=50,ring=42.6,gtop=37,s1=29,s2=19.5,s3=10,foot=0,win=57); r0=dict(tip=0,bA=1.5,bB=2.4,bC=3.3,bD=4.2,bE=5.2,ring=15.6,gtop=7.2,s1=8,s2=9,s3=9.6,foot=10,win=4)
        cam={'c1':[9516,771,3,.03,0,0],'a1':[700,70,3,.3,0,0],'b1':[500,75,3,.2,0,0]}; p0=[z0[f] for f in F]+[r0[f] for f in F]+sum((cam[k] for k in K),[])
        xs=[10]*n+[3]*n+[500,50,3,.1,.01,5]+[100,10,2,.1,.01,2]*2
        s=least_squares(res,p0,x_scale=xs,loss='soft_l1',max_nfev=20000); z,r,c=unpack(s.x); o,names=res(s.x,True); print('RING prior',RING,'cost',round(s.cost,1)); print(' z',{k:round(v,1) for k,v in z.items()}); print(' r',{k:round(abs(v),2) for k,v in r.items()})
        for k in K: print(' ',k,dict(zip(('f','D','h','pitch','roll','x0'),np.round(c[k],3))))
        print('  ',[x for x in names])
