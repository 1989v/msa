"""The stone arch of 1897 laid block by block, and the monuments, pools and paths of the park around it.
Makers follow landmarks.py: local axes front = -Y, x right, z up, metres, returning (far, near, parts)."""
import numpy as np, hanok as H
from kit import *
from parts import I
from masonry import poly,quad,bump,frame_y,hole,wall,shape
from rampart import lay,beds,cell
from prison import letters,blk
pt=lambda k,x,y,z,n=(0,-1.,0):(k,np.array([x,y,z],float),np.asarray(n,float))
E4=np.eye(4)
# ---------------------------------------------------------------- pieces
_r=np.linspace(0,.999,400); WARM=_r[(_r*7.31)%1>.80]; GREY=_r[((_r*7.31)%1<.70)&(_r<.6)]; PALE=_r[((_r*7.31)%1<.70)&(_r>.70)]
def weathered(R,s,z):
    """pale grey granite a century old: most blocks close in tone, some darker, rust running down in two streaks below the spouts"""
    u=R.random(); w=.55 if 3.1<abs(s)<4.0 and z>5 else .09
    return ('stone',R.choice(WARM)) if u<w else ('granite',R.uniform(.02,.60)) if u<.60 else ('concrete',R.uniform(.35,1.)) if u<.965 else ('stone',R.choice(GREY))
def stone(g,x0,x1,y0,y1,z0,z1,R,W=E4,gap=.006,mat=None):
    """single dressed block"""
    m,u=mat or weathered(R,x0,z0); b=M(); box(b,((x0+x1)/2,(y0+y1)/2,(z0+z1)/2),(x1-x0-2*gap,y1-y0-2*gap,z1-z0-2*gap),0,I[m],u,T=W); b.uv=[cell(u)]*len(b.f); g.merge(b)
def prism_(g,W,P,y0,y1,mat,r=.5,back=False):
    """outline P=[(x,z)], counter-clockwise from the front, standing from depth y0 (front) to y1"""
    n=len(P); V=np.array([(x,y0,z) for x,z in P]+[(x,y1,z) for x,z in P]); F=[[*range(n)]]+[[(i+1)%n,i,n+i,n+(i+1)%n] for i in range(n)]+([[n+i for i in range(n)][::-1]] if back else []); g.add(V@W[:3,:3].T+W[:3,3],F,[np.array([cell(r)[0]]*len(f)) for f in F],I[mat],r)
def stroke(g,W,p,q,w,y,t=.022,groove='stone',mat='granite'):
    """raised line in a dark groove, for carved letters"""
    p,q=np.array(p,float),np.array(q,float); L=np.linalg.norm(q-p); u=(q-p)/max(L,1e-6); n=np.array([-u[1],u[0]])
    for e,yy,m,r in((w*.95,y-.003,groove,.03),(w*.5,y-t,mat,.62)):
        a,b=p-u*e,q+u*e; P=[a-n*e,b-n*e,b+n*e,a+n*e]
        if m==groove: poly(g,W,P,yy,m,r)
        else: prism_(g,W,P,yy,y,m,r)
MUN=[(.08,0,.08,1),(.08,1,.42,1),(.08,.80,.42,.80),(.08,.60,.42,.60),(.42,1,.42,.60),(.58,1,.58,.60),(.58,1,.92,1),(.58,.80,.92,.80),(.58,.60,.92,.60),(.92,1,.92,0),(.92,0,.80,.05)]
IP=[(.5,1.0,.5,.84),(.10,.80,.90,.80),(.30,.64,.38,.12),(.70,.64,.60,.12),(.02,.06,.98,.06)]
DOK=[(.30,1,.04,.74),(.08,.96,.24,.72),(.24,.72,.27,.30),(.27,.30,.19,0),(.19,0,.06,.05),(.24,.56,.04,.36),(.26,.40,.03,.16),(.44,1,.95,1),(.44,1,.44,.78),(.95,1,.95,.78),(.44,.78,.95,.78),(.61,1,.61,.78),(.78,1,.78,.78),(.50,.78,.38,.50),(.46,.63,.95,.63),(.95,.63,.92,.04),(.92,.04,.82,.07),(.52,.49,.80,.49),(.80,.49,.80,.28),(.80,.28,.52,.28),(.52,.28,.52,.49),(.66,.58,.66,.06),(.46,.07,.80,.12)]
def plaque(g,W,x,z,s,what,y=-.05):
    """one square slab of the inscription: a list of strokes in a unit square, or None for the taegeuk between its four trigrams"""
    e=s/2-.004; prism_(g,W,[(x-e,z-e*.92),(x+e,z-e*.92),(x+e,z+e*.92),(x-e,z+e*.92)],y,.02,'granite',.35+.12*np.sin(x*3)); k=s*.62; w=s*.055
    if what: [stroke(g,W,(x+(a-.5)*k,z+(b-.5)*k),(x+(c-.5)*k,z+(d-.5)*k),w,y) for a,b,c,d in what]; return
    r=s*.20; a=np.linspace(0,2*np.pi,13); c=np.c_[x+np.cos(a)*r,z+np.sin(a)*r]; [stroke(g,W,p,q,w*.55,y) for p,q in zip(c[:-1],c[1:])]; t=np.linspace(0,np.pi,6); q=np.r_[np.c_[x-r/2-np.cos(t)*r/2,z+np.sin(t)*r/2],np.c_[x+r/2-np.cos(t)*r/2,z-np.sin(t)*r/2][1:]]; [stroke(g,W,p,q_,w*.55,y) for p,q_ in zip(q[:-1],q[1:])]
    for sx,sy,code in((-1,1,'111'),(1,-1,'000'),(1,1,'010'),(-1,-1,'101')):
        d=np.array([sx,sy])/2**.5; n=np.array([-d[1],d[0]]); o=np.array([x,z])
        for i,b in enumerate(code):
            m=o+d*s*(.30+.075*i)
            for l0,l1 in(((-.13,.13),) if b=='1' else ((-.13,-.025),(.025,.13))): stroke(g,W,m+n*l0*s,m+n*l1*s,w*.42,y)
def blossom_(g,W,x,z,s,y):
    """plum blossom on its stem between two sprays of leaves, in low relief"""
    def dome(c,a,b,rot,h=.030,mat='granite'):
        t=np.linspace(0,2*np.pi,9)[:-1]; P=np.c_[np.cos(t)*a,np.sin(t)*b]@np.array([[np.cos(rot),np.sin(rot)],[-np.sin(rot),np.cos(rot)]])+c; V=np.array([(px,y-.002,pz) for px,pz in P]+[(*(c[0],),y-h,c[1])]); F=[[i,(i+1)%8,8] for i in range(8)]; g.add(V@W[:3,:3].T+W[:3,3],F,[np.array([cell(.7)[0]]*3)]*8,I[mat],.7)
    c=np.array([x,z+s*.10]); [dome(c+np.array([np.cos(a),np.sin(a)])*s*.105,s*.085,s*.070,a) for a in np.pi/2+np.arange(5)*2*np.pi/5]; dome(c,s*.03,s*.03,0,.045,'stone'); stroke(g,W,(x,z-s*.05),(x,z-s*.40),s*.018,y)
    for q in(-1,1):
        for i in range(7): t=i/6; dome(np.array([x+q*s*(.10+.17*np.sin(np.pi*(.18+.62*t))),z+s*(-.38+.80*t)]),s*.055,s*.022,q*(1.9-1.5*t) if q>0 else np.pi+q*(1.9-1.5*t),.018)
