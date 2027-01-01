"""A wooded island with a lighthouse on top, joined to the harbour by a breakwater (Odongdo, Yeosu): the lighthouse and its yard, the warships on the square, the long hall by the quay, the causeway and the footbridge beside it.
Same axes as works.py: front = -Y, x right, z up, metres. Makers return (far, near, parts)."""
import numpy as np, hanok as H
from kit import *
from parts import I
from works import pt
from sights import rod
from steam import tube
def both(f):
    """the model seen from afar and the one seen close by"""
    out=[]
    for fine in(False,True): S=H.Scene(); f(S,S.g('b'),fine); out.append(S)
    return out
def ringwall(g,prof,mat,n=8,ph=0.,rnd=.5,c=(0,0),uv=1.):
    """walls of an n-sided tower. prof: radius of the corners and height, going up"""
    a=ph+np.arange(n)*2*np.pi/n; R=[np.c_[c[0]+r*np.sin(a),c[1]-r*np.cos(a),np.full(n,z)] for r,z in prof]
    for (r0,z0),(r1,z1),A,B in zip(prof,prof[1:],R,R[1:]):
        w=2*max(r0,r1)*np.sin(np.pi/n); d=np.hypot(z1-z0,r1-r0); g.add(np.r_[A,B],[[i,(i+1)%n,n+(i+1)%n,n+i] for i in range(n)],[[(i*w*uv,z0*uv),((i+1)*w*uv,z0*uv),((i+1)*w*uv,(z0+d)*uv),(i*w*uv,(z0+d)*uv)] for i in range(n)],I[mat],rnd)
def side(ph,k,r0,z0,r1,z1,n=8):
    """frame of a leaning side of the tower: x along it, y into it, z up it, origin at the middle of its foot"""
    a=ph+(k+.5)*2*np.pi/n; c=np.cos(np.pi/n); tilt=np.arctan2((r0-r1)*c,z1-z0); return T((r0*c*np.sin(a),-r0*c*np.cos(a),z0),rz=a)@T(rx=-tilt)
PH=np.radians(-7.5)
def octolight():
    """white eight-sided lighthouse, 27 m: a skirted foot, a tapering shaft with blue window frames, an eight-sided lookout on ribs, and a round drum with the lantern under a dome. The lift stands behind it, tied to the shaft by landings"""
    def make(S,g,fine):
        n=8; L='wallwhite'; lit='cleanwhite'
        ringwall(g,[(4.05,-.6),(4.05,.10)],'edgewhite',ph=PH); ringwall(g,[(4.05,.10),(3.55,.101)],'edgewhite',ph=PH); ringwall(g,[(3.92,.10),(3.92,.42),(3.5,.421)],'postdark',ph=PH)   # the dark bench round the foot
        ringwall(g,[(3.57,.35),(2.80,3.50),(2.70,3.62),(2.70,3.68)],L,ph=PH); ringwall(g,[(2.70,3.66),(2.39,9.9),(2.06,14.9)],L,ph=PH)
        ringwall(g,[(2.06,14.75),(4.42,15.24)],'soffitpat' if False else 'wallpale',ph=PH,rnd=.35); ringwall(g,[(4.42,15.24),(4.50,15.24),(4.50,15.38),(4.68,15.42),(4.78,15.62),(4.78,16.02),(4.40,16.16),(4.31,16.26)],'wallpale',ph=PH,rnd=.45)
        for k in range(n):   # ribs that carry the lookout
            a=PH+k*np.pi/4; d=np.array([np.sin(a),-np.cos(a)]); W=T((0,0,0),rz=a); p=[(1.9,14.0),(4.3,15.02),(4.3,15.26),(1.9,14.95)]; u=.13
            V=[(x*u,-r,z) for x in(-1,1) for r,z in p]; V=np.c_[np.array(V),np.ones(8)]@W.T; g.add(V[:,:3],[[0,1,2,3],[7,6,5,4],[0,4,5,1],[3,2,6,7]],None,I['wallpale'],.4)
        ringwall(g,[(4.20,16.1),(4.30,17.72)],'aquaglass',ph=PH,rnd=.42)
        for k in range(n):
            W=side(PH,k,4.31,16.26,4.42,17.72); w=2*4.31*np.sin(np.pi/8); q=lambda x,z,sx,sz,m='cleanwhite',y=-.01,t=.07:box(g,(x,y,z),(sx,t,sz),0,I[m],.5,T=W); H_=1.46
            [q(e*(w/2-.05),H_/2,.11,H_) for e in(-1,1)]; q(0,.03,w,.07); q(0,H_-.03,w,.07); q(0,H_*.66,w,.05); q(0,H_*.33,.05,H_*.66)
            for e in(-.25,.25): q(e*w*.98,H_*.83,.045,H_*.33)
            q(-.01,H_*.83,.045,H_*.33)
            if fine: [q(x*w,H_*.83,.26*w*.86,.05,'cleanwhite',-.05) for x in(-.125,.125)]; q(-.125*w,H_*.82,.20*w,.26*H_,'dark',-.03,.04)
        ringwall(g,[(4.45,17.66),(4.60,17.72),(4.60,17.98),(4.48,18.08),(1.7,18.16)],'wallpale',ph=PH,rnd=.5)
        lathe(g,[(1.95,18.0),(1.86,21.18),(1.98,21.22),(1.98,21.36),(1.40,21.38)],28,I[L],smooth=False,rnd=.5)
        lathe(g,[(1.38,21.3),(1.38,23.25)],24,I['aquaglass'],smooth=True,cap=False,rnd=.5)
        for a in np.arange(12)*np.pi/6+.1: rod(g,(1.41*np.sin(a),-1.41*np.cos(a),21.3),(1.41*np.sin(a),-1.41*np.cos(a),23.3),.035,'cleanwhite',4)
        lathe(g,[(1.50,23.2),(1.56,23.26),(1.56,23.40),(1.48,23.46),(1.40,23.78),(1.18,24.18),(.84,24.50),(.44,24.70),(.34,24.72),(.36,24.86),(.28,25.06),(.10,25.18),(.0,25.2)],28,I[L],smooth=True,rnd=.55)
        lathe(g,[(.05,25.1),(.05,26.55),(.13,26.6),(.13,26.78),(.0,26.84)],8,I['steel']); rod(g,(0,0,26.8),(0,0,27.15),.014,'steel',4)
        lathe(g,[(.35,21.5),(.52,22.0),(.52,22.7),(.32,23.0)],14,I['glass'])
        t=np.linspace(0,2*np.pi,33); [tube(g,np.c_[2.02*np.sin(t),-2.02*np.cos(t),np.full(33,z)],.022,'postdark',5) for z in(22.32,21.86)]; [rod(g,(2.02*np.sin(a),-2.02*np.cos(a),21.3),(2.02*np.sin(a),-2.02*np.cos(a),22.32),.018,'postdark',4) for a in t[:-1:2]]
        a=.62; W=T(rz=a); ld=lambda y0,z0,y1,z1,k_:([rod(g,(W@[e*.2,-y0,z0,1])[:3],(W@[e*.2,-y1,z1,1])[:3],.022,'cleanwhite',4) for e in(-1,1)],[rod(g,(W@[-.2,-(y0+(y1-y0)*f),z0+(z1-z0)*f,1])[:3],(W@[.2,-(y0+(y1-y0)*f),z0+(z1-z0)*f,1])[:3],.014,'cleanwhite',4) for f in np.linspace(0,1,k_)])
        ld(2.02,18.1,2.02,22.5,16 if fine else 8); ld(1.62,21.4,1.62,24.2,10 if fine else 5)
        for a,h_ in((-1.05,1.5),(-.72,1.9),(1.0,1.2),(2.4,1.5),(3.6,1.6)):   # aerials on the edge of the roof
            p=np.array([3.3*np.sin(a),-3.3*np.cos(a),18.1]); d=np.array([.28*np.sin(a),-.28*np.cos(a),h_]); beam(S,p,p+d,.20,.24,'steel'); [rod(g,p+d*(.6+.12*k),p+d*(.6+.12*k)+[.45*np.cos(a),.45*np.sin(a),.05],.02,'steel',4) for k in(0,1,2)] if fine else None
        for z in(5.4,8.0,10.6,13.2):   # blue frames with a small crown on the side away from the yard
            f=(z-3.66)/(14.9-3.66); W=side(PH,-2,2.70,3.66,2.06,14.9); y=(z-3.66); q=lambda c,s,m_='skypaint',r_=.3:box(g,c,s,0,I[m_],r_,T=W); q((0,.05,y),(.62,.06,1.05),'dark'); [q((e*.40,-.06,y),(.17,.26,1.32),'tubeblue') for e in(-1,1)]; q((0,-.06,y-.62),(.97,.26,.17),'tubeblue'); q((0,-.06,y+.62),(1.12,.28,.17),'tubeblue'); q((0,-.06,y+.80),(.26,.28,.28),'tubeblue')
        LW=T((-2.7,3.3,0),rz=.10)   # the lift, with flared eaves, and the landings to the shaft
        q=lambda c,s,m_=L,r_=.45:box(g,c,s,0,I[m_],r_,T=LW); q((0,0,7.3),(2.0,2.2,15.2)); q((0,0,15.0),(2.2,2.4,.3),'wallpale')
        for z in(4.3,7.0,9.7,12.4): q((-1.18,0,z),(.5,2.3,.10),'wallpale'); q((1.45,-.7,z),(1.3,.22,.26),'postgrey'); q((1.45,.5,z),(1.3,.22,.26),'postgrey'); q((1.5,-.1,z-.02),(1.2,1.3,.14),'postgrey')
        q((1.65,-.75,7.4),(.26,.26,14.6),'postgrey'); q((1.65,.55,7.4),(.26,.26,14.6),'postgrey'); [q((-.55,-1.12,z),(.26,.05,.34),'concrete') for z in(5.6,8.4,11.2,13.6)]
        q=lambda c,s,m_=L,r_=.5:box(g,c,s,0,I[m_],r_)   # the way in at the left of the foot
        q((-3.72,-1.15,3.12),(2.2,2.7,.36)); q((-2.95,-2.38,1.5),(.68,.24,3.1)); q((-4.50,-2.38,1.5),(.62,.24,3.1)); q((-3.70,-2.38,.55),(1.0,.24,1.2)); q((-3.7,-2.34,2.85),(1.0,.24,.5)); q((-3.72,-.9,1.4),(1.7,2.0,2.8),'dark'); [q((-3.70+e*.52,-2.44,1.9),(.07,.22,1.5),'tubeblue') for e in(-1,1)]
        [q((-4.84,-1.15+e*1.22,1.5),(.16,.20,3.2),'tubeblue') for e in(-1,1)]; q((-4.84,-1.15,3.15),(.16,2.64,.34),'tubeblue')
    F,N=both(make); return F,N,[pt('odlantern',0,-1.5,22.4),pt('oddeck',0,-4.7,17.0),pt('odlift',-3.9,3.0,10.)]
