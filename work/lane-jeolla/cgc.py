"""writes regions/cheonggye.json and the site file that shows it. run from scripts/diorama with PYTHONPATH=."""
import json,os,numpy as np
from cheonggye import MID,anchor,EDGE
from cheongtower import tidy
S=os.environ['S']; D=json.load(open(S+'/cg/osm.json')); WY={w['id']:w for w in D['ways']}; A=lambda v:np.asarray(v,float); C=lambda x:float(MID(x))
W=[]; SKIP=set()
def put(id,make,where,turn=-90,name='',z=0.,r=12,keep=.5,**a): W.append(dict(id='cgc-'+id,name=name,make=make,at=[round(float(v),2) for v in where],turn=turn,clear=False,keep=keep,r=r,z=z,**({'args':a} if a else {})))
put('spring','cgspring',(-240.5,22.),name='스프링',r=10)
put('falls','cgfalls',anchor((-164.3-120.9)/2),name='청계폭포',r=34)
put('mojeon','cgarched',anchor((-120.7-93.)/2),name='모전교',r=21)
put('banks','cgformal',anchor((-94.5+40.)/2),name='청계천 산책로',r=70)
put('gwangtong','cgbeamed',anchor((39.8+54.2)/2),name='광통교',r=16)
put('reach','cgnatural',anchor((54.2+176.)/2),name='청계천 산책로',r=63)
put('gwanggyo','cgroadbridge',anchor(200.),name='광교',r=28)
put('reach-east','cgnatural',anchor((223.+345.)/2),r=64,x0=223.,x1=345.,bridge=0,stones=[],seed=9,detail=0)
TW={223166193:dict(n=20,fh=4.7,base=11.,kind='louvre',wall='satinsteel',glass='aquaglass',bay_w=5.,tol=.9),
 332565589:dict(n=16,fh=4.1,base=6.,kind='net',wall='cleanwhite',glass='deepglass',bay_w=4.5,E=dict(kind='blank',wall='brownpanel',bay_w=3.),N=dict(kind='blank',wall='brownpanel',bay_w=3.),screen=('E',1.5,20.,30.,58.)),
 1002205229:dict(n=8,fh=3.9,base=4.,kind='grid',wall='oldgranite'),
 141957173:dict(n=35,fh=4.2,base=11.,kind='curtain',wall='slatepaint',glass='stormglass',bay_w=4.5),
 142096706:dict(n=20,fh=3.8,base=6.,kind='ribbon',wall='cleanwhite',glass='deepglass',bay_w=5.,W=dict(kind='slots',wall='cleanwhite',slot=1),SE=4.2,SW=1.6),
 141957167:dict(n=21,fh=3.95,base=6.,kind='grid',wall='terracotta',bay_w=3.6),
 233593630:dict(n=18,fh=4.1,base=6.,kind='curtain',wall='steel',glass='curtainglass',bay_w=5.),
 141957146:dict(n=13,fh=3.9,base=5.,kind='ribbon',wall='ashstone',glass='stormglass'),
 332565592:dict(n=29,fh=4.0,base=8.,kind='grid',wall='precast',bay_w=3.8),
 332565595:dict(n=15,fh=3.95,base=6.,kind='curtain',wall='sheetgrey',glass='deepglass',bay_w=3.0),
 332565598:dict(n=15,fh=3.95,base=6.,kind='strips',wall='stonepanel',glass='deepglass',bay_w=3.1,open_=.56),
 332565607:dict(n=14,fh=3.9,base=5.,kind='strips',wall='peachpanel',glass='deepglass',bay_w=4.4,open_=.44,sign=('S',2.2,24.,3.0,'효령빌딩','bluepaint')),
 332565609:dict(n=13,fh=3.9,base=5.,kind='grid',wall='limewash',bay_w=3.8),
 332565601:dict(n=24,fh=4.1,base=8.,kind='curtain',wall='sheetgrey',glass='azureglass',bay_w=4.5),
 332565604:dict(n=24,fh=3.95,base=7.,kind='grid',wall='ashstone',glass='deepglass',bay_w=3.1),
 256815224:dict(n=16,fh=4.0,base=6.,kind='spots',wall='cleanwhite',glass='deepglass',bay_w=6.),
 142096704:dict(n=16,fh=4.0,base=5.,kind='net',wall='seamgrey',glass='bronzeglass'),
 332565611:dict(n=15,fh=3.9,base=5.,kind='ribbon',wall='limewash',glass='deepglass'),
 358297322:dict(n=14,fh=4.1,base=6.,kind='ribbon',wall='seamgrey',glass='deepglass',bay_w=4.5),
 506246962:dict(n=18,fh=4.0,base=6.,kind='ribbon',wall='oldgranite',glass='deepglass')}
