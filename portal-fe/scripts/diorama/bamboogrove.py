"""Bamboo grove by a river and the garden beside it: tall culms on both sides of a sand path, the low fence of crossed bamboo, dead leaves underfoot, rows of mounded chrysanthemums, poppies, stepping stones in a reedy stream, the sign arch of the path and the lookout tower that was a water intake.
Lines come from the map, looks and sizes from photographs with people in them.
x east, y north, z up, metres. Makers return (far, near, parts)."""
import numpy as np, hanok as H
from kit import *
from parts import I
from masonry import pt
from cheongnam import rod
from namisum import Way
unit=lambda v:np.asarray(v,float)/(np.linalg.norm(v)+1e-9)
# ------------------------------------------------------------------ bamboo
def leaves(m,R,c,d,s,mat='bambooleaf',lo=.2):
    """a card of narrow leaves on a thin twig that points along d"""
    d=unit(d); w=unit(np.cross(d,R.normal(size=3)))*s*.42; a,b=c-d*s*.12,c+d*s*.88; m.add([a-w,b-w,b+w,a+w],[[0,1,2,3]],[[(0,0),(1,0),(1,1),(0,1)]],I[mat],R.uniform(lo,1))
def culm(m,R,h,lean,bend,r0=.037,k=6,rings=9,low=.40,twigs=15,size=.66,at=(0,0),stem=True,tip=5,az=None):
    """one culm. It rises straight for two thirds of its height and bows towards +x under its leaves; the lower part is bare"""
    side=R.normal()*.35; f=lambda t:np.array([at[0]+h*lean*t+bend*t**4,at[1]+side*t**3,h*t-.10*bend*t**5]); t_=np.r_[-.012,np.linspace(.0,1,rings)[1:]**.9]; C=np.array([f(t) for t in t_]); rad=r0*(1-.28*t_)*(1-.90*np.clip(t_,0,1)**5)
    if stem: a=np.arange(k+1)/k*2*np.pi; grid(m,np.stack([C[:,:1]+np.cos(a)*rad[:,None],C[:,1:2]+np.sin(a)*rad[:,None],np.repeat(C[:,2:],k+1,1)],2),I['bambooculm'],np.stack([np.repeat((a*.05)[None],len(C),0),np.repeat(h*np.maximum(t_,0)[:,None],k+1,1)],2),smooth=True,rnd=R.random())
    for i in range(twigs):
        t=low+(.985-low)*((i+.5)/twigs)**.86; b=(i*2.399963+R.normal()*.5) if az is None else az+R.normal()*.9; o=np.array([np.cos(b),np.sin(b),0]); l=h*.082*(1.32-t)*R.uniform(.65,1.3); p=f(t); q=p+(o*.72+[0,0,.55])*l; e=q+(o*.75-[0,0,.10+.35*R.random()])*l*.8
        if stem and k>4:
            rod(m,p,q,.0085,'bambooculm',3)
            if t<.72: rod(m,q,e,.005,'bambooculm',3)   # too thin to see higher up
        for c,s in(((q*.4+p*.6),.62),(q,.9),((q+e)/2,1.),(e,.95)) if k>4 else((q,1.25),(e,1.35)): leaves(m,R,c+R.normal(size=3)*.08,o+R.normal(size=3)*.45-[0,0,.55],size*s*R.uniform(.8,1.25))
    p=f(1.)
    for _ in range(tip): d=np.array([1.,0,0])*.5+R.normal(size=3)*.5-[0,0,.7]; leaves(m,R,p-[R.uniform(0,.5),0,R.uniform(0,.7)]+R.normal(size=3)*.15,d,size*1.1)
def culms(S,lite=False):
    """the culms that stand one by one beside a path: n detailed for the first rows, l lighter behind them"""
    for v in range(8):
        R=np.random.default_rng(300+v); m=M(); h=(13.6,12.4,14.6,11.6,13.0,9.6,14.2,13.2)[v]; culm(m,R,h,(.030,.055,.085,.020,.115,.045,.19,.27)[v],(1.5,2.3,2.9,1.1,2.6,1.9,2.4,2.0)[v],(.040,.036,.045,.032,.040,.026,.046,.043)[v],low=(.40,.44,.48,.40,.50,.36,.56,.60)[v]); S.lib[f'bambn{v}']=('m',m)
    for v in range(3): R=np.random.default_rng(360+v); m=M(); culm(m,R,(12.6,11.2,13.4)[v],(.06,.12,.03)[v],(2.8,2.2,3.4)[v],.038,low=.20,twigs=22,size=.72); S.lib[f'bambs{v}']=('m',m)   # leafy from the knee up, where a grove meets the light
    for v in range(4):
        R=np.random.default_rng(320+v); m=M(); culm(m,R,(13.2,14.2,12.2,11.0)[v],(.03,.06,.015,.08)[v],(1.6,2.4,1.2,2.0)[v],(.040,.042,.036,.031)[v],3,5,.46,11,.82,tip=4); S.lib[f'bambl{v}']=('m',m)
def rimclumps(S):
    """the last rows of a grove, which lean out over the open side"""
    for v in range(3):
        R=np.random.default_rng(340+v); m=M()
        for i in range(7): a=i*2.4+v; q=1.3*((i+.5)/7)**.5; culm(m,R,R.uniform(10.,14.),R.uniform(.10,.28),R.uniform(2.,4.2),.045,3,4,.22,6,1.46,(np.cos(a)*q,np.sin(a)*q),tip=3)
        L=I['bambooleaf']; m.uv=[[(x+2.*(i%3>0),y) for x,y in t] if k==L else t for i,(t,k) in enumerate(zip(m.uv,m.mat))]; S.lib[f'bambo{v}']=('m',m)   # most cards carry a tuft of small blades
