import sys,os,json,math; sys.path.insert(0,os.path.expanduser('~/.cache/msa-diorama/lane-jeju')); from lib import *; sys.path.insert(0,os.getcwd())
import numpy as np, land; from shapely.geometry import Polygon,LineString,Point,box; from shapely.ops import unary_union; from scipy.interpolate import LinearNDInterpolator; from scipy.ndimage import gaussian_filter
sid='tour-129152'; LAT,LON=34.744944,127.76617; R0=land.Relief(LAT,LON,450,hill=True); SEA=float(R0.z0); Z0=-round(SEA,2); print('sea',Z0)
big=lambda p:p if p.geom_type=='Polygon' else max(p.geoms,key=lambda g:g.area)
# ---- the edge of the rocks in the water, clockwise from the breakwater in the west (read off the aerial picture by eye)
R1=[(-304,-58),(-300,-78),(-289,-80),(-287,-88),(-281,-98),(-283,-108),(-272,-115),(-263,-126),(-253,-135),(-242,-145),(-232,-154),(-222,-160),(-224,-168),(-218,-173),(-205,-170),(-199,-163),(-192,-157),(-184,-152)]
R2=[(-184,-152),(-190,-158),(-197,-165),(-199,-176),(-190,-179),(-180,-180),(-177,-168),(-179,-157)]
R3=[(-179,-157),(-174,-165),(-168,-172),(-165,-179),(-152,-185),(-140,-188),(-133,-187),(-128,-181)]
R4=[(-128,-181),(-131,-189),(-138,-194),(-133,-200),(-118,-208),(-100,-211),(-88,-212),(-80,-221),(-60,-222),(-45,-221),(-40,-224),(-30,-219),(-23,-213),(-27,-203),(-36,-197),(-41,-187)]
R5=[(-41,-187),(-36,-186),(-28,-191),(-18,-195),(-8,-199),(0,-197),(15,-189),(24,-182),(27,-174),(25,-165),(18,-153),(11,-143),(4,-134),(-2,-127)]
R6=[(-2,-127),(3,-126.5),(9,-131),(15,-138),(22,-145),(30,-151),(38,-152),(44,-158),(60,-160),(72,-155),(78,-149),(76,-141),(71,-128)]
R7=[(71,-128),(77,-139),(84,-146),(95,-150),(105,-156),(115,-158),(125,-163),(135,-167),(146,-172),(158,-170),(168,-163),(165,-155),(160,-151),(164,-147),(158,-140),(148,-138),(140,-133),(130,-125),(118,-116)]
R8=[(118,-116),(128,-119),(136,-121),(145,-128),(153,-132),(162,-132),(172,-136),(183,-138),(193,-133),(198,-123),(205,-120),(215,-116),(225,-108),(235,-103),(239,-96),(235,-89),(225,-84),(214,-80.5),(204,-77)]
R9=[(204,-77),(212,-79),(228,-81),(240,-79),(246,-72),(243,-62),(238,-55.5),(229,-54),(220,-57),(229,-52),(238,-52),(247,-52),(252,-44),(245,-33),(236,-27),(227,-20),(216,-6)]
R10=[(216,-6),(226,-12),(236,-20),(247,-28),(256,-32),(266,-36),(270,-28),(263,-20),(252,-17),(242,-14.5),(250,-11),(262,-8),(272,-8),(278,0),(277,12),(273,28),(269,40),(260,42),(252,42)]
R11=[(252,42),(244,52),(236,60),(222,68),(209,76),(197,80),(201,87),(212,87),(220,76),(230,74),(238,78),(242,87),(232,96),(220,101),(205,102),(192,103),(186,109),(178,112),(174,120),(178,114),(190,112),(193,124),(186,134),(172,133),(158,131)]
R12=[(158,131),(150,137),(135,140),(120,146),(108,151),(96,162),(88,166),(93,171),(80,172),(65,176),(50,183),(40,194),(33,206),(28,218),(20,232),(10,240)]
RIM=sum([q[:-1] for q in(R1,R2,R3,R4,R5,R6,R7,R8,R9,R10,R11)],[])+R12
QUAY=[(-4,240),(-4.5,262),(-11,262),(-12,190),(-13.5,140),(-12,118),(-10.5,98),(-12,86),(-18,77),(-36,70),(-60,50.5),(-95,23),(-120,2),(-145,-28),(-152,-30),(-170,-22),(-195,-12),(-219,-24),(-240,-28),(-279,-29),(-300,-39),(-312,-46),(-312,-58)]
ISL=Polygon(RIM+QUAY).buffer(0); ISL=big(ISL); rim=LineString(RIM)
FLAT_=Polygon([(-312,-58),(-312,-46)]+QUAY[::-1][2:]+[(-4,240),(3,240),(8,214),(9,188),(10,168),(8,150),(17,146),(22,126),(10,117),(3,100),(4,80),(-7,34),(-8,6),(-10,-12),(-14,-32),(-26,-40),(-34,-58),(-50,-67),(-72,-68),(-100,-64),(-126,-70),(-137,-80),(-160,-80),(-182,-77),(-207,-68),(-224,-50),(-262,-43),(-290,-52),(-300,-57)]).buffer(0)
YARD=Polygon([(99,-50),(104,-42),(122,-35),(134,-29),(147,-31),(153,-39),(153,-72),(147,-80),(135,-84),(120,-82),(108,-77),(100,-64)])
QZ=3.0; YZ=26.
def cliff(x,y):
    """height of the bare rock, read from photographs: the western face is the highest"""
    P=[(-295,-60,5.5),(-260,-125,7),(-210,-165,7),(-150,-182,7),(-90,-210,7.5),(-35,-210,7),(4,-180,5.6),(16,-172,5.),(-16,-183,8.),(-4,-128,11),(40,-146,8),(75,-145,8),(120,-155,9),(160,-160,7.5),(125,-122,8),(180,-130,9),(230,-100,8),(240,-70,8.5),(245,-40,8.5),(260,-25,7),(270,10,10),(255,42,10),(215,85,7.5),(185,122,7),(140,138,6),(95,160,4.5),(60,176,4),(25,215,3.)]
    w=np.array([1/((x-a)**2+(y-b)**2+60)**1.5 for a,b,_ in P]); return float((w*np.array([q[2] for q in P])).sum()/w.sum())
