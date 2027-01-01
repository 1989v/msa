"""quick look at a landmark without baking: python prev.py out.jpg id[,id..] cam...   cam = name=x,y,z,tx,ty,tz[,fov]"""
import sys,os,json; sys.path.insert(0,os.getcwd())
import numpy as np, trimesh, cv2, sights, landmarks
from trimesh.ray.ray_pyembree import RayMeshIntersector
from parts import MATS
col={'bamboosun':(120,160,60),'gatepaint':(25,85,80),'limewash':(225,222,214),'pine':(190,130,75),'palewood':(205,170,130),'postgreen':(20,90,70),'cleanwall':(190,190,186),'clearpane':(190,210,215),'paleaqua':(150,185,200),'agedwood':(95,70,55),'bogwood':(60,42,36),'palegranite':(200,198,192),'creamstone':(214,200,172),'tansett':(180,160,130),'palestone':(200,190,170),'limestone':(190,182,165),'sunsetpaint':(220,120,70),'tubeblue':(40,80,170),'tealglass':(70,140,140),'roofpat':(70,72,76),'plazastone':(185,183,176),'grovepath':(215,205,185),'bamboolitter':(150,115,85),'bambooculm':(90,120,70),'bamboopole':(190,160,90),'bambooleaf':(90,130,50),'oldstraw':(220,200,160),'blackmetal':(40,42,44),'greypaver':(150,152,152),'paddy':(200,170,80),'honeypanel':(198,160,122),'smokeglass':(120,150,165),'cleanwhite':(222,223,219),'seamgrey':(104,104,100),'umber':(86,60,50),'steel':(120,124,128),'tidemud':(172,162,156),'siltwater':(205,200,196),'reedtop':(122,146,60),'reededge':(70,92,36),'glasswort':(170,60,75),'karst':(106,97,83),'redcrag':(190,150,120),'redturf':(120,130,80),'tuff':(100,98,94),'limestone':(170,163,150),'lawn':(96,112,58),'foam':(235,240,242),'white':(235,235,232),'concrete':(150,148,142)}
def load(ids,o=None):
    L={x['id']:x for x in json.load(open('landmarks.json'))}; V=[];F=[];C=[];n=0
    d=json.load(open('../../public/dioramas/tours/'+os.environ.get('SID','tour-126106')+'.json'))['origin']
    for i in ids:
        l=L[i]; Q_=landmarks.MAKE[l['make']](**l.get('args',{})); S=(Q_[1] or Q_[0]) if os.environ.get('FINE') else Q_[0]; k=111320*np.cos(np.radians(d['lat'])); off=np.array([(l['lon']-d['lon'])*k,(l['lat']-d['lat'])*110574,(l.get('up',0) or 0.)+(l.get('z') or 0.)]); a=np.radians(l.get('turn',-90))+np.pi/2; R=np.array([[np.cos(a),-np.sin(a),0],[np.sin(a),np.cos(a),0],[0,0,1]])
        cnt=0; J=[(m,None) for m in S.m.values()]+([(S.lib[k_][1],np.concatenate(q)) for k_,q in S.inst.items() if k_ in S.lib and S.lib[k_][0]=='m'] if os.environ.get('FINE') else [])
        J=[(m,w) for m,W_ in J for w in ([None] if W_ is None else W_)]
        for m,w_ in J:
            v=np.concatenate(m.v); v=(v if w_ is None else v@w_[:3,:3].T+w_[:3,3])@R.T+off; V.append(v)
            for f,mt in zip(m.f,m.mat):
                for q in range(1,len(f)-1): F.append((f[0]+n,f[q]+n,f[q+1]+n)); C.append(col.get(MATS[mt],(140,130,120))); cnt+=1
            n+=len(v)
        print(i,'faces',cnt,'verts',sum(len(np.concatenate(m.v)) for m in S.m.values()),'inst',{k_:sum(len(q) for q in v_) for k_,v_ in getattr(S,'inst',{}).items()})
    return np.concatenate(V),np.array(F),np.array(C,float)
def shot(R,F,N,C,cam,W=960,H=560,sun=(-.45,-.55,.70)):
    p,t=np.array(cam[:3],float),np.array(cam[3:6],float); fov=np.radians(cam[6] if len(cam)>6 else 46); d=t-p; d/=np.linalg.norm(d); r=np.cross(d,[0,0,1]); r/=np.linalg.norm(r); u=np.cross(r,d); f=W/2/np.tan(fov/2); X,Y=np.meshgrid(np.arange(W)-W/2+.5,H/2-np.arange(H)-.5); D=d+(X[...,None]*r+Y[...,None]*u)/f; D/=np.linalg.norm(D,axis=2)[...,None]; D=D.reshape(-1,3); O=np.repeat(p[None],len(D),0)
    loc,ir,it=R.intersects_location(O,D,multiple_hits=False); s=np.array(sun)/np.linalg.norm(sun); im=np.tile(np.array([196,214,232.]),(len(D),1)); tz=np.where(D[:,2]<-1e-4,-p[2]/np.minimum(D[:,2],-1e-4),1e9); im[tz<9e3]=(120,140,110); th=np.linalg.norm(loc-p,axis=1); vis=np.ones(len(loc),bool); loc,ir,it=loc[vis],ir[vis],it[vis]
    n=N[it]; sh=R.intersects_any(loc+n*.05,np.repeat(s[None],len(loc),0)); l=np.clip(n@s,0,1)*(~sh); im[ir]=C[it]*(.42+.18*n[:,2:3]+.95*l[:,None]); return np.clip(im,0,255).reshape(H,W,3).astype(np.uint8)[...,::-1]
if __name__=='__main__':
    V,F,C=load(sys.argv[2].split(',')); m=trimesh.Trimesh(V,F,process=False); R=RayMeshIntersector(m); N=np.nan_to_num(m.face_normals) if len(m.face_normals)==len(F) else None
    if N is None: w=V[F]; N=np.cross(w[:,1]-w[:,0],w[:,2]-w[:,0]); N/=np.linalg.norm(N,axis=1)[:,None]+1e-9
    I_=[]
    for c in sys.argv[3:]: k,q=c.split('='); i=shot(R,F,N,C,[float(v) for v in q.split(',')]).copy(); cv2.putText(i,k,(8,28),0,.9,(0,0,255),2); I_.append(i)
    if len(I_)%2: I_.append(I_[0]*0)
    cv2.imwrite(sys.argv[1],cv2.vconcat([cv2.hconcat(I_[a:a+2]) for a in range(0,len(I_),2)]))
