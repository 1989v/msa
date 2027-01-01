import numpy as np, cv2, os, sys, lakeside as L
from scipy.optimize import least_squares
from scipy.spatial import ConvexHull
from scipy.interpolate import CubicSpline
S=os.environ['S']; X_='/private/tmp/claude-501/s/530539955265/scratchpad'
s11=np.array([(150,278),(190,225),(230,190),(285,163),(335,148),(390,133),(445,121),(510,105),(575,90),(648,77),(708,69),(772,68),(832,72),(895,105),(942,147),(955,200),(968,275),(960,330),(940,400),(905,480)],float)*.59+[370,200]
s13=np.array([(140,240),(165,205),(195,170),(230,135),(270,118),(330,107),(400,95),(475,88),(560,83),(640,80),(700,85),(750,97),(785,115),(803,145),(810,175),(805,205),(795,235)],float)*.28+[440,400]
a=np.linspace(-.995,.995,60); 
T0=np.array([4.9,5.5,5.7,7.6,7.4]); H0=np.array([8.0,9.4,10.,9.0,7.8]); K=[0,.25,.5,.75,1]; KT=[0,.2,.45,.75,1]
NK=np.array([0,.2,.4,.6,.8,1.]); NP=27
P0=np.r_[np.interp(NK,KT,T0),np.interp(NK,K,H0),2.5,2.5,0,0,5.4,5.4,9.6,9.6,0,0,0,0,0]
def body(p):
    """surface points: tall(6) half(6) expo(2) ends(2) widest level(2) depth below it(2) sideways shift of the spine(5)"""
    tl,hf,ex,en,zc,lo,sh=p[:6],p[6:12],p[12:14],p[14:16],p[16:18],p[18:20],p[20:25]
    th=np.linspace(0,2*np.pi,48,endpoint=False); X,TH=np.meshgrid(a,th); r=np.sqrt(1-X*X); Y,Z=r*np.cos(TH),r*np.sin(TH); X,Y,Z=X.ravel(),Y.ravel(),Z.ravel(); u=(X+1)/2
    e=ex[0]+(ex[1]-ex[0])*u; k=(1-np.abs(X)**e)**(1/e)/np.sqrt(1-X*X); s=-en[0]+u*(L.LEN+en[0]+en[1]); c=np.clip(s,0,L.LEN); q=L._C(c); d=L._C(c,1); d/=np.linalg.norm(d,axis=1)[:,None]; n=np.c_[-d[:,1],d[:,0]]; q=q+d*(s-c)[:,None]+n*CubicSpline(np.linspace(0,1,5),sh)(u)[:,None]
    z0=zc[0]+(zc[1]-zc[0])*u; l=lo[0]+(lo[1]-lo[0])*u
    return np.c_[q+n*(Y*k*CubicSpline(NK,hf)(u))[:,None],z0+Z*k*np.where(Z>0,CubicSpline(NK,tl)(u),l)]
def proj(c,P,W=960,Ht=640):
    """camera: x,y,z,yaw,pitch,focal"""
    C=c[:3]; y,t=c[3],c[4]; f=np.array([np.cos(y)*np.cos(t),np.sin(y)*np.cos(t),np.sin(t)]); r=np.array([np.sin(y),-np.cos(y),0]); u=np.cross(r,f); d=P-C; z=np.maximum(d@f,.5); return np.c_[W/2+d@r/z*c[5],Ht/2-d@u/z*c[5]]
def hull(c,p,cut):
    P=body(p); P=P[P[:,2]>=cut]; q=proj(c,P); return q[ConvexHull(q).vertices]
def dist(q,pts):
    b=np.roll(q,-1,0); best=np.full(len(pts),1e9)
    for A,B in zip(q,b): d=B-A; t=np.clip(((pts-A)@d)/(d@d+1e-9),0,1); best=np.minimum(best,np.linalg.norm(pts-A-t[:,None]*d,axis=1))
    return best
D=np.c_[L.smooth(L.BEHIND,1.),np.zeros(len(L.smooth(L.BEHIND,1.)))]; TL=L.terrace_line(); TL=TL[np.isclose(TL[:,2],L.T_)]
W=lambda x,y,z=0:np.array([[x-L.GC[0],y-L.GC[1],z]])
def res(v,full=False):
    p=v[:25]; c1,c3=v[25:31],v[31:37]; TH_=v[37]; TLz=TL*[1,1,TH_/L.T_]; o=[dist(hull(c1,p,0.),s11)/1.5,dist(hull(c3,p,TH_),s13)/.8]
    e=proj(c1,D); i=e[:,0].argmin(); o.append((e[i]-np.array([42,870])*.36875-[370,200])/3); e=proj(c1,TLz); i=e[:,0].argmin(); o.append((e[i]-np.array([45,612])*.36875-[370,200])/3)
    o.append([(proj(c1,W(-152.3,-64.8))[0,0]-103)/6,(proj(c1,W(-122,11.5))[0,0]-345)/6])
    for (x,y),t in(((-96,193),26),((34,193),242),((88,120),346)): o.append([(proj(c3,W(x,y))[0,0]-t)/10])
    e=proj(c3,TLz); o.append([(e[:,0].min()-(162*.175+440))/2]); i=e[:,0].argmin(); o.append([(e[i,1]-(1558-1166)*.175-400)/2]); e=proj(c3,D); i=e[:,0].argmin(); o.append([(e[i,1]-(1705-1166)*.175-400)/2])
    o.append((p[:6]-P0[:6])/4); o.append(np.diff(p[:6],2)/1.); o.append((p[6:12]-P0[6:12])/1.); o.append(np.diff(p[6:12],2)/1.5); o.append((p[12:14]-2.5)/.7); o.append(p[14:16]/1.); o.append((p[16:18]-5.4)/1.); o.append((p[18:20]-9.6)/3); o.append(p[20:25]/1.); o.append([(TH_-4.4)/.5])
    return np.concatenate([np.ravel(x) for x in o])
if __name__=='__main__':
    best=None; lo=np.r_[np.full(6,2.5),np.full(6,4),1.9,1.9,-3,-3,3,3,5.5,5.5,np.full(5,-3),[-np.inf,-np.inf,1.,-9,-1,600],[-np.inf,-np.inf,-1.2,-9,-1,600],3.5]; hi=np.r_[np.full(6,13),np.full(6,13),5,5,3,3,8,8,20,20,np.full(5,3),[np.inf,np.inf,8,9,1,3000],[np.inf,np.inf,3.5,9,1,3000],6]
    for cx,cy in((38,-52),(30,-45),(46,-60)):
        v0=np.r_[P0[:25],[cx,cy,2.,2.43,.125,1300],[-3,-209,0,1.65,.15,1133],4.5]; r=least_squares(res,v0,x_scale=np.r_[np.ones(12),.5,.5,1,1,1,1,2,2,np.ones(5),[8,8,2,.1,.05,150],[15,15,2,.1,.05,150],.5],max_nfev=80,bounds=(lo,hi)); print(round(r.cost,2)); best=r if best is None or r.cost<best.cost else best
    v=best.x
    for n,a_,b_ in(('tall',0,6),('half',6,12),('expo',12,14),('ends',14,16),('zc',16,18),('low',18,20),('shift',20,25),('c11',25,31),('c13',31,37),('terrace',37,38)): print(n,v[a_:b_].round(3))
    np.save(S+'/fitpebble.npy',v); f=res(v); print('mean px s11',(f[:20]*1.5).mean().round(2),'s13',(f[20:37]*.8).mean().round(2),'rest',f[37:50].round(2))
