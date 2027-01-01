# ---- meadows, yards and woods behind the walk, the main road, low houses among trees
def trees(P,n,gap,sz,seed,kind='broadleaved',mix_=.0):
    r=np.random.default_rng(seed); x0,y0,x1,y1=P.bounds; g=[]
    for _ in range(n*50):
        if len(g)>=n: break
        p=(r.uniform(x0,x1),r.uniform(y0,y1))
        if P.contains(Point(p)) and all((p[0]-a[0])**2+(p[1]-a[1])**2>gap*gap for a in g): g.append(p); PLANT.append([round(p[0],1),round(p[1],1),'needleleaved' if r.random()<mix_ else kind,round(float(r.uniform(*sz)),2)])
    return len(g)
built_=unary_union([Polygon(q).buffer(0) for q in EMPTY if len(q)>3 and Polygon(q).area<4000]+[Polygon(ccw(q)).buffer(1.5) for q in BL.values()]); roads_=unary_union([LineString(WY[k]).buffer(6.5) for k in WY if len(WY[k])>1]+[LineString(l[0]).buffer(5.) for l in RZ.values()]+[RW.buffer(7.)])
MEAD=Polygon([(-190,97),(-100,157),(-84,177),(-90,188),(-103,182),(-112,196),(-128,178),(-150,158),(-186,112)]); STRIP=Polygon([(-85,262),(-74,252),(-90,226),(-104,214),(-112,206),(-128,186),(-148,164),(-156,176),(-130,210),(-104,244)])
GRASS+=[r2(MEAD.exterior.coords[:-1]),r2(STRIP.exterior.coords[:-1])]; PAVED+=[r2([(-8,284),(14,272),(33,262),(50,250),(36,232),(14,240),(2,250),(-6,262)]),r2([(-70,330),(-48,318),(-56,296),(-72,270),(-92,262),(-98,290)])]
US=[]; r5=np.random.default_rng(15)
for P,n,lo,hi in((MEAD.intersection(RW.buffer(20)),60,1.4,3.6),(MEAD.intersection(Point(-97,182).buffer(16)),16,1.6,3.6),(MEAD,120,.8,2.6),(STRIP.buffer(-1.),26,.5,1.3)):
    x0,y0,x1,y1=P.bounds; k=0
    for _ in range(6000):
        p=(r5.uniform(x0,x1),r5.uniform(y0,y1))
        if k>=n: break
        if (P is MEAD or P is not MEAD and n==26) and math.sin(p[0]*.19+1.3)+math.sin(p[1]*.23-.4)+math.sin((p[0]-p[1])*.11)<.25: continue
        if P.contains(Point(p)) and all((p[0]-a[0])**2+(p[1]-a[1])**2>7 for a in US): w=r5.uniform(lo,hi); US.append((*p,G(*p)-.1,r5.uniform(0,360),w,w*r5.uniform(.35,.75))); k+=1
