"""camera of ref/sj/lib/b.jpg (south-east corner) and the outline of the library's lake front. Building frame: X long axis (south end negative), -Y the lake side, z from the ground"""
import numpy as np
from scipy.optimize import least_squares
W2,CX,CY=59.4/2,480.,323.5
top=np.array([(392.5,27),(480,118),(585,230),(652,286),(690,312),(715,331),(765,360),(795,371),(840,378),(865,375),(893,364.5)])
bot=np.array([(259,194),(440,344),(480,370),(540,415),(600,450),(640,470),(690,487.5),(740,497.5),(790,500.7),(830,500.7),(865,495),(890,485)])
SWb=(18,374.5); ver=[((366,90),(355,257)),((470,190),(467,342)),((312,352),(309,480)),((380,335),(376,424)),((597,448),(597,530)),((760,370),(762,485))]
def rot(y,p,r):
    f=np.array([np.cos(p)*np.sin(y),np.cos(p)*np.cos(y),np.sin(p)]); s=np.array([np.cos(y),-np.sin(y),0]); u=np.cross(s,f); return np.cos(r)*s+np.sin(r)*u,np.cos(r)*u-np.sin(r)*s,f
def proj(P,c): s,u,f=rot(*c[3:6]); d=np.atleast_2d(P)-c[:3]; z=np.maximum(d@f,.5); return np.c_[CX+c[6]*(d@s)/z,CY-c[6]*(d@u)/z]
def curve(t,x0,x1,z0,z1,m,zm,p): return None
def zc(X,xs,xn,zs,zn,x0,z0,p): return z0+np.where(X<x0,(zs-z0)*(np.abs(X-x0)/(x0-xs))**p,(zn-z0)*(np.abs(X-x0)/(xn-x0))**p)
def seg(q,Q):
    a,b=Q[:-1],Q[1:]; d=b-a; t=np.clip(((q[:,None]-a)*d).sum(-1)/np.maximum((d*d).sum(-1),1e-9),0,1); e=q[:,None]-(a+d*t[...,None]); k=np.linalg.norm(e,axis=-1).argmin(1); return e[np.arange(len(q)),k]
def front(v):
    As,An,hAs,hAn,tx,tz,tp,Bs,Bn,hBs,hBn,bx,bz,bp=v; X=np.linspace(-As,An,60); Y=np.linspace(-Bs,Bn,60)
    return np.c_[X,0*X-W2,zc(X,-As,An,hAs,hAn,tx,tz,tp)],np.c_[Y,0*Y-W2,zc(Y,-Bs,Bn,hBs,hBn,bx,bz,bp)]
def res(v,full=False):
    c,s=v[:7],v[7:]; T,B=front(s); pt,pb=proj(T,c),proj(B,c); o=[]
    o+=[(pt[0]-top[0])*1.5,(pt[-1]-top[-1])*1.5,(pb[0]-bot[0])*1.5,(proj((-s[7],W2,s[9]),c)[0]-SWb)*1.]; o+=list(seg(top[1:-1],pt))+list(seg(bot[1:],pb))
    for a,b in ver:   # uprights point at the zenith
        s_,u_,f_=rot(*c[3:6]); vz=np.array([c[6]*s_[2],-c[6]*u_[2]]); k=f_[2]; a,b=np.array(a,float),np.array(b,float); n=b-a; n/=np.linalg.norm(n); z=vz-k*(a-[CX,CY]); z/=np.linalg.norm(z); o.append(np.array([n[0]*z[1]-n[1]*z[0]])*40)
    o.append([(s[0]-41)*.8,(s[1]-41)*.8,(s[5]-17)*.3,(s[12]-1.)*1.,(s[6]-2)*2,(s[13]-2)*2,(c[2]-2.2)*1.5,(s[7]-47)*.25,(s[8]-46)*.25,s[4]*.1,s[11]*.1]); return np.concatenate([np.ravel(x) for x in o])
if __name__=='__main__':
    best=None
    for x,y in((-65,-60),(-70,-45),(-55,-75),(-80,-60)):
        for f in(620,800):
            v0=np.array([x,y,2.,np.arctan2(-20-x,-20-y),.3,0,f,41,41,29,27,0,17,2,47,46,11,9,0,1,2.]); r=least_squares(res,v0,loss='soft_l1',f_scale=2,x_scale=np.maximum(np.abs(v0),.3),max_nfev=600)
            if best is None or r.cost<best.cost: best=r
            print(round(r.cost,1),r.x[:7].round(2),r.x[7:].round(2))
    np.save(__import__('os').environ['S']+'/fitlib.npy',best.x); e=res(best.x); print('best',best.cost,np.abs(e).max().round(1))
