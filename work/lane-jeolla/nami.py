"""writes regions/namisum.json and sites/tour-128019.json: lanes from the map with the drawn ground's heights, earth ribbons along the paths"""
import json,os,sys,math,numpy as np
sys.path.insert(0,os.getcwd()); import land
from shapely.geometry import LineString,Polygon,Point; from shapely.ops import unary_union
S=os.path.expanduser('~/.cache/msa-diorama/lane-jeolla/'); LAT,LON=37.791779,127.525546
a=np.load(S+'ni-ground.npy'); ax,Z=a[:,0],a[:,1:].copy(); st=ax[1]-ax[0]
d=json.load(open('../../public/dioramas/tours/tour-128019.json')); way={p['osm']:np.asarray(p['line'],float).reshape(-1,2)*[1,-1] for p in d['paths']}
META=np.array([(-172.,-261.),(-140,-258.2),(-100,-255.),(-50,-252.6),(6,-250.)]); PINE=way['way/1363801876']; GINK=way['way/1508200789']; FIR=way['way/1508200790']
prof=lambda x:np.interp(x,[-190,-172,-140,-100,-60,6,20],[-2.1,-1.7,-1.05,-.6,-.35,.22,.3])
# ground: the avenue lies level across its width
X,Y=np.meshgrid(ax,ax,indexing='ij'); ln=LineString(META); dist=np.array([ln.distance(Point(x,y)) for x,y in zip(X.ravel(),Y.ravel())]).reshape(X.shape); on=np.array([ln.interpolate(ln.project(Point(x,y))).x for x,y in zip(X.ravel(),Y.ravel())]).reshape(X.shape)
w=np.clip((dist-17)/16,0,1); w=w*w*(3-2*w); T_=prof(on); Zn=T_*(1-w)+Z*w; pin=(w<.97)&(X>-196)&(X<30); Zn=np.where(pin,Zn,Z)
def gz(x,y):
    i=int((x-ax[0])/st); j=int((y-ax[0])/st); u=(x-ax[i])/st; v=(y-ax[j])/st; A,B,E,F=Zn[i,j],Zn[i+1,j],Zn[i+1,j+1],Zn[i,j+1]; return float(A+u*(B-A)+v*(E-B) if u>=v else A+u*(E-F)+v*(F-A))
def dens(q,s): l=np.r_[0,np.cumsum(np.linalg.norm(np.diff(q,axis=0),axis=1))]; u=np.linspace(0,l[-1],max(2,int(l[-1]/s)+1)); return np.c_[np.interp(u,l,q[:,0]),np.interp(u,l,q[:,1])]
O=np.zeros(2); z0=gz(*O)   # the region starts at the site's own middle
def lane(q,s=5.): q=dens(q,s); z=np.array([gz(*p) for p in q]); return [[round(float(p[0]),2),round(float(p[1]),2),round(float(h-z0),2)] for p,h in zip(q,z)]
W=[]
def cut(q,make,name,ident,seg,args,keep):
    L=np.linalg.norm(np.diff(np.asarray(q)[:,:2],axis=0),axis=1); c=np.r_[0,np.cumsum(L)]; tot=c[-1]; n=max(1,int(round(tot/seg)))
    for i in range(n):
        u0,u1=tot*i/n,tot*(i+1)/n; m=np.array([np.interp((u0+u1)/2,c,np.asarray(q)[:,k]) for k in range(3)]); lo=np.searchsorted(c,u0-12); hi=np.searchsorted(c,u1+12); lo=max(0,lo-1); part=np.asarray(q)[lo:hi+1]-m; part[:,2]=np.asarray(q)[lo:hi+1,2]-m[2]; base=c[lo]
        W.append(dict(id=f'{ident}{i+1}',name=name,make=make,at=[round(float(m[0]),2),round(float(m[1]),2)],z=round(float(m[2]),2),turn=-90,keep=.5,args=dict(line=np.round(part,2).tolist(),u0=round(float(u0-base),2),u1=round(float(u1-base),2),ends=[int(i==0),int(i==n-1)],seed=7+i,**args(i,n))))