def beam(S,a,b,w,h,mat):
    """straight bar of a rectangular section between two points"""
    a,b=np.array(a,float),np.array(b,float); d=b-a; l=np.linalg.norm(d); d/=l; u=np.cross([0,0,1.],d); u=np.array([1.,0,0]) if np.linalg.norm(u)<1e-6 else u/np.linalg.norm(u); v=np.cross(d,u); M_=np.eye(4); M_[:3,0]=u; M_[:3,1]=v; M_[:3,2]=d; M_[:3,3]=(a+b)/2; box(S.g('b'),(0,0,0),(w,h,l),0,I[mat],.5,T=M_)
def hornrow(n=4,step=4.3,l=8.4,h=4.3):
    """row of white horns that rise out of the edge of the yard and bend over it, each a tapering fin on a tube. x along the row, the tips lean to +y"""
    def make(S,g,fine):
        for k in range(n):
            x=(k-(n-1)/2)*step; t=np.linspace(0,1,22 if fine else 10); y=-l*.5+l*t; z=h*(1-(1-t)**1.9)+.15; w=1.25*(1-t)**.8+.10; C=np.c_[np.full(len(t),x),y,z]; d=np.gradient(C,axis=0); d/=np.linalg.norm(d,axis=1)[:,None]; nn=np.cross([1.,0,0],d)
            tube(g,C,.085,'cleanwhite',7); A,B=C-nn*.02,C-nn*w[:,None]*.9; s=np.array([.05,0,0])
            for e in(-1,1): P=np.stack([A+e*s,B+e*s*.5]); grid(g,P,I['cleanwhite'],smooth=True,rnd=.5,flip=e<0)
            tube(g,B,.05,'cleanwhite',5); box(g,(x,-l*.5-.1,.25),(.5,.9,.9),0,I['concrete'],.45); e_=C[-1]; box(g,(e_[0],e_[1]-.25,e_[2]+.12),(.12,.6,.10),0,I['steel'],.5) if fine else None
    F,N=both(make); return F,N,[pt('odhorns',0,0,h)]
def snail(l=2.3):
    """big red snail to sit on"""
    def make(S,g,fine):
        k=l/2.3; m=M(); a=np.linspace(0,2*np.pi,25 if fine else 13); C=np.array([(-1.15,0,.12,.05),(-1.0,0,.18,.16),(-.5,0,.26,.26),(.1,0,.30,.30),(.55,0,.42,.30),(.72,0,.80,.25),(.80,0,1.12,.23),(.86,0,1.32,.20),(.90,0,1.42,.02)])*k; P=C[:,:3]; d=np.gradient(P,axis=0); d/=np.linalg.norm(d,axis=1)[:,None]; u=np.cross([0,1.,0],d); R=np.array([[c+np.array([0,1.,0])*np.cos(t)*r*1.05+v*np.sin(t)*r for t in a] for c,r,v in zip(P,C[:,3],u)]); grid(g,R,I['postred'],smooth=True,rnd=.5)
        t=np.linspace(0,np.pi*4.6,70 if fine else 30); r=.74*k*np.exp(-t/9.5)
        for e in(-1,1): Q=np.c_[-.28*k+r*np.cos(t+2.2),e*(.16*k+.30*k*(1-r/(.74*k))),.86*k+r*np.sin(t+2.2)*e*e]; tube(g,Q,.0+.10*k,'postred',6)
        b=np.linspace(0,2*np.pi,23); th=np.linspace(-np.pi/2,np.pi/2,9); G=np.array([[(-.28*k+.78*k*np.cos(v)*np.cos(p),.40*k*np.sin(v),.86*k+.78*k*np.cos(v)*np.sin(p)) for p in b] for v in th]); grid(g,G,I['postred'],smooth=True,rnd=.42,flip=True)
        for e in(-1,1): rod(g,(.86*k,e*.10*k,1.34*k),(.92*k,e*.17*k,1.86*k),.045*k,'postred',6); lathe(g,[(.0,-.13*k),(.10*k,-.06*k),(.12*k,.02*k),(.08*k,.10*k),(.0,.13*k)],10,I['postred'],c=(.93*k,e*.18*k,1.92*k))
    F,N=both(make); return F,N,[]
def compass(r=3.3):
    """round of pale and dark stone let into the paving, with the points of the compass"""
    S=H.Scene(); g=S.g('b')
    def fan(R0,R1,z,mat,rnd,a0=0,a1=2*np.pi,n=40): a=np.linspace(a0,a1,n+1); P=np.array([[(q*np.cos(t),q*np.sin(t),z) for t in a] for q in(R0,R1)]); grid(g,P,I[mat],smooth=False,rnd=rnd,flip=True,uv=P[...,:2])
    fan(r*.80,r,.03,'darkgranite',.4); fan(.01,r*.80,.03,'palegranite' if 'palegranite' in I else 'granite',.6)
    for k in range(8):
        a=k*np.pi/4; l=r*(.74 if k%2==0 else .5); w=r*(.13 if k%2==0 else .09); d=np.array([np.cos(a),np.sin(a)]); n=np.array([-d[1],d[0]])
        for e,mt in((1,'darkgranite'),(-1,'redpave' if k%2==0 else 'greypaver')): V=[(0,0,.045),(*(d*l),.045),(*(d*w*1.2+n*w*e),.045)]; g.add(V,[[0,1,2] if e<0 else [0,2,1]],None,I[mt],.5)
    return S,None,[]
# ---------------------------------------------------------------- the square
def patches(layers,z=.06):
    """coloured paving on level ground. layers: [outline, material, or nothing where the lawn shows]; a later outline is cut out of the earlier ones"""
    from shapely.geometry import Polygon; from shapely.ops import unary_union
    S=H.Scene(); g=S.g('b'); Q=[Polygon(q).buffer(0) for q,_ in layers]
    for i,(q,(_,mat)) in enumerate(zip(Q,layers)):
        if not mat: continue
        q=q.difference(unary_union(Q[i+1:])) if Q[i+1:] else q
        for p in getattr(q,'geoms',[q]):
            if p.geom_type!='Polygon' or p.area<.05: continue
            o=np.round(np.array(p.centroid.coords[0])); rings=[np.array(r.coords)[:-1] for r in(p.exterior,*p.interiors)]; f,V=tri(rings[0],rings[1:]); up=lambda k:k if np.cross(V[k[1]]-V[k[0]],V[k[2]]-V[k[0]])>0 else k[::-1]; F=[[int(a) for a in up(k)] for k in f]; g.add(np.c_[V,np.full(len(V),z)],F,[V[k]-o for k in F],I[mat],.5)
    return S,None,[]
