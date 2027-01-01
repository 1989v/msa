"""writes sites/tour-775394.json and its lines in landmarks.json"""
import json,re,numpy as np,land
SID='tour-775394'; R=land.Relief(37.5726489283,126.9769547555,450); z=lambda x,y:round(float(R.at(x,y)),2)
rng=np.random.default_rng(11)
rect=lambda x0,x1,y0,y1:[[x0,y0],[x1,y0],[x1,y1],[x0,y1]]
east=[[-47.5,-249],[2,-249],[7,-246.5],[9,-238],[9.5,-215],[10.5,-200],[12.5,-140],[12.5,-60],[11.5,-5],[10,20],[7,45],[5.5,120],[4.6,180],[3.6,238],[1.5,250],[-3,258],[-9,263.5],[-17,266.5],[-30,269],[-50,272]]; west=[[-50,272],[-49.5,160],[-48.5,80],[-48.5,-44],[-47.5,-110],[-47.5,-249]]; pave=east+west[1:-1]
green=dict(hall=rect(-46,-31,-37,18),south=rect(-41,-9,-138,-80),west1=rect(-45.5,-36,-214,-170),west2=rect(-31,-20,-228,-170),time=rect(-46,-24,86,119),north=rect(-47,-20,147,184))
lawns=dict(yuk1=rect(-25,-14.7,187,209),yuk2=rect(-23,-8,212,235),strip1=rect(-46.5,-39.5,193,217),strip2=rect(-45,-38.2,223,255))
walks=[rect(-26.6,-23.2,-139,-79)]
wet=[rect(-9.5,8.4,-236,-175)]
beds=[dict(ring=pave,mat='plazastone',cell=4.,up=.05,sharp=1)]+[dict(ring=q,mat='darkgranite',cell=3.,up=.07,sharp=1) for q in wet]+[dict(ring=q,mat='lawn',cell=3.,up=.11,sharp=1) for q in [*lawns.values()]]+[dict(ring=q,mat='duff',cell=3.,up=.13,sharp=1) for q in green.values()]+[dict(ring=q,mat='plazastone',cell=3.,up=.15,sharp=1) for q in walks]
plant=[]
def grove(q,d,shrub,skip=()):
    x0,y0=np.min(q,0); x1,y1=np.max(q,0); P=[]
    for _ in range(4000):
        p=rng.uniform([x0+1.2,y0+1.2],[x1-1.2,y1-1.2])
        if all(np.hypot(*(p-o))>d for o in P) and not any(a<p[0]<b and c<p[1]<e for a,b,c,e in skip): P.append(p)
    out=[[round(float(p[0]),1),round(float(p[1]),1),'broadleaved',round(float(rng.uniform(.78,1.12)),2)] for p in P]
    for _ in range(int((x1-x0)*(y1-y0)*shrub)):
        p=rng.uniform([x0+.8,y0+.8],[x1-.8,y1-.8])
        if not any(a<p[0]<b and c<p[1]<e for a,b,c,e in skip): out.append([round(float(p[0]),1),round(float(p[1]),1),'broadleaved',round(float(rng.uniform(.28,.5)),2)])
    return out
for k,q in green.items(): plant+=grove(q,8.5 if k=='hall' else 4.6,.05,[(-28,-22,-150,-70)] if k=='south' else ())
pots=[[8.0-.0*i,-128+i*7.5] for i in range(9)]+[[1.5,y] for y in(88,92,96,128,132,136,140,160,168,176,184,192,200,208)]
site=dict(main='sejong',empty=[pave,[[-60,-260],[30,-260],[30,300],[-60,300]]],view=[3,4,3.2,-4.0,29,7.0],skip=['세종이야기','way/380883710','way/1551642256','way/1551642257','way/1551642268'],beds=beds,plant=plant+[[x,y,'broadleaved',.36] for x,y in pots],clear=[[x,y,9] for x in(-42,-27,-12,3) for y in range(-245,262,12)]+[[x,y,11] for x in range(-85,66,15) for y in range(262,348,15)])
def dump(d): return '{\n'+',\n'.join(f' {json.dumps(k)}: {json.dumps(v,ensure_ascii=False)}' for k,v in d.items())+'\n}\n'
open(f'sites/{SID}.json','w').write(dump(site))
def rail(q,step=6.):
    q=np.array(q,float); d=np.r_[0,np.cumsum(np.hypot(*np.diff(q,axis=0).T))]; t=np.linspace(0,d[-1],int(d[-1]/step)+1); return [[round(float(np.interp(v,d,q[:,0])),1),round(float(np.interp(v,d,q[:,1])),1)] for v in t]
