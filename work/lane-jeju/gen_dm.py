"""writes the Dumulmeori pieces: landmarks.json (dumul-*) and sites/tour-128918.json. Run from scripts/diorama"""
import sys,os; S_=os.path.expanduser('~/.cache/msa-diorama/lane-jeju'); sys.path.insert(0,S_); from lib import *; sys.path.insert(0,os.getcwd()); import numpy as np, land
from shapely.geometry import LineString,Polygon,Point
sid='tour-128918'; G=np.array([139.4,86.2]); WL=-1.28; r1=lambda q,n=2:[[round(float(v),n) for v in p] for p in q]; q_=np.random.default_rng(3)
d=json.load(open(f'../../public/dioramas/tours/{sid}.json')); FLAT=[[0,4,34,-.18],[34,34,26,-.15],[60,48,20,-.15],[56,78,24,-.10],[76,110,24,0.],[104,108,24,0.],[132,94,26,0.],[150,112,20,0.],[176,172,30,.1],[200,225,30,.1],[30,80,30,.2],[-40,2,20,-.2]]
rl=land.Relief(d['origin']['lat'],d['origin']['lon'],450.,flat=FLAT); up=lambda x,y:float(rl.at(float(x),float(y)))
def drop(pre):
    L=open('landmarks.json').read().rstrip('\n').split('\n'); b=[l.rstrip(',') for l in L[1:-1] if not json.loads(l.rstrip(','))['id'].startswith(pre)]; open('landmarks.json','w').write('[\n'+',\n'.join(b)+'\n]\n')
drop('dumul')
def node(k,c,make,args={},name='',r=40,note='',turn=-90,z=None,**kw): put(sid,*c,dict(id='dumul-'+k,name=name,make=make,**({} if z is None else dict(z=round(float(z),3))),r=r,keep=1,clear=False,turn=turn,note=note,args=args,**kw))
loc=lambda q,c,z0:[[round(float(p[0]-c[0]),2),round(float(p[1]-c[1]),2),round(float(p[2]-z0),2),*[round(float(v),2) for v in p[3:]]] for p in q]
def along(line,step): l=LineString(line); n=max(1,round(l.length/step)); return [l.interpolate(l.length*i/n).coords[0] for i in range(n+1)]
# ---------------------------------------------------------------- the bay
BAY=[(77.7,43.4),(74.7,40.6),(75.2,45.5),(76.5,51),(72,54),(67,62),(66.5,68),(68,76),(71.5,83),(76,89.5),(82,94),(90,96),(97,95),(102,92),(104.5,87),(106,82),(107,78),(110,73.5),(116,70.5),(125,68.5),(137,66.5),(143,70),(147,77),(151,84)]
a=next(a for a in d['areas'] if a['osm']=='relation/48579'); R_=np.array(a['ring'],float).reshape(-1,2)*[1,-1]; ring=np.r_[R_[:72],np.array(BAY,float),R_[82:]]; P_=Polygon(ring).buffer(0); print('river',P_.geom_type,round(P_.area),'was',round(Polygon(R_).area))
ring=np.array((P_ if P_.geom_type=='Polygon' else max(P_.geoms,key=lambda g:g.area)).exterior.coords)[:-1]
# ---------------------------------------------------------------- trees
MH=.42; D=G+[-9.2,4.3]; P=np.array([-3.7,7.1]); Tm=np.array([64.3,52.8]); zG=up(*G)
node('zelkova',G,'greatzelkova',name='두물머리 느티나무',r=16,z=zG+MH-.05,note='자리와 높이, 줄기의 기울기는 위치가 기록된 사진들을 맞추어 재었다. 둘레 8.4 m, 수령 400년은 보호수 표지판')
node('zelkova2',D,'fantree',dict(h=13.4,w=12.2,girth=.62,fork=1.7,n=6,seed=4,low=.38),r=9,z=zG+MH-.15,note='큰 나무 서북쪽에 따로 선 느티나무. 자리와 높이는 사진에서')
node('photozone1',P,'fantree',dict(h=17.9,w=16.5,girth=.60,fork=3.0,n=6,lean=[-.07,.0],seed=6,low=.20,gap=1.9),r=10,note='액자 옆 느티나무 두 그루. 높이와 너비는 사진에서')
node('photozone2',P+[-5.0,-1.8],'fantree',dict(h=13.2,w=11.,girth=.30,fork=2.4,n=5,seed=9,low=.22),r=7,note='')
node('misttree',Tm,'fantree',dict(h=10.6,w=8.6,girth=.27,fork=2.1,n=6,seed=12,low=.36,gap=1.35),r=6,note='물안개쉼터의 느티나무')
ROW=[(62,118,8.5,9),(71,121,9.5,9.5),(81,119,8.,8.5),(90,122,9.5,10),(99,119,9,9),(108,123,10,10),(117,118,8.5,9),(124,108,9.5,9.5),(131,112,8.5,8.5),(54,110,8,8),(46,102,9,9),(40,92,8,8),(116,101,8.5,8.5),(155,130.2,7.5,7),(162.5,147.2,7,6.5),(170,165.7,8,7.5),(178.5,186.2,8.5,8),(141,118,9,8.5),(12,52,7.5,7.5),
     (66,130,10,10),(77,132,11,10),(88,134,10,11),(99,132,11,10),(110,135,10.5,11),(121,130,10,9.5),(132,124,9.5,10),(56,124,10,10),(45,116,11,10),(36,106,10,10),(30,95,10,11),(28,82,9,9),(30,70,10.5,10),(24,62,9,9),(20,72,10,10),(112,146,11,11),(98,146,11,10),(84,146,10.5,11),(70,143,11,11),(56,138,11,10),(137,138,10,10),(7.5,29,13.,11.5),(41,55,14,12),(38,63,14.5,12.5),(42,71,14,12),(33,56,13,12),(46,79,13,12),(54,70,11,10),
     (62,158,11,11),(76,160,10,11),(90,161,11,11),(104,160,11,11),(118,160,10.5,11),(131,154,10,10),(48,152,11,11),(36,140,11,11),(24,126,10,11),(70,176,11,12),(90,178,11,12),(110,178,11,12),(128,172,10,11)]