# ---------------------------------------------------------------- the arch
def _gate(w=11.3,d=6.1,lite=False):
    """arch of pale granite: interlocked corner blocks, columns set into the corners of the passage under stacked mouldings, a brick vault, inscriptions on both sides, a turned balustrade between four corner piers"""
    S=H.Scene(); g=S.g('b'); hx,hy=w/2,d/2; r,zs,t,nk,zf,zn,zc=2.35,8.0,.82,.72,.62,2.2,11.94; R=np.random.default_rng(11); Z=beds(zf,zc,.31,R,.05); RO=r+t
    front=lambda s,z,o:(s,-hy-o,z); rear=lambda s,z,o:(-s,hy+o,z); right=lambda s,z,o:(hx+o,s,z); left=lambda s,z,o:(-hx-o,-s,z); WF,WB=E4.copy(),frame((0,0,0),(-1,0,0),(0,-1,0),(0,0,1)); WF[1,3]=-hy; WB[1,3]=hy
    j=lambda z:int(np.searchsorted(Z,z,'right'))-1; long_=lambda z:j(z)%2==0
    def edge(z): return r if z<zn else r+nk if z<zs else float(np.sqrt(max(0,RO**2-(z-zs)**2)))
    # foundation course and hidden core
    for s in(-1,1):
        a,b=sorted((s*r,s*(hx+.09))); blk(g,a,b,-hy-.09,hy+.09,-1.2,0,'stone'); n=4
        for i in range(n):
            y0,y1=-hy-.09+(d+.18)*i/n,-hy-.09+(d+.18)*(i+1)/n; m=a+(b-a)*(.42 if i%2 else .56); stone(g,a,m,y0,y1,0,zf,R); stone(g,m,b,y0,y1,0,zf,R)
    if lite:
        for W in(WF,WB): poly(g,W,[(-hx,zf),(-r,zf),(-r,zs)]+[(-hx,zs)],0,'granite',.5); poly(g,W,[(r,zf),(hx,zf),(hx,zs),(r,zs)],0,'granite',.5); a=np.linspace(np.pi,0,11); [poly(g,W,[(np.cos(p)*r,zs+np.sin(p)*r),(np.cos(q)*r,zs+np.sin(q)*r),((np.cos(q)*r) if 0<k<9 else hx*np.sign(np.cos(q)) if k==9 else np.cos(q)*r,zc),((np.cos(p)*r) if 0<k<10 else -hx,zc)],0,'granite',.5) for k,(p,q) in enumerate(zip(a[:-1],a[1:]))]
        poly(g,WF@T((0,0,0)),[(r,zs),(hx,zs),(hx,zc)],0,'granite',.5); poly(g,WB,[(r,zs),(hx,zs),(hx,zc)],0,'granite',.5)
        for s in(-1,1): quad(g,E4,*([(s*hx,-hy*s,zf),(s*hx,hy*s,zf),(s*hx,hy*s,zc),(s*hx,-hy*s,zc)]),'granite'); quad(g,E4,*([(s*r,hy*s,0),(s*r,-hy*s,0),(s*r,-hy*s,zs),(s*r,hy*s,zs)]),'granite')
    else:
        Q=lambda z:.80 if long_(z) else .52
        for f,(sd,seed) in {front:(0,1),rear:(0,2)}.items():
            def ends(z):
                e=edge(z); a=hx-Q(z); return [(-a,-e),(e,a)] if e>.02 else [(-a,a)]
            lay(g,f,Z,ends,weathered,(.45,1.05),seed=seed,rough=.012,gap=.007)
        for f,seed in((right,3),(left,4)): lay(g,f,Z,lambda z:[(-hy+(.52 if long_(z) else .80),hy-(.52 if long_(z) else .80))],weathered,(.45,1.05),seed=seed,rough=.012,gap=.007)
        for z0,z1 in zip(Z[:-1],Z[1:]):
            L=long_((z0+z1)/2); p=.075 if L else .0; lx,ly=(.80,.52) if L else (.52,.80)
            for sx in(-1,1):
                for sy in(-1,1): x=sorted((sx*(hx+p),sx*(hx-lx))); y=sorted((sy*(hy+p),sy*(hy-ly))); stone(g,*x,*y,z0,z1,R)
        ZI=np.r_[0.,Z[Z<zs-.12],zs]
        for sx,f,seed in((-1,lambda s,z,o:(-r+o,s,z),5),(1,lambda s,z,o:(r-o,-s,z),6)):
            def ends(z,sx=sx):
                a=hy if z<zn else hy-nk; return [(-a,.95),(1.75,a)] if sx<0 and z<1.95 else [(-a,a)]
            lay(g,f,ZI,ends,weathered,(.6,1.25),seed=seed,rough=.008,gap=.007)
        D=frame_y((-r,.95),(1,0)); poly(g,D,[(0,0),(.8,0),(.8,1.95),(0,1.95)],.16,'blackmetal'); bump(g,D,-.12,.92,1.95,2.2,.03,'granite')
    # recessed columns
    for sx in(-1,1):
        for sy in(-1,1):
            X,Y=sx*(r+nk),sy*(hy-nk); a=[(sx*r,Y),(X,Y),(X,sy*hy)]
            for p,q in zip(a[:-1],a[1:]): v=[(*p,zn),(*q,zn),(*q,zs),(*p,zs)]; quad(g,E4,*(v if sx*sy<0 else v[::-1]),'stone',.02)
            cx,cy=sx*(r+.36),sy*(hy-.36); c=(cx,cy,0)
            for h,z0,z1 in(((.40,zn,2.52),(.44,2.52,2.66)) if not lite else ((.42,zn,2.66),)): stone(g,cx-h,cx+h,cy-h,cy+h,z0,z1,R,gap=.001,mat=('granite',.4))
            lathe(g,[(.36,2.66),(.37,2.74),(.33,2.82),(.29,2.86),(.275,2.95),(.262,5.30),(.27,5.45),(.32,5.60)],8 if lite else 16,I['granite'],c=c)
            for h,z0,z1 in(((.33,5.58,6.08),(.385,6.08,6.22),(.35,6.22,6.40),(.41,6.40,6.52),(.44,6.52,6.66),(.41,6.66,6.76),(.385,6.76,6.92),(.47,6.92,7.10),(.43,7.10,7.28),(.53,7.28,7.50),(.47,7.50,7.74),(.585,7.74,8.0)) if not lite else ((.33,5.58,6.3),(.43,6.3,7.1),(.55,7.1,8.0))): stone(g,cx-h,cx+h,cy-h,cy+h,z0,z1,R,gap=0,mat=('granite',.30+.08*np.sin(z0*9)))
    # arch ring, keystone and vault
    ka=.150; n=8; A=[(ka+(np.pi/2-ka)*i/n,ka+(np.pi/2-ka)*(i+1)/n) for i in range(n)]
    for W in(WF,WB):
        for s in(-1,1):
            for a,b in A:
                gp=0 if lite else .006/r; k=np.linspace(a+gp,b-gp,2 if lite else 3); m,u=weathered(R,0,0); o=.065+R.uniform(0,.012); f=lambda q,rr,y:(s*np.sin(q)*rr,y,zs+np.cos(q)*rr)
                for p,q in zip(k[:-1],k[1:]):
                    v=[f(p,r-.02,-o),f(q,r-.02,-o),f(q,RO,-o),f(p,RO,-o)]; v2=[f(p,r-.02,.62),f(q,r-.02,.62),f(q,r-.02,-o),f(p,r-.02,-o)]; v3=[f(p,RO,-o),f(q,RO,-o),f(q,RO,.02),f(p,RO,.02)]
                    for V in(v,v2,v3): V=np.array(V if s<0 else V[::-1]); V=V[::-1] if V is v3 else V; g.add(V@W[:3,:3].T+W[:3,3],[[0,1,2,3]],[cell(u)],I[m],u)
            q=np.linspace(0,np.pi/2,9); 
            for p0,p1 in zip(q[:-1],q[1:]):
                v=np.array([(s*np.sin(p)*rr,y,zs+np.cos(p)*rr) for p,rr,y in((p0,r+.004,-.02),(p1,r+.004,-.02),(p1,RO,-.02),(p0,RO,-.02))]); v=v if s<0 else v[::-1]; g.add(v@W[:3,:3].T+W[:3,3],[[0,1,2,3]],[np.zeros((4,2))],I['bark'],.4)
        K=[(0,zs+2.03),(.40,zs+2.33),(.42,zs+2.96),(0,zs+3.20),(-.42,zs+2.96),(-.40,zs+2.33)]; prism_(g,W,K,-.15,.55,'granite',.55)
        if not lite: P=[(.86*x,zs+2.66+.89*(z-zs-2.66)) for x,z in K]; [stroke(g,W,p,q,.012,-.15,.012) for p,q in zip(P,P[1:]+P[:1])]; blossom_(g,W,0,zs+2.64,1.0,-.15)
        s_=.83; T_=[None,'문','립','독',None] if W is WF else [None,MUN,IP,DOK,None]
        if lite: bump(g,W,-2.07,2.07,zc-.77,zc-.01,.05,'granite')
        else:
            from prison import syllable
            for i,c in enumerate(T_): plaque(g,W,(i-2)*s_,zc-.39,s_,syllable(c) if isinstance(c,str) else c)
        for x in(-3.2,3.2): prism_(g,W,[(x-.15,zc-.24),(x+.15,zc-.24),(x+.19,zc),(x-.19,zc)],-.48,.1,'granite',.3); lite or poly(g,W@T((0,0,0)),[(x-.10,zc-.14),(x+.10,zc-.14),(x+.10,zc-.01),(x-.10,zc-.01)],-.484,'stone',.02)
    a=np.linspace(0,np.pi,9 if lite else 25); y=np.linspace(-hy+.62,hy-.62,2 if lite else 5); G_=np.array([[(-np.cos(q)*r,v,zs+np.sin(q)*r) for v in y] for q in a]); U=np.array([[(v,q*r) for v in y] for q in a]); grid(g,G_,I['brickred'],uv=U,smooth=True,rnd=.4,flip=False)
    # cornice, piers, balustrade
    for e,z0,z1 in((.07,zc,zc+.15),(.15,zc+.15,zc+.40)):
        nx,ny=(1,1) if lite else (10,5)
        for i in range(nx):
            x0,x1=-hx-e+(w+2*e)*i/nx,-hx-e+(w+2*e)*(i+1)/nx
            for q in(-1,1): stone(g,x0,x1,*sorted((q*(hy+e),q*(hy-1.0))),z0,z1,R,gap=0 if lite else .004)
        for i in range(ny):
            y0,y1=-hy+1+(d-2)*i/ny,-hy+1+(d-2)*(i+1)/ny
            for q in(-1,1): stone(g,*sorted((q*(hx+e),q*(hx-1.0))),y0,y1,z0,z1,R,gap=0 if lite else .004)
    top=zc+.40; blk(g,-hx+.9,hx-.9,-hy+.9,hy-.9,zc,top-.03,'granite','slab'); PX,PY=1.56,1.50
    for sx in(-1,1):
        for sy in(-1,1):
            x=sorted((sx*(hx+.0),sx*(hx-PX))); y=sorted((sy*(hy+.0),sy*(hy-PY)))
            for e,z0,z1 in((.13,zc-.03,zc+.15),(.23,zc+.15,top),(.05,top,top+.10)): blk(g,x[0]-e,x[1]+e,y[0]-e,y[1]+e,z0,z1,'granite','granite')
            for k in range(2):
                z0,z1=top+.10+.46*k,top+.56+.46*k; f=(.58 if k else .42)
                if lite: blk(g,*x,*y,z0,z1,'granite'); continue
                xm=x[0]+PX*f; ym=y[0]+PY*(1-f); [stone(g,*a_,*b_,z0,z1,R,gap=.004) for a_ in((x[0],xm),(xm,x[1])) for b_ in((y[0],ym),(ym,y[1]))]
            zt=top+1.02
            for e,z0,z1 in((.06,zt,zt+.09),(.10,zt+.09,zt+.16),(.18,zt+.16,zt+.33),(.07,zt+.33,zt+.38)): blk(g,x[0]-e,x[1]+e,y[0]-e,y[1]+e,z0,z1,'granite','granite')
            c=np.array([sum(x)/2,sum(y)/2]); q=[(x[0]-.05,y[0]-.05),(x[1]+.05,y[0]-.05),(x[1]+.05,y[1]+.05),(x[0]-.05,y[1]+.05)]; o=[(c[0]+i*.34,c[1]+k*.34) for i,k in((-1,-1),(1,-1),(1,1),(-1,1))]; z0,z1=zt+.38,zt+.54; g.add(np.array([(*p,z0) for p in q]+[(*p,z1) for p in o]),[[i,(i+1)%4,4+(i+1)%4,4+i] for i in range(4)]+[[4,5,6,7]],None,I['granite'],.45)
            lathe(g,[(.20,z1),(.20,z1+.04),(.15,z1+.06),(.21,z1+.13),(.235,z1+.21),(.21,z1+.30),(.13,z1+.36),(.0,z1+.385)],8 if lite else 14,I['granite'],c=(*c,0))
    b=M(); prof=[(.135,0),(.135,.07),(.095,.10),(.13,.18),(.142,.27),(.12,.36),(.098,.385),(.118,.41),(.098,.435),(.115,.50),(.110,.58),(.082,.66),(.082,.69),(.125,.72),(.125,.78)]; lathe(b,prof if not lite else prof[::3]+[prof[-1]],6 if lite else 12,I['granite']); S.lib['baluster']=('works',b); at=[]
    for (p,q,n) in(((-hx+PX,0),(hx-PX,0),15),((0,-hy+PY),(0,hy-PY),6)):
        for s in(-1,1):
            c0=np.array(p)+((0,s*(hy-.22)) if p[1]==0 else (s*(hx-.22),0)); c1=np.array(q)+((0,s*(hy-.22)) if p[1]==0 else (s*(hx-.22),0)); at+=[T((*(c0+(c1-c0)*(i+.5)/n),top)) for i in range(n)]; m=1 if lite else max(2,n//4)
            for i in range(m):
                u,v=c0+(c1-c0)*i/m,c0+(c1-c0)*(i+1)/m; e=np.array([0,.17]) if p[1]==0 else np.array([.17,0]); f=np.array([.003,0]) if p[1]==0 else np.array([0,.003]); lo,hi=np.minimum(u,v)+f-e,np.maximum(u,v)-f+e; blk(g,lo[0],hi[0],lo[1],hi[1],top+.78,top+.95,'granite','granite')
    S.put('baluster',at); return S
def raised(r,h):
    """the same model h higher, for one that stands on a lawn above the ground round it"""
    if h:
        for S in r[:2]:
            for g in S.m.values(): g.v=[np.asarray(v,float)+[0,0,h] for v in g.v]
            for X in S.inst.values():
                for x in X: x[...,2,3]+=h
    return r[0],r[1],[(k,p+[0,0,h],n) for k,p,n in r[2]]
def arch1897(up=0.): return raised((_gate(lite=True),_gate(),[pt('arch',-1.95,-3.15,10.0),pt('keystone',0,-3.25,10.9),pt('dollandae',1.6,-2.9,13.3),pt('seokju',2.7,-3.1,4.2)]),up)
def _plinths(gap=5.2,h=4.6,lite=False):
    """two tall column bases of an older gate: a rough footing, a square block with framed panels, a tapering eight-sided shaft broken at the top"""
    S=H.Scene(); g=S.g('b'); R=np.random.default_rng(4)
    for s in(-1,1):
        c=np.array([s*gap/2,0]); n=9; a=np.linspace(0,2*np.pi,n+1)[:-1]+.3; rr=1.02+R.uniform(-.10,.12,n); lo=np.c_[np.cos(a)*rr,np.sin(a)*rr]*[1.08,1]+c; V=np.array([(*p,-.5) for p in lo]+[(*p,.14+R.uniform(-.05,.05)) for p in lo]+[(*(c+(p-c)*.80),.34+R.uniform(-.03,.03)) for p in lo]); g.add(V,[[k*n+i,k*n+(i+1)%n,(k+1)*n+(i+1)%n,(k+1)*n+i] for k in(0,1) for i in range(n)]+[[2*n+i for i in range(n)]],None,I['stone'],.18)
        sq=lambda q,z,b=0:[(c[0]+x*q,c[1]+y*q,z) for x,y in((-1+b,-1),(1-b,-1),(1,-1+b),(1,1-b),(1-b,1),(-1+b,1),(-1,1-b),(-1,-1+b))]; L=[sq(.69,.28,.02),sq(.655,1.18,.02),sq(.64,1.28,.10),sq(.600,1.42,.5858),sq(.575,h*.62,.5858),sq(.545,h-.22,.5858)]; tp=sq(.52,h,.5858); k=np.array(tp); k[:,2]+=np.array([0,-.05,-.03,.02,-.10,-.28,-.16,-.04])*(1 if s<0 else -.6); L.append(k.tolist()); V=np.array([p for l in L for p in l]); g.add(V,[[8*j+i,8*j+(i+1)%8,8*j+8+(i+1)%8,8*j+8+i] for j in range(len(L)-1) for i in range(8)]+[[8*(len(L)-1)+i for i in range(8)]],None,I['stone'],.40)
        if lite: continue
        for q in range(4):
            t=q*np.pi/2; o=np.array([np.sin(t),-np.cos(t)]); u=np.array([np.cos(t),np.sin(t)]); W=frame((*(c+o*.672),0),(*u,0),(*-o,0),(0,0,1))
            for x in(-.31,.31):
                for z0,z1 in((.74,1.14),):
                    for x0,x1,a0,a1 in((x-.27,x+.27,z1-.05,z1),(x-.27,x+.27,z0,z0+.05),(x-.27,x-.22,z0,z1),(x+.22,x+.27,z0,z1)): bump(g,W,x0,x1,a0,a1,.035,'stone',0.)
                    P=[(x-.15,z0+.20),(x-.09,z0+.11),(x+.09,z0+.11),(x+.15,z0+.20),(x+.09,z0+.29),(x-.09,z0+.29)]; prism_(g,W,P,-.03,.03,'stone',.4)
            bump(g,W,-.68,.68,.60,.66,.03,'stone')
    if not lite:
        p=(-gap/2+1.35,-.95); stone(g,p[0]-.13,p[0]+.13,p[1]-.10,p[1]+.10,-.3,.92,R,gap=0,mat=('granite',.6)); W=E4.copy(); W[1,3]=p[1]-.10; [poly(g,W,[(p[0]-.03,z),(p[0]+.03,z),(p[0]+.03,z+.07),(p[0]-.03,z+.07)],-.002,'blackmetal') for z in np.arange(.22,.82,.105)]
    return S
def plinths(up=0.,**k): return raised((_plinths(lite=True,**k),_plinths(**k),[pt('juchu',-k.get('gap',5.2)/2,-.72,.95)]),up)
# ---------------------------------------------------------------- park pieces
def rise(g,x0,x1,y0,y1,z0,z1,n,mat='granite',foot=.5):
    """steps climbing from the front edge y0 to y1"""
    h=(z1-z0)/n
    for i in range(n): m=max(1,int(round((x1-x0)/1.7))); y=y0+(y1-y0)*i/n; [blk(g,x0+(x1-x0)*k/m+.003,x0+(x1-x0)*(k+1)/m-.003,y,y1,z0+h*i-(foot if i==0 else .02),z0+h*(i+1),mat) for k in range(m)]
def slabs(g,W,x0,x1,z0,z1,nx,nz,y=0.,mat='granite',gap=.008,r=(.3,.9),seed=1):
    """face of large sawn stones with open joints"""
    R=np.random.default_rng(seed); poly(g,W,[(x0,z0),(x1,z0),(x1,z1),(x0,z1)],y+.004,'basalt',.1)
    for i in range(nx):
        for j in range(nz): a,b=x0+(x1-x0)*i/nx,x0+(x1-x0)*(i+1)/nx; c,d=z0+(z1-z0)*j/nz,z0+(z1-z0)*(j+1)/nz; poly(g,W,[(a+gap,c+gap),(b-gap,c+gap),(b-gap,d-gap),(a+gap,d-gap)],y,mat,R.uniform(*r))
def relief(g,W,x0,x1,z0,z1,n,seed=1,deep=.12,step=.11,mat='stone',at=None):
    """crowd carved in low relief: n standing, striding and arm-raising people overlapping one another. at(x,z,d) bends the panel, d standing out"""
    R=np.random.default_rng(seed); H_=z1-z0; X=np.linspace(x0,x1,max(3,int((x1-x0)/step)+1)); Z=np.linspace(z0,z1,max(3,int(H_/step)+1)); xx,zz=np.meshgrid(X,Z,indexing='ij'); h=np.zeros_like(xx)
    def cap(a,b,r,t):
        a,b=np.array(a),np.array(b); d=b-a; q=np.clip(((xx-a[0])*d[0]+(zz-a[1])*d[1])/max(d@d,1e-9),0,1); e=np.hypot(xx-a[0]-q*d[0],zz-a[1]-q*d[1])/r; np.maximum(h,t*np.sqrt(np.clip(1-e*e,0,1)),out=h)
    for i in range(n):
        x=x0+(x1-x0)*(i+.5+R.uniform(-.25,.25))/n; k=H_*R.uniform(.80,.98); l=R.uniform(-.13,.13)*k; s=R.choice([-1,1]); w=.105*k; t=R.uniform(.7,1.); q=lambda a,b:(x+a*k+l*b,z0+b*k)
        for o in(-1,1): cap(q(o*R.uniform(.05,.16),.02),q(o*.03,.46),.055*k,t*.75)
        cap(q(0,.42),q(0,.72),w,t); cap(q(-.07,.74),q(.07,.74),.05*k,t); cap(q(.01,.90),q(.01,.92),.058*k,t); e=R.uniform(.60,1.02); cap(q(s*.08,.74),q(s*.20,(e+.74)/2),.035*k,t); cap(q(s*.20,(e+.74)/2),q(s*.30,e),.030*k,t); cap(q(-s*.09,.73),q(-s*.16,.50),.034*k,t*.9)
    h*=np.clip(np.minimum(np.minimum(xx-x0,x1-xx),np.minimum(zz-z0,z1-zz))/.06,0,1); at=at or(lambda x,z,d:(x,-d,z)); V=np.array([[at(X[i],Z[j],deep*h[i,j]) for j in range(len(Z))] for i in range(len(X))])
    U=np.stack([xx,zz],-1); grid(g,V@W[:3,:3].T+W[:3,3],I[mat],uv=U,smooth=True,rnd=.55,flip=False)
def pools(rows,wide=((-10.5,-1.6),(1.6,10.5)),t=.42,rim=(0.,.75),steps=None,foot=1.0,lane=.35):
    """a flight of shallow pools side by side between long dark granite walls with pale copings. Each spills over a dark sill into the next one below.
    rows: [y0, y1, water height] from the lowest; rim: height of the long walls at either end; steps: [y0, y1, z0, number] climbs to the lane between them, which runs `lane` below the copings"""
    S=H.Scene(); g=S.g('b'); w=S.g('water'); R=np.random.default_rng(6); Y0,Y1=rows[0][0],rows[-1][1]; Z=lambda y:rim[0]+(rim[1]-rim[0])*(y-Y0)/(Y1-Y0)
    def long_(x0,x1):
        n=int(round((Y1-Y0)/1.3))
        for i in range(n):
            a,b=Y0+(Y1-Y0)*i/n,Y0+(Y1-Y0)*(i+1)/n; r=R.uniform(.2,.9); z0,z1=Z(a),Z(b)
            for e,lo,hi,m in((0,-foot-.6,-.10,'blackmetal'),(.05,-.10,0.,'granite')):
                V=np.array([(x,y,(z1 if y==b else z0)+d) for d in(lo,hi) for x,y in((x0-e,a+.004),(x1+e,a+.004),(x1+e,b),(x0-e,b))]); V[[0,1,4,5],2]=np.array([z0+lo,z0+lo,z0+hi,z0+hi]); V[[2,3,6,7],2]=np.array([z1+lo,z1+lo,z1+hi,z1+hi]); g.add(V,[[0,1,5,4],[1,2,6,5],[2,3,7,6],[3,0,4,7],[4,5,6,7]],None,I[m],r)
    def sill(x0,x1,y0,y1,z0,z1,cap='blackmetal'):
        n=max(1,int(round((x1-x0)/1.3)))
        for i in range(n): a,b=x0+(x1-x0)*i/n+.003,x0+(x1-x0)*(i+1)/n-.003; r=R.uniform(.2,.9); box(g,((a+b)/2,(y0+y1)/2,(z0+z1-.08)/2),(b-a,y1-y0,z1-.08-z0),0,I['blackmetal'],r); box(g,((a+b)/2,(y0+y1)/2,z1-.04),(b-a,y1-y0+.06,.08),0,I[cap],r)
    for x0,x1 in wide:
        long_(x0,x0+t); long_(x1-t,x1); sill(x0+t,x1-t,Y0,Y0+t,-foot-.6,Z(Y0),'granite'); sill(x0+t,x1-t,Y1-t,Y1,rows[-1][2]-.6,Z(Y1),'granite')
        for k,(y0,y1,z) in enumerate(rows):
            if k: sill(x0+t,x1-t,y0,y0+t*.8,rows[k-1][2]-.6,z+.012)
            v=np.array([(x0+t,y0+(t if k==0 else t*.8),z),(x1-t,y0+(t if k==0 else t*.8),z),(x1-t,y1,z),(x0+t,y1,z)]); w.add(v,[[0,1,2,3]],[v[:,:2]],I['glass'],.5)
    x0,x1=wide[0][1],wide[1][0]; y0=Y0
    if steps: a,b,c,n=steps; y0=b; rise(g,x0+.35,x1-.35,a,b,c,Z(Y0)-lane,n); [prism_(g,frame((x+.17,0,0),(0,1,0),(-1,0,0),(0,0,1)),[(a-.1,c-.5),(Y0,c-.5),(Y0,Z(Y0)),(b-.3,Z(Y0)),(a-.1,c+.18)],0,.34,'granite') for x in(x0+.17,x1-.17)]
    n=int((Y1-y0)/.62)
    for i in range(n):
        p,q=y0+(Y1-y0)*i/n,y0+(Y1-y0)*(i+1)/n; m=3; f=lambda y:Z(max(y,Y0))-lane*min(1.,(Y1-y)/3.+.05)
        for k in range(m): u0,u1=x0+(x1-x0)*k/m,x0+(x1-x0)*(k+1)/m; v=np.array([(u0,p,f(p)),(u1,p,f(p)),(u1,q,f(q)),(u0,q,f(q))]); g.add(v,[[0,1,2,3]],[v[:,:2]],I['granite'],R.uniform(.1,.7))
    return S,None,[]
def setts(rows,size=(1.7,.45),prints=(),z=.11):
    """stone slabs laid flat in the grass, and low tilted blocks that carry bronze casts of footprints. rows: [x, y, height], prints: [x, y, turn, height]"""
    S=H.Scene(); g=S.g('b'); R=np.random.default_rng(9)
    for x,y,h in rows: stone(g,x-size[0]/2,x+size[0]/2,y-size[1]/2,y+size[1]/2,h-.35,h+z,R,gap=0,mat=('granite',R.uniform(.05,.5)))
    b=M(); L,W_=.80,.62; v=[(-W_/2,-L/2,-.4),(W_/2,-L/2,-.4),(W_/2,L/2,-.4),(-W_/2,L/2,-.4),(-W_/2,-L/2,.09),(W_/2,-L/2,.09),(W_/2,L/2,.24),(-W_/2,L/2,.24)]; b.add(np.array(v),[[0,1,5,4],[1,2,6,5],[2,3,7,6],[3,0,4,7],[4,5,6,7]],None,I['granite'],.6); f=lambda x,y:.09+.15*(y+L/2)/L; c=[(-W_/2+.05,-L/2+.05),(W_/2-.05,-L/2+.05),(W_/2-.05,L/2-.05),(-W_/2+.05,L/2-.05)]; b.add(np.array([(x,y,f(x,y)+.006) for x,y in c]),[[0,1,2,3]],None,I['bronze'],.3)
    for s in(-1,1):
        for (x,y,r0,r1) in((s*.10,-.10,.045,.10),(s*.10+.012*s,.07,.050,.09)): a=np.linspace(0,2*np.pi,9)[:-1]; P=[(x+np.cos(t)*r0,y+np.sin(t)*r1) for t in a]; b.add(np.array([(p,q,f(p,q)+.007) for p,q in P]+[(x,y,f(x,y)+.035)]),[[i,(i+1)%8,8] for i in range(8)],None,I['bronze'],.8)
    if prints: S.lib['print']=('works',b); S.put('print',[T((x,y,h),rz=np.radians(t)) for x,y,t,h in prints])
    return S,None,[]
def lampcrowns(at,h=4.3):
    """black park lamps, five funnel shades around the head of one pole. at: [x, y, height]"""
    S=H.Scene(); a=M(); m=I['blackmetal']; lathe(a,[(.16,-.3),(.16,.12),(.10,.2),(.10,1.0),(.06,1.1),(.05,h)],8,m)
    for k in range(5):
        t=k*2*np.pi/5; c=np.array([np.cos(t)*.62,np.sin(t)*.62,0]); lathe(a,[(.03,h-.10),(.05,h-.06),(.21,h+.30),(.22,h+.33),(0,h+.36)],8,m,c=c); lathe(a,[(.15,h+.33),(.15,h+.40),(0,h+.42)],8,I['edgewhite'],c=c); box(a,(np.cos(t)*.32,np.sin(t)*.32,h-.12),(.64,.035,.05),t,m,.5)
    S.lib['crown']=('works',a); S.put('crown',[T(tuple(p)) for p in at]); box(S.g('b'),(at[0][0],at[0][1],at[0][2]-.2),(.05,.05,.05),0,m); return S,None,[]
def ropeposts(rows,h=.62,every=4.):
    """short dark posts along lawns with a slack rope between them. rows: lists of [x, y, height]"""
    S=H.Scene(); a=M(); lathe(a,[(.07,-.3),(.07,h-.08),(.055,h-.02),(0,h)],8,I['blackmetal']); S.lib['post']=('works',a); X=[]; g=S.g('b')
    for l in rows:
        l=np.array(l,float); d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(l[:,:2],axis=0),axis=1))]; n=max(1,int(round(d[-1]/every))); q=np.linspace(0,d[-1],n+1); P=np.c_[[np.interp(q,d,l[:,k]) for k in range(3)]].T; X+=[T(tuple(p)) for p in P]
        for p,r in zip(P[:-1],P[1:]):
            c=[p+(r-p)*u+np.array([0,0,h-.14-.16*4*u*(1-u)]) for u in(0,.25,.5,.75,1)]
            for e,f in zip(c[:-1],c[1:]): L=np.linalg.norm(f-e); x=(f-e)/L; y=np.array([-x[1],x[0],0])/max(np.hypot(x[0],x[1]),1e-6); box(g,(0,0,0),(L,.025,.025),0,I['edgewhite'],.4,T=frame((e+f)/2,x,y,np.cross(x,y)))
    S.put('post',X); return S,None,[]
