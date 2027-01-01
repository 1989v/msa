"""국립민속박물관: 구역 파일, 장소 파일, landmarks.json 의 folk-* 줄을 쓴다"""
import json,math,sys,numpy as np
B='tour-2608977'; o=(37.5816745310255,126.978889955558); kx=111320*math.cos(math.radians(o[0])); G=np.array([4.,-22.8]); TA=-93.6
a=math.radians(3.6); U=np.array([math.cos(a),-math.sin(a)]); V=np.array([math.sin(a),math.cos(a)]); X=lambda u,v:[round(float(c),2) for c in G+u*U+v*V]; Q=lambda *p:[X(*q) for q in p]; P0=-1.6
E_=[]
def add(i,name,make,xy,turn,args={},skip=(),z=None,**k):
    x,y=map(float,xy); e=dict(id=i,name=name,make=make,**{'from':[B,round(x,2),round(y,2)]},face=turn,args=args,turn=turn,**({'skip':[f'way/{w}' if isinstance(w,int) else w for w in skip]} if skip else {}),lat=round(o[0]+y/110574,7),lon=round(o[1]+x/kx,7),**k)
    if z is not None: e['z']=round(z,2)
    E_.append(e)
SK=[370282507,370282508,370282509,370282512,370282513,370282520,370282534,370282535,370284002,370284004,446844582,'relation/5501516','relation/5501519','relation/5501520','relation/5501521']
TOW=dict(levels=[dict(w=11.9,d=11.9,nx=5,ny=5,along=[1.9,2.7,2.7,2.7,1.9],across=[1.9,2.7,2.7,2.7,1.9],over=2.15),dict(w=9.8,d=9.8,nx=5,ny=5,along=[1.3,2.4,2.4,2.4,1.3],across=[1.3,2.4,2.4,2.4,1.3],over=2.4),dict(w=7.35,d=7.35,nx=3,ny=3,over=2.2),dict(w=5.25,d=5.25,nx=3,ny=3,along=[1.35,2.55,1.35],across=[1.35,2.55,1.35],over=2.2),dict(w=3.3,d=3.3,nx=1,ny=1,over=2.35,between=True,roof='moim',wall='plain')],eaves=[3.9,6.9,9.9,12.8,15.8],top=17.6,tip=3.6)
EAST=dict(levels=[dict(w=16.9,d=14.9,nx=5,ny=4,along=[2.6,3.9,3.9,3.9,2.6],across=[2.6,4.85,4.85,2.6],over=3.3),dict(w=14.,d=12.,nx=5,ny=4,along=[1.2,3.87,3.86,3.87,1.2],across=[1.2,4.8,4.8,1.2],over=2.94,wall='slat'),dict(w=10.7,d=8.7,nx=3,ny=2,over=2.87,wall='slat',roof='pal')],eaves=[5.3,9.7,14.1],top=18.,steps=2,between=True,drop=.35,squat=.8)
WEST=dict(levels=[dict(w=27.5,d=17.9,nx=7,ny=5,over=2.9),dict(w=25.1,d=15.5,nx=7,ny=5,over=2.9,wall='plain',roof='pal')],eaves=[3.9,6.9],top=13.2,steps=2,between=True,drop=.35,squat=.8)
add('folk-museum','국립민속박물관','highhall',G,TA,TOW,SK,P0+14.5,r=60)
add('folk-stairs','','terraces',G,TA,dict(windows=[[[[4.1,6.8],[7.5,10.2],[21.8,24.5],[25.2,27.9]],[[6,11],[17,20.6],[27,30.6],[35,38.6]],[[3.6,7.2],[11.6,15.2],[21.6,25.2],[31,36]]],[[[7.1,9.1],[16.3,18.3]],[[4,7.6],[14.2,18.4]],[[7.8,12.],[18.6,22.2]]]]),z=P0,clear=False)
add('folk-west','','westwing',G,TA,dict(sign='국립민속박물관'),z=P0,clear=False)
add('folk-hall-west','','highhall',X(-18.5,52.4),TA,WEST,z=P0+6.1,clear=False)
add('folk-hall-east','','highhall',X(45.9,32.3),round(TA-90,1)+360,EAST,z=P0+6.1,clear=False)
flat=lambda *b,**k:dict(box=list(b),**k)
add('folk-wing','어린이박물관','wings',G,TA,dict(
 blocks=[flat(-20,10,13.6,67.5,-1,6.1,edge=0),flat(10,20.6,13.6,49.7,-1,6.1,edge=0),flat(20.6,64.5,12,49.8,-1,6.1,edge=0),
  flat(20.9,64.7,-1.5,12,-1.2,5.7,win=dict(r=[[2,11.5,1.0,3.2]])),flat(29.2,64.7,-10,-1.5,-1.2,5.7,win=dict(f=[[.8+a*5.75,6.0+a*5.75,.35,1.15] for a in range(6)],r=[[1,7.6,.35,3.2]],l=[[1,7.6,.2,3.0]])),
  flat(20.9,29.6,-13.2,-8.6,3.35,3.85,mat='white',roof='white',edge=.05)],
 teeth=[dict([('from',[-11.2,35.2,6.1]),('to',[20.8,20.1,6.1])],n=11,l=[8,12,15.5,16,16,16,16,16,15.5,12,8],w=3.0,h=1.5,turn=39.6)],
 words=[dict(text='어린이박물관',at=[[21.4,-13.2],[29.1,-13.2]],z=4.4,e=1.0)],rails=[[[29.6,-9.7],[64.4,-9.7],5.7,.75],[[64.4,-9.7],[64.4,11.7],5.7,.75]]),z=P0,clear=False)
