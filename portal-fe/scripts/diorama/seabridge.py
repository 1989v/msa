"""Suspension bridge over the sea: two decks in one stiffening truss, steel towers on caissons, wedge-shaped anchorages and haunched truss approaches.
Makers follow landmarks.py: local axes front = -Y, x right, z up, metres, returning (far, near, parts). Heights are over the sea, and every piece asks for its place along the bridge, counted from the middle of the main span."""
import numpy as np, hanok as H
from kit import *
from parts import I
from sights import rod
pt=lambda k,x,y,z,n=(0,-1.,0):(k,np.array([x,y,z],float),np.asarray(n,float))
TOWER,FACE,PORTAL,SPAN=250.,432.,480.,120.
W,DEEP,ROAD=12.,9.7,1.9          # half the distance of the two trusses, chord to chord, road above the upper chord
SAG,SAD,LOW=61.6,113.2,49.4      # main cable: sag of the main span, height at the saddle, height where it enters the anchorage
def crest(x):
    """height of the upper chord: a rounded crest over the main span, a steady fall beyond it"""
    a=np.abs(np.asarray(x,float)); return np.where(a<350,48.1-2.3e-5*a*a,48.1-2.3e-5*350**2-.0161*(a-350))
def rope(x):
    """height of the main cable"""
    a=np.abs(np.asarray(x,float)); t=(a-TOWER)/(FACE-TOWER); return np.where(a<TOWER,SAD-SAG*(1-(a/TOWER)**2),SAD+(LOW-SAD)*t-4*8.2*t*(1-t))
def belly(x):
    """how far the lower chord hangs below its line near a pier of the approach"""
    a=np.abs(np.asarray(x,float)); d=np.min([np.abs(a-(PORTAL+SPAN*k)) for k in(1,2,3)],0); return 5.9*np.clip(1-d/40,0,1)**2
def member(a,b,w,d):
    """matrix that turns the unit bar into a member from a to b: w wide in the plane of the truss, d across it"""
    a,b=np.asarray(a,float),np.asarray(b,float); L=np.linalg.norm(b-a); z=(b-a)/L; y=np.array([0,1.,0]); x=np.cross(y,z); x/=np.linalg.norm(x); y=np.cross(z,x); return frame((a+b)/2,x*w,y*d,z*L)
def lib(S,n,make):
    if n not in S.lib: m=M(); make(m); S.lib[n]=('m',m)
def bars(S,n,X,mat):
    if X: lib(S,n,lambda m:box(m,(0,0,0),(1,1,1),0,I[mat],.5)); S.put(n,X)
def strip(g,X,y0,y1,z,mat,up=True,rnd=.5):
    """ribbon across the bridge between y0 and y1 that follows the height z"""
    P=np.array([[(x,y,zz) for y in((y0,y1) if up else (y1,y0))] for x,zz in zip(X,z)]); grid(g,P,I[mat],smooth=False,rnd=rnd)
def beam(g,X,y,z,w,h,mat,rnd=.5):
    """straight-sided girder along the bridge, its upper side at z"""
    z=np.asarray(z,float); sec=[(-w/2,0),(w/2,0),(w/2,-h),(-w/2,-h)]; P=np.array([[(x,y+a,zz+b) for a,b in(*sec,sec[0])] for x,zz in zip(X,z)])
    for i in range(4): grid(g,P[:,i:i+2],I[mat],smooth=False,rnd=rnd)
    for e,f in((0,1),(-1,-1)): g.add(P[e,:4],[[0,1,2,3][::f]],None,I[mat],rnd)
def plate(g,P,y,t,mat,rnd=.5):
    """steel plate of outline P (x, z) and thickness t about the plane y"""
    m=M(); P=np.asarray(P,float); extrude(m,P if area(P)>0 else P[::-1],t,I[mat],T=T((0,y,0)),rnd=rnd); g.merge(m)
# ---------------------------------------------------------------- the roads
def roads(S,g,x0,x1,fine,c=0.,inner=(),step=10.,wide=True,seed=1):
    """both roads from x0 to x1: four lanes above and four below, kerb walls, the walks outside the trusses and their railings. c: place of the piece along the bridge; inner: stretches between tower legs, where the walks are left out"""
    X=np.linspace(x0,x1,max(2,int(np.ceil(abs(x1-x0)/step))+1)); z=crest(X+c)+ROAD; lo=crest(X+c)-DEEP+1.25
    strip(g,X,-10.2,10.2,z,'tarmac'); strip(g,X,-10.2,10.2,z-.42,'cleanwhite',False); strip(g,X,-9.6,9.6,lo,'tarmac'); strip(g,X,-9.6,9.6,lo-.4,'cleanwhite',False)
    for s in(-1,1): beam(g,X,s*10.32,z+.88,.3,1.5,'cleanwhite'); beam(g,X,s*9.75,lo+.75,.26,1.3,'cleanwhite'); [strip(g,X,*sorted((s*a,s*(a+.16))),z+.045,'white') for a in(7.3,)]; strip(g,X,*sorted((s*7.3,s*7.46)),lo+.045,'white')
    if wide:
        for s in(-1,1): strip(g,X,*sorted((s*10.45,s*12.95)),z-.18,'cleanwhite'); strip(g,X,*sorted((s*10.45,s*12.95)),z-.34,'cleanwhite',False); beam(g,X,s*12.98,z-.06,.12,.62,'cleanwhite'); [beam(g,X,s*12.95,z+h,.07,.07,'cleanwhite') for h in((.92,.62,.32) if fine else (.92,.5))]
        n=max(1,int(round((x1-x0)/(2. if fine else 5.)))); q=(np.arange(n)+.5)/n*(x1-x0)+x0; bars(S,'railpost',[frame((x,s*12.95,float(crest(x+c))+ROAD+.36),(.07,0,0),(0,.07,0),(0,0,1.1)) for x in q for s in(-1,1)],'cleanwhite')
        if fine: n=int((x1-x0)/.28); q=(np.arange(n)+.5)/n*(x1-x0)+x0; bars(S,'baluster',[frame((x,s*12.95,float(crest(x+c))+ROAD+.42),(.022,0,0),(0,.022,0),(0,0,.96)) for x in q for s in(-1,1)],'cleanwhite')
    q=np.arange(np.ceil((x0+c)/13)*13,x1+c-5,13)-c
    if len(q): lib(S,'dash',lambda m:m.add([(-2.5,-.08,0),(2.5,-.08,0),(2.5,.08,0),(-2.5,.08,0)],[[0,1,2,3]],None,I['white'],.6)); S.put('dash',[T((x+2.5,y,float(crest(x+2.5+c))+k),ry=float(np.arctan((crest(x+c)-crest(x+5+c))/5))) for x in q for y in(-3.6,0,3.6) for k in(ROAD+.05,-DEEP+1.30)])
    return z,lo
