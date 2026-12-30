"""Geunjeongjeon hall: dimensions from the 1930 plan and the camera solve; front = -Y, ground = 0."""
import numpy as np, pickle
from kit import *
import parts as P
from parts import I,CH,TH,PITCH,RT
rng=np.random.default_rng(11)
HP=3.69
class Tier: pass
LO=Tier(); LO.cu=[-15.1,-9.83,-3.425,3.425,9.83,15.1]; LO.cv=[-10.51,-5.25,-1.75,1.75,5.25,10.51]; LO.ye=10.83; LO.L=1.42; LO.B=1.25; LO.R=15.46; LO.q=1.5; LO.p1,LO.p2=.36,.02; LO.D=5.2; LO.cor=4.70; LO.rd=(.47,.10); LO.zp=8.87; LO.nf=[3,4,4,4,3]; LO.ns=[3,2,2,2,3]; LO.cr=.31; LO.kz=1.03
UP=Tier(); UP.cu=[-13.6,-9.83,-3.425,3.425,9.83,13.6]; UP.cv=[-9.01,-5.25,-1.75,1.75,5.25,9.01]; UP.ye=16.93; UP.L=2.15; UP.B=.80; UP.R=14.0; UP.q=1.42; UP.p1,UP.p2=.48,.0068; UP.D=8.; UP.cor=4.72; UP.rd=(.44,.19); UP.zp=15.39; UP.nf=[2,4,4,4,2]; UP.ns=[2,2,2,2,2]; UP.cr=.25; UP.kz=1.126
XG=11.72   # verge of the main upper roof
def rz(k): return T(rz=k*np.pi/2)
def side(t,k): 
    cu,cv=(t.cu,t.cv) if k%2==0 else (t.cv,t.cu); return cu,cv[-1],cu[-1]+t.cor,cv[-1]+t.cor,(t.nf if k%2==0 else t.ns)
def bf(t,s): return np.clip((t.R-s)/t.R,0,None)**t.q
def bulge(t,s): return t.B*(1-bf(t,s))
def F(t,d): return np.clip(1-d/t.D,0,None)**2*np.where(d<0,1,1)
def surf(t,A,Bc,u,o):
    s=A-np.abs(u); d=Bc-bulge(t,s)-o; dd=np.maximum(d,-.3); return t.ye+t.p1*dd+t.p2*dd*np.abs(dd)+t.L*bf(t,s)*np.where(d<t.D,np.abs(1-dd/t.D)**1.4,0)
class Scene:
    def __init__(s): s.m={}; s.inst={}; s.lib={}
    def g(s,n): return s.m.setdefault(n,M())
    def put(s,n,mats,rnd=None):
        mats=np.asarray(mats,float).reshape(-1,4,4); s.inst.setdefault(n,[]).append(mats)
SC=Scene()
def Rj(a): return T(rx=rng.normal()*a,ry=rng.normal()*a,rz=rng.normal()*a)
def strip(g,pts,xs,r,mat,pitch,n=5):
    """one row of overlapping convex tiles as a single half-round strip; u counts tiles along the row"""
    pts=np.asarray(pts,float); tg=np.gradient(pts,axis=0); tg/=np.linalg.norm(tg,axis=1)[:,None]; xs=np.cross(tg,(0,0,1)) if xs is None else xs; xs=xs/np.linalg.norm(xs,axis=1)[:,None]; zs=np.cross(xs,tg); zs*=np.sign(zs[:,2:3])
    a=np.linspace(0,np.pi,n+1); P=pts[:,None]+xs[:,None]*(np.cos(a)*r)[None,:,None]+zs[:,None]*(np.sin(a)*r)[None,:,None]; l=np.r_[0,np.cumsum(np.linalg.norm(np.diff(pts,axis=0),axis=1))]/pitch
    grid(g,P,mat,uv=np.stack([np.broadcast_to(l[:,None],P.shape[:2]),np.broadcast_to(a/np.pi,P.shape[:2])],2))