def boulder(g,c,size,mat,seed=1,n=14):
    r=np.random.default_rng(seed); a=np.linspace(0,2*np.pi,n+1); b=np.linspace(-.5,np.pi/2,7); e=1+.16*r.normal(size=(7,n)); e=np.c_[e,e[:,:1]]; e[-1]=1; sq=lambda v:np.sign(v)*np.abs(v)**.7
    P=np.array([[(c[0]+size[0]/2*sq(np.cos(q)*np.cos(k))*e[i,j],c[1]+size[1]/2*sq(np.sin(q)*np.cos(k))*e[i,j],c[2]+size[2]*max(-.3,np.sin(k))**1*min(1.05,e[i,j])) for j,q in enumerate(a)] for i,k in enumerate(b)]); grid(g,P,I[mat],smooth=False,rnd=.5,flip=True,uv=np.stack([np.broadcast_to(a*size[0]/2,P.shape[:2]),P[...,2]],-1))
def namestone(text='若無湖南是無國家',h=7.3,w=2.05):
    """tall slab of dark grey stone on a boulder with the line of Admiral Yi cut into it from top to bottom, and a low stone beside it"""
    import json,os; G=json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'hanja.json')))
    def make(S,g,fine):
        r=np.random.default_rng(4); k=14; z=np.linspace(0,1,k); L=np.c_[-w/2*(1+.05*r.normal(size=k))*(1-.06*z),.9+z*(h-1.15)]; R=np.c_[w/2*(1+.05*r.normal(size=k))*(1-.02*z),.9+z*(h-1.45)]; P=np.r_[L[:1]*[1,1],R,[(w*.30,h-.28),(w*.05,h-.05),(-w*.32,h-.10)],L[::-1][:-1]]
        extrude(g,P,.62,I['railstone'],rnd=.3); e=(h-1.75)/len(text); W=frame((0,-.31,0),(1,0,0),(0,1,0),(0,0,1))
        for i,c in enumerate(text):
            cz=h-.62-e*(i+.5)
            for part in G[c]: f,A=tri(np.array(part[0]),[np.array(q) for q in part[1:]]); V=np.c_[A[:,0]*e*.92,np.full(len(A),-.012),A[:,1]*e*.92+cz]; up=lambda t:t if np.cross(A[t[1]]-A[t[0]],A[t[2]]-A[t[0]])>0 else t[::-1]; g.add(V@W[:3,:3].T+W[:3,3],[[int(q) for q in up(x)] for x in f],None,I['blackmetal'],.5)
        boulder(g,(0,.05,0),(3.6,2.0,1.05),'slatestone',5); boulder(g,(-4.1,-7.4,0),(2.3,1.1,.62),'slatestone',6); box(g,(-4.1,-7.4,.94),(1.2,.20,.80),0,I['blackmetal'],.5)
        for j in range(9 if fine else 0): box(g,(-4.1+(-.04 if j%3==0 else 0),-7.503,1.24-j*.07),(1.0-(.34 if j%3==2 else 0),.01,.016),0,I['postgrey'],.5)
    F,N=both(make); return F,N,[pt('odstone',0,-.4,h-.6)]
def strawwraps(at,seed=3):
    """low shrubs bound up in straw for the winter: x, y, height"""
    S=H.Scene(); r=np.random.default_rng(seed)
    for k in range(3):
        m=M(); b=.155+.025*k; lathe(m,[(b*.92,0),(b,.15),(b*1.02,.42),(b*.86,.62),(b*.58,.76),(b*.50,.82),(b*.62,.90),(b*.50,1.),(b*.1,1.03)],11,I['thatch'],smooth=True,rnd=.6); [lathe(m,[(b*q+.004,z-.012),(b*q+.012,z),(b*q+.004,z+.012)],11,I['oldstraw'],cap=False) for z,q in((.24,1.),(.50,.97),(.815,.52))]; S.lib[f'strawwrap{k}']=('m',m)
    for k in range(3): S.put(f'strawwrap{k}',[T((x,y,-.05),rz=r.random()*6.28,rx=r.normal()*.06,s=(h_*.9,h_*.9,h_)) for i,(x,y,h_) in enumerate(at) if i%3==k])
    return S,None,[]
def hullside(g,X,low,top,z0,z1,n,mat,gap=.02):
    """strakes of a wooden hull between its lower and its upper line, each lapping over the one below. low, top: half widths along X; z0, z1: their heights"""
    for s in(-1,1):
        for k in range(n):
            a,b=k/n,(k+1)/n; f=lambda t,o:np.c_[X,s*(low+(top-low)*t**.75+o),z0+(z1-z0)*t]; grid(g,np.stack([f(a,gap*1.6),f(b,0.)],1),I[mat],smooth=False,rnd=.35+.3*((k*7+(s>0)*3)%5)/5,flip=s<0); grid(g,np.stack([f(a,0.),f(a,gap*1.6)],1),I[mat],smooth=False,rnd=.2,flip=s<0)
def transom(g,x,w0,w1,z0,z1,s,mat,n=7):
    """flat end of a Korean hull: a broad face of upright planks that narrows towards the keel"""
    for k in range(n): a,b=-1+2*k/n,-1+2*(k+1)/n; V=[(x,a*w0,z0),(x,b*w0,z0),(x,b*w1,z1),(x,a*w1,z1)]; g.add(V if s>0 else V[::-1],[[0,1,2,3]],[[(a*w0,z0),(b*w0,z0),(b*w1,z1),(a*w1,z1)]],I[mat],.3+.4*((k*3)%4)/4); rod(g,(x+s*.03,a*w0,z0),(x+s*.03,a*w1,z1),.035,mat,4) if k else None
def cradle(g,X,mat='timber'):
    for x in X: box(g,(x,0,.22),(.34,2.6,.44),0,I[mat],.4); [box(g,(x,s*1.15,.55),(.30,.34,.75),0,I[mat],.4) for s in(-1,1)]
def panelled(S,W,l,z0,z1,mat,step,ports,fine):
    """side of boards between posts, with a small port in every panel"""
    from masonry import bump,poly; g=S.g('b'); poly(g,W,[(0,z0),(l,z0),(l,z1),(0,z1)],0,mat,.45); n=max(1,int(round(l/step)))
    for i in range(n+1): bump(g,W,l*i/n-.07,l*i/n+.07,z0,z1,.07,mat)
    for z in(z0+.05,z1-.07,z0+(z1-z0)*.64): bump(g,W,0,l,z-.06,z+.06,.055,mat)
    if ports: [bump(g,W,l*(i+.5)/n-.15,l*(i+.5)/n+.15,z0+(z1-z0)*.28,z0+(z1-z0)*.28+.30,.01,'dark') for i in range(n)]