def lamps(S,x0,x1,c,fine,every=30.):
    """tapered posts on the kerb walls with a long arm over the road and a short one over the walk"""
    def post(m):
        lathe(m,[(.13,0),(.075,10.2)],6 if fine else 4,I['zincsteel'],cap=False,rnd=.6)
        for a,b in((2.5,10.75),(-1.0,10.55)): rod(m,(0,0,10.1),(0,a*.5,b-.10),.05,'zincsteel',4); rod(m,(0,a*.5,b-.10),(0,a,b),.045,'zincsteel',4); box(m,(0,a+np.sign(a)*.30,b-.02),(.26,.72,.13),0,I['zincsteel'],.4); box(m,(0,a+np.sign(a)*.30,b-.10),(.20,.56,.03),0,I['ledline'],.9)
        box(m,(0,0,.35),(.34,.34,.7),0,I['cleanwhite'],.5)
    lib(S,'lampost',post); q=[(x,s) for s,o in((1,0.),(-1,every/2)) for x in np.arange(np.ceil((x0+c-o)/every)*every+o,x1+c,every)-c]
    if q: S.put('lampost',[T((x,s*10.33,float(crest(x+c))+ROAD+.8),rz=0 if s<0 else np.pi) for x,s in q if x0<=x<x1])
CARS=(('carwhite','cleanwhite'),('cargrey','sheetgrey'),('cardark','blackmetal'),('carred','postred'))
def car(mat,van):
    """a saloon or a van standing on z=0 with its nose at +x: body, glazed cabin with pillars, round wheels and lamps"""
    def f(m):
        l,w,h,c=(4.6,1.84,.94,1.47) if not van else (5.1,1.94,1.12,1.98); e=l/2; ex=lambda q,w_,k,r=.5:extrude(m,np.array(q,float),w_,I[k],rnd=r)
        ex([(-e,.40),(e,.40),(e,.66),(e-.12,.80),(e*.52,h),(-e*.70,h+.05),(-e+.06,h),(-e,.74)],w,mat,.6); ex([(-e+.04,.24),(e-.04,.24),(e-.02,.42),(-e+.02,.42)],w-.06,'blackmetal',.3)
        q=[(-e*.78,h),(e*.42,h-.02),(e*.10,c-.05),(-e*.46,c-.03)] if not van else [(-e*.96,h),(e*.62,h-.02),(e*.36,c-.06),(-e*.92,c-.04)]; ex(q,w-.26,'glass',.35); ex([(q[3][0]-.05,c-.07),(q[2][0]+.07,c-.09),(q[2][0]-.02,c-.01),((q[2][0]+q[3][0])/2,c+.02),(q[3][0]+.02,c)],w-.30,mat,.6)
        for s in(-1,1):
            for (x0,z0),(x1,z1) in((q[0],q[3]),(q[1],q[2]),((-e*.10,h),(-e*.12,c-.06))): rod(m,(x0,s*(w/2-.12),z0),(x1,s*(w/2-.15),z1),.045,mat,4)
            for x in(-e*.62,e*.64): W=np.eye(4); W[:3,:3]=np.array([[1,0,0],[0,0,-s],[0,s,0]],float).T; W[:3,3]=(x,s*(w/2-.20),.33); t=M(); lathe(t,[(.33,0),(.33,.20),(.21,.215)],12,I['blackmetal'],smooth=False,rnd=.2,cap=False); lathe(t,[(.21,.21),(.02,.20)],10,I['zincsteel'],smooth=False,rnd=.6,cap=False); m.merge(t,W)
            box(m,(e-.06,s*(w/2-.30),.70),(.10,.42,.13),0,I['cleanwhite'],.9); box(m,(-e+.03,s*(w/2-.26),.80),(.08,.36,.15),0,I['postred'],.7); box(m,(e*.33,s*(w/2+.07),h+.05),(.12,.16,.12),0,I[mat],.5)
    return f
def traffic(S,x0,x1,c,n,seed):
    """cars and vans in their lanes, one way above and the other way below"""
    r=np.random.default_rng(seed)
    [lib(S,k,car(m,False)) for k,m in CARS]; lib(S,'van',car('cleanwhite',True)); used=[]
    for _ in range(n):
        x=r.uniform(x0+4,x1-4); up=r.random()<.62; y=float(r.choice([-5.4,-1.8,1.8,5.4])); k='van' if r.random()<.16 else CARS[r.choice(4,p=[.42,.26,.24,.08])][0]
        if any(u==up and yy==y and abs(x-xx)<11 for u,yy,xx in used): continue
        used.append((up,y,x)); s=1 if up else -1; p=float(np.arctan((crest(x+c-1)-crest(x+c+1))/2)); S.put(k,[T((x,y,float(crest(x+c))+(ROAD if up else -DEEP+1.25)),rz=0 if s<0 else np.pi,ry=p*(-s if s>0 else 1))])