many('sj-thicket','undergrowth',US,cut=4,mats=['boxsprig','blackpine']); US=[(x,y,G(x,y)-.1,37.*i,w,w*1.05) for i,(x,y,w) in enumerate([(-63,254,7.),(-66,259,6.),(-59,258,5.),(-72,276,4.6),(-79,273,4.2),(-54,262.5,4.),(-86,267,3.6),(-91,172,4.5),(-95,175,3.8),(-104,181,4.)])]; many('sj-yardtree','undergrowth',US,cut=2,mats=['boxsprig','blackpine'])
# the long netted shed, arched tunnels and low tiled houses beside the car park
c=np.array([-113.,193.5]); P0('sj-nettunnel','','nettunnels',*c,r=8.,args=dict(runs=[[r2([np.array(a)-c])[0],r2([np.array(b)-c])[0],w,h,round(min(G(*a),G(*b)),2),'postdark','seamgrey',1] for a,b,w,h in(((-102.4,199.6),(-110.2,195.3),7.6,2.9),((-110.1,195.35),(-117.9,191.),7.2,2.7),((-117.8,191.05),(-125.2,186.9),7.4,2.9))],seed=5)); EMPTY.append(r2([(-99,203),(-127,193),(-128,182),(-99,193)]))
q=np.array([(-126.8,201.6),(-116.3,207.3),(-115.1,205.1),(-125.6,199.4)]); c=q.mean(0); P0('sj-container','','yardsheds',*c,r=7.,args=dict(sheds=[dict(q=r2(ccw(q)-c),z=round(low(q),2),h=2.6,rise=.08,eaves=.05,wall='wallwhite',awning=0,roof='rustiron')],seed=70))
GRASS.append(r2([(-103.5,189.5),(-90,197.5),(-79,191.5),(-70,191.5),(-73,184),(-84,177),(-90,188),(-103,182)]))
FN=lambda A:[[round(float(x-c[0]),2),round(float(y-c[1]),2),round(max(G(x,y),ZP-.3),2)] for x,y in np.array([LineString(A).interpolate(u).coords[0] for u in np.r_[np.arange(0,LineString(A).length,6.),LineString(A).length]])]
c=np.array([-95.,205.]); P0('sj-lotfence','','linkfence',*c,r=8.,args=dict(rows=[FN([(-113.5,188.6),(-99.6,196.4),(-96,203),(-92,223.5)]),FN([(-92,223.5),(-80,213.5),(-68.5,203.5)])]))
c=np.array([-120.,220.]); P0('sj-lanefence','','linkfence',*c,r=8.,args=dict(rows=[[[a,b,round(G(a+c[0],b+c[1]),2)] for a,b,_ in FN([(-85.6,262.6),(-104.6,244.8),(-130.8,210.6),(-156.6,176.6)])]],h=1.5,post='postgreen'))
c=np.array([-130.,196.]); P0('sj-yardcars','','parkedcars',*c,r=6.,args=dict(rows=[[*r2([np.array(a)-c])[0],*r2([np.array(b)-c])[0],round(max(G(*a),G(*b))+.03,2),h,1.] for a,b,h in(((-131,203.5),(-126,206.5),121.),((-139,193.),(-134.,196.),121.))],lines=[]))
for i,(a,b,w) in enumerate((((-100.5,187.),(-93.,192.5),4.4),((-97.8,182.3),(-90.,187.8),4.4))): P0(f'sj-tunnel-{i+1}','','nettunnels',*(np.array(a)+b)/2,r=5.,args=dict(runs=[[r2([(np.array(a)-b)/2*1.25])[0],r2([(np.array(b)-a)/2*1.25])[0],w,2.5,round(min(G(*a),G(*b)),2),'leadroof','paleaqua',0]],seed=8+i))
for i,(q,h) in enumerate((([(-70.6,268),(-62.5,262.6),(-58.3,269),(-66.4,274.4)],2.9),([(-82,266),(-76.5,258),(-71,262),(-76.5,270)],2.8))): c=np.mean(q,0); P0(f'sj-tiled-{i+1}','','stationhouse',*c,z=min(G(*p) for p in q),r=6.,args=dict(q=r2(np.array(q)-c),h=h,rise=1.9,wallm='limewash',roof='seamgrey')); EMPTY.append(r2(np.array(Polygon(ccw(q)).buffer(2).exterior.coords)[:-1]))
# the main road with its many lanes, and the lane beside the tracks
MR=LineString(np.r_[OSW:=np.array([(-392,203),(-332,237),(-292,256.5),(-240,283),(-200,301),(-173,318),(-148,371),(-122,420),(-95,466)],float)]); MR=LineString(np.array([MR.interpolate(u).coords[0] for u in np.linspace(0,MR.length,40)])); road('sj-mainroad',MR,11.,[[-7.3,'dash'],[-3.7,'dash'],[-.14,'yellow'],[.14,'yellow'],[3.7,'dash'],[7.3,'dash']],13,[MR.project(Point(-187,308)),MR.project(Point(-292,256.5))],31,walks=(2.6,2.6)); EMPTY.append(r2(np.array(MR.buffer(15,cap_style=2).simplify(.6).exterior.coords)[:-1]))
# woods on the western slope and under the expressway
WS=Polygon([(-212,40),(-250,-30),(-335,-190),(-445,-175),(-445,60),(-345,100),(-300,92),(-262,70),(-236,62)]).difference(built_).difference(roads_); WN=Polygon([(-446,445),(-446,215),(-345,262),(-302,292),(-298,330),(-268,368),(-240,420),(-250,446)]).difference(built_).difference(MR.buffer(16)); WT=Polygon([(-206,250),(-242,262),(-262,246),(-232,222),(-206,214),(-192,236)]).difference(built_).difference(MR.buffer(14))
for P in(WS,WN,WT): GRASS+=[r2(np.array(q.simplify(1.5).exterior.coords)[:-1]) for q in getattr(P,'geoms',[P]) if q.area>60]
print('woods',trees(WS.buffer(-2),300,6.4,(.55,.95),23,mix_=.75),trees(WN.buffer(-2),240,6.6,(.6,1.),24,mix_=.7),trees(WT.buffer(-1.5),60,5.,(.5,.8),25))
# low houses with coloured roofs among trees, north of the old station
ZB=Polygon([(-44,338),(-10,308),(6,308),(62,336),(142,374),(212,414),(150,432),(40,436),(-6,412)]); free=ZB.difference(built_).difference(roads_.buffer(1.)).difference(AR.get('way/1442940087',Point(-25,430).buffer(28))); HH=[]; r4=np.random.default_rng(41); taken2=free
for _ in range(9000):
    k=int(r4.choice(4,p=[.36,.08,.20,.36])); w,d=((11,10),(13,10),(17,12),(10,9))[k]; s_=r4.uniform(.72,1.); p=(r4.uniform(-44,212),r4.uniform(308,436)); a=-60+(90 if r4.random()<.4 else 0)+r4.normal(0,4); R2=np.array([[math.cos(math.radians(a)),-math.sin(math.radians(a))],[math.sin(math.radians(a)),math.cos(math.radians(a))]]); q=Polygon((np.array([(-w/2,-d/2),(w/2,-d/2),(w/2,d/2),(-w/2,d/2)])*s_)@R2.T+p)
    if taken2.contains(q): taken2=taken2.difference(q.buffer(2.2)); HH.append((*p,low(np.array(q.exterior.coords)[:-1]),a,k,s_))
many('sj-lowhouse','hillhouses',HH,cut=4); print('low houses',len(HH)); EMPTY.append(r2(np.array(ZB.exterior.coords)[:-1])); trees(taken2.buffer(-1.2),50,6.,(.35,.6),26)
# along the walk only the black pines stand
CLEAR+=[[round(float(p[0]),1),round(float(p[1]),1),13.] for p in (np.array(RW.interpolate(u).coords[0]) for u in np.arange(0,RW.length,12.))]
LAY+=[[r2([(-452,250),(-452,-2600),(-3200,-2600),(-3200,250)]),99,1.]]
LAY+=[[r2([(90,720),(330,470),(520,380),(700,250),(2600,250),(2600,3600),(-100,3600),(20,1500)]),99,1.]]

LN=LineString([(-84.,263.6),(-105.4,245.8),(-131.8,211.4),(-157.6,177.4)]); PO=[(*LN.interpolate(u).coords[0],) for u in np.arange(6,LN.length,27.)]; c=np.mean(PO,0); P0('sj-poles','','poles',*c,r=6.,args=dict(at=[[round(x-c[0],2),round(y-c[1],2),round(G(x,y),2),40.] for x,y in PO],wires=[[i,i+1] for i in range(len(PO)-1)],h=9.5))
