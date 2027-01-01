import sys,os,json,math; S_=os.environ['S']; sys.path.insert(0,os.path.expanduser('~/.cache/msa-diorama/lane-jeju')); from lib import *; sys.path.insert(0,os.getcwd()); sys.path.insert(1,S_)
import numpy as np, land, exdat as X; from shapely.geometry import Polygon,LineString,Point,box; from shapely.ops import unary_union; from scipy.ndimage import minimum_filter,gaussian_filter
sid='tour-2037308'; LAT,LON=34.749241,127.749034; R0=land.Relief(LAT,LON,500,hill=True); Z0=-round(float(R0.z0),2); print('sea',Z0); PD,IZ=5.,6.4; EST='윤곽은 지도와 항공 사진, 높이는 사진 비례로 어림한 추정'
big=lambda p:p if p.geom_type=='Polygon' else max(p.geoms,key=lambda g:g.area)
rel=lambda P,c:[[round(float(a[0]-c[0]),2),round(float(a[1]-c[1]),2),*[round(float(v),2) for v in a[2:]]] for a in P]
def it(id_,x,y,make,z,r,args=None,turn=-90,name='',note=EST,**k): put(sid,x,y,dict(id=id_,name=name,make=make,z=round(z+Z0,2),r=r,keep=1,clear=False,turn=turn,note=note,**({'args':args} if args else {}),**k))
band=lambda line,w:[list(q) for q in np.round(np.array(big(LineString(line).buffer(w,cap_style=2,join_style=1)).exterior.coords)[:-1],1).tolist()]
off=lambda l,d:list(LineString(l).parallel_offset(abs(d),'left' if d>0 else 'right',join_style=1).coords) if d else l
ell=lambda c,r,n=28,r2=None:[[round(c[0]+r*math.cos(2*math.pi*i/n),1),round(c[1]+(r2 or r)*math.sin(2*math.pi*i/n),1)] for i in range(n)]
# ---- where the land ends (read off the map and the aerial picture by eye)
COVE=[(-10,29.6),(-1,38),(2,46),(3.5,58),(8,74),(16,90),(22,101),(26,112),(27,132)]
NORTH=[(27,132),(26.8,138),(33.4,146),(48.8,149.4),(62,158),(70.8,175.8),(81.8,197.8),(97,222),(112.6,244),(126,257),(150,270),(165,278)]; PORT=[(165,278),(217,343),(464,588),(520,640)]
LAWNSIDE=[(-18.4,-46),(-20.5,-34),(-19,-28),(-10,-22),(-4.5,-12),(-4.5,-2),(-8,8),(-11.5,18),(-10,29.6)]
BASIN=[(-50,-181),(-62,-160),(-62.4,-150.8),(-62.4,-130),(-58.4,-114),(-48.8,-100.4),(-36,-95.6),(-20,-92.4),(-16.8,-86.8),(-13.6,-74),(-18.4,-50),(-18.4,-46)]
SOUTH=[(197,-510),(156.7,-476.7),(176.7,-446.7),(329,-405),(303,-315),(240,-336.7),(220,-346.7),(203,-348),(180,-338),(160,-331.7),(146.7,-333),(126.7,-343),(103,-341.7),(96.7,-330),(76.7,-301.7),(59,-292),(27,-290),(21,-286),(13,-249),(3,-229),(-11,-208),(-28,-199),(-50,-181)]
SHORE=SOUTH+BASIN[1:]+LAWNSIDE[1:]+COVE[1:]+NORTH[1:]+PORT[1:]; MAIN=Polygon(SHORE+[(-700,640),(-700,-700),(300,-700),(300,-600)]).buffer(0)
ISLE=[(81.5,-9),(99,8),(113,32),(118,58),(125,89),(128,95),(134,97),(146,85),(148,80),(138,58),(144,42),(167,8),(160,-6),(166,-18),(158,-35),(170,-60),(164,-74),(170,-90),(156,-107),(140,-111),(147,-119),(128,-133),(120,-149),(121,-162),(216,-241),(232,-255),(217,-262),(196,-256),(93,-172),(78,-142),(76.6,-116),(79.7,-64),(76,-30)]; IS=Polygon(ISLE).buffer(0); LAND=unary_union([MAIN,IS])
DRAPE=Polygon([(-44,-46),(-44,-59.6),(-50.4,-72.4),(-69.6,-80.4),(-82.4,-94.8),(-86.4,-117),(-84.8,-139.6),(-78.4,-160.4),(-68,-176.4),(-50.4,-194),(-36,-205),(-26,-199.5)]+BASIN).buffer(0)
EXPO=Polygon([(-20,-500),(-43,-450),(-188,-250),(-293,-105),(-336,-37),(-347,-11),(-360,38),(-366,89),(-368,178),(-360,223),(-337,291),(-311,329),(-270,372),(-221,415),(-150,520),(520,520),(520,-520)]).buffer(0)
# ---- the ground: level inside the grounds, the surface model beyond the trunk road
ax=np.linspace(-500,500,int(1000/12.)+1); E_,N_=np.meshgrid(ax,ax,indexing='ij'); g=np.arange(-620,621,10.); raw=R0.raw(*np.meshgrid(g,g,indexing='ij')); low=gaussian_filter(minimum_filter(raw,5),1.6)
def hill(x,y): i,j=int(round((x+620)/10)),int(round((y+620)/10)); return float(low[i,j])
lev=np.zeros_like(E_)
for i,x in enumerate(ax):
    for j,y in enumerate(ax):
        p=Point(x,y)
        if IS.contains(p): lev[i,j]=IZ
        elif MAIN.contains(p): d=EXPO.distance(p); lev[i,j]=PD+max(0,hill(x,y)-PD)*min(1,d/45)
