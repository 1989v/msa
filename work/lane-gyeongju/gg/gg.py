"""region and site files of the cape: python gg.py (run in scripts/diorama)"""
import sys,os,json,numpy as np; sys.path[:0]=['.']
import land; from shapely.geometry import Polygon,Point,LineString; from shapely.ops import unary_union
SID='tour-128022'; SS=json.load(open(f'../../public/dioramas/tours/{SID}.json')); o=SS['origin']; r2=lambda q:[[round(float(v),2) for v in p] for p in q]; rg=np.random.default_rng(21)
EX=json.load(open(f"{os.environ['DIORAMA_OSMX']}/{SID}.json")); way=lambda k:np.array(next(p['line'] for p in SS['paths'] if p.get('osm')==k),float).reshape(-1,2)*[1,-1]
hz=land.Relief(o['lat'],o['lon'],450,hill=True); RAW=float(hz.raw(np.array([0.]),np.array([0.]))[0]); Z0=hz.z0; print('centre',RAW,'z0',Z0)
ax=np.linspace(-450,450,76)
# heights over the sea at the corners of the ground squares
P={}
for x in(-54,-42,-30,-18,-6,6):
    for y in(-18,-6,6,18): P[x,y]=21.0
P.update({(-54,-30):21.2,(-42,-30):21.0,(-30,-30):21.0,(-18,-30):20.9,(-6,-30):20.7,(6,-30):18.6,(-18,-42):20.5,(-30,-42):20.7,(-42,-42):21.6,(-6,-42):18.9,(6,-18):20.6,(18,-42):15.4,(18,-30):16.4,(18,-18):18.6,(18,-6):19.6,(18,6):19.5,(18,18):15.2,(18,30):15.0,(6,18):20.4,(6,30):19.2,(-6,30):20.4,
 (30,-42):14.2,(30,-30):14.6,(30,-18):14.8,(30,-6):14.7,(30,6):14.6,(30,18):14.4,(30,30):14.2,(42,-42):13.2,(42,-30):13.5,(42,-18):13.7,(42,-6):13.7,(42,6):13.7,(42,18):13.7,(42,30):13.5,(54,-42):12.4,(54,-30):12.8,(54,-18):13.5,(54,-6):13.5,(54,6):13.5,(54,18):13.4,(54,30):12.9,(66,-42):12.1,(66,-30):12.2,(66,-18):12.2,(66,-6):12.2,(66,6):12.4,(66,18):11.9,(66,30):11.6,
 (78,-42):10.6,(78,-30):11.2,(78,-18):9.6,(78,-6):9.8,(78,6):10.8,(78,18):11.0,(78,30):10.5,(66,-54):7.5,(54,-54):10.2,(78,-54):3.2,(90,-54):1.2,(90,-42):5.0,(90,-30):7.4,(90,-18):5.4,(90,-6):6.0,(90,6):6.8,(90,18):6.2,(90,30):5.4,(102,-42):1.6,(102,-30):3.6,(102,-18):2.6,(102,-6):2.4,(102,6):2.8,(102,18):2.8,(102,30):2.4,(102,-54):.5})
for x in(114,126,138,150,162,174):
    for y in range(-54,43,12): P[x,y]=1.5 if x<130 else 1.0
PINS=[[float(x),float(y),round(z-Z0,2)] for (x,y),z in P.items()]; edge={}
for a in range(-438,439,12):   # the ground beyond the square starts at the height of its rim: where that lies above the last row but one, the row is lifted, or the rim would stand up as a wall
    for f in(lambda u,v:(u,v),lambda u,v:(u,-v),lambda u,v:(v,u),lambda u,v:(-v,u)):
        rim=max(float(hz.at(*f(float(np.clip(a+d,-449,449)),449.9))) for d in(-12,-6,0,6,12)); p=f(float(a),438.)
        if rim>-Z0+1.5 and float(hz.at(*p))<rim-.1: edge[p]=max(edge.get(p,-99),round(rim+.1,2)); q=f(float(a),426.); w_=float(hz.at(*q)); w_<rim-3 and edge.setdefault(q,round(w_+(rim-3-w_)*.6,2))
