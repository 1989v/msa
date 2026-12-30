"""stone terraces, balustrades, stairs, paving and lawn joints"""
import numpy as np
from kit import *
import parts as P
from parts import I
from gjj_hall import SC,rng,HP
H1,H2=1.54,2.80
LX,LF,LB=26.4,-34.1,22.1; UX,UF,UB=21.9,-27.7,17.5; PX,PF,PB=17.25,-12.65,12.65
def course(g,p,q,n,z0,z1,out=0,dep=.5,lmin=1.3,lmax=2.6,b=.014,mat='stone'):
    """row of blocks from p to q (xy); n outward normal"""
    p,q,n=map(lambda a:np.array(a,float),(p,q,n)); d=q-p; L=np.linalg.norm(d); d/=L; x=-rng.random()*.5
    while x<L:
        w=rng.uniform(lmin,lmax); a,c=max(x,0),min(x+w,L)
        if L-c<.5: c=L
        o=out+rng.normal()*.005; box(g,(0,0,0),(c-a-.010,dep,z1-z0-.008),b,I[mat],jit=.012,T=frame((*(p+d*(a+c)/2+n*(o-dep/2)),(z0+z1)/2),(*d,0),(-n[0],-n[1],0),np.cross((*d,0),(-n[0],-n[1],0)))); x=c
        if c>=L: break
def coping(g,p,q,n,z,ov=.17,h=.36):
    p,q,n=map(lambda a:np.array(a,float),(p,q,n)); d=q-p; L=np.linalg.norm(d); d/=L; x=0
    pr=np.array([(-.62,0),(ov,0),(ov+.012,-.012),(ov+.012,-.155),(ov,-.165),(ov-.06,-.20),(ov-.115,-.27),(ov-.13,-h),(-.62,-h)])
    while x<L-.01:
        w=rng.uniform(2.,3.4); c=min(x+w,L); c=L if L-c<.8 else c; r=rng.random(); dz=rng.normal()*.003
        extrude(g,pr,c-x-.009,I['stone'],T=frame((*(p+d*(x+c)/2),z+dz),(*n,0),(*(d*(1 if n[0]*d[1]-n[1]*d[0]>0 else -1)),0),(0,0,1)),rnd=r,bev=.006); x=c
def flat(g,x0,x1,y0,y1,z,zf,mat):
    nx,ny=(max(1,int((x1-x0)/1.6)),max(1,int((y1-y0)/1.6))) if zf else (1,1)
    X,Y=np.meshgrid(np.linspace(x0,x1,nx+1),np.linspace(y0,y1,ny+1),indexing='ij'); Z=np.full(X.shape,float(z))+(np.vectorize(zf)(X,Y) if zf else 0); grid(g,np.stack([X,Y,Z],-1),I[mat])
def slabs(g,x0,x1,y0,y1,z,rh=(.55,1.0),rw=(.7,1.7),gap=.022,jit=.05,dz=.008,mat='slab',th=.12,skip=None,zf=None,joints=None):
    return flat(g,x0,x1,y0,y1,z,zf,'court' if mat=='slab' and jit>.06 else mat)
    y=y0
    while y<y1-.05:
        h=rng.uniform(*rh); h=y1-y if y1-(y+h)<rh[0]*.7 else h; x=x0; ph=rng.random(4)*6
        w1=lambda X:y+(jit*1.2*np.sin(X*.55+ph[0])+jit*.7*np.sin(X*1.9+ph[1]) if y>y0 else 0); 
        while x<x1-.05:
            w=rng.uniform(*rw); w=x1-x if x1-(x+w)<rw[0]*.7 else w; a,b=x+gap/2,x+w-gap/2; j=lambda:rng.normal()*jit*.5
            Q=np.array([(a+j()*(x>x0),w1(a)+gap/2+j()*.4),((a+b)/2,w1((a+b)/2)+gap/2+j()*.5),(b,w1(b)+gap/2+j()*.4),(b+j()*(x+w<x1),y+h/2),(b,y+h-gap/2+j()*.6),((a+b)/2+j(),y+h-gap/2+j()*.6),(a,y+h-gap/2+j()*.6),(a+j()*(x>x0),y+h/2+j())]); cen=Q.mean(0)
            if not(skip and skip(*cen)):
                zc=z+rng.normal()*dz+(zf(*cen) if zf else 0); n=8; I_=cen+(Q-cen)*(1-.022/np.linalg.norm(Q-cen,axis=1)[:,None]); tl=rng.normal(size=2)*.006
                zt=lambda A:zc+(A-cen)@tl; V=np.concatenate([[[*cen,zc+.002]],np.c_[I_,zt(I_)],np.c_[Q,zt(Q)-.014],np.c_[Q,np.full(n,z-th)]]); F_=[[0,1+k,1+(k+1)%n] for k in range(n)]+[[1+n*l+(k+1)%n+0,1+n*l+k,1+n*(l+1)+k,1+n*(l+1)+(k+1)%n] for l in(0,1) for k in range(n)]
                if area(Q)<0: F_=[f[::-1] for f in F_]
                g.add(V,F_,[V[f][:,:2] for f in F_],I[mat])
                if joints is not None: joints.append((*Q[rng.integers(0,8)],zc-.03)); joints.append((*((Q[1]+Q[2])/2),zc-.03))
            x+=w
        y+=h
