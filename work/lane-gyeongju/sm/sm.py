"""region and site files of the market: python sm.py (run in scripts/diorama). Outlines read by eye from the aerial picture, in its pixels at four times its size"""
import sys,os,json,numpy as np; sys.path[:0]=['.']
import land; from shapely.geometry import Polygon,Point,LineString,box as rect; from shapely.ops import unary_union
SID='tour-132532'; LAT,LON,RA=35.8689226144,128.5807862176,450.; A_=np.array; r2=lambda q:[[round(float(v),2) for v in p] for p in q]
M=np.linalg.inv(A_([[6.994106838277605,1.089800412702536,1021.5184939931904],[0.38681949071932,-6.359943772818725,1070.4889508857839],[-0.0001721443048308693,0.000750526493886175,1.0]]))
def G(px,py):   # a point of the picture on the map; the east end is drawn out a little to meet the road
    v=M@[px,py,1.]; x,y=v[:2]/v[2]; return A_([36+(x-36)*1.1 if x>36 else x,y])
Z1=lambda X,Y:G(1280+X/2,340+Y/2); Z2=lambda X,Y:G(600+X/2,380+Y/2); Z3=lambda X,Y:G(X/2,860+Y/2)
ccw=lambda q:A_(q)[::-1] if sum(a[0]*b[1]-a[1]*b[0] for a,b in zip(q,np.roll(q,-1,0)))<0 else A_(q)
def loc(o,a): c,s=np.cos(np.radians(a)),np.sin(np.radians(a)); return lambda p:A_([c*(p[0]-o[0])+s*(p[1]-o[1]),-s*(p[0]-o[0])+c*(p[1]-o[1])])
def fr(o,a): c,s=np.cos(np.radians(a)),np.sin(np.radians(a)); return lambda x,y:A_([o[0]+c*x-s*y,o[1]+s*x+c*y])
d=json.load(open(f'../../public/dioramas/tours/{SID}.json')); OSM={b['osm']:ccw((A_(b['ring'],float).reshape(-1,2)*[1,-1])[:-1]) for b in d['buildings']}; O=lambda n:next(v for k,v in OSM.items() if k.endswith(str(n)))
# ---- level ground under the market, falling a little to the north
hz=land.Relief(LAT,LON,RA); PINS=[]; T_=lambda x,y:float(hz.at(float(x),float(y)))
core=Polygon([(-190,-66),(150,-66),(150,112),(-150,112),(-190,60)]); want=lambda x,y:0. if y<108 else -.030*(y-108)
GRID=np.linspace(-RA,RA,int(RA*2/12)+1)
for x in GRID:
    for y in GRID:
        t=Polygon([(-190,-66),(150,-66),(150,170),(-120,170),(-190,60)]).distance(Point(x,y)); w=max(0.,1-t/60.)
        if w>0: w=w*w*(3-2*w); z=T_(x,y); PINS.append([round(float(x),1),round(float(y),1),round(z*(1-w)+want(x,y)*w,2)])
hz.settle(pins=PINS); Hh=lambda x,y:float(hz.at(float(x),float(y)))
print('pins',len(PINS),'market ground',[round(Hh(x,y),2) for x,y in((0,0),(-110,-14),(80,0),(110,100),(0,150),(134,80),(-160,-40))])
works=[]
def W(id,name,make,p,turn=0.,z=0.,**k): works.append({a:b for a,b in dict(id=id,name=name,make=make,at=[round(float(v),2) for v in p],turn=round(float(turn)-90,1),clear=False,keep=.5,z=round(float(z),2),**k).items() if b is not None})
# ---- roofed streets
DNW,DNE,DSW,DSE=[A_(v) for v in((-57.2,90.8),(34.6,96.5),(-50.9,18.7),(37.9,26.3))]
def leg(a,b,cut0=0.,cut1=0.): a,b=A_(a,float),A_(b,float); u=(b-a)/np.linalg.norm(b-a); return a+u*cut0,b-u*cut1
def roofs(id,legs,**k):
    P=A_([p for l in legs for p in l[:2]]); c=np.round((P.min(0)+P.max(0))/2); ways=[]
    for a,b,w,bays,kw in legs: ways.append(dict(a=[*np.round(a-c,2).tolist(),round(Hh(*a),2)],b=[*np.round(b-c,2).tolist(),round(Hh(*b),2)],w=w,bays=bays,**kw))
    W(id,'','vaultways',c,0.,0.,r=float(np.ceil(np.ptp(P,axis=0).max()/2+8)),args=dict(ways=ways),**k)
