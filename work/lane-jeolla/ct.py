"""writes regions/chinatown.json and the site files that show it. run from scripts/diorama with PYTHONPATH=."""
import json,os,numpy as np,land
from sayuwon import ccw,area
S=os.environ['S']; D=json.load(open(S+'/ct/osm.json')); WY={w['id']:w for w in D['ways']}; A=lambda v:np.asarray(v,float)
REL=land.Relief(37.4757,126.6188,520,hill=True); z_=lambda x,y:float(REL.at(x,y))-float(REL.at(0,0))
W=[]; SKIP=set(); FP=[]
def put(id,make,at,turn,name='',z=None,r=12,keep=.5,**a): W.append(dict(id=id,name=name,make=make,at=[round(float(v),2) for v in at],turn=turn,clear=False,keep=keep,r=r,**({} if z is None else dict(z=round(z,2))),**({'args':a} if a else {})))
def way(tail):
    k=[i for i in WY if str(i).endswith(str(tail)) and WY[i]['t'].get('building')]; k.sort(key=lambda i:np.linalg.norm(A(WY[i]['q']).mean(0)-[-30,-20])); SKIP.add(f'way/{k[0]}'); q=A(WY[k[0]]['q']); q=q[:-1] if np.allclose(q[0],q[-1]) else q; return ccw(q)
def thin(q):
    """drop corners that hardly turn and very short sides"""
    q=list(q); i=0
    while i<len(q) and len(q)>4:
        a,b,c=q[i-1],q[i],q[(i+1)%len(q)]; u,v=b-a,c-b
        if np.linalg.norm(u)<1.3 or abs(u[0]*v[1]-u[1]*v[0])/(np.linalg.norm(u)*np.linalg.norm(v)+1e-9)<.12: q.pop(i); i=0
        else: i+=1
    return A(q)
ROADS={n:A(WY[n]['q']) for n in(79500437,79500438,1363993551,234905659,234905660,37401471,231020812,37400413,234905627,231020799,231020805)}
def dist(p,l): a,b=l[:-1],l[1:]; d=b-a; t=np.clip(((p-a)*d).sum(1)/(d*d).sum(1),0,1); return float(np.linalg.norm(a+d*t[:,None]-p,axis=1).min())
def fronts(q,reach=10.5,least=3.):
    o=[]
    for i in range(len(q)):
        a,b=q[i],q[(i+1)%len(q)]; u=(b-a)/np.linalg.norm(b-a); n=A([u[1],-u[0]]); m=(a+b)/2
        if np.linalg.norm(b-a)>=least and min(dist(m+n*3.5,l) for l in ROADS.values())<reach and min(dist(m+n*3.5,l) for l in ROADS.values())<min(dist(m,l) for l in ROADS.values())-1.5: o.append(i)
    return o
def block(id,rows,seed,name=''):
    """rows: [outline or way, height, storeys, ground, upper, wall, roof, name, sides (found from the roads when left out)]"""
    Q=[thin(way(r[0]) if isinstance(r[0],int) else ccw(A(r[0]))) for r in rows]; c=np.mean([q.mean(0) for q in Q],0); z0=z_(*c); R=[]
    for q,r in zip(Q,rows):
        f=r[8] if len(r)>8 else fronts(q); e=[(q[i]+q[(i+1)%len(q)])/2 for i in f] or [q.mean(0)]; z=min(z_(*p) for p in e); R.append([[[round(float(v),2) for v in p-c] for p in q],round(z-z0,2),*r[1:5],r[5],r[6],f,r[7]])
        if not f: print('no street side',id,r[0],r[7])
    FP.extend(Q); put(id,'chinahouses',c,-90,name,r=max(float(np.linalg.norm(q-c,axis=1).max()) for q in Q)+1,rows=R,seed=seed)
