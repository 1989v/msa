import sys,os; sys.path.insert(0,os.path.expanduser('~/.cache/msa-diorama/lane-jeju')); from lib import *; from udo_coast import *
from shapely.geometry import Polygon,Point,box; from shapely.ops import unary_union,substring
sid='tour-127336'; RISE=[[190,-215,120,13],[-308,-342,46,24],[-262,-366,44,17]]; rb=np.random.default_rng(3)
for _ in range(900):   # knolls and hollows a 30 m surface model has lost
    x_,y_=rb.uniform(-420,360),rb.uniform(-560,170)
    if len(RISE)<150 and np.hypot(x_-192,y_+156)>34 and np.hypot(x_+60,y_-150)>120: RISE.append([round(float(x_)),round(float(y_)),round(float(rb.uniform(13,34))),round(float(rb.uniform(.8,2.6)*rb.choice([1,1,-1])),1)])
rel=land.Relief(d['origin']['lat'],d['origin']['lon'],500,rise=[tuple(r) for r in RISE],hill=True); z0=rel.z0; sea=-z0
E0=Polygon(np.r_[q,[[380,700],[-700,700],[-700,-179]]]).buffer(0); O=E0.buffer(-23).buffer(23); O=O if O.geom_type=='Polygon' else max(O.geoms,key=lambda g:g.area)
beach=Polygon([(262,246),(268,268),(284,296),(300,308),(332,318),(326,337),(300,334),(264,322),(238,296),(236,268),(244,250)]); land_=O.difference(beach).buffer(-9).buffer(9)
b=np.array((land_ if land_.geom_type=='Polygon' else max(land_.geoms,key=lambda g:g.area)).exterior.coords); b=b if Polygon(b).exterior.is_ccw else b[::-1]
a=np.hypot(b[:,0]+392,b[:,1]+182).argmin(); b=np.roll(b[:-1],-a,0); e=np.hypot(b[:,0]-372,b[:,1]-302).argmin(); foot=LineString(b[:e+1]); L=foot.length; print('len',round(L))
st=3.; f=np.array([foot.interpolate(s).coords[0] for s in np.arange(0,L,st)]); f=gaussian_filter1d(f,9/st,axis=0,mode='nearest'); t=np.gradient(f,axis=0); t/=np.linalg.norm(t,axis=1)[:,None]; n=np.c_[-t[:,1],t[:,0]]
cave=lambda x,y,r,h:h*np.exp(-(np.hypot(f[:,0]-x,f[:,1]-y)/r)**4); hol=np.max([cave(-222,-326,32,31),cave(-58,-388,44,34),cave(240,274,9,18),cave(238,288,20,3),cave(275,166,11,30),cave(290,95,14,6),cave(285,-70,18,8),cave(300,-285,16,6)],0)
BIG=np.max([cave(-222,-326,34,1.),cave(-58,-388,46,1.)],0); op=np.max([cave(-222,-326,32,.88),cave(-58,-388,44,.86),cave(240,274,9,.30),cave(238,288,20,.20),cave(275,166,11,.5),cave(290,95,14,.4),cave(285,-70,18,.5),cave(300,-285,16,.5)],0); u_=np.arange(len(f))*st
HEAD=np.exp(-((u_-325)/88.)**6); MID=np.exp(-((u_-612)/66.)**6); BROCK=[np.array(a['ring']).round(1).tolist() for a in json.load(open(os.path.expanduser('~/.cache/msa-diorama/osmx/tour-127336.json')))['areas'] if a['osm'] in('way/1171727240','way/1172133454')]; h0=np.array(rel.at(*(f+n*26).T))-sea; BARE=np.clip(1.25*np.exp(-((u_-1110)/330.)**6),0,1)*(f[:,1]<-250); BARE=gaussian_filter1d(np.where((f[:,0]>-45)&(f[:,1]>-470)&(f[:,0]<40),.55,BARE),8); ROCK=16+15*BARE+2.4*np.sin(u_/39.)+1.6*np.sin(u_/17.+1)   # bare rock stands this high over the water, turf leans back above it
mt=np.clip(1-ROCK/np.maximum(h0,1),0,.74); mt=np.where(f[:,1]<-250,mt,np.minimum(mt,np.where(f[:,0]>200,np.interp(f[:,1],[-250,-60,60,260],[.6,.42,.30,.12]),.4))); mt=np.where(op>.2,np.minimum(mt,.97-op),mt); mt=gaussian_filter1d(mt,3); mt=mt*(1-BIG)+.07*BIG; mt=mt*(1-HEAD)+.22*HEAD; mt=mt*(1-MID)+.05*MID
fo=np.clip(.9*ROCK*np.clip(mt/.2,.5,1)+.55*mt*h0,8,32)+2.*np.sin(u_/47.); fo=np.maximum(fo,30*BARE); fo=gaussian_filter1d(fo,4); fo=fo*(1-BIG)+4.*BIG; fo=fo*(1-HEAD)+10*HEAD; fo=fo*(1-MID)+8*MID; FL=LineString(f)
for i_ in range(len(f)):   # a narrow neck leaves room for the other shore
    while fo[i_]>5 and FL.distance(Point(f[i_]+n[i_]*(fo[i_]+9)))<.97*(fo[i_]+9): fo[i_]-=.5
