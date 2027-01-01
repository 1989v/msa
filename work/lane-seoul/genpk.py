"""서대문독립공원: 구역 파일, 장소 파일, landmarks.json 의 park-* 줄과 독립문, 영은문 주초 줄을 다시 쓴다. gensd.py 다음에 돌린다"""
import json,math,sys,numpy as np; sys.path.insert(0,'.'); import land
B='tour-128622'; o=(37.5746723659,126.9573421635); A='tour-130152'; oa=(37.574303895,126.9555345762); kx=111320*math.cos(math.radians(o[0])); sh=np.array([(o[1]-oa[1])*kx,(o[0]-oa[0])*110574])
G=np.array([193.3,-251.1]); u=np.array([.622,-.783]); n=np.array([.783,.622]); X=lambda s,P:[round(float(v),1) for v in G+P*u+s*n]; Q=lambda *q:[X(*p) for p in q]; TA=-51.5
fa=json.load(open(f'sites/{A}.json'))['floors']
M0=(-57.5,-173.7); TM=5.6; tm=math.radians(TM+90); mx=np.array([math.cos(tm),math.sin(tm)]); my=np.array([-math.sin(tm),math.cos(tm)]); XM=lambda a,b:[round(float(v),1) for v in np.array(M0)+a*mx+b*my]
H0=(76.1,-176.1); TH=39.; th=math.radians(TH+90); hx=np.array([math.cos(th),math.sin(th)]); hy=np.array([-math.sin(th),math.cos(th)]); XH=lambda a,b:[round(float(v),1) for v in np.array(H0)+a*hx+b*hy]
V0=(141.7,-297.0); TV=28.; tv=math.radians(TV+90); vx=np.array([math.cos(tv),math.sin(tv)]); vy=np.array([-math.sin(tv),math.cos(tv)]); XV=lambda a,b:[round(float(v),1) for v in np.array(V0)+a*vx+b*vy]
PG=[Q((-17,-20),(22,-20),(22,27),(-17,27)),-7.2]
FL=[PG,[Q((-12,-46),(17,-46),(17,-23),(-12,-23)),-5.85],[Q((-26,-78),(17,-78),(17,-49),(-26,-49)),-5.2],
 *[[Q((-27,-b),(18,-b),(18,-a),(-27,-a)),round(-4.4+.75*((a+b)/2-82.5)/38.5-.52,2)] for a,b in((79,88),(88,97),(97,106),(106,115),(115,121.5))],[Q((-17,-147),(12,-147),(12,-125),(-17,-125)),-3.65],[Q((-10,-178),(10,-178),(10,-163),(-10,-163)),-2.6],
 [[XH(-16,-17.5),XH(16,-17.5),XH(16,13),XH(-16,13)],-1.4],[[[-172,-168],[-172,-202],[-138,-202],[-138,-168]],14.4],[[XM(-22,-25),XM(22,-25),XM(22,5),XM(-22,5)],5.6],[[XV(-17,-23),XV(17,-23),XV(17,8),XV(-17,8)],None]]
raw=land.Relief(o[0],o[1],450,[]); FL[-1][1]=round(float(raw.at(*XV(0,-9))),1)
off=lambda q,d:[[round(x+d[0],1),round(y+d[1],1)] for x,y in q]
allB=[[off(q,-sh),h,r,f] for q,h,r,f in fa if True]; allB=[f for f in allB if (tuple(map(tuple,f[0])))]
mine=[[q,h,2.,True] for q,h in FL]
def rel():
    z=land.Relief(o[0],o[1],450,[]); [z.strand(np.array(q,float),z=h,reach=r,fill=f) for q,h,r,f in allB0+mine]; z.settle(); return z
