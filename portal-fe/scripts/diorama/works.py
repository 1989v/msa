"""Stonework of a precinct: sunken ponds and channels with their banks, railings, bridges, platforms in front of halls, chimneys, court stones.
Makers follow landmarks.py: local axes front = -Y, x right, z up, metres, returning (far, near, parts)."""
import cv2, numpy as np, hanok as H
from kit import *
from parts import I
FR=(0,-1.,0)
pt=lambda k,x,y,z,n=FR:(k,np.array([x,y,z],float),np.asarray(n,float))
def beam(g,a,b,w,h,mat):
    """square bar between two points"""
    a,b=np.asarray(a,float),np.asarray(b,float); d=b-a; L=np.linalg.norm(d); y=d/L; x=np.cross(y,(0,0,1.)); x/=np.linalg.norm(x); z=np.cross(x,y); box(g,(0,0,0),(w,L,h),0,I[mat],T=frame((a+b)/2,x,y,z))
def octo(g,a,b,r,mat,n=8):
    a,b=np.asarray(a,float),np.asarray(b,float); d=b-a; L=np.linalg.norm(d); z=d/L; x=np.cross(z,(0,0,1.)); x/=np.linalg.norm(x); m=M(); lathe(m,[(r,0),(r,L)],n,I[mat],cap=False,rot=np.pi/n,smooth=False); g.merge(m,frame(a,x,np.cross(z,x),z))
def along(p,step):
    """points at even spacing on every leg of a path, corners included; each with the direction of its leg"""
    p=np.asarray(p,float); o=[]
    for a,b in zip(p[:-1],p[1:]): n=max(1,int(round(np.linalg.norm(b-a)/step))); o+=[(a+(b-a)*i/n,(b-a)/np.linalg.norm(b-a)) for i in range(n)]
    return o+[(p[-1],o[-1][1])]
def rail(g,p,h=.95,step=1.9,mat='stone',fine=False):
    """railing on a path (x, y, z of the floor). Stone: posts with rounded heads, lotus struts and an eight-sided bar. Red: timber with three bars"""
    P_=along(p,step)
    if mat!='stone':
        for q,d in P_: box(g,q+[0,0,h/2],(.10,.10,h),0,I[mat])
        for (a,_),(b,_) in zip(P_[:-1],P_[1:]): [beam(g,a+[0,0,h*k],b+[0,0,h*k],.06,.07,mat) for k in((.12,.5,.92) if fine else (.5,.92))]
        return
    for q,d in P_:
        a=np.arctan2(d[1],d[0]); box(g,q+[0,0,h*.42],(.21,.21,h*.84),0,I['stone'],T=None) if abs(np.sin(2*a))<.1 else box(g,(0,0,h*.42),(.21,.21,h*.84),0,I['stone'],T=T(q,rz=a)); lathe(g,[(.08,0),(.125,.06),(.12,.17),(.04,.24)] if fine else [(.10,0),(.12,.12),(.04,.22)],8 if fine else 5,I['stone'],c=q+[0,0,h*.84])
    for (a,_),(b,_) in zip(P_[:-1],P_[1:]):
        octo(g,a+[0,0,h*.66],b+[0,0,h*.66],.075,'stone',8 if fine else 4); beam(g,a+[0,0,.05],b+[0,0,.05],.24,.14,'stone')
        if np.linalg.norm(b-a)>1.2: m=(a+b)/2; lathe(g,[(.10,.1),(.05,h*.32),(.12,h*.58)],6 if fine else 4,I['stone'],c=m)
def flight(g,c,y,z,wd,h,sides=True,W=np.eye(4)):
    """stone steps running down to the front from (c, y) at height z+h"""
    m=max(2,int(round(h/.17)))
    for k in range(m): zz=h*(1-(k+1)/(m+1)); box(g,(c,y-.17-.33*k,z+zz/2-.1),(wd,.35,zz+.2),0,I['stone'],T=W)
    for s in(-1,1) if sides else (): extrude(g,np.array([(0,-.1),(.33*(m+.7),-.1),(.33*(m+.7),.12),(0,h+.05)]),.32,I['stone'],T=W@T((0,0,z))@frame((c+s*(wd/2+.16),y,0),(0,-1,0),(1,0,0),(0,0,1)))
def fore(g,h,f,fine=False):
    """platform in front of a hall: half width w, depth d, height h, steps [[x, width]…] in front, side steps, railing"""
    t=H.tiers(h)[0]; y0=-(h.d/2+(t.cor-.55)); w,d,z=f['w'],f['d'],f['h']; W=np.eye(4)
    H.ashlar(g,W,-w+.08,w-.08,y0-d+.08,y0+.1,-2.4,z-.2); H.ashlar(g,W,-w,w,y0-d,y0+.1,z-.2,z,'stone','slab')
    for x,wd in f.get('steps',[[0,3.6]]): flight(g,x,y0-d,0,wd,z)
    if f.get('side'): [flight(g,0,0,0,f['side'],z,W=T((s*w,y0-d*.45,0),rz=s*np.pi/2)) for s in(-1,1)]
    if f.get('rail'):
        st=sorted((x-wd/2-.2,x+wd/2+.2) for x,wd in f.get('steps',[[0,3.6]])); e=.18; q=[(-w+e,y0-d*.02,z),(-w+e,y0-d+e,z)]; runs=[]
        for a,b in st: q.append((a,y0-d+e,z)); runs.append(q); q=[(b,y0-d+e,z)]
        q+=[(w-e,y0-d+e,z),(w-e,y0-d*.02,z)]; runs.append(q); [rail(g,r_,.72 if f['rail']!='stone' else .95,1.5,f['rail'],fine) for r_ in runs if np.linalg.norm(np.subtract(r_[-1],r_[0]))>.4]
    return [('woldae',np.array([w*.55,y0-d,z*.55]),np.array(FR))]
def bridge(l=13.,w=10.,deep=1.7,arches=2,camber=.35,railing='stone',thick=.6,lanes=True,arch=None):
    """deck along y. With arches the sides are solid masonry; without, a slab on stone piers"""
    def make(fine):
        S=H.Scene(); g=S.g('far' if not fine else 'bridge'); n=9; Y=np.linspace(-l/2,l/2,n); Z=.06+camber*(1-(2*Y/l)**2); W=T(rz=np.pi/2)   # profile axis u runs along +y
        if arches:
            pr=[(-l/2,-deep)]; a_=(l-2.4)/arches; aw=arch or a_*.80
            for i in range(arches): c=-l/2+1.2+a_*(i+.5); hh=min(aw/2,deep*.86); t=np.linspace(np.pi,0,9); pr+=[(c+np.cos(t_)*aw/2,-deep+np.sin(t_)*hh) for t_ in t]
            pr+=[(l/2,-deep)]+[(y,z-.02) for y,z in zip(Y[::-1],Z[::-1])]; m=M(); extrude(m,np.array(pr),w,I['ashlar'],T=W); import place as PL; PL.metric(m); g.merge(m)
        else:
            m=M(); extrude(m,np.r_[np.c_[Y,Z-thick],np.c_[Y,Z-.02][::-1]],w,I['ashlar'],T=W); import place as PL; PL.metric(m); g.merge(m); k=max(1,int(l/4))
            for i in range(k): y=-l/2+l*(i+1)/(k+1); [box(g,(x,y,-deep/2-.1),(.6,.5,deep),0,I['stone']) for x in np.linspace(-w/2+.5,w/2-.5,max(2,int(w/1.8)))]
        X=np.array([-w/2,-w*.16,w*.16,w/2]) if lanes and w>6 else np.array([-w/2,w/2]); 
        for a,b,up in [(X[i],X[i+1],.10 if len(X)==4 and i==1 else 0) for i in range(len(X)-1)]:
            grid(g,np.stack([np.c_[np.full(n,a),Y,Z+up],np.c_[np.full(n,b),Y,Z+up]],0),I['slab'],uv=np.stack([np.c_[np.full(n,a),Y],np.c_[np.full(n,b),Y]]),smooth=False,flip=False)
            if up: [grid(g,np.stack([np.c_[np.full(n,x),Y,Z],np.c_[np.full(n,x),Y,Z+up]],0),I['stone'],smooth=False,flip=x>0) for x in(a,b)]
        for s in(-1,1) if railing else (): rail(g,np.c_[np.full(n,s*(w/2-.2)),Y,Z],1.0,1.25 if n<3 else 1.6,railing,fine)
        return S
    F=make(False); return F,make(True),[pt('dongjaseokju',w/2-.2,-l*.2,.75+camber*.8,(1,0,0))]*bool(railing)+([pt('hongye',w/2,-l/2+1.2+(l-2.4)/arches*.5,-.3,(1,0,0))] if arches else [])
def footbridge(l=32.,w=1.65,rise=1.9,deep=1.2,mat='white'):
    """arched timber bridge along y"""
    def make(fine):
        S=H.Scene(); g=S.g('far' if not fine else 'bridge'); n=17; Y=np.linspace(-l/2,l/2,n); z=lambda y:.15+rise*(1-(2*y/l)**2); P_=np.c_[Y*0,Y,z(Y)]
        grid(g,np.stack([P_+[-w/2,0,0],P_+[w/2,0,0]],0),I['pine'],smooth=False); grid(g,np.stack([P_+[-w/2,0,-.1],P_+[w/2,0,-.1]],0),I['pine'],smooth=False,flip=True)
        for s in(-1,1):
            for dz,h in((-.17,.30),(.42,.05),(.88,.08)): sweep(g,[(-.05,-h/2),(.05,-h/2),(.05,h/2),(-.05,h/2)],P_+[s*w/2,0,dz],I[mat])
            for y in np.linspace(-l/2,l/2,int(l/1.6)+1): box(g,(s*w/2,y,z(y)+.42),(.09,.09,.95),0,I[mat])
        for y in np.arange(-l/2+3,l/2-2.9,(l-6)/7): [box(g,(s*w*.42,y,(z(y)-deep)/2-.05),(.18,.18,z(y)+deep),0,I[mat]) for s in(-1,1)]; box(g,(0,y,z(y)-.35),(w,.14,.16),0,I[mat])
        return S
    return make(False),make(True),[pt('dongjaseokju',w/2,-l*.2,rise*.8+.9,(1,0,0))]
def smoke(g,c,s=.17):
    lathe(g,[(s,0),(s*1.05,.30),(s*.85,.34)],6,I['tile'],c=c); lathe(g,[(s*1.3,.34),(s*.9,.44),(s*.2,.56)],6,I['tile'],c=c)
def chimney(r=.88,h=2.6,sides=6):
    """brick chimney with pictures set in lime, small tiled roof and clay smoke pots"""
    S=H.Scene(); g=S.g('far'); n=sides; ph=np.pi/n; ap=r*np.cos(np.pi/n); lathe(g,[(r*1.12,-.8),(r*1.12,.22)],n,I['stone'],smooth=False,rot=ph)
    for k in range(n):
        a=k*2*np.pi/n; W=T(rz=a); s=r*np.sin(np.pi/n); quad=lambda x0,x1,z0,z1,o,m,uv=None:g.add(np.array([(x0,-ap-o,z0),(x1,-ap-o,z0),(x1,-ap-o,z1),(x0,-ap-o,z1)])@W[:3,:3].T,[[0,1,2,3]],[uv or [(x0,z0),(x1,z0),(x1,z1),(x0,z1)]],I[m])
        quad(-s,s,.22,h,0,'brickred'); quad(-s*.72,s*.72,h*.34,h*.80,.015,'plaster'); quad(-s*.60,s*.60,h*.38,h*.76,.025,'brickwall'); quad(-s*.70,s*.70,h*.12,h*.27,.015,'brickwall'); quad(-s*.70,s*.70,h*.85,h*.95,.015,'plaster')
    lathe(g,[(r*1.02,h),(r*1.30,h+.10),(r*1.32,h+.16)],n,I['wood'],smooth=False,rot=ph,cap=False); lathe(g,[(r*1.36,h+.14),(r*.9,h+.38),(r*.42,h+.62)],n,I['tile'],smooth=False,rot=ph); [smoke(g,(x*r*.22,y*r*.22,h+.58)) for x,y in((-1,-1),(1,-1),(1,1),(-1,1))]
    return S,None,[pt('gulttuk',0,-ap,h*.6)]
def screen(w=3.81,d=.65,h=2.36):
    """wide brick chimney standing out of a wall, its face a picture in clay"""
    S=H.Scene(); g=S.g('far'); H.ashlar(g,np.eye(4),-w/2-.1,w/2+.1,-d-.1,.1,-.8,.28); H.ashlar(g,np.eye(4),-w/2,w/2,-d,0,.28,h,'brickred','brickred'); q=lambda x0,x1,z0,z1,o,m:g.add([(x0,-d-o,z0),(x1,-d-o,z0),(x1,-d-o,z1),(x0,-d-o,z1)],[[0,1,2,3]],[[(x0,z0),(x1,z0),(x1,z1),(x0,z1)]],I[m]); q(-w*.42,w*.42,.75,1.85,.02,'plaster'); q(-w*.40,w*.40,.79,1.81,.03,'orange')
    import landmarks as L; L.pitched(g,w,d,h,.34,'tile',.22,T((0,-d/2,0))); [smoke(g,(-w*.40+w*.8*i/9,-d/2,h+.30),.12) for i in range(10)]; return S,None,[pt('gulttuk',0,-d,1.3)]
def steps_garden(w=30.,rows=((2.2,.75),(2.2,.7),(2.3,.7),(4.,.65)),chimneys=(),behind=0.,fall=0.):
    """planted stone terraces climbing to the back, and the bank behind them easing down to the ground over `behind` metres by `fall`"""
    S=H.Scene(); g=S.g('far'); y=z=0; at=[]
    for d,h in rows: at.append((y+d*.62,z+h)); H.ashlar(g,np.eye(4),-w/2,w/2,y,y+d+.4,-.8,z+h-.02,'ashlar','lawn'); H.ashlar(g,np.eye(4),-w/2-.04,w/2+.04,y-.05,y+.38,z+h-.18,z+h+.02,'stone','stone'); y+=d; z+=h
    if behind:
        u=np.linspace(-1,1,13); t=np.linspace(0,1,7); X,Tt=np.meshgrid(u,t,indexing='ij'); e=np.clip((np.abs(X)-.8)/.2,0,1); k=(1-(3*Tt**2-2*Tt**3))*(1-(3*e**2-2*e**3)*Tt**.5); grid(g,np.stack([X*(w/2+behind*.5*Tt),y+.35+behind*Tt,z-.03-fall*(1-k)-.25*(1-k)],-1),I['lawn'])
    P=[pt('hwagye',w*.3,0,rows[0][1]*.6)]
    for x,i in chimneys:
        c=chimney(); g.merge(c[0].g('far'),T((x,*at[i]))); P=P if len(P)>1 else P+[pt('gulttuk',x,at[i][0]-.8,at[i][1]+1.6)]
    return S,None,P
def spirit_way(l=40.,w=2.4):
    """the way of the ancestral spirits across a terrace: dark bricks between kerbs of light stone"""
    S=H.Scene(); g=S.g('far'); n=int(l/.42); m=int(w/.42)
    for s in(-1,1): box(g,(s*(w/2+.13),0,.02),(.26,l,.12),0,I['stone'])
    box(g,(0,0,-.02),(w,l,.12),0,I['tile'])
    for i in range(1,n): box(g,(0,-l/2+l*i/n,.041),(w,.02,.006),0,I['stone'])
    for i in range(1,m): box(g,(-w/2+w*i/m,0,.041),(.02,l,.006),0,I['stone'])
    return S,None,[('sinro',np.array([0,-l*.3,.1]),np.array([0,0,1.]))]
def ranks(a=6.4,l=44.,n=12):
    """two rows of rank stones beside the royal way"""
    S=H.Scene(); g=S.g('far')
    for s in(-1,1):
        for i in range(n): y=l/2-l*i/(n-1); box(g,(s*a,y,.10),(.62,.46,.24),0,I['stone']); box(g,(s*a,y,.62),(.34,.22,.90),0,I['granite'])
    return S,None,[pt('pumgyeseok',a,-l/2,.8)]
def haetae(h=1.75,base=1.45):
    """seated guardian beast on a pedestal"""
    import landmarks as L
    def make(tris):
        S=H.Scene(); g=S.g('far'); H.ashlar(g,np.eye(4),-1.05,1.05,-1.5,1.5,-.6,.35,'granite','granite'); H.ashlar(g,np.eye(4),-.82,.82,-1.25,1.25,.35,base-.18,'granite','granite'); H.ashlar(g,np.eye(4),-.95,.95,-1.4,1.4,base-.18,base,'granite','granite'); return S
    S=make(0); g=S.g('far'); a=h/1.75
    n=48; ax=np.linspace(-1.25,1.25,n); Z=np.linspace(-.05,1.95,n); X,Y,Zz=np.meshgrid(ax,ax,Z,indexing='ij'); d=np.full(X.shape,9.)
    def ball(c,r,k=.12):
        nonlocal d; c,r=np.array(c,float),np.broadcast_to(np.array(r,float),3); q=np.sqrt(((X-c[0])/r[0])**2+((Y-c[1])/r[1])**2+((Zz-c[2])/r[2])**2); e=(q-1)*r.min(); h_=np.clip(.5+.5*(d-e)/k,0,1); d=d*(1-h_)+e*h_-k*h_*(1-h_)
    ball((0,.45,.52),(.52,.62,.50)); ball((0,-.05,.86),(.44,.50,.62)); ball((0,-.42,1.38),(.43,.42,.40)); ball((0,-.80,1.28),(.30,.24,.22),.07); ball((0,-.74,1.06),(.24,.20,.09),.04); ball((0,-.30,1.72),(.13,.16,.10),.06)
    for s in(-1,1): ball((s*.30,-.50,.42),(.17,.19,.46),.06); ball((s*.30,-.72,.08),(.20,.28,.12),.05); ball((s*.44,.30,.30),(.24,.46,.32),.07); ball((s*.46,-.12,.08),(.18,.30,.12),.05); ball((s*.20,-.78,1.47),.085,.02); ball((s*.38,-.28,1.52),(.09,.12,.14),.04)
    ball((0,1.02,.62),(.16,.16,.42),.08); q=type('Q',(),dict(d=d,h=np.array([ax[1]-ax[0],ax[1]-ax[0],Z[1]-Z[0]]),lo=np.array([ax[0],ax[0],Z[0]]))); m=L.solid(q,None,'granite',2600); g.merge(m,T((0,0,base),s=a)); return S,None,[pt('haetae',0,-.8*a,base+1.2*a)]
def court(w=29.7,l=48.7,h=.62,way=7.):
    """long stone platform in front of a main gate, railed on three sides, the royal way along its middle; the gate stands at its back edge"""
    def make(fine):
        S=H.Scene(); g=S.g('far' if not fine else 'court'); W=np.eye(4); H.ashlar(g,W,-w/2,w/2,-l,0,-1.2,h-.2); H.ashlar(g,W,-w/2-.08,w/2+.08,-l-.08,0,h-.2,h,'stone','court'); grid(g,np.array([[(-way/2,-l,h+.08),(-way/2,0,h+.08)],[(way/2,-l,h+.08),(way/2,0,h+.08)]]),I['slab'],uv=np.array([[(-way/2,-l),(-way/2,0)],[(way/2,-l),(way/2,0)]]),smooth=False,flip=False)
        for c,wd in((0,way),(-w*.32,3.4),(w*.32,3.4)): flight(g,c,-l,0,wd,h)
        e=.35
        for s in(-1,1): rail(g,[(s*(w/2-e),-.6,h),(s*(w/2-e),-l+e,h),(s*(w*.32+2.1),-l+e,h)],1.05,1.95,'stone',fine); rail(g,[(s*(w*.32-2.1),-l+e,h),(s*(way/2+.5),-l+e,h)],1.05,1.95,'stone',fine)
        return S
    return make(False),make(True),[pt('woldae',w*.42,-l,h*.6),pt('dongjaseokju',w/2-.35,-l*.6,h+.7,(1,0,0))]
def straw(w=2.4,col=2.3,base=.35,r=2.35,h=1.75):
    """round straw roof on four posts, an eight-sided frame under it"""
    def make(fine):
        S=H.Scene(); g=S.g('far' if not fine else 'straw'); a=w/2; H.ashlar(g,np.eye(4),-a-.55,a+.55,-a-.55,a+.55,-.8,base,'stone','slab'); z=base+col; n=28 if fine else 16
        for x in(-a,a):
            for y in(-a,a): lathe(g,[(.15,0),(.14,.12)],8,I['stone'],c=(x,y,base)); lathe(g,[(.11,.1),(.10,col)],10 if fine else 6,I['red'],c=(x,y,base),cap=False)
        for t in range(4): W=T(rz=t*np.pi/2); box(g,(0,-a,z-.10),(w,.13,.22),0,I['green'],T=W); box(g,(0,-a,base+.52),(w,.07,.07),0,I['green'],T=W); box(g,(0,-a,base+.30),(w,.04,.26),0,I['green'],T=W); [box(g,(x,-a,base+.28),(.06,.06,.5),0,I['red'],T=W) for x in np.linspace(-a,a,6)[1:-1]]
        for t in range(8): W=T(rz=t*np.pi/4); box(g,(0,-a*1.12,z+.08),(a*.95,.13,.16),0,I['greendk'],T=W)
        for t in range(n if fine else 0): b=2*np.pi*t/n; beam(g,(np.cos(b)*.3,np.sin(b)*.3,z+.62),(np.cos(b)*(r-.12),np.sin(b)*(r-.12),z+.04),.08,.08,'pine')
        lathe(g,[(.25,z+.55),(r-.05,z-.02)],n,I['pine'],cap=False); lathe(g,[(r-.06,z-.05),(r,z+.10),(r*.985,z+.30),(r*.90,z+.52),(r*.66,z+h*.62),(r*.38,z+h*.86),(.16,z+h)],n,I['thatch']); lathe(g,[(.20,z+h-.06),(.17,z+h+.16),(.02,z+h+.30)],10,I['thatch']); return S
    return make(False),make(True),[pt('choga',0,-r*.8,base+col+h*.4),pt('gidung',w/2,-w/2-.12,base+1.2),pt('gyeja',0,-w/2-.05,base+.5)]
def awning(w=14.,d=2.6,h=3.1,drop=.5,n=6):
    """sheet-copper shade on slender posts along the front of a hall; its back edge meets the eaves"""
    S=H.Scene(); g=S.g('far'); a=w/2
    for x in np.linspace(-a+.2,a-.2,n): lathe(g,[(.14,0),(.11,.16)],8,I['stone'],c=(x,-d+.25,0)); lathe(g,[(.075,.1),(.07,h-drop)],8,I['pine'],c=(x,-d+.25,0),cap=False); beam(g,(x,-d,h-drop+.05),(x,0,h),.07,.10,'pine')
    for y,z in((-d+.25,h-drop),(-.1,h-.05)): box(g,(0,y,z),(w,.10,.14),0,I['pine'])
    m=int(w/.55); X=np.linspace(-a,a,m+1); grid(g,np.stack([np.c_[X,np.full(m+1,-d-.15),np.full(m+1,h-drop+.12)],np.c_[X,0*X+.1,np.full(m+1,h+.13)]]),I['copper'],smooth=False,flip=False); grid(g,np.stack([np.c_[X,np.full(m+1,-d-.15),np.full(m+1,h-drop+.08)],np.c_[X,0*X+.1,np.full(m+1,h+.09)]]),I['pine'],smooth=False,flip=True); [beam(g,(x,-d-.15,h-drop+.13),(x,.1,h+.14),.05,.05,'copper') for x in X]; box(g,(0,-d-.15,h-drop+.05),(w,.05,.16),0,I['copper'])
    return S,None,[pt('chayang',w*.2,-d,h-drop+.1)]