# ---------------------------------------------------------------- the truss
def lattice(S,g,X,first,c,fine,ends=(False,False),hang=False):
    """both trusses with panel points at X: posts at every point and slanting bars that meet above where the point is a head (first: 0 the first point is a head, 1 a foot). Points lie at chord height; c: place along the bridge; ends: whether the piece owns the post at that end"""
    X=np.asarray(X,float); up=crest(X+c); d=belly(X+c); lo=up-DEEP-d; P,D,F=[],[],[]; n=len(X); head=lambda i:(i+first)%2==0
    for s in(-1,1):
        y=s*W; beam(g,X,y,up+.45,.74,.9,'cleanwhite'); beam(g,X,y,lo+.45,.74,.9,'cleanwhite')
        if d.max()>.4:   # the lower road goes straight on above the hanging chord
            i=np.flatnonzero(np.convolve(d>.01,[1,1,1],'same')>0); runs=np.split(i,np.flatnonzero(np.diff(i)>1)+1); [beam(g,X[k],y,up[k]-DEEP+.30,.5,.6,'cleanwhite') for k in runs if len(k)>1]
        for i in range(n):
            if 0<i<n-1 or ends[0 if i==0 else 1]: P.append(member((X[i],y,lo[i]+.3),(X[i],y,up[i]-.3),.62,.60))
        for i in range(n-1): a,b=((X[i],y,up[i]),(X[i+1],y,lo[i+1])) if head(i) else ((X[i],y,lo[i]),(X[i+1],y,up[i+1])); a,b=np.array(a),np.array(b); u=(b-a)/np.linalg.norm(b-a); D.append(member(a+u*.55,b-u*.55,.56,.52))
        if fine:
            for i in range(n):
                for z,k in((up[i],1),(lo[i],-1)):
                    big=head(i)==(k>0); w,h=(1.35,1.25) if big else (.72,.8); e=0 if 0<i<n-1 else (1 if i==0 else -1); q=[(-w,.40*k),(w,.40*k),(w,-.25*k),(w*.55,-h*k),(-w*.55,-h*k),(-w,-.25*k)]; q=[(max(x,0) if e>0 else min(x,0) if e<0 else x,zz) for x,zz in q]; pl=np.array(q)+[X[i],z]
                    for t in(-1,1): F.append((pl,y+t*.385))
    bars(S,'post',P,'floodblue'); bars(S,'slant',D,'floodblue'); [plate(g,p,y,.03,'cleanwhite',.62) for p,y in F]
    # cross beams of both roads, seen between the slanting bars and from below
    m=slice(0,n) if ends[1] else slice(0,n-1); bars(S,'crossbeam',[frame((x,0,u+ROAD-.42-.62),(.42,0,0),(0,23.3,0),(0,0,1.24)) for x,u in zip(X[m],up[m])]+[frame((x,0,u-DEEP+.12),(.42,0,0),(0,23.3,0),(0,0,1.3)) for x,u in zip(X[m],up[m])],'cleanwhite')
    L=[]
    for i in range(n-1): s=1 if i%2 else -1; L.append(member((X[i],-s*W,lo[i]-.32),(X[i+1],s*W,lo[i+1]-.32),.34,.34))
    bars(S,'windbrace',L,'cleanwhite')
    bars(S,'bracket',[member((x,s*(W+.35),u+.1),(x,s*12.95,u+ROAD-.35),.20,.24) for x,u in zip(X[m],up[m]) for s in(-1,1)],'cleanwhite')
    if fine:
        for y in(-8.,-4.8,-1.6,1.6,4.8,8.): beam(g,X,y,up+ROAD-.42,.18,.62,'cleanwhite',.45); beam(g,X,y,up-DEEP+.85,.18,.55,'cleanwhite',.45)
        for s in(-1,1): [beam(g,X,s*10.55,up-DEEP+1.25+h,.07,.07,'zincsteel') for h in(.5,1.05)]
        q=np.arange(X[0]+1,X[-1],2.); bars(S,'innerpost',[frame((x,s*10.55,float(crest(x+c))-DEEP+1.75),(.07,0,0),(0,.07,0),(0,0,1.1)) for x in q for s in(-1,1)],'zincsteel')
        K=[]   # sway frames in the plane of the posts, above the lower road
        for x,u in zip(X[m],up[m]):
            for s in(-1,1): K.append(member((x,s*(W-.3),u-1.9),(x,s*(W-2.6),u+.7),.22,.22))
        bars(S,'knee',K,'cleanwhite')
def hangers(S,X,c,fine):
    """ropes from the main cable to the head of every post, with the clamp that holds them and a lamp on it"""
    X=np.asarray(X,float); X=X[np.abs(rope(X+c)-crest(X+c))>1.2]; z=rope(X+c); u=crest(X+c)+.4; sl=np.arctan((rope(X+c+.5)-rope(X+c-.5)))
    def tie(m): lathe(m,[(1,0),(1,1)],4 if fine else 3,I['cleanwhite'],cap=False,smooth=True,rnd=.7)
    lib(S,'hanger',tie); r=.036 if fine else .085; o=[(a,b) for a in(-.42,.42) for b in(-.40,.40)] if fine else [(0,0)]
    S.put('hanger',[frame((x+a,s*W+b,uu),(r,0,0),(0,r,0),(0,0,zz-uu)) for x,zz,uu in zip(X,z,u) if zz-uu>.6 for s in(-1,1) for a,b in o])
    def clamp(m):
        lathe(m,[(.47,-.75),(.47,.75)],8,I['cleanwhite'],rnd=.35)
        if fine: [box(m,(0,b*.47,z_),(.16,.30,.22),0,I['cleanwhite'],.3) for b in(-1,1) for z_ in(-.42,.42)]; [lathe(m,[(.52,z_-.06),(.52,z_+.06)],8,I['cleanwhite'],rnd=.2) for z_ in(-.6,0,.6)]
    lib(S,'clamp',clamp); S.put('clamp',[T((x,s*W,zz),ry=np.pi/2-a) for x,zz,a in zip(X,z,sl) for s in(-1,1)])
    lib(S,'cablelamp',lambda m:(box(m,(0,0,.62),(.10,.10,.5),0,I['zincsteel'],.4),box(m,(0,0,.98),(.34,.34,.30),0,I['ledline'],.8))); S.put('cablelamp',[T((x,s*W,zz)) for x,zz in zip(X,z) for s in(-1,1)])