def rail(g,p,q,z,posts=(True,True)):
    """octagonal rail on lotus balusters between two posts"""
    p,q=np.array(p,float),np.array(q,float); d=q-p; L=np.linalg.norm(d); d/=L; a=(np.arange(8)+.5)/8*2*np.pi; oc=np.c_[np.cos(a)*.115,np.sin(a)*.10]
    n=max(1,round(L/2.2)); 
    for i in range(n):
        s,e=L*i/n+.004,L*(i+1)/n-.004; dz=rng.normal()*.003; sweep(g,oc,[(*(p+d*s),z+.715+dz),(*(p+d*e),z+.715+dz)],I['stone'])
    m=max(1,round((L-.5)/.86)); an=np.arctan2(d[1],d[0]); SC.put('baluster',[T((*(p+d*(.50+(L-1.0)*(i/(m-1) if m>1 else .5))),z),rz=an+rng.normal()*.03,s=(.80*rng.uniform(.97,1.03),.92,1.)) for i in range(m)])
def post(g,x,y,z,ang=0,beast=True,h=.92,w=.40):
    """chamfered shaft with sunk panels, lotus skirt, bead ring, flared seat"""
    rot=np.pi/8; k=w/2/np.cos(np.pi/8)
    a=.5*w; c=.115; O=np.array([(a,-a+c),(a,a-c),(a-c,a),(-a+c,a),(-a,a-c),(-a,-a+c),(-a+c,-a),(a-c,-a)]); r=rng.random()
    lv=[(1,0),(1,h-.20),(1.10,h-.185),(1.30,h-.16),(1.26,h-.13),(1.02,h-.075),(.92,h-.06),(.98,h-.045),(.98,h-.02),(.90,h-.01),(1.02,h+.03),(1.26,h+.10),(1.26,h+.15),(1.18,h+.165)]
    V=np.concatenate([np.c_[O*s+[x,y],np.full(8,z+q)] for s,q in lv]); n=8; g.add(V,[[l*n+i,l*n+(i+1)%n,(l+1)*n+(i+1)%n,(l+1)*n+i] for l in range(len(lv)-1) for i in range(n)]+[[(len(lv)-1)*n+i for i in range(n)]],None,I['stone'],r)
    for i in range(0,8,2):
        p=(O[i]+O[(i+1)%8])/2; d=p/np.linalg.norm(p); t=np.array([-d[1],d[0]])
        for sg in(-1,1): q=p+d*.001+t*sg*(a-c-.028); box(g,(x+q[0],y+q[1],z+(h-.2)/2),(.012,.012,h-.34),.003,I['stone'],r)
    lathe(g,[(a*1.0,h-.058),(a*1.12,h-.035),(a*1.0,h-.012)],8,I["stone"],c=(x,y,z),cap=False,rnd=r,rot=np.pi/8)
    for i in range(0): an=i/20*2*np.pi; m=max(abs(np.cos(an)),abs(np.sin(an)))**.5; lathe(g,[(.0,-.024),(.022,-.012),(.024,0),(.022,.012),(0,.024)],6,I['stone'],1,1,(x+np.cos(an)*a*.99/m**.6,y+np.sin(an)*a*.99/m**.6,z+h-.035),rnd=r)
    if beast: SC.put(f'seat{rng.integers(0,3)}',[T((x,y,z+h+.155),rz=ang,s=1.0)])