edge=[[*p,z] for p,z in edge.items()]; print('rim',len(edge))
PINS+=edge; hz.settle(pins=PINS); H=lambda x,y:float(hz.at(float(x),float(y)))
def ground(q,c,m=3.):
    """the piece of the drawn ground under some points, measured from c"""
    q=np.asarray(q,float); a,Z=hz.drawn; i0,j0=(np.floor((q.min(0)-m+450)/12)).astype(int); i1,j1=(np.floor((q.max(0)+m+450)/12)+1).astype(int); return [round(float(a[i0]-c[0]),2),round(float(a[j0]-c[1]),2),12.0,np.round(Z[i0:i1+1,j0:j1+1],2).tolist()]
works=[]
def W(id,name,make,p,turn=-90,z=None,**k): works.append({a:b for a,b in dict(id=id,name=name,make=make,at=[round(float(v),2) for v in p],turn=round(float(turn),1),clear=False,z=z if z is None else round(float(z),2),**k).items() if b is not None})
def L(id,make,rows,r=None,**k):
    """works that run along lines and follow the ground"""
    A=np.concatenate([np.asarray(q,float) for q in rows]); c=np.round((A.min(0)+A.max(0))/2); W(id,'',make,c,z=0.,r=r or float(np.ceil(np.hypot(*np.ptp(A,0))/2+3)),args=dict(rows=[r2(np.asarray(q,float)-c) for q in rows],ground=ground(A,c),**k))
def smooth(q,k=2,step=2.):
    l=LineString(q); c=np.array([l.interpolate(v).coords[0] for v in np.arange(0,l.length,step)]+[l.coords[-1]]); p=np.pad(c,((k,k),(0,0)),'edge'); w=np.ones(2*k+1)/(2*k+1); return np.c_[np.convolve(p[:,0],w,'valid'),np.convolve(p[:,1],w,'valid')]
ROAD=way('way/723498017'); road=LineString(ROAD); sN=lambda p:road.project(Point(p))
def off(d,s0=0.,s1=None,step=3.):
    """line beside the coast road: d metres to the sea side"""
    s0,s1=sorted((s0,road.length if s1 is None else s1)); s=np.arange(s0,s1+.1,step); q=np.array([road.interpolate(v).coords[0] for v in s]); t=np.array([np.subtract(road.interpolate(min(v+2,road.length)).coords[0],road.interpolate(max(v-2,0)).coords[0]) for v in s]); t/=np.hypot(*t.T)[:,None]; return q+np.c_[-t[:,1],t[:,0]]*d
