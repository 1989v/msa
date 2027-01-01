import numpy as np, os, cv2, sys, lakeside as L, fitpebble as F
from scipy.optimize import least_squares
from scipy.spatial import ConvexHull
S=os.environ['S']; X='/private/tmp/claude-501/s/530539955265/scratchpad'; k=960/1800
s7=np.array([(110,565),(120,470),(145,418),(195,380),(252,338),(1100,113),(1200,112),(1305,113),(1405,165),(1490,205),(1575,262),(1615,300),(1745,455)],float)*k
b7=np.array([(165,775),(355,775),(930,880),(1060,888),(1180,893),(1310,897),(1435,898)],float)*k
def P7(c,P): return F.proj(c,P,960,540)
def ring0(p):
    """outline of the body on the deck"""
    q=F.body(p).reshape(48,len(F.a),3); o=[]
    for col in np.swapaxes(q,0,1):
        z=col[:,2]; s=np.flatnonzero((z[:-1]<0)!=(z[1:]<0)); 
        for i in s: t=z[i]/(z[i]-z[i+1]); o.append(col[i]+(col[i+1]-col[i])*t)
    o=np.array(o); return o
def r7(c,p):
    P=F.body(p); P=P[P[:,2]>=0]; f=P[:,:2]-c[:2]; ok=f@np.array([np.cos(c[3]),np.sin(c[3])])>1.; q=P7(c,P[ok]); h=q[ConvexHull(q).vertices]; o=[F.dist(h,s7)/2]
    R=ring0(p); f=(R[:,:2]-c[:2])@np.array([np.cos(c[3]),np.sin(c[3])])>1.; q=P7(c,R[f]); o.append(np.array([np.linalg.norm(q-x,axis=1).min() for x in b7])/5); o.append([(c[2]-1.65)/.15]); o.append([(270+np.tan(c[4])*c[5]-690*k)/4]); return np.concatenate(o)
def total(w): return np.r_[F.res(w[:38]),r7(w[38:44],w[:25])]
if __name__=='__main__':
    v=np.load(S+'/fitpebble.npy'); best=None
    for x,y in((-6,38),(0,32),(-12,42),(4,36),(-14,36)):
        for yaw in(-100,-75,-55):
            c=[x,y,1.65,np.radians(yaw),.1,800]
            try: r=least_squares(lambda c:r7(c,v[:25]),c,x_scale=[5,5,.3,.3,.05,150],max_nfev=40,bounds=([-60,0,1.2,-4,-.3,350],[60,90,2.3,1,.4,2000]),loss='soft_l1')
            except Exception as e: continue
            if best is None or r.cost<best.cost: best=r; print(x,y,yaw,round(r.cost,1),r.x.round(2))
    lo=np.r_[np.full(6,2.5),np.full(6,4),1.9,1.9,-3,-3,3,3,5.5,5.5,np.full(5,-3),[-np.inf,-np.inf,1.,-9,-1,600],[-np.inf,-np.inf,-1.2,-9,-1,600],3.5,[-60,0,1.2,-4,-.3,350]]; hi=np.r_[np.full(6,13),np.full(6,13),5,5,3,3,8,8,20,20,np.full(5,3),[np.inf,np.inf,8,9,1,3000],[np.inf,np.inf,3.5,9,1,3000],6,[60,90,2.3,1,.4,2000]]
    w0=np.clip(np.r_[v,best.x],lo+1e-6,hi-1e-6); r=least_squares(total,w0,x_scale=np.r_[np.ones(12),.5,.5,1,1,1,1,2,2,np.ones(5),[8,8,2,.1,.05,150],[15,15,2,.1,.05,150],.5,[5,5,.3,.3,.05,150]],max_nfev=80,bounds=(lo,hi)); w=r.x; np.save(S+'/fit3.npy',w)
    for n,a_,b_ in(('tall',0,6),('half',6,12),('expo',12,14),('ends',14,16),('zc',16,18),('low',18,20),('shift',20,25),('c11',25,31),('c13',31,37),('terrace',37,38),('c7',38,44)): print(n,w[a_:b_].round(3))
    f=total(w); print('mean px s11',(f[:20]*1.5).mean().round(2),'s13',(f[20:37]*.8).mean().round(2)); q=r7(w[38:44],w[:25]); print('s07',(q[:13]*2).round(1),(q[13:20]*5).round(1))
    a=cv2.imread(S+'/ref/sj/cm/s07.jpg'); a=cv2.resize(a,None,fx=1.875,fy=1.875); P=F.body(w[:25]); P=P[P[:,2]>=0]; h=P7(w[38:44],P); h=h[ConvexHull(h).vertices]; cv2.polylines(a,[(h*1.875).astype(np.int32)],True,(0,0,255),2); R=P7(w[38:44],ring0(w[:25])); [cv2.circle(a,tuple(int(t*1.875) for t in q),3,(0,255,0),-1) for q in R]
    G=F.body(w[:25]).reshape(48,len(F.a),3)
    for j in range(0,len(F.a),6): 
        q=P7(w[38:44],G[:,j]); m=G[:,j,2]>0; [cv2.line(a,tuple((q[i]*1.875).astype(int)),tuple((q[(i+1)%48]*1.875).astype(int)),(0,200,255),1) for i in range(48) if m[i] and m[(i+1)%48]]
    cv2.imwrite(X+'/fit7.jpg',a)
