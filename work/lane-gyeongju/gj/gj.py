"""region and site files of the botanic garden: python gj.py (run in scripts/diorama)"""
import sys,os,json,numpy as np; sys.path[:0]=['.',os.environ['S']+'/gj']
import land, cam4 as C4; from shapely.geometry import Polygon,Point,LineString,MultiPoint
from shapely.ops import unary_union
SID='tour-2648073'; SS=json.load(open(f'../../public/dioramas/tours/{SID}.json')); o=SS['origin']; r2=lambda q:[[round(float(a),2),round(float(b),2)] for a,b in q]
B={b['osm'][-4:]:np.array(b['ring'],float).reshape(-1,2)[:-1]*[1,-1] for b in SS['buildings']}; rg=np.random.default_rng(12)
DOME=r2(C4.D); dome=Polygon(DOME); G0=0.
BASIN=[[32.7,2.3],[32.1,11.6],[29.3,21],[26.2,28.7],[25.4,33.3],[27.7,37.1],[36,35.2],[45.3,29.2],[52,20.2],[48.6,17.1],[45.4,14.1],[41.8,14.2],[39,2.1]]
POND=[[54.4,20.9],[60.7,18.9],[66,18.6],[70.9,18.7],[77,19.9],[80.2,23.4],[81.5,29.5],[81.2,37],[79.2,43],[75.6,44.2],[69.5,42.4],[64.8,42.2],[62.2,45.4],[60.6,49.6],[57.6,53.6],[52.7,55.6],[46.6,52.8],[38.5,50.2],[32.9,45.9],[33.6,41.2],[42.4,37.2],[49.2,34.6],[47.2,31.2]]
bas,pond=Polygon(BASIN),Polygon(POND); assert bas.is_valid and pond.is_valid and bas.distance(pond)>1.2,(bas.distance(pond))
PLAZA=[[31.6,-4.2],[31.6,2.0],[32.2,1.7],[39.4,1.5],[42.2,13.5],[45.4,13.4],[53.2,12.9],[57.3,8.4],[56.6,2.2],[53.6,-4.2],[43.4,-6.8]]; plaza=Polygon(PLAZA); assert plaza.is_valid
PROM=[[52.5,5.4],[72.7,12.2],[88,17.9],[101.1,22.7],[108.8,21.5],[116.3,16.5],[122.9,9.6],[128.5,8.4],[136.6,8.9],[146.4,12.4],[154.8,11.9],[163.9,15.1],[171.8,14.3],[180.5,9.6]]
def smooth(q,k=3,step=2.):
    l=LineString(q); c=np.array([l.interpolate(v).coords[0] for v in np.arange(0,l.length,step)]+[l.coords[-1]]); p=np.pad(c,((k,k),(0,0)),'edge'); w=np.ones(2*k+1)/(2*k+1); return np.c_[np.convolve(p[:,0],w,'valid'),np.convolve(p[:,1],w,'valid')]
