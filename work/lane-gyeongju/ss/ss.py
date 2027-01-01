"""region and site files of the lake: python ss.py (run in scripts/diorama)"""
import sys,os,json,math,numpy as np; H_=os.environ['S']+'/ss'; sys.path[:0]=['.',H_]
import land; from shapely.geometry import Polygon,LineString,Point; from shapely.ops import unary_union; from shapely.prepared import prep; from scipy.ndimage import gaussian_filter1d
SID='tour-1115613'; SS=json.load(open(f'../../public/dioramas/tours/{SID}.json')); o=SS['origin']; R_=450.; r2=lambda q:[[round(float(v),2) for v in p] for p in q]
hz=land.Relief(o['lat'],o['lon'],R_); works=[]; EMPTY=[]; SKIP=[]; PINS=[]; PLANT=[]; WILLOW=[]; CLEAR=[]; rg=np.random.default_rng(7); big=lambda p:max(getattr(p,'geoms',[p]),key=lambda g:g.area)
def ccw(q): q=np.asarray(q,float); q=q[:-1] if np.allclose(q[0],q[-1]) else q; return q if Polygon(q).exterior.is_ccw else q[::-1]
def P0(id,name,make,x,y,z=0.,turn=0.,r=30.,**k): works.append({a:b for a,b in dict(id=id,name=name,make=make,at=[round(float(x),2),round(float(y),2)],turn=round(turn-90,2),clear=False,z=round(float(z),2),r=r,beyond=k.pop('beyond',1500),**k).items() if b is not None})
def many(id,mk,A,key='at',cut=4,r=6.,**kw):
    A=sorted(A,key=lambda a:a[0]+a[1]); m=max(1,min(cut,len(A)//3))
    for k in range(m): g=A[len(A)*k//m:len(A)*(k+1)//m]; c=np.mean([a[:2] for a in g],0); P0(f'{id}-{k+1}','',mk,*c,r=r,args={key:[[round(float(a[0]-c[0]),2),round(float(a[1]-c[1]),2),*[v if isinstance(v,str) else round(float(v),2) for v in a[2:]]] for a in g],**kw})
BL={b['osm'][4:]:np.array(b['ring']).reshape(-1,2)*[1,-1] for b in SS['buildings']}; WY={l['osm'][4:]:np.array(l['line']).reshape(-1,2)*[1,-1] for l in SS['paths']}; KD={l['osm'][4:]:l['kind'] for l in SS['paths']}
AR=[(a['osm'],a['kind'],Polygon(np.array(a['ring']).reshape(-1,2)*[1,-1]).buffer(0)) for a in SS['areas']]; ISLE=next(p for i,k,p in AR if i=='way/887454259')
PATH=LineString(WY['334274999']); SROAD,EROAD=LineString(WY['1473312118']),LineString(WY['37401550']); WID={'tertiary':5.5,'secondary':8.,'primary':11.,'residential':3.4,'service':2.8}; ROADS=unary_union([LineString(q).buffer(WID.get(KD[k],1.5)) for k,q in WY.items() if len(q)>1])
OSM=next(p for i,k,p in AR if k=='water'); OSM=Polygon(OSM.exterior)
WALK=[[(341,16),(350,10),(358,0),(364,-12),(371,-24),(375,-43)],[(378,-69),(380,-85),(376,-101),(374,-116),(373,-132),(363,-146),(352,-158),(347.6,-162.6)],[(349.6,-160.8),(346,-164),(339,-170),(328,-175),(315,-177)],[(315,-177),(301,-179),(290,-179),(278,-176),(266,-171)]]
# water as the bank sees it: without the notch of the deck, and with the strip of reeds on the east side
LAKE=big(OSM.union(Polygon([(-32,98),(69,95),(69,86),(-32,86)])).union(unary_union([LineString(q).buffer(5.) for q in WALK[:2]]+[Polygon([(340,20),(372,-20),(388,-56),(381,-100),(374,-136),(350,-164),(330,-100),(330,0)])])).buffer(4).buffer(-8).buffer(4)); LAKE=Polygon(LAKE.exterior).simplify(.3)
# ---- ground
AX=np.linspace(-R_,R_,int(2*R_/12)+1); dem=lambda x,y:float(hz.at(float(np.clip(x,-R_,R_)),float(np.clip(y,-R_,R_)))); pl=prep(LAKE)
AR_=lambda i:next(p for a,k,p in AR if a==i); LOT=[Polygon([(-104,-171),(-63,-170),(-61,-200),(-104,-199)]),AR_('way/1219776740'),Polygon([(132,-216),(190,-226),(176,-256),(150,-268),(128,-240)]),AR_('way/942133347'),AR_('way/936202268')]; LZ=[float(np.mean([dem(*p) for p in list(q.exterior.coords)+[q.centroid.coords[0]]])) for q in LOT]; LB=[q.buffer(9) for q in LOT]
for x in AX:
    for y in AX:
        p=Point(x,y); w=0. if pl.contains(p) else LAKE.distance(p); d=dem(x,y)
        if ISLE.contains(p): z=.9
        elif w<13: z=0.
        else: z=min(d,1.4+.34*(w-13)) if w<40 else d
        z=-.5 if 140<x<318 and 116<y<196 and w>=13 else z; z=next((h for b,h in zip(LB,LZ) if b.contains(p) and w>=13),z); PINS.append([round(float(x),1),round(float(y),1),round(z,2)])
hz.settle(pins=PINS); G=lambda x,y:float(hz.at(float(np.clip(x,-R_,R_)),float(np.clip(y,-R_,R_)))); low=lambda q:min(G(*p) for p in q)
# ---- the bank all round
q=ccw(np.array(LAKE.exterior.coords)); L=LineString(np.r_[q,q[:1]]); N=int(L.length/5.5); U=np.arange(N)*L.length/N; P=np.array([L.interpolate(u).coords[0] for u in U]); t=np.roll(P,-1,0)-np.roll(P,1,0); n=np.c_[t[:,1],-t[:,0]]; n=gaussian_filter1d(n,2.2,axis=0,mode='wrap'); n/=np.linalg.norm(n,axis=1)[:,None]
def ray(l,p,d,far): 
    c=LineString([p+d*.5,p+d*far]).intersection(l); return min([Point(p).distance(g) for g in getattr(c,'geoms',[c])]) if not c.is_empty else np.nan
RDS=unary_union([SROAD,EROAD]); dp=np.array([ray(PATH,p,d,26) for p,d in zip(P,n)]); dr=np.array([ray(RDS,p,d,60) for p,d in zip(P,n)]); dr=np.where(np.isnan(dr),99,dr); east=(P[:,0]>334)&(P[:,1]<66)&(P[:,1]>-186); west=(P[:,0]<-290)&(P[:,1]<100); north=(P[:,1]>70)|west; dp=np.where(np.isnan(dp)|east,np.minimum(dr-8.,13.),dp); hw=np.where(north,3.5,2.1)
STG=[(-173.,1,dict(sails=[[-10.4,16.],[10.4,16.]],booth=[0.,3.6],stairs=[-20.6,20.6],quay=[-27.,27.])),(80.,2,dict(sails=[[0.,15.]],booth=[10.6,3.6],stairs=[-9.6],quay=[-14.,18.]))]; stage=np.zeros(N,bool); SP=[]
for x0,k,a in STG:
    i=min((i for i in range(N) if P[i][1]<-90),key=lambda i:abs(P[i][0]-x0)); SP.append((i,k,a)); h=max(map(abs,a['quay']))-2; stage|=np.hypot(*(P-P[i]).T)<h
dp=np.where(stage,12.2,np.maximum(dp,hw+2.2)); dp=gaussian_filter1d(dp,1.6,mode='wrap'); dp=np.minimum(dp,np.maximum(dr-hw-6.2,hw+1.6)); deck=(P[:,1]>80)&(P[:,0]>-29)&(P[:,0]<70)
a_,b_=dp-hw,dp+hw; end=np.maximum(np.minimum(b_+11.,dr-6.3),b_+1.4); zp=gaussian_filter1d(np.array([np.clip(dem(*(p+d*k)),1.8,2.6) for p,d,k in zip(P,n,dp)]),4,mode='wrap'); zp=np.where(stage,2.05,zp); ze=np.array([G(*(p+d*e))-.15 for p,d,e in zip(P,n,end)])
AT=np.stack([0*a_-1.5,0*a_,.45*a_,.85*a_,a_,b_,b_+.7,(b_+end)/2+.2,end],1); ZZ=np.stack([0*zp-.6,0*zp+.04,.62*zp,.93*zp,zp,zp,zp-.06,zp*.45+ze*.55,ze],1); ZZ[stage,1:4]=[-.5,-.4,1.2]; ZZ[deck,2:4]=[.5,1.2]
deg=np.degrees(np.arctan2(n[:,1],n[:,0])); kind=np.where(stage,3,np.where(deck,2,np.where(north,0,np.where(east,4,1)))); cuts=[0]
for i in range(1,N+1):
    if i==N or kind[i]!=kind[i-1] or i-cuts[-1]>=21: cuts.append(i)
at_=lambda i,u:np.array([*(P[i]+n[i]*u),np.interp(u,AT[i],ZZ[i])])
for k,(i0,i1) in enumerate(zip(cuts[:-1],cuts[1:])):
    I_=[i%N for i in range(i0,i1+1)]; c=P[I_].mean(0); K=kind[i0]; cl=[]; lamps=[]; seats=[]
    dens={0:34.,1:9.,2:0,3:0,4:7.}[int(K)]
    for i in I_[:-1]:
        for _ in range(rg.poisson(dens)):
            u=(rg.beta(1.5,2.6)*.72+.0)*a_[i]; p=at_(i,u)+[*rg.normal(0,1.6,2)*[1,1]*abs(np.array([-n[i][1],n[i][0]])),0]; f=u/a_[i]; kd=rg.choice(['weed','spike','reed','pink','dry'],p=[.56,.26,.08,.05,.05] if f>.16 else [.50,.10,.28,.02,.10]) if K==0 else rg.choice(['weed','reed','dry'],p=[.7,.22,.08]); cl.append([round(float(p[0]-c[0]),2),round(float(p[1]-c[1]),2),round(float(p[2]),2),round(float(rg.uniform(.75,1.15)),2),str(kd)])
        if K in(0,2) and i%5==0: p=at_(i,b_[i]-.35); lamps.append([*r2([p[:2]-c])[0],round(float(p[2]),2),round(float(deg[i]+180),1)])
        if K==0 and i%8==3: p=at_(i,b_[i]-.75); seats.append([*r2([p[:2]-c])[0],round(float(p[2]),2),round(float(deg[i]+180),1)])
    P0(f'ss-bank-{k+1}','','lakebank',*c,r=42.,args=dict(rows=[[*r2([P[i]-c])[0],round(float(deg[i]),1),*[round(float(v),2) for v in ZZ[i]]] for i in I_],at=[[round(float(v),2) for v in AT[i]] for i in I_],bands=[[0,4,'lawn'],[4,5,'pavesand' if K in(0,2) else 'resingravel'],[5,8,'lawn']],rails=[[4,'white']] if K==0 else [[4,'dark']] if K in(1,4) else [],clumps=cl,lamps=lamps,seats=seats,seed=4+k))
# ---- landing stages and swans
face=lambda d:math.degrees(math.atan2(d[0],-d[1])); inl=lambda x,y,m=3.:LAKE.buffer(-m).contains(Point(x,y)) and ISLE.distance(Point(x,y))>m; SW=[]
for (i,k,a) in SP:
    e=-n[i]; p=P[i]+n[i]*(1.6 if k==1 else -1.5); P0(f'ss-stage-{k}','','boatstage',*p,turn=face(e),r=26.,args=a); s=np.array([e[1],-e[0]]); h=math.degrees(math.atan2(e[1],e[0]))
    for row,(u0,u1,dd) in enumerate([(-58,-25,4.4),(-24,-3,3.4),(2,24,3.4),(28,44,4.4)] if k==1 else [(-12,8,3.4)]):
        for u in np.arange(u0,u1,2.15): c=p+s*u+e*(dd+rg.normal(0,.12)); v=(U[i]+u)%L.length; j=int(round(v/L.length*N))%N; c=c if not(k==1 and abs(u)>27) else np.array(L.interpolate(v).coords[0])-n[j]*4.1; SW.append([*c,h+180+(8 if u>0 else -8)+rg.normal(0,2.5),int(rg.choice(5,p=[.42,.30,.12,.13,.03]))])
for x,y in((265,-55),(294,-60),(167,-83),(-23,-62),(-92,40),(-130,-60),(-205,-40),(60,-88),(120,30),(-60,-86),(205,20),(-250,10)): inl(x,y,6) and SW.append([x,y,rg.uniform(0,360),int(rg.choice([0,1,3]))])

# ---- fountain
c=np.array([16.7,-2.]); J=[[19.3,5.7],[17.9,10.9],[14.3,14.1],[9.3,15.8],[4.,17.5],[-3.7,16.6],[-9.7,17.4],[-15.4,14.1],[-20.,11.3],[-23.6,5.3]]
P0('ss-fountain','수성못 영상음악분수','lakefountain',*c,r=42.,args=dict(line=r2(np.array([(-25,-4),(-14,-3.4),(-3,-1.3),(6,1.6),(13,3.2),(20,3.3),(29,2.),(38,-1.6),(47,-5.),(58,-6.4)],float)-c),rings=[[-25-c[0]-4,-4-c[1],6.3,6.4],[58-c[0]+4,-6.4-c[1],6.3,6.4]],fan=[0.,4.6,0.,J],pods=[[1.,-2.6,3.4,12.]]))
# ---- decks
near=lambda x:min((i for i in range(N) if P[i][1]>60),key=lambda i:abs(P[i][0]-x)); B_=[at_(near(x),a_[near(x)]-.03)[:2] for x in np.linspace(69,-29,18)]; c=np.array([18.,90.]); strip=np.r_[[(-29.6,97.6),(4,95.4),(4,72.5),(30,72.),(31,94.6),(69.4,94.2)],B_]
P0('ss-deck','','deckway',*c,r=40.,args=dict(pads=[r2(strip-c)],z=1.42,tone=.04,gaps=[[*r2([b-c])[0],3.6] for b in B_],lights=False,bars=[.30,.55,.80],floor='deckwood',foot=2.2))
TER=[(374,-42)]+[(374+11.*math.cos(a)*1.0,-55.5+13.5*math.sin(a)) for a in np.linspace(math.pi/2,-math.pi/2,13)]+[(374,-69.)]; c=np.array([364.,-30.])
P0('ss-walk-n','','deckway',*c,r=40.,args=dict(strips=[[r2(np.array(WALK[0])-c),2.4]],pads=[r2(np.array([(341,28),(344,18),(338,15),(330,19),(332,26)],float)-c),r2(np.array(TER)-c)],z=.95,gaps=[[*r2([np.array(g)-c])[0],2.] for g in((343,24),(385,-55.5))],foot=1.8))
c=np.array([370.,-118.]); P0('ss-walk-e','','deckway',*c,r=42.,args=dict(strips=[[r2(np.array(WALK[1])-c),2.4],[r2(np.array([(349,-161),(358,-170)])-c),2.4]],z=.95,gaps=[[*r2([np.array(g)-c])[0],1.7] for g in((378,-69),(347.6,-162.6),(358,-170))],foot=1.8))
c=np.array([307.,-178.]); P0('ss-walk-s','','deckway',*c,r=42.,args=dict(strips=[[r2(np.array(WALK[2])-c),2.4],[r2(np.array(WALK[3])-c),2.4],[r2(np.array([(315,-177),(318,-199)])-c),2.4],[r2(np.array([(315,-177),(314,-169)])-c),2.4],[r2(np.array([(266,-171),(261,-190)])-c),2.4]],pads=[r2(np.array([(312,-180),(318,-180),(318,-174),(312,-174)],float)-c)],z=.95,gaps=[[*r2([np.array(g)-c])[0],1.7] for g in((349.6,-160.8),(318,-199),(261,-190))],foot=1.8))
c=np.array([-69.,-119.]); i=min(range(N),key=lambda i:np.hypot(*(P[i]-c))); P0('ss-stand','','deckway',*P[i],turn=face(-n[i]),r=14.,args=dict(pads=[[[-6,-6],[6,-6],[6,1.6],[-6,1.6]]],z=1.1,gaps=[[0,1.6,4.5]],lights=False,foot=1.8))
# reeds on both sides of the board walks
RD=[]
for q,a,b in((WALK[0],1.9,6.5),(WALK[1],1.9,7.5),(WALK[2],1.9,8.5),(WALK[3],1.9,8.5)):
    l=LineString(q)
    for s in(-1,1):
        for u in np.arange(0,l.length,.5):
            for _ in range(4):
                p=np.array(l.interpolate(u).coords[0]); e=np.array(l.interpolate(min(u+1,l.length)).coords[0])-np.array(l.interpolate(max(u-1,0)).coords[0]); e/=np.linalg.norm(e); p=p+np.array([-e[1],e[0]])*s*(a+(b-a)*rg.random()**1.05)+rg.normal(0,.3,2)
                if all(LineString(w).distance(Point(p))>1.8 for w in WALK) and Polygon(TER).distance(Point(p))>1. and LAKE.contains(Point(p)) and min(Point(p).distance(LineString(z)) for z in([(315,-177),(318,-199)],[(315,-177),(314,-169)],[(266,-171),(261,-190)],[(349,-161),(358,-170)]))>1.7: RD.append([*p,-.05,rg.uniform(.85,1.35),'dry' if rg.random()<.16 else 'reed'])
many('ss-reed','lakebank',RD,key='clumps',cut=8,r=22.,rows=[[0,0,90,-1,-1],[.5,0,90,-1,-1]],at=[0,1],bands=[[0,1,'lawn']]); print('reeds',len(RD))
# ---- houses along the lake road, read off the aerial photograph
def rect(a,b,d): a,b=np.array(a,float),np.array(b,float); t=(b-a)/np.linalg.norm(b-a); m=np.array([t[1],-t[0]])*d; return ccw([a,b,b+m,a+m])
BK=json.load(open(H_+'/blocks.json')); taken=[]
for b in BK:
    q=ccw(b['q']); c=q.mean(0); z=max(low(q),0.)+b.get('dz',0); d={k:v for k,v in b.items() if k not in('q','id','name','dz','more')}; more=[dict(m_,q=r2(ccw(m_['q'])-c)) for m_ in b.get('more',())]; P0('ss-'+b['id'],b.get('name',''),'hotelblocks',*c,r=round(float(np.linalg.norm(q-c,axis=1).max()),1),args=dict(blocks=[dict(q=r2(q-c),z=round(z,2),**d)]+more)); taken.append(Polygon(q)); EMPTY.append(r2(np.array(Polygon(q).buffer(4,join_style=2).exterior.coords)[:-1]))
# the glass house with the tower and the long hall built beside it on the empty ground to the west; the road runs 4.9 degrees off east
u_=np.array([math.cos(math.radians(4.9)),math.sin(math.radians(4.9))]); v_=np.array([-u_[1],u_[0]])
for id,mk,c,hw,d_,ar in(('ss-cafe3','lakecafe',(-158.1,-164.8),9.9,10.8,{}),('ss-hall3','terracehall',(-202.5,-175.2),31.,10.5,{})):
    c=np.array(c); q=ccw(np.array([c-u_*hw,c+u_*hw,c+u_*hw-v_*d_,c-u_*hw-v_*d_])); print(mk,'foot',[round(G(*p),2) for p in q]); P0(id,'',mk,*c,z=round(min(G(*(c+u_*hw*k)) for k in(-1,0,1)),2),turn=face(v_),r=hw+2,args=ar); taken.append(Polygon(q)); EMPTY.append(r2(np.array(Polygon(q).buffer(4,join_style=2).exterior.coords)[:-1]))
W_=ccw(BL['936202250']); SQ=ccw(np.array(Polygon(BL['936202257']).simplify(.5).exterior.coords)); SKIP+=['way/936202250','way/936202257','way/1276784009']
c=W_.mean(0); P0('ss-hall','','hotelblocks',*c,r=26.,args=dict(blocks=[dict(q=r2(W_-c),z=round(low(W_),2),n=2,fh=4.4,all=['grid','wallwhite','smokeglass'],roof='milkroof',face=-90.,add=[[-8,2,8.8,26,8,2.6,-10.,'wallwhite'],[12,-3,8.8,9,9,1.8,-10.,'zincsteel']])])); taken.append(Polygon(W_)); EMPTY.append(r2(np.array(Polygon(W_).buffer(6).exterior.coords)[::3]))
c=SQ.mean(0); zs=low(SQ); P0('ss-square','수성스퀘어','hotelblocks',*c,r=64.,args=dict(blocks=[dict(q=r2(SQ-c),z=round(zs,2),n=4,fh=4.5,all=['curtain','brownsteel','azureglass'],sides={str(i):['punch','wallwhite','smokeglass'] for i in range(len(SQ)) if (lambda d:(d[1]*-.64+-d[0]*-.77)>.35*np.hypot(*d))(SQ[(i+1)%len(SQ)]-SQ[i])},roof='lawn',face=120.)])); taken.append(Polygon(SQ)); EMPTY.append(r2(np.array(Polygon(SQ).buffer(5).exterior.coords)[::3]))
# ---- the seam between the detailed square and the land beyond, which is drawn from other points
th=np.radians(np.linspace(-180,180,241)); sq=R_/np.maximum(np.abs(np.sin(th)),np.abs(np.cos(th))); HX,HY=sq*np.sin(th),sq*np.cos(th); HZ=np.array([G(x,y) for x,y in zip(HX,HY)]); SE=[]
for ax_,sg in((0,1),(0,-1),(1,1),(1,-1)):
    m=np.abs((HX if ax_==0 else HY)-sg*R_)<1e-6; u=(HY if ax_==0 else HX)[m]; o_=np.argsort(u); w_=np.linspace(-R_,R_,151); far_=np.interp(w_,u[o_],HZ[m][o_]); row=[]
    for t_,f_ in zip(w_,far_):
        p=(sg*R_,t_) if ax_==0 else (t_,sg*R_); n_=(-sg,0) if ax_==0 else (0,-sg); z_=G(*p); q=(p[0]+n_[0]*9,p[1]+n_[1]*9); row.append([*np.round(p,2).tolist(),round(max(z_,f_),2),*n_,round(G(*q),2)])
    SE.append(row if (ax_==0)==(sg>0) else row[::-1]); print('seam',ax_,sg,'farther land above ours by',round(float((far_-np.array([G(*((sg*R_,t) if ax_==0 else (t,sg*R_))) for t in w_])).max()),2))
P0('ss-seam','','groundseam',0,0,r=10.,beyond=6000,args=dict(rows=SE)); works[-1]['turn']=-90.
# ---- the airliner west of the dam
P0('ss-airliner','','airliner',-382.5,108.8,z=max(G(-361,97),G(-404,120),G(-382,109)),turn=face((.877,-.48)),r=26.); EMPTY.append([[-350,80],[-350,135],[-425,140],[-425,85]])
P0('ss-net','','golfnet',665,-60,z=-2.,r=10.,beyond=3200,args=dict(line=[[-39,90],[-39,-25],[38,-59],[38,60]],h=40.))
# ---- the small intake on the dam
i=min(range(N),key=lambda i:np.hypot(*(P[i]-[-141,104]))); P0('ss-intake','','deckway',*P[i],turn=face(-n[i]),r=10.,args=dict(strips=[[[[0,5.],[0,-4.]],1.5]],pads=[[[-2.2,-8],[2.2,-8],[2.2,-3.6],[-2.2,-3.6]]],z=1.78,gaps=[[0,5.,1.]],lights=False,foot=2.2)); p=P[i]-n[i]*5.8; h_=np.array([(-1.3,-1.3),(1.3,-1.3),(1.3,1.3),(-1.3,1.3)]); P0('ss-intake-hut','','hotelblocks',*p,turn=face(-n[i]),r=8.,args=dict(blocks=[dict(q=r2(h_),z=1.8,n=1,fh=3.,all=['blank','wallwhite'],roof='milkroof')]))
# ---- tall houses and the monorail north and east of the lake, where the aerial photograph shows them
from cam import proj,back; CM=np.load(H_+'/cam3.npy'); TW=[(190,365,20,305,0),(227,368,24,302,0),(290,388,26,338,1),(312,400,26,320,1),(350,412,40,315,1),(380,385,28,318,1),(405,395,26,330,1),(427,392,20,328,1),(290,330,18,278,2),(320,330,20,282,2),(275,340,18,305,2),(255,365,24,330,2),(685,428,16,382,3),(708,432,18,385,3),(530,418,20,397,4),(570,430,22,408,0),(604,438,24,410,4),(632,440,24,412,0),(983,410,14,380,1),(1000,412,16,378,1),(965,410,10,395,1),(1190,402,24,378,5),(1215,408,24,380,5),(1245,415,24,385,5),(1270,420,20,395,5),(1180,368,26,345,1),(1212,366,26,340,1),(1245,352,26,330,1),(785,365,18,347,1),(805,378,20,360,1),(825,370,20,350,1),(845,374,12,355,1)]; FB=[]
for u,v,wp,top,m in TW:
    c=back(CM,(u,v),-3.)[:2]; D=float(np.hypot(*(c-CM[:2]))); w_=wp*D/CM[5]*.95; h_=next(z for z in np.arange(5,260,1.) if proj(CM,np.array([[*c,z-3]]))[0][1]<top); a=math.atan2(*(c-CM[:2])[::-1])+.5; e=np.array([math.cos(a),math.sin(a)]); f=np.array([-e[1],e[0]]); d_=min(w_,26.)*.5; w2=w_*.5; FB.append((c,dict(q=[c+e*i*d_*.8+f*j*w2 for i,j in((-1,-1),(1,-1),(1,1),(-1,1))],z=-4.,h=round(h_,1),**[dict(m='smokeglass',band='sheetgrey'),dict(m='smokeglass',band='wallwhite',bar='wallwhite'),dict(m='brownsteel',band='beigepaint'),dict(m='smokeglass',band='beigepaint',bar='creampaint'),dict(m='wallwhite',band='smokeglass'),dict(m='creampaint',band='wallwhite')][m])))
for k in range(4): A=sorted(FB,key=lambda a:a[0][0])[len(FB)*k//4:len(FB)*(k+1)//4]; c=np.mean([a[0] for a in A],0); P0(f'ss-tall-{k+1}','','bayblocks',*c,r=10.,beyond=3800,args=dict(blocks=[dict(d,q=r2(np.array(d['q'])-c)) for _,d in A]))
print('tall',[(a[0].round().tolist(),a[1]['h']) for a in FB][:6]); ML=np.array([back(CM,w,9.)[:2] for w in((655,433),(700,440),(760,447),(820,448),(880,440),(940,428),(1000,418),(1060,408),(1130,396))]); c=ML.mean(0); print('monorail',ML.round().tolist()); P0('ss-monorail','','monorail',*c,z=-2.,r=10.,beyond=3800,args=dict(line=r2(ML-c),top=12.))
# ---- cars
CP=[((-99,-174),(-66,-173),90.,.95),((-100,-181),(-66,-180),90.,.9),((-101,-187),(-66,-186),90.,.95),((-101,-194),(-66,-193),90.,.9),((8,-191),(60,-206),75.,.9),((6,-199),(60,-214),75.,.85),((12,-206),(74,-223),75.,.9),((284,191),(334,191),90.,.85),((284,197),(334,197),90.,.8),((284,208),(334,208),90.,.9),((284,214),(334,214),90.,.7),((-76,170),(-46,186),60.,.7),((20,150),(50,146),90.,.7)]
c=np.array([-80.,-184.]); rows=lambda A,c:[[*r2([np.array(a)-c])[0],*r2([np.array(b)-c])[0],round(max(G(*a),G(*b),G(*((np.array(a)+b)/2)))+.08,2),h,f] for a,b,h,f in A]
for k,A in enumerate((CP[:4],CP[4:7],CP[7:11],CP[11:])): c=np.mean([x[0] for x in A],0); P0(f'ss-cars-{k+1}','','parkedcars',*c,r=8.,args=dict(rows=rows(A,c)))
# ---- the quarter north of the lake: houses close to one another, set to the run of its streets
parks=unary_union([p for i,k,p in AR if k!='water' and i!='relation/9038835']); HILL=next(p for i,k,p in AR if i=='relation/9038835'); old=unary_union([Polygon(q).buffer(1.3) for k,q in BL.items() if len(q)>3 and Polygon(q).is_valid]+[p.buffer(3) for p in taken]); big_=unary_union([ROADS,parks.buffer(2),LAKE.buffer(24),old,HILL]); pb=prep(big_)
st=[(b-a) for k,q in WY.items() if KD[k]=='residential' and q[:,1].mean()>215 for a,b in zip(q[:-1],q[1:])]; A_=np.array([math.atan2(d[1],d[0])*4 for d in st]); w=np.array([np.hypot(*d) for d in st]); ang=math.degrees(math.atan2((w*np.sin(A_)).sum(),(w*np.cos(A_)).sum())/4); print('street angle',round(ang,1)); ca,sa=math.cos(math.radians(ang)),math.sin(math.radians(ang)); HH=[]; RT=np.array([[ca,-sa],[sa,ca]])
from lakepark import TOWN
for u in np.arange(-640,640,12.1):
    for v in np.arange(-640,640,11.4):
        p=RT@[u+rg.normal(0,.35),v+rg.normal(0,.35)]
        if max(abs(p))>441 or not(p[1]>205 or p[0]>396 or (p[0]>300 and p[1]<-215)): continue
        k=int(rg.choice(9,p=[.21,.17,.13,.14,.10,.05,.08,.06,.06])); (wd,d,h),*_=TOWN[k]; s=rg.uniform(.9,1.05); tr=90*rg.integers(4); w_,d_=(wd,d) if tr%180==0 else (d,wd); Q=(np.array([(-w_/2,-d_/2),(w_/2,-d_/2),(w_/2,d_/2),(-w_/2,d_/2)])*s)@RT.T+p
        if pb.intersects(Polygon(Q)) or rg.random()<.05: continue
        HH.append([*p,min(G(*a) for a in Q),ang+tr,k,s])
many('ss-town','townhouses',HH,cut=9,r=20.,); print('town houses',len(HH)); EMPTY+=[[[-450,205],[-450,450],[450,450],[450,205]],[[396,-215],[396,205],[450,205],[450,-215]],[[300,-450],[300,-215],[450,-215],[450,-450]]]
# ---- floor of the park north-east of the lake
ell=lambda x,y,a,b,t,n_=28:np.array([(x+a*math.cos(u)*math.cos(t)-b*math.sin(u)*math.sin(t),y+a*math.cos(u)*math.sin(t)+b*math.sin(u)*math.cos(t)) for u in np.linspace(0,2*math.pi,n_,endpoint=False)]); c=np.array([222.,152.]); z=-.44; F_=[(ell(256,146,16.5,12.5,.1),'redpaver'),(ell(285,151,13.5,10.5,-.2),'redpaver'),(ell(256,146,13.6,9.6,.1),'lawn'),(ell(285,151,10.8,7.8,-.2),'lawn'),(ell(168,166,17,13,.3),'redpaver'),(ell(164,171,8.5,6.5,.3),'lawn'),(np.array([(184,138),(240,140),(240,146),(184,146)],float),'redpaver'),(np.array([(200,146),(214,146),(214,180),(200,180)],float),'redpaver'),(np.array([(168,134),(188,136),(186,150),(166,148)],float),'paleaqua')]
P0('ss-park','','terrace',*c,r=30.,args=dict(paved=[[r2(q-c),round(z+.03*(m=='lawn')+.05*(m=='paleaqua')+.004*k,3),m] for k,(q,m) in enumerate(F_)],boxes=[[228-c[0],186-c[1],z+1.9,26.,6.,3.8,8.,'cleanwhite'],[228-c[0],186-c[1],z+3.9,28.,8.,.3,8.,'zincsteel'],[202-c[0],166-c[1],z+3.1,7.,7.,.25,0.,'zincwhite'],*[[202-c[0]+a,166-c[1]+b,z+1.5,.25,.25,3.,0.,'zincwhite'] for a in(-2.8,2.8) for b in(-2.8,2.8)]])); CLEAR+=[[256,146,17.],[285,151,14.],[168,164,17.],[177,142,13.],[228,186,15.],[207,160,10.],[212,142,8.],[194,142,8.],[230,142,8.]]
i=max(range(len(SQ)),key=lambda i:np.hypot(*(SQ[(i+1)%len(SQ)]-SQ[i]))*((lambda d:(d[1]*.6-d[0]*.8)/np.hypot(*d)>.3)(SQ[(i+1)%len(SQ)]-SQ[i]))); a,b=SQ[i],SQ[(i+1)%len(SQ)]; d=(b-a)/np.hypot(*(b-a)); nn=np.array([d[1],-d[0]]); print('sign on',a.round(),b.round()); P0('ss-sign','','wallsign',*(a+d*min(13.,np.hypot(*(b-a))/2)+nn*.35),z=zs+14.6,turn=face(nn),r=10.,args=dict(text='HOTEL SUSUNG',e=1.7,pitch=1.55))
# ---- trees
def scatter(Z,gap,sc,leaf='broadleaved',cap=9999,out=None):
    Z=Z.buffer(0); pz=prep(Z); x0,y0,x1,y1=Z.bounds; C={}; m=0; tries=int((x1-x0)*(y1-y0)/gap**2*9); OUT=PLANT if out is None else out
    for _ in range(tries):
        x,y=rg.uniform(x0,x1),rg.uniform(y0,y1); k=(int(x//gap),int(y//gap))
        if any(np.hypot(x-a,y-b)<gap for i in(-1,0,1) for j in(-1,0,1) for a,b in C.get((k[0]+i,k[1]+j),())) or not pz.contains(Point(x,y)): continue
        C.setdefault(k,[]).append((x,y)); m+=1; OUT.append([round(x,1),round(y,1),leaf,round(rg.uniform(*sc),2)] if out is None else [round(x,1),round(y,1),round(rg.uniform(*sc),2)])
        if m>=cap: break
    return m
ring=lambda i0,i1,f0,f1:Polygon(np.r_[[P[i%N]+n[i%N]*f0(i%N) for i in range(i0,i1)],[P[i%N]+n[i%N]*f1(i%N) for i in range(i0,i1)][::-1]]).buffer(0)
bld=unary_union([p.buffer(2.5) for p in taken]); blo=unary_union([P0_ for P0_ in(ROADS.buffer(1.2),bld,PATH.buffer(2.6))]+[Point(P[i]).buffer(24 if k==1 else 17) for i,k,_ in SP]); run=lambda m:[i for i in range(N) if m[i]]; south=~north&~east&~deck; TR={}; WK=unary_union([LineString(q).buffer(3.4) for q in WALK]+[Polygon(TER).buffer(3)])
for nm,m,f0,f1,g,sc in(('southeast',south&(P[:,0]>185),lambda i:3.,lambda i:max(end[i]+1,17),6.4,(.55,.85)),('south',south&(P[:,0]<=185)&(P[:,0]>-105),lambda i:.8,lambda i:max(end[i]+1,17),5.4,(1.05,1.6)),('stage',south&(P[:,0]<=-105),lambda i:.8,lambda i:max(end[i]+1,17),5.8,(.72,1.05)),('east',east,lambda i:a_[i]-.6,lambda i:end[i]+2.5,6.,(.95,1.5)),('north',north&~deck&~west,lambda i:b_[i]+1.8,lambda i:b_[i]+19,5.8,(.75,1.25)),('west',west,lambda i:b_[i]+1.8,lambda i:b_[i]+16,6.2,(.8,1.3))):
    Z=unary_union([ring(i,i+2,f0,f1) for i in run(m)]).difference(blo).difference(WK); TR[nm]=scatter(Z,g,sc)
TR['isle']=scatter(ISLE.buffer(-1.),4.8,(1.25,1.8)); pk=next(p for i,k,p in AR if i=='way/469075907').difference(ROADS.buffer(2)).difference(unary_union([Point(*c).buffer(r) for *c,r in((256,146,17),(284,150,14),(164,172,13),(175,143,14),(228,188,16),(204,166,9))])).difference(LAKE.buffer(20)).difference(unary_union([LineString(q).buffer(2.4) for k,q in WY.items() if KD[k] in('footway','path') and len(q)>1])); mid=Polygon([(148,126),(304,126),(304,186),(148,188)]); TR['park']=scatter(pk.difference(mid),7.6,(.7,1.15)); TR['lawn']=scatter(pk.intersection(mid),17.,(.6,.9)); g2=next(p for i,k,p in AR if i=='way/887454260').difference(ROADS.buffer(2)).difference(LAKE.buffer(24)).difference(Polygon([(-330,125),(-250,123),(-250,160),(-330,165)])); TR['field']=scatter(g2,7.4,(.6,1.1)); wg=next(p for i,k,p in AR if i=='way/1276784014').difference(ROADS.buffer(2)).difference(LAKE.buffer(26)).difference(Polygon([(-350,80),(-350,135),(-425,140),(-425,85)])).difference(unary_union([Polygon(q).buffer(3) for k,q in BL.items() if len(q)>3])); TR['rides']=scatter(wg,7.6,(.7,1.2))
hill=Polygon([(-450,-196),(-230,-190),(-60,-206),(0,-214),(6,-236),(96,-250),(120,-262),(150,-292),(300,-300),(300,-420),(200,-450),(-450,-450)]).difference(ROADS.buffer(1.5)).difference(bld).difference(unary_union(LOT).buffer(2)).difference(unary_union([Polygon(q).buffer(4) for k,q in BL.items() if len(q)>3])).difference(unary_union([p for i_,k,p in AR if i_=='relation/9038835'])); wood=unary_union([p for i_,k,p in AR if i_=='relation/9038835']).intersection(Polygon([(-446,-446),(300,-446),(300,-150),(-446,-150)])).difference(ROADS.buffer(1.5)).difference(bld).difference(LAKE.buffer(26)); hill=unary_union([hill.intersection(Polygon([(-446,-446),(446,-446),(446,0),(-446,0)])),wood]).buffer(0); print('hill',round(hill.area)); TR['hill']=scatter(hill,5.3,(.95,1.5)); hz_=prep(hill.buffer(-6)); CLEAR+=[[x,y,11.] for x in range(-450,451,15) for y in range(-450,-150,15) if hz_.contains(Point(x,y))]; rp=np.random.default_rng(31); [PLANT[i].__setitem__(2,'needleleaved') for i in range(len(PLANT)-TR['hill'],len(PLANT)) if rp.random()<.58]; TR['lots']=scatter(Polygon([(-64,-160),(190,-215),(180,-232),(96,-222),(0,-206),(-60,-200)]).difference(blo).difference(unary_union(LOT).buffer(1.5)),9.,(.6,1.))
for k,(p,h) in enumerate(zip(LOT,LZ)): c=np.array(p.centroid.coords[0]); q=ccw(np.array(p.simplify(.5).exterior.coords)); P0(f'ss-lot-{k+1}','','terrace',*c,r=8.,args=dict(paved=[[r2(q-c),round(h+.05,2),'tarmac']]))
for i in run(south|east):
    if i%4==0 and not blo.contains(Point(P[i]+n[i]*1.2)) and not WK.buffer(1.2).contains(Point(P[i]+n[i]*1.2)): WILLOW.append([*r2([P[i]+n[i]*1.2])[0],round(float(rg.uniform(.75,1.05)),2)])
print('trees',TR,'willows',len(WILLOW))
R=dict(name='수성못',datum=True,origin=dict(lat=o['lat'],lon=o['lon']),skip=sorted(set(SKIP)),height={'way/941489824':11.,'way/941489822':10.,'way/941489823':9.},zones=[r2([(-3,-3),(3,-3),(3,3),(-3,3)])],style='sa',soil=False,face=0,pins=PINS,yard=[],hedges=[],willows=WILLOW,works=works,halls={})
json.dump(R,open('regions/suseong.json','w'),ensure_ascii=False); print(len(works),'works',len(json.dumps(R))//1000,'KB')
s=dict(main='ss-fountain',empty=EMPTY,view=[-360,-330,210,40,-20,0],pinetone=.9,meadow=True,turf=.6,dist=900,tuck=True,plant=PLANT+[dict(line=r2(WY['1473312118'][:9]),off=7.2,step=7.5,leaf='broadleaved',scale=1.15),dict(line=r2(WY['1473312118'][8:]),off=7.2,step=7.,leaf='broadleaved',scale=.72),dict(line=r2(WY['37401550']),off=7.4,step=7.5,leaf='broadleaved',scale=1.2)],low_suburbs=True,dirt=False,clear=CLEAR); open(f'sites/{SID}.json','w').write('{\n'+',\n'.join(' '+json.dumps(k)+': '+json.dumps(v,ensure_ascii=False) for k,v in s.items())+'\n}\n')