R=5.
N=leg(DNW,DNE,R,R); S_=leg(DSW,DSE,R,R); E=leg(DNE,DSE,R,R); Wl=leg(DNW,DSW,R,R); NE=leg(DNE,(116.5,102.3),R); SE=leg(DSE,(113.,32.3),R); NW=leg((-117.5,86.3),DNW,0,R); SW=leg((-176.,9.4),DSW,0,R); WN=leg((-62.6,160.),DNW,0,R); EN=leg((29.4,160.),DNE,0,R); WS=leg(DSW,(-46.6,-27.),R); ES=leg(DSE,(40.6,-22.5),R); W1=leg((-117.2,80.),(-111.6,23.2))
AL=leg(Z1(355,640),Z1(1000,645)); AV=leg(Z1(341,292),Z1(341,1058))
roofs('sm-arc-n',[(*N,6.6,'v'*14,dict(seed=1,spans=[.3,.72],eave=[2.05,1.1]))]); roofs('sm-arc-e',[(*E,6.2,'v'*11,dict(seed=2,spans=[.5],eave=[1.25,1.1]))]); roofs('sm-arc-w',[(*Wl,9.0,'ssvssvsss',dict(seed=3,rise=2.5,spans=[.2,.62],eave=[1.1,2.95]))]); roofs('sm-arc-s',[(*S_,6.8,'sssvsssvssv',dict(seed=4,spans=[.25,.8],eave=[1.1,.8]))])
roofs('sm-arc-ne',[(*NE,6.8,'ssvssvssvss',dict(seed=5,spans=[.6]))]); roofs('sm-arc-se',[(*SE,6.8,'ssvsssvss',dict(seed=6,spans=[.5]))]); roofs('sm-arc-nw',[(*NW,5.2,'v'*9,dict(seed=7)),(*W1,6.6,'v'*9,dict(seed=8,h=7.6,rise=1.9,eave=[.5,.9]))]); roofs('sm-arc-sw',[(*SW,6.8,'sssssvsssvsssvss',dict(seed=9,spans=[.4,.85]))])
roofs('sm-arc-nn',[(*WN,10.,'v'*10,dict(seed=10,rise=2.7)),(*EN,7.,'v'*10,dict(seed=11))]); roofs('sm-arc-ss',[(*WS,9.6,'svvsss',dict(seed=12,rise=2.6)),(*ES,8.2,'ssvsss',dict(seed=13,rise=2.5))]); roofs('sm-alley',[(*AL,3.,'v'*12,dict(seed=14,h=5.6,rise=.9,eave=[.3,.3],boards=.2)),(*AV,2.8,'v'*12,dict(seed=15,h=5.6,rise=.9,eave=[.3,.3],boards=.2))])
dc=A_([-10.,58.]); W('sm-domes','','crossdome',dc,0.,0.,r=60.,args=dict(at=[[*np.round(p-dc,2).tolist(),0.,k,a,b] for p,k,a,b in((DSE,.92,3.4,3.4),(DSW,.95,3.4,4.6),(DNE,1.,3.35,3.3),(DNW,1.1,3.3,4.6))]))
# ---- the blocks
LOT=ccw([Z2(238,182),Z2(1332,186)-[1.4,0],Z2(1334,1000),Z2(242,1000)]); lc=LOT.mean(0); W('sm-lot','','netlot',lc,0.,0.,r=52.,args=dict(ring=r2(LOT-lc)))
NC=A_([-113.7,-14.2]); NA=4.84; nl=loc(NC,NA); n3=lambda X,Y:nl(Z3(X,Y)); cs=lambda x0,y0,x1,y1:(lambda a,b:[*np.round((a+b)/2,2).tolist(),round(abs(float(b[0]-a[0])),2),round(abs(float(b[1]-a[1])),2)])(n3(x0,y0),n3(x1,y1))
arc=[(135,345),(165,325),(210,316),(260,313),(320,316),(385,325),(440,345),(500,372),(545,400),(590,425),(640,442),(700,452)]
roof=dict(lawn=[r2(ccw([n3(*p) for p in[(135,244),(722,244),(722,452),*arc[::-1]]]))],walk=r2(ccw([n3(*p) for p in[(20,545),(20,455),(135,455),*arc,(820,452),(820,545)]])),hedges=[cs(140,535,315,580),cs(480,535,700,580)],round_=[[*np.round(n3(x,y),2).tolist(),r] for x,y,r in((255,460,2.2),(200,405,1.),(258,385,1.1),(305,408,1.))],beds=[r2(ccw([n3(x+a,y+b) for a,b in((-13,-32),(13,-32),(13,32),(-13,32))])) for x,y in((375,428),(430,428),(486,430))],pergolas=[cs(145,428,208,500),cs(515,418,583,500)],hall=[*cs(832,268,1184,468),4.2],units=[[*cs(80,592,318,716),9,5],[*cs(600,595,774,716),7,5],[*cs(52,252,122,344),2,3]],ducts=[[r2([n3(*p) for p in q]),.62] for q in([(835,570),(835,660),(800,715)],[(870,570),(870,690),(880,716)],[(905,570),(905,716),(950,716)],[(935,570),(935,660),(960,690),(990,716)],[(975,575),(1140,575)],[(985,610),(1140,612)],[(985,640),(1140,645)],[(1000,670),(1140,672)],[(770,300),(770,440),(820,440)],[(800,330),(800,400)],[(740,360),(740,440)])])
print('tower of the new block at',n3(330,750).round(1),n3(525,750).round(1)); W('sm-new','서문시장 2지구 종합상가','newblock',NC,NA,0.,r=64.,args=dict(roof=roof))
q1=ccw(O(705243) if any(k.endswith('705243') for k in OSM) else O('05243')); c1=A_([-86.,53.]); pr=lambda x0,y0,x1,y1:[G(x0,y1),G(x1,y1),G(x1,y0),G(x0,y0)]; L1=lambda q:r2([p-c1 for p in q]); ce=lambda x0,y0,x1,y1:(lambda a,b:[*np.round((a+b)/2-c1,2).tolist(),round(abs(float((b-a)[0])),2),round(abs(float((b-a)[1])),2)])(G(x0,y0),G(x1,y1))
rg=np.random.default_rng(4); un=[G(x,y)-c1 for x,y in((302,520),(330,512),(312,560),(345,545),(372,520),(395,545),(322,600),(350,620),(375,575),(300,650),(345,665),(372,640),(310,700),(352,712),(380,735),(318,755),(365,760),(300,805),(410,790),(415,760))]
leans=[[L1([G(285,884),G(634,884),G(634,812),G(285,812)]),8.7,10.9],[L1([G(634,462),G(300,462),G(300,494),G(634,494)]),9.3,10.9],[L1([G(216,545),G(262,545),G(312,492),G(290,464),G(216,480)][:4]),8.9,10.7]]
W('sm-old1','서문시장 1지구','oldblock',c1,0.,0.,r=48.,args=dict(ring=L1(q1),green=L1([G(473,804),G(630,804),G(632,496),G(473,496)]),hatches=r2([G(x,y)-c1 for x,y in((578,517),(537,563),(578,612),(497,562),(540,662),(578,662),(497,734),(540,710),(578,708),(578,764),(540,770),(606,560))]),units=r2(un),blues=[[*ce(412,545,458,612),3.2,11],[*ce(474,632,510,692),2.6,0],[*ce(432,655,466,735),2.4,-1],[*ce(392,635,418,682),2.6,-1],[*ce(300,723,330,755),1.6,11],[*ce(328,780,395,808),1.8,11]],leans=leans[:2]))
PC,PA=A_([-5.3,-4.4]),4.0; pl=loc(PC,PA); y_=lambda py:round(float(pl(G(1000,py))[1]),1); print('parking rows',[y_(v) for v in(1003,1082,1120,1193)],'stairs',pl(G(792,1108)).round(1),pl(G(1159,1105)).round(1))
W('sm-park','서문시장 주차빌딩','parkdeck',PC,PA,0.,r=44.,args=dict(w=69.,d=36.5,bays=[[15.2,90],[3.4,90],[-3.0,-90],[-14.6,-90]]))
DC,DA=A_([79.2,2.2]),4.2; zx=lambda X:round((X-75)/910*67.4-33.7,2); zy=lambda Y:round(20.9-(Y-1195)/605*41.8,2); zr=lambda x0,y0,x1,y1:[[zx(x0),zy(y1)],[zx(x1),zy(y1)],[zx(x1),zy(y0)],[zx(x0),zy(y0)]]; zs=lambda x0,y0,x1,y1:[round((zx(x0)+zx(x1))/2,2),round((zy(y0)+zy(y1))/2,2),round(zx(x1)-zx(x0),2),round(zy(y0)-zy(y1),2)]
W('sm-dongsan','동산상가','longblock',DC,DA,0.,r=46.,args=dict(w=67.4,d=41.8,ridge=[-20.9,-12.2],green=[zr(84,1405,575,1650),zr(602,1400,888,1650)],sheds=[[*zs(300,1290,590,1360),2.4,11],[*zs(725,1212,935,1358),2.8,5],[*zs(112,1262,172,1355),2.2,4],[*zs(118,1228,240,1258),2.,-1],[*zs(470,1412,578,1492),2.8,-1],[*zs(200,1300,272,1350),2.2,10],[*zs(640,1222,695,1330),2.2,12]]))
# ---- shops: [corners in the picture, height, storeys, wall, roof, sides with shops: 0 south 1 east 2 north 3 west]
def block(id,rows,name='',**k):
    Q=[ccw(q) for q,*_ in rows]; P=np.concatenate(Q); c=np.round((P.min(0)+P.max(0))/2); W(id,name,'shops',c,0.,0.,r=float(np.ceil(np.ptp(P,axis=0).max()/2+6)),args=dict(rows=[[r2(q-c),h,n,w,list(t),list(f)] for q,(_,h,n,w,t,f) in zip(Q,rows)],seed=len(rows),**k))