band=lambda a,b,s0,s1:r2(np.r_[off(a,s0,s1),off(b,s0,s1)[::-1]])
Lh=(0.,-4.); M=np.array([44.,-10.])
# postbox, its apron and the paving round it
TM=162.; a=np.radians(TM+90); fr=lambda q:np.asarray(q,float)@np.array([[np.cos(a),np.sin(a)],[-np.sin(a),np.cos(a)]])+M
W('gg-post','간절곶 소망우체통','postbox',M,TM,z=H(*M)+.09); APRON=fr([(-1.7,1.5),(-1.9,-1.4),(-3.6,-4.3),(4.6,-4.3),(2.0,-1.4),(1.8,1.5)])
eS=off(6.0,sN((41,8)),sN((22,-30)),4.); PLZ=np.r_[eS,[[34,-33],[44,-35],[52,-41],[58,-47],[64.5,-47.5],[67.5,-44],[70,-37.5],[66,-31],[60,-27],[60,-14],[58.4,-1],[56.4,1.4],[50.6,3.6]]]; W('gg-flags','','flagpaving',(50,-20),z=0.,r=36,args=dict(rings=[r2(PLZ-[50,-20])],holes=[r2(q_-np.array([50,-20])) for q_ in(np.array(Polygon(APRON).buffer(.35).exterior.coords[:-1]),np.array(band(4.6,7.4,sN((41,12)),sN((22,-34))),float))],ground=ground(PLZ,(50,-20))))
NS=np.array([68.6,-40.6]); W('gg-stone','간절곶 표석','capestone',NS,150,z=H(*NS)-.02)
# arch and stairs up the bank
TOP=np.array([18.1,8.4]); FT=np.array([27.7,14.1]); th=np.degrees(np.arctan2(*(FT-TOP)[::-1])); zt=H(*TOP)+.45; zb=H(*(TOP+(FT-TOP)*1.0))+.05; ln=float(np.hypot(*(FT-TOP))); print('stairs',round(zt-zb,2),round(ln,2)); W('gg-arch','','ringarch',TOP-(FT-TOP)/ln*.1,th,z=zt); W('gg-stairs','','deckstairs',TOP,th,z=zt,args=dict(w=3.5,run=round(ln-2.2,2),rise=round(zt-zb,2),land=2.2))
# on the hill
W('gg-hall','간절곶등대 전시관','lighthall',(-7.02,2.34),-107,z=H(-7,2)); W('gg-lens','','lensroom',(-24,-39.6),165,z=H(-24,-39.6)); W('gg-radar','','radartower',(-45,-47),-90,z=H(-45,-47),args=dict(h=round(24.3-H(-45,-47),1))); W('gg-mast','','ringmast',(-35,11.3),-90,z=H(-35,11.3)); DH=np.array([19.6,24.4]); W('gg-drum','','drumhall',DH,-4,z=15.25-Z0)
ST=np.array([53.2,9.2]); W('gg-mound','','stonemound',ST,150,z=H(*ST)-.05); W('gg-stele','','dragonstele',ST,-120,z=H(*ST)+.62)
ring=lambda c,r,n,j=.12:[(c[0]+np.cos(t)*r*(1+rg.normal()*j),c[1]+np.sin(t)*r*(1+rg.normal()*j)) for t in np.arange(n)/n*2*np.pi]
def rocks(id,at,seed,r=None,MK='crags'): A=np.array([q[:2] for q in at]); c=np.round(A.mean(0)); W(id,'',MK,c,z=0.,r=r or float(np.ceil(np.hypot(*(A-c).T).max()+3)),args=dict(stones=[[round(x-c[0],2),round(y-c[1],2),round(H(x,y)-.12+dz,2),round(w,2),round(d,2),round(h,2),round(t,0)] for x,y,w,d,h,t,dz in at],seed=seed))
U=rg.uniform
rocks('gg-cairn',[(60.2+rg.normal()*(1.3-.45*k),-1.6+rg.normal()*(1.2-.4*k),U(.5,1.0),U(.45,.8),U(.35,.65),U(0,360),.42*k) for k in range(3) for _ in range((18,10,5)[k])],4)
s0,s1=sN((26,-22)),sN((41,16)); s1,s0=sorted((s0,s1)); foot=[]
for v in np.arange(s1,s0,1.55):
    p=off(-4.9,v,v+.05)[0]
    if np.hypot(*(p-FT))<2.6 or p[1]>15.4: continue
    foot.append((p[0]+rg.normal()*.25,p[1]+rg.normal()*.25,U(1.2,2.3),U(1.0,1.6),U(.7,1.35),U(0,360),0))