def _inside(ring,x,y):
    import cv2; q=np.asarray(ring,np.float32).reshape(-1,1,2); return np.array([cv2.pointPolygonTest(q,(float(a),float(b)),True) for a,b in zip(x,y)])
def _apart(q,x,y):
    a,b=q[:-1,:2],np.diff(q[:,:2],axis=0); p=np.c_[x,y][:,None]; t=np.clip(((p-a)*b).sum(2)/np.maximum((b*b).sum(1),1e-9),0,1); return np.linalg.norm(a+b*t[:,:,None]-p,axis=2).min(1)
def grove(ring,z,lanes=(),step=2.7,seed=3,h=1.,tall=(.88,1.12),thin=0.,litter=True):
    """the whole wood from outside. ring: its outline, z: [x, y, height] samples of the ground, lanes: [line, half width] left open, thin: share of the crowns left out well inside, where they overlap, litter: dead leaves over the floor"""
    from bamboohill import crowns
    S=H.Scene(); crowns(S,'bambooleaf',.26); rimclumps(S); R=np.random.default_rng(seed); q=np.asarray(ring,float); z=np.asarray(z,float); x0,y0=q.min(0); x1,y1=q.max(0); X,Y=np.meshgrid(np.arange(x0,x1,step),np.arange(y0,y1,step)); X=(X+R.uniform(-.42,.42,X.shape)*step).ravel(); Y=(Y+R.uniform(-.42,.42,Y.shape)*step).ravel(); d=_inside(q,X,Y); w=d>.9; X,Y,d=X[w],Y[w],d[w]
    for l,a in lanes: e=_apart(np.asarray(l,float),X,Y); w=e>a+1.1; X,Y,d=X[w],Y[w],np.minimum(d[w],e[w]-a)
    Z=heights(z,X,Y); wave=sum(a*np.sin(X*np.cos(t)/l*6.28+Y*np.sin(t)/l*6.28+p) for a,l,t,p in((.055,41.,.4,1.),(.06,23.,1.9,2.),(.05,13.,3.1,.5),(.04,9.,.9,4.)))   # the crowns rise and fall
    ox=_inside(q,X-1.,Y)-_inside(q,X+1.,Y); oy=_inside(q,X,Y-1.)-_inside(q,X,Y+1.); rim=_inside(q,X,Y)
    for x,y,c,e,w,a,b,k in zip(X,Y,Z,d,wave,ox,oy,rim):
        if thin and e>6 and k>6 and R.random()<thin: continue
        s=(R.uniform(*tall)+w)*h*(.92 if e<2 else 1.); hang=k<3.4 and R.random()<.8; S.put(('bambo' if hang else 'bambe' if e<3.4 else 'bambi')+str(R.integers(3)),[T((x,y,c-.1),rz=np.arctan2(b,a)+R.normal()*.35 if hang else R.uniform(0,6.28),s=(s,s,s))])
    if litter: duffsheet(S.g('b'),q,z)
    return S
def pathrow(line,side=1,half=2.1,rows=(.9,1.5,2.3),step=.62,seed=8,gaps=()):
    """the first rows of a grove along a road: culms close together that lean out over it under heavy crowns. line: middle of the road with heights, side: 1 the wood lies to the left of it"""
    def make(fine):
        S=H.Scene(); w=Way(line); R=np.random.default_rng(seed)
        rimclumps(S)
        for v in range(6 if fine else 0):
            r=np.random.default_rng(380+v); m=M(); culm(m,r,(12.4,11.2,13.2,10.4,12.8,11.8)[v],(.16,.24,.12,.30,.20,.08)[v],(2.4,2.9,2.0,3.1,2.6,1.8)[v],(.038,.034,.040,.031,.036,.037)[v],4,6,(.30,.26,.36,.22,.33,.28)[v],15,.98,tip=5); L=I['bambooleaf']; n=0; uv=[]
            for t,k in zip(m.uv,m.mat): n+=k==L; uv.append([(x+2.*(n%3>0),y) for x,y in t] if k==L else t)
            m.uv=uv; S.lib[f'bambr{v}']=('m',m)
        for j,o in enumerate(rows if fine else rows[1:2]):
            d=step*(1,1.15,1.35)[j] if fine else 2.7
            for u in np.arange(.3+j*.2,w.L,d):
                u=min(w.L,u+R.normal()*d*.25)
                if any(a<u<b for a,b in gaps): continue
                p=w.at(u,side*(half+o+R.normal()*.14)); e=w.at(u,0.)-p; k=R.uniform(.84,1.12); S.put(f'bambr{R.integers(6)}' if fine else f'bambo{R.integers(3)}',[T((p[0],p[1],p[2]-.08),rz=np.arctan2(e[1],e[0])+R.normal()*.42,s=(k,k,k))])
        for u in np.arange(.8,w.L,1.7) if fine else (): p=w.at(u,side*(half+4.+R.normal()*.3)); k=R.uniform(.8,1.); S.put(f'bambo{R.integers(3)}',[T((p[0],p[1],p[2]-.08),rz=R.uniform(0,6.28),s=(k,k,k))])   # closes the view into the wood
        return S
    return make(False),make(True),[]