def stone_gate(w=2.3,h=2.35,t=.62,d=.42):
    """a doorway cut from one slab, rounded at its upper corners, set in a wall"""
    S=H.Scene(); g=S.g('far'); a=np.linspace(0,np.pi/2,6); r=.28; o=[(-w/2,-.2),(-w/2,h-r)]+[(-w/2+r-r*np.cos(b),h-r+r*np.sin(b)) for b in a[1:]]+[(w/2-r+r*np.sin(b),h-r+r*np.cos(b)) for b in a]+[(w/2,-.2)]; e=w/2-t*.62; k=.16
    p=o+[(e,-.2),(e,h-t-k)]+[(e-k+k*np.cos(b),h-t-k+k*np.sin(b)) for b in a[1:]]+[(-e+k-k*np.sin(b),h-t-k+k*np.cos(b)) for b in a]+[(-e,-.2)]; extrude(g,np.array(p),d,I['granite']); return S,None,[pt('dolmun',0,-d/2,h-t/2)]
def octagon(rows,g,mat,W=np.eye(4)):
    """eight-sided stone turned from (radius, height) pairs"""
    m=M(); lathe(m,[(r/np.cos(np.pi/8),z) for r,z in rows],8,I[mat],rot=np.pi/8,smooth=False); g.merge(m,W)
def tower8(h=6.5):
    """octagonal seven-storey stone pagoda on a tall moulded foot, its first storey swelling like a jar"""
    S=H.Scene(); g=S.g('far'); octagon([(0,0),(1.62,0),(1.62,.22),(1.30,.24),(1.30,.62),(1.42,.64),(1.42,.76),(1.02,.80),(1.02,1.16),(1.20,1.20),(1.24,1.34),(1.02,1.42),(.80,1.50),(.92,1.62),(1.00,1.86),(.98,2.16),(.80,2.42),(.66,2.50)],g,'stone'); z=2.46; r=.66
    for i in range(7):
        k=1-.075*i; b=.30*k+.06; octagon([(r*k*.93,z),(r*k*.93,z+b),(r*k*1.05,z+b+.04),(r*k*1.46,z+b+.07),(r*k*1.50,z+b+.13),(r*k*1.12,z+b+.24),(r*k*.80,z+b+.30)],g,'stone'); z+=b+.28
    octagon([(.36,z),(.40,z+.10),(.16,z+.16),(.24,z+.36),(.10,z+.56),(.03,z+.78),(0,z+.80)],g,'stone')
    return S,None,[pt('tapsin',.8,-.4,2.0),pt('okgaeseok',.9,-.35,2.9),pt('sangnyun',.1,-.1,z+.3)]
def observatory(w=2.9,d=2.3,h=2.2):
    """palace observatory: a square granite stand with steps on one side, a stone railing and a block for the instrument on top"""
    S=H.Scene(); g=S.g('far'); H.ashlar(g,np.eye(4),-w/2-.25,w/2+.25,-d/2-.25,d/2+.25,-.8,.16,'stone','stone'); H.ashlar(g,np.eye(4),-w/2,w/2,-d/2,d/2,.16,h,'ashlar','slab'); H.ashlar(g,np.eye(4),-w/2-.06,w/2+.06,-d/2-.06,d/2+.06,h,h+.16,'stone','slab'); top=h+.16
    for x,y in((-1,-1),(1,-1),(1,1),(-1,1),(0,-1),(0,1),(1,0)): box(g,(x*(w/2-.08),y*(d/2-.08),top+.36),(.16,.16,.72),0,I['stone'])
    for a,b in(((-1,-1),(1,-1)),((1,-1),(1,1)),((1,1),(-1,1))): a,b=np.array(a)*(w/2-.08,d/2-.08),np.array(b)*(w/2-.08,d/2-.08); beam(g,(*a,top+.52),(*b,top+.52),.10,.12,'stone')
    box(g,(.1,0,top+.42),(.62,.52,.84),0,I['stone']); n=8
    for i in range(n): z=top*(1-(i+.5)/n); box(g,(-w/2-.16-.30*i,0,z/2-.2),(.34,1.0,z+.4),0,I['stone'])
    return S,None,[pt('gwancheondae',w/2-.3,-d/2,h*.6),pt('dongjaseokju',w/2-.1,-d/2,top+.5)]
def windstone(h=2.28):
    """stone stand for a wind streamer: a square table base carrying an eight-sided shaft, with its pole and pennant"""
    S=H.Scene(); g=S.g('far'); H.ashlar(g,np.eye(4),-.75,.75,-.75,.75,-.5,.10,'stone','stone'); box(g,(0,0,.52),(.80,.80,.84),.03,I['stone']); box(g,(0,0,.92),(.94,.94,.12),.02,I['stone']); octagon([(.27,.96),(.25,h),(0,h)],g,'stone'); m=M(); lathe(m,[(.045,h-.1),(.03,h+3.4),(0,h+3.42)],6,I['wood']); g.merge(m)
    n=9; u=np.linspace(0,1,n); P=np.stack([np.stack([.04+1.5*u,.10*np.sin(u*7),h+3.2-.30*u**1.5+s*(.14-.06*u)],-1) for s in(-1,1)],0); grid(g,P,I['canvas']); grid(g,P,I['canvas'],flip=True); return S,None,[pt('punggidae',.3,-.3,1.5)]
def placenta():
    """royal placenta chamber: a stone jar under an eight-sided roof inside an eight-sided railing, and its stele on a stone tortoise"""
    S=H.Scene(); g=S.g('far'); octagon([(0,.02),(2.35,.02),(2.35,.30),(0,.30)],g,'stone'); octagon([(.95,.30),(.95,.55),(.62,.60),(.80,.95),(.86,1.25),(.70,1.62),(.60,1.70)],g,'stone'); octagon([(1.12,1.66),(1.16,1.80),(.70,2.10),(.24,2.30),(.20,2.44),(.27,2.56),(.10,2.74),(0,2.78)],g,'stone')
    c=np.array([[2.08*np.cos(np.pi/4*i),2.08*np.sin(np.pi/4*i)] for i in range(8)])
    for i in range(8): a,b=c[i],c[(i+1)%8]; box(g,(*a,.78),(.22,.22,1.0),0,I['stone']); beam(g,(*a,1.02),(*b,1.02),.14,.16,'stone'); beam(g,(*a,.62),(*b,.62),.10,.12,'stone')
    x=4.1; m=M(); lathe(m,[(0,-.2),(1.0,-.2),(1.05,.25),(.80,.55),(.45,.72),(0,.76)],14,I['stone'],sy=1.35); g.merge(m,T((x,0,0))); box(g,(x,-1.45,.52),(.42,.52,.40),.08,I['stone']); box(g,(x,0,1.62),(.95,.24,1.80),.02,I['marble']); box(g,(x,0,2.72),(1.12,.36,.52),.12,I['marble'])
    return S,None,[pt('taesil',.6,-.6,1.2),pt('bisin',x,-.13,1.7),pt('guibu',x,-1.2,.5)]
def red_gate(w=4.6,h=6.4):
    """gate without leaves before a sacred place: two tall red posts on stone feet, two bars, a row of red arrows and a trident at the middle"""
    S=H.Scene(); g=S.g('far'); r=.17
    for s in(-1,1): lathe(g,[(.36,-.3),(.36,.18),(.27,.34)],8,I['stone'],c=(s*w/2,0,0),rot=np.pi/8,smooth=False); lathe(g,[(r,.3),(r*.86,h),(r*.5,h+.08),(0,h+.14)],14,I['red'],c=(s*w/2,0,0))
    for z in(h-.42,h-1.42): beam(g,(-w/2-.42,0,z),(w/2+.42,0,z),.13,.17,'red')
    n=int(round((w-.5)/.31))|1
    for i in range(n):
        x=(i-(n-1)/2)*(w-.5)/(n-1); t=h+.62 if i!=n//2 else h+.95; lathe(g,[(.030,h-1.72),(.030,t)],6,I['red'],c=(x,0,0)); lathe(g,[(.062,t-.02),(.02,t+.10),(0,t+.24)],6,I['red'],c=(x,0,0))
    for s in(-1,1): octo(g,(0,0,h+.40),(s*.24,0,h+.62),.028,'red',6); lathe(g,[(.026,h+.60),(.026,h+.95)],6,I['red'],c=(s*.24,0,0)); lathe(g,[(.055,h+.93),(0,h+1.14)],6,I['red'],c=(s*.24,0,0))
    a=np.linspace(0,2*np.pi,25)[:-1]
    for k,m in((1,'red'),(-1,'blue')): extrude(g,np.r_[[(np.cos(t)*.27,np.sin(t)*.27) for t in np.linspace(0 if k>0 else np.pi,np.pi if k>0 else 2*np.pi,13)]],.09,I[m],T=frame((0,0,h-.92),(1,0,0),(0,1,0),(0,0,1)))
    return S,None,[pt('hongsal',w*.22,-.05,h+.1)]
def dismount(h=1.35,w=.62):
    """stone that bids riders dismount, borne on the backs of two crouching beasts"""
    S=H.Scene(); g=S.g('far'); box(g,(0,0,.04),(1.7,1.15,.24),0,I['stone'])
    for s in(-1,1):
        x=s*.40; ball(g,(x,.10,.42),.33,'granite',(.82,1.25,.86),14); ball(g,(x,-.34,.62),.23,'granite',(1,.95,1),12); ball(g,(x,-.55,.55),.12,'granite',(1.1,.8,.7),10)
        for y in(-.36,.38): octo(g,(x-.13,y,.16),(x-.11,y*.9,.42),.075,'granite',8); octo(g,(x+.13,y,.16),(x+.11,y*.9,.42),.075,'granite',8)
        [ball(g,(x+e*.14,-.30,.80),.06,'granite',n=8) for e in(-1,1)]
    box(g,(0,.05,.80),(1.42,.72,.20),0,I['stone']); box(g,(0,.05,.90+h/2),(w,.20,h),.02,I['granite']); box(g,(0,.05,.90+h+.04),(w*.86,.18,.10),0,I['granite'])
    return S,None,[pt('hamabi',0,-.08,.9+h*.55)]
def boulder(r=2.6,h=1.9,seed=3):
    """a smooth rock whose top has been cut level, a channel worked round it"""
    g_=np.random.default_rng(seed); S=H.Scene(); g=S.g('far'); n=20; b=np.linspace(0,2*np.pi,n+1); k=1+.16*np.interp(b,np.linspace(0,2*np.pi,8),np.r_[(q:=g_.normal(size=7)),q[:1]]); V=np.array([np.c_[np.cos(b)*r*k*f*1.25,np.sin(b)*r*k*f*.85,np.full(n+1,h*z)] for f,z in((1.05,-.25),(1.,.25),(.93,.62),(.80,.90),(.56,1.),(.30,1.),(.02,1.))]); V[1:4,:,2]+=g_.normal(size=(3,n+1))*.05*h; V[:,-1]=V[:,0]; grid(g,V,I['granite'],smooth=True,flip=False)
    return S,None,[pt('soyoam',0,-r*.8,h*.5)]
def stairs(w=3.,h=1.6,run=None,rail=False,down=.5):
    """a flight of stone steps down from the edge of a court, a kerb on each side"""
    S=H.Scene(); g=S.g('b'); n=max(2,int(round(h/.18))); run=run or n*.32; d=run/n
    for i in range(n): z=-h*(i+1)/n; box(g,(0,-(i+.5)*d,z/1-.35),(w,d+.03,.70),0,I['stone'])
    for s in(-1,1): extrude(g,np.array([(.1,.06),(.1,-h-down),(-run-.3,-h-down),(-run-.3,-h+.12),(-run,-h+.16)]),.34,I['granite'],T=frame((s*(w/2+.17),0,0),(0,1,0),(-1,0,0),(0,0,1)))
    return S,None,[pt('gyedan',0,-run*.5,-h*.5)]
def lantern(h=3.1,base=1.5,kind='eight'):
    """stone lantern: lotus foot, eight-sided post, light chamber with four windows, roof stone and finial"""
    S=H.Scene(); g=S.g('lantern'); m=I['granite']; k=h/3.1; r=base/2; e=np.pi/8; box(g,(0,0,.09*k),(base*1.05,base*1.05,.24*k),0,I['stone']); L=lambda p,n=8,rot=e:lathe(g,[(a*r/.75,z*k) for a,z in p],n,m,rot=rot,smooth=False); L([(.62,.2),(.62,.34),(.46,.50),(.26,.60)]); L([(.19,.55),(.17,1.45)]); L([(.20,1.42),(.46,1.62),(.50,1.76),(.36,1.80)])
    for i in range(8):
        a=i*np.pi/4; c=np.array([np.cos(a),np.sin(a)])*.31*r/.75
        if i%2==0: box(g,(*(c*.86),2.06*k),(.03,.24*r/.75,.56*k),a,I['dark']); [box(g,(*(c+np.array([-np.sin(a),np.cos(a)])*s*.115*r/.75),2.06*k),(.07,.045,.56*k),a,m) for s in(-1,1)]
        else: box(g,(*c,2.06*k),(.07,.27*r/.75,.56*k),a,m)
    L([(.36,2.32),(.66,2.36),(.70,2.44),(.40,2.62),(.14,2.72)]); L([(.10,2.70),(.17,2.78),(.09,2.86),(.13,2.95),(.01,3.1)]); return S,None,[pt('seokdeung',0,-.45*k,2.06*k)]
def flagstones(h=3.95,gap=.75,w=.55,t=.42):
    """pair of stone pillars that held the pole of a temple banner"""
    S=H.Scene(); g=S.g('b'); m=I['granite']; box(g,(0,0,.05),(gap+2*t+.7,1.3,.3),0,I['stone'])
    for s in(-1,1): extrude(g,np.array([(-w/2,0),(w/2,0),(w/2*.86,h*.93),(w*.28,h),(-w*.28,h),(-w/2*.86,h*.93)]),t,m,T=frame((s*(gap/2+t/2),0,0),(0,1,0),(1,0,0),(0,0,1))); box(g,(s*(gap/2+.02),0,h*.86),(.06,.16,.34),0,I['dark'])
    return S,None,[pt('danggan',gap/2+t,-w/2,h*.6)]
def stupa(h=2.6,kind='bell',r=.62):
    """monk's stupa: eight-sided foot, bell or eight-sided body, roof stone and finial"""
    S=H.Scene(); g=S.g('b'); m=I['granite']; e=np.pi/8; box(g,(0,0,.08),(r*3.3,r*3.3,.24),0,I['stone']); k=h/2.6
    lathe(g,[(r*1.35,.18*k),(r*1.35,.36*k),(r*1.05,.52*k),(r*.86,.56*k),(r*.86,.74*k),(r*1.25,.92*k),(r*1.2,1.0*k)],8,m,rot=e,smooth=False)
    if kind=='bell': lathe(g,[(r*.78,.98*k),(r*.98,1.12*k),(r*1.0,1.45*k),(r*.82,1.78*k),(r*.40,1.92*k)],16,m); lathe(g,[(r*.36,1.9*k),(r*.46,2.02*k),(r*.2,2.16*k),(r*.3,2.3*k),(.01,2.6*k)],10,m)
    else: lathe(g,[(r*.86,.98*k),(r*.86,1.52*k)],8,m,rot=e,smooth=False); lathe(g,[(r*.9,1.5*k),(r*1.5,1.6*k),(r*1.55,1.7*k),(r*.9,1.94*k),(r*.3,2.04*k)],8,m,rot=e,smooth=False); lathe(g,[(r*.3,2.0*k),(r*.42,2.14*k),(r*.18,2.28*k),(r*.28,2.4*k),(.01,2.6*k)],10,m)
    return S,None,[pt('seungtap',0,-r,1.4*k)]
def cross_pillar(h=3.2,w=2.6,narrow=1.1):
    """stone pillar built of crossed blocks, broad at foot and head and narrow in the middle"""
    S=H.Scene(); g=S.g('b'); m=I['granite']; n=8; box(g,(0,0,-.2),(w*1.1,w*1.1,.44),0,I['stone'])
    for i in range(n): f=abs((i+.5)/n*2-1); L=narrow+(w-narrow)*f**1.15; z=h*(i+.5)/n; [box(g,(0,0,z),(L if a else L*.42,L*.42 if a else L,h/n-.015),0,m) for a in(0,1)]
    return S,None,[]
def tower9(h=15.,n=9,r=1.45):
    """octagonal nine-storey stone pagoda with a gilt bronze finial and wind bells on every corner"""
    S=H.Scene(); g=S.g('far'); octagon([(0,0),(r*2.1,0),(r*2.1,.28),(r*1.75,.30),(r*1.75,.95),(r*1.95,1.0),(r*1.95,1.16),(r*1.40,1.24),(r*1.28,1.95),(r*1.55,2.05),(r*1.62,2.25),(r*1.1,2.34)],g,'stone'); z=2.3; H_=(h-2.3)*.82; w=[1-.052*i for i in range(n)]; e=[(1.35 if i==0 else 1.)*w[i] for i in range(n)]; u=H_/sum(e)
    for i in range(n):
        k=r*w[i]; b=u*e[i]; octagon([(k*.86,z),(k*.86,z+b*.52),(k*.98,z+b*.56),(k*1.06,z+b*.62),(k*1.44,z+b*.66),(k*1.48,z+b*.76),(k*1.12,z+b*.90),(k*.84,z+b)],g,'stone')
        for j in range(8): a=np.pi/8+j*np.pi/4; lathe(g,[(.02,z+b*.62),(.055,z+b*.50),(.07,z+b*.44)],6,I['bronze'],c=(np.cos(a)*k*1.40,np.sin(a)*k*1.40,0))
        z+=b
    t=h-z; lathe(g,[(.40,z),(.48,z+t*.10),(.20,z+t*.16),(.36,z+t*.24),(.14,z+t*.30),(.30,z+t*.38),(.12,z+t*.44),(.25,z+t*.52),(.10,z+t*.58),(.19,z+t*.66),(.05,z+t*.74),(.05,z+t*.88),(.11,z+t*.93),(.01,z+t)],12,I['goldleaf']); return S,None,[pt('tapsin',0,-r*.9,3.0),pt('okgaeseok',.5,-r*1.4,2.3+u*.95),pt('sangnyun',0,-.3,z+t*.35)]
def stele(h=2.6,w=1.05,cap=.9):
    """memorial stone on a tortoise, crowned with a block carved in coiling dragons"""
    S=H.Scene(); g=S.g('far'); box(g,(0,0,.06),(1.9,2.7,.3),0,I['stone']); ball(g,(0,.05,.42),.95,'stone',(.86,1.12,.55),14)
    for x in(-1,1): [box(g,(x*.72,y,.30),(.34,.40,.26),0,I['stone']) for y in(-.62,.72)]
    octo(g,np.array([0,-.95,.55]),np.array([0,-1.32,1.0]),.24,'stone',10); ball(g,(0,-1.42,1.08),.27,'stone',(.9,1.15,.8)); box(g,(0,.05,1.02),(w*1.12,.55,.22),0,I['stone']); box(g,(0,.05,1.1+h/2),(w,.24,h),0,I['marble']); z=1.1+h
    box(g,(0,.05,z+cap*.32),(w*1.16,.36,cap*.64),0,I['stone']); ball(g,(0,.05,z+cap*.62),w*.52,'stone',(1.1,.36,.62),12); [ball(g,(s*w*.36,-.12,z+cap*.36),.17,'stone',(1.1,.7,.9)) for s in(-1,1)]; ball(g,(0,.05,z+cap*1.02),.11,'stone')
    return S,None,[pt('bisin',0,-.08,1.1+h*.5),pt('guibu',.3,-.8,.6)]
