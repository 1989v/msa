"""Lotte World Mall beside the tower: the department store with its wall of folded panels, the shopping block with a concert hall under a silver barrel roof, and the cinema drum.
The models share the frame of the site: x east, y north, z in metres above the pavement. Outlines are the mapped outlines; heights were read from a view whose camera was solved on the tower and from the published section."""
import numpy as np, hanok as H, functools
from scipy.ndimage import gaussian_filter1d
from shapely.geometry import LinearRing,Polygon,LineString,Point
from kit import *
from parts import I
from masonry import quad,bump
from steam import tube
from seoultower import bar
from tilemuseum import latin,GLYPH
from ddpground import centred
[GLYPH.setdefault(k,v) for k,v in dict(W=(1.06,[[(0,1),(.22,0),(.46,.78),(.70,0),(.92,1)]]),D=(.76,[[(.08,0),(.08,1),(.36,1),(.60,.78),(.66,.5),(.60,.22),(.36,0),(.08,0)]])).items()]
pt=lambda k,x,y,z,n=(0,-1.,0):(k,np.array([x,y,z],float),np.asarray(n,float))
LIGHT,DARK,COPPER,STONE,WHITE,PALE='silverpanel','slatealu','tanboard','silverpanel','cleanwhite','panelwhite'; BLUE,OFFICE,MILK,SHOP,COURTGLASS='stormglass','coatedglass','milkglass','lampglass','pearlglass'
AVE=[(-45.2,-50.2),(-36.4,-44.4),(-6.7,-25.6),(.3,-20.2),(-8.,-8.),(-12.,2.),(-14.6,14.),(-16.6,26.),(-17.8,37.3),(-14.8,42.4),(-10,49.6),(-4,57.8),(4.1,65.3),(12.1,72.2),(20.6,77.9),(29,82),(25.9,92.8),(23.3,102.3),(18.8,118.2),(14.4,116.3),(-37.8,93.9),(-45.8,90.5),(-54.7,85.2),(-62.5,78.3),(-70.2,69.4),(-76.4,57.7),(-79.8,47.5),(-81.8,37.2),(-82.8,26.7),(-82.5,20.7),(-81.6,14.7),(-80.2,9.4),(-78.6,4.6),(-76.9,.1),(-74.3,-4.7),(-71.2,-10.3)]
COURT=[(63.3,96.2),(71.5,98.5),(80.2,98.9),(92.6,97.6),(106.7,93),(120.2,84.8),(132.6,71.8),(137.3,63.8),(139.3,58.6)]
SOUTH=[(139.3,58.6),(206.6,84.)]; NORTH=[(172.7,185.),(55.7,135.5)]
MALL=COURT+[(206.6,84.),(210.6,86.5),(214,90.8),(213.3,96.9),(212.,112.),(190.,170.),(188.4,184.3),(175.3,178.8),(172.7,185.),(55.7,135.5),(48.1,129.8),(50.5,125.),(58.2,107.6)]
SKIN=[(193.3,181.7),(199.5,192.2),(209.5,199.2),(224.5,206.5),(243,211.5),(258,208.5),(268,200),(281,181),(291,163),(289,146),(284.5,131),(278.8,121),(266.9,113.3),(249,105.8),(232.2,103.9),(222.4,108.8),(214.,122.),(196.,164.)]      # the skin of the drum hangs out over its ground floor on the side of the lane
DRUM=[(193.3,181.7),(199.5,192.2),(209.5,199.2),(224.5,205.6),(241,209.5),(254.7,204.3),(261.6,194.5),(271.2,173.8),(280.4,152.5),(284.1,136.3),(283.6,128.2),(278.8,121),(266.9,113.3),(249,105.8),(232.2,103.9),(222.4,108.8),(214.,122.),(196.,164.)]
LOW,ROOF,RIDGE,ALL,STORE=49.,47.,76.5,86.,57.5           # springing of the barrel roof, roof of the block, ridge, top of the drum, top of the department store
def face(a,b,lean=0.,z=0.):
    """frame of a wall that runs from a to b with the building on its left: x along it, y inwards, z up; lean: metres inwards per metre of height"""
    a,b=np.array(a,float),np.array(b,float); d=(b-a)/np.hypot(*(b-a)); n=np.array([-d[1],d[0]]); W=np.eye(4); W[:2,0]=d; W[:2,1]=n; W[:2,2]=n*lean; W[:2,3]=a; W[2,3]=z; return W,float(np.hypot(*(b-a)))
def glaze(g,W,x0,x1,z0,z1,mat,su=1.5,sv=1.9,y=0.,o=0): u,v=max(1,round((x1-x0)/su)),max(1,round((z1-z0)/sv)); V=np.array([(x0,y,z0),(x1,y,z0),(x1,y,z1),(x0,y,z1)]); g.add(V@W[:3,:3].T+W[:3,3],[[0,1,2,3]],[[(o,0),(o+u,0),(o+u,v),(o,v)]],I[mat],.5)
def flat(g,P,z,mat,up=True):
    P=np.array(P,float); P=P if area(P)>0 else P[::-1]; t,_=tri(P); f=[list(map(int,a)) if area(P[a])>0 else list(map(int,a[::-1])) for a in t]; g.add(np.c_[P,np.full(len(P),z)],f if up else [a[::-1] for a in f],None,I[mat],.5)