def web_rows(t,k,name,W,A,Bc,S,top,fr):
    n=int(A/PITCH); ce=[];ke=[]; g=SC.g(name+'_tiles')
    for i in range(-n-1,n+2):
        for conv in(True,False):
            u=(i+(0 if conv else .5))*PITCH
            if abs(u)>A-.30: continue
            o0=Bc-bulge(t,A-abs(u)); o1=top(u)
            if o0-o1<.3: continue
            K=max(3,int((o0-o1)/1.25)+2); os=np.linspace(o0-(.0 if conv else .0),o1-.05,K); F_=[fr(u,o) for o in os]; j=rng.normal()*.005
            pts=np.array([p+z*(.040 if conv else 0)+x*j for p,x,y,z in F_])@W[:3,:3].T; xs=np.array([x for p,x,y,z in F_])@W[:3,:3].T; zs=np.array([z for p,x,y,z in F_])@W[:3,:3].T
            p,x,y,z=F_[0]; m=W@frame(p+z*(.040 if conv else 0)+x*j,x,y,z); (ce if conv else ke).append(m)
            if conv: strip(g,pts,xs,RT,I['tile'],.345)
            else:
                c=np.array([-1,-.45,.45,1.]); P_=pts[:,None]+xs[:,None]*(c*.155)[None,:,None]+zs[:,None]*(.055*c*c)[None,:,None]; l=np.r_[0,np.cumsum(np.linalg.norm(np.diff(pts,axis=0),axis=1))]/.125; grid(g,P_,I['tilec'],uv=np.stack([np.broadcast_to(l[:,None],P_.shape[:2]),np.broadcast_to(c*.5+.5,P_.shape[:2])],2))
    SC.put('convex_end',ce); SC.put('concave_end',ke); eaves(t,k,name)
# ---------------- roof ------------------
def roof(t,k,name):
    cu,co,A,Bc,_=side(t,k); W=rz(k); S=lambda u,o:surf(t,A,Bc,u,o); up=t is UP
    otop=0. if up and k%2==0 else (11.05 if up else UP.cv[-1]+.30 if k%2==0 else UP.cu[-1]+.30)
    def top(u): 
        s=A-abs(u); h=Bc-s
        if up and k%2==0 and abs(u)<=XG: return otop
        return max(otop,h)
    def fr(u,o,du=.05):
        p=np.array([u,-o,S(u,o)]); tx=np.array([2*du,0,S(u+du,o)-S(u-du,o)]); ty=np.array([0,2*du,S(u,o-du)-S(u,o+du)]); y=ty/np.linalg.norm(ty); z=np.cross(tx,y); z/=np.linalg.norm(z); return p,np.cross(y,z),y,z
    return web_rows(t,k,name,W,A,Bc,S,top,fr)
    n=int(A/PITCH); cx=[];ce=[];kx=[];ke=[]
    for i in range(-n-1,n+2):
        for conv in(True,False):
            u=(i+(0 if conv else .5))*PITCH
            if abs(u)>A-.30: continue
            s=A-abs(u); o0=Bc-bulge(t,s); o1=top(u)
            if o0-o1<.3: continue
            step=.345 if conv else .125; ph=rng.random()*6; o=o0; j=0; col=rng.normal()*.004
            while o>o1-.05:
                p,x,y,z=fr(u,o); jit=.006*np.sin(ph+j*.35)+col; off=.040 if conv else 0
                m=frame(p+z*(off+rng.normal()*.0025)+x*(jit+rng.normal()*.003),x,y,z)@Rj(.008 if conv else .006); m=W@m
                (ce if j==0 else cx).append(m) if conv else (ke if j==0 else kx).append(m)
                o-=step*y[1]; j+=1
    SC.put('convex_end',ce); SC.put('convex',cx); SC.put('concave_end',ke); SC.put('concave',kx)
    # under-surface
    us=np.linspace(-A+.02,A-.02,41); G=np.zeros((41,8,3))
    for i,u in enumerate(us):
        s=A-abs(u); os=np.linspace(Bc-bulge(t,s)-.03,min(top(u),Bc-bulge(t,s)-.03),8); G[i]=np.c_[np.full(8,u),-os,S(u,os)-.035]
    grid(SC.g(name),G@W[:3,:3].T,I['dark'])
    eaves(t,k,name)