base=[f for f in fa if not f[0] or True]; NA=4; allB0=[[off(q,-sh),h,r,f] for q,h,r,f in fa[:NA]]; R=rel(); at=lambda x,y:round(float(R.at(x,y)),2); up=lambda x,y,z:round(z-at(*G),2)
E_=[]
def add(i,name,make,xy,turn,args={},skip=(),z=None,**k):
    x,y=map(float,xy); e=dict(id=i,name=name,make=make,**{'from':[B,round(x,1),round(y,1)]},face=turn,args=args,turn=turn,**({'skip':[f'way/{w}' if isinstance(w,int) else w for w in skip]} if skip else {}),lat=round(o[0]+y/110574,7),lon=round(o[1]+x/kx,7),**k)
    if z is not None: e.update(on='독립문',up=round(z-at(*G),2))
    E_.append(e)
add('dongnimmun','독립문','arch1897',G,TA,dict(up=.6),('relation/10776430',777660094)); add('yeongeunmun','영은문 주초','plinths',X(0,11.3),TA,dict(up=.6),('relation/14390958',))
add('park-lawn','','kerbwall',G,TA,dict(line=[[1.2,-5.5],[1.2,-17],[17,-17],[17,17],[-10,17],[-10,-17],[-1.2,-17],[-1.2,-5.5]],z=.6,t=.42,foot=-.8,unit=1.6,lawn=[[1.2,-5.5],[1.2,-17],[17,-17],[17,17],[-10,17],[-10,-17],[-1.2,-17],[-1.2,-5.5]]),clear=False)
add('park-ramp','','ramp',G,TA,dict(rows=[[-17,0],[-5.5,.60],[-3.2,.62],[17,.62]],w=2.4),clear=False)
P0=-100
add('park-pools','','pools',X(0,P0),TA,dict(rows=[[82.5+P0,92.5+P0,-.72],[92.5+P0,102+P0,-.38],[102+P0,111.5+P0,.02],[111.5+P0,121+P0,.42]],rim=[0,.75],steps=[78.2+P0,81.5+P0,round(at(*X(0,-76))+4.4,2),4]),z=-4.4,clear=False)
ex={l['osm']:np.array(l['line'],float) for l in json.load(open(__import__('os').environ['DIORAMA_OSMX']+f'/{B}.json'))['lines'] if l['kind']=='bridge'}
def road(i,osm,K,PS):
    r=ex[osm]; d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(r,axis=0),axis=1))]; hz=lambda s:float(np.interp(s,*zip(*K))); pos=lambda s:np.array([np.interp(s,d,r[:,k]) for k in(0,1)]); c=pos(d[-1]/2); L_=[[*(pos(s)-c).round(1).tolist(),round(hz(s),2)] for s in np.linspace(0,d[-1],25)]
    pp=[]
    for s in PS: q=pos(s); t=pos(s+2)-pos(s-2); pp.append([*(q-c).round(1).tolist(),round(at(*q),1),round(hz(s),2),round(math.degrees(math.atan2(t[1],t[0]))+90,1)])
    add(i,'현저고가도로','viaduct',c,-90,dict(line=L_,piers=pp),z=0,clear=False)
road('park-viaduct-1','way/99364603',[(0,1.2),(60,3.9),(153,7.9),(217,9.8),(280,9.9),(330,8.2)],[62,102,142,182,222,262])
road('park-viaduct-2','way/825346355',[(0,8.9),(60,10.0),(112,9.8),(176,7.9),(270,3.9),(327,1.4)],[67,107,147,187,227,267])
add('park-walk','','ramp',(0,0),-90,{},z=0,clear=False); E_.pop(); ys=[17,24,30,36,42,48,54,60,66,71,76.2]; add('park-walk','','ramp',X(0,-46),TA,dict(rows=[[y-46,round(at(*X(0,-y))+.09,2)] for y in ys],w=2.5),z=0,clear=False)
def den(l,step=5.):
    out=[]
    for a,b in zip(l[:-1],l[1:]): m=max(1,round(math.dist(a,b)/step)); out+=[[a[0]+(b[0]-a[0])*i/m,a[1]+(b[1]-a[1])*i/m] for i in range(m)]
    return [[round(x,1),round(y,1),at(x,y)] for x,y in out+[l[-1]]]