# ---------------------------------------------------------------- bronze people
def person(s,o=(0,0),turn=0,k=1.,right=((.24,.0,1.12),(.26,-.05,.86)),left=((-.24,.0,1.12),(-.26,-.05,.86)),coat='frock',step=.0,look=0.):
    """one clothed figure added to the field s, 1.75 k tall, standing at o and turned about its axis. right, left: elbow and hand of each arm in body axes (front -Y, x to the viewer's right)"""
    c,q=np.cos(np.radians(turn)),np.sin(np.radians(turn)); m=lambda p:(o[0]+k*(p[0]*c-p[1]*q),o[1]+k*(p[0]*q+p[1]*c),k*p[2]); L=lambda a,b,r0,r1=None,kk=.03:s.L(m(a),m(b),r0*k,(r0 if r1 is None else r1)*k,kk*k); E=lambda p,r,kk=.03:s.E(m(p),tuple(k*v for v in r),kk*k); w=abs(turn)%180>45 and abs(turn)%180<135; sw=lambda a,b:(b,a) if w else (a,b)
    for d in(-1,1):
        y=-d*step; L((d*.095,0,.88),(d*.115,y*.6-.01,.48),.092,.072); L((d*.115,y*.6-.01,.48),(d*.12,y,.10),.070,.052); L((d*.12,y+.05,.045),(d*.135,y-.12,.04),.048,.042,.015)
    lv={'frock':([.50,.62,.80,1.0,1.18,1.36,1.44],[.215,.205,.190,.165,.195,.205,.10],[.165,.155,.140,.125,.140,.120,.07]),'robe':([.16,.30,.60,.95,1.18,1.36,1.44],[.250,.235,.205,.170,.195,.200,.10],[.200,.185,.165,.135,.140,.120,.07]),'jacket':([.78,.90,1.02,1.18,1.36,1.44],[.175,.170,.160,.190,.200,.10],[.135,.130,.125,.138,.118,.07])}[coat]
    z=np.array(lv[0])*k; X=(s.P[...,0]-o[0])/k; Y=(s.P[...,1]-o[1])/k; bx,by=X*c+Y*q,-X*q+Y*c; zz=s.P[...,2]/k; ra=np.interp(zz,lv[0],lv[1]); rb=np.interp(zz,lv[0],lv[2]); e=np.hypot(bx/ra,by/rb); a=np.arctan2(bx,-by); d=(e-1)*np.minimum(ra,rb)-(.006*np.clip((1.02-zz)/.25,0,1)*np.cos(a*9)); d=np.maximum(d,np.maximum(lv[0][0]-zz,zz-1.44)); s.u((d*k).astype(np.float32),.03*k)
    if coat=='frock': s.cut((np.maximum(np.maximum(np.abs(bx)-.012-np.clip(.95-zz,0,1)*.10,by+.02),zz-1.30)*k).astype(np.float32),.008*k); s.u((np.maximum(np.maximum(np.abs(np.abs(bx)-np.clip((1.34-zz)*.32,.015,.09))-.018,np.abs(zz-1.18)-.15),np.maximum(by+.02,-by-.165))*k).astype(np.float32),.012*k)
    f=1.22 if coat=='robe' else 1.
    for (e_,h_),d in((right,1),(left,-1)): v=np.array(h_)-np.array(e_); v/=np.linalg.norm(v); c_=tuple(np.array(h_)-v*.09); L((d*.18,0,1.36),e_,.078*f,.066*f); L(e_,c_,.066*f,.060*f**1.6,.02); L(c_,h_,.036,.040,.01); E(tuple(np.array(h_)+v*.035),(.042,.034,.048),.012)
    L((0,.0,1.42),(0,-.01,1.54),.058,.052); E((0,.004,1.655),(*sw(.078,.096),.108),.02); E((0+look*.02,-.040,1.600),(*sw(.058,.062),.060),.025); L((0,-.098,1.645),(0,-.108,1.612),.012,.016,.012); [E((d*.080,.012,1.640),(.014,.018,.030),.008) for d in(-1,1)]; E((0,-.082,1.672),(*sw(.055,.020),.012),.012)