def duffsheet(g,q,z,step=7.,up=.05):
    """dead leaves over the whole floor of the wood"""
    x0,y0=q.min(0)-step; x1,y1=q.max(0)+step; X,Y=np.meshgrid(np.arange(x0,x1+step,step),np.arange(y0,y1+step,step)); d=_inside(q,X.ravel(),Y.ravel()).reshape(X.shape); Z=heights(z,X.ravel(),Y.ravel()).reshape(X.shape)+up
    for i in range(len(X)-1):
        for j in range(len(X[0])-1):
            k=([i,i,i+1,i+1],[j,j+1,j+1,j])
            if d[k].max()>-1.: g.add(np.c_[X[k],Y[k],Z[k]],[[0,1,2,3]],[[(0.,float(np.clip(.55+v*.30,-.5,1.6))) for v in d[k]]],I['bamboolitter'],.5)
def duffbed(g,w,u0,u1,half,deep,lite,ring=None):
    """dead leaves from the fence inwards, and a few blown on to the path"""
    U=np.linspace(u0,u1,int((u1-u0)/(4. if lite else 1.5))+2); o=np.array([half+.12,half+.5,half+2.,(half+deep)/2,deep,deep+3.]); k=np.array([.55,1.3,1.6,1.6,1.6,.1]); h=np.array([.05,.085,.09,.09,.09,.0]); t=np.linspace(half,deep+3.,25)
    for s in(1,-1):
        P=np.zeros((len(U),6,3)); V=np.zeros((len(U),6,2))
        for i,u in enumerate(U):
            lim=1e9
            if ring is not None: c=np.array([w.at(u,s*a) for a in t]); d=_inside(ring,c[:,0],c[:,1]); lim=max(half+.7,t[d>0].max()) if (d>0).any() else half+.7
            for j in range(6): v=min(o[j],lim+.25*j); P[i,j]=w.at(u,s*v,h[j]); V[i,j]=(0,k[j] if o[j]<=lim else .25)
        grid(g,P,I['bamboolitter'],V,smooth=True,flip=s>0)
    if not lite: V=np.linspace(-half-.1,half+.1,7); P=np.array([[w.at(u,v,.056+.05*(1-(v/half)**2)) for v in V] for u in U]); grid(g,P,I['bamboolitter'],np.stack([np.zeros((len(U),7)),np.repeat((.16+.26*(np.abs(V)/half)**3)[None],len(U),0)],2),smooth=True,flip=True)
def nearfirst(S,eye,rings=()):
    """lists the plants from the opening view outwards: those in front are drawn first and hide the rest. rings: distances at which every kind of plant is split into meshes of its own, so that all that is near comes before all that is far"""
    if not eye: return S
    for k,v in list(S.inst.items()):
        q=np.concatenate(v); d=np.hypot(q[:,0,3]-eye[0],q[:,1,3]-eye[1]); o=np.argsort(d,kind='stable'); q,d=q[o],d[o]; S.inst.pop(k)
        for i,(a,b) in enumerate(zip((0,*rings),(*rings,np.inf))):
            w=(d>=a)&(d<b); n=f'{k}@{i}' if rings else k
            if w.any(): S.lib[n]=S.lib[k]; S.inst[n]=[q[w]]
    return S
def grove_(ring,z,lanes=(),step=2.7,seed=3,h=1.,name=None,eye=None,**kw): return nearfirst(grove(ring,z,lanes,step,seed,h,**kw),eye),None,([pt('bamboogrove',*name)] if name else [])
def fenceunit(m,R):
    """half a metre of the fence: two slanted poles that cross near the top, a pair of rails lying in the fork, a rail below, twine at the crossing"""
    for s in(-1,1): a,b=np.array([-.30*s,.018*s,-.03]),np.array([.15*s,.018*s,.66+R.uniform(-.03,.04)]); pole(m,a,b,.021,R)
    for y,z,r in((.034,.50,.022),(-.034,.515,.020)): pole(m,(-.32,y,z+R.normal()*.008),(.32,y,z+R.normal()*.008),r,R,cap=False)
    box(m,(0,0,.475),(.045,.095,.045),0,I['agedwood'])
def pole(m,a,b,r,R,k=5,cap=True,mat='bamboopole'):
    a,b=np.asarray(a,float),np.asarray(b,float); d=b-a; L=np.linalg.norm(d); d/=L; u=unit(np.cross(d,[0,1.,0] if abs(d[1])<.9 else [1.,0,0])); w=np.cross(d,u); t=np.arange(k+1)/k*2*np.pi; o=np.cos(t)[:,None]*u*r+np.sin(t)[:,None]*w*r; c=R.uniform(0,9); grid(m,np.stack([a+o,b+o]),I[mat],np.stack([np.c_[t*.05,np.full(k+1,c)],np.c_[t*.05,np.full(k+1,c+L)]]),smooth=True,rnd=R.random())
    if cap: m.add(b+o[:-1]*.98,[list(range(k))],None,I['bamboopole'],.95)
def fence(S,w,u0,u1,v,R,pitch=.64,gaps=()):
    for i in range(4):
        if f'bfence{i}' not in S.lib: m=M(); fenceunit(m,np.random.default_rng(60+i)); S.lib[f'bfence{i}']=('m',m)
    n=max(1,int(round((u1-u0)/pitch)))
    for i in range(n):
        u=u0+(i+.5)*(u1-u0)/n
        if any(a<u<b for a,b in gaps): continue
        a,b=w.at(u-.32,v),w.at(u+.32,v); d=b-a; l=np.linalg.norm(d[:2]); S.put(f'bfence{R.integers(4)}',[T(tuple((a+b)/2),rz=np.arctan2(d[1],d[0]),s=(max(l/.64,.2),1,R.uniform(.94,1.06)))])
