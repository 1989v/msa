import sys,os; sys.path.insert(0,os.environ['S']); sys.path.insert(0,os.environ['T'])
from regionkit import *
import numpy as np, land, sc_land as G, importlib
from shapely.geometry import Polygon,LineString,Point
from shapely.ops import unary_union
W0=G.WATER; LAT,LON,R=34.928151,127.507368,450
# ---- the ground round the lake: level by the water, running out into the lie of the land
ax=-450+12*np.arange(76); rel=land.Relief(LAT,LON,R,[],[],[],False); EX,NY=np.meshgrid(ax,ax,indexing='ij'); NAT=rel.at(EX,NY)
lake=Polygon(G.LAKE).buffer(0); BROOK=[(-205,132),(-170,127.6),(-152,127.4),(-141,128.6),(-122,128.6),(-108,127.6),(-99,124.6),(-89,121.6),(-81,118.4),(-71,112.4),(-64,109),(-52,102.6),(-60,97.6),(-66,101.4),(-84,99.6),(-102,98.6),(-111,99.6),(-123,101.8),(-142,108.6),(-156,116.6),(-162,120.6),(-167,122),(-194,125.6),(-205,128.4)]
ISLET=[(-151,123.4),(-138,124.6),(-126,124.6),(-110,123.4),(-100,121.4),(-86,116.4),(-77,111.4),(-69,107.4),(-69,105.8),(-78,104.4),(-97,103.4),(-115,104.4),(-125,106.4),(-140,112.4),(-147,115.6)]
near=unary_union([lake,Polygon(BROOK).buffer(0),Polygon(G.WEST).buffer(0),Polygon(G.SOUTHR).buffer(0)]); ease=lambda t:(lambda c:c*c*(3-2*c))(np.clip(t,0,1)); EDGE=G.SHORE+W0
fr=np.array([-55.,26.]); fa=np.radians(17.7); fu=np.array([-np.cos(fa),-np.sin(fa)]); fv=np.array([fu[1],-fu[0]])   # the axis of the French garden, from the fountain up to the house; fv to the right of who looks at the house
F=lambda a,b:[round(float(x),2) for x in fr+fu*a+fv*b]
DIST=np.array([[near.distance(Point(x,y)) for y in ax] for x in ax]); Zg=EDGE+.05+(NAT-EDGE-.05)*ease((DIST-26)/40)
def garden(x,y): d=np.array([x,y])-fr; return d@fu,d@fv
for i,x in enumerate(ax):   # the three terraces of the French garden stand on ground that rises with them
    for j,y in enumerate(ax):
        a,b=garden(x,y); k=ease((34-abs(b))/12)*ease((a+6)/8)*ease((112-a)/12)
        if k>0: Zg[i,j]+=(np.interp(a,[-4,14,22,42,54,74,100],[-.25,-.2,.35,.45,1.05,1.15,1.3])-Zg[i,j])*k
GARDENS=[(Polygon([(-34,126),(40,128),(44,139),(128,166),(132,196),(126,214),(98,215),(40,207),(-20,202),(-36,180)]),.42)]
for q,h in GARDENS:
    for i,x in enumerate(ax):
        for j,y in enumerate(ax): k=1-ease((q.distance(Point(x,y))-4)/22); Zg[i,j]+=(h-Zg[i,j])*k