BARE=[(-295,-70,6),(-270,-118,9),(-240,-146,9),(-205,-168,15),(-190,-172,17),(-165,-172,10),(-145,-186,9),(-110,-206,10),(-75,-215,11),(-45,-212,17),(-5,-190,14),(8,-180,22),(18,-170,20),(8,-145,5),(0,-128,4),(25,-143,9),(45,-152,13),(70,-148,13),(90,-148,8),(120,-158,9),(145,-165,13),(162,-158,17),(150,-142,8),(125,-120,7),(165,-130,14),(190,-128,20),(215,-106,22),(232,-94,26),(215,-80,12),(240,-68,28),(225,-56,20),(245,-40,26),(225,-20,22),(255,-24,18),(270,0,28),(268,35,17),(245,50,8),(215,72,7),(215,85,24),(235,88,26),(195,102,12),(178,120,16),(150,135,5),(100,158,4),(60,176,4),(30,212,8)]
def bare(x,y):
    w=np.array([1/((x-a)**2+(y-b)**2+40)**2 for a,b,_ in BARE]); return float((w*np.array([q[2] for q in BARE])).sum()/w.sum())
def hill(x,y):
    """the ground under the trees: the surface model less the height of the crowns"""
    z=float(np.mean([R0.raw(np.array([x+a]),np.array([y+b]))[0] for a in(-6,0,6) for b in(-6,0,6)])); return max(z-min(9.5,.30*z),0)
def hg(x,y):
    p=Point(x,y)
    if not ISL.contains(p): return 0.
    if FLAT_.contains(p): return QZ
    d=rim.distance(p); c=cliff(x,y); b_=bare(x,y); h=min(hill(x,y),c+.3+.95*max(0,d-b_*.8)); h=max(h,min(c+.3+.55*max(0,d-b_*.8),c*.9*min(1,d/(b_*.8)))); df=FLAT_.distance(p); h=min(max(h,4.5),QZ+.3+.95*df)
    dy=YARD.distance(p); k=np.clip(dy/16,0,1); return YZ if dy==0 else YZ*(1-k)+h*k if h<YZ else min(h,YZ+.45*dy)
if os.environ.get('GRID'):
    for y in range(240,-241,-24): print('%5d'%y,' '.join('%4.0f'%hg(x,y) for x in range(-312,290,24)))
ax=np.linspace(-450,450,76); G=np.array([[hg(x,y) for y in ax] for x in ax]); PINS=[]; 
for i,x in enumerate(ax):
    for j,y in enumerate(ax):
        p=Point(x,y); z=G[i,j]
        if ISL.contains(p) and not FLAT_.contains(p):
            d=rim.distance(p)
            e_=max(bare(x,y)-3,11.5)
            if d<e_: z=0.
            elif d<e_+12: z=max(z-.4,0)*(d-e_)/12
        if 1: PINS.append([round(float(x),1),round(float(y),1),round(float(z)+Z0,2)])
# ---- rocks
TG=json.load(open(os.environ['S']+'/od/gz.json')) if os.path.exists(os.environ['S']+'/od/gz.json') else None
def rock(id_,name,line,c,w=32.,note='윤곽은 항공 사진, 높이는 사진 비례로 어림한 추정',extra=(),**k):
    L=LineString(line); w=min(w,max(bare(*L.interpolate(t,True).coords[0]) for t in np.linspace(.05,.95,19))*1.05+15); P=big(L.buffer(w,cap_style=1,join_style=1).intersection(ISL).union(Polygon(line).buffer(0).intersection(ISL) if k.pop('full',0) else Point(line[0]).buffer(.01)).buffer(.2)); r=np.random.default_rng(k.get('seed',1)); sp=[]
    for d,f in((1.7,.34),(3.4,.66),(6.,1.),(9.,None),(12.5,None),(17.,None),(22.5,None),(28.5,None),(36.,None)):
        q=P.buffer(-.3).intersection(rim.buffer(d).boundary); 
        for g in getattr(q,'geoms',[q]):
            if g.is_empty or 'Line' not in g.geom_type: continue
            for t in np.arange(r.uniform(1,4),g.length,5.5 if d<9 else 8.):
                x,y=g.interpolate(t).coords[0]; cz=cliff(x,y); z=cz*(f*r.uniform(.72,1.22) if f<1 else r.uniform(.86,1.14)) if f else hg(x,y)+(.55 if d<bare(x,y)+2 else .3); sp.append((x,y,z))
    sp+=list(extra); rel=lambda q:[[round(float(v[0]-c[0]),1),round(float(v[1]-c[1]),1),*[round(float(e),2) for e in v[2:]]] for v in q]
    a=dict(ring=(np.array(P.simplify(.5).exterior.coords)[:-1]-c).round(1).tolist(),spots=rel(sp),mat='crag',green='turfcrag',surf=.9,cell=.95,size=1.9,edge=[1.2,3.6],lean=.06,bed=.45,thick=[1.3,3.6],dip=[.10,-.05],ribs=.55,joints=[3.4,4.8,.12,-.07,.95,.8],turf=[9,99],zones=[[1.15,'basalt']],deep=2.5); a.update(k)
    for q in('horns','pillars'):
        if q in a: a[q]=rel(a[q])
    if 'holes' in a: a['holes']=[[*rel([h[:2]])[0],*rel([h[2:4]])[0],*h[4:]] for h in a['holes']]
    put(sid,*c,dict(id=id_,name=name,make='skerry',z=Z0,r=60,keep=1,clear=False,turn=-90,note=note,args=a)); return P