PR=smooth(PROM); prom=LineString(PR); LINK=smooth([[85.2,-26.2],[80.5,-12],[75.2,3.5],[72.7,11]]); link=LineString(LINK)
GP=smooth([[71.2,-37.8],[63.8,-35],[60.9,-30.7],[63,-25.5],[63.4,-20.2],[58.5,-16.3],[55.2,-14.2],[52.6,-10.6],[51.7,-5.8]],1); gp=LineString(GP); GP2=[[63.2,-20.4],[72,-18],[82,-16.4]]
NP=smooth([[59.,56.2],[66,60.5],[78,57],[90,47],[97,36],[104,24.4]]); np_=LineString(NP); NP2=smooth([[59.,56.4],[52,63],[40,72],[22,80],[4,84]]); np2=LineString(NP2); BR0=smooth([[47.0,30.4],[45.,34.],[39.5,38.5],[30.,41.5],[20.,49.5],[6.,56.]],1)
EAST=[[82.6,25.5],[84.2,31.],[84.,38.2],[86.4,43.4],[97.6,42.6],[103.6,31.6],[103.,26.4],[92.,22.8]]; east=Polygon(EAST); assert east.is_valid
WL,WB=-.52,-.62; works=[]; hz=land.Relief(o['lat'],o['lon'],450,hill=True); _=0
def W(id,name,make,p,turn=-90,z=0.,**k): k.setdefault('r',dict(leafbelt=50,palms=90,waterplants=30).get(make)); k={a:b for a,b in k.items() if b is not None}; works.append(dict(id=id,name=name,make=make,at=[round(float(v),2) for v in p],turn=turn,clear=False,z=z,**k))
wrel=lambda q,c:r2(np.asarray(q,float)-c)
# gate, basin, pond
gate=(30.7,-.6); W('gj-gate','','rockgate',gate,0)
def around(k,a0,a1,n=80):   # a line at a distance from the foot of the dome, between two directions seen from its middle
    q=np.array(dome.buffer(k).exterior.coords)[:-1]; c=np.array([0,5.2]); a=np.degrees(np.arctan2(*(q-c).T[::-1]))%360; f=np.linspace(a0,a1,n)%360; i=np.argsort(a); r=np.hypot(*(q-c).T)[i]; a=a[i]; R=np.interp(f,np.r_[a[-1]-360,a,a[0]+360],np.r_[r[-1],r,r[0]]); return c+np.c_[np.cos(np.radians(f)),np.sin(np.radians(f))]*R[:,None]
W('gj-belt1','','leafbelt',(0,0),args=dict(line=r2(around(1.5,9,86)),w=1.5,h=.95)); W('gj-belt2','','leafbelt',(0,0),args=dict(line=r2(around(1.5,-90,-19)),w=1.3,h=.75,seed=5)); W('gj-belt3','','leafbelt',(0,0),args=dict(line=r2(around(1.6,88,268,120)),w=.7,h=.7,mat='palmblade',seed=6))
P0=POND+POND[:1]; W('gj-shore1','','rubble',(0,0),r=90,args=dict(line=P0[:9],k=[.42,.80])); W('gj-shore2','','rubble',(0,0),r=90,args=dict(line=P0[8:],k=[.32,.62],rows=[[.74,-.5],[.22,-.12]],seed=7))
c=np.array([38.,18.]); W('gj-basin','','basin',c,args=dict(ring=wrel(BASIN,c),deep=1.0,verge=1.15,rails=[wrel([[33.1,1.95],[39.25,1.75]],c),wrel([[39.25,1.75],[42.05,13.9]],c)],stones=wrel([[45.2,17.2],[42.6,29.6]],c)))
a,b=np.array([47.6,31.0]),np.array([59.2,56.1]); m=(a+b)/2; d=b-a; W('gj-bridge','','archbridge',m,float(np.degrees(np.arctan2(d[1],d[0])))-90,args=dict(l=round(float(np.hypot(*d)),2)))
cp=np.array([60.,36.]); pads=[(68,27,2.6),(72.5,24.6,1.9),(63.5,24.5,2.2),(76.5,29.5,2.),(70,34.5,2.8),(64,33,1.7),(58,27.5,2.3),(76.5,37,1.9),(56.5,36.5,2.),(60.5,39,1.5),(51.5,41.5,2.3),(45,43.5,2.),(41,46.5,1.6),(49.5,48.5,1.9),(56.5,47,1.7),(66,39.5,1.3),(74.8,33,1.2),(59.8,33.4,1.2)]
in_=lambda q,k:Polygon(q).buffer(-k)
tall=[(79.4,33.5,1.0),(78.6,40.6,1.3),(71.5,41.2,1.2),(63.,41.5,1.2),(56.6,52.4,1.2),(36.,44.6,1.3),(46.5,34.8,1.0),(56.5,21.8,1.1),(66.3,20.,1.),(74.,20.7,1.),(70.2,29.8,1.1),(61.6,28.6,.9)]; canna=[(81.8,34.5,.9),(80.3,42.2,1.),(63.2,44.,.9),(68.4,17.6,.9),(58.2,18.4,.9),(76.,45.2,1.),(54.6,56.6,.8)]
jets=[(66.5,30.5,.9),(73.2,28.6,.8),(60.5,24.,.8),(54.,44.,.8),(47.8,46.,.7)]
W('gj-lily','','waterplants',cp,z=WL,args=dict(pads=[[*np.round(np.array(p[:2])-cp,2).tolist(),p[2]] for p in pads],tall=[[*np.round(np.array(p[:2])-cp,2).tolist(),p[2]] for p in tall],jets=[[*np.round(np.array(p[:2])-cp,2).tolist(),p[2]] for p in jets]))
W('gj-canna','','waterplants',cp,z=0.,args=dict(canna=[[*np.round(np.array(p[:2])-cp,2).tolist(),p[2]] for p in canna])); W('gj-cones','','cones',(66,52),args=dict(at=[[2.4,3.6,4.2,1.6],[.6,8.6,4.2,1.6]]))
# palms
blocked=unary_union([bas.buffer(1.4),pond.buffer(1.6),plaza.buffer(.4),dome.buffer(3.2),LineString([a-d*.1,b+d*.06]).buffer(2.4),link.buffer(2.2),east.buffer(.6),gp.buffer(1.3),Polygon([[96,-14],[122,-14],[122,2],[96,2]]),Point(66,54).buffer(4)]); P_=[]
def put(x,y,s,k,gap=2.1):
    if blocked.contains(Point(x,y)) or any((x-q[0])**2+(y-q[1])**2<gap*gap for q in P_): return
    P_.append([round(float(x),2),round(float(y),2),round(float(s)*.88,2),k])