fo=gaussian_filter1d(np.min([np.roll(fo,q_) for q_ in range(-3,4)],0),3)
for _ in range(60):   # where the shore turns sharply the crest would cross itself
    c_=f+n*fo[:,None]; tight=(np.gradient(c_,axis=0)*t).sum(1)<.45*st; tight=np.convolve(tight,np.ones(9),'same')>0
    if not tight.any(): break
    fo=gaussian_filter1d(np.where(tight,np.maximum(fo*.9,4),fo),1.5)
print('crest',round(fo.min(),1),round(fo.max(),1),LineString(f+n*fo[:,None]).is_simple)
h=np.array([rel.at(*(f.T+n.T*(fo+k))) for k in(5,13,22)]); top=gaussian_filter1d(np.minimum(np.maximum(h[0],sea+.9*(h[1]-sea)),np.minimum(h[1],h[2]))+.5,7/st); top=np.maximum(top,sea+7+16*HEAD+6.5*MID); top=gaussian_filter1d(top,3); fade=np.clip(np.minimum(np.arange(len(f)),np.arange(len(f))[::-1])*st/50,0.25,1); top=sea+(top-sea)*fade
bk=18+24*np.clip(hol/12,0,1); bk=np.where((f[:,1]<-440)&(f[:,0]>-70),62,bk); FL=LineString(f)
for i_ in range(len(f)):   # on a headland the two strips meet half way
    while bk[i_]>4 and FL.distance(Point(f[i_]+n[i_]*(fo[i_]+bk[i_])))<.985*(fo[i_]+bk[i_]): bk[i_]-=1.
