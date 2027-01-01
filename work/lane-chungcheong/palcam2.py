"""palcam2.py : palcam 에 온실(먼 점)과 문의 축을 미지수로 더해 다시 푼다"""
import palcam as q,numpy as np; from scipy.optimize import least_squares
al=np.radians(-14.9); PG=np.array([-139.9,-257.]); R=np.array([[np.cos(al),-np.sin(al)],[np.sin(al),np.cos(al)]]); L=lambda p:(np.asarray(p,float)-PG)@R   # 전체 좌표에서 정원 좌표로
import glasshouse as G
def petal():
    far=G.iris_petal('S')[0]; P=np.concatenate([np.concatenate([np.asarray(v).reshape(-1,3) for v in (m.v if isinstance(m.v,list) else [m.v])]) for m in far.m.values()]); return P+[208.6,-108.3,0]
ROOF={k:None for k in('NE','NW','S')}
def cloud(w):
    far=G.iris_petal(w)[0]; P=np.concatenate([np.concatenate([np.asarray(v).reshape(-1,3) for v in (m.v if isinstance(m.v,list) else [m.v])]) for m in far.m.values()]); P=P+[208.6,-108.3,0]; return np.c_[L(P[:,:2]),P[:,2]]
CL={w:cloud(w) for w in ROOF}
def unpack(v): return v[:6],v[6],v[7],v[8]
def res(v):
    c,a,xd,s=unpack(v); e=[]
    for X,p in(((14.3,-5,0),(1530,499)),((14.3,-5,2.62),(1530,383)),((14.3,-11,0),(1797,507)),((14.3,-11,2.62),(1797,392)),((12.5,-5.,.1),(1520,505)),((12.5,-11.,.1),(1790,514))): e+=[*(q.proj(c,X)[0]-p)]
    for y,t,b in((a-s,(858,700),(805,945)),(a+s,(108,640),(112,890))): e+=[*(q.proj(c,(xd,y,2.69))[0]-t)*.6,*(q.proj(c,(xd,y,.55))[0]-b)*.6]
    i=q.proj(c,q.RIM); e+=[(i[:,0].min()-950)*2,(i[:,0].max()-1305)*2,(i[:,1].max()-628)*2]
    n=q.proj(c,[(-12.5,y,.1) for y in np.linspace(-9,9,37)]); o=np.argsort(n[:,0]); e+=[(np.interp(u,n[o,0],n[o,1])-w)*2 for u,w in((940,766),(1430,812))]
    r=q.proj(c,CL['S']); t=q.proj(c,CL['NW']); e+=[(r[:,1].min()-108)*1.,(r[:,0].max()-470)*.5 ]; e+=[(s-4.1)*40,(xd+19.9)*25]
    return np.array(e)
if __name__=='__main__':
    b=min((least_squares(res,[x,y,z,yw,-.15,f,2.5,-19.9,4.1],loss='soft_l1',f_scale=12) for x in(-30,-36) for y in(-7,0) for z in(6,8) for yw in(.3,.15) for f in(1700,2100)),key=lambda r:r.cost); c=b.x; print(c.round(3),round(b.cost,1)); print(res(c).round(0)); [print(w,q.proj(c[:6],CL[w]).min(0).round(),q.proj(c[:6],CL[w]).max(0).round()) for w in CL]
    for n,X in dict(gateL=(-20.9,c[6]+1.5,.7),pavL=(10.4,2.5+4.5,3.9),pav=(14.9,2.5,6.5),pineTop=(-1.1,.8,3.4)).items(): print(n,q.proj(c[:6],X).round())
    o=PG+R@c[:2]; t=PG+R@(c[:2]+40*np.cos(c[4])*np.array([np.cos(c[3]),np.sin(c[3])])); print('FOV=%.2f'%(2*np.degrees(np.arctan(506/c[5]))),f'!{o[0]:.2f},{o[1]:.2f},{c[2]+.02:.2f},{t[0]:.2f},{t[1]:.2f},{c[2]+.02+40*np.sin(c[4]):.2f}')