rocks('gg-foot',foot,5); rocks('gg-foot2',[(25.4,17.4,1.7,1.3,1.2,20,0),(23.6,15.4,1.9,1.5,1.3,60,.1),(22.,13.4,1.5,1.2,1.0,100,.1),(29.4,10.4,1.6,1.2,1.0,30,0),(25.2,9.4,1.5,1.2,.9,10,.1)],6)
BIG=[(75.2,-30.4,3.6,2.8,3.3,20,-.3),(72.4,-28.2,2.8,2.4,2.6,75,-.2),(77.8,-32.6,3.2,2.6,2.4,130,-.3),(73.8,-33.2,2.2,1.8,1.3,40,-.1),(80.6,-29.4,4.4,3.2,3.0,10,-.4),(84.2,-31.6,4.8,3.6,3.2,60,-.4),(83.,-26.6,3.6,3.,2.4,110,-.4),(88.,-28.6,5.2,3.8,3.6,25,-.5),(87.4,-34.4,4.4,3.4,2.8,80,-.5),(92.4,-31.2,5.2,4.2,3.6,140,-.5),(92.,-25.4,4.2,3.4,2.8,15,-.5),(97.2,-28.4,5.4,4.2,3.4,70,-.5),(97.,-34.6,4.6,3.8,2.8,20,-.4),(102.4,-31.4,5.6,4.6,3.,110,-.5),(102.,-25.,4.4,3.6,2.4,45,-.4),(108.,-28.4,5.4,4.4,2.8,10,-.4),(80.,-23.8,2.6,2.2,1.6,50,-.2),(76.4,-24.4,2.0,1.7,1.2,90,-.2),(69.4,-24.6,1.6,1.3,.9,35,-.1)]
rocks('gg-ridge',BIG,7); rocks('gg-shore',[(U(95,113),U(-22,40),U(1.6,3.6),U(1.4,2.8),U(1.,2.3),U(0,360),-.3) for _ in range(34)],8)
# fences
F1=[[61.6,2.6],[62.6,-4],[62.8,-15],[62.4,-24],[66.4,-28.6]]; L('gg-rope1','ropefence',[F1,off(6.6,sN((41.5,4)),sN((44.4,16)),3.).tolist(),off(6.6,sN((46,26)),sN((52,92)),3.).tolist()]); PL=[[84,30],[77,21],[72,15.2],[67.6,10.4],[65.3,7.8],[61.7,4.9],[56.9,3.0],[52,1.6]]; PR=[[69.6,16.2],[64.7,17.4],[57.6,18.3],[53.6,19.2],[49.6,20.6],[45.6,22.2]]; PN=[[61.4,18.],[64.4,27],[66.5,40],[67.4,56],[64,76],[58,92],[54,101]]
par=lambda q,d:np.array(LineString(q).parallel_offset(abs(d),'left' if d>0 else 'right').coords); PA,PB,PC=(smooth(q,1) for q in(PL,PR,PN)); near=lambda q,o,d:[p for p in np.asarray(q).tolist() if LineString(o).distance(Point(p))>d]
L('gg-rope2','ropefence',[near(par(PA[:-1],1.75),PB,1.6),near(par(PA[1:-1],-1.75),PB,1.6),near(par(PB[1:-1],1.6),PC,1.6),near(par(PB[1:-1],-1.6),PC,1.6),near(par(PC[2:],1.6),PB,1.6),near(par(PC[2:],-1.6),PB,1.6)],h=.72,ropes=[.60],every=2.2)
rocks('gg-edge',[(x+rg.normal()*.10,y+rg.normal()*.10,U(.5,.95),U(.32,.5),U(.12,.24),U(0,360),0) for x,y in par(PB[2:-3],-2.05).tolist() for _ in(0,)],9)
L('gg-rail','railfence',[smooth([[74.6,-36.2],[74.8,-42],[72,-47.6],[66,-50.4],[57,-50],[48,-45.4],[39,-40]],1,2.2)])
FS=smooth([[13.,-3.4],[9,-13.2],[2,-23.7],[-6,-36.],[-11.5,-43.],[-19,-46.],[-31,-41.6],[-46,-35.],[-60,-29.5]],1); L('gg-white','barsfence',[FS]); L('gg-coast','railfence',[off(9.0,sN((-68,250)),sN((50,104)),3.).tolist()],h=1.05)
# along the road
hd=lambda v:float(np.degrees(np.arctan2(*(off(0,v+1,v+1.05)[0]-off(0,v-1,v-.95)[0])[::-1]))); at=lambda ss,d,k=0.:[[*(round(float(t),2) for t in off(d,v,v+.05)[0]),round(H(*off(d,v,v+.05)[0]),2),round(hd(v)+k,1)] for v in ss]
def group(id,make,A,**k): B=np.array([q[:2] for q in A]); c=np.round(B.mean(0)); W(id,'',make,c,z=0.,r=float(np.ceil(np.hypot(*(B-c).T).max()+4)),args=dict(at=[[round(q[0]-c[0],2),round(q[1]-c[1],2),*q[2:]] for q in A],**k))
group('gg-hoops','hoops',at(np.arange(sN((50.5,96)),sN((42.5,26)),3.6),3.35)); group('gg-lamps','winglamps',at([sN(p) for p in((50.5,92),(47.5,60),(43.5,28))],6.5,90)); group('gg-lamps2','winglamps',at([sN(p) for p in((-66,250),(-46,222),(-26,190),(0,172),(26,152),(48,126))],8.2,90)); group('gg-lamps3','winglamps',at([sN((16,-40))],6.4,90)+[[10.4,-6.2,round(H(10.4,-6.2),2),60.],[-3.4,-28.6,round(H(-3.4,-28.6),2),60.]])
group('gg-boll','bollards',[[x,y,round(H(x,y),2)] for x,y in((38.6,-3),(38.,-18.5),(50.5,-4.5),(52.5,-17),(56,-27),(60.5,-36),(63.5,-45),(47,-33.5),(71.,-34.8))])
# flowers on the bank under the lighthouse
f0,f1=sorted((sN((36.4,.5)),sN((21.4,-30)))); on=lambda q:r2([off(-d,v,v+.05)[0] for v,d in q]); ft=lambda t:f0+(f1-f0)*t; T1=np.linspace(0,1,15); wav=lambda t,a,k,o:a*np.sin(t*k+o); d0=lambda t:6.0+1.2*(2*t-1)**4; d3=lambda t:14.6-2.6*(2*t-1)**4-1.2*t; m1=lambda t:8.0+wav(t,.7,7.,.4); m2=lambda t:11.2+wav(t,.8,6.,2.); strip_=lambda a,b,q=T1:on([(ft(t),a(t)) for t in q]+[(ft(t),b(t)) for t in q[::-1]])
lo_,mi_,hi_=np.linspace(0,1,15),np.linspace(.03,.46,8),np.linspace(.54,.97,8); FL=[[strip_(d0,m1),'bloomy'],[strip_(m1,m2,np.linspace(.02,.44,8)),'bloomp'],[strip_(m1,m2,np.linspace(.04,.42,8)),'bloomr'],[strip_(m1,m2,np.linspace(.56,.98,8)),'bloomw'],[strip_(m1,m2,np.linspace(.46,.54,3)),'bloomy'],[strip_(m2,d3),'bloomy']]; BED=strip_(lambda t:d0(t)-.7,lambda t:d3(t)+.8,np.linspace(-.03,1.03,17)); c=np.array([24.,-12.]); A=np.concatenate([q for q,_ in FL]); W('gg-bank','','flowerbank',c,z=0.,r=22,args=dict(bands=[[r2(np.array(q)-c),m] for q,m in FL],ground=ground(A,c)))
W('gg-mole','','breakwater',(66.,404.),-90,z=-Z0,r=60,args=dict(line=r2(smooth(np.array([[40,462],[53,440],[64,412],[72,388]])-[66,404],2,4.))))
W('gg-mill','','whitemill',(-122.,330.),0,z=H(-122,330)); 
# garden pines
def pines(id,at): c=np.round(np.mean([p[:2] for p in at],0)); W(id,'','windpines',c,z=0.,r=float(np.ceil(max(np.hypot(p[0]-c[0],p[1]-c[1]) for p in at)+6)),args=dict(at=[[round(p[0]-c[0],2),round(p[1]-c[1],2),round(H(*p[:2]),2),round(float(p[2])),round(float(p[3]),2)] for p in at]))
GP=[(-16.,-17.5,35,1.3,3),(-21.5,-28.,75,1.05,2),(-6.6,-29.2,150,.92,3),(-37,-3.6,120,1.3,3),(-45,-15.6,200,1.2,0),(-53,-5,280,1.35,3),(-41,13,10,1.3,0),(-51,17,160,1.25,3),(-34,21,90,1.15,1)]; c=(-32,-4); W('gg-pines','','gardenpines',c,z=0.,r=38,args=dict(at=[[round(x-c[0],2),round(y-c[1],2),round(H(x,y),2),t,k,v] for x,y,t,k,v in GP]))
def grove(ring,n,gap,seed):
    g=np.random.default_rng(seed); A_=Polygon(ring); x0,y0,x1,y1=A_.bounds; Q=[]
    for _ in range(6000):
        p=(g.uniform(x0,x1),g.uniform(y0,y1))
        if len(Q)<n and A_.contains(Point(p)) and all(np.hypot(p[0]-q[0],p[1]-q[1])>gap for q in Q) and min(LineString(np.array(v['line'],float).reshape(-1,2)*[1,-1]).distance(Point(p)) for v in SS['paths'])>5: Q.append((*p,g.uniform(0,360),g.uniform(6.2,8.8)))
    return Q