def speaker(ped=(1.45,2.45),h=2.6,plate='송재서재필선생상',yard=(7.0,6.6)):
    """bronze orator in a frock coat holding a rolled newspaper high, on a tall granite pedestal in the middle of a low stone platform with a seat wall"""
    from sdf import S as D
    from landmarks import solid
    s=D((-.62,-.36,-.02),(.50,.36,2.28),.0115); person(s,right=((.245,.02,1.10),(.265,-.04,.84)),left=((-.33,.02,1.60),(-.40,-.05,1.92)),coat='frock',step=.03); s.L((-.40,-.05,1.90),(-.44,-.06,2.10),.045,.050,.01); s.L((-.44,-.06,2.05),(-.52,-.06,2.14),.030,.035,.012); s.u(s.box((0,.0,.0),(.30,.24,.03),.01),.004); out=[]
    for lite in(1,0):
        S=H.Scene(); g=S.g('b'); w,z=ped; X,Y=yard[0]/2,yard[1]/2; q=.45
        blk(g,-X,X,-Y+1.2,Y,-1.,q,'granite','slab'); blk(g,-X,-1.6,-Y,-Y+1.2,-1.,q,'granite','slab'); blk(g,1.6,X,-Y,-Y+1.2,-1.,q,'granite','slab'); rise(g,-1.6,1.6,-Y+.1,-Y+1.2,0,q,3)
        for a in((-X,-X+.42,-Y,Y),(X-.42,X,-Y,Y),(-X+.42,X-.42,Y-.42,Y),(-X+.42,-1.6,-Y,-Y+.42),(1.6,X-.42,-Y,-Y+.42)): blk(g,*a,q-.02,q+.38,'granite')
        z0=q; blk(g,-1.05,1.05,-1.05,1.05,z0-.1,z0+.16,'granite'); blk(g,-w/2-.10,w/2+.10,-w/2-.10,w/2+.10,z0+.16,z0+.34,'granite'); a=w/2; b=w/2-.06; z1=z0+.34; z2=z0+z; V=[(-a,-a,z1),(a,-a,z1),(a,a,z1),(-a,a,z1),(-b,-b,z2),(b,-b,z2),(b,b,z2),(-b,b,z2)]; g.add(np.array(V),[[0,1,5,4],[1,2,6,5],[2,3,7,6],[3,0,4,7]],[[(0,z1),(w,z1),(w,z2),(0,z2)]]*4,I['granite'],.4); blk(g,-w/2-.02,w/2+.02,-w/2-.02,w/2+.02,z2,z2+.13,'granite'); blk(g,-.52,.52,-.52,.52,z2+.13,z2+.20,'bronze')
        W=E4.copy(); W[1,3]=-a+.012; bump(g,W,-.42,.42,z2-.46,z2-.22,.03,'blackmetal'); lite or letters(g,W,plate,lambda i:(-.34+i*.68/(len(plate)-1),z2-.34,0),.075,-.032,'edgewhite',.16)
        W[1,3]=-w/2-.10; bump(g,W,-.40,.40,z0+.16,z0+.44,.34,'granite'); g.add(np.array([(-.38,-w/2-.42,z0+.45),(.38,-w/2-.42,z0+.45),(.38,-w/2-.14,z0+.60),(-.38,-w/2-.14,z0+.60)]),[[0,1,2,3]],None,I['blackmetal'],.4)
        g.merge(solid(s,1.,'bronze',1500 if lite else 15000),T((0,0,z2+.20),s=h/1.75)); out.append(S)
    return out[0],out[1],[pt('jwadae',.3,-w/2,z0+1.2)]