add('folk-rear','','wings',G,TA,dict(blocks=[flat(-46.5,-10.9,67.6,88.2,-1,8.6,win=[[5.6,7.4]]),flat(-37,-16,72,83,8,11.4,win=[[9.2,10.6]]),flat(17.4,33.1,50.6,73.1,-1,9.0,win=[[5.6,7.4]]),flat(33.1,50.2,52.9,71.5,-1,8.0,win=[[5.2,6.9]]),flat(50.2,58,53.2,60.3,-1,6.6),
  flat(-16.4,4.,83.4,93.6,0,9.0,mat='sheetgrey',roof='tileb',edge=.02),flat(-46.7,-36.4,92.8,97.3,2,9.4,mat='greybrick',edge=.1)]),z=P0,clear=False)
add('folk-child','','wings',G,TA,dict(blocks=[flat(67.8,77.2,10.3,31.8,-1.4,6.6,roof='slateblue',win=dict(l=[[2,19,1.2,3.4]])),flat(77.2,86.6,-10.7,31.9,-1.4,6.6,win=dict(f=[[1.4,8,1.2,3.4]],l=[[21.5,33.5,1.2,3.4]],r=[[2,40,1.6,3.2]])),flat(68.2,77.2,-10.9,-2.8,-1.4,6.6,win=dict(f=[[1.2,7.8,1.2,3.4]],b=[[1,8,1.2,3.4]]))]),z=P0,clear=False)
# 추억의 거리와 마당의 전시물
SKS=[370282521,370282522,370282523,370282524,370282525,370282526,370282528,370282529,370282530,370282531,370282532,370283105,370283106,301277519]
D_='door'; Wn='win'
def st(i,nm,xy,turn,skip=(),make='shop',**a): add('folk-'+i,nm,make,xy,turn,a,skip)
st('school','북촌국민학교',(61,-107.7),89,(370282530,),'school',w=12.4,d=8.2,name='북촌국민학교')
st('radio','종합전파사',(83.,-56.8),180,(),w=8.4,d=5.1,h=2.75,roof=None,wall='brickred',parapet=1.15,canopy=dict(out=.7),
 front=[[-3.7,-3.0,.7,2.1,Wn,'maroon'],[-2.6,-.6,.3,2.3,'shop','maroon'],[-.4,1.4,.3,2.3,'shop','maroon'],[1.8,3.6,.02,2.15,D_,'maroon']],left=[[-1.8,1.2,.9,2.1,Wn,'maroon']],signs=[[-3.4,-.4,2.98,3.8,'종합전파사','white','navy',.24],[.0,2.0,2.98,3.7,'전축','yellow','orangered',.24],[2.2,3.9,2.98,3.7,'라디오','white','orangered',.24]])
st('tearoom','약속다방',(83.,-65.5),180,(370282523,),w=8.2,d=5.1,h=2.5,roof='claytile',tone=.44,rise=1.25,wall='limewash',dado=[.75,'greybrick'],
 front=[[-3.6,-1.5,.9,2.1,Wn,'timber'],[-.9,.9,.02,2.15,D_,'timber'],[2.0,3.3,1.1,2.0,Wn,'timber']],left=[[-1,1,1.0,2.0,Wn,'timber']],signs=[[-1.3,1.3,2.55,3.15,'약속다방','orangered','white',.62]],sidesigns=[])
