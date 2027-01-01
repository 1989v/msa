"""Korean timber buildings from a short spec.

Local frame: front = -Y, plan centre at the origin, courtyard level z = 0. `build(spec)` returns a near
Scene (every member modelled) and `far(spec)` the same building as painted surfaces for distant views.
"""
import numpy as np
from dataclasses import dataclass, field
from kit import *
import parts as P
from parts import I, CH, TH, PITCH, RT

class Scene:
    def __init__(s): s.m={}; s.inst={}; s.lib={}; s.parts=[]
    def g(s,n): return s.m.setdefault(n,M())
    def put(s,n,mats): s.inst.setdefault(n,[]).append(np.asarray(mats,float).reshape(-1,4,4))

@dataclass
class Hall:
    w: float; d: float; nx: int; ny: int      # outer column centres, bay counts
    roof: str='pal'                           # pal hip-and-gable, woo hipped, mat gabled, moim pavilion
    steps: int=0                              # bracket steps outside the wall (0 = wing bracket)
    between: object=False                     # bracket sets between the columns; a number sets how far apart, in metres
    col: float=3.4; base: float=.6            # column height, podium height
    over: float=0; ridge: str='tile'; orn: int=0; paint: str='dan'
    front: str=''; back: str=''; side: str='' # one letter per bay: D doors, W wall, O open, G plank gate, N high window
    upper: 'Hall'=None; sides: int=4; stair: int=1; pitch: float=0; mid: float=1.16; lift: float=0; sink: float=.3; stone_col: float=0; podium: bool=True; rail: bool=False
    cr: float=0; arms: bool=True              # False leaves the wing brackets off, as on a farmhouse: only the beam ends show
    head: str=''                              # 'beam': plain beam ends on the columns instead of wing brackets, as in dwellings
    fore: dict=None                           # platform in front, see works.fore
    crest: object=True                        # False leaves the ends of a decorated ridge free for a finial made elsewhere; 'yongdu': small dragon heads instead of the great ridge-end ornament, on the ends of the descending ridges as well
    pads: bool=True                           # False leaves out the base stones: columns that run on below the floor
    floor: float=0; below: str=''             # two storeys under one roof: height of the upper floor, letters of the lower storey (P: open right through, on posts); the upper floor is railed
    core: str=''                              # letters of the walls one bay behind the outer columns, for halls with an open gallery
    bend: float=0                             # fan-shaped plan: radius of the curved front, 0 = straight
    down: float=0                             # how far the ground at the foot of the steps lies below the ground under the hall
    gap: tuple=()                             # opening in the railing of the upper floor where the stairs arrive: (side counted from the front, width)
    drop: float=0; squat: float=0             # eaves hanging lower than usual under a steep roof, vertical scale of the brackets
    along: tuple=(); across: tuple=()         # measured widths of the bays on the long and the short side, where they are uneven
    bare: bool=False                          # farmhouse and town house: the eaves beam rests on the columns without brackets
    pung: bool=True                           # False leaves the wind boards off a gabled roof: purlin end, short rafters and the wall under the roof show
    jade: bool=False                          # beams and beam ends in one jade tone between thin bands, no wing brackets: the gates of small shrines
    keep: tuple=()                            # from and to along the front: the end of a low roof that would run on inside a taller bay next to it is cut off there

class Tier: pass
def spans(w,n,mid):
    if n%2==0 or n<3: return [w/n]*n
    s=w/(n-1+mid); return [s if i!=n//2 else s*mid for i in range(n)]
def tier(h,z0,lower=False,inner=None):
    t=Tier(); t.h=h; t.N=h.sides; t.tn=np.tan(np.pi/h.sides); t.n=h.steps; t.kind='lower' if lower else h.roof
    if h.sides==4:
        t.cu=list(np.r_[0,np.cumsum(h.along or spans(h.w,h.nx,h.mid))]-h.w/2); t.cv=list(np.r_[0,np.cumsum(h.across or spans(h.d,h.ny,1.))]-h.d/2)
    else: a=h.d/2*t.tn; t.cu=t.cv=[-a,a]; t.co=h.d/2
    big=h.steps>0; t.cr=h.cr or float(np.clip(.13+h.col*.028+(.02 if big else 0),.15,.33)); t.kz=h.squat or (float(np.clip(.78+h.w*.007,.80,1.05)) if big else 1.)
    t.z0=z0; t.zc1=z0+h.col; t.zc0=t.zc1-(.44 if big else .20 if h.bare else .30); t.zp=t.zc1+(.30 if big else 0)
    hb=t.kz*(.12+(t.n+1)*TH) if big else .06 if h.bare else .42; t.zb=t.zp+hb; t.pt=.50 if big else .26 if h.bare else .34; t.pur=t.zb+t.pt
    t.cor=h.over or (1.65+t.n*.80 if big else 1.0 if t.kind=='cho' else 1.55); t.ye=t.pur+.26+.19*(3.53-(t.cor-t.n*CH))*.62-h.drop; t.rd=(.42 if big else .34,.12)
    t.L=h.lift or (.30 if t.kind=='mat' else .55+.045*(h.w/2+t.cor)); t.B=0 if t.kind=='mat' else min(.75,.30+.02*h.w); t.R=max(4.,h.w/2+t.cor-1.5) if t.kind!='mat' else h.w/2+1.; t.q=1.6
    t.p1=h.pitch or .44; t.p2=.016; t.D=5.; t.E=.62 if not big else .74; t.oin=.75; t.rs=.19+h.drop/max(.6,t.cor-t.B-t.E-t.n*CH)
    t.co_=lambda k:t.co if t.N!=4 else (t.cv[-1] if k%2==0 else t.cu[-1])
    t.verge=1.25; t.inner=inner
    hw=h.w/2; t.XG=hw-float(np.clip(h.d*.10,.5,1.9)) if t.kind=='pal' else 0
    return t
def rz(t,k): return T(rz=k*2*np.pi/t.N)
def dims(t,k):
    cu=t.cu if k%2==0 else t.cv; co=t.co_(k)
    if t.N!=4: Bc=co+t.cor; return cu,co,Bc*t.tn,Bc
    return cu,co,(cu[-1]+(t.verge if t.kind=='mat' else t.cor)),co+t.cor
def bf(t,s): return np.clip((t.R-s)/t.R,0,None)**t.q
def bulge(t,s): return t.B*(1-bf(t,s))
def surf(t,A,Bc,u,o):
    s=A-np.abs(u); d=Bc-bulge(t,s)-o; dd=np.maximum(d,-.3); return t.ye+t.p1*dd+t.p2*dd*np.abs(dd)+t.L*bf(t,s)*np.where(d<t.D,np.abs(1-dd/t.D)**1.4,0)
def top_of(t,k):
    cu,co,A,Bc=dims(t,k)
    def f(u):
        s=A-abs(u); hip=(abs(u)/t.tn if t.N!=4 else Bc-s)
        if t.kind=='mat': return 0.
        if t.kind=='lower': return max(t.inner[k%2],hip)
        if t.kind=='pal':
            if k%2==0: return 0. if abs(u)<=t.XG else max(0.,hip)
            return max(t.XG-.55,hip)
        return max(0.,hip)
    return f
def faces(t): return (0,2) if t.kind=='mat' else range(t.N)
rng=np.random.default_rng(11)
def strip(g,pts,xs,r,mat,pitch,n=4):
    pts=np.asarray(pts,float); tg=np.gradient(pts,axis=0); tg/=np.linalg.norm(tg,axis=1)[:,None]; xs=np.cross(tg,(0,0,1)) if xs is None else xs; xs=xs/np.linalg.norm(xs,axis=1)[:,None]; zs=np.cross(xs,tg); zs*=np.sign(zs[:,2:3])
    a=np.linspace(0,np.pi,n+1); Q=pts[:,None]+xs[:,None]*(np.cos(a)*r)[None,:,None]+zs[:,None]*(np.sin(a)*r)[None,:,None]; l=np.r_[0,np.cumsum(np.linalg.norm(np.diff(pts,axis=0),axis=1))]/pitch
    grid(g,Q,mat,uv=np.stack([np.broadcast_to(l[:,None],Q.shape[:2]),np.broadcast_to(a/np.pi,Q.shape[:2])],2))
def tiles(S,t):
    for k in faces(t):
        cu,co,A,Bc=dims(t,k); W=rz(t,k); R=W[:3,:3].T; top=top_of(t,k); g=S.g('roof'); H=lambda u,o:surf(t,A,Bc,u,o); n=int(A/PITCH); ce=[];ke=[]
        def fr(u,o,du=.05): p=np.array([u,-o,H(u,o)]); tx=np.array([2*du,0,H(u+du,o)-H(u-du,o)]); y=np.array([0,2*du,H(u,o-du)-H(u,o+du)]); y/=np.linalg.norm(y); z=np.cross(tx,y); z/=np.linalg.norm(z); return p,np.cross(y,z),y,z
        for i in range(-n-1,n+2):
            for conv in(True,False):
                u=(i+(0 if conv else .5))*PITCH
                if abs(u)>A-(.10 if t.kind=='mat' else .28): continue
                o0=Bc-bulge(t,A-abs(u)); o1=top(u)
                if o0-o1<.3: continue
                K=max(3,int((o0-o1)/1.3)+2); F_=[fr(u,o) for o in np.linspace(o0,o1-.05,K)]; j=rng.normal()*.005; up=.040 if conv else 0
                pts=np.array([p+z*up+x*j for p,x,y,z in F_])@R; xs=np.array([x for p,x,y,z in F_])@R; zs=np.array([z for p,x,y,z in F_])@R; p,x,y,z=F_[0]; (ce if conv else ke).append(W@frame(p+z*up+x*j,x,y,z))
                if conv: strip(g,pts,xs,RT,I['tile'],.345)
                else: c=np.array([-1,-.4,.4,1.]); Q=pts[:,None]+xs[:,None]*(c*.155)[None,:,None]+zs[:,None]*(.055*c*c)[None,:,None]; l=np.r_[0,np.cumsum(np.linalg.norm(np.diff(pts,axis=0),axis=1))]/.125; grid(g,Q,I['tilec'],uv=np.stack([np.broadcast_to(l[:,None],Q.shape[:2]),np.broadcast_to(c*.5+.5,Q.shape[:2])],2))
        S.put('cend',ce); S.put('kend',ke)
def lip(t,A,Bc): return lambda u:(Bc-bulge(t,A-np.abs(u)),t.ye+t.L*bf(t,A-np.abs(u)))
def eaves(S,t):
    g=S.g('eave'); big=t.n>0
    for k in faces(t):
        cu,co,A,Bc=dims(t,k); W=rz(t,k); R=W[:3,:3].T; lp=lip(t,A,Bc); mat=t.kind=='mat'; E=t.E; oin=co-t.oin; ue=A-(.10 if mat else (E+.12)*(t.tn if t.N!=4 else 1)); uf=ue if mat else ue-(Bc-E-.12-oin)*(t.tn if t.N!=4 else 1); zin=t.ye-t.rd[0]+t.rs*(Bc-t.B-E-oin)
        def ends(u,ins,dz): o,z=lp(u); return np.stack([u,-(o-ins),z-t.rd[0]-t.rd[1]*bf(t,A-np.abs(u))],-1)
        def inner(u): a=np.abs(u); return np.stack([np.sign(u)*np.where(a<uf,a,uf+(a-uf)*.06),np.full_like(a,-oin),np.full_like(a,zin)],-1)
        n=int(ue/PITCH); us=np.arange(-n,n+1)*PITCH; us=us[np.abs(us)<ue-.08]; e=ends(us,E,-.24); q=inner(us); dr=q-e; dr/=np.linalg.norm(dr,axis=1)[:,None]; Rf=[];B=[]
        for i in range(len(us)):
            y=dr[i]; x=np.cross(y,(0,0,1)); x/=np.linalg.norm(x); Rf.append(W@frame(e[i],x,y,np.cross(x,y))@T(ry=rng.random()*6.28,s=(1,min(1.,np.linalg.norm(q[i]-e[i])/3.3),1)))
            h=np.array([y[0],y[1],0]); h/=np.linalg.norm(h); c=e[i]-h*(E-.17); ua=us[i]*(A-.17)/ue; o_,z_=lp(ua); zf=z_-.31-.05*bf(t,A-abs(ua)); yb=h+np.array([0,0,(e[i][2]+.130-zf)/(E-.17)]); yb/=np.linalg.norm(yb); x=np.cross(yb,(0,0,1)); x/=np.linalg.norm(x); B.append(W@frame(np.array([c[0],c[1],zf]),x,yb,np.cross(x,yb)))
        S.put('rafter',Rf); S.put('buyeon',B); U=np.linspace(-ue,ue,31); ee=ends(U,E,-.24); qq=inner(U); uu=U/PITCH+.5; J=lambda a,b:np.stack([np.stack([uu,uu*0+a],1),np.stack([uu,uu*0+b],1)],1)
        grid(g,np.stack([ee+[0,0,.116],qq+[0,0,.116]],1)@R,I['soffit'],flip=True); d=qq-ee; d[:,2]=0; d/=np.linalg.norm(d,axis=1)[:,None]; zl=lp(U*(A-.17)/ue)[1]-.05*bf(t,A-np.abs(U))
        bo=ee-d*(E-.13); bo[:,2]=zl-.165; bi=ee.copy(); bi[:,2]+=.25; grid(g,np.stack([bo,bi],1)@R,I['gaepan'],uv=J(0,.92),flip=True)
        board=lambda C,w,h,m:sweep(g,[(-w/2,-h/2),(w/2,-h/2),(w/2,h/2),(-w/2,h/2)],C@R,I[m])
        b=ee+[0,0,.215]+d*.03; grid(g,np.stack([b-[0,0,.09],b+[0,0,.07]],1)@R,I['chak'],uv=J(0,1),flip=True); c=ee-d*(E-.13); c[:,2]=zl-.135; board(c,.07,.06,'green'); c=c-d*.02; c[:,2]=zl-.055; board(c,.05,.10,'reddk')
        ob=co+t.n*CH; hw=min(cu[-1]+t.n*CH+.1,A-.2) if not mat else A-.12 if t.h.pung else cu[-1]; ou=np.linspace(-hw,hw,20); de=np.interp(ou,ee[:,0],-ee[:,1]); ze=np.interp(ou,ee[:,0],ee[:,2]); zs=ze+(zin-ze)*np.clip((de-ob)/(de-oin),0,1)+.02
        for off in(.07,-.07): grid(g,np.stack([np.c_[ou,np.full(20,-ob-off),np.minimum(zs,t.pur-.02)],np.c_[ou,np.full(20,-ob-off),np.maximum(zs,t.pur-.02)]],1)@R,I['wedge'],flip=True)
        grid(g,np.stack([np.c_[ou,np.full(20,-oin),np.full(20,zin-.02)],np.c_[ou,np.full(20,-ob),np.full(20,t.pur-.05)]],1)@R,I['soffit'])
        if mat: continue
        cr=np.array([A,-Bc]); hd=np.array([t.tn,-1.]); hd/=np.linalg.norm(hd); per=np.array([-hd[1],hd[0]]); rt2=np.linalg.norm([t.tn,1]); zt=t.ye+t.L; R3=W[:3,:3]; wv=R3@np.r_[per,0]; dn=R3@np.r_[hd,0]; dg=lambda o:np.r_[cr-hd*o*rt2,0]; inn=dg(Bc-oin+.1)
        p0=dg(.72*E/.62)+[0,0,zt-.42]; p1=inn+[0,0,zin+.03]; Lh=np.linalg.norm(p1-p0); at=lambda s,dz:p0+(p1-p0)*(s/Lh)+[0,0,dz]; hw=.15 if not big else .18
        prof=[at(0,0),at(.20,-.01),at(.34,-.09),at(.46,-.14)]+[at(s,-.14-.04*np.sin(np.pi*(s-.46)/(Lh-.46))) for s in np.linspace(.8,Lh-.2,4)]
        sweep(g,[(-hw,-.28),(hw,-.28),(hw,.2),(-hw,.2)],[R3@p for p in prof],I['greendk'])
        def under(pts,hw,dz,end):
            Q=np.array([R3@np.asarray(p) for p in pts])+[0,0,dz]; L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(Q,axis=0),axis=1))]; grid(g,np.stack([Q-wv*hw,Q+wv*hw],1),I['chunyeo'],uv=np.stack([np.stack([L*2,L*0],1),np.stack([L*2,L*0+1],1)],1))
            if end: e=Q[0]+dn*.004; g.add([e-wv*hw,e+wv*hw,e+wv*hw+[0,0,end],e-wv*hw+[0,0,end]],[[0,1,2,3]],[[(0,0),(1,0),(1,1),(0,1)]],I['palm'])
        under(prof,hw+.002,-.366,.35); a,b=dg(.10)+[0,0,zt-.20],dg(1.5)+[0,0,zt-.36]; sweep(g,[(-.14,-.18),(.14,-.18),(.14,.12),(-.14,.12)],[R3@a,R3@b],I['green']); under((a,b),.142,-.225,.30)
        if t.h.orn: v=np.r_[hd,0]; S.put('tosu',[W@frame(dg(.12)+[0,0,zt-.17],np.r_[per,0],-v,(0,0,1))@T(s=1.1)])