def ball(g,c,r,mat,k=(1,1,1),n=10):
    u=np.linspace(0,np.pi,n//2+1); v=np.linspace(0,2*np.pi,n+1); U,V=np.meshgrid(u,v,indexing='ij'); grid(g,np.stack([c[0]+r*k[0]*np.sin(U)*np.cos(V),c[1]+r*k[1]*np.sin(U)*np.sin(V),c[2]+r*k[2]*np.cos(U)],-1),I[mat],smooth=True,flip=True)
def lion_lantern(h=3.3):
    """stone lantern held up by two lions that stand breast to breast"""
    S=H.Scene(); g=S.g('lantern'); m=I['granite']; e=np.pi/8; box(g,(0,0,.02),(1.9,1.9,.3),0,I['stone']); lathe(g,[(.78,.15),(.78,.30),(.62,.46),(.44,.52),(.44,.58)],8,m,rot=e,smooth=False)
    for s in(-1,1):
        P=lambda x,z:np.array([s*x,0,z]); octo(g,P(.30,.95),P(.17,1.48),.155,'granite',10); ball(g,P(.32,.92),.19,'granite',(1,.95,1)); ball(g,P(.20,1.55),.165,'granite'); ball(g,P(.085,1.60),.085,'granite',(1.1,.8,.75)); [ball(g,np.array([s*.24,y,1.62]),.07,'granite') for y in(-.13,.13)]
        for y in(-.11,.11): octo(g,np.array([s*.30,y,.86]),np.array([s*.25,y*1.3,.60]),.075,'granite',8); octo(g,np.array([s*.15,y,1.40]),np.array([s*.08,y*1.1,1.84]),.055,'granite',8)
    lathe(g,[(.16,1.80),(.44,1.94),(.52,2.06),(.36,2.10)],8,m,rot=e,smooth=False)
    for i in range(8):
        a=i*np.pi/4; c=np.array([np.cos(a),np.sin(a)])*.34
        if i%2: box(g,(*c,2.38),(.08,.29,.58),a,m)
        else: box(g,(*(c*.86),2.38),(.03,.26,.58),a,I['dark']); [box(g,(*(c+np.array([-np.sin(a),np.cos(a)])*q*.12),2.38),(.08,.05,.58),a,m) for q in(-1,1)]
    lathe(g,[(.38,2.64),(.74,2.68),(.78,2.77),(.42,2.96),(.15,3.06)],8,m,rot=e,smooth=False); lathe(g,[(.1,3.04),(.18,3.12),(.1,3.2),(.01,3.34)],10,m); return S,None,[pt('seokdeung',0,-.5,2.4),pt('ssangsaja',.35,-.2,1.2)]
def lotus_basin(h=1.95,r=1.05):
    """stone basin cut as an open lotus on a narrow stem"""
    S=H.Scene(); g=S.g('b'); m=I['granite']; box(g,(0,0,.05),(1.9,1.9,.3),0,I['stone']); lathe(g,[(.72,.2),(.72,.36),(.52,.5),(.34,.56),(.30,.68),(.42,.80),(.60,.92),(.94,1.18),(1.06,1.50),(1.08,1.78),(1.0,1.95),(.92,1.95),(.90,1.70),(.6,1.5),(.01,1.46)],24,m)
    for k,(z,q,w) in enumerate(((1.28,.98,.40),(1.62,1.06,.44))):
        for i in range(8): a=(i+k*.5)*np.pi/4; ball(g,(np.cos(a)*q*.93,np.sin(a)*q*.93,z),.24,'granite',(.55 if abs(np.cos(a))>.7 else 1.,.55 if abs(np.sin(a))>.7 else 1.,.95),8)
    return S,None,[]
def iron_pole(h=22.,r=.24,n=30):
    """iron banner pole of stacked rings between two stone pillars"""
    S,_,P=flagstones(3.9,.62,.55,.42); g=S.g('b')
    for i in range(n): z=h*i/n; lathe(g,[(r*1.0,z),(r*1.0,z+h/n-.05),(r*1.10,z+h/n-.05),(r*1.10,z+h/n)],10,I['iron'],cap=False)
    lathe(g,[(r,h),(r*1.4,h+.1),(r*.7,h+.35),(r*1.1,h+.6),(.02,h+.95)],10,I['goldleaf']); return S,None,P+[pt('cheoldang',0,-r,h*.45)]
def ordination(w1=12.8,h1=.85,w2=8.6,h2=.6):
    """ordination platform: two broad square tiers of stone panels with a bell-shaped stupa in the middle, a stone railing round them"""
    S=H.Scene(); g=S.g('b')
    for w,z,h in((w1,0,h1),(w2,h1,h2)):
        H.ashlar(g,np.eye(4),-w/2,w/2,-w/2,w/2,z-.3,z+h-.14,'granite','slab'); H.ashlar(g,np.eye(4),-w/2-.14,w/2+.14,-w/2-.14,w/2+.14,z+h-.14,z+h,'stone','slab'); k=int(w/1.45)
        for ax in(0,1):
            for s in(-1,1):
                for i in range(k+1): t=-w/2+.12+(w-.24)*i/k; box(g,(s*(w/2+.02),t,z+h/2-.1) if ax else (t,s*(w/2+.02),z+h/2-.1),(.12,.24,h-.16) if ax else (.24,.12,h-.16),0,I['stone'])
    z=h1+h2; lathe(g,[(1.35,z),(1.35,z+.2),(1.1,z+.42),(.95,z+.5),(1.2,z+.72),(1.15,z+.8)],16,I['granite']); lathe(g,[(.80,z+.78),(.92,z+.9),(.93,z+1.5),(.78,z+1.95),(.42,z+2.15)],20,I['granite']); lathe(g,[(.30,z+2.12),(.36,z+2.22),(.16,z+2.34),(.24,z+2.5),(.02,z+2.75)],10,I['granite'])
    q=w1/2+1.9; [rail(g,[(a*q,b*q,0),(c*q,d*q,0)],1.0,1.75,'stone') for a,b,c,d in((-1,1,1,1),(-1,-1,-1,1),(1,-1,1,1))]; [rail(g,[(s*q,-q,0),(s*1.5,-q,0)],1.0,1.7,'stone') for s in(-1,1)]
    for s in(-1,1): box(g,(s*1.25,-q,1.15),(.34,.34,2.3),0,I['granite']); g.merge(lantern(2.4,1.1)[0].m['lantern'],T((s*2.9,-q+1.3,0)))
    box(g,(0,-q,2.36),(3.3,.5,.28),0,I['granite']); return S,None,[pt('geumgang',0,-w1/2,h1*.6),pt('seungtap',0,-.95,z+1.2)]
def alms_bowl(h=2.6):
    """stone stand that carries a covered bowl"""
    S=H.Scene(); g=S.g('b'); m=I['granite']; box(g,(0,0,.1),(1.7,1.7,.34),0,I['stone']); lathe(g,[(.72,.26),(.72,.42),(.42,.62)],16,m); box(g,(0,0,1.0),(.52,.52,.86),np.pi/4,m); lathe(g,[(.34,1.38),(.70,1.62),(.78,1.78),(.5,1.82)],16,m); lathe(g,[(.24,1.8),(.44,1.96),(.50,2.18),(.46,2.24),(.48,2.28),(.34,2.46),(.12,2.56),(.07,2.66),(.01,2.7)],16,m); return S,None,[]
def footing(w=16.,d=10.,nx=5,ny=4,h=.45):
    """what is left of a lost hall: the edge stones of its platform and the base stones of its columns"""
    S=H.Scene(); g=S.g('b')
    for s in(-1,1): box(g,(0,s*(d/2-.2),h/2-.2),(w,.4,h+.4),0,I['stone']); box(g,(s*(w/2-.2),0,h/2-.2),(.4,d-.8,h+.4),0,I['stone'])
    g.add(np.array([(-w/2+.3,-d/2+.3,h-.06),(w/2-.3,-d/2+.3,h-.06),(w/2-.3,d/2-.3,h-.06),(-w/2+.3,d/2-.3,h-.06)]),[[0,1,2,3]],None,I['lawn'],.5)
    for x in np.linspace(-w/2+1.7,w/2-1.7,nx):
        for y in np.linspace(-d/2+1.7,d/2-1.7,ny): box(g,(x,y,h),(.85,.85,.22),.06*np.sin(x*3+y),I['granite']); lathe(g,[(.34,h+.1),(.31,h+.2)],10,I['granite'],c=(x,y,0))
    return S,None,[pt('juchu',-w/2+1.7,-d/2+1.3,h+.1)]
def outcrop(l=14.,d=9.,h=2.4,seed=2,cut=True):
    """bare granite bedrock: a rounded back split by a few joints, with a water channel cut along the top"""
    r=np.random.default_rng(seed); S=H.Scene(); g=S.g('far'); nu,nv=41,27; U,V=np.meshgrid(np.linspace(-1,1,nu),np.linspace(-1,1,nv),indexing='ij'); X,Y=U*np.sqrt(1-V*V/2),V*np.sqrt(1-U*U/2); a=np.arctan2(Y,X); R=np.hypot(X,Y); k=1+.13*np.sin(2*a+r.uniform(0,6))+.08*np.sin(3*a+r.uniform(0,6))+.05*np.sin(5*a+r.uniform(0,6)); x,y=X*k*l/2,Y*k*d/2
    z=(1-R**2.6)*(.72+.18*np.sin(x*.55+r.uniform(0,6))+.14*np.sin(y*.8+x*.3+r.uniform(0,6)))
    for _ in range(4): t=r.uniform(0,np.pi); s=x*np.cos(t)+y*np.sin(t)-r.uniform(-.28,.28)*l; z+=np.where(s>0,.07,-.05)*np.clip((1-R)*4,0,1); z-=.10*np.exp(-(s/.22)**2)*np.clip((1-R)*4,0,1)
    if cut: z-=.16*np.exp(-((y-.35*np.sin(x*.5))/.28)**2)*np.clip((1-R)*3,0,1)
    grid(g,np.stack([x,y,z*h-.35],-1),I['stone'],smooth=True,flip=False); return S,None,[]
def stream_floor(w=4.9,d=4.6,h=2.1):
    """the raised wooden floor of a hall built over a stream: the open bays stand on one stone post, the water runs out below"""
    S=H.Scene(); g=S.g('b'); t=.16
    box(g,(0,d/2,-t/2),(w,d,t),0,I['pine'])
    for z,k in((-.12,.30),(.34,.12)): box(g,(0,-.03,z),(w,.16,k),0,I['pine'])
    n=max(2,int(round(w/.62)))
    for i in range(n): box(g,((i+.5)*w/n-w/2,0,.14),(w/n-.09,.06,.24),0,I['plank'])
    for x in np.linspace(-w/2+.3,w/2-.3,5): box(g,(x,d/2,-.28),(.16,d,.22),0,I['pine'])
    c=h*.46; lathe(g,[(.46,-h-.3),(.36,-h+c),(0,-h+c)],4,I['stone'],c=(0,.18,0),rot=np.pi/4,smooth=False)
    lathe(g,[(.17,-h+c),(.16,-.2)],12,I['pine'],c=(0,.18,0)); box(g,(0,d-.05,-h/2),(w,.1,h),0,I['dark'])
    return S,None,[]
def trail(S,rel,line,w=2.,mat='pine',side=None,up=.12,rail=0,rails='pine',ease=2.,boards=0.,square=0.):
    """walk laid over the land: a surface on the ground, or with rail a stepped timber way on posts with a railing on both sides. boards: width of the planks laid across it, square: thickness of squared posts that carry three flat rails"""
    from sights import run,slab,parapet,rod
    from scipy.ndimage import gaussian_filter1d
    g=S.g('trail'); s,C,d,N=run(line,2.2); e=lambda k:rel.at(*(C[:,:2]+N[:,:2]*w*k).T)
    if not rail:
        P_=np.stack([np.c_[C[:,:2]+N[:,:2]*w*k,e(k)+up*(1 if abs(k)<.49 else -.6)] for k in(-.5,-.42,0,.42,.5)],1); grid(g,P_,I[mat],smooth=True,flip=True); return
    given=np.shape(line)[1]==3; z=C[:,2].copy() if given else np.max([e(k) for k in(-.5,0,.5)],0); z=z if given else np.maximum(gaussian_filter1d(z,ease),z-.25)+.35; C[:,2]=z; A,B=C+N*w/2,C-N*w/2; V=[];F=[]
    for i in range(len(C)-1):   # each length is cut into level treads with a face under the edge
        n=int(np.clip(round(abs(z[i+1]-z[i])/.3),1,5)); t=np.linspace(0,1,n+1)
        for u,v in zip(t[:-1],t[1:]): h=max(z[i]+(z[i+1]-z[i])*u,z[i]+(z[i+1]-z[i])*v); lo=u if z[i+1]>z[i] else v; p=lambda q,k:np.r_[(q[i]+(q[i+1]-q[i])*k)[:2],h]; dn=np.array([0,0,.42]); o=len(V); V+=[p(A,u),p(B,u),p(B,v),p(A,v),p(A,lo)-dn,p(B,lo)-dn,p(A,lo),p(B,lo)]; F+=[[o,o+1,o+2,o+3],[o+4,o+5,o+7,o+6] if lo==u else [o+5,o+4,o+6,o+7]]
    if boards:   # planks with an open joint between them over a dark underside
        V=np.array(V); V[:,2]-=.05; r=np.random.default_rng(7); L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(C[:,:2],axis=0),axis=1))]; at=lambda u,k:np.array([np.interp(u,L,(C+N*w/2*k)[:,i]) for i in range(3)])
        for u in np.arange(0,L[-1]-boards/2,boards): v=min(u+boards-.016,L[-1]); q=[at(u,1.),at(u,-1.),at(v,-1.),at(v,1.)]; g.add(np.array(q+[p-[0,0,.05] for p in(q[0],q[1])]),[[0,1,2,3],[4,5,1,0]],[[(0,0),(w,0),(w,boards),(0,boards)]]*2,I[mat],r.random())
    g.add(np.array(V),F,None,I['dark' if boards else mat],.5)
    for k in(-1,1):
        E=C+N*k*(w/2-.05)
        if square:
            for p,t in zip(E,d): box(g,(0,0,(rail-.18)/2),(square,square,rail+.42),0,I[rails],T=frame(p,(*t[:2],0),(-t[1],t[0],0),(0,0,1)))
            for z_ in(rail-.02,rail*.66,rail*.34): t=square*.32; grid(g,np.stack([E+N*t+[0,0,z_-.06],E+N*t+[0,0,z_+.06],E-N*t+[0,0,z_+.06],E-N*t+[0,0,z_-.06],E+N*t+[0,0,z_-.06]],1),I[rails],smooth=False,flip=False)
        else: parapet(g,E,rail,rails,1,(1.,.55),.05,3)
        q=np.stack([E-[0,0,.55],E-[0,0,.05]],1); grid(g,q,I[mat],smooth=False,flip=k<0)
        if given: h_=rel.at(E[:,0],E[:,1]); [rod(g,(*p[:2],min(b,p[2])-.5),p,.09,rails,4) for p,b in zip(E[::3],h_[::3])]

def bed(S,rel,q,mat,cell=3.,up=.14,swell=0.,seed=8,shore=None):
    """loose ground of another kind inside an outline: beach sand, cinder, shingle. It follows the land and thins out at its edge. shore: height of the edge and rise towards the middle, for a beach that has its own slope"""
    from landmarks import field
    from scipy.ndimage import gaussian_filter, map_coordinates
    w=gaussian_filter(np.random.default_rng(seed).normal(size=(64,64)),1.2,mode='wrap'); w/=w.std(); q=np.clip(np.asarray(q,float),-rel.R+1,rel.R-1)
    m=field(q,cell,lambda t,X,Y,D:(rel.at(X,Y)+up*np.clip(D/cell,0,1) if shore is None else shore[0]+shore[1]*(1-np.exp(-np.reshape([max(cv2.pointPolygonTest(q.astype(np.float32).reshape(-1,1,2),(float(x),float(y)),True),0) for x,y in zip(np.ravel(X),np.ravel(Y))],np.shape(X))/6)))+swell*np.clip(D/6,0,1)*map_coordinates(w,[(X/7)%63,(Y/7)%63],order=1,mode='wrap'),mat,-9999.)
    for p in m.v: k=p[:,2]==-9999.; p[k,2]=rel.at(p[k,0],p[k,1])-.25 if shore is None else shore[0]-.1
    S.g('beds').merge(m,np.eye(4))

MAKE=dict(stream_floor=stream_floor,red_gate=red_gate,dismount=dismount,tower9=tower9,stele=stele,lion_lantern=lion_lantern,lotus_basin=lotus_basin,iron_pole=iron_pole,ordination=ordination,alms_bowl=alms_bowl,footing=footing,stairs=stairs,lantern=lantern,flagstones=flagstones,stupa=stupa,cross_pillar=cross_pillar,outcrop=outcrop,spirit_way=spirit_way,tower8=tower8,observatory=observatory,windstone=windstone,placenta=placenta,straw=straw,awning=awning,stone_gate=stone_gate,boulder=boulder,bridge=bridge,footbridge=footbridge,chimney=chimney,screen=screen,steps_garden=steps_garden,ranks=ranks,haetae=haetae,court=court)
# ------------------------------------------------------------------ ponds and channels cut into the ground
def hedges(S,rel,specs,seed=4):
    """belts of low shrubs along a line. They follow the ground, or the heights given as a third number of each point"""
    from sights import tuft
    r=np.random.default_rng(seed); X=[]
    if 'hedge' not in S.lib:
        m=M()
        for _ in range(64): tuft(m,np.clip(r.normal(size=3)*[.32,.32,.26],-.55,.55)+[0,0,.45],.24,'leaf2',r)
        S.lib['hedge']=('m',m)
    for v in specs:
        w,h=v.get('w',1.4),v.get('h',.9); n=max(1,int(round(w/.7)))
        for q,d in along(v['line'],.6):
            for j in range(n): x,y=q[:2]+np.array([-d[1],d[0]])*(j-(n-1)/2)*.7+r.normal(size=2)*.1; X.append(T((x,y,float(q[2] if len(q)>2 else rel.at(x,y))-.08),rz=r.random()*6.28,s=(1.05,1.05,h*r.uniform(.85,1.15))))
    S.put('hedge',X)
def merlons(S,rows,zones,gaps=(),every=4.1,h=1.05,t=.72,style=1):
    """battlement on the outer edge of fortress walls drawn without a parapet: blocks under a coping, three loopholes in each, an open slot between two. zones: ground inside the walls; gaps: (x, y, r) kept free for gates"""
    if 'merlon' not in S.lib:
        m=M(); H.ashlar(m,np.eye(4),-.5,.5,-t/2,t/2,-1.1,h-.14,top='stone'); box(m,(0,0,h-.07),(1.03,t+.16,.14),0,I['slab'])
        for x in(-.31,0,.31): box(m,(x,0,.42 if x else .30),(.062,t+.03,.26),0,I['dark'])
        S.lib['merlon']=('m',m)
    inside=lambda p:any(cv2.pointPolygonTest(np.asarray(z,np.float32).reshape(-1,1,2),tuple(map(float,p)),False)>=0 for z in zones); X=[]; i=0
    while i<len(rows):
        st,hh,th,cr,n=rows[i:i+5]; p=np.cumsum(np.array(rows[i+5:i+5+3*n],float).reshape(-1,3),0)/10; i+=5+3*n
        if st!=style or cr or n<2: continue
        l=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p[:,:2],axis=0),axis=1))]; k=max(1,int(round(l[-1]/every))); w=l[-1]/k; at=lambda s:np.array([np.interp(s,l,p[:,j]) for j in range(3)])
        for j in range(k):
            a,b=at(j*w),at((j+1)*w); c=(a+b)/2; d=b[:2]-a[:2]; L=np.linalg.norm(d); d=d/L; o=np.array([d[1],-d[0]]); o=-o if inside(c[:2]+o*3.5) else o; q=c[:2]+o*(th/200-t/2+.02)
            if L>1 and not any(np.hypot(*(q-g[:2]))<g[2] for g in np.asarray(gaps,float)): X.append(T((*q,max(a[2],b[2])*.5+c[2]*.5+hh/10),rz=np.arctan2(d[1],d[0]),s=(L-.34,1,1)))
    S.put('merlon',X)
def ribs(S,rel,specs):
    """concrete ribs laid over a slope to hold its soil"""
    g=S.g('rails')
    for v in specs:
        p=along(v['line'],1.6); q=[np.array([*c[:2],float(rel.at(*c[:2]))+.04]) for c,_ in p]
        for a,b in zip(q[:-1],q[1:]): beam(g,a,b,v.get('w',.34),.22,v.get('mat','concrete'))
def shore(S,rel,cuts,zones,seed=5):
    """rough stones set along the edge of a pond, wherever the edge runs through one of the zones"""
    from shapely.geometry import Polygon, Point; from shapely.ops import unary_union
    r=np.random.default_rng(seed); Z_=unary_union([Polygon(z) for z in zones]); g=S.g('banks'); u=np.linspace(0,2*np.pi,9)[:-1]
    for q,hs,dp,lv,dry in cuts:
        for ring,s in [(q,1)]+[(h,-1) for h in hs]:
            ring=np.asarray(ring,float); ring=ring if area(ring)>0 else ring[::-1]
            for a,b in zip(ring,np.roll(ring,-1,0)):
                L=np.linalg.norm(b-a); t=(b-a)/max(L,1e-6); nn=np.array([-t[1],t[0]])*s; x=r.uniform(0,1.6)
                while x<L:
                    big=r.random()<.22; k=r.uniform(.8,1.35) if big else r.uniform(.28,.7); c=a+t*x+nn*r.uniform(-.7,.12); x+=k*r.uniform(1.3,2.4)+(r.uniform(0,4) if r.random()<.3 else 0)
                    if not Z_.contains(Point(c)): continue
                    z=float(rel.at(*c)); h=k*r.uniform(.45,1.05)+.12; th=np.arctan2(t[1],t[0])+r.normal(0,.35); R_=np.array([[np.cos(th),-np.sin(th)],[np.sin(th),np.cos(th)]]); lean=r.normal(0,.16,2)*k; V=[]
                    for f,e in((-.8,.92),(.12,1.),(.62,.86),(.95,.45)): V.append(np.c_[(np.c_[np.cos(u)*k*1.45,np.sin(u)*k*.85]*(e*r.uniform(.82,1.14,(len(u),1))))@R_.T+c+lean*max(f,0),np.full(len(u),z+(f*h if f>0 else -.9))+r.uniform(-.09,.09,len(u))*(f>0)*k])
                    n=len(u); V=np.vstack(V+[np.r_[c+lean*1.1,z+h]]); F=[[i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j] for i in range(3) for j in range(n)]+[[3*n+j,3*n+(j+1)%n,4*n] for j in range(n)]
                    g.add(V,F,None,I['stone'],r.random(),True)
def course(rel,q,step=6.):
    """height of the bank along a brook: its bed runs down with the ground instead of lying level"""
    from scipy.ndimage import gaussian_filter1d; q=np.asarray(q,float); L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(q,axis=0),axis=1))]; a=np.linspace(0,L[-1],max(2,int(L[-1]/step)+1)); c=np.c_[np.interp(a,L,q[:,0]),np.interp(a,L,q[:,1])]; z=[]
    def at(v):
        if not z: z.append(gaussian_filter1d(rel.at(c[:,0],c[:,1]),2,mode='nearest'))
        v=np.asarray(v,float)[:,:2]; D=1/(np.linalg.norm(v[:,None]-c[None],axis=2)+.2)**4; return (D*z[0]).sum(1)/D.sum(1)
    return at
def basins(d,RG,R,rel,inside):
    """ponds of the precincts and drawn channels: [outline, islands, depth, level, dry]"""
    import land; out=[]
    for r in RG:
        if r.get('village') or r.get('banks') is False: continue
        for a in d['areas']:
            if a['kind']!='water' or a.get('osm') in r.get('skip',[]): continue
            q=land.ring(a['ring'])[:-1]
            if 60<abs(area(q))<40000 and np.abs(q).max()<R-15 and any(inside(z,q.mean(0)) for z in r['z']): rel.level(q); out.append([q,[land.ring(h)[:-1] for h in a.get('holes',[])]+[np.array(i,float)+r['o'] for i in r.get('isles',{}).get(a['osm'],[])],r.get('bank',1.25),False])
        for c in r.get('channels',[]):   # a ring, or the course of a mapped or drawn brook and its width
            if 'osm' in c or 'line' in c:
                from shapely.geometry import LineString
                q=np.array(c['line'],float)+r['o'] if 'line' in c else next((land.ring(p['line']) for p in d['paths'] if p.get('osm')==c['osm']),None)
                if q is None: continue   # a neighbouring site shows only part of the precinct
                q=q if 'keep' not in c else q[c['keep'][0]:c['keep'][1]]; bed=course(rel,q); q=np.array(LineString(q).simplify(.6).buffer(c['w']/2,cap_style='flat',join_style='mitre').exterior.coords)[:-1]
            else: q=np.array(c['ring'],float)+r['o']; bed=c['top']+c.get('depth',1.6) if 'top' in c else None
            if np.abs(q).max()<R-5: out.append([q,[np.array(h,float)+r['o'] for h in c.get('holes',[])],c.get('depth',1.6),c.get('dry',False),bed])
    done=[]
    for q,h,dp,dry,*bed in out:
        if any(np.hypot(*(q.mean(0)-p[0].mean(0)))<2 for p in done): continue
        done.append((q,h,dp,bed[0] if bed and bed[0] else float(np.min(rel.at(q[:,0],q[:,1]))),dry))
    return done
def ground(S,rel,R,cuts,cell=12.):
    """the ground sheet with the ponds and channels cut out of it exactly along their outlines and laid in below"""
    n=int(2*R/cell)+1; ax=np.linspace(-R,R,n); X,Y=np.meshgrid(ax,ax,indexing='ij'); Z=rel.at(X,Y,False); cuts=[*cuts,*((q,[],0.,z,True) for q,z in rel.decks)]; g=S.g('ground'); m=I['ground']
    if not cuts and not rel.over: grid(g,np.stack([X,Y,Z],-1),m,uv=np.stack([X,Y],-1)*0); return
    from shapely.geometry import Polygon, box as rect; from shapely.ops import unary_union; from shapely.prepared import prep
    pond=S.g('pond'); P_=[(Polygon(q,h).buffer(0),(lambda v,lv=lv,dp=dp:lv(v)-dp) if callable(lv) else lv-dp,g if dry else pond,m if dry else I['water']) for q,h,dp,lv,dry in cuts]; U=unary_union([p[0] for p in P_]+[Polygon(q[0],q[1:]).buffer(0 if rel.split is None else -.35) for q in rel.holes]); pu=prep(U); V=np.stack([X,Y,Z],-1).reshape(-1,3); F=[]; e=ax[1]-ax[0]
    def lay(p,z,g=g,m=m):
        for q in getattr(p,'geoms',[p]):
            if q.geom_type!='Polygon' or q.area<1e-3: continue
            o=np.array(q.exterior.coords)[:-1]; hs=[np.array(h.coords)[:-1] for h in q.interiors]; t,v=tri(o,hs); v=np.asarray(v,float)[:,:2]; zz=z(v) if callable(z) else np.full(len(v),z)
            f=[[int(i) for i in (x if np.cross(v[x[1]]-v[x[0]],v[x[2]]-v[x[0]])>0 else x[::-1])] for x in t]; g.add(np.c_[v,zz],f,None,m,.5,True)
    def flat(v,i,j): u,w=(v[:,0]-ax[i])/e,(v[:,1]-ax[j])/e; return Z[i,j]*(1-u)*(1-w)+Z[i+1,j]*u*(1-w)+Z[i,j+1]*(1-u)*w+Z[i+1,j+1]*u*w
    def half(v,i,j,G): u,w=(v[:,0]-ax[i])/e,(v[:,1]-ax[j])/e; a,b,c,d=G[i,j],G[i+1,j],G[i+1,j+1],G[i,j+1]; return np.where(u>=w,a+u*(b-a)+w*(c-b),a+u*(c-d)+w*(d-a))
    for i in range(n-1):
        for j in range(n-1):
            c=rect(ax[i],ax[j],ax[i+1],ax[j+1])
            if not pu.intersects(c): a=i*n+j; F.append([a,a+n,a+n+1,a+1]); continue
            if rel.split is None: lay(c.difference(U),lambda v,i=i,j=j:flat(v,i,j))
            else:   # each half of the square is a plane, so that the cut meets what was seated on it
                for h in((0,1,2),(0,2,3)):
                    q4=[(ax[i],ax[j]),(ax[i+1],ax[j]),(ax[i+1],ax[j+1]),(ax[i],ax[j+1])]; rest=Polygon([q4[k] for k in h]).difference(U)
                    for q in getattr(rest,'geoms',[rest]):
                        if q.geom_type=='Polygon' and q.area>1e-3: G=rel.split[1] if rel.seaward(*q.representative_point().coords[0]) else rel.drawn[1]; lay(q,lambda v,i=i,j=j,G=G:half(v,i,j,G))
            [lay(c.intersection(p),*a) for p,*a in P_ if p.intersects(c)]
    g.add(V,F,None,m,.5,True)