def curved(g,P,Z,mat,uv=None,out=lambda z:0.,smooth=False,rnd=.5):
    """wall over an open line P with the building on its left; out(z): metres outwards"""
    P=np.array(P,float); t=np.gradient(P,axis=0); t/=np.hypot(*t.T)[:,None]; n=np.c_[t[:,1],-t[:,0]]; L=np.r_[0,np.cumsum(np.hypot(*np.diff(P,axis=0).T))]
    V=np.array([np.c_[P+n*out(z),np.full(len(P),z)] for z in Z]); U=None if uv is None else np.array([np.c_[L/uv[0],np.full(len(P),(z-Z[0])/uv[1])] for z in Z]); grid(g,V,I[mat],uv=U,smooth=smooth,rnd=rnd,flip=True)
def spread(P,n):
    L=LineString(P); return np.array([L.interpolate(t,normalized=True).coords[0] for t in np.linspace(0,1,n)])
def soft(P,step,k=1.6,closed=True):
    """closed outline with its corners eased, points at even steps"""
    L=LinearRing(P); n=int(L.length/.25); Q=np.array([L.interpolate(t,normalized=True).coords[0] for t in np.arange(n)/n]); Q=np.stack([gaussian_filter1d(Q[:,i],k/.25,mode='wrap') for i in(0,1)],1); m=int(round(L.length/step)); return Q[(np.arange(m)*n/m).astype(int)]
def parapet(g,P,z,mat=PALE,h=.9,t=.35):
    L=Polygon(P).buffer(0); A=np.array(L.exterior.coords)[:-1]; A=A if area(A)>0 else A[::-1]; B=np.array(L.buffer(-t,join_style=2).exterior.coords)[:-1]; B=B if area(B)>0 else B[::-1]
    for R,up in((A,1),(B,0)): n=len(R); V=np.r_[np.c_[R,np.full(n,z-.1)],np.c_[R,np.full(n,z+h)]]; F=[[i,(i+1)%n,(i+1)%n+n,i+n] for i in range(n)]; g.add(V,F if up else [f[::-1] for f in F],None,I[mat],.5)
    if len(A)==len(B):
        k=np.argmin(np.hypot(*(B-A[0]).T)); B=np.roll(B,-k,0); n=len(A); V=np.r_[np.c_[A,np.full(n,z+h)],np.c_[B,np.full(n,z+h)]]; g.add(V,[[i,(i+1)%n,(i+1)%n+n,i+n] for i in range(n)],None,I[mat],.5)
# ---------------------------------------------------------------- the department store
def star(g,W,x,z,l,w,stand,mat):
    """slit between four folded panels: a long thin lozenge that follows the folds, lying or standing"""
    s=np.array([0,.5,.81]); y=np.array([-.03,-.225,-.10]); b=w/2*(1-s/.83)
    for sg in(-1,1):
        u=sg*s*l; V=[(x+(p if not stand else q),y_,z+(q if not stand else p)) for p,y_,h in zip(u,y,b) for q in(-h,h)]; g.add(np.array(V)@W[:3,:3].T+W[:3,3],[[a,a+2,a+3,a+1] if (sg>0)!=stand else [a,a+1,a+3,a+2] for a in(0,2)],None,I[mat],.5)