def turtlewarship(l=13.6,b=5.6):
    """iron-backed warship of Admiral Yi as it stands on the square: a flat-bowed plank hull, a broad box of boards with gun ports, a low roof of scales with spikes, a dragon's head on a post and two masts. Bow at +x, the ground at z = 0"""
    def make(S,g,fine):
        X=np.linspace(-l*.46,l*.43,9); t=(X-X[0])/(X[-1]-X[0]); low=b*.5*np.interp(t,[0,.3,.8,1],[.58,.68,.68,.64]); top=b*.5*np.interp(t,[0,.3,.8,1],[.82,.90,.90,.86]); z0=.55+.55*np.abs(2*t-1)**2.2; z1=np.full(9,2.1); hullside(g,X,low,top,z0,z1,7 if fine else 4,'decking'); g.add(np.r_[np.c_[X,-low,z0],np.c_[X,low,z0]],[[i,9+i,10+i,i+1] for i in range(8)],None,I['timber'],.3); transom(g,X[-1],low[-1],top[-1],z0[-1],2.1,1,'decking'); transom(g,X[0],low[0],top[0],z0[0],2.1,-1,'decking'); cradle(g,(-3.2,0,3.2))
        x0,x1,w=-l*.5,l*.47,b/2; box(g,((x0+x1)/2,0,2.17),(x1-x0+.5,2*w+.5,.20),0,I['decking'],.4)
        for o,d,n,L_ in(((x0,-w),(1,0),(0,1),x1-x0),((x1,-w),(0,1),(-1,0),2*w),((x1,w),(-1,0),(0,-1),x1-x0),((x0,w),(0,-1),(1,0),2*w)): panelled(S,frame((*o,0),(*d,0),(*n,0),(0,0,1)),L_,2.25,3.82,'decking',1.25,True,fine)
        box(g,((x0+x1)/2,0,3.86),(x1-x0+.3,2*w+.3,.12),0,I['decking'],.4); A=np.linspace(-1,1,13 if fine else 7); E=np.linspace(x0,x1,21 if fine else 9); rz=lambda a:3.90+1.08*np.sqrt(np.clip(1-a*a*.97,0,1)); P=np.array([[(x,a*(w+.05),rz(a)) for a in A] for x in E]); grid(g,P,I['agedgrey'],smooth=True,rnd=.4,flip=True)
        for x,s in((x0,-1),(x1,1)): V=[(x,a*(w+.05),rz(a)) for a in A]+[(x,w,3.86),(x,-w,3.86)]; g.add(V[::s],[list(range(len(V)))[::-1]],None,I['timber'],.4)
        for x in E[1:-1]: tube(g,[(x,a*(w+.07),rz(a)+.03) for a in A],.035,'seamgrey',4)
        if fine:
            m=M(); lathe(m,[(.035,0),(.0,.22)],4,I['blackmetal']); S.lib['odspike']=('m',m); S.put('odspike',[T((x,a*(w+.05),rz(a)),rx=-a*.9) for x in np.linspace(x0+.5,x1-.5,15) for a in(-.84,-.62,-.40,.40,.62,.84)])
        box(g,((x0+x1)/2,0,5.0),(x1-x0-.2,.55,.08),0,I['decking'],.5); hx=x1+.30; lathe(g,[(.30,2.4),(.34,3.1),(.30,4.0),(.34,4.6)],8,I['timber'],c=(hx,0,0),smooth=False)   # dragon
        [lathe(g,[(.33,z),(.40,z+.07),(.33,z+.14)],8,I['decking'],c=(hx,0,0)) for z in np.arange(2.6,4.5,.28)]; box(g,(hx+.30,0,4.95),(1.15,.62,.50),0,I['timber'],.5); box(g,(hx+.55,0,4.62),(.80,.46,.14),0,I['timber'],.5); box(g,(hx+.66,0,4.76),(.55,.34,.12),0,I['postred'],.5)
        for e in(-1,1): tube(g,[(hx+.0,e*.24,5.15),(hx-.35,e*.38,5.55),(hx-.8,e*.45,5.65)],.055,'timber',5); lathe(g,[(.0,-.08),(.09,0),(.0,.08)],6,I['yellow'],c=(hx+.45,e*.30,5.12)); tube(g,[(hx+.85,e*.2,4.9),(hx+1.1,e*.5,5.05),(hx+1.0,e*.7,5.3)],.02,'yellow',4)
        for x,h_ in((-1.8,12.4),(2.3,11.7)):
            rod(g,(x,0,4.9),(x,0,h_),.17,'timber',7); box(g,(x,0,h_),(.42,.42,.16),0,I['decking'],.5); box(g,(x,0,6.3),(.5,.5,1.0),0,I['timber'],.5)
            for q,e in((x-4.,-1),(x+3.6,-1),(x-4.,1),(x+3.6,1)): rod(g,(x,0,h_-.3),(q,e*w*.95,4.0),.022,'milkroof',3)
    F,N=both(make); return F,N,[pt('odturtle',0,-b/2-.3,3.1)]
def panokseon(l=15.,b=6.2):
    """two-decked warship of the same war, painted reddish brown: an open upper deck behind a railing of panels, a boarded command cabin under a small roof and an iron anchor at the bow. Bow at +x"""
    def make(S,g,fine):
        C='shipred'
        X=np.linspace(-l*.46,l*.44,9); t=(X-X[0])/(X[-1]-X[0]); low=b*.5*np.interp(t,[0,.3,.8,1],[.62,.72,.72,.68]); top=b*.5*np.interp(t,[0,.3,.8,1],[.84,.90,.90,.88]); z0=.50+.45*np.abs(2*t-1)**2.2; z1=np.full(9,2.36); hullside(g,X,low,top,z0,z1,8 if fine else 4,C); g.add(np.r_[np.c_[X,-low,z0],np.c_[X,low,z0]],[[i,9+i,10+i,i+1] for i in range(8)],None,I[C],.3); transom(g,X[-1],low[-1],top[-1],z0[-1],2.36,1,C); transom(g,X[0],low[0],top[0],z0[0],2.36,-1,C); cradle(g,(-3.6,0,3.6))
        x0,x1,w=-l*.5,l*.48,b/2; box(g,((x0+x1)/2,0,2.44),(x1-x0+.7,2*w+.9,.24),0,I[C],.4)
        for o,d,n,L_ in(((x0,-w),(1,0),(0,1),x1-x0),((x1,-w),(0,1),(-1,0),2*w),((x1,w),(-1,0),(0,-1),x1-x0),((x0,w),(0,-1),(1,0),2*w)):
            W=frame((*o,0),(*d,0),(*n,0),(0,0,1)); panelled(S,W,L_,2.55,4.92,C,1.45,False,fine); from masonry import bump; bump(g,W,-.1,L_+.1,4.88,5.02,.12,C); W2=W@T((L_,.14,0),rz=np.pi); panelled(S,W2,L_,4.0,4.92,C,1.45,False,fine)
            if fine: [bump(g,W,L_*(i+.5)/max(1,int(round(L_/1.45)))-.42,L_*(i+.5)/max(1,int(round(L_/1.45)))+.42,4.28,4.72,.02,C) for i in range(max(1,int(round(L_/1.45))))]
        box(g,((x0+x1)/2,0,3.97),(x1-x0-.2,2*w-.2,.10),0,I['decking'],.5)
        for o,d,n,L_ in(((-1.7,-1.35),(1,0),(0,1),3.4),((1.7,-1.35),(0,1),(-1,0),2.7),((1.7,1.35),(-1,0),(0,-1),3.4),((-1.7,1.35),(0,-1),(1,0),2.7)): panelled(S,frame((*o,0),(*d,0),(*n,0),(0,0,1)),L_,4.0,8.02,C,.95,False,fine)
        q=np.array([(-2.15,-1.8),(2.15,-1.8),(2.15,1.8),(-2.15,1.8)]); V=np.r_[np.c_[q,np.full(4,8.03)],[(-.5,0,8.85),(.5,0,8.85)]]; g.add(V,[[0,1,5,4],[1,2,5],[2,3,4,5],[3,0,4],[3,2,1,0]],None,I[C],.55); [tube(g,[V[a],V[c]],.06,C,5) for a,c in((0,4),(1,5),(2,5),(3,4),(4,5))]; lathe(g,[(.10,8.8),(.14,8.95),(.05,9.15)],8,I[C])
        rod(g,(-3.0,0,4.0),(-3.0,0,13.1),.13,C,6); ax=X[-1]+.35; rod(g,(ax,0,1.0),(ax+.1,0,4.5),.09,'blackmetal',6); [tube(g,[(ax,0,1.05),(ax+.05,e*.55,1.25),(ax+.05,e*.95,2.0)],.10,'blackmetal',5) for e in(-1,1)]; box(g,(ax+.1,0,4.1),(.12,1.1,.12),0,I['blackmetal'])
    F,N=both(make); return F,N,[pt('odpanok',0,-b/2-.4,3.8)]
def quaycanopies(at,w=6.2,d=4.8,h=2.7):
    """resting places under arched roofs of blue cloth on white posts, with low seats: x, y, z, heading in degrees"""
    S=H.Scene()
    def one(m):
        t=np.linspace(-1,1,11); P=np.array([[(x*w/2,y*d/2,h+1.05*(1-y*y)) for y in t] for x in(-1,1)]); grid(m,P,I['tubeblue'],smooth=True,rnd=.5,flip=True); grid(m,P-[0,0,.03],I['tubeblue'],smooth=True,rnd=.35)
        for x in(-1,0,1): tube(m,[(x*w/2,y*d/2,h-.03+1.05*(1-y*y)) for y in t],.035,'cleanwhite',5)
        for x in(-1,1):
            for y in(-1,1): rod(m,(x*w/2,y*d/2,0),(x*w/2,y*d/2,h),.05,'cleanwhite',6)
        for y in(-1,1): rod(m,(-w/2,y*d/2,h),(w/2,y*d/2,h),.04,'cleanwhite',5); box(m,(0,y*d/2,h-.14),(w,.02,.26),0,I['tubeblue'],.5)
        for x in(-1.5,1.5): box(m,(x,0,.42),(2.0,.9,.08),0,I['decking'],.5); [box(m,(x+e*.8,0,.19),(.10,.7,.38),0,I['postgrey'],.5) for e in(-1,1)]
    m=M(); one(m); S.lib['odcanopy']=('m',m); S.put('odcanopy',[T((x,y,z),rz=np.radians(a)) for x,y,z,a in at]); return S,None,[]