def grow(q,k):
    """the ring moved outward by k, its corners mitred"""
    a,b,c=np.roll(q,1,0),q,np.roll(q,-1,0); u=(b-a)/np.linalg.norm(b-a,axis=1)[:,None]; v=(c-b)/np.linalg.norm(c-b,axis=1)[:,None]; n=np.c_[u[:,1],-u[:,0]]; m=np.c_[v[:,1],-v[:,0]]; s=n+m; return q+s*(k/np.maximum((s*n).sum(1),.35))[:,None]
def framed(g,a,b,za,zb,z,step=2.2,heads=True):
    """retaining wall between two points: stone posts and beams with rough stones packed between them, the ends of the tie stones standing out"""
    L=float(np.linalg.norm(b-a)); t=(b-a)/L; W=frame((*a,0),(*t,0),(-t[1],t[0],0),(0,0,1)); lo=min(za,zb); g.add(np.array([(0,0,za-.4),(L,0,zb-.4),(L,0,z),(0,0,z)])@W[:3,:3].T+W[:3,3],[[0,1,2,3]],[[(0,za-.4),(L,zb-.4),(L,z),(0,z)]],I['fieldstone'],.5); m=max(1,int(round(L/step))); H_=z-lo
    for i in range(m+1):
        x=np.clip(L*i/m,.16,L-.16); zz=za+(zb-za)*x/L; box(g,(x,-.03,(zz-.4+z-.3)/2),(.32,.26,z-.3-zz+.4),0,I['stone'],T=W); heads and box(g,(x,-.24,z-.46),(.30,.44,.30),0,I['stone'],T=W)
    if H_>2.4: box(g,(L/2,-.02,z-H_*.52),(L,.22,.24),0,I['stone'],T=W)
    box(g,(L/2,-.05,z-.15),(L+.1,.42,.30),0,I['stone'],T=W)
def decks(S,rel,specs):
    """courts cut into a slope or built up from it: a wall holds each side up to the level court, or holds the hill back from it"""
    g=S.g('banks')
    def foot(a,b,o): u=np.linspace(0,1,9); h=rel.at(*(a+(b-a)*u[:,None]+o*.4).T); return np.array([h[0],h[-1]])-max(0,(h[0]+(h[-1]-h[0])*u-h).max())
    for (q,z),v in zip(rel.decks,specs):
        n=len(q); far=grow(q,v.get('ledge',1.5))
        for i in range(n):
            a,b=q[i],q[(i+1)%n]; L=float(np.linalg.norm(b-a)); t=(b-a)/L; o=np.array([t[1],-t[0]]); kind=v.get('edges',{}).get(str(i),v.get('wall','ashlar'))
            if kind=='none': continue
            u=np.linspace(0,1,max(1,int(np.ceil(L/3.)))+1); c0=a+o*.4
            for r,_ in rel.decks:   # break the wall where a neighbouring court begins or ends
                if r is q: continue
                e=np.roll(r,-1,0)-r; w=r-c0; x=e[:,0]*(b-a)[1]-e[:,1]*(b-a)[0]; ok=abs(x)>1e-6; f=np.where(ok,(e[:,0]*w[:,1]-e[:,1]*w[:,0])/np.where(ok,x,1),-1); h=np.where(ok,((b-a)[0]*w[:,1]-(b-a)[1]*w[:,0])/np.where(ok,x,1),-1); u=np.r_[u,f[(f>0)&(f<1)&(h>=0)&(h<=1)]]
            u=np.unique(u.round(5)); u=u[np.r_[True,np.diff(u)>.1/L]]; u[-1]=1; k=len(u)-1; p=a+(b-a)*u[:,None]; out=rel.at(*(p+o*.4).T); near=lambda f:np.stack([rel.at(*(p[:-1]+(p[1:]-p[:-1])*s+o*.4).T,*f) for s in(.02,.98)],1); ends=near(()); shared=(abs(ends-near((False,))).max(1)>1e-3)
            if kind=='framed' and z-out.mean()>3.4:   # two tiers with a walk between them
                A,B=far[i],far[(i+1)%n]; low=foot(A,B,o); mid=float(z-min(2.9,(z-low.mean())*.48)); framed(g,a,b,mid,mid,z); framed(g,A,B,*low,mid); g.add(np.array([(*a,mid-.02),(*A,mid-.02),(*B,mid-.02),(*b,mid-.02)]),[[0,1,2,3]],None,I['slab'],.5)
                for c,C,e in((a,A,0),(b,B,1)): g.add(np.array([(*c,low[e]-.4),(*C,low[e]-.4),(*C,mid),(*c,mid)]),[[0,1,2,3] if e else [3,2,1,0]],[[(0,low[e]-.4),(1.5,low[e]-.4),(1.5,mid),(0,mid)]] if e else [[(0,mid),(1.5,mid),(1.5,low[e]-.4),(0,low[e]-.4)]],I['fieldstone'],.5)
                continue
            if kind=='framed' and z-out.mean()>.5: framed(g,a,b,*foot(a,b,o),z,heads=False); continue
            mat=I['fieldstone' if kind!='ashlar' else 'ashlar']; s_=np.r_[0,L*u[1:]]
            for j in range(k):
                h0,h1=ends[j]-z; m_=(h0+h1)/2; c,d=p[j],p[j+1]
                if abs(m_)<.10 or m_>0 and shared[j]: continue   # a higher court draws the wall it shares
                lean=(.10 if kind!='ashlar' else .02); s0,s1=s_[j],s_[j+1]; e0,e1=t*lean*(j==0),t*lean*(j==k-1)   # leaning walls meet at the corner
                if m_<0:   # the court stands above the ground outside
                    V=np.array([(*(c-o*(h0-.5)*lean+e0*(h0-.5)),z+h0-.5),(*(d-o*(h1-.5)*lean-e1*(h1-.5)),z+h1-.5),(*d,z),(*c,z)]); g.add(V,[[0,1,2,3]],[[(s0,z+h0-.5),(s1,z+h1-.5),(s1,z),(s0,z)]],mat,.5); W=frame((*((c+d)/2),z+.02),(*t,0),(*-o,0),(0,0,1)); box(g,(0,.12,-.06),(s1-s0+.02,.46,.28),0,I['stone'],T=W)
                else: V=np.array([(*(c+o*h0*lean-e0*h0),z+h0+.15),(*(d+o*h1*lean+e1*h1),z+h1+.15),(*d,z-.3),(*c,z-.3)]); g.add(V,[[0,1,2,3]],[[(s0,z+h0),(s1,z+h1),(s1,z-.3),(s0,z-.3)]],mat,.5); W=frame((*((c+d)/2+o*(h0+h1)/2*lean),z+(h0+h1)/2+.12),(*t,0),(*-o,0),(0,0,1)); box(g,(0,-.14,0),(s1-s0+.02,.46,.28),0,I['stone'],T=W)
def banks(S,rel,cuts,earth=False,rubble=()):
    """dressed stone walls round every pond, island and channel, with a coping at ground level. earth: grassy slopes down to the water, and islands held by rubble. Inside the rubble zones the wall is field stone"""
    from shapely.geometry import Polygon, Point
    g=S.g('banks'); Z_=[Polygon(z) for z in rubble]
    for q,hs,dp,lv,dry in cuts:
        if earth and not dry:
            for ring,s in [(q,1)]+[(h,-1) for h in hs]:
                ring=np.asarray(ring,float); ring=ring if area(ring)>0 else ring[::-1]; ring=np.r_[ring,ring[:1]]; L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(ring,axis=0),axis=1))]; k=max(8,int(L[-1]/2.)); u=np.linspace(0,L[-1],k+1); p=np.c_[np.interp(u,L,ring[:,0]),np.interp(u,L,ring[:,1])]; t=np.roll(p[:-1],-1,0)-np.roll(p[:-1],1,0); t/=np.linalg.norm(t,axis=1)[:,None]; nn=np.c_[-t[:,1],t[:,0]]*s; nn=np.r_[nn,nn[:1]]; lz=np.full(k+1,float(lv)); top=np.maximum(rel.at(p[:,0],p[:,1]),lz)
                rows=[(-.15,top+.03),(.35,top-dp*.35),(1.0,lz-dp-.25)] if s>0 else [(-.45,top+.05),(.10,top+.08),(.22,lz-dp-.4)]
                for (o0,z0),(o1,z1),m in zip(rows,rows[1:],('lawn','lawn') if s>0 else ('lawn','fieldstone')): A,B=p+nn*o0,p+nn*o1; grid(g,np.stack([np.c_[B,z1],np.c_[A,z0]],1),I[m],uv=np.stack([np.c_[u,z1-lz],np.c_[u,z0-lz]],1)*(2.2 if m=='fieldstone' else 1),smooth=False,flip=s<0)
            continue
        for ring,s in [(q,1)]+[(h,-1) for h in hs]:
            ring=np.asarray(ring,float); ring=ring if area(ring)>0 else ring[::-1]; n=len(ring); L=0
            for i in range(n):
                a,b=ring[i],ring[(i+1)%n]; l=np.linalg.norm(b-a)
                if l<.05: continue
                t=(b-a)/l; nn=np.array([-t[1],t[0]])*s; k=max(1,int(l/12)); u=np.linspace(0,1,k+1); p=a+(b-a)*u[:,None]; lz=lv(p) if callable(lv) else np.full(k+1,lv); top=np.maximum(rel.at(p[:,0],p[:,1]),lz)+.14; o=p-nn*.02; face=np.stack([np.c_[o,lz-dp-.3],np.c_[o,top-.16]],1); uu=L+l*u
                grid(g,face,I['fieldstone' if any(z.contains(Point((a+b)/2)) for z in Z_) else 'ashlar'],uv=np.stack([np.stack([uu,np.full(k+1,-dp)],1),np.stack([uu,top-lz],1)],1),smooth=False,flip=s<0); w0,w1=p+nn*.10,p-nn*.42; T_=lambda q_,dz:np.c_[q_,top+dz]; c_=[T_(w0,-.18),T_(w0,0),T_(w1,0),T_(w1,-.18)]; e=t*.12*0
                for A,B in((0,1),(1,2),(2,3)): grid(g,np.stack([c_[A],c_[B]],1),I['stone'],smooth=False,flip=s<0,uv=np.stack([np.stack([uu,uu*0+A*.5],1),np.stack([uu,uu*0+A*.5+.5],1)],1))
                L+=l
def stack(h=3.,w=.95,mat='brickwall'):
    """square brick chimney of a tiled house: stone foot, corbelled head, small hipped cap and a clay pot"""
    S=H.Scene(); g=S.g('far'); r=w/2; H.ashlar(g,np.eye(4),-r-.12,r+.12,-r-.12,r+.12,-.6,.3,'ashlar','stone'); H.ashlar(g,np.eye(4),-r,r,-r,r,.3,h-.3,mat,mat)
    for z,e in((h-.42,.05),(h-.28,.11),(h-.14,.17)): H.ashlar(g,np.eye(4),-r-e,r+e,-r-e,r+e,z,z+.15,mat,mat)
    c=np.pi/4; lathe(g,[((r+.34)*2**.5,h),((r+.36)*2**.5,h+.09),((r*.62)*2**.5,h+.32),(r*.4,h+.46)],4,I['tile'],smooth=False,rot=c); smoke(g,(0,0,h+.42),.16); return S,None,[pt('gulttuk',0,-r,h*.6)]
MAKE['stack']=stack
def boards(w=13.8,d=8.6,h=1.0,steps=2.4):
    """open timber stage: a board floor on a beam frame and short posts, a kerb beam round it and steps at one end"""
    S=H.Scene(); g=S.g('works'); box(g,(0,0,h-.06),(w,d,.12),0,I['bark']); [box(g,(0,s*(d/2-.12),h-.24),(w,.24,.26),0,I['bark']) for s in(-1,1)]; [box(g,(s*(w/2-.12),0,h-.24),(.24,d-.48,.26),0,I['bark']) for s in(-1,1)]
    for x in np.linspace(-w/2+.2,w/2-.2,max(3,int(w/2.6))):
        for y in np.linspace(-d/2+.2,d/2-.2,max(3,int(d/2.6))): box(g,(x,y,(h-.36)/2-.2),(.26,.26,h-.36+.4),0,I['bark'])
    for y in(d/2-.3,-d/2+.3): box(g,(0,y,(h-.3)/2-.1),(w-.6,.06,h-.3+.2),0,I['dark'])
    n=max(1,int(round(h/.2))); [box(g,(w/2+.16+.3*i,0,h*(1-(i+1)/(n+1))-.05),(.34,steps,.1),0,I['bark']) for i in range(n)]
    return S,None,[]
MAKE['boards']=boards
def storeys(w=20.,d=16.,floors=((3.6,0.),(3.6,2.6)),bays=5,stair=0,mat='concrete',slab=.32):
    """concrete storeys against a slope: a glazed front between piers under a railed terrace on every floor, solid sides.
    floors: (height, setback of its front); stair = 1 or -1 puts an open flight up to the roof along that side. Origin: foot of the front, middle"""
    S=H.Scene(); g=S.g('works'); m=I[mat]; z=0; X=np.linspace(-w/2,w/2,bays+1); top=sum(h for h,_ in floors)
    for i,(h,y) in enumerate(floors):
        zf=z-.8 if i==0 else z; box(g,(0,(y+.7+d)/2,(zf+z+h-slab)/2),(w-.02,d-y-.7,z+h-slab-zf),0,m); [box(g,(x,y+.36,(zf+z+h-slab)/2),(.42,.72,z+h-slab-zf),0,m) for x in np.r_[X[0]+.21,X[1:-1],X[-1]-.21]]
        for a,b in zip(X[:-1],X[1:]):
            u,v=a+.21,b-.21; box(g,((u+v)/2,y+.62,z+.2),(v-u,.2,.5),0,m); box(g,((u+v)/2,y+.66,z+(h-slab+.45)/2),(v-u,.06,h-slab-.45),0,I['glass']); [box(g,(x,y+.60,z+(h-slab+.45)/2),(.07,.08,h-slab-.45),0,I['reddk']) for x in np.linspace(u+.04,v-.04,4)]; box(g,((u+v)/2,y+.60,z+h-slab-.75),(v-u,.08,.07),0,I['reddk'])
        z+=h; e=.75; box(g,(0,(y-e+d)/2,z-slab/2),(w+.5,d-y+e,slab),0,I['stone'])
        back=floors[i+1][1] if i+1<len(floors) else min(d*.5,y+5); rail(g,[(-w/2-.1,back,z),(-w/2-.1,y-e+.15,z),(w/2+.1,y-e+.15,z),(w/2+.1,back,z)],1.0,1.5)
    if stair:
        n=int(round(top/.17)); run=.30; x=stair*(w/2+1.3); y0=max(0,min(1.5,d-n*run)); [box(g,(x,y0+(k+.5)*run,(top*(k+1)/n-.8)/2-.0),(2.0,run+.01,top*(k+1)/n+.8),0,I['stone']) for k in range(n)]
        for s in(-1,1): beam(g,(x+s*1.0,y0,.95),(x+s*1.0,y0+n*run,top+.95),.12,.12,'stone'); [box(g,(x+s*1.0,y0+k*run,top*k/n+.45),(.1,.1,1.0),0,I['stone']) for k in range(0,n+1,5)]
    return S,None,[]
MAKE['storeys']=storeys
def cabin(w=7.,d=5.,h=2.6,foot=1.8,wall='bark',windows=2,door=True,over=.7):
    """small meditation house: rubble foot, log or plastered walls, framed windows, a low gabled roof of flat shingles"""
    S=H.Scene(); g=S.g('works'); H.ashlar(g,np.eye(4),-w/2-.06,w/2+.06,-d/2-.06,d/2+.06,-1.6,foot,'fieldstone','stone')
    if wall in('bark','timber'): n=int(h/.22); [box(g,(0,0,foot+(k+.5)*h/n),(w-(.0 if k%2 else .07),d-(.0 if k%2 else .07),h/n),0,I[wall]) for k in range(n)]
    else: box(g,(0,0,foot+h/2),(w,d,h),0,I[wall])
    for s in(-1,1):
        X=np.linspace(-w/2,w/2,windows+2)[1:-1]
        for i,x in enumerate(X):
            if s<0 and door and i==len(X)//2: box(g,(x,s*(d/2+.03),foot+1.0),(1.0,.08,2.0),0,I['dark']); box(g,(x,s*(d/2+.35),foot-.1),(1.5,.7,.2),0,I['stone']); continue
            box(g,(x,s*(d/2+.02),foot+h*.56),(1.5,.10,1.05),0,I['white']); [box(g,(x+q*.34,s*(d/2+.045),foot+h*.56),(.60,.10,.85),0,I['pane']) for q in(-1,1)]
    for s in(-1,1): box(g,(s*(w/2+.02),0,foot+h*.56),(.10,1.2,.95),0,I['white']); box(g,(s*(w/2+.045),0,foot+h*.56),(.10,1.02,.77),0,I['pane'])
    a,b,z=w/2+over,d/2+over,foot+h; r=b*.42; extrude(g,np.array([(-b,z-.10),(0,z+r-.02),(b,z-.10),(b,z+.10),(0,z+r+.18),(-b,z+.10)]),2*a,I['blackmetal'],T=T(rz=np.pi/2)); extrude(g,np.array([(-d/2,z-.05),(d/2,z-.05),(0,z+r*d/2/b-.05)]),w-.05,I[wall],T=T(rz=np.pi/2))
    return S,None,[]
MAKE['cabin']=cabin
def temple_bell(h=2.1):
    """great bronze bell under its beam: dragon loop, bands at the shoulder and the lip, four panels of studs, two lotus seats; a striking log beside it"""
    S=H.Scene(); g=S.g('bell'); m=I['bronze']; r=h*.30; lathe(g,[(.02,h*.86),(r*.55,h*.86),(r*.80,h*.80),(r*.87,h*.72),(r*.90,h*.70),(r*.90,h*.66),(r*.90,h*.40),(r*1.0,h*.20),(r*1.03,h*.10),(r*1.06,h*.09),(r*1.04,0),(r*.92,0),(r*.86,h*.3)],28,m)
    for k in range(4):
        t=k*np.pi/2+np.pi/4
        for i in range(3):
            for j in range(3): a=t+(i-1)*.20; z=h*(.52+.055*j); box(g,(np.cos(a)*r*.92,np.sin(a)*r*.92,z),(.07,.07,.05),0,m)
        a=k*np.pi/2; box(g,(0,0,0),(.05,.34,.34),0,m,T=frame((np.cos(a)*r*.96,np.sin(a)*r*.96,h*.30),(np.cos(a),np.sin(a),0),(-np.sin(a),np.cos(a),0),(0,0,1)))
    lathe(g,[(.10,h*.84),(.12,h*.95),(.09,h*1.04),(.05,h*1.10)],8,m); [box(g,(s*.17,0,h*.92),(.10,.12,h*.13),0,m) for s in(-1,1)]; box(g,(0,0,h*1.0),(.44,.13,.10),0,m)
    octo(g,(r+.35,0,h*.28),(r+2.0,0,h*.28),.11,'bark'); [box(g,(r+x,0,h*.28+.7),(.03,.03,1.3),0,I['iron']) for x in(.7,1.6)]; return S,None,[]
MAKE['temple_bell']=temple_bell
def gutter(g,p,rel,w=.55):
    """granite gutter down the side of a lane: a band of flat slabs with a low kerb on its left, following the ground along a path (x, y)"""
    q=np.array([(*(a+(b-a)*t),) for a,b in zip(p[:-1],p[1:]) for t in np.arange(0,1,1/max(1,int(np.ceil(np.linalg.norm(b-a)/1.5))))]+[tuple(p[-1])]); d=np.gradient(q,axis=0); d/=np.linalg.norm(d,axis=1)[:,None]; n=np.c_[-d[:,1],d[:,0]]; s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(q,axis=0),axis=1))]
    R=[]
    for o,h in((-w/2,-.1),(-w/2,.05),(w/2,.05),(w/2,.17),(w/2+.16,.17),(w/2+.16,-.1)): c=q+n*o; R.append(np.c_[c,rel.at(c[:,0],c[:,1])+h])
    for a,b,v0,v1 in((0,1,0,.1),(1,2,0,w),(2,3,0,.12),(3,4,0,.16),(4,5,0,.27)): grid(g,np.stack([R[a],R[b]]),I['ashlar'],uv=np.stack([np.c_[s,s*0+v0],np.c_[s,s*0+v1]]),flip=True)
# ------------------------------------------------------------------ rubble ramparts and the gates in them
def laid(g,at,S,lo,hi,r,size=(.5,.95),mat='stone',deep=.10):
    """courses of rough stones on a face: at(s, z, out) is a point s along the face, z up it and out in front of it; lo(s) and hi(s) are its foot and its top.
    Every stone keeps its own outline inside its share of the course, so the joints vary and show the packing behind"""
    H_=max(hi(s)-lo(s) for s in np.linspace(0,S,9)); n=max(1,int(round(H_/size[0]))); w=np.linspace(1.35,.8,n)*r.uniform(.7,1.3,n); v=np.r_[0,np.cumsum(w)/w.sum()]; ph=r.uniform(0,6.3,n+1); amp=np.r_[0,np.full(max(n-1,0),.22/n),0]
    Z=lambda j,s:lo(s)+(hi(s)-lo(s))*(v[j]+amp[j]*np.sin(s*.31+ph[j]))
    def stone(s,e,z0,z1,top):
        hj=min(z1)-max(z0); k=e-s; u=r.uniform(0,1,8); up=.02 if top else .13; q=[(s+.01+u[0]*.05*k,z0[0]+.01+u[1]*.05*hj),(e-.01-u[2]*.05*k,z0[1]+.01+u[3]*.05*hj),(e-.01-u[4]*.07*k,z1[1]-.01-u[5]*up*hj),(s+.01+u[6]*.07*k,z1[0]-.01-u[7]*up*hj)]; i=r.uniform(.02,.06,(4,2))*[min(1.,k/.4),min(1.,hj/.3)]; f=[(a+x,b+y) for (a,b),(x,y) in zip(q,i*[(1,1),(-1,1),(-1,-1),(1,-1)])]
        V=[at(a,b,-.07) for a,b in q]+[at(a,b,o) for (a,b),o in zip(f,r.uniform(.3,.6)*deep+r.uniform(0,.45,4)*deep)]; g.add(np.array(V),[[4,5,6,7],[0,1,5,4],[1,2,6,5],[2,3,7,6],[3,0,4,7]],None,I[mat],r.random())
    for j in range(n):
        s=0.; hj=(v[j+1]-v[j])*H_
        while s<S-1e-6:
            e=min(S,s+max(.3,r.uniform(.55,1.9)*size[1]*(hj/size[0])**.5)); e=S if S-e<.3 else e; a,b,c,d=Z(j,s),Z(j,e),Z(j+1,e),Z(j+1,s)
            if hj>.42 and r.random()<.24: m=r.uniform(.35,.65); y0,y1=a+(d-a)*m,b+(c-b)*(m+r.uniform(-.06,.06)); stone(s,e,(a,b),(y0,y1),False); stone(s,e,(y0,y1),(d,c),j==n-1)
            elif hj>.5 and e-s>.95 and r.random()<.2: m=s+(e-s)*r.uniform(.3,.7); y=r.uniform(.4,.6); zm=(a+b)/2,(c+d)/2; h_=zm[0]+(zm[1]-zm[0])*y; stone(s,m,(a,zm[0]),(zm[1],d)[::-1],j==n-1); stone(m,e,(zm[0],b),(h_,b+(c-b)*y),False); stone(m,e,(h_,b+(c-b)*y),(zm[1],c),j==n-1)
            else: stone(s,e,(a,b),(d,c),j==n-1)
            s=e
