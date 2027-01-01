"""The ground round Lotte World Tower and Mall: paving, lawns and pine islands, the loop where cars drop off and the ramp under it, the canopies at the foot of the tower, the pavilion on the lake and the road bridge over the channel between the two lakes.
Same frame as lottemall.py. Kerbs, lawns, lanes, canopy and bridge follow the map; heights were judged from photographs."""
import json, numpy as np, hanok as H, functools, shapely
from shapely.geometry import Polygon,LineString,Point,box as rect
from shapely.ops import unary_union
from kit import *
from parts import I
from masonry import quad,bump
from steam import tube
from seoultower import bar
from museumgrounds import along
from ddpground import sheet,cut,kerb,centred,big,PO,ramp
from ddp import ccw,normals
from lottemall import AVE,MALL,DRUM,face,spread,pt,glaze
from tilemuseum import latin
ROAD=-.12; BRIDGE=.27; PAVE,KERB,TURF,WHITE,ROADWAY='slabpave','granite','lawn','cleanwhite','cityasphalt'
EDGE=[(-28,-116),(-42,-110),(-62,-79),(-66,-70),(-92,-17),(-104,-8),(-127,31),(-130,43),(-130,55),(-126,65),(-124,73),(-119,78),(-101,89),(-82,95),(22,140),(244,236),(265,245),(267,240),(327,90),(331,85),(309,75),(303,76),(300,72),(238,34),(210,16),(194,6),(164,-13),(112,-41),(99,-49),(90,-52),(43,-79),(40,-81)]
WEST=Polygon([(-140,8),(-140,76),(-112,95),(-64,80),(-62.5,78.3),(-76.4,57.7),(-82.8,26.7),(-80.2,9.4),(-71.2,-10.3),(-45.2,-50.2),(-46.,-61.),(-60.,-69.),(-66.,-74.),(-90.,-26.),(-103.,-12.)]).buffer(0)      # the brick walk under the pines
LAWN=dict(
 corner=[(-47.2,-64.1),(-45.9,-61.1),(-44.5,-58.5),(-43.1,-56.3),(-40.5,-53.5),(-41.7,-55.8),(-42.6,-60.8),(-42.2,-63.2),(-41.6,-65.8),(-34.6,-81.2),(-31.2,-84.5),(-27.4,-87.1),(-22.5,-88.6),(-18.8,-88.7),(21.1,-72.6),(25.2,-72.1),(31.1,-72.5),(37.1,-79.3),(34.3,-81.3),(-20.6,-116.2),(-27.6,-110.2),(-44.2,-79.2),(-46.4,-71.8)],
 west=[(-61.2,-71.3),(-57.7,-72.8),(-54.8,-74.8),(-52.7,-77.6),(-35.7,-106.8),(-34.3,-112.4),(-43.4,-108.8),(-61.9,-78.4),(-64.8,-70.5)],
 foot=[(69.9,-20.),(76.2,-16.2),(71.8,-9.4),(69.3,-2.7),(67.2,10.1),(71.5,12.),(81.2,11.1),(82.4,2.6),(85.7,-6.2),(86.6,-10.1),(91.1,-12.6),(89.2,-14.9),(85.6,-15.9),(79.8,-19.8),(73.2,-21.9),(66.,-23.8)],
 bend=[(95.1,-13.5),(98.2,-12.2),(104.7,-7.3),(114.1,-13.7),(114.9,-14.6),(113.1,-20.8),(111.6,-24.9),(108.1,-30.9),(103.5,-27.6),(99.,-23.),(95.7,-19.6),(92.8,-14.6)],
 wedge=[(95.9,21.7),(99.9,24.1),(103.9,26.8),(112.8,30.5),(119.2,32.1),(121.,31.9),(121.3,29.3),(120.8,24.5),(119.3,17.7),(116.6,9.9),(113.2,3.3),(111.6,1.3),(104.8,6.6),(92.4,17.9)],
 court=[(66.3,90.8),(78.3,92.4),(89.5,91.5),(99.2,88.8),(108.8,84.),(115.2,79.9),(121.,74.1),(109.3,64.4),(95.9,56.5),(82.4,46.8),(73.5,41.2),(66.5,51.),(58.7,64.5),(51.8,77.3),(51.2,84.4)],
 stage=[(81.7,36.8),(91.9,46.1),(101.2,52.8),(109.7,59.4),(118.4,65.),(125.6,68.8),(129.1,63.1),(132.4,56.5),(134.9,50.2),(128.9,46.7),(128.3,50.5),(126.4,55.5),(123.8,59.8),(120.1,64.),(116.7,62.1),(113.7,59.9),(110.2,56.5),(108.1,53.3),(111.2,49.5),(114.8,46.),(119.1,42.),(113.5,36.3),(106.7,32.4),(98.8,29.2),(91.6,26.6),(85.3,25.),(78.6,33.4)],
 drop=[(116.2,59.4),(118.7,56.5),(120.2,53.6),(121.1,50.4),(121.8,47.1),(119.4,43.),(114.8,46.5),(110.7,51.6),(109.9,54.)],
 great=[(120.,1.7),(123.2,8.1),(126.8,20.5),(127.9,29.1),(127.9,38.),(130.4,42.8),(144.8,50.3),(169.,60.3),(194.4,71.8),(222.4,84.2),(252.4,97.5),(287.6,112.9),(300.4,82.2),(300.5,77.1),(297.2,72.4),(293.2,70.1),(269.2,55.2),(231.9,32.8),(192.1,8.4),(160.7,-10.8),(143.2,-18.7),(127.8,-10.4),(117.8,-3.2)],
 north=[(36.9,50.3),(40.3,54.8),(42.6,57.3),(45.4,59.5),(49.3,61.6),(52.2,59.8),(54.1,57.7),(55.7,51.4),(58.,51.8),(59.6,47.4),(60.9,40.7),(64.2,42.),(66.,38.8),(67.7,33.),(66.7,28.2),(64.2,31.4),(58.,36.9),(53.2,40.6),(49.,43.2),(45.,44.8),(40.5,45.9),(35.1,46.6)],
 grove=[(5.9,56.9),(12.,62.7),(19.2,67.6),(28.1,72.8),(37.1,77.8),(37.2,68.3),(36.3,63.4),(34.6,57.7),(24.9,54.1),(15.9,51.2),(7.8,50.1),(0.,49.4)])
