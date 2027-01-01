"""region and site files of the saddle: python gw.py (run in scripts/diorama)"""
import sys,os,json,numpy as np,cv2; sys.path[:0]=['.',os.path.dirname(os.path.abspath(__file__))]
import land,terr; from shapely.geometry import Polygon,Point,LineString,MultiPolygon,box as rect; from shapely.ops import unary_union,split
from scipy.sparse import lil_matrix; from scipy.sparse.linalg import lsqr
SID='tour-2723688'; SS=json.load(open(f'../../public/dioramas/tours/{SID}.json')); o=SS['origin']; r2=lambda q:[[round(float(v),2) for v in p] for p in q]; rg=np.random.default_rng(21)
WAY={p['osm']:np.array(p['line'],float).reshape(-1,2)*[1,-1] for p in SS['paths']}; hz=terr.h; ax=np.linspace(-450,450,76); T_=terr.T
Wc=np.array([-11.5,-14.3]); eu=np.array([.888,.460]); ev=np.array([.460,-.888]); loc=lambda u,v:Wc+eu*u+ev*v; Rp=loc(7,6.2); FL=-13.2
DECK=np.array([(6.6,-51.7),(27.4,-152.8),(36.,-151.2),(15.4,-50.1)]); Dc=np.array([21.4,-101.4]); dz=lambda x,y:-12.9-.0039*(np.asarray(x)-Dc[0])+.019*(np.asarray(y)-Dc[1])
TAB=np.array([(31.0,-125.2),(34.3,-141.6),(46.6,-138.6),(50.5,-132.2),(49.5,-126.5),(42.5,-121.8)]); Tc=np.array([41.,-131.5]); TZ=-15.
# ---- ground: heights at the corners of the 12 m squares that best meet the measured points
X,Y=np.meshgrid(ax,ax,indexing='ij'); Z=np.array([T_(x,y) for x,y in zip(X,Y)]); base=hz.at(X,Y)
tg=[(x,y,z,2.) for x,y,z in terr.M if not(Polygon(DECK).buffer(1).contains(Point(x,y)) or Polygon(TAB).buffer(1).contains(Point(x,y)))]
for t in np.linspace(0,1,14):
    for k in np.linspace(-.1,1.1,4): p=DECK[0]*(1-t)+DECK[1]*t; q=DECK[3]*(1-t)+DECK[2]*t; c=p+(q-p)*k; tg.append((*c,float(dz(*c))-(.62 if t>.02 else .75)-.35*max(k-.6,0)*(t>.25),2.5))
for p in Polygon(TAB).buffer(1.5).exterior.segmentize(5.).coords: tg.append((*p,TZ-1.05,3.))
for u,v,z in((-1.5,12.3,-13.15),(2,13,-13.25),(4.5,13,-13.27),(7,14,-13.3),(10,16.4,-14.0),(14,17,-14.4),(4,17,-13.1),(8,20,-13.3),(0,17,-12.9),(18,18,-15.2),(21,12,-15.7),(21,5,-15.9),(21,-1,-15.2),(15,.3,-13.9),(12,.3,-13.6),(9.5,.3,-12.6),(7,.3,-11.5),(4,.3,-11.3),(1,0,-11.1),(0,-1,-11.),(-1.5,5,-12.0),(-1,9,-12.8),(4,6,-13.6),(9,6,-14.),(14,6,-14.9)): tg.append((*loc(u,v),z,2.5))
for x,y in WAY['way/185426014'][:14]: tg.append((x,y,float(T_(x,y)),1.))
EYE=np.array([-38.2,54.2,30.2])
for q in((-39,-33,-13.6),(-33,-33,-13.7),(-27,-33,-13.4),(-21,-33,-13.1),(-15,-32,-12.8),(-9,-32,-12.9)):   # the slope above the road leaves the road in sight from the path across it
    q=np.array(q); L_=np.linalg.norm(EYE-q); [tg.append((*(q+(EYE-q)*m/L_)[:2],min(float((q+(EYE-q)*m/L_)[2])-1.5,float(T_(*(q+(EYE-q)*m/L_)[:2]))),2.)) for m in(4,8,13,19,26)]
for u,v,z in((1.5,.7,2.),(5,.7,1.9),(7.5,.7,1.7),(9,1.,.8),(12,1.,-.4),(15,1.,-.7),(17,1.,-.8)):   # the foot of the rest house is in sight from there too
    q=np.r_[loc(u,v),FL+z]; L_=np.linalg.norm(EYE-q); [tg.append((*(q+(EYE-q)*m/L_)[:2],min(float((q+(EYE-q)*m/L_)[2])-1.2,float(T_(*(q+(EYE-q)*m/L_)[:2]))),2.)) for m in(5,10,15,20,25,31)]
