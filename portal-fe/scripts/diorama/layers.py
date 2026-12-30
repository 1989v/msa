"""texture layers of the real-time build: 1024x256 slots (rgb colour + a height), doors and paving baked from full geometry"""
import numpy as np, json, os, cv2
from PIL import Image
import parts as P, kit
from parts import I
import importlib.util, sys
OUT=os.environ.get('DIORAMA_WORK','work'); os.makedirs(OUT,exist_ok=True); W,H=1024,256
def full_parts():
    """the untouched high-detail kit, for baking"""
    keep={k:sys.modules.pop(k) for k in('kit','parts','tex')}; sys.path.insert(0,os.environ['DIORAMA_HIGH']); import parts as Q; sys.path.pop(0); [sys.modules.pop(k,None) for k in('kit','parts','tex')]; sys.modules.update(keep); return Q
def srgb(c): return np.array(c,float)
COL=dict(green=(44,96,72),frame=(56,118,92),paper=(226,222,204),iron=(30,29,29),dark=(14,12,11))
def bake_leaf(kind,wd,ht,px,Q):
    import trimesh; from trimesh.ray.ray_pyembree import RayMeshIntersector
    m={'leaf':lambda:Q.lattice_leaf(wd,ht),'leafs':lambda:Q.lattice_leaf(wd,ht,True,0),'trans':lambda:Q.lattice_leaf(wd,ht,False,0),'win':lambda:Q.lattice_leaf(wd,ht,False,0,back='dark')}[kind]()
    V=np.concatenate(m.v); F=[];mt=[]
    for f,a in zip(m.f,m.mat):
        for k in range(1,len(f)-1): F.append([f[0],f[k],f[k+1]]); mt.append(Q.MATS[a])
    T=trimesh.Trimesh(V,F,process=False); R=RayMeshIntersector(T); nx,nz=px; ss=3; x=((np.arange(nx*ss)+.5)/(nx*ss)-.5)*wd; z=(np.arange(nz*ss)+.5)/(nz*ss)*ht; X,Z=np.meshgrid(x,z[::-1]); o=np.c_[X.ravel(),np.full(X.size,-.5),Z.ravel()]; d=np.broadcast_to((0,1.,0),o.shape)
    loc,ir,it=R.intersects_location(o,d,multiple_hits=False); C=np.zeros((X.size,3)); dep=np.full(X.size,.05); C[ir]=[COL[mt[t]] for t in it]; dep[ir]=loc[:,1]; N=np.zeros((X.size,3)); N[ir]=T.face_normals[it]; N*=np.sign(-N[:,1:2]+1e-9)
    # openness inside the lattice (deep paper stays dark near the bars)
    D=np.array([(a,-1,b) for a in(-1.2,-.6,0,.6,1.2) for b in(-1.2,-.6,0,.6,1.2)],float); D/=np.linalg.norm(D,axis=1)[:,None]; ao=np.zeros(X.size); p=np.c_[X.ravel(),dep-.0015,Z.ravel()]
    for q in D: ao+=~R.intersects_any(p,np.broadcast_to(q,p.shape))
    ao/=len(D); sh=lambda a:cv2.resize(a.reshape(nz*ss,nx*ss,-1).astype(np.float32),(nx,nz),interpolation=cv2.INTER_AREA).reshape(nz,nx,-1)
    C=C*(.52+.48*ao[:,None])*(1+.10*(N[:,2:3])); return np.clip(sh(C),0,255),sh(np.clip((.05-dep)/.10,0,1))
def han_door(w=256,h=1024):
    """paper door of a timber house: fine vertical bars, three groups of cross bars"""
    a=np.zeros((h,w,3),np.float32); a[:]=(226,219,200); a*= (1+.03*np.random.default_rng(4).normal(size=(h,w,1))); H_=np.zeros((h,w,1),np.float32)+.35; wood=np.array([96,66,42.])
    def bar(x0,x1,y0,y1,k=1): a[y0:y1,x0:x1]=wood*k; H_[y0:y1,x0:x1]=1
    for i in range(1,12): x=int(18+i*(w-36)/12); bar(x-2,x+3,0,h,.95)
    for c in(.14,.47,.80):
        for j in range(-2,3): y=int((c+j*.026)*h); bar(0,w,y-3,y+4,1.05)
    bar(0,18,0,h,1.1); bar(w-18,w,0,h,1.1); bar(0,w,0,22,1.1); bar(0,w,h-90,h,1.0); bar(26,w-26,h-78,h-14,.82)
    return a,H_