def eaves(t,k,name):
    cu,co,A,Bc,_=side(t,k); W=rz(k); g=SC.g(name+'_eave')
    lip=lambda u:(Bc-bulge(t,A-np.abs(u)), t.ye+t.L*bf(t,A-np.abs(u)))
    oin=co-.9; mid=Bc-t.B; E=.80; ue_max=A-E-.12; uf=ue_max-(Bc-E-.12-oin); zin=t.ye-t.rd[0]+.19*(mid-E-oin)
    def ends(u,ins,dz): 
        # follow the lip curve, shifted inwards
        o,z=lip(u); return np.stack([u,-(o-ins),z-t.rd[0]-t.rd[1]*bf(t,A-np.abs(u))],-1)
    n=int(ue_max/PITCH); us=np.arange(-n,n+1)*PITCH; us=us[np.abs(us)<ue_max-.10]
    def inner(u): a=np.abs(u); return np.stack([np.sign(u)*np.where(a<uf,a,uf+(a-uf)*.06),np.full_like(a,-oin),np.full_like(a,zin)],-1)
    e=ends(us,E,-.24); q=inner(us); R=[];B=[]
    dirs=q-e; dirs/=np.linalg.norm(dirs,axis=1)[:,None]
    for i in range(len(us)):
        y=dirs[i]; x=np.cross(y,(0,0,1)); x/=np.linalg.norm(x); z=np.cross(x,y); R.append(W@frame(e[i]+rng.normal(size=3)*.003,x,y,z)@T(ry=rng.random()*6.28))
        h=np.array([y[0],y[1],0]); h/=np.linalg.norm(h); c=e[i]+(-h)*(E-.17); # outer end of the flying rafter
        frac=min(1,abs(us[i])/ue_max); 
        ua=us[i]*(A-.17)/ue_max; o_,z_=lip(ua); zf=z_-.31-.05*bf(t,A-abs(ua)); yb=h+np.array([0,0,(e[i][2]+.130-zf)/(E-.17)]); yb/=np.linalg.norm(yb); x=np.cross(yb,(0,0,1)); x/=np.linalg.norm(x); c=np.array([c[0],c[1],zf]); B.append(W@frame(c,x,yb,np.cross(x,yb)))
    SC.put('rafter',R); SC.put('buyeon',B)
    U=np.linspace(-ue_max,ue_max,45); ee=ends(U,E,-.24); qq=inner(U)
    tt=np.linspace(0,1,3)[:,None,None]; Pm=(ee+(qq-ee)*tt+[0,0,.116]); grid(g,(Pm.transpose(1,0,2))@W[:3,:3].T,I['soffit'],flip=True)
    d=qq-ee; d[:,2]=0; d/=np.linalg.norm(d,axis=1)[:,None]; zl=lip(U*(A-.17)/ue_max)[1]-.05*bf(t,A-np.abs(U))
    bo=ee-d*(E-.13); bo[:,2]=zl-.165; bi=ee.copy(); bi[:,2]+=.25; Pm=np.stack([bo,bi],1); uu=U/PITCH+.5; uv=np.stack([np.stack([uu,uu*0],1),np.stack([uu,uu*0+.92],1)],1); grid(g,Pm@W[:3,:3].T,I['gaepan'],uv=uv,flip=True)
    def board(P_,w,h,mat): sweep(g,[(-w/2,-h/2),(w/2,-h/2),(w/2,h/2),(-w/2,h/2)],P_@W[:3,:3].T,mat)
    a=ee+[0,0,.145]; a=a-d*.015; board(a,.075,.05,I['greendk']); b=ee+[0,0,.215]+d*.03; V=np.stack([b-[0,0,.06],b+[0,0,.07]],1); grid(g,V@W[:3,:3].T,I['chak'],uv=np.stack([np.stack([uu,uu*0],1),np.stack([uu,uu*0+1],1)],1),flip=True)
    c=ee-d*(E-.13); c[:,2]=zl-.135; board(c,.07,.06,I['green']); c=c-d*.02; c[:,2]=zl-.055; board(c,.05,.10,I['reddk'])
    # wedge between the outer purlin and the rising rafters
    ob=co+3*CH; zt0=t.zp+t.kz*(1.05+(.58 if t is LO else .50))-.02; ou=np.linspace(-(cu[-1]+3*CH+.1),cu[-1]+3*CH+.1,30); de=np.interp(ou,ee[:,0],-ee[:,1]); ze=np.interp(ou,ee[:,0],ee[:,2]); fr_=np.clip((de-ob)/(de-oin),0,1); zs=ze+(zin-ze)*fr_+.02
    for off in(.09,-.09): Pm=np.stack([np.c_[ou,np.full(30,-ob-off),np.minimum(zs,zt0)],np.c_[ou,np.full(30,-ob-off),np.maximum(zs,zt0)]],1); grid(g,Pm@W[:3,:3].T,I['wedge'],flip=True)
    # hip rafter
    cr=np.array([A,-Bc]); inn=np.array([uf+.2,-oin-.2]); zt=t.ye+t.L; wv=W[:3,:3]@np.array([1,1,0])/2**.5; dn=W[:3,:3]@np.array([1,-1,0])/2**.5
    def under(pts,hw,dz,mat,end):
        Q=np.array([W[:3,:3]@np.asarray(p) for p in pts])+[0,0,dz]; L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(Q,axis=0),axis=1))]; P2=np.stack([Q-wv*hw,Q+wv*hw],1); grid(g,P2,I[mat],uv=np.stack([np.stack([L*2,L*0],1),np.stack([L*2,L*0+1],1)],1),flip=False)
        if end: e=Q[0]+dn*.004; g.add([e-wv*hw,e+wv*hw,e+wv*hw+[0,0,end],e-wv*hw+[0,0,end]],[[0,1,2,3]],[[(0,0),(1,0),(1,1),(0,1)]],I['palm'])
    def dg(o): return np.r_[cr+np.array([-1,1])*o,0]
    p0=dg(.98)+[0,0,zt-.44]; p1=np.r_[inn,zin+.03]; ax=p1-p0; Lh=np.linalg.norm(ax); at_=lambda s,dz:p0+ax*(s/Lh)+[0,0,dz]
    prof=[at_(0,0),at_(.10,.0),at_(.22,-.015),at_(.32,-.075),at_(.42,-.145),at_(.54,-.17)]+[at_(s,-.17-.05*np.sin(np.pi*(s-.54)/(Lh-.54))) for s in np.linspace(.8,Lh-.62,6)]+[at_(Lh-.46,-.15),at_(Lh-.34,-.06),at_(Lh-.20,-.02),at_(Lh,-.02)]
    sweep(g,[(-.19,-.33),(.19,-.33),(.19,.2),(-.19,.2)],[W[:3,:3]@p for p in prof],I['greendk']); under(prof,.192,-.418,'chunyeo',.40)
    Q=np.array([W[:3,:3]@p for p in prof]); Lq=np.r_[0,np.cumsum(np.linalg.norm(np.diff(Q,axis=0),axis=1))]
    for s_ in(-1,1): grid(g,np.stack([Q+wv*s_*.193+[0,0,-.418],Q+wv*s_*.193+[0,0,.10]],1),I['chunside'],uv=np.stack([np.stack([Lq,Lq*0],1),np.stack([Lq,Lq*0+1],1)],1),flip=s_>0)
    p0=dg(.13)+[0,0,zt-.20]; p1=dg(1.9)+[0,0,zt-.40]; sweep(g,[(-.165,-.20),(.165,-.20),(.165,.13),(-.165,.13)],[W[:3,:3]@p for p in(p0,p1)],I['green']); under((dg(.50)+[0,0,zt-.242],p1),.167,-.252,'chunyeo',0)
    v=np.array([1,-1,0])/2**.5; SC.put('tosu',[W@frame(dg(.14)+[0,0,zt-.17],np.array([1,1,0])/2**.5,-v,(0,0,1))@T(s=(1.32,1.28,1.30))])
    box(g,(0,0,0),(.35,.42,.40),.01,I['iron'],T=W@frame(dg(.42)+[0,0,zt-.25],np.array([1,1,0])/2**.5,-v,(0,0,1)))
