"""region and site files of the cable car over the strait: python sc.py (run in scripts/diorama)"""
import sys,os,json,numpy as np; sys.path[:0]=['.']
import land; from shapely.geometry import Polygon,Point,LineString; from shapely.ops import unary_union,linemerge; from scipy.interpolate import LinearNDInterpolator
SID='tour-2606216'; SS=json.load(open(f'../../public/dioramas/tours/{SID}.json')); o=SS['origin']; r2=lambda q:[[round(float(v),2) for v in p] for p in q]; rg=np.random.default_rng(33); R_=650; U=rg.uniform; A_=lambda q:np.asarray(q,float)
EX=json.load(open(f"{os.environ['DIORAMA_OSMX']}/{SID}.json")); way=lambda k:A_(next(p['line'] for p in SS['paths'] if p.get('osm')=='way/'+k)).reshape(-1,2)*[1,-1]; area=lambda k:A_(next(a['ring'] for a in SS['areas'] if a.get('osm')=='way/'+k)).reshape(-1,2)*[1,-1]; bld=lambda k:A_(next(a['ring'] for a in SS['buildings'] if a.get('osm')=='way/'+k)).reshape(-1,2)*[1,-1]
hz=land.Relief(o['lat'],o['lon'],R_,hill=True); Z0=hz.z0; N_=int(2*R_/12)+1; ax=np.linspace(-R_,R_,N_); cell=ax[1]-ax[0]; X,Y=np.meshgrid(ax,ax,indexing='ij'); G=np.column_stack([X.ravel(),Y.ravel()]); P={}; D0=lambda x,y:float(hz.at(float(x),float(y)))
def dense(q,s=4.,z=None):
    q=A_(q); L=np.r_[0,np.cumsum(np.hypot(*np.diff(q[:,:2],axis=0).T))]; t=np.r_[np.arange(0,L[-1],s),L[-1]]; return np.column_stack([np.interp(t,L,q[:,k]) for k in range(q.shape[1])])
def side(q,d): q=dense(q,3.); g=np.gradient(q[:,:2],axis=0); g/=np.hypot(*g.T)[:,None]; r=q.copy(); r[:,:2]+=np.c_[-g[:,1],g[:,0]]*d; return r
def setz(poly,f):
    q=poly if hasattr(poly,'contains') else Polygon(poly); b=q.bounds
    for x,y in G[(G[:,0]>=b[0])&(G[:,0]<=b[2])&(G[:,1]>=b[1])&(G[:,1]<=b[3])]:
        if q.contains(Point(x,y)): P[round(x,3),round(y,3)]=f(x,y) if callable(f) else f
def plane(q,pts):
    """level through a few measured points"""
    M=np.c_[A_(pts)[:,:2],np.ones(len(pts))]; k=np.linalg.lstsq(M,A_(pts)[:,2],rcond=None)[0]; return lambda x,y:float(k@[x,y,1])
def fr(p,turn): a=np.radians(turn+90); M=np.array([[np.cos(a),np.sin(a)],[-np.sin(a),np.cos(a)]]); return lambda q:A_(q)[...,:2]@M+A_(p)[:2]
# ---------------------------------------------------------------- the island
coast=lambda k:A_(next(l['line'] for l in EX['lines'] if l['osm']=='way/'+k and l['kind']=='coastline'))
ISL=Polygon(coast('97801348')).buffer(0); MOG=Polygon(coast('22787043')).buffer(0)
SH=A_([7.08,-6.34]); C0=A_([-297.5,-413.])+SH; AQ=48.2; aq_=fr(C0,AQ); aq=lambda q:aq_(A_(q)[...,:2]*[1,-1]); STI=A_([-408.1,-434.3]); si=fr(STI,46.); ZI=31.; P1=A_([-339.25,-365.48]); ZP=14.5
MAIN=[(-259,-461,13.0),(-290,-471.5,13.0),(-327,-484,13.3),(-355,-495,14.4),(-384,-506,15.2),(-422,-528,14.6),(-449,-547,14.2)]
LINK=[(-388,-504,15.2),(-386,-492,16),(-390,-486,17),(-402,-489,18.6),(-414,-495,20),(-418,-489,21),(-435,-466,25.5),(-449,-442,29.6),(-449,-432,30.6),(-448,-425,31),(-443,-415,31),(-432,-402,30),(-415,-388,27.6),(-408,-382,26.3),(-387,-371,21.8),(-373,-364,17.3),(-370,-363,16.5),(-361,-369,14.6),(-351,-376,12.2)]
K=[]
for q,w in((MAIN,8.),(LINK,4.)):
    for d in(-w,0,w): K+=side(q,d)[::2].tolist()
K+=[(*q,.5) for q in dense(list(ISL.exterior.coords),9.)]; K+=[(*q,4.5) for q in dense(list(ISL.buffer(-9).exterior.coords),12.) if q[0]>-480 or q[1]<-560]
loc=lambda f,Q:[(*f([a,b]),z) for a,b,z in Q]
K+=loc(aq,[(-3,8,11.2),(28,15,6.5),(63,16,8.),(28,11,11.2),(60,11,11.2),(0,-4,11.3),(66,-4,11.5),(33,-8,11.3),(-29,-4,9.),(-29,-12,11.),(-29,-30,15.8),(-18,-3,10.2),(-6,-9,11.4),(-24,-16,13.4),(-6,-14,14.2),(-19,-23,17.4),(-4,-18,17.6),(-10,-29,18.6),(-14,-35,20.4),(-2,-38,20.6),(-2,-48,22.2),(4,-58,22.4),(64,-50,22.4),(30,-50,22.3),(8,-80,24),(20,-96,23.4),(20,-84,23.6),(66,-75,24.5),(45,-90,27),(70,-60,24)])
K+=loc(si,[(-7,-24,30.9),(8,-24,30.9),(17,-9,31),(0,-38,30.2),(14,-40,30.4),(-12,-36,28.6),(-9,0,29.4),(-9,30,26.),(6,34,26.),(17,30,26.),(20,10,29.6),(24,-10,31)])
K+=[(P1[0]+a,P1[1]+b,ZP) for a in(-10,0,10) for b in(-10,0,10)]+[(-318,-342,11),(-330,-338,12.4),(-345,-332,13),(-356,-330,12.5),(-367,-344,17.),(-380,-341,18.3),(-377,-350,18.4),(-385,-338,18.2),(-378,-318,11),(-398,-316,12.5),(-396,-297,9),(-403,-330,18),(-418,-345,24),(-428,-341,25),(-312,-352,9),(-300,-368,6)]
K+=[(x,y,30) for x,y in((-470,-365),(-452,-382),(-436,-392),(-478,-388),(-440,-399),(-462,-375))]+[(-490,-360,25),(-470,-345,23),(-440,-350,26.5),(-462,-405,30.5),(-480,-420,27),(-462,-440,28.5),(-470,-470,21),(-450,-500,17)]
K+=[(*q,16.8) for q in area('1019614779').tolist()]+[(-300,-514,16.8),(-330,-525,16.6),(-366,-545,14.6),(-349,-551,14.6),(-383,-552,14.4),(-408.4,-529.6,15.5),(-392,-522,15.6),(-365,-517,15.6),(-350,-512,15.8),(-340,-500,16.2),(-301.3,-504.7,20.6),(-295,-509,20.5),(-306,-503.5,20),(-296,-490,19),(-285,-545,14),(-320,-560,12.5),(-420,-560,12)]
KI=A_(K); IN=LinearNDInterpolator(KI[:,:2],KI[:,2]); east=Polygon([(-480,-300),(-200,-250),(-200,-620),(-455,-620),(-470,-520),(-500,-470),(-495,-340)])
for x,y in G:
    q=Point(x,y)
    if ISL.contains(q):
        if east.contains(q): P[round(x,3),round(y,3)]=max(.5,float(IN(x,y)))
        else: P[round(x,3),round(y,3)]=max(1.2 if ISL.exterior.distance(q)>4 else .6,min(D0(x,y),2.+ISL.exterior.distance(q)*.9))
    elif ISL.buffer(40).contains(q): P[round(x,3),round(y,3)]=-1.5
    elif MOG.contains(q): P[round(x,3),round(y,3)]=round(min(11.,1.+MOG.exterior.distance(q)*.62),2)
    elif MOG.buffer(40).contains(q): P[round(x,3),round(y,3)]=-1.5