z=lambda x0,y0,x1,y1:[Z1(x0,y1),Z1(x1,y1),Z1(x1,y0),Z1(x0,y0)]; o=lambda x0,y0,x1,y1:[G(x0,y1),G(x1,y1),G(x1,y0),G(x0,y0)]
g_=lambda c,r=1.1:('gable',c,r); s_=lambda c,r=.9:('shed',c,r); f_=lambda m:('flat',m); cr,wh,gr,bw,sl='creampaint','wallwhite','wallpale','brownbrick','stonepanel'
block('sm-east1',[(z(72,304,160,392),7.2,2,gr,g_(1),(2,3)),(z(162,304,322,442),7.,2,bw,('tile',),(1,2)),(z(72,452,270,526),8.2,2,wh,s_(11,1.4),(3,)),(z(272,446,322,526),7.,2,cr,g_(3),(1,)),(z(72,536,320,602),10.2,3,cr,f_('stucco'),(1,3)),(z(72,606,246,692),9.6,3,wh,s_(5),(3,)),(z(250,606,322,692),7.2,2,gr,f_('sheetgrey'),(1,)),(z(72,700,322,772),7.4,2,bw,g_(3),(1,3)),(z(72,782,218,854),8.,2,wh,g_(5),(3,)),(z(222,776,322,864),7.,2,gr,g_(6),(1,)),(z(72,860,160,1046),9.8,3,cr,f_('roof_green'),(0,3)),(z(164,868,322,980),9.4,3,wh,f_('roof_grey'),(1,)),(z(164,984,322,1046),7.,2,cr,f_('stucco'),(0,1))],under=7.6)
block('sm-east2',[(z(362,300,440,372),8.,2,wh,s_(10),(2,3)),(z(442,300,536,382),8.4,2,wh,s_(5),(2,)),(z(362,376,440,442),7.,2,bw,g_(3),(3,)),(z(442,386,536,442),7.2,2,gr,g_(6),(1,)),(z(362,444,536,508),7.,2,gr,g_(1),(1,3)),(z(362,514,536,614),8.,2,wh,g_(11,1.5),(0,1,3)),(z(362,668,536,752),8.,2,wh,g_(11,1.5),(1,2,3)),(z(362,768,536,904),9.,2,gr,g_(7,1.6),(1,3)),(z(362,914,452,1046),8.4,2,wh,s_(11),(0,3)),(z(456,908,536,1046),9.4,3,cr,f_('stucco'),(0,1)),
 (z(566,304,722,458),13.4,4,wh,f_('roof_grey'),(2,3)),(z(566,462,708,606),10.4,3,cr,f_('roof_green'),(0,3)),(z(724,304,822,508),9.6,2,bw,s_(13,1.2),(1,2)),(z(716,514,832,606),9.,3,gr,f_('sheetgrey'),(0,1)),(z(566,672,690,724),7.,2,bw,g_(3),(2,3)),(z(694,672,862,764),8.,2,bw,g_(3,1.5),(2,)),(z(566,728,692,872),9.2,2,gr,g_(7,1.4),(3,)),(z(698,780,938,872),9.4,2,wh,s_(5),(3,)),(z(566,880,662,1046),8.8,2,wh,g_(11,1.3),(0,3)),(z(668,880,752,1046),10.,3,cr,f_('stucco'),(0,))],under=7.6)