c=np.array([95.,112.]); node('row',c,'treerow',dict(at=[[*q,{(116,101):2,(124,108):0}.get((x,y),-1)] for q,(x,y,h,w) in zip(loc([(x,y,up(x,y),h,w) for x,y,h,w in ROW],c,up(*c)),ROW)]),r=60,z=up(*c),note='둘레의 젊은 느티나무. 늘어선 자리는 사진에서 어림')
RED=[(49.6,52.7,13.5),(49.2,57.2,15.5),(47.5,60.8,16.),(45.,64.5,14.5)]; c=np.array([43.,60.]); node('redwoods',c,'dawnredwoods',dict(at=loc([(x,y,up(x,y),h) for x,y,h in RED],c,up(*c))),r=12,z=up(*c),note='메타세쿼이아. 앞의 세 그루는 두 사진의 방향이 만나는 곳, 뒤쪽은 어림')
# ---------------------------------------------------------------- ferry and stage
Q=np.array([101.8,75.3]); node('ferry',Q,'sailferry',dict(turn=-50.,yard=46.),name='황포돛배',r=7,z=WL,note='자리와 돛 높이는 사진에서')
s0,s1=np.array([101.6,86.2]),np.array([93.4,79.9]); c=(s0+s1)/2; ax=(s0-s1)/np.hypot(*(s0-s1)); an=float(np.degrees(np.arctan2(ax[1],ax[0]))); inv=lambda p:[round(float((np.array(p)-c)@ax),2),round(float((np.array(p)-c)@[-ax[1],ax[0]]),2)]; bank=np.array([107.4,84.2]); pl=np.array([98.2,79.4])
node('landing',c,'ferrylanding',dict(l=10.5,w=5.6,turn=round(an,1),gang=[[5.2,0,.42],[*inv(bank),round(up(*bank)-WL+.02,2)]],pole=None),name='나루터 선착장',r=9,z=WL,note='뜨는 선착장과 건널다리. 크기는 사진에서')
# ---------------------------------------------------------------- shore of field stones
INNER=[(66.5,68),(68,76),(71.5,83),(76,89.5),(82,94),(90,96),(97,95),(102,92),(104.5,87),(106,82),(107,78),(110,73.5),(116,70.5),(125,68.5),(137,66.5),(143,70),(147,77),(151,84),(153,93),(154.5,102)]
def shore(k,line,rows,off=0.,z0=WL,rise=.42,size=(1.0,1.9),note=''):
    l=LineString(line); c=np.mean(np.array(line),0); O=[]
    for j in range(rows):
        s=q_.uniform(0,.8)
        while s<l.length:
            w=q_.uniform(*size)*(1.15 if j==0 else .95); m=np.array(l.interpolate(s+w/2).coords[0]); e=np.array(l.interpolate(min(s+w/2+.3,l.length)).coords[0]); f=np.array(l.interpolate(max(s+w/2-.3,0)).coords[0]); t=e-f; t/=np.hypot(*t)+1e-9; n=np.array([-t[1],t[0]])*INW; p=m+n*(off+.62*j+q_.uniform(-.16,.16)); h=q_.uniform(.46,.74); O.append((*p,z0-.12+rise*j+q_.uniform(-.06,.06),w*1.08,q_.uniform(.8,1.15),h,np.degrees(np.arctan2(t[1],t[0]))+q_.normal(0,8))); s+=w*.97
    node(k,c,'fieldblocks',dict(at=loc(O,c,z0),seed=int(q_.integers(90))),r=float(round(np.hypot(*(np.array(line)-c).T).max()+2,1)),z=z0,note=note); return len(O)