YD=Polygon(aq([(-27,2),(-27,0),(-3,6),(28,13),(63,14),(67,8),(67,-3),(40,-3),(40,-20),(3,-20),(3,1)])).buffer(0); setz(YD,lambda x,y:min(P[round(x,3),round(y,3)],11.2)); WB=Polygon(aq([(-31,5),(-2.5,6.6),(28,13.6),(63,14.6),(63,40),(-31,40)])).buffer(0)
for (x,y),z in list(P.items()):
    q=Point(x,y)
    if WB.contains(q) and ISL.contains(q): P[x,y]=min(z,max(1.2,7.2-WB.boundary.distance(q)*0-min(6.,Polygon(aq([(-31,5),(-2.5,6.6),(28,13.6),(63,14.6),(63,-60),(-31,-60)])).buffer(0).distance(q)*.33)))
TR_=[([(-27,-12.4),(-2.9,-12.),(-2.9,-20.5),(-25,-21)],14.3,0),([(-23,-20.6),(-2.4,-18.8),(-2.2,-34.5),(-18.5,-34.5)],17.6,0),([(-19,-34.2),(-1.6,-34.8),(-1.6,-45.5),(-17.5,-43.)],20.8,0)]
# ---------------------------------------------------------------- the shore
ST=A_([396.35,402.65]); TS=-138.; ss=fr(ST,TS); ZS=25.5; P2=A_([227.,223.7]); DL=A_([.6907,.7231]); DN=A_([DL[1],-DL[0]]); MU=A_([310.2,276.8])
setz(ss([(-27,-9),(27,-9),(27,28),(-27,28)]),lambda x,y:ZS-.35); setz(ss([(-27,-22),(26,-22),(26,-9),(-27,-9)]),ZS-.8); setz(ss([(-27,28),(27,28),(27,74),(-27,74)]),lambda x,y:ZS-.3+min(16.5,max(0,(float((A_([x,y])-ST)@A_([np.cos(np.radians(TS+180)),np.sin(np.radians(TS+180))]))-28)*.48))); setz(ss([(13,4),(34,4),(34,28),(13,28)]),ZS+5.6)
LOT=dict(a='1249909660',b='1279900737',c='1279900738',d='1138059236',e='1138059237',f='1414015146',g='1550837802'); LZ={}
for k,w in LOT.items():
    q=area(w); c=Polygon(q).buffer(-4); pts=[(x,y,D0(x,y)) for x,y in G if c.contains(Point(x,y))]; LZ[k]=plane(q,pts) if k!='g' else (lambda x,y:16.6); setz(Polygon(q).buffer(5 if k in'de' else 9),LZ[k])
LZ['d']=plane(0,[(389,319,16.6),(514,279,20.4),(391,355,17.4)]); LZ['e']=plane(0,[(394,360,22.),(527,310,25.4),(404,384,23.)]); setz(Polygon(area(LOT['d'])).buffer(3),LZ['d']); setz(Polygon(area(LOT['e'])).buffer(3),LZ['e'])
WALL=A_([(316.6,455,27.,24.5),(315.4,436,25.4,20.8),(317.6,423,24.8,19.),(325,414.6,24.6,18.2),(338,410.8,24.8,18.9),(351,409.4,25.2,20.4),(367,407.6,26.2,23.6)])
setz(np.r_[WALL[:,:2],[(372,424),(376,448),(352,462),(330,462)]],lambda x,y:24.9+max(0,min(4.0,(y-416)*.135))); setz([(320,446),(350,446),(350,463),(320,463)],28.3)
setz([(360,333),(364,339),(374,337),(386,320),(379,317),(362,323)],16.3)
MC=linemerge([LineString(l['line']) for l in EX['lines'] if l['kind']=='coastline' and l['osm']=='way/571752197']); MC=max(getattr(MC,'geoms',[MC]),key=lambda l:l.length); mc=A_(MC.coords); NOSE=[(244,222),(229,205),(259,174),(277,191)]
shore=LineString([p for p in mc if Polygon([(-400,-200),(700,-200),(700,700),(-400,700)]).contains(Point(p))])
for x,y in G:
    q=Point(x,y); d=shore.distance(q)
    if d<30 and x>-260 and y>-160:
        s=shore.project(q); a,b=A_(shore.interpolate(max(s-2,0)).coords[0]),A_(shore.interpolate(s+2).coords[0]); t=b-a; sg=t[0]*(y-a[1])-t[1]*(x-a[0]); inland=Polygon(np.r_[A_(shore.coords),[(700,-160),(700,700),(-300,700)]]).buffer(0).contains(q)
        k=(round(x,3),round(y,3)); P[k]=max(2.9,P.get(k,D0(x,y))) if inland and not Polygon(NOSE).buffer(3).contains(q) else -1.5
setz(Polygon(NOSE).buffer(-.5),-1.5)
sq=Polygon([(330,404),(343,406),(364,405),(380,402),(393,386),(412,378),(372,350),(356,336),(344,350),(330,378)]); pq=plane(0,[(384,388,22.6),(372,398,22.4),(349,399,20.2),(336,398,18.6),(366,358,17.6),(355,345,16.9),(346,372,17.4)]); setz(sq,pq); setz(Polygon(area(LOT['g'])).buffer(1).difference(sq),16.6)
for q,z,lo in TR_: setz(Polygon(aq(q)).buffer(1.5),lambda x,y,z=z:min(z-.5,P.get((round(x,3),round(y,3)),99)))
PINS=[[float(x),float(y),round(float(z-Z0),2)] for (x,y),z in P.items()]; edge={}; L0=ax[-2]
pin=lambda x,y:P.get((round(ax[np.abs(ax-x).argmin()],3),round(ax[np.abs(ax-y).argmin()],3)))
for a in ax[1:-1]:
    for f in(lambda u,v:(u,v),lambda u,v:(u,-v),lambda u,v:(v,u),lambda u,v:(-v,u)):
        rim=max(float(hz.at(*f(float(np.clip(a+d,-R_+1,R_-1)),R_-.1))) for d in(-12,-6,0,6,12)); p=f(float(a),float(L0))
        if rim>-Z0+1.5 and float(hz.at(*p))<rim-.1: edge[p]=max(edge.get(p,-99),round(rim+.1,2)); q=f(float(a),float(ax[-3])); w_=float(hz.at(*q)); w_<rim-3 and edge.setdefault(q,round(w_+(rim-3-w_)*.6,2))