WET=box(-900,-900,900,900).difference(LAND); tri_=lambda i,j:[((i,j),(i+1,j),(i+1,j+1)),((i,j),(i+1,j+1),(i,j+1))]
import shapely; from shapely import prepared; pw,pd=prepared.prep(WET),prepared.prep(DRAPE.buffer(-.8)); down=np.zeros(lev.shape,bool)
for i in range(len(ax)-1):
    for j in range(len(ax)-1):
        for t in tri_(i,j):
            q=Polygon([(ax[a],ax[b]) for a,b in t])
            if pw.intersects(q) or pd.intersects(q):
                for a,b in t: down[a,b]=True
H=np.where(down,0,lev); CUT=[]
for i in range(len(ax)-1):
    for j in range(len(ax)-1):
        for t in tri_(i,j):
            if any(down[a,b] for a,b in t): CUT.append(Polygon([(ax[a],ax[b]) for a,b in t]))
CUT=unary_union(CUT).intersection(LAND).buffer(.6).intersection(LAND); PINS=[[round(float(ax[i]),1),round(float(ax[j]),1),round(float(H[i,j])+Z0,2)] for i in range(len(ax)) for j in range(len(ax))]; print('covered',round(CUT.area),'of',round(LAND.intersection(box(-500,-500,500,500)).area))
# ---- paving
ML=[(-219,-178),(-227,-150),(-216,-129),(-148,-40),(30,191),(88,271),(112,326),(150,385),(250,500)]; XR=[[(30,191),(-80,273),(-189,354)],[(-148,-40),(-258,38),(-368,117)]]; SR=[(119,-477),(77,-445),(18,-428),(1,-419),(-124,-291),(-219,-178)]; NR=[(-240,428),(-205,420),(-151,384),(-96,369),(112,326)]; HR=[(119,-477),(140,-452),(176,-428),(208,-412),(212,-392),(206,-372)]
ROADS=[(ML,4.6),(XR[0],5.),(XR[1],5.5),(SR,4.4),(NR,6.),(HR,3.6)]
TENTS=[[(80.7,236.3),(62,211)],[(58.7,207.7),(40,183.5)],[(37.8,180),(19,156)],[(17,151.6),(-3,128.5)],[(-5,125),(-25,101)],[(-73.8,27),(-92.5,2.9)],[(-97,-.4),(-114.5,-23.5)],[(-139.8,-55.4),(-157.4,-78.5)],[(-160.7,-83),(-178.3,-107)],[(-181.6,-110.4),(-200.3,-134.6)]]
Q1,Q2,Q3,Q4=(-81.7,79.),(54.3,267.5),(24.6,246.),(106.,353.); LAY=[]; L_=lambda q,m:LAY.append((Polygon(q).buffer(0),m))
L_([(-900,-900),(900,-900),(900,900),(-900,900)],'ashpaver')
DU=np.array([.6104,.7921]); DV=np.array([-DU[1],DU[0]]); rot=lambda u,v:tuple(DU*u+DV*v)   # along the street, across it
GROUND=[[(-119,-36),(-78,17),(-64,22),(-58,-32),(-64,-46),(-109,-54),(-118,-47)],[(-177,358),(-167,372),(-158,374),(-127,361),(-75,350),(-69,334),(-95,299),(-108,301),(-175,346)],[(-60,327),(-55,323),(-43,340),(-37,342),(54,324),(51,305),(43,291),(14,273),(-1,254),(2,223),(-80,280),(-81,290)],[(144,-358),(148,-352),(174,-340),(198,-350),(165,-358)],[(-52,-258),(-38,-251),(-28,-255),(-23,-265),(-28,-278)],[(-166,-98),(-145,-71),(-137,-76),(-157,-104)],[(-39,-12),(-36,11),(-21,17),(-14,-9),(-35,-15)],[(8,134),(-2,126),(-16,100),(-20,88),(-6,80),(4,96),(14,118)],[(38,152),(52,159),(66,184),(66,194),(58,190),(36,163)],[(-281,-116),(-266,-71),(-277,-36),(-262,-30),(-248,-62),(-258,-80),(-249,-100)],[(-196,-118),(-150,-60),(-136,-64),(-132,-84),(-160,-118),(-186,-146)],[(-44,104),(-28,122),(-36,126),(-52,110)]]
for q in GROUND: L_(q,None)
for a,b in((Q1,(25,'darkpaver')),(Q1,(21,'ashstone')),(Q1,(15,'darkpaver')),(Q1,(12,'ashstone')),(Q1,(7,'darkpaver')),(Q1,(4.5,'ashstone')),(Q2,(18,'darkpaver')),(Q2,(13,'pavewash')),(Q2,(5,'deckwood')),(Q3,(16,'ashstone')),(Q3,(11,'pavewash')),(Q3,(4.6,'deckwood')),(Q4,(20,'ashstone')),(Q4,(13,'redpaver')),(Q4,(9,'ashstone')),(Q4,(4,'redpaver'))): L_(ell(a,b[0]),b[1])
for q in TENTS: L_(band([q[0],q[1]],5.6),'ashstone')
for k in range(7): L_([(30+k*14,282-k*5),(37+k*14,279-k*5),(24+k*14,232-k*3),(17+k*14,235-k*3)],'darkpaver') if k<1 else None
L_([(-70,408),(60,402),(44,360),(-58,378)],'redpaver')
for k in range(8): L_([(-60+k*13,404-k*.5),(-55+k*13,404-k*.5),(-46+k*12,366-k*1.5),(-51+k*12,367-k*1.5)],'ashstone')
L_([(28,150),(33.4,146.8),(48.8,150.4),(61.5,159),(55,162),(44,156),(33,153)],'deckwood'); L_([(69,181),(81,198),(84,205),(76,205),(66,190)],'deckwood'); L_([(20,126),(26.5,128),(27,137),(21,140)],'deckwood')
L_(band([(27,132),(25.6,112),(21.6,101),(15.6,90),(7.6,74)],3.),'ashstone')
for q,w in ROADS: L_(band(q,w+2.6),'ashstone')
for q,w in ROADS: L_(band(q,w),'tarmac')
for q,w in ROADS[:3]: [L_(band(off(q,s),.08),'yellow') for s in(-.14,.14)]
for c,a in(((22,181),37.5),((36.5,199.5),37.5),((24,196.5),127.5),((-155,-49.5),37.5),((-140.5,-30.5),37.5),((-156,-34),127.5)):
    d=np.array([math.cos(math.radians(a+15)),math.sin(math.radians(a+15))]); n=np.array([-d[1],d[0]])
    for k in range(-5,6): p=np.array(c)+n*k*.9; L_([p-d*1.6-n*.22,p+d*1.6-n*.22,p+d*1.6+n*.22,p-d*1.6+n*.22],'cleanwhite')