INW=1; river=Polygon(ring); t=np.array(INNER[9])-INNER[8]; m=(np.array(INNER[9])+INNER[8])/2; INW=-1 if river.contains(Point(m+np.array([-t[1],t[0]])/np.hypot(*t)*1.5)) else 1; print('land on the',INW)
nb=[shore('shore-head',INNER[9:],4,size=(.75,1.5),rise=.36,off=-.55,note='느티나무 앞 물가의 막돌. 쌓은 높이는 사진에서, 돌 하나하나의 모양은 지어낸 것'),shore('shore-bay',INNER[:10],3,size=(.6,1.3),rise=.32,off=-.35)]
W_=[tuple(p) for p in R_[54:72]]+[(74.7,40.6),(75.2,45.5),(76.5,51),(72,54),(67,62),(66.5,68)]; t=np.array(W_[9])-W_[8]; m=(np.array(W_[9])+W_[8])/2; INW=-1 if river.contains(Point(m+np.array([-t[1],t[0]])/np.hypot(*t)*1.5)) else 1; nb.append(shore('shore-photo',W_[:11],3,size=(.5,1.05),rise=.28,off=-.4)); nb.append(shore('shore-west',W_[10:],3,size=(.5,1.1),rise=.28,off=-.4)); print('blocks',nb)
# ---------------------------------------------------------------- mound round the old trees
c=G+[-3.6,1.0]; node('mound',c,'gravelmound',dict(r0=11.5,h=MH,soft=1.9,mat='gravel'),r=12,z=zG,note='보호수 둘레의 자갈 둔덕')
O=[]; n=26
for i in range(n):
    t=2*np.pi*i/n+q_.normal(0,.05); w=q_.uniform(1.5,2.7); O.append((c[0]+np.cos(t)*12.0,c[1]+np.sin(t)*12.0,zG-.10,w,q_.uniform(1.0,1.5),q_.uniform(.62,.95),np.degrees(t)+90+q_.normal(0,10)))
    if i%3==0: O.append((c[0]+np.cos(t+.1)*13.4,c[1]+np.sin(t+.1)*13.4,zG-.10,q_.uniform(1.0,1.9),q_.uniform(.9,1.3),q_.uniform(.35,.6),np.degrees(t)+90+q_.normal(0,25)))