PINS+=[[*p,z] for p,z in edge.items()]; print('pins',len(PINS),'rim',len(edge)); hz.settle(pins=PINS); H=lambda x,y:float(hz.at(float(x),float(y)))
def ground(q,c,m=3.):
    q=A_(q); a,Z=hz.drawn; i0,j0=np.clip(np.floor((q.min(0)-m+R_)/cell).astype(int),0,len(a)-2); i1,j1=np.clip(np.floor((q.max(0)+m+R_)/cell).astype(int)+1,1,len(a)-1); return [round(float(a[i0]-c[0]),2),round(float(a[j0]-c[1]),2),round(float(cell),4),np.round(Z[i0:i1+1,j0:j1+1],2).tolist()]
works=[]; KEEP=dict(station=34,choyang=24,aqua=1,museum=23,toilet=14,cafe=17,hillshop=22,wheel=30,ship=17,turtle=12,stone=8)
def W(id,name,make,p,turn=-90,z=None,**k): works.append({a:b for a,b in dict(id='scc-'+id,name=name,make=make,at=[round(float(v),2) for v in p],turn=round(float(turn),1),clear=False,keep=KEEP.get(id,1),z=z if z is None else round(float(z),2),**k).items() if b is not None})
cen=lambda q:np.round((A_(q)[:,:2].min(0)+A_(q)[:,:2].max(0))/2); rad=lambda q,c,m=4:float(np.ceil(np.hypot(*(A_(q)[:,:2]-c).T).max()+m)); rel=lambda q,c:[[round(float(p[0]-c[0]),2),round(float(p[1]-c[1]),2),*[round(float(v),2) for v in p[2:]]] for p in A_(q)]
def group(id,make,A,key='at',r=None,**k): c=cen([q[:2] for q in A]); W(id,'',make,c,z=0.,r=r or rad([q[:2] for q in A],c),args={key:[[round(float(q[0]-c[0]),2),round(float(q[1]-c[1]),2),*(round(v,2) if isinstance(v,float) else v for v in q[2:])] for q in A],**k})
# ---------------------------------------------------------------- lift
rope=lambda a,b,s:[*a,*b,s]; e_i=(*si([0,-27.6]),ZI+8.4); e_1=(*P1,ZP+47.); e_2=(*P2,86.); e_s=(*ss([-1.4,-.95]),ZS+25.6); e_r=A_([*ss([-18.8,66.3]),ZS+25.9]); P3=A_([533.7,798.3,223.]); k=(646.-e_r[1])/(P3[1]-e_r[1]); cut=e_r+(P3-e_r)*k-[0,0,24*k*(1-k)]
W('rope','사천바다케이블카','sealine',(0,0),z=0.,r=640,args=dict(spans=[[round(float(v),2) for v in rope(*s)] for s in((e_i,e_1,.6),(e_1,e_2,23.),(e_2,e_s,2.3))])); W('rope2','','sealine',(0,0),z=0.,r=700,args=dict(spans=[[round(float(v),2) for v in rope(e_r,cut,1.6)]],first=[.62,.28]))
P1Z=ZP; W('p2','','liftpylon',P2,-133.7,z=4.,r=30,args=dict(h=81.,base=[9.6,9.],rings=[.13,.30,.46,.62,.76],collar=.90,saddles=[10.,11.,.145,.18],leg=[.72,.5],decks=[[.855,1]],stair=False,ladder=True))
W('pad','','pylonpad',P2,-133.7,z=0.,r=20)
W('station','사천바다케이블카 대방정류장','shorestation',ST,TS,z=ZS,r=60); W('choyang','사천바다케이블카 초양정류장','islestation',STI,46.,z=ZI,r=46)
# stones round the foot of the pylon in the sea
at=[]; M0=fr(P2,-133.7)
for a in np.arange(-23,24,1.22):
    for b in np.arange(-25,26,1.22):
        x,y=a+rg.normal()*.16,b+rg.normal()*.16; dx,dy=max(0,abs(x)-11.2),max(0,abs(y)-13.7); d=np.hypot(dx,dy)
        if .2<d<9.4 and y<12: q=M0([x,y]); at.append([*q,2.95-d*.45+rg.normal()*.07,U(1.25,1.75),.7])
def ringat(r,z): e=Polygon([(-11.1,-13.6),(11.1,-13.6),(11.1,13.6),(-11.1,13.6)]).buffer(max(r,.01),quad_segs=4).exterior; return [[*M0(e.interpolate(v,normalized=True).coords[0]),z] for v in np.linspace(0,1,33)]
MU_=[[ringat(.01,2.75),ringat(9.6,-1.75)]]
def revet(s0,s1,rows=5,step=1.25):
    out=[]; up,lo=[],[]
    for v in np.arange(s0,s1,step):
        a,b=A_(shore.interpolate(v-2).coords[0]),A_(shore.interpolate(v+2).coords[0]); t=(b-a)/np.hypot(*(b-a)); n=A_([t[1],-t[0]]); m=A_(shore.interpolate(v).coords[0]); n=n if not LAND.contains(Point(m+n*3)) else -n
        for j in range(rows): out.append([*(m+n*(.1+j*1.2+rg.normal()*.12)+t*(rg.normal()*.14+(j%2)*.6)),2.75-j*.72+rg.normal()*.07,U(1.25,1.8),.7])
        if len(out)%(rows*4)==0 or v+step>=s1: up.append([*(m-n*.8),2.85]); lo.append([*(m+n*6.4),-1.2])
    return out,[[up,lo]]