for off,st,t0 in((5.0,2.9,3.),(7.4,3.1,4.),(9.6,3.6,2.)):
    for sd in(-1,1):
        for v in np.arange(t0,118 if off<7 else 66,st):
            p,q=np.array(prom.interpolate(v).coords[0]),np.array(prom.interpolate(v+.5).coords[0]); u=(q-p)/np.hypot(*(q-p)); x,y=p+np.array([-u[1],u[0]])*sd*(off+rg.normal()*.25)+u*rg.normal()*.4
            if v>60 and rg.random()<.45: continue
            put(x,y,rg.uniform(1.0,1.28),int(rg.random()<(.75 if v<34 else .3)))
CL=Polygon([[31.5,-6.2],[42.2,-8.2],[50.,-6.4],[50.5,-10.5],[41,-17.5],[31.5,-14.5]])
for x in np.arange(30,52,2.5):
    for y in np.arange(-18,-5,2.4): CL.contains(Point(x,y)) and put(x+rg.normal()*.3,y+rg.normal()*.3,rg.uniform(1.,1.25),1)
for x,y,s in((70.5,48.,1.05),(75.5,50.5,1.2),(84.5,49.,1.1),(89.5,39.5,.0),(66.5,64.5,1.),(56,62.,.95),(92.6,51,1.),(107.5,29.5,1.05),(47,58.5,.9),(78,66,1.1)): s and P_.append([x,y,s,2])
P_+=[[x,y,s,3] for x,y,s in((67.5,46.2,.9),(69.6,45.6,.75),(72.6,47.,1.),(78.6,48.4,.95),(81.,46.6,.8),(74.2,53.6,.9),(88.2,50.6,1.),(91.,48.,.85),(63.,62.8,.9),(58.4,60.4,.8),(104.6,32.4,.9),(48.2,-9.4,.8),(35.2,-9.4,.8))]
cq=np.array([74.,14.]); W('gj-palms','','palms',cq,args=dict(at=[[round(p[0]-cq[0],2),round(p[1]-cq[1],2),*p[2:]] for p in P_])); print(len(P_),'palms')
# lamps along the walk
L_=[]
for v in np.arange(6,118,13.):
    for sd in(-1,1):
        p,q=np.array(prom.interpolate(v+(6 if sd>0 else 0)).coords[0]),np.array(prom.interpolate(v+.5+(6 if sd>0 else 0)).coords[0]); u=(q-p)/np.hypot(*(q-p)); x,y=p+np.array([-u[1],u[0]])*sd*4.35; blocked.contains(Point(x,y)) or L_.append([x,y,5.4 if int(v/13)%2 else 6.6,0 if int(v/13)%2 else 1])
