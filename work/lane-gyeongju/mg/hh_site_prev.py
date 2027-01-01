import sys,os; sys.path.insert(0,os.path.expanduser('~/.cache/msa-diorama/tools')); sys.path.insert(0,'.')
from regionkit import *; sys.path.insert(0,os.environ['S']); from lanewalls import lanewalls
import place,land; from shapely.geometry import Polygon,Point,LineString; from shapely.ops import unary_union
site_='tour-894027'; d=json.load(open(f'../../public/dioramas/tours/{site_}.json')); O=d['origin']; t=T(); F0=-90
rec={b['osm']:b for b in d['buildings']}
def yard(osm,face,name=None,front=None,main=None,gate=.5,base=.6,**k):
    """courtyard house: the ranges that the outline and its yard give, each turned to the yard and the front range to the street"""
    b=rec[osm]; ws=place.wings(land.ring(b['ring']),holes=[land.ring(h) for h in b['holes']]); c=np.mean([w[:2] for w in ws],0); f=np.array([np.cos(np.radians(face)),np.sin(np.radians(face))]); out=[]
    fr=max(range(len(ws)),key=lambda i:(np.array(ws[i][:2])-c)@f if abs(np.cos(ws[i][4]-np.radians(face)))<.5 else -99)
    for i,(x,y,l,w,a) in enumerate(ws):
        v=np.array([x,y])-c; n=[a+np.pi/2,a-np.pi/2]; to=c-[x,y]; an=max(n,key=lambda q:np.cos(q)*to[0]+np.sin(q)*to[1]); nx=max(1,int(round((l-1.9)/2.5))); ny=2 if w>7.2 else 1
        if abs(np.sin(a-np.radians(face)))<.5:   # a side range runs from the ridge of the front range to that of the back one
            u=np.array([np.cos(a),np.sin(a)]); lo,hi=-l/2,l/2
            for j,(X,Y,L2,W2,A2) in enumerate(ws):
                if j==i or abs(np.sin(A2-a))<.7: continue
                e=(np.array([X,Y])-[x,y])@u; off=abs((np.array([x,y])-[X,Y])@np.array([np.cos(A2),np.sin(A2)]))
                if off>L2/2+1: continue
                if e<0: lo=max(lo,e+1.7)
                else: hi=min(hi,e-1.7)
            x,y=np.array([x,y])+u*(lo+hi)/2; l=hi-lo; nx=max(1,int(round((l-1.9)/2.5)))
        s=dict(turn=round(float(np.degrees(an)),1),bays=[nx,ny],roof='pal' if ny==2 else 'mat',front='D'*nx if ny==1 else ''.join('O' if abs(j-(nx-1)/2)<1.1 else 'D' for j in range(nx)),back='W',side='W',base=base,col=2.5 if ny==1 else 2.8,core='D' if ny==2 else '',steps=0)
        if i==fr: g=int(gate*nx); s.update(turn=face,front=''.join('B' if j==g else 'D' if j>g else 'W' for j in range(nx)),core='')
        if main and i in main: s.update(main[i])
        ov=s.setdefault('over',1.05); nx,ny=s.pop('bays'); side=abs(np.sin(a-np.radians(face)))<.5; s.update(w=round(float(l-(1. if side else 2*ov)),2),d=round(float(w-2*ov),2),nx=nx,ny=ny,at=[round(float(x),1),round(float(y),1)],stair=0 if side else s.get('stair',1))
        out.append((i!=fr,{q:z for q,z in s.items() if z!='' and z is not None}))
    out=[z for _,z in sorted(out,key=lambda q:q[0])]
    for z in out[1:]: z['turn']=round(z['turn']-out[0]['turn']-90,1)   # wings are turned in the frame of the main range
    t.H[osm]=dict(out[0],also=out[1:],paint='plain',bare=True,wood='old',foot='fieldstone',**({'name':name} if name else {}),**k)