def rampart(path,t=1.1,crest=.8,walk=2.2,bank=9.,lean=.07,ends=(False,False),flags=(),seed=3,mat='stone',floor='soil',size=(.5,.95)):
    """a length of fortress wall that follows the ground: dressed rubble outside, a low parapet, a walk behind it and an earth bank down to the ground inside.
    path rows are [x, y, ground outside, top of the wall, ground inside, nx, ny]; n points outward, to the right of the path"""
    P_=np.array(path,float); L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P_[:,:2],axis=0),axis=1))]; S=float(L[-1]); f=lambda k:(lambda s:np.interp(s,L,P_[:,k])); X,Y,G,Z,Q,NX,NY=[f(k) for k in range(7)]; F=H.Scene(); N=H.Scene(); r=np.random.default_rng(seed); foot=lambda s:min(float(G(s)),float(Z(s))-.4)-.35
    def out(s,z,o): d=t/2+max(0.,float(Z(s))-z)*lean+o; return (float(X(s))+float(NX(s))*d,float(Y(s))+float(NY(s))*d,z)
    def inn(s,z,o): s=S-s; d=-t/2-o; return (float(X(s))+float(NX(s))*d,float(Y(s))+float(NY(s))*d,z)
    row=lambda d,z:np.stack([P_[:,0]+P_[:,5]*d,P_[:,1]+P_[:,6]*d,z],1); fl=P_[:,3]-crest; lo_=np.minimum(P_[:,2],P_[:,3]-.4)-.35; UV=lambda a,b:1.7*np.stack([np.stack([L,a],1),np.stack([L,b],1)])   # the far face shows stones of the size laid near by
    g=F.g('wall'); grid(g,np.stack([row(t/2+(P_[:,3]-lo_)*lean,lo_),row(t/2,P_[:,3])]),I['fieldstone'],uv=UV(lo_,P_[:,3]),smooth=False,flip=True); crest>.05 and grid(g,np.stack([row(-t/2,P_[:,3]),row(-t/2,fl-.15)]),I['fieldstone'],uv=UV(P_[:,3],fl-.15),smooth=False,flip=True); grid(g,np.stack([row(t/2,P_[:,3]),row(-t/2,P_[:,3])]),I['stone'],smooth=False,flip=True)
    n=N.g('wall'); laid(n,out,S,foot,lambda s:float(Z(s))-.16,r,size,mat); crest>.3 and laid(n,inn,S,lambda s:float(Z(S-s))-crest-.1,lambda s:float(Z(S-s))-.16,r,(.36,.8),mat); s=0.
    grid(n,np.stack([row(t/2+(P_[:,3]-lo_)*lean-.05,lo_),row(t/2-.05,P_[:,3]-.1)]),I['fieldstone'],uv=UV(lo_,P_[:,3]),smooth=False,flip=True); grid(n,np.stack([row(t/2-.05,P_[:,3]-.1),row(-t/2+.05,P_[:,3]-.1)]),I['stone'],smooth=False,flip=True); crest>.05 and grid(n,np.stack([row(-t/2+.05,P_[:,3]-.1),row(-t/2+.05,fl-.15)]),I['fieldstone'],uv=UV(P_[:,3],fl-.15),smooth=False,flip=True)
    while s<S-.05:   # the stones that cap the parapet
        e=min(S,s+r.uniform(.5,1.25)); m=r.uniform(-.16,.16); up=r.uniform(-.04,.07)
        for a,b in((-t/2-.03,m-.012),(m+.012,t/2+.04)):
            V=[]; c=.012; z0,z1=float(Z(s)),float(Z(e)); h=up+r.uniform(-.02,.05)
            for z_ in(-.2,0):
                for q,d in((s+c,a),(e-c,a),(e-c,b),(s+c,b)): j=r.uniform(0,.05) if z_==0 else 0; zz=(z0 if q<(s+e)/2 else z1)+(h if z_==0 else -.2); V.append((float(X(q))+float(NX(q))*(d-np.sign(d)*j),float(Y(q))+float(NY(q))*(d-np.sign(d)*j),zz))
            n.add(np.array(V),[[4,5,6,7],[0,1,5,4],[1,2,6,5],[2,3,7,6],[3,0,4,7]] if area(np.array(V)[:4,:2])>0 else [[7,6,5,4],[4,5,1,0],[5,6,2,1],[6,7,3,2],[7,4,0,3]],None,I[mat],r.random())
        s=e
    for G_ in(F,N):   # the walk and the bank
        g=G_.g('bank'); w1=row(-t/2-walk,fl); grid(g,np.stack([row(-t/2+.02,fl+.02),w1]),I[floor],smooth=True,flip=True)
        if bank>0:
            low=np.minimum(P_[:,4],fl)-.25; K=[(0,0),(.08,.03),(.35,.31),(.7,.72),(1.,1.)]; grid(g,np.stack([row(-t/2-walk-bank*a,fl+(low-fl)*b) for a,b in K]),I['lawn'],smooth=True,flip=True)
        for e,i in((0,0),(1,-1)):
            if not ends[e]: continue
            q=[(t/2+(P_[i,3]-lo_[i])*lean,lo_[i]),(t/2,P_[i,3]),(-t/2,P_[i,3]),(-t/2,fl[i])]+([(-t/2-walk-bank*a,fl[i]+(low[i]-fl[i])*b) for a,b in K] if bank>0 else [(-t/2-walk,fl[i])])+[(-t/2-walk-max(bank,0),lo_[i])]; V=np.array([(P_[i,0]+P_[i,5]*d,P_[i,1]+P_[i,6]*d,z) for d,z in q]); u=np.array(q); tr,_=tri(u[:,:2]); d=np.array([P_[min(1,len(P_)-1),0]-P_[0,0],P_[min(1,len(P_)-1),1]-P_[0,1]]) if e==0 else np.array([P_[-2,0]-P_[-1,0],P_[-2,1]-P_[-1,1]])
            fs=[[int(v) for v in x] for x in tr]; fs=[x if np.cross(V[x[1]]-V[x[0]],V[x[2]]-V[x[0]])[:2]@d<0 else x[::-1] for x in fs]; g.add(V,fs,[u[x] for x in fs],I['fieldstone'],.5)
    for s_,c in flags: s_=float(np.clip(s_,.1,S-.1)); p=(float(X(s_))-float(NX(s_))*(t/2+.35),float(Y(s_))-float(NY(s_))*(t/2+.35),float(Z(s_))-crest); [banner(G_.g('flags'),p,c,np.arctan2(float(NY(s_)),float(NX(s_)))+r.uniform(-.3,.3),r,fine) for G_,fine in((F,False),(N,True))]
    return F,N,[]
def banner(g,p,color,a,r,fine=False,h=4.6,w=1.25,d=1.05):
    """a garrison flag on a pole, its cloth in one colour with a border of another"""
    x,y,z=p; lathe(g,[(.045,0),(.035,h)],6 if fine else 4,I['blackmetal'],c=p,cap=False); lathe(g,[(.02,h),(.06,h+.08),(.01,h+.3)],6 if fine else 4,I['goldleaf'],c=p); rim={'orangered':'navy','yellow':'orangered','white':'yellow','navy':'white','blackmetal':'orangered'}.get(color,'yellow'); color='yellow' if color=='plain' else color; ph=r.uniform(0,6.3); n=9 if fine else 4
    def cloth(u,v,o=0): k=.13*u*np.sin(u*5+ph+v)+o; q=np.array([.05+u*w*.96,k]); c,s=np.cos(a),np.sin(a); return (x+q[0]*c-q[1]*s,y+q[0]*s+q[1]*c,z+h-.1-v*d-u*u*.34)
    for sd,fl in((.006,False),(-.006,True)):
        for u0,u1,v0,v1,m,dz in((0,1,0,1,rim,0),(.12,.88,.13,.87,color,.004)): grid(g,np.array([[cloth(u0+(u1-u0)*i/n,v,(sd+np.sign(sd)*dz)) for v in(v0,v1)] for i in range(n+1)]),I[m],smooth=True,flip=fl)
def passage(b,g,x,aw,ah,fw,y0,r):
    """the dressed stretch of a gate between its rubble piers: vault or lintels, wedge stones and jambs"""
    h,d=g['h'],g['d']
    t=np.linspace(np.pi,0,17); arc=[(x+np.cos(a)*aw/2,ah-aw/2+np.sin(a)*aw/2) for a in t] if not g.get('flat') else [(x-aw/2,ah),(x+aw/2,ah)]; lo=-g.get('foot',.5)-.1; pr=[(x-fw/2,lo),(x-aw/2,lo)]+arc+[(x+aw/2,lo),(x+fw/2,lo),(x+fw/2,h),(x-fw/2,h)]; m=M(); extrude(m,np.array(pr),2*y0,I['ashlar']); V=np.concatenate(m.v)
    for i,f in enumerate(m.f):   # metres on the wall and along the vault
        q=V[list(f)]; k=np.cross(q[1]-q[0],q[2]-q[0]); m.uv[i]=[(float(p[0]),float(p[2])) for p in q] if abs(k[1])>max(abs(k[0]),abs(k[2])) else [(float(p[1]),float(p[2])) for p in q] if abs(k[0])>abs(k[2]) else [(float(p[1]),float(p[0])) for p in q]
    b.merge(m)
    if g.get('flat'):
        for y in np.linspace(-y0+.35,y0-.35,max(3,int(d/1.1))): box(b,(x,y,ah+.2),(aw+1.4,.62,.42),0,I['stone'])
    else:
        for a0,a1 in zip(np.linspace(np.pi,0,12)[:-1],np.linspace(np.pi,0,12)[1:]):   # wedge stones round the arch
            e=.02; q=np.array([(x+np.cos(a)*k,ah-aw/2+np.sin(a)*k) for a,k in((a0-e,aw/2),(a1+e,aw/2),(a1+e,aw/2+.62),(a0-e,aw/2+.62))]); q[:,1]=np.minimum(q[:,1],h-.02); u=r.random()
            for s in(-1,1): V=np.r_[np.c_[q[:,0],np.full(4,s*(y0-.02)),q[:,1]],np.c_[q[:,0],np.full(4,s*(y0+.05)),q[:,1]]]; f=[[4,5,6,7],[0,1,5,4],[1,2,6,5],[2,3,7,6],[3,0,4,7]]; b.add(V,f if s>0 else [k[::-1] for k in f],None,I['stone'],u)
        for s in(-1,1):
            for y in(-1,1):
                for k in range(max(1,int(round((ah-aw/2)/.62)))): z=(ah-aw/2)*k/max(1,int(round((ah-aw/2)/.62))); box(b,(x+s*(aw/2+.33),y*(y0+.01),z+.29),(.68,.09,.57),0,I['stone'])
def castle_gate(S,g,fine=False):
    """gate in a rubble wall: piers of rough stone on both sides of a passage, spanned by a dressed arch set a little back or by long lintels. g: w, d, h of the whole, arches [[x, width, height]], flat for a lintel, crest height of the piers over the floor, foot how far the stones go below it on a slope"""
    w,d,h=g['w'],g['d'],g['h']; solid=not g['arches']; x,aw,ah=(g['arches'] or [(0.,0.,0.)])[0]; fw=0. if solid else g.get('panel',aw+1.9); rc=g.get('recess',.45); cr=g.get('crest',.7); ft=g.get('foot',.5); r=np.random.default_rng(7); b=S.g('gatebase'); top=S.g('gatetop'); y0=d/2-rc
    if not solid: passage(b,g,x,aw,ah,fw,y0,r)
    for s in(-1,1):
        x0,x1=sorted((x+s*fw/2,s*w/2)); W_=x1-x0
        if W_<.2: continue
        for y in(-1,1):
            at=lambda a,z,o,y=y,x0=x0,x1=x1:((x1-a if y>0 else x0+a),y*(d/2+(h+cr-z)*.03+o),z); H_=h+cr
            if fine: laid(b,at,W_,lambda s_:-ft,lambda s_:H_,r,g.get('size',(.5,.95)))
            q=np.array([at(0,-ft,-.04),at(W_,-ft,-.04),at(W_,H_,-.04),at(0,H_,-.04)]); b.add(q,[[0,1,2,3]],[[(0,-ft),(W_,-ft),(W_,H_),(0,H_)]],I['fieldstone'],.5)
            for k in range(max(1,int(round(W_/.9)))): n_=max(1,int(round(W_/.9))); box(top,(x0+W_*(k+.5)/n_,y*(d/2-.36),H_-.06+.03*np.sin(k*2.3+s)),(W_/n_-.02,.86,.2),0,I['stone'])
            q=np.array([(x0,y*(d/2-.78),h),(x1,y*(d/2-.78),h),(x1,y*(d/2-.78),H_),(x0,y*(d/2-.78),H_)]); b.add(q if y>0 else q[::-1],[[0,1,2,3]],[[(0,0),(W_,0),(W_,cr),(0,cr)]],I['fieldstone'],.5)
        for e,xx in((-1,x0),(1,x1)):   # the sides of the pier, towards the passage recess and towards the wall
            q=np.array([(xx,-d/2-(h+cr+ft)*.03,-ft),(xx,d/2+(h+cr+ft)*.03,-ft),(xx,d/2,h+cr),(xx,d/2-.78,h+cr),(xx,d/2-.78,h),(xx,-d/2+.78,h),(xx,-d/2+.78,h+cr),(xx,-d/2,h+cr)]); u=q[:,1:]; tr,_=tri(u); fs=[[int(v) for v in k] for k in tr]; fs=[k if np.cross(q[k[1]]-q[k[0]],q[k[2]]-q[k[0]])[0]*e>0 else k[::-1] for k in fs]; b.add(q,fs,[u[k] for k in fs],I['fieldstone'],.5)
            if fine and solid and e*s>0: laid(b,lambda a,z,o,e=e,xx=xx:(xx+e*((h+cr-z)*.03+o),(-d/2+a)*e,z),d,lambda s_:-ft,lambda s_:h+cr,r)
    top.add(np.array([(-w/2,-d/2+.3,h+.02),(w/2,-d/2+.3,h+.02),(w/2,d/2-.3,h+.02),(-w/2,d/2-.3,h+.02)]),[[0,1,2,3]],None,I[g.get('floor','pine')],.4)
    for s in(-1,1) if not solid and g.get('leaves',True) else (): box(top,(x+s*(aw/2-.08),.75,ah*.44),(.10,aw*.48,ah*.88),0,I['plank'])   # leaves standing open against the sides
def brushwood(paths,h=1.3,seed=4):
    """farmyard fence of bundled twigs held by two rails, its top uneven: paths of (x, y) or (x, y, z)"""
    S=H.Scene(); N=H.Scene(); r=np.random.default_rng(seed)
    for p in paths:
        p=np.array([[*q,0.][:3] for q in p],float); Q=along(p,.45); c=np.array([q for q,_ in Q]); L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(c,axis=0),axis=1))]; top=h*r.uniform(.86,1.1,len(c)); lo=c-[0,0,.2]; hi=c+np.c_[np.zeros((len(c),2)),top]
        for G in(S,N): g=G.g('b'); [grid(g,np.stack([lo,hi]),I['reed'],uv=np.stack([np.stack([L,L*0],1),np.stack([L,top+.2],1)]),smooth=False,flip=f) for f in(True,False)]; [box(g,q+[0,0,h*.55],(.09,.09,h*1.15),0,I['pine']) for q,_ in along(p,2.3)]; [beam(g,a+[0,0,k],b+[0,0,k],.09,.05,'pine') for a,b in zip(p[:-1],p[1:]) for k in(h*.36,h*.8)]
        g=N.g('b')
        for a,b,t0 in zip(c[:-1],c[1:],top):   # single twigs standing out of the bundle
            for _ in range(5): q=a+(b-a)*r.random(); o=r.normal(0,.05,2); z=t0*r.uniform(.9,1.18); beam(g,q+[*o,-.1],q+[*(o+r.normal(0,.05,2)),z],.022,.022,'pine')
    return S,N,[]
def cobbles(w,h,seed=5,joint=.013):
    """a stretch of fieldstones set in mud, w long and h high: round stones of 12 to 35 cm, no two alike, that stand 3 to 6 cm out of the face (y 0). Its two ends fit together"""
    from scipy.spatial import Voronoi
    from shapely.geometry import Polygon,box as rect
    r=np.random.default_rng(seed); m=M(); P=[]
    for k in range(9000):
        q=max(.056,.225*max(0,1-k/6500)**1.5*r.uniform(.75,1.)); u,v=r.uniform(0,w),r.uniform(q*.6,h-q*.6)
        if all(min(abs(u-a),w-abs(u-a))**2+((v-b)*1.12)**2>((q+g)*.93)**2 for a,b,g in P): P.append((u,v,q))
    Q=np.array([(a+s*w,b) for a,b,_ in P for s in(0,-1,1)]+[(a+s*w,2*e-b) for e in(0,h) for a,b,_ in P for s in(0,-1,1)]); V=Voronoi(Q)
    for i in range(len(P)):
        g=Polygon(V.vertices[V.regions[V.point_region[i*3]]]).intersection(rect(-w,0,2*w,h)).buffer(-joint); k=min(.05,g.area**.5*.24); g=g.buffer(-k).buffer(k)
        if g.is_empty or g.geom_type!='Polygon' or g.area<.004: continue
        e=g.exterior; n=int(np.clip(round(e.length/.065),8,14)); o=np.array([e.interpolate((j+.5)/n,True).coords[0] for j in range(n)]); o=o if g.exterior.is_ccw else o[::-1]; c=o.mean(0); up=float(np.clip(g.area**.5*.22,.03,.06))*r.uniform(.85,1.); t=r.normal(size=2)*.07
        ring=lambda s,y:np.c_[c[0]+(o[:,0]-c[0])*s,np.full(n,y)+((o-c)@t)*(s<1),c[1]+(o[:,1]-c[1])*s]
        m.add(np.r_[ring(1.,-.012),ring(.90,up*.62),ring(.58,up*.95),[[c[0],up,c[1]]]],[[b*n+j,b*n+(j+1)%n,(b+1)*n+(j+1)%n,(b+1)*n+j][::-1] for b in(0,1) for j in range(n)]+[[2*n+(j+1)%n,2*n+j,3*n] for j in range(n)],None,I['stone'],float(r.random()),True)
    return m
def mudwall(paths,h=1.55,t=.42,top='thatch'):
    """yard wall of fieldstones in mud under a ridge of straw or tiles, along paths (x, y)"""
    S=H.Scene(); g=S.g('b'); r=np.random.default_rng(5); W_=3.2
    if top=='tile': k=M(); sweep(k,[(np.cos(u)*.065,np.sin(u)*.075) for u in np.linspace(np.pi,0,5)],[np.array([0,t*.90,.0]),np.array([0,t*.12,.225])],I['ridgetile'],smooth=True); S.lib['capt']=('m',k)
    for v in range(3): S.lib[f'cobbles{v}']=('m',cobbles(W_,h-.16,5+v))
    for p in paths:
        q=np.array([[*v,0.][:3] for v in p],float)
        for a,b in zip(q[:-1],q[1:]):
            L=np.linalg.norm(b-a); d=(b-a)/L; n=np.array([d[1],-d[0],0]); sweep(g,[(-t/2,-.5),(t/2,-.5),(t/2,h),(-t/2,h)],[a-d*t/2,b+d*t/2],I['aggregate']); tiled=top=='tile'; sweep(g,[(-t*.86,h-.06),(t*.86,h-.06),(t*.86,h),(t*.16,h+.21),(-t*.16,h+.21),(-t*.86,h)] if tiled else [(-t*.95,h-.10),(t*.95,h-.10),(t*.80,h+.12),(t*.30,h+.34),(-t*.30,h+.34),(-t*.80,h+.12)],[a-d*t*(.5 if tiled else .7),b+d*t*(.5 if tiled else .7)],I['ridgetile' if tiled else top])
            if tiled:
                sweep(g,[(-.085,h+.16),(.085,h+.16),(.10,h+.30),(0,h+.35),(-.10,h+.30)],[a-d*t*.62,b+d*t*.62],I['ridgetile']); j=max(1,round((L+t)/.29))
                for i in range(j):
                    for e in(-1,1): S.put('capt',[H.frame(a-d*t/2+d*(L+t)*(i+.5)/j+(0,0,h),d*e,n*-e,(0,0,1))])
            k=max(1,round((L+t)/W_)); s=(L+t)/k/W_
            for i in range(k):
                for e in(-1,1): S.put(f'cobbles{r.integers(3)}',[H.frame(a-d*t/2+d*(L+t)/k*(i if e>0 else i+1)+n*-e*t/2,d*e*s,n*-e,(0,0,1))])
    return S,None,[]
def straw_shed(r=4.2,n=8,col=2.5,base=.5,mill=True):
    """round straw roof on a ring of plain posts over a stone floor; an ox-driven grindstone under it"""
    S=H.Scene(); g=S.g('b'); z=base+col; k=r*.70; lathe(g,[(k+1.05,-.6),(k+.95,base-.08),(k+.85,base)],24,I['fieldstone'],smooth=False); m=32
    for i in range(n): b=2*np.pi*(i+.5)/n; c=(np.cos(b)*k,np.sin(b)*k,base); lathe(g,[(.26,0),(.20,.24)],8,I['stone'],c=c); lathe(g,[(.13,.2),(.11,col+.12)],8,I['timber'],c=c,cap=False); e=2*np.pi*(i+1.5)/n; beam(g,(c[0],c[1],z-.05),(np.cos(e)*k,np.sin(e)*k,z-.05),.14,.18,'pine')
    for i in range(m): b=2*np.pi*i/m; beam(g,(np.cos(b)*.3,np.sin(b)*.3,z+r*.36),(np.cos(b)*(r-.15),np.sin(b)*(r-.15),z-.12),.08,.08,'pine')
    lathe(g,[(.25,z+r*.38),(r-.05,z-.14)],m,I['timber'],cap=False); lathe(g,[(r-.06,z-.18),(r,z-.02),(r*.985,z+.20),(r*.90,z+.46),(r*.66,z+r*.26),(r*.38,z+r*.40),(.24,z+r*.48),(.16,z+r*.56)],m,I['thatch'])
    prof=np.array([(r+.02,z+.02),(r*.985+.03,z+.22),(r*.90+.03,z+.49),(r*.66+.03,z+r*.26+.03),(r*.38+.02,z+r*.40+.03),(.26,z+r*.48+.02)])
    for i in range(14): b=2*np.pi*i/14; sweep(g,[(-.03,-.02),(.03,-.02),(.03,.02),(-.03,.02)],np.c_[prof[:,0]*np.cos(b),prof[:,0]*np.sin(b),prof[:,1]],I['timber'])
    for k_,zk in prof[1:5]: b=np.linspace(0,2*np.pi,m+1); sweep(g,[(-.03,-.02),(.03,-.02),(.03,.02),(-.03,.02)],np.c_[k_*np.cos(b),k_*np.sin(b),np.full(m+1,zk)],I['timber'],cap=False)
    if mill: lathe(g,[(1.30,base),(1.26,base+.42),(1.10,base+.50)],20,I['stone']); m_=M(); lathe(m_,[(.70,0),(.74,.24),(.70,.48)],20,I['stone']); g.merge(m_,frame((.32,0,base+1.24),(0,0,-1),(0,1,0),(1,0,0))); lathe(g,[(.09,base+.4),(.08,base+2.0)],8,I['timber']); beam(g,(-.1,0,base+1.22),(2.3,0,base+1.22),.10,.10,'pine')
    return S,None,[]