def ridge_cap(m,path,w,h,mat='plaster',up=(0,0,1),cap=True):
    """plastered ridge with a tile crest; path = base line"""
    path=np.asarray(path,float); s=np.array([(-w/2*1.12,0),(w/2*1.12,0),(w/2,h*.18),(w/2*.93,h*.5),(w/2,h-.02),(w/2*.9,h),(-w/2*.9,h),(-w/2,h-.02),(-w/2*.93,h*.5),(-w/2,h*.18)]); sweep(m,s,path,I[mat],up)
    for x,z,r in((-w/2-.01,h*.055,.035),(w/2+.01,h*.055,.035)): a=np.arange(4)/4*2*np.pi; sweep(m,np.c_[x+r*np.cos(a),z+r*np.sin(a)],path,I['tile'],up,smooth=True)
    cap and strip(m,path+np.array([0,0,h-.015]),None,RT,I['tile'],.345); return
    for i in range(n):
        q=np.array([np.interp(L[-1]*(i+f)/n,L,path[:,c]) for f in(0,1) for c in range(3)]).reshape(2,3); y=q[1]-q[0]; y/=np.linalg.norm(y); x=np.cross(y,(0,0,1)); x/=np.linalg.norm(x); z=np.cross(x,y); mats.append(frame(q[0]+z*(h-.015),x,y,z)@Rj(.006))
    if cap: SC.put('convex',mats)
def sf(k): # global roof height of the upper roof at (x,y)
    pass