R_=lambda k:'relation/'+k; M=lambda *b,**k:dict(bays=list(b),**k)
yard(R_('10980710'),-101,'양진당',main={0:M(13,1,front='WWWDDWWWWDDBW',back='D',turn=-101,roof='mat',col=2.6),1:M(7,2,turn=-101,front='DDDOODD',roof='pal',col=3.0),2:M(5,2,turn=-101,front='DDOOO',back='D',side='D',core='D',roof='pal',col=3.2,base=1.3,over=1.35,rail=True),3:M(4,1,turn=169,front='DDOD'),4:M(4,1,turn=-11,front='DDDD')})
yard(R_('10980709'),-171,'충효당',main={0:M(12,2,turn=-171,front='WBWDDDDOODDD',back='W',side='D',roof='pal',col=3.0,base=1.1,over=1.2,rail=False),1:M(8,2,turn=-171,front='DDOOODDD',roof='pal',col=3.0,base=.8),2:M(3,1,turn=99,front='DDD'),3:M(3,1,turn=-81,front='DDD')})
yard(R_('10975125'),-103,'북촌댁',main={2:M(4,2,turn=-103,front='BDDO',back='W',side='D',core='D',roof='pal',col=2.9,base=.9),3:M(5,2,turn=-103,front='DDOOD',roof='pal',col=3.0,base=.9),0:M(7,2,turn=-13,front='DDDDDWW',roof='pal',col=2.8,base=.8),1:M(7,2,turn=167,front='DODDWBB',roof='pal',col=2.8,base=.8)})
yard(R_('10975122'),-77,'남촌댁',main={1:M(6,2,turn=-77,front='WBDDOO',side='D',core='D',roof='pal',col=2.9,base=.9),0:M(7,2,turn=-77,front='DDDOODD',roof='pal',col=3.0,base=.9)})
yard(R_('10975123'),-70,'가온당'); yard(R_('10975124'),-89); yard(R_('10982427'),-70); yard(R_('10982426'),77,'하동고택',main={3:M(3,1,turn=77,front='DDO',back='W',side='D',roof='pal',col=2.7)})
D=lambda k,*b,**v:t.H.__setitem__(W+k,dict(bays=list(b),steps=0,bare=True,wood='old',foot='fieldstone',**{**dict(front='D'*b[0],back='W',side='W',roof='mat',base=.5),**v}))
D('790243935',12,1,name='충효당 행랑채',turn=-170,front='WWWDWWWBWWDW',back='WWDDWWWBWDDW',col=2.7,base=.7); D('790243938',3,2,name='충효당 사당',turn=-105,front='DDD',base=.9,col=2.9); D('790243939',3,1,name='충효당 사당 삼문',turn=-105,front='GGG',back='W',base=.4)
D('790243934',7,2,name='영모각',turn=-75,roof='pal',front='WWWDWWW',base=.8,col=3.1); t.H[W+'790243934'].pop('bays'); t.H[W+'790243934']=dict(name='영모각',turn=-75,bare=True,wood='old',foot='fieldstone',paint='plain',wings=[M(7,2,turn=-75,front='WWWDWWW',back='W',side='W',roof='pal',col=3.1,base=.8,steps=0),M(4,2,turn=-165,front='WWWW',back='W',side='W',roof='pal',col=3.0,base=.8,steps=0)])
D('790243950',3,1,name='양진당 사당',turn=-96,base=.9,col=2.7); D('790243951',3,1,name='양진당 별묘',turn=-96,base=.6)
D('789364746',7,2,name='북촌댁 별당채',turn=-88,roof='pal',front='DDOODDD',core='D',base=1.0,col=2.9,over=1.2); D('789364749',7,1,name='북촌댁 대문채',turn=-10,front='WWWBWWW',col=2.6); D('789364747',3,1,name='북촌댁 사당',turn=-99,col=2.6)
D('789364712',7,1,name='남촌댁 대문간채',turn=-71,front='WWWBWWW',col=2.6); D('789364716',3,1,name='남촌댁 사당',turn=-79,col=2.6); D('789364715',4,1,name='남촌댁 별당채',turn=13,roof='pal',front='ODDD',col=2.6,base=.7)
D('790435963',4,1,name='하동고택 대문간채',turn=80,roof='cho',front='DDDB',back='WWWB'); D('789364701',6,2,name='주일재 안채',turn=-87,front='WDDODD',col=2.8,base=.7); D('789364700',7,2,name='주일재 사랑채',turn=-78,front='WWBDDOO',col=2.8,base=.8); D('789364703',3,1,name='주일재 광채',turn=2,roof='cho',front='WBW'); D('789364705',1,1,name='주일재 사당',turn=-65)
D('790651300',5,1,name='작천고택',turn=-45,front='WDODD',base=.8,col=2.7); D('790651348',3,1,name='원지정사',turn=100,front='DDO',base=.8,col=2.7); D('790651349',2,2,name='연좌루',turn=102,roof='pal',front='O',back='O',side='O',below='O',floor=1.7,col=4.0,base=.5,over=1.2); D('790651360',3,2,name='빈연정사',turn=107,roof='pal',front='DOO',core='',base=.8,col=2.7)
# raised gate bays
for i,(p,a) in enumerate([((-411.1,-396.9),-101),((-408.3,-456.9),-170),((-300.5,-319.0),-10),((-249.3,-488.1),-71)]): t.new(f'8940270{i+1}',p,3.9,4.6 if i!=1 else 4.9,a,1,1,roof='mat',front='B',back='B',steps=0,col=3.7,base=.5,over=.9)
t.new('89402711',[-300.5,107.5],10.6,5.2,195,4,2,name='옥연정사 살림채',roof='pal',front='OODD',core='D',steps=0,base=.7,col=2.6); t.new('89402712',[-312.5,112.0],8.4,4.6,-85,3,1,name='옥연정사 별당채',roof='pal',front='DDO',steps=0,base=.9,col=2.7); t.new('89402713',[-324.5,105.0],11.0,5.6,-85,4,2,name='옥연정사 사랑채',roof='pal',front='DOOD',core='D',steps=0,base=.9,col=2.7); t.new('89402714',[-289.5,101.0],14.6,3.6,-35,6,1,name='옥연정사 대문간채',roof='mat',front='WWBWWW',back='WWBWWW',steps=0,base=.4,col=2.4)
C1=[[-456,-502],[-388,-500],[-268,-500],[-225,-503],[-180,-440],[-182,-398],[-148,-262],[-350,-240],[-396,-262],[-424,-300],[-512,-322],[-514,-392],[-480,-446],[-456,-440]]
C2=[[-570,-650],[-60,-650],[-20,-500],[14,-490],[14,-450],[-20,-440],[-30,-250],[-150,-196],[-300,-190],[-445,-196],[-486,-226],[-484,-290],[-512,-300],[-570,-340]]
for k_,v_ in t.H.items():
    v_.setdefault('paint','plain'); v_.setdefault('bare',True); v_.setdefault('wood','old'); v_.setdefault('foot','fieldstone')
    for u_ in v_.get('also',[])+v_.get('wings',[]): u_.setdefault('bare',True)