def ridge_cap(g,path,w,h,mat):
    path=np.asarray(path,float); sec=np.array([(-w/2*1.1,0),(w/2*1.1,0),(w/2,h*.2),(w/2,h),(-w/2,h),(-w/2,h*.2)]); L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(path,axis=0),axis=1))]; tg=np.gradient(path,axis=0); tg/=np.linalg.norm(tg,axis=1)[:,None]; rt=np.cross(tg,(0,0,1)); rt/=np.linalg.norm(rt,axis=1)[:,None]
    for s in(-1,1):
        Q=np.stack([path+rt*s*w/2*1.1,path+rt*s*w/2+[0,0,h*.2],path+rt*s*w/2+[0,0,h]],1); grid(g,Q,I[mat],uv=np.stack([np.stack([L,L*0+v],1) for v in(0,h*.2,h)],1),smooth=False,flip=s<0)
    grid(g,np.stack([path-rt*w/2+[0,0,h],path+rt*w/2+[0,0,h]],1),I[mat],smooth=False)
    for e,s in((0,-1),(-1,1)): p=path[e]; r=rt[e]*w/2; f=[[0,1,2,3]] if s>0 else [[3,2,1,0]]; g.add([p-r*1.1,p+r*1.1,p+r+[0,0,h],p-r+[0,0,h]],f,[[(0,0),(w,0),(w,h),(0,h)][::s]],I[mat])
    strip(g,path+np.array([0,0,h-.015]),None,RT,I['tile'],.345)
def saddle(g,t,A,Bc,mat):
    """rounded top of a roof without a main ridge: curved tiles carry every row over to the other side"""
    X=t.XG-.1; us=np.linspace(-X,X,9); o=np.linspace(-.75,.75,9); Q=np.stack([np.c_[np.full(9,x),-o,surf(t,A,Bc,np.full(9,x),np.abs(o))+.075+.16*(1-(o/.75)**2)] for x in us]); grid(g,Q,I[mat],uv=np.stack([np.c_[o*1.1/.345,np.full(9,x/PITCH)] for x in us]),flip=False)
def ridges(S,t):
    if t.kind=='lower': pass
    g=S.g('ridge'); pl=t.h.ridge in('plaster','white','none'); m='edgewhite' if t.h.ridge=='white' else 'plaster' if pl else 'ridgetile'; big=t.h.w>14; h0=(.72 if pl else .52)*(1 if big else .8); w0=.42 if big else .32
    cu,co,A,Bc=dims(t,0); H=lambda x,o:surf(t,A,Bc,x,o); hs=(.52 if pl else .34)*(1 if big else .82)
    if t.kind=='moim':
        z=H(0,0); lathe(g,[(.52,z-.15),(.50,z+.12),(.30,z+.22),(.24,z+.42),(.34,z+.62),(.36,z+.80),(.22,z+1.02),(.08,z+1.18),(.03,z+1.36)],12,I['clay'])
    if t.h.ridge=='none' and t.kind=='pal': saddle(g,t,A,Bc,'tile' if 0 else 'roofpat')
    elif t.kind in('pal','mat','woo'):
        X=t.XG-.35 if t.kind=='pal' else A-.12 if t.kind=='mat' else max(.6,A-Bc); xs=np.linspace(-X,X,13); z0=H(0,0); cz=lambda x:z0-.10+(.16+.012*X)*(np.abs(x)/X)**2.3; ridge_cap(g,np.c_[xs,xs*0,cz(xs)],w0,h0,m)
        for sx in(-1,1):
            if t.h.orn and not t.h.crest: continue
            if t.h.crest=='yongdu': S.put('yongdu',[frame((sx*(X-.16),0,cz(X)+h0*.93),(0,sx,0),(-sx,0,0),(0,0,1))@T(s=1.05 if big else .86)]); S.put('mangwa',[frame((sx*(X+.02),0,cz(X)+h0*.5),(0,sx,0),(-sx,0,0),(0,0,1))@T(s=1.1 if big else .9)]); continue
            if t.h.orn: S.put('chwidu',[frame((sx*(X+.05),0,cz(X)+.2),(sx,0,0),(0,sx,0),(0,0,1))@T(s=.72 if not big else 1.)])
            else: S.put('mangwa',[frame((sx*(X+.02),0,cz(X)+h0*.62),(0,sx,0),(-sx,0,0),(0,0,1))@T(s=1.2 if big else .95)])
    if t.kind in('pal','mat'):
        xx=t.XG-.16 if t.kind=='pal' else A-.30; oe=Bc-(A-t.XG)-.25 if t.kind=='pal' else Bc-.55
        for sx in(-1,1):
            for sy in(-1,1):
                os=np.linspace(.12,oe,7); ridge_cap(g,np.c_[np.full(7,sx*xx),-sy*os,H(xx,os)+.02],w0*.82,hs*(1 if t.kind=='pal' else .8),m); S.put('mangwa',[frame((sx*xx,-sy*(oe+.02),H(xx,oe)+hs*.62),(sy,0,0),(0,sy,0),(0,0,1))@T(s=.9)]); t.h.crest=='yongdu' and S.put('yongdu',[frame((sx*xx,-sy*(oe-.22),H(xx,oe-.22)+hs*.96),(sy,0,0),(0,sy,0),(0,0,1))@T(s=.66)])
        gb=S.g('gable'); wd='wood' if t.h.paint=='dan' else 'pine'; oo=np.linspace(-oe-.35,oe+.35,21); zt=surf(t,A,Bc,xx,np.abs(oo))-.07; x0=t.XG-.72 if t.kind=='pal' else A-.62; zb=surf(t,*dims(t,1)[2:],0,x0)+.12 if t.kind=='pal' else None
        for sx in(-1,1):
            if t.kind=='pal': poly=np.r_[np.c_[oo,np.maximum(zt,zb-.2)],[(oe+.3,zb-.4),(-oe-.3,zb-.4)]]
            else: zz=t.zc0+.1; poly=np.r_[np.c_[oo,zt],[(oe*.86,zz),(-oe*.86,zz)]]
            if t.kind=='mat' and not t.h.pung: open_gable(S,t,A,Bc,sx,xx,oe)
            else: extrude(gb,poly,.05,I[wd],T=frame((sx*x0,0,0),(0,1,0),(-1,0,0),(0,0,1)))
            for y in () if t.kind=='mat' and not t.h.pung else np.arange(-oe+.3,oe,.42): za=float(surf(t,A,Bc,xx,abs(y)))-.35; zq=(zb-.3) if t.kind=='pal' else t.zc0+.12; box(gb,(sx*(x0+.045),y,(zq+za)/2),(.05,.05,max(.05,za-zq)),0,I['reddk' if t.h.paint=='dan' else 'pine'])
            for s in(-1,1): o=np.linspace(0,oe+.15,9); z=surf(t,A,Bc,xx,o); extrude(gb,np.r_[np.c_[s*o,z-.05],np.c_[s*o,z-(.42 if t.kind=='pal' or t.h.pung else .54)][::-1]],.06,I['red' if t.h.paint=='dan' else 'pine'],T=frame((sx*(xx+.06),0,0),(0,1,0),(-1,0,0),(0,0,1)))
    if t.kind=='mat': return
    # hip ridges
    for k in range(t.N):
        cu,co,A,Bc=dims(t,k); W=rz(t,k); R3=W[:3,:3]; s0=(A-t.XG)*1.+.35 if t.kind=='pal' and k%2==0 else (Bc-t.XG)+.35 if t.kind=='pal' else Bc-t.inner[k%2]-.05 if t.kind=='lower' else min(A,Bc)-.05; s=np.linspace(max(1.2,s0),.18,8); O=Bc-s; X=A-s*(t.tn if t.N!=4 else 1); z=surf(t,A,Bc,X,O); ridge_cap(g,np.c_[X,-O,z+.02]@R3.T,w0*.8,hs*.86,m)
        hd=np.array([t.tn,-1.]); hd/=np.linalg.norm(hd); y=-(R3@np.r_[hd,0]); x=np.cross(y,(0,0,1)); at=lambda q:R3@np.array([A-q*(t.tn if t.N!=4 else 1),-(Bc-q),float(surf(t,A,Bc,A-q*(t.tn if t.N!=4 else 1),Bc-q))+hs*.86+.05])
        for i in range(t.h.orn): S.put(f'jap{i%4}',[frame(at(.40+i*.42),x,y,(0,0,1))@T(s=.72)])
        S.put('mangwa',[frame(at(.14)-[0,0,.16],x,y,(0,0,1))@T(s=.8)])
        if t.h.crest=='yongdu': S.put('yongdu',[frame(at(.40+t.h.orn*.42+.45 if t.h.orn else min(1.5,s0*.6)),x,y,(0,0,1))@T(s=.66)])