n=76; idx=lambda i,j:i*n+j; rows=[]; near_=lambda x,y:(np.abs(x-0)<100)&(np.abs(y+60)<130)
A=lil_matrix((len(tg)+n*n+4*n*n,n*n)); b=np.zeros(A.shape[0]); k=0
for x,y,z,w in tg:
    i,j=int((x+450)//12),int((y+450)//12); u,v=(x+450)/12-i,(y+450)/12-j; c=[(i,j,1-max(u,v)),(i+1,j+1,min(u,v)),((i+1,j,u-v) if u>=v else (i,j+1,v-u))]
    for a_,b_,q in c: A[k,idx(a_,b_)]+=w*q
    b[k]=w*z; k+=1
for i in range(n):
    for j in range(n): A[k,idx(i,j)]=.35; b[k]=.35*Z[i,j]; k+=1
sol=lsqr(A.tocsr()[:k],b[:k],atol=1e-9,btol=1e-9,iter_lim=4000,x0=Z.ravel())[0].reshape(n,n); PINS=[]
for i in range(n):
    for j in range(n):
        if abs(sol[i,j]-base[i,j])>.25: PINS.append([round(float(ax[i]),1),round(float(ax[j]),1),round(float(sol[i,j]),2)])
edge={}
for a in range(-438,439,12):
    for f in(lambda u,v:(u,v),lambda u,v:(u,-v),lambda u,v:(v,u),lambda u,v:(-v,u)):
        rim=max(float(hz.at(*f(float(np.clip(a+d,-449,449)),449.9))) for d in(-12,-6,0,6,12)); p=f(float(a),438.)
        if float(hz.at(*p))<rim-.1: edge[p]=max(edge.get(p,-9e9),round(rim+.1,2)); q=f(float(a),426.); w_=float(hz.at(*q)); w_<rim-3 and edge.setdefault(q,round(w_+(rim-3-w_)*.6,2))
print('pins',len(PINS),'rim',len(edge)); PINS+=[[*p,z] for p,z in edge.items()]; hz.settle(pins=PINS); H=lambda x,y:float(hz.at(float(x),float(y)))
bad=[(round(x,1),round(y,1),round(z,1),round(H(x,y)-z,2)) for x,y,z,w in tg if abs(H(x,y)-z)>.45]; print('off',len(bad),'of',len(tg),bad[:30])
print('deck clear',min(float(dz(x,y))-H(x,y) for t in np.linspace(0,1,40) for k in np.linspace(0,1,6) for x,y in [((DECK[0]*(1-t)+DECK[1]*t)*(1-k)+(DECK[3]*(1-t)+DECK[2]*t)*k)]),'table',min(TZ-H(x,y) for x in np.arange(31,50,2) for y in np.arange(-141,-122,2) if Polygon(TAB).contains(Point(x,y))),'house floor',[round(H(*loc(u,v))-FL,2) for u,v in((1,12),(4,12),(7,12),(2,6),(6,6),(12,6),(15,3),(3,1),(8,1))])
def ground(q,c,m=3.):
    q=np.asarray(q,float); a,Z=hz.drawn; i0,j0=(np.floor((q.min(0)-m+450)/12)).astype(int); i1,j1=(np.floor((q.max(0)+m+450)/12)+1).astype(int); i0,j0=max(i0,0),max(j0,0); return [round(float(a[i0]-c[0]),2),round(float(a[j0]-c[1]),2),12.0,np.round(Z[i0:i1+1,j0:j1+1],2).tolist()]
works=[]
def W(id,name,make,p,turn=-90,z=None,**k): works.append({a:b for a,b in dict(id=id,name=name,make=make,at=[round(float(v),2) for v in p],turn=round(float(turn),1),clear=False,z=z if z is None else round(float(z),2),**k).items() if b is not None})
def L(id,make,rows,r=None,extra=lambda c:{},**k):
    A=np.concatenate([np.asarray(q,float) for q in rows]); c=np.round((A.min(0)+A.max(0))/2); W(id,'',make,c,z=0.,r=r or float(np.ceil(np.hypot(*np.ptp(A,0))/2+3)),args=dict(rows=[r2(np.asarray(q,float)-c) for q in rows],ground=ground(A,c),**k,**extra(c)))
def smooth(q,k=2,step=2.):
    l=LineString(q); c=np.array([l.interpolate(v).coords[0] for v in np.arange(0,l.length,step)]+[l.coords[-1]]); p=np.pad(c,((k,k),(0,0)),'edge'); w=np.ones(2*k+1)/(2*k+1); return np.c_[np.convolve(p[:,0],w,'valid'),np.convolve(p[:,1],w,'valid')]
def par(q,d):
    q=np.asarray(q,float); t=np.gradient(q,axis=0); t/=np.hypot(*t.T)[:,None]; return q+np.c_[-t[:,1],t[:,0]]*d
def cutoff(q,ok): q=np.asarray(q,float); return q[[bool(ok(*p)) for p in q]]
# ---- buildings
SKIP=[b['osm'] for b in SS['buildings']]
W('gw-rest','간월재 휴게소','alpinerest',Rp,-62.6,FL,args=dict(side=round(H(*loc(16.1,3))-FL,2),back=round(H(*loc(1,.7))-FL,2)))
W('gw-restdeck','','restdeck',Rp,-62.6,FL,r=16.,args=dict(low=round(min(H(*loc(20.5,v)) for v in(-1,5,12,17))-FL-.3,2)))
sh=np.array(next(b for b in SS['buildings'] if '1101700508' in b['osm'])['ring'],float).reshape(-1,2)*[1,-1]; Sc=np.array([-91.2,-30.2]); W('gw-shelter','간월대피소','shelter',Sc,-120.6,H(-84.,-31.)-.15)
W('gw-cairn','간월재 돌탑','stonecairn',(32,-62),-166.,H(32,-62)-.05)
# ---- decks
W('gw-deck','간월재 데크','plaza',Dc,z=0.,r=54.,args=dict(ring=r2(DECK-Dc),slope=[-12.9,-.0039,.019],along=11.5,drop=.9,fences=[r2(np.array(q)-Dc) for q in([(6.6,-51.7),(10.95,-72.6)],[(11.75,-76.7),(25.5,-143.7)],[(26.4,-148.0),(27.4,-152.8)],[(36,-151.2),(33.5,-139.0)],[(32.6,-134.6),(20.85,-76.9)],[(20.1,-73.3),(16.1,-53.6)])],steps=[[*np.round(np.array([15.1,-50.15])-Dc,2).tolist(),*np.round(np.array([6.9,-51.65])-Dc,2).tolist(),4,.38,.15],[*np.round(np.array([33.35,-138.6])-Dc,2).tolist(),*np.round(np.array([32.6,-135.0])-Dc,2).tolist(),9,.32,.157]]))
W('gw-tables','','plaza',Tc,z=0.,r=16.,args=dict(ring=r2(TAB-Tc),slope=[TZ,0,0],along=14.,drop=.8,fences=[r2(np.array(q)-Tc) for q in([(31.2,-125.2),(32.3,-131.)],[(34.0,-141.5),(46.6,-138.6),(47.9,-136.6)],[(49.3,-134.4),(50.5,-132.2),(49.5,-126.5),(42.5,-121.8),(31.0,-125.2)])]))
bw=WAY['way/1101700511'][::-1]; bw=np.r_[bw[:-1],[[25.7,-145.6]]]; br=np.array([(-10.5,-91.4),(-3.8,-90.4),(5.2,-76.2),(11.3,-74.7)]); rg_=np.array([(20.6,-75.1),(28.2,-73.8),(33.2,-70.6),(38.9,-68.4),(41.,-63.6),(39.4,-55.8),(35.5,-52.4),(30.4,-52.7),(24.2,-50.9),(16.2,-52.9)])
rnd_=lambda q,s=.8:np.array(LineString(q).simplify(.05).coords) if s==0 else smooth(q,1,1.2)
L('gw-walk','decktrail',[rnd_(bw),rnd_(br)],w=1.7,tie=[[None,round(float(dz(25.7,-145.6)),2)],[None,round(float(dz(11.3,-74.7)),2)]])
L('gw-ring','decktrail',[rnd_(rg_)],w=1.8,tie=[[round(float(dz(20.6,-75.1)),2),round(float(dz(16.2,-52.9)),2)]])
tb=[(15,-56.4),(16.5,-60.9),(17.6,-64.5),(18.2,-68.5),(19,-73.2),(11.1,-61.4),(12.1,-66.3),(12.7,-68.9),(13.6,-72.9)]; c=np.array([15.,-65.]); W('gw-round','','round_tables',c,z=0.,r=12.,args=dict(at=[[round(x-c[0],2),round(y-c[1],2),round(float(dz(x,y)),2),int(rg.integers(0,90))] for x,y in tb]))
bn=[]
for i in range(4):
    for j in range(5): p=np.array([36.3,-137.6])+np.array([.972,-.235])*(-1)*0+np.array([.970,.243])*(j*2.45+.3*(i%2))+np.array([-.243,.970])*(i*3.1); Polygon(TAB).buffer(-1.1).contains(Point(p)) and bn.append(p)
W('gw-bench','','benches',Tc,z=0.,r=12.,args=dict(at=[[*np.round(p-Tc,2).tolist(),TZ,14] for p in bn]))
# ---- paths up the slopes
N=WAY['way/134198560']; iN=int(np.argmin(np.hypot(*(N-[-2,-31.6]).T))); up=N[:iN+1][::-1]; up=smooth(up,1,1.2); up=up[(up[:,1]>-31.8)&(up[:,1]<232)&(np.cumsum(np.r_[0,np.hypot(*np.diff(up,axis=0).T)])<330)]
sp_=WAY['way/1444066536']; sp_=smooth(sp_,1,1.2); sp_[0]=(31.2,-154.3)
lowN=up[up[:,1]<122]; hiN=up[up[:,1]>=118]
L('gw-up1','sleepers',[lowN[lowN[:,1]<50]],w=2.3,seed=8); L('gw-up2','sleepers',[lowN[lowN[:,1]>=48]],w=2.0,seed=9,miss=.12); L('gw-south','sleepers',[sp_],w=2.6,seed=10,tread=.9)
L('gw-east','sleepers',[smooth(WAY['way/185426006'],1,1.2)],w=1.5,seed=11,tread=.8)
L('gw-rope','ropefence',[par(lowN,1.5)[3:],par(lowN,-1.5)[2:]],h=.85,every=2.6,post='brownrail',cap=False); L('gw-srail','railfence',[par(sp_,-1.75)[4:]],h=1.0,every=2.4,rails=[.92,.5],mat='brownrail',w=.11); L('gw-srope','railfence',[par(sp_,1.75)[4:60]],h=1.0,every=2.4,rails=[.92,.5],mat='brownrail',w=.11)
# ---- roads
E_=WAY['way/185426014']; Ew=smooth(E_[:16],1,2.); west=Ew[(Ew[:,0]<-6)&(Ew[:,1]>-60)]; east=Ew[(Ew[:,0]>19)]
L('gw-railw','railfence',[par(west,-3.1)[1:]],h=.95,every=2.4,rails=[.86,.46],mat='brownrail',w=.11); L('gw-raile','railfence',[par(east,2.7)],h=1.0,every=2.4,rails=[.92,.5],mat='brownrail',w=.11); L('gw-raili','railfence',[par(east,-2.9)[2:30]],h=.95,every=2.4,rails=[.86,.46],mat='brownrail',w=.11)
S_=np.array(WAY['way/778414270']); 
JUN=[(-24,-30.6),(-12.6,-29.4),*[tuple(loc(u,v)) for u,v in((-.5,13.4),(1,11.9),(7.2,11.9),(7.3,14.8),(8.1,14.8),(8.1,16.4),(11.3,16.6),(17,18.4),(20.4,18.6))],(20.,-26.8),(23,-27.0),(23.5,-31.8),(16.6,-33.0),(14.6,-40.),(15.6,-48.4),(7.6,-49.9),(5.2,-43.),(1.2,-38.2),(-6,-36.0),(-24,-35.4)]
jc=np.array([-1.,-37.]); FLG=Polygon(JUN).buffer(-.25); wr=Polygon(np.r_[par(Ew[(Ew[:,0]<-22)&(Ew[:,0]>-52)],1.9),par(Ew[(Ew[:,0]<-22)&(Ew[:,0]>-52)],-1.9)[::-1]]).buffer(0)
W('gw-flags','','flagpaving',jc,z=0.,r=56.,args=dict(rings=[r2(np.array(FLG.exterior.coords)[:-1]-jc),r2(np.array(wr.exterior.coords)[:-1]-jc)],ground=ground(np.r_[np.array(JUN),np.array(wr.exterior.coords)],jc),size=.92,gap=.10,mat='bluestone'))
W('gw-boards','','noticeboards',(-6,-38),z=0.,r=8.,args=dict(at=[[-.7,.5,round(H(-6.7,-37.5),2),82,2.7,1.75,0],[-4.2,.3,round(H(-10.2,-37.7),2),88,1.9,1.25,1],[4.8,-2.2,round(H(-1.2,-40.2),2),70,1.15,.8,1]])); W('gw-arch','','windarch',(16.6,-45.4),-72.,H(16.6,-45.4)-.05)
# ---- rocks
def rocks(id,make,Q,mat,sink=.5,**k): Q=np.array(Q,float); c=np.round((Q[:,:2].min(0)+Q[:,:2].max(0))/2); W(id,'',make,c,z=0.,r=float(np.ceil(np.hypot(*np.ptp(Q[:,:2],axis=0))/2+Q[:,2].max()*.7+1)),args=dict(stones=[[round(x-c[0],2),round(y-c[1],2),round(min(H(x+a*w*.4,y+b*d*.4) for a,b in((0,0),(1,0),(-1,0),(0,1),(0,-1)))*.5+H(x,y)*.5-sink,2),w,d,h,t] for x,y,w,d,h,t in Q.tolist()],mat=mat,**k))
rocks('gw-crag','stoneposts',[(-71,114,13,8,14.,20),(-76,98,12.5,8,11.5,40),(-82,82,9.5,6.5,7.5,10)],'crag'); rocks('gw-crag2','stoneposts',[(-38,92,8.5,6,7,10),(-46,97,9.5,6,8.4,30)],'crag',seed=6); rocks('gw-crag3','stoneposts',[(-1,14,8,5,4.4,10),(6,12,6,4.5,3.4,-20)],'crag',seed=8); rocks('gw-cliff','stoneposts',[(52,40,12,8,9,20),(64,43,14,9,11,10),(76,46,11,8,9,-10)],'limestone',seed=9); rocks('gw-cliff2','stoneposts',[(74,10,9,8,8.5,60),(78,-3,8,7,7,40)],'limestone',seed=10); rocks('gw-top','stoneposts',[(14,226,14,8,5,0),(29,227,16,9,7,10),(43,222,11,8,5,-20)],'crag',seed=11)
rocks('gw-block','crags',[(13,82,5.5,4,3.6,20),(17,79,3,2.4,2,60),(26,39,4.2,3.2,3.2,10),(29,36,2.4,2,1.8,50),(35,43,4.6,3.6,3.8,70),(38,40,2.5,2,2.,10),(12,4,6,3.6,2.8,15),(22,7,7.5,3.6,3,5),(27,-3,7,4.5,4.2,20),(33,-6,5,4,3.6,60),(20,-3,3.4,2.4,1.8,40),(51,69,6,4,3.6,0)],'limestone',.5,seed=4)
rocks('gw-near','crags',[(-31,94,3.6,2.8,2.4,20),(-34,99,3.2,2.4,2.,70),(-28,90,1.8,1.4,1.1,10),(-38,63,2.6,1.9,1.6,30),(-43,65,3.,2.2,1.6,80),(-47,60,1.8,1.4,1.2,0),(-10,46,2.6,1.8,1.5,10),(-36,33,2.,1.4,1.1,40),(-8,84,2.8,2.2,1.8,15),(-55,40,2.4,1.7,1.4,60)],'limestone',.45,seed=7)
rocks('gw-stones','crags',[(16.4,-41.6,.9,.7,1.0,10),(17.9,-42.3,.7,.6,.8,60)],'stone',.1,seed=12)
pn=[(0,17,3.4),(-66,116,4.2),(-73,104,3.6),(-60,112,3.2),(-79,90,3.),(44,46,4.),(58,50,3.8),(37,28,3.6),(28,64,3.2)]; c=np.array([-12.,70.]); W('gw-pines','','windpines',c,z=0.,r=88.,args=dict(at=[[round(x-c[0],1),round(y-c[1],1),round(H(x,y)-.1,2),int(rg.integers(0,360)),h] for x,y,h in pn]))
c=np.array([29.,-62.]); cc=lambda a,b,k:[(32+np.cos(t)*k-c[0],-62+np.sin(t)*k-c[1]) for t in np.linspace(a,b,14)]; W('gw-rubble','','loosestones',c,z=0.,r=9.,args=dict(at=[[r2(np.array([(22.4,-70.4),(20.9,-66),(20.6,-61.5),(21.6,-57.6),(23.6,-57.4),(23.0,-61.5),(23.4,-66),(24.6,-69.6)])-c),760,.18,.62],[r2(np.array([(24.4,-68),(24.,-58.6),(29.,-58.6),(28.6,-66)])-c),240,.08,.34],[r2(cc(0,2*np.pi,3.8)),190,.16,.40]],ground=ground([(20,-72),(37,-55)],c)))
# ---- the moor: open grass of the land cover map less all that is built or trodden
cv=land.Cover(SID,o['lat'],o['lon']); K=1/3.; m=300; a_=(np.arange(m)+.5)/K-450; GX,GY=np.meshgrid(a_,a_); g=(cv.at('tree',GX,GY)<.5).astype(np.uint8); g[(GX>120)]=0; g[(GX<-405)]=0
cs,_=cv2.findContours(cv2.morphologyEx(g,cv2.MORPH_CLOSE,np.ones((3,3),np.uint8)),cv2.RETR_CCOMP,cv2.CHAIN_APPROX_NONE); A=unary_union([Polygon((c[:,0]+.5)/K-450).buffer(0) for i,c in enumerate(cs) if len(c)>12 and _[0][i][3]<0]); holes=[Polygon((c[:,0]+.5)/K-450).buffer(0) for i,c in enumerate(cs) if len(c)>12 and _[0][i][3]>=0]; A=A.difference(unary_union(holes)) if holes else A
FOREST_E=Polygon([(107,-135),(99,-145),(88,-165),(84,-199),(82,-237),(87,-283),(82,-333),(120,-400),(200,-400),(200,-100),(140,-100)]); PLANT1=Polygon([(-36,-290),(-56,-332),(-95,-336),(-124,-319),(-99,-231),(-71,-183),(-51,-183),(-36,-206)]); PLANT2=Polygon([(-80,-60),(-73,-93),(-74,-150),(-88,-190),(-111,-239),(-150,-235),(-128,-180),(-112,-110),(-104,-62)]); SCR=Polygon([(56,240),(30,200),(38,120),(48,75),(44,52),(40,20),(46,-4),(66,-20),(84,-30),(110,10),(130,120),(110,240)]); SHR=Polygon([(48,-84),(53,-100),(52,-119),(60,-126),(72,-118),(66,-92),(58,-80)])
A=A.union(Polygon([(-70,-40),(-66,-100),(-68,-150),(-60,-182),(-30,-186),(-34,-290),(20,-318),(60,-335),(60,-60),(0,-40)])).difference(unary_union([FOREST_E,PLANT1,PLANT2,SCR,SHR]))
line=lambda q,w:LineString(q).buffer(w,cap_style=2); wood=LineString(WAY['way/778414270']); s7=[p for k,p in WAY.items() if k in('way/778414270','way/1458187579','way/134198560')]
YARD=Polygon([(23.4,-69.),(22.8,-64.),(23.6,-59.),(26.,-57.2),(29.5,-57.6),(33.,-58.),(33.,-66.),(29.5,-66.8),(27.,-68.8)]).buffer(-1.3).buffer(1.6)
off=unary_union([line(Ew[Ew[:,0]>12],3.6),line(Ew[Ew[:,0]<-6],4.6),Polygon([(23.,-71.),(20.,-66),(19.4,-61.5),(20.4,-57.0),(24,-57),(24.6,-69.6)]),line(Ew,3.3),line(E_[:16],3.3),Polygon(JUN).buffer(.5),Polygon(DECK).buffer(.5),LineString([(6.6,-51.7),(15.4,-50.1)]).buffer(3.4,cap_style=2),Polygon(TAB).buffer(.5),Polygon([loc(u,v) for u,v in((.2,-1.2),(17.4,-1.6),(21,-2.2),(21,17.9),(.4,17.9))]).buffer(.3),Polygon(sh).buffer(2.2),line(bw,1.6),line(br,1.6),line(rg_,1.6),line(lowN,2.2),line(lowN[lowN[:,1]>14],2.8),line(hiN,1.5),line(sp_,2.6),line(WAY['way/185426006'],1.),YARD.buffer(.8),Point(32,-62).buffer(3.9),*[line(p,2.4) for k,p in WAY.items() if k in('way/778414270','way/1458187579')]])
trk=[k for k in WAY if any(np.hypot(*(p-np.array([-68.8,-34.4])))<3 for p in WAY[k])]; print('tracks at the fork',trk); off=unary_union([off,*[line(WAY[k],2.6) for k in trk if 'way/185426014'!=k]])
MO=A.difference(off).buffer(-.3).buffer(.3); parts=[p for p in getattr(MO,'geoms',[MO]) if p.area>25]
def tiles(P,e=90.):
    """pieces without holes"""
    out=[]
    for p in P:
        if not p.interiors: out.append(p); continue
        x0,y0,x1,y1=p.bounds
        if max(x1-x0,y1-y0)<7: out.append(Polygon(p.exterior)); continue
        c=(x0+x1)/2 if x1-x0>y1-y0 else (y0+y1)/2; a,b=(rect(x0-1,y0-1,c,y1+1),rect(c,y0-1,x1+1,y1+1)) if x1-x0>y1-y0 else (rect(x0-1,y0-1,x1+1,c),rect(x0-1,c,x1+1,y1+1)); q=[w for h_ in(a,b) for w in getattr(p.intersection(h_),'geoms',[p.intersection(h_)]) if w.geom_type=='Polygon' and w.area>1.5]; out+=tiles(q)
    return out
G=[p.simplify(.2) for p in tiles(parts)]; G=[p for p in G if p.geom_type=='Polygon' and p.area>8]; print('moor',round(sum(p.area for p in G)),'m2 in',len(G),'pieces')
flat_=lambda M:[p for p in getattr(M,'geoms',[M]) if p.geom_type=='Polygon' and p.area>4]
GB=[p.simplify(.35).buffer(.3,join_style=2) for p in tiles(flat_(A.difference(unary_union([line(Ew,1.8),Polygon(JUN).buffer(-.4),YARD.buffer(.4),line(lowN,1.05),line(hiN,.5),line(sp_,1.1),line(WAY['way/185426006'],.6)]))))]
NEAR=unary_union([LineString(DECK[[0,1]]).buffer(75),LineString(up[up[:,1]<130]).buffer(58),LineString(sp_).buffer(38),LineString(bw).buffer(34),Point(Rp).buffer(70)])
nr=[q for p in G for q in flat_(p.intersection(NEAR))]; fr=[q for p in G for q in flat_(p.difference(NEAR))]; nr=[q for q in tiles(nr)]; fr=[q for q in tiles(fr)]; print('near',round(sum(p.area for p in nr)),'far',round(sum(p.area for p in fr)))
BR=rect(-449,-449,449,449).difference(unary_union([A,off])).difference(unary_union([PLANT1,PLANT2]).buffer(-2)); SEE=rect(-190,-449,270,60).union(rect(-320,40,140,330)); brn=tiles(flat_(BR.intersection(SEE))); brb=tiles(flat_(BR)); print('brake',round(sum(p.area for p in brn)),round(sum(p.area for p in brb)))
BB=[p.simplify(.6).buffer(.5,join_style=2) for p in tiles(flat_(rect(-449,-449,449,449).difference(unary_union([A.buffer(-.3),line(Ew,2.),Polygon(JUN)]))),150.)]
ring=lambda P:[[[round(float(v),1) for v in p] for p in q.simplify(.4).exterior.coords[:-1]] for q in P]
R=dict(name='간월재',origin=dict(lat=o['lat'],lon=o['lon']),skip=SKIP,zones=[r2(Point(-1,-43).buffer(3).simplify(.3).exterior.coords[:-1])],style='sa',soil=False,face=0,pins=PINS,yard=[[[-450,-450],[450,-450],[450,450],[-450,450]]],hedges=[],works=works,halls={})
json.dump(R,open('regions/ganwoljae.json','w'),ensure_ascii=False,indent=None); print(len(PINS),'pins',len(works),'works',len(json.dumps(R))//1000,'KB')
circ=lambda c,r,n=40:r2([(c[0]+np.cos(t)*r,c[1]+np.sin(t)*r) for t in np.arange(n)/n*2*np.pi]); P_=lambda q:r2(q.exterior.coords[:-1])
road=Polygon(np.r_[par(Ew,2.1),par(Ew,-2.1)[::-1]]).buffer(0); road=max(getattr(road,'geoms',[road]),key=lambda v:v.area)
WALK=unary_union([LineString(DECK[[0,1]]).buffer(24),LineString(up[up[:,1]<130]).buffer(12),LineString(sp_).buffer(12),LineString(bw).buffer(12),Point(Rp).buffer(28),*[LineString(q).buffer(6.) for q in(Ew,lowN,hiN,WAY['way/185426006'])]]).simplify(1.)   # the ground is seen between the tufts only from close by; elsewhere the grass hides it, and a coarser sheet does
OPEN=unary_union([line(Ew,1.8),Polygon(JUN).buffer(-.4),YARD.buffer(.4),line(lowN,1.05),line(hiN,.5),line(sp_,1.1),line(WAY['way/185426006'],.6)])
HID=A.buffer(3.).difference(OPEN).difference(WALK.buffer(-4.)); lap=lambda p:max(flat_(p.buffer(5.,join_style=2).intersection(HID)),key=lambda q:q.area)   # a coarse sheet sinks into the ground at its edge, so each reaches under the next one
hid=[Polygon(q.exterior) if not any(Polygon(r_).area>30 for r_ in q.interiors) else p for p in tiles(flat_(HID)) for q in [lap(p)]]; print('hidden ground',len(hid),round(sum(p.area for p in hid)),'of',round(HID.area),'left out',round(HID.difference(unary_union([p.buffer(-4.) for p in hid])).intersection(A.buffer(-1.)).difference(WALK).area))
if os.environ.get('EYES'): print('bare',[(round(q.centroid.x),round(q.centroid.y),round(q.area)) for q in flat_(HID.difference(unary_union([p.buffer(-4.) for p in hid])).intersection(A.buffer(-1.)).difference(WALK))])
beds=[dict(ring=ring([p])[0],mat='moorbed',up=.06,sharp=1) for p in tiles([q for g in GB for q in flat_(g.intersection(WALK))]) if p.area>1.5]+[dict(ring=ring([p])[0],mat='moorbed',up=.16,cell=4.) for p in hid]+[dict(ring=ring([p])[0],mat='brakebed',up=.45,cell=12. if p.intersects(SEE) else 20.) for p in BB if p.area>6]+[dict(ring=r2(Polygon(JUN).exterior.coords[:-1]),mat='greygravel',up=.07,sharp=1),dict(ring=r2(YARD.buffer(.9).simplify(.1).exterior.coords[:-1]),mat='soil',up=.07,sharp=1)]
trails=[*[dict(line=r2(q),w=4.2,mat='greygravel',up=.12) for q in(Ew[Ew[:,0]<-23],Ew[Ew[:,0]>19.5]) if len(q)>2],dict(line=r2(lowN),w=2.9,mat='greygravel',up=.04),dict(line=r2(hiN),w=1.7,mat='greygravel',up=.05),dict(line=r2(sp_),w=3.1,mat='greygravel',up=.04),dict(line=r2(smooth(WAY['way/185426006'],1,1.5)),w=1.9,mat='greygravel',up=.05)]+[dict(line=r2(smooth(WAY[k],1,3.)),w=3.6,mat='greygravel',up=.12) for k in trk if k!='way/185426014']
def sizes(q,n,k,leaf,slope):
    """a stand of one kind, split into saplings, middling trees and a few old ones; where there are few, only the middling vary"""
    if n<12: return [[q,n,k,leaf,slope]]
    a,b=int(n*.46),int(n*.16); return [[q,a,round(k*.58,3),leaf,slope],[q,n-a-b,k,leaf,slope],[q,b,round(k*1.52,3),leaf,slope]]
stones=[[r2([(-150,60),(-60,60),(20,60),(30,190),(-150,200)]),60,.5,2.2,'limestone',.1],[r2([(8,-8),(36,-14),(44,30),(8,30)]),36,.4,1.8,'limestone',.1]]
s=dict(main='gw-rest',view=[-44.,66.,29., 3.,-48.,-9.],hill=True,infill=False,towers=False,low=True,low_suburbs=True,round=False,clear=[[-250,150,120],[-270,270,130],[-40,235,125],[-150,150,95],[-170,250,110],[6,-60,95],[40,-20,78],[30,-160,75],[45,90,75],[20,190,60],[60,-230,55],[20,-270,60],[-70,-255,60],[-92,-130,48],[-40,-100,60]],pine=1.,trees=0,ridges='farwood',moor=dict(eye=[-44.,66.],near=[ring(nr),3.15],far=[ring(fr),9.2],brake=[ring(brn),34.]),scrub=[e for z in [*[[P_(p.simplify(2.)),int(p.area/1300),.5,'needleleaved',2.6] for p in brb if p.area>2600],[P_(SCR),150,.34,'needleleaved',2.6],[P_(SCR),160,.26,'broadleaved',2.6],*[[[x,y,r_],n_,.27,'needleleaved',2.8] for x,y,r_,n_ in((-74,98,15,16),(-42,94,10,9),(2,14,8,8),(30,37,9,9),(29,-3,8,8),(15,82,6,4),(22,5,6,4),(29,225,26,18),(50,69,6,5))],[r2([(-220,120),(-100,130),(-60,190),(0,262),(-20,330),(-220,330)]),170,.19,'needleleaved',2.8],[P_(FOREST_E),160,.52,'needleleaved',2.4],[r2([(160,-330),(176,-316),(140,-228),(122,-236)]),70,.7,'needleleaved',2.4],[P_(PLANT1),430,.62,'needleleaved',2.4],[P_(PLANT2),420,.60,'needleleaved',2.4],[r2([(-150,60),(-60,60),(20,60),(30,190),(-150,200)]),30,.20,'needleleaved',2.4]] for e in sizes(*z)],pinetone=[.70,.56,.64],plant=[[-64,-123,'broadleaved',.42]],beds=beds,trails=trails,stones=stones)
open(f'sites/{SID}.json','w').write('{\n'+',\n'.join(' '+json.dumps(k)+': '+json.dumps(v,ensure_ascii=False) for k,v in s.items())+'\n}\n'); print('site',os.path.getsize(f'sites/{SID}.json')//1000,'KB')
if os.environ.get('EYES'):
    for nm,q,i in(('walk',up,18),('climb',up,70),('south',sp_,25),('board',bw,int(len(bw)*.5))):
        q=np.asarray(q,float); i=min(i,len(q)-9); a,b=q[i],q[min(i+8,len(q)-1)]; print('EYE',f"{nm}=!{a[0]:.1f},{a[1]:.1f},{H(*a)+2.0:.2f},{b[0]:.1f},{b[1]:.1f},{H(*b)+1.0:.2f}:2:15:62")