LAND=Polygon(np.r_[A_(shore.coords),[(700,-160),(700,700),(-300,700)]]).buffer(0); sp=lambda p:shore.project(Point(p)); s_a,s_b=sorted((sp((244,222)),sp((277,191)))); s_0,s_1=sorted((sp((60,372)),sp((430,-10))))
print('shore',round(s_0),round(s_a),round(s_b),round(s_1)); 
def rocks(id,at,un,seed): c=cen([q[:2] for q in at]); W(id,'','armour',c,z=0.,r=rad([q[:2] for q in at],c),args=dict(at=[[round(float(q[0]-c[0]),2),round(float(q[1]-c[1]),2),round(float(q[2]),2),round(float(q[3]),2),q[4]] for q in at],under=[[rel(a,c),rel(b,c)] for a,b in un],seed=seed))
rocks('mound',at,MU_,3)
for i,(a,b) in enumerate(((s_0,(s_0+s_a)/2),((s_0+s_a)/2,s_a-1),(s_b+1,(s_b+s_1)/2),((s_b+s_1)/2,s_1))): rocks(f'bank{i}',*revet(a,b),5+i)
# stage over the water and the landing stage
nn=A_([(244.5,221.5),(228.5,204.8),(258.6,173.6),(277.,191.)]); rr=Polygon(nn).buffer(-4).buffer(4).exterior.coords[:-1]; c=cen(nn); u1=(nn[2]-nn[1])/np.hypot(*(nn[2]-nn[1])); u2=A_([-u1[1],u1[0]]); m=nn.mean(0); W('stage','','seastage',c,z=0.,r=34,args=dict(ring=rel(rr,c),stage=rel([m+u1*a+u2*b for a,b in((-13.5,-5.4),(-13.5,3.),(-15.5,3.),(-15.5,9.6),(10.,9.6),(10.,-5.4))],c),top=3.25))
L1=[nn[1]+(nn[0]-nn[1])*.96+u1*.3,nn[1]+u1*.3+u2*.3+(u2*3-u1*0),nn[1]+u1*3,nn[2]-u1*3,nn[2]-u1*.3+u2*3,nn[3]-u1*.3]; c=cen(L1); W('stagerail','','railrun',c,z=0.,r=34,args=dict(lines=[[[*p,3.25] for p in rel(L1,c)]]))
DK=A_(shore.interpolate(s_a-46 if sp((172,300))<s_a else s_b+46).coords[0]); ta=A_([-.6756,.7373]); W('dock','','floatdock',DK+A_([-.7373,-.6756])*13.,np.degrees(np.arctan2(-.6756,-.7373)),z=0.,r=20)
# ---------------------------------------------------------------- bridges
BC=A_([26.6,-334.2])+A_([.6467,.7632])*215; W('stay','삼천포대교','straitbridge',BC,-40.3,z=0.,r=228); AC=A_([-132.1,-414.9]); W('arch','초양대교','archroad',AC,109.5,z=0.,r=175,args=dict(ends=[-106,168],z=[22.3,13.1]))
bl=fr(BC,-40.3); al=fr(AC,109.5); qa,qb=bl([-218,0]),bl([218,0]); red=[[-5.2,.5,1.9,'orangered'],[5.2,.5,1.9,'orangered']]
def road(id,path,half,walk,piers,**k): c=cen(path); hd=lambda q:float(np.degrees(np.arctan2(*(A_(path)[min(np.argmin(np.hypot(*(A_(path)[:,:2]-q[:2]).T))+1,len(path)-1),:2]-A_(path)[max(np.argmin(np.hypot(*(A_(path)[:,:2]-q[:2]).T))-1,0),:2])[::-1]))); W(id,'','raisedroad',c,z=0.,r=rad(path,c,8),args=dict(path=rel(path,c),piers=[[round(float(q[0]-c[0]),2),round(float(q[1]-c[1]),2),round(hd(q),1),round(float(q[2]),2)] for q in piers],half=half,walk=walk,**{a:([[round(float(v[0]-c[0]),2),round(float(v[1]-c[1]),2),*v[2:]] for v in b] if a in('lamps','cars','signs') else b) for a,b in k.items()}))
q=[(*qa,24.5),(15,-348,24.2),(8,-355.5,24.),(0,-362,23.8),(-13,-371,23.3),(-25,-377,22.7),(*al([-106,0]),22.3)]; road('islet',q,7.5,[1.6,1.6],[(8,-355.5,-1),(-10,-369,-1)])
q=[(*qb,24.5),(322,15,24.1),(340,35.5,23.7),(355,53,23.4),(366,67,23.2),(376,81,23.)]; road('shore',q,7.2,[1.5,1.5],[(327,20.5,-4),(346,42.5,-4)],girder=red)
c_=A_([(376,81,23.),(400,109,22.6),(430,145,22.),(465,187,21.6),(500,229,21.6),(520,253,21.),(536,271.5,19.8)]); road('over',c_,5.2,[.9,.9],[(*p,H(*p)-.5) for p in((398,107),(421,134),(444,162),(467,189.5),(489,216),(519,251))],pier=[3.4,1.0],cars=[[408,118,22.4,49.],[452,172,21.8,50.],[484,209,21.6,230.]])
a_=A_([(381,84,22.9),(400,101.5,21.6),(422,123,19.8),(446,151,17.4),(470,179,14.8),(486,197,13.1),(493,205,12.4)]); b_=A_([(374,87,22.9),(388,103,21.6),(400,119,20.3),(425,148,17.8),(452,181,15.),(470,203,13.2),(480,214,12.6)])
road('rampr',a_,3.9,[.7,.7],[(*p,H(*p)-.5) for p in((410,111),(434,137),(458,165))],girder=[[-2.,1.2,1.2,'concrete'],[2.,1.2,1.2,'concrete']],pier=[2.2,.8]); road('rampl',b_,3.9,[.7,.7],[(*p,H(*p)-.5) for p in((394,111),(412.5,133.5),(438,164.5))],girder=[[-2.,1.2,1.2,'concrete'],[2.,1.2,1.2,'concrete']],pier=[2.2,.8])
q=[(-449,-547,14.2),(-470,-565,15.1),(-490,-582,16.1),(-507,-597,17.),(-530,-616,18.1),(-552,-634,19.),(-571,-649.5,19.7)]; road('west',q,7.4,[1.6,1.6],[(-478,-572,0),(-522,-609.5,-4)],girder=[[-5.2,.6,2.6,'orangered'],[5.2,.6,2.6,'orangered']],lamps=[[-497,-581.5,16.4,310.],[-540,-632,18.5,130.]],cars=[[-500,-593,16.6,221.],[-546,-627,18.8,41.]])
# ---------------------------------------------------------------- aquarium on the island
W('aqua','사천 아라마루 아쿠아리움','oceanhall',C0,AQ,z=12.,r=70); W('dark','','darkhall',aq([0,-52.]),AQ,z=22.5,r=70)
yd=aq([(-2.5,.2),(-2.5,6.3),(28,13.3),(62.6,14.3),(63.2,0.),(66,-1.5),(66,.2)][:5]+[(66,0.),(66,.2)][:0]); c=cen(yd); W('yard','','yards',c,z=0.,r=45,args=dict(items=[[rel(yd,c),11.95,3.,'blockpaver','fairface'],[rel(aq([(-31,-13),(-31,-6.),(-27,0.),(-17.,4.),(-2.5,6.3),(-2.5,-8.),(-7,-11.5),(-24,-13)]),c),11.2,3.,'plazastone','fairface'],[rel(aq([(-25.5,-10.5),(-25.5,-4.5),(-19.5,-1.8),(-12.5,-1.),(-12.5,-10.)]),c),11.35,10.,'paleaqua','cleanwall']]))
wl=aq([(-31.3,-6.),(-27.2,.3),(-17.,4.3),(-2.5,6.6),(28,13.6),(63,14.6)]); wf=[H(*p)-2. for p in wl]; c=cen(wl); W('yardwall','','castwall',c,z=0.,r=55,args=dict(line=rel(wl,c),top=12.15,foot=[round(v,2) for v in wf]))
rows=lambda p,q,z0,z1,w=1.5:[[*(A_(p)+(A_(q)-A_(p))*t+(A_(r_)-A_(p))*0),0] for t in() for r_ in()]
TR=[([(-27,-12.4),(-2.9,-12.),(-2.9,-20.5),(-25,-21)],14.3,11.),([(-23,-20.6),(-2.4,-18.8),(-2.2,-34.5),(-18.5,-34.5)],17.6,13.5),([(-19,-34.2),(-1.6,-34.8),(-1.6,-45.5),(-17.5,-43.)],20.8,17.)]; c=cen(np.concatenate([aq(q) for q,*_ in TR])); W('terraces','','yards',c,z=0.,r=26,args=dict(items=[[rel(aq(q),c),z,lo,'farsand','stone'] for q,z,lo in TR]+[[rel(aq([(-17.5,-23.5),(-6.5,-22.5),(-6.,-30.),(-16.,-30.5)]),c),18.0,17.,'cleanwhite','stone']]))
def bank(a,b,z0,z1,w=1.12,lean=.28,out=.1):
    """blocks stacked against the side of a terrace from a to b; the ground they hold lies to the left"""
    a,b=aq(a),aq(b); L=np.hypot(*(b-a)); u=(b-a)/L; n=A_([-u[1],u[0]]); k=max(2,int(round((z1-z0)/(w*.66)))); q=[]
    for j in range(k):
        for v in np.arange((j%2)*w*.5,L+.01,w*.95): q.append([*(a+u*(v+rg.normal()*.1)+n*(lean*(z1-z0)*(j/(k-1)-1)-out+rg.normal()*.08)),z0+(z1-z0)*(j+.45)/k+rg.normal()*.05,w*U(.95,1.35),.3])
    return q