def ridges():
    g=SC.g('ridge'); t=UP; A,Bc=t.cu[-1]+t.cor,t.cv[-1]+t.cor; S=lambda x,o:surf(t,A,Bc,x,o)
    xs=np.linspace(-10.9,10.9,17); ridge_cap(g,np.c_[xs,xs*0,S(0,0)-.12+.34*(np.abs(xs)/10.9)**2.2],.46,.86)
    for sx in(-1,1):
        SC.put('chwidu',[frame((sx*11.02,0,S(0,0)+.30),(sx,0,0),(0,sx,0),(0,0,1))@T(s=(1.22,1.25,1.20))])
        for sy in(-1,1):
            os=np.linspace(.15,6.75,9); xx=XG-.24; z=np.array([S(0,o) if o<4 else S(xx,o) for o in os]); z=S(xx,os); ridge_cap(g,np.c_[np.full(9,sx*xx),sy*-os*-1*-1,z+.02],.38,.74) if False else ridge_cap(g,np.c_[np.full(9,sx*xx),-sy*os,z+.02],.38,.80,'plasterd')
            SC.put('yongdu',[frame((sx*xx,-sy*6.62,S(xx,6.62)+.72),(sy*1.,0,0),(0,sy*1.,0),(0,0,1))])
    def hip(t,s0,s1,h,n=10,nj=7):
        A,Bc=t.cu[-1]+t.cor,t.cv[-1]+t.cor
        for sx in(-1,1):
            for sy in(-1,1):
                s=np.linspace(s0,s1,n); X=A-s; O=Bc-s; z=surf(t,A,Bc,X,O); ridge_cap(g,np.c_[sx*X,-sy*O,z+.02],.36,h,'plasterd')
                v=np.array([sx,-sy,0])/2**.5; y=-v; x=np.cross(y,(0,0,1)); 
                def at(q): return np.array([sx*(A-q),-sy*(Bc-q),surf(t,A,Bc,A-q,Bc-q)+h+.06])
                sj=np.linspace(s1+.28,s1+.28+(nj-1)*.56,nj)
                for i,q in enumerate(sj): SC.put(f'jap{i%4}',[frame(at(q),x,y,(0,0,1))@T(s=.86 if i else 1.0)])
                SC.put('yongdu',[frame(at(sj[-1]+.72)-[0,0,.03],x,y,(0,0,1))@T(s=.92)])
    hip(UP,7.0,.20,.62); hip(LO,6.35,.20,.56)
    # gables
    A,Bc=UP.cu[-1]+UP.cor,UP.cv[-1]+UP.cor
    for sx in(-1,1):
        o=np.linspace(-7.3,7.3,41); zt=surf(UP,A,Bc,XG,np.abs(o))-.06; zb=16.72+.48*6.2+.40
        poly=np.r_[np.c_[o,zt],[(6.6,zb-.4),(-6.6,zb-.4)]]
        extrude(g,poly,.06,I['wood'],T=frame((sx*10.95,0,0),(0,1,0),(-1,0,0),(0,0,1)))
        for y in np.arange(-6.2,6.3,.31): zz=surf(UP,A,Bc,XG,abs(y))-.35; box(g,(sx*(10.95+.045),y,(zb-.3+zz)/2),(.05,.05,max(.1,zz-zb+.3)),.006,I['reddk'])
        for s in(-1,1):
            oo=np.linspace(0,6.9,18); z=surf(UP,A,Bc,XG,oo); pb=np.r_[np.c_[s*oo,z-.05],np.c_[s*oo,z-.05-.52][::-1]]; extrude(g,pb,.07,I['red'],T=frame((sx*(XG-.10),0,0),(0,1,0),(-1,0,0),(0,0,1)))
        for y in np.arange(-6,6.1,1.2): zz=surf(UP,A,Bc,XG,abs(y)); box(g,(sx*11.3,y,zz-.28),(.75,.2,.2),.01,I['greendk'])
# --------------- timber frame ----------------
def endcap(g,W,xe,sg,o,z,r=.175,n=24):
    """round purlin end with a painted flower face"""
    an=np.arange(n)/n*2*np.pi; Q=np.c_[np.full(n,xe+sg*.02),-o+r*np.cos(an),z+r*np.sin(an)]; Q2=Q-[sg*.6,0,0]; f=list(range(n)); f=f if sg>0 else f[::-1]
    F_=[f]; U_=[[(.5+.5*np.cos(an[a]),.5+.5*np.sin(an[a])) for a in f]]
    for a in range(n): b=(a+1)%n; q=[n+a,n+b,b,a]; F_.append(q if sg>0 else q[::-1]); U_.append([(0,0),(.1,0),(.1,1),(0,1)])
    g.add(np.r_[Q,Q2]@W[:3,:3].T,F_,U_,[I['dorend']]+[I['blue']]*n)