DIR=dict(E=0,N=90,W=180,S=-90)
for i,v in TW.items():
    w=WY[i]; SKIP.add(f'way/{i}'); q=tidy(w['q'],v.pop('tol',1.6)); c=(q.min(0)+q.max(0))/2; e=np.roll(q,-1,0)-q; o=np.degrees(np.arctan2(-e[:,0],e[:,1])); near=lambda d:[k for k in range(len(q)) if abs((o[k]-DIR[d]+180)%360-180)<46]
    sides={k:v[d] for d in DIR if d in v for k in near(d)}; rd={}
    for d,s in(('SE',(1,-1)),('SW',(-1,-1)),('NE',(1,1))):
        if d in v: rd[int(np.argmax((q-c)@A(s)))]=v.pop(d)
    [v.pop(d,None) for d in DIR]
    if 'sign' in v: d,*rest=v['sign']; k=max(near(d),key=lambda k:np.hypot(*e[k])); v['sign']=[k,*rest]
    if 'screen' in v: d,*rest=v['screen']; k=max(near(d),key=lambda k:np.hypot(*e[k])); v['screen']=[k,*rest]
    put(f'tower-{i}','outlinetower',c,name=w['t'].get('name',''),r=round(float(np.hypot(*(q-c).T).max()),1),ring=[[round(float(a),2) for a in p-c] for p in q],**v,**({'sides':sides} if sides else {}),**({'round_':rd} if rd else {}))
q=A(WY[142096705]['q']); SKIP.add('way/142096705'); put('gwanghwamun','steppedfront',q.mean(0),name='광화문빌딩',r=32,w=33.,d=52.,n=16)
# streets beside the water, drawn across their real width
X=np.arange(-262.,241.,8.); lane=lambda a,b,x0=-262.,x1=240.:(lambda X:[[round(float(x),1),round(C(x)+a,2)] for x in X]+[[round(float(x),1),round(C(x)+b,2)] for x in X[::-1]])(np.linspace(x0,x1,int((x1-x0)/8)+1)); N_,S_=(16.4,23.4),(-21.4,-14.9); BR=[(-121.,-93.),(177.,223.)]; B=[]
def bed(ring,mat,up,cell=4.): B.append(dict(ring=ring,mat=mat,cell=cell,up=up,sharp=1))
bed(lane(23.4,30.,-262,240),'greypaver',.05); bed(lane(-31.,-21.4),'greypaver',.05); bed(lane(12.9,16.4,-172,177),'greypaver',.05); bed(lane(-14.9,-12.9,-172,177),'greypaver',.05); bed(lane(*N_),'tarmac',.06); bed(lane(*S_),'tarmac',.06)
bed([[-270,C(-262)-14.9],[-172.6,C(-172)-14.9],[-172.6,C(-172)+16.4],[-270,C(-262)+16.4]],'plazastone',.05)
for k,x in enumerate(np.arange(-262,-176,6.)): bed([[x,C(x)-14.6],[x+.9,C(x)-14.6],[x+.9,C(x)+16.1],[x,C(x)+16.1]],'darkgranite',.075,3.)
for t in(-9.,-3.,3.,9.): bed(lane(t,t+.9,-268,-175),'darkgranite',.08,3.)
L3=lambda t,a,b,n=18:[[round(float(x),1),round(C(x)+t,2),.06] for x in np.linspace(a,b,n)]
put('marks','roadmarks',(0,0),r=270,solid=[L3(t,a,b) for t in(16.7,23.1,-21.1,-15.2) for a,b in((-255,-124),(-90,174))],dashed=[L3(t,a,b) for t in(19.9,-18.1) for a,b in((-250,-126),(-88,172))])
# ways that run along or over the cut are drawn by the makers
near=lambda w:all(abs(y-C(x))<(27 if w['t'].get('highway') in('tertiary','secondary','unclassified','residential','service') else 30) for x,y in w['q'] if -275<x<240) and any(-275<x<240 for x,y in w['q'])
for w in D['ways']:
    t=w['t']; hw=t.get('highway') or t.get('waterway') or t.get('man_made')=='bridge' or t.get('area:highway')
    if t.get('building'): continue
    if (hw or t.get('natural')=='water' or t.get('leisure') or t.get('landuse')=='grass') and near(w): SKIP.add(f"way/{w['id']}")