L_+=[[45.9,-27,3.4,2],[61.6,-14.8,3.2,2],[65.2,-28,3.2,2],[84.4,27.6,5.6,0],[96.8,42.,5.6,0],[60.6,58.6,4.8,0],[41.,74.,4.8,0]]+[[x,y,13.,3] for x,y in((132,64),(110,118),(70,132),(155,96))]
W('gj-lamps','','lampposts',(80,20),args=dict(at=[[round(x-80,2),round(y-20,2),h,k] for x,y,h,k in L_]))
W('gj-tubs','','tubs',(90,34),args=dict(at=[[-5.3,.6,1.25],[-5.6,-5.4,1.25],[-3.,7.8,1.1],[8.4,7.,1.1],[11.6,-2.6,1.1],[-1.,-9.6,1.1]]))
W('gj-rail','','frontrail',(83.9,33.),0,args=dict(w=9.6))
# buildings
tw=lambda q:r2(np.array(q,float)@np.array([[np.cos(np.radians(6)),np.sin(np.radians(6))],[-np.sin(np.radians(6)),np.cos(np.radians(6))]])+[-12,137]); TURF=tw([[-26,-12],[-16,-16.4],[-8,-18.2],[-1,-18],[9,-17.2],[19,-14],[24,-4],[22,7],[0,11],[-20,9],[-27,2]])
RD=np.degrees(np.arctan2(.31,.95))
W('gj-loft','','lofthouse',(109.2,-8.4),RD-90); W('gj-red','','pavilion',(128.6,-2.6),RD-90,args=dict(w=8.5,d=6.,h=3.,roof='redroof',walls='limewash'))
ja=np.array([-3.5,79.]); W('gj-orchid','진틀리움','seamhall',(-15.3,81.4),float(np.degrees(np.arctan2(5,20)))-90+90,args=dict(w=20.6,d=24.,text='진틀리움'))
W('gj-plant','','planthouse',(-38.5,74.),0,args=dict(w=26.)); W('gj-pav','','pavilion',(36,71.5),-60)
t0,t1=np.array([13.,-44.3]),np.array([45.,-33.6]); u=(t1-t0)/np.hypot(*(t1-t0)); n_=np.array([u[1],-u[0]]); tc=(t0+t1)/2+n_*4.4; W('gj-tent','','zigtent',tc,float(np.degrees(np.arctan2(n_[1],n_[0])))+180,args=dict(l=33.,d=7.,n=8))
W('gj-tower','정글타워','slidetower',(-12.,137.),-84)
SB=(190.4,-128.); W('gj-ball','','starball',SB,120)
bed=lambda a0,a1,r0,r1:r2(np.r_[[(np.cos(t)*r1,np.sin(t)*r1) for t in np.radians(np.linspace(a0,a1,9))],[(np.cos(t)*r0,np.sin(t)*r0) for t in np.radians(np.linspace(a1,a0,9))]])
W('gj-beds','','flowerbeds',SB,args=dict(beds=[[bed(140,205,6.2,8.6),'bloomw'],[bed(215,275,6.2,8.6),'bloomy'],[bed(35,95,6.2,8.6),'bloomw'],[bed(150,200,11,15),'bloomv'],[bed(205,250,11,15),'bloomp'],[bed(100,140,11,15),'bloomr'],[bed(255,300,11,14.5),'bloomw'],[bed(150,190,17,21),'bloomp']]))
# glasshouses
GH={'6834':(3.6,3.6,1.1,0),'6862':(6.4,3.4,1.9,1),'6861':(6.4,3.4,1.9,1),'5574':(8.,4.,1.6,0),'6871':(6.4,3.4,1.9,1),'5583':(6.4,3.2,1.8,1),'5589':(6.4,3.2,1.8,1),'4011':(6.4,3.2,1.8,1),'5577':(6.4,3.2,1.8,1),'5578':(6.4,3.2,1.8,1),'4120':(6.4,3.2,1.8,1),'1547':(6.4,3.2,1.8,1)}; skip=['way/488996869']; _=0
for k,(bay,eave,rise,arch) in GH.items():
    q=B[k]; c=q.mean(0); e=np.roll(q,-1,0)-q; L=np.hypot(*e.T); an=np.degrees(np.arctan2(e[:,1],e[:,0]))%90; a0=float(np.degrees(np.angle((L*np.exp(4j*np.radians(an))).sum())/4)); q0=Polygon(q-c); R_=lambda t:np.ptp((np.array(q0.exterior.coords)@np.array([[np.cos(np.radians(t)),-np.sin(np.radians(t))],[np.sin(np.radians(t)),np.cos(np.radians(t))]])),0)
    s=R_(a0); a0=a0 if s[0]>=s[1] else a0+90; osm=next(b['osm'] for b in SS['buildings'] if b['osm'].endswith(k)); skip.append(osm); near=np.hypot(*c)<230; W(f'gj-gh{k}','','glassrows',c,-90,z=0. if near else round(float(hz.at(*c)),2),args=dict(ring=r2(q-c),turn=round(a0,2),bay=bay if near else 9.6,eave=eave,rise=rise if near else rise*1.3,arch=bool(arch)))