def open_gable(S,t,A,Bc,sx,xx,oe):
    """gabled end without wind boards: ridge purlin, a row of short rafters over the barge board, the underside of the roof"""
    g=S.g('gable'); H=lambda x,o:surf(t,A,Bc,x,o); x0=t.cu[-1]; z=float(H(xx,0))-.62; box(g,(sx*(x0+A-.42)/2,0,z),(A-.42-x0,.24,.26),0,I['frame']); box(g,(sx*(x0+.06),0,z-.24),(.16,.52,.16),0,I['frame'])
    for s in(-1,1):
        o=np.linspace(0,Bc-.5,7); u=np.array([x0-.05,A-.06]); q=np.stack([np.c_[np.full(7,sx*a),-s*o,H(np.full(7,a),o)-.13] for a in u]); grid(g,q,I['soffit'],flip=sx*s>0)
        for v in np.arange(.22,oe+.1,.27): m=float(H(A-.2,v)); d=float(H(A-.2,v+.05)-H(A-.2,v-.05))/.1; box(g,(0,0,0),(A-.05-xx,.085,.10),0,I['frame'],T=frame((sx*(A+xx)/2,-s*v,m-.10),(1,0,0),(0,-s/np.hypot(1,d),d/np.hypot(1,d)),(0,s*d/np.hypot(1,d),1/np.hypot(1,d))))
def tbox(g,W,x0,x1,o,z0,z1,d,mat,uvw=None):
    """beam whose outside carries a full-length painting"""
    h=z1-z0; pr=[(d/2,0),(-d/2,0),(-d/2,h),(d/2,h)]; ss=[0,d,d+h,2*d+h]; V=np.array([(x,-o+y,z0+z) for x in(x0,x1) for y,z in pr]); F=[];U=[]
    for j in range(4):
        q=(j+1)%4; F.append([j,4+j,4+q,q]); a,b=((0,1) if j==1 else (.02,.02) if j==0 else (.98,.98)); e=(x1-x0)/uvw if uvw else 1; U.append([(0,a),(e,a),(e,b),(0,b)])
    F+=[[0,3,2,1][::-1],[4,5,6,7]]; F[-2]=[3,2,1,0]; U+=[[(0,.5)]*4]*2; g.add(V@W[:3,:3].T,F,U,I[mat])
def jade_beam(bx,a,b,o,z0,z1,d,end=.36):
    """jade panels in dark green borders: one in the middle, one at each end, pale bands between them"""
    e=min(end,(b-a)*.2); bx(a,b,o,z0,z1,d,'greendk'); f=d/2+.004
    for u,v,m,k in((a,a+e,'jadepaint',.035),(b-e,b,'jadepaint',.035),(a+e+.17,b-e-.17,'jadepaint',.05),(a+e+.02,a+e+.05,'edgewhite',0),(b-e-.05,b-e-.02,'edgewhite',0),(a+e+.065,a+e+.115,'pink',0),(b-e-.115,b-e-.065,'pink',0),(a+e+.13,a+e+.15,'edgewhite',0),(b-e-.15,b-e-.13,'edgewhite',0)):
        for s in(-1,1): bx(u+k,v-k,o+s*f,z0+k,z1-k,.012,m)
def jade_ends(g,W,u,co,levels,out=.52,back=.40,th=.17):
    """beam ends that pass through a corner column, one above the other, each cut in two lobes with a white edge"""
    for z0,z1 in levels:
        h=z1-z0; lobe=lambda c,r:[(out+r*.62*np.cos(q),c+r*np.sin(q)) for q in np.linspace(-np.pi/2,np.pi/2,6)]; P_=[(-back,z0),*lobe(z0+h*.25,h*.25),*lobe(z0+h*.75,h*.25),(-back,z1)]
        extrude(g,P_,th,I['jadepaint'],edgef=lambda mid,n:I['edgewhite'] if n[0]>.05 else I['greendk'],T=W@frame((u,-co,0),(0,-1,0),(1,0,0),(0,0,1)))
CHB=((2.0,'chang4'),(3.18,'chang3'),(4.65,'chang0'),(5.78,'chang1'),(9,'chang2'))
def frame_of(S,t,face_letters):
    h=t.h; dan=h.paint=='dan'; g=S.g('frame'); red='red' if dan else 'pine'; r=t.cr; big=t.n>0
    for k in range(t.N):
        cu,co,A,Bc=dims(t,k); W=rz(t,k); R3=W[:3,:3].T; q=lambda x,o,z:np.array([x,-o,z])@R3; lets=face_letters(k,len(cu)-1); bx=lambda x0,x1,o,z0,z1,d,m:x1-x0>.02 and z1-z0>.01 and box(g,((x0+x1)/2,-o,(z0+z1)/2),(x1-x0,d,z1-z0),0,I[m],T=W)
        for u in cu[:-1]:
            zs=t.z0
            if h.stone_col and t.lower0: lathe(g,[(r*1.5,0),(r*1.25,h.stone_col)],4,I['stone'],c=q(u,co,t.z0),rot=np.pi/4+k*2*np.pi/t.N,smooth=False); zs=t.z0+h.stone_col
            elif not t.up and h.pads: lathe(g,[(r*1.75,-.02),(r*1.7,.05),(r*1.35,.12)],12,I['stone'],c=q(u,co,t.z0))
            lathe(g,[(r*1.03,.1 if zs==t.z0 and not t.up and h.pads else 0),(r*1.02,(t.zc0-zs)*.45),(r*.93,t.zc1-zs)],12,I[red],c=q(u,co,zs),cap=False)
        for i in range(len(cu)-1):
            a,b=cu[i],cu[i+1]; w=b-a-2*r+.04; nm=next(n for m,n in CHB if w<=m+1.0 or n=='chang2') if dan else 'pine'
            if not h.jade: tbox(g,W,a+r-.02,b-r+.02,co+.02,t.zc0,t.zc1,.22,nm)
            elif k%2==0: jade_beam(bx,a+r-.02,b-r+.02,co+.02,t.zc0,t.zc1,.20)
            else: bx(a+r,b-r,co-.05,t.zc0,t.zc1,.05,'ochrepanel')
            if h.floor and t.lower0: zf=t.z0+h.floor; bay(S,t,W,g,bx,a+r,b-r,co,letters(h,h.below or 'D')(k,len(cu)-1)[i],dan,(t.z0,zf-.08)); bay(S,t,W,g,bx,a+r,b-r,co,lets[i],dan,(zf+.14,t.zc0))
            else: bay(S,t,W,g,bx,a+r,b-r,co,lets[i],dan)
            if big: dn=['dori0','dori1','dori2','dori3','dori4'][int(np.argmin([abs(x-(b-a)) for x in(5.27,6.40,6.85,3.5,3.8)]))] if dan else 'pine'
            else: dn='green' if h.jade else 'doriS' if dan else 'pine'
            ex=(t.n*CH+.35 if t.N==4 else t.n*CH*t.tn) if t.kind not in('mat','cho') else (t.verge-.75 if t.kind=='mat' and k%2==0 else 0)
            if not(t.kind=='mat' and k%2): tbox(g,W,a-(ex if i==0 else 0),b+(ex if i==len(cu)-2 else 0),co+t.n*CH,t.zb,t.pur,.20 if big else .24,dn)
        e=(.45 if t.N==4 else 0)
        if h.floor and t.lower0:   # the upper floor runs out past the columns and is railed
            zf=t.z0+h.floor; o=co+BALC; x=cu[-1]+BALC; bx(cu[0]-.2,cu[-1]+.2,co+.02,zf-.10,zf+.14,.26,'green' if dan else 'pine'); bx(-x,x,co+BALC/2,zf+.02,zf+.12,BALC+.1,red); bx(-x,x,o,zf-.06,zf+.16,.10,red)
            for x0,x1 in(((-x,-h.gap[1]/2),(h.gap[1]/2,x)) if h.gap and h.gap[0]==k else ((-x,x),)):
                bx(x0,x1,o,zf+.72,zf+.80,.09,'green' if dan else 'pine'); bx(x0,x1,o,zf+.24,zf+.50,.04,'green' if dan else 'pine')
                for u in np.linspace(x0,x1,max(3,int((x1-x0)/.62))): bx(u-.035,u+.035,o+.03,zf+.1,zf+.74,.06,red)
        if h.core and t.lower0 and t.N==4 and len(cu)>3 and h.ny>2 and opened(h,k,cu):
            ci=-dims(t,k+1)[0][1]; zf=t.z0+h.floor+(.14 if h.floor else 0); cw=inner(h,k,cu); n=len(cw)-1; [bay(S,t,W,g,bx,cw[i]+(r if i else 0),cw[i+1]-(r if i<n-1 else 0),ci,(h.core*n)[i],dan,(zf,t.zc0)) for i in range(n)]
            for u in cw[1:-1] if len(cw)==len(cu) else cu[1:-2]: lathe(g,[(r,0),(r*.95,t.zc0-zf)],10,I[red],c=q(u,ci,zf),cap=False)
        if big: tbox(g,W,cu[0]-e,cu[-1]+e,co+.03,t.zc1,t.zp,.38,'pyeong' if dan else 'pine',2.4)
        if t.kind=='cho': bx(cu[0],cu[-1],co-.03,t.zc1,t.pur+.1,.10,'pinewall'); continue
        if t.kind=='mat' and k%2 and not h.pung:   # the same wall in sight: yellow panels on both sides of a short post
            A0,B0=dims(t,0)[2:]; top=lambda u:surf(t,A0,B0,co,np.abs(u))-.16; U=np.linspace(cu[0],cu[-1],9); V=np.r_[np.c_[U,np.full(9,-co+.05),np.full(9,t.zc1)],np.c_[U[::-1],np.full(9,-co+.05),top(U[::-1])]]; g.add(V@R3,[[i,i+1,16-i,17-i] for i in range(8)],None,I['ochrepanel' if dan else 'pinewall'],.5)
            z1=t.pur+.12
            if h.jade: jade_beam(bx,cu[0],cu[-1],co,t.zc1+.06,t.zb,.17,.44); bx(-.09,.09,co+.01,t.zc0,t.zc1+.06,.18,red); bx(-.08,.08,co,t.zb,float(top(0)),.15,red); continue
            bx(cu[0],cu[-1],co,z1-.13,z1,.16,red); bx(-.1,.1,co+.01,t.zc1,float(top(0)),.18,red); continue
        if t.kind=='mat' and k%2:   # gable wall above the tie beam
            bx(cu[0],cu[-1],co-.05,t.zc1,t.pur+.2,.06,'plaster' if dan else 'pinewall'); continue
        if h.bare: bx(cu[0],cu[-1],co-.02,t.zc1-.01,t.zb+.01,.14,'pine'); continue
        L=lambda u,m=1:W@frame((u,-co,t.zp),(1,0,0),(0,1,0),(0,0,t.kz))@T(s=(m,1,1)); C=[];CC=[]
        for i in range(len(cu)-1):
            a,b=cu[i],cu[i+1]; nb=max(1,int(round((b-a)/(1.55 if h.between is True else h.between)))-1) if h.between else 0; CC.append(a); C+=[a+(b-a)*j/(nb+1) for j in range(1,nb+1)]
        CC.append(cu[-1]); nm=f'cl{t.n}' if big else 'bh' if h.head=='beam' else 'ik'
        if C: S.put(nm,[L(u) for u in C])
        arm=(big or h.arms) and not h.jade; h.jade and [jade_ends(g,W,u,co,((t.zc0,t.zc1),(t.zc1+.05,t.zb))) for u in CC]; arm and S.put(nm+('c' if big else ''),[L(u) for u in CC]); [bx(u-.09,u+.09,co+.16,t.zp-.06,t.zp+.20,.62,'pine') for u in CC if not(arm or h.jade)]
        if arm and nm!='bh': hd=np.array([t.tn,-1.,0]); hd/=np.linalg.norm(hd); S.put(nm+('c' if big else ''),[W@frame((cu[-1],-co,t.zp),np.array([-hd[1],hd[0],0]),-hd*1.38,(0,0,t.kz))])
        # panels between the brackets
        ap=sorted(C+CC)
        for a,b in zip(ap[:-1],ap[1:]):
            w=b-a; V=np.array([(a,-co+.05,t.zp),(b,-co+.05,t.zp),(b,-co+.05,t.zb+.02),(a,-co+.05,t.zb+.02)]); g.add(V@R3,[[0,1,2,3]],[[(.5-w/2/1.36,0),(.5+w/2/1.36,0),(.5+w/2/1.36,1),(.5-w/2/1.36,1)]] if big else None,I['greendk' if h.jade else ('pobyeok' if big else 'plaster') if dan else 'pinewall'])
        if big:
            for lv in range(2,t.n+1): bx(cu[0],cu[-1],co,t.zp+(.13+lv*TH)*t.kz,t.zp+(.13+lv*TH)*t.kz+.13,.10,'green' if dan else 'pine')
            for j in range(t.n): bx(cu[0]-j*CH-.2,cu[-1]+j*CH+.2,co+(j+.5)*CH,t.zp+t.kz*(.13+(j+1.75)*TH),t.zp+t.kz*(.13+(j+1.75)*TH)+.015,CH,'armtop' if dan else 'pine')
        elif not t.kind=='mat' or 1:
            for i in range(len(cu)-1):     # flower block in the middle of each bay
                u=(cu[i]+cu[i+1])/2; bx(u-.22,u+.22,co+.03,t.zc1,t.zb,.12,'jadepaint' if h.jade else 'greendk' if dan else 'pine')
    bx=None