sd=lambda Q,i:(Q[i],Q[(i+1)%4]); RB=[]
for (Q,z1,z0) in TR: Q=[tuple(p) for p in Q]; RB+=bank(Q[0],Q[1],z0+.2,z1+.25)+bank(Q[3],Q[0],z0+.8,z1+.15)
RB+=bank((-1.6,-3.),(-1.6,-44.5),14.,20.9,1.25,.05,-.35)
group('rocks','rockery',RB,seed=8)
mv=lambda q:[(round(x+SH[0],2),round(y+SH[1],2),z) for x,y,z in q]; stp=mv([(-323.8,-458.8,21.),(-312,-458.5,18.4),(-298,-457.6,16.),(-294,-455.8,15.8),(-284.6,-443.,11.3)]); c=cen(stp); W('stairs1','','slopewalk',c,z=0.,r=26,args=dict(path=rel(stp,c),foot=[round(H(*p[:2]),2) for p in stp]))
st2=[*[(*aq(p),z) for p,z in(((-4.6,-10.8),11.3),((-4.,-16.6),14.6))]]; c=cen(st2); W('stairs2','','slopewalk',c,z=0.,r=8,args=dict(path=rel(st2,c),foot=[11.,13.5]))
st3=[*[(*aq(p),z) for p,z in(((-1.2,-42.6),18.8),((2.,-49.),22.5),((5.,-57.),22.7),((9.5,-78.),24.3))]]; c=cen(st3); W('stairs3','','slopewalk',c,z=0.,r=24,args=dict(path=rel(st3,c),foot=[18.6,21.6,22.3,23.8]))
fd=mv([(-323.8,-458.8,21.),(-330.,-458.4,21.6),(-336,-455.,22.7)]); c=cen(fd); W('stairs4','','slopewalk',c,z=0.,r=10,args=dict(path=rel(fd,c),foot=[20,21,22]))
dw=[*mv([(-284.6,-443,11.3),(-283.,-447.6,11.2)]),(-280.,-462.,11.4)]; c=cen(dw); W('deckwalk','','slopewalk',c,z=0.,r=24,args=dict(path=rel(dw,c),foot=[round(max(.5,H(*p[:2])),2) for p in dw]))
W('footbridge','','archwalk',A_([-323.8,-458.8])+SH,np.degrees(np.arctan2(-39.6,15.4))-90,z=21.,r=46,args=dict(z=[0.,-.4]))
pf=M0; fl=aq([(64.2,-2.5),(64.2,15.6),(82,15.6),(82,4)]); c=cen(fl); W('lace1','','lacefence',c,z=0.,r=18,args=dict(lines=[rel(fl,c)],ground=ground(fl,c)))
fl=si([(-12.5,4.),(-12.5,-31.),(-3.,-36.)]); c=cen(fl); W('lace2','','lacefence',c,z=0.,r=26,args=dict(lines=[rel(fl,c)],ground=ground(fl,c)))
W('wheel','사천아이','giantwheel',(-454.8,-382.5),73.7,z=30.06,r=42); W('ship','','shipdeck',(-390.,-318.),17.,z=20.,r=26); W('sign','','signtower',(-408.4,-529.6),32.,z=15.4,r=10)
# ---------------------------------------------------------------- shops and the hill by the main station
W('museum','사천시립미술관','artmuseum',MU,-135,z=H(*MU)-.05,r=24); W('toilet','','orangeroof',(334.3,256.5),-135,z=H(334.3,256.5)-.05,r=18); W('cafe','','harbourcafe',(347.5,291.4),-115.,z=H(345,286),r=20,args=dict(w=29.6,d=11.))
def shops(id,items): c=cen(np.concatenate([bld(k) for k,*_ in items])); W(id,'','glasshouses',c,z=0.,r=rad(np.concatenate([bld(k) for k,*_ in items]),c),args=dict(items=[[rel(bld(k)[:-1] if np.allclose(bld(k)[0],bld(k)[-1]) else bld(k),c),round(min(H(*p) for p in bld(k)),2),*a] for k,*a in items]))
ids={b['osm'][-4:]:b['osm'][4:] for b in SS['buildings']}; print({k:ids.get(k) for k in('5139','5140','5141','5142','5143','7833','9682','9683','7687','7688','7749','7752','0736')})
shops('shops1',[(ids['5143'],2,4.4,'stonepanel','greenglass','mintpaint',.6,.72,1),(ids['5142'],3,3.5,'wallwhite','mintglass','mintpaint',.5,.62,0),(ids['5141'],2,4.,'cleanwall','bayglass','whitewalk',.7,.5,0)]); shops('shops2',[(ids['7833'],5,3.9,'cleanwall','bayglass','mintpaint',.9,.34,0)])
LP=way('518149711')[:,:2]; AP=way('518149710')[:,:2]; HT=Polygon([[371.9, 389.2], [375.1, 386.2], [373.4, 374.6], [368.7, 370.6], [360.8, 380.0], [367.0, 380.5], [371.1, 382.2]]).buffer(0); GI=Polygon(area('1550837803')).buffer(0).difference(HT.buffer(.7)); GI=max(getattr(GI,'geoms',[GI]),key=lambda g:g.area); SQ=unary_union([LineString(LP).buffer(5.2),LineString(AP).buffer(5.),Polygon([(333,399),(343,402),(362,401),(377,395),(388,385),(370,355),(356,342),(346,369),(332,381)]).buffer(1.),LineString([(388,385),(408,377)]).buffer(4.),Polygon([(362,404),(372,412),(388,398),(392,384),(380,380)])]); AVP=LineString([(252,247),(263,259),(281,279),(319,319)]).buffer(6.3,cap_style=2); more=dict(areas=[dict(kind='parking',osm='drawn/square',ring=[round(float(v),2) for x,y in Polygon(SQ.exterior).difference(GI.buffer(.6)).buffer(0).simplify(.15).exterior.coords for v in(x,-y)]),dict(kind='parking',osm='drawn/avenue',ring=[round(float(v),2) for x,y in AVP.exterior.coords for v in(x,-y)])])
SZ=28.3; W('hillshop','','terraceshop',(331.9,454.1),-90,z=SZ,r=36); W('letters','','citysign',(342.5,419.4),-96,z=25.1,r=14,args=dict(k=1.45)); c=cen(WALL); W('hillwall','','brickbank',c,z=0.,r=40,args=dict(line=rel(WALL[:,:2],c),top=[round(float(v),2) for v in WALL[:,2]],foot=[round(float(v),2) for v in WALL[:,3]]))
pz=A_([(321,446.6),(321,437),(330,433),(349,431),(366,430),(372,434),(373,442),(352,446.6)]); c=cen(pz); W('hillyard','','yards',c,z=0.,r=24,args=dict(items=[[rel(pz,c),28.2,24.,'whitewalk','fairface']]))
q=A_([(383,324,17.),(366,284,16.6),(357,264,12.4),(346,246,7.)]); c=cen(q); W('bluewalk','','bluewalk',c,z=0.,r=46,args=dict(path=rel(q,c),piers=rel([(379.5,315.5),(367.4,287.5),(357.8,265.8),(351.,254.)],c),foot=6.)); W('stone','','whitestone',(369.5,329.),-130,z=16.5,r=12)
W('turtle','거북선','turtlewarship',(184.3,351.3),138-90,z=H(184.3,351.3)-.3,r=16)
# ---------------------------------------------------------------- cars
def rowsof(ring,ang,first,gaps,deep=5.,pitch=2.5,share=.6,inset=1.5,z=None,step=26.):
    """stalls in lines across an outline. ang: direction of the lines, first: distance of the first line from the middle, gaps: way to the next ones and the side the stalls lie on"""
    A=Polygon(ring).buffer(-inset); c=A_(A.centroid.coords[0]); a=np.radians(ang); u,n=A_([np.cos(a),np.sin(a)]),A_([-np.sin(a),np.cos(a)]); out=[]; d=first
    for g,sd in gaps:
        d+=g; l=LineString([c+n*d-u*150,c+n*d+u*150]).intersection(A).intersection(LineString([c+n*(d+deep*sd)-u*150,c+n*(d+deep*sd)+u*150]).intersection(A).buffer(deep*1.2))
        for p in getattr(l,'geoms',[l]):
            if p.length<8: continue
            m=max(1,int(round(p.length/step)))
            for i in range(m): s,e=A_(p.interpolate(i/m,normalized=True).coords[0]),A_(p.interpolate((i+1)/m,normalized=True).coords[0]); out.append([*s,H(*s)+.05,*e,H(*e)+.05,deep,pitch,share,'car',sd])
    return out