def _lantern_post(g,x,y,z,h=1.7):
    """squat granite post with a capped lamp head"""
    blk(g,x-.34,x+.34,y-.34,y+.34,z-.6,z+h*.52,'granite'); blk(g,x-.42,x+.42,y-.42,y+.42,z+h*.52,z+h*.60,'granite'); lathe(g,[(.20,z+h*.60),(.26,z+h*.66),(.26,z+h*.82),(.36,z+h*.86),(.30,z+h*.94),(.0,z+h)],8,I['granite'],c=(x,y,0),smooth=False)
def uprising(w=17.7,h=3.5):
    """bronze crowd shouting under a flag on a high granite pedestal, before a folding stone wall with black inscription slabs and two carved panels"""
    from sdf import S as D
    from landmarks import solid
    s=D((-.72,-.55,-.02),(.72,.55,2.52),.013); person(s,(-.20,-.12),8,1.,right=((.20,-.16,1.10),(.10,-.26,1.26)),left=((-.34,-.02,1.62),(-.40,-.06,1.98)),coat='robe',step=.03); person(s,(.24,-.04),-14,.96,right=((.36,-.02,1.52),(.36,-.10,1.86)),left=((-.20,-.16,1.18),(-.10,-.22,1.36)),coat='jacket',step=.10); person(s,(.02,.24),0,1.02,right=((.18,.0,1.70),(.06,.0,2.04)),left=((-.24,0,1.12),(-.26,-.05,.86)),coat='robe'); s.L((.07,.24,1.7),(.13,.22,2.46),.016,.014,.01)
    x,z=s.P[...,0],s.P[...,2]; y=s.P[...,1]; s.u(np.maximum(np.maximum(np.abs(y-.23-.05*np.sin((x+.1)*11))-.014,np.abs(x+.12)-.24),np.abs(z-2.24-.22*(x+.12))-.17).astype(np.float32),.01); s.u(np.maximum(s.box((0,.05,.03),(.56,.42,.06),.02),-10),.01); out=[]
    for lite in(1,0):
        S=H.Scene(); g=S.g('b'); q=.80; X=w/2; rise(g,-X+.7,X-.7,-7.9,-6.3,0,q,5); blk(g,-X,X,-6.3,3.4,-1.,q,'granite','slab')
        for a in(-1,1): blk(g,*sorted((a*X,a*(X-.7))),-8.1,-6.3,-1.,q*.55,'granite'); _lantern_post(g,a*(X-.35),-7.2,q*.55)
        R=np.random.default_rng(3); pw=1.75/2
        for i in range(9):
            z0=q+4.4*i/9; k=(.36 if i%2 else .62) if i<8 else 1.
            for b0,b1 in(((-pw,-pw+1.75*k),(-pw+1.75*k,pw)) if k<1 and not lite else ((-pw,pw),)): stone(g,b0,b1,-1.4,.35,z0,z0+4.4/9,R,gap=.005,mat=('granite',R.uniform(.1,.7)))
        z1=q+4.4; blk(g,-pw-.05,pw+.05,-1.45,.40,z1,z1+.10,'granite'); W=E4.copy(); W[1,3]=-1.4; bump(g,W,-.22,.22,q+1.55,q+3.45,.04,'asphalt'); [bump(g,W,-.05,.05,q+1.75+.21*i,q+1.86+.21*i,.045,'stone',cap=False) for i in range(0 if lite else 8)]
        g.merge(solid(s,1.,'bronze',2500 if lite else 26000),T((0,-.50,z1+.08),s=h/2.46))
        Z0,Z1=q,q+2.95; B=[(-6.75,.55),(-3.95,2.2),(3.95,2.2),(6.75,.55)]
        for k,(a,b) in enumerate(zip(B[:-1],B[1:])):
            a,b=np.array(a),np.array(b); L=np.linalg.norm(b-a); u=(b-a)/L; n=np.array([-u[1],u[0]]); W=frame((*((a+b)/2),0),(*u,0),(*n,0),(0,0,1)); e=L/2; lite and poly(g,W,[(-e,Z0),(e,Z0),(e,Z1),(-e,Z1)],0,'granite'); lite or slabs(g,W,-e,e,Z0,Z1,3 if k!=1 else 7,3,0,'granite',r=(.1,.8),seed=k)
            bk=W@frame((0,.5,0),(-1,0,0),(0,-1,0),(0,0,1)); poly(g,bk,[(-e-.2,Z0-1.8),(e+.2,Z0-1.8),(e+.2,Z1),(-e-.2,Z1)],0,'granite'); bump(g,W,-e-.03,e+.03,Z1,Z1+.12,.07,'granite'); V=np.array([(-e,0,Z1+.12),(e,0,Z1+.12),(e,.55,Z1+.12),(-e,.55,Z1+.12)]); g.add(V@W[:3,:3].T+W[:3,3],[[0,1,2,3]],None,I['granite'],.5)
            if k==1:
                for q_ in(-1,1): c=q_*2.45; bump(g,W,c-1.45,c+1.45,Z0+.85,Z0+2.15,.09,'asphalt'); [bump(g,W,c-1.3+.2*i,c-1.27+.2*i,Z0+1.0,Z0+2.0,.092,'stone',cap=False) for i in range(0 if lite else 14)]
            else: lite or (bump(g,W,-.95,.95,Z0+.55,Z0+2.55,.05,'granite'),relief(g,W@T((0,-.05,0)),-.93,.93,Z0+.57,Z0+2.53,4,seed=5+k,deep=.20,step=.07,mat='granite'))
            for s_ in((-1,) if k==0 else (1,) if k==2 else ()): V=np.array([(s_*e,0,Z0-1.8),(s_*e,.5,Z0-1.8),(s_*e,.5,Z1),(s_*e,0,Z1)]); V=V if s_>0 else V[::-1]; g.add(V@W[:3,:3].T+W[:3,3],[[0,1,2,3]],None,I['granite'],.5)
        out.append(S)
    return out[0],out[1],[pt('jwadae',.3,-1.4,q+2.6)]