def gable_hall(w=11.8,d=36.4,h=3.7,rise=2.7,roof='reddk'):
    """long single-storey exhibition hall: ribbed metal roof with its gable to the front, a glazed front set back behind a porch with an entrance box in the middle, screens of upright fins along the porch, a timber ramp"""
    S=H.Scene(); g=S.g('b'); a,b=w/2,d/2; q=3.0; y0=-b+q; box(g,(0,q/2,h/2-.3),(w-.8,d-q,h+.6),0,I['white']); box(g,(0,-b+q/2,.02),(w-.2,q,.20),0,I['concrete'])
    W_=w-2.6; box(g,(0,y0-.04,h/2),(W_,.06,h),0,I['glass']); X=np.linspace(-W_/2,W_/2,9)
    for x in X: box(g,(x,y0-.10,h/2),(.07,.10,h),0,I['blackmetal'])
    for z in(.12,.95,1.75,2.55,h-.06): box(g,(0,y0-.10,z),(W_,.09,.06),0,I['blackmetal'])
    box(g,(0,y0-.5,2.50),(3.0,.95,.72),0,I['sand']); [box(g,(s*1.42,y0-.5,1.08),(.16,.95,2.16),0,I['sand']) for s in(-1,1)]; box(g,(0,y0-.60,1.07),(2.68,.05,2.14),0,I['pane'])
    for x in(-1.30,-.66,-.03,.03,.66,1.30): box(g,(x,y0-.65,1.07),(.05,.06,2.14),0,I['steel'])
    [box(g,(s*.12,y0-.72,1.05),(.03,.03,.9),0,I['steel']) for s in(-1,1)]; [box(g,(0,y0-.65,z),(2.68,.06,.07),0,I['steel']) for z in(.05,2.10)]
    for s in(-1,1):
        box(g,(s*(a-.85),y0-.35,h/2),(.75,.8,h),0,I['white']); [box(g,(s*(a-.12),y,h/2),(.24,.24,h+.2),0,I['maroon']) for y in(-b+.2,y0+.2)]
        for y in np.arange(-b+.55,y0,.22): box(g,(s*(a-.10),y,h/2+.1),(.16,.05,h-.2),0,I['maroon'])
        for y in np.arange(y0+3.2,b-2,4.4): box(g,(s*(a-.38),y,h*.62),(.08,2.6,1.15),0,I['pane']); [box(g,(s*(a-.35),y+o,h*.62),(.08,.07,1.2),0,I['white']) for o in(-1.3,0,1.3)]; [box(g,(s*(a-.35),y,h*.62+o),(.10,2.67,.07),0,I['white']) for o in(-.6,.6)]
    box(g,(0,b+.02,1.1),(1.9,.10,2.2),0,I['blackmetal']); box(g,(0,b+.05,1.1),(1.7,.10,2.0),0,I['steel'])
    for s in(-1,1): box(g,(s*a*.55,b+.02,h*.6),(2.2,.10,1.3),0,I['white']); box(g,(s*a*.55,b+.05,h*.6),(2.0,.10,1.1),0,I['pane']); box(g,(s*a*.55,b+.08,h*.6),(.06,.08,1.1),0,I['white'])
    e,f=a+.55,b+.45; box(g,(0,0,h+.32),(2*e,2*f,.70),0,I['white']); z=h+.67; R=[(-e+.25,-f+.2,z),(e-.25,-f+.2,z),(0,-f+.2,z+rise),(-e+.25,f-.2,z),(e-.25,f-.2,z),(0,f-.2,z+rise)]
    g.add(np.array(R),[[0,1,2],[4,3,5]],None,I[roof],.4); L=np.hypot(e,rise); g.add(np.array(R),[[1,4,5,2],[3,0,2,5]],[[(-f,0),(f,0),(f,L),(-f,L)]]*2,I[roof],.4)
    for x in np.arange(-e+.65,e-.4,.42): u=rise*(1-abs(x)/(e-.25)); box(g,(x,-f+.17,z+u/2),(.05,.07,u),0,I[roof]); box(g,(x,f-.17,z+u/2),(.05,.07,u),0,I[roof])
    k=np.hypot(e-.25,rise)
    for y in np.arange(-f+.5,f-.3,.6):
        for s in(-1,1): q_=np.array([(e-.25)/k,0,-s*rise/k]); box(g,(0,0,0),(k,.05,.07),0,I[roof],T=H.frame((s*(e-.25)/2,y,z+rise/2),q_,(0,1,0),np.cross(q_,(0,1,0))))
    box(g,(0,0,z+rise+.02),(.34,2*f-.3,.10),0,I[roof])
    [box(g,(s*1.5,-b-2.0,.95),(.08,4.0,.08),0,I['timber']) for s in(-1,1)]; [box(g,(s*1.5,-b-2.0,.55),(.05,4.0,.06),0,I['timber']) for s in(-1,1)]; [box(g,(s*1.5,y,.45),(.09,.09,1.0),0,I['timber']) for s in(-1,1) for y in(-b-3.9,-b-2.,-b-.2)]; box(g,(0,-b-1.4,.02),(2.9,5.2,.16),0,I['timber']); return S,None,[]
def wall_gate(**g):
    """an opening through a rubble wall with no hall over it"""
    F=H.Scene(); N=H.Scene(); castle_gate(F,g); castle_gate(N,g,True); return F,N,[]
def stepped_pond(w=21.,d=12.,inset=(6.,6.,1.6,6.4),h=6.5,n=17,flight_=(1,-1),rail_=True):
    """a pond walled with courses of rubble, each set back from the one below, and a flight of stairs down to the water. The rim is z 0, the bottom -h; inset is how far the foot of the right, left, back and front sides stands in from the rim"""
    S=H.Scene(); N=H.Scene(); r=np.random.default_rng(8); k=h/n; ir,il,ib,if_=inset; w2=w-ir-il; d2=d-ib-if_; mx,my=(il-ir)/2,(if_-ib)/2
    for G,fine in((S,False),(N,True)):
        g=G.g('b')
        for i in range(n):
            u0,u1=i/n,(i+1)/n; z1,z0=-k*i,-k*(i+1); X0,X1,Y0,Y1=-w/2+il*u0,w/2-ir*u0,-d/2+if_*u0,d/2-ib*u0; x0,x1,y0,y1=-w/2+il*u1,w/2-ir*u1,-d/2+if_*u1,d/2-ib*u1
            for a,b,a2,b2,ax in(((X0,Y0),(X1,Y0),(x0,y0),(x1,y0),0),((X1,Y1),(X0,Y1),(x1,y1),(x0,y1),0),((X1,Y0),(X1,Y1),(x1,y0),(x1,y1),1),((X0,Y1),(X0,Y0),(x0,y1),(x0,y0),1)):
                a,b,a2,b2=[np.array([*v,0.]) for v in(a,b,a2,b2)]; L=float(np.linalg.norm(b-a)); t=(b-a)/L; o=np.array([-t[1],t[0],0.]); up=np.array([0,0,1.]); q=np.array([b+up*z0,a+up*z0,a+up*z1,b+up*z1]); g.add(q[::-1],[[0,1,2,3]],[[(0,z1),(L,z1),(L,z0),(0,z0)]],I['fieldstone'],.5); q=np.array([a+up*z0,b+up*z0,b2+up*z0,a2+up*z0]); g.add(q,[[0,1,2,3]],[[(v[ax],v[1-ax]) for v in q]],I['fieldstone'],.4)
                if fine:
                    s=0.; run=float(np.linalg.norm((a2-a)*(1-abs(t))))
                    while s<L-.05:
                        e=min(L,s+r.uniform(.3,.95)); e=L if L-e<.25 else e; hh=k*r.uniform(.8,1.06); c=a+t*(s+e)/2+o*(.02+r.uniform(-.03,.05)); box(g,(*c[:2],z0+hh/2),(e-s-.02,.34,hh) if ax==0 else (.34,e-s-.02,hh),0,I['stone']); s=e
        st=int(n*.55)
        for i in range(st): z=-h+k*(st-i); box(g,(mx-w2/2+.2+i*.36,my-d2/2-.75,z-k*2),(.40,1.6,k*4),0,I['stone'])   # stairs along the front from a ledge down to the water
        if rail_:
            c=np.array([(-w/2-1.1,-d/2-1.1,0),(w/2+1.1,-d/2-1.1,0),(w/2+1.1,d/2+1.1,0),(-w/2-1.1,d/2+1.1,0),(-w/2-1.1,-d/2-1.1,0)],float)
            for q_,_ in along(c,2.2): box(g,q_+[0,0,.5],(.07,.07,1.1),0,I['blackmetal'])
            for a_,b_ in zip(c[:-1],c[1:]): [beam(g,a_+[0,0,z],b_+[0,0,z],.05,.05,'blackmetal') for z in(.14,.62,.98)]; fine and [box(g,q_+[0,0,.38],(.03,.03,.48),0,I['blackmetal']) for q_,_ in along(np.array([a_,b_]),.32)]
    return S,N,[]
def trace(w=35.,d=18.,h=.35,nx=8,ny=5,kind='pad',size=2.4,skip=(),edge=2.,slope=.9):
    """where a lost building stood: a turfed platform with its footings shown by pads, round stones or posts. skip: grid places that hold none"""
    S=H.Scene(); g=S.g('b'); a=np.array([(-w/2,-d/2),(w/2,-d/2),(w/2,d/2),(-w/2,d/2)]); b=a+np.sign(a)*slope; A=np.r_[np.c_[b,np.full(4,-.15)],np.c_[a,np.full(4,h)]]; g.add(A,[[4,5,6,7]]+[[i,(i+1)%4,4+(i+1)%4,4+i] for i in range(4)],None,I['lawn'],.5)
    for i,x in enumerate(np.linspace(-w/2+edge,w/2-edge,nx)):
        for j,y in enumerate(np.linspace(-d/2+edge,d/2-edge,ny)):
            if [i,j] in [list(k) for k in skip]: continue
            if kind=='pad': box(g,(x,y,h-.02),(size,size,.10),.01,I['granite'],rnd=((i*7+j*3)%10)/10)
            else: k=1+.18*np.sin(i*5+j*3); lathe(g,[(size*.55*k,h-.1),(size*.52*k,h+(.06 if kind=='stone' else .34)),(size*.40*k,h+(.13 if kind=='stone' else .36))],9,I['stone' if kind=='stone' else 'bark'],c=(x,y,0))
    return S,None,[]
def stones(paths,size=.42,seed=3):
    """rough stones laid end to end along paths, half sunk in the ground"""
    S=H.Scene(); g=S.g('b'); r=np.random.default_rng(seed)
    for p in paths:
        q=np.array([[*v,0.][:3] for v in p],float); L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(q,axis=0),axis=1))]; u=0.
        while u<L[-1]:
            l=size*r.uniform(.75,1.6); c=np.array([np.interp(u+l/2,L,q[:,k]) for k in range(3)]); e=np.array([np.interp(min(u+l/2+.3,L[-1]),L,q[:,k])-np.interp(max(u+l/2-.3,0),L,q[:,k]) for k in range(2)]); box(g,c+[*r.normal(0,.04,2),.02],(l*.95,size*r.uniform(.7,1.),size*r.uniform(.45,.75)),.06,I['stone'],rnd=r.random(),T=None if False else T(c+[0,0,0],rz=float(np.arctan2(e[1],e[0]))+r.normal(0,.08))@T(-c)); u+=l
    return S,None,[]
def ribbed_hall(w=41.,d=20.,h=3.4,rise=5.2,n=8):
    """exhibition hall of bare concrete: ribs that rise from the ground, carry dark roof slopes between them and meet at a glazed ridge"""
    S=H.Scene(); g=S.g('b'); xs=np.linspace(-w/2,w/2,n+1); prof=np.array([(d/2+3.4,-.3),(d/2+2.7,1.6),(d/2+1.2,h+.2),(d/4+.8,h+rise*.52),(1.7,h+rise)]); box(g,(0,0,h/2-.2),(w-1.2,d-1.,h+.4),0,I['concrete'])
    for s in(-1,1):
        for x in xs: sweep(g,[(-.28,-.45),(.28,-.45),(.28,.45),(-.28,.45)],np.c_[np.full(5,x),s*prof[:,0],prof[:,1]+.25],I['white'])
        P_=np.c_[prof[2:],]; [grid(g,np.stack([np.c_[np.full(3,x0+.28),s*P_[:,0],P_[:,1]],np.c_[np.full(3,x1-.28),s*P_[:,0],P_[:,1]]],0),I['roof_grey' if False else 'blackmetal'],smooth=False,flip=s<0) for x0,x1 in zip(xs,xs[1:])]
        [box(g,((x0+x1)/2,s*(d/2-.45),h*.52),(x1-x0-1.4,.12,h*.62),0,I['glass']) for x0,x1 in zip(xs,xs[1:])]; V=np.array([(-1.7,h+rise),(0,h+rise+1.),(1.7,h+rise)]) if s>0 else None
    for i,j in((0,1),(1,2)): grid(g,np.array([[(-w/2,V[i][0],V[i][1]),(w/2,V[i][0],V[i][1])],[(-w/2,V[j][0],V[j][1]),(w/2,V[j][0],V[j][1])]]),I['pane'],smooth=False,flip=True)
    for s in(-1,1):
        o=np.array([(-d/2-1.2,h),(-d/4-.8,h+rise*.52),(-1.7,h+rise),(0,h+rise+1.),(1.7,h+rise),(d/4+.8,h+rise*.52),(d/2+1.2,h)]); q=np.c_[np.full(7,s*(w/2-.3)),o]; g.add(q,[list(range(7)) if s>0 else list(range(7))[::-1]],None,I['concrete'],.5)
    return S,None,[]
def chips(q,size,depth,r,ratio=1.,tilt=.5,step=.5):
    """how far broken rock stands out at the points q (.., 2): blocks about `size` metres wide with nearly flat faces, each at its own depth and tilt, parted by joints. ratio: height of a block over its width"""
    from scipy.spatial import cKDTree
    p=np.asarray(q,float)/[size,size*ratio]; P_=p.reshape(-1,2); lo,hi=P_.min(0)-1.2,P_.max(0)+1.2; n=int(np.prod(hi-lo)*1.15)+6; c=r.uniform(lo,hi,(n,2)); a=r.normal(0,.4,n); u=r.normal(0,step,n); g=r.normal(0,tilt,(n,2)); i=cKDTree(c).query(P_,6)[1]; e=P_[:,None]-c[i]; ca,sa=np.cos(a[i]),np.sin(a[i])
    m=np.maximum(np.abs(e[...,0]*ca+e[...,1]*sa),np.abs(e[...,1]*ca-e[...,0]*sa))*1.25; return (depth*(u[i]+(g[i]*e).sum(-1)-np.clip(m,0,1.25)**4)).max(1).reshape(p.shape[:-1])
def rockface(path,rows,lean=36.,seed=5,cell=.62,spots=None,wide=(2.4,6.2),drop=(3.6,8.5),stand=1.5,shrubs=.07):
    """broken rock face on a steep slope. Upright joints part it into columns `wide` metres across, and each column falls in walls `drop` metres high with a ledge at the foot of each; shrubs grow on the ledges. path runs along the top with the open side on its right; rows are the ground heights, one row per station of the path, spread evenly from it to `lean` metres out. The rock stands `stand` metres out of the ground on average, so that soil shows on the ledges, and goes under it at its rim and outside `spots`, the bare parts [along, down, half width, half height] as shares of the face"""
    from sights import run,tuft
    from scipy.spatial import cKDTree
    from scipy.ndimage import gaussian_filter as G,map_coordinates
    rows=np.array(rows,float); out=[]; big=np.random.default_rng(seed+1).normal(size=(160,90)); big=G(big,.9); big/=big.std(); noise=lambda q,a,b,o=4:map_coordinates(big,[o+q[...,0]/a,40+q[...,1]/b],order=1,mode='wrap')
    for cell_ in(cell*2,cell):
        S=H.Scene(); g=S.g('b'); r=np.random.default_rng(seed); s,C,d,N=run(path,cell_); n=len(s); fine=np.linspace(0,lean,160); K=np.linspace(0,len(rows)-1,n); Z=map_coordinates(rows,np.meshgrid(K,np.linspace(0,rows.shape[1]-1,160),indexing='ij'),order=1); Z=np.minimum.accumulate(Z,1)-fine*1e-3; low=Z.min(); k=int((Z[:,0]-low).max()/cell_)+2
        u=np.linspace(0,1,k)[:,None]; z=Z[:,0]+(low-Z[:,0])*u; j=r.uniform(-.36,.36,(2,k,n))*cell_; j[:,[0,-1]]=0; j[:,:,[0,-1]]=0; z=z+j[1]; q=np.stack([s+j[0],z],-1);   # shaken, so that no row of squares shows
        T_=lambda i,h:np.interp(-h,-Z[i],fine); t=np.stack([T_(i,z[:,i]) for i in range(n)],1); L=s[-1]
        B=np.r_[-3,-3+np.cumsum(r.uniform(*wide,int((L+16)/wide[0])+4))]; x=q[...,0]+.55*noise(q,6.,5.)+.25*noise(q,2.2,2.6,50); col=np.clip(np.searchsorted(B,x)-1,0,len(B)-2); gap=np.minimum(x-B[col],B[col+1]-x); o=np.zeros_like(t)
        for e in np.unique(col):
            W=np.r_[Z.max()+r.uniform(0,drop[1]),0]; W=np.r_[W[0],W[0]-np.cumsum(r.uniform(*drop,60))]; hang,own=r.uniform(.55,1.,61),r.normal(0,.55,61); w=col==e; y=z[w]+.35*noise(q[w],1.7,3.,20); a=np.clip(np.searchsorted(-W,-y),1,60); foot=np.maximum(W[a],low); ii=np.nonzero(w)[1]; tf=np.array([T_(i,h) for i,h in zip(ii,foot)]); o[w]=(tf-t[w])*hang[a]+own[a]-(tf-np.array([T_(i,h) for i,h in zip(ii,np.minimum(W[a-1],Z[ii,0]))]))*.42
        o+=stand-1.7*np.clip(1-gap/.5,0,1)+chips(q,2.7,.62,r,2.3,.42,.9)+chips(q,1.3,.07,r,1.8,.5,.8)*(cell_==cell)
        m=np.clip((np.max([1-np.hypot((q[...,0]/L-a)/c_,(u-b)/d_) for a,b,c_,d_ in spots],0) if spots else 1.)*3.2+.55*noise(q,3.1,3.6,80),0,1); e=np.clip(np.minimum(np.minimum(s,L-s)[None],(np.minimum(u,1-u) if spots else u+.1)*(Z.max()-low))/2.2+.4*noise(q,2.4,2.4,110),0,1)*m; o=np.maximum(o,.25)*e-3.4*(1-e); X=t+o
        Cj,Nj=(np.stack([np.interp(q[...,0],s,A[:,i]) for i in range(2)],-1) for A in(C,N))   # each block between joints is of one stone
        cut=q/[2.6,5.4]+.35*np.stack([noise(q,2.,2.,10),noise(q,2.,2.,130)],-1); seeds=r.uniform(cut.reshape(-1,2).min(0)-1,cut.reshape(-1,2).max(0)+1,(int(np.prod(np.ptp(cut.reshape(-1,2),axis=0)+2)*1.1)+4,2)); block=cKDTree(seeds).query(cut.reshape(-1,2))[1].reshape(z.shape); hue=r.normal(size=len(seeds))
        P_=np.stack([Cj[...,0]-Nj[...,0]*X,Cj[...,1]-Nj[...,1]*X,z],2); f=o>-2.3; show=f[1:,1:]|f[:-1,1:]|f[1:,:-1]|f[:-1,:-1]; a_,b_=np.nonzero(show); F=np.stack([a_*n+b_,(a_+1)*n+b_,(a_+1)*n+b_+1,a_*n+b_+1],1); V=P_.reshape(-1,3); nn=np.cross(V[F[:,2]]-V[F[:,0]],V[F[:,3]]-V[F[:,1]]); nn/=np.linalg.norm(nn,axis=1)[:,None]+1e-9
        if (nn@-np.array([N[:,0].mean(),N[:,1].mean(),0])).sum()<0: F=F[:,::-1]; nn=-nn
        U,Q=np.unique(F,return_inverse=True); Q=Q.reshape(-1,4); k0=len(g.mat); g.add(V[U],Q.tolist(),None,I['stone'],.03,False); soil=noise(q,2.6,3.0,20)[a_,b_]; tone=hue[block[a_,b_]]
        for i,(v,up,m_) in enumerate(zip(tone,nn[:,2],soil)): x='duff' if up>.60 or m_<-1.15 else 'plasterd' if v>-.25 else 'stone'; g.mat[k0+i]=I[x]; g.rnd[k0+i]=(0.,.161,.194)[int(v*50)%3] if x=='stone' else float(v*7%1)
        r=np.random.default_rng(seed+2); w=np.nonzero((np.abs(o[a_,b_])<4)&(e[a_,b_]>.3))[0]; c=V[F[w]].mean(1); p=np.where((nn[w,2]>.5)|(soil[w]<-1.15),1.,.10); A=np.linalg.norm(np.cross(V[F[w,2]]-V[F[w,0]],V[F[w,3]]-V[F[w,1]]),axis=1)/2; h=r.choice(len(w),int(A.sum()*shrubs),p=p*A/(p*A).sum()) if len(w) else []
        for v in range(3):
            b=M(); [tuft(b,np.clip(r.normal(size=3)*[.42,.42,.26],-.8,.8)+[0,0,.34],.27,'leaf',r) for _ in range(30)]; b.rnd=[.3*v+.1*y for y in b.rnd]; S.lib[f'scrub{v}']=('m',b)
        for y in h: S.put(f'scrub{r.integers(3)}',[T(c[y]-[0,0,.1],rz=r.random()*6.28,s=(1,1,r.uniform(.8,1.3)))@np.diag([*[r.uniform(.7,1.9)]*3,1])])
        out.append(S)
    return out[0],out[1],[]
def boulders(stones,seed=3):
    """rocks with broken, worn faces, half sunk in the ground: [x, y, z of the foot, width, depth, height, turn in degrees]"""
    out=[]
    for m,k in((14,8),(30,17)):
        S=H.Scene(); g=S.g('b'); r=np.random.default_rng(seed)
        for x,y,z,w,d,h,a in stones:
            n=r.normal(size=(15,3)); n[:,2]=np.abs(n[:,2])*.7; n/=np.linalg.norm(n,axis=1)[:,None]; q=np.r_[n,[[1,.1,.12],[-1,.06,.10],[.08,1,.16],[-.1,-1,.10],[.12,-.08,1],[0,0,-1]]]; e=np.r_[r.uniform(.84,1.12,15),r.uniform(.80,.95,4),.86,1.4]; t=np.linspace(0,2*np.pi,m+1); f=np.linspace(-.42,np.pi/2,k)[:,None]; U=np.stack([np.cos(f)*np.cos(t),np.cos(f)*np.sin(t),np.broadcast_to(np.sin(f),(k,m+1))],2)
            R=(np.maximum(np.einsum('ijk,lk->ijl',U,q)/e,0)**22).sum(2)**(-1/22); w_=np.sin(U@r.normal(0,5,3)+r.uniform(0,6))+np.sin(U@r.normal(0,8,3)+r.uniform(0,6)); R=R*(1+.022*w_); R[:,-1]=R[:,0]; b=np.radians(a); L=U*R[...,None]*[w/2,d/2,h]; P_=np.stack([x+L[...,0]*np.cos(b)-L[...,1]*np.sin(b),y+L[...,0]*np.sin(b)+L[...,1]*np.cos(b),z+L[...,2]],2); grid(g,P_,I['stone'],smooth=True,rnd=float(r.uniform(.0,.16)),flip=True)
        out.append(S)
    return out[0],out[1],[]