ROCK=[rock('odongdo-cliff-w','서쪽 벼랑',R1,(-255,-115),seed=11,turf=[9,99]),
 rock('odongdo-cliff-sw','',R1[-1:]+R2+R3[1:],(-175,-165),seed=12,turf=[9,99]),
 rock('odongdo-cliff-s','',R4,(-75,-200),seed=13,turf=[9,99]),
 rock('odongdo-yonggul','용굴',R5+R6[1:6],(-2,-160),seed=14,full=1,turf=[9,99],holes=[[-.5,-129,-11.5,-117.5,-1.2,4.4,9.]],extra=[(-6,-122,15),(-12,-116,16),(-2,-118,15),(4,-120,13),(-8,-130,14),(8,-126,12)]),
 rock('odongdo-rocks-s','바람골',R6[5:]+R7[1:5],(62,-145),seed=15),
 rock('odongdo-rocks-se','',R7[4:],(135,-147),seed=16,full=1,w=30),
 rock('odongdo-rocks-e','',R8,(190,-115),seed=17),
 rock('odongdo-rocks-e2','',R9,(232,-58),seed=18),
 rock('odongdo-rocks-e3','',R10,(252,2),seed=19),
 rock('odongdo-rocks-ne','',R11,(208,92),seed=20,w=28,cell=1.,size=2.),
 rock('odongdo-shore-n','',R12,(85,168),seed=21,w=24,cell=1.,size=2.,thick=[.7,1.9])]