def lot(id,rows,seed=5):
    c=cen([q for r in rows for q in((r[0],r[1]),(r[3],r[4]))]); W(id,'','carpark',c,z=0.,r=rad([q for r in rows for q in((r[0],r[1]),(r[3],r[4]))],c),args=dict(rows=[[round(float(v),2) if not isinstance(v,str) else v for v in(r[0]-c[0],r[1]-c[1],r[2],r[3]-c[0],r[4]-c[1],r[5])]+r[6:] for r in rows],seed=seed,far=.3))
pair=[(0,-1),(.15,1)]
lot('lota',rowsof(area(LOT['a']),-45.8,-34.,[(0,1),(17.5,-1),(.15,1),(17.5,-1),(.15,1),(17.,-1)],share=.62)+rowsof(area(LOT['f']),-15.,-9.,[(0,1),(17,-1)],share=.25),4)
lot('lotb',rowsof(area(LOT['c']),-44.,-20.,[(0,1),(17.5,-1),(.15,1),(17.5,-1)],share=.55)+rowsof(area('1279900739'),-135.,-2.6,[(0,1)],share=.8,inset=.3)+rowsof(area('1279900742'),-135.,-2.6,[(0,1)],share=.8,inset=.3),6)
lot('lotc',rowsof(area(LOT['b']),-45.,-22.,[(0,1),(13,1),(13,1),(13,1)],share=.34),7)
lot('lotd',rowsof(area(LOT['d']),-20.,-14.,[(0,1),(16.5,-1),(.15,1),(16.,-1)],share=.62)+rowsof(area(LOT['e']),-20.,-12.5,[(0,1),(16.,-1),(.15,1)],share=.72),8)
HH=lambda *q:[q[0],q[1],H(*q)+.06]; lot('coaches',[[*HH(310.6,377.),*HH(310.6,394.),12.4,4.1,1.,'coach',-1],[*HH(316.,352.6),*HH(337.,353.6),6.5,2.6,.3,'car',1],[*HH(345.2,391.2),*HH(363.2,378.6),6.2,3.,.85,'car',-1]],3)
c=A_([455,396]); sx=[(465.,414.),(454.,381.5)]; W('solar','','carpark',c,z=0.,r=24,args=dict(rows=[],solar=[[round(a[0]-c[0]+o,2),round(a[1]-c[1],2),round(H(*a)+1.6,2),round(b[0]-c[0]+o,2),round(b[1]-c[1],2),round(H(*b)+1.6,2),5.2] for a,b in(sx,) for o in(-3.4,3.4)],seed=2))
pr=[]; zz=lambda q,up=.09:[[*map(float,p[:2]),H(*p[:2])+up] for p in q]; RD=lambda k:way(k)[:,:2]
def lanes(line,half,mid='twin',inner=()):
    q=dense(line,6.)
    pr.append([mid,zz(q),.11,'yellow']); [pr.append(['solid',zz(side(line,e*half)[::2]),.13]) for e in(-1,1)]; [pr.append(['dash',zz(side(line,e*o)[::2]),.12]) for o in inner for e in(-1,1)]
SR=RD("823649610"); SR=SR[(np.abs(SR)<640).all(1)]; lanes(SR,3.5); AV=A_([(252,247),(263,259),(281,279),(319,319)]); lanes(AV,5.9,inner=(3.,)); SC=RD('139045608'); SC=SC[(np.abs(SC)<640).all(1)]; lanes(SC,6.1,inner=(3.1,))
def zebra(c_,line,w=3.6,span=6.4): L=LineString(line); v=L.project(Point(c_)); a,b=A_(L.interpolate(v-1).coords[0]),A_(L.interpolate(v+1).coords[0]); u=(b-a)/np.hypot(*(b-a)); n=A_([-u[1],u[0]]); m=A_(L.interpolate(v).coords[0]); pr.append(['zebra',zz([m-n*span/2,m,m+n*span/2],.1),w])
[zebra(p,SR) for p in((192,295),(214,273),(250,236.5),(288,196))]; [zebra(p,AV,3.6,11.) for p in((252,248),(305,304))]; [zebra(p,SC,3.6,11.5) for p in((290,337),(352,311))]; pr.append(['zebra',zz([(372.5,397.),(379.,391.5),(385.,386.)],.12),3.6]); pr.append(['solid',zz(list(HT.exterior.coords),.12),.14,'yellow']); [pr.append(['solid',zz(g.coords,.12),.13,'yellow']) for k in np.arange(320,460,1.9) for g in [LineString([(330,k),(420,k-45)]).intersection(HT)] if g.geom_type=='LineString' and g.length>.8]; pr.append(['zebra',zz([[378.6, 362.3], [378.0, 357.3], [377.5, 352.4]],.12),3.4])
u_,v_,o_=A_([28.6,28.2]),A_([39.3,-39.5]),A_([255.5,240.2]); [pr.append(['ring',zz([o_+u_*a+v_*b],.14),2.1]) for a in(.27,.5,.73) for b in(.47,.58,.69,.80,.91)]; pr.append(['ring',zz([(277.5,244.5)],.16),5.2]); pr.append(['ring',zz([(277.5,244.5)],.16),3.2])
c=A_([250,300]); far_=[r for r in pr if max(abs(p[0]-c[0])+abs(p[1]-c[1]) for p in r[1])<330]
def paint(id,R): c=cen(np.concatenate([A_(r[1])[:,:2] for r in R])); W(id,'','roadpaint',c,z=0.,r=rad(np.concatenate([A_(r[1])[:,:2] for r in R]),c),args=dict(rows=[[r[0],rel(r[1],c),*r[2:]] for r in R]))
paint('paint1',[r for r in pr if r[0] in('ring','zebra')]); paint('paint2',[r for r in pr if r[0] not in('ring','zebra')])
ya=[]; [ya.append([*aq(p),12.0,*aq(q),12.0,2.2,5.4,1.,'car',-1]) for p,q in(((39,12.3),(44.4,12.4)),((46.6,12.5),(52,12.6)),((55.6,12.8),(61,12.9)))]; lot('yardcars',ya,2); RA=area('1019614779'); lot('rest',rowsof(RA,10.,-17.,[(0,1),(16,-1),(.15,1)],share=.42),9); L_=dict()
# ---------------------------------------------------------------- planting, paving
SK=lambda *k:['way/'+v for v in k]
skip=SK('1019614777','1249909659','1019614840x','97801345','787837491','1450915417','97801351','461334833','550463172','97801347','1019613615','1378475898','1378475899','1378475900','1249909674','1249909673','1249909670','1249909666','1249909667','1249909668','1279900744','1279900745','1414015144',*[ids[k] for k in('5139','5140','5141','5142','5143','7833','9682','0736')])+['relation/19003155']
off=lambda q,d:side(q,d)
walk=A_(shore.segmentize(3.).coords); walk=LineString([p for p in walk if sp(p)>s_0-60 and sp(p)<s_1+40]); inn=lambda d:A_(max(getattr(g:=walk.parallel_offset(d,'left' if LAND.contains(Point(walk.parallel_offset(d,'left').interpolate(50).coords[0])) else 'right'),'geoms',[g]),key=lambda v:v.length).coords)
pro=[p for p in inn(4.2)]; trails=[dict(line=r2(pro),w=3.6,mat='redasphalt',up=.07)]
beds=[dict(ring=r2(GI.exterior.coords),mat='lawn',up=.16,sharp=1),dict(ring=r2(area(LOT['b'])),mat='redasphalt',up=.08,sharp=1),dict(ring=r2([(277,261.5),(298.6,240.3),(294,236),(282,227),(270,231),(261,237),(267,248)]),mat='shadenet',up=.10,sharp=1),dict(ring=r2(ss([(-27,-.2),(-27,-15),(-12,-19),(14,-19),(27,-12),(27,-.2)])),mat='plazastone',up=.10,sharp=1),dict(ring=r2(Point(369.5,329).buffer(1).exterior.coords[:-1]),mat='whitewalk',up=.05),
 dict(ring=r2(si([(-5.5,-23),(-7,-31),(4,-42),(17,-41),(25,-30),(25,-10),(17,-8.5),(8.6,-22.9)])),mat='whitewalk',up=.10,sharp=1),dict(ring=r2([(-485,-368),(-482,-388),(-470,-397),(-438,-405),(-427,-393),(-426,-381),(-434,-372),(-458,-362)]),mat='blockpaver',up=.09,sharp=1),dict(ring=r2(aq([(-9.,-24.),(-9.,-32.),(-20,-32.),(-20,-26.)])),mat='paledust' if 0 else 'greygravel',up=.07)]