LANES=[[(-38,-65),(-37,-68),(-38,-72),(-34,-80),(-32,-83),(-29,-85),(-26,-86),(-22,-87),(-19,-86),(21,-70),(25,-69),(27,-69)],[(66,-31),(32,-45)],[(91,-49),(80,-41),(76,-40),(74,-39),(72,-38),(69,-38),(66,-39),(55,-44),(39,-51)],[(31,-52),(29,-53),(28,-54),(26,-57),(25,-59),(25,-63),(26,-66),(27,-69)],[(39,-51),(35,-52),(31,-52),(25,-51),(18,-48)],[(27,-69),(30,-70),(33,-71),(37,-74),(39,-78),(41,-80),(41,-87)],[(-37,-68),(-33,-70),(-30,-77),(-27,-80),(-24,-81),(-20,-81),(-17,-80),(0,-73)],[(-25,-77),(-21,-77),(2,-66),(9,-65),(14,-64),(19,-64),(24,-65),(26,-66)],[(2,-66),(6,-63),(7,-60),(7,-56),(4,-48),(2,-43)],[(80,-41),(78,-38),(73,-34),(66,-31)],[(32,-45),(28,-46),(25,-47),(18,-48),(13,-47),(2,-43),(-5,-40),(-8,-39),(-12,-39),(-34,-51),(-36,-53),(-38,-56),(-38,-65)],[(2,-43),(-4,-44),(-9,-45),(-33,-59),(-36,-61),(-37,-63),(-38,-65)],[(104,-73),(106,-70),(107,-62),(104,-58),(102,-55),(94,-51),(91,-49)],[(81,-24),(73,-27.6),(66,-31)]]
DOWN=[(78.,-25.2),(81.5,-24.),(85,-24),(90,-25),(94,-28),(97,-33),(99,-38),(96,-43),(88,-48.2),(81,-52),(75,-55.5)]; FALL=[-.12,-.35,-.75,-1.4,-2.1,-2.9,-3.6,-4.3,-5.2,-5.7,-6.]      # the lane that dives under the loop
CANOPY_IN=[(1.7,-23.),(3.2,-25.7),(4.6,-28.4),(6.3,-31.),(8.6,-33.3),(11.1,-35.),(13.8,-36.5),(16.8,-37.4),(19.8,-37.8),(22.9,-37.7),(25.9,-37.2),(28.9,-36.3),(34.9,-34.3),(40.8,-32.2),(46.5,-29.8),(52.3,-27.1),(57.8,-24.4),(63.1,-21.5),(68.6,-18.2)]
CANOPY_OUT=[(-2.1,-24.8),(-.7,-28.3),(1.4,-31.7),(4.6,-35.4),(8.7,-38.),(13.3,-40.2),(17.9,-41.7),(22.7,-42.4),(28.1,-43.),(33.,-43.),(37.7,-43.),(43.8,-41.4),(48.6,-40.),(53.5,-37.4),(57.8,-34.2),(63.4,-28.6),(67.4,-23.5),(69.9,-21.)]
HUB=np.array([29.73,1.88])
CONES=[(9.,55.2,.95),(15.5,59.,1.05),(22.5,62.4,1.),(27.,58.8,.95),(33.,70.5,1.),(43.,54.5,.9),(52.5,48.5,.9)]
@functools.lru_cache(None)
def plan():
    b=Polygon(EDGE).buffer(2.6); lanes=unary_union([LineString(l).buffer(3.,join_style=1) for l in LANES]).buffer(1.2).buffer(-1.2); down=big(LineString(DOWN).buffer(3.3,cap_style=2)); under=big(LineString(DOWN[:9]).buffer(3.3,cap_style=2)).difference(PO([(95,-46.5),(82.,-38.),(76.,-45.5),(88.,-54.5)]))
    import lottetower as L; t=L.line(0.)[0]; a=np.radians(68.); R=np.array([[np.cos(a),-np.sin(a)],[np.sin(a),np.cos(a)]]); half=np.r_[t,(t*[1,-1])[::-1]]; tower=Polygon(np.r_[half,-half]).convex_hull; tower=Polygon(np.array(tower.exterior.coords)@rot(-22-(-90)).T+HUB)
    feet=unary_union([Polygon(p).buffer(0) for p in(AVE,MALL,DRUM)]+[tower]); lawns={k:PO(v).buffer(-.25).difference(unary_union([lanes.buffer(.35),under.buffer(.7),feet.buffer(1.)])) for k,v in LAWN.items()}
    for i,(x,y,a_,l,w) in enumerate(isles()): lawns[f'i{i}']=LineString([(x-np.cos(a_)*l/2,y-np.sin(a_)*l/2),(x+np.cos(a_)*l/2,y+np.sin(a_)*l/2)]).buffer(w/2).difference(unary_union([lanes.buffer(.5),feet.buffer(2.5)]))
    return dict(block=b,lanes=lanes.intersection(b.buffer(-.15)).difference(under).difference(feet),under=under,down=down,feet=feet,tower=tower,lawns={k:big(v) for k,v in lawns.items() if not v.is_empty and big(v).area>6})
def rot(d): a=np.radians(d); return np.array([[np.cos(a),-np.sin(a)],[np.sin(a),np.cos(a)]])
@functools.lru_cache(None)
def isles():
    """planted islands between the buildings and the pavements of the two great roads: middle, direction, length, width"""
    o=[]
    for P,off,l,w,gap in(([(55.7,135.5),(172.7,185.)],10.8,15.,4.6,5.5),([(192.,192.),(226.,211.)],9.,13.,4.2,5.),([(-37.8,93.9),(18.8,118.2)],10.8,14.,4.6,5.5)):
        p,q=np.array(P[0]),np.array(P[1]); d=(q-p)/np.hypot(*(q-p)); n=np.array([-d[1],d[0]]); L=np.hypot(*(q-p))
        for s in np.arange(l/2,L,l+gap+w*.5): c=p+d*s+n*off; o.append((*c,float(np.arctan2(d[1],d[0])),l-w,w))
    for x,y,a,l,w in((-74,76,58,12,5),(-87,54,76,15,5),(-95,33,88,14,5.5),(-92.5,12,-72,14,5.5),(-84,-10,-62,13,5.),(-72,-33,-63,15,5.5),(-62,-54,-63,12,5.),(-54,-35,-55,12,4.2),(-106,46,88,16,7),(-112,62,70,8,6)): o.append((x,y,np.radians(a),l,w))
    return o