def pontoon(l=60.,w=7.):
    """floating landing stage with a railing and a shelter over the middle"""
    S=H.Scene(); g=S.g('b'); box(g,(0,0,.15),(l,w,.9),0,I['steel']); box(g,(0,0,.64),(l-.2,w-.2,.08),0,I['plank' if False else 'pine']); [(box(g,(0,s*(w/2-.15),1.62),(l,.06,.06),0,I['white']),box(g,(0,s*(w/2-.15),1.15),(l,.04,.04),0,I['white'])) for s in(-1,1)]
    for x in np.arange(-l/2+.3,l/2,2.4): [box(g,(x,s*(w/2-.15),1.12),(.07,.07,1.),0,I['white']) for s in(-1,1)]
    for x in(-l*.16,-l*.05,l*.05,l*.16): [box(g,(x,s*w*.33,2.05),(.16,.16,2.8),0,I['white']) for s in(-1,1)]
    box(g,(0,0,3.5),(l*.36,w*.86,.18),0,I['navy']); return S,None,[]
def park_bridge(l=60.,w=2.6,rise=.9,deep=1.6,bay=2.3):
    """long timber footbridge on pairs of concrete posts, along y: red posts with green balls, green boards with cut-out lozenges between the rails"""
    def make(fine):
        S=H.Scene(); g=S.g('bridge' if fine else 'far'); n=33; Y=np.linspace(-l/2,l/2,n); z=lambda y:.12+rise*(1-(2*y/l)**2); P_=np.c_[Y*0,Y,z(Y)]
        grid(g,np.stack([P_+[-w/2,0,0],P_+[w/2,0,0]],0),I['pine'],smooth=False); grid(g,np.stack([P_+[-w/2,0,-.12],P_+[w/2,0,-.12]],0),I['reddk'],smooth=False,flip=True)
        if fine: [box(g,(0,y,z(y)+.012),(w-.16,.235,.03),0,I['pine'],rnd=(i*.618)%1) for i,y in enumerate(np.arange(-l/2+.14,l/2-.1,.25))]
        for s in(-1,1):
            for x,dz,a,h,m in((w/2+.02,-.26,.12,.42,'reddk'),(w/2,.20,.09,.12,'red'),(w/2,.76,.11,.10,'red')): sweep(g,[(-a,-h/2),(a,-h/2),(a,h/2),(-a,h/2)] if m=='reddk' else [(-a/2,-h/2),(a/2,-h/2),(a/2,h/2),(-a/2,h/2)],P_+[s*x,0,dz],I[m])
            ys=np.linspace(-l/2+.1,l/2-.1,int(round(l/bay))+1)
            for y in ys:
                box(g,(s*w/2,y,z(y)+.36),(.17,.17,1.10),0,I['red']); lathe(g,[(.05,.90),(.09,.93),(.135,1.02),(.13,1.10),(.07,1.18),(0,1.20)],10 if fine else 6,I['green'],c=(s*w/2,y,z(y)))
            for y0,y1 in zip(ys,ys[1:]):
                k=2 if fine else 1
                for j in range(k):
                    a,b=y0+.09+(y1-y0-.18)*j/k,y0+.09+(y1-y0-.18)*(j+1)/k; c=(a+b)/2; hw,hh=((b-a)*.32,.10) if fine else ((b-a)*.24,.09); o=np.array([(a,.26),(c,.26),(b,.26),(b,.485),(b,.71),(c,.71),(a,.71),(a,.485)]); i=np.array([(c-hw*.55,.485-hh*.8),(c,.485-hh),(c+hw*.55,.485-hh*.8),(c+hw,.485),(c+hw*.55,.485+hh*.8),(c,.485+hh),(c-hw*.55,.485+hh*.8),(c-hw,.485)])
                    for e in(-1,1): Q=np.r_[o,i]; V=np.c_[np.full(16,s*w/2+e*.018),Q[:,0],Q[:,1]+z(Q[:,0])]; g.add(V,[(f if e>0 else f[::-1]) for f in([t,(t+1)%8,8+(t+1)%8,8+t] for t in range(8))],None,I['green'],.5)
                    fine and [g.add([[s*w/2-.018,*p0],[s*w/2+.018,*p0],[s*w/2+.018,*p1],[s*w/2-.018,*p1]],[[0,1,2,3],[3,2,1,0]],None,I['plaster'],.5) for p0,p1 in zip(np.c_[i[:,0],i[:,1]+z(i[:,0])],np.roll(np.c_[i[:,0],i[:,1]+z(i[:,0])],-1,0))]
        for y in np.arange(-l/2+2.,l/2-1.9,(l-4)/round((l-4)/3.0)-1e-6): [lathe(g,[(.17,-deep-.6),(.17,z(y)-.58)],10 if fine else 6,I['concrete'],c=(s*w*.40,y,0),cap=False) for s in(-1,1)]; box(g,(0,y,z(y)-.50),(w+.35,.26,.22),0,I['reddk'])
        return S
    return make(False),make(True),[]
def tablets(path,step=1.15,caps=4,seed=6):
    """a row of memorial stones set side by side along a path (x, y, z) on a low stone kerb; the last few wear roof stones"""
    S=H.Scene(); g=S.g('b'); r=np.random.default_rng(seed); Q=along(np.array([[*q,0.][:3] for q in path],float),step); n=len(Q)
    for i,(q,d) in enumerate(Q):
        a=float(np.arctan2(d[1],d[0])); W=T(q,rz=a); cap=i>=n-caps; h=r.uniform(1.15,1.75) if not cap else 1.9; w=r.uniform(.42,.6); m=I['marble' if r.random()<.35 else 'stone'] if not cap else I['dark']; box(g,(0,0,.0),(step+.04,.95,.5),0,I['granite'],T=W); box(g,(0,0,.25+h/2),(w,.17,h),0,m,T=W)
        if cap: box(g,(0,0,.25+h+.12),(.95,.62,.24),0,I['stone'],T=W); box(g,(0,0,.25+h+.33),(.62,.32,.2),0,I['stone'],T=W)
        elif r.random()<.5: box(g,(0,0,.25+h+.03),(w*.8,.17,.1),0,m,T=W)
    return S,None,[]
MAKE.update(rampart=rampart,brushwood=brushwood,wall_gate=wall_gate,stepped_pond=stepped_pond,tablets=tablets,park_bridge=park_bridge,trace=trace,stones=stones,ribbed_hall=ribbed_hall,pontoon=pontoon,rockface=rockface,boulders=boulders,mudwall=mudwall,straw_shed=straw_shed,gable_hall=gable_hall)
def rubble_bridge(l=12.,w=2.6,deep=2.4,arches=3,h=.95,cap='sand'):
    """narrow garden bridge along y: field stone sides pierced by round arches, carried up as parapets under a plastered coping"""
    def make(fine):
        import place as PL
        S=H.Scene(); g=S.g('far' if not fine else 'bridge'); W=T(rz=np.pi/2); a_=(l-1.6)/arches; aw=a_*.72; pr=[(-l/2,-deep)]
        for i in range(arches): c=-l/2+.8+a_*(i+.5); t=np.linspace(np.pi,0,13 if fine else 7); pr+=[(c+np.cos(q)*aw/2,-deep+.35+np.sin(q)*min(aw/2,deep*.72)) for q in t]
        for s in(-1,1): m=M(); extrude(m,np.array(pr+[(l/2,-deep),(l/2,h),(-l/2,h)]),.34,I['fieldstone'],T=T((s*(w/2-.17),0,0))@W); PL.metric(m); g.merge(m); box(g,(s*(w/2-.17),0,h+.07),(.50,l+.12,.15),0,I[cap])
        m=M(); extrude(m,np.array(pr+[(l/2,-deep),(l/2,.05),(-l/2,.05)]),w-.7,I['fieldstone'],T=W); PL.metric(m); g.merge(m); box(g,(0,0,.06),(w-.68,l,.06),0,I[cap])
        return S
    return make(False),make(True),[pt('hongye',w/2,0,-.3,(1,0,0))]
MAKE['rubble_bridge']=rubble_bridge
def chunk(g,R,mat,r=None,b=.016):
    """one dressed stone with worn edges. R: outlines (x0,x1,y0,y1,z) from bottom to top"""
    R=[np.array(q,float) for q in R]; lo,hi=R[0].copy(),R[-1].copy(); s=np.array([1,-1,1,-1,0])*b; R=[lo+s,lo+[0,0,0,0,b],*R[1:-1],hi-[0,0,0,0,b],hi+s]
    V=np.concatenate([[(x0+b,y0,z),(x1-b,y0,z),(x1,y0+b,z),(x1,y1-b,z),(x1-b,y1,z),(x0+b,y1,z),(x0,y1-b,z),(x0,y0+b,z)] for x0,x1,y0,y1,z in R]); n=len(R); F=[[k*8+i,k*8+(i+1)%8,k*8+8+(i+1)%8,k*8+8+i] for k in range(n-1) for i in range(8)]
    g.add(V,F+[list(range(8))[::-1],[(n-1)*8+i for i in range(8)]],None,I[mat],r)
THIRDS=lambda a=.335,b=.665:[(p,q,u,v) for i,(p,q) in enumerate(((0,a),(a,b),(b,1))) for j,(u,v) in enumerate(((0,a),(a,b),(b,1))) if not i==j==1]
def PIN(c=.62):
    e=1-c; return [(0,c,0,e),(1-e,1,0,c),(e,1,c,1),(0,e,e,1)]
AGED=(.0,.065,.097,.097,.129,.129)   # shares of the stone palette that read as old, stained granite
def masonry_course(g,r,z,P,cells,mat='stone',gap=.004,core=True,tone=AGED):
    """a ring of stones on a square plan. P: (half width, height above z) from bottom to top; cells: outlines of the stones as fractions of the width"""
    for a,b,c,d in cells:
        f=lambda t,w,s:-w+2*w*t+(0 if t in(0,1) else s*gap); o=r.uniform(-.004,.004); chunk(g,[(f(a,w+o,1),f(b,w+o,-1),f(c,w+o,1),f(d,w+o,-1),z+h) for w,h in P],mat,r.choice(tone))
    if core: w=min(p[0] for p in P)-.03; box(g,(0,0,z+P[-1][1]/2),(2*w,2*w,P[-1][1]-.01),0,I['dark'])
def eave_stones(g,r,z,W,wi,t,rise,lift,cuts=(.34,.66),mat='stone',under='stone'):
    """thin wide roof stone in eight pieces: a gentle slope, a soft ridge along each hip and tips that turn up"""
    n=9; q=np.linspace(0,1,n); e=np.r_[-W,-W+.03,-W+(2*W*cuts[0]-.0)*q[1:]] ; L=[np.unique(e.round(4)),np.linspace(-W+2*W*cuts[0],-W+2*W*cuts[1],4),np.unique((-e[::-1]).round(4))]; L[2]=np.unique(np.r_[-W+2*W*cuts[1],L[2][L[2]>-W+2*W*cuts[1]+.02]])
    def top(x,y):
        d=np.maximum(abs(x),abs(y)); s=np.minimum(abs(x),abs(y)); k=np.clip((W-d)/(W-wi),0,1); c=np.clip((s/W-.79)/.21,0,1); return z+t+rise*k**.92+lift*c**1.7+np.where(d-s<.012,.030*np.clip(1-k,0,1)**.5+.012,0)-np.where(d>W-.012,.022,0)
    def bot(x,y): d=np.maximum(abs(x),abs(y)); s=np.minimum(abs(x),abs(y)); c=np.clip((s/W-.79)/.21,0,1); return z+lift*.60*c**1.7+.03*np.clip((d-wi)/(W-wi),0,1)
    for i in range(3):
        for j in range(3):
            if i==j==1: continue
            X,Y=L[i].copy(),L[j].copy(); G=.004
            if i>0: X[0]+=G
            if i<2: X[-1]-=G
            if j>0: Y[0]+=G
            if j<2: Y[-1]-=G
            o=r.uniform(-.004,.004); a,b=len(X),len(Y); x,y=np.meshgrid(X,Y,indexing='ij'); rn=r.uniform(.22,.55); dk=r.choice(AGED)
            for h,m,up in((top,mat,True),(bot,under,False)):
                V=np.stack([x,y,h(x,y)+o],-1).reshape(-1,3); F=[]
                for u in range(a-1):
                    for v in range(b-1):
                        A,B,C,D=u*b+v,(u+1)*b+v,(u+1)*b+v+1,u*b+v+1; f=[[A,B,C],[A,C,D]] if X[u]*Y[v]>=0 else [[A,B,D],[B,C,D]]; F+=f if up else [w[::-1] for w in f]
                g.add(V,F,None,I[m],rn if up else dk,up)
            ed=[(x[:,0],y[:,0]),(x[-1],y[-1]),(x[::-1,-1],y[::-1,-1]),(x[0,::-1],y[0,::-1])]
            for ex,ey in ed: zb,zt=bot(ex,ey)+o,top(ex,ey)+o; grid(g,np.stack([np.c_[ex,ey,zb],np.c_[ex,ey,zt]],0),I[mat],smooth=False,rnd=rn)
def baekje_pagoda(foot=((1.8375,.30),(1.655,.27),(1.525,.41),(1.60,.245)),
                  tiers=((1.225,1.205,1.545,1.275,.22,1.49,.30,2.00,.355,0,0),(.925,.915,.33,.965,.21,1.215,.275,1.755,.315,1.00,.225),(.750,.740,.30,.785,.20,1.045,.255,1.545,.325,.795,.175),(.565,.555,.255,.595,.16,.875,.25,1.325,.32,.63,.165),(.405,.40,.19,.44,.15,.665,.275,1.12,.33,.475,.165)),noban=(.275,.40)):
    """five-storey stone pagoda put together like timber: a low plinth, corner posts that lean in with slabs between them, square and round-bellied corbels, thin wide roof stones"""
    S=H.Scene(); g=S.g('pagoda'); r=np.random.default_rng(9); z=0.; P=[]
    masonry_course(g,r,-.35,[(foot[0][0]+.10,0),(foot[0][0]+.10,.37)],THIRDS(.3,.62),'rock'); w,h=foot[0]; masonry_course(g,r,z,[(w,0),(w,h)],THIRDS(.325,.67)); z+=h; w,h=foot[1]; masonry_course(g,r,z,[(w,0),(w-.01,h)],THIRDS(.335,.66)); z+=h
    w,h=foot[2]; f=[0,.18,.41,.59,.82,1]; masonry_course(g,r,z,[(w,0),(w-.006,h)],[c for i in range(5) for j in range(5) if i in(0,4) or j in(0,4) for c in[(f[i],f[i+1],f[j],f[j+1])]]); P.append(pt('gidan',.3,-w,z+h*.5)); z+=h
    w,h=foot[3]; masonry_course(g,r,z,[(w,0),(w,h-.035),(w-.09,h)],THIRDS(.34,.655)); box(g,(0,0,z+h-.02),(w*.8,w*.8,.03),0,I['stone']); z+=h
    for i,(w0,w1,h,wa,ha,wb,hb,W,hr,wp,hp) in enumerate(tiers):
        if hp: masonry_course(g,r,z,[(wp,0),(wp,hp*.62),(wp-.035,hp)],PIN(.57 if i%2 else .63)); z+=hp
        if i==0:   # posts stand a little proud of the slabs and lean inwards
            e=.208; [chunk(g,[(-w0 if a<0 else w0-2*e*w0,-w0+2*e*w0 if a<0 else w0,-w0 if b<0 else w0-2*e*w0,-w0+2*e*w0 if b<0 else w0,z),*[(*(lambda v,k:(-v if a<0 else v-k,-v+k if a<0 else v,-v if b<0 else v-k,-v+k if b<0 else v))(w0+(w1-w0)*u,2*e*w0*(1-.10*u**1.6)),z+h*u) for u in(.35,.7,1.)]],'stone',r.choice(AGED)) for a in(-1,1) for b in(-1,1)]
            for k in range(4):
                W_=T(rz=k*np.pi/2); m=M(); [chunk(m,[(x0+.004,x1-.004,-w0+.014,-w0+.32,z),(x0+.004,x1-.004,-w1+.016,-w1+.32,z+h)],'stone',r.choice(AGED)) for x0,x1 in((-w0+2*e*w0-.005,0),(0,w0-2*e*w0+.005))]; g.merge(m,W_)
            box(g,(0,0,z+h/2),(2*w1-.3,2*w1-.3,h-.01),0,I['dark']); P.append(pt('tapsin',.35,-w0,z+h*.5))
        else: cut={1:[0,.21,.47,.74,1],2:[0,.24,.50,.75,1],3:[0,.31,.66,1],4:[0,.31,.68,1]}[i]; n=len(cut)-1; masonry_course(g,r,z,[(w0,0),(w1,h)],[(cut[a],cut[a+1],cut[b],cut[b+1]) for a in range(n) for b in range(n) if a in(0,n-1) or b in(0,n-1)])
        z+=h; masonry_course(g,r,z,[(wa,0),(wa,ha)],PIN(.62)); z+=ha
        a=np.linspace(.18,1,6)*np.pi/2; s0,c0=np.sin(a[0]),1-np.cos(a[0]); masonry_course(g,r,z,[(wa+.02+(wb-wa-.02)*(np.sin(u)-s0)/(1-s0),hb*(1-np.cos(u)-c0)/(1-c0)) for u in a],THIRDS(.345,.665)); z+=hb
        nx=tiers[i+1][9] if i<4 else noban[0]+.05; t=.215-.012*i; eave_stones(g,r,z,W,nx,t,hr-t,.042*W); box(g,(0,0,z+hr-.05),(2*nx+.04,2*nx+.04,.09),0,I['stone']); i==0 and P.append(pt('okgaeseok',W*.45,-W,z+.1)); z+=hr
    b,h=noban; lathe(g,[(b*1.02,z-.02),(b*1.05,z+h*.12),(b*.92,z+h*.45),(b*.66,z+h*.80),(b*.48,z+h*.95),(b*.20,z+h)],12,I['granite'],super_=3.2); P.append(pt('sangnyun',0,-b,z+h*.4)); return S,None,P