trails+=[dict(line=r2(LINK_[:,:2]),w=5.2,mat='asphalt',up=.06) for LINK_ in(A_(LINK),)]+[dict(line=r2([(-411,-422),(-409,-418),(-420,-408),(-417,-396),(-406,-388),(-394,-386),(-383,-378)]),w=2.4,mat='redasphalt',up=.06),dict(line=r2([(-386,-354),(-388,-345),(-389,-337)]),w=3.,mat='greypaver',up=.07),dict(line=r2([(-372,-362),(-380,-356),(-386,-353),(-396,-348),(-403,-342),(-413,-346),(-428,-341)]),w=2.2,mat='greygravel',up=.06)]
hl=lambda ring,dz,inset=0:[[*p,round(H(*p)+dz,2)] for p in r2(ring)]
dd,ee=area(LOT['d']),area(LOT['e']); w1=side([dd[7] if 0 else (391,356.5),(524,308.5)],0)[:,:2]; w0=side([(389,317.6),(501,275.6)],0)[:,:2]
def terrace(id,line,top,foot,h=1.3):
    c=cen(line); tz=float(np.mean(top)); n=len(line); W(id,'','brickbank',c,z=0.,r=rad(line,c),args=dict(line=rel(line,c),top=[round(float(v),2) for v in top],foot=[round(float(v),2) for v in foot],gems=0)); return dict(line=[[*p,round(float(t)+.1,2)] for p,t in zip(r2(line),top)],w=1.7,h=h)