BALC=.62   # how far the railed floor of a two-storey pavilion stands out
def bay(S,t,W,g,bx,a,b,co,c,dan,z=None):
    z0,z1=z or (t.z0,t.zc0); red='red' if dan else 'pine'; gr='green' if dan else 'pine'
    if t.h.stone_col and t.lower0 and z is None: z0+=t.h.stone_col
    if c in'OP': return
    if c=='R':   # open bay with a railing
        bx(a,b,co+.02,z0+.62,z0+.70,.10,gr); bx(a,b,co,z0,z0+.10,.14,red); bx(a,b,co,z0+.12,z0+.40,.05,gr)
        for x in np.arange(a+.1,b,.55): bx(x-.03,x+.03,co+.03,z0+.1,z0+.64,.06,red)
        return
    if c=='J':   # window of a modern hall in stone: a masonry wall, two bronze lattice leaves in its middle and a transom above them
        h=z1-z0; u,v=a+(b-a)*.17,b-(b-a)*.17; p,m,q=z0+max(.3,h*.09),z0+h*.72,z1-h*.07; bx(a,b,co,z0,p,.30,'granite'); bx(a,u,co,p,z1,.26,'granite'); bx(v,b,co,p,z1,.26,'granite'); bx(u,v,co,q,z1,.26,'granite'); bx(u,v,co,m,m+h*.05,.28,'granite'); w=(v-u)/2
        S.put('grille',[W@frame((u+(i+.5)*w,-co-.02,l),(w,0,0),(0,1,0),(0,0,k-l)) for i in(0,1) for l,k in((p,m),)]); S.put('transom',[W@frame(((u+v)/2,-co-.02,m+h*.05),(v-u,0,0),(0,1,0),(0,0,q-m-h*.05))]); return
    if c=='T':   # board shutters of a gate tower, a white comma on a dark roundel in the middle of each leaf
        n=max(1,int(round((b-a)/.92))); w=(b-a)/n; bx(a,b,co,z0,z0+.12,.20,red); bx(a,b,co,z1-.10,z1,.20,red); bx(a,b,co-.02,z0+.12,z1-.10,.07,red)
        for i in range(n+1): bx(max(a,a+i*w-.05),min(b,a+i*w+.05),co+.02,z0+.12,z1-.10,.10,'reddk' if dan else 'pine')
        S.put('comma',[W@frame((a+(i+.5)*w,-co-.075,z0+(z1-z0)*.68),(1,0,0),(0,1,0),(0,0,1))@T(s=min(w*.40,(z1-z0)*.25)) for i in range(n)]); return
    if c=='U':   # square panels of a gate tower, a three-armed swirl on a green ground in each
        n=max(1,int(round((b-a)/1.3))); w=(b-a)/n; e=min(w*.77,(z1-z0)*.53); m=z0+(z1-z0)*.66; bx(a,b,co,z0,z0+.12,.20,red); bx(a,b,co-.02,z0+.12,z1,.07,red); bx(a,b,co+.01,m-e/2-.14,m-e/2-.03,.12,red); bx(a,b,co+.01,m+e/2+.03,m+e/2+.14,.12,red)
        for i in range(n+1): bx(max(a,a+i*w-.06),min(b,a+i*w+.06),co+.02,z0+.12,z1,.12,'reddk' if dan else 'pine')
        for i in range(n): bx(a+(i+.5)*w-e/2,a+(i+.5)*w+e/2,co+.01,m-e/2,m+e/2,.03,'copper' if dan else 'pine')
        S.put('swirl',[W@frame((a+(i+.5)*w,-co-.045,m),(1,0,0),(0,1,0),(0,0,1))@T(s=e*.42) for i in range(n)]); return
    if c=='V':   # library wall: slatted openings in two rows for air
        bx(a,b,co,z0,z0+.16,.2,red); H=z1-z0-.16
        for lo,hi in((.10,.40),(.52,.92)):
            p,q=z0+.16+H*lo,z0+.16+H*hi; u,v=a+(b-a)*.16,b-(b-a)*.16; bx(u,v,co-.05,p,q,.03,'dark'); bx(u,v,co+.02,p-.1,p,.14,red); bx(u,v,co+.02,q,q+.1,.14,red)
            for x in np.arange(u+.06,v,.17): bx(x-.035,x+.035,co+.02,p,q,.07,red)
        bx(a,b,co-.06,z0+.16,z1,.06,'plaster' if dan else 'pinewall'); bx(a,b,co,z1-.05,z1,.16,red); return
    if c=='W':
        d=min(1.15,(z1-z0)*.36); bx(a,b,co,z0,z0+.16,.22,red); bx(a,b,co-.02,z0+.16,z0+d,.20,'brickwall' if dan or t.h.bare else 'pinewall'); bx(a,b,co,z0+d,z0+d+.14,.20,red); bx(a,b,co-.03,z0+d+.14,z1,.10,'plaster' if dan else 'pinewall'); bx((a+b)/2-.07,(a+b)/2+.07,co,z0+d+.14,z1,.15,red); return
    if c=='L':   # shrine gate wall: three rows of yellow panels in a red frame over a stone sill
        if t.h.stone_col and t.lower0 and z is None: bx(a-.1,b+.1,co-.02,z0-t.h.stone_col,z0,.20,'granite')
        H=z1-z0; e=[z0+.07,z0+H*.40,z0+H*.80,z1-.04]; bx(a,b,co-.05,z0,z1,.05,'ochrepanel' if dan else 'pinewall'); [bx(a,b,co,y-.07,y+.07,.18,red) for y in e]
        for p,q in zip(e[:-1],e[1:]):   # a thin dark line runs round every panel
            u,v,p,q=a+.08,b-.08,p+.13,q-.13; [bx(*s,co-.02,*w,.012,'dark') for s,w in(((u,v),(p,p+.014)),((u,v),(q-.014,q)),((u,u+.014),(p,q)),((v-.014,v),(p,q)))]
        return
    if c=='S':   # fireproof wall towards a lane: field stones, brick courses above them, a slatted window high up
        h1,h2=(z1-z0)*.40,(z1-z0)*.56; bx(a,b,co+.03,z0-.02,z0+h1,.30,'fieldstone'); bx(a,b,co+.02,z0+h1,z0+h2,.26,'brickwall'); bx(a,b,co,z0+h2,z0+h2+.13,.22,red); bx(a,b,co-.03,z0+h2+.13,z1,.10,'plaster' if dan else 'pinewall'); bx(a,b,co,z1-.05,z1,.16,red); u,v=a+(b-a)*.30,b-(b-a)*.30; p,q=z0+h2+.28,z1-.22
        if q-p>.25: bx(u,v,co+.025,p,q,.03,'dark'); bx(u-.06,v+.06,co+.03,p-.08,p,.12,red); bx(u-.06,v+.06,co+.03,q,q+.08,.12,red); [bx(x-.025,x+.025,co+.05,p,q,.05,red) for x in np.arange(u+.05,v,.15)]
        return
    if c in 'AK':   # town house wall towards a lane: squared stones in white mortar, a meander on brick above them, windows under the eaves
        h=z1-z0; h0,h1,h2=(0,.46,.60) if c=='A' else (.14,.44,.60); u,v=a+(b-a)*.12,b-(b-a)*.12; p,q=z0+h*h2+.18,z1-.12
        h0 and bx(a,b,co+.05,z0-.02,z0+h*h0,.34,'stone'); bx(a,b,co+.02,z0+h*h0-.02,z0+h*h1,.30,'plaster'); bx(a,b,co+.03,z0+h*h1,z0+h*h2,.30,'brickwall' if c=='A' else 'brickred'); bx(a,b,co+.05,z0+h*h2,z0+h*h2+.09,.34,'stone'); bx(a,b,co-.03,z0+h*h2+.09,z1,.10,'plaster' if dan else 'pinewall'); bx(a,b,co,z1-.05,z1,.16,red)
        n,m=max(1,int(round((b-a)/1.05))),max(1,int(round(h*(h1-h0)/.42))); w,k=(b-a)/n,h*(h1-h0)/m; S.put('sago',[W@frame((a+(i+.5)*w,-co-.17,z0+h*h0+j*k),(w,0,0),(0,1,0),(0,0,k)) for i in range(n) for j in range(m)])
        n=max(1,int(round((b-a-.1)/.5))); w=(b-a-.1)/n; S.put('meander',[W@frame((a+.05+(i+.5)*w,-co-.18,z0+h*h1+.03),(w,0,0),(0,1,0),(0,0,h*(h2-h1)-.06)) for i in range(n)])
        bx(u-.06,v+.06,co+.03,p-.08,p,.12,red); bx(u-.06,v+.06,co+.03,q,q+.08,.12,red); n=max(2,int(round((v-u)/.62))); w=(v-u)/n; [bx(u+i*w-.04,u+i*w+.04,co+.03,p,q,.12,red) for i in range(n+1)]
        if c=='K': S.put('leafh',[W@frame((u+(i+.5)*w,-co-.03,p),(w-.08,0,0),(0,1,0),(0,0,q-p)) for i in range(n)])
        else: bx(u,v,co+.025,p,q,.03,'dark'); [bx(x-.02,x+.02,co+.05,p,q,.05,red) for x in np.arange(u+.05,v,.17)]
        return
    if c=='Q':   # street gate with two stone steps down to the lane
        o=co+t.cor-.55; [bx((a+b)/2-w/2,(a+b)/2+w/2,o+.17+.30*i,z0-1.9,z0-.24*(i+1),.34,'stone') for i,w in enumerate((1.7,1.9))]; c='G'
    if c in'GB':   # B is the unpainted plank gate of a dwelling
        bx(a,b,co,z0,z0+.18,.24,red); H=min(z1-z0-.2,3.6); n=2; w=(b-a)/n
        for j in range(n): bx(a+j*w+.02,a+(j+1)*w-.02,co-.02,z0+.18,z0+H,.08,'plank' if c=='G' and t.h.arms else 'pine')
        bx(a,b,co,z0+H,z0+H+.16,.20,red)
        for x in np.arange(a+.12,b-.05,.24): bx(x-.03,x+.03,co,z0+H+.16,z1,.06,red)
        return
    if c in'YE':   # Y: a barred window high in a limewashed wall, E: an open doorway framed in the same wall
        H=z1-z0; u,v=(a+(b-a)*.09,b-(b-a)*.09) if c=='Y' else (a+(b-a)*.17,b-(b-a)*.17); p=z0+(H*.46 if c=='Y' else 0); q=z1-H*(.10 if c=='Y' else .09); pl=lambda x0,x1,za,zb:bx(x0,x1,co-.04,za,zb,.12,'stucco')
        pl(a,u,z0,z1); pl(v,b,z0,z1); pl(u,v,q,z1); bx(u-.02,u+.12,co,p,q,.20,red); bx(v-.12,v+.02,co,p,q,.20,red); bx(u,v,co,q-.13,q+.02,.20,red)
        if c=='Y':
            pl(u,v,z0+.1,p); bx(a,b,co,z0,z0+.14,.22,red); bx(u,v,co,p-.02,p+.12,.20,red); bx(u,v,co-.13,p,q,.03,'dark')
            for x in np.linspace(u+.2,v-.2,max(4,round((v-u)/.17))): bx(x-.032,x+.032,co-.02,p,q,.06,red)
        else: bx(u,v,co,z0,z0+.12,.24,red); bx(u,v,co-.05,q-.62,q-.13,.05,'plank')
        return
    s=.30 if c=='D' else min(1.0,(z1-z0)*.30); bx(a,b,co,z0,z0+.14,.22,red)
    if c=='N': bx(a,b,co-.02,z0+.14,z0+s,.16,'brickwall' if dan or t.h.bare else 'pinewall')
    elif s>.2: bx(a,b,co-.01,z0+.14,z0+s-.02,.08,gr)
    bx(a,b,co,z0+s-.10,z0+s,.20,red); H=z1-z0-s; tr=H>2.75; hd=min(2.5,H-.66) if tr else H-.06
    n=max(2,int(round((b-a)/1.05))); n=n if n%2==0 or n==3 else n+1; f=.09; bx(a,a+f,co,z0+s,z1,.16,red); bx(b-f,b,co,z0+s,z1,.16,red); w=(b-a-2*f)/n; kn='leaf1' if dan else 'leafh'; at=lambda j:a+f+(j+.5)*w
    S.put(kn,[W@frame((at(j),-co,z0+s+.01),(w-.01,0,0),(0,1,0),(0,0,hd)) for j in range(n)])
    if tr: bx(a,b,co,z0+s+hd+.01,z0+s+hd+.13,.18,red); S.put('trans1' if dan else 'leafh',[W@frame((at(j),-co,z0+s+hd+.14),(w-.01,0,0),(0,1,0),(0,0,z1-z0-s-hd-.18)) for j in range(n)])
    bx(a,b,co,z1-.05,z1,.16,red)