# ---------------------------------------------------------------- houses
def windowed(S,a,b,z0,n,fh,wall,fine,bay=3.3,win=(1.9,1.35,.95),frame_='cleanwhite',glass='glass',skip=(),deep=.16):
    """outer wall from a to b with a row of framed windows on every floor, set back into the wall"""
    import masonry as Y; g=S.g('b'); a,b=np.asarray(a,float),np.asarray(b,float); L=np.linalg.norm(b-a); d=(b-a)/L; W=frame((*a,0),(*d,0),(-d[1],d[0],0),(0,0,1)); k=int(round(L/bay)) if L>bay*.7 else 0; w,h,s=win
    for f in range(n):
        z=z0+f*fh; X=[L*(i+.5)/k for i in range(k)] if k and f not in skip else []; ww=min(w,L/max(k,1)-.5)
        if fine: Y.wall(g,W,0,L,z,z+fh,[Y.hole(x,z+s,ww,z+s+h) for x in X],wall,deep)
        else: Y.poly(g,W,[(0,z),(L,z),(L,z+fh),(0,z+fh)],0,wall)
        for x in X:
            y=deep*.8 if fine else -.01; Y.poly(g,W,[(x-ww/2,z+s),(x+ww/2,z+s),(x+ww/2,z+s+h),(x-ww/2,z+s+h)],y,glass,.3+.4*((int(x*7)+f)%5)/5); q=lambda c0,c1,e0,e1:Y.bump(g,W@T((0,y,0)),c0,c1,e0,e1,.05,frame_)
            q(x-ww/2,x-ww/2+.07,z+s,z+s+h); q(x+ww/2-.07,x+ww/2,z+s,z+s+h); q(x-ww/2,x+ww/2,z+s,z+s+.07); q(x-ww/2,x+ww/2,z+s+h-.07,z+s+h); q(x-.035,x+.035,z+s,z+s+h)
            if fine: Y.bump(g,W,x-ww/2-.08,x+ww/2+.08,z+s-.10,z+s,.09,frame_)
    return W,L
def skirtroof(g,ring,edges,z,mat='tileorange',out=.75,rise=1.7,inn=1.15):
    """band of sloping roof round the edge of a flat one. edges: which sides carry it"""
    q=np.asarray(ring,float); n=len(q); d=np.roll(q,-1,0)-q; d/=np.linalg.norm(d,axis=1)[:,None]; N=np.c_[d[:,1],-d[:,0]]
    def at(i,o):   # corner i moved out by o where its sides carry a roof
        a,b=N[i-1]*(o if (i-1)%n in edges else 0),N[i]*(o if i in edges else 0); A=np.array([N[i-1],N[i]]); det=np.linalg.det(A)
        return q[i]+(np.linalg.solve(A,[a@N[i-1],b@N[i]]) if abs(det)>.15 else a+b)
    for i in edges:
        j=(i+1)%n; a,b,c,e=at(i,out),at(j,out),at(j,-inn),at(i,-inn); L=np.linalg.norm(b-a); k=max(2,int(L/.9)); t=np.linspace(0,1,k+1)[:,None]; lo=np.c_[a+(b-a)*t,np.full(k+1,z)]; hi=np.c_[e+(c-e)*t,np.full(k+1,z+rise)]; s=t[:,0]*L; sl=np.hypot(out+inn,rise); grid(g,np.stack([lo,hi]),I[mat],smooth=False,rnd=.5,uv=np.stack([np.c_[s,0*s],np.c_[s,0*s+sl]])); grid(g,np.stack([lo-[0,0,.16],lo]),I['cleanwhite'],smooth=False,rnd=.5); m=np.c_[q[i]+(q[j]-q[i])*t,np.full(k+1,z-.16)]; grid(g,np.stack([m,lo-[0,0,.16]]),I['cleanwhite'],smooth=False,rnd=.4)
        for p,r_ in zip(lo[1:-1],hi[1:-1]): rod(g,p+[0,0,.03],r_+[0,0,.03],.04,mat,4)
        g.add([(*e,z+rise),(*c,z+rise),(*c,z+.2),(*e,z+.2)],[[3,2,1,0]],None,I['cleanwhite'],.4)
def camellia(wings,tower,terraces=()):
    """white hall of three storeys by the quay. wings: [outline anticlockwise, floors, sides that carry the sloping orange roof edge, sides without windows]; tower: x, y; terraces: [outline, height]"""
    from seafront import cap
    def make(S,g,fine):
        for ring,n,edges,blind in wings:
            q=np.asarray(ring,float); q=q if area(q)>0 else q[::-1]; h=n*3.55
            for i in range(len(q)): windowed(S,q[i],q[(i+1)%len(q)],0,n,3.55,'wallwhite',fine,3.1,(2.3,1.55,.85),skip=range(n) if i in blind else ())
            cap(g,q,h+.06,'concrete',.5); skirtroof(g,q,edges,h-.05)
            for i in range(len(q)):
                if i in edges: continue
                a,b=q[i],q[(i+1)%len(q)]; L=np.linalg.norm(b-a); t=(b-a)/L; box(g,(L/2,.12,h+.45),(L,.24,.9),0,I['cleanwhite'],.5,T=frame((*a,0),(*t,0),(-t[1],t[0],0),(0,0,1)))
        for ring,h in terraces:
            q=np.asarray(ring,float); q=q if area(q)>0 else q[::-1]; cap(g,q,h,'pavewash',.5)
            for i in range(len(q)):
                a,b=q[i],q[(i+1)%len(q)]; W,L=windowed(S,a,b,0,1,h,'wallwhite',fine,3.6,(2.7,2.3,.35)); box(g,(L/2,.10,h+.5),(L,.20,1.0),0,I['cleanwhite'],.5,T=W)
        x,y=tower; c=(x,y); ringwall(g,[(5.0,0),(5.0,11.2)],'wallwhite',ph=np.pi/8,c=c); ringwall(g,[(5.9,11.1),(3.1,13.2)],'tileorange',ph=np.pi/8,c=c); ringwall(g,[(5.0,10.95),(5.9,11.1)],'cleanwhite',ph=np.pi/8,c=c); ringwall(g,[(2.3,12.8),(2.3,17.0)],'wallwhite',ph=np.pi/8,c=c); ringwall(g,[(2.75,16.9),(.2,18.4)],'cleanwhite',ph=np.pi/8,c=c); ringwall(g,[(2.33,15.0),(2.33,16.4)],'glass',ph=np.pi/8,c=c); rod(g,(x,y,18.3),(x,y,21.5),.06,'cleanwhite',5)
        for k in range(8): a=np.pi/8+k*np.pi/4; rod(g,(x+5.9*np.sin(a),y-5.9*np.cos(a),11.15),(x+3.1*np.sin(a),y-3.1*np.cos(a),13.25),.06,'tileorange',4); rod(g,(x+2.33*np.sin(a),y-2.33*np.cos(a),13),(x+2.33*np.sin(a),y-2.33*np.cos(a),17),.10,'cleanwhite',5)
    F,N=both(make); q=np.asarray(wings[0][0],float); return F,N,[pt('odcamellia',float(q[:,0].min())-.3,float(q[:,1].mean()),8.)]
def gableroof(g,x0,x1,y0,y1,z,rise,over=.7,mat='seamgrey',hip=0.):
    """ridge along x; hip: how far the ridge ends stand in from the gables"""
    a,b,c,d=x0-over,x1+over,y0-over,y1+over; m=(c+d)/2; zr=z+rise; V=[(a,c,z),(b,c,z),(b,d,z),(a,d,z),(a+hip,m,zr),(b-hip,m,zr)]; sl=np.hypot(m-c,rise); g.add(V,[[0,1,5,4]],[[(a,0),(b,0),(b-hip,sl),(a+hip,sl)]],I[mat],.5); g.add(V,[[2,3,4,5]],[[(b,0),(a,0),(a+hip,sl),(b-hip,sl)]],I[mat],.5); g.add(V,[[1,2,5],[3,0,4]],None,I[mat] if hip else I['wallpale'],.5); g.add([np.array(v)-[0,0,.14] for v in V[:4]],[[3,2,1,0]],None,I['wallpale'],.4)
    for p,q in(((a,c),(b,c)),((b,c),(b,d)),((b,d),(a,d)),((a,d),(a,c))): p,q=np.array(p),np.array(q); L=np.linalg.norm(q-p); t=(q-p)/L; box(g,(L/2,0,z-.06),(L,.06,.18),0,I['postdark'],.5,T=frame((*p,0),(*t,0),(-t[1],t[0],0),(0,0,1)))
    for x in np.arange(a+.5,b-.2,.55): f=min(1,(x-a)/max(hip,1e-6),(b-x)/max(hip,1e-6)) if hip else 1; [rod(g,(x,y,z+.03),(x,y+(m-y)*f,z+rise*f+.03),.018,mat,3) for y in(c,d)]
    rod(g,(a+hip,m,zr+.03),(b-hip,m,zr+.03),.07,mat,5)