# trees
leafy=lambda x,y,s:[round(float(x),1),round(float(y),1),'broadleaved',s]; pine=lambda x,y,s:[round(float(x),1),round(float(y),1),'needleleaved',s]
rowA=smooth([[17,52],[30,58],[42,66]],0,4.4); rowB=smooth([[8,57],[21,63.5],[33,72]],0,4.6); T_=[leafy(x,y,round(float(rg.uniform(.40,.48)),2)) for q in(rowA,rowB) for x,y in q]+[leafy(x,y,.42) for x,y in((43,69.6),(33.4,77),(26,78.6),(14.,70.),(5.,64.4))]
SG=Polygon([[49,-9],[56,-6],[66,2],[72,5],[79,-9],[83,-22],[66,-33],[48,-30],[44,-20]]); hard=unary_union([plaza.buffer(2.5),gp.buffer(1.8),link.buffer(2.6),prom.buffer(11),LineString(GP2).buffer(1.6),CL.buffer(1.5),*[Point(p[:2]).buffer(1.6) for p in P_]]); Q=[]
for x,y in rg.uniform([44,-34],[84,6],(3000,2)):
    if SG.contains(Point(x,y)) and not hard.contains(Point(x,y)) and all((x-a)**2+(y-b)**2>4.3**2 for a,b in Q): Q.append((x,y))