sl=['slate','concrete']; fl=['flat','greenroof']; gy=['flat','concrete']
ZR=z_
put('ct-gate','street_gate',(-114.0,-9.8),180.,'인천 차이나타운 제1패루',r=11)
way('231020897'); put('ct-station','incheonstation',(-154.5,20.5),-6.4,'인천역',r=34); SKIP|={'way/79500428','way/1524054330'}
put('ct-hillgate','hill_gate',(148.0,6.2),180.,'선린문',r=8)
put('ct-dragongate','dragon_gate',(-26.,-262.),-120.,'인화문',r=8)
# the corner where the street meets the square
q=way(6325); m=(q[np.argmin(q[:,0])]+q[np.argmax(q[:,1])])/2; put('ct-gonghwachun','gonghwachun',m,137.,'공화춘',r=16)
put('ct-chunggwan','chunggwan',(73.8,-17.0),150.,'청관',r=14)
way(1965); put('ct-yanjing','yanjing',(76.4,-4.6),180-1.7,'연경대반점',r=26)
PZ=10.5; E0=75.6; DP=10.6
prof=[[float(y),round(max(0.,min(z_(E0+y,5.9),z_(146,6)-.1)-PZ+.1*(y>DP)),2)] for y in np.r_[DP,np.arange(DP+4,69,4),69.]]; prof[0][1]=0.; print('stairs',prof[-1])
put('ct-plaza','hillstairs',(E0,5.9),180.,'차이나타운 광장과 계단',z=PZ,r=34,prof=prof,deep=DP,north=10.6,south=3.3)
put('ct-teahouse','teahouse',(61.6,10.),-3.,'',r=10)
u=A([-.353,.936]); nw=A([-.936,-.353]); c=lambda s,o:A([67,32])+u*s+nw*o
way('438745779'); put('ct-mandabok','canopyhouse',(49.,50.5),16.,'만다복',r=18,w=21.5,d=23.); put('ct-temple','chinatemple',c(46.5,7.4),20.7,'의선당',r=14)
def pw(id,L): z0=z_(*L[0]); W.append(dict(id=id,name='삼국지 벽화거리',make='picturewall',at=list(L[0]),turn=-90,clear=False,keep=.5,r=round(float(max(np.hypot(*(A(p)-L[0])) for p in L)),1),args=dict(line=[[round(p[0]-L[0][0],2),round(p[1]-L[0][1],2)] for p in L],z=[round(z_(*p)-z0,2) for p in L])))
pw('ct-picwall-n',[(140.5,50.),(152.5,25.),(158.8,11.5)]); pw('ct-picwall-s',[(160.,1.),(157.,-4.),(139.,-19.5)])
# the old restaurant, the halls by the harbour road, the stairs with the statue
way('068311963'); k=(A([-66,-100])+A([-50,-110]))/2; put('ct-noodle','noodlemuseum',k,-122.,'짜장면박물관',z=max(z_(-66,-100),z_(-50,-110))-.1,r=17)
way('555992731'); put('ct-culture','culturehall',(-4.5,-251.3),-99.2,'한중문화관',r=24); way('555992732'); put('ct-history','historyhall',(31.5,-252.5),-122.5,'인천화교역사관',r=17)
a,b=A([109.,-178.]),A([138.5,-124.]); L_=float(np.hypot(*(b-a))); P=[[float(s),round(z_(*(a+(b-a)*s/L_))-z_(*a),2)] for s in np.linspace(0,L_,14)]; put('ct-lanternsteps','lanternsteps',a,round(float(np.degrees(np.arctan2(*-(b-a)[::-1]))),1),'청일 조계지 경계계단',r=34,prof=P,statue=46.)
# a row along a street: outlines drawn from the road
NM=('中華','福聚','大昌','東海','香園','美食','太和','神力','天津','青島','北京','風味','新勝','萬福','龍門','雪花','月餅','茶樓','山東','豐園','海王','紫禁','天心','中央')
sl=['slate','concrete']; fl=['flat','greenroof']; gy=['flat','concrete']
KD=[(2,'paint','paint','creamrender',gy),(3,'slate','lattice','gatered',sl),(2,'paint','brick','charbrick',gy),(3,'paint','paint','pinkrender',fl),(2,'yellow','boards','agedwood',gy),(3,'stone','stone','greyrender',gy),(2,'slate','stone','ashbrick',sl),(3,'paint','paint','orangerender',gy),(2,'paint','paint','ochrerender',fl),(3,'yellow','brick','brownbrick',gy)]
OPEN=[]; CNT=[0]
def row(id,a,b,sd,s0,s1,seed,off=5.9,deep=9.5):
    """shop-houses side by side on the left (1) or right (-1) of the way from a to b, from s0 to s1 metres"""
    r=np.random.default_rng(seed); a,b=A(a),A(b); u=(b-a)/np.hypot(*(b-a)); n=A([-u[1],u[0]])*sd; s=s0; R=[]
    while s<s1-4.5:
        w=min(float(r.uniform(6.4,10.5)),s1-s); w=w if s1-s-w>4.5 else s1-s; o=off+r.uniform(-.3,.5); d=deep+r.uniform(-1.2,1.2); q=[a+u*(s+.12)+n*o,a+u*(s+w-.12)+n*o,a+u*(s+w-.12)+n*(o+d),a+u*(s+.12)+n*(o+d)]; q=q if sd<0 else q; k=KD[CNT[0]%len(KD)]; Q=ccw(A(q)); f=int(np.argmin([np.hypot(*((Q[i]+Q[(i+1)%4])/2-(q[0]+q[1])/2)) for i in range(4)]))
        R.append((Q,3.2*k[0]+1.+r.uniform(-.3,.3),k[0],k[1],k[2],k[3],k[4],NM[CNT[0]%len(NM)],[f])); CNT[0]+=1; s+=w; OPEN.append([*(Q.mean(0)),w*.5+4])
    for j in range(0,len(R),4): block(f'{id}{j//4}',R[j:j+4],seed+j)