pins=[[int(ax[i]),int(ax[j]),round(float(Zg[i,j]),2)] for i in range(76) for j in range(76) if DIST[i,j]<66 or (abs(garden(ax[i],ax[j])[1])<34 and -6<garden(ax[i],ax[j])[0]<112) or any(q.distance(Point(ax[i],ax[j]))<27 for q,_ in GARDENS)]
def drawn(x,y):
    i=int(np.clip((x+450)//12,0,74)); j=int(np.clip((y+450)//12,0,74)); u,w=(x-ax[i])/12,(y-ax[j])/12; a,b,c,d=Zg[i,j],Zg[i+1,j],Zg[i+1,j+1],Zg[i,j+1]; return a+u*(b-a)+w*(c-b) if u>=w else a+u*(c-d)+w*(d-a)
works=[]
def put(id,name,make,at,args,turn=0,z=0.,**k): works.append(dict(id=id,name=name,make=make,at=[round(float(v),2) for v in at],turn=turn,z=round(float(z),2),args=args,**{**dict(clear=False),**k}))
# ---- the hills
def sampler(X,Y,Z):
    from scipy.interpolate import RectBivariateSpline; f=RectBivariateSpline(X,Y,Z); return lambda x,y:float(f.ev(x,y))
HILL={}
def hill(id,name,at,ring,XYZ,ways,floors,shore=(),edge=None,cell=1.6,ribs=None,r=None):
    X,Y,Z=XYZ; HILL[id]=(Polygon(ring).buffer(0),sampler(X,Y,Z)); c=np.array(at,float); rr=[]
    for i,(x,y) in enumerate(ring): h=edge if edge is not None else None; on=min((Point(x,y).distance(LineString(s)) for s in shore),default=99)<.9; rr.append([round(x-c[0],2),round(y-c[1],2),round(h if h is not None else (EDGE if on else drawn(x,y)),2)])
    lp=lambda q:[[round(float(x)-c[0],2),round(float(y)-c[1],2)] for x,y in q]
    args=dict(ring=rr,field=dict(x=round(float(X[0]-c[0]),2),y=round(float(Y[0]-c[1]),2),step=float(X[1]-X[0]),z=((Z+W0)*100).round().astype(int).tolist()),ways=[dict(line=[[round(float(p[0])-c[0],2),round(float(p[1])-c[1],2),round(float(p[2])+W0,2)] for p in l],w=w,soft=s,**({'verge':v[0]} if v else {})) for l,w,s,*v in ways],floors=[{**f,**({'ring':lp(f['ring'])} if 'ring' in f else {})} for f in floors],cell=cell)
    if ribs: args['field']['ribs']=ribs
    put(id,name,'grounds',at,args)
TILE=(.224,.068); walk=lambda **k:dict(mat='whitewalk',tile=list(TILE),own=True,**k)
def band(l,a,b):
    """a strip along the shore between two distances from it"""
    A,B=G.inset(l,a),G.inset(l,b); return [*A,*B[::-1]]
def way(i,l,w,n=1):
    import mounds; L=mounds.Way(l,w/2).long; return [walk(way=i,w=w,**{'from':round(L*k/n,2),'to':round(L*(k+1)/n,2)}) for k in range(n)]
ring,F_=G.isle(); hill('sc-bonghwa','봉화언덕',(104,40),ring,F_,[(G.P,1.4,1.3,.05),(G.Q,1.4,1.3,.05)],[*way(0,G.P,1.3,3),*way(1,G.Q,1.3,2),walk(ring=G.SUMMIT)],edge=round(.95+W0,2),cell=1.0)
sh=G.shore((-50.5,-137.2),(-52.5,87.7)); cut=[p for p in sh if p[1]>-95 or True]; XYZ=G.west()
TAIL2=[(-38,-103,3.7),(-31,-100.5,2.6),(-22,-97,1.4),(-15,-93,.8)]
hill('sc-inje','인제언덕 · 난봉언덕',(-20,-20),G.WEST,XYZ,[(G.INJE,2.4,2.),(G.NAN,1.5,1.6),(TAIL2,1.2,1.2)],[walk(ring=band(G.LAKE[1:G.LAKE.index((-20.0,25.9))+1],.42,2.3)),walk(ring=band(G.LAKE[G.LAKE.index((-28.7,40.3)):G.LAKE.index((-52.5,87.7))+1],.42,2.2)),walk(ring=[*G.inset(G.LAKE[G.LAKE.index((-20.0,25.9)):G.LAKE.index((-28.7,40.3))+1],.42),(-30.8,40.4),(-31.8,35.5),(-35.3,30),(-35.3,26),(-32.6,23.3),(-27,22.4),(-19.6,23.6)]),*way(0,G.INJE,2.4,1),walk(ring=G.INJE_TOP),*way(1,G.NAN,1.6),walk(ring=G.circ(-47,61.6,2.5)),*way(2,TAIL2,1.1)],shore=[sh],cell=1.35,ribs=[2.15,.17,2.6+W0,12.4+W0])
se=G.shore((213.4,-55.9),(-44.3,-142.8)); XYZ=G.south()
GROVE=[(24,-103.8,4.),(14,-112,3.2),(7,-121,2.4),(2,-132,1.8),(-.5,-143,1.5),(5,-152,1.3),(16,-158,1.2),(30,-159.6,1.2),(44,-156,1.3),(56,-147,1.5),(68,-137,1.7),(78,-129.5,1.9),(88,-120.6,2.2)]
LINK=[(59,-159,1.),(66,-149.5,1.3),(74,-137,1.7),(80,-128.5,2.)]; FL=[(146,-112,1.5),(141,-118.7,2.6),(133,-124.6,5.),(123,-129.3,7.8)]; FR=[(155,-108,1.5),(163,-107.8,3.2),(171,-105,5.6),(177.3,-101.3,7.9)]; CROSS=[(110,-113.6,1.75),(120,-114.2,1.6),(132,-113.6,1.5),(143,-112.7,1.45)]; RIM=[(193,-67.4,1.3),(187.6,-67.6,1.4),(182.6,-71.6,1.4),(177.6,-79.5,1.4),(172.6,-90,1.4),(167.4,-98.6,1.4),(161,-104.8,1.4),(155.5,-107.6,1.4)]; SPUR=[(125,-47.8,.8),(128.6,-59,1.),(131.6,-69.5,1.2)]
RILL=[(113.5,-55.5),(117,-58.2),(123,-64.6),(129,-70.4),(131.6,-74.2),(133,-81),(136.6,-85.6),(140.4,-87.2),(145,-86.2),(149.4,-87.6),(152.6,-90.8),(152.6,-96),(150.4,-103)]; rill=[list(p) for p in LineString(RILL).buffer(.95,cap_style='flat').exterior.coords][:-1]; BLUE=[(151.4,-95),(154.2,-95.6),(153.9,-101),(156.2,-107.6),(151.5,-109.6),(145.4,-111.6),(148.2,-104),(150,-98.6)]
CRES=[(199.2,-67.6),(197.6,-63),(195,-59),(190.5,-56.3),(184.5,-55.5),(179.6,-57),(175,-61.6),(169.4,-68.4),(165.4,-73),(167.6,-75),(174.6,-67.4),(180,-62),(185,-60.2),(189.6,-61),(193.4,-64),(195,-67.9)]
hill('sc-haeryong','해룡언덕 · 앵무언덕 · 순천만언덕',(78,-106),G.SOUTHR,XYZ,[(G.HAE,2.4,2.),(G.LOW,2.,1.8),(G.FAN,2.2,1.8),(G.ANG,1.9,1.6),(G.SOUTH,1.8,1.6),(G.LAND,1.8,1.6),(GROVE,1.6,1.6),(LINK,1.5,1.4),(FL,1.6,1.2),(FR,1.6,1.2),(CROSS,1.2,1.4),(RIM,1.4,1.4),(SPUR,1.5,1.4)],
 [walk(ring=band(G.LAKE[G.LAKE.index((208.5,-39.9)):G.LAKE.index((-44.3,-142.8))],.42,2.3)),walk(ring=[*G.inset(G.LAKE[G.LAKE.index((213.4,-55.9)):G.LAKE.index((208.5,-39.9))+1],.42),(206.6,-41.4),(209.2,-45.6),(210.8,-50.9),(210.9,-55.4),(209,-59.4)]),
 *way(0,G.HAE,2.5),walk(ring=G.HAE_TOP),*way(1,G.LOW,2.,2),*way(2,G.FAN,2.1,2),*way(3,G.ANG,1.9),walk(ring=G.circ(147.5,-60,4.1)),*way(4,G.SOUTH,1.8),walk(ring=CRES),*way(5,G.LAND,1.8),*way(6,GROVE,1.5),*way(7,LINK,1.4),*way(8,FL,1.6),*way(9,FR,1.6),*way(10,CROSS,1.1),*way(11,RIM,1.4),*way(12,SPUR,1.4),
 dict(ring=rill,mat='tealdeck',tile=list(TILE),own=True),dict(ring=BLUE,mat='tealdeck',tile=list(TILE),own=True),dict(ring=G.circ(111.6,-52.4,4.0),mat='pavewash',tile=list(TILE),own=True)],shore=[se],cell=1.8,ribs=[2.6,.15,3.6+W0,12.2+W0])
def on(x,y):
    for p,f in HILL.values():
        if p.contains(Point(x,y)): return f(x,y)+W0
    return drawn(x,y)
L3=lambda l,o,dz=0.:[[round(float(x)-o[0],2),round(float(y)-o[1],2),round(on(x,y)+dz,2)] for x,y in l]
# ---- stones, seats and hedges on the hills
def ringed(q,n,k=0): l=LineString([*q,q[0]]); return [(l.interpolate(l.length*(i+k)/n),l.interpolate(l.length*(i+k)/n+.1)) for i in range(n)]
r=np.random.default_rng(4); st=[]
for a,b in ringed([tuple(p) for p in Polygon(G.SUMMIT).buffer(-.35).exterior.coords][:-1],22): st.append([round(a.x-95,2),round(a.y-39,2),round(14.0+W0,2),round(float(r.uniform(1.05,2.0)),2),round(float(r.uniform(.6,1.05)),2),round(float(np.degrees(np.arctan2(b.y-a.y,b.x-a.x))),1)])
put('sc-stones','','standing',(95,39),dict(at=st,part=[['bonghwa',0,0,14.2+W0],['seondol',*st[3][:2],st[3][2]+1.2]]),keep=150)
HEDGE=[[(-11,-21.6),(-15,-18.9),(-18.9,-14.4),(-20,-9),(-17.8,-3.9),(-13.2,-1.6),(-8.6,-2.9),(-4.4,-6.9)],[(75,-84.6),(80,-88.1),(86,-89.8),(91.5,-89),(95,-85.8),(94.5,-81.5),(92,-78.6)],[(143.6,-57.2),(142.6,-60.4),(144,-64),(147.6,-65.2),(151.4,-63.6),(153,-60.2)],[(-48.6,64.6),(-50.3,61.6),(-48.4,58.5),(-45,58.9),(-43.7,61.8)]]
hedges=[dict(line=[[x,y,round(on(x,y),2)] for x,y in l],w=.8,h=1.0) for l in HEDGE]+[dict(line=[[x,y,round(on(x,y),2)] for x,y in l],w=w,h=h) for l,w,h in(([(-15.6,-8.6),(-11.4,-9.4)],2.2,1.5),([(85.4,-81.6),(90.4,-84.6)],1.6,1.3),([(146.7,-60),(148.2,-59.7)],1.6,1.2),([(-47.4,61.6),(-46.7,61.7)],1.,1.))]
SEATS=[[(151,121),(163,126),(175,129),(188,130),(200,128),(209,122.5),(214.5,114),(217,107),(216.4,102.4),(214,101.8)],[(154,108),(165,113),(176,116.2),(187,116.8),(197,112.5),(204,106),(208.6,99.6),(209.4,95),(207,93)],[(155,98),(165,102),(175,104),(186,102),(194,96.6),(198.4,89),(199.2,84.2),(197,82)],[(157,87),(163,89.4),(170,90),(177,86.6),(183,81.8),(187,77),(187.8,73.6),(186,72.6)]]
put('sc-seats','','lowwalls',(185,103),dict(lines=[L3(l,(185,103)) for l in SEATS],w=.95,h=.42),keep=150)
apex=np.array([150.6,-108.4]); arc=lambda q,a0,a1,n=16:[tuple(apex+q*np.array([np.cos(t),np.sin(t)])) for t in np.radians(np.linspace(a0,a1,n))]; rim=Polygon([*[p[:2] for p in FL],*[p[:2] for p in G.FAN[::-1] if p[1]<-101 and p[0]>122],*[p[:2] for p in FR[::-1]]]).buffer(-.9); arcs=[]
for q in(6.,9.5,13.,16.5,20.,23.5,27.):
    g_=LineString(arc(q,-170,20,60)).intersection(rim); arcs+=[L3([p for p in k.coords][::3]+[k.coords[-1]],(150,-118),.02) for k in getattr(g_,'geoms',[g_]) if k.length>4]
put('sc-fan','','lowwalls',(150,-118),dict(lines=arcs,w=.30,h=.20,mat='maroon',down=.5),keep=120)
for t in(-112,-84,-55):
    l=[tuple(apex+q*np.array([np.cos(np.radians(t)),np.sin(np.radians(t))])) for q in np.arange(3.,30,3)]; l=[p for p in l if rim.contains(Point(p))]; hedges.append(dict(line=[[round(x,2),round(y,2),round(on(x,y),2)] for x,y in l],w=1.3,h=.45))
bl=[]; l=LineString([p[:2] for p in G.SOUTH])
for k in range(13): a=l.interpolate(4+k*4.4); b=l.interpolate(4.3+k*4.4); d=np.array([b.x-a.x,b.y-a.y])/.3; c=np.array([a.x,a.y])+np.array([-d[1],d[0]])*-1.9; bl.append([*c,d])
put('sc-blocks','','lowwalls',(165,-68),dict(lines=[L3([c-d*.6 for c,d in[(np.array(b[:2]),b[2])]]+[np.array(b[:2]),np.array(b[:2])+b[2]*.6],(165,-68)) for b in bl],w=.6,h=.42,mat='palestone'),keep=90)
E3=[[round(x-104,2),round(y-40,2)] for x,y in Polygon(G.ISLE).buffer(.9).simplify(.25).exterior.coords][:-1]; E3=E3 if Polygon(E3).exterior.is_ccw else E3[::-1]
put('sc-rubble','','rubbleshore',(104,40),dict(line=E3,z=W0,h=1.15,rows=3),keep=150,r=50)
put('sc-ropes','','ropes',(104,40),dict(lines=[[[round(p[0]-104,2),round(p[1]-40,2),round(p[2]+W0,2)] for p in G.along([tuple(x) for x in LineString([q[:2] for q in l]).offset_curve(-.95).simplify(.15).coords],[(0,l[0][2]),(1e9,l[0][2])])] for l in ()]),keep=70) if False else None
# ---- the bridge
BR=[(53.6,121,1.25,3.2),(57.6,111,1.45,3.4),(58.6,101,1.85,3.8),(56,92,2.35,4.4),(52,83.4,2.85,5.2),(48.2,75,3.2,5.8),(46.6,69,3.3,6.),(47.8,61,3.25,6.),(52,51.4,2.95,5.9),(58,41,2.55,5.7),(65,30,2.2,5.4),(72,19,2.05,5.),(78.4,8,2.25,4.4),(82.6,-1,2.5,4.1),(85,-11,2.45,3.8),(87.4,-20.6,2.1,3.7),(92,-30,1.75,3.6),(99,-39,1.65,3.6),(106,-46.4,1.45,3.7),(109.6,-50,1.0,3.9)]
put('sc-bridge','순천호수정원 물길 다리','wavebridge',(75,35),dict(line=[[round(x-75,2),round(y-35,2),round(z+W0,2),w] for x,y,z,w in BR],water=W0,bents=[3,12.5,22,31.5,41,50.5,117,121.5,126,130.5,135,139.5,144,148.5,153,157.5,162,166.5,171,176,181,186],trestles=[[58,67],[75.5,84.5],[88.5,97],[101,109]],pads=[]),keep=170)
# ---- north promenade: salmon paving between the road and the water, decks, shades
PRO=[(-42,92.2),(-26.2,82),(-23,81.6),(-14.6,85.4),(-11.9,93.7),(15,103.1),(21.8,102.1),(37.6,108.8),(45.7,115.6),(54.7,118.8),(62.9,121.6),(72.6,119.1),(92.6,124.2),(90.4,131.7),(114.7,139.7),(116.8,135.2),(136.8,141.9),(139.6,143.5),(133,158),(100,147.6),(60,134.4),(20,120.6),(-20,106.6),(-44,98.4)]
slab=[]
SH=[(-30.5,95),(-23,97.5),(-16,100),(-9,103),(-2,106),(5.5,109),(12,111),(20,114),(27,116),(34,118.5),(42,121),(63,129),(70.5,132.3),(78,135.5),(85.5,138.3),(93,141),(101,143.6),(109,146),(117,149),(125,152)]
put('sc-shades','','roofshades',(45,122),dict(at=[[round(x-45,2),round(y-122,2),round(on(x,y),2),18.5] for x,y in SH]),keep=130,r=90)
Dk=[([(-25.8,82.2),(-23,81.5),(-14.8,85.2),(-12.2,92.6),(-16,92),(-27,88)],.55,'planter'),([(72.6,119.4),(92.4,124.2),(90.6,131),(70.6,125)],-.02,'deck'),([(21,102.4),(37.4,109),(45.2,115),(41.6,117),(33,112.4),(19.6,107)],-.02,'deck')]
pl=[]
for q,z,k in Dk: pl.append([[[round(x-30,2),round(y-105,2)] for x,y in q],round(EDGE+(z if k=='planter' else .10),2),'soil' if k=='planter' else 'deckwood','palestone' if k=='planter' else 'agedwood'])
pl.append([[[round(x-30,2),round(y-105,2)] for x,y in PRO],round(EDGE+.085,2),'resingravel','palestone'])
put('sc-decks','','slabs',(30,105),dict(floors=pl,down=1.2),keep=130)
hedges.append(dict(line=[[-24.5,84.4,EDGE+.55],[-20,86.2,EDGE+.55],[-15,89.6,EDGE+.55]],w=3.2,h=.8))
TE=[(232,127),(236,112),(242,97),(246,82),(248,124),(253,109),(258,93),(260,83),(240,41),(236,31),(232,21),(250,34),(248,23),(244,12),(252,13),(240,1),(247,-6)]
put('sc-tents','','gardentents',(245,60),dict(at=[[round(x-245,2),round(y-60,2),round(on(x,y),2),-15] for x,y in TE]),keep=150,r=72)
slab+=[[(227.5,133),(239,137),(262,86),(262,62),(255,40),(257,14),(252,-10),(243,-12),(232,6),(229,18.6),(235.4,38.2),(243.2,62.4),(241,72.4),(236.9,72),(233,82),(235,89.6),(230,104)]]
# ---- the French garden
hz=lambda a:float(np.interp(a,[-4,14,22,42,54,74,100],[-.25,-.2,.35,.45,1.05,1.15,1.3]))
put('sc-villa','프랑스정원 저택','frenchvilla',F(79.5,0),dict(),turn=17.7+90,z=2.05,r=16)
put('sc-cage','','birdcage',(-51,12),dict(),z=drawn(-51,12)+.05,r=4)
put('sc-jet','','jetbasin',F(0,0),dict(),turn=17.7,z=-.16,r=3)
put('sc-st1','','gardensteps',F(14,0),dict(w=9.4,n=5),turn=17.7+90,z=.62,r=6)
put('sc-st2','','gardensteps',F(42.5,0),dict(w=9.4,n=5),turn=17.7+90,z=1.38,r=6)
decks=[dict(ring=[F(-9,-15),F(-9,15),F(14.3,15),F(14.3,-15)],z=-.14,wall='none'),dict(ring=[F(14.3,-13),F(14.3,13),F(42.6,13),F(42.6,-13)],z=.62,wall='ashlar'),dict(ring=[F(42.6,-14.5),F(42.6,14.5),F(68,14.5),F(68,-14.5)],z=1.38,wall='ashlar'),dict(ring=[F(66,-17),F(66,17),F(92,17),F(92,-17)],z=1.44,wall='none')]
rct=lambda a0,a1,b0,b1:[F(a0,b0),F(a0,b1),F(a1,b1),F(a1,b0)]
soil=[rct(-8.6,14,-8,8),rct(14.6,17.4,-12.6,12.6),rct(39.6,42.2,-12.6,12.6),rct(17.4,39.6,8.9,12.6),rct(17.4,39.6,-12.6,-8.9),rct(43,46.2,-14,14),rct(67.9,69.4,-14,14),rct(46.2,67.9,-3.4,1.0),rct(57.9,56.9,-14,14),rct(46.2,67.9,9.9,14),rct(46.2,67.9,-14,-12.6)]
lawn=[[F(17.5,-6),F(17.5,6),F(20.5,8.8),F(36.5,8.8),F(39.5,6),F(39.5,-6),F(36.5,-8.8),F(20.5,-8.8)],*[[F(a,b),F(a,b+c),F(a+d,b+c),F(a+d,b)] for a,b,c,d in((46.5,-12.5,11.3,8.6),(46.5,1.2,11.3,8.6),(57,-12.5,11.3,8.6),(57,1.2,11.3,8.6))]]
box_=lambda a,b,c,d,z,w=.55,h=.5:dict(line=[[*p,z] for p in(F(a,b),F(a,b+c),F(a+d,b+c),F(a+d,b),F(a,b))],w=w,h=h)
hedges+=[box_(a,b,c,d,1.40) for a,b,c,d in((46.5,-12.5,11.3,8.6),(46.5,1.2,11.3,8.6),(57,-12.5,11.3,8.6),(57,1.2,11.3,8.6))]
hedges+=[dict(line=[[*F(-9.6,-15),-.12],[*F(-9.6,-3.4),-.12]],w=1.1,h=.9),dict(line=[[*F(-9.6,3.4),-.12],[*F(-9.6,15),-.12]],w=1.1,h=.9),dict(line=[[*F(-9,16),-.12],[*F(12,16.4),-.1]],w=1.,h=.9),dict(line=[[*F(-9,-16),-.12],[*F(2,-16.6),-.1]],w=1.,h=.9)]
trees=[[*F(a,e*b),'needleleaved',round(s,2)] for e in(-1,1) for a,b,s in((-6,5.6,.34),(4,6.6,.40),(10.5,6.6,.36),(17,10.6,.40),(24,10.9,.34),(31,10.9,.36),(38.5,10.6,.40),(45,7.2,.30))]
# ---- the windmill and the bridge of containers
put('sc-mill','네덜란드정원 풍차','tulipmill',(214,-323),dict(wall='millgreen',cap='postgreen',sail='postgreen'),turn=150,z=float(rel.at(214,-323)),r=6)
A_,B_=np.array([-290.,-20.]),np.array([-455.,-80.]); c=(A_+B_)/2; DZ=2.0; U_=(B_-A_)/np.hypot(*(B_-A_)); LB=float(np.hypot(*(B_-A_)))
for k in range(5): put('sc-dream'+('' if k==0 else f'-{k}'),'꿈의 다리' if k==0 else '','dreambridge',A_+U_*LB*(k+.5)/5,dict(l=round(LB/5,3),ends=[int(k==4),int(k==0)],at=[round(float(-(d-LB*(k+.5)/5)),2) for d in np.linspace(0,LB,8)[1:-1] if LB*k/5<=d<LB*(k+1)/5],seed=8+k),turn=round(float(np.degrees(np.arctan2(60,165))),1),z=DZ,r=20,beyond=40)
RIVER=[(78,-418),(68,-398),(50,-364),(43,-356),(38,-346),(24,-334),(-6,-320),(-138,-261),(-264,-220),(-336,-179),(-365,-155),(-405,-110),(-441,-47),(-450,-23),(-450,236),(-379,44),(-328,-47),(-274,-107),(-255,-125),(-158,-173),(-118,-184),(-110,-189),(-83,-198),(-81,-201),(-62,-206),(-24,-193),(5,-212),(108,-271),(124,-294),(171,-354),(176,-385),(221,-450),(100,-450)]; RV=-4.4
FLOORS=[[[list(map(float,p)) for p in Polygon(RIVER).buffer(0).buffer(22).simplify(1.).exterior.coords],RV+1.5,0.],[[list(map(float,p)) for p in RIVER],RV,12.]]
put('sc-dock','','boatdock',(-352,-88),dict(),turn=round(float(np.degrees(np.arctan2(36,60))),1),z=RV+.02,r=34)
for e_,(x_,y_),r_ in((DZ-.05,A_+(A_-B_)/175*9,15),(DZ-.05,B_+(B_-A_)/175*9,17)): pins+=[[int(a_),int(b_),e_] for a_ in ax for b_ in ax if np.hypot(a_-x_,b_-y_)<r_]
# ---- trees the map leaves out
leaf='broadleaved'
for x,y in [(20,-120),(28,-112),(36,-118),(30,-132),(42,-128),(50,-134),(22,-142),(34,-144),(46,-145),(14,-136),(56,-124),(40,-110),(58,-136),(26,-151)]: trees.append([x,y,leaf,round(.42+.10*((x*7+y)%3)/2,2),round(on(x,y),2)])
lot=[[x,y,'lily',q] for x,y,q in((-20,74,9),(-6,84,8),(12,92,8),(32,103,6),(-20,46,6),(-10,34,5),(80,112,8),(140,84,7))]+[[x,y,'nymph',q] for x,y,q in((100,120,9),(114,126,9),(128,130,7),(112,112,6),(20,84,10),(-22,62,7),(8,72,13),(27,76,12),(16,56,11),(42,94,10),(38,64,8),(2,92,7),(-6,58,8))]
# ---- the gardens round the lake, read by eye from the aerial photograph
g3=lambda q:[[round(float(x),2),round(float(y),2),round(on(x,y),2)] for x,y in q]
arcp=lambda c,r,a0,a1,n=14:[(c[0]+r*np.cos(t),c[1]+r*np.sin(t)) for t in np.radians(np.linspace(a0,a1,n))]
mz=(5.,160.); rings=[]
for k,q in enumerate(np.arange(6.5,32,2.55)):
    gaps=sorted([(37+k*83)%360,(171+k*131)%360][:1 if k%2 else 2]); w=np.degrees(1.5/q)
    for a,b in zip(gaps,gaps[1:]+[gaps[0]+360]): rings.append(arcp((0,0),q,a+w,b-w,max(6,int(q*np.radians(b-a)/1.6))))
    if k: a=np.radians((gaps[0]+35+k*29)%360); rings.append([((q-2.3)*np.cos(a),(q-2.3)*np.sin(a)),(q*np.cos(a),q*np.sin(a))])
import maze; zm=on(*maze.AT); BL=maze.blocks(); wing=[b for b in BL if b[2]==1.7]; mid=[b for b in BL if b[2]!=1.7]; cut_=lambda L:[[[[round(x-maze.AT[0]+0.,2),round(y-maze.AT[1],2)] for x,y in b[0]] if 0 else b[0],*b[1:]] for b in L]
put('sc-maze','미로정원','topiary',maze.AT,dict(blocks=cut_([b for b in mid if b[1]!='gold'])),z=zm,keep=37,r=34,clear=True); put('sc-maze-gold','','topiary',maze.AT,dict(blocks=cut_([b for b in mid if b[1]=='gold'])),z=zm,r=32); put('sc-maze-wing','','topiary',maze.AT,dict(blocks=cut_(wing)),z=zm,r=40)
put('sc-maze-hut','','roofshades',maze.AT,dict(at=[[1.4,-1.4,0.,16]]),z=zm,r=6)
bed=lambda q,h,a,b,s:[[[round(float(x),2),round(float(y),2)] for x,y in q],0.,h,a,b,s]; band_=lambda c,r0,r1,a0,a1:[*arcp(c,r1,a0,a1),*arcp(c,r0,a1,a0)]
RO=(84,182); W_,M_,P_,L_='bloomw','bloomm','bloomp','leaf2'
ro=[bed(q,h,a,b,s) for q,h,a,b,s in(([(40,195),(44,199.5),(52,203),(62,203.5),(69,200),(67,197),(61,198.6),(52,197.5),(45,193.5)],.85,W_,M_,.5),([(46,187.5),(50,191),(54.5,193),(55.5,187),(54.5,181),(50,183.5)],.85,M_,P_,.4),([(57.5,193),(61,192),(66.5,187),(62,183),(58,181)],.85,P_,M_,.35),([(52.3,174.8),(58.7,174.8),(58.2,158.3),(51.6,158.3)],.8,P_,W_,.4),([(66.5,176.5),(72,174),(70.5,168),(72,160),(73,155.5),(68,155),(65,160),(63.8,168)],.8,M_,P_,.5),
 ([(80,157.5),(75.5,161),(73.6,167),(75,173),(79,177.5),(85,179.7),(91,178.8),(95,175),(96.5,170),(93,168),(88,172),(84,170),(84,164),(82,160)],.85,P_,'bloomy',.35),([(70,183),(75,186.5),(80,188.3),(86,188.6),(86,182),(80,181),(75,178)],.8,'bloomr',W_,.35),([(100,189),(102,194),(106,196),(110.5,194.5),(113,190),(113,187.5),(108,186.5),(104,188.5)],.8,P_,M_,.4),([(113,184.5),(117,185.2),(120,182),(122,178),(119,176.5),(114,180.5)],.8,'bloomy',P_,.4),
 ([(72.5,196),(78,201),(82,206),(82.5,197),(81,192),(76,192)],.85,M_,W_,.4),([(83,196),(92,196),(92,192.5),(83,192.3)],.7,W_,P_,.4),([(94,198),(99,202),(103,209),(99,210),(95,205)],.8,P_,M_,.3),([(101.5,199),(107.5,200),(106,203),(103,203)],.7,'bloomv',W_,.3),([(119,190),(120,200),(126,200),(126,184),(122,183)],.8,W_,P_,.5),([(44,147),(50,152),(58,154),(66,153),(74,150),(70,147.5),(60,144.5),(45,142.5)],.9,L_,M_,.3))]
zr=on(*RO); rl=lambda L:[[[[round(x-RO[0],2),round(y-RO[1],2)] for x,y in b[0]],*b[1:]] for b in L]
put('sc-roses','장미정원','shrubbed',RO,dict(beds=rl(ro[:7]),box_=.5),z=zr,keep=50,r=52,clear=True); put('sc-roses2','','shrubbed',RO,dict(beds=rl(ro[7:]),box_=.5),z=zr,r=52)
put('sc-posts','','postring',(56.3,187),dict(r=10.2,n=14,a0=150,a1=345),z=zr,r=12); put('sc-roselawn','','slabs',(56,187),dict(floors=[[[[-12,0],[-8.5,5],[-3,8.4],[2,8.6],[8,5.5],[12.3,0],[8,-5.5],[2,-8.4],[-4,-7.6],[-9,-4.5]],.03,'lawn','lawn']],down=.3),z=zr,r=13); put('sc-rosearch','','rosearch',(90,184.6),dict(),turn=25,z=zr,r=6)
put('sc-rosehedge','','topiary',(110,175),dict(blocks=[[[[round(x-110,2),round(y-175,2)] for x,y in q],'green',1.7] for q in ([(100.5,182.5),(108,180),(116,174.5),(124,167),(122,165),(112,172),(104,176),(100,177)],[(31,189),(36,184),(38,176),(43,170),(41,166),(34,172),(30,180)])]),z=zr,r=82)
RW=[(-38+k*7.2,103.4+k*2.54) for k in range(25)]; put('sc-redwoods','','redwoodrow',(48,134),dict(at=[[round(x-48,2),round(y-134,2),round(on(x,y),2),round(9.6+1.5*np.sin(k*2.1),2)] for k,(x,y) in enumerate(RW)]),r=92)
def strips(id,c,L,h=1.):
    put(id,'','shrubbed',c,dict(beds=[[[[round(x-c[0],2),round(y-c[1],2)] for x,y in list(LineString(l).buffer(w/2,cap_style='round',quad_segs=3).simplify(.25).exterior.coords)[:-1]],round(on(*l[len(l)//2])-.02,2),h*q,a,b,s] for l,w,q,a,b,s in L]),keep=60,r=70)
strips('sc-beds-n',(50,135),[([(-36,106),(-18,112),(-2,117.6)],3.,.7,'boxsprig','bloomr',.4),([(4,119.6),(22,126),(38,131.6)],3.,.7,'boxsprig','bloomy',.4),([(64,140.6),(82,147),(98,152.6)],3.,.7,'boxsprig','bloomr',.4),([(104,154.8),(118,159.6),(132,164)],3.,.7,'boxsprig','bloomp',.4)])
strips('sc-beds-w',(-150,125),[([(-190,163),(-176,166),(-162,166)],5,.8,'leaf2','bloomp',.3),([(-196,150),(-180,153),(-172,153)],5,.8,'leaf2','bloomy',.3),([(-150,160),(-134,160),(-120,156)],5,.8,'leaf2','bloomr',.3),([(-160,150),(-140,152),(-118,149),(-96,144)],4,.8,'boxsprig','bloomw',.3),([(-212,105),(-202,92),(-190,80),(-176,74)],6,.9,'leaf2','bloomv',.3),([(-212,130),(-196,118),(-180,104),(-168,90)],5,.9,'boxsprig','bloomr',.2),([(-174,60),(-150,55),(-128,58),(-110,68)],8,.8,'leaf2','bloomy',.25),([(-160,118),(-140,112),(-122,104),(-106,98)],5,.9,'boxsprig','bloomp',.25),([(-175,134),(-160,137),(-150,135)],5,.8,'leaf2','bloomr',.3)])
strips('sc-beds-m',(-56,160),[([(-84,178),(-80,160),(-68,146),(-54,142),(-42,150),(-36,164),(-34,180)],4.5,1.,'boxsprig','bloomr',.25),([(-76,178),(-73,164),(-64,153),(-54,150),(-46,156),(-42,168),(-41,180)],3,.8,'leaf2','bloomy',.4),(arcp((-56,172),4.2,0,330),2.4,.7,'bloomr','leaf2',.5)])
strips('sc-beds-e',(262,110),[([(238,136),(246,116),(252,96),(256,80)],4.5,.9,'leaf2','bloomr',.25),([(205,151),(222,152),(238,150),(250,143)],7,1.1,'boxsprig','leaf2',.4),([(266,140),(272,120),(280,100),(283,80)],4,1.,'boxsprig','bloomw',.2)])
strips('sc-beds-s',(250,-110),[([(212,-95),(214,-112),(216,-130)],4,.8,'leaf2','bloomr',.3),([(262,-60),(280,-58),(298,-62),(310,-72)],7,1.,'leaf2','bloomp',.3),([(266,-76),(284,-74),(300,-80)],6,.9,'boxsprig','bloomy',.3),([(218,-178),(232,-186),(246,-184)],6,.9,'leaf2','bloomr',.3),([(180,-222),(200,-226),(222,-232)],6,.9,'leaf2','bloomw',.3),([(262,-150),(276,-136),(290,-122)],6,.8,'leaf2','bloomv',.3)])
strips('sc-beds-mill',(212,-322),[([(190,-306),(206,-302),(222,-304)],4.6,.6,'bloomw','leaf2',.15),([(186,-312),(196,-310),(205,-311)],4.2,.6,'bloomp','leaf2',.15),([(190,-334),(202,-338),(216,-340),(228,-336)],4.6,.6,'bloomr','leaf2',.15),([(188,-341),(204,-346),(220,-348)],4.4,.6,'bloomy','leaf2',.15),([(226,-326),(230,-316),(228,-306)],4.2,.6,'bloomv','leaf2',.15)])
# the round arbour, the stage shell, the white roofs and the car parks of the east gate
put('sc-arbour','','vinering',(-349,160),dict(r=19.),z=on(-349,160),r=24,keep=26,flat=26.)
put('sc-shell','','whitepod',(-322,57),dict(),turn=122,z=on(-322,57),r=16,keep=18,flat=16.)
SL=[[(-306,107),(-303,92),(-292,75),(-285,58)],[(-298,108),(-294,92),(-284,77),(-277,62)],[(-290,108),(-287,95),(-278,82)]]; put('sc-stand','','lowwalls',(-295,85),dict(lines=[L3(l,(-295,85)) for l in SL],w=.5,h=.40,mat='agedwood'),keep=25)
put('sc-gateroof','','arcroof',(282,210),dict(line=[[round(x-282,2),round(y-210,2),round(on(x,y),2)] for x,y in((251,224),(262,219),(275,213),(288,206),(300,199),(312,192))]),r=36,keep=8)
GT=[(175,219),(176,212),(178,205),(181,199),(216,216),(219,208),(226,211),(225,203),(233,213),(232,206)]; put('sc-gatetents','','gardentents',(205,210),dict(at=[[x-205,y-210,round(on(x,y),2),20] for x,y in GT],w=5.5),r=34,keep=34)
SOL=[(346,239,414,253,14),(334,218,418,235,14),(332,199,423,218,14),(350,171,405,192,15),(357,155,412,176,15),(281,148,334,167,15),(287,128,343,149,15),(264,175,313,178,11)]; put('sc-solar','','solarrows',(345,190),dict(rows=[[x0-345,y0-190,x1-345,y1-190,round(on((x0+x1)/2,(y0+y1)/2),2),w] for x0,y0,x1,y1,w in SOL]),r=90,keep=6)
z_=lambda x,y:round(on(x,y)+.03,2); CP=[((253,273),(303,281),5,2.5,.55,'car',1),((253,273),(303,281),5,2.5,.5,'car',-1),((237,256),(232,300),5,2.5,.4,'car',1),((252,316),(326,332),5,2.5,.45,'car',-1),((262,300),(318,309),5,2.5,.5,'car',1)]
put('sc-cars','','carpark',(280,290),dict(rows=[[a[0]-280,a[1]-290,z_(*a),b[0]-280,b[1]-290,z_(*b),*o] for a,b,*o in CP]),r=60,keep=5)
VN=[(-398,388,80,34,102,5),(-297,392,74,34,102,5),(-262,396,74,30,102,4),(-235,402,72,22,102,3),(-188,404,74,40,102,6),(-148,410,66,34,102,5),(-82,424,46,46,102,7)]; put('sc-vinyl','','vinyl',(-240,400),dict(rows=[[x+240,y-400,round(on(x,y),2),l,w,a,k,0] for x,y,l,w,a,k in VN]),r=180,keep=4)
# the Korean garden
KG=dict(steps=0,paint='plain',arms=False); extra=[dict(id='extra/sc-190',rect=[-60,-60.2,19.5,9.4,-30]),dict(id='extra/sc-191',rect=[-59.3,-70.4,15.,8.4,61]),dict(id='extra/sc-192',rect=[-107.8,-82.4,27.,10.2,62]),dict(id='extra/sc-193',rect=[-98.4,-75.4,15.,9.,-28]),dict(id='extra/sc-194',rect=[-66.8,-101,25.6,10.4,62]),dict(id='extra/sc-195',rect=[-89.8,-129,12.6,8.2,-27]),dict(id='extra/sc-196',rect=[-125,-115.5,15.6,9.2,-27]),
 dict(id='extra/sc-198',rect=[405,138,76,27,20],height=9,name='실내정원'),dict(id='extra/sc-197',rect=[320,112,62,22,19],height=7),dict(id='extra/sc-199',rect=[336,265,22,22,-35],height=6)]
halls={'extra/sc-190':dict(KG,bays=[6,3],roof='pal',front='DDDDDD',back='W',side='W',turn=-120),'extra/sc-191':dict(KG,bays=[5,3],roof='pal',front='DDDDD',back='W',side='W',turn=151),'extra/sc-192':dict(KG,bays=[8,3],roof='pal',front='DDDDDDDD',back='W',side='W',turn=-28),'extra/sc-193':dict(KG,bays=[4,3],roof='pal',front='DDDD',back='W',side='W',turn=-118),'extra/sc-194':dict(KG,bays=[7,3],roof='pal',front='DDDDDDD',back='W',side='W',turn=152),'extra/sc-195':dict(KG,bays=[3,2],roof='pal',front='OOO',back='O',side='O',turn=63),'extra/sc-196':dict(KG,bays=[4,2],roof='cho',front='DGGD',back='W',side='W',turn=63,bare=True,col=2.2,base=.35,wood='old')}
yard2=[[[-84,-52],[-76,-54],[-52,-80],[-54,-90],[-66,-118],[-80,-122],[-100,-118],[-118,-106],[-112,-95],[-98,-84],[-88,-68]],[[33,193],[38,198],[44,201.5],[54,204.5],[68,202.5],[74,204],[84,210],[98,213],[125,212],[130,195],[128,168],[100,155],[42,142],[38,165],[33,190]],arcp((4,161),36,0,350,40),arcp((-349,160),28,0,345,24),[[-331,95],[-318,108],[-300,112],[-283,108],[-268,84],[-270,62],[-285,52],[-305,40],[-330,45]],[[272,92],[300,92],[345,84],[352,70],[346,48],[310,44],[280,52]],[[330,-160],[345,-165],[352,-205],[330,-212],[316,-204],[318,-180]]]
slab+=[[[165,222],[240,228],[250,222],[245,200],[222,186],[205,172],[196,172],[182,188],[165,198]],[[290,46],[330,44],[344,30],[342,0],[326,-22],[300,-24],[282,-8],[278,20]]]
cherry=[(-392,190),(-378,140),(-362,100),(-340,52),(-318,20),(-295,-12),(-262,-44),(-230,-74),(-200,-97),(-160,-118),(-120,-136),(-80,-154),(-40,-174),(0,-188),(50,-216),(100,-246),(140,-280),(164,-316),(186,-348),(214,-386),(250,-428)]
plant=[dict(line=cherry,off=0,step=9.5,leaf='broadleaved',scale=.78),dict(line=[(-260,186),(-180,186),(-90,186),(-30,192)],off=0,step=9,leaf='broadleaved',scale=.6),dict(line=[(60,206),(100,213),(126,218)],off=6,step=9,leaf='broadleaved',scale=.6),dict(line=[(168,-290),(200,-292),(240,-288),(290,-286)],off=5,step=8,leaf='broadleaved',scale=.66)]
SCR=[([(-395,206),(-300,232),(-200,254),(-100,275),(0,292),(100,303),(158,306),(166,286),(100,280),(20,272),(-60,262),(-140,246),(-220,234),(-300,221),(-390,203)],210,.85,'broadleaved'),([(-395,206),(-300,232),(-200,254),(-100,275),(0,292),(100,303),(158,306),(166,286),(100,280),(20,272),(-60,262),(-140,246),(-220,234),(-300,221),(-390,203)],110,.8,'needleleaved'),([(-262,132),(-300,150),(-334,142),(-345,112),(-300,112),(-278,96),(-262,104)],70,.8,'needleleaved'),([(-318,34),(-290,0),(-262,-4),(-226,48),(-262,96),(-268,60),(-300,40)],110,.8,'needleleaved'),([(-262,120),(-232,140),(-204,58),(-222,50),(-262,98)],40,.7,'needleleaved'),
 ([(-280,-22),(-200,0),(-160,-12),(-120,-60),(-130,-100),(-200,-88),(-260,-38)],75,.62,'broadleaved'),([(-280,-22),(-200,0),(-160,-12),(-120,-60),(-130,-100),(-200,-88),(-260,-38)],45,.6,'needleleaved'),([(-200,28),(-150,46),(-104,58),(-104,40),(-150,20),(-180,4)],26,.6,'broadleaved'),([(-240,135),(-190,175),(-110,166),(-60,130),(-110,90),(-200,70)],60,.5,'broadleaved'),([(-60,126),(-26,140),(-24,190),(-90,188),(-100,150)],30,.55,'broadleaved'),
 ([(208,-76),(330,-44),(372,-80),(380,-150),(330,-150),(300,-98),(270,-110),(222,-160),(208,-150)],90,.6,'broadleaved'),([(208,-76),(330,-44),(372,-80),(380,-150),(330,-150),(300,-98),(270,-110),(222,-160),(208,-150)],40,.55,'needleleaved'),([(-20,-172),(60,-170),(140,-150),(152,-170),(156,-240),(130,-268),(60,-222),(0,-188)],95,.62,'broadleaved'),([(-20,-172),(60,-170),(140,-150),(152,-170),(156,-240),(130,-268),(60,-222),(0,-188)],40,.6,'needleleaved'),([(165,-160),(262,-170),(290,-200),(270,-280),(165,-285)],80,.6,'broadleaved'),([(165,-160),(262,-170),(290,-200),(270,-280),(165,-285)],30,.55,'needleleaved'),
 ([(236,-300),(290,-292),(330,-300),(330,-440),(290,-440),(240,-370)],90,.72,'broadleaved'),([(300,-240),(330,-250),(440,-240),(440,-440),(340,-440)],120,.72,'broadleaved'),([(360,-10),(372,30),(372,110),(440,112),(442,-100),(390,-96),(372,-50)],110,.7,'broadleaved'),([(360,-190),(392,-210),(400,-176),(376,-164)],14,1.15,'broadleaved'),([(250,214),(300,190),(254,188),(246,200)],24,.5,'needleleaved'),([(205,172),(244,178),(240,196),(224,186)],12,.55,'needleleaved'),([(206,256),(222,256),(214,300),(200,300)],14,.55,'needleleaved'),([(132,222),(162,226),(170,280),(140,270)],22,.75,'broadleaved'),
 ([(-395,205),(-300,232),(0,292),(158,306),(160,290),(0,270),(-220,234),(-390,203)],260,.22,'broadleaved'),([(-280,-22),(-160,-12),(-120,-60),(-130,-100),(-200,-88),(-260,-38)],160,.2,'broadleaved'),([(208,-76),(330,-44),(380,-150),(300,-98),(222,-160)],200,.2,'broadleaved'),([(-20,-172),(140,-150),(156,-240),(130,-268),(0,-188)],170,.2,'broadleaved'),([(165,-160),(290,-200),(270,-280),(165,-285)],140,.2,'broadleaved'),([(-400,180),(-330,10),(-290,-60),(-200,-120),(-100,-160),(0,-196),(100,-256),(160,-330),(130,-300),(60,-240),(-60,-196),(-200,-150),(-300,-80),(-340,20),(-410,160)],240,.2,'broadleaved')]
SCR+=[([list(p) for p in ISLET],46,.24,'broadleaved'),([list(p) for p in ISLET],9,.42,'broadleaved'),([(-200,134),(-150,131),(-100,130),(-60,114),(-56,120),(-96,140),(-150,142),(-200,142)],90,.2,'broadleaved'),([(-200,124),(-160,117),(-125,99),(-70,98),(-74,92),(-130,92),(-166,108),(-200,119)],90,.2,'broadleaved'),([(-190,98),(-160,80),(-112,84),(-116,92),(-150,98),(-184,108)],40,.34,'broadleaved')]
strips('sc-beds-brook',(-130,140),[([(-166,136),(-150,135),(-138,134.6)],3.4,.5,'bloomp','leaf2',.2),([(-136,138),(-118,138.5),(-102,136)],3.2,.5,'bloomy','leaf2',.2),([(-158,86),(-136,90),(-116,92)],3.2,.5,'bloomv','leaf2',.2)])
put('sc-brook-deck','','boardwalk',(-106,114),dict(path=[[1.5,-17],[.4,-6],[0,6],[-1,17]],w=2.2,h=.3),z=EDGE,r=20)
put('sc-brook-deck2','','boardwalk',(-72,112),dict(path=[[-9,-8],[0,0],[9,7]],w=1.8,h=.3),z=EDGE,r=14)
for w_ in works: w_['turn']=round((w_['turn']-90+180)%360-180,2)
SKIP=['way/558694023','way/558854627','way/558854629','way/558898339','way/558932398','way/558932399','way/558932400','way/558932401','way/558932402','way/558932403','way/558932404','way/558932405','way/558932406','way/558932407','way/558933176','way/671480817','way/845280923','way/845280924']
D=dict(name='순천만국가정원',origin=dict(lat=LAT,lon=LON),around=[[LAT,LON,40],[LAT-92/110990,LON-92/(111320*np.cos(np.radians(LAT))),52]],style='sc',soil=False,works=works,only=['-'],pins=pins,
 channels=[dict(ring=[list(p) for p in G.LAKE],top=W0,depth=round(G.SHORE,2)),dict(ring=[list(p) for p in BROOK],top=W0,depth=round(G.SHORE,2),holes=[[list(p) for p in ISLET]])],lotus=lot,slab=[[list(map(float,p)) for p in q] for q in slab],yard=[[list(map(float,p)) for p in q] for q in soil+yard2],extra=extra,halls=halls,lawn=[[list(p) for p in q] for q in lawn],decks=decks,hedges=hedges,trees=trees,skip=SKIP)
save('순천만국가정원','suncheon',D)
print(len(pins),'pins',len(works),'works',os.path.getsize('regions/suncheon.json')//1024,'KB')
json.dump(dict(main='sc-bonghwa',fresh=True,turf=True,river=RV,floors=FLOORS,view=[-100,235,88,45,35,0],mown=True,infill=False,pine=.2,grass=[[60,-20,185]],plant=[{**v,'line':[list(map(float,p)) for p in v['line']]} for v in plant],scrub=[[[list(map(float,p)) for p in q],*o] for q,*o in SCR]),open('sites/tour-1919548.json','w'),ensure_ascii=False,separators=(',',':'))
d_=json.load(open('sites/tour-1919548.json')); open('sites/tour-1919548.json','w').write('{\n'+',\n'.join('  '+json.dumps(k)+': '+json.dumps(v,ensure_ascii=False) for k,v in d_.items())+'\n}\n')