def edged(g,p,z,mat,lite,h=.16,t=.22,rim=KERB):
    """lawn or bed with its stone edge"""
    sheet(g,p.buffer(-t*.8),lambda P:np.full(len(P),z+h-.03),mat,16. if lite else 7.,edge=9. if lite else 4.)
    if lite and p.area<90: return
    q=ccw(cut(p.simplify(.1),9. if lite else 4.)); q=np.r_[q,q[:1]]; n=len(q); kerb(g,q,np.full(n,z-.3),np.full(n,z+h),t,rim)
def westward(k,p):
    """bed of the pine walk: no stone round it, heaped earth under azaleas"""
    return k[0]=='i' and WEST.contains(p.centroid)
RISE=lambda d:.06+.50*(1-np.exp(-np.maximum(d,0)/.8))
def mound(g,p,lite):
    p=p.buffer(-.02); sheet(g,p,lambda P:RISE(shapely.distance(shapely.points(P),p.exterior)),'duff',12. if lite else 1.1,edge=6. if lite else 1.8)
def canopy(g,A,B,lite,sign=True):
    """roof over a door: a white lip that swells along its outer edge, a lit ceiling between white ribs, and broad legs that bend into it"""
    n=14 if lite else 46; a,b=spread(A,n),spread(B,n); w=np.hypot(*(b-a).T); u=(b-a)/np.maximum(w,.3)[:,None]; z0,z1=5.3,6.9; P=lambda t,z:np.c_[a+(b-a)*t[:,None] if np.ndim(t) else a+(b-a)*t,np.broadcast_to(z,n)]; rise=np.clip(w/5.5,0,1)
    zo=z0+(z1-z0)*rise; lip=[(0,0),(.30,.10),(.52,.38),(.55,.66),(.34,.95),(-.05,1.08)] if not lite else [(0,0),(.5,.45),(-.05,1.05)]
    grid(g,np.stack([np.c_[b+u*o,zo+h] for o,h in lip]),I[WHITE],smooth=True,rnd=.5,flip=True); grid(g,np.stack([np.c_[b-u*.05,zo+1.08],np.c_[a,np.full(n,z0+1.5)]]),I[WHITE],smooth=False,rnd=.5,flip=True)
    k=2 if lite else 6; T_=np.linspace(0,1,k); S_=np.stack([np.c_[a+(b-a)*t,z0+(zo-z0)*t**.7] for t in T_]); d=np.r_[0,np.cumsum(np.hypot(*np.diff(b,axis=0).T))]; grid(g,S_,I['ledline'],smooth=True,rnd=.5,flip=True)
    if lite: return
    for t in T_[1:-1]: q=np.c_[a+(b-a)*t,z0+(zo-z0)*t**.7-.06]; tube(g,q,.07,'sheetgrey',4,cap=False)
    for i in range(1,n-1): tube(g,[S_[j][i]-[0,0,.05] for j in range(k)],.055,'sheetgrey',4,cap=False)
    L=LineString(a)
    for s in np.arange(3.2,L.length-2,5.6):           # legs
        p=np.array(L.interpolate(s).coords[0]); q=np.array(L.interpolate(s+.1).coords[0]); d=(q-p)/np.hypot(*(q-p)); j=int(np.argmin(np.hypot(*(a-p).T))); o=u[j]; reach=min(2.6,w[j]*.6)
        if w[j]<2.2: continue
        prof=[(.75,0.,.95),(.75,2.2,.80),(.85,3.6,.78),(1.15,4.7,.9),(1.7,5.35,1.15),(reach,5.75,1.5)]; V=[]
        for r,z,h in prof: c=p+o*r; V.append([(*(c-d*h-o*.24),z),(*(c+d*h-o*.24),z),(*(c+d*h+o*.24),z-(.25 if z>4 else 0)),(*(c-d*h+o*.24),z-(.25 if z>4 else 0)),(*(c-d*h-o*.24),z)])
        grid(g,np.array(V),I[WHITE],smooth=False,rnd=.5)
def lampposts(S):
    """leaning bronze post of the square with a round lit head, and the tall lights of the roads"""
    m=M(); bar(m,(0,0,0),(.42,0,4.3),.13,'umberboard'); bar(m,(.38,0,4.05),(-.9,0,4.75),.07,'umberboard'); d=M(); lathe(d,[(.01,.10),(.44,.07),(.46,0),(.40,-.03)],18,I[WHITE]); d.add(np.array([(np.cos(t)*.40,np.sin(t)*.40,-.03) for t in np.arange(18)/18*2*np.pi])[::-1],[list(range(18))],None,I['ledline'],.5); m.merge(d,T((-.75,0,4.66),ry=np.radians(28))); S.lib['plazalamp']=('m',m)
    m=M(); lathe(m,[(.13,0),(.12,.3),(.085,3.),(.065,9.)],8,I['tubegrey']); t=np.linspace(0,1,7); tube(m,np.c_[2.1*t,0*t,9.+.75*np.sin(t*np.pi/2)],.05,'tubegrey',5); box(m,(2.3,0,9.7),(.75,.26,.10),0,I['sheetgrey'],rnd=.5); box(m,(2.3,0,9.645),(.55,.18,.02),0,I['ledline'],rnd=.5); S.lib['roadlight']=('m',m)
