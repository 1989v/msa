"""region and site files of the bridge and the beach: python ga.py (run in scripts/diorama)"""
import sys,os,json,numpy as np; sys.path[:0]=['.']
SID='tour-126078'; SS=json.load(open(f'../../public/dioramas/tours/{SID}.json')); o=SS['origin']; r2=lambda q:[[round(float(v),2) for v in p] for p in q]
C_=np.array([336.1,-270.5]); E1=np.array([.6215,.7834]); E2=np.array([-.7834,.6215]); TURN=-38.43; loc=lambda x,y=0:C_+E1*x+E2*y
works=[]; import land; from shapely.geometry import Polygon,LineString,Point; from shapely.ops import unary_union; from shapely.prepared import prep
R_=1000.; GA=os.environ['S']+'/ga/'; M=json.load(open(GA+'more.json')); LN=json.load(open(GA+'shore.json')); ex=json.load(open(os.environ['DIORAMA_OSMX']+f'/{SID}.json')); have={l['osm'] for l in ex['lines']}
lines=[dict(kind=l['kind'],osm=l['osm'],line=l['line'],closed=l['closed']) for l in LN if l['osm'] not in have and l['kind']=='coastline']; SEA=unary_union([Polygon(q).buffer(0) for q in land.sea_side(ex['lines']+lines,R_)]); big=max(getattr(SEA,'geoms',[SEA]),key=lambda g:g.area); BEACH=Polygon(next(a['ring'] for a in ex['areas'] if a['osm']=='way/107642460')).buffer(0)
up=lambda q:[(x,-y) for x,y in q]; flat=lambda q:[round(float(v),1) for x,y in q for v in(x,-y)]
# buildings, streets and grounds of the band between the square of the attraction data and ours
exec(open(GA+'styles.py').read()); D_={b['osm']:b for b in SS['buildings']}; SKIP=['way/1238722288','way/1238722289']; more=dict(buildings=[],paths=[],areas=[]); BL={}
for b in M['buildings']:
    q=Polygon(up(b['ring'])).buffer(0); c=q.centroid; e=max(map(abs,q.bounds)); n=b.get('building:levels'); n=float(n) if n and n.replace('.','').isdigit() else None; BL[b['osm']]=dict(q=q,n=n,kind=b['kind'])
    if q.is_empty or q.area<14 or max(abs(c.x),abs(c.y))>R_-4: continue
    if b['osm'][4:] in OWN:
        if b['osm'] in D_: SKIP.append(b['osm'])
        continue
    cut=b['osm'] in D_ and e>760.5
    if b['osm'] in D_ and not cut: continue
    if q.distance(BEACH)>190 and not(n and n>=9) and not cut: continue
    if cut: SKIP.append(b['osm'])
    q=q.simplify(.25); g=max(getattr(q,'geoms',[q]),key=lambda g:g.area); more['buildings'].append(dict(ring=flat(g.exterior.coords),osm=b['osm']+('/w' if cut else ''),kind=b['kind'],**({'levels':n} if n else {}))); BL[more['buildings'][-1]['osm']]=BL[b['osm']]
sq=Polygon([(-760,-760),(760,-760),(760,760),(-760,760)]); lim=Polygon([(-R_,-R_),(R_,-R_),(R_,R_),(-R_,R_)])
for p in M['paths']:
    if p.get('tunnel') or p.get('name')=='광안대로' or len(p['line'])<2: continue
    q=LineString(up(p['line'])).intersection(lim).difference(sq)
    for k,g in enumerate(getattr(q,'geoms',[q])):
        if g.length>4: more['paths'].append(dict(line=flat(g.simplify(.3).coords),kind=p['kind'],osm=p['osm']+(f'/{k}' if k else '')))
for a in M['areas']:
    q=Polygon(up(a['ring'])).buffer(0).intersection(lim).difference(sq)
    for g in getattr(q,'geoms',[q]):
        if g.geom_type=='Polygon' and g.area>60 and a['kind'] in('parking','grass','park','forest','wood','plaza','pitch'): more['areas'].append(dict(ring=flat(g.simplify(.4).exterior.coords),osm=a['osm'],kind=dict(wood='forest',pitch='grass').get(a['kind'],a['kind'])))