O.append((147.,91.5,zG-.05,2.5,1.7,.55,30)); node('rocks',c,'fieldblocks',dict(at=loc(O,c,zG),seed=11),r=15,z=zG,note='둔덕을 두른 큰 돌과 고인돌 덮개돌')
R0=[(c[0]+np.cos(t)*10.3,c[1]+np.sin(t)*10.3,zG+.18) for t in np.linspace(0,2*np.pi,29)]; node('rope-tree',c,'ropedpath',dict(rows=[loc(R0,c,zG)],lamps=False,h=.92,every=2.3,plate=[round(float(np.cos(3.55)*10.36),2),round(float(np.sin(3.55)*10.36),2),.86,round(float(np.degrees(3.55))+90,1)]),r=11,z=zG,note='보호수를 두른 밧줄 울타리')
# ---------------------------------------------------------------- roped path along the bay, seats
L1=[(64.2,68),(65.6,76.8),(69.2,84.0),(74.0,90.3),(79.1,93.6),(83.8,96.2),(90.6,98.6),(98.6,97.9),(104.6,95.0),(108.2,89.8)]; L2=[(109.0,82.4),(111.2,78.2),(115.2,75.4)]; c=np.array([86.,86.]); rows=[loc([(x,y,up(x,y)) for x,y in along(l,2.3)],c,up(*c)) for l in(L1,L2)]; node('rope-bay',c,'ropedpath',dict(rows=rows,lamps=True,h=.95,every=2.3),r=30,z=up(*c),note='물가 길의 등 달린 밧줄 울타리')
B=[(132,74.5,200),(120.5,77.5,205),(147.5,98,90),(112,99,20),(86,103.5,5),(-8.5,13.5,170),(4,16,200),(58,41,150)]; c=np.array([100.,80.]); node('benches',c,'woodseats',dict(at=loc([(x,y,up(x,y),t) for x,y,t in B],c,up(*c))),r=100,z=up(*c),note='')
# ---------------------------------------------------------------- lotus and reeds
LO=[[(69.5,65.5),(74,62.5),(79,64),(84,67),(87,71.5),(84.5,76.5),(83,80.5),(86.5,85),(82,87.5),(77,85),(73.5,80),(70,73)]]; c=np.array([80.,76.]); node('lotus',c,'lotusbay',dict(beds=[[p[:2] for p in loc([(*p,0) for p in q],c,0)] for q in LO],z=.06),r=16,z=WL,note='만을 덮은 연. 덮은 넓이는 사진에서')
PD=[(127,126),(150,124),(163,150),(178,188),(180,214),(160,217),(150,214),(136,190),(128,160)]; PA=[(127,126),(150,124),(163,150),(150,156),(131,158),(128,150)]; PB=[(131,160.4),(150,158.4),(164,152),(178,188),(180,214),(160,217),(150,214),(136,190),(129,163)]
c=np.array([145.,140.]); node('lotuspond',c,'lotusbay',dict(beds=[[p[:2] for p in loc([(*p,0) for p in PA],c,0)]],z=.06,near=45.,seed=5),r=22,z=WL+.0,note='담장 길 옆 연밭. 길에서 가까운 쪽')
c=np.array([155.,186.]); node('lotusback',c,'lotusbay',dict(beds=[[p[:2] for p in loc([(*p,0) for p in PB],c,0)]],z=.06,near=0.,seed=6),r=40,z=WL+.0,note='담장 길 옆 연밭. 뒤쪽')
FL=[[(69.5,62.5),(72.5,56),(77,52.5),(84,55.5),(90,62),(91,69),(86,66),(80,61.5),(74,60.5)],[(31,20),(41,26.5),(48.5,34),(55,36),(64,34.5),(60,30.5),(50,27.5),(41,19),(33,15.5)]]; c=np.array([60.,45.]); node('floating',c,'lotusbay',dict(beds=[[p[:2] for p in loc([(*p,0) for p in q],c,0)] for q in FL],z=.03,kind='nymph',seed=9),r=40,z=WL,note='물가에 뜬 잎')
RU=[([(80.3,91.6),(84,92),(88.5,92),(93,91.5),(95.2,88.5),(92,85.5),(86,85),(81,86.5),(79,89)],0,1.36),([(36.5,21),(39.5,22.3),(43.5,25.5),(47.5,29.8),(46.5,31),(42.8,29.3),(38.8,25.8),(36,23)],0,1.),([(66.8,63.5),(69,61),(72,64),(70.5,70),(71,76),(68.9,75.5),(67.2,69)],0,.8),([(20.5,12.8),(25.,16.4),(24.,17.6),(19.6,14.4)],0,.8)]
TU=[]
for l,n,o in((INNER[:10],150,.9),(INNER[9:],120,1.5),(W_[:11],120,1.3),(W_[10:],210,1.2)):
    l=LineString(l)
    for _ in range(n):
        p=np.array(l.interpolate(q_.uniform(0,l.length)).coords[0])+q_.normal(0,.5,2); e=np.array(l.interpolate(min(l.length,l.project(Point(p))+.3)).coords[0])-np.array(l.interpolate(max(0,l.project(Point(p))-.3)).coords[0]); m=np.array([-e[1],e[0]])/(np.hypot(*e)+1e-9); m=m if not river.contains(Point(p+m*2.5)) else -m; p=p+m*q_.uniform(.3,2.0)*o; z=up(*p); z=max(z,WL+.45) if z>-.9 else WL+.55; TU.append((*p,z-.03,q_.uniform(.42,.98)))