for k in range(6): a=np.array([178.+k*5,-372+k*1.2]); L_([a,a+[2.6,.6],a+[9,-43],a+[6.4,-43.6]],'deckwood')
for k in range(15): a=np.array([176.7,-446.7])+(np.array([329,-405])-[176.7,-446.7])*(k+.5)/15; n=np.array([-.264,.9645]); d=np.array([.9645,.264]); L_([a,a+d*.9,a+d*.9+n*24,a+n*24],'darkpaver')
L_([(118,-347),(146,-339),(156,-337),(150,-347),(128,-352)],'paleaqua' if True else ''); L_(band([(103,-345),(126,-347),(147,-337),(160,-336),(181,-342),(204,-352)],2.2),'deckwood')
STACK=[]; rest=box(-500,-500,500,500).intersection(MAIN).difference(DRAPE)
for q,m in LAY[::-1]:
    k=q.intersection(rest); rest=rest.difference(q)
    if m is None: k=k.intersection(CUT); m='lawn'
    if k.area>.05: STACK.append((k,m))
skipzone=unary_union([Polygon([(-700,640),(-700,-700),(-20,-700)]),]) ; TILE={}
for k,m in STACK:
    if m=='ashpaver': k=k.intersection(EXPO.buffer(4).difference(Polygon([(60,300),(135,300),(250,420),(520,700),(60,700)])).union(CUT))
    for x in range(-5,5):
        for y in range(-5,5):
            c=(x*100+50.,y*100+50.); q=k.intersection(box(c[0]-50,c[1]-50,c[0]+50,c[1]+50))
            for p in getattr(q,'geoms',[q]):
                if p.geom_type=='Polygon' and p.area>.05:
                    for w in ([p] if not p.interiors else [z for s in np.linspace(c[0]-50,c[0]+50,5)[:-1] for z in getattr(p.intersection(box(s,c[1]-50,s+25,c[1]+50)),'geoms',[p.intersection(box(s,c[1]-50,s+25,c[1]+50))])]):
                        if w.geom_type!='Polygon' or w.area<.05: continue
                        TILE.setdefault((x,y),[]).append([rel(list(w.simplify(.06).exterior.coords)[:-1],c),m,[rel(list(h.coords)[:-1],c) for h in w.interiors if Polygon(h).area>.05]])