M=json.load(open('../../public/dioramas/tours/tour-129507.json')); inst=lambda l:A(l).reshape(-1,2)*[1,-1]
for k in('paths','areas'):
    for p in M[k]:
        q=inst(p.get('line') or p['ring']); i=(q[:,0]>-275)&(q[:,0]<352)
        if p['kind'] in('water','stream','river') and i.any() and np.abs(q[i][:,1]-MID(q[i][:,0])).min()<20: SKIP.add(p['osm'])
        elif i.any() and (np.abs(q[i][:,1]-MID(q[i][:,0]))<27).all() and i.mean()>.6: SKIP.add(p['osm'])
# street trees: one row on the water side, one before the buildings; a small grove by the tower on the north side and round the square
r=np.random.default_rng(3); T=[]; tree=lambda x,t,s,leaf='broadleaved':T.append([round(float(x),1),round(C(x)+t,1),leaf,round(float(s),2)])
gap=lambda x:any(a-3<x<b+3 for a,b in BR)
for t,x0,x1,s,st in((14.9,-168,176,.52,6.8),(25.6,-255,176,.84,8.5),(-14.,-168,176,.48,7.2),(-23.6,-250,176,.86,8.5)):
    for x in np.arange(x0,x1,st): gap(x) or tree(x+r.normal(0,.5),t+r.normal(0,.15),s*r.uniform(.85,1.18))
for x,y in zip(r.uniform(-44,46,34),r.uniform(33,60,34)): T.append([round(float(x),1),round(float(y),1),'broadleaved',round(float(r.uniform(.8,1.15)),2)])
for x,y in((-262,6),(-256,2),(-262,14),(-262,36),(-256,39),(-262,28)): T.append([x,y,'needleleaved',round(float(r.uniform(.6,.8)),2)])
lamps=[[round(float(x),1),round(C(x)+t,2),8.,1] for t in(15.6,-14.5) for x in np.arange(-160,172,29.) if not gap(x)]; put('lamps','lampposts',(0,0),r=175,at=lamps)
cars=[]; rr=np.random.default_rng(6)
for t,h,xs in((18.2,180,(-210,-176,-60,-18,22,70,128,160)),(21.6,180,(-190,-40,46,110)),(-16.6,0,(-226,-150,-72,-30,6,60,98,150)),(-19.8,0,(-196,-60,34,120))): cars+=[[x,round(C(x)+t,2),.10,round(h+float(np.degrees(np.arctan(C(x+1)-C(x)))),1),'c' if rr.random()<.72 else 'v'] for x in xs]
put('cars','roadcars',(0,0),r=230,at=cars)
ring=[[round(float(x),2),round(C(x)+s*(EDGE-.06),2)] for s,xs in((1,np.linspace(-172.3,345,60)),(-1,np.linspace(345,-172.3,60))) for x in xs]
R=dict(name='청계천',origin=dict(lat=37.5690,lon=126.9805),zones=[[[-130,-20],[130,-34],[130,26],[-130,46]]],style='sa',soil=False,face=0,bank=0.,level=[[0,0,1300,0.]],channels=[dict(ring=ring,top=-4.3,depth=4.3)],skip=sorted(SKIP),works=W)
json.dump(R,open('regions/cheonggye.json','w'),ensure_ascii=False,indent=1)
clear=[[round(float(x),1),round(C(x)+t,1),8.] for x in np.arange(-262,350,9.) for t in(-9,0,9)]+[[round(float(x),1),round(C(x)+t,1),4.6] for x in np.arange(-262,240,7.) for t in(18,22,-17,-20)]
E_=[[round(float(x),1),round(C(x)+t,1)] for t,xs in((31,np.linspace(-270,345,24)),(-32,np.linspace(345,-270,24))) for x in xs]
json.dump(dict(main='cgc-banks',view=[-88,8.6,4.4,40,-2.6,12],radius=450.,infill=False,hour=12,pine=.1,pondtone=[1.38,1.06,.72],beds=B,plant=T,clear=clear,empty=[E_]),open('sites/tour-129507.json','w'),ensure_ascii=False,indent=1); print(len(W),'works',len(SKIP),'skipped',len(T),'trees',os.path.getsize('regions/cheonggye.json'))
