"""Lotte World (tour-126498): writes the landmark lines, the region and the site. Heights from the ground at the foot of Lotte World Tower; the castle's own ground is -2.0"""
import json,sys,os,numpy as np,shapely
from shapely.geometry import Polygon,LineString,Point
from shapely.ops import unary_union
from scipy.ndimage import minimum_filter,gaussian_filter
import land
from shapely.geometry import box as box_
SITE='tour-126498'; O=(186.,-267.5); ZERO=12.14; TOP=-2.
d=json.load(open(f'../../public/dioramas/tours/{SITE}.json')); xy=lambda r:np.array(r,float).reshape(-1,2)*[1,-1]; r1=lambda P,n=1:[[round(float(a),n),round(float(b),n)] for a,b in np.asarray(P)[:,:2]]
way={p['osm']:xy(p['line']) for p in d['paths']}; B={b['osm']:xy(b['ring']) for b in d['buildings']}
face=float(np.degrees(np.arctan2(.8786,-.4775)))     # where the front of the castle looks
# ---------------------------------------------------------------- water and island
w=next(a for a in d['areas'] if a['osm']=='relation/9856886' and a.get('holes')); LAKE=Polygon(xy(w['ring'])).buffer(0); LAKE=unary_union([LAKE,Polygon([(33.9,-447.5),(34.3,-450.5),(33.9,-454.1),(48.5,-458.3),(63.1,-461.1),(77.6,-462.9),(92.1,-462.9),(111.9,-461.9),(122.8,-460.3),(132.5,-457.),(161.6,-447.8),(150.,-440.),(50.,-440.)])]).buffer(.3).buffer(-.3); H0,H1=[xy(h) for h in w['holes']]; op=lambda q:[tuple(p) for p in(q[:-1] if np.allclose(q[0],q[-1]) else q)]
pier=Polygon([(261.2,-201),(287,-201),(287,-238.),(272,-240.4),(261.2,-233.2)]); OUT=[p for p in op(H0) if not pier.buffer(.3).contains(Point(p))]; ISLET=op(H1)
at=lambda q:int(np.argmin([np.hypot(a[0]-q[0],a[1]-q[1]) for a in OUT]))
q0,q1=(at((182.9,-224.9)),at((140.4,-235.5))); qs=LineString([OUT[(q0+i)%len(OUT)] for i in range((q1-q0)%len(OUT)+1)]) if (q1-q0)%len(OUT)<(q0-q1)%len(OUT) else LineString([OUT[(q1+i)%len(OUT)] for i in range((q0-q1)%len(OUT)+1)])
P_=Polygon(OUT).buffer(0); near_=qs.buffer(7.); R_=P_.buffer(-4.).buffer(8.).buffer(-4.).intersection(P_.buffer(1.5)); G_=unary_union([R_.difference(near_),P_.intersection(near_)]).buffer(.05).buffer(-.05); G_=max(G_.geoms,key=lambda g:g.area) if hasattr(G_,'geoms') else G_; RG=[tuple(c) for c in np.array(G_.simplify(.35).exterior.coords)[:-1]]
keep=[p for p in qs.coords]; RG=[p for p in RG if min(np.hypot(p[0]-k[0],p[1]-k[1]) for k in keep)>.6 and qs.distance(Point(p))>.3]; i0=int(np.argmin([np.hypot(p[0]-keep[-1][0],p[1]-keep[-1][1]) for p in RG])); cand=[keep+RG[i0:]+RG[:i0],keep+RG[i0::-1]+RG[:i0:-1]]; OUT=max([c for c in cand if Polygon(c).is_valid],key=lambda c:Polygon(c).area); print('island',len(OUT),round(P_.area),round(Polygon(OUT).area)); quay=(0,len(keep)-1)
SPANS=[[(157.2,-262.6),(164.6,-264.2),5.2],[(159.4,-283.2),(166.4,-280.),4.2],[(197.6,-284.4),(201.9,-292.6),7.2],[(208.2,-259.2),(216.6,-255.2),4.4],[(194.,-243.9),(194.2,-238.2),4.]]
WALKS=[['way',5.,r1(way[f'way/{i}'])] for i in(714737981,714737974,714737975,714737983,714737984,714737987,714737991,714737976)]+[['area',0,[(222,-246),(247,-249),(250,-262),(246,-300),(236,-318),(214,-298),(222,-280)]],['area',0,[(176,-294),(216,-291),(229,-311),(212,-318),(186,-322),(170,-306)]]]
BEDS=[[(183.6,-248.6),(189.5,-247.2),(193.6,-250.8),(194.2,-257.),(190.6,-262.6),(186.,-262.8),(182.8,-257.6)],[(196.2,-270.6),(199.8,-268.2),(200.6,-271.4),(198.6,-277.4),(195.6,-278.8)]]
ISLE=unary_union([Polygon(OUT).buffer(0),Polygon(ISLET).buffer(0)]); WATERS=LAKE.difference(ISLE)
# ---------------------------------------------------------------- heights
rel=land.Relief(d['origin']['lat'],d['origin']['lon'],450.); rel.rest(ZERO); ax=np.arange(-450,451,12.); E,N=np.meshgrid(ax,ax,indexing='ij'); low=gaussian_filter(np.clip(minimum_filter(rel.at(E,N),9),0,4.5),1.5); dist=shapely.distance(shapely.points(E,N),LAKE); sm=lambda v:(lambda w:w*w*(3-2*w))(np.clip(v,0,1))
hb=Polygon(B['way/26281660']).buffer(0)
from scipy.spatial import cKDTree
rd=next(json.loads(l.strip().rstrip(',')) for l in open('landmarks.json') if '"id": "lotte-roads"' in l); t_=json.load(open('regions/lotte-tower.json'))['origin']; o_=d['origin']; sh_=np.array([(t_['lon']-o_['lon'])*111320*np.cos(np.radians(o_['lat'])),(t_['lat']-o_['lat'])*110574]); RQ=np.concatenate([np.array(LineString([(a[0],a[1],a[2]) for a in l[3]]).segmentize(6.).coords) for l in rd['args']['lines'] if len(l[3])>1]); RQ[:,:2]+=sh_; D_,J_=cKDTree(RQ[:,:2]).query(np.c_[E.ravel(),N.ravel()],k=10); w_=1/(D_**2+20.); rz=((RQ[J_,2]*w_).sum(1)/w_.sum(1)).reshape(E.shape); by=1-sm((D_[:,0].reshape(E.shape)-45)/70); low=low*(1-by)+(rz-.35)*by; by=1-sm((shapely.distance(shapely.points(E,N),Polygon(B['way/73533847']))-4)/22); low=low*(1-by)+np.minimum(low,2.2)*by
# the streets that have heights lie on the ground; the open-air stage sits lower
by=1-sm((shapely.distance(shapely.points(E,N),Polygon([(184.,-82.1),(221.5,-70.5),(225.5,-65.5),(218.,-41.),(208.,-37.)]))-2)/12); low=low*(1-by)+np.clip(low,4.6,4.8)*by       # level ground round the theatre and its forecourt
Zg=np.where(dist<=0,-7.6,np.where(dist<14,-5.6,-5.4+(low+5.4)*sm((dist-14)/30)))
from scipy.ndimage import maximum_filter
FAR_=np.array(LAKE.buffer(56.,join_style=1).intersection(box_(-60,-600,330,-447.5)).buffer(-.1).simplify(.5).exterior.coords)[:-1]; X_,Y_=np.meshgrid(np.arange(-100,381,20.),np.arange(-620,-379,20.)); HF=maximum_filter(land.edge_z(rel,450.,X_,np.minimum(Y_,-505.)),3)+.25       # bank outside the square
pins=[[float(ax[i]),float(ax[j]),round(float(Zg[i,j]),2)] for i in range(len(ax)) for j in range(len(ax))]
# ---------------------------------------------------------------- trees
rng=np.random.default_rng(3); TR=[]; cell={}
def grow(area,n,gap,conifer,size,z=None,tries=14):
    x0,y0,x1,y1=area.bounds; P=np.c_[rng.uniform(x0,x1,n*tries),rng.uniform(y0,y1,n*tries)]; P=P[shapely.contains_xy(area,P[:,0],P[:,1])]; k=0
    for x,y in P:
        a,b=int(x//8),int(y//8)
        if any(np.hypot(x-u,y-v)<gap for i in(-1,0,1) for j in(-1,0,1) for u,v in cell.get((a+i,b+j),())): continue
        cell.setdefault((a,b),[]).append((x,y)); TR.append([round(float(x),1),round(float(y),1),'needleleaved' if rng.random()<conifer else 'broadleaved',round(float(rng.uniform(*size)),2)]+([] if z is None else [z])); k+=1
        if k==n: break
    return k
paths=unary_union([LineString(q).buffer(2.3) for k,q in way.items() if len(q)>1]); houses=unary_union([Polygon(q).buffer(3) for k,q in B.items() if Polygon(q).is_valid]); park=unary_union([Polygon(xy(a['ring'])).buffer(0) for a in d['areas'] if a['osm']=='way/73533846'])
ring=LineString(OUT+[OUT[0]]); ramp=ring.difference(LineString([OUT[(quay[0]+i)%len(OUT)] for i in range((quay[1]-quay[0])%len(OUT)+1)]).buffer(.1)); OI=Polygon(OUT).buffer(0); ways=unary_union([LineString(q).buffer(w/2+.8) if k=='way' else Polygon(q) for k,w,q in WALKS]); brid=unary_union([LineString([a,b]).buffer(w/2+1.5) for a,b,w in SPANS]+[LineString(way['way/72098102']).buffer(5),LineString([(143.1,-192.2),(132.7,-172.7),(127.2,-158.9),(123.4,-148.2),(110.,-106.)]).buffer(8.5),LineString(way['way/72098105']).buffer(4),LineString(way['way/72098104']).buffer(4)])
n1=grow(OI.intersection(ramp.buffer(10.)).difference(ramp.buffer(3.4)).difference(unary_union([ways,brid])),150,4.4,.12,(.55,.95),TOP-.1); n2=grow(OI.difference(unary_union([ramp.buffer(9.5),ways.buffer(1),brid,Polygon(ISLET).buffer(7)])),130,5.6,.15,(.6,1.),TOP)
n3=sum(grow(Polygon(q).buffer(-1.),k,2.2,0.,(.45,.75),TOP+.2) for q,k in zip(BEDS,(9,6)))
k3=n3; n3+=grow(unary_union([Polygon(q).buffer(0) for k,w,q in WALKS if k=='area']).buffer(-3.5).difference(LineString([(190,-268),(226,-376)]).buffer(17)),12,8.5,.1,(.6,.9),TOP+.45); TUBS=[t[:2] for t in TR[-(n3-k3):]]
n4=grow(park.difference(unary_union([LAKE.buffer(7.4),paths.buffer(-.9),houses,brid])),1500,3.9,.14,(.95,1.6)); n4+=grow(park.intersection(LAKE.buffer(2.7)).difference(unary_union([LAKE.buffer(.7),brid])),150,4.6,.0,(.6,1.),-5.5); print('trees',n1,n2,n3,n4)
jam=unary_union([LineString(way[k]) for k in('way/1142111577','way/1485643872')]); own=unary_union([hb.buffer(1.5)]+[Polygon(B[k]).buffer(2) for k in('way/714738005','way/714738008','way/636503308','way/73533847')]+[LineString([(109,-104),(123.4,-148.2)]).buffer(8.5)])
n5=grow(jam.buffer(10.5).difference(jam.buffer(6.2)).difference(unary_union([own,LAKE.buffer(6)])).intersection(shapely.box(-300,-170,330,0)),190,5.6,.0,(1.05,1.4))                # rows along the road between the hall and the lake
n5+=grow(jam.buffer(19.).difference(jam.buffer(11.5)).difference(unary_union([own.buffer(1.5),LAKE.buffer(40)])).intersection(shapely.box(-90,-140,175,-60)),70,6.,.0,(1.2,1.55))
n6=grow(Polygon([(226,-72),(250,-58),(262,-34),(256,-14),(246,-12),(232,-46)]),34,4.,.5,(.8,1.3),None); n7=grow(Polygon([(133.5,83.),(150.8,88.3),(141.9,107.),(131.,115.),(112.,113.6),(118.5,96.)]).buffer(-1.).difference(Polygon([(136.4,90.4),(143.,93.),(139.,100.5),(128.4,101.4)]).buffer(1.)),22,3.2,0.,(.4,.55),69.9); print('street',n5,n6,n7)
li=Polygon(ISLET).buffer(-1.5).exterior; sp=unary_union([LineString([a,b]).buffer(w/2+1.) for a,b,w in SPANS]+[Polygon(q).buffer(.6) for q in BEDS]+[LineString([(175.3,-246.2),(178,-250.9)]).buffer(6.)]); LAMPS=[p for p in(li.interpolate(u) for u in np.arange(4,li.length,11.)) if not sp.contains(p)]; sq=unary_union([Polygon(q).buffer(0) for k,w,q in WALKS if k=='area']).buffer(-1.6); LAMPS+=[p for g in(sq.geoms if hasattr(sq,'geoms') else [sq]) for p in(g.exterior.interpolate(u) for u in np.arange(6,g.exterior.length,17.))]; LAMPS=r1([(p.x,p.y) for p in LAMPS])
# ---------------------------------------------------------------- models
def e(id,name,make,at,**k): a=dict(id=id,name=name,make=make); a['from']=[SITE,*at]; a['face']=round(k.pop('face',-90),2); a['args']=k.pop('args',{}); a.update(k); return a
LM=[e('isle-castle','매직캐슬','islecastle',O,face=face,z=TOP,r=150,clear=False,skip=['way/714737958','relation/9932996']),
    e('isle-ground','','isleground',O,z=0.,r=150,clear=False,args=dict(outer=r1(OUT),islet=r1(ISLET),walks=WALKS,quay=quay,spans=SPANS,beds=BEDS,tubs=TUBS,lamps=LAMPS)),
    e('isle-lake','','lakesheet',(0.,0.),z=0.,r=10,beyond=20,clear=False,args=dict(rings=[r1(np.array(LAKE.buffer(.5).simplify(.15).exterior.coords)[:-1],2)],holes=[r1(np.array(ISLE_.buffer(-.4).exterior.coords)[:-1],2) for ISLE_ in(Polygon(OUT).buffer(0),Polygon(ISLET).buffer(0))],level=-6.08)),
    e('isle-farbank','','outerbank',(0.,0.),z=0.,r=10,beyond=60,clear=False,args=dict(ring=r1(FAR_,2),lake=r1(np.array(LAKE.buffer(12.).simplify(.3).exterior.coords)[:-1],2),heights=[[round(float(q),1) for q in row] for row in HF],step=[20.,20.],origin=[-100.,-620.],foot=-5.75)),
    e('isle-shore','','lakeshore',(0.,0.),z=0.,r=10,beyond=20,clear=False,args=dict(lake=r1(np.array(LAKE.simplify(.1).exterior.coords)[:-1],2)))]
SK=['way/26281660','way/606461832','way/714738005','way/714738008','way/636503308']
LM+=[e('lwp-hall','롯데월드 어드벤처','lwhall',(20.,-40.),z=0.,r=330,clear=False,skip=SK),
     e('lwp-hotel','','lwhotel',(170.6,9.),z=0.,r=300,clear=False),
     e('lwp-store','','lwstore',(60.,20.),z=0.,r=260,clear=False),
     e('lwp-theatre','','lwtheatre',(180.,-66.),z=0.,r=250,clear=False),
     e('lwp-bridge','','lwbridge',(142.,-180.),z=0.,r=220,clear=False),
     e('lwp-tent','서울놀이마당','lwtent',(26.,-212.),z=0.,r=45,clear=False,skip=['way/73533847']),
     e('lwp-stage','','hall',(5.2,-190.6),face=-51,clear=False,args=dict(spec=dict(w=15.,d=8.4,nx=5,ny=3,roof='pal',steps=0,col=3.4,base=.9,over=1.6,front='O',back='W',side='W'))),
     e('lwp-twins','','lwtwins',(392.,176.),z=.6,r=120,beyond=20,clear=False,skip=['way/1417968061','way/503503952','way/1423917781','way/1459210410'])]
# r orders the close-up models: few of them are held at once, so sheets without one stay out of the way and the castle, its island, the bridge and the hall come first
for l in LM[1:]: l['for']=[SITE]   # the tower next door has its own lake
gone=[k for k,q in B.items() if ISLE.buffer(8).contains(Point(q.mean(0)))]
region={"name":"롯데월드","origin":{"lat":rel.lat,"lon":rel.lon},"zones":[r1(ISLET)],"only":["-"],"skip":gone+[k for k,q in way.items() if ISLE.buffer(2).contains(LineString(q))]+['way/72098102','way/72098104','way/72098105'],"style":"gung","soil":False,"face":-90,"pins":pins}
SITE_={"main":"isle-castle","infill":False,"zero":ZERO,"without":["lotte-lake","lotte-lakebank","lotte-isletip","lotte-neighbours"],"view":[226.,-376.,27.,178.,-228.,15.],"hour":15.2,"plant":TR,"trees":3000,"clear":[[190.,-268.,120.]],"river":-6.3,"river_to":900,"pondtone":[.1,.25,.27],"level":True,"lay":[[r1(LAKE.buffer(16).simplify(1.).intersection(box_(-60,-600,330,-400)).exterior.coords[:-1]),ZERO-6.9,30.]],"floors":[[r1(LAKE.simplify(.5).exterior.coords[:-1]),-6.2,2.]]}
PARTS={
"islecastle":["매직캐슬","","Magic Castle","매직아일랜드 한가운데에 있는 성입니다. 정문은 본관에서 건너오는 다리를 마주 봅니다.","The castle in the middle of Magic Island. Its main gate faces the bridge from the main building."],
"islekeep":["가운데 탑","","The Keep","돌로 쌓은 몸체 위에 나무 뼈대를 드러낸 층이 있고, 그 위로 크고 작은 탑이 모여 있습니다. 성에서 가장 높은 곳입니다.","A half-timbered storey sits on the stone shaft, with a cluster of turrets above it. This is the highest part of the castle."],
"islecone":["날개 달린 말 장식 탑","","Winged Horse Tower","푸른 원뿔 지붕 꼭대기에 날개 달린 금빛 말이 있습니다.","A gilded winged horse stands on the tip of the blue conical roof."],
"lwroof":["유리 지붕","","Glass Vault","실내 놀이공원인 롯데월드 어드벤처를 덮은 둥근 유리 지붕입니다. 낮에는 이 지붕으로 햇빛이 들어옵니다.","The curved glass roof over Lotte World Adventure, the indoor park. Daylight enters the park through it."],
"lwfront":["호수 쪽 외벽","","Lakeside Front","흰 벽이 톱니처럼 꺾이며 이어지고, 꺾인 면마다 붉은 테를 두른 긴 창이 서 있습니다.","The white wall folds like the teeth of a saw, and tall red-framed windows stand on every fold."],
"lwtheatre":["샤롯데씨어터","","Charlotte Theater","뮤지컬 전용 극장입니다. 아치 창과 난간을 두른 베이지색 건물이 본관 동쪽에 붙어 있습니다.","A theatre built for musicals. The beige building with arched windows and balustrades adjoins the east end of the main building."],
"lwbridge":["매직아일랜드로 가는 다리","","Bridge to Magic Island","본관과 매직아일랜드를 잇는 보행교입니다. 섬 쪽 구간은 돌난간을 두른 아치 다리입니다.","The footbridge between the main building and Magic Island. On the island side it is an arched bridge with stone parapets."],
"lwbalcony":["다리의 원형 발코니","","Round Balcony","푸른 원뿔 지붕을 얹은 두 탑 사이로 둥근 발코니가 호수 쪽으로 나와 있습니다.","A round balcony projects towards the lake between two towers with blue conical roofs."],
"islemoat":["성을 두른 물길","","Moat","석촌호수의 물이 섬 안으로 들어와 성을 한 바퀴 돕니다. 작은 다리를 건너 섬의 다른 곳으로 갑니다.","Water from Seokchon Lake runs into the island and round the castle. Small bridges lead to the rest of the island."],
}
def parts():
    p='../../src/pages/place/tour3d/diorama/parts.json'; L=[l for l in open(p).read().rstrip().split('\n')[:-1] if not any(l.startswith(f'  "{k}":') for k in PARTS)]; L[-1]=L[-1].rstrip(',')+','; L+=[f'  {json.dumps(k)}: {json.dumps(v,ensure_ascii=False)}'+(',' if i<len(PARTS)-1 else '') for i,(k,v) in enumerate(PARTS.items())]; open(p,'w').write('\n'.join(L)+'\n}\n'); json.load(open(p))
def write():
    parts()
    p='landmarks.json'; L=[l for l in open(p).read().split('\n') if '"id": "magic-island"' not in l and '"id": "isle-' not in l and '"id": "lwp-' not in l]; i=len(L)-1-next(k for k,l in enumerate(L[::-1]) if l.strip()==']'); assert L[i].strip()==']'
    L[i-1]=L[i-1].rstrip(',')+','; L[i:i]=[json.dumps(l,ensure_ascii=False)+(',' if k<len(LM)-1 else '') for k,l in enumerate(LM)]; open(p,'w').write('\n'.join(L)); json.load(open(p)); json.dump(SITE_,open(f'sites/{SITE}.json','w'),ensure_ascii=False); json.dump(region,open('regions/lotte-world.json','w'),ensure_ascii=False)
if __name__=='__main__': write(); print('landmarks',len(LM),'quay',quay,'skipped',len(gone))
