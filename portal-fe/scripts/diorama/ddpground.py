"""The ground round Dongdaemun Design Plaza: paving, the sunken plaza with its bridge, ramps and stairs, and the park with the city wall and its water gate, the gardens over the excavated foundations, the exhibition halls and the two floodlight towers.
Same frame as ddp.py. Edges of the sunken plaza, ramps and bridge were read from the plans of each floor; lawns, wall, gate and halls follow the map."""
import numpy as np, hanok as H, functools
from shapely.geometry import Polygon,LineString,LinearRing,Point,box as rect
from shapely.ops import unary_union
import shapely
from kit import *
from parts import I
from masonry import quad,poly,bump,wall,hole,head
from steam import tube
from museumgrounds import along,flight
from seoultower import bar
from ddp import fill,_field,ccw,foot_,HALL,MUSE,LAB,pt,normals,GLASS
E4=np.eye(4); CAST,PAVE,MOSAIC,STONE,TURF='panelcast','paleslab','slabmosaic','seongdol','lawn'; B2=-7.5
SITE=[(-124.0,13.0),(-123.7,20.8),(-122.6,28.9),(-120.3,36.9),(-116.9,44.5),(-83.4,94.8),(-33.7,180.3),(16.0,265.9),(18.0,268.8),(20.3,271.1),(23.0,273.3),(26.0,274.7),(29.6,275.6),(33.5,275.4),(37.3,274.4),(40.7,272.6),(106.,233.2),(172.3,193.3),(183.3,184.8),(188.1,179.9),(192.6,174.4),(195.8,168.1),(198.4,161.5),(200.3,154.6),(201.8,147.4),(202.1,139.8),(201.6,132.2),(200.5,124.7),(198.9,117.8),(189.4,96.7),(188.6,92.9),(188.9,89.0),(190.3,83.9),(211.3,48.2),(202.1,39.4),(191.0,31.4),(179.5,25.2),(167.1,20.0),(128.,9.),(88.7,-2.3),(79.4,-5.8),(71.0,-9.8),(63.2,-14.8),(56.2,-20.2),(32.1,-44.6),(25.5,-49.6),(20.2,-52.6),(14.5,-54.5),(8.9,-55.8),(3.3,-56.0),(-2.2,-55.3),(-7.6,-53.8),(-56.,-34.6),(-105.9,-14.9),(-113.0,-9.7),(-118.6,-2.4),(-122.1,4.9)]
LEVEL=[(36,262,-.7),(0,200,-.2),(-40,150,-.3),(-80,95,-.4),(-118,35,-.5),(-122,8,-.45),(-108,-13,-.3),(-84,-24,-.1),(-45,-34,.6),(0,-38,1.9),(30,-27,2.8),(57,-16,3.5),(90,2,4.2),(112,10,4.6),(150,14,4.6),(185,30,3.9),(210,48,3.4),(58,240,-.4),(62,200,0),(62,150,0),(62,110,0),(60,92,0),(60,40,.4),(30,33,0),(-10,34,0),(-40,30,0),(-90,15,-.1),(-16,150,0),(-16,120,0),(20,100,0),(20,-22,2.6),(50,-2,3.4),(80,8,4.),(95,15,4.4),(99,30,4.2),(90,41,2.2),(70,39,.9),(110,130,0),(126,150,-.1),(126,180,-.2),(150,188,-.3),(172,186,0),(190,165,.9),(203,140,1.6),(200,115,2.1),(190,88,2.5),(140,135,.1),(132,98,.4),(145,90,.9),(152,60,2.2),(165,35,3.4),(128,80,.7),(130,45,2.6)]
@functools.lru_cache(None)
def _lev(): return _field(LEVEL,3.)
def lev(P): return _lev()(P)
COURT=[(61.5,212),(65.5,210),(66.1,224.1),(64.1,223),(59.,243.6),(57.1,255.9),(55,252.5),(52.6,247),(52.8,240),(57.2,226)]; GATE=[(58.6,256.2),(69.2,256.2),(74.6,229.),(65.2,227.)]
RAMPW=[(61.5,212),(66,198),(75.5,180),(84.5,160.5),(93,142),(101.5,123.5)]; RAMPE=[(65.5,210),(71,195),(79.5,180.5),(88.5,161),(98.5,145),(108,135),(115,131.5)]
PO=lambda *a:Polygon(a[0] if len(a)==1 else a).buffer(0)
big=lambda p:max(p.geoms,key=lambda q:q.area) if hasattr(p,'geoms') else p
def cut(p,d=3.):
    """ring of a polygon with points no farther apart than d"""
    return np.array(shapely.segmentize(p.exterior if p.geom_type=='Polygon' else p,d).coords)[:-1]