def groundsheet(ring,z,mat='grovepath',cell=5.,up=.05):
    """trodden ground inside an outline, laid over the terrain"""
    from shapely.geometry import Polygon,Point,box as rect
    from shapely.ops import triangulate
    S=H.Scene(); g=S.g('b'); P=Polygon(ring); x0,y0,x1,y1=P.bounds; C=P.representative_point()
    for a in np.arange(x0,x1,cell):
        for b in np.arange(y0,y1,cell):
            q=P.intersection(rect(a,b,a+cell,b+cell))
            for p in getattr(q,'geoms',[q]):
                if p.area<.01 or p.geom_type!='Polygon': continue
                for t in ([p] if len(p.exterior.coords)==5 and p.area>cell*cell*.999 else [t for t in triangulate(p) if p.buffer(.01).contains(t.representative_point())]):
                    c=np.array(t.exterior.coords)[:-1]; c=c if (c[1]-c[0])[0]*(c[2]-c[1])[1]-(c[1]-c[0])[1]*(c[2]-c[1])[0]>0 else c[::-1]; rim=np.array([P.exterior.distance(Point(v)) for v in c]); g.add(np.c_[c,heights(z,c[:,0],c[:,1])+np.where(rim<.05,-.04,up)],[list(range(len(c)))],[[(float(v[0]),float(v[1])) for v in c*.2]],I[mat],.5)
    return S,None,[]
def fenceline(line,seed=9):
    """the same fence along the rim of the wood"""
    S=H.Scene(); w=Way(line); fence(S,w,0.,w.L,0.,np.random.default_rng(seed)); return S,None,[]
def walk(g,w,u0,u1,half,mat='grovepath',step=1.2,crown=.05,up=.05):
    """surface of a path, a little higher along its middle"""
    U=np.linspace(u0,u1,max(2,int((u1-u0)/step)+1)); V=np.linspace(-half,half,7); P=np.array([[w.at(u,v,up+crown*(1-(v/half)**2)-(.10 if abs(v)>half-1e-6 else 0)) for v in V] for u in U]); grid(g,P,I[mat],np.stack([np.repeat(U[:,None],7,1),np.repeat(V[None],len(U),0)],2),smooth=True,flip=True)
def lane(line,u0,u1,half=1.55,deep=12.,ring=None,lite=False,seed=5,ends=(0,0),avoid=()):
    """a stretch of the path through the grove between two lines of fence"""
    S=H.Scene(); g=S.g('b'); w=Way(line); R=np.random.default_rng(seed); walk(g,w,u0,u1,half+.25,step=3. if lite else 1.1); duffbed(g,w,u0,u1,half+.2,deep,lite,ring)
    if lite: from bamboohill import crowns; crowns(S,'bambooleaf',.26)
    else: culms(S); fence(S,w,u0,u1,half+.28,R); fence(S,w,u0,u1,-half-.28,R)
    st=2.6 if lite else .74; q=np.asarray(line,float); rows=np.arange(half+(1.9 if lite else .78),deep,st); P=[]
    for s in(1,-1):
        for v in rows:
            for u in np.arange(u0+st*.5,u1,st): P.append((u+R.uniform(-.46,.46)*st,s*(v+R.uniform(-.42,.42)*st),v))
    P=np.array(P); P=P[lite or R.random(len(P))<np.interp(P[:,2],[half,half+1.5,half+4.5,deep],[.80,.86,.68,.44])] if not lite else P; C=np.array([w.at(u,v) for u,v,_ in P]); d=_apart(q,C[:,0],C[:,1]); k=d>half+(1.5 if lite else .52)
    if ring is not None: k&=_inside(ring,C[:,0],C[:,1])>(.9 if lite else .3)
    for l,a in avoid: k&=_apart(np.asarray(l,float),C[:,0],C[:,1])>a
    rim=_inside(ring,C[:,0],C[:,1])[k] if ring is not None else np.full(k.sum(),99.); out=lambda c:np.array([_inside(ring,[c[0]-1,c[0]+1],[c[1],c[1]])@[1,-1],_inside(ring,[c[0],c[0]],[c[1]-1,c[1]+1])@[1,-1]])
    for (u,v,_),c,e,m_ in zip(P[k],C[k],d[k],rim):
        o=w.at(u,0)-c; a=np.arctan2(o[1],o[0]); v_=int(np.clip((.5+.5*np.sin(u*.55+_*9.+2*np.sin(u*.21)))*6.2+R.normal()*1.1,0,7)); a+=(R.normal()*.35 if v_>5 else R.choice((-1,1))*R.uniform(.7,1.9)) if e<half+5 else R.uniform(-3.14,3.14); s=R.uniform(.86,1.12)
        if lite: s*=R.uniform(.9,1.1); S.put(f'{"bambe" if e<half+2.6 else "bambi"}{R.integers(3)}',[T((c[0],c[1],c[2]-.1),rz=R.uniform(0,6.28),s=(s,s,s))])
        elif m_<3.2: n_=out(c); S.put(f'bambs{R.integers(3)}',[T((c[0],c[1],c[2]-.05),rz=np.arctan2(n_[1],n_[0])+R.normal()*.5,s=(s,s,s))])
        else: S.put(f'bambn{v_}' if e<half+2.1 else f'bambl{R.integers(4)}',[T((c[0],c[1],c[2]-.05),rz=a,s=(s,s,s))])
    return S
def lane_(line,u0,u1,half=1.55,deep=12.,ring=None,seed=5,ends=(0,0),avoid=(),label=True,eye=None):
    w=Way(line); c=w.at((u0+u1)/2,half+1.4); f=w.at((u0+u1)/2+6,0); e=w.at((u0+u1)/2-5,-half-.3); return lane(line,u0,u1,half,deep,ring,True,seed,ends,avoid),nearfirst(lane(line,u0,u1,half,deep,ring,False,seed,ends,avoid),eye,(14.,32.)),([pt('bambooculm',*c[:2],c[2]+4.2),pt('bamboolane',*f[:2],f[2]+.2),pt('bamboofence',*e[:2],e[2]+.6)] if label else [])