def lighthall(blocks,porch=None):
    """exhibition house of the lighthouse: two storeys of grey panels between dark posts, a red-brown awning over a glazed ground floor, seamed roofs with small gables. blocks: [x0, x1, y0, y1], the yard at -y; porch: x0, x1 of the blue entrance"""
    import masonry as Y
    def make(S,g,fine):
        for j,(x0,x1,y0,y1) in enumerate(blocks):
            R=[((x0,y0),(1,0),(0,1),x1-x0),((x1,y0),(0,1),(-1,0),y1-y0),((x1,y1),(-1,0),(0,-1),x1-x0),((x0,y1),(0,-1),(1,0),y1-y0)]
            for s,(o,d,n,L) in enumerate(R):
                W=frame((*o,0),(*d,0),(*n,0),(0,0,1)); k=max(1,int(round(L/1.9))); X=[L*(i+.5)/k for i in range(k)]
                Y.poly(g,W,[(0,0),(L,0),(L,3.0),(0,3.0)],.10,'smokeglass' if s in(0,1) else 'wallpale',.4); [Y.bump(g,W,L*i/k-.06,L*i/k+.06,0,3.,.03,'postdark',.10) for i in range(k+1)]; Y.bump(g,W,0,L,0,.42,.05,'greybrick',.10)
                Y.quad(g,W,(-.35,-1.05,2.75),(L+.35,-1.05,2.75),(L+.05,.02,3.75),(-.05,.02,3.75),'winepaint'); Y.bump(g,W,-.35,L+.35,2.60,2.76,.04,'postdark',-1.02); [rod(g,(W@[x,-1.05,2.78,1])[:3],(W@[x,.0,3.77,1])[:3],.02,'winepaint',3) for x in np.arange(0,L,.45)] if fine else None
                if fine: Y.wall(g,W,0,L,3.6,6.45,[Y.hole(x,4.35,1.0,5.95) for x in X],'sheetgrey',.14)
                else: Y.poly(g,W,[(0,3.6),(L,3.6),(L,6.45),(0,6.45)],0,'sheetgrey')
                for x in X: y=.11 if fine else -.01; Y.poly(g,W,[(x-.5,4.35),(x+.5,4.35),(x+.5,5.95),(x-.5,5.95)],y,'glass',.4); V=W@T((0,y,0)); [Y.bump(g,V,*e,.05,'cleanwhite') for e in((x-.5,x-.43,4.35,5.95),(x+.43,x+.5,4.35,5.95),(x-.5,x+.5,4.35,4.43),(x-.5,x+.5,5.87,5.95),(x-.5,x+.5,5.0,5.06))]
                [Y.bump(g,W,L*i/k-.07,L*i/k+.07,3.7,6.45,.05,'postdark') for i in range(k+1)]; Y.bump(g,W,0,L,6.30,6.48,.06,'postdark'); Y.bump(g,W,0,L,4.05,4.17,.05,'postdark')
            hip=min(2.2,(x1-x0)*.25); gableroof(g,x0,x1,y0,y1,6.5,1.5,.8,'seamgrey',hip); m=(x0+x1)/2   # small gable over the eaves
            for s,y in((-1,y0),(1,y1)):
                e=1.25; yy=y+s*.85; V=[(m-e,yy,6.42),(m+e,yy,6.42),(m,yy,7.62)]; g.add(V if s<0 else V[::-1],[[0,1,2]],None,I['cleanwhite'],.5); [beam(S,(m+q*(e+.15),yy+s*.05,6.34),(m,yy+s*.05,7.74),.14,.10,'postdark') for q in(-1,1)]; beam(S,(m-e*.6,yy+s*.03,6.75),(m+e*.6,yy+s*.03,6.75),.10,.08,'ironbrown'); beam(S,(m,yy+s*.03,6.45),(m,yy+s*.03,7.55),.10,.08,'ironbrown')
                for q in(-1,1): P=[(m+q*(e+.2),yy+s*.1,6.30),(m,yy+s*.1,7.72),(m,y-s*1.0,7.72),(m+q*(e+.2),y+s*.1,6.52)]; g.add(P if q*s>0 else P[::-1],[[0,1,2,3]],None,I['seamgrey'],.5)
        if porch:
            x0,x1,y=porch; W=frame((x0,y,0),(1,0,0),(0,1,0),(0,0,1)); L=x1-x0; box(g,(L/2,1.6,3.95),(L,3.2,.9),0,I['tubeblue'],.5,T=W); box(g,(L/2,1.7,4.46),(L-.3,2.9,.12),0,I['decking'],.5,T=W); [box(g,(x,1.5,1.75),(.5,3.0,3.5),0,I['tubeblue'],.5,T=W) for x in(.25,L-.25)]; Y.poly(g,W,[(.5,0),(L-.5,0),(L-.5,3.5),(.5,3.5)],2.4,'bluepaint' if 'bluepaint' in I else 'skypaint',.5); Y.poly(g,W,[(L*.35,0),(L*.65,0),(L*.65,2.5),(L*.35,2.5)],2.35,'glass',.5); Y.bump(g,W,L*.18,L*.82,3.75,4.20,.05,'dark')
            [Y.bump(g,W,L*.22+i*.34,L*.22+i*.34+.22,3.85,4.10,.08,'yellow') for i in range(int((L*.56)/.34))]; [rod(g,(W@[x,.1,4.5,1])[:3],(W@[x,.1,5.5,1])[:3],.03,'cleanwhite',4) for x in np.linspace(.1,L-.1,7)]; [rod(g,(W@[.1,.1,z,1])[:3],(W@[L-.1,.1,z,1])[:3],.025,'cleanwhite',4) for z in(4.85,5.15,5.5)]
    F,N=both(make); return F,N,[]