KB=[Q((-10.8,-81),(-10.8,-61.2)),Q((-10.8,-53.4),(-10.8,-17)),Q((-17.5,17.6),(-17.5,-8),(-22,-12),(-25,-81)),Q((-17,-142),(-17,-146),(11.5,-146),(11.5,-121.3)),Q((-17,-121.3),(-17,-81)),Q((-14.5,-146),(-14.5,-172)),Q((-11.5,-172),(-11.5,-146)),[XM(-21,-11),XM(-21,-24),XM(21,-24),XM(21,-11)]]; add('park-kerbs','','kerbs',(0,0),-90,dict(lines=[den(l) for l in KB]),z=0,clear=False)
add('park-orator','서재필 동상','speaker',(147.1,-214.7),TA,{},(1565047218,))
Pm=-154.5; add('park-prints','','setts',X(0,Pm),TA,dict(rows=[[(-.25,.25)[i%2],round(-(-147-i*1.05)+Pm,2),round(at(*X(0,-147-i*1.05)),2)] for i in range(14)],prints=[[s*2.6,round(-(-147-i*1.05)+Pm,2),0,round(at(*X(s*2.6,-147-i*1.05))+.03,2)] for i in range(14) for s in(-1,1)]),z=0,clear=False)
add('park-uprising','3·1 독립선언기념탑','uprising',X(0,-172.3),TA,{},())
add('park-names','순국선열추념탑','namewall',M0,TM,{},(1564874090,))
add('park-visitor','방문자센터','timberhall',V0,TV,dict(sign='서대문독립공원 방문자센터'),(777660095,))
add('park-reading','이진아기념도서관','reading',(-157.8,-185.),-6,dict(sign='이진아기념도서관'),(174104314,))
add('park-hallfront','','porchdress',XH(0,-6.25),TH,dict(text='독립관',z=4.45,w=2.5,h=1.05,e=.62,out=.75,posts=[[round(-9.25+18.5*i/6,2),0] for i in range(7)],r=.29,feet=[.82,2.0]),z=-1.4,clear=False)
add('park-hallsteps','','broadsteps',XH(0,-15.2),TH,dict(w=22.,n=8,h=1.3,deep=6.6,rail=[[-11.2,6.4,-11.2,1.2],[11.2,6.4,11.2,1.2]]),z=-1.38,clear=False)
add('park-hallstair','','broadsteps',XH(0,-7.6),TH,dict(w=12.6,n=5,h=.8,tread=.36,deep=.35,cheek=.3),z=-.6,clear=False)
add('park-pines','','spreadpine',(0,0),-90,dict(at=[[*X(-5.6,-70.5),at(*X(-5.6,-70.5)),20,1.],[*X(5.4,-71),at(*X(5.4,-71)),130,1.05]]),z=0,clear=False)
rows=[[[*p,at(*p)] for p in Q((s,-20),(s,-34),(s,-48),(s,-62),(s,-74))] for s in(-1.9,1.9)]; add('park-ropes','','ropeposts',(0,0),-90,dict(rows=rows),z=0,clear=False)
LP=[(-12,-18),(-12,-36),(-12,-47),(-19,-68),(-12.5,-90),(-12.5,-108),(13,-90),(13,-108),(-15,-128),(-15,-142),(10,-142),(-11,-158),(11,-158),(21,-10),(-14,14)]; add('park-lamps','','lampcrowns',(0,0),-90,dict(at=[[*X(*p),at(*X(*p))] for p in LP]),z=0,clear=False)
# landmarks.json: 두 줄은 그 자리에서 바꾸고 park-* 는 prison-* 앞에 둔다
L=open('landmarks.json').read().split('\n'); by={e['id']:json.dumps(e,ensure_ascii=False)+',' for e in E_}; out=[]; done=False
for l in L:
    if l.startswith('{"id": "park-'): continue
    if l.startswith('{"id": "dongnimmun"'): l=by['dongnimmun']
    elif l.startswith('{"id": "yeongeunmun"'): l=by['yeongeunmun']
    if l.startswith('{"id": "prison-') and not done: out+=[v for k,v in by.items() if k.startswith('park-')]; done=True
    out.append(l)