def ashlar(g,W,x0,x1,y0,y1,z0,z1,mat='ashlar',top='slab'):
    """stone block with metric uv on every side so the joints are drawn in place"""
    c=[(x0,y0),(x1,y0),(x1,y1),(x0,y1)]; s=0
    for i in range(4):
        a,b=np.array(c[i]),np.array(c[(i+1)%4]); L=np.linalg.norm(b-a); V=np.array([(*a,z0),(*b,z0),(*b,z1),(*a,z1)]); g.add(V@W[:3,:3].T+W[:3,3],[[0,1,2,3]],[[(s,z0),(s+L,z0),(s+L,z1),(s,z1)]],I[mat],.5); s+=L+.37
    V=np.array([(*p,z1) for p in c]); g.add(V@W[:3,:3].T+W[:3,3],[[0,1,2,3]],None,I[top],.5)
def podium(S,t,h,W=np.eye(4)):
    g=S.g('podium'); ex=t.cor-.55 if h.sides==4 else 1.0; X,Y=h.w/2+(ex if h.roof!='mat' else 1.0),h.d/2+ex; b=h.base
    if h.sides!=4:
        n=h.sides; lathe(g,[((Y)/np.cos(np.pi/n),0),((Y)/np.cos(np.pi/n),b)],n,I['stone'],rot=np.pi/n-np.pi/2,smooth=False); lathe(g,[(Y/np.cos(np.pi/n),-1.6),(Y/np.cos(np.pi/n),0)],n,I['stone'],rot=np.pi/n-np.pi/2,smooth=False); return
    ashlar(g,W,-X+.05,X-.05,-Y+.05,Y-.05,-2.6,b-.16); 
    for a0,a1,b0,b1 in((-X,X,-Y,Y),): ashlar(g,W,a0,a1,b0,b1,b-.16,b,'stone','slab')
    if h.stair and b>.25:
        lo=h.down; m=max(1,int(round((b+lo)/.19))); wd=(t.cu[-1]*2/len(t.cu[:-1]))*1.02; pos=[0] if h.stair==1 else [-t.cu[-1]*.62,0,t.cu[-1]*.62]
        for sg in((-1,) if h.stair<4 else (-1,1)):
            for u in pos:
                for i in range(m): z=(b+lo)*(1-(i+1)/(m+1)); box(g,(u,sg*(Y+.16+.33*i),z/2-.1-lo),(wd,.36,z+.2),0,I['stone'],T=W)
                for s in(-1,1): Q=np.array([(0,-.1-lo),(.33*(m+.7),-.1-lo),(.33*(m+.7),.10-lo),(0,b)]); extrude(g,Q,.26,I['stone'],T=W@frame((u+s*(wd/2+.14),sg*Y,0),(0,sg,0),(1,0,0),(0,0,1)))
def opened(h,k,cu):
    """is this side of the hall an open or railed gallery?"""
    return any(c in 'OR' for c in letters(h)(k,len(cu)-1))
def inner(h,k,cu):
    """columns the wall behind a gallery spans: up to the outer walls when the sides next to it are closed"""
    return cu[1:-1] if any(c in 'OR' for c in letters(h)(k+1,1)) else cu
def letters(h,all_=''):
    f=h.front or 'D'*h.nx; b=h.back or 'W'*h.nx; s=h.side or 'W'*h.ny
    if all_: f=b=s=all_
    def get(k,n): v={0:f,2:b}.get(k,s.split('|')[-1 if k==3 else 0]) if h.sides==4 else f; return (v*n)[:n]   # side 'LL|OO': right and left differ
    return get
def curve(S,h):
    """lay a straight hall round an arc, its front on the outer side"""
    c=h.bend-h.d/2
    def to(p): a=p[...,0]/c; r=c-p[...,1]; return np.stack([r*np.sin(a),c-r*np.cos(a),p[...,2]],-1),a
    for m in S.m.values(): m.v=[to(np.asarray(v,float))[0] for v in m.v]
    for n,Ts in S.inst.items():
        A=np.concatenate(Ts); o,a=to(A[:,:3,3]); R=np.zeros((len(a),3,3)); R[:,0,0]=R[:,1,1]=np.cos(a); R[:,0,1]=-np.sin(a); R[:,1,0]=np.sin(a); R[:,2,2]=1; A[:,:3,:3]=R@A[:,:3,:3]; A[:,:3,3]=o; S.inst[n]=[A]
    return S
def build(h):
    S=Scene(); T_=tiers(h); lo=T_[0]
    if h.podium and h.base>0: podium(S,lo,h)
    for t in T_:
        if t.kind=='cho': straw(S.g('tiles'),t,True)
        else: tiles(S,t); eaves(S,t); ridges(S,t)
        frame_of(S,t,letters(t.h))
    g=S.g('inner')
    for t in T_:
        if t.N==4: box(g,(0,0,t.zb-.05),(t.h.w-.2,t.h.d-.2,.08),0,I['dark'])
        if t.h.floor and t.lower0 and set(t.h.below or '')=={'O'}: pass
        elif t.h.floor and t.lower0 and 'P' in (t.h.below or ''):   # posts under the whole floor
            h=t.h; box(g,(0,0,t.z0+h.floor-.06),(h.w-.2,h.d-.2,.12),0,I['pine']); cu,cv=dims(t,0)[0],dims(t,1)[0]
            for x in cu[1:-1]:
                for y in cv[1:-1]:
                    k=min(h.stone_col,h.floor-.1); k and lathe(g,[(t.cr*1.5,0),(t.cr*1.25,k)],4,I['stone'],c=(x,y,t.z0),rot=np.pi/4,smooth=False); h.floor-k>.3 and lathe(g,[(t.cr,0),(t.cr,h.floor-k)],10,I['red' if h.paint=='dan' else 'pine'],c=(x,y,t.z0+k),cap=False)
        elif t.h.floor and t.lower0: box(g,(0,0,t.z0+t.h.floor/2),(t.h.w-1,t.h.d-1,t.h.floor-.2),0,I['dark'])
        elif t.h.core and t.lower0: pass
        elif not set('OE')&set(letters(t.h)(0,1)+(t.h.front or '')) and 'R' not in letters(t.h)(0,1): 
            for sx,sy in((1,0),(0,1)): 
                for s in(-1,1): t.N==4 and box(g,(sx*s*(t.h.w/2-.5),sy*s*(t.h.d/2-.5),(t.z0+t.zc1)/2),(t.h.w-1 if sy else .05,t.h.d-1 if sx else .05,t.h.col),0,I['dark'])
    S.tiers=T_; libs(S); return curve(S,h) if h.bend else S
def cend(n=8):
    m=M(); a=np.arange(n)/n*2*np.pi; R=RT*1.06; V=np.r_[[[0,-.03,0]],np.c_[R*np.cos(a),np.full(n,-.028),R*np.sin(a)],np.c_[R*np.cos(a),np.full(n,.05),R*np.sin(a)]]; F=[[0,1+j,1+(j+1)%n] for j in range(n)]+[[1+j,1+n+j,1+n+(j+1)%n,1+(j+1)%n] for j in range(n)]; return m.add(V,F,None,I['tile'],.5)
def kend():
    m=M(); u=np.linspace(-1,1,4); V=np.r_[np.c_[u*.155,np.full(4,-.01),.055*u**2+.004],np.c_[u*.16,np.full(4,-.03),.05*u**2-.10*np.cos(u*1.3)]]; return m.add(V,[[j+4,j+5,j+1,j] for j in range(3)],None,I['tilec'],.5)
def mangwa():
    m=M(); a=np.linspace(0,np.pi,7); P_=np.r_[np.c_[np.cos(a)*.16,np.sin(a)*.17+.02],[(-.13,-.16),(0,-.22),(.13,-.16)]]; return extrude(m,P_,.05,I['tile'],T=T((0,-.06,0),rx=-.25))
def wing():
    """wing bracket: two carved tongues, a short arm and the capital"""
    m=M(); g=I['green']
    for k,z in((0,-.30),(1,-.02)):
        o=.42+.10*k; pr=cat([(-.45,0),(o-.2,0)],bez((o-.2,0),(o+.02,-.06),(o+.16,-.06),(o+.26,.03 if k==0 else .10)),bez((o+.26,.03 if k==0 else .10),(o+.10,.05),(o+.02,.12),(o-.10,.20)),[(-.45,.22)]); i0=len(m.f); extrude(m,pr,.11,I['ikg'],edgef=lambda mid,n:I['tongue'] if n[0]>.05 else I['armtop'],T=P.out_T(z)); lo,hi=pr.min(0),pr.max(0)
        for i in range(i0,len(m.f)): m.uv[i]=(np.asarray(m.uv[i])-lo)/(hi-lo) if m.mat[i]==I['ikg'] else np.asarray(m.uv[i])*[2,9]
    box(m,(0,0,.06),(.34,.34,.13),0,I['blue']); extrude(m,P.arm_profile(.42),.10,I['ikg'],T=T((0,0,.12))); 
    for i in range(len(m.f)): m.uv[i]=np.clip(m.uv[i],-4,4)
    return m
def beamhead():
    """plain dwelling: a small capital and the squared end of the cross beam"""
    m=M(); box(m,(0,0,.05),(.30,.30,.10),0,I['pine']); extrude(m,[(-.30,.10),(.30,.10),(.36,.17),(.36,.33),(.30,.39),(-.30,.39)],.17,I['pine'],T=P.out_T(0)); return m