block('sm-road',[(z(880,302,948,446),9.8,3,wh,s_(5),(2,3)),(z(952,302,1052,394),10.4,3,wh,f_('roof_grey'),(1,2)),(z(954,398,1058,448),7.2,2,cr,f_('sheetgrey'),(1,)),(z(884,450,1062,552),14.,4,'wallpale',f_('roof_grey'),(1,3)),(z(884,556,1008,620),8.4,2,wh,s_(0),(0,1)),(z(924,672,1040,744),7.,2,wh,f_('wallpale'),(1,2)),(z(944,752,1066,862),13.6,4,'wallpale',f_('roof_grey'),(1,)),(z(758,880,1000,1046),11.4,3,'ivorypaint',f_('roofpaint'),(0,1))],under=7.6,tiled=[[7,1,0],[6,1,1],[5,1,2],[4,1,4],[3,1,3],[2,1,1],[1,1,2]])
block('sm-north2',[(o(1318,350,1398,414),8.,2,bw,s_(0),(0,3)),(o(1404,333,1476,414),9.6,3,cr,f_('stucco'),(0,)),(o(1480,302,1560,414),11.,3,wh,f_('roofpaint'),(0,)),(o(1324,216,1478,322),9.6,3,wh,f_('roof_green'),(3,)),(o(1568,344,1752,414),12.,3,wh,f_('roof_grey'),(0,)),(o(1596,236,1736,340),14.6,4,cr,f_('roofpaint'),(1,)),(o(1758,318,1822,414),9.8,3,bw,f_('roof_green'),(0,1)),(o(1744,276,1822,314),8.,2,wh,s_(11),(1,)),(o(1744,172,1826,270),12.4,4,gr,f_('roof_green'),(1,)),(o(1482,200,1590,296),8.,2,wh,g_(11),(0,)),(o(1312,136,1390,200),9.,3,wh,f_('roof_grey'),(3,)),(o(1316,52,1396,130),7.6,2,bw,('tile',),(3,)),(o(1400,76,1446,194),8.4,2,gr,f_('sheetgrey'),(2,)),(o(1450,74,1532,196),12.,4,wh,f_('zincwhite'),(2,)),(o(1540,46,1626,196),10.,3,wh,g_(11,1.4),(2,)),(o(1636,34,1820,166),13.4,4,cr,f_('roofpaint'),(1,2))],under=7.6)
block('sm-north1',[(o(724,272,834,404),9.,2,wh,g_(11,1.6),(0,3)),(o(838,322,968,412),9.6,3,gr,g_(2,1.5),(0,)),(o(848,240,960,320),8.6,2,wh,g_(0,1.2),(3,)),(o(972,243,1122,310),8.,2,wh,g_(11,1.2),()),(o(976,316,1240,412),11.,3,gr,f_('roof_green'),(0,1)),(o(1126,238,1240,312),9.,3,wh,f_('blackstone'),(1,)),(o(742,150,806,212),8.,2,cr,f_('roof_grey'),(0,3)),(o(816,142,884,206),9.,3,wh,f_('zincwhite'),(0,)),(o(724,66,770,142),7.8,2,wh,f_('roof_green'),(3,)),(o(774,64,882,138),10.,3,cr,f_('stucco'),(2,)),(o(888,64,984,206),16.4,5,wh,f_('blackstone'),(2,)),(o(1014,106,1228,212),14.6,4,wh,f_('zincwhite'),(1,)),(o(1042,10,1214,98),21.,6,sl,f_('roof_grey'),(1,2))],under=7.6)
auto=lambda q,test:[i for i,(a,b) in enumerate(zip(q,np.roll(q,-1,0))) if np.linalg.norm(b-a)>3 and test(A_([(b-a)[1],-(b-a)[0]])/np.linalg.norm(b-a))]; anyw=lambda n:True; north=lambda n:n[1]>.7
def osmrow(n,h,k,w,t,test=anyw): q=O(n); return (q,h,k,w,t,auto(q,test))
block('sm-nw',[osmrow(39113,13.,4,cr,f_('roofpaint')),osmrow(39108,9.,3,cr,f_('roof_green')),osmrow('95050',16.,5,sl,f_('roofpaint')),osmrow(39106,8.,2,wh,f_('wallwhite')),osmrow('95367',8.,2,bw,f_('roof_green')),(o(552,255,620,335),8.,2,bw,g_(3),(1,)),(o(528,340,624,402),8.,2,bw,g_(6),(0,1)),(o(454,326,524,398),8.6,2,wh,f_('roof_grey'),(0,)),(o(520,262,548,322),7.,2,wh,s_(0),()),(o(590,40,626,202),10.,3,cr,f_('stucco'),(1,))])
block('sm-west',[osmrow(39160,5.,1,wh,g_(13)),osmrow(39158,8.,2,wh,g_(0)),osmrow(39157,8.2,2,wh,g_(11,1.6)),osmrow(39159,7.,2,cr,f_('roof_green')),osmrow(39155,8.,2,wh,f_('skypaint')),osmrow(39154,10.,3,cr,f_('roofpaint')),osmrow(39153,9.,3,cr,f_('roof_green'))])
roofy=[f_('roof_green'),f_('roof_grey'),g_(11),f_('roofpaint'),g_(3),f_('stucco'),f_('roofpaint'),g_(7)]; SR=[39173,39168,39177,39178,39180,39182,39183,39179,39181,39185,39186,39187,39188,39189,39190,39191,39192,39193]
rows=[]
for i,n in enumerate(SR):
    q=O(n); a=Polygon(q).area; t=roofy[(i*3)%8]; t=t if len(q)==4 or t[0]=='flat' else f_('roof_grey'); k=4 if a>500 else 3 if a>150 else 2; rows.append((q,1.2+3.3*k,k,[cr,wh,gr,bw,sl][i%5],t,auto(q,north)))