def cable(g,x0,x1,c,fine):
    n=max(2,int(round(abs(x1-x0)/(5 if fine else 10)))+1); X=np.linspace(x0,x1,n); k=10 if fine else 6; a=np.arange(k)/k*2*np.pi; sec=np.c_[np.cos(a),np.sin(a)]
    for s in(-1,1):
        P=np.c_[X,np.full(n,s*W),rope(X+c)]; sweep(g,sec*.34,P,I['floodwhite'],smooth=True,cap=False,rnd=.6)
        if fine: [sweep(g,np.array([(.022,0),(-.011,.019),(-.011,-.019)]),P+[0,b,1.15],I['zincsteel'],cap=False,rnd=.5) for b in(-.42,.42)]; q=X[::2]; [rod(g,(x,s*W+b*.2,float(rope(x+c))+.2),(x,s*W+b,float(rope(x+c))+1.15),.02,'zincsteel',3) for x in q for b in(-.42,.42)]
def bridgespan(at,nodes,first=0,more=(None,None),road=None,ends=(True,False),hang=True,cars=8,seed=1):
    """piece of the bridge between two panel points. at: its middle along the bridge; nodes: first and last panel point and the number of panels; first: 0 the first point is a head, 1 a foot; more: a further point before the first or after the last, where the truss meets a tower or an anchorage; road: where its roads begin and end"""
    a,b,n=nodes; X=np.linspace(a,b,n+1); r0,r1=road or (a,b); out=[]; H_=X-at; X=np.r_[[] if more[0] is None else [more[0]],X,[] if more[1] is None else [more[1]]]-at; first=(first+(more[0] is not None))%2; n=len(X)-1
    for fine in(0,1):
        S=H.Scene(); g=S.g('b'); lattice(S,g,X,first,at,fine,ends); roads(S,g,r0-at,r1-at,fine,at); lamps(S,r0-at,r1-at,at,fine); traffic(S,r0-at,r1-at,at,cars,seed)
        if hang: hangers(S,H_ if ends[1] or more[1] is not None else H_[:-1],at,fine); cable(g,r0-at if abs(r0)<FACE else np.sign(r0)*FACE-at,r1-at if abs(r1)<FACE else np.sign(r1)*FACE-at,at,fine)
        out.append(S)
    return out[0],out[1],[pt('truss',X[1],-W-.4,float(crest(X[1]+at))-4.)]
# ---------------------------------------------------------------- caissons
def caisson(S,g,x0,x1,w,top,fine,fend=True,y0=None):
    """concrete box that stands in the sea: beaten edge, drain holes under the rim and rubber fenders at the water"""
    y0=-w if y0 is None else y0; c=.25; lv=[(0,-3.5),(0,top-c),(c,top)]
    ring=lambda e,z:[(x0+e,y0+e,z),(x1-e,y0+e,z),(x1-e,w-e,z),(x0+e,w-e,z)]
    for (e,z),(f,y) in zip(lv[:-1],lv[1:]):
        A,B=ring(e,z),ring(f,y)
        for i in range(4): j=(i+1)%4; L=float(np.hypot(*(np.array(A[j])-A[i])[:2])); o=17.*i; g.add([A[i],A[j],B[j],B[i]],[[0,1,2,3]],[[(o,z),(o+L,z),(o+L,y),(o,y)]],I['tideconcrete' if e==f else 'concrete'],.5)
    g.add(ring(c,top),[[0,1,2,3]],None,I['concrete'],.75)
    if fine:
        H_,F_=[],[]
        for (ax,ay),(bx,by),nr in(((x0,y0),(x1,y0),(0,-1)),((x1,y0),(x1,w),(1,0)),((x1,w),(x0,w),(0,1)),((x0,w),(x0,y0),(-1,0))):
            L=np.hypot(bx-ax,by-ay); t=np.array([(bx-ax)/L,(by-ay)/L]); m=int(L/4.6)
            for k in range(m): p=np.array([ax,ay])+t*(L*(k+.5)/m); H_.append(frame((*p,top-1.7),(*t*.34,0),(*np.array(nr)*.03,0),(0,0,.66)) if nr[1]*t[0]-nr[0]*t[1]<0 else frame((*p,top-1.7),(*t*.34,0),(*(-np.array(nr)*.03),0),(0,0,.66)))
            m=int(L/3.4)
            if fend: 
                for k in range(m): p=np.array([ax,ay])+t*(L*(k+.5)/m)+np.array(nr)*.22; F_.append(frame((*p,.42),(*t*.9,0),(-t[1]*.5,t[0]*.5,0),(0,0,.55)))
        bars(S,'drain',H_,'blackmetal'); bars(S,'fender',F_,'dark')
