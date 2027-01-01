# quick picture of the clay through the camera of photo 13, beside the photo
import sys,os,time; sys.path[:0]=['.',os.path.dirname(__file__)]; import numpy as np; from bcam import *; import bigbuddha as B; from scipy.ndimage import map_coordinates; from PIL import Image
t=time.time(); cs=B.clay(); print('clay',round(time.time()-t,1)); box=(330,0,950,620); k=1.6; a=Image.open(os.path.dirname(__file__)+'/../ref-sr/w/13.jpg').convert('RGB').crop(box); W,H_=int((box[2]-box[0])*k),int((box[3]-box[1])*k); a=a.resize((W,H_)); OFF=-.12
def view(rayf,W,H_,n0=28.,n1=42.):
    u,v=np.meshgrid(np.arange(W),np.arange(H_)); o,d=rayf(u,v); o=o-np.array([OFF,0,0]); out=np.full((H_,W),1e9); N=np.zeros((H_,W,3))
    for c,pl in zip(cs,(B.BODY,B.FACE)):
        T=np.full((H_,W),n0); alive=np.ones((H_,W),bool); hit=np.zeros((H_,W),bool); hi=np.array(c.d.shape)-1
        for _ in range(140):
            p=(B.flat(o+d*T[...,None],pl)-c.lo)/c.h; ins=((p>=0)&(p<=hi)).all(-1); val=np.where(ins,map_coordinates(c.d,np.moveaxis(np.clip(p,0,hi),-1,0),order=1),.5); val=np.where(val>3,.5,val); hit|=alive&(val<.004); alive&=~hit&(T<n1); T=np.where(alive,T+np.clip(val*.7,.012,.5),T)
            if not alive.any(): break
        p=(B.flat(o+d*T[...,None],pl)-c.lo)/c.h; g=np.stack([map_coordinates(c.d,np.moveaxis(np.clip(p+e,0,hi),-1,0),order=1)-map_coordinates(c.d,np.moveaxis(np.clip(p-e,0,hi),-1,0),order=1) for e in np.eye(3)],-1); g/=np.linalg.norm(g,axis=-1,keepdims=True)+1e-9; m=hit&(T<out); out[m]=T[m]; N[m]=g[m]
    l=np.array([-.35,-.55,.76]); s=np.clip(N@l,0,1)*.75+.25*np.clip(N[...,2]*.5+.5,0,1); I_=np.where(out<1e8,40+190*s,235); return Image.fromarray(np.repeat(I_[...,None],3,2).astype(np.uint8))
L=[a,view(lambda u,v:rays(box[0]+u/k,box[1]+v/k),W,H_)]
def orbit(az,tz=9.5,dist=35.,ez=5.,fov=26,cx0=0):
    e=np.array([dist*np.sin(az),-dist*np.cos(az),ez]); f=np.array([cx0,0,tz])-e; f/=np.linalg.norm(f); r=np.cross(f,[0,0,1]); r/=np.linalg.norm(r); up=np.cross(r,f); t=np.tan(np.radians(fov/2)); return lambda u,v:(e,(lambda q:q/np.linalg.norm(q,axis=-1,keepdims=True))(f+r*((u/W*2-1)*t*W/H_)[...,None]-up*((v/H_*2-1)*t)[...,None]))
if len(sys.argv)>2: L+=[view(orbit(np.radians(-50)),W,H_),view(orbit(np.radians(60)),W,H_)]
if len(sys.argv)>3:
    bx={'face':(210,20,430,310),'body':(140,270,500,610)}[sys.argv[3]]; kk=1240/(bx[2]-bx[0]); W2,H2=1240,int(kk*(bx[3]-bx[1])); L=[L[0].crop([int(q*k) for q in bx]).resize((W2,H2),Image.LANCZOS),view(lambda u,v:rays(box[0]+bx[0]+u/kk,box[1]+bx[1]+v/kk),W2,H2)]
o=Image.new('RGB',(sum(m.size[0] for m in L),L[0].size[1])); x=0
for m in L: o.paste(m,(x,0)); x+=m.size[0]
o.save(sys.argv[1],quality=90); print(o.size,round(time.time()-t,1))