st('barber','화개이발관',(83.3,-76.7),180,(370282532,),w=7.4,d=5.2,h=2.45,roof='sheetroof',tone=.03,rise=1.15,wall='limewash',dado=[.7,'pane'],
 front=[[-3.3,-1.7,.9,2.05,Wn,'timber'],[-1.0,1.0,.02,2.1,D_,'timber'],[1.5,3.2,.9,2.05,Wn,'timber']],signs=[[-1.5,1.5,2.5,3.2,'화개이발관','white','navy',.62]],annex=[-5.1,-3.7,-2.2,.8,2.0,'steel'],barber=[-1.35,1.55])
st('bath','장수탕',(83.6,-46.4),118,(370282528,),w=10.6,d=6.8,h=2.75,roof=None,wall='white',parapet=.55,dado=[1.2,'pane'],
 front=[[-4.6,-3.0,.02,2.1,D_,'timber'],[-2.5,-1.5,1.3,2.1,Wn,'timber'],[-1.0,.6,.02,2.1,D_,'timber'],[1.6,3.4,1.6,2.1,Wn,'timber']],right=[[-1.6,1.6,1.6,2.1,Wn,'timber']],signs=[[-5.0,-2.6,2.5,3.15,'장수탕','white','orangered'],[4.4,4.95,1.0,3.1,'목욕탕','navy','white',.5]],chimney=[-3.6,1.2,6.4,'장수탕'])
st('photo','서울사장',(74.4,-50.),0,(),w=6.,d=4.7,h=2.45,roof='sheetroof',tone=.22,rise=1.1,wall='brownbrick',
 front=[[-2.7,-.9,.75,2.1,'shop','timber'],[-.3,2.2,.02,2.15,D_,'timber']],signs=[[-1.6,1.4,2.5,3.1,'서울사장','stucco','dark',.62]])
st('dress','스타의상실',(74.4,-56.6),0,(),w=6.8,d=4.7,h=2.75,roof=None,wall='limewash',parapet=.95,canopy=dict(out=.55),dado=[.6,'brownbrick'],
 front=[[-3.1,.1,.35,2.3,'shop','steel'],[.7,2.4,.02,2.15,D_,'steel']],signs=[[-2.6,1.4,2.98,3.62,'스타의상실','sheetroof','white',.24],[2.75,3.3,1.0,2.6,'의상실','navy','white',.5]],awn=[[-3.1,.1,2.62,.9,['orangered','white']]])
st('house','',(74.2,-72.6),0,(370282531,370282529),w=8.,d=5.4,h=2.5,roof='sheetroof',tone=.41,rise=1.3,wall='limewash',dado=[.75,'fieldstone'],
 front=[[-3.4,-1.0,.95,2.1,Wn,'sheetroof'],[-.3,.7,.02,2.1,'board','timber'],[1.5,3.4,.95,2.1,Wn,'sheetroof']],right=[[-1.2,1.2,.95,2.1,Wn,'sheetroof']],left=[[-1.2,1.2,.95,2.1,Wn,'sheetroof']])
fr=lambda c,t,r:(c[0]+r*math.cos(math.radians(t)),c[1]+r*math.sin(math.radians(t)))
st('mill-front','',fr((74.2,-64.4),0,3.05),0,(),'frontage',signs=[[-1.5,1.7,2.7,3.25,'풍년상회','stucco','dark']])
st('comic-front','',fr((83.3,-89.8),173,3.6),173,(),'frontage',signs=[[-3.6,-1.2,2.7,3.25,'만나분식','white','orangered'],[-.6,3.0,2.8,3.6,'꾸러기만화','white','dark']],awn=[[-4.3,-2.6,2.5,1.0,['orangered','yellow'],1]])
st('store-front','',fr((78.3,-99.3),133,3.4),133,(),'frontage',signs=[[-3.9,-.3,2.75,3.45,'근대화수퍼','yellow','dark'],[.3,3.5,2.75,3.4,'현대문구','white','navy']],awn=[[-4.2,-.4,2.5,1.2,['orangered','white','yellow','sheetroof'],1]],globes=[[-3.2,-.1,3.75],[-1.6,-.1,3.75],[0,-.1,3.75],[1.6,-.1,3.75],[3.2,-.1,3.75]],bench=[[2.6,-1.3,0]])
st('studio','전통문화체험스튜디오',(47.4,-137.4),2,(301277519,),w=24.,d=13.5,h=3.4,roof='sheetroof',tone=.465,rise=2.1,over=.7,wall='limewash',dado=[1.0,'greybrick'],
 front=[[-10,-6,1.2,2.8,Wn,'steel'],[-4.5,-.5,1.2,2.8,Wn,'steel'],[1,4,.02,2.6,D_,'steel'],[5.5,9.5,1.2,2.8,Wn,'steel']],back=[[-9,-5,1.2,2.8,Wn,'steel'],[-2,2,1.2,2.8,Wn,'steel'],[5,9,1.2,2.8,Wn,'steel']],left=[[-3,-1,1.2,2.8,Wn,'steel'],[1,3,1.2,2.8,Wn,'steel']])