def _plaza(lite):
    S=H.Scene(); g=S.g('ground'); K=plan(); st=20. if lite else 9.; L_=unary_union(list(K['lawns'].values())); flat_=lambda z:(lambda P:np.full(len(P),z))
    rest=K['block'].difference(unary_union([K['feet'].buffer(-1.),K['lanes'],K['under'],L_.buffer(-.1)]))
    brick=rest.intersection(WEST); rim=unary_union([p for k,p in K['lawns'].items() if westward(k,p)]).buffer(.42); sheet(g,rest.difference(WEST),flat_(0.),PAVE,st*1.4,edge=10. if lite else 6.); sheet(g,brick.difference(rim),flat_(0.),'brickpave',st*1.4,edge=10. if lite else 6.); sheet(g,brick.intersection(rim),flat_(0.),'rawgranite',st*1.4,edge=10. if lite else 3.); sheet(g,K['lanes'],flat_(ROAD),'asphalt',st,edge=8. if lite else 4.)
    b=S.g('beds')
    for k,p in K['lawns'].items(): mound(b,p,lite) if westward(k,p) else edged(b,p,0.,'duff' if k[0]=='i' or k in('west','corner') else TURF,lite)
    q=ccw(cut(K['block'],10. if lite else 6.)); q=np.r_[q,q[:1]]; kerb(g,q,np.full(len(q),-1.4),np.full(len(q),.02),.3)
    for p in(K['lanes'].geoms if hasattr(K['lanes'],'geoms') else [K['lanes']]):
        for r in [p.exterior,*p.interiors]:
            q=ccw(cut(Polygon(r).simplify(.08),8. if lite else 4.))[::-1]; q=np.r_[q,q[:1]]
            if r is p.exterior: q=q[::-1][::1]
            lite or kerb(g,q,np.full(len(q),-.3),np.full(len(q),.02),.16)
    # the lane that goes down, between white walls
    w=S.g('walls'); z=ramp(DOWN,FALL); sheet(w,K['down'],lambda P:z(P),'asphalt',6. if lite else 2.4,edge=5. if lite else 2.); L=LineString(DOWN)
    for s in(1,-1):
        q=np.array(L.parallel_offset(3.3,'left' if s>0 else 'right',join_style=1).coords); q=q if Point(q[0]).distance(Point(DOWN[0]))<9 else q[::-1]; q=q[:] if lite else np.array([LineString(q).interpolate(t,True).coords[0] for t in np.linspace(0,1,30)]); u=np.array([L.project(Point(p),True) for p in q]); q=q[u<.86]; top=np.where(z(q)<-.5,1.05,np.clip(-z(q)*2,.1,1.05)); P=q[::-1] if s>0 else q; zl=z(q)-.2; along(w,P,zl[::-1] if s>0 else zl,top[::-1] if s>0 else top,.34,'panelwhite',cap=WHITE,ch=.06)
    c,n=np.array((84.6,-50.1)),np.array((-.87,-.49)); d=np.array([-n[1],n[0]]); w.add(np.array([(*(c-d*3.3),-5.8),(*(c+d*3.3),-5.8),(*(c+d*3.3),-.4),(*(c-d*3.3),-.4)]),[[0,1,2,3],[3,2,1,0]],None,I['inkmetal'],.5)
    for P in([(95.3,-46.2),(82.6,-37.4)],[(87.6,-54.),(75.6,-45.)]): along(w,P,[-.6,-.6],[.95,.95],.3,'panelwhite',cap=WHITE,ch=.05)
    along(w,spread([(106.5,-39.8),(104.6,-35.6),(101.,-31.6),(97.3,-27.7),(94.2,-25.1),(91.6,-23.4),(87.8,-21.7),(83.8,-20.9),(77.4,-22.2)],6 if lite else 18),-.2,.55,.3,'panelwhite',cap=WHITE,ch=.05)
    # canopies on both sides of the tower
    r=rot(180.); canopy(S.g('canopy'),CANOPY_IN,CANOPY_OUT,lite); canopy(S.g('canopy'),[HUB+r@(np.array(p)-HUB) for p in CANOPY_IN],[HUB+r@(np.array(p)-HUB) for p in CANOPY_OUT],lite)
    S.lib['plazacone']=('m',_cone(lite)); S.put('plazacone',[T((x,y,.1),rz=i,s=(k,k,k)) for i,(x,y,k) in enumerate(CONES)])
    if lite: return S
    lampposts(S); X=[(x,y,a) for x,y,a in((-20,-36,40),(-9,45,20),(-5,52,20),(14,48.8,-40),(30,55.6,-40),(70,37,-30),(48,66,120),(62.,92.5,90),(80.,95,90),(98.,91.6,70),(114,83,50),(124,73.5,40),(76.5,37.5,-45),(90,49,-45),(104,58.6,-45),(128.5,30,0),(122.5,3.,-20),(92,15,-40),(104,4,-40),(138,49.5,110),(158,58,110),(178,66.5,110),(198,75.3,110),(60,20,0),(-28,-52.5,35))]; S.put('plazalamp',[T((x,y,0),rz=np.radians(a)) for x,y,a in X if not K['lanes'].buffer(.3).contains(Point(x,y))])
    Y=[]
    for P,o in(([(-60,-86),(-92,-20)],180),([(-106,-8),(-128,32)],200),([(-76,99),(16,139)],113),([(28,145),(240,237)],113),([(114,-43),(300,68)],-62)):
        p,q=np.array(P[0],float),np.array(P[1],float); l=np.hypot(*(q-p)); Y+=[T((*(p+(q-p)*t),0),rz=np.radians(o)) for t in np.arange(8,l,27.)/l]
    S.put('roadlight',Y); hedge(S,K); azaleas(S,K); walkside(S,K); return S
def hedge(S,K):
    """low clipped bushes along the beds and seats of stone in the court"""
    g=S.g('beds'); R=np.random.default_rng(5); from steelmuseum import clump
    for i in range(3): clump(S,f'lottebush{i}',78,.115,(.52,.52,.36),(('boxsprig','sprig',.88),('boxsprig','sprig',.6),('redsprig','boxsprig',.75))[i],R)
    X={0:[],1:[],2:[]}
    for k,p in K['lawns'].items():
        e=p.buffer(-.75); e=big(e) if not e.is_empty else None
        if e is None or e.is_empty or westward(k,p): continue
        n=int(min(e.exterior.length*.95,120 if k!='great' else 190)*(1 if k[0]=='i' or k in('grove','north','corner','west','foot','bend') else .45)); u=np.sort(R.random(n))
        for t in u: x,y=e.exterior.interpolate(t,True).coords[0]; s=R.uniform(.8,1.25); X[int(R.choice(3,p=(.62,.26,.12)))].append(T((x+R.normal()*.12,y+R.normal()*.12,.30*s),rz=R.uniform(0,6.3),s=(s,s,s*.95)))
    for i,x in X.items(): S.put(f'lottebush{i}',x)
    for x,y,a in((60.5,58.,120),(56.2,66.,118),(74.,38.2,35),(86.5,47.6,33),(98.,56.2,33),(112.5,40.,45),(93.5,90.2,-20),(83.,93.6,-5),(8.,48.2,7),(20.,50.6,15)): box(g,(x,y,.23),(3.2,.55,.46),np.radians(a),I['rawgranite'],rnd=.5)