c=np.array([86.,66.]); node('rushes',c,'rushes',dict(beds=[[[p[:2] for p in loc([(*p,0) for p in q],c,0)],z,k] for q,z,k in RU],tufts=loc([(x,y,z-WL,k) for x,y,z,k in TU],c,0)),r=45,z=WL,note='물가의 부들과 돌 사이 풀. 부들 자리는 사진에서')
MU=[[(104.7,90.3),(104.3,87.7)],[(104.0,90.1),(103.6,87.9)]]; c=np.array([104.1,89.0]); node('mums',c,'mumfield',dict(rows=[['y',*[round(float(v),2) for v in(a[0]-c[0],a[1]-c[1],0.02,b[0]-c[0],b[1]-c[1],0.02)]] for l in MU for a,b in zip(l[:-1],l[1:])],label=False),r=10,z=up(*c),note='나루터 앞 국화 화단. 자리는 사진에서')
SH=[(G[0]-3.6+np.cos(t)*q,G[1]+1+np.sin(t)*q,k) for t,q,k in((2.2,8.,.9),(2.7,8.8,1.1),(3.3,8.6,.8),(3.9,8.9,1.),(4.5,8.5,.75),(5.2,9.,.9),(1.4,8.8,.9),(.5,9.,1.))]+[(116,97,.7),(118,98.4,.9),(72.5,98,.7),(71,96.6,.8),(58.5,61,.8),(57.,62.6,1.)]; c=np.array([120.,90.]); node('shrubs',c,'lowshrubs',dict(at=loc([(x,y,up(x,y)+(MH if np.hypot(x-G[0]+3.6,y-G[1]-1)<9.5 else 0),k) for x,y,k in SH],c,up(*c))),r=65,z=up(*c),note='')
node('islet',(698.,45.),'willowislet',{},r=30,z=WL,beyond=300,note='강 가운데 작은 섬. 지도에 없어 사진 두 장의 방향으로 어림')
# ---------------------------------------------------------------- picture frame, stones, mist shelter, dead tree, wall
node('frame',(12.7,11.3),'pictureframe',dict(turn=-67.),name='두물머리 액자 포토존',r=3,note='자리와 크기는 사진에서')
node('gyeomjae',(-3.0,-1.6),'paintstone',dict(turn=180.),r=3,note='겸재 정선의 독백탄 그림을 새긴 청동판이 붙은 돌. 크기는 사진에서, 방향은 어림')
c=np.array([35.,30.]); node('plaques',c,'blackplaques',dict(at=loc([(8.3,14.6,up(8.3,14.6),-67),(67.6,50.2,up(67.6,50.2),20)],c,up(*c))),r=50,z=up(*c),note='포토존과 물안개쉼터의 검은 안내 돌. 자리는 어림')
node('pillar',(-26.,-4.),'namepillar',dict(turn=-150.),name='두물머리나루터 표지석',r=3,note='자리는 사진에서')
node('mist',Tm,'ringseat',{},name='물안개쉼터',r=4,note='나무를 두른 화강석 의자')
WA=[(153.5,113),(160,128),(167.5,145),(175,163.5),(183.5,184),(191.5,203.5)]; c=np.array([172.,158.]); node('wall',c,'tilewall',dict(line=loc([(x,y,up(x,y)) for x,y in along(WA,4.)],c,up(*c)),h=1.0),r=50,z=up(*c),note='연밭 길의 기와 얹은 담')
node('lantern',WA[0],'walllantern',{},r=2,note='담 머리의 석등')
fl=lambda q:[round(float(v),2) for p in q for v in(p[0],-p[1])]
water=river.buffer(.9); WAY=LineString([(-14,20),(-2,19),(8,15),(20,21),(33,29.5),(45,38),(55,45),(61.5,54)]).buffer(2.7).union(LineString([(61.5,54),(60.5,66),(61.5,78),(66,88),(73,96),(82,101.5),(92,103),(101,101),(107,94),(111,86)]).buffer(4.2)); HEAD=Polygon([(100,97),(104,90),(106,80),(110,74),(118,70),(137,68),(145,72),(150,80),(153,90),(154,101),(158,113),(153,120),(141,116),(128,106),(112,106)]); PH=Polygon([(-15,-9),(7,-8),(13,-1),(16,8),(21,16.5),(12,21),(0,24),(-10,19),(-17,8)]); MI=Point(64.,53.).buffer(5.6)
from shapely.ops import unary_union
Y=unary_union([WAY,HEAD,PH,MI]).difference(water).simplify(.25); YARD=[r1(np.array(g.exterior.coords)[:-1]) for g in getattr(Y,'geoms',[Y]) if g.area>12]
json.dump(dict(name='dumulmeori',origin=d['origin'],soil=False,zones=[[[150,300],[151,300],[150,301]]],yard=YARD),open('regions/dumulmeori.json','w'),ensure_ascii=False)
SP={'infill':False,'still':True,'hour':10,'main':{'at':G.tolist(),'r':14,'h':21},'view':[69.7,52.9,1.9,118,92,5.5],'dirt':'paths','ridges':'hillwood','towers':False,'low_suburbs':True,'trees':2600,'rim':0,'pondtone':[.74,.84,1.45],'autumn':.45,'flat':FLAT,'skip':['relation/48579','way/1560804952'],'more':{'areas':[{'kind':'water','osm':'more/river','ring':fl(ring)},{'kind':'water','osm':'more/lotuspond','ring':fl(PD)}]},
 'clear':[[139,88,15],[-4,6,12],[64,53,6],[90,80,26],[32,43,12],[12,12,8],[60,42,14],[122,90,14],[90,130,42],[45,100,26],[35,70,24],[150,130,14],[165,160,14],[90,165,48],[40,140,26],[120,165,30],[42,62,14],[90,255,75],[20,205,55],[165,265,45],[700,-480,430],[150,190,42],[190,225,40],[215,285,88]]}
dump(SP,f'sites/{sid}.json')
