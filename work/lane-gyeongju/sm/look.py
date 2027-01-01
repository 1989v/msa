# look.py <out> : the cars, drawn flat shaded with a depth buffer
import sys; sys.path.insert(0,'.'); import numpy as np, cv2
import seomun as s; from kit import M; from parts import MATS
C={'autopaint':(.85,.86,.88),'bayglass':(.10,.14,.2),'blackmetal':(.08,.08,.09),'jetgrey':(.13,.13,.14),'zincsteel':(.6,.62,.64),'postred':(.75,.1,.1),'sheetgrey':(.55,.55,.56),'cleanwhite':(.97,.97,.95)}
def draw(m,eye,tgt,W=640,H=420,fov=30):
    V=np.concatenate(m.v); eye,tgt=np.array(eye,float),np.array(tgt,float); f=tgt-eye; f/=np.linalg.norm(f); r=np.cross(f,[0,0,1]); r/=np.linalg.norm(r); u=np.cross(r,f); q=V-eye; z=q@f; k=W/2/np.tan(np.radians(fov/2)); X=np.c_[W/2+k*(q@r)/z,H/2-k*(q@u)/z]
    img=np.full((H,W,3),.62); zb=np.full((H,W),1e9); l=np.array([.35,-.6,.72]); l/=np.linalg.norm(l); yy,xx=np.mgrid[0:H,0:W]
    for i,F in enumerate(m.f):
        P=V[F]; n=np.zeros(3)
        for a in range(1,len(F)-1): n+=np.cross(P[a]-P[0],P[a+1]-P[0])
        n/=np.linalg.norm(n)+1e-12
        if n@(eye-P[0])<=0: continue
        col=np.clip(np.array(C.get(MATS[m.mat[i]],(.7,.55,.3)))*(.42+.58*max(0,n@l)),0,1)
        for a in range(1,len(F)-1):
            t=X[[F[0],F[a],F[a+1]]]; w=z[[F[0],F[a],F[a+1]]]; x0,y0=np.maximum(np.floor(t.min(0)).astype(int),0); x1,y1=np.minimum(np.ceil(t.max(0)).astype(int)+1,(W,H))
            if x1<=x0 or y1<=y0: continue
            d=(t[1,0]-t[0,0])*(t[2,1]-t[0,1])-(t[2,0]-t[0,0])*(t[1,1]-t[0,1])
            if abs(d)<1e-9: continue
            gx,gy=xx[y0:y1,x0:x1]+.5,yy[y0:y1,x0:x1]+.5; b=((gx-t[0,0])*(t[2,1]-t[0,1])-(t[2,0]-t[0,0])*(gy-t[0,1]))/d; c=((t[1,0]-t[0,0])*(gy-t[0,1])-(gx-t[0,0])*(t[1,1]-t[0,1]))/d; o=(b>=0)&(c>=0)&(b+c<=1); dz=1/((1-b-c)/w[0]+b/w[1]+c/w[2]); o&=dz<zb[y0:y1,x0:x1]; zb[y0:y1,x0:x1][o]=dz[o]; img[y0:y1,x0:x1][o]=col
    return img
R=[]
for kd in 'cst':
    m=M(); s.autobody(m,kd,0); V=np.concatenate(m.v); print(kd,sum(len(f)-2 for f in m.f),'triangles',V.min(0).round(2),V.max(0).round(2)); R.append(np.hstack([draw(m,e,(0,0,.75)) for e in((7,-7.5,3.2),(-8.5,-6,2.6),(.1,-10.5,1.5))]))
cv2.imwrite(sys.argv[1],(np.vstack(R)[:,:,::-1]*255).astype(np.uint8))