for k_ in(R_('10980710'),W+'790243935',R_('10980709')): t.H[k_].update(wall='mud',foot='mud')
crest=[]; rr=np.random.default_rng(4)
old=[[-365.9,-344.8,0,15,9.5,.85]]
w2=lanewalls(site_,C2,off=2.6,h=1.5,gate=3.4,every=17.,keep=5.,skip=('way/77107849','way/373013717','way/373013727','way/32508603','way/77109411','way/77107833','way/373013732','way/373013722','way/372971615'),extra_block=[C1]); w2=[]
dike=np.array([[-301,-181],[-252,-180],[-205,-179],[-110,-177],[-66,-175],[-27,-174],[-4,-174],[14,-180],[42,-203]],float); L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(dike,axis=0),axis=1))]; tr=[]
for s in np.arange(3,L[-1],8.5):
    p=[np.interp(s,L,dike[:,i]) for i in(0,1)]; tr+=[[round(p[0]+rr.normal()*.6,1),round(p[1]+o+rr.normal()*.4,1),'broadleaved',round(rr.uniform(.75,1.05),2)] for o in(5.5,-5.5)]
obs=unary_union([Polygon(land.ring(b['ring'])).buffer(4.2) for b in d['buildings']]+[LineString(np.array(p_['line'] if 'line' in p_ else p_['points'],float).reshape(-1,2)*[1,-1]).buffer(3.4) for p_ in d['paths'] if len(p_.get('line',p_.get('points',[])))>=4]+[Point(-366,-345).buffer(14),Point(-430,-110).buffer(1)]+[LineString(w['line']).buffer(2.2) for w in w2]); V=Polygon(C1).union(Polygon(C2)).buffer(-6); n_=0
for _ in range(9000):
    p=Point(rr.uniform(-570,14),rr.uniform(-650,-190))
    if V.contains(p) and not obs.contains(p): tr.append([round(p.x,1),round(p.y,1),'needleleaved' if rr.random()<.12 else 'broadleaved',round(float(np.clip(rr.gamma(5,.115),.28,1.05)),2)]); obs=obs.union(p.buffer(5 if rr.random()<.7 else 11)); n_+=1
    if n_>=560: break