def ortho(S,o,ux,uz,ny,size,px,A,TX,ss=2):
    """look at a built scene through a rectangle and return its colour and depth as a texture"""
    import trimesh; from trimesh.ray.ray_pyembree import RayMeshIntersector
    import bake; so=[bake.soup(m) for m in S.m.values()]; p=[q['p'] for q in so]; u=[q['u'] for q in so]; m=[q['m'] for q in so]
    for n,Ts in S.inst.items():
        if n not in S.lib: continue
        q=bake.soup(S.lib[n][1])
        for M_ in np.concatenate(Ts): p.append(q['p']@M_[:3,:3].T+M_[:3,3]); u.append(q['u']); m.append(q['m'])
    p,u,m=np.concatenate(p),np.concatenate(u),np.concatenate(m); T=trimesh.Trimesh(p,np.arange(len(p)).reshape(-1,3),process=False); R=RayMeshIntersector(T); w,h=px[0]*ss,px[1]*ss; X,Y=np.meshgrid((np.arange(w)+.5)/w*size[0],(1-(np.arange(h)+.5)/h)*size[1]); O=np.asarray(o)+X.reshape(-1,1)*ux+Y.reshape(-1,1)*uz; D=np.broadcast_to(ny,O.shape); O=O-D*1.6
    loc,ir,it=R.intersects_location(O,D,multiple_hits=False); C=np.zeros((w*h,3))+12; dep=np.full(w*h,2.4); dep[ir]=np.linalg.norm(loc-O[ir],axis=1); a,b,c=(p[it*3+i] for i in range(3)); v0,v1,v2=b-a,c-a,loc-a; d00,d01,d11,d20,d21=[np.einsum('ij,ij->i',x,y) for x,y in((v0,v0),(v0,v1),(v1,v1),(v2,v0),(v2,v1))]; dn=d00*d11-d01*d01+1e-12; bv=(d11*d20-d01*d21)/dn; bw=(d00*d21-d01*d20)/dn; UV=u[it*3]*(1-bv-bw)[:,None]+u[it*3+1]*bv[:,None]+u[it*3+2]*bw[:,None]; mt=m[it*3]; N=T.face_normals[it]; N=N*np.sign(-np.einsum('ij,ij->i',N,D[ir]))[:,None]; col=np.zeros((len(ir),3))
    REP=dict(raf=(1/3.2,1/.72),buy=(1/1.4,1/.52)); FL=dict(tile=(96,96,95),tilec=(52,53,56),ridgetile=(100,100,98),plaster=(214,206,190),wood=(108,40,30),wedge=(186,172,140),stone=(190,182,167),green=(44,96,72),greendk=(46,74,56),red=(104,29,18),reddk=(80,26,18),blue=(34,56,170),armtop=(30,46,38),armund=(44,62,140),dark=(14,12,11),soffit=(56,76,58),pine=(142,98,62),pinewall=(226,218,200),iron=(26,25,25))
    for k in np.unique(mt):
        n=P.MATS[k]; w_=mt==k
        if n in TX:
            t=TX[n]; q=UV[w_].copy()
            if n in REP: q=np.c_[q[:,0]*REP[n][0],1-q[:,1]*REP[n][1]]
            if t['rot']: q=np.c_[q[:,1],1-q[:,0]]
            q=np.mod(q,1) if t['wrap'] else np.clip(q,.004,.996); im=A[t['layer']]; col[w_]=im[((1-q[:,1])*255).astype(int),((t['x']+q[:,0]*t['w'])*1023).astype(int),:3]
        else: col[w_]=FL.get(n,(120,118,112))
    ao=np.zeros(len(ir)); q=loc+N*.012; Ds=np.random.default_rng(1).normal(size=(40,3)); Ds/=np.linalg.norm(Ds,axis=1)[:,None]; tot=np.zeros(len(ir))
    for d in Ds:
        c_=N@d; s_=c_>.05
        if s_.any(): hit=R.intersects_any(q[s_],np.broadcast_to(d,(s_.sum(),3))); ao[s_]+=c_[s_]*~hit; tot[s_]+=c_[s_]
    C[ir]=col*(.42+.58*np.clip(ao/np.maximum(tot,1e-6)*1.5,0,1))[:,None]; import cv2; return cv2.resize(C.reshape(h,w,3).astype(np.float32),px,interpolation=cv2.INTER_AREA),cv2.resize(np.clip((2.2-dep)/1.2,0,1).reshape(h,w,1).astype(np.float32),px,interpolation=cv2.INTER_AREA)[...,None]