# ---- the lighthouse and its yard
import landmarks as LM
def it(id_,x,y,make,z,r,args=None,turn=-90,name='',note='',**k): put(sid,x,y,dict(id=id_,name=name,make=make,z=round(z,2),r=r,keep=1,clear=False,turn=turn,note=note,**({'args':args} if args else {}),**k))
YD=Z0+YZ; EST='자리는 항공 사진, 모양과 높이는 사진 비례로 어림한 추정'
it('odongdo-light',135.,-73.5,'octolight',YD+.12,14,turn=-90-52,name='오동도등대',note='높이 27 m 는 안내 자료, 모양은 사진 두 장',skip=['way/375057117'],flat=0)
ca,sa=math.cos(math.radians(11.5)),math.sin(math.radians(11.5)); HC=(118.5,-50.)   # exhibition house, turned with the map
it('odongdo-hall',*HC,'exhibithall',YD+.1,24,dict(blocks=[[-15.3,-9.,-8.6,1.6],[-9.,.2,-6.6,3.2],[.2,7.2,-4.9,5.2],[7.2,15.6,-3.9,6.6]],porch=[-14.4,-9.6,-10.6]),turn=-90+11.5,name='오동도 등대홍보관',note='평면은 지도, 높이와 창은 사진 비례 추정',skip=['way/1380218131'])
it('odongdo-yardhouse',143.2,-57.1,'cliffhouse',YD+.1,12,dict(parts=[dict(profile=[[-5.2,0],[5.2,0],[5.2,4.4],[-5.2,4.4]],y=[-5.,5.],wall='wallpale',roof='roof_green',kerb=.7,open=[[0,-3.8,1.,-1.,2.9,'glass'],[0,1.,1.,3.8,2.9,'glass'],[3,-3.,.1,-1.,2.4,'louvre'],[3,1.,1.,3.4,2.9,'glass'],[2,-3.5,1.2,-1.,2.9,'glass'],[2,1.,1.2,3.5,2.9,'glass'],[1,-3.,1.2,3.,2.9,'glass']])]),turn=-90-8,note='평면은 지도, 높이는 추정',skip=['way/531240826'])
it('odongdo-shed',147.3,-38.9,'cliffhouse',YD+.1,8,dict(parts=[dict(profile=[[-2.6,0],[2.6,0],[2.6,3.2],[-2.6,3.2]],y=[-3.9,3.9],wall='white',kerb=.3,open=[[3,-2.,.1,-.6,2.3,'louvre'],[0,-1.4,1.,1.4,2.2,'glass']])]),turn=-90-8,note='평면은 지도, 높이는 추정',skip=['way/1380218132'])
it('odongdo-horns',144.6,-72.,'hornrow',YD+.1,12,turn=-90+58,note=EST); it('odongdo-snail',127.6,-76.6,'snail',YD+.14,3,turn=-90+20,note=EST)
it('odongdo-compass',124.5,-69.,'compass',YD+.13,4,turn=-90+5,note='자리와 크기는 항공 사진'); it('odongdo-radar',108.5,-60.5,'radartower',YD+.1,6,dict(h=16.5),note=EST)
def rel(P,c): return [[round(float(a-c[0]),2),round(float(b-c[1]),2)] for a,b in P]
yc=(126.,-60.); yq=[(100.5,-62),(102,-47),(112,-38),(126,-33),(138,-30.5),(150,-33),(152.5,-42),(152,-70),(146,-78.5),(135,-82.5),(121,-80),(108,-73)]
it('odongdo-yard',*yc,'patches',YD+.02,32,dict(layers=[[rel(yq,yc),'paveblock'],[rel([(109,-60),(124,-55),(133,-53.5),(137,-70),(131,-78),(121,-78.5),(111,-71)],yc),'greypaver'],[rel([(110,-59.6),(124,-55.5),(129,-53.6),(132,-57),(124,-59.),(117,-62),(112.5,-63)],yc),'bluestone'],[rel([(115.2,-60.8),(120.6,-59.7),(120.,-55.9),(114.8,-57.)],yc),None],[rel([(122,-58.6),(127,-57.6),(126.5,-54.),(121.6,-54.9)],yc),None]]),note='바닥 무늬는 항공 사진')
# ---- the square by the quay
PD=Z0+QZ; pc=(-90.,-10.); R_=lambda P:rel(P,pc)
OUT=[(-312,-46),(-300,-39),(-279,-29),(-240,-28),(-219,-24),(-195,-12),(-170,-22),(-152,-30),(-145,-28),(-120,2),(-95,23),(-60,50.5),(-36,70),(-18,77),(-12,86),(-8.5,90),(1.5,90),(-3,78),(-8,60),(-15,34),(-13,10),(-11,4),(-11.5,-14),(-17.5,-17),(-22.5,-34),(-27.5,-33),(-32,-31),(-42,-30.5),(-56,-33.5),(-66,-39),(-73,-47),(-77,-58),(-84,-58),(-97,-52),(-111,-40),(-117,-29),(-136,-38),(-150,-44),(-172,-45.5),(-187,-42),(-208,-35.5),(-240,-33.5),(-262,-34),(-280,-37.5),(-300,-47),(-309,-53)]
def band(line,w): return [list(q) for q in np.round(np.array(big(LineString(line).buffer(w,cap_style=2,join_style=1)).exterior.coords)[:-1],1).tolist()]
off=lambda l,d:list(LineString(l).parallel_offset(abs(d),'left' if d>0 else 'right',join_style=1).coords)
ROAD=[(-300,-43.5),(-279,-33.5),(-258,-31),(-215,-31.5),(-186,-38),(-170,-39.5),(-150,-36.5),(-131,-24),(-95,-2),(-60,17),(-44,28),(-33,38),(-24,52),(-16,70),(-8,88)]
PINK=[(-142,-29),(-128,-20.5),(-95,1.5),(-62,20),(-46,31),(-36,42),(-27,56),(-20,71)]
import math as mt
STAR=[(round(-41.5+(12.5 if i%2==0 else 6.8)*mt.cos(mt.radians(8+i*11.25)),1),round(41.5+(12.5 if i%2==0 else 6.8)*mt.sin(mt.radians(8+i*11.25)),1)) for i in range(32)]; CORE=[(round(-41.5+5.8*mt.cos(t),1),round(41.5+5.8*mt.sin(t),1)) for t in np.arange(20)*mt.pi/10]
ARC=[(-30.5,26),(-23.5,23.5),(-21,29),(-18,38),(-15,46),(-18,47.5),(-23,39),(-28.5,33)]; MINT=[(-41,22.5),(-31,27),(-30.5,26),(-23.5,23.5),(-20,24),(-15,34),(-5,66),(-1,80),(-8,80),(-11,66),(-17,48),(-15,46),(-18,38),(-12,21),(-9,4),(-18,4.5),(-25,13),(-31,19)]
LAWN1=[(-113,-28),(-91,-10.5),(-75.5,-28.5),(-84,-42),(-86,-54),(-97,-51),(-110,-40)]; LAWN2=[(-69,4),(-55,13),(-42,20.5),(-35,20),(-30,15.5),(-20,2),(-19.5,-15.5),(-26,-17),(-40,-15.5),(-50,-16.5),(-60.5,-18.5),(-64,-8)]
GREY=[(-91,-8),(-72,4),(-68,1),(-62.5,-13),(-55,-28.5),(-65,-35),(-75.5,-28),(-83,-17)]; STEP=[(-75.5,-58),(-72,-46),(-65,-37.5),(-55.5,-32),(-42,-29),(-28.5,-31.5),(-29,-27.5),(-42,-25),(-56.5,-28),(-68,-34.5),(-76,-44.5),(-79.5,-57)]; BRICK=[(-19,4),(-11,3.5),(-11.5,-14),(-18,-16)]; PALE=[(-25.5,-17),(-18,-17.5),(-22,-34),(-27.5,-33)]
LAY=[[OUT,'greypaver'],[band(ROAD,3.6),'slatestone'],[band(off(ROAD,3.1),.07),'yellow'],[band(off(ROAD,-3.1),.07),'yellow'],[band(PINK,1.1),'blushpaint' if False else 'redpaver'],[STAR,'sunsetpaint'],[CORE,'honeypaint' if False else 'yellow'],[MINT,'mintpaint'],[ARC,'yellow'],[GREY,'slatestone'],[STEP,'redpaver'],[BRICK,'redpave'],[PALE,'pavewash'],[LAWN1,None],[LAWN2,None]]
it('odongdo-square',*pc,'patches',PD+.05,230,dict(layers=[[R_(q),m] for q,m in LAY]),note='바닥 무늬는 항공 사진을 눈으로 읽은 것')
for k,(a,b) in enumerate([(0,6),(6,14),(14,19)]):   # the edge of the quay in the same colours, walled down into the water
    Q=[OUT_ for OUT_ in OUT[:20]][a:b+1]; c=Q[len(Q)//2]; w=4.; L_=LineString(Q); inn=list(L_.parallel_offset(w,'right',join_style=2).coords); inn=inn[::-1] if math.hypot(inn[0][0]-Q[0][0],inn[0][1]-Q[0][1])<math.hypot(inn[-1][0]-Q[0][0],inn[-1][1]-Q[0][1]) else inn
    ring=[*Q,*inn]; P_=np.array(ring); ar=.5*np.sum(P_[:,0]*np.roll(P_[:,1],-1)-P_[:,1]*np.roll(P_[:,0],-1)); wet=[1]*(len(Q)-1)+[0]*(len(ring)-len(Q)+1)
    if ar<0: ring=ring[::-1]; n=len(ring); wet=[1 if i>=n-len(Q) and i<n-1 else 0 for i in range(n)]
    it(f'odongdo-quay-{k+1}',*c,'harbourquay',Z0,90,dict(rings=[[rel(ring,c),QZ+.02,wet]],top='concrete'),note='윤곽은 항공 사진')
Q2=[(-8.5,88),(-10.5,98),(-12,118),(-13.5,140),(-12,190),(-11,240),(-4,262),(4,262),(-2.5,232),(3,214),(10,190),(10,168),(8.5,151),(16,146),(22.5,126),(12,117),(3,100),(1.5,88)]; c=(-5.,170.); P_=np.array(Q2); ar=.5*np.sum(P_[:,0]*np.roll(P_[:,1],-1)-P_[:,1]*np.roll(P_[:,0],-1)); wet=[1]*5+[0]*(len(Q2)-5)
if ar<0: Q2=Q2[::-1]; n=len(Q2); wet=[0]*(n-6)+[1]*5+[0]
it('odongdo-quay-4',*c,'harbourquay',Z0,100,dict(rings=[[rel(Q2,c),QZ+.02,wet]],top='pavewash'),note='윤곽은 항공 사진')
it('odongdo-canopies',-72.,20.5,'quaycanopies',PD+.06,14,dict(at=[[-9.2,-5.2,0,31],[-3.6,-1.5,0,31],[2.1,2.,0,31],[7.6,5.,0,28]]),note=EST); it('odongdo-canopies-2',-19.,36.,'quaycanopies',PD+.06,16,dict(at=[[-4.,-8.,0,60],[-.8,-2.2,0,62],[2.,4.,0,64],[4.2,10.,0,68]],w=6.,d=3.6),note=EST)
it('odongdo-turtleship',-127.,-50.6,'turtlewarship',PD+.1,10,turn=-90+129,name='거북선',note=EST); it('odongdo-panokseon',-144.4,-65.2,'panokseon',PD+.1,11,turn=-90+124.4,name='판옥선',note=EST)
it('odongdo-stone',-145.7,-46.5,'namestone',PD+.05,9,turn=127,name='약무호남 시무국가 비',note=EST)
hedge=lambda c,a,l,w:[[[round(l*math.cos(a)*e+w*math.sin(a)*f,1),round(l*math.sin(a)*e-w*math.cos(a)*f,1),0.] for e,f in q] for q in([(-1,-1),(1,-1)],[(1,-1),(1,1)],[(1,1),(-1,1)],[(-1,1),(-1,-1)])]
for i,c in enumerate([(-127.,-50.6),(-144.4,-65.2)]): it(f'odongdo-hedge-{i+1}',*c,'clipped',PD+.02,12,dict(lines=hedge(c,math.radians(127),9.4,4.6),w=.8,h=.72,mats=['boxsprig']),note=EST)
rs=np.random.default_rng(8); SW=[]
for x,y in zip(rs.uniform(-162,-112,1500),rs.uniform(-74,-30,1500)):
    q=Point(x,y); u,v=[((x-X0)*math.cos(math.radians(127))+(y-Y0)*math.sin(math.radians(127)),-(x-X0)*math.sin(math.radians(127))+(y-Y0)*math.cos(math.radians(127))) for X0,Y0 in((-127.,-50.6),(-144.4,-65.2))]
    near=[max(abs(p_)-10.6,abs(q_)-5.8) for p_,q_ in(u,v)]; f_=(x+158)*.6-(y+32)*.8
    if min(near)<0 or min(near)>5 and math.hypot(x+145.7,y+46.5)>9 or f_<13.6 or f_>34 or LineString(ROAD).distance(q)<5 or math.hypot(x+145.7,y+46.5)<2.8 or min([9]+[math.hypot(x+128-a,y+44-b) for a,b,_ in SW])<1.25: continue
    SW.append([round(float(x+128),1),round(float(y+44),1),round(float(rs.uniform(.85,1.35)),2)])
it('odongdo-straw',-128.,-44.,'strawwraps',PD+.05,24,dict(at=SW[:95]),note='겨울 사진에 보이는 짚 싸개, 자리는 추정'); print('straw',len(SW))
# ---- by the long hall
cc=(0.,150.); W1=[(-3.4,177.5),(-3.4,141),(-.6,136.4),(14.2,121.2),(23.,125.6),(8.,136.3),(5.3,150),(7.1,177.5)]; W2=[(-7.8,187.),(-7.9,174.5),(4.3,174.5),(4.8,188.6),(2.6,190.2),(0.2,188.6),(-2.5,189.)]; W3=[(-7.9,174.4),(-8.3,140.6),(-3.5,140.6),(-3.5,174.4)]
it('odongdo-camellia',*cc,'camellia',PD+.06,45,dict(wings=[[rel(W1,cc),3,[0,1,2,3,7],[]],[rel(W2,cc),2,[0,6],[]],[rel(W3,cc),2,[0],[2]]],tower=rel([(9.4,142.8)],cc)[0],terraces=[[rel([(-8.4,140.5),(-10.6,126.4),(-1.3,120.3),(1.4,124.6),(-1.,136.5),(-3.5,140.5)],cc),4.]]),name='오동도 카멜리아',note='평면은 지도와 항공 사진, 높이와 창은 사진 비례 추정',skip=['way/531240824'])
it('odongdo-landship',-1.,203.5,'excursion',PD+1.9,18,dict(l=26.,b=7.6,tiers=[[-.44,.16,2.4,.3]],house=[-.36,-.16,2.3],stand=1.,glassroof=False,mast=4.),turn=-90+83+12,note=EST,skip=['way/1380218130'])
it('odongdo-ferry',-61.,159.,'excursion',Z0,32,dict(l=62.,b=11.5),turn=-90-48.5,name='유람선',note=EST); it('odongdo-pontoon',-72.,149.,'slabs',Z0,26,dict(floors=[[[[-18.5,17.],[-13.5,22.2],[15.5,-10.2],[10.,-17.]],1.15,'concrete','tideconcrete']],down=1.9),note='윤곽은 항공 사진')
it('odongdo-gangway',-47.,127.,'climb',Z0,16,dict(paths=[[[-8.,10.,1.3],[6.,-6.5,2.2]]],w=3.4,rail='postred',mat='decking'),note=EST); it('odongdo-gangway-2',-37.,112.,'climb',Z0,12,dict(paths=[[[-4.,8.5,2.2],[5.,-1.,3.02]]],w=2.,rail='steel',mat='concrete'),note=EST)
it('odongdo-pier',-28.,107.,'slabs',Z0,20,dict(floors=[[[[-16.,5.],[-16.,-3.5],[20.,-6.],[20.,2.5]],3.,'pavewash','tideconcrete']],down=6.5),note='윤곽은 항공 사진'); it('odongdo-pontoon-2',-59.,89.5,'slabs',Z0,24,dict(floors=[[[[-17.5,-15.2],[-14.6,-18.],[18.,9.6],[15.2,13.]],1.,'deckwood','tideconcrete']],down=1.8),note='윤곽은 항공 사진')
# ---- causeways and the footbridge
ML=[(-925,-397),(-742,-292.5),(-559,-188),(-461,-134.5),(-400,-101),(-360,-79.5),(-313,-53.5),(-298,-45)]; c=(-430.,-118.)
for k,(a,b) in enumerate([(3,8),(0,4)]):
    c=(-385.,-93.) if k==0 else (-690.,-262.); it(f'odongdo-causeway-{k+1}',*c,'causeway',Z0,120 if k==0 else 270,dict(line=rel(ML[a:b],c),w=9.,top=3.,wall=3.6,side=-1,pods=7,size=1.7 if k==0 else 1.9,rail=1,lamps=6,seed=5+k),note='자리는 지도, 단면은 항공 사진과 사진으로 어림한 추정',beyond=700)
BL=[(-559,-189),(-558,-182),(-556,-174),(-554,-169),(-539,-148),(-526,-133),(-511,-120),(-497,-109),(-481,-99),(-454,-86),(-438,-81),(-422,-78),(-404,-76),(-385,-76),(-358,-79.5)]; c=(-455.,-100.)
it('odongdo-bridge',*c,'bluebridge',Z0,115,dict(line=rel(BL,c),w=5.2,top=3.3,rounds=[[-25.5,-1.5,10.]],shelters=[[0.5,7.5,26,9.],[-40.,-16.,40,7.]]),name='오동도 바다 산책교',note='자리는 지도, 모양은 사진',beyond=300,skip=['way/568320096','way/568320097'])
it('odongdo-bridge-2',-471.,-117.,'bluebridge',Z0,30,dict(line=rel([(-477.,-108.),(-461.,-135.)],(-471.,-117.)),w=5.,top=3.28),note='자리는 지도',beyond=300)
NL=[(-3.5,255),(8,290),(23,335),(38,382),(52,428),(66,474),(78,512),(92,556),(106,600),(119,636),(127,652),(126,668),(113.5,701),(95,737),(77,775),(52,821),(34,858)]
for k,(a,b) in enumerate([(0,7),(6,17)]):
    c=(38.,385.) if k==0 else (90.,690.); it(f'odongdo-mole-{k+1}',*c,'causeway',Z0,150 if k==0 else 200,dict(line=rel(NL[a:b],c),w=10.,top=3.,wall=1.5,side=-1,pods=5,size=1.25,lamps=0,seed=9+k,**(dict(head=44.,light=9.) if k else {})),note='자리는 항공 사진, 단면과 등대 높이는 추정',beyond=700)
ar_=[]; rb=np.random.default_rng(6)
while len(ar_)<150:
    x,y=rb.uniform(6,40),rb.uniform(196,262); xm=np.interp(y,[196,215,240,262],[12,4,0,2]); w=np.interp(y,[196,205,240,262],[8,30,26,12])
    if xm<x<xm+w: ar_.append([round(x-20,1),round(y-228,1),round(2.9*(1-(x-xm)/w)-.2,2),round(float(rb.uniform(1.1,2.2)),2),.7])
it('odongdo-rubble',20.,228.,'rockarmour',Z0,40,dict(at=ar_,mats=['buffcrag','stone']),note='자리는 항공 사진, 크기는 추정')
# ---- timber decks on the rocks
it('odongdo-deck-cave',46.,-130.,'climb',Z0,22,dict(paths=[[[0,18,13.5],[1,6,11.5],[6,-2,9.],[10,-6,8.2]],[[10,-6,8.2],[16,-8,8.2]],[[10,-6,8.2],[7,-11,5.6],[2,-13,5.4]]],w=2.2,rail='oxidesteel',mat='decking',legs=5.),note=EST)
it('odongdo-deck-east',210.,-89.,'shoredeck',Z0+9.2,12,dict(ring=[[-6.,-5.],[6.,-5.],[6.,5.],[-6.,5.]],z=.5,deep=4.),note='자리는 항공 사진')
# ---- white water round the foot of the rocks
SF=[]
for off,w,z in((.7,3.6,.05),(3.0,3.0,.03)):
    L=Polygon(ISL.exterior).buffer(off).exterior; pts=[L.interpolate(t) for t in np.arange(0,L.length,2.5)]; cur=[]
    for p in pts+[None]:
        ok=p is not None and rim.distance(p)<off+1.5 and not(p.y>150)
        if ok: cur.append((p.x,p.y))
        elif len(cur)>6: SF.append([cur,w,z]); cur=[]
        else: cur=[]
for i,(q,w,z) in enumerate(SF):
    for j in range(0,len(q),60):
        seg=q[j:j+62]; 
        if len(seg)>6: c=seg[len(seg)//2]; it(f'odongdo-surf-{i+1}{chr(97+j//60)}',*c,'surf',Z0,90,dict(lines=[[rel(seg,c),w,z]],seed=i*7+j))
# ---- trees that stand on the rocks, by the height of the rock itself
import prev,trimesh; from trimesh.ray.ray_pyembree import RayMeshIntersector
NAMES=['odongdo-cliff-w','odongdo-cliff-sw','odongdo-cliff-s','odongdo-yonggul','odongdo-rocks-s','odongdo-rocks-se','odongdo-rocks-e','odongdo-rocks-e2','odongdo-rocks-e3','odongdo-rocks-ne','odongdo-shore-n']
os.environ['SID']=sid; V,F,_=prev.load(NAMES); ray=RayMeshIntersector(trimesh.Trimesh(V,F,process=False))
def rz(P):
    O=np.c_[np.asarray(P,float),np.full(len(P),90.)]; loc,ir,_=ray.intersects_location(O,np.repeat([[0,0,-1.]],len(O),0),multiple_hits=False); z=np.full(len(O),np.nan); z[ir]=loc[:,2]+Z0; return z   # the loader counts from the sea
if not RayMeshIntersector: raise SystemExit
TJ=json.load(open(f'../../public/dioramas/tours/{sid}.json')); PATHS=[[(p['line'][i],-p['line'][i+1]) for i in range(0,len(p['line'])-1,2)] for p in TJ['paths'] if len(p['line'])>3]; PL=[]; rg=np.random.default_rng(12); C_=np.c_[rg.uniform(-312,285,170000),rg.uniform(-226,245,170000)]; Zc=np.array([rz(C_+o) for o in((0,0),(1.4,0),(-1.4,0),(0,1.4),(0,-1.4))]); grid_={}
DECK=[Point(52,-136).buffer(7),Point(210,-89).buffer(7.5),YARD.buffer(1.5),FLAT_.buffer(1.5)]
for (x,y),z in zip(C_,Zc.T):
    q=Point(x,y)
    if np.isnan(z).any() or z[0]<Z0+2.8 or np.ptp(z)>6.5 or not ISL.contains(q): continue
    d=rim.distance(q); lim=bare(x,y)+1.3*math.sin(x*.21+y*.17)
    if d<lim or any(k.contains(q) for k in DECK): continue
    s=float(np.clip(.20+(d-lim)*.06,.20,.85)*rg.uniform(.85,1.2)); key=(int(x//4),int(y//4)); near=[u for a in(-1,0,1) for b in(-1,0,1) for u in grid_.get((key[0]+a,key[1]+b),())]
    if near and min(math.hypot(x-u[0],y-u[1]) for u in near)<1.05+s*2.5: continue
    grid_.setdefault(key,[]).append((x,y)); PL.append([round(float(x),1),round(float(y),1),'needleleaved' if rg.random()<(.42 if d<lim+4 else .24) else 'broadleaved',round(s,2),round(float(z.min())-.25,2)])
nr=len(PL); CC=np.c_[rg.uniform(-300,280,60000),rg.uniform(-215,235,60000)]
WALK=[LineString([(a,b) for a,b in l]) for l in PATHS]
for x,y in CC:
    q=Point(x,y)
    if not ISL.contains(q) or any(k.contains(q) for k in DECK): continue
    d=rim.distance(q)
    if d<24 or min(w_.distance(q) for w_ in WALK)<2.3: continue
    west=float(np.clip((40-x)/220,0,1)); s=float(rg.uniform(.62,1.02)); key=(int(x//5),int(y//5)); near=[u for a in(-1,0,1) for b in(-1,0,1) for u in grid_.get((key[0]+a,key[1]+b),())]
    if near and min(math.hypot(x-u[0],y-u[1]) for u in near)<2.5+s*1.5: continue
    grid_.setdefault(key,[]).append((x,y)); PL.append([round(float(x),1),round(float(y),1),'needleleaved' if rg.random()<.14+.34*west else 'broadleaved',round(s,2)])
ne=0; edge_=FLAT_.buffer(.5).intersection(ISL)
for x,y in np.c_[rg.uniform(-312,40,26000),rg.uniform(-90,180,26000)]:   # bushes along the foot of the wood
    q=Point(x,y); d=FLAT_.exterior.distance(q)
    if not ISL.contains(q) or FLAT_.contains(q) and d>1.2 or d>6.5 or rim.distance(q)<12 or x>-20 and y>40 or LineString(OUT[:20]).distance(q)<16: continue
    s=float(rg.uniform(.22,.40)); key=(int(x//4),int(y//4)); near=[u for a in(-1,0,1) for b in(-1,0,1) for u in grid_.get((key[0]+a,key[1]+b),())]
    if near and min(math.hypot(x-u[0],y-u[1]) for u in near)<1.5: continue
    grid_.setdefault(key,[]).append((x,y)); PL.append([round(float(x),1),round(float(y),1),'broadleaved',round(s,2)]); ne+=1
print('bushes at the foot',ne)
CAM=rz(np.array([[-12.,-187.],[-16,-183],[52,-141],[14,-142],[20,-168]])); [print('sight',n,[round(float(v),1) for v in np.nan_to_num(rz(np.array([[a+(c_-a)*t/math.hypot(c_-a,d_-b),b+(d_-b)*t/math.hypot(c_-a,d_-b)] for t in range(0,40,3)])),nan=-10)]) for n,a,b,c_,d_ in(('p2a',-15,-184,80,-147),('tip',6,-186,80,-147),('p2b',52,-141,-10,-165),('cave',20,-150,-6,-122))]; print('trees on the rocks',nr,'in the wood',len(PL)-nr)
# ---- the region with the ground pins, and the place itself
REG=dict(name='오동도',datum=True,origin=dict(lat=LAT,lon=LON),skip=['way/375057120','way/1380218127'],zones=[[[-3.,-3.],[3.,-3.],[3.,3.],[-3.,3.]]],style='sa',soil=False,face=0,pins=PINS); dump(REG,'regions/odongdo.json')
LAND=ISL; TL=[box(a,b,a+75.,b+75.) for a in np.arange(-525,525,75.) for b in np.arange(-525,525,75.)]; ROCKS=unary_union([p.buffer(-.5) for p in ROCK]).intersection(rim.buffer(24.)); SEA_=[]
for q in TL:
    k=q.difference(LAND).union(q.intersection(ROCKS))
    for g in getattr(k,'geoms',[k]):
        if g.geom_type=='Polygon' and g.area>6:
            if g.interiors: g=Polygon(g.exterior) if all(Polygon(h).area<30 for h in g.interiors) else g
            SEA_.append([[round(float(a),1),round(float(b),1)] for a,b in g.simplify(.6).exterior.coords])
print('sea tiles',len(SEA_),sum(len(q) for q in SEA_))
site=dict(main='odongdo-light',dist=250,coast=SEA_,hill=True,infill=False,towers=False,low=True,pine=.34,evergreen=.78,turf=True,pinetone=.72,forest=False,trees=15000,lay=[[[[-60,455],[260,455],[260,960],[-60,960]],0,60]],openwater=[[[-60,455],[260,455],[260,960],[-60,960]]],plant=PL,clear=[[126,-58,29],[-60,-10,60],[-128,-44,26]],view=[-250,-300,70,40,-55,10],skip=['way/568320096','way/568320097'])
dump(site,f'sites/{sid}.json'); print('ok')