bk=np.minimum(bk,np.min([np.roll(bk,q_) for q_ in range(-2,3)],0)+4); print('back',bk.min(),np.median(bk),bk.max())
c=f+n*fo[:,None]; k=slice(None,None,4); P=np.c_[c,top,np.full(len(f),sea-.8),.12+0*top,fo,hol][k].round(2); print(len(P),P[:,2].min(),P[:,2].max())
put(sid,0,0,dict(id='udo-cliff',name='우도봉 절벽',make='bluff',z=0,r=60,keep=1,clear=False,note='발치는 지도의 해안선, 윗면 높이는 30 m 표고 자료. 검멀레동굴은 해변 남서쪽 끝, 동안경굴은 그 남쪽 절벽에 두었다. 동안경굴 입구는 폭 8 m, 높이 11 m, 검멀레동굴 입구는 폭 9 m, 높이 3 m 를 따랐고 다른 해식동굴의 자리는 사진과 해안선의 만입으로 잡았다. 파인 깊이와 층의 두께는 추정. 밭 돌담은 지도에 담이 없는 곳도 밭 가장자리를 따라 둘렀다',args=dict(path=P.tolist(),cell=2.7,rows=31,skirt=.5,arch=op[k].round(2).tolist(),back=bk[k].round(1).tolist(),hold=True,seed=31,rough=1.15,bed=1.15,dip=.035,tilt=[.09,-.285],bare=(9+ROCK*np.clip(BARE,.25,1)*(1-BIG)+30*BIG)[k].round(1).tolist(),rust=[[262,212,62,15],[222,262,52,14],[288,168,46,20]],mat='tuffbed',mantle=mt[k].round(2).tolist(),surf=0.,lace=1.5,rock=BROCK,dry=[[248,262,32],[262,318,34],[300,332,30]])))
h_=lambda P:[[x,y,round(sea+v,2)] for x,y,v in P]
put(sid,0,0,dict(id='udo-heap',name='',make='talus',z=0,r=40,keep=1,clear=False,note='동쪽 만 안의 풀 덮인 무더기와 바위 부스러기. 너비와 높이는 사진을 보고 추정',args=dict(ring=[[-77,-384],[-82,-400],[-79,-418],[-71,-434],[-66,-452],[-60,-470],[-46,-472],[-30,-462],[-18,-446],[-8,-420],[-4,-392],[-8,-372],[-26,-356],[-48,-354],[-68,-366]],tops=h_([(-79,-386,-.8),(-83,-402,-1.),(-80,-420,-1.),(-71,-437,-1.),(-66,-455,-1.),(-60,-470,-1.),(-60,-395,8),(-56,-416,7),(-50,-436,8),(-44,-455,10),(-40,-396,18),(-34,-418,17),(-28,-440,18),(-24,-380,25),(-12,-400,27),(-14,-430,24),(-40,-366,20),(-62,-372,9)]),cell=2.,turf=round(sea+8.5,2),rough=.55,gloom=[[-30,-364,34],[-66,-372,22]],blocks=[[[[-84,-384],[-86,-420],[-74,-440],[-62,-474],[-48,-470],[-44,-430],[-50,-392]],230,.7,3.6,round(sea+10,1)],[[[-52,-470],[-58,-440],[-30,-432],[-22,-462]],16,2.6,6.5,round(sea+20,1)],[[[-50,-440],[-50,-390],[-14,-380],[-14,-436]],26,.6,2.2,round(sea+30,1)]],foam=[[[-79,-386],[-83,-402],[-80,-420],[-72,-436],[-67,-454],[-61,-469]],.9,round(sea+.12,2)],seed=9)))
ml=[i for i in range(len(f)) if -206<f[i,0]<-118 and f[i,1]<-400]; ml=ml[::3]; inn=[(f[i]+n[i]*5).round(1).tolist() for i in ml]; out=[(f[i]-n[i]*(4.5+2.5*np.sin(i*.35))).round(1).tolist() for i in ml]
put(sid,0,0,dict(id='udo-shelf',name='',make='talus',z=0,r=40,keep=1,clear=False,note='가운데 곶 밑의 너럭바위와 동남쪽으로 뻗은 바위 줄기. 외곽은 지도의 해안선, 높이는 추정',args=dict(ring=out+[[-122,-452],[-118,-464],[-112,-475],[-108,-470],[-108,-455],[-107,-440],[-103,-424],[-98,-412]]+inn[::-1],tops=h_([(*p,-.3) for p in out]+[(*p,5.2) for p in inn]+[(-122,-453,-.2),(-112,-476,-.3),(-107,-470,-.3),(-106,-455,-.2),(-103,-440,-.2),(-97,-420,0),(-115,-462,2.0),(-114,-450,3.6),(-115,-438,5.6),(-110,-426,6.5)]),cell=1.7,rough=.34,blocks=[[out+inn[::-1],30,.5,2.,round(sea+4,1)]],foam=[out+[[-122,-452],[-118,-464],[-112,-475]],1.5,round(sea+.12,2)],seed=4)))
put(sid,192,-156,dict(id='udo-light',name='우도등대',make='harbour',r=10,flat=14,turn=-90,note='높이 16 m 는 확인하지 못한 값',args=dict(h=16.,sides=20,r=2.2,house=False)))
put(sid,181,-178,dict(id='udo-light-old',name='',make='harbour',r=7,turn=-90,clear=False,note='1906년에 불을 켠 옛 등탑. 자리와 크기 추정',args=dict(h=7.5,sides=16,r=1.6,house=False)))
hull=Polygon(np.r_[f,[[380,700],[-700,700]]]).buffer(1.); rocks=[np.array(p.buffer(4.5).simplify(1.5).exterior.coords).round(1).tolist()[:-1] for p in getattr(E0.difference(hull).difference(beach.buffer(3)).buffer(-.8).buffer(1.6),'geoms',[]) if p.area>9 and p.centroid.x>-470]; print('reefs',len(rocks))
in2=(np.hypot(f[:,0]-240,f[:,1]-280)<26)&(hol>2.); HOLE=Polygon(np.r_[f[in2]-n[in2]*2,(f+n*(hol-1.2)[:,None])[in2][::-1]]).buffer(0); B=E0.buffer(4.).intersection(beach.buffer(18)).difference(hull.buffer(-7.)).union(HOLE.buffer(5.)).simplify(.4); SHORE=E0.intersection(beach.buffer(4)).difference(hull.buffer(2.)).buffer(-1.5); SHORE=np.array((SHORE if SHORE.geom_type=='Polygon' else max(SHORE.geoms,key=lambda g:g.area)).exterior.coords).round(1).tolist(); ROCKS=lambda x,y,r:np.array(max(getattr(Point(x,y).buffer(r).difference(hull.buffer(1.5)),'geoms',[Point(x,y).buffer(r).difference(hull.buffer(1.5))]),key=lambda g:g.area).exterior.coords).round(1).tolist(); B=B if B.geom_type=='Polygon' else max(B.geoms,key=lambda g:g.area); B=np.array(B.exterior.coords).round(1).tolist()[:-1]
sk=slice(286,424); SK=E0.buffer(1.5).intersection(LineString(f[sk]).buffer(24)).difference(hull.buffer(-6.)).buffer(-.4).buffer(.8).simplify(.3); SK=SK if SK.geom_type=='Polygon' else max(SK.geoms,key=lambda g:g.area);
from shapely.ops import linemerge
ED=SK.exterior.difference(hull.buffer(.8)); ED=linemerge(ED) if ED.geom_type!='LineString' else ED; FR=[np.array([g.interpolate(t).coords[0] for t in np.arange(0,g.length,3.)]).round(1).tolist() for g in getattr(ED,'geoms',[ED]) if g.length>24]; print('skirt',round(SK.area),[len(v) for v in FR])
oo=[SK.exterior.interpolate(t).coords[0] for t in np.arange(0,SK.exterior.length,7.)]; oo=[p for p in oo if hull.distance(Point(p))>.9]; ii=[(f[i]+n[i]*5.5) for i in range(286,424,3)]
put(sid,0,0,dict(id='udo-skirt',name='',make='talus',z=0,r=60,keep=1,clear=False,note='남쪽 벼랑 밑의 너럭바위. 외곽은 지도의 해안선, 높이는 추정',args=dict(ring=np.array(SK.exterior.coords).round(1).tolist()[:-1],tops=h_([(round(a,1),round(b_,1),-.5) for a,b_ in oo]+[(round(float(a),1),round(float(b_),1),3.4) for a,b_ in ii]),cell=1.9,rough=.42,blocks=[[np.array(SK.exterior.coords).round(1).tolist()[:-1],60,.6,2.8,round(sea+4,1)]],foam=[FR,1.5,round(sea+.12,2)],seed=6)))
POND=land.ring(next(a['ring'] for a in d['areas'] if a['osm'].endswith('7193'))).round(1).tolist(); PZ=float(np.median(rel.raw(*np.array(POND).T)))-z0; print('pond',PZ+z0)
band=lambda a0,a1,x0,x1:(np.r_[(f+n*a0)[(f[:,0]>x0)&(f[:,0]<x1)],(f+n*a1)[(f[:,0]>x0)&(f[:,0]<x1)][::-1]]).round(1)[::4].tolist()
rg=np.random.default_rng(8); LAND=hull.buffer(-22).difference(Polygon([(-75,-600),(-75,-250),(60,-235),(185,-215),(400,-215),(400,-600)])); clr=unary_union([Point(192,-156).buffer(26),Point(181,-178).buffer(12),Polygon(POND).buffer(8)])
def pat(x,y,a,b,t): u=np.arange(20)/20*2*np.pi; return np.c_[x+a*np.cos(u)*(1+.2*np.sin(3*u+t))*np.cos(t)-b*np.sin(u)*np.sin(t),y+a*np.cos(u)*(1+.2*np.sin(3*u+t))*np.sin(t)+b*np.sin(u)*np.cos(t)].round(1).tolist()
def clumps(m,size,num,scale):   # thickets in the hollows of the hill
    o=[]
    while len(o)<m:
        x,y=rg.uniform(-400,340),rg.uniform(-560,140); k=rg.uniform(*size)
        if not LAND.contains(Point(x,y)) or clr.distance(Point(x,y))<k+4: continue
        o.append([pat(x,y,k*1.6,k,rg.uniform(0,3)),int(num*(k/np.mean(size))**1.4)+2,round(scale*rg.uniform(.8,1.25),2),'needleleaved' if rg.random()<.35 else 'broadleaved',1.6])
    return o