def sheet(g,P,f,mat,step=6.,dz=0.,uv=1.,smooth=True,edge=3.2,rnd=.5,down=False):
    """ground at the heights f over a polygon, holes included"""
    for p in(P.geoms if hasattr(P,'geoms') else [P]):
        if p.is_empty or p.geom_type!='Polygon' or p.area<.5: continue
        p=p.simplify(.02); R=[cut(Polygon(p.exterior),edge)]+[cut(Polygon(r),edge) for r in p.interiors]; V,t,_=fill(Polygon(R[0],[r for r in R[1:]]).buffer(0),R,step); z=f(V)+dz; t=t[:,::-1] if down else t; g.add(np.c_[V,z],t.tolist(),[(V[q]-np.round(V[q].mean(0)/16)*16)*uv for q in t],I[mat],rnd,smooth)
def kerb(g,P,lo,hi,t=.14,mat='granite',n=22):
    """long low edging in lengths short enough to measure its stones"""
    [along(g,P[i:i+n+1],lo[i:i+n+1],hi[i:i+n+1],t,mat,cap=mat) for i in range(0,len(P)-1,n)]
def ramp(C,Z):
    """heights that change along a line of points"""
    C=np.asarray(C,float); L=LineString(C[:,:2]); s=[L.project(Point(p)) for p in C[:,:2]]; return lambda P:np.interp([L.project(Point(p)) for p in np.atleast_2d(P)[:,:2]],s,Z)
def parapet(g,P,lo,hi,t=.46,mat=CAST,lite=False,cap=None,**k):
    """cast wall along a line, its edges rounded off"""
    P=np.asarray(P,float); along(g,P,lo,hi,t,mat,cap=cap or mat,**k)
def strut(g,a,b,w,h,mat=CAST):
    """cast limb of a truss, w wide across the bridge and h deep, thicker towards both ends"""
    a,b=np.asarray(a,float),np.asarray(b,float); d=b-a; L=np.linalg.norm(d); d/=L; n=np.array([-d[1],d[0],0]); n/=np.linalg.norm(n); u=np.cross(n,d); P=[]
    for t,k in((0,1.5),(.10,1.18),(.25,1.),(.75,1.),(.90,1.18),(1.,1.6)): c=a+(b-a)*t; P.append([c+n*w/2*x+u*h*k/2*y for x,y in((-1,-1),(1,-1),(1,1),(-1,1),(-1,-1))])
    grid(g,np.array(P),I[mat],smooth=False,rnd=.5)