pines('gg-grove1',grove([[-142,322],[-160,300],[-190,318],[-208,322],[-196,378],[-158,404],[-154,380],[-152,350]],46,3.7,1)); pines('gg-grove2',grove([[-146,-34],[-98,-30],[-38,-53],[-40,-68],[-78,-100],[-122,-98]],64,4.0,2)); pines('gg-grove3',grove([[-112,46],[-78,62],[-72,110],[-92,150],[-118,176],[-142,150],[-138,90]],62,4.0,3))
hedges=[dict(line=r2(q),w=w,h=h) for q,w,h in(*[(np.array([p-[.3,.1],p+[.3,.1]]),1.5,1.25) for p in par(FS[3:],1.5)[::4]],([[14.2,-.8],[15.6,2.2]],1.5,1.1),([[14.,10.6],[12.,15.],[9.4,20.]],2.2,1.5),([[8,13.],[4,18],[-4,20]],2.,1.4))]
# sea: rock on both sides of the drawn coastline, with a ragged edge
from shapely.ops import linemerge
C=linemerge([LineString(l['line']) for l in EX['lines'] if l['kind']=='coastline']); sq=Polygon([(-440,-440),(440,-440),(440,440),(-440,440)]); C=C.intersection(sq); C=max(getattr(C,'geoms',[C]),key=lambda l:l.length); sc=lambda p:C.project(Point(p))
def noise(n,k): w=np.convolve(rg.normal(size=n+4*k),np.hanning(2*k+3)[1:-1],'same')[2*k:2*k+n]; return w/w.std()
def strip(p,q,out,inn,amp,step=3.):
    a,b=sorted((sc(p),sc(q))); s=np.arange(a,b,step); c=np.array([C.interpolate(v).coords[0] for v in s]); t=np.array([np.subtract(C.interpolate(v+4).coords[0],C.interpolate(v-4).coords[0]) for v in s]); t/=np.hypot(*t.T)[:,None]; n=np.c_[t[:,1],-t[:,0]]; m=len(s); o_=np.maximum(1.5,out+amp*(noise(m,3)*.7+noise(m,1)*.5)); i_=np.maximum(2.,inn+amp*.5*noise(m,3)); g=Polygon(np.r_[c+n*o_[:,None],(c-n*i_[:,None])[::-1]]).buffer(0); g=max(getattr(g,'geoms',[g]),key=lambda v:v.area); return r2(g.simplify(.4).exterior.coords[:-1])