def mound(g,x,y,z,l,w,h,rnd=.6):
    a=np.array([(-1,-1),(1,-1),(1,1),(-1,1)])*[l/2,w/2]; b=a*[1-1.7*h/l,1-1.7*h/w]; V=np.r_[np.c_[a,np.zeros(4)],np.c_[b,np.full(4,h)]]+[x,y,z]; g.add(V,[[4,5,6,7]]+[[i,(i+1)%4,(i+1)%4+4,i+4] for i in range(4)],None,I['concrete'],rnd)
# ---------------------------------------------------------------- towers
LEG=((8.6,3.2,2.12),(48.,2.86,2.04),(117.,2.5,1.9))
def leg(z): return [float(np.interp(z,[l[0] for l in LEG],[l[k] for l in LEG])) for k in(1,2)]
def cut(a,b,c=.72): return np.array([(-a+c,-b),(a-c,-b),(a,-b+c),(a,b-c),(a-c,b),(-a+c,b),(-a,b-c),(-a,-b+c)])
def girt(g,y,z,h,out,mat,rnd=.4):
    """band round a tower leg"""
    a,b=leg(z); q=cut(a+out,b+out,.72+out*.6); m=M(); A=np.c_[q,np.full(8,z)]+[0,y,0]; B=A+[0,0,h]
    for i in range(8): j=(i+1)%8; g.add([A[i],A[j],B[j],B[i]],[[0,1,2,3]],None,I[mat],rnd)
    if out>.05: g.add(B,[list(range(8))],None,I[mat],rnd); g.add(A,[list(range(8))[::-1]],None,I[mat],rnd)