bl=lambda id,rows,seed:block(id,rows,seed)
def foot(at,turn,w,d,front=3.5):
    th=np.radians(turn+90); x,y=A([np.cos(th),np.sin(th)]),A([-np.sin(th),np.cos(th)]); FP.append(A([A(at)+x*a+y*b for a,b in((-w/2,-front),(w/2,-front),(w/2,d),(-w/2,d))]))
SIZE=dict(teahouse=(16,10.5),canopyhouse=(23,23.5),chinatemple=(14,17.5),noodlemuseum=(24,25),culturehall=(32,26),historyhall=(38,12),gildedgate=(15.5,11),chunggwan=(14,12),gonghwachun=(20,16),yanjing=(22,30))
[foot(w['at'],w['turn'],*SIZE[w['make']],front=dict(culturehall=17,historyhall=12,noodlemuseum=7,canopyhouse=6).get(w['make'],3.5)) for w in W if w['make'] in SIZE]; FP+=[A([(-172,-48),(-121,-48),(-119,52),(-166,52)])]; FP+=[A([(74,1.5),(154,1.5),(154,11),(90,11),(90,18),(74,18)])]; foot(a,float(np.degrees(np.arctan2(*-(b-a)[::-1]))),13,64,4)
bl('ct-n1',[([(-113.5,-1),(-107.5,-1.3),(-107.2,11),(-113.2,11.5)],7.2,2,'paint','paint','pinkrender',gy,'中華料理',[0]),([(-107,-2.5),(-99.8,-3),(-99.4,10),(-106.6,10)],10.2,3,'slate','lattice','gatered',sl,'大昌',[0]),([(-99.2,-3.5),(-92,-4),(-91.6,7),(-98.8,7.5)],7.,2,'paint','brick','charbrick',fl,'福聚',[0]),([(-91.4,-5),(-82,-5.5),(-81.6,5),(-91,5.5)],10.4,3,'paint','paint','orangerender',fl,'神力',[0])],11)
bl('ct-n2',[([(-74.5,-5.2),(-62.5,-5.8),(-62,7),(-74,7.6)],10.6,3,'paint','paint','redrender',fl,'太和',[0]),([(-62,-5.8),(-50,-6.4),(-49.4,6),(-61.4,6.6)],7.4,2,'yellow','boards','agedwood',gy,'風味',[0]),([(-43.5,-4.5),(-32.5,-5.2),(-32,8),(-43,8.7)],10.2,3,'slate','lattice','gatered',sl,'中華園',[0])],12)
bl('ct-n3',[([(-32,-6.5),(-25,-7),(-24.6,4),(-31.5,4.5)],7.2,2,'paint','brick','charbrick',gy,'香園',[0]),([(-24.5,-7.5),(-17.5,-8),(-17,4),(-24,4.5)],10.4,3,'paint','paint','creamrender',gy,'福祿壽',[0]),([(-17,-8.3),(-10,-8.8),(-9.5,3),(-16.5,3.5)],7.,2,'slate','stone','ashbrick',sl,'東門',[0]),([(-9.5,-9),(0,-9.6),(.6,5),(-9,5.6)],10.2,3,'paint','paint','pinkrender',fl,'新東海',[0])],13)
bl('ct-n4',[(3288,10.4,3,'paint','paint','greyrender',fl,'美食王'),(3287,7.2,2,'stone','stone','greypaver',gy,'北京'),(3289,7.4,2,'paint','paint','ochrerender',gy,'餃茶')],14)
way('185563290'); bl('ct-n5',[([(36.5,-15.5),(46.5,-16.7),(48.4,-1.1),(38.3,0.1)],10.4,3,'slate','lattice','gatered',fl,'香滿園',[0]),([(49,-15.5),(60.5,-16.5),(61.3,-3.5),(49.8,-2.5)],10.6,3,'paint','boards','agedwood',gy,'月餅',[0,1])],24)
bl('ct-s1',[(924,6.8,2,'paint','paint','ochrerender',gy,'天津'),(927,10.2,3,'yellow','brick','charbrick',gy,'新勝'),(936,10.6,3,'paint','paint','orangerender',gy,'料理王'),([(-62.4,-18.),(-53.4,-18.8),(-52.6,-32.4),(-61.6,-32.6)],7.2,2,'slate','stone','ashbrick',gy,'茶館')],15)
bl('ct-s2',[(938,7.2,2,'paint','brick','charbrick',fl,'山東'),(939,10.4,3,'yellow','boards','agedwood',gy,'中國館')],16)
block('ct-s3',[([(6.5,-32.6),(14.,-33.6),(20.5,-27.),(19.5,-22.6),(6.,-23.5)],10.6,3,'slate','lattice','gatered',gy,'美食',[3]),([(28.5,-31.5),(38.5,-31.5),(40.,-23.4),(27.,-24.2)],7.2,2,'yellow','boards','agedwood',gy,'餃茶',[2]),([(20.,-34.),(33.,-33.5),(33.,-47.),(20.,-47.)],7.2,2,'paint','paint','creamrender',['gable','redtile',2.1],'香滿城',[1])],17)
A1,A2,A3,A4=(55,-31),(-6,-86),(-32,-122),(-47,-145)
g=A([13.3,-59.5]); put('ct-gilded','gildedgate',g,-48.,'',r=13); foot(g,-48.,*SIZE['gildedgate']); OPEN.append([14,-62,12])
row('ct-w',A1,A2,-1,14.,41.,31,deep=8.2); row('ct-wb',A1,A2,-1,58.5,76.,32); row('ct-e',A1,A2,1,3.5,76.,33)
row('ct-e2',A2,A3,1,7.,40.,34); row('ct-e3',A3,A4,1,6.,24.,35); row('ct-b',A2,(-55,-72),-1,9.,48.,36,off=4.6); row('ct-bn',(-55,-72),(-99,-61),-1,5.,42.,37,off=4.6); row('ct-bs',(-55,-72),(-99,-61),1,22.,42.,38,off=4.6)
way('555992727'); way('555992728'); way('555992729'); block('ct-annex',[([(-44,-113),(-36,-118),(-27.5,-105),(-35.5,-99.5)],7.4,2,'stone','brick','ashbrick',gy,'萬福',[1]),([(-35.3,-99.2),(-27.3,-104.7),(-16,-89),(-26,-85)],10.2,3,'paint','paint','redrender',gy,'龍門',[1,2])],39)
block('ct-redneighbour',[([(-76.1,-94.8),(-70.,-85.),(-78.9,-79.4),(-85.,-89.2)],12.8,4,'paint','paint','redrender',gy,'東海')],41)
# street lamps along the kerbs
def lampline(pts,off,gap,start,end,sd0=1):
    P=A(pts); l=np.r_[0,np.cumsum(np.hypot(*np.diff(P,axis=0).T))]; o=[]; sd=sd0
    for s in np.arange(start,min(end,l[-1]),gap): i=min(np.searchsorted(l,s,'right')-1,len(P)-2); u=(P[i+1]-P[i])/(l[i+1]-l[i]); p=P[i]+u*(s-l[i])+A([-u[1],u[0]])*sd*off; o.append([*p,np.degrees(np.arctan2(u[1],u[0]))+90]); sd=-sd
    return o