for (x,y),L in sorted(TILE.items()): it(f'expo-floor-{x+5}{y+5}',x*100+50,y*100+50,'expofloor',PD+.05,72,dict(layers=L,**(dict(at=[x*100+50,y*100+50]) if any(l[1]=='ashpaver' for l in L) else {})),note='바닥 무늬는 항공 사진을 눈으로 읽은 것')
IL=[(IS,'ashstone')]; i_=lambda q,m:IL.append((Polygon(q).buffer(0) if not hasattr(q,'area') else q,m))
i_(IS.difference(IS.buffer(-2.6)),'deckwood'); i_(band([(84,-20),(92,-60),(90,-110),(95,-150),(120,-186),(205,-252)],2.6),'deckwood'); i_(band([(104,14),(118,42),(127,80)],2.2),'deckwood'); i_(band([(99,-4),(100,-60),(99,-100),(104,-140)],.5),'darkpaver'); i_(band([(96,-30),(106,-20),(120,0),(128,30)],1.6),'ashpaver'); i_(band([(108,-112),(122,-128),(112,-146)],1.8),'redpaver')
rest=IS; n=0; TI={}
for q,m in IL[::-1]:
    k=q.intersection(rest); rest=rest.difference(q)
    for a,bx in enumerate((box(0,-60,300,200),box(0,-165,300,-60),box(0,-400,300,-165))):
        c=((120,15),(120,-110),(165,-215))[a]; z=k.intersection(bx)
        for p in getattr(z,'geoms',[z]):
            if p.geom_type=='Polygon' and p.area>.05: TI.setdefault((a,c),[]).append([rel(list(p.simplify(.06).exterior.coords)[:-1],c),m,[rel(list(h.coords)[:-1],c) for h in p.interiors if Polygon(h).area>.05]])