def extra(put,T,L):
    import hanok as H
    b=han_door(); put([('door_han',b,True)]); im=Image.open('tex/dori1.png').convert('RGB').resize((W,H_px),Image.LANCZOS); put([('doriS',(np.asarray(im).astype(np.float32),np.full((H_px,W,1),.5,np.float32)),False)])
    im=Image.open('tex/sal1.png').convert('RGB').resize((512,H_px),Image.LANCZOS); im2=Image.open('tex/sal2.png').convert('RGB').resize((512,H_px),Image.LANCZOS); put([('ikg',(np.asarray(im).astype(np.float32),np.full((H_px,512,1),.5,np.float32)),False),('ikg2',(np.asarray(im2).astype(np.float32),np.full((H_px,512,1),.5,np.float32)),False)])
    A=[np.clip(a,0,255) for a in L]
    for nm,h in(('eaveband',H.Hall(23,10,7,3,steps=2,between=True,col=3.9)),('eavebandp',H.Hall(23,6,7,2,paint='plain',front='D'*7))):
        S=H.make(h); t=S.tiers[0]; cu,co,A_,B_=H.dims(t,0); z=float(H.surf(t,A_,B_,0,B_-t.B)); a=np.array([-1.44,-(B_-t.B-.30),z-.40]); b=np.array([-1.44,-(B_-t.B+.02),z+.13]); uz=(b-a)/np.linalg.norm(b-a); put([(nm,ortho(S,a,np.array([1.,0,0]),uz,np.cross(uz,(1.,0,0))*1.,(2.88,np.linalg.norm(b-a)),(W,H_px),A,T),False)])
    for nm,h,un in(('brband',H.Hall(23.1,10,5,3,steps=2,between=True,col=3.9,mid=1.),1.54),('wingband',H.Hall(16.,8,5,3,col=3.4,mid=1.),1.6)):
        S=H.make(h); t=S.tiers[0]; cu,co,A_,B_=H.dims(t,0); S.m={k:v for k,v in S.m.items() if k in('frame','inner')}; S.inst={k:v for k,v in S.inst.items() if k[:2] in('cl','ik')}; put([(nm,ortho(S,np.array([-un*2,-(co+.1),t.zc1]),np.array([1.,0,0]),np.array([0,0,1.]),np.array([0,1.,0]),(un*4,t.pur+.05-t.zc1),(W,H_px),A,T),False)])