in_=np.where(hol>1.5,fo+1.5,fo*.66); m_=(f[:,0]>-420)&(f[:,0]<400)&~((f[:,0]>-84)&(f[:,1]<-215)); brow_=lambda m_:np.r_[(f+n*in_[:,None])[m_],(f+n*(fo+3.5)[:,None])[m_][::-1]].round(1)[::4].tolist(); w1=m_&(f[:,1]<-215); w2=m_&(f[:,1]>=-215)&(f[:,0]>0); brow,brow2=brow_(w1),brow_(w2)
from shapely.ops import nearest_points
safe=Polygon(np.r_[c,[[380,700],[-700,700]]]).buffer(0); safe=(safe if safe.geom_type=='Polygon' else max(safe.geoms,key=lambda g:g.area)).buffer(-4.5); W_=LineString(land.ring(next(p['line'] for p in d['paths'] if p['osm']=='way/243101780')))
WALK=np.array([W_.interpolate(t).coords[0] for t in np.arange(0,W_.length,4.)]); WALK=np.array([q if safe.contains(Point(q)) else nearest_points(safe,Point(q))[0].coords[0] for q in WALK]); WALK=gaussian_filter1d(WALK,1.2,axis=0,mode='nearest').round(1).tolist()   # the walk keeps off the edge of the cliff
TUS=[(150,-215,42,20,.6),(228,-120,34,16,1.2),(214,-30,40,14,1.5),(120,-150,30,16,.2),(-40,-330,46,18,.2),(-200,-255,40,18,2.6),(60,-330,44,20,.9),(236,-220,34,18,.7)]
x_=json.load(open(os.path.expanduser('~/.cache/msa-diorama/osmx/tour-127336.json'))); BOX=box(-494,-494,494,494); have=[LineString(l['line']).buffer(3.) for l in x_['lines'] if l['kind'] in('wall','fence','cliff') and len(l['line'])>1]+[LineString(land.ring(p['line'])).buffer(3.6) for p in d['paths'] if len(p['line'])>3]; FIELD=[]
for a_ in x_['areas']:   # every field of the island is closed by a wall of lava stones
    if a_['kind']!='farmland' or 'ring' not in a_ or not BOX.contains(Point(np.mean(a_['ring'],0))): continue
    g_=Polygon(a_['ring']).buffer(0).exterior.simplify(.5).intersection(BOX).difference(unary_union(have))
    for l_ in getattr(g_,'geoms',[g_]):
        if l_.is_empty or l_.geom_type!='LineString' or l_.length<9: continue
        gate=rg.uniform(.3,.7)*l_.length; p_=[substring(l_,0,gate-1.4),substring(l_,gate+1.4,l_.length)] if l_.length>45 else [l_]; FIELD+=[np.array(w_.coords).round(1).tolist() for w_ in p_ if w_.length>4]; have.append(l_.buffer(2.6))