def namewall(R=46.6,half=20.6,top=20.,plate='순국선열추념탑'):
    """square pillar built of carved flag blocks in front of a long curved wall: names cut in black slabs below, a crowd in relief above. A flight of steps with a ramp climbs to it"""
    a1=np.arcsin(half/R); yb=.9; P=lambda x,z,d:(np.sin(x/R)*(R-d),yb-R+np.cos(x/R)*(R-d),z); Lh=a1*R; out=[]; zp=.95
    for lite in(1,0):
        S=H.Scene(); g=S.g('b'); n=8 if lite else 40; X=np.linspace(-Lh,Lh,n+1)
        prof=[(1.0,-1.2,'granite'),(1.0,zp+.25,'granite'),(.70,zp+.25,'granite'),(.70,zp+.62,'granite'),(.30,zp+.62,'granite'),(.30,zp+1.95,'granite'),(.62,zp+2.0,'granite'),(.62,zp+2.34,'granite'),(.36,zp+2.40,'granite'),(.50,zp+4.85,'granite'),(.66,zp+4.85,'granite'),(.66,zp+5.08,'granite'),(-.45,zp+5.08,'granite'),(-.45,-1.2,'granite')]
        for i in range(n):
            x0,x1=X[i],X[i+1]; r=.3+.5*((i*7)%5)/5
            for (d0,z0,_),(d1,z1,m) in zip(prof[:-1],prof[1:]): v=np.array([P(x0,z0,d0),P(x1,z0,d0),P(x1,z1,d1),P(x0,z1,d1)]); g.add(v,[[0,1,2,3]],[[(x0,z0),(x1,z0),(x1,z1+abs(d1-d0)),(x0,z1+abs(d1-d0))]],I[m],r)
        for s in(-1,1): v=np.array([P(s*Lh,z,d) for d,z,_ in prof]); g.add(v,[list(range(len(v)))[::1 if s>0 else -1]],None,I['granite'],.5)
        m=1 if lite else 13
        for s in(-1,1):
            for i in range(m):
                x0=1.5+(Lh-2.2)*i/m; x1=1.5+(Lh-2.2)*(i+1)/m-.03; x0,x1=sorted((s*x0,s*x1)); k=3 if lite else 1; XX=np.linspace(x0,x1,k+1)
                for p,q in zip(XX[:-1],XX[1:]):
                    g.add(np.array([P(p,zp+.72,.34),P(q,zp+.72,.34),P(q,zp+1.86,.34),P(p,zp+1.86,.34)]),[[0,1,2,3]],None,I['asphalt'],.5)
                    if not lite: [g.add(np.array([P(t,zp+.84,.345),P(t+.022,zp+.84,.345),P(t+.022,zp+1.74,.345),P(t,zp+1.74,.345)]),[[0,1,2,3]],None,I['granite'],.1) for t in np.arange(p+.08,q-.06,.135)]
            if not lite:
                x0,x1=sorted((s*1.4,s*(Lh-.3))); relief(g,E4,x0,x1,zp+2.42,zp+4.80,22,seed=20+s,deep=.20,step=.125,mat='granite',at=lambda x,z,d:P(x,z,.37+.14*(z-zp-2.4)/2.45+d))
        # pillar
        w0,w1=1.90,1.42; blk(g,-1.25,1.25,-1.25,1.25,-1.,zp+.35,'granite'); zz=zp+.35; z3=zp+2.4; V=[(-w0/2-.12,-w0/2-.12,zz),(w0/2+.12,-w0/2-.12,zz),(w0/2+.12,w0/2+.12,zz),(-w0/2-.12,w0/2+.12,zz),(-w0/2,-w0/2,z3),(w0/2,-w0/2,z3),(w0/2,w0/2,z3),(-w0/2,w0/2,z3)]; g.add(np.array(V),[[0,1,5,4],[1,2,6,5],[2,3,7,6],[3,0,4,7]],[[(0,zz),(w0,zz),(w0,z3),(0,z3)]]*4,I['granite'],.6)
        nb=14; W_=np.linspace(w0-.04,w1,nb); k=(top-z3)/W_.sum(); b=M(); box(b,(0,0,k/2),(.985,.985,k-.02),0,I['granite'],.55); box(b,(0,0,k/2),(.95,.95,k),0,I['stone'],.03); box(b,(0,0,k*.94),(1.0,1.0,k*.07),0,I['granite'],.75)
        if not lite:
            for q in range(4): t=q*np.pi/2; plaque(b,frame((np.sin(t)*.4925,-np.cos(t)*.4925,0),(np.cos(t),np.sin(t),0),(-np.sin(t),np.cos(t),0),(0,0,1)),0,k*.47,.66,None,-.012)
        S.lib['flagblock']=('works',b); zz=z3; X_=[]
        for v in W_: X_.append(T((0,0,zz),s=v)); zz+=k*v
        S.put('flagblock',X_); lathe(g,[(w1*.55,zz),(w1*.50,zz+.12),(.42,zz+.18),(.50,zz+.42),(.46,zz+.62),(.28,zz+.95),(.12,zz+1.15),(0,zz+1.25)],10,I['granite'])
        W=E4.copy(); W[1,3]=-w0/2+.02; bump(g,W,-.30,.30,z3+.10,z3+4.0,.10,'asphalt'); lite or letters(g,W,plate,lambda i:(0,z3+3.68-i*.545,0),.36,-.105,'edgewhite',.14)
        # terrace: paved landing, steps either side of a ramp, sloping lawns behind a kerb
        c=4.5; blk(g,-c,c,-6.6,1.2,-1.,zp,'granite','slab')
        for s in(-1,1): x=sorted((s*1.42,s*(c-.3))); rise(g,*x,-8.7,-6.6,0,zp,6); x=sorted((s*(c-.3),s*c)); V=lambda y,z:[(x[0],y,z),(x[1],y,z)]; y0,y1=-8.9,-6.4; [prism_(g,frame((x[0] if s_<0 else x[1],0,0),(0,-s_*-1,0) if s_>0 else (0,-1,0),(-s_,0,0),(0,0,1)),[(p*(1 if s_>0 else -1),z) for p,z in((y0,-.6),(y1,-.6),(y1,zp+.28),(y0,.28))],0,.3,'granite') for s_ in(1,)]; xr=sorted((s*1.42,s*1.15)); prism_(g,frame((xr[1],0,0),(0,1,0),(-1,0,0),(0,0,1)),[(y0,-.6),(y1,-.6),(y1,zp+.12),(y0,.12)],0,.27,'granite')
        g.add(np.array([(-1.15,-8.8,.02),(1.15,-8.8,.02),(1.15,-6.55,zp+.01),(-1.15,-6.55,zp+.01)]),[[0,1,2,3]],None,I['granite'],.8); lathe(g,[(.30,zp),(.30,zp+.10),(.20,zp+.16),(.34,zp+.36),(.36,zp+.50),(.30,zp+.52),(0,zp+.50)],10,I['blackmetal'],c=(0,-2.2,0))
        L=S.g('bank'); xs=np.linspace(c,half*.985,3 if lite else 9)
        for s in(-1,1):
            f=lambda x:P(R*np.arcsin(x/R),0,.98)[1]; F=lambda x:max(-9.2-.03*(x-c)**1.2,f(x)-7.4); G=np.array([[(s*x,F(x)+(f(x)-F(x))*t,.22+(zp-.12)*t**.8) for t in(0,.3,.65,1.)] for x in xs]); grid(L,G,I['lawn'],uv=G[...,:2],smooth=True,rnd=.5,flip=s>0)
            for a,b in zip(xs[:-1],xs[1:]): blk_=[(s*a,F(a)),(s*b,F(b))]; p,q=np.array(blk_[0]),np.array(blk_[1]); d=np.linalg.norm(q-p); u=(q-p)/d; box(g,(0,0,-.05),(d+.02,.22,.62),0,I['granite'],.5,T=frame((*((p+q)/2),0),(*u,0),(-u[1],u[0],0),(0,0,1)))
            e=xs[-1]; v=np.array([(s*e,F(e),.22),(s*e,f(e),zp+.1),(s*e,f(e),-1.),(s*e,F(e),-1.)]); g.add(v if s<0 else v[::-1],[[0,1,2,3]],None,I['granite'],.4)
            x=s*9.6; y=-10.6; blk(g,x-.95,x+.95,y-.40,y+.40,-.5,.28,'granite'); V=[(x-.72,y-.24,.28),(x+.72,y-.24,.28),(x+.72,y+.24,.28),(x-.72,y+.24,.28),(x-.66,y-.10,1.42),(x+.66,y-.10,1.42),(x+.66,y+.18,1.42),(x-.66,y+.18,1.42)]; g.add(np.array(V),[[0,1,5,4],[1,2,6,5],[2,3,7,6],[3,0,4,7],[4,5,6,7]],None,I['granite'],.6); y_=lambda z:y-.24+.14*(z-.28)/1.14-.012; g.add(np.array([(x-.52,y_(.48),.48),(x+.52,y_(.48),.48),(x+.52,y_(1.24),1.24),(x-.52,y_(1.24),1.24)]),[[0,1,2,3]],None,I['asphalt'],.5)
        out.append(S)
    return out[0],out[1],[]
# ---------------------------------------------------------------- park buildings
def boards(g,W,x0,x1,z0,z1,h=.16,y=0.,mat='darktile',seed=1,long=3.6):
    """horizontal cladding boards with a shadow gap between courses"""
    R=np.random.default_rng(seed); n=max(1,int(round((z1-z0)/h))); poly(g,W,[(x0,z0),(x1,z0),(x1,z1),(x0,z1)],y+.02,'dark',.3)
    for j in range(n):
        a,b=z0+(z1-z0)*j/n,z0+(z1-z0)*(j+1)/n; x=x0; k=0
        while x<x1-.01: q=min(x1,x+(long*R.uniform(.35,1.) if k==0 else long)); q=x1 if x1-q<.5 else q; poly(g,W,[(x+.004,a+.012),(q-.004,a+.012),(q-.004,b-.004),(x+.004,b-.004)],y,mat,R.uniform(.25,.75)); x=q; k+=1