def side_stair(g,W,c,z0,z1,w=2.9,pr=2.2,n=6):
    """curved stringers with a scroll; W maps local (u, -out) to world"""
    M_=W; H=z1-z0; bx=lambda ce,s,r=None:box(g,ce,s,.014,I['stone'],jit=.006,T=M_)
    for i in range(n): d=(pr-.2)/n; top=z0+H*(n-i)/(n+0)-H/(n)*0; top=z0+H*(1-(i+0)/n)-.0; bx((c,-(d*(i+.5))-.0,(z0+top-H/n*0)/2+(-.0)),(w-.02,d+.02+.03,top-z0-.004)) if i>0 else bx((c,-d*.5,(z0+top-.02)/2),(w-.02,d+.03,top-z0-.02))
    bx((c,-pr/2-.06,z0+.05),(w+.95,pr+.35,.13))
    r=.23; prof=cat([(0,.02),(0,H+.05),(.30,H+.05)],bez((.30,H+.05),(1.15,H+.05),(1.62,H*.72),(1.72,.52+.10)),bez((1.72,.62),(1.80,.70),(1.98,.70),(2.10,.60)),bez((2.10,.60),(2.24,.44),(2.16,.24),(1.99,.22)),[(1.93,.02)])
    for sx in(-1,1):
        extrude(g,prof,.36,I['stone'],T=M_@frame((c+sx*(w/2+.18),0,z0),(0,-1,0),(1,0,0),(0,0,1)),bev=.03)
        t=np.linspace(0,3.4*np.pi,20); R=.20*(1-t/13); SP=np.c_[np.zeros(20),-(1.96+R*np.cos(t+.8)),z0+.44+R*np.sin(t+.8)]
        for f in(-1,1): SPp=SP+[c+sx*(w/2+.18)+f*.182,0,0]; a=np.arange(4)/4*2*np.pi; sweep(g,np.c_[np.cos(a),np.sin(a)]*.018,SPp@M_[:3,:3].T+M_[:3,3],I['stone'],up=M_[:3,0],smooth=True)