def tower(i,name,at,skip,**k): return dict(id='gw-'+i,name=name,make='avenuetower',at=at,flat=0,args=k,skip=skip)
towers=[tower('govt','정부서울청사',[-160,248],['way/196076051'],w=32,d=103,n=19,kind='fins',bay=8.6,fh=3.8,wall='oldgranite',glass='glass',roof=None,wings=[[-38,-16,-34,30,14],[-52,-16,-72,-33,10],[-53,-16,30,59,14]]),
 tower('govt-annex','정부서울청사 별관',[-173.8,96.5],['way/196076050'],w=43,d=42,n=18,kind='grid',bay=3.7,fh=3.85,wall='plazastone',corner=3.2,roof=[.62,.62,7]),
 tower('us-embassy','주한미국대사관',[78.6,60.2],['way/196079106'],w=21.6,d=59.6,n=7,kind='decks',bay=4.3,fh=3.4,base=3.6,wall='limewash',glass='glass',foot='concrete',roof=[.5,.3,4]),
 tower('history-museum','대한민국역사박물관',[86.6,140.8],['way/141957171','way/1215689839'],w=46.5,d=61,n=6,kind='decks',bay=6.,fh=4.2,base=6.,wall='white',glass='curtainglass',roof=[.7,.45,6]),
 tower('kt-west','KT광화문빌딩 West',[81,-55],['way/141957176'],w=36,d=89,n=13,kind='veil',bay=6.,fh=4.,base=7.,wall='white',glass='curtainglass',roof=[.6,.5,4]),
 tower('kyobo','교보생명빌딩',[94.8,-185.6],['way/141957172'],w=54,d=92,n=20,kind='piers',bay=5.2,fh=3.85,base=9.,wall='brownbrick',glass='pane',roof=[.7,.7,5]),
 tower('hyundai','현대해상빌딩',[-70.4,-188.6],['way/142096702'],w=39,d=33.6,n=14,kind='grid',bay=3.6,fh=3.65,base=6.,wall='oldgranite',roof=[.6,.6,5]),
 tower('post','광화문우체국',[90,-314],['way/141957147'],w=50,d=40,n=11,kind='decks',bay=5.,fh=4.,base=6.,wall='granite',glass='glass'),
 tower('d-tower','D타워',[175.4,-189],['way/506252766'],w=38,d=117,n=23,kind='veil',bay=6.4,fh=4.2,base=7.,wall='steel',glass='curtainglass'),
 tower('four-seasons','포시즌스호텔 서울',[-140,-220],['way/537163288'],w=52,d=50,n=24,kind='veil',bay=5.2,fh=3.9,base=7.,wall='granite',glass='curtainglass'),
 tower('kt-east','KT광화문빌딩East',[164.6,-72],['way/525629947'],w=48,d=52,n=24,kind='veil',bay=6.,fh=4.3,base=6.,wall='steel',glass='curtainglass'),
 tower('twin-tree','케이트윈타워',[182.5,228],['way/223158453'],w=48,d=50,n=14,kind='veil',bay=5.,fh=4.1,base=6.,wall='steel',glass='glass'),
 tower('ima','이마빌딩',[178.6,140],['way/196077510'],w=42.6,d=39.6,n=13,kind='grid',bay=4.2,fh=3.9,base=6.,wall='brownbrick',glass='glass'),
 tower('daelim','대림빌딩',[181.6,97],['way/196077511'],w=38.6,d=35.6,n=11,kind='grid',bay=4.2,fh=4.,base=6.,wall='granite')]