st('slate','',(48.,-106.2),89,(370282526,370283105),'slatehouse'); st('millstone','',(70.4,-121.5),40,(370283106,),'millshed'); st('zodiac','십이지상',(-53.,-51.),0,(),'zodiac')
import land,os
d=json.load(open(f'../../public/dioramas/tours/{B}.json')); area={q['osm']:[[round(x,1),round(-y,1)] for x,y in np.array(q['ring'],float).reshape(-1,2)[:-1]] for q in d['areas']}
FL=[[Q((-47,-66),(66,-66),(66,-9),(18,-9),(-19,1),(-47,1)),P0,3.,True]]
R=land.Relief(o[0],o[1],450,[]); [R.strand(np.array(q,float),z=h,reach=r,fill=f) for q,h,r,f in FL]; R.settle(); at=lambda x,y:round(float(R.at(x,y)),2)
add('folk-poles','','poles',(0,0),-90,dict(at=[[80.0,-50.5,at(80,-50.5),90],[79.9,-70.9,at(80,-71),90],[79.7,-84.2,at(80,-84),110]],wires=[[0,1],[1,2]]),(),z=0,clear=False)
from shapely.geometry import Point,Polygon,box as rect
near=rect(-96,-150,100,-30); clip=lambda i:[[[round(x,1),round(y,1)] for x,y in g.exterior.coords[:-1]] for g in(lambda q:getattr(q,'geoms',[q]))(Polygon(area[f'way/{i}']).buffer(0).intersection(near)) if g.geom_type=='Polygon' and g.area>12]
GR=[area[f'way/{i}'] for i in(447796156,447796157,447796158,447796159)]; SG=[r for i in(447796739,447796751) for r in clip(i)]; PZ=[area[f'way/{i}'] for i in(447796160,447796161,447796752)]; PK=clip(447797852)
def den(l,step=9.):
    l=l+[l[0]]; out=[]
    for a,b in zip(l[:-1],l[1:]): m=max(1,round(math.dist(a,b)/step)); out+=[[a[0]+(b[0]-a[0])*i/m,a[1]+(b[1]-a[1])*i/m] for i in range(m)]
    return [[round(x,1),round(y,1),at(x,y)] for x,y in out+[l[-1]]]
add('folk-kerbs','','kerbs',(0,0),-90,dict(lines=[den(r) for r in GR+SG],unit=8),(),z=0,clear=False)
LP=[(-28,-48),(-28,-72),(-15,-99),(25,-98),(31,-60),(31,-84),(58,-94),(-54,-68),(-46,-88)]; add('folk-lamps','','lampcrowns',(0,0),-90,dict(at=[[x,y,at(x,y)] for x,y in LP]),(),z=0,clear=False)
pines=[(-24.2,-38,10,.95),(-23.8,-31.5,80,1.05),(-24.4,-25,140,1.),(-23.8,-18.6,200,.9),(-13.5,-49.5,30,1.0)]; add('folk-pines','','pinerow',(0,0),-90,dict(at=[[*X(u,v),at(*X(u,v)),t,k] for u,v,t,k in pines]),(),z=0,clear=False)
# landmarks.json: folk-museum 줄 자리에 folk-* 를 모두 둔다
L=open('landmarks.json').read().split('\n'); new=[json.dumps(e,ensure_ascii=False)+',' for e in E_]; out=[]; done=False
for l in L:
    if l.startswith('{"id": "folk-'):
        if not done: out+=new; done=True
        continue
    out.append(l)