def azaleas(S,K):
    """beds of the pine walk filled to the edge: drifts of white azalea with a little magenta, clipped green bushes between them"""
    from steelmuseum import clump
    R=np.random.default_rng(9); N_=('white','pink','green'); X={(n,i):[] for n in N_ for i in range(2)}
    for i in range(2): clump(S,f'lottewhite{i}',60,.13,(.56,.56,.34),('bloomw','azaleasprig',.66),R); clump(S,f'lottepink{i}',56,.13,(.52,.52,.32),('bloomm','azaleasprig',.6),R); clump(S,f'lottegreen{i}',64,.14,(.58,.58,.36),('boxsprig','azaleasprig',.6),R)
    for k,p in K['lawns'].items():
        if not westward(k,p): continue
        x0,y0,x1,y1=p.bounds; q=p.buffer(-.24); o=R.random()*6
        for j,y in enumerate(np.arange(y0,y1,.74)):
            for x in np.arange(x0+(j%2)*.42,x1,.84):
                c=np.array((x,y))+R.normal(0,.10,2); P=Point(*c)
                if not q.contains(P): continue
                d=p.exterior.distance(P); w=np.sin(x*.52+o)+np.sin(y*.43+o*2)+.6*np.sin((x+y)*.9); n='green' if w<-1.05 or d>1.9 and R.random()<.4 else 'pink' if R.random()<.10 else 'white'; s=R.uniform(.88,1.18); X[n,int(R.integers(2))].append(T((*c,float(RISE(d))+.16*s),rz=R.uniform(0,6.3),s=(s,s,s*.95)))
        for s_ in np.arange(0,q.exterior.length,.62):       # the rim is closed with low bushes
            c=np.array(q.exterior.interpolate(s_).coords[0]); s=R.uniform(.72,.95); X['green' if R.random()<.28 else 'white',int(R.integers(2))].append(T((*c,float(RISE(p.exterior.distance(Point(*c))))+.10),rz=R.uniform(0,6.3),s=(s,s,s*.8)))
    for (n,i),x in X.items(): S.put(f'lotte{n}{i}',x)
def walkside(S,K):
    """white information posts that lean back a little on a steel foot, and dark benches beside the beds"""
    m=M(); t=np.radians(5.); W=np.eye(4); W[:3,1]=(0,np.cos(t),-np.sin(t)); W[:3,2]=(0,np.sin(t),np.cos(t))
    sd=[(-.40,.55),(-.40,2.30),(-.36,2.36),(.36,2.36),(.40,2.30),(.40,.95),(.30,.78),(.12,.60),(.02,.30),(0.,0.),(-.40,0.)]; n=len(sd); V=np.array([(x,y,z) for y in(-.13,.13) for x,z in sd])@W[:3,:3].T; m.add(V,[list(range(n)),list(range(n,2*n))[::-1]]+[[(i+1)%n,i,i+n,(i+1)%n+n] for i in range(n)],None,I['cleanwhite'],.5)
    for x0,x1,z0,z1,c in((-.31,.31,.72,2.02,'slatepanel'),(-.24,.10,1.62,1.90,'cleanwhite'),(-.24,.22,1.08,1.50,'panelwhite'),(-.24,.02,.82,.96,'cleanwhite'),(-.30,-.06,2.12,2.22,'inkmetal')): bump(m,W,x0,x1,z0,z1,.145 if c!='slatepanel' else .138,c,cap=False)
    for a,b in(((.06,0,0),(.34,0,.84)),((.34,0,0),(.34,0,.84)),((.34,0,.02),(.16,0,.56))): bar(m,a,b,.06,'tubegrey')
    S.lib['infopost']=('m',m); m=M(); box(m,(0,0,.42),(1.9,.46,.07),0,I['umberboard'],rnd=.5); [box(m,(s*.82,0,.20),(.10,.42,.40),0,I['inkmetal'],rnd=.5) for s in(-1,1)]; S.lib['walkbench']=('m',m)
    S.put('infopost',[T((x,y,0),rz=np.radians(34.),s=(.8,1.,1.04)) for x,y in((-84.7,-21.4),(-86.,-21.8),(-87.3,-22.2))]); B=[]
    for (x,y,a_,l,w),f in(((-84,-10,np.radians(-62),13,5.),(-.15,.30)),((-92.5,12,np.radians(-72),14,5.5),(-.2,.25)),((-95,33,np.radians(88),14,5.5),(0.,))):
        d=np.array([np.cos(a_),np.sin(a_)]); o=np.array([-d[1],d[0]]); o=o if o[0]>0 else -o; B+=[T((*(np.array((x,y))+d*l*k+o*(w/2+.95)),0),rz=a_) for k in f]
    S.put('walkbench',B)
