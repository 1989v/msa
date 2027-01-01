# fast look at a generator without the site: ray.py out.jpg module maker ex,ey,ez tx,ty,tz fov [w h]   (sheet grid from uv for the skin)
import sys; sys.path.insert(0,'.')
import importlib,numpy as np,trimesh
from trimesh.ray.ray_pyembree import RayMeshIntersector
from PIL import Image
from parts import I
out,mod,mk=sys.argv[1:4]; views=[v for v in sys.argv[4:] if ':' in v]; w,h=960,600
A,B,_=getattr(importlib.import_module(mod),mk)(); Sc=A if 'far' in sys.argv else B; G=[]
def every():
    for m in Sc.m.values(): yield m,np.eye(4)
    for name,Q in Sc.inst.items():
        for q in np.concatenate(Q): yield Sc.lib[name][1],q
for m,W4 in every():
    V=np.concatenate(m.v)@W4[:3,:3].T+W4[:3,3]
    for f,u,mt in zip(m.f,m.uv,m.mat):
        for k in range(1,len(f)-1): G.append((V[[f[0],f[k],f[k+1]]],np.asarray(u)[[0,k,k+1]],mt))
T=np.array([a for a,_,_ in G]); U=np.array([b for _,b,_ in G]); K=np.array([c for _,_,c in G]); print(len(T),'triangles')
mesh=trimesh.Trimesh(T.reshape(-1,3),np.arange(len(T)*3).reshape(-1,3),process=False); R=RayMeshIntersector(mesh)
n=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]); ar=np.linalg.norm(n,axis=1); from scipy.spatial import cKDTree
key=np.round(T.reshape(-1,3)*200).astype(np.int64); _,inv=np.unique(np.c_[key,np.repeat(K,3)],axis=0,return_inverse=True); inv=inv.ravel(); acc=np.zeros((inv.max()+1,3)); np.add.at(acc,inv,np.repeat(n,3,0)); acc/=np.maximum(np.linalg.norm(acc,axis=1),1e-9)[:,None]; N=acc[inv].reshape(-1,3,3); fn=n/np.maximum(ar,1e-9)[:,None]
COL={I['silverpanel']:(.68,.69,.7),I['slatealu']:(.42,.43,.46),I['silverskin']:(.82,.83,.85),I['quiltpanel']:(.78,.8,.83),I['slitlamp']:(.5,.3,.15),I['milkglass']:(.6,.7,.67),I['lampglass']:(.6,.55,.4),I['honeyroof']:(.7,.58,.48),I['stormglass']:(.2,.33,.45),I['coatedglass']:(.18,.24,.26),I['slabmosaic']:(.7,.68,.68),I['pearlglass']:(.45,.55,.62),I['finslot']:(.55,.57,.58),I['cleanwhite']:(.85,.86,.85),I['stonewhite']:(.9,.9,.88),I['zincwhite']:(.84,.85,.85),I['postdark']:(.2,.2,.2),I['alupanel']:(.62,.64,.67),I['lawn']:(.35,.45,.2),I['duskglass']:(.12,.16,.2),I['duskglass']:(.12,.16,.2),I['water']:(.25,.38,.4),I['wetsand']:(.62,.42,.3),I['resingravel']:(.75,.6,.5),I['paleslab']:(.62,.61,.58),I['slabmosaic']:(.5,.5,.52),I['goldsand']:(.7,.55,.35),I['pavecast']:(.55,.55,.55),I['parkblock']:(.5,.5,.52),I['seongdol']:(.66,.58,.46),I['courtpave']:(.6,.58,.55),I['cleanwhite']:(.9,.9,.9)}; col=np.array([COL.get(k,(.66,.64,.6)) for k in K]); sun=np.array([-.5,-.55,.67]); sun/=np.linalg.norm(sun); ims=[]
for v in views:
    e,t,fov=v.split(':'); e=np.array([float(x) for x in e.split(',')]); t=np.array([float(x) for x in t.split(',')]); f=t-e; f/=np.linalg.norm(f); r=np.cross(f,(0,0,1)); r/=np.linalg.norm(r); u=np.cross(r,f); k=np.tan(np.radians(float(fov))/2)
    X,Y=np.meshgrid((np.arange(w)+.5)/w*2-1,1-(np.arange(h)+.5)/h*2); D=(f+X[...,None]*k*w/h*r+Y[...,None]*k*u).reshape(-1,3); D/=np.linalg.norm(D,axis=1)[:,None]; O=np.repeat(e[None],len(D),0)
    loc,ri,ti=R.intersects_location(O,D,multiple_hits=False); im=np.zeros((w*h,3))+(.75,.82,.9); a=T[ti]; v0,v1=a[:,1]-a[:,0],a[:,2]-a[:,0]; q=loc-a[:,0]; d00,d01,d11=(v0*v0).sum(1),(v0*v1).sum(1),(v1*v1).sum(1); d20,d21=(q*v0).sum(1),(q*v1).sum(1); de=np.maximum(d00*d11-d01*d01,1e-12); b1=(d11*d20-d01*d21)/de; b2=(d00*d21-d01*d20)/de; W=np.c_[1-b1-b2,b1,b2]
    nn=(N[ti]*W[...,None]).sum(1); nn/=np.maximum(np.linalg.norm(nn,axis=1),1e-9)[:,None]; uv=(U[ti]*W[...,None]).sum(1); back=(fn[ti]*D[ri]).sum(1)>0; c=col[ti].copy(); sk=K[ti]==I['alupanel']; fr=np.abs(uv-np.round(uv)); dist=np.linalg.norm(loc-e,axis=1); lw=.02+dist*k*2/h/1.4*.6; c[sk&(fr.min(1)<lw)]*=.45
    sh,_=R.intersects_location(loc+nn*.05,np.repeat(sun[None],len(loc),0),multiple_hits=False)[1:3]; lit=np.ones(len(loc)); lit[sh]=0; L=.38+.22*nn[:,2]+.75*lit*np.maximum(0,nn@sun); rf=D[ri]-2*(D[ri]*nn).sum(1)[:,None]*nn; spec=np.where(sk,.25*np.clip(rf[:,2],0,1),0); c=c*L[:,None]+spec[:,None]; c[back]=(1,0,1); im[ri]=c; ims.append(Image.fromarray((np.clip(im,0,1)**.8*255).astype('uint8').reshape(h,w,3)))
n_=len(ims); cw=min(2,n_); Z=Image.new('RGB',(w*cw,h*-(-n_//cw))); [Z.paste(i,((j%cw)*w,(j//cw)*h)) for j,i in enumerate(ims)]; Z.save(out,quality=88)
