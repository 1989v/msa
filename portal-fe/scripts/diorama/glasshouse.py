"""National Sejong Arboretum: the glasshouse of three petals round a low hall, and the visitor centre beside it.
Outlines of the petals come from a satellite picture, the heights of their roofs, the rows of roof windows and the size of the panes from two aerial photographs and two taken from the lawn, solved together.
Makers follow landmarks.py: x east, y north, z up, metres, returning (far, near, parts). All parts of the glasshouse are drawn round the middle of the round court, z=0 is the floor."""
import numpy as np, hanok as H
from functools import lru_cache
import shapely
from shapely.geometry import Polygon,LineString,Point,box as rect
from shapely.ops import unary_union
from scipy.interpolate import CubicSpline
from kit import *
from parts import I
from sights import face,rod,slab,pt
import lakeside
from expo import words
from lakeside import glassrail,deckfill,smooth,posts
def prism(*a,**k): import landmarks as L; return L.prism(*a,**k)
def bar(g,p,q,w,h,mat,up=None): d=np.asarray(q,float)-np.asarray(p,float); lakeside.bar(g,p,q,w,h,mat,up if up is not None else (1.,0,0) if abs(d[2])>.95*np.linalg.norm(d) else UP)
UP=np.array([0,0,1.]); PW,PH,Z0=1.08,1.55,.35   # a pane of the wall and the height of the plinth
RU,RV=1.33,1.20   # a pane of the roof, outwards and across
# ax: direction of the roof grid, h: roof height as a polynomial of the place along and across it, rows and cols: edges of the roof windows, rim: outer edge from one corner at the hall to the other, arc: edge over the hall
WING=dict(
S=dict(ax=-89.44,h=[15.093,4.506,-1.499,-0.583,-0.932,0.248,-0.576,-0.878,0.642,0.264,-0.216,1.005,0.936],rows=[67.06,63.08,59.08,54.99,49.48,45.57,41.57,37.62,33.54],cols=[1.25,14.64],rim=[[-18.15,-15.76],[-19.64,-22.04],[-21.83,-28.11],[-24.31,-34.07],[-26.67,-40.08],[-28.55,-46.25],[-29.44,-52.63],[-28.25,-58.92],[-24.45,-64.08],[-19.09,-67.63],[-12.9,-69.39],[-6.47,-69.85],[-0.01,-69.72],[6.44,-69.52],[12.87,-68.99],[19.11,-67.39],[24.55,-63.99],[28.4,-58.85],[29.76,-52.6],[28.85,-46.23],[26.96,-40.06],[24.78,-33.98],[22.53,-27.93],[20.35,-21.85],[18.38,-15.7]],arc=[[-17.91,-15.67],[-14.03,-19.36],[-9.42,-21.93],[-4.34,-23.39],[0.95,-23.77],[6.18,-23.09],[11.1,-21.37],[15.44,-18.63]]),
NE=dict(ax=20.40,h=[21.955,8.824,-0.493,-0.589,-0.176,-0.079,0.192,-0.3,-0.682,-0.055,-0.001,0.091,-0.376],rows=[66.78,62.94,58.98,54.92,50.22,46.41,42.59,38.73,34.87,30.99],cols=[-14.63,-0.14,13.0],rim=[[20.57,-13.97],[27.39,-14.66],[34.25,-14.53],[41.11,-14.29],[47.96,-14.51],[54.82,-14.69],[61.61,-13.8],[67.55,-10.53],[71.08,-4.76],[71.85,2.04],[71.2,8.86],[69.62,15.53],[67.56,22.08],[65.29,28.55],[62.53,34.83],[58.8,40.57],[53.95,45.41],[48.04,48.84],[41.29,49.6],[34.88,47.27],[29.2,43.44],[24.01,38.95],[19.13,34.12],[14.35,29.21],[9.42,24.43]],arc=[[20.48,-14.02],[22.63,-8.28],[23.73,-2.52],[23.73,3.1],[22.58,8.43],[20.26,13.33],[16.96,17.75],[12.94,21.65]]),
NW=dict(ax=145.22,h=[19.9,8.697,-1.149,-0.603,0.282,0.284,-1.535,1.065,1.031,-0.849,2.09,0.349,-2.672],rows=[60.94,56.87,49.89,45.96,42.24,38.41,34.75,31.07,27.39],cols=[-12.74,-1.54,11.07],rim=[[-5.8,23.6],[-8.8,29.05],[-11.75,34.52],[-14.9,39.87],[-18.53,44.91],[-22.84,49.38],[-27.89,52.97],[-33.66,55.22],[-39.83,55.28],[-45.67,53.23],[-50.82,49.76],[-55.24,45.4],[-58.97,40.44],[-61.91,34.97],[-63.96,29.11],[-65.22,23.03],[-65.48,16.83],[-63.73,10.94],[-59.2,6.76],[-53.52,4.26],[-47.52,2.66],[-41.4,1.61],[-35.24,0.74],[-29.13,-0.39],[-23.18,-2.17]],arc=[[-5.88,23.59],[-9.66,22.1],[-13.19,19.96],[-16.37,17.23],[-19.1,13.96],[-21.26,10.22],[-22.73,6.08],[-23.37,1.63]]),
)
class Petal:
    def __init__(s,k):
        d=WING[k]; s.k=k; a=np.radians(d['ax']); s.a=np.array([np.cos(a),np.sin(a)]); s.n=np.array([-s.a[1],s.a[0]]); s.h=np.array(d['h']); s.rows=d['rows']; s.cols=d['cols']
        r=np.array(d['rim'],float); L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(r,axis=0),axis=1))]; c=CubicSpline(L,r); q=c(np.linspace(0,L[-1],900)); m=np.r_[0,np.cumsum(np.linalg.norm(np.diff(q,axis=0),axis=1))]; s.N=int(round(m[-1]/PW)); s.len=m[-1]; t=np.linspace(0,m[-1],s.N+1); s.E=np.stack([np.interp(t,m,q[:,i]) for i in(0,1)],1)
        arc=np.array(d['arc'],float); arc=np.r_[arc,r[[0 if np.linalg.norm(arc[-1]-r[0])<np.linalg.norm(arc[-1]-r[-1]) else -1]]]; arc=arc if np.linalg.norm(arc[0]-r[0])<np.linalg.norm(arc[0]-r[-1]) else arc[::-1]; s.A=smooth(arc,1.2); s.poly=Polygon(np.r_[s.E,s.A[::-1][1:-1]]).buffer(0)
        d=np.gradient(s.E,axis=0); d/=np.linalg.norm(d,axis=1)[:,None]; o=np.c_[d[:,1],-d[:,0]]; s.out=o if not s.poly.contains(Point(*(s.E[s.N//2]+o[s.N//2]*2))) else -o
    def z(s,p): p=np.asarray(p,float); u,v=(p@s.a-45)/25,p@s.n/28; return sum(c*b for c,b in zip(s.h,(1+0*u,u,u*u,u**3,v,u*v,v*v,u*v*v,u*u*v*v,v**3,v**4,u*u*v,u*v**4)))
    def at(s,u,v): return np.asarray(u,float)[...,None]*s.a+np.asarray(v,float)[...,None]*s.n
    def p3(s,p,dz=0.): p=np.asarray(p,float); return np.c_[p,s.z(p)+dz]
@lru_cache(None)
def petal(k): return Petal(k)
def strip(g,A,B,mat,rnd=None,uv=None,flip=False):
    """surface between two lines of equal length, a face per step"""
    A,B=np.asarray(A,float),np.asarray(B,float); n=len(A); V=np.r_[A,B]; F=[[i,i+1,n+i+1,n+i] for i in range(n-1)]; F=[f[::-1] for f in F] if flip else F
    for i,f in enumerate(F): g.add(V[f],[[0,1,2,3]],None if uv is None else [[uv(*q) for q in([(i,0),(i+1,0),(i+1,1),(i,1)][::-1] if flip else [(i,0),(i+1,0),(i+1,1),(i,1)])]],I[mat],(rnd(i) if callable(rnd) else rnd))
def ribbon(g,a,b,w,side,mat): a,b,o=np.asarray(a,float),np.asarray(b,float),np.asarray(side,float)*w/2; g.add([a-o,a+o,b+o,b-o],[[0,1,2,3]],None,I[mat],.5)
def post(g,a,b,r,mat,n=4):
    """plain tube without ends"""
    a,b=np.asarray(a,float),np.asarray(b,float); d=b-a; d/=np.linalg.norm(d); x=np.cross(d,UP if abs(d[2])<.9 else (1.,0,0)); x/=np.linalg.norm(x); y=np.cross(d,x); t=(np.arange(n)+.5)/n*2*np.pi; o=(x*np.cos(t)[:,None]+y*np.sin(t)[:,None])*r; V=np.r_[a+o,b+o]; g.add(V,[[i,(i+1)%n,n+(i+1)%n,n+i] for i in range(n)],None,I[mat],.5,n>4)
def walls(S,w,fine):
    """upright glass all round: panes between bars that stand proud of them, rows of windows pushed open at the foot"""
    c=S.g('clearglass'); g=S.g('b'); E,o=w.E,w.out; G=E-o*.32; n=w.N; top=w.z(E)-.98; r=np.random.default_rng(7); x3=lambda i,off,z:np.r_[G[i]+o[i]*off,z]; st=1 if fine else 3; J=list(range(0,n,st))+[n]
    for i,j in zip(J[:-1],J[1:]): c.add([x3(i,0,Z0),x3(j,0,Z0),x3(j,0,top[j]),x3(i,0,top[i])],[[0,1,2,3]],[[(i*PW,0),(j*PW,0),(j*PW,top[j]-Z0),(i*PW,top[i]-Z0)]],I['hothouse' if fine else 'hothousefar'],.5)
    P=np.c_[E-o*.10,np.zeros(n+1)][::1 if fine else 3]; strip(g,P+UP*Z0,P-UP*.5,'concrete',.5); strip(g,P+UP*Z0,P+UP*Z0-np.c_[o,0*o[:,0]][::1 if fine else 3]*.5,'concrete',.5)
    if not fine: return
    for i in range(n+1):   # upright bars
        d=np.array([-o[i][1],o[i][0]])*.036; a,b=G[i]+o[i]*.10,G[i]-o[i]*.04; q=[a-d,a+d,b+d,b-d]; V=[np.r_[p,z] for z in(Z0,top[i]+.1) for p in q]; g.add(V,[[0,1,5,4],[1,2,6,5],[2,3,7,6],[3,0,4,7]],None,I['cleanwhite'],.5)
    k=1
    while Z0+k*PH<top.max():   # level bars
        z=Z0+k*PH; on=top>z+.15; i=0
        while i<=n:
            if not on[i]: i+=1; continue
            j=i
            while j<n and on[j+1]: j+=1
            if j>i: a=np.array([x3(m,.09,z) for m in range(i,j+1)]); b=np.array([x3(m,-.02,z) for m in range(i,j+1)]); h=UP*.042; strip(g,a-h,a+h,'cleanwhite',.5); strip(g,a-h,b-h,'cleanwhite',.5); strip(g,a+h,b+h,'cleanwhite',.5)
            i=j+1
        k+=1
    for lev,(grp,gap,skip) in((2,(11,1,0)),(6,(14,3,2)),(11,(9,4,1))):   # windows hinged at their upper edge
        z0=Z0+lev*PH; i=2+skip
        while i<n-2:
            for m in range(i,min(i+grp,n-1)):
                if top[m]<z0+PH+1.2 or top[m+1]<z0+PH+1.2 or w.shut(m): continue
                a,b=x3(m,.10,z0+PH-.03),x3(m+1,.10,z0+PH-.03); e,f=x3(m,.27,z0+.06),x3(m+1,.27,z0+.06); c.add([e,f,b,a],[[0,1,2,3]],[[(.06,.06),(1.02,.06),(1.02,1.49),(.06,1.49)]],I['hothouse'],r.random()); rod(g,e,f,.028,'cleanwhite',3); rod(g,a,e,.022,'cleanwhite',3); rod(g,b,f,.022,'cleanwhite',3); g.add([x3(m,.02,z0+.03),x3(m+1,.02,z0+.03),x3(m+1,.02,z0+.95),x3(m,.02,z0+.95)],[[0,1,2,3]],None,I['blackmetal'],.3)
            i+=grp+gap
def skeleton(S,w,fine):
    """white steel inside: lattice posts along the wall, lattice girders under the roof and round columns"""
    g=S.g('steel'); E,o=w.E,w.out; G=E-o*.5; top=w.z(E)-1.; f3=lambda p,z:np.r_[p,z]; M_='cleanwhite'; C=[]
    K=range(2,w.N-1,4 if fine else 12)
    for i in K:
        a,b=G[i],G[i]-o[i]*1.0; side=np.r_[-o[i][1],o[i][0],0]; h=top[i]-.3
        if h<3: continue
        post(g,f3(b,0),f3(b,h),.085,M_); C.append((b,h))
        if fine:
            m=max(2,int(round(h/PH))); z=np.linspace(Z0,h,m+1)
            for q in range(m): p0,p1=(a,b) if q%2 else (b,a); ribbon(g,f3(p0,z[q]),f3(p1,z[q+1]),.07,side,M_)
    for z in((3.45,8.1,12.75,17.4,22.05) if fine else (8.1,17.4)):
        for (a,ha),(b,hb) in zip(C[:-1],C[1:]):
            if min(ha,hb)>z+.6 and np.linalg.norm(a-b)<16: post(g,f3(a,z),f3(b,z),.06,M_)
    inn=w.poly.buffer(-1.3); u0=w.rows[-1]-5.6
    for u in np.arange(u0,80,8.3 if fine else 16.6):   # girders across
        l=LineString([w.at(u,-40.),w.at(u,40.)]).intersection(inn)
        for l in getattr(l,'geoms',[l]):
            if l.length<5: continue
            n=max(3,int(round(l.length/2.05))); q=np.array([l.interpolate(t,True).coords[0] for t in np.linspace(0,1,n+1)]); z=w.z(q); dep=np.minimum(2.0,np.minimum(np.arange(n+1),n-np.arange(n+1))*1.1+.25); up=np.c_[q,z-.42]; lo=np.c_[q,z-.42-dep]; x=np.r_[w.a,0]
            for A in(up,lo): [post(g,a,b,.10,M_) for a,b in zip(A[:-1],A[1:])]
            if fine: [ribbon(g,*((up[i],lo[i+1]) if i%2 else (lo[i],up[i+1])),.10,x,M_) for i in range(n)]; [ribbon(g,up[i],lo[i],.08,x,M_) for i in range(1,n)]
            for v in(-12.6,0.,12.6):
                p=w.at(u,v)
                if inn.buffer(-4).contains(Point(*p)): post(g,f3(p,0),f3(p,w.z(p[None])[0]-2.4),.21,M_,7 if fine else 4)
    for v in np.arange(-32.4,33,3.6 if fine else 10.8):   # purlins along the petal
        l=LineString([w.at(5.,v),w.at(80.,v)]).intersection(w.poly.buffer(-.5))
        for l in getattr(l,'geoms',[l]):
            if l.length<4: continue
            n=max(1,int(l.length/4.2)); q=np.array([l.interpolate(t,True).coords[0] for t in np.linspace(0,1,n+1)]); P=w.p3(q,-.24)
            for a,b in zip(P[:-1],P[1:]): bar(g,a+UP*.10,b+UP*.10,.11,.20,M_)
def roof(S,w,fine):
    c=S.g('clearglass'); g=S.g('b'); cu,cv=(RU*2,RV*2) if fine else (RU*5,RV*5); Q=w.poly.buffer(-.55); b=np.array(Q.exterior.coords); U,V_=b@w.a,b@w.n; r=np.random.default_rng(3)
    uv=lambda p:np.c_[p@w.a,p@w.n]; L=Polygon(uv(np.array(Q.exterior.coords)))
    for i in range(int(U.min()//cu),int(U.max()//cu)+1):
        for j in range(int(V_.min()//cv),int(V_.max()//cv)+1):
            q=L.intersection(rect(i*cu,j*cv,(i+1)*cu,(j+1)*cv))
            for q in getattr(q,'geoms',[q]):
                if q.geom_type!='Polygon' or q.area<.01: continue
                e=q.exterior; e=np.array((e if e.is_ccw else e.reverse()).coords)[:-1]; F=[[0,1,2,3]] if len(e)==4 else [[int(k) for k in t] for t in tri(e)[0]]; c.add(w.p3(w.at(e[:,0],e[:,1])),F,[e[f] for f in F],I['hotroof'],.5)
    # metal edge: a flat rim and an upright band of sheets with a dark bead on top
    for line,out,name in((w.E,w.out,'rim'),(w.A,None,'arc')):
        st=1 if fine else 3; 
        if out is None: d=np.gradient(line,axis=0); d/=np.linalg.norm(d,axis=1)[:,None]; out=np.c_[d[:,1],-d[:,0]]; out=out if not w.poly.contains(Point(*(line[len(line)//2]+out[len(line)//2]))) else -out
        ix=np.r_[np.arange(0,len(line)-1,st),len(line)-1]; p,o=line[ix],out[ix]; A=w.p3(p,.06); B=np.c_[p-o*.85,w.z(p-o*.85)+.06]; C=A-UP*(1.04 if name=='rim' else .75); D=np.c_[p-o*.42,C[:,2]]; rr=lambda i:.35+.3*((i*7)%5)/4; strip(g,A,B,'wallpale',.5); strip(g,A,C,'wallpale',rr if fine else .5); strip(g,C,D,'wallpale',.2)
        if fine: K=np.c_[o*.05,0*o[:,0]]; strip(g,A+K+UP*.07,A+K-UP*.05,'postdark',.5); strip(g,A+K+UP*.07,A-K*2+UP*.07,'postdark',.5)
    # rows of roof windows: long sashes lifted along their outer edge
    cols=[-60,*w.cols,60]; lim=Polygon(uv(np.array(w.poly.buffer(-2.9).exterior.coords)))
    for u in w.rows:
        for a,b_ in zip(cols[:-1],cols[1:]):
            q=LineString([(u-.9,a+.75),(u-.9,b_-.75)]).intersection(lim).intersection(LineString([(u-.9,a+.75),(u-.9,b_-.75)]))
            for q in getattr(q,'geoms',[q]):
                if q.length<2.4: continue
                v0,v1=sorted((q.coords[0][1],q.coords[-1][1])); n=max(1,int(round((v1-v0)/(2.4 if fine else 7.)))); t=np.linspace(v0,v1,n+1); lo=w.p3(w.at(np.full(n+1,u-1.75),t),.10); hi=w.p3(w.at(np.full(n+1,u),t),.52); ft=w.p3(w.at(np.full(n+1,u),t),.03); fl=w.p3(w.at(np.full(n+1,u-1.75),t),.0)
                strip(c,lo,hi,'hotvent',.5,uv=lambda i,k:(k*1.33*1.5,t[i])); strip(g,hi,ft,'blackmetal',.3); strip(g,lo,fl,'cleanwhite',.5); [g.add([lo[e],hi[e],ft[e]],[[0,1,2]],None,I['cleanwhite'],.3) for e in(0,-1)]
                if fine: strip(g,hi+UP*.03,hi-UP*.05,'cleanwhite',.5)
def inside(S,w,fine,seed=4):
    """beds and palms under the glass"""
    import garden as Ga
    g=S.g('b'); q=w.poly.buffer(-1.6); prism(g,np.array(q.simplify(.4).exterior.coords)[:-1],-.3,.06,'paveblock'); r=np.random.default_rng(seed); inn=q.buffer(-1.2); way=unary_union([LineString([w.at(16.,0.),w.at(34.,9.),w.at(50.,-6.),w.at(64.,2.)]).buffer(1.5),inn.exterior.buffer(.9),LineString([w.at(40.,-30.),w.at(42.,30.)]).buffer(1.3)]); bed=inn.difference(way)
    for p in getattr(bed,'geoms',[bed]):
        if p.area>12: deckfill(g,p.simplify(.3),.34,'ground',0.,.3,None); k=np.array(p.simplify(.3).exterior.coords); strip(g,np.c_[k,0*k[:,0]+.40],np.c_[k,0*k[:,0]],'stone',.5)
    Ga.palm_lib(S,seed); sprig_bush(S,fine); B={k:[] for k in('bush','palm0','palm1','palm2','plume0','plume1','fanbush')}; b=bed.bounds; n=0
    while n<(150 if fine else 60):
        p=np.array([r.uniform(b[0],b[2]),r.uniform(b[1],b[3])]); n+=1
        if not bed.buffer(-.5).contains(Point(*p)): continue
        h=w.z(p[None])[0]; k=r.random(); 
        if k<.16: nm,s=f'palm{r.integers(3)}',r.uniform(1.2,min(2.1,h/7.5))
        elif k<.34: nm,s=f'plume{r.integers(2)}',r.uniform(1.1,min(2.2,h/6.5))
        elif k<.46: nm,s='fanbush',r.uniform(.8,1.3)
        else: nm,s='bush',r.uniform(.9,1.9)*(1.5 if r.random()<.25 else 1)
        R_,H_=dict(palm0=(1.75,6.3),palm1=(1.9,7.4),palm2=(1.85,5.4),plume0=(3.75,4.),plume1=(3.15,2.85),fanbush=(2.2,2.2),bush=(1.15,1.7))[nm]; a=np.arange(8)*np.pi/4
        for _ in range(8):   # clear of the glass at the side and overhead
            c=p+np.c_[np.cos(a),np.sin(a)]*R_*s
            if w.poly.buffer(-.9).contains(Point(*p).buffer(R_*s)) and .34+H_*s*1.15<w.z(c).min()-1.: break
            s*=.86
        else: continue
        B[nm].append(T((*p,.34),rz=r.random()*6.28,s=(s,s,s*r.uniform(.9,1.15))))
    for k,v in B.items():
        if v: S.put(k,v)
        else: S.lib.pop(k,None)
    S.lib.pop('splint',None)
def awning(S,w,s0,s1,z,fine,dep=2.6):
    """sloping canopy of green glass over a side door"""
    g=S.g('b'); i,j=int(s0/PW),int(s1/PW); K=np.arange(i,j+1,1 if fine else 3); p,o=w.E[K],w.out[K]; A=np.c_[p-o*.2,0*o[:,0]+z+.5]; B=np.c_[p+o*dep,0*o[:,0]+z]; strip(g,A,B,'greenglass',.5); strip(g,B+UP*.08,B-UP*.10,'cleanwhite',.5)
    for k in range(0,len(K),3 if fine else 2): bar(g,A[k]-UP*.02,B[k]-UP*.02,.07,.12,'cleanwhite'); post(g,A[k]+UP*1.3,B[k]*.8+A[k]*.2,.025,'cleanwhite')
    for k in (i+(j-i)//2-2,i+(j-i)//2): a,b=w.E[k]-w.out[k]*.16,w.E[k+2]-w.out[k+2]*.16; g.add([np.r_[a,.02],np.r_[b,.02],np.r_[b,2.5],np.r_[a,2.5]],[[0,1,2,3]],None,I['smokeglass'],.5); [bar(g,np.r_[q,.02],np.r_[q,2.5],.09,.09,'cleanwhite') for q in(a,b)]
def deck(S,w,fine):
    """look-out on the end of the north-west petal: a white half moon with a slanting belly and a rail of glass"""
    g=S.g('b'); s=np.arange(w.N+1)*w.len/w.N; q=np.linspace(80.1,100.7,21 if fine else 9); m=len(q); t=np.linspace(-1,1,m); b,o=[np.stack([np.interp(q,s,v[:,i]) for i in(0,1)],1) for v in(w.E-w.out*.3,w.out)]; F=b+o*(2.75*(1-t*t)+.30)[:,None]; zf,zt=19.05,20.15; c=lambda p,z:np.c_[p,np.full(len(p),z)]
    strip(g,c(F,zt),c(F,zf),'wallpale',lambda i:.35+.3*((i*5)%4)/3); strip(g,c(F,zt),c(F-o*.3,zt),'wallpale',.5); strip(g,c(F-o*.3,zt),c(F-o*.3,zt-.25),'wallpale',.5); strip(g,c(F-o*.3,zt-.25),c(b,zt-.25),'paveblock',.5)
    strip(g,c(F,zf),c(b,17.55),'wallpale',lambda i:.05+.25*((i*3)%4)/3)
    for p,q in((F[0],b[0]),(F[-1],b[-1])): g.add([np.r_[p,zf],np.r_[p,zt],np.r_[q,zt],np.r_[q,17.55]],[[0,1,2,3]],None,I['wallpale'],.4)
    glassrail(S.g('rail'),np.r_[np.c_[b[:1],[zt]],c(F-o*.12,zt),np.c_[b[-1:],[zt]]],fine,1.25)
Petal.shut=lambda s,m:(s.k=='NW' and (80<m*PW<101 or 32<m*PW<39)) or (s.k=='NE' and 60<m*PW<80) or (s.k=='S' and (93<m*PW<106 or 128<m*PW<135))
def endwall(S,w,fine):
    """glass under the edge over the hall"""
    c=S.g('clearglass'); g=S.g('b'); a=w.A; L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(a,axis=0),axis=1))]; n=int(round(L[-1]/PW/(1 if fine else 3))); t=np.linspace(0,L[-1],n+1); p=np.stack([np.interp(t,L,a[:,i]) for i in(0,1)],1); mid=p/np.linalg.norm(p,axis=1)[:,None]; p=p+mid*.45; top=w.z(p)-.7; lo=np.full(n+1,6.6)
    x=lambda q,z:np.c_[q,z]; strip(c,x(p,lo),x(p,top),'hothouse' if fine else 'hothousefar',.5,uv=lambda i,k:(i*PW*(1 if fine else 3),(top[i]-6.6) if k else 0.)); 
    if fine:
        for i in range(n+1): bar(g,np.r_[p[i],6.6],np.r_[p[i],top[i]],.07,.16,'cleanwhite',np.r_[mid[i],0])
        for z in(8.15,9.7,11.25,12.8): k=np.nonzero(top>z+.1)[0]; [bar(g,np.r_[p[i],z],np.r_[p[i+1],z],.10,.06,'cleanwhite') for i in k[:-1] if top[i+1]>z+.1]
def iris_petal(which='NE'):
    """one of the three glasshouses: a wall of upright panes under a saddle of glass that climbs outwards"""
    def make(fine):
        S=H.Scene(); w=petal(which); walls(S,w,fine); skeleton(S,w,fine); roof(S,w,fine); endwall(S,w,fine); inside(S,w,fine,dict(NE=4,NW=7,S=9)[which])
        if which=='NW': deck(S,w,fine); gate(S,w,33.9,37.4,9.5)
        if which=='NE': awning(S,w,61.4,79.,2.7,fine)
        if which=='S': awning(S,w,94.,105.,2.9,fine); gate(S,w,129.5,133.5,4.2)
        return S
    return make(False),make(True),[]
def gate(S,w,s0,s1,h):
    """tall service door set in the glass"""
    g=S.g('b'); i,j=int(round(s0/PW)),int(round(s1/PW)); a,b=w.E[i]+w.out[i]*.02,w.E[j]+w.out[j]*.02; f=lambda p,z:np.r_[p,z]; g.add([f(a,0),f(b,0),f(b,h),f(a,h)],[[0,1,2,3]],None,I['smokeglass'],.5)
    for q in(a,(a+b)/2,b): bar(g,f(q,0),f(q,h),.12,.12,'satinsteel',f(w.out[i],0))
    for z in(2.6,h): bar(g,f(a,z),f(b,z),.14,.14,'satinsteel')
HALL_Z=6.74
def iris_hall():
    """low round hall between the petals: a pale roof round an open court, slanting skylights below each petal, two glazed entrances and a brick block for the staff at the back"""
    P=[petal(k) for k in('S','NE','NW')]; petals=unary_union([w.poly.buffer(.25) for w in P]); dsk=lambda r,n=24:Point(0,0).buffer(r,n); 
    west=Polygon([(-5,0),(-23.4,-2.),(-21.6,-9.),(-18.2,-15.9),(-5,-10)]); east=Polygon([(5,0),(20.7,-13.9),(21.5,-16.8),(18.5,-15.8),(5,-10)]); north=Polygon([(-5,5),(-6.2,24.),(-15.9,40.1),(-15.9,42),(19.4,44.9),(9.2,28.8),(9.2,24.3),(5,5)]); block=Polygon([(-15.6,58.5),(19.2,58.5),(19.4,44.9),(9.2,28.8),(7.,24.),(-6.,24.),(-15.9,41.)])
    wc=Polygon([(-38.5,-5.2),(-31.,-9.2),(-25.8,-13.),(-22.9,-18.6),(-21.6,-24.5),(-18.2,-15.9),(-21.6,-9.),(-23.4,-2.),(-31.,.2)]); t=np.linspace(0,1,13)[:,None]; A0,A1,AM=np.array([34.6,-14.6]),np.array([22.9,-28.9]),np.array([24.6,-19.0]); cur=A0*(1-t)**2+AM*2*t*(1-t)+A1*t*t
    def make(fine):
        S=H.Scene(); g=S.g('b'); c=S.g('clearglass'); W='wallpale'; seg=24 if fine else 9
        deckfill(g,unary_union([dsk(17.05,seg),west,east,north]).difference(dsk(6.0,seg)).difference(petals),HALL_Z,'concrete',0.,.55,'wallpale')
        a=np.linspace(0,2*np.pi,4*seg+1); R=lambda r,z:np.c_[np.cos(a)*r,np.sin(a)*r,np.full(len(a),z)]
        strip(g,R(6.,HALL_Z),R(6.,HALL_Z+.55),'wallpale',.5); strip(g,R(6.,HALL_Z+.55),R(6.35,HALL_Z+.55),'wallpale',.5); strip(g,R(6.35,HALL_Z+.55),R(6.35,HALL_Z),'wallpale',.5); strip(c,R(6.05,.1),R(6.05,HALL_Z-.5),'hothousefar',.5,uv=lambda i,k:(i*1.08*(1 if fine else 2.),k*6.1)); deckfill(g,dsk(6.05,seg),.12,'lawn',0.,.1,None); deckfill(g,unary_union([dsk(24,seg),west,east]).difference(dsk(6.05,seg)).difference(petals),.05,'paveblock',0.,.3,None)
        for w in P:   # skylights
            th=np.unwrap(np.arctan2(w.A[:,1],w.A[:,0])); t0,t1=(th[0],th[-1]); s=np.sign(t1-t0); t0,t1=t0+s*.16,t1-s*.16; n=8; zt=float(np.clip(w.z(w.A).min()-1.1,7.9,9.0)); r0,r1=17.05,np.linalg.norm(w.A,axis=1).min()-.1; zb=7.45; k=np.linspace(t0,t1,n+1); q=lambda an,r,z:np.array([np.cos(an)*r,np.sin(an)*r,z]); m=4 if fine else 1
            for i in range(n):
                e0,e1=.055,.020
                for j in range(m): x0,x1=[k[i]+(k[i+1]-k[i])*v for v in(j/m,(j+1)/m)]; L0,L1=[np.clip(x,min(k[i],k[i+1])+e0*.5,max(k[i],k[i+1])-e0*.5) for x in(x0,x1)]; U0,U1=[np.clip(x,min(k[i],k[i+1])+e1*.5,max(k[i],k[i+1])-e1*.5) for x in(x0,x1)]; g.add([q(L0,r0,zb),q(L1,r0,zb),q(U1,r1,zt),q(U0,r1,zt)],[[0,1,2,3]],[[(0,0),(1.3,0),(1.3,3.),(0,3.)]],I['smokeglass'],.45+.1*((i+j)%3)/2); fine and j and rod(g,q(L0,r0,zb+.03),q(U0,r1,zt+.03),.022,'satinsteel',3); g.add([q(x0,r0,HALL_Z),q(x1,r0,HALL_Z),q(x1,r0,zb-.12),q(x0,r0,zb-.12)],[[0,1,2,3]],[[(0,0),(1,0),(1,1),(0,1)]],I['aquaglass'],.5); g.add([q(x0,r0-.12,zb-.14),q(x1,r0-.12,zb-.14),q(x1,r0-.12,zb+.06),q(x0,r0-.12,zb+.06)],[[0,1,2,3]],None,I[W],.5); g.add([q(x0,r1,zt),q(x1,r1,zt),q(x1,r1+.5,zt+.05),q(x0,r1+.5,zt+.05)],[[0,1,2,3]],None,I[W],.5)
            for i in range(n+1): e0,e1=.055/2+.004,.020/2+.003; x=k[i]; g.add([q(x-e0,r0,zb+.05),q(x+e0,r0,zb+.05),q(x+e1,r1,zt+.05),q(x-e1,r1,zt+.05)],[[0,1,2,3]],None,I[W],.55)
            for x in(t0,t1): g.add([q(x,r0,HALL_Z),q(x,r0,zb),q(x,r1,zt),q(x,r1,HALL_Z)],[[0,1,2,3]],None,I[W],.45)
        # staff block
        b=np.array(block.exterior.coords)[:-1]; b=b if area(b)>0 else b[::-1]; prism(g,b,-.5,5.45,'brownbrick'); prism(g,np.array(block.buffer(.06,join_style=2).exterior.coords)[:-1],5.45,6.1,'wallpale'); deckfill(g,block.buffer(-.35,join_style=2),6.02,'concrete',0.,.1,None); ny=58.5
        for x,wd,h0,h1,m in((15.6,3.4,0,3.4,'cleanwhite'),(-1.5,3.6,0,3.6,'cleanwhite'),(6.2,4.4,0,3.3,'blackmetal'),(-9.5,1.2,0,2.3,'satinsteel'),(12,1.2,3.6,4.6,'cleanwhite'),(9.2,1.2,3.6,4.6,'cleanwhite'),(2.4,1.2,3.6,4.6,'cleanwhite'),(-5,1.2,3.6,4.6,'cleanwhite'),(-12.6,1.2,3.6,4.6,'cleanwhite')): box(g,(x,ny+.03,(h0+h1)/2),(wd,.10,h1-h0),0,I[m],.5)
        box(g,(6.2,ny+1.3,3.5),(6.,2.6,.16),0,I['postdark'],.5); [rod(g,(x,ny+2.4,0),(x,ny+2.4,3.5),.07,'satinsteel',6 if fine else 4) for x in(3.6,8.8)]
        for p,sz in(((-7,44,6.8),(3.2,2.2,1.5)),((-1.5,47,6.6),(2.0,2.0,1.1)),((8,50,6.7),(1.5,1.5,1.3)),((4,38,6.5),(1.3,2.2,.9))): box(g,p,sz,0,I['tubegrey'],.5)
        # west entrance: a thin white roof over the recess, glass behind it
        deckfill(g,wc.difference(petals),4.62,'wallpale',0.,.80,'wallwhite'); e=np.array(wc.exterior.coords)[:5]; e=smooth(e,1.6 if fine else 5.); strip(g,np.c_[e,0*e[:,0]+4.66],np.c_[e,0*e[:,0]+3.82],'wallpale',.5)
        def shop(l,z1,hd=2.6):
            L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(l,axis=0),axis=1))]; n=max(2,int(round(L[-1]/(1.35 if fine else 4.)))); p=np.stack([np.interp(np.linspace(0,L[-1],n+1),L,l[:,i]) for i in(0,1)],1); f=lambda q,z:np.r_[q,z]
            for i in range(n): g.add([f(p[i],.05),f(p[i+1],.05),f(p[i+1],z1),f(p[i],z1)],[[0,1,2,3]],[[(i,0),(i+1,0),(i+1,z1/1.3),(i,z1/1.3)]],I['aquaglass'],.5)
            for i in range(n+1): bar(g,f(p[i],.05),f(p[i],z1),.08,.12,'cleanwhite')
            for z in(.1,hd,z1-.05): [bar(g,f(p[i],z),f(p[i+1],z),.10,.09,'cleanwhite') for i in range(n)]
        shop(np.array([(-24.8,-1.4),(-22.8,-8.4),(-18.7,-15.9)]),3.9); [post(g,(x,y,0),(x,y,3.9),.20,'cleanwhite',8 if fine else 5) for x,y in((-31.5,-6.6),(-26.2,-10.4),(-22.6,-15.6))]
        face(g,np.array([[(-23.4,-2.,4.6),(-23.4,-2.,HALL_Z)],[(-21.6,-9.,4.6),(-21.6,-9.,HALL_Z)],[(-18.2,-15.9,4.6),(-18.2,-15.9,HALL_Z)]]),'wallpale',np.array([(-1,0,0),(-1,-.5,0)]))
        # east entrance: a fan of seamed metal that climbs towards the hall, its white edge bent up into a flat arch
        u=np.linspace(0,1,len(cur)); ze=4.55+1.15*np.sin(u*np.pi); hub=np.array([np.array([21.3,-14.2])*(1-v)+np.array([19.0,-16.2])*v for v in u]); inn_=np.c_[hub,np.full(len(u),HALL_Z+.25)]; ed=np.c_[cur,ze+.1]; strip(g,ed,inn_,'zincsteel',.5); strip(g,ed+UP*.05,ed-UP*.62,'wallpale',.5); strip(g,ed-UP*.62,inn_*[1,1,0]+UP*4.3,'wallwhite',.4)
        if fine: [bar(g,ed[i]+UP*.06,inn_[i]+UP*.06,.05,.09,'satinsteel') for i in range(0,len(u))]
        shop(np.array([(29.6,-14.9),(23.8,-18.2),(21.6,-23.4)]),4.7); [post(g,(x,y,0),(x,y,4.6),.20,'cleanwhite',8 if fine else 5) for x,y in((31.,-15.6),(23.2,-26.))]
        return S
    return make(False),make(True),[pt('onsil',0,-17.,HALL_Z+1.)]
# edges of the crescent roof as it lies over the ground: x, y and height along the south side from the west corner to the tip, and along the north side
CR_S=[(-54.3,-22.2,10.5),(-44.1,-22.9,11.0),(-33.8,-23.4,11.3),(-23.6,-23.5,11.5),(-13.4,-23.1,11.6),(-3.3,-21.6,11.7),(6.7,-19.9,11.7),(16.6,-17.3,11.7),(26.3,-13.8,11.3),(35.2,-10.3,10.2),(43.4,-5.2,9.0),(48.5,2.7,7.9)]
CR_N=[(-44.4,3.2,11.0),(-35.,3.,11.3),(-25.6,2.9,11.7),(-16.1,3.1,12.0),(-6.7,4.3,12.2),(2.3,6.2,12.2),(11.,9.,11.8),(19.3,12.3,10.8),(27.1,16.5,9.4)]
def crescent_hall():
    """low visitor hall bent like a crescent under two arms of dark seamed metal; they meet in a deep porch on round columns at one end and run down to a raised garden at the other, with a stair of seats between them"""
    def line(P,n): P=np.array(P,float); L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P[:,:2],axis=0),axis=1))]; c=CubicSpline(L,P); return c(np.linspace(0,L[-1],n))
    def make(fine):
        S=H.Scene(); g=S.g('b'); n=73 if fine else 25; A,B=line(CR_S,n),line(CR_N,n); t=np.linspace(0,1,n); up=lambda V,z:np.c_[V[:,:2],np.broadcast_to(z,len(V))]; f3=lambda p,z:np.r_[np.asarray(p,float)[:2],z]
        Q=lambda v,dz=0.:A*(1-v)+B*v+UP*dz; ws,wn=.235,.80; cut=lambda V,a,b:V[(t>=a-1e-6)&(t<=b+1e-6)]
        R='inkmetal'; F='tawnymetal'
        # dark roof: two arms, and the bands that join them over the porch
        bands=[(0,1,0.,ws),(0,1,wn,1.)]+[(a,b,ws,wn) for a,b in((0,.055),(.165,.205),(.345,.40))]
        for a,b,v0,v1 in bands:
            strip(g,cut(Q(v1),a,b),cut(Q(v0),a,b),R,lambda i:.35+.3*((i*3)%4)/3); strip(g,cut(Q(v1,-.9),a,b),cut(Q(v0,-.9),a,b),F,.5)
        km=6 if fine else 2; cl=lambda V:V[np.maximum(np.arange(n),km)]
        for v in(0.,1.): e=Q(v); strip(g,e,e-UP*1.05,R,lambda i:.3+.4*((i*5)%7)/6); strip(g,e-UP*1.05,cl(Q(.13 if v==0 else .87,-1.9)),F,lambda i:.35+.3*((i*3)%5)/4)
        for v0,v1 in((.0,1.),): e0,e1=A[0],B[0]; L=np.linspace(0,1,13)[:,None]; w=e0+(e1-e0)*L; strip(g,w,w-UP*1.05,R,lambda i:.3+.4*((i*5)%7)/6); q=Q(.13,-1.9)[km]*(1-L)+Q(.87,-1.9)[km]*L; strip(g,w-UP*1.05,q,F,.5)
        for v,w in((ws,-.9),(wn,-.9)): e=cut(Q(v),.055,1.); strip(g,e,e+UP*w,R,.35)
        for a in(.055,.165,.205,.345): k=int(round(a*(n-1))); e=np.array([Q(v)[k] for v in(ws,.4,.6,wn)]); strip(g,e,e-UP*.9,R,.4)
        if fine:
            for k in range(0,n,1):   # standing seams
                for v0,v1 in((0.,ws),(wn,1.)): bar(g,Q(v0,.03)[k],Q(v1,.03)[k],.045,.06,R)
        # light wells of timber lattice: an upside-down pyramid of slats hangs under the second opening
        q=[Q(v)[int(round(a*(n-1)))] for a,v in((.205,ws+.02),(.345,ws+.02),(.345,wn-.02),(.205,wn-.02))]; m=np.mean(q,0); lo=[m+(p-m)*[.34,.34,0]+UP*(-6.6) for p in q]; hi=[p-UP*.5 for p in q]
        for i in range(4):
            a,b,c,d=hi[i],hi[(i+1)%4],lo[(i+1)%4],lo[i]; k=15 if fine else 5
            for s in np.linspace(0,1,k): bar(g,a+(b-a)*s,d+(c-d)*s,.10,.16,'timber')
            for s in(.0,.33,.66,1.) if fine else (0.,1.): bar(g,a+(d-a)*s,b+(c-b)*s,.14,.20,'timber')
            bar(g,f3(lo[i],.2),lo[i],.34,.34,'timber')
        q=[Q(v,-.3)[int(round(a*(n-1)))] for a,v in((.055,ws),(.165,ws),(.165,wn),(.055,wn))]
        for s in np.linspace(.04,.96,13 if fine else 5): bar(g,q[0]+(q[1]-q[0])*s,q[3]+(q[2]-q[3])*s,.08,.22,'postdark')
        for s in(.33,.66): bar(g,q[0]+(q[3]-q[0])*s,q[1]+(q[2]-q[1])*s,.12,.26,'postdark')
        # round columns
        for a,v in((.05,.16),(.065,.865),(.13,.16),(.19,.16),(.19,.80),(.27,.15),(.35,.15),(.43,.14),(.14,.865)): p=Q(v)[int(round(a*(n-1)))]; z0=5.0 if v<.2 and a>.2 else 4.6 if v>.85 else .1; posts(g,[p],z0,p[2]-1.7,.40,12 if fine else 6,'tubegrey')
        # ground floor: south front of glass under a long pale parapet, upper floor of glass set back behind the terrace
        def glass(P,z0,z1,step=1.5,mid=(2.4,),mat='aquaglass'):
            P=np.asarray(P,float)[:,:2]; L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]; k=max(1,int(round(L[-1]/(step if fine else step*3)))); s=np.linspace(0,L[-1],k+1); X=np.stack([np.interp(s,L,P[:,i]) for i in(0,1)],1); z1=np.broadcast_to(z1,len(P)); Z=np.interp(s,L,z1)
            strip(g,np.c_[X,np.full(k+1,z0)],np.c_[X,Z],mat,.5,uv=lambda i,j:(i*(1. if fine else 3.),j*(Z[min(i,k)]-z0)/1.5))
            if fine: [bar(g,f3(X[i],z0),f3(X[i],Z[i]),.07,.12,'postdark') for i in range(k+1)]; [bar(g,f3(X[i],z0+h),f3(X[i+1],z0+h),.06,.08,'postdark') for h in(.06,*mid) for i in range(k)]
        G=cut(Q(.20),.20,.90); Pz=cut(Q(.085),.20,.93); glass(G,.1,4.9); strip(g,up(Pz,5.0),up(cut(Q(.30),.20,.93),5.0),'fairface',.5); lowz=np.minimum(7.0,Pz[:,2]-1.05); strip(g,up(Pz,lowz),up(Pz,4.9),'fairface',lambda i:.35+.3*((i*3)%5)/4); In=cut(Q(.097),.20,.93); strip(g,up(Pz,lowz),up(In,lowz),'fairface',.6); strip(g,up(In,lowz),up(In,5.9),'fairface',.5); strip(g,up(In,5.95),up(cut(Q(.34),.20,.93),5.95),'lakedeck',.5)
        glass(cut(Q(.34),.40,.80),5.95,cut(Q(.34),.40,.80)[:,2]-1.0,1.7,(2.6,)); glass([Q(.34)[int(.40*(n-1))],Q(.72)[int(.40*(n-1))]],.1,10.4,1.6,(2.5,5.2,7.6)); glass(cut(Q(.90),.40,.92),.1,cut(Q(.90),.40,.92)[:,2]-1.1,1.6,(2.5,5.,7.4))
        for k0,k1,v in((.40,.92,.895),): W_=cut(Q(v),k0,k1); strip(g,up(W_,5.2),up(W_,4.3),'fairface',.5)
        # timber terrace in front of the glass with a dark rail
        D0,D1=cut(Q(.20),.22,.86),cut(Q(-.02),.22,.86); strip(g,up(D0,.32),up(D1,.32),'umberboard',.5); strip(g,up(D1,.32),up(D1,-.4),'umberboard',.5); k=len(D1); st=2 if fine else 3
        for i in range(0,k-1,st): a,b=D1[i],D1[min(k-1,i+st)]; bar(g,f3(a,.3),f3(a,1.45),.07,.07,'umberboard'); [bar(g,f3(a,z),f3(b,z),.05,.09,'umberboard') for z in((.62,.90,1.18,1.45) if fine else (.9,1.45))]
        # west end: low pale wall, and a pale block with a glass corner beside the porch
        w=lambda a,v:Q(v)[int(round(a*(n-1)))][:2]; q=np.array([w(.05,.20),w(.20,.20),w(.20,.42),w(.05,.42)]); q=q if area(q)>0 else q[::-1]; prism(g,q,-.4,6.9,'fairface'); q2=np.array([w(.05,.42),w(.16,.42),w(.16,.90),w(.05,.90)]); q2=q2 if area(q2)>0 else q2[::-1]; prism(g,q2,-.4,4.7,'fairface')
        o=np.array([.0,-.06]); a,b=w(.05,.20)+o,w(.20,.20)+o; glass([a,b],4.6,6.8,2.6,(),'greenglass'); glass([a,b],1.3,4.5,2.6,(2.2,)); d=(w(.05,.42)-w(.05,.20)); d/=np.linalg.norm(d); wn_=np.array([-d[1],d[0]]); wn_=wn_ if wn_[0]<0 else -wn_
        W=frame((*w(.05,.20),0),(*d,0),(*-wn_,0),(0,0,1)); L_=np.linalg.norm(w(.05,.42)-w(.05,.20)); M_=np.linalg.norm(w(.05,.90)-w(.05,.42))
        for x0,x1,z0_,z1_,fr in((.5,L_-.25,.15,2.75,'wineframe'),(L_+.5,L_+M_*.58,1.0,2.65,'postdark')):   # ground floor windows under the wall, those of the higher part in a red frame
            k=max(2,int(round((x1-x0)/1.35))) if fine else 2; box(g,((x0+x1)/2,-.05,(z0_+z1_)/2),(x1-x0,.10,z1_-z0_),0,I['aquaglass'],.35,T=W)
            for z in(z0_,z1_): box(g,((x0+x1)/2,-.09,z),(x1-x0+.16,.18,.14),0,I[fr],.5,T=W)
            for x in np.linspace(x0,x1,k+1): box(g,(x,-.09,(z0_+z1_)/2),(.10,.17,z1_-z0_),0,I[fr if x in(x0,x1) else 'postdark'],.5,T=W)
        # name on the edge of the roof over the porch; five slit windows and the word for the visitors' hall on the block below
        e0,e1=Q(1.)[int(round(.165*(n-1)))],Q(1.)[int(round(.055*(n-1)))]; d=e1-e0; L_=np.linalg.norm(d[:2]); d=np.append(d[:2]/L_,0); W=frame((*e0[:2],0),d,(d[1],-d[0],0) if d[0]<0 else (-d[1],d[0],0),(0,0,1)); zr=lambda x:e0[2]+(e1[2]-e0[2])*x/L_; s=L_/7.6
        words(g,W,'국립세종수목원' if fine else '',lambda i:(s*(i+.9),zr(s*(i+.9))+.78,0),s*.86,-.10,'edgewhite',.13); bar(g,f3(e0+d*.2-np.array([0,0,0]),zr(.2)-.28)+W[:3,1]*-.12,f3(e1,zr(L_)-.28)+W[:3,1]*-.12,.14,.56,'blackmetal')
        for i in range(8 if fine else 0): x=s*(i+.4); bar(g,(e0+d*x)*[1,1,0]+UP*(zr(x)-.05)+W[:3,1]*-.02,(e0+d*x)*[1,1,0]+UP*(zr(x)+.5)+W[:3,1]*-.02,.05,.05,'steel')
        b0,b1=w(.16,.90),w(.05,.90); d=b1-b0; L_=np.linalg.norm(d); d/=L_; no=np.array([d[1],-d[0]]); no=no if no[1]>0 else -no; W=frame((*b0,0),(*d,0),(*-no,0),(0,0,1))
        for v in(.15,.29,.43,.63,.78): box(g,(v*L_,-.03,2.05),(.62,.14,2.15),0,I['postdark'],.5,T=W); box(g,(v*L_,-.08,2.05),(.48,.14,2.0),0,I['aquaglass'],.4,T=W)
        fine and words(g,W,'방문자센터',lambda i:(L_*(.13+.058*i),5.02,0),.46,-.02,'satinsteel',.14)
        # roof garden between the arms, the plant room on it, the stair of seats and the raised garden at the end
        Ga_=[cut(Q(v,-1.0),.40,.67) for v in(ws,wn)]; strip(g,Ga_[1],Ga_[0],'ground',.5); c=Q(.52)[int(.475*(n-1))]; d=Q(.52)[int(.53*(n-1))]-Q(.52)[int(.42*(n-1))]; an=np.arctan2(d[1],d[0]); TT=T((c[0],c[1],0),rz=an); box(g,(0,0,12.3),(9.6,6.4,4.0),0,I['fairface'],.5,T=TT); box(g,(0,0,14.35),(9.9,6.7,.18),0,I['fairface'],.5,T=TT)
        for x,y,a,b,h in((-2.6,.6,3.,3.2,1.5),(1.,.6,2.6,3.2,1.5),(3.7,-.4,1.3,2.4,1.1)): box(g,(x,y,14.4+h/2),(a,b,h),0,I['tubegrey'],.5,T=TT); fine and [box(g,(x,y,14.5+z),(a+.06,b+.06,.07),0,I['seamgrey'],.5,T=TT) for z in(.35,.7,1.05)]
        ns=16 if fine else 6; K=np.linspace(.67,.90,ns+1); P2=lambda a,v:np.array([np.interp(a,t,Q(v)[:,i]) for i in range(3)]); z=np.linspace(10.6,6.95,ns+1)
        for i in range(ns):
            a=[f3(P2(K[i],v),z[i]) for v in(ws+.03,wn-.02)]; b=[f3(P2(K[i+1],v),z[i]) for v in(ws+.03,wn-.02)]; g.add([a[0],b[0],b[1],a[1]],[[0,1,2,3]],None,I['fairface'],.35+.3*(i%2)); g.add([b[0],f3(b[0],z[i+1]),f3(b[1],z[i+1]),b[1]],[[0,1,2,3]],None,I['fairface'],.25)
        for v in(ws+.015,wn-.01): e=np.array([P2(k,v) for k in K]); strip(g,np.c_[e[:,:2],z+.95],np.c_[e[:,:2],z-3.],'fairface',.5); e2=np.array([P2(k,v+(.018 if v<.5 else -.018)) for k in K]); strip(g,np.c_[e[:,:2],z+.95],np.c_[e2[:,:2],z+.95],'fairface',.6); strip(g,np.c_[e2[:,:2],z+.95],np.c_[e2[:,:2],z-.4],'fairface',.5)
        ed=np.array([Q(.20)[int(.89*(n-1))][:2],Q(.07)[int(.90*(n-1))][:2],A[-1][:2]+[.3,-.1],(54.3,6.1),(40.6,24.7),B[-1][:2]+[1.,1.5],B[int(.90*(n-1))][:2],B[int(.80*(n-1))][:2]]); pl=Polygon(ed).buffer(0); deckfill(g,pl,6.95,'fairface',0.,.3,None); e=ed if area(ed)>0 else ed[::-1]
        for i in range(len(e)): a,b=e[i],e[(i+1)%len(e)]; L=np.linalg.norm(b-a); g.add([f3(a,-.5),f3(b,-.5),f3(b,6.95),f3(a,6.95)],[[0,1,2,3]],[[(0,-.5),(L,-.5),(L,6.95),(0,6.95)]],I['fairface'],.5)
        rim=np.array([A[-1][:2]+[.3,-.1],(54.3,6.1),(40.6,24.7)])
        for a,b in zip(rim[:-1],rim[1:]): bar(g,f3(a,7.35),f3(b,7.35),.35,.9,'fairface')
        return S
    return make(False),make(True),[pt('bangmun',-30.,-23.,9.)]
def sprig_bush(S,fine,name='bush',mat='leaf2',seed=4):
    """loose ball of leafy twigs, about two metres across"""
    r=np.random.default_rng(seed); m=M(); n=70 if fine else 26
    for i in range(n):
        a,z=i*2.4,1-2*(i+.5)/n; d=np.array([np.cos(a)*np.sqrt(1-z*z),np.sin(a)*np.sqrt(1-z*z),z]); c=d*[.95,.95,.8]*r.uniform(.72,1.05)+UP*.75; x=np.cross(d,UP+.01); x/=np.linalg.norm(x); y=np.cross(d,x); k=.42 if fine else .7; m.add([c-x*k-y*k,c+x*k-y*k,c+x*k+y*k,c-x*k+y*k],[[0,1,2,3]],[[(0,0),(1,0),(1,1),(0,1)]],I[mat],r.random())
    S.lib[name]=('m',m)
def palace_garden(half=(12.5,13.),axis=2.65,lift=3.2,isle=(.4,1.3),clumps=(),wall=None):
    """square pond of a palace garden with a round island, sandy walks, a low rail on the pond's edge, and a bank of planted stone steps that climbs to the terrace of the hall. x runs from the hall across the pond, z=0 the walk"""
    def make(fine):
        S=H.Scene(); g=S.g('b'); hx,hy=half; r=np.random.default_rng(11); pond=rect(-hx,-hy,hx,hy); walk=Polygon([(-21.3,-19.5),(18.,-18.),(18.,-6.),(24.,-5.),(24.,11.),(18.,12.),(18.,17.5),(8.,19.),(-12.,20.5),(-21.3,20.5)])
        deckfill(g,walk.difference(pond),0.,'peachsand',0.,.5,'granite'); deckfill(S.g('pond'),pond.buffer(-.02),-.36,'olivewater',0.,.1,None); rimz=.10
        for a,b in (((-hx,-hy),(hx,-hy)),((hx,-hy),(hx,hy)),((hx,hy),(-hx,hy)),((-hx,hy),(-hx,-hy))):
            a,b=np.array(a),np.array(b); d=(b-a)/np.linalg.norm(b-a); o=np.array([d[1],-d[0]]); L=np.linalg.norm(b-a); g.add([(*a,-1.2),(*b,-1.2),(*b,rimz),(*a,rimz)],[[3,2,1,0]],[[(0,0),(L,0),(L,1.3),(0,1.3)][::-1]],I['granite'],.5); n=int(round(L/(1.4 if fine else 6)))
            for i in range(n): p,q=a+d*L*i/n+o*.2,a+d*L*(i+1)/n+o*.2; g.add([(*(p-o*.22),rimz),(*(q-o*.22),rimz),(*(q+o*.22),rimz),(*(p+o*.22),rimz)],[[0,1,2,3]],None,I['granite'],r.random()); g.add([(*(p+o*.22),rimz),(*(q+o*.22),rimz),(*(q+o*.22),-.02),(*(p+o*.22),-.02)],[[0,1,2,3]],None,I['granite'],.5)
            m=int(round(L/4.3))   # rail in lengths with a gap between them, a small lantern on the post at either end
            for i in range(m):
                p,q=a+d*(L*i/m+.55)+o*.34,a+d*(L*(i+1)/m-.55)+o*.34
                if o[0]>.5 and abs((p+q)[1]/2-axis)<6.5: continue
                for e in(p,q): bar(g,np.r_[e,0],np.r_[e,.70],.09,.09,'umberboard'); box(g,(*e,.79),(.13,.13,.15),0,I['umberboard']); box(g,(*e,.89),(.19,.19,.04),0,I['umberboard'])
                for k in (.5,) if fine else (): e=p+(q-p)*k; bar(g,np.r_[e,0],np.r_[e,.62],.06,.06,'umberboard')
                for z in(.34,.60): bar(g,np.r_[p,z],np.r_[q,z],.05,.06,'umberboard')
        k=44 if fine else 26; m=M(); lathe(m,[(3.5,-1.2),(3.5,.02),(3.18,.02),(3.18,-.10)],k,I['granite']); g.merge(m,T((*isle,0))); m=M(); lathe(m,[(3.18,-.08),(2.7,.24),(1.7,.66),(.8,.84),(.01,.88)],k,I['lawn']); g.merge(m,T((*isle,0)))
        m=M()   # grass left long on the island
        for _ in range(34 if fine else 9): a=r.random()*6.28; d=np.array([np.cos(a),np.sin(a),0]); o=np.array([-d[1],d[0],0])*(.012 if fine else .03); b=d*.16*r.random(); h=r.uniform(.5,1.); c=b+d*h*.16+UP*h*.6; e=b+d*h*r.uniform(.3,.6)+UP*h*.9; m.add(np.array([b-o,b+o,c+o,c-o,e]),[[0,1,2,3],[3,2,4]],[[(0,0),(0,1),(.6,1),(.6,0)],[(.6,0),(.6,1),(1.,.5)]],I['culm'],float(r.uniform(.3,1.)))
        S.lib['islegrass']=('m',m); Q=[(np.sqrt(r.random())*2.95,r.random()*6.28) for _ in range(230 if fine else 120)]; S.put('islegrass',[T((isle[0]+d*np.cos(a),isle[1]+d*np.sin(a),np.interp(d,[0,.8,1.7,2.7,3.2],[.86,.82,.64,.22,-.1])),rz=a*7,s=float(r.uniform(.26,.46))) for d,a in Q])
        # planted steps: four walls of dressed stone, shrubs on each bed, a stair up the middle
        xs=[-21.3,-23.5,-25.8,-28.1,-30.2]; zs=[.55,1.45,2.3,lift]; Y0,Y1=axis-20.,axis+18.
        for i in range(4):
            x=xs[i]; z=zs[i]; low=zs[i-1] if i else 0.; x1=xs[i+1]
            for y0,y1 in((Y0,axis-1.9),(axis+1.9,Y1)):
                H.ashlar(g,np.eye(4),x-.45,x,y0,y1,low-.6,z,'granite','slab'); g.add([(x1,y0,z-.08),(x-.45,y0,z-.08),(x-.45,y1,z-.08),(x1,y1,z-.08)],[[0,1,2,3]],None,I['lawn' if i<2 else 'soil'],.5)
        for y in(Y0,Y1): g.add([(xs[0],y,-.6),(xs[4],y,-.6),(xs[4],y,lift),(xs[3],y,zs[3]),(xs[3],y,zs[2]),(xs[2],y,zs[2]),(xs[2],y,zs[1]),(xs[1],y,zs[1]),(xs[1],y,zs[0]),(xs[0],y,zs[0])],[[0,1,2,3],[0,3,4,5],[0,5,6,7],[0,7,8,9]],None,I['ashlar'],.5)
        n=19; rise=(xs[4]-xs[0])/n
        for i in range(n): z=lift*(i+1)/n; x=xs[0]+rise*i; box(g,(x+rise/2-.02,axis,z/2-.3),(abs(rise)+.04,3.4,z+.6),0,I['granite'],.3+.4*(i%3)/2)
        for s in(-1,1): strip(g,[(xs[0]+.1,axis+s*1.9,.3),(xs[4],axis+s*1.9,lift+.35)],[(xs[0]+.1,axis+s*1.9,-.5),(xs[4],axis+s*1.9,-.5)],'ashlar',.5); strip(g,[(xs[0]+.1,axis+s*1.68,.3),(xs[4],axis+s*1.68,lift+.35)],[(xs[0]+.1,axis+s*1.9,.3),(xs[4],axis+s*1.9,lift+.35)],'granite',.5); strip(g,[(xs[0]+.1,axis+s*1.68,.3),(xs[4],axis+s*1.68,lift+.35)],[(xs[0]+.1,axis+s*1.68,-.5),(xs[4],axis+s*1.68,-.5)],'ashlar',.5)
        # shrubs: azaleas beside the gate, loose bushes of young leaves further out, clipped ones on the upper steps
        Bs=dict(azalea=[],young=[],green=[])
        for nm,x,y,k,h in clumps: Bs[nm].append(T((x,y,zs[int(np.searchsorted(-np.array(xs),-x))-1]-.1),rz=x*9+y,s=(k,k,h)))
        for i,(x0,x1) in enumerate(zip(xs[:-1],xs[1:])):
            for y in np.arange(Y0+1.,Y1-.6,1.25 if i<2 else 1.9):
                q=abs(y-axis)
                if q<(3.1 if i<2 else 2.8) or i==0 and r.random()<.35 or any(np.hypot((x0+x1)/2-c[1],y-c[2])<1.3*c[3]+.5 for c in clumps): continue
                nm='azalea' if i<2 and q<8.5 and r.random()<.75 else 'young' if r.random()<(.75 if i<3 else .35) else 'green'; k=r.uniform(.42,.62) if nm=='azalea' else r.uniform(.55,.85); Bs[nm].append(T(((x0+x1)/2-.25+r.uniform(-.35,.35),y+r.uniform(-.4,.4),zs[i]-.1),rz=r.random()*6.28,s=(k,k*r.uniform(1,1.25),k*r.uniform(.9,1.25))))
        leafy_bush(S,fine,'azalea',(('pinkbloom',.84),('sprig',.16)),4,1.); leafy_bush(S,fine,'young',(('sprig',.7),('goldsprig',.3)),9,1.45,True); leafy_bush(S,fine,'green',(('azaleasprig',.6),('sprig',.4)),6,1.)
        for k,v in Bs.items(): S.put(k,v)
        for s in(-1,1):   # bamboo rail along the lowest bed
            a,b=axis+s*5.6,(Y1-.4 if s>0 else Y0+.4); q=np.linspace(a,b,max(2,int(abs(b-a)/1.9)+1)); [rod(g,(xs[0]+.25,y,0),(xs[0]+.25,y,.98),.05,'bamboopole',6 if fine else 3) for y in q]; [rod(g,(xs[0]+.25+dx,a-s*.25,z),(xs[0]+.25+dx,b,z+.03),.04,'bamboopole',6 if fine else 3) for z,dx in((.42,.05),(.80,-.05))]
            fine and [box(g,(xs[0]+.25,y,z),(.14,.13,.09),0,I['umberboard']) for y in q for z in(.43,.81)]
        for s in(-1,1): wicket(g,frame((-20.3,axis+s*4.1,.05),(0,1,0),(-1,0,0),(0,0,1)),fine)
        m=M(); lathe(m,[(.30,0),(.30,.12),(.15,.18),(.12,.62),(.26,.70),(.26,.76)],6,I['granite'],smooth=False); lathe(m,[(.17,.76),(.17,1.0),(.36,1.03),(.30,1.13),(.10,1.26),(.07,1.36),(.01,1.42)],6,I['granite'],smooth=False); g.merge(m,T((-9.8,15.2,0),s=.85))
        if wall:   # low garden wall of grey brick under tiles, beyond the pond
            x,y0,y1=wall; box(g,(x,(y0+y1)/2,.16),(.52,y1-y0,.32),0,I['granite']); g.add([(x-.2,y1,.3),(x-.2,y0,.3),(x-.2,y0,1.15),(x-.2,y1,1.15)],[[0,1,2,3]],[[(0,0),(y1-y0,0),(y1-y0,.85),(0,.85)]],I['ashbrick'],.7); g.add([(x+.2,y0,.3),(x+.2,y1,.3),(x+.2,y1,1.15),(x+.2,y0,1.15)],[[0,1,2,3]],[[(0,0),(y1-y0,0),(y1-y0,.85),(0,.85)]],I['ashbrick'],.7); box(g,(x,(y0+y1)/2,1.19),(.5,y1-y0,.08),0,I['plaster'])
            for s in(-1,1): strip(g,[(x+s*.46,y0,1.24),(x+s*.46,y1,1.24)],[(x,y0,1.50),(x,y1,1.50)],'tile',.5,flip=s<0); [rod(g,(x+s*.48,y,1.27),(x,y,1.53),.062,'tile',5 if fine else 3) for y in np.arange(y0+.15,y1,.30 if fine else .6)]
            rod(g,(x,y0,1.55),(x,y1,1.55),.10,'tile',6); rod(g,(x,y0,1.64),(x,y1,1.64),.07,'tile',6)
        # terrace of the hall
        deckfill(g,rect(-52.5,axis-16.5,xs[4]+.01,axis+15.),lift,'peachsand',0.,1.2,'granite'); q=np.array([(-52.5,axis-16.5),(xs[4],axis-16.5),(xs[4],axis+15.),(-52.5,axis+15.)]); [g.add([(*a,-.6),(*b,-.6),(*b,lift),(*a,lift)],[[0,1,2,3]],[[(0,0),(np.linalg.norm(b-a),0),(np.linalg.norm(b-a),lift+.6),(0,lift+.6)]],I['ashlar'],.5) for a,b in zip(q,np.roll(q,-1,0)) if not(a[0]>-31 and b[0]>-31)]
        # roofed bench of timber beside the pond, its ends and back filled with a lattice
        for x in(14.3,15.9):
            for y in np.linspace(-11.,-5.,4): bar(g,(x,y,0),(x,y,2.5),.15,.15,'honeypine')
            for z in(.10,2.18,2.5): bar(g,(x,-11.1,z),(x,-4.9,z),.10,.13,'honeypine')
        for y in np.linspace(-11.2,-4.8,23 if fine else 7): bar(g,(13.9,y,2.62),(16.3,y,2.62),.09,.06,'honeypine')
        box(g,(15.3,-8.,.46),(.8,5.8,.07),0,I['honeypine']); [bar(g,(15.75,-10.9,z),(15.75,-5.1,z),.05,.07,'honeypine') for z in(.72,.98)]; fine and [bar(g,(15.75,y,.5),(15.75,y,.98),.04,.05,'honeypine') for y in np.linspace(-10.9,-5.1,22)]
        for a,b in(((14.3,-5.9),(14.3,-5.1)),((14.3,-10.9),(14.3,-10.1)),((15.9,-5.9),(15.9,-5.1)),((15.9,-10.9),(15.9,-10.1)),((14.4,-5.),(15.8,-5.)),((14.4,-11.),(15.8,-11.))):
            a,b=np.array(a),np.array(b); f3=lambda s,z:np.r_[a+(b-a)*s,z]
            for u,v in(((0,.95),(1,.95)),((0,1.35),(.62,1.35)),((.38,1.75),(1,1.75)),((.62,.95),(.62,1.75)),((.38,1.35),(.38,2.18)),((.0,1.95),(.38,1.95)),((.62,1.15),(1,1.15)),((1.,.95),(1.,2.18)),((0.,.95),(0.,2.18))) if fine else (((0,.95),(1,.95)),((.5,.95),(.5,2.18))): bar(g,f3(*u),f3(*v),.04,.05,'honeypine')
        return S
    return make(False),make(True),[]

def wicket(g,W,fine):
    """side door of a palace garden under an arched roof of cleft boards. Frame: x along the wall, y into it, z from the sill"""
    f=lambda u:1.98+.86*(1-np.abs(u)**1.55); w=1.18; n=7 if fine else 3; U=np.linspace(0,1,n+1); R=np.random.default_rng(3)
    for s in(-1,1):
        for i in range(n):   # boards laid from the eaves up, every one over the edge of the one below
            u0,u1=U[i],min(1.06,U[i+1]+.05); a=np.array([s*u0*w,f(u0)+.05]); b=np.array([s*u1*w,f(u1)+.05 if u1<=1 else f(1.)-.01]); d=(b-a)/np.linalg.norm(b-a); o=np.array([-d[1],d[0]])*s; o=o if o[1]>0 else -o; e=.03+.02*R.random(); j=R.uniform(-.03,.03,2)
            P=[a+o*.02,b+o*e,b+o*(e+.045),a+o*.06]; y0,y1=-.66+j[0],.66+j[1]; V=np.array([(p[0],y,p[1]) for y in(y0,y1) for p in P]); V=V@W[:3,:3].T+W[:3,3]; F=[[3,2,6,7],[0,1,2,3],[7,6,5,4],[1,5,6,2],[4,5,1,0]]; F=F if s>0 else [k[::-1] for k in F]; L=np.linalg.norm(b-a); g.add(V,F,[[(0,0),(0,L),(1.3,L),(1.3,0)],*[[(0,0),(L,0),(L,.05),(0,.05)]]*2,[(0,0),(1.3,0),(1.3,.05),(0,.05)],[(0,0),(1.3,0),(1.3,L),(0,L)]],I['barnboard' if 'barnboard' in I else 'decking'],.25+.75*R.random())
    u=np.linspace(-1,1,17 if fine else 7)
    for y in(-.52,.52): extrude(g,np.r_[np.c_[u*w*.99,f(u)+.04],np.c_[u*w*(.93),f(u)-.20-.10*np.abs(u)][::-1]],.09,I['honeypine'],T=W@frame((0,y,0),(1,0,0),(0,-1,0),(0,0,1)))
    for x in(-.84,.84): box(g,(x,0,1.02),(.20,.24,2.04),0,I['honeypine'],T=W)
    box(g,(0,0,2.02),(1.95,.20,.16),0,I['honeypine'],T=W); box(g,(0,0,.06),(1.6,.24,.12),0,I['honeypine'],T=W)
    u=np.linspace(-.72,.72,9); extrude(g,np.r_[np.c_[u*w,f(u)-.10],[(.85,2.08),(-.85,2.08)]],.05,I['timber'],T=W@frame((0,0,0),(1,0,0),(0,-1,0),(0,0,1)))
    for s in(-1,1): leaf(g,W,s*.38,.70,.14,1.94,fine)
def leaf(g,W,x,w,z0,z1,fine,hole=False,t=.07):
    """door leaf: a solid foot, upright slats held by three cross bars, and a carved panel on top, with a round hole if asked"""
    h=z1-z0; zs=[z0,z0+.17*h,z0+.79*h,z1]; [box(g,(x+s*(w/2-.045),0,(z0+z1)/2),(.09,t,h),0,I['honeypine'],T=W) for s in(-1,1)]; [box(g,(x,0,z),(w-.02,t,.09),0,I['honeypine'],T=W) for z in(z0+.045,zs[1],zs[2],z1-.045)]
    box(g,(x,0,(zs[0]+zs[1])/2),(w-.1,t*.45,zs[1]-zs[0]),0,I['honeypine'],T=W)
    n=max(3,int(round((w-.18)/.085))) if fine else 3
    for i in range(n): box(g,(x-w/2+.09+(w-.18)*(i+.5)/n,0,(zs[1]+zs[2])/2),(.034 if fine else .07,t*.6,zs[2]-zs[1]),0,I['honeypine'],T=W)
    for k in(.27,.5,.73): box(g,(x,0,zs[1]+(zs[2]-zs[1])*k),(w-.1,t*.7,.035),0,I['honeypine'],T=W)
    zc=(zs[2]+z1)/2; rr=min(.15,(z1-zs[2])*.30)
    if not hole or not fine: box(g,(x,0,zc),(w-.1,t*.45,z1-zs[2]),0,I['timber' if not hole else 'honeypine'],T=W); return
    a=np.linspace(0,2*np.pi,25); hw,hh=w/2-.05,(z1-zs[2])/2
    for s in(-1,1):   # board round the hole
        o=np.c_[np.cos(a),np.sin(a)]; k=1/np.maximum(np.abs(o[:,0])/hw,np.abs(o[:,1])/hh); A=np.c_[x+o[:,0]*rr,np.full(25,s*t*.22),zc+o[:,1]*rr]; B=np.c_[x+o[:,0]*k,np.full(25,s*t*.22),zc+o[:,1]*k]; tr=lambda V:V@W[:3,:3].T+W[:3,3]; strip(g,tr(A),tr(B),'honeypine',.5,flip=s>0)
    ring=[(x+np.cos(b)*rr,0,zc+np.sin(b)*rr) for b in a]
    for p,q in zip(ring[:-1],ring[1:]): rod(g,np.asarray(p)@W[:3,:3].T+W[:3,3],np.asarray(q)@W[:3,:3].T+W[:3,3],.022,'honeypine',5)
def stone_wall(paths,h=1.7,t=.42):
    """yard wall of fieldstones under a ridge of tiles, along paths (x, y); from afar plain faces of the same stone"""
    import works; F=H.Scene(); g=F.g('b')
    for p in paths:
        for a,b in zip(p[:-1],p[1:]):
            a,b=np.array([*a,0.]),np.array([*b,0.]); d=(b-a)/np.linalg.norm(b-a); a,b=a-d*t/2,b+d*t/2; n=np.array([d[1],-d[0],0]); L=np.linalg.norm(b-a)
            for s in(-1,1): A,B=(a,b) if s>0 else (b,a); o=n*s*t/2; g.add([A+o-UP*.5,B+o-UP*.5,B+o+UP*h,A+o+UP*h],[[0,1,2,3]],[[(0,-.5),(L,-.5),(L,h),(0,h)]],I['fieldstone'],.5); o2=n*s*t*.9; g.add([A+o2+UP*h,B+o2+UP*h,B+UP*(h+.24),A+UP*(h+.24)],[[0,1,2,3]],None,I['ridgetile'],.5)
            for e in(a,b): g.add([e-n*t/2-UP*.5,e+n*t/2-UP*.5,e+n*t/2+UP*h,e-n*t/2+UP*h],[[0,1,2,3],[3,2,1,0]],None,I['fieldstone'],.5)
            bar(g,a+UP*(h+.27),b+UP*(h+.27),.18,.16,'ridgetile')
    return F,works.mudwall([[list(v) for v in p] for p in paths],h,t,'tile')[0],[]
def honey(S):
    """new timber of a garden built lately: still the colour of honey"""
    for m in [*S.m.values(),*[v[1] for v in S.lib.values() if v[0]=='m']]: m.mat=[I['honeypine'] if a==I['pine'] else a for a in m.mat]
    return S
def palace_gate():
    """gate of one bay on a single row of two posts, as at the water garden of Changdeokgung: a heavy hipped roof on rows of brackets, a carved lattice under the beams, two fixed slatted leaves with a round hole beside the way through. x along the gate"""
    def make(fine):
        h=H.Hall(w=4.1,d=.5,nx=1,ny=1,roof='woo',col=3.9,over=2.28,orn=0,crest='yongdu',paint='plain',pitch=.60,podium=False,base=.1,lift=.78,front='O',back='O',side='O')
        if fine:
            S=H.Scene(); t=H.tier(h,.1); H.tiles(S,t); H.eaves(S,t); H.ridges(S,t); S.tiers=[t]; H.libs(S)
            for n in('rafter','buyeon','ik'):
                if n in S.inst: S.inst[n+'_p']=S.inst.pop(n); S.lib[n+'_p']=('m',H.plain(S.lib.pop(n)[1]))
            keep={I[x] for x in('tile','tilec','ridgetile','pine','dark')}
            for m in S.m.values(): m.mat=[a if a in keep else I['pine'] for a in m.mat]
        else:
            S=H.far(h)
            for m in S.m.values():
                V=np.concatenate([np.asarray(v).reshape(-1,3) for v in m.v]); k=[i for i,f in enumerate(m.f) if V[list(f),2].max()>4.6]; m.v=[V]
                for n in('f','uv','mat','rnd','sm'): q=getattr(m,n); setattr(m,n,[q[i] for i in k])
        g=S.g('body'); px=1.76; E=np.eye(4); B=lambda c,s,mat='pine',r_=.5:box(g,c,s,0,I[mat],r_)
        box(g,(0,0,.06),(4.9,1.5,.12),0,I['granite'])
        for s in(-1,1):
            box(g,(s*px,0,.20),(.62,.62,.20),.03,I['granite']); B((s*px,0,2.2),(.40,.40,4.0)); B((s*px,0,.62),(.50,.50,.66))
            B((s*(px-.28),0,1.8),(.16,.26,3.1)); leaf(g,E,s*1.03,.82,.16,3.26,fine,True)
            for y in(-1,1): extrude(g,[(0,.3),(.42,.3),(.36,.55),(.20,.80),(.14,1.25),(.0,1.5)],.14,I['pine'],T=frame((s*px,y*.20,0),(0,y,0),(1,0,0),(0,0,1)))   # shoe that props the post
        B((0,0,3.38),(3.9,.24,.24)); B((0,0,3.60),(3.9,.30,.20))
        X,Y=2.95,.62   # carved lattice, a band right round under the beams
        for y in(-Y,Y):
            for z,k in((3.70,.09),(4.14,.09),(3.92,.05)): B((0,y,z),(2*X,.08,k))
            xs=np.linspace(-X,X,15 if fine else 7); [B((x,y,3.92),(.06,.08,.5)) for x in xs]
            for a,b in zip(xs[:-1],xs[1:]) if fine else ():
                c=(a+b)/2; [bar(g,(c-sx*.17,y,3.92+sz*.03),(c+sx*.02,y,3.92+sz*.19),.03,.05,'timber') for sx in(-1,1) for sz in(-1,1)]
        for s in(-1,1):
            for z,k in((3.70,.09),(4.14,.09),(3.92,.05)): B((s*X,0,z),(.08,2*Y,k))
            for y in(-Y,Y): B((s*X,y,3.84),(.10,.10,.74)); lathe(g,[(.0,3.34),(.07,3.38),(.07,3.46),(.05,3.50)],6,I['pine'],c=(s*X,y,0))
            u=np.linspace(0,1,9 if fine else 5)
            for y in(-Y,Y):   # scrolls hung between the post and the corner of the lattice
                for x0,dx in((s*X,-s),(s*px,s)): extrude(g,np.r_[np.c_[x0+dx*.58*u,np.full(len(u),3.68)],np.c_[x0+dx*.58*u,3.66-(.62 if x0==s*px else .30)*(1-u)**2.2-.04*np.sin(u*9.4)][::-1]],.05,I['pine'],T=frame((0,y,0),(1,0,0),(0,-1,0),(0,0,1)))
        for y in(-.42,.42): B((0,y,4.38),(6.5,.26,.38))
        for x in(-2.45,0,2.45): B((x,0,4.38),(.28,2.1,.34))
        B((0,0,4.62),(6.0,1.5,.11)); B((0,0,4.95),(5.2,.9,.6),'timber')
        # rows of brackets: three arms, each reaching further than the one below
        for i,x in enumerate(np.linspace(-2.6,2.6,9 if fine else 5)):
            for y in(-1,1):
                for k in range(3): B((x,y*(.45+.16*k),4.74+.15*k),(.11,.9+.34*k,.11),'pine',.2+.3*(k%2)); fine and B((x,y*(.80+.32*k),4.83+.15*k),(.42-.06*k,.11,.09),'reddk')
        for s in(-1,1):
            for y in(-.45,0,.45):
                for k in range(3): B((s*(2.75+.16*k),y,4.74+.15*k),(.9+.34*k,.11,.11),'pine',.2+.3*(k%2)); fine and B((s*(3.10+.32*k),y,4.83+.15*k),(.11,.42-.06*k,.09),'reddk')
        t_=S.inst.get('yongdu')
        if t_: S.inst['yongdu']=[np.concatenate(t_)[:2]]
        return honey(S)
    return make(False),make(True),[]
def leafy_bush(S,fine,name,mix,seed,tall=1.,airy=False):
    """shrub about two metres across of leafy twigs; mix [material, share]. airy: upright shoots with gaps between them"""
    r=np.random.default_rng(seed); m=M(); n=(300 if airy else 210) if fine else 60; nm=[a for a,_ in mix]; w=np.array([b for _,b in mix]); 
    if airy:
        for i in range(9 if fine else 5): a=i*2.4; d=np.array([np.cos(a),np.sin(a),0])*r.uniform(.25,.85); rod(m,(0,0,0),d+UP*r.uniform(1.,1.7)*tall/1.45,.018,'bark',3)
    for i in range(n):
        if airy: a=(i%9)*2.4+r.normal()*.22; t=r.uniform(.25,1.)**.8; c=np.array([np.cos(a),np.sin(a),0])*t*r.uniform(.25,.95)+UP*t*1.6*tall/1.45+r.normal(size=3)*.10; k=(.085 if fine else .22)*(1.2-.4*t)
        else: a,z=i*2.4,1-1.55*(i+.5)/n; d=np.array([np.cos(a)*np.sqrt(1-z*z),np.sin(a)*np.sqrt(1-z*z),z]); c=d*[.95,.95,.75]*r.uniform(.70,1.08)*(1+.16*np.sin(a*3+z*4))+UP*.62; k=.13 if fine else .30
        v=r.normal(size=3)+[0,0,.8]; v/=np.linalg.norm(v); x=np.cross(v,UP+.01); x/=np.linalg.norm(x); y=np.cross(v,x); m.add([c-x*k-y*k,c+x*k-y*k,c+x*k+y*k,c-x*k+y*k],[[0,1,2,3]],[[(0,0),(1,0),(1,1),(0,1)]],I[nm[r.choice(len(nm),p=w/w.sum())]],r.random())
    S.lib[name]=('m',m)
def floating_leaves(patches,stands=(),seed=6):
    """small round leaves strewn thinly on still water: patches [x, y, rx, ry, leaves per square metre]. stands [x, y, radius, height, material]: blades that rise from the water"""
    def make(fine):
        S=H.Scene(); m=M(); r=np.random.default_rng(seed)
        for x,y,a,b,k in patches:
            for _ in range(int(np.pi*a*b*k*(2.2 if fine else .9))):
                u,v=r.normal(size=2)*.5; s=r.uniform(.05,.11)*(1 if fine else 1.5); c=np.array([x+u*a,y+v*b,.012+.01*r.random()]); q=np.linspace(.3,5.98,6)+r.random()*6.28; m.add(np.r_[[c],np.c_[c[0]+np.cos(q)*s,c[1]+np.sin(q)*s*r.uniform(.8,1.),np.full(6,c[2])]],[[0,1+j,2+j] for j in range(5)],[[(.5,.5),(.5+.5*np.cos(q[j]),.5+.5*np.sin(q[j])),(.5+.5*np.cos(q[j+1]),.5+.5*np.sin(q[j+1]))] for j in range(5)],I['lotuspad'],r.uniform(.25,.44),True)
        for x,y,R_,h,mt in stands:
            for _ in range(int(150*R_)+30 if fine else 16): a=r.random()*6.28; d=np.array([np.cos(a),np.sin(a),0]); o=np.array([-d[1],d[0],0])*(.011 if fine else .035); b=np.array([x,y,-.1])+d*R_*r.random()**.5; l=h*r.uniform(.6,1.); c=b+d*l*.10+UP*l*.6; e=b+d*l*r.uniform(.15,.42)+UP*l; m.add(np.array([b-o,b+o,c+o,c-o,e]),[[0,1,2,3],[3,2,4]],[[(0,0),(0,1),(.6,1),(.6,0)],[(.6,0),(.6,1),(1.,.5)]],I[mt],float(r.uniform(.3,1.)))
        S.g('b').merge(m,np.eye(4)); return S
    return make(False),make(True),[]
def leaning_pine(foot=(0,0,0),crown=(-.7,-2.5,2.2),spread=(1.9,2.5,1.5),seed=3):
    """garden pine trained to one side: a crooked trunk leans from the foot to under one low broad dome of needles"""
    from drive import fan
    def make(fine):
        S=H.Scene(); m=M(); r=np.random.default_rng(seed); C=np.array(crown,float); t=np.linspace(0,1,12 if fine else 6)[:,None]; n=np.array([-C[1],C[0],0.]); n/=np.linalg.norm(n); P=C*[1,1,0]*(t**1.5)*.72+UP*(C[2]*.90*t**.8)+n*.22*np.sin(t*6.5); R_=.17*(1-.6*t[:,0])
        [rod(m,a,b,k,'bark',9 if fine else 5) for a,b,k in zip(P[:-1],P[1:],R_)]; k=36 if fine else 18; sx,sy,sz=spread
        for i in range(k):
            a=i*2.4; d=((i+.5)/k)**.5; c=C+np.array([np.cos(a)*d*sx,np.sin(a)*d*sy,sz*(1-d**2.4)+r.uniform(-.14,.08)]); j=int((.45+.5*(1-d))*(len(P)-1)); rod(m,P[j],P[j]*.45+c*.55-UP*.12,.045,'bark',5 if fine else 3); rod(m,P[j]*.45+c*.55-UP*.12,c-UP*.05,.026,'bark',4 if fine else 3); rr=.62
            for _ in range(84 if fine else 26): b=r.uniform(0,6.283); s=np.sqrt(r.random()); fan(m,c+[np.cos(b)*s*rr,np.sin(b)*s*rr,.24*(1-s*s)*r.uniform(.2,1.)],(np.cos(b)*s*.9,np.sin(b)*s*.9,.75),(.13 if fine else .30)*r.uniform(.8,1.2),r)
        S.g('b').merge(m,T(foot)); return S
    return make(False),make(True),[]
def crossed_pavilion(post=1.1):
    """small pavilion at the head of a pond: two gabled and hipped roofs cross at right angles, a railed gallery runs round it, its front legs stand in the water and a white stepped terrace lies behind. x points away from the water"""
    import hwaseong as Hw
    F,N=H.Scene(),H.Scene(); base=dict(roof='pal',ridge='tile',crest=True,arms=False,col=2.5,over=1.35,orn=0,cr=.13,lift=.35,pads=False,paint='plain',steps=0,stair=0,base=0.,podium=False); z0=post
    halls=[(dict(base,w=7.2,d=2.9,nx=3,ny=1,front='ODO',back='ODO',side='O|O'),0.,0.,0),(dict(base,w=7.2,d=2.9,nx=3,ny=1,front='ODO',back='ODO',side='O|O'),0.,0.,1)]; P,_=Hw.joined(F,N,halls,T((0,0,z0)))
    for S,fine in((F,False),(N,True)):
        g=S.g('stand'); plus=lambda a,b:unary_union([rect(-a,-b,a,b),rect(-b,-a,b,a)]); deckfill(g,plus(4.35,2.15),z0,'decking',0.,.24,'pine')
        for p in np.array(plus(3.6,1.45).exterior.coords)[:-1]: wet=p[0]<-1.; m=M(); lathe(m,[(.26,-1.8 if wet else 0),(.22,.55),(.22,.56)],8 if fine else 5,I['granite']); g.merge(m,T((*p,0))); bar(g,(*p,.5),(*p,z0),.2,.2,'pine')
        e=np.array(plus(4.25,2.05).exterior.coords)
        for a,b in zip(e[:-1],e[1:]):
            if a[0]>4. and b[0]>4.: continue
            L=np.linalg.norm(b-a); n=max(1,int(round(L/1.1)))
            for i in range(n+1): q=a+(b-a)*i/n; bar(g,(*q,z0),(*q,z0+.62),.09,.09,'pine')
            for z in(.14,.36,.62): bar(g,(*a,z0+z),(*b,z0+z),.07,.08,'pine')
        for i,(o,h) in enumerate(((1.5,.16),(.95,.34),(.4,.52))):
            q=plus(4.3+o,2.1+o).intersection(rect(-.6,-9,9,9)); q=q if q.geom_type=='Polygon' else max(q.geoms,key=lambda v:v.area); prism(g,np.array(q.exterior.coords)[:-1],-.3,h,'granite')
        [box(g,(4.75+.34*i,0,(.86-.24*i)/2),(.36,1.5,.86-.24*i),0,I['granite'],.4) for i in range(3)]
    return honey(F),honey(N),P
def mixed_border(ring,seed=5,cell=3.4,spires=(),shrubs=False):
    """wide bed of summer flowers in drifts of one kind each: red spikes, yellow and orange heads, pink, low green leaves, cushions of tall grass and, at spires [x, y, height], slim evergreens. shrubs: leaves only, knee to hip high"""
    def make(fine):
        S=H.Scene(); g=S.g('b'); r=np.random.default_rng(seed); q=Polygon(ring).buffer(0); deckfill(g,q,.07,'duff',0.,.2,None); e=np.array(q.exterior.coords); strip(g,np.c_[e,0*e[:,0]+.12],np.c_[e,0*e[:,0]-.1],'umberboard',.5)
        # flower, share of flowers among the leaves, leaf, height
        KIND=[('','box',0,'boxsprig',1.9),('','leaf',0,'leaf2',1.5),('','fern',0,'fern',1.3),('','sprig',0,'azaleasprig',2.1)] if shrubs else [('bloomr','red',.34,'azaleasprig',1.5),('','leaf',0,'leaf2',1.1),('bloomy','yellow',.20,'fern',1.1),('','box',0,'boxsprig',1.),('bloomr','scarlet',.16,'leaf2',1.2),('','sprig',0,'sprig',.9),('bloomp','pink',.26,'fern',1.),('bloomy','gold',.34,'azaleasprig',1.3),('','fern',0,'fern',1.)]
        for fl,nm,share,leaf_,_ in KIND:
            m=M(); k=(40 if shrubs else 72) if fine else 11
            for j in range(k):
                up_=j<share*k; c=np.append(r.uniform(-.42,.42,2),r.uniform(.26,.42) if up_ else r.uniform(.05,.30)); n=np.array([*r.normal(size=2)*.5,1.]); n/=np.linalg.norm(n); u=np.cross(n,(1.,.2,0)); u/=np.linalg.norm(u); v=np.cross(n,u); s=(r.uniform(.045,.075) if up_ else r.uniform(.07,.12)*(1.3 if shrubs else 1.))*(1. if fine else 2.6); m.add([c-u*s-v*s,c+u*s-v*s,c+u*s+v*s,c-u*s+v*s],[[0,1,2,3]],[[(0,0),(1,0),(1,1),(0,1)]],I[fl if up_ else leaf_],r.random())
            S.lib[f'drift{nm}']=('m',m)
        if len(spires):
            m=M(); k=620 if fine else 110
            for _ in range(k): z=r.random()**1.25; a=r.random()*6.28; w=.155*(1-z)**.8*min(1,(z+.03)*9)*r.uniform(.82,1.12)+.008; c=np.array([np.cos(a)*w,np.sin(a)*w,z*.95+.03]); n=np.array([np.cos(a),np.sin(a),.35])+r.normal(size=3)*.3; n/=np.linalg.norm(n); u=np.cross((0,0,1.),n); u/=np.linalg.norm(u); v=np.cross(n,u); s=r.uniform(.028,.05)*(1 if fine else 2.); m.add([c-u*s-v*s,c+u*s-v*s,c+u*s+v*s,c-u*s+v*s],[[0,1,2,3]],[[(0,0),(1,0),(1,1),(0,1)]],I['boxsprig'],r.random())
            lathe(m,[(.03,0),(.04,.03),(.125,.07),(.11,.3),(.06,.68),(0,.97)],8,I['pineblade']); S.lib['spire']=('m',m); S.put('spire',[T((x,y,0),rz=x*3.,s=(h*.9,h*.9,h)) for x,y,h in spires])
        for v,mt in enumerate(('reed','culm')):
            m=M()
            for _ in range(70 if fine else 16): a=r.random()*6.28; d=np.array([np.cos(a),np.sin(a),0]); o=np.array([-d[1],d[0],0])*(.010 if fine else .03); b=d*r.uniform(0,.14); h=r.uniform(.6,1.15); k=b+d*h*.22+UP*h*.62; w=b+d*h*r.uniform(.45,.8)+UP*h*r.uniform(.55,.95); m.add(np.array([b-o,b+o,k+o,k-o,w]),[[0,1,2,3],[3,2,4]],[[(0,0),(0,1),(.6,1),(.6,0)],[(.6,0),(.6,1),(1.,.5)]],I[mt],float(r.uniform(.3,1.)))
            S.lib[f'tuft{v}']=('m',m)
        x0,y0,x1,y1=q.bounds; n=max(4,int(q.area/cell**2)); C=np.c_[r.uniform(x0,x1,n*2),r.uniform(y0,y1,n*2)]; K=r.integers(0,len(KIND),len(C)); inn=q.buffer(-.35); B={}; st=.62 if fine else 1.1
        for x in np.arange(x0,x1,st):
            for y in np.arange(y0,y1,st):
                p=np.array([x,y])+r.uniform(-.14,.14,2)
                if not inn.contains(Point(*p)): continue
                k=K[((C-p)**2).sum(1).argmin()]; nm,sc=KIND[k][1],KIND[k][4]; B.setdefault(f'drift{nm}',[]).append(T((*p,.05),rz=r.random()*6.28,s=(st/.62*.95,st/.62*.95,sc*r.uniform(.8,1.2))))
                if not shrubs and r.random()<.03*(st/.62)**2: B.setdefault(f'tuft{r.integers(2)}',[]).append(T((*p,.05),rz=r.random()*6.28,s=float(r.uniform(.8,1.5))))
        for k,v in B.items(): S.put(k,v)
        S.lib={k:v for k,v in S.lib.items() if k in B or k=='spire' and len(spires)}; return S
    return make(False),make(True),[]
def solarpark(rows=(),roofs=(),h=3.6,tilt=.07,seed=5):
    """painted stalls with cars under wide roofs of solar panels; each roof leans a little to one side on two rows of posts. rows as in peaceyard.carpark, roofs: [x0, y0, x1, y1, width]"""
    import peaceyard; F,N,_=peaceyard.carpark(rows=rows,solar=(),seed=seed)
    for n,(k_,m) in list(F.lib.items()):   # from afar a car is a body and a cabin of dark glass
        V=np.concatenate([np.asarray(v,float).reshape(-1,3) for v in m.v]); a,b=V.min(0),V.max(0); z=a[2]+(b[2]-a[2])*.58; c=(a+b)/2; s=b-a; paint=int(np.bincount([int(x) for x in m.mat]).argmax()); q=M(); long=0 if s[0]>s[1] else 1; cab=s*[.56 if long==0 else .84,.84 if long==0 else .56,1]
        if k_=='m' and len(m.f)>60: box(q,(c[0],c[1],(a[2]+z)/2),(s[0],s[1],z-a[2]),0,paint); box(q,(c[0],c[1],(z+b[2])/2),(cab[0],cab[1],b[2]-z),0,I['navy'],.2); F.lib[n]=('m',q)
    for S,lite in((F,True),(N,False)):
        g=S.g('b')
        for x0,y0,x1,y1,w in roofs:
            p,q=np.array([x0,y0,0.]),np.array([x1,y1,0.]); L=np.linalg.norm(q-p); u=(q-p)/L; n=np.array([-u[1],u[0],0]); W=frame((p+q)/2,u,n,(0,0,1)); z=lambda y:h+tilt*y; at=lambda V:np.array(V,float)@W[:3,:3].T+W[:3,3]
            A=at([(-L/2,-w/2,z(-w/2)),(L/2,-w/2,z(-w/2)),(L/2,w/2,z(w/2)),(-L/2,w/2,z(w/2))]); g.add(A,[[0,1,2,3]],None,I['navy'],.6); g.add(A-UP*.10,[[3,2,1,0]],None,I['sheetgrey'],.4); [g.add([A[i],A[i]-UP*.14,A[(i+1)%4]-UP*.14,A[(i+1)%4]],[[0,1,2,3]],None,I['sheetgrey'],.5) for i in range(4)]
            P_=lambda a,b,wd,th,m:bar(g,*at([a,b]),wd,th,m)
            for x in np.arange(-L/2+1.7,L/2-.5,1.7*(3 if lite else 1)): P_((x,-w/2,z(-w/2)+.015),(x,w/2,z(w/2)+.015),.05,.03,'sheetgrey')
            for y in np.arange(-w/2+1.05,w/2-.4,1.05*(3 if lite else 1)): P_((-L/2,y,z(y)+.015),(L/2,y,z(y)+.015),.05,.03,'sheetgrey')
            for x in np.linspace(-L/2+1.5,L/2-1.5,max(2,int(round(L/7.8))+1)):
                P_((x,-w*.47,z(-w*.47)-.24),(x,w*.47,z(w*.47)-.24),.16,.24,'steel')
                for y in(-w*.37,w*.37): P_((x,y,-.1),(x,y,z(y)-.30),.22,.22,'steel')
            if not lite: [P_((-L/2,y,z(y)-.16),(L/2,y,z(y)-.16),.10,.10,'steel') for y in(-w*.42,-w*.14,w*.14,w*.42)]
    return F,N,[]
def bedding(ring,drifts=(),spires=(),tufts=(),seed=5,plain=(('green',5),('sage',1),('orange',2))):
    """bed planted for one summer: a low carpet of leaves with a drift of one flower in each of `drifts` [kind, outline], the last one on top. Kinds: green, sage, red and redthin (upright spikes), orange, yellow, pink. Ground outside the drifts takes `plain` [kind, weight]. spires [x, y, height, golden]: slim evergreens; tufts [x, y, kind, radius, height]: cushions of lime or pale grass"""
    def make(fine):
        S=H.Scene(); g=S.g('b'); r=np.random.default_rng(seed); q=Polygon(ring).buffer(0); inn=q.buffer(-.32); deckfill(g,inn,.10,'underwood',0.,.2,None); deckfill(g,q.difference(q.buffer(-.34)),.07,'soil',0.,.2,None); e=np.array(q.exterior.coords); strip(g,np.c_[e,0*e[:,0]+.11],np.c_[e,0*e[:,0]-.1],'umberboard',.5)
        leaf=dict(green='bedleaf',sage='azaleasprig',red='bedleaf',redthin='bedleaf',orange='bedleaf',yellow='azaleasprig',pink='bedleaf'); bloom=dict(red=('bloomr',24),redthin=('bloomr',8),orange=('marigold',9),yellow=('bloomy',7),pink=('pinkbloom',17))
        def card(m,c,n,s,mat,uv=((0,0),(1,0),(1,1),(0,1))): n=n/np.linalg.norm(n); u=np.cross(n,(1.,.2,0)); u/=np.linalg.norm(u); v=np.cross(n,u); m.add([c-u*s-v*s,c+u*s-v*s,c+u*s+v*s,c-u*s+v*s],[[0,1,2,3]],[list(uv)],I[mat],r.random())
        for nm,lf in leaf.items():
            m=M(); lathe(m,[(.34,.04),(.30,.15),(.15,.22),(.01,.24)],7 if fine else 4,I['underwood'])
            for j in range(62 if fine else 7): a=r.random()*6.28; d=.42*r.random()**.5; k=(d/.42)**2; card(m,np.array([np.cos(a)*d,np.sin(a)*d,.30-.13*k-.14*k*r.random()+r.uniform(-.03,.04)]),np.array([np.cos(a)*k*1.5+r.normal()*.4,np.sin(a)*k*1.5+r.normal()*.4,1.]),r.uniform(.036,.062)*(1 if fine else 3.4),lf)
            if nm in bloom:
                mt,k=bloom[nm]; k=k if fine else max(2,k//3)
                for j in range(k):
                    a=j*2.4+r.random()*.5; d=.37*((j+.5)/k)**.5; x,y=np.cos(a)*d,np.sin(a)*d; z=.31-.5*d*d
                    if nm.startswith('red'):
                        h=r.uniform(.13,.21)*(1 if nm=='red' else .7); w=(.040 if fine else .08); l=np.array([x,y,0])*.25*h/.2+r.normal(size=3)*[.02,.02,0]; b=r.random()*3.1
                        for k_ in range(2 if fine else 1): o=np.array([np.cos(b+k_*1.57),np.sin(b+k_*1.57),0])*w; c0=np.array([x,y,z]); c1=c0+l+UP*h; m.add([c0-o,c0+o,c1+o*.55,c1-o*.55],[[0,1,2,3]],[[(.33,.05),(.67,.05),(.62,.95),(.38,.95)]],I[mt],r.random())
                    else: card(m,np.array([x,y,z+r.uniform(.03,.07)]),np.array([x*1.2+r.normal()*.3,y*1.2+r.normal()*.3,1.]),(r.uniform(.040,.055) if nm=='orange' else r.uniform(.06,.085))*(1 if fine else 1.9),mt)
            S.lib[f'bed{nm}']=('m',m)
        def spire(nm,a_,b_):
            m=M(); k=620 if fine else 110
            for _ in range(k): z=r.random()**1.25; a=r.random()*6.28; w=.155*(1-z)**.8*min(1,(z+.03)*9)*r.uniform(.82,1.12)+.008; c=np.array([np.cos(a)*w,np.sin(a)*w,z*.95+.03]); card(m,c,np.array([np.cos(a),np.sin(a),.35])+r.normal(size=3)*.3,r.uniform(.028,.05)*(1 if fine else 2.),a_)
            lathe(m,[(.03,0),(.04,.03),(.125,.07),(.11,.3),(.06,.68),(0,.97)],8,I[b_]); S.lib[nm]=('m',m)
        for gold in(0,1):
            w=[v for v in spires if (len(v)>3 and v[3]>0)==bool(gold)]
            if w: spire(f'spire{gold}',*(('sprig','limetuft') if gold else ('boxsprig','pineblade'))); S.put(f'spire{gold}',[T((v[0],v[1],0),rz=v[0]*3.,s=(v[2]*(v[4] if len(v)>4 else .9),)*2+(v[2],)) for v in w])
        for nm,mt,k,lean in(('lime','limetuft',460,.70),('pale','reed',190,.95),('rust','redsprig',420,.95)):
            w=[v for v in tufts if v[2]==nm]
            if not w: continue
            m=M()
            if not k:   # round bush of fine red twigs
                for _ in range(260 if fine else 40): d=r.normal(size=3); d/=np.linalg.norm(d); card(m,d*[.5,.5,.5]*r.uniform(.7,1.05)+UP*.48,d+r.normal(size=3)*.4,.045 if fine else .13,mt)
            for _ in range(k if fine else k//5):
                a=r.random()*6.28; d=np.array([np.cos(a),np.sin(a),0]); o=np.array([-d[1],d[0],0])*((.012 if nm!='lime' else .018) if fine else .045); b=d*.30*r.random()**.5; h=r.uniform(.7,1.); t_=r.random()**.7*lean; p1=b+d*t_*.45+UP*h*.62; p2=b+d*t_*1.05+UP*h*(1-.45*t_*t_); m.add(np.array([b-o,b+o,p1+o,p1-o,p2]),[[0,1,2,3],[3,2,4]],[[(0,0),(0,1),(.6,1),(.6,0)],[(.6,0),(.6,1),(1.,.5)]],I[mt],float(r.uniform(.3,1.)))
            S.lib[f'cushion{nm}']=('m',m); S.put(f'cushion{nm}',[T((v[0],v[1],.06),rz=v[0]*5.,s=(v[3]/.72,v[3]/.72,v[4])) for v in w])
        st=.50 if fine else 1.0; D=[(k,Polygon(z).buffer(0)) for k,z in drifts]; x0,y0,x1,y1=q.bounds; keep=Polygon().union(unary_union([Point(v[0],v[1]).buffer(v[3]*.75) for v in tufts]+[Point(v[0],v[1]).buffer(.35) for v in spires])) if len(tufts) or len(spires) else Polygon(); B={}
        n=max(4,int(q.area/9.)); C=np.c_[r.uniform(x0,x1,n*2),r.uniform(y0,y1,n*2)]; w=np.array([v for _,v in plain],float); K=r.choice(len(plain),len(C),p=w/w.sum())
        for i,x in enumerate(np.arange(x0,x1,st*.87)):
            for y in np.arange(y0+(i%2)*st/2,y1,st):
                p=np.array([x,y])+r.uniform(-.10,.10,2)*st/.5; P_=Point(*p)
                if not inn.contains(P_) or keep.contains(P_): continue
                k=next((k for k,z in reversed(D) if z.contains(P_)),None) or plain[K[((C-p)**2).sum(1).argmin()]][0]; s=st/.5*.86; B.setdefault('bed'+k,[]).append(T((*p,.05),rz=r.random()*6.28,s=(s,s,(1.15 if k in('red','yellow') else 1.)*r.uniform(.85,1.15))))
        for k,v in B.items(): S.put(k,v)
        S.lib={k:v for k,v in S.lib.items() if not k.startswith('bed') or k in B}; return S
    return make(False),make(True),[]
MAKE=dict(iris_petal=iris_petal,iris_hall=iris_hall,crescent_hall=crescent_hall,palace_garden=palace_garden,crossed_pavilion=crossed_pavilion,mixed_border=mixed_border,bedding=bedding,floating_leaves=floating_leaves,palace_gate=palace_gate,stone_wall=stone_wall,leaning_pine=leaning_pine,solarpark=solarpark)