H_px=256
def main():
    Q=full_parts(); rng=np.random.default_rng(3); L=[]; T={}
    full=['chang0','chang1','chang2','chang3','chang4','dori0','dori1','dori2','dori3','dori4','pyeong','raf','buy','gaepan','chak','signfr','sal1','sal2','sal3','h_scroll']
    half=['arm_s','arm_l','sal0','tongue','tip','judu','soro','chunyeo','chunside','pobyeok','pyend','bongdu','ancho','h_phoenix']; quarter=['raf_end','buy_end','palm','dorend','h_disc']
    def load(n,w,h):
        im=Image.open(f'tex/{n}.png')
        if im.mode.startswith('I'):
            a=np.asarray(im).astype(np.float32)/65535; a=cv2.resize(a,(w,h),interpolation=cv2.INTER_AREA); base=np.array([112,110,106] if n=='h_disc' else [186,178,162.]); g=(.62+.5*a)[...,None]; return np.clip(base*g,0,255),a[...,None]
        a=np.asarray(im.convert('RGBA')).astype(np.float32); c=a[...,:3]; al=a[...,3:]/255
        if al.min()<.5:   # bleed painted colour outwards so mip levels stay clean
            k=cv2.inpaint(c.astype(np.uint8),((al[...,0]<.5)*255).astype(np.uint8),3,cv2.INPAINT_TELEA).astype(np.float32); c=c*al+k*(1-al)
        return cv2.resize(c,(w,h),interpolation=cv2.INTER_AREA),np.full((h,w,1),.5,np.float32)
    def put(cells):
        a=np.zeros((H,W,4),np.float32); a[...,3]=.5; x=0
        for n,(c,h),rot in cells:
            if rot: c,h=np.rot90(c).copy(),np.rot90(h).copy()
            w=c.shape[1]; a[:,x:x+w,:3]=c; a[:,x:x+w,3:]=h; T[n]=dict(layer=len(L),x=x/W,w=w/W,rot=int(rot),wrap=int(w==W)); x+=w
        L.append(a)
    for n in full: put([(n,load(n,W,H),False)])
    for i in range(0,len(half),2):
        put([(n,load(n,256,512) if n in('h_phoenix','ancho') else load(n,512,256),n in('h_phoenix','ancho')) for n in half[i:i+2]])
    L_=[(n,load(n,256,256),False) for n in quarter]; put(L_[:4]); put(L_[4:])
    for k,(w,h,px,rot) in dict(leaf=(1.37,2.93,(256,1024),True),leafs=(1.45,2.40,(256,1024),True),trans=(1.37,.59,(512,256),False),win=(1.30,.86,(512,256),False)).items():
        b=bake_leaf(k,w,h,(px[0]*1,px[1]),Q)
        if k in('leaf','leafs'): put([(f'door_{k}',b,True)])
        else: hold=globals().setdefault('hold',[]); hold.append((f'door_{k}',b,False))
    put(hold); im=Image.open('tex/sign.png').convert('L').resize((W,H),Image.LANCZOS); a=np.asarray(im).astype(np.float32)/255; put([('gold',(np.array([15,13,14])*(1-a[...,None])+np.array([196,146,62])*a[...,None],a[...,None]),False)])
    # foliage cards: a spray of small leaves, and a pine tuft
    for nm in('leaf','leaf2'):
        S_=1024; r=np.random.default_rng(12); c=np.zeros((S_,S_,3),np.float32); al=np.zeros((S_,S_),np.uint8); wood=(70,58,46)
        for i in range(9 if nm=='leaf' else 12):
            a=i*2*np.pi/(9 if nm=='leaf' else 12)+r.uniform(-.3,.3); L_=r.uniform(.30,.44)*S_; t=np.linspace(0,1,12); b=np.c_[S_/2+np.cos(a+.35*t)*L_*t,S_/2+np.sin(a+.35*t)*L_*t]
            for k in range(11): q=(b[k]*8).astype(int),(b[k+1]*8).astype(int); w=max(2,int(9*(1-t[k]))); cv2.line(c,tuple(map(int,q[0])),tuple(map(int,q[1])),wood,w,cv2.LINE_AA,3); cv2.line(al,tuple(map(int,q[0])),tuple(map(int,q[1])),255,w,cv2.LINE_AA,3)
            for _ in range(3000//9 if nm=='leaf' else 260):
                u=r.random()**.6; p=np.array([np.interp(u,t,b[:,0]),np.interp(u,t,b[:,1])]); sp=(.05+.055*(1-u))*S_; p=p+r.normal(size=2)*sp*(1 if nm=='leaf' else .55); d=r.uniform(0,6.283) if nm=='leaf' else a+.35*u+r.normal()*.8; v=r.uniform(.45,1.25)
                if np.hypot(*(p-S_/2))>S_*.485: continue
                if nm=='leaf': l,w=r.uniform(15,24),r.uniform(6,10); th=np.linspace(0,2*np.pi,11)[:-1]; e=np.c_[np.cos(th)*l,np.sin(th)*w*(1-.35*np.cos(th))]; col=np.array([86,112,46.])*v+np.array([18,8,0])*r.random()
                else: l,w=r.uniform(38,62),1.7; e=np.array([(-l*.1,-w),(l,-w*.5),(l,w*.5),(-l*.1,w)]); col=np.array([78,100,58.])*v
                R_=np.array([[np.cos(d),-np.sin(d)],[np.sin(d),np.cos(d)]]); e=((e@R_.T+p)*8).round().astype(np.int32); cv2.fillPoly(c,[e],col.tolist(),cv2.LINE_AA,3); cv2.fillPoly(al,[e],255,cv2.LINE_AA,3)
        al=al.astype(np.float32)/255; bg=cv2.blur(c,(61,61))/np.maximum(cv2.blur(al,(61,61)),.05)[...,None]; c=c*al[...,None]+bg*(1-al[...,None]); print(nm,'cover',round(float(al.mean()),2)); put([(nm,(cv2.resize(c,(W,H),interpolation=cv2.INTER_AREA),cv2.resize(al,(W,H),interpolation=cv2.INTER_AREA)[...,None]),False)])
    extra(put,T,L)
    A=np.stack(L); A[...,:3]=np.clip(A[...,:3],0,255); A[...,3]=110+np.clip(A[...,3],0,1)*145; A=A.round().astype(np.uint8); print('layers',A.shape,list(T)[:60])
    sheet=A.transpose(0,1,2,3).reshape(-1,W,4); Image.fromarray(sheet).save(f'{OUT}/layers.png'); json.dump(dict(layers=len(L),w=W,h=H,tex=T),open(f'{OUT}/tex.json','w'))
def paving(kind,size,px,rh,rw,gap,jit,seed):
    """seamless stone field: rows of irregular slabs with chipped edges, joints and wear"""
    r=np.random.default_rng(seed); S=px*2; k=S/size; hs=[]; 
    while sum(hs)<size: hs.append(r.uniform(*rh))
    hs=np.array(hs)*size/sum(hs); hgt=np.zeros((S,S),np.float32); ID=np.zeros((S,S),np.float32); y=0; tot=[]
    wob=lambda ph:(lambda X:jit*(np.sin(X*2*np.pi/size*2+ph)+.6*np.sin(X*2*np.pi/size*5+ph*2.3)))
    W_=[wob(p) for p in r.random(len(hs))*6.28]
    for j,h in enumerate(hs):
        ws=[]
        while sum(ws)<size: ws.append(r.uniform(*rw))
        ws=np.array(ws)*size/sum(ws); x=r.random()*size; f0,f1=W_[j],W_[(j+1)%len(hs)]; sk=r.normal(size=len(ws)+1)*jit; sk[-1]=sk[0]
        for i,w in enumerate(ws):
            a,b=x+gap/2,x+w-gap/2; t=np.linspace(0,1,9); top=np.c_[a+(b-a)*t,y+gap/2+f0(a+(b-a)*t)+r.normal(size=9)*jit*.16]; bot=np.c_[a+(b-a)*t+np.interp(t,[0,1],[sk[i],sk[i+1]]),y+h-gap/2+f1(a+(b-a)*t)+r.normal(size=9)*jit*.16]; Pn=np.r_[top,bot[::-1]]
            v=r.random(); 
            for dx in(-size,0,size):
                for dy in(-size,0,size): m_=np.zeros((1,1)); cv2.fillPoly(ID,[((Pn+[dx,dy])*k*8).round().astype(np.int32)],.1+.9*v,cv2.LINE_AA if 0 else 8,3)
            x+=w
        y+=h
    mask=(ID>0).astype(np.uint8); pad=64; M_=np.pad(mask,pad,mode='wrap'); dt=cv2.distanceTransform(M_,cv2.DIST_L2,5)[pad:-pad,pad:-pad]/k
    def noise(f,o=4):
        out=np.zeros((S,S),np.float32); amp=1; tot=0
        for _ in range(o): g=r.normal(size=(int(f),int(f))).astype(np.float32); g=np.pad(g,4,mode='wrap'); u=cv2.resize(g,None,fx=S/int(f),fy=S/int(f),interpolation=cv2.INTER_CUBIC); q=int(round(4*S/int(f))); out+=amp*u[q:q+S,q:q+S]; tot+=amp; amp*=.55; f*=2
        return out/tot
    n1,n2,n3=noise(6),noise(40),noise(160,3); dt2=dt+n2*.006; edge=np.clip(dt2/.022,0,1); hgt=edge**.6*.75+.10*n3+.08*n2+(ID-.5)*.06; hgt[mask==0]=.05
    base=np.array([196,186,166.])*(.80+.36*ID[...,None]); warm=((ID*7.31)%1)[...,None]; base=base*(1-.30*(warm>.72))+np.array([198,172,136.])*.30*(warm>.72); base=base*(1-.35*(warm<.16))+np.array([150,148,143.])*.35*(warm<.16)
    c=base*(1+.10*n1[...,None]+.13*n2[...,None]+.14*n3[...,None]); c*= (.66+.34*np.clip(dt2/.05,0,1))[...,None]; dirt=np.array([108,94,70.])*(1+.3*n3[...,None]); grass=np.array([96,108,52.])*(1+.5*n3[...,None]); gm=np.clip((n1+.15)*3,0,1)[...,None]*(1 if kind=='court' else .35); j=dirt*(1-gm)+grass*gm; c=np.where(mask[...,None]>0,c,j)
    a=np.dstack([np.clip(c,0,255),110+np.clip(hgt,0,1)*145]).astype(np.float32); a=cv2.resize(a,(px,px),interpolation=cv2.INTER_AREA); Image.fromarray(a.round().astype(np.uint8)).save(f'{OUT}/{kind}.png')
if __name__=='__main__':
    P.bracket_textures(); main(); paving('court',11.,1024,(.55,1.0),(.7,1.9),.045,.085,1); paving('slab',9.,1024,(.6,.95),(.8,1.9),.016,.012,2)