assert done; open('landmarks.json','w').write('\n'.join(out)); json.loads('\n'.join(out))
def wr(p,d): open(p,'w').write('{\n'+',\n'.join(f' {json.dumps(k,ensure_ascii=False)}: {json.dumps(v,ensure_ascii=False)}' for k,v in d.items())+'\n}\n')
rng=np.random.default_rng(3); TR=[]
tree=lambda u,v,kind,k:TR.append([*X(u,v),kind,round(k*rng.uniform(.88,1.12),2)])
tree(15.5,-55,'broadleaved',.5); tree(-17,-62,'broadleaved',.95); tree(17.5,-47,'broadleaved',.5)
def scatter(ring,n,gap,kind,k,keep=lambda x,y:True):
    p=Polygon(ring).buffer(-1.4); x0,y0,x1,y1=p.bounds; got=[]
    for _ in range(4000):
        x,y=rng.uniform(x0,x1),rng.uniform(y0,y1)
        if len(got)>=n: break
        if p.contains(Point(x,y)) and keep(x,y) and all(math.dist((x,y),q)>gap for q in got): got.append((x,y)); TR.append([round(x,1),round(y,1),kind,round(k*rng.uniform(.82,1.18),2)])
scatter(area['way/447796158'],15,4.6,'broadleaved',.62); scatter(area['way/447796157'],4,5,'broadleaved',.6); scatter(area['way/447798405'],26,6,'broadleaved',.95,lambda x,y:math.dist((x,y),(-53,-51))>8 and x<-50); scatter(area['way/447798404'],5,4.5,'needleleaved',.8)
KEEP=(370282521,370282522,370282525); go=json.load(open('regions/gyeongbokgung.json')); sh=np.array([(go['origin']['lon']-o[1])*kx,(go['origin']['lat']-o[0])*110574])
tidy=dict(wood='old',bare=True,foot='fieldstone'); OC=json.loads(json.dumps(go['halls']['오촌댁'])); mv=lambda h:{**h,**tidy,'at':[round(float(v),1) for v in np.array(h['at'])+sh]}; OC={**mv(OC),'also':[mv(h) for h in OC['also']]}
inn=dict(steps=0,paint='plain',wood='old',bare=True,roof='pal',col=2.35,base=.25,over=.85,back='W',side='W',stair=0)
HL={'오촌댁':OC,'way/370282522':{**inn,'at':[83.3,-89.8],'w':8.2,'d':5.7,'nx':3,'ny':2,'turn':173,'front':'DDD','name':'꾸러기만화 · 만나분식'},
 'way/370282521':{**inn,'at':[78.3,-99.3],'w':8.7,'d':5.3,'nx':3,'ny':2,'turn':133,'front':'DDD','name':'근대화수퍼 · 현대문구','also':[{**inn,'at':[74.2,-64.4],'w':7.6,'d':4.8,'nx':3,'ny':1,'turn':0,'front':'BDD','name':'풍년상회'}]},'way/370282525':{**inn,'at':[27.6,-114.9],'w':2.8,'d':2.5,'nx':1,'ny':1,'turn':-91,'wood':'aged','roof':'mat','col':2.3,'base':.35,'front':'V','back':'V','side':'V','name':''}}
zone=[[-60,-46],[-58,-96],[-15,-101],[0,-101],[0,-124],[20,-126],[30,-150],[64,-152],[80,-128],[97,-60],[103,54],[95,102],[-50,102],[-47,-20],[-52,-28],[-62,-30]]
region=dict(name='국립민속박물관',origin=dict(lat=o[0],lon=o[1]),precinct=[],zones=[zone],style='minga',soil=False,face=-93.6,only=['tagged'],skip=[f'way/{w}' if isinstance(w,int) else w for w in SK+[i for i in SKS if i not in KEEP]],trees=TR,halls=HL)
wr('regions/folk.json',region)
bed=lambda r,m,c=2.,up=.05:dict(ring=r,mat=m,cell=2.,up=up,sharp=1)
site=dict(main='folk-museum',view=[*X(-1.5,-87),-.1,*X(0,-22),11.6],floors=FL,skip=region['skip'],
 beds=[bed(r,'lawn',1.5,.07) for r in GR+SG]+[bed(r,'aggregate',1.5,.05) for r in PK]+[bed(r,'blockpaver',1.1,.05) for r in PZ]+[bed(Q((-47,-34),(-21.5,-34),(-21.5,-.2),(-47,-.2)),'blockpaver',1.0,.06),bed([[67,-39],[88,-39],[88,-93],[84.5,-103],[77,-106],[69,-102.6],[53,-101.6],[42,-101.6],[36,-101.6],[36,-91],[48,-87],[57,-79],[63,-69],[65,-65]],'aggregate',1.5,.04),bed([[76.6,-44],[80.6,-44],[80.6,-85],[76.6,-85]],'concrete',1.0,.07)])
wr(f'sites/{B}.json',site); print(len(TR),'trees',len(E_),'nodes')