# grass and kitchen gardens on open ground away from houses, walls and lanes
import village
quads=[land.ring(b['ring']) for b in d['buildings']]; mw=[np.array(l['line'],float) for l in json.load(open(os.path.expanduser(f'~/.cache/msa-diorama/osmx/{site_}.json')))['lines'] if l['kind']=='wall' and len(l['line'])>1]
way=unary_union([LineString(np.array(p_['line'],float).reshape(-1,2)*[1,-1]).buffer(1.6 if p_['kind'] in('path','footway') else 2.2) for p_ in d['paths'] if len(p_['line'])>3])
for i,l in enumerate(mw):   # a mapped wall that stops short of the next house or wall runs on to it
    if not V.contains(Point(l.mean(0))) or np.hypot(*(l[0]-l[-1]))<.5: continue
    e=village.tie([l],quads,[k for j,k in enumerate(mw) if j!=i],way,[],reach=9.); e=e[0] if e else l; k=len(e)-len(l); a_=k and not np.allclose(e[0],l[0])
    if a_: w2.append(dict(line=np.round(e[:2],1).tolist(),h=1.75))
    if k==2 or (k==1 and not a_): w2.append(dict(line=np.round(e[-2:],1).tolist(),h=1.75))
print('joined',len(w2)); free=V.difference(unary_union([Polygon(q).buffer(3.6) for q in quads]+[way.buffer(.8)]+[LineString(l).buffer(.6) for l in mw])); 
beds=[]; taken=[]; hz=[[-398,-250],[-428,-470],[-395,-455]]
for _ in range(6000):   # kitchen gardens: rows of low crops on open plots
    p=Point(rr.uniform(-540,0),rr.uniform(-620,-200)) if len(taken)>=len(hz) or _>400 else Point(*(np.array(hz[len(taken)])+rr.uniform(-12,12,2)))
    if len(taken)>=26: break
    n,l,a=int(rr.integers(4,7)),rr.uniform(6,10),np.radians(rr.choice([-12,-80,5,72])); u=np.array([np.cos(a),np.sin(a)]); v=np.array([-u[1],u[0]]); w=n*1.35; c=np.array([p.x,p.y]); box=Polygon([c+u*x*l/2+v*y*w/2 for x,y in((-1,-1),(1,-1),(1,1),(-1,1))])
    if not free.contains(box.buffer(.4)) or any(np.hypot(*(c-t_))<34 for t_ in taken): continue
    taken.append(c); beds+=[dict(line=np.round([c+v*(k-(n-1)/2)*1.35-u*l/2,c+v*(k-(n-1)/2)*1.35+u*l/2],2).tolist(),w=.7,h=round(float(rr.uniform(.35,.75)),2)) for k in range(n)]