# ---------------------------------------------------------------- the sunken plaza
RIMW=[(-28,142),(-50,101),(-56,94.5),(-77,76.5),(-79,73),(-83,66),(-87.5,56),(-88.5,45),(-94.5,38.5),(-101,30),(-107.5,22.5),(-108,19.2)]      # edge of the street from the head of the long ramp to the bridge
RAILN=[(-108,19.2),(-106.5,18.4),(-95,21),(-70,28),(-50,33),(-38.5,36.8),(-37,42)]; RAILS=[(-104.5,6.2),(-103,7.6),(-98,9.4),(-80,13),(-60,18),(-46,20.6),(-44,19.6)]
RIMH=[(-20,138),(-21,128),(-18,118),(-13,111),(-5,106.5),(10,103),(28,98),(37,91)]                 # edge of the walk beside the art hall
RIMS=[(-104.5,6.2),(-106,2.6),(-103.5,-.2),(-99,-2.8),(-88,-7.2),(-77,-10.5),(-69,-14.5),(-58.5,-22),(-45,-29.5)]
HOLE=[(-10,33),(0,32),(35,37),(45,42),(59,77),(50,79),(45,67),(32,57),(0,40),(-10,36)]             # opening over the ramp between museum and laboratory
RAMPR=[(-20,138),(-33,113),(-42,96),(-48,86),(-56,77),(-69,63)]; RAMPL=[(-28,142),(-50,101),(-56,94.5),(-64,87.5),(-77,76.5),(-77,71)]
@functools.lru_cache(None)
def plan():
    f=[Polygon(foot_(P,1.2,.6)[:,:2]).buffer(-1.) for P in(HALL,MUSE,LAB)]; n=PO([*RIMW,*RAILN[1:],(-28,50),(-16,84),(0,92),(20,86),(33,88.6),*RIMH[::-1]]); s=PO([*RAILS,(-40,10),(-40,-14),(-33,-22),(-41,-27.5),*RIMS[::-1]]); h=PO(HOLE); up_=unary_union([n,s,h])
    b=PO([*RAILN[1:],(-28,44),(-10,39.8),(-10,32.6),(-20,24),(-36,20.5),*RAILS[::-1]]); return dict(feet=f,north=n,south=s,hole=h,open=up_,bridge=b,site=PO(SITE))
def slope(g,L,R,Z,mat=PAVE,n=40,fold=True,uv=1.):
    """ramp between two edges; Z: height at its head and foot"""
    l,r=LineString(L),LineString(R); t=np.linspace(0,1,n+1); a=np.array([l.interpolate(k,True).coords[0] for k in t]); b=np.array([r.interpolate(k,True).coords[0] for k in t]); z=np.interp(t,np.linspace(0,1,len(Z)),Z); grid(g,np.stack([np.c_[a,z],np.c_[b,z]],1),I[mat],uv=np.stack([a,b],1)*uv,smooth=False,rnd=.5); return a,b,z