block('sm-south1',rows[:9],under=6.6); block('sm-south2',rows[9:],under=6.6)
# ---- the street along the south side
RD=LineString([(-176,-46),(-98,-40),(-48,-36),(46,-29),(130,-24)]); rd=lambda x,o_=0.:(lambda s:(lambda p,e:(lambda u:A_([p.x-u[1]*o_,p.y+u[0]*o_]))(A_([e.x-p.x,e.y-p.y])/np.hypot(e.x-p.x,e.y-p.y)))(RD.interpolate(s),RD.interpolate(s+1.)))(next(s for s in np.arange(0,RD.length-1,.5) if RD.interpolate(s).x>=x))
cc=A_([-30.,-38.]); P3=lambda p,c,dz=0.:[*np.round(p-c,2).tolist(),dz]; seg=lambda xs,o_:list(zip([rd(x,o_) for x in xs[:-1]],[rd(x,o_) for x in xs[1:]]))
W('sm-canopy','','sidecanopy',cc,0.,0.,r=90.,args=dict(rows=[*[[P3(b,cc),P3(a,cc),4.7,2.6,5.2] for a,b in seg((-160,-98,-48,0,46,104),-6.3)],[P3(rd(47,5.0),cc),P3(rd(106,5.0),cc),4.5,1.4,5.2]]))
W('sm-gate','서문시장 정문','arcgate',(119.,-26.6),93.4,0.,r=14.,args=dict(span=19.)); W('sm-gate2','','boardgate',(114.2,32.4),94.,0.,r=9.)
# ---- stands and carts
def stands(id,rows,ones=()):
    P=A_([p for a,b,*_ in rows for p in(a,b)]+[v[1:3] for v in ones]); c=np.round((P.min(0)+P.max(0))/2); W(id,'','stallrows',c,0.,0.,r=float(np.ceil(np.ptp(P,axis=0).max()/2+5)),args=dict(rows=[[P3(a,c,round(Hh(*a),2)),P3(b,c,round(Hh(*b),2)),k,s,e] for a,b,k,s,e in rows],ones=[[k,round(float(x-c[0]),2),round(float(y-c[1]),2),0.,round(float(h),1)] for k,x,y,h in ones]))