tr=[t_ for t_ in tr if not any(np.hypot(t_[0]-c[0],t_[1]-c[1])<7 for c in taken) and not (-450<t_[0]<-402 and -425<t_[1]<-396)]; m_=0
for l in mw:   # shrubs and young trees at the foot of the walls
    g_=LineString(l)
    if g_.length<9 or not V.contains(g_.centroid): continue
    for s_ in np.arange(rr.uniform(2,6),g_.length-1,rr.uniform(5,10)):
        p=g_.interpolate(s_); e=g_.interpolate(s_+.5); n=np.array([-(e.y-p.y),e.x-p.x]); n/=np.hypot(*n)+1e-9; k=np.array([p.x,p.y])+n*rr.choice([-1,1])*rr.uniform(1.1,1.7); q=Point(k)
        if way.contains(q) or any(Polygon(z).distance(q)<1.6 for z in quads if abs(z[0][0]-k[0])<40 and abs(z[0][1]-k[1])<40) or (-450<k[0]<-402 and -425<k[1]<-396): continue
        tr.append([round(float(k[0]),1),round(float(k[1]),1),'broadleaved',round(float(rr.uniform(.14,.34)),2)]); m_+=1
print('beds',len(taken),'shrubs',m_)
cr=json.loads(next(l for l in open('landmarks.json') if '"buyongdae"' in l).rstrip().rstrip(',')); ax,ay=cr['from'][1:]; cp=np.array(cr['args']['path'])+[ax,ay]
for s_ in np.linspace(.12,.97,46):
    p=[np.interp(s_*(len(cp)-1),range(len(cp)),cp[:,i]) for i in(0,1)]; tr.append([round(p[0]+rr.normal()*2,1),round(p[1]+rr.uniform(21,33),1),'needleleaved',round(rr.uniform(.6,1.),2)])
common=dict(origin=O,style='minga',soil=True,face=-90,mud=True,homes=True,tie=True)
save('하회마을','hahoe-1',dict(name='하회마을',zones=[C1],village=dict(max=460,share=1,thatch=.22),yard=[C1],hedges=beds,halls=t.H,extra=[x for x in t.X if '8940271' not in x['id']],works=[dict(id='samsin-tree',name='삼신당 느티나무',make='oldtree',at=old[0][:2],turn=-90,clear=False,args=dict(at=[[0,0,0,15,9.5,.85]])),dict(id='samsin-stones',name='삼신당 돌무더기',make='stepstones',at=[0,0],turn=-90,z=0,clear=False,args=dict(path=[[-1,-1],[0,0]]))][:1],**common))
save('하회마을 초가','hahoe-2',dict(name='하회마을',zones=[C2],village=dict(max=460,share=1,thatch=.84),yard=[C2],walls=w2,trees=tr,modern=['하회교회'],**common))
save('옥연정사','hahoe-okyeon',dict(name='옥연정사',zones=[[[-336,90],[-278,90],[-278,124],[-336,124]]],halls={k:v for k,v in t.H.items() if '8940271' in k},extra=[x for x in t.X if '8940271' in x['id']],level=[[-306,107,22]],walls=[dict(line=[[-283,96],[-281,117],[-333,121],[-333,97],[-320,95]],h=1.5)],**common))
save('화천서원','hahoe-hwacheon',dict(name='화천서원',zones=[[[-348,198],[-290,198],[-290,262],[-348,262]]],village=dict(max=460,share=1,thatch=0),**common))
H=json.load(open('regions/hahoe-1.json')); H['halls']={k:v for k,v in H['halls'].items() if '8940271' not in k}; json.dump(H,open('regions/hahoe-1.json','w'),ensure_ascii=False)
json.dump(dict(main='양진당',still=True,view=[-437,-441,25,-419,-385,14],infill=False,dirt=True,low=True,towers=False,pine=.78,skip=['way/856353443']) ,open(f'sites/{site_}.json','w'),ensure_ascii=False,indent=1); print(len(t.H),len(w2),len(tr))