# ---------------------------------------------------------------- boats, causeway, footbridge
def excursion(l=52.,b=10.5,tiers=((-.48,.24,2.6,.0),(-.46,.20,2.5,.35)),house=(.17,.25,2.5),green=True,aft=0,stand=0.,glassroof=True,mast=5.):
    """white passenger boat with a green foredeck. x runs to the bow, z = 0 is the water. tiers: [from, to as parts of the length, height, how far its sides stand in], house: the wheelhouse on top; aft: the wheelhouse stands at the stern; stand: how far the keel lies below the water line that is drawn, for a boat on blocks"""
    def make(S,g,fine):
        import masonry as Y
        n=22 if fine else 12; X=l*np.r_[np.linspace(-.5,.2,n//2),np.linspace(.2,.5,n-n//2+1)[1:]]; hw=lambda x:b/2*np.interp(np.asarray(x)/l,[-.5,-.47,.20,.32,.41,.465,.49,.5],[.86,.97,1.,.90,.68,.38,.14,.03]); D=1.75*min(1.,l/40+.15); sh=lambda x:D+1.0*np.clip((np.asarray(x)/l-.12)/.38,0,1)**1.7*min(1.,l/40)
        for s in(-1,1):
            P=np.array([[(x-.06*l*max(0,x/l-.3)/.2*.35,s*hw(x)*.55,-1.2-stand*.3),(x-.02*l*max(0,x/l-.3)/.2,s*hw(x)*.86,.10),(x,s*hw(x)*.95,.55),(x,s*hw(x),float(sh(x))),(x+.012*l*max(0,x/l-.3)/.2,s*(hw(x)+.06),float(sh(x))+.85)] for x in X])
            for j,mat in enumerate(('roof_green','roof_green','cleanwhite','cleanwhite')): grid(g,P[:,j:j+2],I[mat],smooth=True,flip=s<0,rnd=.5)
            grid(g,np.stack([P[:,4],P[:,4]-[0,s*.14,0]],1),I['cleanwhite'],flip=s<0); grid(g,np.stack([P[:,4]-[0,s*.14,0],P[:,3]-[0,s*.14,0]],1),I['cleanwhite'],flip=s<0); tube(g,P[:,3]+[0,s*.06,-.05],.08,'postdark' if fine else 'tubeblue',4)
        m=len(X); g.add([(x,-hw(x)+.1,float(sh(x))) for x in X]+[(x,hw(x)-.1,float(sh(x))) for x in X[::-1]],[[i,i+1,2*m-2-i,2*m-1-i] for i in range(m-1)],None,I['mintpaint' if False else 'roof_green' if green else 'concrete'],.5)
        x=X[0]; g.add([(x,-hw(x)*.55,-1.2),(x,hw(x)*.55,-1.2),(x,hw(x),D+.85),(x,-hw(x),D+.85)],[[3,2,1,0]],None,I['cleanwhite'],.5)
        z=D
        for j,(a,c,h_,inn) in enumerate(tiers):
            x0,x1=a*l,c*l; w=b/2-.45-inn; R=[((x0,-w),(1,0),(0,1),x1-x0),((x1,-w),(0,1),(-1,0),2*w),((x1,w),(-1,0),(0,-1),x1-x0),((x0,w),(0,-1),(1,0),2*w)]
            for o,d,nn,L in R:
                W=frame((*o,0),(*d,0),(*nn,0),(0,0,1)); k=max(1,int(round(L/2.1))); Y.poly(g,W,[(0,z),(L,z),(L,z+h_),(0,z+h_)],0,'cleanwhite')
                for i in range(k): u0,u1=L*i/k+.13,L*(i+1)/k-.13; Y.bump(g,W,u0,u1,z+.95,z+h_-.45,.02,'smokeglass'); fine and Y.bump(g,W,u0-.05,u1+.05,z+.86,z+.95,.05,'cleanwhite')
            z+=h_; box(g,((x0+x1)/2,0,z+.06),(x1-x0+.9,2*w+1.5,.12),0,I['cleanwhite'],.5); e=w+.68; q=int((x1-x0)/(1.6 if fine else 3.2))
            for s in(-1,1): [rod(g,(x0+(x1-x0)*i/q,s*e,z+.1),(x0+(x1-x0)*i/q,s*e,z+1.15),.03,'cleanwhite',4) for i in range(q+1)]; [rod(g,(x0,s*e,z+h1),(x1,s*e,z+h1),.025,'cleanwhite',4) for h1 in((.45,.8,1.15) if fine else (1.15,))]
            z+=.12
        x0,x1,h_=house[0]*l,house[1]*l,house[2]; w=b*.33; V=[(x0,z),(x1+.5,z),(x1,z+h_),(x0,z+h_)]; extrude(g,np.array(V),2*w,I['cleanwhite'],rnd=.5)
        for i in range(5): W=frame((x1+.5,-w,z),(0,1,0),(-1,0,0),(-.5/h_,0,1.)); Y.bump(g,W,2*w*i/5+.08,2*w*(i+1)/5-.08,h_*.42,h_*.86,.03,'smokeglass')
        for s in(-1,1): W=frame((x0,s*w,z),(1,0,0),(0,-s,0),(0,0,1)) ; [box(g,(x0+(x1-x0)*(i+.5)/3,s*(w+.01),z+h_*.64),((x1-x0)/3-.16,.03,h_*.42),0,I['smokeglass'],.5) for i in range(3)]
        box(g,((x0+x1)/2+.2,0,z+h_+.06),(x1-x0+1.0,2*w+.6,.12),0,I['cleanwhite'],.5); mx=(x0+x1)/2; rod(g,(mx,0,z+h_),(mx,0,z+h_+mast),.09,'cleanwhite',6); rod(g,(mx,-1.1,z+h_+mast*.7),(mx,1.1,z+h_+mast*.7),.04,'cleanwhite',4); box(g,(mx+.1,0,z+h_+mast*.45),(.3,1.6,.14),0,I['postgrey'],.5)
        if glassroof:   # a light roof over the upper deck
            xa,xb=tiers[-1][0]*l+.8,x0-1.2; w2=b/2-.9; zt=z+2.5; box(g,((xa+xb)/2,0,zt),(xb-xa,2*w2+.5,.08),0,I['greydeck' if 'greydeck' in I else 'postgrey'],.35); k=max(2,int((xb-xa)/3.4)); [rod(g,(xa+.2+(xb-xa-.4)*i/k,s*w2,z),(xa+.2+(xb-xa-.4)*i/k,s*w2,zt),.05,'cleanwhite',4) for i in range(k+1) for s in(-1,1)]; [box(g,(xa+(xb-xa)*(i+.5)/k,0,zt-.07),(.08,2*w2+.4,.10),0,I['cleanwhite'],.5) for i in range(k)]
            if fine: [box(g,(xx,y,z+.42),(.5,1.9,.07),0,I['tubeblue'],.5) for xx in np.arange(xa+1.5,xb-1,1.5) for y in(-w2*.55,w2*.55)]
        box(g,(l*.40,0,float(sh(l*.40))+.35),(1.4,1.0,.7),0,I['cleanwhite'],.5); [rod(g,(l*.44,e*.8,float(sh(l*.44))),(l*.44,e*.8,float(sh(l*.44))+.6),.10,'postdark',6) for e in(-1,1)]
        if stand: [box(g,(x,0,-1.6),(1.0,b*.7,1.2),0,I['concrete'],.5) for x in np.linspace(-l*.38,l*.30,5)]
    F,N=both(make); return F,N,[]
def podmesh():
    """four-legged concrete block, its legs one metre long"""
    m=M(); N=np.array([(0,0,1),(.943,0,-.333),(-.471,.816,-.333),(-.471,-.816,-.333)])
    for v in N: u=np.cross(v,(.3,.9,.1)); u/=np.linalg.norm(u); w=np.cross(v,u); a=np.arange(7)/7*2*np.pi; R=[c[None]+np.outer(np.cos(a),u*k)+np.outer(np.sin(a),w*k) for c,k in((v*0,.44),(v*1.05,.29))]; m.add(np.r_[R[0],R[1]],[[i,(i+1)%7,7+(i+1)%7,7+i] for i in range(7)]+[[7+i for i in range(7)]],None,I['pavewash'],.5)
    return m
def causeway(line,w=9.,top=3.,wall=0.,side=-1,pods=0,size=1.9,low=.9,rail=0,lamps=0,seed=2,head=0.,light=0.):
    """road on a stone mole out to the island. line: its middle, heights count from the sea. wall: height of the sea wall on one side (1 = left of the line), pods: rows of four-legged blocks that shelter it, size: length of their legs, low: height of the kerb on the other side head: metres at the far end where the blocks also lie across the end and along the other side, light: height of the white harbour light there"""
    from sights import run
    S=H.Scene(); g=S.g('b'); s,C,d,N=run(np.asarray(line,float),6.); N=N[:,:2]; d=d[:,:2]; P=C[:,:2]; at=lambda o,z:np.c_[P+N*o,np.full(len(P),z)]; uv=lambda a,b:np.stack([np.c_[s,0*s+a],np.c_[s,0*s+b]],1)
    def strip(o0,z0,o1,z1,mat,rnd=.5):
        A,B=at(o0,z0),at(o1,z1); k=np.hypot(o1-o0,z1-z0); flip=(o1-o0)>0 if z0==z1 else (z1>z0)==(o0<0); grid(g,np.stack([A,B],1),I[mat],smooth=False,rnd=rnd,uv=uv(o0,o1) if z0==z1 else uv(z0,z1),flip=flip)
    e=w/2; k=side; strip(-e,top,e,top,'asphalt' if wall else 'pavewash'); [strip(q*.08-.06,top+.02,q*.08+.06,top+.02,'yellow') for q in((-1,1) if wall else ())]
    strip(-k*e,-3.,-k*e,top+low,'tideconcrete'); strip(-k*(e-.35) if k>0 else e-.35,top,-k*(e-.35) if k>0 else e-.35,top+low,'concrete'); a,b=sorted((-k*e,-k*(e-.35))); strip(a,top+low,b,top+low,'concrete')
    if wall:
        a,b=sorted((k*(e-.3),k*(e+.9))); strip(a,top+wall,b,top+wall,'concrete'); q=k*(e-.3); A,B=at(q,top),at(q,top+wall); grid(g,np.stack([A,B],1),I['pavecast' if 'pavecast' in I else 'concrete'],smooth=False,rnd=.55,uv=uv(0,wall),flip=q>0); strip(k*(e+.9),-3.,k*(e+.9),top+wall,'tideconcrete')
        for i in range(0,len(P)): p=P[i]+N[i]*(k*(e-.34)); box(g,(*p,top+wall/2),(.18,.18,wall),0,I['concrete'],.5)
        a,b=sorted((k*(e-.3),k*(e-1.9))); strip(a,top+.16,b,top+.16,'redpaver'); strip(k*(e-1.9),top,k*(e-1.9),top+.16,'granite')
    else: strip(k*e,-3.,k*e,top+.3,'tideconcrete')
    if rail:
        o=-k*(e-.18); E=at(o,top+low); [rod(g,(*((E[i]+(E[i+1]-E[i])*t)[:2]),top+low),(*((E[i]+(E[i+1]-E[i])*t)[:2]),top+low+.75),.04,'satinsteel',4) for i in range(len(E)-1) for t in(0,.5)]; [tube(g,E+[0,0,h],.03,'satinsteel',4) for h in(.4,.75)]
    for i in range(3,len(P),lamps) if lamps else (): p=P[i]-N[i]*k*(e-.9); q=p+N[i]*k*1.8; tube(g,[(*p,top),(*p,top+6.2),(*(p+(q-p)*.35),top+7.2),(*q,top+7.5)],.07,'cleanwhite',5); box(g,(*q,top+7.45),(.5,.3,.12),0,I['postgrey'])
    if pods:
        S.lib['odpod']=('m',podmesh()); r=np.random.default_rng(seed); X=[]; st=size*1.35; L=s[-1]
        for v in np.arange(0,L,st):
            c=np.array([np.interp(v,s,P[:,i]) for i in(0,1)]); n=np.array([np.interp(v,s,N[:,i]) for i in(0,1)]); t=np.array([n[1],-n[0]])
            for j in range(pods): p=c+n*k*(e+.9+size*.7+j*size*1.18+r.uniform(-.2,.2)*size)+t*(r.uniform(-.25,.25)+.5*(j%2))*st; X.append(T((*p,top+wall*.45-j*(top+wall*.45+1.0)/pods+r.uniform(-.2,.2)),rz=r.random()*6.28,rx=r.choice([0,.3,1.9,-.4])+r.normal()*.15,s=(size,)*3))
        if head:
            e1=P[-1]; t1=d[-1]; n1=N[-1]*-k
            for j in range(pods):
                o=.9+size*.7+j*size*1.18; z=top+low-.3-j*(top+low+.7)/pods
                for v,u in [(v,e+o) for v in np.arange(-head,o,st)]+[(o,v) for v in np.arange(-e-o,e+o,st)]: X.append(T((*(e1+t1*v+n1*u+r.uniform(-.25,.25,2)*size),z),rz=r.random()*6.28,rx=r.choice([0,.3,1.9,-.4])+r.normal()*.15,s=(size,)*3))
        S.put('odpod',X)
    if light:
        c=(*(P[-1]-d[-1]*5.),0); h=light; box(g,(*c[:2],top+.35),(4.4,4.4,.7),0,I['concrete'],.5,T=np.eye(4)); lathe(g,[(1.5,top+.7),(1.2,top+h*.40),(1.05,top+h*.72),(1.75,top+h*.74),(1.75,top+h*.77)],16,I['cleanwhite'],c=c)
        lathe(g,[(.75,top+h*.77),(.75,top+h*.90)],8,I['glass'],c=c,smooth=False); lathe(g,[(.95,top+h*.90),(.55,top+h*.96),(.06,top+h)],12,I['cleanwhite'],c=c); [lathe(g,[(1.7,top+h*.77+q),(1.7,top+h*.77+q+.05)],16,I['cleanwhite'],c=c,cap=False) for q in(.5,1.)]
    return S,None,[]
def bluebridge(line,w=5.5,top=3.3,rounds=(),shelters=(),bay=9.):
    """walk over the water beside the causeway: a concrete deck on pairs of blue piles, with steel rails held by bent plates. rounds: [x, y, radius] of wider places; shelters: [x, y, heading, length] of open cabins of red steel"""
    from sights import run
    def make(S,g,fine):
        s,C,d,N=run(np.asarray(line,float),1.6 if fine else 3.2); P=C[:,:2]; N=N[:,:2]; d=d[:,:2]; e=w/2; at=lambda o,z:np.c_[P+N*o,np.full(len(P),z)]; uv=lambda a,b:np.stack([np.c_[s,0*s+a],np.c_[s,0*s+b]],1); skip=lambda p:any(np.hypot(p[0]-x,p[1]-y)<r-.3 for x,y,r in rounds)
        grid(g,np.stack([at(-e,top),at(e,top)],1),I['greypaver'],smooth=False,rnd=.5,uv=uv(-e,e),flip=True); grid(g,np.stack([at(-e+.5,top-.75),at(e-.5,top-.75)],1),I['concrete'],smooth=False,rnd=.4)
        for q in(-1,1): grid(g,np.stack([at(q*e,top-.38),at(q*e,top+.10)],1),I['concrete'],smooth=False,rnd=.5,uv=uv(0,.5),flip=q>0) ; grid(g,np.stack([at(q*(e-.5),top-.75),at(q*e,top-.38)],1),I['concrete'],smooth=False,rnd=.4,flip=q>0); grid(g,np.stack([at(q*(e-.3),top+.10),at(q*e,top+.10)],1),I['concrete'],smooth=False,rnd=.55,flip=q>0)
        pile=lambda p:[lathe(g,q,12,I[m_],c=(*p,0),cap=False) for q,m_ in(([(.46,-4.),(.46,.55)],'tideconcrete'),([(.47,.5),(.47,top-1.5)],'tubeblue'))]
        for v in np.arange(bay*.4,s[-1],bay):
            c=np.array([np.interp(v,s,P[:,i]) for i in(0,1)]); n=np.array([np.interp(v,s,N[:,i]) for i in(0,1)]); box(g,(0,0,top-1.15),(1.1,w-.6,.8),0,I['concrete'],.5,T=T((*c,0),rz=np.arctan2(-n[0],n[1]))); [pile(c+n*q*(e-1.1)) for q in(-1,1)]
        def rails(E,nrm):
            for p,m in zip(E[::1 if fine else 1],nrm):
                if skip(p): continue
                t=np.array([m[1],-m[0]]); W=frame((*p,top+.1),(*m,0),(*t,0),(0,0,1)); q=np.array([(-.07,0),(.07,0),(.07,.80),(-.02,1.05),(-.22,1.14),(-.24,1.02),(-.10,.95),(-.07,.78)]); extrude(g,q,.07,I['satinsteel'],rnd=.5,T=W)
            for h,o in((.42,0),(.72,0),(1.08,-.20)):
                R=[]
                for p,m in zip(E,nrm):
                    if skip(p): (tube(g,R,.04,'satinsteel',5) if len(R)>1 else None); R=[]
                    else: R.append((*(p+m*o),top+.1+h))
                if len(R)>1: tube(g,R,.04,'satinsteel',5)
        for q in(-1,1): rails(P+N*q*(e-.15),N*q)
        for x,y,r in rounds:
            a=np.linspace(0,2*np.pi,49 if fine else 25); lathe(g,[(r-.6,top-.75),(r,top-.38),(r,top+.10),(r-.3,top+.101)],36,I['concrete'],c=(x,y,0),smooth=False); g.add([(x,y,top+.01)]+[(x+r*np.cos(k),y+r*np.sin(k),top+.01) for k in a[:-1]],[[0,i,i%(len(a)-1)+1] for i in range(1,len(a))],None,I['greypaver'],.5); [pile((x+(r-2.)*np.cos(k),y+(r-2.)*np.sin(k))) for k in np.arange(8)*np.pi/4]; K=[k for k in a[:-1] if min(np.hypot(*(P-[x+r*np.cos(k),y+r*np.sin(k)]).T))>e+.2]; E=np.array([(x+(r-.15)*np.cos(k),y+(r-.15)*np.sin(k)) for k in K]); M_=np.array([(np.cos(k),np.sin(k)) for k in K]); J=[0]+[i+1 for i in range(len(E)-1) if np.hypot(*(E[i+1]-E[i]))>2.6]+[len(E)]
            [(lambda Q,m:[extrude(g,np.array([(-.07,0),(.07,0),(.07,.8),(-.02,1.05),(-.22,1.14),(-.24,1.02),(-.1,.95),(-.07,.78)]),.07,I['satinsteel'],rnd=.5,T=frame((*p,top+.1),(*u,0),(u[1],-u[0],0),(0,0,1))) for p,u in zip(Q,m)]+[tube(g,[(*(p+u*o),top+.1+h) for p,u in zip(Q,m)],.04,'satinsteel',5) for h,o in((.42,0),(.72,0),(1.08,-.2)) if len(Q)>1])(E[i:j],M_[i:j]) for i,j in zip(J[:-1],J[1:])]
        for x,y,a,l in shelters:
            W=T((x,y,top),rz=np.radians(a)); k=max(2,int(l/1.5)); q=lambda c,z_,m_='duskpaint':box(g,c,z_,0,I[m_],.5,T=W); [q((-l/2+l*i/k,v,1.3),(.14,.14,2.6)) for i in range(k+1) for v in(-1.1,1.1)]; q((0,0,2.66),(l+.5,2.7,.14)); q((0,0,2.75),(l+.2,2.4,.05),'postgrey'); [q((0,v,z_),(l,.08,.10)) for v in(-1.1,1.1) for z_ in(.9,1.8)]; [q((-l/2+l*(i+.5)/k,1.12,1.35),(l/k-.2,.02,.8),'aquaglass') for i in range(k)]; q((0,.75,.45),(l-.6,.45,.07),'decking')
    F,N=both(make); return F,N,[pt('odbridge',float(line[len(line)//2][0]),float(line[len(line)//2][1]),top+1.3)]
MAKE=dict(octolight=octolight,hornrow=hornrow,snail=snail,compass=compass,patches=patches,namestone=namestone,strawwraps=strawwraps,turtlewarship=turtlewarship,panokseon=panokseon,quaycanopies=quaycanopies,camellia=camellia,exhibithall=lighthall,excursion=excursion,causeway=causeway,bluebridge=bluebridge)