def plaza(): c=np.array((40.,20.)); F,_,P=centred(c,_plaza(False),_plaza(True),[pt('lottecanopy',24.,-43.4,7.2,(0,-1.,0)),pt('lottelawn',200.,45.,.2,(0,0,1.))]); return F,None,P
# ---------------------------------------------------------------- trees
def _pine(lite,seed,h=11.):
    """red pine as they stand in the beds of the square: bare leaning trunk, a few crooked limbs in the upper third, flat clouds of needles"""
    from drive import fan,rod,branch
    m=M(); R=np.random.default_rng(seed+410); lean=(.9,1.6,.5,2.2)[seed%4]; t=np.linspace(0,1,9); P=np.c_[lean*(1.5*t-.6*t*t)+.2*np.sin(t*5+seed),.3*np.sin(t*4.2+seed*2),-.2+h*.93*t]; q=.17*(1-.66*t); q[0]*=1.4
    if lite: [rod(m,P[a],P[b],q[a],'bogwood' if a<4 else 'flakebark',4) for a,b in((0,3),(3,6),(6,8))]
    else: branch(m,P[:5],q[:5],7,'bogwood',.12,seed); branch(m,P[4:],q[4:],6,'flakebark',.06,seed+1)
    n=9 if lite else 15
    for i in range(n):
        k=.42+.57*(i+.5)/n; p=np.array([np.interp(k,t,P[:,j]) for j in range(3)]); a=i*2.399+seed+R.normal()*.35; l=h*(.34*(1-k)+.10)*R.uniform(.75,1.25); o=np.array([np.cos(a),np.sin(a),0]); s_=np.array([-o[1],o[0],0]); u=np.linspace(0,1,2 if lite else 4)[:,None]; B=p+o*l*u+[0,0,l*.2]*u-[0,0,l*.12]*np.sin(np.pi*u)+s_*np.sin(u*5+i)*l*.07; w=np.interp(u[:,0],[0,1],[.06,.018])*(1.5-k)
        if not lite: branch(m,B,w,4,'flakebark',0.,seed+i)
        for c,d in(((B[-1],1.15),) if lite else ((B[-1],1.),(B[-1]*.5+p*.5+s_*l*.26+[0,0,.2],.85),(B[-1]*.6+p*.4-s_*l*.28+[0,0,.14],.85))):
            rr=(.46+.17*l)*d
            for _ in range(13 if lite else 27): b=R.uniform(0,6.283); s=np.sqrt(R.random()); fan(m,c+[np.cos(b)*s*rr,np.sin(b)*s*rr,.34*(1-s*s)*R.uniform(.2,1.)],(np.cos(b)*s*.9,np.sin(b)*s*.9,.75),(.46 if lite else .25)*R.uniform(.8,1.2),R)
    return m
def pines(at,seed=0):
    """grove of pines. at: [x, y, z of the foot, turn in degrees, size]"""
    def make(lite):
        S=H.Scene()
        for k in range(4): S.lib[f'plazapine{k}']=('m',_pine(lite,seed+k))
        [S.put(f'plazapine{i%4}',[T((x,y,z),rz=np.radians(a),s=(k,k,k))]) for i,(x,y,z,a,k) in enumerate(at)]; return S
    return make(True),make(False),[]
def _cone(lite,h=4.2):
    """evergreen clipped to a tall cone"""
    from drive import fan
    m=M(); R=np.random.default_rng(3); lathe(m,[(.09,0),(.08,.5)],6,I['flakebark']); lathe(m,[(.05,.35),(.84,.5),(.74,1.1),(.40,2.6),(.02,h-.1)],9 if lite else 14,I['hedgegreen'],smooth=True)
    for _ in range(60 if lite else 520): z=.45+(h-.5)*R.random()**1.35; a=R.uniform(0,6.283); q=.88*(1-(z-.4)/(h-.35)); fan(m,(np.cos(a)*q,np.sin(a)*q,z),(np.cos(a),np.sin(a),.35),(.34 if lite else .17)*R.uniform(.8,1.2),R)
    return m