open('landmarks.json','w').write('\n'.join(out)); json.loads('\n'.join(out))
def wr(p,d): open(p,'w').write('{\n'+',\n'.join(f' {json.dumps(k,ensure_ascii=False)}: {json.dumps(v,ensure_ascii=False)}' for k,v in d.items())+'\n}\n')
rng=np.random.default_rng(5); TR=[]
def row(s,a,b,step,kind,k,j=1.2):
    for P in np.arange(a,b,step): TR.append([*X(s+rng.uniform(-j,j),P+rng.uniform(-j,j)),kind,round(k*rng.uniform(.85,1.15),2)])
row(20,-78,-24,7.5,'broadleaved',1.15); row(26,-74,-24,9,'broadleaved',1.0); row(17,-120,-82,7,'broadleaved',1.2); row(23,-124,-80,8,'broadleaved',1.0); row(16,-170,-126,8,'broadleaved',1.1); row(-28,-80,-14,8,'broadleaved',1.1); row(-34,-76,-16,9,'needleleaved',1.1); row(-20,-122,-84,8,'broadleaved',1.15); row(-27,-120,-84,9,'broadleaved',1.0); row(24,-14,20,9,'broadleaved',1.0)
row(-21,-4,16,8,'broadleaved',.95); TR+=[[*X(s,P),'needleleaved',k] for s,P,k in((-9,-179,.8),(-4,-181,.9),(3,-181,.85),(9,-179,.8),(-14,-168,.6),(-15,-162,.55),(13,-176,.9))]
for a,b,k in((-17,6,1.0),(-11,8,1.1),(-5,9,1.),(2,10,1.1),(8,9,1.),(14,7,1.1),(20,3,1.)): TR.append([*XM(a,b),'needleleaved',k])
for a,b,k in((-7,-7.6,.34),(-10.6,-7.9,.42),(-15,-9.4,.42),(7,-7.6,.34),(10.6,-7.9,.42),(15,-9.4,.42)): TR.append([*XM(a,b),'broadleaved',k])
for a,b,k in((-15,4,1.),(-14,-8,.9),(15,5,1.),(15,-6,.9),(-6,13,1.1),(4,14,1.2),(12,12,1.)): TR.append([*XH(a,b),'needleleaved',k])
TR.append([*XV(14.5,-12.5),'needleleaved',.45])
for a,b in((-3,11),(5,12),(12,11),(-11,11)): TR.append([*XV(a,b),'needleleaved',.85])
park=Q((-16,28),(24,28),(28,-180),(-18,-186)); zone=[*Q((-16,28),(27,28),(30,-120),(24,-182),(-6,-190)),[40,-128],[30,-150],[-20,-152],[-62,-150],[-72,-176],[-60,-198],[-30,-200],[20,-200],[62,-204],[112,-236],[122,-262],[120,-292],[136,-318],[160,-300]]
HG=[dict(line=q,w=w_,h=h_) for q,w_,h_ in((Q((2.6,-75),(9.2,-75)),2.1,.8),(Q((-9.2,-75),(-2.6,-75)),2.1,.8),(Q((12.4,-81),(12.4,-120)),1.4,.7),(Q((17.2,-22),(17.2,-72)),1.4,.7))]
region=dict(name='서대문독립공원',origin=dict(lat=o[0],lon=o[1]),precinct=[],zones=[zone],style='minga',soil=False,face=39,only=['tagged'],
 extra=[{'id':'extra/dn-hall','rect':[*H0,18.5,12.5,129-180]}],skip=['way/777652962','way/777442363','way/777442364','way/777442365','way/777442366','way/1565059823','way/1565059818','way/1565075254','way/447965330','way/447966563','way/777660085','way/777660089','way/777660090'],
 lawn=[zone],hedges=HG,channels=[dict(line=Q((a,-82.75),(a,-120.75)),w=8.24,depth=1.6,dry=True) for a in(-6.05,6.05)],trees=TR,halls={'extra/dn-hall':dict(steps=0,paint='plain',wood='aged',base=.8,col=4.0,at=list(H0),w=18.5,d=12.5,nx=6,ny=4,roof='pal',over=2.0,turn=TH,front='OOOOOO',back='WNNNNW',side='WNNO',core='B',stair=0,name='독립관')})