def off(a,b,o_,t0=0.,t1=1.): a,b=A_(a),A_(b); u=(b-a)/np.linalg.norm(b-a); n=A_([-u[1],u[0]]); return a+(b-a)*t0+n*o_,a+(b-a)*t1+n*o_   # o_ to the left of the way
lot=[(LOT[i],LOT[(i+1)%4]) for i in range(4)]; south,east,north_,west=lot
def side_(l,k,s,e,t0=0.,t1=1.): a,b=off(*l,-.80,t0,t1); return (a,b,k,s,e)
def fronts(l,o_,k,s,e,t0=.02,t1=.98): a,b=off(*l,o_,t0,t1); return (b,a,k,s,e) if o_<0 else (a,b,k,s,e)   # stands on one side of a street, facing its middle
stands('sm-st1',[side_(north_,'CCcCC',0.,1),fronts(N,-.55,'fffp',.12,21,.05,.95),fronts(N,.95,'ffjf',.12,22,.05,.95),fronts(N,3.4,'bcsj',.2,23)]); stands('sm-st2',[side_(south,'CCcCc',0.,2),fronts(S_,-3.3,'bcsb',.15,24),fronts(S_,.1,'sccp',.35,25,.1,.9)]); stands('sm-st3',[side_(west,'CcCcC',0.,3),fronts(Wl,-4.3,'cbsj',.2,26),fronts(Wl,-.9,'ffpf',.15,27,.1,.9),fronts(Wl,.8,'fffj',.15,28,.1,.9)]); stands('sm-st4',[side_(east,'CCcCc',0.,4),fronts(E,3.0,'bcsj',.2,29)],[('K',*(LOT[i]+v*.98),float(np.degrees(np.arctan2(v[1],v[0])))) for i in range(4) for v in [(lambda e:e/np.linalg.norm(e))((LOT[i]-LOT[i-1])/np.linalg.norm(LOT[i]-LOT[i-1])+(LOT[i]-LOT[(i+1)%4])/np.linalg.norm(LOT[i]-LOT[(i+1)%4]))]])
stands('sm-st5',[fronts(NE,3.1,'pjsb',.25,30),fronts(NE,-3.1,'cbsp',.25,31),fronts(SE,3.1,'pjpt',.2,32),fronts(SE,-3.1,'sbpj',.25,33),fronts(SE,.2,'pptj',.45,34,.1,.8)]); stands('sm-st6',[fronts(SW,3.2,'cbsj',.25,35),fronts(SW,-3.2,'pjtp',.25,36),fronts(WS,4.2,'bsct',.25,37),fronts(WS,-4.2,'cbsj',.25,38),fronts(ES,3.4,'pftp',.25,39),fronts(ES,-3.4,'fpjt',.25,40)]); stands('sm-st7',[fronts(WN,4.4,'pjbt',.3,41),fronts(WN,-4.4,'csbp',.3,42),fronts(EN,3.1,'sbjt',.3,43),fronts(EN,-3.1,'pcsb',.3,44),fronts(NW,2.2,'pjsb',.3,45),fronts(NW,-2.2,'bcsp',.35,46)])
S1=[]; S2=[]; hd=lambda x,s:float(np.degrees(np.arctan2(*(s*(rd(x,1.)-rd(x,0.)))[::-1])))   # heading towards the street: s=+1 looks north
for i,x in enumerate(np.arange(-98,-54,6.4)): S1.append(('A',*rd(x,4.6),hd(x,-1)))
for x in np.arange(-100,-54,2.35): S1.append(('B',*rd(x,2.9),hd(x,-1)))
for i,x in enumerate(np.arange(-160,-122,6.4)): S1.append(('A',*rd(x,4.6),hd(x,-1)))
for x in np.arange(-162,-122,2.35): S1.append(('B',*rd(x,2.9),hd(x,-1)))
for i,x in enumerate(np.arange(-34,26,7.2)): S2.append(('y' if i%4!=2 else 'r',*rd(x,4.4),hd(x,-1)))
for i,x in enumerate(np.arange(52,100,8.)): S2.append(('y' if i%3 else 'r',*rd(x,3.9),hd(x,-1)))
for i,x in enumerate(np.arange(-150,100,11.)): (S1 if x<-50 else S2).append(('U',*rd(x,-4.5-.6*(i%2)),0.))
for i,x in enumerate(np.arange(-144,96,24.)): (S1 if x<-50 else S2).append(('y',*rd(x+4,-4.3),hd(x,1)))
rw=lambda a,b,o_,k,s,e:(rd(a,o_),rd(b,o_),k,s,e) if o_>0 else (rd(b,o_),rd(a,o_),k,s,e)
stands('sm-st8',[rw(-100,-54,4.5,'ppjp',.08,50),rw(-162,-122,4.5,'pjpt',.12,51),rw(-160,-100,-7.4,'pjtb',.2,52),rw(-98,-50,-7.4,'ptjp',.2,53)],S1); stands('sm-st9',[rw(-46,44,-7.4,'ptjf',.2,54),rw(50,104,-7.4,'pjtp',.2,55),rw(50,104,6.6,'cbsj',.25,56)],S2)
ro=(118.6,60.); stands('sm-st10',[((118.4,58.),(117.6,98.),'pjsb',.3,57),((118.6,36.),(118.6,56.),'pjbt',.25,58)],[('O',118.9,44.,0.),('A',118.6,52.5,0.),('U',119.4,70.,0.),('U',119.2,90.,0.)])
# ---- paving of the lanes
band=lambda l,w:LineString([l[0],l[1]]).buffer(w,cap_style=2); ST=unary_union([band((DNW,DNE),6.2),band((DSW,DSE),6.6),band((DNE,DSE),5.6),band((DNW,DSW),8.4),band((DNE,(122,102.7)),6.2),band((DSE,(122.,33.)),6.4),band(((-120,86.1),DNW),5.4),band(((-178,9.2),DSW),6.4),band(((-62.8,164.),DNW),7.5),band(((29.2,164.),DNE),6.),band((DSW,(-46.2,-32.)),8.6),band((DSE,(41.,-26.)),7.6),band(W1,5.),band(AL,2.6),band(AV,2.4),*[Point(p).buffer(8.) for p in(DNW,DNE,DSW,DSE)],RD.buffer(9.6,cap_style=2)]).difference(Polygon(LOT).buffer(-.3)).simplify(.15)
fc=A_([-20.,40.]); RB=RD.buffer(9.6,cap_style=2); rings=[[r2(A_(p.exterior.coords)[:-1]-fc),[r2(A_(h.coords)[:-1]-fc) for h in p.interiors if Polygon(h).area>6],m] for G_,m in((ST.intersection(RB),'arcroad'),(ST.difference(RB),'arcfloor')) for p in getattr(G_,'geoms',[G_]) if p.area>1]
yl=[[r2([rd(x,o_)-fc,rd(x+6.,o_)-fc]),'yellow',.14] for x in range(-170,112,6) for o_ in(-.16,.16)]; edge=[[r2([rd(x,o_)-fc,rd(x+6.,o_)-fc]),'boomyellow',.10] for x in range(-170,112,6) for o_ in(-3.7,3.3)]
W('sm-floor','','streetfloor',fc,0.,0.,r=10.,args=dict(rings=rings,lines=[[*q,m,w] for q,m,w in yl+edge]))
# ---- the road with the railway over it
WEST=[(130,-90),(130,-24),(130,34),(129,70),(127,105),(125,181),(123,280)]; EAST=[(143,-92),(142,19),(137,182),(137,281)]; xa=lambda L,y:float(np.interp(y,[p[1] for p in L],[p[0] for p in L])); mid=lambda y:(xa([(133,-420),(133,-197),*WEST,(121,382),(118,450)],y)+xa([(148,-434),(144,-197),*EAST,(135,450)],y))/2
RY=np.arange(-432,433,18.); rl=[[round(mid(y),2),round(float(y),2),round(Hh(mid(y),y),2)] for y in RY]; pier=[float(y)+432 for y in(-420,-390,-360,-330,-300,-270,-240,-210,-180,-150,-120,-90,-60,-32,-4,24,50,118,148,178,208,238,268,298,328,358,388,418)]
W('sm-rail','','beamway',(0,0),0.,0.,r=10.,args=dict(line=rl,piers=pier,train=[432-2.,-1,-1])); W('sm-station','서문시장역','overstation',(mid(83.5),83.5),-88.2,0.,r=32.); W('sm-bridge','','roadbridge',(134.6,6.),0.,0.,r=20.,args=dict(w=34.,stairs=[[15.6,1],[15.6,-1],[-15.6,-1]]))
# ---- planting and files
rt=np.random.default_rng(12); tree=[]; blob=lambda c,a,b,t:r2([c+np.array([a*np.cos(u)*(1+.2*np.sin(3*u+t)),b*np.sin(u)*(1+.16*np.cos(2*u+t))]) for u in np.linspace(0,2*np.pi,22)[:-1]]); WEED=[blob(Z2(x,y),a,b,t) for x,y,a,b,t in((880,700,16,12,0),(460,420,13,15,1),(1150,840,10,9,2),(700,330,15,7,3),(1180,420,9,13,4),(420,860,12,8,5))]
for x,y,q in((990,560,100),(740,670,95),(560,610,72),(500,470,70),(860,830,86),(680,780,55),(975,740,55),(1075,850,58),(330,460,70),(290,560,60),(420,330,80),(330,300,70),(520,290,62),(1090,240,80),(1180,230,55),(1215,890,50),(370,690,34),(610,390,58),(1055,725,36),(440,420,55)):
    c=Z2(x,y); n=max(1,round(q*q/1500)); R_=q/14*.62
    for i in range(n): u=rt.uniform(0,6.28); v=R_*np.sqrt((i+.3)/n); tree.append([*np.round(c+[v*np.cos(u),v*np.sin(u)],1).tolist(),'broadleaved',round(float(rt.uniform(.62,.95)),2)])