def front_stair(g,ye,z0,z1,n,pr=3.0,plat=False):
    H=z1-z0; d=pr/n; bx=lambda c,s,m='stone',b=.014:box(g,c,s,b,I[m],jit=.005)
    for i in range(n):
        top=z0+H*(1-i/n); y=ye-d*(i+.5)
        for sx in(-1,1): bx((sx*2.40,y,(z0+top)/2),(1.52,d+.03,top-z0-.004))
        if i>=n-2: bx((-.82,y,(z0+top)/2),(1.62,d+.03,top-z0-.004)); bx((.82,y,(z0+top)/2),(1.62,d+.03,top-z0-.004)); continue
        h=H/n; yy=ye-d*(i+1)
        for sx in(-1,1):
            bx((sx*.835,y,(z0+top)/2),(.70,d+.03,top-z0-.004)); V=np.array([(sx*.835-.335,yy-.018,top-h+.012),(sx*.835+.335,yy-.018,top-h+.012),(sx*.835+.335,yy-.018,top-.02),(sx*.835-.335,yy-.018,top-.02)]); g.add(V,[[0,1,2,3]],[[(0,0),(1,0),(1,1),(0,1)]],I['h_scroll'])
        bx((0,y,(z0+top-.12)/2),(.95,d+.03,max(.02,top-z0-.12)))
    m_=(n-2)/n; a=np.arctan2(H,pr); L=np.hypot(H,pr)*m_-.12; cy=ye-pr*m_/2; cz=z0+H*(1-m_/2)+.05; R=frame((0,cy,cz),(1,0,0),(0,np.cos(a),np.sin(a)),(0,-np.sin(a),np.cos(a))); box(g,(0,0,-.10),(.94,L,.26),.015,I['stone'],T=R); V=np.array([(-.45,-L/2+.02,.0315),(.45,-L/2+.02,.0315),(.45,L/2-.02,.0315),(-.45,L/2-.02,.0315)])@R[:3,:3].T+R[:3,3]; g.add(V,[[0,1,2,3]],[[(0,0),(1,0),(1,1),(0,1)]],I['h_phoenix'])
    for sx in(-1,1): R=frame((sx*1.41,cy,cz-.02),(1,0,0),(0,np.cos(a),np.sin(a)),(0,-np.sin(a),np.cos(a))); box(g,(0,0,-.12),(.44,L+.06,.30),.02,I['stone'],T=R); SC.put('lying',[R@T((0,.02,.02),s=(1.0,L/2.72,.95))])
    for sx in(-1,1):  # stringer with rail and posts
        x=sx*3.36; pr2=pr+.1; extrude(g,[(0,0),(0,H+.04),(.25,H+.04),(pr2,.26),(pr2+.1,0)],.40,I['stone'],T=frame((x,ye,z0),(0,-1,0),(1,0,0),(0,0,1)),bev=.02)
        post(g,x,ye+.22,z1,0,True,.92); box(g,(x+sx*.02,ye-pr-.86,z0+.05),(.80,1.02,.12),.02,I['stone'],jit=.004); SC.put('guardian',[T((x+sx*.02,ye-pr-.80,z0+.105),s=.80)]); post(g,x,ye-pr-.05,z0+.42,0,True,.86)
        o=np.array([(-.10,-.09),(.10,-.09),(.10,.09),(-.10,.09)]); sweep(g,o,[(x,ye+.05,z1+.80),(x,ye-pr+.10,z0+1.12)],I['stone'])
        # stringer top runs (ye-.25,H+.04)->(ye-pr2,.26); balusters stand square to that slope, as in the stair photo
        A=np.array([x,ye-.25,z1+.04]); B=np.array([x,ye-pr2,z0+.26]); sd=(B-A)/np.linalg.norm(B-A); nz=np.cross((1,0,0),sd); nz*=np.sign(nz[2]); R0=np.array([x,ye+.05,z1+.80]); gap=float((R0-A)@nz)-.09
        for t in(.17,.47,.77): o=A+(B-A)*t-nz*.008; h_=(float((np.array([x,ye+.05,z1+.80])+(np.array([x,ye-pr+.10,z0+1.12])-np.array([x,ye+.05,z1+.80]))*t-o)@nz)-.088)/.615; SC.put('baluster',[frame(o,sd*.78,np.cross(nz,sd)*.92,nz*h_)])
        box(g,(x,ye-pr-.07,z0+.21),(.46,.50,.42),.018,I['stone'],jit=.004)
def terrace(g,X,F_,B_,z0,z1,nc,sy,fw=3.6,bw=1.95,sw=1.80):
    cp=z1-.36; hs=np.linspace(z0-.06,cp,nc+1); E=[((-X,F_),(X,F_),(0,-1)),((X,F_),(X,B_),(1,0)),((X,B_),(-X,B_),(0,1)),((-X,B_),(-X,F_),(-1,0))]
    for p,q,n in E:
        for i in range(nc): course(g,p,q,n,hs[i],hs[i+1],out=.012*(nc-i))
        coping(g,p,q,n,z1)
    e=.0; zr=z1; y0,y1=F_+e,B_-e; xx=X-e
    for x,y,a in((-xx,y0,-.78),(xx,y0,.78),(xx,y1,2.35),(-xx,y1,-2.35)): post(g,x,y,zr,a)
    for x,y,a in((-X-.35,F_-.35,-.785),(X+.35,F_-.35,.785)): SC.put('cbeast',[T((x+.12*np.sign(-x),y+.12,z1-.30),rz=a,s=.85)])
    for sx in(-1,1):
        rail(g,(sx*xx,y0),(sx*(fw),y0),zr); rail(g,(sx*xx,y1),(sx*bw,y1),zr); post(g,sx*bw,y1,zr,np.pi)
        ys=sorted([y0,y1]+[c+s*sw for c in sy for s in(-1,1)])
        for i in range(0,len(ys),2): rail(g,(sx*xx,ys[i]),(sx*xx,ys[i+1]),zr)
        for c in sy:
            for s in(-1,1): post(g,sx*xx,c+s*sw,zr,sx*np.pi/2)