def bays(t,k,name):
    cu,co,A,Bc,nb=side(t,k); W=rz(k); g=SC.g(name+'_frame'); lo=t is LO; zc0,zc1=(8.02,8.52) if lo else (14.47,14.98); zp=t.zp; K=t.kz; r=t.cr
    q=lambda x,o,z:W[:3,:3]@np.array([x,-o,z]); 
    z0=HP if lo else 12.9
    for i,u in enumerate(cu[:-1]):    # each corner column once
        if lo: lathe(g,[(.56,0),(.56,.03),(.50,.08),(.47,.13),(.40,.14)],32,I['stone'],c=q(u,co,HP)); 
        lathe(g,[(r*1.02,(.13 if lo else 0)),(r*1.02,1.5),(r,3.0 if lo else 1.),(r*.97,zc0-z0)],36,I['red'],c=q(u,co,z0),cap=False); lathe(g,[(r*1.0,zc0-z0-.10),(r*1.03,zc0-z0-.09),(r*1.03,zc0-z0),(r*.99,zc0-z0+.01)],36,I['iron'],c=q(u,co,z0),cap=False); lathe(g,[(r*.96,zc0-z0),(r*.94,zc1-z0)],36,I['red'],c=q(u,co,z0),cap=False)
    def tbox(x0,x1,o,z0,z1,d,tex_,uvw=None):
        """beam whose front/back carry a full-length painting"""
        h=z1-z0; c=.012; V=[];F=[];U=[];MT=[]
        for x in(x0,x1):
            for y,z in((-d/2,0),(-d/2+.02,h*.0),( -d/2,h)): pass
        prof=[(d/2,.0),(-d/2+.05,.0),(-d/2,.05),(-d/2-.02,h/2),(-d/2,h-.05),(-d/2+.05,h),(d/2,h)]; n=len(prof); ss=np.r_[0,np.cumsum(np.linalg.norm(np.diff(prof,axis=0),axis=1))]
        V=np.array([(x,-o+y,z0+z) for x in(x0,x1) for y,z in prof]); v0,v1=ss[1],ss[5]
        for j in range(n-1): F.append([j,n+j,n+j+1,j+1]); a,b=[(np.clip((s-v0)/(v1-v0),0,1)) for s in(ss[j],ss[j+1])]; U.append([(0,a),(1,a),(1,b),(0,b)]); MT.append(I[tex_])
        if uvw: U=[[(p[0]*(x1-x0)/uvw+x0/uvw,p[1]) for p in f] for f in U]
        g.add(V@W[:3,:3].T,F,U,MT)
    ch={4.65:'chang0',5.78:'chang1',6.23:'chang2',3.18:'chang3',2.88:'chang4'}
    for i in range(5):
        a,b=cu[i],cu[i+1]; w=b-a-2*r+.04; nm=ch[min(ch,key=lambda q:abs(q-w))]; tbox(a+r-.02,b-r+.02,co+.02,zc0,zc1,.30,nm)
        dn=['dori0','dori1','dori2','dori3','dori4']; dw=[5.27,6.40,6.85,3.5,3.8]; ex=1.38 if i in(0,) else 0; ex1=1.38 if i==4 else 0
        tbox(a,b,co+3*CH,zp+K*1.05,zp+K*(1.05+(.58 if lo else .50)),.20,dn[int(np.argmin([abs(d-(b-a)) for d in dw]))])
        if ex or ex1: x0,x1=(a-3*CH-.50,a) if ex else (b,b+3*CH+.50); tbox(x0,x1,co+3*CH,zp+K*1.05,zp+K*(1.05+(.58 if lo else .50)),.20,'dori4'); endcap(g,W,x0 if ex else x1,-1 if ex else 1,co+3*CH,zp+K*1.40)
    ov=.62; tbox(cu[0]-ov,cu[-1]+ov,co+.04,zc1,zp,.46,'pyeong',2.4)
    for sg in(-1,1): xe=(cu[-1]+ov)*sg+sg*.004; V=np.array([(xe,-co-.04-.24*sg,zc1),(xe,-co-.04+.24*sg,zc1),(xe,-co-.04+.24*sg,zp),(xe,-co-.04-.24*sg,zp)]); g.add(V@W[:3,:3].T,[[0,1,2,3]],[[(0,0),(1,0),(1,1),(0,1)]],I['pyend'])
    # bracket sets
    pos=[]; C=[];CC=[]
    for i in range(5):
        a,b=cu[i],cu[i+1]; n=nb[i]
        for j in range(n+1): (CC if j==0 else C).append(a+(b-a)*j/(n+1)); 
    CC.append(cu[-1]); allp=sorted(C+CC); f=lambda u:W@frame((u,-co,zp),(1,0,0),(0,1,0),(0,0,K))
    SC.put('cluster',[f(u) for u in C]); SC.put('cluster_col',[f(u) for u in CC])
    d=np.array([1,-1,0])/2**.5; SC.put('cluster_col',[W@frame((cu[-1],-co,zp),np.array([1,1,0])/2**.5,-d*1.38,(0,0,K))])
    for sgn in (.30,.62): SC.put('cluster',[W@frame((cu[-1]+sgn*1.0,-co,zp),(1,0,0),(0,1,0),(0,0,K)),W@frame((cu[-1],-co-sgn*1.0,zp),(0,1,0),(-1,0,0),(0,0,K))])
    for a,b in zip(allp[:-1],allp[1:]):
        w=b-a; V=np.array([(a,-co+.05,zp),(b,-co+.05,zp),(b,-co+.05,zp+K*.64),(a,-co+.05,zp+K*.64)]); g.add(V@W[:3,:3].T,[[0,1,2,3]],[[(.5-w/2/1.36,0),(.5+w/2/1.36,0),(.5+w/2/1.36,1),(.5-w/2/1.36,1)]],I['pobyeok'])
    X0,X1=cu[0],cu[-1]
    def lb(j,z,h=.13,w=.10,mat='green'): e=j*CH+.04; tbox_(X0-e,X1+e,co+j*CH,z,z+h,w,mat)
    def tbox_(x0,x1,o,z0,z1,d,mat): c=q((x0+x1)/2,o,(z0+z1)/2); s=(x1-x0,d,z1-z0); box(g,c,s if k%2==0 else (s[1],s[0],s[2]),.008,I[mat])
    for lv in(2,3): lb(0,(.13+lv*TH)*K+zp)
    lb(1,(.13+3*TH)*K+zp); lb(2,(.13+4*TH-.04)*K+zp)
    for j in range(3): tbox_(X0-j*CH-.30,X1+j*CH+.30,co+(j+.5)*CH,zp+K*(.13+(j+1.75)*TH),zp+K*(.13+(j+1.75)*TH)+.015,CH,'armtop')
    tbox_(X0,X1,co-.1,zp+K*1.0,zp+2.1*K,.06,'dark')
    if lo: lower_wall(g,cu,co,W,k,tbox_)
    else: upper_wall(g,cu,co,W,k,tbox_)