hedges=[terrace('terr1',side(w1,1.2)[::4,:2] if 0 else w1[::4],[LZ['e'](*p)+.1 for p in w1[::4]],[LZ['d'](*p)-.4 for p in w1[::4]]),terrace('terr0',w0[::4],[LZ['d'](*p)+.1 for p in w0[::4]],[H(*(p+[-.34*9,-.94*9]))-1. for p in w0[::4]]),dict(line=r2([(362,335),(362,326),(368,321.6),(378,318)]),w=1.6,h=1.2)]
# rock on the shores of the two islands
def noise(n,k): w=np.convolve(rg.normal(size=n+4*k),np.hanning(2*k+3)[1:-1],'same')[2*k:2*k+n]; return w/w.std()
def strip(C,a,b,out,inn_,amp,step=3.):
    s=np.arange(a,b,step)%C.length; c=A_([C.interpolate(v).coords[0] for v in s]); t=A_([np.subtract(C.interpolate((v+4)%C.length).coords[0],C.interpolate((v-4)%C.length).coords[0]) for v in s]); t/=np.hypot(*t.T)[:,None]; n=np.c_[t[:,1],-t[:,0]]; I_=Polygon(C.coords); n=n if not I_.contains(Point(c[len(c)//2]+n[len(c)//2]*2)) else -n; m=len(s); o_=np.maximum(1.2,out+amp*(noise(m,3)*.7+noise(m,1)*.5)); i_=np.maximum(2.,inn_+amp*.4*noise(m,3)); g=Polygon(np.r_[c+n*o_[:,None],(c-n*i_[:,None])[::-1]]).buffer(0); g=max(getattr(g,'geoms',[g]),key=lambda v:v.area); return r2(g.simplify(.5).exterior.coords[:-1])
CI,CM=LineString(ISL.exterior.coords),LineString(MOG.exterior.coords); s0=CI.project(Point(-480,-325)); s1=CI.project(Point(-250,-575)); s0,s1=(s0,s1 if s1>s0 else s1+CI.length); fw=Polygon(A_([CI.interpolate(v%CI.length).coords[0] for v in np.arange(s0,s1,10)])).contains(Point(-300,-400)); 
seg=(s0,s1) if min(Point(-225,-440).distance(Point(CI.interpolate(v%CI.length).coords[0])) for v in np.arange(s0,s1,5))<15 else (s1,s0+CI.length); cuts=np.linspace(*seg,6); reef=[strip(CI,a,b+3,4.,7.5,2.5) for a,b in zip(cuts[:-1],cuts[1:])]; cm=np.linspace(0,CM.length,5); reef+=[strip(CM,a,b+3,4.5,8.,3.) for a,b in zip(cm[:-1],cm[1:])]
clear=[[*aq([x,d]),11] for x in range(-2,70,11) for d in(20,34)]+[[*aq([78,18]),13],[*aq([92,10]),12],[-270,-462,10],[-283,-470,9],[372,366,15],[374,396,13],[340,384,16],[345,405,9]]+[[x,y,10] for q in([bl([-218,0]),(0,-362),al([-106,0]),al([-60,0])],[(306,-4),(376,81),(450,170),(536,272)],[(376,81),(422,123),(493,205)],[(376,81),(400,119),(480,214)],[al([100,0]),al([168,0])]) for x,y in dense(q,9.)]+[[*aq([-12,-28]),20],[*P1,13],[-372,-343,13],[*ST,24],[*ss([0,25]),30],[*ss([-14,55]),16],[331,446,24],[342,425,18],[-305,-440,24],[*aq([30,-28]),44],[*aq([30,-75]),34],[*aq([30,6]),18],[*si([5,0]),26],[*si([5,-28]),22],[-454,-383,40],[-390,-318,20],[-300,-514,34],[-335,-520,24],[-408,-529,8],[*MU,22],[372,328,16]]+[[x,y,9] for x,y,*_ in dense(MAIN,10.)]+[[x,y,5] for x,y,*_ in dense(LINK,7.)]+[[x,y,8] for x,y in dense([e_r[:2],cut[:2]],9.)]
pl=[]
for x,y in[(-410+i*9,-395-i*3) for i in range(0)]: pass
plant=[*[[round(float(p[0]),1),round(float(p[1]),1),1,.55] for p in side(area(LOT['a'])[6:8] if 0 else [(247,247),(182,311)],2.5)[2::4,:2]],*[[x,y,1,.5] for x,y in((373,344),(379,342),(385,339),(384,332))],*[[x,y,0,.6] for x,y in((-413,-400),(-404,-396),(-396,-392),(-388,-384),(-421,-416),(-470,-352),(-448,-358),(-482,-400))]]
# the two islands hang on the rim of the map by a hair of land, so that the outline of the sea goes round them
def slit(a,b,e=.01): a,b=A_(a),A_(b); a,b=(a,b) if b[0]>a[0] else (b,a); return [dict(kind='coastline',osm='slit',line=r3([b+[0,e],a+[0,e]])),dict(kind='coastline',osm='slit',line=r3([a-[0,e],b-[0,e]]))]
r3=lambda q:[[round(float(v),3) for v in p] for p in q]
def inside(G_,a,b): L=LineString([a,b]); h=L.intersection(G_.exterior); h=min(getattr(h,'geoms',[h]),key=lambda q:Point(a).distance(q)); v=A_(b)-a; return A_([h.x,h.y])+v/np.hypot(*v)*.4
wb=inside(ISL,A_([-716.,-470.]),A_([-450.,-470.])); ea=inside(ISL,A_([10.,-400.]),A_([-262.,-450.])); eb=inside(MOG,A_([-262.,-450.]),A_([10.,-400.])); slits=slit((-716,-470),wb)+slit(ea,eb)

shr=[[r2(aq([(-24,5),(0,8.5),(28,16.5),(62,17),(74,10),(80,22),(64,30),(40,40),(10,40),(-14,32)])),2000,.17,'broadleaved',2.8],[r2([(-322,-341),(-336,-336),(-352,-331),(-372,-322),(-372,-304),(-345,-314),(-322,-330)]),700,.17,'broadleaved',2.8],[r2([(-404,-322),(-384,-306),(-400,-292),(-440,-282),(-474,-318),(-462,-345),(-430,-346)]),700,.19,'broadleaved',2.8],[r2(aq([(-34,-4),(-30,8),(-32,26),(-62,18),(-64,0)])),420,.19,'broadleaved',2.8],[r2([(-400,-396),(-388,-388),(-372,-370),(-352,-382),(-330,-420),(-345,-440),(-372,-420),(-392,-408)]),150,.16,'broadleaved',2.8]]
WD=[r2(MOG.buffer(-3).simplify(.5).exterior.coords[:-1]),[[60,470],[225,468],[300,469],[316,481],[362,480],[374,500],[436,486],[462,440],[486,412],[560,410],[648,420],[648,648],[-100,648],[-60,560]],[[-470,-400],[-500,-366],[-560,-380],[-596,-440],[-596,-520],[-540,-570],[-500,-500],[-468,-470]]]
def grove(ring,n,gap,seed):
    g=Polygon(ring); r=np.random.default_rng(seed); b=g.bounds; out=[]
    for _ in range(n*60):
        p=[r.uniform(b[0],b[2]),r.uniform(b[1],b[3])]
        if g.contains(Point(p)) and ISL.union(MOG).union(LAND).contains(Point(p)) and all(np.hypot(p[0]-q[0],p[1]-q[1])>gap for q in out): out.append([*p,r.uniform(0,360),r.uniform(6.,10.5)])
        if len(out)>=n: break
    return out
def pines(id,at): c=cen([p[:2] for p in at]); W(id,'','windpines',c,z=0.,r=rad([p[:2] for p in at],c,6),args=dict(at=[[round(p[0]-c[0],2),round(p[1]-c[1],2),round(H(*p[:2]),2),round(float(p[2])),round(float(p[3]),2)] for p in at]))
pines('pines1',grove([(-380,-336),(-404,-330),(-424,-334),(-440,-330),(-468,-330),(-472,-312),(-440,-292),(-408,-300),(-404,-326),(-384,-329)],34,4.2,1)); pines('pines2',grove([(-334,-322),(-350,-328),(-376,-312),(-368,-302),(-344,-312)],13,4.4,2)+grove(aq([(40,20),(60,20),(58,30),(36,32)]),6,4.5,5)); pines('pines3',grove([(-476,-405),(-500,-372),(-540,-390),(-545,-440),(-500,-450)],44,4.6,3)); pines('pines4',grove([(-430,-560),(-395,-548),(-392,-580),(-440,-596),(-470,-580)],22,4.6,4)); 
plant+=[[*[round(float(v),1) for v in aq(p)],0,k] for p,k in(((6,17),.95),((13,20),.85),((-3,15),.8),((22,21),.7),((-12,13),.6),((34,24),.6))]
# red bands across the lanes where the road enters the island
mr=dense(MAIN,1.); L_=np.r_[0,np.cumsum(np.hypot(*np.diff(mr[:,:2],axis=0).T))]
for v in np.arange(6.,176,7.4):
    i=int(np.searchsorted(L_,v)); i=min(max(i,1),len(mr)-2); d=mr[i+1,:2]-mr[i-1,:2]; d/=np.hypot(*d); n=A_([-d[1],d[0]]); m=mr[i,:2]
    for a,b in((-5.9,-.5),(.5,5.9)): trails.append(dict(line=r2([m+n*a,m+n*b]),w=3.2,mat='redpave',up=.075))
shr.append([r2(Polygon(area('1550837842')).buffer(0).buffer(-1.5).intersection(Polygon([(440,300),(640,300),(640,480),(440,480)])).buffer(-.1).simplify(.5).exterior.coords[:-1]),1500,.34,'broadleaved',1.6]); shr.append([[[408,392],[440,402],[470,410],[500,420],[486,436],[462,446],[440,462],[420,440]],500,.4,'broadleaved',1.6])
shr=[[q,n//2+1,s_,l,g] for q,n,s_,l,g in shr for _ in(0,1)]
s=dict(main='sacheon-cable',view=[-165.,-341.,68., -343.,-400.,37.],coast=True,more=more,lines=slits,hill=True,infill=False,towers=False,low=True,low_suburbs=True,clear=[[round(float(v),1) for v in c] for c in clear],pine=.62,trees=6000,thick=[[*[round(float(v)) for v in MOG.centroid.coords[0]],75],[400,520,170]],reefs=dict(cell=1.6,mat='searock'),scrub=shr,beds=beds,trails=trails,plant=plant,skip=skip)
open(f'sites/{SID}.json','w').write('{\n'+',\n'.join(' '+json.dumps(k)+': '+json.dumps(v,ensure_ascii=False) for k,v in s.items())+'\n}\n')
R=dict(name='사천바다케이블카',origin=dict(lat=o['lat'],lon=o['lon']),zones=[r2(Point(P1).buffer(5).simplify(.4).exterior.coords[:-1])],style='sa',soil=False,face=0,pins=PINS,hedges=hedges,reef=reef,woods=WD,works=works,halls={},skip=skip)
json.dump(R,open('regions/sacheon.json','w'),ensure_ascii=False,indent=None); print(len(works),'works',len(json.dumps(R))//1000,'KB')
np.savez(os.path.dirname(os.path.abspath(__file__))+'/drawn.npz',a=hz.drawn[0],z=hz.drawn[1])