# ------------------------------------------------------------------ flowers
def mumlib(S,lite):
    """a metre of a mounded row of chrysanthemums: a dark leafy mound all but hidden by small flowers"""
    for c in 'y':
        for v in range(1 if lite else 3):
            R=np.random.default_rng(400+v+ord(c)); m=M(); n=14 if lite else 84
            a=np.linspace(0,np.pi,7); P=np.array([[(x,np.cos(t)*.50,.05+np.sin(t)**.8*.50) for t in a] for x in(-.56,0,.56)]); grid(m,P,I['duff'],smooth=True,rnd=.2)
            for i in range(n):
                t=R.uniform(.05,.95)*np.pi; x=R.uniform(-.56,.56); k=1+.07*np.sin(x*9+v*2)+R.normal()*.045; o=np.array([0,np.cos(t),np.sin(t)]); p=np.array([x,np.cos(t)*.56*k,.03+np.sin(t)**.8*.56*k]); d=unit(o+R.normal(size=3)*.35); u=unit(np.cross(d,(1.,.3,.2))); w=np.cross(d,u); s=(.34 if lite else .16)*R.uniform(.8,1.2); m.add([p-u*s-w*s,p+u*s-w*s,p+u*s+w*s,p-u*s+w*s],[[0,1,2,3]],[[(0,0),(1,0),(1,1),(0,1)]],I['mumbloom'],R.random())
                if i%2==0: p=p-o*.035; s*=1.25; m.add([p-u*s-w*s,p+u*s-w*s,p+u*s+w*s,p-u*s+w*s],[[0,1,2,3]],[[(4,0),(5,0),(5,1),(4,1)]],I['mumbloom'],R.random())
            S.lib[f'mum{c}{v}']=('m',m)
def mumbar():
    """two metres of a row for a field that is only seen from afar: a low mound under ten wide sprays of flowers"""
    R=np.random.default_rng(417); m=M(); grid(m,np.array([[(x,np.cos(t)*.50,.05+np.sin(t)**.8*.50) for t in np.linspace(0,np.pi,5)] for x in(-1.12,1.12)]),I['duff'],smooth=True,rnd=.2)
    for i in range(10):
        t=(.12+.76*((i*.618)%1))*np.pi; x=-1.+2.*(i+.5)/10+R.normal()*.05; k=1+R.normal()*.045; o=np.array([0,np.cos(t),np.sin(t)]); p=np.array([x,np.cos(t)*.56*k,.03+np.sin(t)**.8*.56*k]); d=unit(o+R.normal(size=3)*.25); u=unit(np.cross(d,(1.,.3,.2))); w=np.cross(d,u); s=.46*R.uniform(.9,1.15); m.add([p-u*s-w*s,p+u*s-w*s,p+u*s+w*s,p-u*s+w*s],[[0,1,2,3]],[[(0,0),(1,0),(1,1),(0,1)]],I['mumbloom'],R.random())
    return m
def mums(rows,lite=False,seed=4,bars=False):
    """rows: [colour, x0, y0, z0, x1, y1, z1]. bars: pieces of two metres in place of one"""
    S=H.Scene(); R=np.random.default_rng(seed)
    if bars:
        S.lib['mumbar']=('m',mumbar())
        for c,*q in rows:
            a,b=np.array(q[:3],float),np.array(q[3:],float); d=b-a; n=max(1,int(round(np.linalg.norm(d)/2.04))); t=np.arctan2(d[1],d[0])
            for i in range(n): k=R.uniform(.9,1.1); S.put('mumbar',[T(tuple(a+d*(i+.5)/n+[0,0,-.03]),rz=t+(np.pi if R.random()<.5 else 0),s=(np.linalg.norm(d)/2.04/n,k,k))])
        return S
    mumlib(S,lite)
    for c,*q in rows:
        a,b=np.array(q[:3],float),np.array(q[3:],float); d=b-a; L=np.linalg.norm(d); n=max(1,int(L/1.02)); t=np.arctan2(d[1],d[0])
        for i in range(n): p=a+d*(i+.5)/n; k=R.uniform(.86,1.14); S.put(f'mumy{0 if lite else R.integers(3)}',[T(tuple(p+[0,0,-.03]),rz=t+(np.pi if R.random()<.5 else 0)+R.normal()*.03,s=(1,k,k*R.uniform(.92,1.08)))])
        for e,o in((a,-1),(b,1)): S.put('mumy0',[T(tuple(e+d/L*o*.10+[0,0,-.05]),rz=t+np.pi/2,s=(.82,.72,.92))])   # the row ends in a round
    return S