def bridgetower(at,top=5.6):
    """steel tower: two legs with cut corners, a deep web with a round hollow above and a round arch below near the top, a second arch under the roads, all on a flat concrete caisson"""
    out=[]; zc=float(crest(at)); half=TOWER
    for fine in(0,1):
        S=H.Scene(); g=S.g('b'); caisson(S,g,-23.,23.,35.,top,fine)
        for s in(-1,1):
            y=s*W; Z=[8.6,36.,48.,75.,117.]; R=[np.c_[cut(*leg(z)),np.full(8,z)]+[0,y,0] for z in Z]
            for a,b in zip(R[:-1],R[1:]):
                for i in range(8): j=(i+1)%8; L=np.linalg.norm(a[j]-a[i]); g.add([a[i],a[j],b[j],b[i]],[[0,1,2,3]],[[(0,a[0][2]),(L,a[0][2]),(L,b[0][2]),(0,b[0][2])]],I['floodwhite'],.62)
            g.add(R[-1],[list(range(8))],None,I['floodwhite'],.7)
            # foot: a socket stiffened by ribs
            q=cut(3.55,2.5,.95); A=np.c_[q,np.full(8,top)]+[0,y,0]; B=np.c_[q,np.full(8,8.9)]+[0,y,0]
            for i in range(8): j=(i+1)%8; g.add([A[i],A[j],B[j],B[i]],[[0,1,2,3]],None,I['cleanwhite'],.35)
            g.add(B,[list(range(8))],None,I['cleanwhite'],.5); rb=[]
            for i in range(8):
                a,b=q[i],q[(i+1)%8]; L=np.hypot(*(b-a)); t=(b-a)/L; nn=np.array([t[1],-t[0]]); m=max(1,int(round(L/.55)))
                for k in range(m): p=a+(b-a)*(k+.5)/m+nn*.16; rb.append(frame((p[0],p[1]+y,(top+8.7)/2),(*t*.24,0),(-t[1]*.34,t[0]*.34,0),(0,0,8.7-top)))
            bars(S,'footrib',rb,'cleanwhite')
            # brackets that carry the ends of the trusses, and the links hanging from them
            hexa=[(-5.3,zc+.5),(-4.4,zc+.9),(4.4,zc+.9),(5.3,zc+.5),(5.3,zc-1.4),(3.3,zc-3.4),(-3.3,zc-3.4),(-5.3,zc-1.4)]; plate(g,hexa,y,2*leg(zc)[1]+.36,'floodwhite',.62)
            for x in(-4.7,4.7): box(g,(x,y,zc-6.),(.75,1.1,8.6),0,I['cleanwhite'],.5); m=M(); lathe(m,[(.42,-1.35),(.42,1.35)],10,I['cleanwhite'],rnd=.3); g.merge(m,frame((x,y,zc-.6),(1,0,0),(0,0,-1),(0,1,0))); m=M(); lathe(m,[(.42,-.8),(.42,.8)],10,I['cleanwhite'],rnd=.3); g.merge(m,frame((x,y,zc-DEEP),(1,0,0),(0,0,-1),(0,1,0)))
            # saddle housing and the hoods over the cable
            for e in(-1,1):
                a=float(np.arctan(rope(at+e*4.)-rope(at+e*3.))); m=M(); q=np.array([(-1.1,-.72),(1.1,-.72),(1.1,.9),(-1.1,.9)]); b=q*.62; V=np.r_[np.c_[np.zeros(4),q],np.c_[np.full(4,2.6),b+[0,-.1]]]; F_=[[4,5,6,7]]+[[i,i+4,(i+1)%4+4,(i+1)%4][::-1] for i in range(4)]; m.add(V,F_,None,I['cleanwhite'],.45); x0=e*(leg(SAD)[0]-.05); sl=float((rope(at+e*8.)-rope(at+e*2.6))/5.4); d=np.array([1,0,sl])/np.hypot(1,sl); d=np.array([e,0,sl])/np.hypot(1,sl); yv=np.array([0,e,0.]); g.merge(m,frame((x0,y,float(rope(at+e*2.5))),d,yv,np.cross(d,yv)))
            mound(g,0,s*24.5,top,9.5,8.,1.5); mound(g,0,s*4.2,top,6.,6.,1.3)
            # platform round the leg where the walk of the bridge meets it
            q=cut(4.4,3.1,1.3); a,b=leg(zc); z=zc+ROAD-.1; A=np.c_[q,np.full(8,z)]+[0,y,0]; g.add(A,[list(range(8))],None,I['cleanwhite'],.5); g.add(A-[0,0,.35],[list(range(8))[::-1]],None,I['cleanwhite'],.4); [g.add([A[i]-[0,0,.35],A[(i+1)%8]-[0,0,.35],A[(i+1)%8],A[i]],[[0,1,2,3]],None,I['cleanwhite'],.5) for i in range(8)]
            for h in(.55,1.08): [rod(g,A[i]+[0,0,h],A[(i+1)%8]+[0,0,h],.045,'cleanwhite',4) for i in range(8) if s*A[i][1]>s*y-.1 or s*A[(i+1)%8][1]>s*y-.1]
            q=cut(*[v+.05 for v in leg(117)],.75); A=np.c_[q,np.full(8,117.)]+[0,y,0]; [rod(g,A[i]+[0,0,h],A[(i+1)%8]+[0,0,h],.04,'cleanwhite',4) for i in range(8) for h in(.6,1.15)]; [rod(g,A[i],A[i]+[0,0,1.15],.04,'cleanwhite',4) for i in range(8)]
            rod(g,(.8,y,117),(.8,y,119.4),.04,'zincsteel',4); lathe(g,[(.16,0),(.18,.3),(.10,.44)],8,I['postred'],c=(-.9,y,118.0)); rod(g,(-.9,y,117),(-.9,y,118.),.05,'zincsteel',4); [box(g,(x,y+s*1.2,118.05),(.5,.35,.4),0,I['sheetgrey'],.5) for x in(-1.5,1.5)]
            if fine:
                for z in(20.4,30.6,41.2,58.6,70.4,82.,92.6,104.,112.2): girt(g,y,z,.05,.008,'seamgrey',.4)
                for z,h in((14.8,1.7),(41.6,1.7),(79.6,1.8)):   # splice plates bolted over the joints
                    a,b=leg(z)
                    for k in range(5): [box(g,((k-2)*.86,y+t*(b+.012),z+h/2),(.76,.03,h),0,I['zincsteel'],.8) for t in(-1,1)]
                    for k in range(3): [box(g,(t*(a+.012),y+(k-1)*.80,z+h/2),(.03,.70,h),0,I['zincsteel'],.8) for t in(-1,1)]
                rod(g,(-.7,y-s*2.35,9.),(-.7,y-s*2.35,16.),.04,'zincsteel',4); rod(g,(-1.2,y-s*2.35,9.),(-1.2,y-s*2.35,16.),.04,'zincsteel',4); [rod(g,(-.7,y-s*2.35,z),(-1.2,y-s*2.35,z),.025,'zincsteel',3) for z in np.arange(9.2,16,.35)]
        th=np.linspace(np.pi,0,25); arc=lambda r,z,k=1:[(np.cos(a)*r,z+k*np.sin(a)*r) for a in th]
        for zb,zt,hollow in((85.8,111.2,True),(22.2,float(zc)-DEEP-1.35,False)):
            r=W-leg(zb)[1]+.02; r2_=W-leg(zt)[1]+.02; P=arc(r,zb)+([(np.cos(a)*r2_,zt-np.sin(a)*r2_) for a in th[::-1]] if hollow else [(r2_,zt),(-r2_,zt)]); n=len(th); L_=np.array(P[:n]); U_=np.array(P[n:][::-1]) if hollow else np.c_[np.interp(np.linspace(0,1,n),[0,1],[-r2_,r2_]),np.full(n,zt)]
            t=1.85
            for e in(-1,1): G_=np.array([[(e*t,a[0],a[1]),(e*t,b[0],b[1])] for a,b in zip(L_,U_)]); grid(g,G_,I['floodwhite'],uv=G_[...,1:],smooth=False,rnd=.62,flip=e<0)
            for q,k in((L_,1),(U_,0)): G_=np.array([[(-t,a[0],a[1]),(t,a[0],a[1])] for a in q]); grid(g,G_,I['floodwhite'],smooth=True,rnd=.6,flip=bool(k))
        for s in(-1,1): box(g,(0,s*5.,float(zc)-DEEP-1.0),(3.2,1.6,.9),0,I['cleanwhite'],.4)
        out.append(S)
    return out[0],out[1],[pt('jutap',0,-W-2.4,70.),pt('topgicho',14,-35.2,3.4)]
# ---------------------------------------------------------------- anchorages
def joints(g,Q,nu,nv,w,mat='seamgrey',skip=0):
    """dark joints on a flat four-cornered face Q (bottom left, bottom right, top right, top left): nu columns, nv courses"""
    Q=np.asarray(Q,float); n=np.cross(Q[1]-Q[0],Q[3]-Q[0]); n/=np.linalg.norm(n); at=lambda u,v:(Q[0]*(1-u)+Q[1]*u)*(1-v)+(Q[3]*(1-u)+Q[2]*u)*v+n*.02
    def line(a,b,k): d=b-a; d/=np.linalg.norm(d); o=np.cross(n,d)*w*k/2; g.add([a-o,b-o,b+o,a+o],[[0,1,2,3]],None,I[mat],.3)
    [line(at(0,v),at(1,v),1.) for v in np.linspace(0,1,nv+1)[1:-1]]; [line(at(u,0),at(u,1),.8) for u in np.linspace(0,1,nu+1)[1:-1]]