sea=C.interpolate(sc((104,44))+30).coords[0]; reef=[strip((110,135),(104,44),7,12,4),strip((104,44),(168,20),10,22,6),strip((168,20),(100,-52),9,26,6),strip((100,-52),(40,-130),6,12,4),strip((40,-130),(10,-260),5,7,3.5),strip((110,135),(20,184),6,8,3.5),strip((20,184),(-60,262),5,6,3)]
q_=np.array(C.coords); land_=Polygon(np.r_[q_,[[-470,q_[-1,1]],[-470,q_[0,1]]]]).buffer(0)
for _ in range(26):   # rocks off the shore
    v=rg.uniform(sc((60,170)),sc((60,-100))) if sc((60,170))<sc((60,-100)) else rg.uniform(sc((60,-100)),sc((60,170))); p=np.array(C.interpolate(v).coords[0]); t=np.subtract(C.interpolate(v+4).coords[0],C.interpolate(v-4).coords[0]); t/=np.hypot(*t); p=p+np.array([t[1],-t[0]])*rg.uniform(16,34); k=rg.uniform(3.0,6.5); reef.append(r2([(p[0]+np.cos(a)*k*rg.uniform(.7,1.3)*1.4,p[1]+np.sin(a)*k*rg.uniform(.7,1.3)) for a in np.arange(9)/9*2*np.pi]))