# ---------------------------------------------------------------- lake side
DECK=[(22.,-290.),(49.6,-327.2),(99.,-280.),(81.2,-251.6)]
def _bridge(lite):
    """road bridge over the channel between the two lakes: a wide deck on shallow arched trusses, curved white wing walls, a red walk under it on both banks"""
    S=H.Scene(); g=S.g('b'); A,B,C,D=(np.array(p) for p in DECK); W=-6.4; n=9 if lite else 27; t=np.linspace(0,1,n); up=lambda s:.75*np.sin(np.pi*s)
    l=np.array([A+(B-A)*s for s in t]); r=np.array([D+(C-D)*s for s in t]); d_=(B-A)/np.hypot(*(B-A)); n_=np.array([-d_[1],d_[0]]); wide=lambda o:((D-A)@d_*o/((D-A)@n_),(B-A)@d_+((C-B)@d_)*o/((C-B)@n_))
    def on(o,s=t,h=.02): a,b=wide(o); return np.c_[A+n_*o+d_*(a+(b-a)*np.asarray(s))[:,None],up(np.asarray(s))+h]       # points at the distance o from the western edge of the deck
    def band(o0,o1,mat,h=.02,m=2): Q=np.array([on(o,h=h) for o in np.linspace(o0,o1,m)]); grid(g,Q,I[mat],uv=Q[:,:,:2],smooth=True,rnd=.5,flip=True)
    def paint(o,mat,h=.075,dash=False):
        L_=np.diff(wide(o))[0]
        for s0,s1 in([(x/L_,min(x+3.,L_)/L_) for x in np.arange(1.,L_-1,8.)] if dash else [(0,1)]): s=np.linspace(s0,s1,2 if dash else n); g.add(np.r_[on(o-h,s,.045),on(o+h,s,.045)],[[i,i+1,i+1+len(s),i+len(s)] for i in range(len(s)-1)],None,I[mat],.5)
    band(3.4,47.4,ROADWAY,m=4); [band(x,y,PAVE,.17) for x,y in((0.,3.4),(47.4,52.),(59.,(D-A)@n_))]; band(52.,59.,TURF,.24)
    for o in(3.4,47.4): q=np.array([on(o,h=.02),on(o,h=.17)]); grid(g,q if o<9 else q[::-1],I[KERB],smooth=False,rnd=.5,flip=True)
    for o,m_ in((5.05,WHITE),(20.75,'boomyellow'),(24.76,'boomyellow'),(25.04,'boomyellow'),(29.85,'boomyellow'),(45.55,WHITE)): paint(o,m_,.09)
    for o in(21.3,28.5): paint(o,'bluepaint',.10)
    if not lite: [paint(x+16.4/5*k,WHITE,.08,True) for x in(4.7,29.5) for k in(1,2,3,4)]
    for k_ in range(3): S.lib[f'deckpine{k_}']=('m',_pine(lite,70+k_))
    for i,s in enumerate(np.linspace(.12,.88,6)): x,y,z=on(55.5+1.1*(-1)**i,[s],.22)[0]; q=(.72,.86,.66,.8,.75,.7)[i]; S.put(f'deckpine{i%3}',[T((x,y,z),rz=i*2.1,s=(q,q,q))])
    for s,(P,Q_) in enumerate(((l,r),(r,l))):        # both faces
        o=(P-Q_); o/=np.hypot(*o.T)[:,None]; e=lambda a,z:np.c_[P+o*a,up(t)+z]; f=s==0
        grid(g,np.array([e(-4.2,.03),e(-4.2,.16),e(-.3,.16)]),I['redpaver'],smooth=False,rnd=.5,flip=not f)
        grid(g,np.array([e(.1,-1.0),e(.35,-.9),e(.35,-.15),e(.1,.2),e(-.3,.2)]),I[WHITE],smooth=False,rnd=.5,flip=f)      # edge beam
        bot=lambda a:np.c_[P+o*a,-3.1+2.05*np.sin(np.pi*t)**.8]
        b=bot(-.2); 
        for p,q in zip(b[:-1],b[1:]): bar(g,p,q,.42,WHITE)
        for i in range(0,n-1,1 if lite else 2):
            a0,a1=e(-.2,-.9)[i],e(-.2,-.9)[min(i+1,n-1)]; b0,b1=b[i],b[min(i+1,n-1)]; bar(g,b0,a1,.26,WHITE); lite or (bar(g,a1,b[min(i+2,n-1)],.26,WHITE),bar(g,a0,b0,.18,WHITE))
        tube(g,e(0,1.25),.045,'tubegrey',4,cap=False); grid(g,np.array([e(.02,.28),e(.02,1.1)]),I['mintglass'],uv=np.array([np.c_[t*22,0*t],np.c_[t*22,0*t+1]]),smooth=False,rnd=.5,flip=f)
        if not lite: [bar(g,e(0,.2)[i],e(0,1.25)[i],.06,'tubegrey') for i in range(n)]
    under=np.array([np.c_[l,up(t)-1.2],np.c_[r,up(t)-1.2]]); grid(g,under,I['seamgrey'],smooth=False,rnd=.5,flip=True)
    # abutments, piers, walks and curved wing walls
    for P,Q_,s in((A,D,1),(B,C,-1)): along(g,[P,Q_] if s<0 else [Q_,P],[W-1]*2,[.1,.1],1.2,'concrete',cap=None)
    for s in(.30,.72):
        for v in np.linspace(.06,.94,3 if lite else 8): p=l[0]+(l[-1]-l[0])*s; q=r[0]+(r[-1]-r[0])*s; c=p+(q-p)*v; box(g,(*c,(W-1.2)/2-.6),(1.1,1.6,-(W-1.2)-1.2+.0),np.radians(-37),I['concrete'],rnd=.5)
    for a,b_,s in((A,D,1),(B,C,-1)):
        d=(B-A)/np.hypot(*(B-A))*s; q=np.array([a,b_,b_+d*6.5,a+d*6.5]); q=q if area(q)>0 else q[::-1]; g.add(np.c_[q,np.full(4,W+.75)],[[0,1,2,3]],[q.tolist()],I['rosepanel'],.5); along(g,[a+d*6.5,b_+d*6.5] if s<0 else [b_+d*6.5,a+d*6.5],[W-1.]*2,[W+.8]*2,.4,'concrete',cap=WHITE)
    for c,dr,s in((A,(-.83,-.25),1),(B,(.1,-1.),-1),(D,(.35,.93),-1),(C,(.97,-.05),1)):
        m=7 if lite else 15; v=np.linspace(0,1,m); dr=np.array(dr)/np.hypot(*dr); side=np.array([-dr[1],dr[0]])*s; q=np.array([c+dr*(13.*x)+side*(4.5*x*x) for x in v]); z1=.25+(W+1.9-.25)*(v**1.6); P,zz=(q,z1) if s>0 else (q[::-1],z1[::-1]); along(g,P,np.full(m,W-.8),zz,.45,'panelwhite',cap='paleaqua',ch=.16)
    return S
def bridge(): c=np.mean(DECK,0); return centred(c,_bridge(True),_bridge(False),[pt('lakebridge',34.,-310.,-.3,(-.8,-.6,0))])
PAV=[(142.7,-74.8),(199.6,-48.8),(204.9,-60.2),(148.,-86.2)]
def _pavilion(lite):
    """long low house on the bank of the lake: red-brown frame, glass, a deck in front of it under white awnings"""
    S=H.Scene(); g=S.g('p'); W,l=face(PAV[3],PAV[2],z=-2.6); R='rosepanel'; BR='burntbrick'
    for x0,x1 in((0.,34.5),(39.,l)):
        quad(g,W,(x0,7.,0),(x1,7.,0),(x1,7.,4.4),(x0,7.,4.4),BR); glaze(g,W,x0+.5,x1-.5,.2,3.5,'coatedglass',1.6,3.3,6.6); bump(g,W,x0-.6,x1+.6,3.5,4.5,2.2,BR,y=7.); box(g,(0,0,0),(1,1,1),0,I[BR],rnd=.5,T=W@T(((x0+x1)/2,9.8,4.55),s=(x1-x0+1.2,7.6,.24))); quad(g,W,(x1,12.4,0),(x0,12.4,0),(x0,12.4,4.4),(x1,12.4,4.4),BR)
        for x,s in((x0,-1),(x1,1)): P=[(x,7.,0),(x,12.4,0),(x,12.4,4.4),(x,7.,4.4)]; quad(g,W,*(P if s>0 else P[::-1]),BR)
        box(g,(0,0,0),(1,1,1),0,I['deckwood'],rnd=.5,T=W@T(((x0+x1)/2,2.6,-.2),s=(x1-x0+2.,9.,.4))); bump(g,W,x0-1.,x1+1.,-3.4,-.35,.05,BR,y=-1.8)
        m=int((x1-x0)/5.4); h=(x1-x0)/m
        for i in range(m):       # awnings
            a,b=x0+h*i+.15,x0+h*(i+1)-.15; V=np.array([(a,-.6,2.55),(b,-.6,2.55),(b,4.9,3.35),(a,4.9,3.35)])@W[:3,:3].T+W[:3,3]; g.add(V,[[0,1,2,3],[3,2,1,0]],None,I[WHITE],.5)
            if lite: continue
            for x in(a,b): bar(g,np.array((x,-.5,0))@W[:3,:3].T+W[:3,3],np.array((x,-.5,2.55))@W[:3,:3].T+W[:3,3],.08,'umberboard')
            for y in(.6,2.6): c=np.array(((a+b)/2,y,0))@W[:3,:3].T+W[:3,3]; box(g,(*(c+[0,0,.72]),),(1.5,.8,.06),np.radians(24.6),I['deckwood'],rnd=.5); [box(g,(*(c+np.array([dx*W[0,0],dx*W[1,0],.22])),),(.45,.45,.44),np.radians(24.6),I['umberboard'],rnd=.5) for dx in(-1.15,1.15)]
        if not lite:
            tube(g,[np.array((x,-1.7,1.05))@W[:3,:3].T+W[:3,3] for x in(x0-.9,x1+.9)],.03,'blackmetal',5); [bar(g,np.array((x,-1.7,0))@W[:3,:3].T+W[:3,3],np.array((x,-1.7,1.05))@W[:3,:3].T+W[:3,3],.04,'blackmetal') for x in np.arange(x0-.9,x1+1.,1.45)]
    return S