def quilt(g,P,z0,z1,lite,cell=4.45,lean=.05,mat=None):
    """wall of folded panels: between every four corners a slit, lying and standing in turn"""
    L=LineString(P); nx=int(round(L.length/cell)); nz=int(round((z1-z0)/4.6)); mat=mat or 'quiltpanel'
    Q=np.array([L.interpolate(t,normalized=True).coords[0] for t in np.linspace(0,1,nx+1)]); hz=(z1-z0)/nz
    if lite: curved(g,Q[::max(1,nx//8)] if (nx%max(1,nx//8))==0 else spread(P,7),[z0,z1],mat,out=lambda z:-(z-z0)*lean); return
    for i in range(nx):
        W,w=face(Q[i],Q[i+1],lean,0.); W[:2,3]-=W[:2,1]*lean*z0
        for j in range(nz):
            a,b=z0+hz*j,z0+hz*(j+1); k=(i+j)%2; d=.20; C=np.array([(0,0,a),(w,0,a),(w,0,b),(0,0,b),(w/2,-d,(a+b)/2)])     # the panel rises to a crease that turns from cell to cell
            E=np.array([(w/2,-d,a),(w,-d*.0,(a+b)/2),(w/2,-d,b),(0,0,(a+b)/2)]) if k else np.array([(w/2,0,a),(w,-d,(a+b)/2),(w/2,0,b),(0,-d,(a+b)/2)]); V=np.r_[C,E]@W[:3,:3].T+W[:3,3]; g.add(V,[[0,5,4,8],[5,1,6,4],[4,6,2,7],[8,4,7,3]],None,I[mat],.35+.3*((i*5+j*3)%7)/7)
        for j in range(1,nz): (star(g,W,0,z0+hz*j,w,.95,False,'slitlamp') if (i+j)%2 else star(g,W,0,z0+hz*j,hz,.80,True,'slitlamp')) if i else None
def _store(lite):
    S=H.Scene(); g=S.g('a'); c=Polygon(AVE); a,b=AVE[0],AVE[2]
    west=[AVE[i%len(AVE)] for i in range(25,37)]; north=AVE[15:26]                  # from the north-west round to the south corner, and the long side to the road
    for P in(west,north): quilt(g,spread(P,max(3,len(P)*3)) if len(P)>2 else P,4.2,45.,lite)
    curved(g,spread(west,9 if lite else 30),[-1.,4.2],SHOP,uv=(1.6,2.6),out=lambda z:-.9); curved(g,spread(north,9 if lite else 30),[-1.,4.2],SHOP,uv=(1.6,2.6),out=lambda z:-.9)
    for P in(west,north): curved(g,spread(P,9 if lite else 30),[3.9,4.25],WHITE,out=lambda z:.35); flat(g,np.r_[spread(P,12),spread(P,12)[::-1]+.9*np.array([1,0 if P is west else -1])],4.0,WHITE,up=False)
    # the end towards the lake crossing: dark glass with white floors, a block of white panels, a dark gap beside the tower
    W,w=face(a,b); glaze(g,W,0,2.4,0,45,OFFICE,1.2,3.3,.9); quad(g,W,(2.4,0,0),(2.4,.9,0),(2.4,.9,45),(2.4,0,45),DARK)
    for z0,z1,m in((0,11.8,OFFICE),(14.2,19.2,OFFICE),(20.6,25.,OFFICE),(26.4,31.,OFFICE),(33.8,37.6,OFFICE),(38.8,45.,OFFICE)): glaze(g,W,2.4,32.,z0,z1,m,1.05,max(2.5,(z1-z0)/2))
    for z0,z1 in((11.8,14.2),(19.2,20.6),(25.,26.4),(31.,33.8),(37.6,38.8)): bump(g,W,2.4,32.,z0,z1,.32,'milkglass' if z1-z0>2 else WHITE); lite or bump(g,W,2.4,32.,z0-.25,z0,.55,'sheetgrey')
    if not lite: [bump(g,W,x-.05,x+.05,.5,45.,.26,'inkmetal') for x in np.arange(3.45,32.,1.055)]
    bump(g,W,32.,33.6,0,45.,.35,'rosepanel'); bump(g,W,33.6,46.,0,46.6,.9,PALE)
    if not lite:
        for i in range(7):
            for j in range(6): x=33.72+i*1.755; z=.9+j*7.62; bump(g,W,x,x+1.66,z,z+7.45,.10+.06*((i*3+j*5)%4),'cleanwhite' if (i*5+j*2)%3 else PALE,y=-.9)
    V,l=face(b,AVE[3]); glaze(g,V,0,l,0,45.,OFFICE,1.2,3.3,2.2); glaze(g,V,0,l,45.,STORE-1,'duskglass',1.2,3.,2.6)
    inner=AVE[3:16]; curved(g,spread(inner,12 if lite else 34),[0,45.,STORE-.6],COURTGLASS,uv=(1.5,4.9))      # the side that wraps the tower
    if not lite: [curved(g,spread(inner,34),[z,z+.35],WHITE,out=lambda q:.12) for z in np.arange(6.8,STORE-2,7.2)]
    # set-back storey in silver shingles, white towards the crossing
    Q=c.buffer(-1.9,join_style=2); q=np.array(Q.exterior.coords)[:-1]; q=q if area(q)>0 else q[::-1]; T_=np.array([p+(np.array(c.centroid.coords[0])-p)/np.hypot(*(np.array(c.centroid.coords[0])-p))*4.2 for p in q]); u=np.r_[0,np.cumsum(np.hypot(*np.diff(np.r_[q,q[:1]],axis=0).T))]
    for i in range(len(q)):
        j=(i+1)%len(q); m=(q[i]+q[j])/2; front=np.hypot(*(m-(np.array(a)+b)/2))<14 or LineString([a,b]).distance(Point(*m))<3.; wn=front or not LineString(west+north).distance(Point(*m))>6; mat=WHITE if front else LIGHT if wn else BLUE
        g.add(np.array([(*q[i],45.),(*q[j],45.),(*T_[j],STORE),(*T_[i],STORE)]),[[0,1,2,3]],[[(u[i]/1.25,0),(u[i+1]/1.25,0),(u[i+1]/1.25,14),(u[i]/1.25,14)]],I[mat],.5)
    flat(g,AVE,45.02,'sheetgrey'); flat(g,T_,STORE-.5,'paleslab'); parapet(g,T_,STORE-.5,PALE,.9)
    k=min((i for i in range(len(q)) if np.hypot(*(q[(i+1)%len(q)]-q[i]))>20),key=lambda i:LineString([a,b]).distance(Point(*(q[i]+q[(i+1)%len(q)])/2))); p0,p1=q[k],q[(k+1)%len(q)]; V_,_=face(p0,p1); lean=min((T_[k]-p0)@V_[:2,1],(T_[(k+1)%len(q)]-p1)@V_[:2,1])/(STORE-45.); W2,_=face(p0,p1,lean); W2[:3,3]-=W2[:3,2]*45.; W2[2,3]=0.
    if not lite: sign(g,W2,7.5,30.,51.6,2.3,-.1)
    else: bump(g,W2,7.5,30.,50.6,52.8,.1,'postred')
    for x0,x1,y0,y1,h in((-60,-48,20,34,3.4),(-44,-36,44,58,2.6),(-30,-22,60,74,3.),(-66,-60,40,52,2.2),(-52,-40,-10,2,2.8),(-34,-28,10,22,2.2)): box(g,((x0+x1)/2,(y0+y1)/2,STORE-.5+h/2),(x1-x0,y1-y0,h),0,I['sheetgrey' if h<3 else 'zincwhite'],rnd=.5)
    if not lite:
        for x in np.arange(-58,-20,5.2): box(g,(x,82-.0*x,STORE+.6),(3.6,3.6,2.2),0,I['zincwhite'],rnd=.5); m=M(); lathe(m,[(1.35,0),(1.35,.2)],12,I['seamgrey']); g.merge(m,T((x,82,STORE+1.7)))
    # porch on the square between the store and the tower
    g.add(np.array([(-28.5,-56.7,4.6),(-15.2,-47.6,4.6),(-20.6,-38.2,8.8),(-36.4,-44.4,8.8)]),[[0,1,2,3],[3,2,1,0]],None,I['warmbronze'],.5); [bar(g,p,q_,.35,WHITE) for p,q_ in(((-28.5,-56.7,0),(-20.6,-38.2,8.8)),((-15.2,-47.6,0),(-36.4,-44.4,8.8)),((-28.5,-56.7,4.6),(-28.5,-56.7,0)),((-15.2,-47.6,4.6),(-15.2,-47.6,0)))]
    return S
def sign(g,W,x0,x1,z,h,y):
    """red mark and the name of the mall"""
    c=x0+h*.62; a=np.arange(8)/8*2*np.pi+np.pi/8; V=np.array([(c+np.cos(t)*h*.62,y-.05,z+np.sin(t)*h*.78) for t in a]); g.add(V@W[:3,:3].T+W[:3,3],[list(range(8))],None,I['postred'],.5); [bump(g,W,c+p,c+p+h*.16,z-h*.42,z+h*q,.06,WHITE,y=y-.05) for p,q in((-.36*h,.42),(-.08*h,.2),(.2*h,.42))]
    latin(g,W,'LOTTE WORLD MALL',x0+h*1.6,x1,z-h*.43,h*.86,'postred',y,.19)
def store(): return centred((-32.,24.),_store(True),_store(False),[pt('lottequilt',-82.9,24.,30.,(-1.,0,0)),pt('lotteshingle',-33.,-41.,52.,(.54,-.84,0))])
# ---------------------------------------------------------------- the shopping block
def louvres(g,W,x0,x1,z0,z1,lite,pitch=.78,mat=COPPER,joint=6.6):
    """horizontal boards, each leaning out over the one below"""
    if lite: quad(g,W,(x0,0,z0),(x1,0,z0),(x1,0,z1),(x0,0,z1),mat); return
    n=max(1,round((z1-z0)/pitch)); h=(z1-z0)/n
    for i in range(n): z=z0+h*i; quad(g,W,(x0,-.20,z),(x1,-.20,z),(x1,0,z+h),(x0,0,z+h),mat if i%3 or mat!=COPPER else 'honeyroof',.35+.3*((i*7)%5)/5); quad(g,W,(x0,0,z),(x1,0,z),(x1,-.20,z),(x0,-.20,z),mat,.3)
    for x in np.arange(x0+joint,x1-1.,joint): bump(g,W,x-.03,x+.03,z0,z1,.23,'honeyroof')
def slab(g,W,x0,x1,z0,z1,p,lite):
    """large field of stone that stands off the wall, a dark gap along one edge"""
    bump(g,W,x0,x1,z0,z1,p,'postgrey'); glaze(g,W,x0+.04,x1-.04,z0+.04,z1-.04,STONE,1.3,.52,-p-.03); lite or bump(g,W,x0-.55,x0,z0+.3,z1-.3,p*.35,'inkmetal')
def shops(g,W,l,z1,lite,can=5.4,step=6.,out=2.6):
    """glazed ground floor: lit shop windows between white posts, a canopy over them"""
    glaze(g,W,0,l,-1.,can,SHOP,1.5,3.2,1.1); glaze(g,W,0,l,can+.5,z1,MILK,1.5,2.,.6); bump(g,W,0,l,can,can+.5,out,WHITE,y=1.1); bump(g,W,0,l,z1-.7,z1,.45,WHITE)
    if not lite: [bump(g,W,x-.22,x+.22,-1.,z1,.25,WHITE,y=.6) for x in np.arange(step/2,l,step)]
def UV(q): d=np.array(q,float)-C0; return d@U0,d@V0
A0=np.radians(22.); U0=np.array([np.cos(A0),np.sin(A0)]); V0=np.array([-U0[1],U0[0]]); C0=np.array(SOUTH[0])
HALL=dict(a=27.,v=27.2,h=RIDGE-LOW,e=84.,s=6.)       # half width of the barrel, its middle behind the south front, height, far end along it, length of the rounded end
@functools.lru_cache(None)
def court_(): P=np.array([UV(q) for q in spread(COURT,300)]); o=np.argsort(P[:,1]); return P[o]
def near(v): P=court_(); return np.interp(v,P[:,1],P[:,0])
def shell(u,a,k=1.):
    """point of the barrel roof: u along it, a = angle from the south eave over the ridge"""
    v=HALL['v']-HALL['a']*k*np.cos(a); z=LOW+HALL['h']*(1-(1-k)*.55)*np.sin(a)**.94; return np.r_[C0+U0*u+V0*v,z]
def barrel(S,g,lite):
    n=14 if lite else 54; A=np.linspace(0,np.pi,n+1); e,s=HALL['e'],HALL['s']; cu=42.; HW,HH=15.6,11.4       # the half-round windows
    def row(a0,a1,us,out=0.):
        o=0 if lite else .26; nrm=lambda a:np.r_[V0*-np.cos(a),np.sin(a)]; lo=[shell(u(a0),a0)+nrm(a0)*o for u in us]; hi=[shell(u(a1),a1) for u in us]; grid(g,np.array([lo,hi]),I['silverskin'],smooth=False,rnd=.35+.3*((round(a0*50)*7)%9)/9,flip=True)
        if not lite: grid(g,np.array([[shell(u(a0),a0) for u in us],lo]),I['seamgrey'],smooth=False,rnd=.5,flip=True)
    edge=lambda a:near(HALL['v']-HALL['a']*np.cos(a))-.3+(0 if 0<a<np.pi else 0)
    def half(a):      # half width of the window opening at the height of the barrel angle a
        z=HALL['h']*np.sin(a)**.94; return HW*np.sqrt(max(0.,1-(z/HH)**2))
    TALL=8.2; rise=lambda a:HALL['h']*np.sin(a)**.94; slot_=lambda a:a>np.pi/2 and rise(a)<TALL-.01; slot=lambda a:34.-6.*(1-np.sqrt(max(0.,1-(min(rise(a),TALL)/TALL)**2)))      # the long low window on the side of the road: open to the arch, round at its far end
    for a0,a1 in zip(A[:-1],A[1:]):
        m=min(np.sin(a0),np.sin(a1)); low=HALL['h']*m**.94<HH-.01 and not(a0<np.pi/2<a1)
        if slot_(a1) and not lite: row(a0,a1,[slot,lambda a:e-s])
        elif low and a0<np.pi/2 and not lite: row(a0,a1,[edge,lambda a:cu-half(a)]); row(a0,a1,[lambda a:cu+half(a),lambda a:e-s])
        else: row(a0,a1,[edge,lambda a:e-s])
    K=np.linspace(0,np.pi/2,3 if lite else 7); Q=np.array([[shell(e-s+s*np.sin(k),a,1-.16*(1-np.cos(k))) for a in A[::2]] for k in K]); grid(g,Q,I['silverskin'],smooth=True,rnd=.5,flip=False); E=Q[-1]; g.add(E,[list(range(len(E)))[::-1]],None,I['silverskin'],.5)
    if not lite:
        for side in(0,1):
            f=lambda a:a if side==0 else np.pi-a; B=[a for a in np.linspace(0,np.arcsin(((HH,TALL)[side]/HALL['h'])**(1/.94)),11)]; L=[shell(cu-half(a) if side==0 else edge(f(a))+.2,f(a)) for a in B]; R=[shell(cu+half(a) if side==0 else slot(f(a)),f(a)) for a in B][::-1][1-side:]; P=np.array(L+R); v=HALL['v']-HALL['a']*.86 if side==0 else HALL['v']+HALL['a']*.86; D=P.copy(); d=(P[:,:2]-C0)@V0; D[:,:2]+=V0*(v-d)[:,None]
            grid(g,np.array([P,D]),I[WHITE],smooth=False,rnd=.5,flip=side==0); uu=((D[:,:2]-C0)@U0)/1.5; U_=np.c_[uu,(D[:,2]-LOW)/1.5]; t,_=tri(U_); F=[list(map(int,x)) if (area(U_[x])>0)==(side==0) else list(map(int,x[::-1])) for x in t]; g.add(D,F,[U_[f] for f in F],I['mallglass'],.5); tube(g,P+[0,0,.05],.16,WHITE,5)
    # great arched window over the court, in a white rim
    k=15 if lite else 41; A=np.linspace(0,np.pi,k); rim=np.array([shell(edge(a),a) for a in A]); tube(g,rim,.62,WHITE,5 if lite else 8); G=[]
    for t in np.linspace(0,1,2 if lite else 9): r=rim.copy(); r[:,2]=LOW+(rim[:,2]-LOW)*t; r[:,:2]+=U0*.35; G.append(r)
    G=np.array(G); L=np.r_[0,np.cumsum(np.hypot(*np.diff(rim[:,:2],axis=0).T))]; grid(g,G,I[BLUE],uv=np.stack([np.c_[L/2.2,(r[:,2]-LOW)/2.6] for r in G]),smooth=False,rnd=.5,flip=False)
    if not lite: 
        for v in np.linspace(3.5,51.,19): u=near(v); a=np.arccos(np.clip((HALL['v']-v)/HALL['a'],-1,1)); p=shell(u,a); bar(g,(*p[:2],LOW),p,.22,'tubegrey')
def _mall(lite):
    S=H.Scene(); g=S.g('m'); flat(g,MALL,ROOF,'paleslab'); parapet(g,MALL,ROOF-.4,PALE,1.5); Q=lambda u,v:C0+U0*u+V0*v
    # south front: shops, boards with three fields of stone, two storeys of small panes
    W,l=face(*SOUTH,lean=.035); shops(g,W,l,13.2,lite,6.2); louvres(g,W,0,l,13.2,36.4,lite); bump(g,W,0,l,36.2,36.8,.35,WHITE); glaze(g,W,0,l,36.8,ROOF+2.2,MILK,1.55,1.55,-.12); bump(g,W,0,l,ROOF+2.2,ROOF+2.7,.4,WHITE)
    for x0,x1,z0,z1,p in((.9,28.,26.4,36.,.9),(50.,l+.4,23.6,35.4,1.1),(25.4,52.4,14.4,24.,1.3)): slab(g,W,x0,x1,z0,z1,p,lite)
    if not lite: [quad(g,W,(x-.04,-.16,36.8),(x+.04,-.16,36.8),(x+.04,-.16,ROOF+2.2),(x-.04,-.16,ROOF+2.2),WHITE) for x in np.arange(0,l,3.1)]
    C=[(206.6,84.),(209.,85.3),(210.6,86.5),(212.6,88.6),(214,90.8),(213.3,96.9)]; curved(g,C,[13.2,36.4],COPPER,out=lambda z:-.035*z); curved(g,C,[36.4,ROOF+2.5],MILK,uv=(1.55,1.55),out=lambda z:-.035*z); curved(g,C,[-1,13.2],SHOP,uv=(1.5,3.2),out=lambda z:-.8)
    # north front
    W,l=face(*NORTH,lean=.03); shops(g,W,l,7.6,lite,4.6); louvres(g,W,0,l,7.6,36.,lite); bump(g,W,0,l,35.8,36.2,.3,'inkmetal'); glaze(g,W,-1.,l+1.,36.2,ROOF+1.2,MILK,1.6,1.8,-.25)
    for x0,x1,z0,z1,p in((.3,22.,23.,35.2,1.),(17.5,42.,9.4,22.6,1.3),(37.,63.,20.,33.8,1.5),(80.,106.,22.,35.,1.2),(101.,l+.2,11.,27.,1.5)): slab(g,W,x0,x1,z0,z1,p,lite)
    glaze(g,W,64.,79.5,7.6,36.,MILK,1.6,1.8,-.45); [bump(g,W,x-.15,x+.15,7.6,36.,.55,COPPER) for x in(64.,79.5)]
    for P in([(188.4,184.3),(175.3,178.8)],[(190.,170.),(188.4,184.3)]): curved(g,P,[-1,7.],SHOP,uv=(1.6,2.7)); curved(g,P,[7.,ROOF],OFFICE,uv=(1.6,2.6)); [curved(g,P,[z,z+.4],COPPER,out=lambda q:.3) for z in np.arange(7.,ROOF-2,7.6)]
    W,l=face((175.3,178.8),NORTH[0]); louvres(g,W,0,l,7.6,36.,lite); glaze(g,W,0,l,36.,ROOF+1.2,MILK,1.6,1.8); glaze(g,W,0,l,-1.,7.6,SHOP,1.6,2.8)
    W,l=face((213.3,96.9),(212.,112.)); glaze(g,W,0,l,-1,ROOF,OFFICE,1.5,2.5)
    # west corner and the hollow court
    P=[(55.7,135.5),(48.1,129.8),(50.5,125.),(58.2,107.6),(63.3,96.2)]; curved(g,P,[-1,7.6],SHOP,uv=(1.6,2.8)); curved(g,P,[7.6,ROOF+.9],COURTGLASS,uv=(1.7,4.9)); [curved(g,P,[z,z+.35],WHITE,out=lambda q:.15) for z in(7.4,36.,ROOF+.6)]
    n=10 if lite else 31; P=spread(COURT,n); curved(g,P,[-1.,6.4],SHOP,uv=(1.6,2.5),out=lambda z:-1.2); curved(g,P,[6.4,LOW-.4],COURTGLASS,uv=(1.7,4.9)); [curved(g,P,[z,z+t],WHITE,out=lambda q,o=o:o) for z,t,o in((6.,.6,.5),(LOW-.6,.9,.35))]
    if not lite:
        L=LineString(COURT); at=lambda s:np.array(L.interpolate(s).coords[0]); N=L.length
        def F(s0,s1,z0,z1,p,mat): W,l=face(at(s0),at(s1)); bump(g,W,0,l,z0,z1,p,mat)
        for s in np.arange(3.,N-1,8.3): F(s-.11,s+.11,6.4,LOW-.5,.55,'tubegrey')
        r=np.random.default_rng(4)
        for s in np.arange(3.2,N-9,8.3):           # opaque fields, and rows of narrow dark slots
            F(s,s+8.,40.6,41.1,.3,'tubegrey'); [F(s+.5+k*1.05,s+1.05+k*1.05,41.6,47.2,.12,'inkmetal') for k in range(7) if r.random()<.82]; F(s+.1,s+8.,30.4,35.2,.18,'slatepanel' if r.random()<.5 else 'inkmetal') if r.random()<.6 else None
            if r.random()<.62: z=r.choice([13.2,15.4]); F(s+.2,s+7.9,z,z+12.,.28,'postgrey')
            F(s,s+8.,27.9,28.3,.3,'tubegrey')
        C=COURT[-1]; bar(g,(*C,0),(*C,LOW),.9,WHITE)
    else: bar(g,(*COURT[-1],0),(*COURT[-1],LOW),.9,WHITE)
    barrel(S,g,lite)
    # sloping metal roof on the side of the road, its seams running up to the barrel, and a hedge along its far end
    top=Polygon(MALL).buffer(0).buffer(-1.3,join_style=2).intersection(Polygon([Q(-70,55.5),Q(110,55.5),Q(110,140),Q(-70,140)])); P=np.array(max(top.geoms,key=lambda a:a.area).exterior.coords if hasattr(top,'geoms') else top.exterior.coords)[:-1]; P=P if area(P)>0 else P[::-1]; rise=lambda p:ROOF+1.3+(108.-(np.atleast_2d(p)[:,:2]-C0)@V0)*.045; n,_=tri(P); g.add(np.c_[P,rise(P)],[list(map(int,a)) if area(P[a])>0 else list(map(int,a[::-1])) for a in n],None,I['silverskin'],.5)
    if not lite:
        for u in np.arange(-60,106,3.):
            s=LineString([Q(u,50),Q(u,140)]).intersection(Polygon(P)); s=max(s.geoms,key=lambda a:a.length) if hasattr(s,'geoms') else s
            if s.is_empty or s.length<1: continue
            a,b=np.array(s.coords[0]),np.array(s.coords[-1]); bar(g,(*a,float(rise(a)[0])+.06),(*b,float(rise(b)[0])+.06),.13,'sheetgrey')
    # bridge between the two buildings, and the white roof on masts over the gap
    B=[(25.9,92.8),(58.2,107.6)],[(54.2,116.6),(23.3,102.3)]
    for a,b in B: W,l=face(a,b); glaze(g,W,0,l,9.,44.,OFFICE,1.6,3.5); [bump(g,W,0,l,z,z+.7,.25,WHITE) for z in np.arange(9.,45,7.)]
    flat(g,[B[0][0],B[0][1],B[1][0],B[1][1]],44.6,'paleslab'); flat(g,[B[0][0],B[0][1],B[1][0],B[1][1]],9.,WHITE,up=False)
    R=[(18.,93.),(58.,111.),(53.,123.),(13.,105.)]; [flat(g,R,z,WHITE,up=u) for z,u in((56.6,True),(55.6,False))]; parapet(g,R,55.7,WHITE,.9,.3); [bar(g,(*p,44.6),(*p,55.7),.6,'inkmetal') for p in((22.,97.),(54.,111.5),(50.,119.),(18.,104.))]
    for x,y in((12.,77.),(24.,86.)): bar(g,(x,y,STORE-1),(x,y,70.),.45,'inkmetal')
    return S
def mall(): p=shell(42.,np.pi*.42); e=shell(near(27.),np.pi/2); return centred((135.,118.),_mall(True),_mall(False),[pt('lottebarrel',*p,(.3,-.7,.6)),pt('lottecourt',*e[:2],66.,(-.7,-.6,0)),pt('lotteboards',*(C0+U0*36.),30.,(.37,-.93,0))])
# ---------------------------------------------------------------- the cinema drum
DEEP=lambda z:-1.5*((z-46.)/46.)**2-(.9 if z>72 else 0)*((z-72)/12.)**2
def _drum(lite):
    S=H.Scene(); g=S.g('d'); step=3.2 if lite else 1.6; R=soft(SKIN,step,2.6); R=R if area(R)>0 else R[::-1]; n=len(R); t=np.roll(R,-1,0)-np.roll(R,1,0); t/=np.hypot(*t.T)[:,None]; N=np.c_[t[:,1],-t[:,0]]; ring=lambda z,o=0.,i=None:np.c_[R+N*(DEEP(z)+o),np.full(n,z)]
    nb=3 if lite else 6; bays=n//nb; E=[round(i*n/bays) for i in range(bays+1)]; mid=lambda b:R[((E[b]+E[b+1])//2)%n]; C=R.mean(0)
    def dirof(b): m=mid(b)-C; return np.degrees(np.arctan2(m[1],m[0]))%360
    def wall_(b0,b1,z0,z1,mat,o=0.,uv=(1.5,2.),rnd=.5,smooth=True,k=None):
        idx=[(i)%n for i in range(E[b0],E[b1]+1)]; Z=np.linspace(z0,z1,max(2,(k or (3 if lite else max(2,int((z1-z0)/5)+1))))); V=np.array([ring(z,o)[idx] for z in Z]); u=np.arange(len(idx))*step; grid(g,V,I[mat],uv=np.array([np.c_[u/uv[0]+(b0%15)*7-52,np.full(len(idx),z/uv[1])] for z in Z]),smooth=smooth,rnd=rnd,flip=True)
    # two great windows: towards the road and towards the lake
    def span(az,w): b=min(range(bays),key=lambda b:abs((dirof(b)-az+180)%360-180)); return [(b+i)%bays for i in range(-(w//2),w-w//2)]
    road=span(114.,3); lake=span(296.,2); boxes=[(lake[0]-1)%bays,(lake[0]-2)%bays]; strip_=span(342.,1); r=np.random.default_rng(11)
    for b in range(bays):
        z=7.4 if b not in strip_ else 1.; top=ALL; shopz=7.4
        if b in road: wall_(b,b+1,-1.,41.,'mallglass',-.5,(1.55,1.9)); z=41.
        elif b in lake: wall_(b,b+1,-1.,33.,MILK if b==lake[0] else 'mallglass',-.5,(1.55,1.9)); z=33.
        elif b in strip_:
            wall_(b,b+1,-1.,62.,COPPER,-.9,smooth=False); z=62.
            if not lite: [wall_(b,b+1,q,q+.18,'umberboard',-.72,k=2) for q in np.arange(1.,62.,1.1)]
        else: pass
        if lite: wall_(b,b+1,z,ALL,LIGHT if b%3 else DARK,0,(1.35,1.1)); continue
        if b in boxes: [wall_(b,b+1,q,q+3.2,'inkmetal',-.55,(1.4,1.6),k=2) for q in(21.,25.4)]
        cut=[(20.8,24.4),(25.2,28.8)] if b in boxes else []; dark=r.random()<.5; q=z
        while q<ALL-.3:
            h=(r.uniform(2.6,3.6) if dark else r.uniform(4.6,10.5)); e=min(ALL,q+h); e=ALL if ALL-e<1.6 else e
            for c0,c1 in cut:
                if q<c0-.1<e: e=c0
                if abs(q-c0)<.2: q=c1; e=max(e,q+2.5); e=min(e,next((c for c,_ in cut if c>q),e))
            wall_(b,b+1,q,e-.10,DARK if dark else LIGHT,0.,(1.35,1.1),.3+.4*r.random()); 
            if r.random()<.55: wall_(b,b+1,e-.34,e-.08,'ledline' if r.random()<.75 else 'seamgrey',.05,k=2)
            dark=not dark if r.random()<.86 else dark; q=e
        # dark rib between two bays
        i=E[b]%n
        for o0,o1,s0,s1 in((.26,.26,-.09,.09),(0,.26,-.09,-.09),(.26,0,.09,.09)):
            Z=np.linspace(-1.,ALL+.3,13); V=np.array([[(*(R[i]+N[i]*(DEEP(q)+o0)+t[i]*s0),q),(*(R[i]+N[i]*(DEEP(q)+o1)+t[i]*s1),q)] for q in Z]); grid(g,V,I['slatepanel'],smooth=False,rnd=.5,flip=True)
    Q=soft(DRUM,step,2.6); Q=(Q if area(Q)>0 else Q[::-1]); Q=np.r_[Q,Q[:1]]; u=np.r_[0,np.cumsum(np.hypot(*np.diff(Q,axis=0).T))]; d=np.c_[np.gradient(Q[:,1]),-np.gradient(Q[:,0])]; d/=np.hypot(*d.T)[:,None]; Q=Q-d*1.4; grid(g,np.array([np.c_[Q,np.full(len(Q),z)] for z in(-1.,7.6)]),I[SHOP],uv=np.array([np.c_[u/1.6-u[-1]/3.2,np.full(len(u),z/2.8)] for z in(-1.,7.6)]),smooth=True,rnd=.5,flip=True); flat(g,ring(7.4)[:,:2],7.4,'sheetgrey',up=False)
    if not lite:      # posts under the edge that hangs out
        for b in range(bays):
            if b not in road+lake+strip_ and Point(*R[E[b]%n]).distance(Polygon(DRUM))>2.5: bar(g,(*(R[E[b]%n]-N[E[b]%n]*1.6),-1),(*(R[E[b]%n]-N[E[b]%n]*1.6),7.4),.7,'inkmetal')
    o=np.array([ring(ALL,0.),ring(ALL,-.5)]); o=np.concatenate([o,o[:,:1]],1); grid(g,np.array([o[0]+[0,0,.3],o[1]+[0,0,.3]]),I['slatepanel'],smooth=False,rnd=.5,flip=True); i_=np.array([o[1]+[0,0,.3],o[1]*[1,1,0]+[0,0,68.]]); grid(g,i_,I['seamgrey'],smooth=False,rnd=.5,flip=True); flat(g,o[1][:-1,:2],68.2,'sheetgrey')
    if not lite:
        for x,y,a,b,h in((232,178,26,18,4.),(250,150,18,24,3.2),(216,160,12,10,3.),(238,126,14,10,2.8)): box(g,(x,y,68.2+h/2),(a,b,h),0,I['zincwhite'],rnd=.5,T=None)
        for k in range(0,n,nb): q=R[k]+N[k]*(DEEP(80)-.6); w=R[k]+N[k]*(DEEP(80)-6.); tube(g,[(*q,80.5),(*w,68.4)],.16,'tubegrey',4,cap=False)
    def plate(b0,w,z,h,y):      # name over a window
        i=(E[b0%bays]+round(nb*w/2))%n; d=t[i]; m=R[i]+N[i]*(DEEP(z)+.5); W,_=face(m-d*w_/2,m+d*w_/2); bump(g,W,w_*.34,w_*.34+9.,z+2.6,z+2.6+5.8,.5,'postred'); [bump(g,W,w_*.34+p,w_*.34+p+1.6,z+2.6+a,z+2.6+q,1.0,'postred') for p,a,q in((0.,0.,5.8),(2.45,.8,5.),(4.9,0,5.8),(7.4,.8,5.))]
        latin(g,W,'LOTTE WORLD MALL',0,w_,z-1.1,2.3,'postred',-.55,.2) if not lite else bump(g,W,0,w_,z-1.1,z+1.1,.5,'postred')
    w_=24.; plate(road[0],3,71.5,2.,0); w_=21.; plate(lake[0],2,71.,2.,0)
    for bs,l in((road,26.),(lake,17.)):       # canopies over the doors
        i=(E[bs[0]]+(E[1]*len(bs))//2)%n; d=t[i]; m=R[i]+N[i]*(DEEP(6.)); W,_=face(m-d*l/2,m+d*l/2); bump(g,W,0,l,6.6,7.2,4.6,WHITE); bump(g,W,0,l,6.3,6.6,4.3,'ledline'); [bump(g,W,x-.14,x+.14,-1,6.4,.25,WHITE,y=-4.) for x in(1.,l/2,l-1.)]
    return S
def drum():
    return centred((240.,155.),_drum(True),_drum(False),[pt('lottedrum',284.3,145.,58.,(.97,.2,0))])
MAKE=dict(lottestore=store,lottemall=mall,lottedrum=drum)