meta=lane(META); cut([p for p in meta if p[0]<=0 and p[0]>=-152],'nami_redwoods','메타세쿼이아길','nami-redwoods-',50,lambda i,n:dict(label=i==n//2),0)
pine=lane(PINE,8.); cut(pine[3:-6],'nami_pines','중앙잣나무길','nami-pines-',90,lambda i,n:dict(ring=True,lamps=16 if i>=2 else 0,label=i==1),0)
isl=[k for k,q in way.items() if abs(q[:,0]).max()<330 and k not in('way/44072739x',)]
wide=dict.fromkeys(('way/1363801876','way/372978069','way/1508200789','way/1508200790','way/44072737','way/44072756'),2.6)
rng=np.random.default_rng(4)
def ribbon(q,r,wob=1.2):   # bare earth along a lane, its edge uneven
    q=dens(q,6.); return np.round(np.array(unary_union([Point(*p).buffer(r+rng.uniform(-wob,wob),8) for p in q]+[LineString(q).buffer(r-wob)]).simplify(.25).exterior.coords)[:-1],1).tolist()
clear=[[round(float(p[0]),1),round(float(p[1]),1),r] for q,r in((dens(META,5.),12.),(dens(PINE,5.),9.)) for p in q]

# houses of the village, each on the box its outline fits: [middle x, y, degrees, width, depth, options]
def group(ident,name,hs,label=None):
    c=np.mean([h[:2] for h in hs],axis=0); z=gz(*c)-z0
    W.append(dict(id=ident,name=name,make='nami_village',at=[round(float(c[0]),2),round(float(c[1]),2)],z=round(z,2),turn=-90,keep=max(2,round(max(np.hypot(h[0]-c[0],h[1]-c[1]) for h in hs)*0+3)),args=dict(houses=[dict(at=[round(h[0]-c[0],2),round(h[1]-c[1],2),round(gz(h[0],h[1])-z0-z,2)],a=h[2],w=h[3],d=h[4],seed=i,**h[5]) for i,h in enumerate(hs)])))
    clear.extend([[h[0]+np.cos(np.radians(h[2]))*u,h[1]+np.sin(np.radians(h[2]))*u,h[4]/2+2.] for h in hs for u in np.linspace(-max(0,h[3]/2-h[4]/2),max(0,h[3]/2-h[4]/2),max(1,int(h[3]/h[4]+.5)))])
gable=dict(roof='x',mat='sheetgrey',body='cleanwall',k=.44)
group('nami-houses-1','남이섬 마을',[[-24.4,-154.6,-3.2,40.,9.6,dict(gable,n=[11,2,11,2],door=[0,2],e=3.3,porch=2.2)],[-28.3,-171.5,-3.9,38.4,11.,dict(gable,mat='seamgrey',n=[10,2,10,2],door=[0,2],e=3.4,body='timber',sash='white')],[-60.6,-179.2,-94.7,11.7,6.6,dict(gable,mat='slateblue',n=[3,1,3,1],e=2.8)],[-62.5,-196.8,-94.3,23.7,12.,dict(gable,n=[7,3,7,3],e=3.6,porch=3.4,body='brownbrick')]])
group('nami-houses-2','남이섬 마을',[[-19.1,-209.3,-5.8,23.9,9.6,dict(gable,n=[7,2,7,2],e=3.2,porch=2.4,body='pinewall')],[-25.,-229.2,-7.1,16.2,9.6,dict(gable,mat='slate',n=[5,2,5,2],e=3.1,body='timber')]])
group('nami-houses-3','남이섬 마을',[[-26.8,-131.5,-96.5,34.4,9.6,dict(roof='hip',mat='roofbrown',k=.55,body='pinewall',n=[10,2,10,2],door=[0,2],e=3.2,porch=2.6)],[-13.1,-102.3,-7.4,27.3,14.,dict(roof='barrel',mat='sheetgrey',k=.38,body='cleanwall',n=[8,4,8,4],door=[0],e=4.2,porch=3.2)]])
group('nami-houses-4','남이섬 마을',[[34.6,-139.,-94.8,29.,8.,dict(gable,mat='roof_green',n=[9,2,9,2],door=[0,2],e=3.2)],[29.8,-127.8,-4.8,6.,8.,dict(gable,mat='roof_green',n=[1,2,2,1],door=[0],e=3.1)]])
tile=dict(roof='hip',mat='claytile',k=.50,body='cleanwall',e=3.6,sash='timber')
group('nami-houses-5','남이섬 마을',[[53.4,-154.6,-4.6,13.,14.,dict(tile,n=[4,4,4,4])],[48.6,-168.6,-4.6,20.,13.,dict(tile,n=[5,4,5,4])],[48.6,-181.8,-4.6,21.,13.2,dict(tile,n=[6,4,6,4],e=3.9)],[49.4,-196.4,-4.6,23.,15.,dict(tile,n=[7,4,7,4],door=[0,3])]])
group('nami-houses-6','남이섬 마을',[[64.,-181.,-4.6,10.,8.,dict(tile,n=[3,2,3,2])],[74.4,-189.4,-4.6,13.4,13.4,dict(tile,n=[4,4,4,4],door=[0,1])],[67.4,-196.,-4.6,13.,11.6,dict(roof='flat',mat='roof_grey',body='cleanwall',n=[4,3,4,3],e=3.5)]])
group('nami-houses-7','남이섬 마을',[[53.3,-28.,-93.4,20.6,23.8,dict(roof='barrel',mat='zincwhite',k=.32,body='cleanwall',n=[6,6,6,6],door=[0],e=4.6,sash='white')],[52.2,-43.6,-3.4,18.4,10.2,dict(roof='flat',mat='zincwhite',body='cleanwall',n=[5,3,5,3],e=3.3,win=[2.4,2.0,.5],sash='white')],[51.3,-70.9,-5.4,28.3,11.4,dict(roof='flat',mat='white',body='cleanwall',n=[8,3,8,3],door=[0,2],e=3.6,win=[2.8,2.5,.35],sash='white')]])
group('nami-houses-8','남이섬 마을',[[14.9,22.1,-6.6,15.9,18.4,dict(gable,k=.36,mat='seamgrey',n=[4,5,4,5],door=[0],e=3.6,body='pinewall')]])
group('nami-houses-9','남이섬 숙소',[[133.6,-457.4,-86.8,25.2,12.4,dict(gable,k=.36,n=[8,3,8,3],e=6.2,rows=2)],[134.,-430.4,-86.8,29.,8.,dict(gable,n=[9,2,9,2],e=6.0,rows=2)]])
group('nami-houses-10','남이섬 숙소',[[111.7,-357.5,6.4,21.1,10.2,dict(gable,mat='slateblue',n=[6,3,6,3],e=3.4)],[87.1,-360.4,4.1,21.2,21.,dict(roof='hip',mat='slateblue',k=.45,body='cleanwall',n=[6,6,6,6],e=3.6)],[53.6,-387.3,4.2,20.3,12.8,dict(gable,mat='seamgrey',n=[6,3,6,3],e=3.4)]])
group('nami-houses-11','남이섬 선착장',[[18.2,437.6,-30.8,11.,8.2,dict(gable,mat='sheetgrey',n=[3,2,3,2],body='pinewall')],[26.,427.1,-26.2,5.1,8.2,dict(gable,mat='slate',n=[1,2,2,2],body='pinewall')],[41.3,475.9,-35.,15.5,10.,dict(gable,mat='slate',n=[5,3,5,3],body='pinewall',porch=2.2)],[56.6,492.6,-32.8,11.4,5.5,dict(gable,mat='slate',n=[4,1,4,1],body='cleanwall')]])
group('nami-houses-12','남이섬 노래박물관',[[115.4,289.9,-4.5,40.,27.,dict(roof='flat',mat='iron',body='iron',n=[9,6,9,6],door=[0,2],e=7.,win=[3.4,2.2,.6],sash='dark',ribs=.62)],[121.9,315.4,-4.5,20.,23.4,dict(roof='flat',mat='iron',body='iron',n=[5,5,5,5],e=5.4,win=[2.6,2.0,.6],sash='dark',ribs=.62)]])
group('nami-houses-13','남이섬',[[101.3,-506.2,22.3,12.8,12.6,dict(roof='hip',mat='zincwhite',k=.7,body='cleanwall',n=[4,4,4,4],e=3.2)]])
group('nami-houses-14','남이섬',[[-31.5,-382.4,2.2,12.5,9.8,dict(gable,mat='slate',n=[4,2,4,2])]])
group('nami-houses-15','남이섬',[[-182.3,-28.3,-12.5,20.,10.,dict(gable,mat='sheetgrey',n=[6,2,6,2])],[-175.5,-46.6,-90.9,17.8,10.8,dict(gable,mat='sheetgrey',n=[5,3,5,3])]])
group('nami-houses-16','남이섬',[[94.3,138.5,-91.4,9.6,8.4,dict(gable,mat='slate',n=[3,2,3,2])]])
group('nami-houses-17','남이섬',[[-76.5,167.9,57.8,9.3,5.1,dict(gable,mat='slate',n=[3,1,3,1])]])
def put(ident,name,make,x,y,turn=0.,keep=4.,dz=0.,z=None,**args): W.append(dict(id=ident,name=name,make=make,at=[x,y],z=round((gz(x,y)-z0 if z is None else z)+dz,2),turn=round(turn-90.,1),keep=keep,args=args))
for i,(x,y) in enumerate(((113.7,-234.6),(130.1,-238.8),(131.3,-247.4))): put(f'nami-hut-{i+1}','남이섬','roundhall',x,y,keep=4.5,r=3.2,e=2.3,top=3.7,n=10,mat='oldstraw',body='mud')
put('nami-round','남이섬','roundhall',115.8,-304.1,keep=13.,r=11.6)
put('nami-tent','남이섬','sails',59.6,-116.9,64.5,8.,at=[[0,0]],w=17.,d=12.5,h=3.4)
put('nami-dullegil','강변 정자','shingled',-150.,-292.,20.,4.5)
# tomb of General Nami inside its low wall
TW=np.array([[65.4,407.8],[65.8,418.8],[70.,423.4],[79.2,422.9],[82.6,417.5],[82.2,406.9]]); c=np.array([74.2,416.2]); tz=round(gz(*c)-z0,2)
put('nami-tomb','남이장군묘','generaltomb',float(c[0]),float(c[1]),keep=12.,z=tz,wall_=np.round(TW-c,2).tolist())
P2={}
for i,j in zip(*np.nonzero((np.hypot(X-c[0],Y-c[1])<27))): t=np.clip((np.hypot(X[i,j]-c[0],Y[i,j]-c[1])-15)/12,0,1); P2[i,j]=(tz)*(1-t)+(Zn[i,j]-z0)*t
# lotus pond: water a little below a level bank
PO=np.array([[158.3,-407.8],[161.,-405.2],[171.,-405.2],[176.9,-412.3],[179.5,-429.],[177.,-432.6],[175.1,-439.4],[177.8,-450.3],[175.4,-452.2],[173.,-451.9],[169.3,-454.],[170.5,-458.4],[173.,-459.6],[174.8,-458.6],[176.4,-456.6],[178.4,-460.7],[180.6,-464.7],[180.3,-471.],[178.5,-473.6],[169.5,-473.5],[163.4,-466.4],[160.7,-459.6],[162.8,-447.6],[163.2,-440.8],[160.8,-433.1],[158.7,-424.1],[159.5,-419.2],[156.8,-410.8]]); pp=Polygon(PO); pz=-4.4
for i,j in zip(*np.nonzero((np.hypot(X-168,Y+440)<75))): t=np.clip((pp.distance(Point(X[i,j],Y[i,j]))-13)/22,0,1); P2[i,j]=pz*(1-t)+(Zn[i,j]-z0)*t if t<1 else None
P2={k:v for k,v in P2.items() if v is not None}
put('nami-lotusbridge','연못 다리','lotusbridge',169.6,-433.,-6.,9.,z=pz+.16,l=17.6)
def rail(ident,line,z): c=np.mean(line,axis=0); put(ident,'남이섬','pondrail',round(float(c[0]),2),round(float(c[1]),2),keep=1.,z=z,line=[[round(float(p[0]-c[0]),2),round(float(p[1]-c[1]),2),0] for p in line])
rail('nami-pondrail-1',[(159.8,-436.4),(162.4,-441.),(162.,-447.4),(160.,-459.4),(162.6,-466.8),(168.8,-474.2)],pz); rail('nami-pondrail-2',[(158.0,-424.6),(158.8,-419.4),(156.0,-411.),(157.6,-407.2)],pz)
lot=[[167.,-418.,'tall'],[163.,-421.,'lily'],[160.2,-431.9,'off',2.4],[163.5,-432.3,'off',2.4],[166.5,-432.7,'off',2.4],[169.6,-433.,'off',2.4],[172.5,-433.3,'off',2.4],[175.5,-433.6,'off',2.4],[176.,-468.,'off',8.],[172.,-466.,'off',6.],[167.,-468.,'off',5.]]
# wharf: gate and ticket hall under tiled roofs, the landing stage and two ferries
WZ=-9.72; put('nami-ferry-1','남이섬 배','namiferry',-41.,501.,-31.+180.,.5,z=WZ,ramp=1); put('nami-ferry-2','남이섬 배','namiferry',-58.,474.,-24.+180.,.5,z=WZ,ramp=0,seed=5)
put('nami-pontoon','선착장','pontoonstage',-23.,489.5,-149.-90.+180.+180.,2.,z=WZ,l=12.,w=14.,ramp=9.)
put('nami-bottletree','소주병 나무','bottletree',4.,458.,keep=3.)
put('nami-benches','긴 의자','logbenches',2.,452.,keep=1.,at=[[-4.,3.,20.,2.4],[-6.5,9.,95.,2.4],[8.,4.,150.,2.4],[10.5,10.,60.,2.4]])
halls={}; extra=[]
def hanok(k,x,y,turn,w,d,**o): halls[f'extra/{k}']=dict(dict(turn=turn,front='O',back='O',side='O',roof='mat',steps=0,base=.18,bare=True,stair=0,podium=False,paint='plain',wood='new',col=3.4,over=1.4),at=[x,y],w=w,d=d,**o); extra.append(dict(id=f'extra/{k}',rect=[x,y,w+2.8,d+2.8,turn+90]))
hanok('nami-gate',-3.,470.,-31.+180.,10.8,3.6,nx=3,ny=1,col=4.0,name='남이섬 선착장 문'); hanok('nami-ticket',6.,478.,-31.+180.,8.4,4.2,nx=3,ny=1,front='WOW',back='W',side='W',col=2.8,over=1.2)
clear+=[[-3.,470.,9.],[6.,478.,7.],[3.,457.,13.],[-10.,476.,8.],[74.2,414.,13.],[169.6,-433.,13.],[116.,-304.,14.],[59.6,-117.,11.]]; skipb=[b['osm'] for b in d['buildings'] if np.abs(np.asarray(b['ring'],float)).max()<620]
square=[[-14.,470.],[-8.,482.],[4.,486.],[14.,476.],[16.,462.],[12.,449.],[-2.,446.],[-14.,452.]]
yard=[ribbon(META[:],9.5),ribbon(PINE[:],8.),ribbon(GINK,3.6,.8),ribbon(FIR,3.2,.8)]
# the island is wooded wherever the map shows no lawn, path, water or building
lawns=[Polygon(np.asarray(a['ring'],float).reshape(-1,2)*[1,-1]).buffer(-3) for a in d['areas'] if a['kind']=='grass' and a['osm'] in('way/247148865','way/247148867','way/247148870','way/247148874','way/247148881')]
ways=unary_union([LineString(np.asarray(p['line'],float).reshape(-1,2)*[1,-1]).buffer(3.2) for p in d['paths'] if len(p['line'])>1]); rows=unary_union([LineString(META).buffer(11.5),LineString(PINE).buffer(8.5),LineString(GINK).buffer(10.),LineString(FIR).buffer(10.),pp.buffer(4)]); homes=unary_union([Point(q[0],q[1]).buffer(q[2]+1.) for q in clear[len(dens(META,5.))+len(dens(PINE,5.)):]])
near_=unary_union([LineString(META).buffer(46),LineString(PINE).buffer(26),LineString(GINK).buffer(26),LineString(FIR).buffer(24),pp.buffer(34),Point(74.2,416.2).buffer(30)]); land_=np.array([[-175,-255],[-150,-330],[-100,-420],[-10,-480],[90,-515],[200,-500],[215,-400],[180,-240],[165,-80],[150,60],[150,200],[150,330],[125,430],[60,470],[20,440],[-20,430],[-40,330],[-120,200],[-185,60],[-190,-60]])
from shapely.prepared import prep
no=prep(unary_union([ways,rows,homes])); ok=prep(near_.intersection(Polygon(land_).buffer(0))); Lw=prep(unary_union(lawns)); trees=[]; r2=np.random.default_rng(21); cell={}
for _ in range(26000):
    p=np.array([r2.uniform(-200,220),r2.uniform(-520,470)]); q=Point(*p)
    if not ok.contains(q) or no.contains(q) or Lw.contains(q) and r2.random()>.06: continue
    k=tuple((p//12).astype(int)); s_=(6.2 if META[0,0]-20<p[0]<20 and abs(p[1]+254)<48 else 8.2)+3.*r2.random()
    if any(np.hypot(*(p-o))<s_ for a in(-1,0,1) for b in(-1,0,1) for o in cell.get((k[0]+a,k[1]+b),[])): continue
    cell.setdefault(k,[]).append(p); kind='needleleaved' if r2.random()<.38 else 'broadleaved'; trees.append([round(float(p[0]),1),round(float(p[1]),1),kind,round(float(r2.uniform(1.15,1.75) if kind=='needleleaved' else r2.uniform(1.0,1.6)),2)])
def row(q,off,step,kind,lo,hi,seed):
    q=dens(q,1.); l=np.r_[0,np.cumsum(np.linalg.norm(np.diff(q,axis=0),axis=1))]; r3=np.random.default_rng(seed)
    for sd in(-1,1):
        for u in np.arange(4+(sd>0)*step/2,l[-1]-6,step):
            p=np.array([np.interp(u,l,q[:,k]) for k in(0,1)]); f=np.array([np.interp(u+1,l,q[:,k]) for k in(0,1)])-np.array([np.interp(u-1,l,q[:,k]) for k in(0,1)]); f/=np.linalg.norm(f); p=p+np.array([-f[1],f[0]])*sd*(off+r3.normal()*.15)
            if not homes.contains(Point(*p)): trees.append([round(float(p[0]),1),round(float(p[1]),1),kind,round(float(r3.uniform(lo,hi)),2)])
row(GINK,5.6,8.,'broadleaved',.95,1.15,5); row(FIR,5.4,7.,'needleleaved',1.35,1.7,6)
print('trees',len(trees))
reg=dict(trees=trees,name='남이섬',origin=dict(lat=LAT,lon=LON),zones=[[[-300,-560],[300,-560],[300,620],[-300,620]]],only=['-'],style='gung',soil=False,face=-90,datum=True,yard=yard,skip=skipb+['way/1457023896','way/1457023905'],halls=halls,extra=extra,paved=[square],edge='earth',channels=[dict(ring=PO.tolist(),depth=.55,top=pz-.55)],lotus=lot,pins=[[round(float(X[i,j]),1),round(float(Y[i,j]),1),round(float(P2.get((i,j),Zn[i,j]-z0)),2)] for i,j in sorted(set(zip(*np.nonzero(pin)))|set(P2))],works=W)
json.dump(reg,open('regions/namisum.json','w'),ensure_ascii=False)
print('origin ground',round(z0,2),'pins',int(pin.sum()),'works',[(w['id'],w['at'],w['z'],len(w['args'].get('line',[]))) for w in W])

sp=dict(main={'at':[-60,-253],'r':40,'h':24},dist=110,front=0,infill=False,view=[3,-250.1,2.2,-60,-252.7,7.2],dirt='paths',clear=[[round(float(v),1) for v in q] for q in clear],trees=5200,pine=.5)
json.dump(sp,open('sites/tour-128019.json','w'),ensure_ascii=False)