def bridgeanchor(side=1,at=456.,top=5.6):
    """anchorage: two concrete wedges clad in slabs, upright towards the main span and slanting on the land side, on one wide caisson, and the frame of columns on which the approach begins. side: 1 at the right end, -1 at the left"""
    out=[]; X=lambda v:(v-at)
    for fine in(0,1):
        S=H.Scene(); g=S.g('b'); caisson(S,g,X(412.),X(498.),38.,top,fine)
        front=lambda z:428.+(z-top)/(49-top)*6.; back=lambda z:484.-(z-top)/(49-top)*34.5
        for s in(-1,1):
            inn=lambda z:7.+(z-top)/(31-top)*2.4 if z<31 else 12.95
            for z0,z1,i0,i1 in((top,31.,7.,9.4),(31.,47.7,12.95,12.95)):
                V=[(front(z0),20.),(back(z0),20.),(back(z0),i0),(front(z0),i0)],[(front(z1),20.),(back(z1),20.),(back(z1),i1),(front(z1),i1)]; A=np.array([(X(x),-y,z0) for x,y in V[0]]); B=np.array([(X(x),-y,z1) for x,y in V[1]])
                if s>0: A,B=A*[1,-1,1],B*[1,-1,1]
                for i,(nu,w) in enumerate(((4,.07),(3,.17),(0,0),(2,.08))):
                    j=(i+1)%4; q=[A[i],A[j],B[j],B[i]]; q=q if s<0 else [A[j],A[i],B[i],B[j]]; L=np.linalg.norm(q[1]-q[0]); K=np.linalg.norm(q[3]-q[0]); g.add(q,[[0,1,2,3]],[[(0,0),(L,0),(L,K),(0,K)]],I['floodstone'],[.62,.4,.4,.55][i])
                    if nu: joints(g,q,nu if not(i==1 and z0>30) else 2,int(round((z1-z0)/(2.35 if i!=1 else 2.9))),w)
                if z1<40: C=B if s<0 else B[::-1]; g.add(C,[[0,1,2,3]],None,I['floodstone'],.5)
                else:   # cut corners round the flat top
                    C=np.array([(X(front(47.7)+1.),-s*19.2 if s>0 else 19.2,49.),(X(back(47.7)-.7),-s*19.2 if s>0 else 19.2,49.),(X(back(47.7)-.7),-s*13.5 if s>0 else 13.5,49.),(X(front(47.7)+1.),-s*13.5 if s>0 else 13.5,49.)]); C[:,1]=np.sign(B[:,1])*np.abs(C[:,1])
                    for i in range(4): j=(i+1)%4; q=[B[i],B[j],C[j],C[i]]; g.add(q if s<0 else [q[1],q[0],q[3],q[2]],[[0,1,2,3]],None,I['floodstone'],.6)
                    g.add(C if s<0 else C[::-1],[[0,1,2,3]],None,I['floodstone'],.7)
        # lower mass between the wedges and the shelf that takes the end of the main truss
        m=[(434.,top),(478.,top),(456.,27.),(437.,27.)]; plate(g,[(X(a),b) for a,b in m],0,19.6,'floodstone',.45); box(g,(X(434.6),0,30.2),(5.2,19.5,6.4),0,I['floodstone'],.4); [box(g,(X(433.),s*(W-.2),32.4),(2.4,1.6,1.3),0,I['cleanwhite'],.4) for s in(-1,1)]
        r=[(478.,top),(456.,27.)]; q=np.array([(X(478.),-9.8,top),(X(478.),9.8,top),(X(456.),9.8,27.),(X(456.),-9.8,27.)]); joints(g,q,3,8,.17)
        # frame of columns
        xc=X(PORTAL); zt=float(crest(PORTAL)); zb=zt-DEEP-.9
        for s in(-1,1): lathe(g,[(2.25,top),(2.25,zb-.4)],20 if fine else 12,I['floodstone'],c=(xc,s*(W-.1),0),cap=False,rnd=.55); lathe(g,[(2.6,top),(2.6,top+.5),(2.3,top+.9)],20 if fine else 12,I['concrete'],c=(xc,s*(W-.1),0),rnd=.5); box(g,(xc-1.6,s*W,(zb+zt+1.2)/2),(1.1,1.9,zt+1.2-zb),0,I['cleanwhite'],.35); box(g,(xc+.35,s*W,zb-.05),(1.5,1.5,.7),0,I['sheetgrey'],.4)
        a=np.linspace(np.pi,0,17); rr=2.6; L_=[(-9.9,zb-5.4)]+[(-9.9+rr*(1-np.cos(t)),zb-5.4+rr*np.sin(t)) for t in np.linspace(0,np.pi/2,8)]+[(9.9-rr*(1-np.cos(t)),zb-5.4+rr*np.sin(t)) for t in np.linspace(np.pi/2,0,8)]+[(9.9,zb-5.4)]
        P=np.array(L_+[(10.6,zb-.4),(-10.6,zb-.4)]); m=M(); extrude(m,P if area(P)>0 else P[::-1],3.4,I['floodstone'],rnd=.5); g.merge(m,frame((xc,0,0),(0,1,0),(-1,0,0),(0,0,1)))
        box(g,(xc,0,(top+15.6)/2),(4.2,20.,10.),0,I['floodstone'],.42); box(g,(xc,0,15.75),(4.6,20.,.3),0,I['concrete'],.6)
        for x,y in((X(490.),-24.),(X(490.),24.),(X(419.),-14.),(X(419.),14.)): mound(g,x,y,top,8.,9.,1.3)
        # the roads between the end of the main truss and the first post of the approach
        roads(S,g,X(FACE),X(PORTAL),fine,at,wide=False); lamps(S,X(FACE+16),X(PORTAL),at,fine); traffic(S,X(FACE),X(PORTAL),at,4,5); xs=np.linspace(X(FACE),X(PORTAL),7)
        for y in(-11.2,11.2): beam(g,xs,y,crest(xs+at)+ROAD-.05,.5,1.9,'cleanwhite',.4); beam(g,xs,y,crest(xs+at)-DEEP+1.2,.5,1.5,'cleanwhite',.4)
        for s in(-1,1): q=xs[2:]; strip(g,q,*sorted((s*10.45,s*12.95)),crest(q+at)+ROAD-.18,'cleanwhite'); beam(g,q,s*12.98,crest(q+at)+ROAD-.06,.12,.62,'cleanwhite'); [beam(g,q,s*12.95,crest(q+at)+ROAD+h,.07,.07,'cleanwhite') for h in(.92,.5)]
        cable(g,X(FACE),X(FACE+3.4),at,0); out.append(S)
    if side<0: out=[turned(S) for S in out]
    return out[0],out[1],[pt('jeongchak',side*X(454.),-20.3,24.)]
