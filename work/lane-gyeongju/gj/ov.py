import numpy as np, cv2, os, sys
sys.path.insert(0,os.environ['S']+'/gj'); import cam4 as C, fitdome as F
q=np.load(os.environ['S']+'/gj/dome.npy'); A=np.array([0,q[6]]); P=(30.,q[7],q[8],q[9])
def arc(phi):
    th=np.linspace(0,np.pi/2,60); S=F.surf(phi[:,None],th[None],A,*P); d=np.linalg.norm(np.diff(S,axis=1),axis=2); return th,np.c_[np.zeros(len(phi)),np.cumsum(d,1)]
PH=np.linspace(0,2*np.pi,721); TH,AR=arc(PH)
def lift(uv):
    r=np.hypot(*uv.T); ph=np.arctan2(uv[:,1],uv[:,0])%(2*np.pi); i=np.clip((ph/(2*np.pi)*720).round().astype(int),0,720); th=np.array([np.interp(a,AR[k],TH,right=9.) for a,k in zip(r,i)]); ok=th<=np.pi/2+1e-6; return F.surf(ph,np.minimum(th,np.pi/2),A,*P),ok
def mesh(e):
    n=int(75/e)+2; I=np.array([(i,j) for i in range(-n,n+1) for j in range(-n,n+1)]); uv=np.c_[I[:,0]+.5*I[:,1],I[:,1]*3**.5/2]*e; X,ok=lift(uv); idx={tuple(k):a for a,k in enumerate(I)}; E=[]; T=[]
    for a,(i,j) in enumerate(I):
        b,c,d=idx.get((i+1,j)),idx.get((i,j+1)),idx.get((i-1,j+1))
        for k in(b,c,d):
            if k is not None and ok[a] and ok[k]: E.append((a,k))
        if b is not None and c is not None and ok[a]&ok[b]&ok[c]: T.append((a,b,c))
        if c is not None and d is not None and ok[a]&ok[c]&ok[d]: T.append((a,c,d))
    return X,E,T
if __name__=='__main__':
    im=cv2.imread('off/p04.img'); im=cv2.resize(im,None,fx=5.2,fy=5.2,interpolation=cv2.INTER_CUBIC); cam=q[:6]; F3=np.array([np.cos(cam[4])*np.cos(cam[3]),np.cos(cam[4])*np.sin(cam[3]),np.sin(cam[4])]); O=[im[300:1200,400:2400]]
    for e in(1.56,2.1):
        X,E,T=mesh(e); print(e,len(T)); o=im.copy(); s,_=C.proj(cam,X); s=(s*2).round().astype(int); cen=np.array([0,5,0.])
        for a,b in E:
            m=(X[a]+X[b])/2; nn=(m-cen)/np.array([29,45,30])**2
            if (cam[:3]-m)@nn>0: cv2.line(o,tuple(int(v) for v in s[a]),tuple(int(v) for v in s[b]),(0,0,255),1,cv2.LINE_AA)
        O.append(o[300:1200,400:2400])
    cv2.imwrite('ov.jpg',np.vstack(O))