for (a,c),L in TI.items(): it(f'expo-isle-floor-{a+1}',*c,'expofloor',IZ+.05,75,dict(layers=L,**(dict(at=[x*100+50,y*100+50]) if any(l[1]=='ashpaver' for l in L) else {})),note='바닥 무늬는 항공 사진을 눈으로 읽은 것')
# ---- edges
def quay(id_,line,z,rail=1,top='concrete',w=2.2,**k):
    """the sea lies to the right of the line"""
    L=LineString(line); inn=list(L.parallel_offset(w,'left',join_style=2).coords); inn=inn[::-1] if math.dist(inn[0],line[0])<math.dist(inn[-1],line[0]) else inn; ring=list(line)+inn; wet=[1]*(len(line)-1)+[0]*(len(ring)-len(line)+1); P=np.array(ring); ar=.5*np.sum(P[:,0]*np.roll(P[:,1],-1)-P[:,1]*np.roll(P[:,0],-1))
    if ar<0: n=len(ring); ring=ring[::-1]; wet=[1 if n-len(line)<=i<n-1 else 0 for i in range(n)]
    c=line[len(line)//2]; it(id_,*c,'harbourquay',0,max(math.dist(c,q) for q in line)+6,dict(rings=[[rel(ring,c),round(z+.08,2),wet]],top=top,rail=rail),note='윤곽은 지도와 항공 사진',**k)
def rocks(id_,line,top,**k): c=line[len(line)//2]; r=max(math.dist(c,q) for q in line)+8; it(id_,*c,'rockshore',0,r,dict(line=rel(line,c),top=top,**k),note='사진에 보이는 돌 호안, 크기와 단면은 추정')
S1=SOUTH[::-1]   # from the basin to the hotel, the sea on the left: turned round below
quay('expo-quay-hotel',SOUTH[1:6],PD,1); quay('expo-quay-south',SOUTH[5:16],PD,1); quay('expo-quay-basin',SOUTH[15:23],PD,1); quay('expo-quay-port',PORT[:3],PD,0)
rocks('expo-shore-north',NORTH[1:9],PD,out=3.6,seed=4); rocks('expo-shore-north-2',NORTH[8:],PD,out=3.2,seed=5); rocks('expo-shore-lawn',LAWNSIDE,PD,out=4.,seed=6,size=.8); rocks('expo-shore-cove',COVE+[(26.8,138)],PD,out=4.6,seed=7,size=.7)
rocks('expo-isle-rocks-n',ISLE[:11][::-1],IZ,out=5.6,seed=8,wall=.9); rocks('expo-isle-rocks-w',[(76,-30),(79.7,-64),(76.6,-116),(78,-142)],IZ,out=5.6,seed=9,wall=.9)
quay('expo-isle-quay-e',ISLE[10:24][::-1],IZ,0); quay('expo-isle-quay-s',ISLE[23:30][::-1],IZ,1,'deckwood')
# ---- the western shore of the basin
DC=(-50.,-120.); OUTER=[(-44,-46),(-44,-59.6),(-50.4,-72.4),(-69.6,-80.4),(-82.4,-94.8),(-86.4,-117),(-84.8,-139.6),(-78.4,-160.4),(-68,-176.4),(-50.4,-194),(-36,-205)]; INNER=[(-33.6,-46),(-33.6,-59.6),(-37.6,-74),(-50.4,-82),(-69.6,-88.4),(-77.6,-98),(-80,-117),(-78.4,-139.6),(-72.8,-155.6),(-61.6,-173),(-44,-190.8),(-30,-202)]
PATH=[(-28,-46),(-26.5,-60),(-25.6,-74),(-31,-83.6),(-50.4,-86.8),(-61.6,-91.6),(-68,-101),(-71,-114),(-71,-139.6),(-68,-152)]; EDGE=[(-18.4,-46),(-18.4,-50),(-13.6,-74),(-16.8,-86.8),(-20,-92.4),(-36,-95.6),(-48.8,-100.4),(-58.4,-114),(-62.4,-130),(-62.4,-150.8),(-62,-160),(-50,-181),(-28,-199)]
SP=[(*q,PD) for q in OUTER]+[(*q,PD-.1) for q in INNER]+[(-28,-46,4.6),(-26.5,-60,4.4),(-25.6,-74,4.1),(-31,-83.6,3.7),(-50.4,-86.8,3.5),(-61.6,-91.6,3.4),(-68,-101,3.4),(-71,-114,3.4),(-71,-139.6,3.3),(-68,-152,3.2),(-66,-161,3.2)]+[(-18.4,-46,1.1),(-18.4,-50,.9)]+[(*q,.85) for q in EDGE[2:10]]+[(-62,-160,1.2),(-50,-181,1.),(-28,-199,1.2)]
it('expo-basin-shore',*DC,'expodrape',0,95,dict(spots=rel(SP,DC),layers=[[rel(OUTER+INNER[::-1],DC),'deckwood',0],[rel(INNER[:3]+INNER[3:9]+[(-68,-152)]+PATH[::-1][1:],DC),'pavewash',0],[rel(PATH+EDGE[:11][::-1],DC),'shingle',0],[rel(INNER[8:]+[(-28,-199),(-50,-181),(-62,-160),(-66,-161),(-68,-152)],DC),'greygravel',0]],walls=[[rel(INNER,DC),.55,.3,'wallpale'],[rel(OUTER,DC),.5,.3,'wallpale'],[rel(PATH,DC),.22,.5,'concrete']],stools=[[rel(off(INNER[3:9],d)[1:-1],DC),c] for d,c in((1.6,'yellow'),(2.9,'yellow'),(4.2,'yellow'))]),name='바닷가 산책로',note=EST)
WL=off(EDGE[1:10],-1.1); c=WL[len(WL)//2]; it('expo-waterwalk',*c,'waterwalk',0,62,dict(line=rel(WL,c),marks=rel([(-44,-103),(-30,-99),(-54,-118),(-12,-80)],c),rings=rel([(-33,-96.5),(-60,-134)],c)),name='물가 산책로',note=EST)
# ---- bridges, stage and the big ring
it('expo-bridge-n',32.,13.3,'pilebridge',0,62,dict(a=[-46.4,31.4],b=[46.5,-31.4],w=17.,za=PD+.06,zb=IZ+.06),name='여니교',note=EST,skip=['way/529495006'])
it('expo-bridge-s',219.,-304.,'lowarch',0,52,dict(a=[3.,-43.5],b=[-2.,45.],w=17.,za=PD+.06,zb=IZ+.06),name='수니교',note=EST,skip=['way/532526355'])
CF=[(216,-241),(219,-228),(220.5,-215),(220,-202),(217,-195),(210,-187),(199,-182),(160,-177),(118,-172.5)]; c=(200.,-195.); it('expo-footbridge',*c,'climb',0,95,dict(paths=[[[*q,IZ+.05] for q in rel(CF,c)]],w=3.8,rail='satinsteel',mat='deckwood',legs=8.),name='바다 산책교',note=EST,skip=['way/568320099'])
it('expo-roundpier',192.,-47.,'roundpier',0,36,dict(r=10.,z=2.8,link=[-9.,4.5,-31.,17.5]),note=EST)
it('big-o',28.,-121.,'expobigo',0,36,turn=-155,name='빅오',note='높이 47 m 와 지름 35 m 는 안내 자료, 뼈대는 사진 비례')
it('expo-fountain',0.,-120.,'expofountain',0,75,dict(lines=[rel(q,(0.,-120.)) for q in([(15,-68),(20,-82),(17,-98),(8,-110),(4,-124),(6,-138),(14,-150),(26,-160),(38,-168),(42,-177)],[(-12,-103),(-13,-118),(-11,-134),(-4,-148),(6,-160),(20,-172),(34,-182)])]),note='물에 잠긴 분수대의 자리는 항공 사진')
it('expo-stage',-34.,-147.,'expostagedeck',0,28,dict(a=24.,b=16.),turn=-90-73,name='해상 무대',note=EST)
it('expo-gangway',-60.,-157.5,'expogangway',0,12,dict(l=17.5,w=8.,z0=1.6,z1=3.25),turn=-90+113,note=EST,skip=['way/1368050227']); it('expo-gangway-2',-21.,-182.,'expogangway',0,18,dict(l=34.,w=6.,z0=5.0,z1=1.8),turn=-90+2,note=EST,skip=['way/1368050228'])
c=(-80.,-120.); it('expo-canopy',*c,'expocanopy',PD,165,dict(ring=rel(X.RIB,c),fold=rel(X.FOLD,c),high=[[n-c[1],h] for n,h in((0,.5),(-30,3.6),(-60,5.8),(-150,6.0),(-190,4.6),(-226,1.1),(-281,.5))],panels=[[p[0]-c[0],p[1]-c[1],*p[2:]] for p in X.PV]),name='엑스포디지털갤러리 앞 물결 지붕' if False else '물결 지붕',note=EST,skip=['way/533798867','way/1349721930','way/1349721931'])
# ---- the halls
it('expo-theme',140.,-40.,'expowave',0,85,dict(plaza=IZ),name='주제관',note='평면은 지도, 높이와 물결 벽은 사진 비례',skip=['way/1347914889'])
it('sky-tower',94.5,384.5,'exposilos',PD,42,turn=-125.8,name='스카이타워',note='높이 67 m 는 안내 자료, 모양은 사진')
c=(-180.,180.); sh=lambda q:rel(q,c)
it('expo-hall',*c,'expohall',PD,235,dict(blocks=[[sh(r),h] for r,h in X.BLOCKS],bands=[[[sh(a),sh(b)],z,n] for (a,b),z,n in X.BANDS],domes=[[d[0]-c[0],d[1]-c[1],*d[2:]] for d in X.DOMES],shells=[sh(q) for q in X.SHELLS],street=[*sh(X.STREET[:2]),*X.STREET[2:]],podiums=[[sh(r),h] for r,h in X.PODIUMS],glaze=[7],open_=[8]),name='국제관',note=EST,skip=['relation/18491920'])
c=(-55.,-325.); sh=lambda q:rel(q,c); it('expo-aqua',*c,'expoaqua',PD,85,dict(blocks=[[sh(r),h,d,[[p[0]-c[0],p[1]-c[1],*p[2:]] for p in pv]] for r,h,d,pv in X.AQ],slots=X.AQS),name='아쿠아플라넷 여수',note=EST,skip=['way/1368040661','way/1368040662','way/1368040663'])
c=(-220.,-45.); it('expo-korea',*c,'expowhorl',PD,62,dict(ring=rel(X.KR,c),curl=[[q[0]-c[0],q[1]-c[1],*q[2:]] for q in X.CURL]),name='한국관',note=EST,skip=['way/1368102898','way/1368102897'])
c=(255.,-375.); it('expo-hotel-base',*c,'exposailbase',PD,62,dict(ring=rel(X.HOTEL,c),h=14.),note=EST,skip=['way/910689233']); it('expo-hotel',279.,-361.,'exposail',PD,44,turn=135,name='소노캄 여수',note='26층이라는 안내와 사진 두 장의 비례로 높이를 어림했다')
it('expo-station',-35.,428.,'expostation',PD,76,name='여수엑스포역',note=EST,skip=['way/541900373'])
it('expo-platforms',0.,540.,'expoplatforms',PD,120,dict(roofs=[[[-35,-80],[-10,90],9.],[[-14,-82],[14,90],9.],[[26,-80],[48,60],16.]]),note=EST,skip=['way/541900372'],beyond=300)
# ---- tents
for k,(a,b) in enumerate(TENTS): c=((a[0]+b[0])/2,(a[1]+b[1])/2); it(f'expo-tents-{k+1}',*c,'expotents',PD+.05,19,dict(path=rel([a,b],c),w=7.,bay=6.2,h=4.6),note='자리는 항공 사진, 높이는 사진 비례')
def small(id_,c,at): it(id_,*c,'gardentents',PD+.05,26,dict(at=[[round(x-c[0],1),round(y-c[1],1),0,a] for x,y,a in at],w=5.2,h=4.6,low=2.8),note='자리는 항공 사진, 모양은 사진')
ln=lambda a,b,n,t:[(a[0]+(b[0]-a[0])*i/(n-1),a[1]+(b[1]-a[1])*i/(n-1),t) for i in range(n)]
small('expo-stalls-1',(67.,253.),ln((52,234),(83,272.6),10,51)); small('expo-stalls-2',(-118.,4.),ln((-130,-10),(-105.7,18),8,49)); small('expo-stalls-3',(-15.,150.),[(-24+i*4.6*.72+j*4.*.7,140+i*4.6*.72-j*4.*.0+j*3.2,45) for i in range(5) for j in range(-1,2)]); small('expo-stalls-4',(3.,183.),[(0,182,20),(4.5,188,20),(8,181,20),(3,176,20),(6,194,20)]); small('expo-stalls-5',(-140.,-12.),[(-142,-10,45),(-136,-9,45),(-139,-16,45),(-144,-4,45)])
small('expo-stalls-6',(70.,-318.),[(58+i*6,-306-j*6-i*1.5,20) for i in range(5) for j in range(4)]); small('expo-stalls-7',(112.,358.),ln((110,343),(128,360),5,43)); small('expo-stalls-8',(0.,372.),[(-10+i*5.4,376-i*1.5-j*5.4,15) for i in range(5) for j in range(2)]); small('expo-stalls-9',(-117.,-118.),[(-117,-90-i*6.,0) for i in range(9)]); small('expo-stalls-10',(168.,-218.),ln((141,-196),(206,-250),14,-40)[2:12]); small('expo-stalls-11',(36.,226.),[(28,226,40),(31,221,40),(35,217,40),(27,232,40),(39,221,40)]); small('expo-stalls-12',(53.,281.),[(43,277,20),(49,283,10),(56,284,0),(62,280,-20)])
it('expo-sail-1',37.,233.,'expobigsail',PD,14,dict(pts=[[-7,-6,4.5],[6,-7,8.5],[8,6,4.5],[-5,7,8.5]]),note=EST); it('expo-sail-2',-33.,137.,'expobigsail',PD,13,dict(pts=[[-5,-6,8.],[6,-5,4.2],[5,7,8.],[-6,5,4.2]]),note=EST); it('expo-sail-3',-60.,343.,'expobigsail',PD,18,dict(pts=[[-11,2,4.],[1,-13,11.],[11,-1,4.],[-1,13,11.]]),note=EST)
it('expo-ring-tents',*Q1,'expotentarc',PD,38,dict(c=[0,0],r0=26,r1=35,a0=62,a1=228,n=17,h=5.),name='원형 광장',note=EST); it('expo-shell-tents',36.,262.,'expotentarc',PD,46,dict(c=[10,-14],r0=40,r1=46,a0=98,a1=196,n=12,h=6.),note=EST); it('expo-tower-tents',*Q4,'expotentarc',PD,20,dict(c=[0,0],r0=12,r1=16,a0=130,a1=222,n=6,h=3.6),note=EST)
STAR=[(148+(19 if i%2==0 else 12.5)*math.cos(math.radians(10+i*18)),-398+(25 if i%2==0 else 17)*math.sin(math.radians(10+i*18))) for i in range(20)]; c=(148.,-398.); it('expo-star-tent',*c,'expopeaks',PD,28,dict(ring=rel(STAR,c),peaks=[[1,11,12,11],[3,-2,10.5,10],[-2,-13,9.5,9]],low=3.4),note=EST,skip=['way/1368040684','way/1368040685'])
RG_=ROADS=[]
LAMPS=[]
def street_lamps(id_,q,w,step=26.):
    for s in(-1,1):
        L=LineString(off(q,s*(w+1.1))); P=[]
        for t_ in np.arange(8,L.length,step):
            a=np.array(L.interpolate(t_).coords[0]); b=np.array(L.interpolate(t_+1).coords[0])
            if LAND.contains(Point(a)) and EXPO.buffer(4).contains(Point(a)): P.append((a[0],a[1],math.degrees(math.atan2(b[1]-a[1],b[0]-a[0]))+90*s))
        for k in range(0,len(P),8):
            z=P[k:k+8]; c=(float(np.mean([p[0] for p in z])),float(np.mean([p[1] for p in z])))
            it(f'{id_}-{"a" if s<0 else "b"}{k//8+1}',*c,'expolamps',PD+.05,max(math.dist(c,p[:2]) for p in z)+5,dict(at=[[round(p[0]-c[0],2),round(p[1]-c[1],2),round(p[2],1)] for p in z]),note='간격은 사진을 보고 정한 것')
street_lamps('expo-lamps-main',[(-219,-178),(-227,-150),(-216,-129),(-148,-40),(30,191),(88,271),(112,326)],4.6); street_lamps('expo-lamps-x',[(30,191),(-80,273),(-189,354)],5.); street_lamps('expo-lamps-y',[(-148,-40),(-258,38),(-368,117)],5.5)
WALK=[(70,186),(58,166),(36,152),(22,128),(14,98),(2,74)]; c=(36.,128.); LW=LineString(off(WALK,2.4)); it('expo-lamps-walk',*c,'expolamps',PD+.05,80,dict(at=[[*rel([LW.interpolate(t_).coords[0]],c)[0],20] for t_ in np.arange(4,LW.length,18)],benches=[[*rel([LW.interpolate(t_).coords[0]],c)[0],60] for t_ in np.arange(10,LW.length,12)],h=5.5),note='간격은 사진을 보고 정한 것')
# ---- float and small boats
it('expo-float',62.,-279.,'slabs',0,34,dict(floors=[[[[-32,4],[-32,-3],[8,-4],[8,2],[-14,3],[-18,7]],.55,'tubeblue','tubeblue'],[[[8,1],[8,-3],[26,-4],[26,0]],.5,'cleanwhite','cleanwhite']],down=.8),note='윤곽은 항공 사진')
it('expo-float-2',183.,-484.,'slabs',0,24,dict(floors=[[[[-16,-4],[6,-18],[9,-14],[-13,0]],.5,'postred','postred'],[[[-1,-6],[3,-9],[14,8],[10,11]],.5,'postred','postred']],down=.8),note='윤곽은 항공 사진')
it('expo-port-float',150.,256.,'slabs',0,24,dict(floors=[[[[-22,4],[-18,-6],[-9,-8],[-8,-4],[-15,-2],[-18,7]],.6,'concrete','tideconcrete']],down=1.4),note='윤곽은 항공 사진')
# ---- trees, the region with the ground pins, and the place itself
PL=[]; rg=np.random.default_rng(5); KEEP=unary_union([LineString(q).buffer(w+1.2) for q,w in ((ML,4.6),(XR[0],5.),(XR[1],5.5),(SR,4.4),(NR,6.),(HR,3.6))]+[LineString(list(q)).buffer(5.5) for q in TENTS]+[Polygon(r).buffer(3) for r,_ in X.BLOCKS]+[Polygon(X.RIB).buffer(1.5),DRAPE,Point(Q1).buffer(37),Point(Q2).buffer(19),Point(Q3).buffer(18),Point(Q4).buffer(18),Polygon(X.KR).buffer(3),*[Polygon(r).buffer(4) for r,*_ in X.AQ]])
def tree(x,y,leaf,s,gap=3.):
    q=Point(x,y)
    if KEEP.contains(q) or not LAND.buffer(-2.5).contains(q) or any(math.hypot(x-u[0],y-u[1])<gap for u in PL): return
    PL.append([round(float(x),1),round(float(y),1),leaf,round(float(s),2),round((IZ if IS.contains(q) else PD)+Z0-.05,2)])
for q,w in ((ML,4.6),(XR[0],5.),(XR[1],5.5),(NR,6.)):
    for s in(-1,1):
        L=LineString(off(q,s*(w+2.2)))
        for t in np.arange(4,L.length,8.5): tree(*L.interpolate(t).coords[0],'broadleaved',rg.uniform(.70,.84),5)
for q in GROUND:
    P=Polygon(q).buffer(-1.5); a,b,c_,d_=P.bounds
    for _ in range(int(P.area/22)):
        x,y=rg.uniform(a,c_),rg.uniform(b,d_)
        if P.contains(Point(x,y)) and not Polygon([(-78,-38),(-66,-46),(-58,-30),(-64,14),(-76,4),(-92,-22)]).contains(Point(x,y)) and not Polygon([(-36,11),(-39,-3),(-33,-11),(-16,-8),(-22,15)]).contains(Point(x,y)): tree(x,y,'needleleaved' if rg.random()<.22 else 'broadleaved',rg.uniform(.5,.9),3.8)
print('trees',len(PL)); print('floors',len(TILE))
REG=dict(name='엑스포해양공원',datum=True,origin=dict(lat=LAT,lon=LON),skip=['way/529495025','way/1349748735'],zones=[[[-3.,-3.],[3.,-3.],[3.,3.],[-3.,3.]]],style='sa',soil=False,face=0,pins=PINS); dump(REG,'regions/yeosuexpo.json')
SEA_=[]; ROCK=unary_union([LineString(q).buffer(5,cap_style=2) for q in(NORTH,LAWNSIDE,COVE)])
for a in np.arange(-525,525,75.):
    for b in np.arange(-525,525,75.):
        k=box(a,b,a+75.,b+75.).difference(LAND.buffer(-.4))
        for q in getattr(k,'geoms',[k]):
            if q.geom_type=='Polygon' and q.area>6: SEA_.append([[round(float(u),1),round(float(v),1)] for u,v in q.simplify(.5).exterior.coords])
site=dict(main='big-o',dist=250,coast=SEA_,hill=True,infill=False,towers=False,low=True,low_suburbs=True,pine=.25,evergreen=.3,turf=False,forest=True,plant=PL,clear=[[-150,150,260],[-60,-150,200],[130,-100,160],[200,-380,130],[60,380,120]],view=[100,322,76,-12,-20,2])
dump(site,f'sites/{sid}.json'); print('ok')