print({k:len(v) for k,v in more.items()},len(json.dumps(more))//1000,'KB more')
ring=np.array(BEACH.exterior.coords)[:-1]; i0=int(np.argmin(np.hypot(*(ring-[-924,-86]).T))); ring=np.roll(ring,-i0,0); i1=int(np.argmin(np.hypot(*(ring-[-168,796]).T))); land_=ring[:i1+1]; sea_=ring[i1:]; j=[int(np.argmin(np.hypot(*(sea_-q).T))) for q in([-91,705],[-864,-129])]; sea_=sea_[j[0]:j[1]+1]
def even(q,step,win):
    l=LineString(q); n=int(l.length/step); P=np.array([l.interpolate(k/n,normalized=True).coords[0] for k in range(n+1)]); w=np.arange(-win,win+1); return np.array([P[np.clip(k+w[max(0,win-k,win-(n-k)):2*win+1-max(0,win-k,win-(n-k))],0,n)].mean(0) for k in range(n+1)])
EL=even(land_,7.,3); EDGE=LineString(EL); WL=even(sea_,6.,1); WATER=LineString(WL)
# the lie of the land: sand that rises from the water, a promenade behind it and the town that climbs away from there
hz=land.Relief(o['lat'],o['lon'],R_); ax=np.linspace(-R_,R_,int(2*R_/12.)+1); PINS=[]; DECK=3.1; near=BEACH.buffer(150); SAND=lambda d:2.55*(1-np.exp(-d/26.))
for x in ax:
    for y in ax:
        p=Point(x,y); q_=None
        if not near.contains(p):
            if not((x>180 and 420<y<790) or(x<-480 and -960<y<-60)) or lim.boundary.distance(p)<14: continue
            w=big.distance(p)
            if big.contains(p) or w<62:
                dem=float(hz.at(x,y)); t=np.clip((w-20)/40,0,1); PINS.append([round(float(x),1),round(float(y),1),0. if big.contains(p) or w<1 else .3 if w<7 else round(float(2.8*(1-t)+max(dem,2.6)*t),2)])
            continue
        if big.contains(p): z=0.
        elif BEACH.contains(p): z=min(SAND(big.distance(p)),2.15 if EDGE.distance(p)<9 else 2.34)
        else:
            w=big.distance(p); b_=BEACH.distance(p); dem=float(hz.at(x,y)); z=SAND(w)
            if b_>0: t=np.clip((b_-42)/90,0,1); t=t*t*(3-2*t); z=(DECK if w>24 else min(DECK,.13*w+.6))*(1-t)+max(dem,2.4)*t
            e_=EDGE.distance(p)
            if e_<15: z=min(z,3.0)
        PINS.append([round(float(x),1),round(float(y),1),round(float(z),2)])
hz.settle(pins=PINS); G=lambda x,y:float(hz.at(float(x),float(y)))
def W(id,name,make,x,turn=TURN,r=None,**k): works.append({a:b for a,b in dict(id=id,name=name,make=make,at=[round(float(v),2) for v in loc(x)],turn=turn,clear=False,z=0.,r=r,beyond=1200,**k).items() if b is not None})
W('gab-tower-e','광안대교','bridgetower',250.,r=62.,args=dict(at=250.)); W('gab-tower-w','','bridgetower',-250.,r=62.,args=dict(at=-250.))
W('gab-anchor-e','','bridgeanchor',456.,r=52.,args=dict(side=1)); W('gab-anchor-w','','bridgeanchor',-456.,r=52.,args=dict(side=-1))
p=470/48
for i in range(4):
    a,b=-235+i*12*p,-235+(i+1)*12*p; m=round((a+b)/2,2); W(f'gab-main-{i+1}','','bridgespan',m,r=62.,args=dict(at=m,nodes=[a,b,12],more=[-245. if i==0 else None,245. if i==3 else None],road=[-250. if i==0 else a,250. if i==3 else b],ends=[True,i==3],cars=9,seed=10+i))
for s,n in((1,'e'),(-1,'w')):
    for j,(a,b) in enumerate(((265.,345.),(345.,425.))):
        N=[a,b,8] if s>0 else [-b,-a,8]; mo=[255. if j==0 else None,432. if j else None]; rd=[250. if j==0 else 345.,432. if j else 345.]; en=[True,j==1]
        if s<0: mo=[None if v is None else -v for v in mo[::-1]]; rd=[-v for v in rd[::-1]]; en=[j==1,True] if j==1 else [False,True]
        m=s*(a+b)/2; W(f'gab-side-{n}{j+1}','','bridgespan',m,r=52.,args=dict(at=m,nodes=N,more=mo,road=rd,ends=en,cars=6,seed=20+j+(5 if s<0 else 0)))
    for j in range(3):
        a,b=480.+120*j,600.+120*j; N=[a,b,12] if s>0 else [-b,-a,12]; m=s*(a+b)/2; W(f'gab-land-{n}{j+1}','','bridgespan',m,r=62.,args=dict(at=m,nodes=N,first=1,ends=[True,j==2] if s>0 else [j==2,True],hang=False,cars=9,seed=30+j+(5 if s<0 else 0))); W(f'gab-pier-{n}{j+1}','','bridgepier',s*b,r=26.,args=dict(at=s*b))
E_=[(0,0),(283,2),(348,7),(413,24),(465,43),(517,73),(563,108),(603,146),(642,200),(676,258),(709,344),(758,490),(884,946)]; W_=[(0,0),(209,-1),(252,-4),(292,-11),(330,-20),(361,-30),(393,-45),(467,-80),(510,-110),(589,-180),(657,-250),(769,-345),(913,-483)]
W('gab-via-e','','bridgeviaduct',840.,r=200.,args=dict(path=[list(map(float,q)) for q in E_],start=840.)); W('gab-via-w','','bridgeviaduct',-840.,turn=round(TURN+180,2),r=200.,args=dict(path=[list(map(float,q)) for q in W_],start=840.))
box=lambda x,a,b:r2([loc(x-a,-b),loc(x+a,-b),loc(x+a,b),loc(x-a,b)])

# ---- the row behind the beach
def P0(id,name,make,x,y,z=0.,turn=0.,r=30.,**k): works.append({a:b for a,b in dict(id=id,name=name,make=make,at=[round(float(x),2),round(float(y),2)],turn=round(turn-90,2),clear=False,z=round(float(z),2),r=r,beyond=k.pop('beyond',400),**k).items() if b is not None})
low=lambda q:min(G(*p) for p in q); to=lambda c:(lambda e:float(np.degrees(np.arctan2(e.y-c[1],e.x-c[0]))))(BEACH.interpolate(BEACH.project(Point(c))) if False else BEACH.exterior.interpolate(BEACH.exterior.project(Point(c))))
row=[]
for i,(st,n,top,sign,fh,col) in ROW.items():
    q=BL['way/'+i]['q'].simplify(.35); q=max(getattr(q,'geoms',[q]),key=lambda g:g.area); c=np.array(q.centroid.coords[0]); R_c=np.array(q.exterior.coords)[:-1]; row.append((i,c,R_c,dict(z=low(R_c),n=n,fh=fh,s=st,face=round(FACE.get(i,to(c)),1),**({'top':top} if top else {}),**({'sign':sign} if sign else {}),**({'col':col} if col else {}))))
for k in range(0,len(row),6):
    g=row[k:k+6]; c=np.mean([x[1] for x in g],0); P0(f'gw-row-{k//6+1}','','seafrontrow',*c,r=round(float(max(np.linalg.norm(x[2]-c,axis=1).max() for x in g)),1),args=dict(houses=[dict(q=r2(x[2]-c),**x[3]) for x in g],seed=11+k))
A_=np.array([-27.98,663.64]); B_=np.array([-16.87,625.34]); t_=float(np.degrees(np.arctan2(B_[1]-A_[1],B_[0]-A_[0]))); zt=max(G(*A_),G(*B_)); P0('gw-twin-1','','holetower',*A_,zt,turn=round(t_,2),r=38.,args=dict(flip=1,link=round(float(np.linalg.norm(B_-A_))-24.4,2))); P0('gw-twin-2','','holetower',*B_,zt,turn=round(t_,2),r=38.,args=dict(flip=-1))
c=np.array([6.,576.]); q=np.array([(-18.16,594.21),(-11.26,569.94),(-5.5,563.5),(-2.11,555.2),(27.93,562.87),(23.34,576.05),(8.14,571.98),(.66,599.29)]); P0('gw-turret','','turretblock',*c,G(*c),r=34.,args=dict(ring=r2(q-c),corner=[round(-6.2-c[0],2),round(563.3-c[1],2),6.4],face=195.9,h=46.,n=12))
for i,mk,kw in(('779892129','drumhotel',dict(centre=[-7.5,2.5],r0=11.2,n=17,low=8,face=-51.)),('780056728','finblock',dict(face=-38.,n=14))):
    q=np.array(BL['way/'+i]['q'].exterior.coords)[:-1]; c=q.mean(0); P0('gw-'+mk,'',mk,*c,low(q),r=40.,args=dict(ring=r2(q-c),**kw))
# ---- promenade, sand and shore
for k in range(4):
    n=len(EL)-1; q=EL[n*k//4:n*(k+1)//4+1]; c=q.mean(0); l=LineString(q); D=[]
    for u in np.arange(60,l.length-20,130): a=np.array(l.interpolate(u).coords[0]); b=np.array(l.interpolate(u+1).coords[0]); d=b-a; D.append([*(a+np.array([-d[1],d[0]])*4.1-c).round(2),2.6])
    PL=np.array([-457.,669.]); pl=EDGE.interpolate(EDGE.project(Point(PL))); 
    if l.distance(pl)<.5: a=np.array(pl.coords[0]); b=np.array(EDGE.interpolate(EDGE.project(pl)+1).coords[0]); d=b-a; D=[v for v in D if np.hypot(v[0]+c[0]-a[0],v[1]+c[1]-a[1])>12]+[[*(a+np.array([-d[1],d[0]])*4.1-c).round(2),3.9]]; PLAZA=Point(a+np.array([-d[1],d[0]])*4.1); print('plaza',PLAZA)
    P0(f'gw-steps-{k+1}','','shoresteps',*c,r=190.,args=dict(line=r2(q-c),top=DECK,discs=[[float(v) for v in x] for x in D]))
rg=np.random.default_rng(5); off=lambda l,u,o:(lambda a,b:(a+np.array([-(b-a)[1],(b-a)[0]])*o,float(np.degrees(np.arctan2(*(b-a)[::-1])))))(np.array(l.interpolate(u).coords[0]),np.array(l.interpolate(u+1.).coords[0]))
def many(id,mk,A,key='at',cut=4,r=None,**kw):
    A=sorted(A,key=lambda a:a[0]+a[1]); m=max(1,min(cut,len(A)//3)); 
    for k in range(m):
        g=A[len(A)*k//m:len(A)*(k+1)//m]; c=np.mean([a[:2] for a in g],0); P0(f'{id}-{k+1}','',mk,*c,r=r or round(max(np.hypot(a[0]-c[0],a[1]-c[1]) for a in g)+4,1),args={key:[[round(float(a[0]-c[0]),2),round(float(a[1]-c[1]),2),*[v if isinstance(v,str) else round(float(v),2) for v in a[2:]]] for a in g],**kw})
shades=[]; u=45.
while u<WATER.length-45: p_,a=off(WATER,u,-13.+rg.normal(0,.6)); shades.append((*p_,G(*p_))); u+=24.
many('gw-shade','thatchshade',shades,cut=5)
pines=[]; pots=[]; lamps=[]; seats=[]; u=22.
while u<EDGE.length-22:
    grove=rg.random()<.52
    for j in range(5 if grove else 1): p_,a=off(EDGE,u,4.4); u+=0 if PLAZA.distance(Point(p_))>6.5 else 9.; p_,a=off(EDGE,u,4.4); pots.append((*p_,DECK,a,2.5)); pines.append((*p_,DECK+.35,rg.random()*360,rg.uniform(5.4,7.6),0 if grove else 1)); u+=7.2
    u+=16. if grove else 11.
for u in np.arange(12,EDGE.length-8,31.): p_,a=off(EDGE,u,7.5); lamps.append((*p_,DECK,a+90))
for u in np.arange(27,EDGE.length-8,31.): p_,a=off(EDGE,u,1.7); seats.append((*p_,DECK,a))
PK=[Polygon(up(a['ring'])).buffer(0) for a in M['areas'] if a['kind'] in('park','grass','garden')]; PK=[q for q in PK if q.distance(Point(-110,775))<28 and q.area>60]; got=[]
for _ in range(900):
    q_=Point(rg.uniform(-165,-60),rg.uniform(735,812))
    if len(got)<30 and any(q.buffer(-1.5).contains(q_) for q in PK) and all(q_.distance(o_)>5.2 for o_ in got): got.append(q_)
print(len(got),'pines in the park'); pines+=[(q_.x,q_.y,G(q_.x,q_.y),rg.random()*360,rg.uniform(5.6,7.8),0) for q_ in got]; many('gw-pine','shorepines',pines,cut=7); many('gw-pot','planters',pots,cut=4); many('gw-lamp','winglamps',lamps,cut=4,h=7.4); many('gw-seat','benches',seats,cut=4)
many('gw-wave','wavecanopy',[(*off(EDGE,EDGE.project(Point(-545,600))+k*7.5,-6.)[0],2.35,off(EDGE,EDGE.project(Point(-545,600))+k*7.5,0)[1]) for k in range(8)],cut=1)
wl=np.array([np.array(p)+0 for p in WL]); ln=[]
for o_,w,z in((.7,1.7,.08),(-1.2,.8,.17),(9.5,1.5,.06),(21.,.9,.05)):
    q=np.array([off(WATER,u,o_)[0] for u in np.linspace(4,WATER.length-4,190)]); ln.append((q,w,z))
c=WL.mean(0); P0('gw-surf','','surf',*c,r=420.,args=dict(lines=[[r2(q-c),w,z] for q,w,z in ln]))
# quarried rock along the shore of the harbour side
sh=max(getattr(big.boundary,'geoms',[big.boundary]),key=lambda g:g.length) if big.boundary.geom_type!='LineString' else big.boundary; co=np.array(sh.coords); a0=sh.project(Point(-91,705)); a1=sh.project(Point(214,537)); lo_,hi=sorted((a0,a1)); direct=hi-lo_<sh.length/2; U_=np.arange(lo_+4,hi-2,1.25) if direct else np.r_[np.arange(hi+4,sh.length,1.25),np.arange(0,lo_-2,1.25)]; stones=[]
for u in U_:
    p_=np.array(sh.interpolate(float(u)).coords[0]); b_=np.array(sh.interpolate(float(min(u+1,sh.length))).coords[0]); d=b_-p_; d/=np.linalg.norm(d)+1e-9; nn=np.array([-d[1],d[0]]); nn=nn if big.contains(Point(*(p_+nn*2))) else -nn
    for o_,z in((4.2,-.25),(2.9,.25),(1.6,.75),(.2,1.35)): stones.append((*(p_+nn*(o_+rg.normal(0,.35))+d*rg.normal(0,.4)),z+rg.normal(0,.16),rg.uniform(1.1,2.1),0.))
print(len(stones),'shore stones',round(len(U_)*1.25),'m',direct); many('gw-armour','rockarmour',stones,cut=4,mats=['searock'])
reef=[]   # outcrops read off a photograph from the shore: left and right edge and waterline in its picture, share of the height
E0,F0,H0=np.array([-92.,609.]),540/np.tan(np.radians(41.35/2)),593.; E0=np.array(big.exterior.interpolate(big.exterior.project(Point(E0))).coords[0]); Y0=np.arctan2(-261.2-617.2,-256.6+63.4); print('photo 07 from',E0)
for x0,x1,yw,h in((240,470,835,1.2),(440,800,872,1.9),(610,790,768,1.1),(500,680,703,1.6),(600,805,706,1.7),(875,1095,701,.9),(1100,1230,708,.8),(465,570,645,1.2),(565,650,641,1.7),(690,800,633,1.8),(780,930,632,2.2),(318,365,676,1.2),(365,432,674,1.1),(425,452,727,.5),(1060,1086,741,.5),(862,930,846,.4),(935,985,648,1.4),(1055,1117,656,1.5)):
    d=4.7*F0/(yw-H0)+1.; w=(x1-x0)/F0*d; a=Y0+np.arctan((720-(x0+x1)/2)/F0); c=E0+d*np.array([np.cos(a),np.sin(a)]); t_=np.degrees(a)+90
    reef.append((*c,-.6,w*.86,w*.44+.4,.6+h*.72,t_+rg.normal(0,8)))
    for k in range(int(4+w*1.1)): u,v=rg.uniform(-.5,.5)*w,rg.normal(0,.22)*w; q_=np.radians(t_); r_=rg.uniform(.22,.42)*w+.4; reef.append((c[0]+u*np.cos(q_)-v*np.sin(q_),c[1]+u*np.sin(q_)+v*np.cos(q_),-.6,r_,r_*rg.uniform(.5,.8),.6+h*rg.uniform(.45,1.08),t_+rg.normal(0,25)))
many('gw-reef','crags',reef,key='stones',cut=3,mat='reefrock',seed=8)
P0('gw-lights','','harbourlights',520.,530.,r=70.,args=dict(at=[[47.,-31.6,2.2,9.,'postred'],[-43.5,30.8,2.2,8.,'cleanwhite']]))
# paved edges of the harbour side and the moles
LAND=lim.difference(unary_union([big.buffer(.01)])); roads=unary_union([LineString(up(p['line'])).buffer(5.2 if p['kind'] in('secondary','tertiary','primary') else 3.4) for p in M['paths'] if p['kind'] in('secondary','tertiary','primary','residential','unclassified') and len(p['line'])>1 and not p.get('bridge')]); blds=unary_union([b['q'].buffer(1.) for b in BL.values() if not b['q'].is_empty])
moles=LAND.difference(LAND.buffer(-18).buffer(19.5)).intersection(Polygon([(190,430),(800,430),(800,720),(190,720)])).buffer(-.2).buffer(.2)
strip=LAND.intersection(big.buffer(16.)).difference(BEACH.buffer(1.5)).difference(roads).difference(blds); lots=unary_union([strip,moles]).buffer(.6).buffer(-.9).simplify(.4); rings=[]
SHORE=LAND.boundary; k=0; lots=lots.buffer(1.1,join_style=2).difference(roads).difference(blds); EMPTY=[]
for gx in np.arange(-1000,1000,90.):
    for gy in np.arange(-1000,1000,90.):
        lot=lots.intersection(Polygon([(gx,gy),(gx+90,gy),(gx+90,gy+90),(gx,gy+90)]))
        for g in getattr(lot,'geoms',[lot]):
            if g.geom_type!='Polygon' or g.area<25: continue
            if g.interiors: g=g.difference(unary_union([LineString([h.coords[0],(h.coords[0][0]+200,h.coords[0][1])]).buffer(.05) for h in g.interiors])); g=max(getattr(g,'geoms',[g]),key=lambda v:v.area)
            q=np.array(g.exterior.coords)[:-1]; q=q if g.exterior.is_ccw else q[::-1]; c=q.mean(0); m_=(q+np.roll(q,-1,0))/2; wet=[int(big.contains(Point(v))) for v in m_]
            z=2.9 if gx>150 or gx<-450 else float(np.clip(np.median([G(*v) for v in q])+.1,2.9,3.2)); k+=1; EMPTY.append(r2(q)); P0(f'gw-quay-{k}','','harbourquay',*c,r=5.,args=dict(rings=[[r2(q-c),round(z,2),wet]],**(dict(rail=1) if -200<c[0]<200 and c[1]>480 else {})))
print(k,'paved edges')
# ---- the road along the beach
from shapely.ops import linemerge
CR=linemerge([LineString(up(p['line'])) for p in M['paths'] if p.get('name')=='광안해변로' and p['kind'] in('secondary','tertiary')]); CR=max(getattr(CR,'geoms',[CR]),key=lambda g:g.length); a_,b_=sorted(CR.project(Point(v)) for v in((-880,-180),(-30,760))); from shapely.ops import substring
CR=LineString(even(np.array(substring(CR,a_,b_).coords),6.,1)); HALF=5.9; fr=[np.min([CR.distance(Point(v)) for v in x[2]]) for x in row]; print('road',round(CR.length),'to the promenade',np.round(np.percentile([CR.distance(Point(v)) for v in EL],[0,10,50,90]),1),'to the houses',np.round(np.sort(fr)[:8],1))
oth=unary_union([LineString(up(p['line'])).buffer(4.6 if p['kind'] in('tertiary','secondary') else 3.4,cap_style=2) for p in M['paths'] if p['kind'] in('secondary','tertiary','primary','residential','service','unclassified') and p.get('name')!='광안해변로' and len(p['line'])>1]); homes=unary_union([b['q'] for b in BL.values() if not b['q'].is_empty])
def runs(k):
    ok=[]; U=np.arange(0,CR.length,1.)
    for u in U: p_,_=off(CR,u,k*(HALF+1.)); q_=Point(p_); ok.append(not oth.contains(q_) and homes.distance(q_)>.9)
    ok=np.r_[False,ok,False]; e=np.flatnonzero(np.diff(ok.astype(int))).reshape(-1,2); return [[float(a),float(b-1)] for a,b in e if b-a>5]
SEA=1 if EDGE.distance(Point(off(CR,CR.length/2,12)[0]))<EDGE.distance(Point(off(CR,CR.length/2,-12)[0])) else -1
KR={k:runs(k) for k in(-1,1)}; join=sorted({round(b) for a,b in KR[-SEA]}); zeb=[]
for u in join:
    if (not zeb or u-zeb[-1]>150) and 30<u<CR.length-40: zeb.append(u-4)
print('kerbs',{k:len(v) for k,v in KR.items()},'crossings',zeb,'sea side',SEA); nseg=8
for i in range(nseg):
    a=CR.length*i/nseg; b=CR.length*(i+1)/nseg; m_=int(round((b-a)/6)); us=np.linspace(a,b,m_+1); Q_=np.array([CR.interpolate(u).coords[0] for u in us]); z=np.array([max(G(*off(CR,u,o)[0])-abs(o)*.0 for o in(-5,0,5)) for u in us])+.06; c=Q_.mean(0)
    P0(f'gw-road-{i+1}','','coastroad',*c,r=8.,args=dict(line=[[round(float(x-c[0]),2),round(float(y-c[1]),2),round(float(w),2)] for (x,y),w in zip(Q_,z)],half=HALF,lanes=[[-2.95,"dash"],[-.12,"yellow"],[.12,"yellow"],[2.95,"dash"]],kerbs=[[k,round(max(a,p_)-a,1),round(min(b,q_)-a,1)] for k in(-1,1) for p_,q_ in KR[k] if min(b,q_)-max(a,p_)>2],zebra=[round(u-a,1) for u in zeb if a+6<u<b-6],cars=8,posts=SEA,seed=4+i))
EMPTY.append(r2(np.array(CR.buffer(HALF+2,cap_style=2).exterior.coords)[:-1]))
# ---- skylines beyond the bay
F_=json.load(open(GA+'far.json')); H_=lambda b:b['h'] or b['L']*3.2
def sky(id,cx,cy,rad,floor,mat,tap=lambda b:(0,0)):
    g=[b for b in F_ if np.hypot(*(np.mean(b['ring'],0)-[cx,cy]))<rad and b['L']>=floor and not b['part'] or b['part'] and b['L']>100 and np.hypot(*(np.mean(b['ring'],0)-[cx,cy]))<rad or b['part'] and b['L']==85 and np.hypot(*(np.mean(b['ring'],0)-[cx,cy]))<rad]; T_=[]
    for b in g: q=Polygon(b['ring']).buffer(0).simplify(1.2 if len(b['ring'])>14 else .6); q=max(getattr(q,'geoms',[q]),key=lambda v:v.area); t,sl=tap(b); T_.append([r2(np.array(q.exterior.coords)[:-1]-[cx,cy]),round(H_(b),1),mat(b),t,sl])
    print(id,len(T_),[t[1] for t in T_]); P0(id,'','skyline',cx,cy,3.,r=rad,beyond=4200,args=dict(towers=T_))
sky('gw-sky-1',-1110,-1610,190,38,lambda b:'smokeglass' if b['L']>60 else 'slabgrey' if 0 else 'facade_apt'); sky('gw-sky-2',1800,850,420,37,lambda b:'aquaglass' if b['L']>60 or b['L']==46 else 'facade_apt',lambda b:(.30,38.) if b['h'] in(293.,273.,206.) else (.18,8.) if b['L']>69 else (0,0)); sky('gw-sky-3',4010,1390,260,60,lambda b:'smokeglass',lambda b:(.10,0.)); sky('gw-sky-4',-1660,-900,60,38,lambda b:'facade_apt')
R=dict(name='광안대교',origin=dict(lat=o['lat'],lon=o['lon']),skip=SKIP,zones=[r2([(-592,618),(-590,618),(-590,620),(-592,620)])],style='sa',soil=False,face=0,pins=PINS,yard=[],hedges=[],works=works,halls={})
json.dump(R,open("regions/gwangalli.json","w"),ensure_ascii=False); print(len(works),'works',len(json.dumps(R))//1000,'KB')
s=dict(main='gab-tower-e',empty=EMPTY,radius=R_,more=more,lines=lines,view=[60.,-1060.,235., -20.,120.,10.],coast=[box(s*250.,60,60) for s in(1,-1)]+[box(s*456.,70,60) for s in(1,-1)])
open(f'sites/{SID}.json','w').write('{\n'+',\n'.join(' '+json.dumps(k)+': '+json.dumps(v,ensure_ascii=False) for k,v in s.items())+'\n}\n')