WESTV=dict(o=[(-110.5,19.4),(-112,23),(-106,33),(-100.5,42),(-95.5,48.5),(-91,56),(-85,65),(-79.6,74.6)],i=[(-108,19.2),(-107.5,22.5),(-101,30),(-94.5,38.5),(-88.5,45),(-87.5,56),(-83,66),(-79,73)],z=[.9,1.3,3.1,4.7,5.5,4.5,2.3,1.0],door=3,glass=(4,5,6))
SOUTHV=dict(o=[(-107,6),(-110,1.5),(-107.5,-3),(-101,-6.5),(-90,-11.5),(-80,-15.8),(-70,-20),(-59,-25),(-46,-30.8)],i=RIMS,z=[.9,1.1,1.7,2.9,4.9,5.4,3.6,1.5,1.0],door=4,glass=())
def entrance(g,v,lite):
    """concrete mass that rises out of the edge of the plaza: a doorway towards the street, shops at its foot inside"""
    o,i,z=(np.asarray(v[k],float) for k in 'oiz'); n=len(o); z0=lev(o)-.3; d=v['door']
    inner=i+(o-i)*.16; outer=o+(i-o)*.10*(z[:,None]>2)
    for a,b in zip(range(n-1),range(1,n)):
        s=1 if v is WESTV else -1; face=lambda P,Q,za,zb,ta,tb,m:g.add(np.array([(*P,za),(*Q,zb),(*Q,tb),(*P,ta)])[::s],[[0,1,2,3]],[np.array([(0,0),(max(1,round(np.hypot(*(Q-P))/1.5)),0),(max(1,round(np.hypot(*(Q-P))/1.5)),1),(0,1)] if m==GLASS else [(0,za),(np.hypot(*(Q-P)),zb),(np.hypot(*(Q-P)),tb),(0,ta)],float)[::s]],I[m],.5)
        if a!=d: face(o[b],o[a],z0[b],z0[a],z[b]-.25,z[a]-.25,CAST)
        else:
            c0,c1=o[a]+(o[b]-o[a])*.10,o[a]+(o[b]-o[a])*.90; h=3.1; zz=max(z0[a],z0[b])+.3; face(o[b],c1,z0[b],z0[b],z[b]-.25,z[b]-.25,CAST); face(c0,o[a],z0[a],z0[a],z[a]-.25,z[a]-.25,CAST); w=(i[a]+i[b]-o[a]-o[b])/2; w=w/np.hypot(*w)*2.6; face(c1,c0,zz+h,zz+h,z[b]-.25,z[a]-.25,CAST); face(c1+w,c0+w,zz,zz,zz+h,zz+h,GLASS)
            g.add(np.array([(*c1,zz+h),(*c0,zz+h),(*(c0+w),zz+h),(*(c1+w),zz+h)])[::-s],[[0,1,2,3]],None,I[CAST],.5); g.add(np.array([(*c0,zz-.02),(*c1,zz-.02),(*(c1+w),zz-.02),(*(c0+w),zz-.02)])[::-s],[[0,1,2,3]],None,I[PAVE],.5); [g.add(np.array([(*p,zz),(*(p+w),zz),(*(p+w),zz+h),(*p,zz+h)])[::k*s],[[0,1,2,3]],None,I[CAST],.5) for p,k in((c0,-1),(c1,1))]
        face(i[a],i[b],B2-.1,B2-.1,z[a]-.25,z[b]-.25,CAST)
        if a in v['glass']: q=(o[a]-i[a])*.02,(o[b]-i[b])*.02; p0,p1=i[a]-q[0]*3+(i[b]-i[a])*.06,i[b]-q[1]*3-(i[b]-i[a])*.06; face(p0,p1,B2,B2,B2+3.4,B2+3.4,GLASS); face(p0-q[0]*2,p1-q[1]*2,B2+3.4,B2+3.4,B2+3.75,B2+3.75,CAST)
        for A,B_,da,db in((o,outer,-.25,0),(outer,inner,0,0),(inner,i,0,-.25)): g.add(np.array([(*A[a],z[a]+da),(*A[b],z[b]+da),(*B_[b],z[b]+db),(*B_[a],z[a]+db)])[::-s],[[0,1,2,3]],None,I[CAST],.5)
def bed(g,P,h,w,soil,lite,tilt=(0,0)):
    """planting bed in a sloping cast rim; tilt: metres of rise per metre east and north"""
    p=big(PO(P).buffer(-1.6).buffer(1.6)); o=ccw(cut(p,2.4)); N=normals(o); c=o.mean(0); zt=lambda q:B2+h+(q-c)@np.asarray(tilt); a=o; b=o+N*w*.62; d=o+N*w; R=np.stack([np.c_[a,np.full(len(a),B2)],np.c_[b,zt(b)],np.c_[d,zt(d)],np.c_[d,zt(d)-.22]],1); R=np.r_[R,R[:1]]; grid(g,R,I[CAST],smooth=False,rnd=.5); q=Polygon(d); sheet(g,q,lambda V:zt(V[:,:2])-.2,soil,5.,smooth=True); return q,zt
def rock(seed,rough=.07):
    """rough squared boulder a metre across, its corners knocked off"""
    r=np.random.default_rng(seed); m=M(); K={}; V=[]; F=[]; n=2
    def at(p):
        k=tuple(np.round(p,3))
        if k not in K: q=np.array(p,float); l=np.linalg.norm(q); q=q*(.60+.40*(.5/max(l,1e-6))*1.25); K[k]=len(V); V.append(q+r.normal(0,rough*.5,3))
        return K[k]
    for a in range(3):
        for s in(-.5,.5):
            b,c=(a+1)%3,(a+2)%3
            for i in range(n):
                for j in range(n):
                    Q=[]
                    for u,v in((i,j),(i+1,j),(i+1,j+1),(i,j+1)): p=[0,0,0]; p[a]=s; p[b]=u/n-.5; p[c]=v/n-.5; Q.append(at(p))
                    F.append(Q if s>0 else Q[::-1])
    return np.array(V),F