def iron_lattice(paths,h=.80,step=1.42,sill=.16):
    """low iron fence whose panels are filled with a key pattern, along closed or open paths (x, y)"""
    S=H.Scene(); m=M(); mt=I['timber']; u=h*.70/4; z0=h*.17; bar_=lambda x0,x1,za,zb:box(m,((x0+x1)/2,0,(za+zb)/2),(max(x1-x0,.028),.024,max(zb-za,.028)),0,mt); n=12; s=(step-.05)/n
    for k in(0,4): box(m,(0,0,z0+u*k),(step-.05,.034,.036),0,mt)
    for i in range(n//2):
        x=-step/2+.025+s*2*i; up=i%2; bar_(x+s,x+s,z0+(0 if up else u),z0+(3*u if up else 4*u)); bar_(x,x,z0+(u if up else 0),z0+(4*u if up else 3*u)) if i else None
        for z_,a,b in((1,0,1.) ,(2,.5,1.5),(3,1.,2.)) if up else ((3,0,1.),(2,.5,1.5),(1,1.,2.)): bar_(x+s*a,x+s*b,z0+u*z_,z0+u*z_)
    S.lib['panel']=('m',m); q=M(); box(q,(0,0,h/2-.1),(.055,.055,h+.2),0,mt); lathe(q,[(.045,h),(.030,h+.04),(.012,h+.09)],6,mt); S.lib['post']=('m',q)
    for p in paths:
        p=np.array([[*v,0.][:3] for v in p],float)
        for a,b in zip(p[:-1],p[1:]):
            L=np.linalg.norm((b-a)[:2]); d=(b-a)/L; k=max(1,round(L/step)); nr=np.array([d[1],-d[0],0]); nr/=np.linalg.norm(nr)
            beam(S.g('b'),tuple(a+[0,0,-.06]),tuple(b+[0,0,-.06]),sill,.16,'stone')
            for i in range(k): S.put('panel',[H.frame(a+(b-a)*(i+.5)/k,d*(L/k/step),-nr,(0,0,1))]); S.put('post',[H.frame(a+(b-a)*i/k,d,-nr,(0,0,1))])
        S.put('post',[H.frame(p[-1],(1,0,0),(0,1,0),(0,0,1))])
    return S,None,[]
def tile_plinth(rings,h=.32,flat=(),pads=(),skirt=.4,fill='soil'):
    """building platforms faced with roof tiles: tiles set on edge in a zigzag over a flat course (rings listed in flat are stacked flat to their own height), a coping of ridge tiles, gravel on top with the footing stones showing"""
    S=H.Scene(); g=S.g('b'); r=np.random.default_rng(3); L0=1.2; c=M(); mt=('tilec','clay','ridgetile')
    for i in range(5): box(c,(-L0/2+.12+.24*i,-.02,.035),(.225,.10,.030),0,I[mt[i%3]])
    for k in range(4):
        for i in range(7): x=-L0/2+.30*k+.043*i+.02; s=1 if k%2 else -1; box(c,(0,0,0),(.255,.10,.026),0,I[mt[r.integers(3)]],T=T((x,-.02+r.uniform(-.008,.008),.150),ry=s*np.pi/4))
    for a in range(9):
        for i in range(4): w=L0/4; box(c,(-L0/2+w*(i+.5)+(w/4 if a%2 else -w/4),-.012+r.uniform(-.012,.012),-.02-.05*a),(w-.018,.10,.038),0,I[mt[r.integers(3)]])
    S.lib['zig']=('m',c); k=M(); sweep(k,[(np.cos(u)*.075,np.sin(u)*.065) for u in np.linspace(np.pi,0,6)],[np.array([-.145,0,0]),np.array([.145,0,0])],I['ridgetile'],smooth=True); S.lib['cope']=('m',k)
    for j,q in enumerate(rings):
        q=np.array(q,float); q=q if area(q)>0 else q[::-1]; hh=dict(flat).get(j,h); tr,_=tri(q); g.add(np.c_[q,np.full(len(q),hh-.03)],[list(map(int,f)) for f in tr],[q[f] for f in tr],I[fill],.5); st=j in dict(flat)
        if st and f'row{j}' not in S.lib:
            m=M(); n=max(2,round((hh-.03)/.05))
            for a in range(n):
                for i in range(4): w=L0/4; box(m,(-L0/2+w*(i+.5)+(w/2 if a%2 else 0)-(w/4),-.012+r.uniform(-.012,.012),(a+.5)*(hh-.03)/n),(w-.02,.10,(hh-.03)/n-.014),0,I[mt[r.integers(3)]])
            S.lib[f'row{j}']=('m',m)
        for a,b in zip(q,np.roll(q,-1,0)):
            L=np.linalg.norm(b-a); d=np.r_[(b-a)/L,0]; n=np.array([d[1],-d[0],0]); a3,b3=np.r_[a,0],np.r_[b,0]; zz=np.array([0,0,1.]); g.add([a3-zz*skirt,b3-zz*skirt,b3+zz*(hh-.02),a3+zz*(hh-.02)],[[0,1,2,3]],None,I['soil'],.0)
            e=max(1,round(L/L0)); [S.put(f'row{j}' if st else 'zig',[H.frame(a3+(b3-a3)*(i+.5)/e+(zz*0 if st else zz*(hh-.32)),d*(L/e/L0),-n,zz)]) for i in range(e)]
            e=max(1,round(L/.29)); [S.put('cope',[H.frame(a3+(b3-a3)*(i+.5)/e-n*.06+zz*(hh-.03),d*(L/e/.29),-n,zz)]) for i in range(e)]
    for x,y,w,d,z in pads: box(g,(x,y,z-.02),(w,d,.05),0,I['granite'],T=None)
    return S,None,[]
def turf_mound(w=20.5,d=15.6,steps=((0,.42,.5),(1.7,.36,.5))):
    """grass-covered platform of a vanished hall, in low steps with a thin stone kerb round the foot"""
    S=H.Scene(); g=S.g('b'); z=0.
    for s in((1,0),(-1,0),(0,1),(0,-1)): L=(d if s[0] else w)+.16; box(g,(s[0]*(w/2+.02),s[1]*(d/2+.02),.03),(.14 if s[0] else L,L if s[0] else .14,.20),0,I['stone'])
    for i,h,b in steps:
        lo=[(w/2-i,d/2-i,z-.1 if i==0 else z-.02),(w/2-i,d/2-i,z+.02),(w/2-i-b*.35,d/2-i-b*.35,z+h*.7),(w/2-i-b,d/2-i-b,z+h)]; V=np.array([(sx*a,sy*c,e) for a,c,e in lo for sx,sy in((-1,-1),(1,-1),(1,1),(-1,1))]); g.add(V,[[k*4+j,k*4+(j+1)%4,k*4+4+(j+1)%4,k*4+4+j] for k in range(3) for j in range(4)]+[[12,13,14,15]],None,I['lawn'],.5,True); z+=h
    return S,None,[]
def worn_buddha():
    """weathered seated stone figure on a tall lotus pedestal, its later head under a round millstone hat"""
    S=H.Scene(); g=S.g('b'); m=I['granite']; box(g,(0,0,.22),(3.1,3.1,.44),0,I['stone'])
    lathe(g,[(1.40,.44),(1.42,.62),(1.25,.86),(.98,.98)],12,m); lathe(g,[(.80,.98),(.78,1.62)],8,m,smooth=False,rot=np.pi/8); lathe(g,[(.86,1.62),(1.18,1.80),(1.30,2.02),(1.26,2.14)],12,m)
    lathe(g,[(1.05,2.14),(1.10,2.36),(.92,2.62),(.60,2.74)],14,m,sy=.80); lathe(g,[(.60,2.60),(.66,2.95),(.63,3.40),(.56,3.80),(.38,4.06),(.24,4.16)],14,m,sy=.74)
    for s in(-1,1): lathe(g,[(.05,2.60),(.20,2.78),(.21,3.25),(.20,3.66),(.12,3.92)],8,m,c=(s*.60,-.04,0)); lathe(g,[(.02,2.30),(.27,2.42),(.27,2.56),(.05,2.70)],8,m,sx=1.7,c=(s*.52,-.56,0))
    lathe(g,[(.20,4.08),(.30,4.26),(.33,4.62),(.31,5.02),(.26,5.12)],12,m); box(g,(0,-.31,4.62),(.07,.08,.26),0,m); lathe(g,[(.62,5.12),(.70,5.18),(.68,5.32),(.40,5.38)],16,m); lathe(g,[(.24,5.36),(.22,5.62)],10,m); return S,None,[]
MAKE.update(baekje_pagoda=baekje_pagoda,iron_lattice=iron_lattice,tile_plinth=tile_plinth,turf_mound=turf_mound,worn_buddha=worn_buddha)
def plank_steps(w=5.6,h=.45,l=7.8,n=3,down=.3):
    """timber walkway that climbs over a low platform: steps up at the front, a level deck, steps down behind"""
    S=H.Scene(); g=S.g('b'); q=.34; y0=l/2+q*n
    for i in range(n+1):
        a,z=y0-q*i,(h+.12)*(i+1)/(n+1)
        if i<n: [box(g,(0,s*(a-q/2),z-.025),(w,q+.03,.05),0,I['pine']) for s in(-1,1)]; [box(g,(0,s*(a-.02),z-(h+.12)/(n+1)/2-.04),(w-.06,.03,(h+.12)/(n+1)),0,I['timber']) for s in(-1,1)]
    m=round(l/.16); z=h+.12; [box(g,(0,-l/2+l*(i+.5)/m,z-.025),(w,l/m-.012,.05),0,I['pine']) for i in range(m)]; [box(g,(s*(w/2-.05),0,z/2-down/2),(.08,l+q*n*1.2,z+down-.12),0,I['timber']) for s in(-1,1)]
    return S,None,[]
MAKE.update(plank_steps=plank_steps)
def owl_tails(x=13.4,h=1.5,t=.30):
    """pair of tall tail-shaped finials that close the two ends of a ridge, their tips curling inwards"""
    S=H.Scene(); g=S.g('b'); P=np.array([(-.50,-.1),(.30,-.1),(.36,.28),(.40,.60),(.34,.86),(.14,1.),(-.16,1.02),(-.34,.94),(-.18,.88),(-.06,.76),(-.08,.56),(-.26,.40),(-.50,.34)])*[h*.72,h]
    for s in(-1,1):
        W=T((s*x,0,0)); extrude(g,P*[s,1],t,I['ornament'],T=W)
        for k in range(5): z=h*(.14+.15*k); [box(g,(s*(x+h*.72*(.10+.02*k)),y*(t/2+.012),z),(h*.36,.03,.045),0,I['tilec']) for y in(-1,1)]
    return S,None,[]
MAKE.update(owl_tails=owl_tails)
def pond_wall(rings,h=1.):
    """rough courses of field stones that face a sunken pond, seen from the water"""
    S=H.Scene(); g=S.g('b'); r=np.random.default_rng(17)
    for q in rings:
        q=np.array(q,float); q=q if area(q)>0 else q[::-1]
        for a,b in zip(q,np.roll(q,-1,0)): L=np.linalg.norm(b-a); d=(a-b)/L; n=np.array([d[1],-d[0]]); laid(g,lambda s,z,out,b=b,d=d,n=n:(*(b+d*s+n*(.07+out)),z),L,lambda s:-h-.25,lambda s:.10,r,size=(.21,.55),mat='fieldstone',deep=.13)
    return S,None,[]
MAKE.update(pond_wall=pond_wall)
def sod(ring,spots=(),humps=(),kerb=(),doors=(),cell=2.2,fine=1.0,rise=.3,hue='stone'):
    """turfed hill with burial mounds on it, a piece of land drawn finer than the ground and in the same turf. ring: [x, y, ground height] round its foot; spots: [x, y, height] the turf passes through; humps: [x, y, radius, height, sharpness] domes added on top;
    kerb: [first, last] points of the ring edged with a row of rough stones; doors: [x, y, floor, turn, width, courses, course height, step] openings with stepped stone cheeks that the turf comes down to"""
    from scipy.interpolate import RBFInterpolator
    from scipy.spatial import Delaunay
    from shapely.geometry import Polygon,Point,LineString
    from shapely import contains_xy,distance,points
    S=H.Scene(); g=S.g('b'); R=np.array(ring,float); n=len(R); K=np.zeros(n,bool); r=np.random.default_rng(17)
    for a,b in kerb: K[[i%n for i in range(a,b+1 if b>=a else b+n+1)]]=True
    base=np.r_[np.c_[R[:,:2],R[:,2]+np.where(K,rise-.05,0.)],np.array(spots,float).reshape(-1,3)]; f=RBFInterpolator(base[:,:2],base[:,2],kernel='thin_plate_spline',smoothing=np.r_[np.zeros(n),np.full(len(base)-n,.4)],neighbors=min(60,len(base)))
    D=[]; P=Polygon(R[:,:2]); edge=P.exterior
    for x,y,z,tu,w,k,h,s,*own in doors: t=np.radians(tu); d=np.array([np.cos(t),np.sin(t)]); l=np.array([-d[1],d[0]]); L_=max(float(np.hypot(*(np.array(p.coords[0])-(x,y)))) for a in(-w/2,0,w/2) for p in[LineString([np.array([x,y])+l*a,np.array([x,y])+l*a+d*(k*s+7)]).intersection(edge)] for p in[p if p.geom_type=='Point' else getattr(p,'geoms',[Point(np.array([x,y])+d*(k*s+1.2))])[0]])+.9; D.append((np.array([x,y]),z,d,l,w,int(k),h,s,L_)); q=[np.array([x,y])+l*a+d*b for a,b in((-w/2-.02,-.12),(w/2+.02,-.12),(w/2+.02,L_),(-w/2-.02,L_))]; P=P.difference(Polygon(q))
    P=max(getattr(P,'geoms',[P]),key=lambda p:p.area)
    def up(q):
        q=np.atleast_2d(q); z=f(q); rim=np.clip(distance(edge,points(q))/1.5,0,1)
        for x,y,ra,h,e in humps: z=z+h*np.clip(1-((q[:,0]-x)**2+(q[:,1]-y)**2)/ra**2,0,1)**e
        for o,zf,d,l,w,k,h,s,_ in D:
            a,b=(q-o)@l,(q-o)@d; c=np.clip(k-np.clip(b-.1,0,None)/s,.7,k); m=np.exp(-(np.clip(np.abs(a)-w/2-.35,0,None)/(1.2+.45*k*h))**2)*np.clip((b+1.2)/1.0,0,1)*np.clip((k*s+2.6-b)/1.6,0,1)*rim; z=z+(zf+c*h-.06-z)*m; b_=np.exp(-(np.clip(np.abs(a)-w/2,0,None)/2.4)**2)*np.clip((b+4.5)/3.3,0,1)*(b<=-.1); z=z+(np.maximum(z,zf+k*h+.40)-z)*b_
        return z
    B=np.array(P.exterior.coords)[:-1]; L=np.linalg.norm(np.roll(B,-1,0)-B,axis=1); E=np.concatenate([[a+(c-a)*i/m for i in range(m)] for a,c,m in zip(B,np.roll(B,-1,0),np.maximum(1,np.ceil(L/.7)).astype(int))]); x0,y0,x1,y1=P.bounds; I_=P.buffer(-.55); near=lambda q,k_:np.any([np.hypot(q[:,0]-x,q[:,1]-y)<ra*k_ for x,y,ra,*_ in humps]+[np.hypot(*(q-o-d*np.clip((q-o)@d,0,k*s)[:,None]).T)<4.4 for o,_,d,_,_,k,_,s,_ in D]+[np.zeros(len(q),bool)],0)
    def net(c): X,Y=np.meshgrid(np.arange(x0,x1,c),np.arange(y0,y1,c*.87)); X=X+(np.arange(len(X))%2*c/2)[:,None]; q=np.c_[X.ravel(),Y.ravel()]; q=q+r.uniform(-.12,.12,q.shape)*c; return q[contains_xy(I_,q[:,0],q[:,1])]
    by=lambda q:near(q,0); A,C,G=net(cell),net(fine),net(.62); Q=np.r_[E,A[~near(A,1.12)],C[near(C,1.08)&~by(C)],G[by(G)]]; F=Delaunay(Q).simplices; c=Q[F].mean(1); a2=np.cross(Q[F[:,1]]-Q[F[:,0]],Q[F[:,2]]-Q[F[:,0]]); ok=contains_xy(P,c[:,0],c[:,1])&(np.abs(a2)>1e-4); F=[[int(i) for i in (t if s>0 else t[::-1])] for t,s in zip(F[ok],a2[ok])]; Z=up(Q); on=[i for i,p in enumerate(E) if edge.distance(Point(p))<.05]; s_=np.r_[0,np.cumsum(np.linalg.norm(np.diff(np.r_[R[:,:2],R[:1,:2]],axis=0),axis=1))]; hz=base[:n,2]; Z[on]=np.interp([edge.project(Point(E[i])) for i in on],s_,np.r_[hz,hz[0]])
    V=np.c_[Q,Z]; g.add(V,F,[np.zeros((3,2))]*len(F),I['ground'],.5,True); S.over=dict(rings=[R[:,:2]],foot=V+0,inner=V+0,w=(np.zeros(len(V)),)*2,n=len(V)); m=len(E); zb=Z[:m]-.55; o=[(i,(i+1)%m) for i in range(m)]; g.add(np.r_[np.c_[E,Z[:m]],np.c_[E,zb]],[[i+m,j+m,j,i] for i,j in o],[[(0,0),(1,0),(1,.5),(0,.5)]]*m,I['lawn'],.5)
    J=[(R[i],R[(i+1)%n]) for i in range(n) if K[i] and K[(i+1)%n]]
    def free(a,d,e):   # the parts of an edge that no doorway cuts
        out=[(0.,e)]
        for o_,_,d_,l,w,k,h,s,_ in D:
            if not -.5<(a+d*e/2-o_)@d_<k*s+4 or abs(d@l)<.2: continue
            t=sorted((u-(a-o_)@l)/(d@l) for u in(-w/2-.03,w/2+.03)); out=[(p,q) for x,y in out for p,q in((x,min(y,t[0])),(max(x,t[1]),y)) if q-p>.12]
        return out
    for a,b in J:
        d=b[:2]-a[:2]; e=np.linalg.norm(d); d=d/e
        for x,y in free(a[:2],d,e):
          while x<y-.05:
            w=min(r.uniform(.42,1.05),y-x); w=y-x if y-x-w<.25 else w; p=a[:2]+d*(x+w/2); z=a[2]+(b[2]-a[2])*(x+w/2)/e; h=rise+r.uniform(-.05,.07); box(g,(0,0,h/2-.14),(w-.03,.36,h+.28),0,I[hue],r.random(),jit=.075,T=T((*p,z),rz=np.arctan2(d[1],d[0])+r.normal(0,.05),rx=r.normal(0,.05)))
            x+=w
    for (o_,zf,d,l,w,k,h,s,L_),q in zip(D,doors):
        if len(q)>8: continue   # a cutting whose walls are another model
        W=np.eye(4); W[:3,0]=[-l[0],-l[1],0]; W[:3,1]=[-d[0],-d[1],0]; W[:3,3]=[*o_,zf]; b_=lambda c,z,mat,j=.012,q=None: box(g,c,z,0,I[mat],r.random() if q is None else q,jit=j,T=W)   # local: front -y
        for sx in(-1,1):
            for i in range(k):
                e=(k-i-1)*s+r.uniform(.42,.58); y=.35; m=max(1,round((e+y)/.95)); c=np.r_[0,np.sort(np.linspace(0,1,m+1)[1:-1]+r.uniform(-.08,.08,m-1)),1]*(e+y); t=.50+r.uniform(-.03,.05)
                for u,v in zip(c[:-1],c[1:]): b_((sx*(w/2+t/2),y-(u+v)/2,h*(i+.5)-(.1 if i==0 else 0)),(t,v-u-.014,h-.014+(.2 if i==0 else 0)),'granite')
        b_((0,-.02,k*h+.19),(w+1.75,.62,.38),'granite'); b_((0,.62,k*h*.5),(w+.1,.08,k*h),'dark',0); b_((0,.42,.08),(w,.3,.16),'granite',0)
        for sx in(-1,1): b_((sx*(w/2-.05),.44,k*h/2),(.09,.10,k*h),'blackmetal',0)
        b_((0,.44,k*h-.05),(w,.10,.10),'blackmetal',0); b_((0,.46,k*h*.5+.05),(w-.2,.05,k*h-.32),'bronze',0,.4)
        m=max(1,round((L_-.5)/.85)); u=(L_-.5)/m
        for j in range(m): b_((0,.3-(j+.5)*u,-.04),(w-.02,u-.02,.12),'slab')
    q=max(humps,key=lambda u:u[2]) if len(humps) else (*R[:,:2].mean(0),1,0,1); return S,None,[pt('bongbun',q[0],q[1],float(up([[q[0],q[1]]])[0])-.2,(0,-.6,.8))]
def cut_entry(w=4.2,h=3.5,l=9.,n=8,step=.95,flare=0.,arch=True):
    """way into a hall under a hill: a paved cutting between granite walls whose tops step down toward the front, a slab roof over the doorway. origin: middle of the doorway floor, front -y"""
    S=H.Scene(); g=S.g('b'); r=np.random.default_rng(6); c=(h+1.1)/n
    for s in(-1,1):
        for i in range(n):
            e=min(l,(n-i-1)*step+1.1); y=1.6; m=max(1,round((e+y)/1.25)); q=np.linspace(0,e+y,m+1); q[1:-1]+=(.31 if i%2 else 0)+r.uniform(-.05,.05,m-1)
            for u,v in zip(q[:-1],q[1:]): k=max(0,((u+v)/2-y))/l*flare; box(g,(s*(w/2+.24+k),y-(u+v)/2,c*(i+.5)-(.15 if i==0 else 0)),(.48,v-u-.012,c-.012+(.3 if i==0 else 0)),0,I['granite'],r.random(),jit=.012)
    H.ashlar(g,np.eye(4),-w/2-.62,w/2+.62,-1.1,1.6,h+1.1,h+1.42,'granite','granite')
    if arch:
        a=np.linspace(0,np.pi,15); R_=w/2-.35; z0=h-R_*.55; P=np.r_[[(-w/2,0),(-w/2,h+1.1),(w/2,h+1.1),(w/2,0),(R_,0)],np.c_[np.cos(a)*R_,z0+np.sin(a)*R_*.62],[(-R_,0)]]; extrude(g,P,.22,I['slate'],T=T((0,.5,0)))
        for u in range(15): t=np.pi*(u+.5)/15; box(g,(0,0,0),(.12,.26,.36),0,I['tile'],r.random(),T=T((np.cos(t)*(R_+.2),.44,z0+np.sin(t)*(R_*.62+.2)),ry=np.pi/2-t))
    else: box(g,(0,.1,h+.55),(w,.5,.42),0,I['blackmetal']); box(g,(0,.5,h+.2),(w,.3,.2),0,I['blackmetal'])
    box(g,(0,1.55,h/2),(w,.1,h+1),0,I['dark']); y=1.25; [box(g,(x,y,h/2-.1),(.07,.08,h-.2),0,I['bronze']) for x in np.linspace(-w/2+.4,w/2-.4,5)]; [box(g,(0,y,z),(w-.8,.08,.07),0,I['bronze']) for z in(.08,2.25)]; [box(g,(x,y+.02,1.15),((w-.8)/4-.07,.03,2.1),0,I['glass']) for x in np.linspace(-w/2+.4,w/2-.4,5)[:-1]+(w-.8)/8]
    m=max(3,round(w/.62)); t=np.linspace(-w/2,w/2,m+1); k=int((l+2)/1.05)
    for i in range(m):
        for j in range(k+1): box(g,((t[i]+t[i+1])/2,1.5-(j+(.5 if i%2 else 0))*1.05,-.05),(w/m-.012,1.038,.12),0,I['slab'],r.random())
    return S,None,[]
def rust_boards(at=((0,0,1.35,2.75),),t=.24):
    """standing notice boards of weathered steel with a recessed text panel: [x, y, width, height]"""
    S=H.Scene(); g=S.g('b')
    for x,y,w,h in at: box(g,(x,y,h/2),(w,t,h),0,I['bark']); box(g,(x,y-t/2-.006,h*.63),(w*.74,.02,h*.52),0,I['copper']); [box(g,(x-w*.02,y-t/2-.02,h*(.84-.035*i)),(w*(.6 if i%4 else .38),.006,.012),0,I['white']) for i in range(11)]; box(g,(x,y,.04),(w+.2,t+.2,.1),0,I['stone'])
    return S,None,[]
def taegeuk(at=((0,0,1.5),),r=.42):
    """red and blue whorl painted on the doors of a shrine gate: [x, y, height of the middle], facing -y"""
    S=H.Scene(); g=S.g('b'); a=np.linspace(0,np.pi,11); P=r*np.r_[np.c_[-np.cos(a),np.sin(a)],np.c_[.5+.5*np.cos(a),-.5*np.sin(a)][1:],np.c_[-.5+.5*np.cos(a),.5*np.sin(a)][1:-1]]
    for x,y,z in at: [extrude(g,P[::-1]*k,.02,I[m],T=T((x,y,z))) for k,m in((1,'orangered'),(-1,'navy'))]
    return S,None,[]
def brick_bow(line,back,h=4.6,door=(1.4,4.6),dome=None,seed=5):
    """low hall behind a bowed wall of dark brick with a pattern of holes, a metal parapet and a railed terrace on top. line: points along the front, seen from outside left to right; back: points that close the terrace; door: from and to along the front; dome: [x, y, radius, height] timber lattice with climbers"""
    from scipy.interpolate import splprep,splev
    S=H.Scene(); g=S.g('b'); r=np.random.default_rng(seed); q=np.array(line,float); c,_=splprep(q.T,s=0); f=np.array(splev(np.linspace(0,1,600),c)).T; d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(f,axis=0),axis=1))]; L=d[-1]; at=lambda s:np.array([np.interp(s,d,f[:,0]),np.interp(s,d,f[:,1])]); n=int(L/1.2); e=np.r_[0,door[0],door[1],np.linspace(door[1],L,n)[1:]]
    def face(a,b,z0,z1,o,m,uv=True): A,B=at(a),at(b); t=(B-A)/np.linalg.norm(B-A); w_=np.array([t[1],-t[0]])*o; g.add(np.array([(*(A+w_),z0),(*(B+w_),z0),(*(B+w_),z1),(*(A+w_),z1)]),[[0,1,2,3]],[[(a,z0),(b,z0),(b,z1),(a,z1)]],I[m],.5)
    for a,b in zip(e[:-1],e[1:]):
        if a==door[0]: face(a,b,2.9,h,0,'slate'); face(a,b,-.4,2.9,-1.6,'dark'); face(a,b,2.75,2.9,.02,'blackmetal'); A,B=at(a),at(b); [box(g,(*(p+(at(b)-at(a))/np.linalg.norm(at(b)-at(a))*.06*s),1.3),(.12,.5,3.2),0,I['blackmetal']) for p,s in((A,1),(B,-1))]
        else: face(a,b,-.8,h,0,'slate')
        face(a,b,h-.55,h+.12,.10,'blackmetal'); face(a,b,-.8,.12,.05,'stone')
    # holes one brick wide in every third course, thinning out upward and at the ends
    k=0; z=.75
    while z<h-.75:
        for s in np.arange(.5+(k%2)*.21,L-.4,.42):
            if door[0]-.35<s<door[1]+.35 and z<3.15: continue
            if r.random()<.93-.5*max(0,(z-2.6)/(h-3.3))*(.5+.5*np.sin(s*.45+z)): face(s-.075,s+.075,z,z+.075,.006,'dark')
        z+=.15; k+=1
    for s in np.arange(door[1]+1.2,L-3,4.4): z=.95+.5*r.random(); [box(g,(*(at(s+j*.23)+(lambda t:np.array([t[1],-t[0]]))((at(s+j*.23+.1)-at(s+j*.23))/.1)*.12),z),(.23,.2,.13),0,I['white']) for j in range(int(r.integers(9,15)))]
    P=np.r_[f[::12],np.array(back,float)]; t_,V=tri(P); g.add(np.c_[V,np.full(len(V),h)],[list(u) if np.cross(V[u[1]]-V[u[0]],V[u[2]]-V[u[0]])>0 else list(u[::-1]) for u in t_],None,I['slab'],.5)
    B=np.r_[[f[-1]],np.array(back,float),[f[0]]]; [g.add(np.array([(*a,-1.5),(*b,-1.5),(*b,h),(*a,h)]),[[0,1,2,3]],[[(0,0),(6,0),(6,h),(0,h)]],I['slate'],.5) for a,b in zip(B[:-1],B[1:])]
    U=np.linspace(.4,L-.4,int(L/1.5)); [box(g,(*at(u),h+.6),(.05,.05,1.1),0,I['iron']) for u in U]; [beam(g,(*at(a),h+z),(*at(b),h+z),.03,.03,'iron') for a,b in zip(U[:-1],U[1:]) for z in(.35,.6,.85,1.12)]
    if dome:
        x,y,R_,k=dome; m=16; rows=6; pt_=lambda i,j:np.array([x+R_*np.cos(np.pi/2*i/rows)*np.cos(2*np.pi*(j+(i%2)/2)/m),y+R_*np.cos(np.pi/2*i/rows)*np.sin(2*np.pi*(j+(i%2)/2)/m),h+k*np.sin(np.pi/2*i/rows)])
        for i in range(rows):
            for j in range(m):
                a=pt_(i,j); o=(0,-1) if i%2==0 else (0,1); [beam(g,a,pt_(i+1,j+u),.13,.10,'timber') for u in(o if i<rows-1 else (0,))]; i and beam(g,a,pt_(i,j+1),.13,.10,'timber')
                if r.random()<(.75,.6,.35,.15,0,0)[i]: b=pt_(i,j+1); g.add(np.array([a,b,pt_(i+1,j+(0 if i%2==0 else 1))])+[0,0,.1],[[0,1,2]],None,I['grass'],r.random())
    return S,None,[]
MAKE.update(brick_bow=brick_bow,sod=sod,cut_entry=cut_entry,rust_boards=rust_boards,taegeuk=taegeuk)