T_+=[(pine if i%5==0 else leafy)(x,y,round(float(rg.uniform(.34,.62)),2)) for i,(x,y) in enumerate(Q)]; print(len(Q),'trees in the south garden')
T_+=[leafy(x,y,s) for x,y,s in((47.5,60.5,.5),(66,47.5,.42),(73.,55.,.46),(83,56.5,.55),(94,55,.6),(101,47,.55),(107,38,.6),(112,31,.5),(3,117,.6),(-34,116,.62),(-37,104,.5),(14,112,.55),(24,104,.6),(33,95,.6),(43,90,.6))]
T_+=[leafy(*p,round(float(rg.uniform(.5,.66)),2)) for p in smooth([[36,88],[60,78],[90,66],[118,56],[139,47]],0,8)]+[leafy(x,y,.5) for x,y in((140,-2),(148,1),(156,4),(92,-12),(94,2),(88,8))]
far=[pine(*p,round(float(rg.uniform(.6,.85)),2)) for q in([[-46,150],[-44,110],[-42,60],[-41,20],[-38,-30],[-32,-58]],) for p in smooth(q,0,7)]
T_+=far; WIL=[[63.5,57.5,.55],[86.2,46.2,.55]]
# ground: the garden is level
ax=np.linspace(-450,450,int(900/12.)+1); FL=Polygon([[-46,-62],[12,-150],[210,-160],[232,-100],[236,20],[196,46],[120,70],[60,124],[30,176],[-46,176]]); pins=[[round(float(x),2),round(float(y),2),0.] for x in ax for y in ax if FL.contains(Point(x,y))]
LAWN=Polygon([[-45,-66],[14,-52],[52,-36],[88,-24],[165,6],[196,20],[196,40],[140,60],[118,50],[40,84],[34,120],[36,170],[-46,170]]); hardG=unary_union([plaza,east,prom.buffer(3.6)])
R=dict(name='거제식물원',origin=dict(lat=o['lat'],lon=o['lon']),zones=[r2(dome.buffer(6).simplify(.4).exterior.coords[:-1])],style='sa',soil=False,face=0,pins=pins,edge='earth',channels=[dict(ring=r2(bas.buffer(1.05,join_style='mitre').exterior.coords[:-1]),depth=round(.19-WB,3)),dict(ring=POND,depth=round(.23-WL,3))],willows=WIL,works=works,trees=T_,halls={})
json.dump(R,open('regions/geoje-garden.json','w'),ensure_ascii=False,indent=None); print(len(pins),'pins',len(works),'works',len(json.dumps(R))//1000,'KB')
view=[124.,40.,15.5, 13.,9.,8.5]
s=dict(main='jungle-dome',view=view,skip=skip+['way/488974015','way/488996829','way/488996868','way/488996867','way/488996866'],grass=[r2(q.exterior.coords[:-1]) for q in (lambda w:getattr(w,'geoms',[w]))(LAWN.simplify(.3))],trees=3600,pine=.5,low=[[0,0,500,6]],low_suburbs=True,
 beds=[dict(ring=TURF,mat='lawn',up=.05),dict(ring=PLAZA,mat='greypaver',up=.10,sharp=1),dict(ring=EAST,mat='greypaver',up=.10,sharp=1)],
 trails=[dict(line=r2(PR),w=7.9,mat='greypaver',up=.09),dict(line=r2(PR),w=6.7,mat='rosebrick',up=.13),dict(line=r2(smooth([[31.9,-.6],[41,-.6],[47,2.2],[52.5,4.4],[54.6,5.1]],1)),w=.32,mat='ocherbrick',up=.15),dict(line=r2(PR+[0.,-1.1]),w=.32,mat='ocherbrick',up=.17),dict(line=r2(LINK),w=3.2,mat='greypaver',up=.11),*[dict(line=tw(q),w=1.5,mat='greypaver',up=.10) for q in([[8,-5.6],[7,-11],[2,-15],[-6,-14],[-14,-12],[-22,-9]],[[2,-15],[12,-13],[19,-9]])],dict(line=r2(GP),w=1.6,mat='blockpaver',up=.09),dict(line=r2(GP2),w=1.5,mat='blockpaver',up=.09),dict(line=r2(NP),w=2.2,mat='blockpaver',up=.09),dict(line=r2(NP2),w=2.2,mat='blockpaver',up=.09),dict(line=r2(BR0),w=1.8,mat='blockpaver',up=.09)])
open(f'sites/{SID}.json','w').write('{\n'+',\n'.join(' '+json.dumps(k)+': '+json.dumps(v,ensure_ascii=False) for k,v in s.items())+'\n}\n')
L=open('landmarks.json').read().split('\n'); i=[i for i,l in enumerate(L) if '"id":"jungle-dome"' in l.replace(' ','')]; assert len(i)==1; j=json.loads(L[i[0]].rstrip(',')); j=dict(id='jungle-dome',name='정글돔',make='glassdome',args=dict(ring=DOME),r=48,turn=-90,size=[58.0,90.4],skip=['way/488996869'],note='평면은 지도 외곽선을 공식 길이 90 m 와 너비 58 m 에 맞춰 키웠다. 단면은 항공 사진에서 되짚은 값',lat=o['lat'],lon=o['lon']); L[i[0]]=json.dumps(j,ensure_ascii=False)+(',' if L[i[0]].endswith(',') else ''); open('landmarks.json','w').write('\n'.join(L))
