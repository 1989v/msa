# prev.py maker out az el [tx ty tz dist fov] ... : quick flat-shaded look at a maker; faces seen from behind are drawn magenta
import sys,os; sys.path[:0]=['.']
import numpy as np,cv2,importlib,json
def faces(S):
    R=[]
    def add(m,W=None):
        V=np.concatenate([np.asarray(v) for v in m.v]) if m.v else np.zeros((0,3)); V=V if W is None else V@W[:3,:3].T+W[:3,3]
        for f,mt,r in zip(m.f,m.mat,m.rnd): R.append((V[list(f)],mt,r))
    for k,g in S.m.items(): add(g)
    for k,W in getattr(S,'inst',{}).items():
        for w in W: add(S.lib[k][1],np.asarray(w))
    return R
def draw(R,eye,tgt,fov=45,W=900,Hh=620):
    import re; from parts import MATS
    eye,tgt=np.array(eye,float),np.array(tgt,float); d=tgt-eye; d/=np.linalg.norm(d); r=np.cross(d,(0,0,1)); r/=np.linalg.norm(r); u=np.cross(r,d); k=Hh/2/np.tan(np.radians(fov/2)); im=np.full((Hh,W,3),(235,225,205),np.uint8); zb=np.full((Hh,W),1e9); L=np.array([-.5,-.55,.67])
    for P,mt,rn in R:
        q=P-eye; z=q@d
        if (z<.2).any(): continue
        x=W/2+k*(q@r)/z; y=Hh/2-k*(q@u)/z; n=np.zeros(3)
        for i in range(1,len(P)-1): n+=np.cross(P[i]-P[0],P[i+1]-P[0])
        nn=np.linalg.norm(n)
        if nn<1e-9: continue
        n/=nn; back=(n@(P.mean(0)-eye))>0; x0,x1,y0,y1=int(max(0,x.min())),int(min(W-1,x.max()+1)),int(max(0,y.min())),int(min(Hh-1,y.max()+1))
        if x1<=x0 or y1<=y0: continue
        m=np.zeros((y1-y0+1,x1-x0+1),np.uint8); cv2.fillPoly(m,[np.round(np.c_[x-x0,y-y0]*16).astype(np.int32)],1,cv2.LINE_8,4); yy,xx=np.mgrid[y0:y1+1,x0:x1+1]; ray=d[None,None]+(xx[...,None]-W/2)/k*r+(Hh/2-yy[...,None])/k*u; den=ray@n; t=np.where(abs(den)>1e-9,((P[0]-eye)@n)/np.where(abs(den)>1e-9,den,1),1e9); ok=(m>0)&(t>0)&(t<zb[y0:y1+1,x0:x1+1]-1e-4); c=COL.get(MATS[mt],(170,170,170)); s=.45+.55*max(0,n@L); c=np.array(c[::-1])*s if not back else np.array((255,0,255))
        zb[y0:y1+1,x0:x1+1][ok]=t[ok]; im[y0:y1+1,x0:x1+1][ok]=np.clip(c,0,255)
    return im
import re; _s=open('../../src/pages/place/tour3d/diorama/palette.ts').read(); COL={k:tuple(map(float,v.split(','))) for k,v in re.findall(r'(\w+): \[([^\]]+)\]',_s)}
if __name__=='__main__':
    mod,mk,out=sys.argv[1:4]; m=importlib.import_module(mod); a=json.loads(os.environ.get('ARGS','{}')); f,n,_=getattr(m,mk)(**a); ims=[]
    for j in sys.argv[4:]:
        v=list(map(float,j.split(','))); S=f if j.endswith(',0') else n; ims.append(draw(faces(S),v[:3],v[3:6],v[6] if len(v)>6 else 45))
    print('faces far',len(faces(f)),'near',len(faces(n))); c=2; ims+= [np.zeros_like(ims[0])]*(-len(ims)%c); cv2.imwrite(out,np.vstack([np.hstack(ims[i:i+c]) for i in range(0,len(ims),c)]))