def mums_(rows,seed=4,label=True,bars=False): q=np.array(rows[len(rows)//2][1:],float); c=(q[:3]+q[3:])/2; return mums(rows,True,seed,bars),mums(rows,False,seed),([pt('mumfield',c[0],c[1],c[2]+.7)] if label else [])
def heights(z,X,Y):
    """ground height at points from samples [x, y, height]"""
    from scipy.interpolate import griddata; z=np.asarray(z,float); a=griddata(z[:,:2],z[:,2],(X,Y),'linear'); b=griddata(z[:,:2],z[:,2],(X,Y),'nearest'); return np.where(np.isfinite(a),a,b)
def poppies(ring,z,pitch=1.06,lite=False,seed=6,wide=1.):
    """a meadow of poppies inside an outline. wide: how many times larger the flowers and leaves of the distant version are, for a wider pitch"""
    S=H.Scene(); R=np.random.default_rng(seed); q=np.asarray(ring,float); (x0,y0),(x1,y1)=q.min(0),q.max(0); X,Y=[a.ravel() for a in np.meshgrid(np.arange(x0,x1,pitch),np.arange(y0,y1,pitch))]; X=X+R.uniform(-.3,.3,len(X)); Y=Y+R.uniform(-.3,.3,len(Y)); w=_inside(q,X,Y)>.3; spots=np.c_[X[w],Y[w],heights(z,X[w],Y[w])]
    for v in range(2 if lite else 4):
        m=M(); r=np.random.default_rng(70+v)
        for i in range(4 if lite else 9): a=i*2.4+r.random(); b=np.append(r.uniform(-.55,.55,2)*wide,-.05); o=np.array([np.cos(a),np.sin(a),0]); k=np.array([-o[1],o[0],0])*(.30*wide if lite else .17); h=r.uniform(.30,.48); c=b+o*h*.55+[0,0,h]; m.add([b-k*2.2,b+k*2.2,c+k*2.2,c-k*2.2],[[0,1,2,3]],[[(4,0),(5,0),(5,1),(4,1)]],I['poppybloom'],r.random())
        for i in range(0 if lite else 12): a=r.random()*6.28; b=np.append(r.uniform(-.62,.62,2),-.04); h=r.uniform(.22,.46); o=np.array([np.cos(a),np.sin(a),0]); k=np.array([-o[1],o[0],0])*.012; c=b+o*h*.35+[0,0,h]; m.add([b-k,b+k,c+k*.5,c-k*.5],[[0,1,2,3]],[[(0,0),(.1,0),(.1,1),(0,1)]],I['culm'],r.uniform(.1,.9))
        for i in range(4 if lite else 10):
            b=np.append(r.uniform(-.6,.6,2)*wide,0); h=r.uniform(.46,.72); c=b+[*r.normal(size=2)*.05,h]
            if not lite: k=np.array([c[1]-b[1]+.01,b[0]-c[0],0]); k=k/np.linalg.norm(k)*.006; m.add([b-k,b+k,c+k,c-k],[[0,1,2,3]],[[(0,0),(.1,0),(.1,1),(0,1)]],I['culm'],.6)
            o=unit(np.array([0,0,1.])+r.normal(size=3)*.55); u=unit(np.cross(o,(1.,.2,0))); v_=np.cross(o,u); e=c+o*.02; q_=.11*wide if lite else r.uniform(.058,.082); m.add([e-u*q_-v_*q_,e+u*q_-v_*q_,e+u*q_+v_*q_,e-u*q_+v_*q_],[[0,1,2,3]],[[(0,0),(1,0),(1,1),(0,1)]],I['poppybloom'],r.uniform(.2,1.))
        S.lib[f'poppy{v}']=('m',m)
    for x,y,z in spots: S.put(f'poppy{R.integers(2 if lite else 4)}',[T((x,y,z),rz=R.uniform(0,6.28),s=R.uniform(.85,1.2))])
    return S
def poppies_(ring,z,pitch=1.06,seed=6,at=(0,0),wide=1.): return poppies(ring,z,pitch*wide,True,seed,wide),poppies(ring,z,pitch,False,seed),[pt('poppyfield',*at,float(heights(z,np.array([at[0]]),np.array([at[1]]))[0])+.6)]
# ------------------------------------------------------------------ stream
def steps(path,seed=8,gap=1.02,shore=()):
    """stepping stones: flat slabs a stride apart. shore: [x, y, height, heading] of slabs let into the ground before the first and after the last"""
    S=H.Scene(); g=S.g('b'); w=Way(path); R=np.random.default_rng(seed)
    for x,y,z,t in shore:
        a=np.sort(R.uniform(-.25,.25,9)+np.arange(9)/9*2*np.pi); e=np.c_[np.cos(a)*R.uniform(.62,.95),np.sin(a)*R.uniform(.55,.8)]*R.uniform(.82,1.08,(9,1)); W=T((x,y,z),rz=t+R.normal()*.3); P=np.stack([np.c_[e*1.02,np.full(9,-.2)],np.c_[e,np.full(9,.07)]]); P=np.concatenate([P,P[:,:1]],1); grid(g,P@W[:3,:3].T+W[:3,3],I['oldgranite'],smooth=False); g.add(np.c_[e,np.full(9,.07)]@W[:3,:3].T+W[:3,3],[list(range(9))],None,I['oldgranite'])
    for u in np.arange(.4,w.L,gap):
        p=w.at(u); q=w.at(u+.1)-p; t=np.arctan2(q[1],q[0]); l,b,h=R.uniform(.66,.80),R.uniform(1.0,1.35),R.uniform(.34,.44); a=np.arange(8)/8*2*np.pi+.39; e=np.c_[np.sign(np.cos(a))*np.abs(np.cos(a))**.35*l/2,np.sign(np.sin(a))*np.abs(np.sin(a))**.35*b/2]*R.uniform(.93,1.05,(8,1)); W=T(tuple(p),rz=t+R.normal()*.05)
        for k,(s0,z0,s1,z1) in enumerate(((1.04,-.3,1.02,h*.8),(1.02,h*.8,.94,h))): P=np.stack([np.c_[e*s0,np.full(8,z0)],np.c_[e*s1,np.full(8,z1)]]); P=np.concatenate([P,P[:,:1]],1); grid(g,P@W[:3,:3].T+W[:3,3],I['oldgranite'],smooth=False)
        g.add(np.c_[e*.94,np.full(8,h)]@W[:3,:3].T+W[:3,3],[list(range(8))],None,I['oldgranite'])
    return S,None,[pt('steppingstones',*w.at(w.L/2)[:2],w.at(w.L/2)[2]+.5)]
def bikeway(path,half=2.1,mat='asphalt'):
    """dark asphalt lane along the river"""
    S=H.Scene(); w=Way(path); walk(S.g('b'),w,0.,w.L,half,mat,3.,.03,.07); return S,None,[]
def riverpavilion(spec,deck=(6.4,7.2)):
    """open pavilion of dark timber at the end of the grove: a boarded floor round a stone core, two broad steps and a railed deck in front"""
    import landmarks as LM, moor
    F,N,P=LM.hall(spec); w,d,b=spec['w'],spec['d'],spec['base']; dark={I['pine']:I['agedwood'],I['pinedk'] if 'pinedk' in I else -1:I['agedwood']}
    for S in(F,N):
        for k in [*S.m.values(),*[l[1] for l in S.lib.values() if l[0]=='m']]: k.mat=[dark.get(a,a) for a in k.mat]
        g=S.g('b'); r=np.random.default_rng(4); x,y=w/2+.85,d/2+.85; q=np.array([(-x,-y),(x,-y),(x,y),(-x,y)])
        box(g,(0,0,b+.015),(2*x-.02,2*y-.02,.05),0,I['agedwood'],.5); moor.planks(g,q,lambda a,c:np.full(np.shape(a),b+.05),0.,'deckwood',.18,2.8,r); moor.skirt(g,q,lambda a,c:b+.05,.24,'agedwood')
        for i,u in enumerate((.56,.28)): box(g,(0,-y-.24-.42*i,b*u),(4.6,.46,.10),0,I['agedwood'],.3+.3*i); box(g,(0,-y-.04-.42*i,b*u*.5),(4.5,.05,b*u),0,I['bogwood'],.4)
        X,Y=deck; o=np.array([(-X,-y-Y),(X,-y-Y),(X,-y+.1),(-X,-y+.1)]); moor.planks(g,o,lambda a,c:np.full(np.shape(a),.16),90.,'agedwood',.15,3.6,r); moor.skirt(g,o,lambda a,c:.16,.4,'agedwood')
        moor.rails(S,g,[[(X,-y+.1,.16),(X,-y-Y,.16),(1.6,-y-Y,.16)],[(-1.6,-y-Y,.16),(-X,-y-Y,.16),(-X,-y+.1,.16)]],h=1.15,every=1.8,bars=(1.02,.70,.38),name='rpost')
    return F,N,P
# ------------------------------------------------------------------ signs, tower
def hangul(g,c,x,z,e,y,mat,t=.036):
    """one raised Korean letter e high; letters that end in a letter the shared table leaves out are put together here"""
    from prison import syllable, JAMO
    P=[(x0+(x1-x0)*p,z0+(z1-z0)*q,x0+(x1-x0)*r,z0+(z1-z0)*t_) for k,(x0,z0,x1,z1) in(('ㅅ',(.12,.70,.88,1)),('ㅜ',(0,.38,1,.68)),('ㅍ',(.12,0,.88,.32))) for p,q,r,t_ in JAMO[k]] if c=='숲' else syllable(c)
    for s in P: p,q=(np.array(s).reshape(2,2)-.5)*e+[x,z]; L=np.linalg.norm(q-p); u=(q-p)/L; box(g,(0,0,0),(L+t*.8,.05,t),0,I[mat],.5,T=frame(((p+q)[0]/2,y,(p+q)[1]/2),(u[0],0,u[1]),(0,1,0),(-u[1],0,u[0])))
def signarch(text='십리대숲 은하수길',w=4.5,h=3.05):
    """thin green frame over the mouth of the path with white letters along its top, a round map sign and two boards"""
    S=H.Scene(); g=S.g('b')
    for s in(-1,1): box(g,(s*w/2,0,h/2),(.11,.11,h),0,I['postgreen']); box(g,(s*w/2,0,.02),(.3,.3,.05),0,I['metal'])
    X=np.linspace(-w/2,w/2,13); top=lambda x:h+.16*(1-(2*x/w)**2)
    for a,b in zip(X[:-1],X[1:]): rod(g,(a,0,top(a)),(b,0,top(b)),.032,'postgreen',5)
    k=text.replace(' ',' '); n=len(k); [hangul(g,c,(j-(n-1)/2)*.315,top((j-(n-1)/2)*.315)+.20,.29,-.03,'cleanwhite') for j,c in enumerate(k) if c!=' ']
    c=(-w/2-1.5,-.35); a=np.linspace(0,2*np.pi,25); ring_=np.stack([np.c_[c[0]+np.cos(a)*r,np.full(25,c[1]+y),1.12+np.sin(a)*r] for r,y in((.93,-.07),(1.02,-.07),(1.02,.07),(.93,.07),(.93,-.07))]); grid(g,ring_,I['zincsteel'],smooth=False)
    b=np.linspace(0,2*np.pi,24,endpoint=False); extrude(g,np.c_[np.cos(b)*.80,np.sin(b)*.80],.05,I['sunsetpaint'],T=T((c[0],c[1],1.12))); box(g,(c[0],c[1],.06),(1.1,.5,.16),0,I['stone']); box(g,(c[0]-.1,c[1]-.032,1.22),(1.0,.012,.34),0,I['cleanwhite']); box(g,(c[0]+.1,c[1]-.032,.80),(.8,.012,.18),0,I['cleanwhite'])
    for x,y,bw,bh,z,m_ in((-w/2+.95,.45,.72,1.0,1.55,'postgreen'),(w/2+.9,.35,.82,.52,1.25,'cleanwhite')): box(g,(x,y,z/2),(.07,.07,z),0,I['metal']); box(g,(x,y-.05,z),(bw,.04,bh),0,I[m_]); box(g,(x,y-.073,z-.04),(bw*.84,.01,bh*.66),0,I['cleanwhite' if m_=='postgreen' else 'jadepaint'])
    return S,None,[pt('signarch',0,-.1,h+.2)]
def band(g,a,z0,b,z1,mat,flip=False):
    """wall between two outlines of the same number of points"""
    P=np.stack([np.c_[a,np.full(len(a),z0)],np.c_[b,np.full(len(b),z1)]]); grid(g,np.concatenate([P,P[:,:1]],1),I[mat],smooth=False,flip=flip)
def slab(g,q,z0,z1,mat,top=None):
    band(g,q,z0,q,z1,mat); n=len(q); g.add(np.c_[q,np.full(n,z1)],[list(range(n))],None,I[top or mat],.5); g.add(np.c_[q,np.full(n,z0)],[list(range(n))[::-1]],None,I[mat],.5)
def shape(x0,x1,d,n=18):
    """outline that is flat on the land side and round towards the river"""
    t=np.linspace(-np.pi/2,np.pi/2,n); k=x1-max(0.,x1-d*.9); c=np.c_[x1-k+k*np.cos(t)**.62,np.sign(np.sin(t))*np.abs(np.sin(t))**.72*d]; return np.r_[[(x0,-d)],c,[(x0,d)]]
def intaketower():
    """lookout made from a water intake: a white pier in the river, floors that lean outwards, a green glass gallery, an open deck under a blue disc and a tall slanted wall on the land side, with a footbridge to the bank. z=0 is the water"""
    S=H.Scene(); g=S.g('b'); W,Gl='cleanwhite','greenglass'
    slab(g,shape(-3.4,3.5,3.0),-3.,6.5,W); slab(g,shape(-7.2,6.1,5.6),6.5,8.2,W,'plazastone'); rail=lambda q,z,h,m_=Gl:band(g,q*.985,z,q*.985,z+h,m_)
    slab(g,shape(-5.,4.7,4.2),8.2,10.5,Gl); rail(shape(-4.9,5.9,5.3),8.2,1.05); a=shape(-5.,5.2,4.7); b=shape(-5.2,5.75,5.1); c=shape(-5.3,6.0,5.3); d=shape(-5.7,7.0,6.1)
    for t in np.arange(-3.6,4.4,1.6): box(g,(t,-4.32,9.35),(.16,.16,2.3),0,I[W])
    slab(g,a,10.5,12.3,W); band(g,a*.985,12.3,b*.975,13.4,Gl); slab(g,b,13.4,15.0,W)
    for t in np.linspace(-4.4,3.,7): box(g,(t,-4.78,12.85),(.5,.14,1.1),0,I[W])
    band(g,c,15.0,d,18.3,Gl); slab(g,d*1.01,18.3,18.55,W,'plazastone'); band(g,d,18.55,d*1.01,19.65,Gl)
    for i in range(1,len(c)-1,2): rod(g,(*c[i]*1.004,15.),(*d[i]*1.004,18.3),.055,W,4)
    for i in range(1,len(d)-1,3): box(g,(*d[i]*.80,20.1),(.34,.34,3.2),0,I[W])
    slab(g,shape(-4.6,2.4,3.2),18.55,21.4,W); r=shape(-5.6,7.2,6.2); slab(g,r,21.7,22.05,'skypaint'); slab(g,r*.93,21.45,21.7,W)
    q=np.array([(-7.5,6.5),(-4.9,6.5),(-4.7,15.),(-5.2,20.),(-2.2,22.7),(-7.1,24.1)]); extrude(g,q,9.6,I[W]); extrude(g,np.array([(-7.2,24.15),(-2.1,22.72),(-2.1,22.95),(-7.2,24.4)]),9.8,I['honeypanel'])
    for z in(10.2,13.2,16.3,19.): extrude(g,np.array([(-6.9,z),(-6.3,z),(-6.3,z+.6),(-6.9,z+.6)]),9.66,I['iron'])
    box(g,(-13.3,0,7.35),(12.4,3.2,1.5),0,I[W]); [box(g,(-13.3,s*1.55,8.65),(12.4,.14,1.1),0,I[W]) for s in(-1,1)]
    for x in(-13.0,-18.4): [box(g,(x+s*1.05,t*1.2,3.1),(.42,.42,7.2),0,I[W]) for s in(-1,1) for t in(-1,1)]; [box(g,(x,t*1.2,z),(2.5,.36,.40),0,I[W]) for t in(-1,1) for z in(1.0,4.0)]
    for x in np.arange(-17.,-8.,2.7): [box(g,(x,s*1.4,10.1),(.16,.16,2.9),0,I[W]) for s in(-1,1)]
    [box(g,(-12.9,s*1.4,11.1),(11.,.12,.16),0,I['metal']) for s in(-1,1)]
    return S,None,[pt('lookout',0,-6.,17.)]
MAKE=dict(pathrow=pathrow,bamboogrove=grove_,bamboolane=lane_,mumfield=mums_,poppyfield=poppies_,streamstones=steps,bikeway=bikeway,fenceline=fenceline,groundsheet=groundsheet,riverpavilion=riverpavilion,signarch=signarch,intaketower=intaketower)