def lower_wall(g,cu,co,W,k,bx):
    r=LO.cr
    bx(cu[0],cu[-1],co,HP,4.03,.26,'red'); bx(cu[0],cu[-1],co,6.99,7.29,.20,'red'); bx(cu[0],cu[-1],co,7.90,8.02,.20,'red')
    for i in range(5):
        a,b=cu[i]+r+.13,cu[i+1]-r-.13; n=3 if (b-a)<4.5 and k%2==0 and i in(0,4) or (b-a)>4 and k%2 else (2 if k%2 and (b-a)<3.2 else 4); n=3 if abs((cu[i+1]-cu[i])-5.27)<.1 else (2 if k%2 else 4); w=(b-a)/n
        for x in(a-.065,b+.065): bx(x-.08,x+.08,co,4.03,7.9,.18,'red')
        out=i in(0,4)
        if out:
            bx(a,b,co,4.40,4.56,.20,'red'); bx(a,b,co+.02,4.03,4.10,.18,'red'); bx(a,b,co-.03,4.08,4.42,.05,'green')
            for j in range(9): bx(a+(b-a)*j/8-.05,a+(b-a)*j/8+.05,co+.02,4.08,4.42,.14,'red')
        for j in range(n): 
            nm=('leafs_' if out else 'leaf_')+f'{w:.2f}'; SC.lib.setdefault(nm,('leafs' if out else 'leaf',w-.012)); SC.put(nm,[W@frame((a+(j+.5)*w,-co,4.565 if out else 4.035),(1,0,0),(0,1,0),(0,0,1))]); nm=f'trans_{w:.2f}'; SC.lib.setdefault(nm,('trans',w-.012)); SC.put(nm,[W@frame((a+(j+.5)*w,-co,7.30),(1,0,0),(0,1,0),(0,0,1))])
def upper_wall(g,cu,co,W,k,bx):
    r=UP.cr; bx(cu[0],cu[-1],co,13.2,13.52,.16,'red'); bx(cu[0],cu[-1],co,14.38,14.47,.16,'red'); bx(cu[0],cu[-1],co-.05,13.2,14.47,.05,'reddk')
    for i in range(5):
        a,b=cu[i]+r+.02,cu[i+1]-r-.02; n=2 if (cu[i+1]-cu[i])<4.2 else 4; w=(b-a)/n
        for j in range(n+1): bx(a+j*w-.13,a+j*w+.13,co,13.5,14.40,.15,'red')
        for j in range(n): nm=f'win_{w-.27:.2f}'; SC.lib.setdefault(nm,('win',w-.27)); SC.put(nm,[W@frame((a+(j+.5)*w,-co,13.52),(1,0,0),(0,1,0),(0,0,1))])
    # plastered flashing along the wall foot
    X=cu[-1]+.36; Y=co+.36; P_=np.array([(-X,-Y,12.80),(X,-Y,12.80)])
    V=np.array([(-X,-Y,12.70),(X,-Y,12.70),(X-.05,-Y+.05,13.22),(-X+.05,-Y+.05,13.22),(X-.33,-Y+.33,13.33),(-X+.33,-Y+.33,13.33)]); g.add(V@W[:3,:3].T,[[0,1,2,3],[3,2,4,5]],None,I['plaster'],.4)