def build():
    g=SC.g('terrace'); S=(-14.5,-.1); J=[]
    terrace(g,LX,LF,LB,0,H1,3,S); terrace(g,UX,UF,UB,H1,H2,2,S)
    for sx,k in((1,1),(-1,3)):
        W=T(rz=k*np.pi/2)
        for c in S:
            for X,z0,z1,n in((LX,0,H1,6),(UX,H1,H2,5)): R=frame((sx*(X+.10),c,0),(0,sx,0),(-sx,0,0),(0,0,1)); side_stair(g,R,0,z0,z1,n=n)
    for Y,z0,z1,n in((LB,0,H1,6),(UB,H1,H2,5)): side_stair(g,frame((0,Y+.10,0),(-1,0,0),(0,-1,0),(0,0,1)),0,z0,z1,w=3.0,pr=1.9,n=n)
    front_stair(g,LF-.12,0,H1,7); front_stair(g,UF-.12,H1,H2,6,2.75)
    tp=SC.g('paving'); inside=lambda X,F_,B_:(lambda x,y:-X<x<X and F_<y<B_)
    slabs(tp,-LX+.6,LX-.6,LF+.6,LB-.6,H1+.0,(.6,.95),(.8,1.9),.016,.035,.004,skip=inside(UX-.3,UF+.3,UB-.3),joints=J)
    rise=lambda x,y:.16*np.clip(1-max(max(abs(x)-PX,0)/5,max(PF-y,0)/14,max(y-PB,0)/5),0,1)
    slabs(tp,-UX+.6,UX-.6,UF+.6,UB-.6,H2,(.6,.95),(.8,1.9),.016,.035,.004,skip=inside(PX-.2,PF+.2,PB-.2),zf=rise,joints=J)
    gx,gy=np.meshgrid(np.linspace(-UX+.5,UX-.5,6),np.linspace(UF+.5,UB-.5,6),indexing='ij'); grid(tp,np.stack([gx,gy,H2-.045+np.vectorize(rise)(gx,gy)],-1),I['soil'])
    # hall platform
    zb=H2+.10; E=[((-PX,PF),(PX,PF),(0,-1)),((PX,PF),(PX,PB),(1,0)),((PX,PB),(-PX,PB),(0,1)),((-PX,PB),(-PX,PF),(-1,0))]
    for p,q,n in E: course(g,p,q,n,zb,HP-.27,.0,.6,1.4,2.4); course(g,p,q,n,HP-.27,HP,.07,.9,1.8,3.2)
    slabs(tp,-PX+.8,PX-.8,PF+.8,PF+3.2,HP,(.42,.44),(.42,.44),.010,.0,.002,mat='brick'); slabs(tp,-PX+.8,PX-.8,PB-3.2,PB-.8,HP,(.42,.44),(.42,.44),.010,.0,.002,mat='brick')
    for sx in(-1,1): slabs(tp,min(sx*(PX-.8),sx*14.2),max(sx*(PX-.8),sx*14.2),PF+3.2,PB-3.2,HP,(.42,.44),(.42,.44),.010,.0,.002,mat='brick')
    for i,(w,z) in enumerate(((20.4,.56),(21.0,.28))): course(g,(-w/2,PF-.36*(i+1)),(w/2,PF-.36*(i+1)),(0,-1),zb,HP-.89+.10+z*(1.0),0,.40,1.6,2.8)
    for sx in(-1,1):   # incense tripods
        c=(sx*16.6,-14.3,H2+.10); lathe(g,[(.62,0),(.62,.22),(.50,.30)],8,I['stone'],c=c,smooth=False); z=c[2]+.30
        lathe(g,[(.05,.42),(.30,.44),(.46,.56),(.52,.74),(.46,.92),(.40,.98),(.50,1.04),(.52,1.08),(.44,1.08),(.38,1.0),(.05,.9)],36,I['bronze'],c=(c[0],c[1],z))
        for a in(0,2.09,4.19): p=np.array([np.cos(a),np.sin(a)]); an=np.arange(10)/10*2*np.pi; sweep(g,np.c_[np.cos(an),np.sin(an)]*.075,[(c[0]+p[0]*.30,c[1]+p[1]*.30,z+.62),(c[0]+p[0]*.42,c[1]+p[1]*.42,z+.36),(c[0]+p[0]*.40,c[1]+p[1]*.40,z+.12),(c[0]+p[0]*.46,c[1]+p[1]*.46,z)],I['bronze'],smooth=True)
        for s in(-1,1): t=np.linspace(0,np.pi,12); an=np.arange(8)/8*2*np.pi; sweep(g,np.c_[np.cos(an),np.sin(an)]*.035,np.c_[c[0]+s*(.46+.05*np.sin(t)),c[1]-.17*np.cos(t),z+1.05+.34*np.sin(t)],I['bronze'],up=(1,0,0),smooth=True)
    for X,F0,B0,Z in((LX-.3,LF+.3,LB-.3,H1),(UX-.3,UF+.3,UB-.3,H2)): box(g,(0,(F0+B0)/2,Z-.10),(2*X,B0-F0,.08),.01,I['soil'])
    # courtyard
    y=SC.g('court'); JJ=[]; w=3.0
    out=lambda x,yy:(-LX-.1<x<LX+.1 and LF-.05<yy<LB+.1) or (abs(x)<w and yy<LF) 
    slabs(y,-44,44,-92,34,.0,(.42,.78),(.55,1.35),.035,.075,.010,skip=out,joints=JJ)
    slabs(y,-1.05,1.05,-92,LF-3.55,.13,(.8,1.2),(1.0,1.1),.014,.012,.004,joints=J); slabs(y,-3.0,-1.07,-92,LF-3.55,.05,(.7,1.1),(.8,1.1),.016,.015,.004); slabs(y,1.07,3.0,-92,LF-3.55,.05,(.7,1.1),(.8,1.1),.016,.015,.004); slabs(y,-4.1,4.1,LF-3.55,LF-.1,.02,(.6,.95),(.8,1.5),.016,.02,.004,joints=J)
    V=np.array([(-60,-120,-.035),(60,-120,-.035),(60,60,-.035),(-60,60,-.035)]); W_=np.array([(-190,-190,-.09),(190,-190,-.09),(190,190,-.09),(-190,190,-.09)]); SC.g('soil').add(W_,[[0,1,2,3]],None,I['soil']); SC.g('soil').add(V,[[0,1,2,3]],None,I['soil'])
    for i in range(12):
        for sx in(-1,1): box(y,(sx*10.,-41-3.4*i,.42),(.34,.24,.95),.04,I['stone'],jit=.02)
    # grass tufts in open joints and at the wall foot
    b=M()
    for i in range(16):
        a=rng.random()*6.28; r=rng.random()*.05; h=rng.uniform(.035,.085); l=rng.uniform(.01,.05); w_=.0035; p=np.array([np.cos(a)*r,np.sin(a)*r]); d=np.array([np.cos(a),np.sin(a)]); s=np.array([-d[1],d[0]])*w_
        V=[(*(p-s),0),(*(p+s),0),(*(p+d*l*.4+s*.8),h*.6),(*(p+d*l*.4-s*.8),h*.6),(*(p+d*l),h)]; b.add(V,[[0,1,2,3],[3,2,4]],None,I['grass'],smooth=False)
    SC.lib['tuft']=('m',b); pts=[]
    pick=[]
    for i in pick:
        x,yy,z=JJ[i]; k=np.sin(x*.21+1.3)*np.cos(yy*.17)+rng.normal()*.5
        if k<-.1: continue
        for _ in range(rng.integers(2,7)): pts.append(T((x+rng.normal()*.10,yy+rng.normal()*.05,-.03),rz=rng.random()*6.28,s=rng.uniform(.5,1.25)))
    pts=pts or [T((0,0,-9))]
    SC.put('tuft',pts)