def lay(S,X,mat='gatehewn',name='ddprock'):
    """boulders at the places X, three shapes in turn"""
    for k in range(3):
        if name+str(k) not in S.lib: m=M(); V,F=rock(k+2); m.add(V,F,[[(0,0)]*4]*len(F),I[mat],.3+.2*k,False); S.lib[name+str(k)]=('m',m)
        if X[k::3]: S.put(name+str(k),X[k::3])
def sized(W,s):
    """placement with its own length, breadth and height"""
    W=np.array(W,float); W[:3,:3]=W[:3,:3]*np.asarray(s,float); return W
def stones(S,Q,z,n,seed,size=(.28,.62),mat='gatehewn',name='ddprock',sink=.10):
    """foundation stones left in the ground, most of them in lines that meet at right angles"""
    inner=Q.buffer(-.6); r=np.random.default_rng(seed); x0,y0,x1,y1=Q.bounds; X=[]; q_=np.array(Q.minimum_rotated_rectangle.exterior.coords); u=q_[1]-q_[0]; u/=np.hypot(*u); v=np.array([-u[1],u[0]])
    for _ in range(n*6):
        if len(X)>=n: break
        p=np.array([r.uniform(x0,x1),r.uniform(y0,y1)]); d=(u if r.random()<.5 else v)*r.uniform(.55,1.25); m=int(r.integers(2,11))
        for j in range(m):
            q=p+d*j+r.normal(0,.07,2); s=r.uniform(*size)
            if inner.contains(Point(q)): X.append(sized(T((*q,float(np.atleast_1d(z(q[None]))[0])+s*.18-sink*.5),r.uniform(0,6.3)),(s*r.uniform(.9,1.5),s,s*.75)))
    lay(S,X,mat,name)