print('field walls',len(FIELD),round(sum(LineString(w_).length for w_ in FIELD)))
dump(dict(main=dict(at=[245,-70],r=120,h=60),view=[-235,-585,sea+111,-235+268*np.sin(np.radians(27)),-585+268*np.cos(np.radians(27)),sea],deep=dict(z=round(sea,2),shoals=[[305,262,80,.95],[335,150,64,.8],[318,70,40,.6]]),front=44,dist=400,rises=[.09,.16,.25],coast=True,hill=True,rise=RISE,infill=False,towers=False,low=True,pine=.6,rim=[[0,-560,130],[150,-560,110]],height={'way/1300180850':4},
 grass=[[190,-150,125],[205,20,110],[190,150,90],[120,-330,120],[60,-420,120],[-120,-330,90],[250,-330,90],[170,-470,80],[-250,-330,90],[60,-80,60],[300,-255,80],[20,-545,75],[85,-505,70],[50,-470,60],[110,-470,60],[0,-500,55],[240,-400,70],[-235,-190,70],[-75,-520,60],[320,-120,60],[300,440,95],[175,455,90],[440,415,80],[-350,10,90],[-350,-150,70],[-455,300,60],[-440,100,60],[-310,280,80],[-235,120,60]],
 floors=[[POND,round(PZ,1),24,1]],
 reef=rocks,reefs=dict(cell=2.4,mat='tuffbed'),beds=[dict(ring=B,mat='blacksand',low=-1.2,cell=1.8,swell=.18,shore=[round(sea-1.45,2),3.2])],
 stones=[[SHORE,60,.4,1.2,'tuff'],[ROCKS(249,258,14),60,.7,3.2,'tuff'],[ROCKS(318,322,12),46,.6,2.4,'tuff']]+[[r,int(min(50,Polygon(r).area/25)),  .8,3.,'tuff'] for r in rocks[:14]],
 meadow=True,walling='lava',walls=FIELD,tufts=[dict(line=WALK,n=13,reach=7.,size=.5,dry=.3),dict(line='way/242803892',n=12,reach=7.,size=.55,dry=.4),dict(line='way/242803898',n=12,reach=7.,size=.55,dry=.4)],
 scrub=clumps(44,(8,21),70,.33)+clumps(60,(3,8),16,.2)+[[brow,2100,.26,'broadleaved',9],[brow2,2300,.26,'broadleaved',9],[[[120,-260],[215,-120],[205,40],[190,200],[150,200],[165,0],[110,-160]],420,.2,'broadleaved',1.5]],
 skip=['way/243101780'],trails=[dict(line=WALK,w=2.,mat='duff',up=.14),dict(line='way/242803892',w=2.,mat='bark',rail=1.05,rails='bark'),dict(line='way/242803898',w=2.,mat='bark',rail=1.05,rails='bark')]),f'sites/{sid}.json')