CL={}
def cluster(n,col):
    """bracket set with n outward steps"""
    if (n,col) in CL: return CL[(n,col)]
    m=M(); lw=.24 if col else .19; g,b=I['green'],I['blue']
    def cap(c,w,h,mat):
        x,y,z=c; a,b_=w/2*.62,w/2; V=np.array([[sx*r,sy*r,zz] for r,zz in((a,0),(b_,h*.55),(b_,h)) for sx,sy in((-1,-1),(1,-1),(1,1),(-1,1))])+[x,y,z]; sd=I['soro'] if mat==g else I['judu']; zf=(0,.55,1.); m.add(V,[[8,9,10,11]]+[[l*4+j,l*4+(j+1)%4,l*4+4+(j+1)%4,l*4+4+j] for l in range(2) for j in range(4)],[[(0,0),(1,0),(1,1),(0,1)]]+[[(0,zf[l]),(1,zf[l]),(1,zf[l+1]),(0,zf[l+1])] for l in range(2) for j in range(4)],[mat]+[sd]*8)
    cap((0,0,0),.46 if not col else .52,.20,b)
    def sal(k):   # outward arm of tier k, last one curls up
        if k<n: return P.sal_profile(k)
        r=P.sal_profile(3).copy(); return np.c_[np.where(r[:,0]>-.5,r[:,0]-(3-n)*CH,r[:,0]),r[:,1]]
    for k in range(n+1):
        z=.13+k*TH
        for j in range(0,k+1):
            if k-j>1: continue
            sh=(k-j)%2==0; nm='arm_s' if sh else 'arm_l'; hl=.40 if sh else .55; i0=len(m.f); extrude(m,P.arm_profile(hl),.125,I[nm],edge=b,edgef=lambda mid,nn:I['tongue'] if nn[1]<-.97 else I['armund'] if nn[1]<.3 else I['armtop'],T=T((0,-j*CH,z))); P.fituv(m,nm,i0,.125)
            for sx in(-1,1): cap((sx*(hl-.10),-j*CH,z+.158),.19,.085,g)
        i0=len(m.f); nm=f'sal{min(k,3) if k<n else 3}'; pr=sal(k); o=(k+1)*CH if k<n else n*CH; extrude(m,pr,.135 if not col else .17,I[nm],edgef=lambda mid,nn,o=o,k=k:(I['tip'] if k<n and mid[0]>o+.33 else I['tongue']) if nn[1]<.35 or mid[0]>o+.36 else I['armtop'],T=P.out_T(z)); lo,hi=pr.min(0),pr.max(0)
        for i in range(i0,len(m.f)):
            if m.mat[i]==I[nm]: m.uv[i]=(np.asarray(m.uv[i])-lo)/(hi-lo)
            elif m.mat[i] in(I['tongue'],I['tip']): m.uv[i]=np.asarray(m.uv[i])*[2,1/.15]
        if k<n: cap((0,-(k+1)*CH,z+.158),.19,.085,g)
    if col:
        z=.13+(n+1)*TH; w,y,e=((.22,.14,.62),(.30,.22,.82),(.42,.30,1.))[n-1]; y+=n*CH; V=np.array([(sx*w/2*s,-yy,z+dz*e) for s,dz in((.86,.0),(1,.08),(1,.36),(.82,.46)) for sx,yy in((-1,y),(1,y),(1,n*CH-.1),(-1,n*CH-.1))]); F=[];U=[]
        for l in range(3):
            for j in range(4): q=(j+1)%4; F.append([l*4+j,l*4+q,l*4+4+q,l*4+4+j]); U.append([(l*.2,0),(l*.2,1),(l*.2+.2,1),(l*.2+.2,0)])
        m.add(V,F+[[12,13,14,15],[3,2,1,0]],U+[[(0,.1)]*4]*2,I['tongue'])
        i0=len(m.f); pr=P.ancho_profile(); extrude(m,pr*[.8,.8],.15,I['ancho'],edgef=lambda mid,nn:I['tongue'] if nn[0]>-.2 else I['armtop'],T=P.out_T(-.30)); lo,hi=pr.min(0)*.8,pr.max(0)*.8
        for i in range(i0,len(m.f)): m.uv[i]=(np.asarray(m.uv[i])-lo)/(hi-lo) if m.mat[i]==I['ancho'] else np.asarray(m.uv[i])*[2,6]
    CL[(n,col)]=m; return m
def panel(mat):
    """unit door leaf: x -0.5..0.5, z 0..1"""
    m=M(); m.add([(-.5,-.035,0),(.5,-.035,0),(.5,-.035,1),(-.5,-.035,1)],[[0,1,2,3]],[[(0,0),(1,0),(1,1),(0,1)]],I[mat],.5); m.add([(-.5,.035,0),(.5,.035,0),(.5,.035,1),(-.5,.035,1)],[[3,2,1,0]],[[(0,0),(1,0),(1,1),(0,1)]],I[mat],.5); return m
def comma():
    """white comma of unit radius curling round a dark one, front at y=0"""
    m=M(); a=np.radians(np.linspace(38,352,20)); u=np.linspace(0,1,20); r=.96-.60*u**.8; q=np.c_[np.cos(a),np.sin(a)]; o=q*.96; n=q*r[:,None]; m.add([(x,0,z) for x,z in o]+[(x,0,z) for x,z in n],[[i,i+1,21+i,20+i][::-1] for i in range(19)],None,I['white'],.5)
    c=(o[-1]+n[-1])/2; w=np.linalg.norm(o[-1]-n[-1])/2; t=np.radians(-8)+np.linspace(0,np.pi,8); m.add([(c[0]+np.cos(x)*w,0,c[1]+np.sin(x)*w) for x in t],[list(range(8))],None,I['white'],.5)
    p=np.r_[n[4:],[(.30,.34),(.52,.62)]]; k,_=tri(p); m.add(np.c_[p[:,0],np.full(len(p),.04),p[:,1]],[[int(x) for x in (f if np.cross(p[f[1]]-p[f[0]],p[f[2]]-p[f[0]])>0 else f[::-1])] for f in k],None,I['dark'],.5); return m
def swirl():
    """three commas of white, red and blue chasing each other round a centre, front at y=0"""
    m=M(); u=np.linspace(0,1,9)
    for k,c in enumerate(('edgewhite','orangered','navy')):
        a=np.radians(90+120*k)+u*2.5; r=.96-.62*u**1.4; w=.03+.44*np.sin(np.pi*np.minimum(u*.62+.0,1)); o=np.c_[np.cos(a)*r,np.sin(a)*r]; i=np.c_[np.cos(a)*(r-w),np.sin(a)*(r-w)]; m.add([(x,-.004*k,z) for x,z in o]+[(x,-.004*k,z) for x,z in i],[[j,9+j,10+j,j+1] for j in range(8)],None,I[c],.5)
    return m
def grille(cells=5,ratio=2.7):
    """window leaf with a slanting lattice of thin bars in front of the glass: x -0.5..0.5, z 0..1. ratio: height over width once it is placed"""
    m=M(); e=.05; f=e/ratio; m.add([(-.5,.02,0),(.5,.02,0),(.5,.02,1),(-.5,.02,1)],[[0,1,2,3]],[[(0,0),(1,0),(1,1),(0,1)]],I['glass'],.5)
    for x0,x1,z0,z1 in((-.5,-.5+e,0,1),(.5-e,.5,0,1),(-.5+e,.5-e,0,f),(-.5+e,.5-e,1-f,1)): box(m,((x0+x1)/2,-.01,(z0+z1)/2),(x1-x0,.07,z1-z0),0,I['bronze'])
    d=1/cells/ratio; X,t=.5-e,.011*1.414/ratio*1.6
    for s in(-1,1):
        for c in np.arange(-.5/ratio,1+.5/ratio,d):
            x=np.array([-X,X]); z=c+s*x/ratio; k=[(f-c)*ratio*s,(1-f-c)*ratio*s]; x=np.clip(x,max(-X,min(k)),min(X,max(k)))
            if x[1]-x[0]<.04: continue
            z=c+s*x/ratio; m.add([(x[0],-.012,z[0]-t),(x[1],-.012,z[1]-t),(x[1],-.012,z[1]+t),(x[0],-.012,z[0]+t)],[[0,1,2,3]],[[(0,0),(1,0),(1,.05),(0,.05)]],I['bronze'],.5)
    return m
def sago():
    """squared stones standing out of a mortared wall, two courses with broken joints: x -0.5..0.5, z 0..1"""
    m=M(); e,f,o=.016,.045,.03
    for z,xs in((0.,(-.5,-.3,-.1,.1,.3,.5)),(.5,(-.5,-.4,-.2,0.,.2,.4,.5))):
        for l,r in zip(xs[:-1],xs[1:]):
            l,r,p,q=l+e,r-e,z+f,z+.5-f; V=[(l,0,p),(r,0,p),(r,0,q),(l,0,q),(l+.012,-o,p+.03),(r-.012,-o,p+.03),(r-.012,-o,q-.03),(l+.012,-o,q-.03)]; uv=lambda k:[(V[i][0]*1.05+(0 if z else .4),V[i][2]*.42) for i in k]
            F=[[4,5,6,7],[0,1,5,4],[1,2,6,5],[2,3,7,6],[3,0,4,7]]; m.add(V,F,[uv(k) for k in F],I['granite'],.5)
    return m
def meander():
    """one turn of the key pattern laid in white on a band of brick: x -0.5..0.5, z 0..1"""
    m=M(); t=.045; bar=lambda x0,x1,z0,z1:box(m,((x0+x1)/2,-.006,(z0+z1)/2),(x1-x0,.016,z1-z0),0,I['plaster'])
    bar(-.5,.5,.02,.13); bar(-.45,-.45+2*t,.13,.98); bar(-.45,.33,.87,.98); bar(.33-2*t,.33,.30,.87); bar(-.18,.33,.30,.41); bar(-.18,-.18+2*t,.41,.70); bar(-.18,.10,.59,.70); return m
PLAIN={}
def plain(m):
    """same member in bare timber"""
    q=M(); q.__dict__.update({k:list(v) if isinstance(v,list) else v for k,v in m.__dict__.items()}); q.mat=[I['pine'] if a not in(I['tile'],I['tilec'],I['stone']) else a for a in m.mat]; return q
def straw(g,t,fine):
    """thatched roof: bundles of straw laid thick over a low dome, tied down with rope, a braided ridge on top"""
    X,Y=t.h.w/2+t.cor,t.h.d/2+t.cor; X,Y,turn=(X,Y,False) if X>=Y else (Y,X,True); r=np.random.default_rng(int(t.h.w*100+t.h.d*7)); H=Y*.62; z0=t.pur+.26-H*1.42*(t.cor/Y); e=max(0.,X-Y*.80)
    c,p=min(1.0,Y*.45),(.30 if fine else 1.1); arc=np.linspace(0,np.pi/2,8 if fine else 4); side=lambda L:max(2,int(round(L/p))); xs=np.linspace(-(X-c),X-c,side(2*(X-c))+1)[1:-1]; ys=np.linspace(-(Y-c),Y-c,side(2*(Y-c))+1)[1:-1]
    q=lambda cx,cy,a0:np.c_[cx+c*np.cos(a0+arc),cy+c*np.sin(a0+arc)]; edge=np.vstack([q(X-c,Y-c,0),np.c_[xs[::-1],xs*0+Y],q(-X+c,Y-c,np.pi/2),np.c_[ys*0-X,ys[::-1]],q(-X+c,-Y+c,np.pi),np.c_[xs,xs*0-Y],q(X-c,-Y+c,-np.pi/2),np.c_[ys*0+X,ys]]); m=len(edge); n=11 if fine else 4
    top=np.c_[np.clip(edge[:,0],-e,e),edge[:,1]*.03]; P2=lambda q,z:np.c_[q[:,1],q[:,0],z] if turn else np.c_[q,z]; wob=(r.normal(0,.018,(n,m)) if fine else np.zeros((n,m))); wob[-1]=0
    L=np.r_[0,np.cumsum(np.linalg.norm(np.roll(edge,-1,0)-edge,axis=1))]; at=lambda u:edge*(1-u)+top*u; hh=lambda u:z0+H*(1.42*u-.42*u*u); cl=lambda q:np.vstack([q,q[:1]]); U=np.linspace(0,1,n); Z=np.stack([cl(P2(at(u),hh(u)+wob[i])) for i,u in enumerate(U)]); uv=np.stack([np.stack([L,np.full(m+1,u*Y*1.2)],1) for u in U]); grid(g,Z,I['thatch'],uv=uv,flip=turn)
    k=lambda d:edge*np.array([1-d/X,1-d/Y]); drop=r.uniform(-.04,.04,m) if fine else np.zeros(m); Q=np.stack([Z[0],cl(P2(k(-.05),z0-.12+wob[0])),cl(P2(k(.08),z0-.30+drop)),cl(P2(k(t.cor*.94),np.full(m,t.pur-.04)))]); grid(g,Q[:3],I['thatch'],uv=np.stack([np.stack([L,np.full(m+1,-.13*i)],1) for i in range(3)]),flip=not turn); grid(g,Q[2:],I['pine'],flip=not turn)
    if fine:
        rope=[(-.011,-.01),(.011,-.01),(.011,.016),(-.011,.016)]
        for u in np.arange(.06,.93,.115): sweep(g,rope,cl(P2(at(u),np.full(m,hh(u)+.016))),I['thatch'])
        V=np.linspace(0,.97,9); A=np.stack([P2(at(v),np.full(m,hh(v)+.018)) for v in V])
        for i in range(0,m,2): sweep(g,rope,A[:,i],I['thatch'])
    x=np.linspace(-e-.45,e+.45,11 if fine else 3); sweep(g,[(-.46,-.20),(-.24,.10),(0,.20),(.24,.10),(.46,-.20)],P2(np.c_[x,x*0],hh(1)-.03-.22*(abs(x)/(e+.45))**4),I['thatch'])