def _plaza(lite):
    S=H.Scene(); K=plan(); g=S.g('floor'); wa=S.g('walls'); F=unary_union(K['feet']); st=(12.,6.) if lite else (4.5,3.)
    floor=K['open'].difference(K['hole']).union(K['bridge']).buffer(.05); stairs=PO([(-3.5,97.),(10,103.2),(28,98.2),(37,91),(33,88.6),(22,93),(10,96.5)]); sst=PO([(-60,-9.5),(-66,-16),(-45,-29.5),(-41.5,-27.)]); lr=PO([*RAMPL,*RAMPR[::-1]]); under=PO([(-34,36),(-17,42),(-9,39.5),(-9,32),(-20,23),(-33,21)])
    sheet(g,floor.difference(unary_union([F,stairs,sst,lr,under,PO([(-20,90),(-3.5,97.),(10,96.5),(33,88.6),(30,60),(-10,60)])])),lambda P:np.full(len(P),B2),PAVE,st[0],edge=st[1]*1.4)
    gone=unary_union([PO(COURT),PO(GATE),PO([(61.1,254.8),(57.1,255.9),(64.1,223)])]).buffer(.8,join_style='mitre').buffer(-.8,join_style='mitre'); west=K['site'].intersection(rect(-140,-70,61,290)).difference(unary_union([K['open'],F.buffer(.4),PO(WESTV['o']+WESTV['i'][::-1]),PO(SOUTHV['o']+SOUTHV['i'][::-1]),gone])); sheet(g,west,lev,PAVE,st[0]*1.6,edge=st[1]*1.6)
    k=np.r_[SITE,SITE[:1]]; q=cut(LineString(k),4.); q=np.r_[q,q[:1]]; kerb(g,q,lev(q)-1.6,lev(q)+.02,.34)
    # long ramp along the street, and the walls that hold it
    a,b,z=slope(g,RAMPL,RAMPR,(0,B2),n=14 if lite else 46); parapet(wa,b[::-1],np.full(len(b),B2-.1),z[::-1]+1.0,lite=lite); w=np.array(RIMW); zt=lev(w)+1.05; zt[-4:]=np.minimum(zt[-4:],1.1); j=5; parapet(wa,w[:j],np.full(j,B2-.1),zt[:j])
    # wall under the walk beside the art hall, with the stairs climbing along it
    h=np.array(RIMH); q=cut(LineString(h),3.); q=np.r_[q,h[-1:]]; parapet(wa,q[::-1],np.full(len(q),B2-.1),lev(q)[::-1]+1.05)
    flight(g,(-5.,106.3),(-3.,97.6),(37.,91.2),(33.2,88.9),B2,0,16 if lite else 50,lite,'gatehewn'); flight(g,(-60.3,-9.8),(-66,-16),(-41.4,-27.2),(-45,-29.5),B2,.55,14 if lite else 46,lite,'gatehewn')
    for a,b,z_ in(((-60.3,-9.8),(-41.4,-27.2),.55),((-3.,97.6),(33.2,88.9),0)): a,b=np.array(a),np.array(b); q=a+(b-a)*np.linspace(0,1,8)[:,None]; parapet(wa,q,np.full(8,B2-.1),np.linspace(B2,z_,8)+.92,t=.3)   # solid side of the flight
    # ramp up between museum and laboratory
    a,b,z=slope(g,[(55,80),(44,68),(32,58),(0,41.5),(-17,41.5),(-34,38)],[(60,77),(46,42),(35,36.5),(0,31.5),(-18,24),(-33,21)],(0,-.8,-2.4,-5.2,-6.8,B2),n=14 if lite else 44); r=ccw(cut(PO(HOLE).buffer(1.5).buffer(-1.5),3.)); k=LinearRing(HOLE); q=np.r_[r,r[:1]]; zr=ramp([(-33,28),(-9,34),(16,42),(40,55),(56,78.5)],[B2,-6.8,-4.6,-2.2,0]); keep=[i for i in range(len(q)-1) if Point((q[i]+q[i+1])/2).distance(LineString([(59,77),(50,79)]))<1.]; parapet(wa,q[::-1],np.minimum(zr(q),-.6)[::-1]-.6,lev(q)[::-1]+1.05,open_=[len(q)-2-i for i in keep])
    # sides of the passage under the landing, glazed where it opens from the plaza
    for P,flip in(([(-36.6,48.5),(-35.6,43.),(-33.4,39.2),(-26.,39.),(-17,41.2),(-9.4,39.6)],0),([(-46.5,18.2),(-41.5,19.6),(-33,21.2),(-25,22.6),(-18,24.4),(-9.4,32.6)],1)):
        P=np.array(P,float); q=P[::-1] if not flip else P; q=q[::-1]; zz=np.minimum(zr(q)-.4,-1.6); k=[i for i in range(len(q)-1) if (q[i]+q[i+1])[0]/2<-29.]; parapet(wa,q if flip else q[::-1],(zz if flip else zz[::-1]),np.full(len(q),-.05),open_=[i if flip else len(q)-2-i for i in k])
        for i in k:
            c,d=(q[i],q[i+1]) if flip else (q[i+1],q[i]); wa.add(np.array([(*c,B2),(*d,B2),(*d,-1.5),(*c,-1.5)]),[[0,1,2,3],[3,2,1,0]],[[(0,0),(4,0),(4,2),(0,2)],[(0,2),(4,2),(4,0),(0,0)]],I[GLASS],.5)
    # bridge: its soffit, edges and parapets, carried by splayed limbs
    sheet(wa,K['bridge'].difference(F),lambda P:np.full(len(P),-1.35),CAST,9.,edge=6.,down=True)
    for P,s in((RAILN,1),(RAILS,-1)):
        q=cut(LineString(P),4.); q=np.r_[q,np.asarray(P[-1:],float)][::s]; parapet(wa,q,np.full(len(q),-1.4),lev(q)+1.05,t=.5)
    for P,y in((((-100,20.6),(-87,24.2),(-79.5,26.3),(-72.5,28.3),(-64.5,30.4),(-55,32.8),(-45,35.4)),-1),(((-97,10.5),(-85.5,12.8),(-75,15.2),(-63,18.2),(-57,19.6),(-51,20.6),(-45,21.4)),1)):
        for i,(c,d) in enumerate(zip(P[:-1],P[1:])): up=i%2==0; strut(wa,(c[0],c[1]+y*.5,-1.2 if up else B2+.1),(d[0],d[1]+y*.5,B2+.1 if up else -1.2),.95,1.25)
    for i in range(4): x=(-93,-79.5,-64.5,-50)[i]; yn=np.interp(x,[-108,-95,-70,-50,-38],[18.4,21,28,33,36.8]); ys=np.interp(x,[-98,-80,-60,-45],[9.4,13,18,20.6]); bar(wa,(x,ys,-1.7),(x+1.2,yn,-1.7),1.0,CAST)
    parapet(wa,[(-31.,-21.4),(-41.4,-27.3)],np.full(2,B2-.1),np.array([1.,.9]))   # wall beside the head of the south stairs
    parapet(wa,[(-104.5,6.2),(-108,19.2)],np.full(2,B2-.1),np.full(2,-.05))   # wall under the head of the bridge
    [entrance(wa,v,lite) for v in(WESTV,SOUTHV)]
    bd=S.g('beds'); q,zt=bed(bd,[(-41,78.5),(-37.4,76),(-42,53),(-62,38),(-75,42.5),(-74.5,48)],1.0,2.5,'soil',lite,(.006,-.012)); q2,_=bed(bd,[(-22.5,113.5),(-16.8,104),(-31,91)],.55,.7,'duff',lite)
    if not lite: stones(S,q,lambda V:zt(V)-.2,230,5,(.20,.46),'boulderhewn','ddpclod',.12); _small(S,g)
    return S