def glazing(g,W,x0,x1,z0,z1,n,rows=(),y=0.,mat='glass',bar=.06,bmat='steel'):
    """window band with upright and level bars"""
    poly(g,W,[(x0,z0),(x1,z0),(x1,z1),(x0,z1)],y,mat); [bump(g,W,x-bar/2,x+bar/2,z0,z1,.07,bmat,y,cap=False) for x in np.linspace(x0,x1,n+1)]; [bump(g,W,x0,x1,z-bar/2,z+bar/2,.07,bmat,y) for z in(z0+bar/2,*rows,z1-bar/2)]
def _walls(q):
    """frames along a counter-clockwise outline, each with its length; x runs along the wall as seen from outside"""
    q=np.asarray(q,float); out=[]
    for a,b in zip(q,np.roll(q,-1,0)): L=np.linalg.norm(b-a); u=(b-a)/L; out.append((frame((*((a+b)/2),0),(*u,0),(-u[1],u[0],0),(0,0,1)),L))
    return out
def _timber(sign,lite):
    """visitor centre: a windowless band of black boards floating over a glazed ground floor, one end brought forward"""
    S=H.Scene(); g=S.g('b'); Z=2.75; T1=5.2; q=[(-16.1,-4.8),(1.4,-4.8),(1.4,-7.9),(16.1,-7.9),(16.1,8),(-16.1,8)]
    for k,(W,L) in enumerate(_walls(q)):
        e=L/2; h=T1 if k in(1,2,3) else T1-.35; lite and poly(g,W,[(-e,Z),(e,Z),(e,h),(-e,h)],0,'blackmetal'); lite or boards(g,W,-e,e,Z,h,.165,seed=k,mat='blackmetal'); bump(g,W,-e-.02,e+.02,h,h+.10,.05,'blackmetal')
        if k in(4,): lite or boards(g,W,-e,e,-.6,Z,.165,y=.02,seed=9,mat='blackmetal'); lite and poly(g,W,[(-e,-.6),(e,-.6),(e,Z),(-e,Z)],.02,'blackmetal'); continue
        d=1.5 if k in(0,2) else .02; W2=W@T((0,d,0)); bump(g,W2,-e,e,-.6,.12,.06,'granite')
        if k in(3,5): lite or boards(g,W2,-e,e,.12,Z,.165,seed=20+k,mat='blackmetal'); lite and poly(g,W2,[(-e,0),(e,0),(e,Z),(-e,Z)],0,'blackmetal')
        else: glazing(g,W2,-e,e,.12,Z,max(1,int(round(L/1.5))) if not lite else 1,(2.1,) if not lite else (),bmat='blackmetal'); poly(g,W2,[(-e,-.6),(e,-.6),(e,.12),(-e,.12)],0,'granite')
        if k in(0,2): v=np.array([(-e,0,Z),(-e,d,Z),(e,d,Z),(e,0,Z)]); g.add(v@W[:3,:3].T+W[:3,3],[[0,1,2,3]],None,I['blackmetal'],.4)
        if k==2: [bump(g,W,x-.35,x+.35,-.6,Z,.55,'blackmetal',.60) for x in(-e+.4,e-.4)]; bump(g,W2,-4.2,-1.6,.12,2.35,.10,'blackmetal'); poly(g,W2,[(-4.05,.12),(-1.75,.12),(-1.75,2.2),(-4.05,2.2)],-.105,'glass')
        if k==2 and sign and not lite:
            pos=[]; x=0.
            for w in sign.split(' '):
                for c in w: pos.append((x,c)); x+=.50
                x+=.24
            letters(g,W,''.join(c for _,c in pos),lambda i:(pos[i][0]-x/2+.6,Z+1.35,0),.42,-.04,'white',.13)
    for q_,z in(([(1.4,-7.9),(16.1,-7.9),(16.1,8),(1.4,8)],T1-.12),([(-16.1,-4.8),(1.4,-4.8),(1.4,8),(-16.1,8)],T1-.5)): v=np.array([(*p,z) for p in q_]); g.add(v,[[0,1,2,3]],[v[:,:2]],I['roof_green'],.5)
    if not lite:
        b=M(); lathe(b,[(.30,0),(.34,.02),(.55,.16),(.70,.36),(.74,.58),(.70,.60),(.64,.52),(0,.50)],14,I['blackmetal']); R=np.random.default_rng(2)
        for i in range(70): a,r,h=R.uniform(0,6.28),.52*R.uniform(0,1)**.5,R.uniform(.45,.75); c=np.array([np.cos(a)*r,np.sin(a)*r,.5]); w=np.array([-np.sin(a),np.cos(a),0])*.022; tip=c*[1.22,1.22,1]+[0,0,h]; b.add(np.array([c-w,c+w,tip]),[[0,1,2]],None,I['frond'],R.random()); b.add(np.array([c+w,c-w,tip]),[[0,1,2]],None,I['frond'],R.random())
        S.lib['bowl']=('works',b); S.put('bowl',[T((x,y,0),s=s) for x,y,s in((1.,-11.6,1.),(2.9,-12.4,1.1),(4.6,-10.9,.95),(6.3,-12.0,1.),(7.9,-12.9,1.1),(9.1,-11.2,.95),(3.6,-10.2,.8))])
    return S
def timberhall(sign=''): return _timber('',True),_timber(sign,False),[]
def _reading(lite,sign=''):
    """library: reddish cladding in long level courses over a dark timber base, a tall glass wall under the roof edge, a projecting ribbon window, and leaning white round columns under the overhang"""
    S=H.Scene(); g=S.g('b'); X=16.; Y0,Y1=-13.,13.; Z=5.6; T1=14.2; s=2.4
    q=[(-X,Y0),(X,Y0),(X,Y1),(-X,Y1)]
    for k,(W,L) in enumerate(_walls(q)):
        e=L/2
        if k==0:
            gl=(-e+1.2,e-1.2,9.9,13.5); rb=(-e+1.6,e*.42,7.3,8.7); O=[hole((gl[0]+gl[1])/2,gl[2],gl[1]-gl[0],gl[3])]; wall(g,W,-e,e,Z,8.95,[hole((rb[0]+rb[1])/2,rb[2],rb[1]-rb[0],rb[3])],'maroon'); wall(g,W,-e,e,8.95,T1,O,'maroon',.35)
            glazing(g,W,gl[0],gl[1],gl[2],gl[3],1 if lite else 20,() if lite else (gl[3]-.75,),y=.30,mat='pane',bmat='steel'); W2=W@T((0,-.35,0)); glazing(g,W2,*rb,1 if lite else 16,(),mat='pane',bmat='steel'); [bump(g,W,rb[0]-.12,rb[1]+.12,z-.1,z+.1,.42,'blackmetal') for z in(rb[2],rb[3])]; [bump(g,W,x-.08,x+.08,rb[2],rb[3],.42,'blackmetal') for x in rb[:2]]
            if sign and not lite: letters(g,W,sign,lambda i:(e*.50+i*.72,9.45,0),.60,-.05,'white',.13)
        else: poly(g,W,[(-e,Z),(e,Z),(e,T1),(-e,T1)],0,'maroon'); [glazing(g,W@T((0,-.02,0)),-e*.7,e*.7,z,z+1.3,1 if lite else 12,(),mat='pane') for z in((7.3,) if k!=2 else ())]
        if not lite: [bump(g,W,-e,e,z,z+.035,.035,'dark',cap=False) for z in np.arange(Z+.43,T1,.43) if not(k==0 and 7.1<z<8.8) and not(k==0 and 9.8<z<13.6)]
        bump(g,W,-e-.1,e+.1,T1,T1+.28,.30,'timber')
    v=np.array([(-X,Y0,Z),(-X,Y1,Z),(X,Y1,Z),(X,Y0,Z)]); g.add(v,[[0,1,2,3]],[v[:,:2]],I['timber'],.4); v=np.array([(-X,Y0,T1),(X,Y0,T1),(X,Y1,T1),(-X,Y1,T1)]); g.add(v,[[0,1,2,3]],[v[:,:2]],I['roof_grey'],.5)
    for k,(W,L) in enumerate(_walls([(-X+.6,Y0+s),(X-.6,Y0+s),(X-.6,Y1-.4),(-X+.6,Y1-.4)])):
        e=L/2; poly(g,W,[(-e,-2.5),(e,-2.5),(e,Z),(-e,Z)],0,'timber')
        if k==0: [glazing(g,W@T((0,-.03,0)),a,b,z0,z1,1 if lite else n,(),mat='pane') for a,b,z0,z1,n in((-e+1.,-4.6,3.1,5.1,8),(1.2,e-3.,3.3,5.0,9),(6.,e-2.4,1.2,1.7,6))]; bump(g,W,-3.7,-.4,0,2.6,.05,'blackmetal'); poly(g,W,[(-3.55,0),(-.55,0),(-.55,2.45),(-3.55,2.45)],-.055,'glass')
    for x in np.linspace(-X+1.6,X-1.0,6): a,b=np.array([x-.5,Y0+.4,-2.5]),np.array([x+.12,Y0+.75,Z]); d=b-a; L=np.linalg.norm(d); w=d/L; u=np.cross([0,1.,0],w); u/=np.linalg.norm(u); m=M(); lathe(m,[(.23,0),(.23,L)],8 if lite else 14,I['white']); g.merge(m,frame(a,u,np.cross(w,u),w))
    return S
def reading(sign=''): return _reading(True),_reading(False,sign),[]
def porchdress(text='',w=2.3,h=.95,e=.58,z=4.2,out=.5,posts=(),r=.27,feet=(.0,1.2),tail=''):
    """what is added to the front of a timber hall: a black name board leaning under the eaves, and posts painted white at the foot. posts: [x, y] from the middle of the front"""
    S=H.Scene(); g=S.g('b'); a=.22; W=frame((0,-out,z),(1,0,0),(0,np.cos(a),np.sin(a)),(0,-np.sin(a),np.cos(a))); box(g,(0,0,0),(w,.07,h),0,I['signbg'],.5,T=W); [box(g,(0,-.02,s*h/2),(w+.10,.10,.08),0,I['timber'],.5,T=W) for s in(-1,1)]; [box(g,(s*w/2,-.02,0),(.08,.10,h),0,I['timber'],.5,T=W) for s in(-1,1)]
    letters(g,W,text,lambda i:((i-(len(text)-1)/2)*w/len(text)*.95,0,0),e,-.05,'edgewhite',.13); [lathe(g,[(r,feet[0]),(r,feet[1]),(r-.03,feet[1]+.005)],14,I['edgewhite'],c=(x,y,0)) for x,y in posts]
    return S,None,[pt('pyeonaek',0,-out-.1,z)]