def signboard():
    g=SC.g('sign'); th=np.radians(28); R=frame((0,-10.98,15.30),(1,0,0),(0,np.cos(th),np.sin(th)),(0,-np.sin(th),np.cos(th)))   # top leans outward
    W_,H_=4.45,1.42; f=.25; box(g,(0,.02,H_/2),(W_,.05,H_),.005,I['signbg'],T=R)
    V=np.array([(-W_/2,-.012,0),(W_/2,-.012,0),(W_/2,-.012,H_),(-W_/2,-.012,H_)])@R[:3,:3].T+R[:3,3]; g.add(V,[[0,1,2,3]],[[(0,0),(1,0),(1,1),(0,1)]],I['gold'])
    for a,b,n in(((-W_/2,0),(W_/2,0),(0,-1)),((-W_/2,H_),(W_/2,H_),(0,1)),((-W_/2,0),(-W_/2,H_),(-1,0)),((W_/2,0),(W_/2,H_),(1,0))):   # splayed frame boards with mitred corners
        a,b,n=map(lambda q:np.array(q,float),(a,b,n)); d=(b-a)/np.linalg.norm(b-a); A2,B2=a-d*f+n*f,b+d*f+n*f; L=np.linalg.norm(b-a)
        V=np.array([(a[0],-.015,a[1]),(b[0],-.015,b[1]),(B2[0],-.13,B2[1]),(A2[0],-.13,A2[1]),(A2[0],.03,A2[1]),(B2[0],.03,B2[1])])@R[:3,:3].T+R[:3,3]; F_=[[0,1,2,3],[3,2,5,4]]; s=n[0]*d[1]-n[1]*d[0]
        U_=[[(0,1),(L/1.2,1),((L+f)/1.2,0),(-f/1.2,0)],[(0,0),(1,0),(1,1),(0,1)]]; g.add(V,F_ if s>0 else [q[::-1] for q in F_],U_ if s>0 else [q[::-1] for q in U_],[I['signfr'],I['red']])
        box(g,(*((a+b)/2+n*.012)[[0]],-.022,((a+b)/2+n*.012)[1]),(abs(b-a)[0]+.05 if d[0] else .025,.03,abs(b-a)[1]+.05 if d[1] else .025),.004,I['green'],T=R)
def interior():
    g=SC.g('inner')
    for s,c in(((29.6,.05,5),(0,-9.9,6.3)),((29.6,.05,5),(0,9.9,6.3)),((.05,20.4,5),(-14.5,0,6.3)),((.05,20.4,5),(14.5,0,6.3))): box(g,c,s,.001,I['dark'])
    box(g,(0,0,8.75),(30.6,21.4,.1),.01,I['dark']); box(g,(0,0,15.5),(27.4,18.2,.1),.01,I['dark'])
def build():
    for k in range(4):
        roof(LO,k,'lo'); roof(UP,k,'up'); bays(LO,k,'lo'); bays(UP,k,'up')
    ridges(); signboard(); interior()
    SC.lib.update(convex=('m',P.tile_convex()),convex_end=('m',P.tile_convex(end=True)),concave=('m',P.tile_concave()),concave_end=('m',P.tile_concave(end=True)),rafter=('m',P.rafter()),buyeon=('m',P.buyeon()),cluster=('m',P.cluster()),cluster_col=('m',P.cluster(True)))
    for n,v in list(SC.lib.items()):
        if v[0]=='leaf': SC.lib[n]=('m',P.lattice_leaf(v[1],2.93))
        if v[0]=='leafs': SC.lib[n]=('m',P.lattice_leaf(v[1],2.40,True,0))
        if v[0]=='trans': SC.lib[n]=('m',P.lattice_leaf(v[1],.59,False,0))
        if v[0]=='win': SC.lib[n]=('m',P.lattice_leaf(v[1],.86,False,0,back='dark'))
    return SC
if __name__=='__main__':
    P.bracket_textures(); s=build(); print({n:sum(len(a) for a in v) for n,v in s.inst.items()}); print({n:len(m.f) for n,m in s.m.items()})