reef.append(r2(Polygon([[86,377],[63,377],[48,434],[24,449],[66,449]]).buffer(2.).exterior.coords[:-1]))
R=dict(name='간절곶',origin=dict(lat=o['lat'],lon=o['lon']),zones=[r2(Point(Lh).buffer(5).simplify(.4).exterior.coords[:-1])],style='sa',soil=False,face=0,pins=PINS,hedges=hedges,reef=reef,works=works,halls={})
json.dump(R,open('regions/ganjeolgot.json','w'),ensure_ascii=False,indent=None); print(len(PINS),'pins',len(works),'works',len(json.dumps(R))//1000,'KB')
circ=lambda c,r,n=40:r2([(c[0]+np.cos(t)*r,c[1]+np.sin(t)*r) for t in np.arange(n)/n*2*np.pi]); CP=(-137.,376.)
gr_=land_.buffer(-4.5).simplify(.6); gr_=max(getattr(gr_,'geoms',[gr_]),key=lambda v:v.area); grass=[r2(gr_.exterior.coords[:-1])]
YARD=[[-16.4,-.2],[-6.6,-3.2],[-6.4,-9.6],[4.6,-10.4],[7.2,-2.],[16.4,5.8],[19.5,6.8],[17.3,10.8],[14.3,9.2],[5.2,2.6],[-2.6,2.6],[-4.6,.3],[-15.4,3.6]]
beds=[dict(ring=r2(YARD),mat='greypaver',up=.07,sharp=1),dict(ring=band(3.0,5.6,sN((-68,252)),sN((12,-50))),mat='redasphalt',up=.06,sharp=1),dict(ring=band(-3.0,-4.3,sN((44,34)),sN((14,-46))),mat='redasphalt',up=.06,sharp=1),dict(ring=r2(APRON),mat='redasphalt',up=.10,sharp=1),dict(ring=BED,mat='duff',up=.11),dict(ring=band(-.07,.07,sN((-70,258)),sN((11,-50))),mat='yellow',up=.045,sharp=1),dict(ring=r2(Polygon(PLZ).buffer(.3).union(Polygon(band(5.3,7.,sN((41,8)),sN((22,-30)))).buffer(0)).buffer(.05).exterior.coords[:-1]),mat='soil',up=.06),dict(ring=[[24.2,16.4],[33.6,15.4],[36.6,18.6],[38.2,31.6],[24.2,32.6]],mat='greypaver',up=.09,sharp=1),dict(ring=circ(CP,12.4),mat='blockpaver',up=.09,sharp=1),dict(ring=circ(CP,4.6),mat='greypaver',up=.13,sharp=1),*[dict(ring=r2([(CP[0]+np.cos(a)*r_+np.cos(a+np.pi/2)*w_,CP[1]+np.sin(a)*r_+np.sin(a+np.pi/2)*w_) for r_,w_ in((6.,0),(7.2,1.25),(8.8,1.75),(10.2,1.25),(11.2,0),(10.2,-1.25),(8.8,-1.75),(7.2,-1.25))]),mat='redpaver',up=.13,sharp=1) for a in np.arange(8)*np.pi/4+.2],dict(ring=circ((-122.,330.),4.2),mat='greypaver',up=.09,sharp=1)]
FW=[np.array(q_['line'],float).reshape(-1,2)*[1,-1] for q_ in SS['paths'] if q_['kind']=='footway']; trails=[*[dict(line=r2(smooth(q_,1,1.5)),w=3.0,mat='blockpaver',up=.075) for q_ in FW if len(q_)<13],dict(line=r2(PA),w=2.8,mat='greygravel',up=.06),dict(line=r2(PB),w=2.5,mat='greygravel',up=.055),dict(line=r2(PC),w=2.5,mat='greygravel',up=.05),dict(line=r2(par(FS,-2.2)),w=1.7,mat='redpaver',up=.08)]
s=dict(main='ganjeolgot-light',view=[84.,29.,3.2, 36.,-7.,4.5],coast=True,hill=True,infill=False,towers=False,low=True,low_suburbs=True,grass=grass,clear=[[20,0,72],[-27,-36,20],[62,425,60]],pine=.92,trees=5200,reefs=dict(cell=1.45,mat='searock'),scrub=[[r2([[90,-18],[100,-10],[106,20],[98,55],[90,95],[76,128],[71,112],[84,64],[90,20],[86,-6]]),420,.22,'broadleaved',2.0]],beds=beds,trails=trails)
open(f'sites/{SID}.json','w').write('{\n'+',\n'.join(' '+json.dumps(k)+': '+json.dumps(v,ensure_ascii=False) for k,v in s.items())+'\n}\n')
L_=open('landmarks.json').read().split('\n'); i=[i for i,l in enumerate(L_) if '"id":"ganjeolgot-light"' in l.replace(' ','')]; assert len(i)==1; j=dict(id='ganjeolgot-light',name='간절곶 등대',make='capelight',args=dict(h=17.0),turn=-107,lat=round(o['lat']+Lh[1]/110574.,7),lon=round(o['lon']+Lh[0]/(111320*np.cos(np.radians(o['lat']))),7),note='자리는 도로와 둘레 시설이 함께 찍힌 사진 여섯 장에서 되짚은 값. 높이 17 m 는 등대 안내 자료'); L_[i[0]]=json.dumps(j,ensure_ascii=False)+(',' if L_[i[0]].rstrip().endswith(',') else ''); open('landmarks.json','w').write('\n'.join(L_))
