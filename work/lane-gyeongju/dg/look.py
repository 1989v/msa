"""quick look at makers: painter's algorithm, flat colours. usage: look.py out.jpg maker az el dist tx ty tz [near]"""
import sys,re,numpy as np,cv2; sys.path.insert(0,'.'); import landmarks as L, json; from parts import MATS, UVM; UVM.update(json.load(open("uvm.json")))
txt=open('../../src/pages/place/tour3d/diorama/palette.ts').read(); COL={k:eval(v) for k,v in re.findall(r"(\w+): (\[\d+, \d+, \d+\])",txt)}
def tris(S):
    P=[];C=[]
    def add(m,Ts=None):
        V=np.concatenate(m.v)
        for Tm in (Ts if Ts is not None else [None]):
            W=V if Tm is None else V@Tm[:3,:3].T+Tm[:3,3]
            for f,mt,r in zip(m.f,m.mat,m.rnd):
                for j in range(1,len(f)-1): P.append(W[[f[0],f[j],f[j+1]]]); C.append(np.array(COL.get(MATS[mt],[150,150,150]))*(.86+.28*r))
    for m in S.m.values():
        if m.v: add(m)
    for n,Ts in S.inst.items():
        if n in S.lib: add(S.lib[n][1],np.concatenate(Ts))
    return np.array(P),np.array(C)
def fine(P,C,L=2.5):
    """splits large triangles, so that painting from back to front comes out right"""
    out=[];oc=[]
    for _ in range(9):
        e=np.stack([np.linalg.norm(P[:,(k+1)%3]-P[:,k],axis=1) for k in range(3)],1); big=e.max(1)>L; out.append(P[~big]); oc.append(C[~big]); P,C,e=P[big],C[big],e[big]
        if not len(P): break
        k=e.argmax(1); i=np.arange(len(P)); a,b,c=P[i,k],P[i,(k+1)%3],P[i,(k+2)%3]; m=(a+b)/2; P=np.concatenate([np.stack([a,m,c],1),np.stack([m,b,c],1)]); C=np.concatenate([C,C])
    return np.concatenate(out+[P]),np.concatenate(oc+[C])
def shot(P,C,az,el,dist,at,w=900,h=640,f=1100):
    a,e=np.radians(az),np.radians(el); n=np.array([np.sin(a)*np.cos(e),-np.cos(a)*np.cos(e),np.sin(e)]); eye=np.array(at)+n*dist; fw=-n; rt=np.cross(fw,(0,0,1)); rt/=np.linalg.norm(rt); up=np.cross(rt,fw); d=P-eye; z=d@fw; u=w/2+f*(d@rt)/z; v=h/2-f*(d@up)/z; nr=np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]); nr/=np.maximum(np.linalg.norm(nr,axis=1),1e-9)[:,None]; keep=z.min(1)>.2; nr*=np.where((nr*(eye-P[:,0])).sum(1)>0,1,-1)[:,None]; sun=np.array([-.45,-.6,.66]); lit=.50+.55*np.clip(nr@sun,0,1); im=np.full((h,w,3),(236,222,206),np.uint8)
    for i in np.argsort(-z.mean(1)):
        if keep[i]: cv2.fillConvexPoly(im,np.int32(np.c_[u[i],v[i]]*16),tuple(float(x) for x in np.clip(C[i]*lit[i],0,255)[::-1]),cv2.LINE_AA,4)
    return im
if __name__=='__main__':
    out=sys.argv[1]; J=[j.split(',') for j in sys.argv[2:]]; I_=[]
    for j in J:
        F,N,_=L.MAKE[j[0]](); S=N if len(j)>7 and N is not None else F; P,C=tris(S); I_.append(shot(P,C,*map(float,j[1:4]),[float(x) for x in j[4:7]]))
    k=2 if len(I_)>1 else 1; I_+=[np.zeros_like(I_[0])]*(-len(I_)%k); cv2.imwrite(out,np.vstack([np.hstack(I_[i:i+k]) for i in range(0,len(I_),k)]))