wr('regions/dongnim.json',region)
beds=[dict(ring=r,mat=m,cell=1.,up=u_,sharp=1) for r,m,u_ in[(q,'lawn',.06) for q in(Q((-10.6,-17.4),(-1.3,-17.4),(-1.3,-77),(-10.6,-77)),Q((1.3,-17.4),(17,-17.4),(17,-77),(1.3,-77)))]+[(r,m,.08) for r,m in((Q((-25,-81),(-10.8,-81),(-10.8,-17.4),(-10.3,-17.4),(-10.3,17.6),(-17.5,17.6),(-17.5,-8),(-22,-12)),'slab'),(Q((-15,17.6),(20,17.6),(20,27),(-15,27)),'slab'),(Q((-17,-146),(11.5,-146),(11.5,-121.3),(-17,-121.3)),'slab'),(Q((-17,-121.3),(-10.9,-121.3),(-10.9,-81),(-17,-81)),'slab'),(Q((-14.5,-172),(-11.5,-172),(-11.5,-146),(-14.5,-146)),'slab'),([XM(-21,-24),XM(21,-24),XM(21,-11),XM(10,-9.3),XM(-10,-9.3),XM(-21,-11)],'blockpaver'),([XV(-17,-23),XV(17,-23),XV(17,-6),XV(-17,-2.8)],'slab'),([XH(-12,-17.6),XH(-15,-31),XH(13,-31),XH(12,-17.6)],'slab'))]]
cam=[*X(5.5,31.5),-5.3]; site=dict(main='dongnimmun',view=[*cam,*X(0,1),-.9],floors=allB0+mine,skip=region['skip']+['way/447956855','way/1565053433','way/1565053434','way/1565036849'],beds=beds)
wr(f'sites/{B}.json',site)
sa=json.load(open(f'sites/{A}.json')); sa['floors']=fa[:NA]+[[off(q,sh),h,r,f] for q,h,r,f in mine]; sa['skip']=[*dict.fromkeys([*sa['skip'],*region['skip']])]; sa['beds']=[dict(b,ring=off(b['ring'],sh)) for b in beds]; wr(f'sites/{A}.json',sa)
print('pools',[[at(*X(s,-P)) for s in(-14,-11,-9,-6,-2.5,0,2.5,6,9,11,14)] for P in(80,84,88,92,95,99,104,108,113,117,120,122,125)])
print('gate',at(*G),'lawn',at(*X(0,-34)),at(*X(0,-62)),'pool',at(*X(0,-88)),at(*X(0,-116)),'plaza',at(*X(0,-134)),'mon',at(*X(0,-172)),'hall',at(*H0),'mem',at(*M0),at(*XM(0,-20)),'vis',at(*V0),FL[-1][1],'lib',at(-158,-184),[at(-142,y) for y in(-172,-185,-198)],[at(-175,y) for y in(-172,-185,-198)],'orator',at(147,-214.7),'below hall',at(*XH(0,-20)),at(*XH(0,-26)))