def broadsteps(w=22.,n=8,h=1.3,tread=.42,deep=9.,cheek=.4,rail=()):
    """wide flight of granite steps to a paved terrace; the top is level with the ground behind. rail: [x0, y0, x1, y1] runs of low white stone railing on the terrace"""
    S=H.Scene(); g=S.g('b'); y=-n*tread; rise(g,-w/2,w/2,y,0,-h,0,n); X=int(w/1.1); D=max(1,int(deep/.9)); R=np.random.default_rng(3)
    for i in range(X):
        for j in range(D): a,b=-w/2+w*i/X,-w/2+w*(i+1)/X; c,d=deep*j/D,deep*(j+1)/D; v=np.array([(a+.008,c+.008,0),(b-.008,c+.008,0),(b-.008,d-.008,0),(a+.008,d-.008,0)]); g.add(v,[[0,1,2,3]],[v[:,:2]],I['granite'],R.uniform(.1,.9))
    blk(g,-w/2,w/2,0,deep,-h-.5,-.02,'stone')
    for s in(-1,1): x=sorted((s*w/2,s*(w/2+cheek))); blk(g,*x,-.1,deep,-h-.5,.18,'granite'); prism_(g,frame((x[1],0,0),(0,1,0),(-1,0,0),(0,0,1)),[(y-.1,-h-.5),(0,-h-.5),(0,.18),(y-.1,-h+.18)],0,cheek,'granite')
    for x0,y0,x1,y1 in rail:
        a,b=np.array([x0,y0],float),np.array([x1,y1],float); L=np.linalg.norm(b-a); u=(b-a)/L; W=frame((*((a+b)/2),0),(*u,0),(-u[1],u[0],0),(0,0,1)); n_=max(1,int(round(L/1.6))); [box(g,(-L/2+L*i/n_,0,.40),(.18,.18,.80),0,I['edgewhite'],.6,T=W) for i in range(n_+1)]; [box(g,(0,0,z),(L,.10,.09),0,I['edgewhite'],.6,T=W) for z in(.22,.62)]; m=int(L/.22); [box(g,(-L/2+L*(i+.5)/m,0,.42),(.05,.05,.36),0,I['edgewhite'],.6,T=W) for i in range(m)]
    return S,None,[]
def ramp(rows,w=2.4,unit=.62,across=3):
    """paved lane that climbs and falls: rows [y, height] along its middle"""
    S=H.Scene(); g=S.g('b'); R=np.random.default_rng(7); Y,Z=np.array(rows,float).T; n=int((Y[-1]-Y[0])/unit)
    for i in range(n):
        p,q=Y[0]+(Y[-1]-Y[0])*i/n,Y[0]+(Y[-1]-Y[0])*(i+1)/n; a,b=np.interp(p,Y,Z)+.03,np.interp(q,Y,Z)+.03; m=across+(i%2)
        for k in range(m): u,v=-w/2+w*k/m,-w/2+w*(k+1)/m; V=np.array([(u+.007,p+.007,a),(v-.007,p+.007,a),(v-.007,q-.007,b),(u+.007,q-.007,b)]); g.add(V,[[0,1,2,3]],[V[:,:2]],I['granite'],R.uniform(.05,.8))
    V=np.array([(-w/2,y,z+.02) for y,z in zip(Y,Z)]+[(w/2,y,z+.02) for y,z in zip(Y,Z)]+[(x,y,z-.4) for x in(-w/2,w/2) for y,z in zip(Y,Z)]); k=len(Y); g.add(V,[[i,k+i,k+i+1,i+1] for i in range(k-1)]+[[2*k+i,i,i+1,2*k+i+1] for i in range(k-1)]+[[k+i,3*k+i,3*k+i+1,k+i+1] for i in range(k-1)],None,I['granite'],.3); return S,None,[]
def kerbs(lines,w=.16,h=.10,unit=1.2):
    """granite edging between lawn and paving. lines: lists of [x, y, height]"""
    S=H.Scene(); g=S.g('b'); R=np.random.default_rng(8)
    for l in lines:
        l=np.array(l,float)
        for p,q in zip(l[:-1],l[1:]):
            L=np.linalg.norm((q-p)[:2]); n=max(1,int(round(L/unit))); u=(q-p)/L; y=np.array([-u[1],u[0],0]); W=frame((p+q)/2,u,y,np.cross(u,y)); [box(g,(-L/2+L*(i+.5)/n,0,h/2-.15),(L/n-.01,w,h+.30),0,I['granite'],R.uniform(.1,.8),T=W) for i in range(n)]
    return S,None,[]
def viaduct(line,w=8.4,deep=2.1,piers=()):
    """road on a pale box girder with low parapets and rails, carried by single columns with splayed heads. line: [x, y, road height]; piers: [x, y, ground height, road height, turn]"""
    S=H.Scene(); g=S.g('b'); P=np.array(line,float); d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P[:,:2],axis=0),axis=1))]; n=max(2,int(d[-1]/8)); q=np.linspace(0,d[-1],n+1); C=np.c_[[np.interp(q,d,P[:,k]) for k in range(3)]].T; t=np.gradient(C[:,:2],axis=0); t/=np.linalg.norm(t,axis=1)[:,None]; o=np.c_[t[:,1],-t[:,0]]
    prof=[(-w/2+.22,0,'asphalt'),(w/2-.22,0,'concrete'),(w/2-.22,.62,'concrete'),(w/2,.62,'concrete'),(w/2,-.42,'concrete'),(w*.27,-.62,'concrete'),(w*.24,-deep,'concrete'),(-w*.24,-deep,'concrete'),(-w*.27,-.62,'concrete'),(-w/2,-.42,'concrete'),(-w/2,.62,'concrete'),(-w/2+.22,.62,'concrete'),(-w/2+.22,0,'concrete')]; s=np.r_[0,np.cumsum([np.hypot(b[0]-a[0],b[1]-a[1]) for a,b in zip(prof[:-1],prof[1:])])]
    for k,(a,b) in enumerate(zip(prof[:-1],prof[1:])): G_=np.array([[(*(c[:2]+e*p[0]),c[2]+p[1]) for p in(a,b)] for c,e in zip(C,o)]); grid(g,G_,I[a[2]],uv=np.array([[(y,s[k]),(y,s[k+1])] for y in q]),smooth=False,rnd=.55,flip=False)
    for e in(-1,1):
        for h in(.86,1.08):
            R_=np.c_[C[:,:2]+o*e*(w/2-.11),C[:,2]+h]
            for a,b in zip(R_[:-1],R_[1:]): L=np.linalg.norm(b-a); x=(b-a)/L; y=np.array([-x[1],x[0],0])/np.hypot(x[0],x[1]); box(g,(0,0,0),(L,.07,.07),0,I['steel'],.5,T=frame((a+b)/2,x,y,np.cross(x,y)))
        for c,u in zip(C,o):
            box(g,(*(c[:2]+u*e*(w/2-.11)),c[2]+.85),(.07,.07,.50),np.arctan2(u[1],u[0]),I['steel'],.5)
    for x,y,z0,z1,a in piers:
        W=frame((x,y,0),(np.cos(np.radians(a)),np.sin(np.radians(a)),0),(-np.sin(np.radians(a)),np.cos(np.radians(a)),0),(0,0,1)); top=z1-deep; m=M(); lathe(m,[(1.15,z0-1.5),(1.15,top-1.9)],16,I['concrete'],smooth=True); g.merge(m,W); V=[(sx*1.15,sy*1.15,top-1.95) for sx,sy in((-1,-1),(1,-1),(1,1),(-1,1))]+[(sx*w*.30,sy*1.2,top-.7) for sx,sy in((-1,-1),(1,-1),(1,1),(-1,1))]+[(sx*w*.30,sy*1.2,top) for sx,sy in((-1,-1),(1,-1),(1,1),(-1,1))]; g.add(np.array(V)@W[:3,:3].T+W[:3,3],[[3,2,1,0]]+[[4*j+i,4*j+(i+1)%4,4*j+4+(i+1)%4,4*j+4+i] for j in(0,1) for i in range(4)]+[[8,9,10,11]],None,I['concrete'],.6)
    return S,None,[]
def spreadpine(at,h=2.6,reach=2.1,seed=4):
    """low garden pines trained outwards: a few bent stems from one foot, flat pads of needles at their ends. at: [x, y, height, turn, size]"""
    from sights import tuft,rod
    S=H.Scene(); r=np.random.default_rng(seed); m=M(); pads=[]
    for k in range(4):
        a=k*np.pi/2+r.uniform(-.4,.4); q=reach*r.uniform(.55,.8); e=np.array([np.cos(a),np.sin(a),0]); n=np.array([-e[1],e[0],0]); P=np.array([e*q*t**1.3+n*.20*np.sin(t*5+k)+[0,0,h*.80*t**.75] for t in np.linspace(0,1,8)])
        [rod(m,p,w,.105*(1-.09*j),'bark',7) for j,(p,w) in enumerate(zip(P[:-1],P[1:]))]; pads+=[(P[-1]+[0,0,.05],.85),(P[5]+e*.75+n*.35,.62),(P[5]-n*.8+[0,0,.12],.58)]; [rod(m,P[5],c,.045,'bark',5) for c,_ in pads[-2:]]
    pads+=[(np.array([0,0,h*.93]),.95)]
    for c,w in pads:
        for _ in range(int(95*w)): v=r.normal(size=2)*.45; tuft(m,c+[v[0]*w,v[1]*w,.16*r.random()-.10*np.hypot(*v)],.13,'leaf2',r)
    g=S.g('b'); [g.merge(m,T((x,y,z-.05),rz=np.radians(t),s=(k,k,k))) for x,y,z,t,k in at]; return S,None,[]
MAKE=dict(arch1897=arch1897,plinths=plinths,pools=pools,setts=setts,lampcrowns=lampcrowns,ropeposts=ropeposts,speaker=speaker,uprising=uprising,namewall=namewall,timberhall=timberhall,reading=reading,porchdress=porchdress,broadsteps=broadsteps,ramp=ramp,kerbs=kerbs,viaduct=viaduct,spreadpine=spreadpine)