def libs(S):
    mk=dict(cend=cend,kend=kend,mangwa=mangwa,rafter=P.rafter,buyeon=P.buyeon,ik=wing,bh=beamhead,leaf1=lambda:panel('door_leaf'),trans1=lambda:panel('door_trans'),leafh=lambda:panel('door_han'),comma=comma,swirl=swirl,sago=sago,meander=meander,grille=grille,transom=lambda:grille(12,.2))
    for n in(1,2,3): mk[f'cl{n}']=lambda n=n:cluster(n,False); mk[f'cl{n}c']=lambda n=n:cluster(n,True)
    pl=getattr(S,'plain',False)
    for n in S.inst:
        if n in mk: S.lib[n]=('m',mk[n]())
    return S
def make(h):
    S=build(h)
    if h.paint!='dan':
        for n in('rafter','buyeon','ik'):
            if n in S.inst: S.inst[n+'_p']=S.inst.pop(n); S.lib[n+'_p']=('m',plain(S.lib.pop(n)[1]))
        keep={I[x] for x in('tile','tilec','stone','ashlar','slab','ridgetile','plaster','pine','pinewall','dark','brickwall','plank','clay','thatch','fieldstone','sagoe','brickred')}
        for m in S.m.values(): m.mat=[a if a in keep else I['pine'] for a in m.mat]
    return earthen(S) if h.roof=='cho' else kept(S,h)
def kept(S,h):
    if not h.keep: return S
    a,b=h.keep
    for m in S.m.values():
        if not m.v: continue
        V=np.concatenate(m.v); i=[k for k,f in enumerate(m.f) if V[f,0].max()>a and V[f,0].min()<b]; V[:,0]=V[:,0].clip(a,b); m.v=[V]
        for n in('f','uv','mat','rnd','sm'): q=getattr(m,n); setattr(m,n,[q[k] for k in i])
    for n,L in S.inst.items(): L=np.concatenate(L); S.inst[n]=[L[(L[:,0,3]>a)&(L[:,0,3]<b)]]
    S.inst={n:L for n,L in S.inst.items() if len(L[0])}; return S
def earthen(S):
    """farmhouse walls are plain mud"""
    for m in S.m.values(): m.mat=[I['mud'] if a in(I['pinewall'],I['plaster'],I['brickwall']) else a for a in m.mat]
    return S
# ------------------------------------------------------------------ distant version
def far(h,lite=0):
    S=Scene(); g=S.g('far'); z=h.base; u=h.upper; two=u is not None; dan=h.paint=='dan'
    lo=tier(h,z,two,None if not two else (u.d/2+.30,u.w/2+.30) if h.sides==4 else (u.d/2+.28,u.d/2+.28)); T_=[lo]
    if two: A,Bc=dims(lo,0)[2:]; T_.append(tier(u,float(surf(lo,A,Bc,0,u.d/2+.30))-.25))
    if h.podium and h.base>0:
        if h.sides==4: ex=lo.cor-.55; ashlar(g,np.eye(4),-h.w/2-ex,h.w/2+ex,-h.d/2-ex,h.d/2+ex,-h.sink,h.base)
        else: lathe(g,[((h.d/2+1)/np.cos(np.pi/h.sides),0),((h.d/2+1)/np.cos(np.pi/h.sides),h.base)],h.sides,I['stone'],rot=np.pi/h.sides-np.pi/2,smooth=False)
    pm='edgewhite' if h.ridge=='white' else 'plaster' if h.ridge in('plaster','none') else 'ridgetile'
    for ti,t in enumerate(T_):
        if t.kind=='cho': straw(g,t,False)
        for k in () if t.kind=='cho' else faces(t):
            cu,co,A,Bc=dims(t,k); W=rz(t,k); R=W[:3,:3].T; top=top_of(t,k); br=sorted({-A+.02,A-.02,*([-t.XG,t.XG,-t.XG-.02,t.XG+.02] if t.kind=='pal' and k%2==0 else []),*np.linspace(-A+.02,A-.02,(5 if lite>1 else 7 if lite else 13) if t.kind!='mat' else (3 if lite else 7))}); us=np.array(br); K=2 if lite>1 else 3 if lite else 4; Q=np.zeros((len(us),K,3)); UV=np.zeros((len(us),K,2))
            for i,x in enumerate(us): o0=Bc-bulge(t,A-abs(x)); o=np.linspace(o0,min(top(x),o0),K); zz=surf(t,A,Bc,x,o); Q[i]=np.c_[np.full(K,x),-o,zz+.07]; UV[i]=np.c_[(o0-o)*1.1/.345,np.full(K,x/PITCH)]
            grid(g,Q@R,I['roofpat'],uv=UV,flip=False); lp=lip(t,A,Bc); ne=3 if lite>1 else 5 if lite else 9; U=np.linspace(-A+.05,A-.05,ne); o,zz=lp(U); e1=np.c_[U,-(o-.02),zz+.10]; e0=np.c_[U*(1-.25/A),-(o-.30),zz-.36]; L=U/2.88; grid(g,np.stack([e0,e1],1)@R,I['eaveband' if dan else 'eavebandp'],uv=np.stack([np.stack([L,L*0],1),np.stack([L,L*0+1],1)],1),flip=True)
            if lite>1: continue
            ob=co+.05; e2=np.c_[np.clip(U,-A+t.cor*(1 if t.N==4 else t.tn),A-t.cor*(1 if t.N==4 else t.tn)) if t.kind!='mat' else U,np.full(ne,-ob),np.full(ne,t.pur+.1)]; grid(g,np.stack([e2,e0],1)@R,I['soffitpat' if dan else 'pine'],uv=np.stack([np.stack([U/PITCH,U*0],1),np.stack([U/PITCH,U*0+1],1)],1),flip=True)
        rg=lambda p,w,hh:sweep(g,[(-w/2,0),(w/2,0),(w/2,hh),(-w/2,hh)],p,I[pm]); cu,co,A,Bc=dims(t,0); H=lambda x,o:surf(t,A,Bc,x,o); big=h.w>14; hr=(.8 if pm=='plaster' else .6)*(1 if big else .8)
        if t.kind=='cho': pass
        elif h.ridge=='none' and t.kind=='pal': saddle(g,t,A,Bc,'roofpat')
        elif t.kind in('pal','mat','woo'): X=t.XG-.35 if t.kind=='pal' else A-.12 if t.kind=='mat' else max(.6,A-Bc); xs=np.linspace(-X,X,3 if lite else 5); rg(np.c_[xs,xs*0,H(0,0)-.1+(.16+.012*X)*(np.abs(xs)/X)**2.3],.38,hr)
        if t.kind=='moim': lathe(g,[(.5,H(0,0)-.1),(.3,H(0,0)+.5),(.05,H(0,0)+1.3)],6,I['clay'])
        if t.kind in('pal','mat'):
            xx=t.XG-.16 if t.kind=='pal' else A-.3; oe=Bc-(A-t.XG)-.25 if t.kind=='pal' else Bc-.55; x0=t.XG-.72 if t.kind=='pal' else A-.62; zb=float(surf(t,*dims(t,1)[2:],0,x0)) if t.kind=='pal' else t.zc0
            for sx in(-1,1):
                for sy in() if lite>1 else (-1,1): o=np.linspace(.1,oe,2 if lite else 3); rg(np.c_[np.full(len(o),sx*xx),-sy*o,H(xx,o)+.03],.3,hr*.7)
                oo=np.linspace(-oe-.2,oe+.2,3 if lite else 7); 
                if t.kind=='mat' and not h.pung:
                    xw=t.cu[-1]; cw=t.cv[-1]; ow=np.linspace(-cw,cw,5); extrude(g,np.r_[np.c_[ow,H(xw,np.abs(ow))-.14],[(cw,t.zc1),(-cw,t.zc1)]],.05,I['ochrepanel' if dan else 'pinewall'],T=frame((sx*xw,0,0),(0,1,0),(-1,0,0),(0,0,1)))
                    for sy in(-1,1): o=np.linspace(0,oe+.15,3); extrude(g,np.r_[np.c_[sy*o,H(xx,o)-.05],np.c_[sy*o,H(xx,o)-.54][::-1]],.06,I['red' if dan else 'pine'],T=frame((sx*(xx+.06),0,0),(0,1,0),(-1,0,0),(0,0,1)))
                else: extrude(g,np.r_[np.c_[oo,H(xx,np.abs(oo))-.02],[(oe*.9,zb-.3),(-oe*.9,zb-.3)]],.05,I['wood' if dan else 'pine'],T=frame((sx*x0,0,0),(0,1,0),(-1,0,0),(0,0,1)))
        if t.kind not in('mat','cho'):
            for k in range(t.N): cu,co,A,Bc=dims(t,k); f=1 if t.N==4 else t.tn; s0=(A-t.XG if k%2==0 else Bc-t.XG) if t.kind=='pal' else Bc-t.inner[k%2] if t.kind=='lower' else min(A,Bc)-.05; s=np.linspace(max(1.2,s0),.15,2 if lite>1 else 3 if lite else 4); rg(np.c_[A-s*f,-(Bc-s),surf(t,A,Bc,A-s*f,Bc-s)+.03]@rz(t,k)[:3,:3].T,.28,hr*.7)
        for k in range(t.N):
            cu,co,A,Bc=dims(t,k); W=rz(t,k); R=W[:3,:3].T; lets=letters(t.h)(k,len(cu)-1); q=lambda x,o,z:np.array([x,-o,z])@R
            def quad(x0,x1,o,z0,z1,m,u0=0,u1=1): g.add(np.array([(x0,-o,z0),(x1,-o,z0),(x1,-o,z1),(x0,-o,z1)])@R,[[0,1,2,3]],[[(u0,0),(u1,0),(u1,1),(u0,1)]],I[m])
            stone=t.h.stone_col if ti==0 and (t.h.pung or t.h.stone_col>t.h.col*.25) else 0
            if lite>1: quad(cu[0],cu[-1],co,t.z0,t.z0+1.1,'brickwall',0,cu[-1]-cu[0]); quad(cu[0],cu[-1],co,t.z0+1.1,t.pur+.1,'plaster' if dan else 'pinewall',0,cu[-1]-cu[0]); [quad(x-.55,x+.55,co+.04,t.z0,t.zc0,'door_han') for x in (np.asarray(cu)[:-1]+np.asarray(cu)[1:])[::2]*.5 if k==0]; continue
            for x in cu if lite else (): quad(x-t.cr,x+t.cr,co+.09,0 if stone else t.z0,t.z0+t.h.col,('stone' if stone else 'red') if dan else 'pine')
            for x in () if lite else cu[:-1]: lathe(g,[(t.cr*(1.3 if stone else 1),0),(t.cr,t.h.col)],6,I[('stone' if stone else 'red') if dan else 'pine'],c=q(x,co,t.z0),cap=False)
            for i in range(len(cu)-1):
                a,b=cu[i],cu[i+1]; c=lets[i]; quad(a,b,co+.06,t.zc0,t.zc1,'chang0' if dan else 'pine')
                if c=='O': continue
                zz=t.z0+(t.h.floor if ti==0 else 0)
                if c in'DN': n=1 if lite else max(2,int(round((b-a)/1.05))); s=.3 if c=='D' else 1.; quad(a,b,co,zz,zz+s,('red' if c=='D' else 'brickwall') if dan else 'brickwall' if t.h.bare and c=='N' else 'pinewall',0,(b-a)); [quad(a+(b-a)*j/n,a+(b-a)*(j+1)/n,co,zz+s,t.zc0,'door_leaf' if dan else 'door_han') for j in range(n)]
                elif c=='L': y0=zz+(t.h.stone_col if ti==0 else 0); quad(a,b,co,zz,y0,'granite',0,b-a); quad(a,b,co,y0,t.zc0,'ochrepanel' if dan else 'pinewall'); [quad(a,b,co+.03,y0+(t.zc0-y0)*l-.07,y0+(t.zc0-y0)*l+.07,'red' if dan else 'pine') for l in(.03,.40,.80,.98)]
                elif c=='T': n=max(1,int(round((b-a)/.92))); w=(b-a)/n; quad(a,b,co,zz,t.zc0,'red'); e=min(w*.40,(t.zc0-zz)*.25); zm=zz+(t.zc0-zz)*.68; [quad(a+(j+.5)*w-e*(.80 if u==0 else .30),a+(j+.5)*w+e*(.05 if u==0 else .40),co+.03,zm-e*(.80 if u==0 else .72),zm+e*(.80 if u==0 else .05),'white') for j in range(n) for u in(0,1)]
                elif c=='U': n=max(1,int(round((b-a)/1.3))); w=(b-a)/n; quad(a,b,co,zz,t.zc0,'red'); e=min(w*.80,(t.zc0-zz)*.52)/2; zm=zz+(t.zc0-zz)*.64; [quad(a+(j+.5)*w-e*k,a+(j+.5)*w+e*k,co+.02+.01*(k<1),zm-e*k,zm+e*k,m_) for j in range(n) for k,m_ in((1,'copper'),(.5,'wedge'))]
                elif c=='J': hz=t.zc0-zz; u,v=a+(b-a)*.17,b-(b-a)*.17; quad(a,b,co,zz,t.zc0,'granite',0,b-a); quad(u,v,co+.03,zz+max(.3,hz*.09),zz+hz*.72,'bronze',0,v-u); quad(u,v,co+.03,zz+hz*.77,zz+hz*.93,'bronze',0,v-u)
                elif c=='R': quad(a,b,co,zz,zz+.65,'green' if dan else 'pine')
                elif c in'GBQ': quad(a,b,co-.02,zz,t.zc0,'pine' if c=='B' else 'plank' if t.h.arms else 'pine',0,b-a)
                elif c=='V': quad(a,b,co-.02,zz,t.zc0,'plaster' if dan else 'pinewall',0,b-a); [quad(a+(b-a)*.16,b-(b-a)*.16,co+.02,zz+(t.zc0-zz)*l,zz+(t.zc0-zz)*k,'dark',0,1) for l,k in((.12,.42),(.54,.92))]
                elif c in 'SAK': hz=t.zc0-zz; k1,k2=(.40,.56) if c=='S' else (.46,.60) if c=='A' else (.44,.60); quad(a,b,co+.12,zz,zz+hz*k1,'fieldstone' if c=='S' else 'granite',0,b-a); quad(a,b,co+.12,zz+hz*k1,zz+hz*k2,'brickred' if c=='K' else 'brickwall',0,b-a); quad(a,b,co,zz+hz*k2,t.zc0,'plaster' if dan else 'pinewall',0,b-a); quad(a+(b-a)*.2,b-(b-a)*.2,co+.03,zz+hz*k2+.2,t.zc0-.14,'dark')
                else: quad(a,b,co,zz,zz+(.8 if t.h.bare else 1.1),'brickwall' if dan or t.h.bare else 'pinewall',0,b-a); quad(a,b,co,zz+(.8 if t.h.bare else 1.1),t.zc0,'plaster' if dan else 'pinewall',0,b-a)
            if ti==0 and t.h.floor:
                zf=t.z0+t.h.floor; x=cu[-1]+BALC; quad(-x,x,co+BALC,zf-.05,zf+.12,'red' if dan else 'pine'); [quad(x0,x1,co+BALC,zf+.2,zf+.78,'green' if dan else 'pine') for x0,x1 in(((-x,-t.h.gap[1]/2),(t.h.gap[1]/2,x)) if t.h.gap and t.h.gap[0]==k else ((-x,x),))]; g.add(np.array([(-x,-co-BALC,zf+.1),(x,-co-BALC,zf+.1),(cu[-1],-co,zf+.1),(cu[0],-co,zf+.1)])@R,[[0,1,2,3]],None,I['red' if dan else 'pine']); lw=letters(t.h,t.h.below or 'D')(k,len(cu)-1); [quad(cu[i]+t.cr,cu[i+1]-t.cr,co-.02,t.z0+(.3 if lw[i]=='D' else 0),zf-.05,{'D':'door_leaf' if dan else 'door_han','G':'plank'}.get(lw[i],'plaster' if dan else 'pinewall'),0,1 if lw[i]=='D' else cu[i+1]-cu[i]) for i in range(len(cu)-1) if lw[i] not in'OP']
            if ti==0 and t.h.core and len(cu)>3 and t.h.ny>2 and opened(t.h,k,cu):
                ci=-dims(t,k+1)[0][1]; cw=inner(t.h,k,cu); n=len(cw)-1; [quad(cw[i],cw[i+1],ci,t.z0+t.h.floor,t.zc0,('door_leaf' if dan else 'door_han') if (t.h.core*n)[i] in'DN' else 'plaster' if dan else 'pinewall') for i in range(n)]
            w=cu[-1]-cu[0]; quad(cu[0],cu[-1],co+.1,t.zc1,t.pur+.05,('brband' if t.n else 'wingband') if dan else 'pine',0,round(w/1.6) or 1)
            if 'O' in lets or 'R' in lets: continue
        if t.N==4: box(g,(0,0,t.zc1-.1),(t.h.w-.1,t.h.d-.1,.1),0,I['dark'])
    if h.roof=='cho': earthen(S)
    return curve(S,h) if h.bend else kept(S,h)