run=[[-35.8,y] for y in range(246,186,-6)]
L=[dict(id='sejong',name='세종대왕 동상',make='kingstand',at=[-4,29],flat=16,skip=['way/380883710']),
 dict(id='yi-sunsin',name='이순신 장군 동상',make='admiralstand',at=[-.4,-185.8],flat=14),
 dict(id='yi-fountain',name='',make='spouts',at=[-.4,-194.2],clear=False),
 dict(id='sejong-instruments',name='혼천의 · 측우기 · 앙부일구',make='instruments',at=[-3.6,3.1]),
 dict(id='sejong-center',name='세종문화회관',make='concerthall',at=[-57,-7.6],flat=44,skip=['way/223158436','way/223158439','way/543729862']),
 dict(id='gratitude-blades',name='감사의 빛 23',make='blades',at=[-38,54],args=dict(rise=.0075)),
 dict(id='gwang-shelter-1',name='',make='busshelter',at=[1.8,72.8],skip=['way/1551642256']),
 dict(id='gwang-shelter-2',name='',make='busshelter',at=[1.3,112.5],skip=['way/1551642257']),
 dict(id='saheonbu-pit',name='사헌부 문 터',make='pitcanopy',at=[-37.6,132],flat=13,skip=['way/1551642268']),
 dict(id='history-runnel',name='역사물길',make='runnel',at=[0,0],args=dict(at=[[x,y,z(x,y)+.05] for x,y in run]),z=0,clear=False),
 dict(id='hangeul-jets',name='한글분수',make='letterjets',at=[-33,-152.5],flat=11),
 dict(id='water-tunnel',name='터널분수',make='watertunnel',at=[-24.9,-109]),
 dict(id='gwang-pots',name='',make='planterpots',at=[0,0],args=dict(at=[[x,y,z(x,y)+.04] for x,y in pots]),z=0,clear=False)]
W_=[[11,247.8],[12.8,163],[16.5,-7],[18.6,-106],[19.3,-136.6],[12.3,-238.8]]; E_=[[20.5,247.8],[23.2,162.8],[26.8,52.7],[28.2,8.1],[28.7,-6.9],[32,-114],[31.3,-133.8],[26.4,-239]]
def shift(q,o):
    q=np.array(rail(q,8.),float); t=np.gradient(q,axis=0); t/=np.hypot(*t.T)[:,None]; return q+np.c_[-t[:,1],t[:,0]]*o
def cut(q): # leave the crossings free
    out=[[]]
    for x,y in q:
        if 165<y<183 or y>243 or y<-236: out.append([]) if out[-1] else None
        else: out[-1].append([round(float(x),2),round(float(y),2),z(x,y)])
    return [o for o in out if len(o)>1]
lines=lambda q,O:[p for o in O for p in cut(shift(q,o))]; m_=[[ (np.interp(-y,[-p[1] for p in W_],[p[0] for p in W_])+np.interp(-y,[-p[1] for p in E_],[p[0] for p in E_]))/2,y] for y in np.arange(243,-237,-8.)]
def Z_(p,q,b):
    p,q=np.array(p,float),np.array(q,float); u=(q-p)/np.linalg.norm(q-p); n=np.array([-u[1],u[0]])*b/2; return [p.tolist(),q.tolist(),b,[z(*(o+s*n)) for o in(p,q) for s in(-1,1)]]
marks=dict(solid=lines(W_,(5.7,-5.7))+lines(E_,(5.7,)),dashed=lines(W_,(-2.85,0,2.85))+lines(E_,(-2.85,0,2.85)),yellow=cut(m_),zebra=[Z_([5.2,174],[32.6,174],7.6),Z_([4.8,252.3],[32.6,252.3],11.5),Z_([25.5,301],[38.5,275.5],10.5),Z_([-13,271],[-13,290.5],9),Z_([10,-243.5],[35,-243.5],8)])
L+=[dict(id='gwang-lanes',name='',make='roadmarks',at=[0,0],args=marks,z=0,clear=False)]
L+=towers+[dict(id='gwang-kerbs',name='',make='kerbs',at=[0,0],args=dict(lines=[[[x,y,z(x,y)] for x,y in rail(q)] for q in(east,west)]),z=0,clear=False)]
T=open('landmarks.json').read().split('\n'); ids={l['id'] for l in L}|{'sejong','yi-sunsin'}; idx=min(i for i,t in enumerate(T) if '"id": "sejong"' in t); T=[t for t in T if not any(f'"id": "{k}"' in t for k in ids)]
def line(l):
    x,y=l.pop('at'); k=111320*np.cos(np.radians(37.5726489283)); d=dict(id=l.pop('id'),name=l.pop('name'),make=l.pop('make')); d['from']=[SID,x,y]; d['face']=-90; d.update(l); d.update(turn=-90,lat=round(37.5726489283+y/110574,7),lon=round(126.9769547555+x/k,7)); return json.dumps(d,ensure_ascii=False)+','
T[idx:idx]=[line(dict(l)) for l in L]; open('landmarks.json','w').write('\n'.join(T)); json.loads('\n'.join(T)); print(len(plant),'plants')