md=[[round(mid(y)+e*1.25,2),float(y)] for e,ys in((1,np.arange(-200,52,12)),(-1,np.arange(-200,52,12)[::-1])) for y in ys]; md2=[[round(mid(y)+e*1.25,2),float(y)] for e,ys in((1,np.arange(118,182,8)),(-1,np.arange(118,182,8)[::-1])) for y in ys]
for y in np.arange(-190,50,9.): tree.append([round(mid(y)+.2,1),float(y),'broadleaved',round(float(rt.uniform(.16,.26)),2)])
cars=[]; cz=lambda x,y:round(Hh(x,y)+.10,2)
for L_,sg in((WEST,-1),(EAST,1)):
    for o_ in(-3.1,0.,3.1):
        y=-186+rt.uniform(0,20)
        while y<176:
            x=xa(L_,y)+o_; h=float(np.degrees(np.arctan2(sg*1.,sg*(xa(L_,y+1)-xa(L_,y))))); cars.append([round(x,2),round(y,2),cz(x,y),round(h,1),'t' if rt.random()<.14 else 'v' if rt.random()<.1 else 'c']); y+=rt.uniform(11,46)
for x,o_,k in((-136,1.5,'c'),(-118,-1.9,'t'),(-72,1.6,'c'),(-63,1.5,'c'),(-20,-1.9,'c'),(18,-1.9,'t'),(27,-1.8,'c'),(64,1.5,'c'),(96,-1.9,'c')): cars.append([*np.round(rd(x,o_),2).tolist(),.10,round(hd(x,1)-90*(1 if o_<0 else -1),1),k])
W('sm-cars','','roadcars',(0,0),0.,0.,r=10.,args=dict(at=cars)); ln=lambda L_,o_,y0,y1:[[round(xa(L_,y)+o_,2),float(y),round(Hh(xa(L_,y)+o_,y)+.03,2)] for y in np.arange(y0,y1+1,9.)]
PL=[y for y in range(-184,-24,32)]+[128,160]; W('sm-posts','','roadposts',(0,0),0.,0.,r=10.,args=dict(lamps=[[round(xa(WEST,y)-6.4,2),y,round(Hh(xa(WEST,y)-6.4,y),2),0] for y in PL]+[[round(xa(EAST,y+12)+6.4,2),y+12,round(Hh(xa(EAST,y+12)+6.4,y+12),2),180] for y in PL],arms=[[round(xa(EAST,46)+6.3,2),46,round(Hh(xa(EAST,46)+6.3,46),2),180,12.6]]))
W('sm-lanes','','roadmarks',(0,0),0.,0.,r=10.,args=dict(solid=[ln(WEST,-4.7,-198,180),ln(EAST,4.7,-198,180)],dashed=[ln(L_,o_,-198,180) for L_ in(WEST,EAST) for o_ in(-1.55,1.55)],yellow=[ln(WEST,4.7,-198,180),ln(EAST,-4.7,-198,180)]))
gone=[k for k,q in OSM.items() if Polygon(q).representative_point().within(Polygon([(-182,-72),(117.5,-72),(117.5,-41),(121,-20),(121,166),(-66,166),(-100,152),(-120,125),(-166,48),(-182,4)])) or k.endswith('77321') or any(k.endswith(str(n)) for n in SR)]
print('taken out',len(gone),'of',len(OSM)); print('works',len(works),'trees',len(tree),'cars',len(cars))
reg=dict(name='서문시장',origin=dict(lat=LAT,lon=LON),zones=[r2(Polygon(LOT).buffer(-3).exterior.coords)[:-1]],style='sa',soil=False,face=-90,pins=PINS,skip=gone,works=works)
json.dump(reg,open('regions/seomun.json','w'),ensure_ascii=False,separators=(',',':'))
site=dict(main='sm-new',dist=230,hour=14,thin=['milkroof','shadenet','arcsail','nightsail'],beds=[dict(ring=r2(Polygon(LOT).buffer(-1.2).exterior.coords)[:-1],mat='duff',up=.08,cell=3.),*[dict(ring=ccw(q).tolist(),mat='lawn',up=.13,cell=3.) for q in WEED],*[dict(ring=ccw(q).tolist(),mat='lawn',up=.16,cell=3.) for q in(md,md2)]],scrub=[[r2(Polygon(LOT).buffer(-3.).exterior.coords)[:-1],240,.13,'broadleaved',2.],[md,110,.16,'broadleaved',2.],[md2,30,.16,'broadleaved',2.]],plant=tree,empty=[r2([(-182,-72),(118,-72),(122,-20),(122,166),(-66,166),(-100,152),(-120,125),(-166,48),(-182,4)])],clear=[[float(x),float(y),12.] for x in(120,132,144) for y in range(-60,170,12)]+[[float(x),round(float(rd(x)[1]),1),14.] for x in range(-170,120,14)],view=[40.,-112.,100.,-4.,26.,0.])
json.dump(site,open(f'sites/{SID}.json','w'),ensure_ascii=False,separators=(',',':'))