def pavilion(): c=np.mean(PAV,0); return centred(c,_pavilion(True),_pavilion(False),[])
def _tip():
    """southern end of the island in the lake: a low green shelf that slopes down to the water, bushes along its rim"""
    from steelmuseum import clump
    S=H.Scene(); g=S.g('a'); P=[(-266,-445),(-259,-454.5),(-243,-460),(-218,-463),(-192,-462),(-166,-457.5),(-149,-451),(-143,-445)]; L=LineString(P); q=np.array([L.interpolate(t).coords[0] for t in np.arange(0,L.length,6.)]+[P[-1]]); top=-1.02; R=np.random.default_rng(8)
    sheet(g,Polygon(P).buffer(.3),lambda Q:np.full(len(Q),top),TURF,8.,edge=6.); m=np.gradient(q,axis=0); m=np.c_[m[:,1],-m[:,0]]/np.hypot(*m.T)[:,None]*-1; m*=np.sign(((q-[-205,-400])*m).sum(1))[:,None]; w=1+.18*np.sin(np.arange(len(q))*1.9)
    G=np.array([np.c_[q+m*(x*w)[:,None],np.full(len(q),z)] for x,z in((0.,top),(1.6,top-.5),(4.4,-3.7),(7.4,-6.7))]); grid(g,G,I[TURF],uv=G[:,:,:2]-np.round(G[:,:,:2].mean((0,1))/16)*16,smooth=True,rnd=.5)
    for i in range(3): clump(S,f'tipbush{i}',70,.20,(1.05,1.05,.75),(('boxsprig','boxsprig',1.),('boxsprig','sprig',.9),('boxsprig','redsprig',.85))[i],R)
    X={0:[],1:[],2:[]}
    for _ in range(210): i=int(R.integers(len(q)-1)); u,x=R.random(),R.uniform(.2,5.); p=q[i]+(q[i+1]-q[i])*u+m[i]*x; s=R.uniform(.7,1.5); X[int(R.integers(3))].append(T((*p,float(np.interp(x,[0,1.6,4.4,7.4],[top,top-.5,-3.7,-6.7]))+.3*s),rz=R.uniform(0,6.3),s=(s,s,s)))
    for i,x in X.items(): S.put(f'tipbush{i}',x)
    for k in range(4): S.lib[f'tippine{k}']=('m',_pine(True,60+k))
    for i,x in enumerate(np.linspace(-250,-160,9)): s=R.uniform(.6,.95); S.put(f'tippine{i%4}',[T((x+R.normal()*2,-452.5-4.*np.sin((x+264)/118*np.pi)*R.uniform(.2,1.),top),rz=R.uniform(0,6.3),s=(s,s,s))])
    return S
def tip(): return (centred((-204.,-447.),_tip(),H.Scene(),[])[0],None,[])
def lake(rings,holes=(),level=0.):
    """one sheet of still water over a lake, so that it looks the same on both sides of the edge of the detailed square. rings: its outlines; holes: islands"""
    S=H.Scene(); g=S.g('pond'); q=unary_union([Polygon(r).buffer(0) for r in rings]).difference(unary_union([Polygon(h).buffer(0) for h in holes]) if len(holes) else Polygon()); sheet(g,q,lambda P:np.full(len(P),float(level)),'water',34.,edge=22.); return S,None,[]
def outerbank(ring,lake,heights,step,origin,foot):
    """land beside a lake beyond the detailed square: it climbs from the water, whose height is foot, to the heights of a coarse grid. heights: rows from south to north; step: its steps east and north; origin: its south-western corner"""
    from scipy.interpolate import RegularGridInterpolator as RGI
    Z=np.array(heights,float); f=RGI((origin[1]+step[1]*np.arange(Z.shape[0]),origin[0]+step[0]*np.arange(Z.shape[1])),Z,bounds_error=False,fill_value=None); W=Polygon(lake).buffer(0); S=H.Scene(); g=S.g('b')
    def z(P): d=shapely.distance(shapely.points(P[:,0],P[:,1]),W); k=np.clip(d/18.,0,1); k=k*k*(3-2*k); return foot+(f(np.c_[P[:,1],P[:,0]])-foot)*k-.8*(d<=1e-6)
    sheet(g,Polygon(ring).buffer(0).difference(W.buffer(-2.)),z,TURF,16.,edge=8.); return S,None,[]
def slabcourt(ring,hole,heights,step,origin):
    """paved ground round a building across the road; heights: rows from south to north, step metres apart"""
    from scipy.interpolate import RegularGridInterpolator as RGI
    Z=np.array(heights,float); f=RGI((origin[1]+step*np.arange(Z.shape[0]),origin[0]+step*np.arange(Z.shape[1])),Z,bounds_error=False,fill_value=None); p=Polygon(ring).buffer(0).difference(Polygon(hole).buffer(-.4)); S=H.Scene(); g=S.g('b'); sheet(g,p,lambda P:f(np.c_[P[:,1],P[:,0]]),PAVE,9.,edge=6.)
    for r in Polygon(ring).buffer(0),: q=ccw(cut(Polygon(r.exterior),6.)); q=np.r_[q,q[:1]]; h=f(q[:,::-1]); kerb(g,q,h-.7,h+.01,.2)
    return S,None,[]
MAKE=dict(slabcourt=slabcourt,lakesheet=lake,outerbank=outerbank,islandtip=tip,lottepines=pines,lotteplaza=plaza,lakebridge=bridge,lakepavilion=pavilion)