LP=lampline([(-123,-11),(-76,-12),(-14,-18),(63,-22)],3.7,19.,16.,176.)+lampline([(70,-10),(71,5),(70,19),(67,32),(44,93)],5.,20.,30.,98.)
LQ=lampline([A1,A2,A3,A4],5.1,19.,8.,150.)
for id,X in(('ct-lamps-a',LP),('ct-lamps-b',LQ)): c=np.mean([x[:2] for x in X],0); z0=z_(*c); put(id,'chinalamps',c,-90,'',r=max(float(np.hypot(*(A(x[:2])-c))) for x in X),rows=[[round(float(x[0]-c[0]),2),round(float(x[1]-c[1]),2),round(z_(*x[:2])-z0,2),round(float(x[2]),1)] for x in X])
from shapely.geometry import Polygon,LineString,box
from shapely.ops import unary_union
P_=[Polygon(q).buffer(0) for q in FP]; U=unary_union(P_)
for w in D['ways']:
    if not w['t'].get('building') or f"way/{w['id']}" in SKIP: continue
    q=Polygon(w['q']).buffer(0)
    if q.area>1 and (q.intersection(U).area>.15*q.area): SKIP.add(f"way/{w['id']}"); print('hidden under ours',w['id'],w['t'].get('name'),round(q.area),round(q.intersection(U).area/q.area,2))