def _small(S,g):
    """flag poles along the street, lights let into the floor of the plaza and lamps"""
    m=M(); lathe(m,[(.055,0),(.05,4.5),(.032,9.2)],8,I['tubegrey']); lathe(m,[(.16,0),(.16,.05),(.06,.07)],10,I['tubegrey']); lathe(m,[(.01,9.2),(.05,9.24),(.01,9.3)],8,I['tubegrey']); S.lib['ddppole']=('m',m); L=LineString([(-64,106),(-39,149)]); S.put('ddppole',[T((*(c:=L.interpolate(s).coords[0]),float(lev([c])[0]))) for s in np.r_[np.arange(0,16,3.1),np.arange(26,46,3.1)]])
    d=M(); d.add(np.array([(np.cos(t)*.17,np.sin(t)*.17,.015) for t in np.arange(10)/10*2*np.pi]),[list(range(10))],None,I['whiteglass'],.5); S.lib['ddpdot']=('m',d); K=plan(); r=np.random.default_rng(4); X=[]; Z=K['open'].union(K['bridge']).difference(unary_union([*K['feet'],PO([*RAMPL,*RAMPR[::-1]]),K['hole'],PO([(-41,78.5),(-37.4,76),(-42,53),(-62,38),(-75,42.5),(-74.5,48)]).buffer(1)])).buffer(-2.5)
    while len(X)<110:
        p=(r.uniform(-106,-36),r.uniform(-8,104))
        if Z.contains(Point(p)): X.append(T((*p,B2)))
    S.put('ddpdot',X)
def centred(c,far,near,parts):
    """the same model about the point c, so that a part of the site is fetched when one comes near to it"""
    o=np.array([*c,0.])
    for S in(far,near):
        for m in S.m.values(): m.v=[np.asarray(v,float)-o for v in m.v]
        for L in S.inst.values():
            for a in L: a[:,:3,3]-=o
    return far,near,[(k,p-o,n) for k,p,n in parts]
def ddpplaza(): return centred((-45.,60.),_plaza(True),_plaza(False),[pt('sunkenplaza',-58,46,-6.4,(0,0,1.)),pt('miraero',-82,17.5,0.4,(0,0,1.)),pt('ddprelics',-52,56,-6.3,(0,0,1.))])
MAKE=dict(ddpplaza=ddpplaza)