def parts(h):
    """[(term id, point, outward direction)] for the named members of a hall, one marker per member, in hall axes"""
    lo,hi=(lambda T_:(T_[0],T_[-1]))(tiers(h)); O=[]; add=lambda n,p,d:O.append((n,[round(float(v),2) for v in p],[round(float(v),2) for v in d])); f=(0,-1,0)
    cu,co,A,Bc=dims(lo,0); n=len(cu)-1; mid=lambda i:(cu[i]+cu[i+1])/2; r=lo.cr; let=letters(h)(0,n); big=lo.n>0; two=hi is not lo
    if h.podium and h.base>.3:
        ex=lo.cor-.55 if h.sides==4 else 1.; add('gidan',(cu[-1]*.72,-(h.d/2+ex)-.02,h.base*.5),f)
        if h.stair and h.sides==4 and h.base>.25: add('gyedan',(0 if h.stair!=3 else 0,-(h.d/2+ex)-.4,h.base*.55),(0,-.7,.7))
    if h.stone_col: add('seokju',(cu[1] if n>1 else cu[0],-co-r*1.3,lo.z0+h.stone_col*.5),f)
    elif h.base: add('juchu',(cu[-1],-co-r*1.7,lo.z0+.05),f)
    add('gidung',(cu[-2] if n>1 else cu[-1],-co-r,lo.z0+max(h.stone_col+1.2,h.col*.42)),f); add('changbang',(mid(0),-co-.14,(lo.zc0+lo.zc1)/2),f)
    if big: add('pyeongbang',(mid(n-1),-co-.23,(lo.zc1+lo.zp)/2),f); add('gongpo',(mid(n//2) if h.between else cu[n//2],-co-lo.n*CH-.1,lo.zp+(lo.zb-lo.zp)*.45),f); add('oemokdori',(mid(min(1,n-1)),-co-lo.n*CH-.12,(lo.zb+lo.pur)/2),f)
    else: add('ikgong',(cu[n//2],-co-.55,lo.zc1-.02),f); add('dori',(mid(min(1,n-1)),-co-.14,(lo.zb+lo.pur)/2),f)
    for c,k in(('D','bunhammun'),('G','panmun'),('O','daecheong'),('R','gyeja')):
        if c in let: i=[j for j,x in enumerate(let) if x==c]; i=i[len(i)//3]; add(k,(mid(i),-co-.08,lo.z0+h.floor+(h.stone_col+.75 if c=='R' else min(1.7,h.col*.5))),f)
    if h.roof=='cho': Y=h.d/2+lo.cor; H=Y*.62; z0=lo.pur+.26-H*1.42*(lo.cor/Y); add('ieong',(cu[-1]*.4,-Y*.62,z0+H*.50),(0,-.7,.7)); add('yongmareum',(0,-.3,z0+H+.12),f); return O
    t=lo; o,z=lip(t,A,Bc)(np.array(A*.30)); add('seokkarae',(A*.30,-(o-t.E-.35),z-t.rd[0]-.05),(0,-.6,-.8)); o,z=lip(t,A,Bc)(np.array(A*.46)); add('buyeon',(A*.46,-(o-.22),z-.36),(0,-.8,-.6)); o,z=lip(t,A,Bc)(np.array(-A*.34)); add('sumaksae',(-A*.34,-o-.04,z),f)
    if t.kind!='mat': o,z=lip(t,A,Bc)(np.array(A-1.1)); add('chunyeo',(-(A-1.5),-(Bc-1.5),z-t.rd[0]-.18),(-.6,-.6,-.5))
    t=hi; cu,co,A,Bc=dims(t,0); H=lambda x,o:float(surf(t,A,Bc,x,o)); hs=.45
    if t.kind=='moim': add('jeolbyeongtong',(0,-.35,H(0,0)+.55),f)
    else:
        X=t.XG-.35 if t.kind=='pal' else A-.12 if t.kind=='mat' else max(.6,A-Bc); add('yongmaru',(X*.3,-.22,H(0,0)+.25),f); t.h.crest and add('yongdu' if t.h.crest=='yongdu' else 'chwidu' if t.h.orn else 'mangwa',(-X,-.2,H(0,0)+(1.0 if t.h.orn or t.h.crest=='yongdu' else .5)),f)
    if t.kind in('pal','mat'): xx=t.XG-.16 if t.kind=='pal' else A-.30; add('naerimmaru',(xx+.2,-Bc*.42,H(xx,Bc*.42)+.25),(.5,-.8,.3)); (t.kind=='pal' or h.pung) and add('hapgak' if t.kind=='pal' else 'pungpan',(xx+.12,0,(H(xx,0)*.62+(H(xx,Bc*.6))*.38)-.2),(1,0,0))
    if t.kind!='mat':
        for q,k in(((2.6 if t.h.orn else 2.0),'chunyeomaru'),)+(((.40+.42*(t.h.orn//2)),'japsang'),)*bool(t.h.orn): add(k,(A-q*(t.tn if t.N!=4 else 1),-(Bc-q),H(A-q*(t.tn if t.N!=4 else 1),Bc-q)+(.75 if k=='japsang' else .3)),(.6,-.6,.5))
        if t.n>0: add('tosu',(A+.05,-(Bc+.05),H(A,Bc)-.15),(.6,-.6,-.2))
    if h.bend: c=h.bend-h.d/2; O=[(k,[round((c-y)*np.sin(x/c),2),round(c-(c-y)*np.cos(x/c),2),z],[round(u*np.cos(x/c)-v*np.sin(x/c),2),round(u*np.sin(x/c)+v*np.cos(x/c),2),w]) for k,(x,y,z),(u,v,w) in O]
    return O
def tiers(h):
    u=h.upper; lo=tier(h,h.base,u is not None,None if u is None else (u.d/2+.30,u.w/2+.30) if h.sides==4 else (u.d/2+.28,u.d/2+.28)); lo.up=False; lo.lower0=True
    if u is None: return [lo]
    A,Bc=dims(lo,0)[2:]; up=tier(u,float(surf(lo,A,Bc,0,u.d/2+.30))-.25); up.up=True; up.lower0=False; return [lo,up]