ST=unary_union([LineString([(-123,-11),(-76,-12),(-14,-18),(63,-22)]).buffer(6.5,cap_style='flat'),LineString([A1,A2,A3,A4]).buffer(6.5),LineString([(63,-22),(70,-10),(71,5),(70,19),(67,32)]).buffer(7.)]); PW=unary_union([LineString(l).buffer(7.) for l in([(140.5,50.),(152.5,25.),(158.8,11.5)],[(160.,1.),(157.,-4.),(139.,-19.5)])]); PV=unary_union([U.buffer(1.5),ST.buffer(1.5)]).simplify(.5); V=unary_union([U.buffer(1.2),ST,PW]).simplify(.6); V=list(V.geoms) if V.geom_type=='MultiPolygon' else [V]
O=[[[round(float(x-31),1),round(float(y+211),1)] for x,y in g.exterior.coords[:-1]] for g in V]; CL=[]
for g in V:
    x0,y0,x1,y1=g.bounds
    for x in np.arange(x0,x1+4,6.5):
        for y in np.arange(y0,y1+4,6.5):
            if g.intersection(box(x-3.2,y-3.2,x+3.2,y+3.2)).area>10: CL.append([round(float(x-31),1),round(float(y+211),1),5.2])
R=dict(name='인천 차이나타운',origin=dict(lat=37.4757,lon=126.6188),datum='hill',zones=[[[-60,-20],[-20,-22],[-20,-60],[-60,-60]]],style='sa',soil=False,face=0,skip=sorted(SKIP|{'way/79500447'}),paved=[[[round(float(x),1),round(float(y),1)] for x,y in g.exterior.coords[:-1]] for g in(PV.geoms if PV.geom_type=='MultiPolygon' else [PV])],level=[[79,10,11.5,PZ-.25]],works=W)
json.dump(R,open('regions/chinatown.json','w'),ensure_ascii=False,indent=1)
json.dump(dict(main='ct-gate',dist=46,sides=[-14,0,14],rises=[.2,.26,.32],hill=True,hour=10,clear=CL,low=[[-20,250,230,9]],hillside=dict(z=[[-25,225,255],[60,20,260]],lots=[[-25,225,250],[60,20,250]],near=[[-10,215,125]],small=.9,max=2000,flat=.72,walls=[[3,.20],[4,.18],[13,.16],[7,.10],[16,.18],[5,.03],[14,.05],[2,.03],[0,.03]],sheets=[[0,.14],[11,.16],[1,.18],[12,.16],[13,.14],[3,.1],[8,.12]],open=O)),open('sites/tour-264512.json','w'),ensure_ascii=False,indent=1); print(len(W),'works',len(SKIP),'skipped',os.path.getsize('regions/chinatown.json'))