def turned(S):
    """the same piece for the other end of the bridge: half a turn"""
    R=T(rz=np.pi); O=H.Scene(); O.lib=S.lib
    for n,m in S.m.items(): O.g(n).merge(m,R)
    for n,X in S.inst.items(): O.inst[n]=[R@x for x in X]
    return O
# ---------------------------------------------------------------- piers of the approach and the viaduct
def bridgepier(at,top=4.9):
    """twin round columns on a narrow caisson under the deep end of the truss"""
    out=[]
    for fine in(0,1):
        S=H.Scene(); g=S.g('b'); caisson(S,g,-7.6,7.6,18.,top,fine); zb=float(crest(at)-DEEP-belly(at))-.55
        for s in(-1,1): lathe(g,[(2.4,top),(2.4,zb-1.1),(2.85,zb-.5),(2.85,zb-.25)],24 if fine else 14,I['floodstone'],c=(0,s*W,0),rnd=.55); box(g,(0,s*W,zb-.1),(2.2,1.7,.6),0,I['sheetgrey'],.4); [strip_ring(g,s*W,z) for z in np.arange(top+4,zb-1.5,4.)] if fine else None
        q=np.array([(-4.4,-15.6),(4.4,-15.6),(4.4,15.6),(-4.4,15.6)]); z=zb-1.
        for y0,y1 in((-15.6,-14.5),(14.5,15.6)): box(g,(0,(y0+y1)/2,z),(8.4,1.1,.12),0,I['zincsteel'],.4)
        for x in(-3.8,3.8): box(g,(x,0,z),(1.1,31.,.12),0,I['zincsteel'],.4); [rod(g,(x*1.12,-15.4,z+h),(x*1.12,15.4,z+h),.045,'zincsteel',4) for h in(.55,1.05)]
        out.append(S)
    return out[0],out[1],[]
def strip_ring(g,y,z): lathe(g,[(2.41,z),(2.41,z+.05)],24,I['seamgrey'],c=(0,y,0),cap=False,rnd=.3)
def bridgeviaduct(path,start,seed=3):
    """steel box viaduct that carries both roads on to the shore, one above the other on frames. path: centre line from the end of the truss; start: how far that is from the middle of the bridge"""
    from sights import run
    s,C,d,N=run(path,15.); S=H.Scene(); g=S.g('b'); z=crest(start)-.0161*s+ROAD; z=np.maximum(z,17.)
    for h,w,t in((0.,21.,.5),(-8.4,19.5,.5)):
        for a,b,dz,mat,f in((-w/2,w/2,0,'tarmac',1),(-w/2,w/2,-t,'cleanwhite',-1)): P=np.stack([C+N*b*f,C+N*a*f],1)+np.array([0,0,1.])*(z+h+dz)[:,None,None]; grid(g,P,I[mat],smooth=False,rnd=.5,flip=False)
        for e in(-1,1):
            for a,b,z0,z1 in((w/2+.15,w/2+.15,-.9,.95),(w/2-.2,w/2-.2,.95,-.0)): P=np.stack([C+N*e*a+np.c_[0*s,0*s,z+h+z0],C+N*e*a+np.c_[0*s,0*s,z+h+z1]],1); grid(g,P if e<0 else P[:,::-1],I['cleanwhite'],smooth=False,rnd=.55,flip=(z1<z0))
            P=np.stack([C+N*e*(w/2-.2)+np.c_[0*s,0*s,z+h+.95],C+N*e*(w/2+.15)+np.c_[0*s,0*s,z+h+.95]],1); grid(g,P if e<0 else P[:,::-1],I['cleanwhite'],smooth=False,rnd=.6)
        for y in(-5.,5.): P=[C+N*(y+a)+np.c_[0*s,0*s,z+h+b] for a,b in((-2.6,-.4),(-2.2,-2.7),(2.2,-2.7),(2.6,-.4))]; [grid(g,np.stack([P[i],P[i+1]],1),I['cleanwhite'],smooth=False,rnd=.45) for i in range(3)]
    for v in np.arange(30,s[-1]-5,60.):
        c=[np.interp(v,s,C[:,i]) for i in(0,1)]; i=int(np.argmin(np.abs(s-v))); F=frame((*c,0),d[i],N[i],(0,0,1)); zz=float(np.interp(v,s,z))
        for e in(-1,1): box(g,(0,e*11.6,(zz-3.4)/2),(2.6,2.2,zz-1.6+5),0,I['concrete'],.55,T=F)
        for h in(-2.9,-11.3): box(g,(0,0,zz+h-.7),(2.4,21.2,1.7),0,I['concrete'],.55,T=F)
        box(g,(0,0,1.),(9.,31.,7.),0,I['concrete'],.7,T=F)
    return S,None,[]
MAKE=dict(bridgespan=bridgespan,bridgetower=bridgetower,bridgeanchor=bridgeanchor,bridgepier=bridgepier,bridgeviaduct=bridgeviaduct)
