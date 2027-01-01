"""Kkotji beach at low tide: two rocks that stand on a reef of bent beds, the shell path that runs out to them over the flats, the arched footbridge over the creek and the mole.
Outlines, the run of the beds and the line of the path were read by eye from a satellite picture taken at low tide; the heights of the two rocks and their faces come from two aerial photographs and one from the beach, solved together. Heights of the flats between them are estimates.
Makers follow landmarks.py: x east, y north, z up, metres, returning (far, near, parts). Everything of the shore is written round the middle of the place, z=0 is the sea at low tide."""
import numpy as np, hanok as H
from functools import lru_cache
from shapely.geometry import Polygon,LineString,Point,MultiPoint,box as rect
from shapely.ops import unary_union
from shapely import contains_xy,distance,points
from scipy.ndimage import gaussian_filter,map_coordinates
from scipy.spatial import Delaunay,cKDTree
from kit import *
from parts import I
from sights import rod,pt
from coast import block
from garden import tube
from seafront import quad
A_=lambda q:np.asarray(q,float)
near_=lambda q:np.c_[-450+.604*A_(q)[...,0],450-.6*A_(q)[...,1]]             # picture of the whole bay, pixel to metre
reef_=lambda q:np.c_[-360+.30667*A_(q)[...,0],200-.30457*A_(q)[...,1]]       # picture of the reef
unit_=lambda v:v/np.linalg.norm(v)
# ------------------------------------------------------------------ what was read from the pictures
REEF=reef_([(540,345),(600,372),(660,376),(740,388),(830,383),(920,400),(1000,418),(1100,436),(1230,448),(1380,402),(1470,366),(1484,384),(1390,440),(1250,500),(1150,540),(1075,570),(1062,640),(1035,690),(1000,725),(950,755),(880,785),(800,812),(775,850),(700,850),(680,875),(610,890),(540,895),(470,925),(400,900),(330,880),(260,800),(200,680),(90,620),(40,500),(20,380),(60,300),(160,230),(250,225),(330,240),(420,270),(500,310)])
PATH=np.r_[reef_([(556,460),(600,462),(660,465),(700,470),(785,481),(860,496),(905,513),(935,526),(960,527),(985,522),(1003,513),(1022,501),(1060,497),(1110,491)]),near_([(700,665),(745,659),(785,655),(810,642),(850,625),(885,606),(908,594),(935,584),(950,580)])]
# crests of beds, each from its seaward end to its landward end
BEDS=[reef_(q) for q in([(560,672),(580,643),(600,635),(640,618),(680,605),(710,598)],[(690,690),(695,640),(702,620),(720,600),(745,585),(775,565),(800,552)],[(716,690),(728,650),(735,615),(760,592),(800,572)],[(660,830),(700,805),(735,775),(770,735),(805,682)],[(555,835),(590,815),(620,790),(650,760),(680,715)],[(520,845),(560,815),(600,770),(620,730),(640,695)],[(440,835),(500,800),(540,755),(575,720)],[(330,790),(370,775),(400,745),(430,700),(450,670),(500,620),(560,582),(620,552)],[(360,835),(440,800),(500,742),(545,690),(575,655)],[(390,750),(420,695),(450,655),(500,606),(540,580),(600,555),(660,535)],[(380,628),(440,592),(500,562),(560,546),(620,526),(700,515)],[(220,612),(310,596),(350,576),(430,551),(500,530),(560,503)],[(140,592),(180,572),(240,550),(300,522)],[(70,545),(90,520),(130,505),(200,478),(260,450)],[(70,465),(120,432),(190,408),(260,362),(290,336)],[(40,400),(80,372),(130,350),(200,330)],[(240,352),(300,322),(360,311),(440,311),(500,322),(560,348)],[(200,270),(260,262),(330,272),(400,285)],[(760,812),(830,780),(930,742),(1000,718)],[(820,772),(870,746),(940,724),(1000,698)],[(840,692),(900,688),(960,672),(1030,640)],[(600,482),(680,492),(760,502),(840,512)],[(580,402),(650,392),(720,396),(800,402),(900,420)],[(640,440),(720,438),(800,440),(900,455)])]
high=lambda to,v:np.c_[to([p[:2] for p in v]),[p[2] for p in v]]
TOPS=np.r_[high(reef_,[(565,462,3.5),(700,470,3.4),(785,480,3.3),(860,495,3.2),(905,512,3.1),(955,527,2.9),(1003,513,2.8),(1100,492,2.7),(580,400,2.1),(650,385,1.9),(720,392,1.9),(820,390,1.9),(920,405,1.9),(1000,440,2.0),(1080,455,2.0),(440,320,1.9),(360,300,1.7),(280,290,1.2),(200,280,.5),(250,232,.1),(100,300,-.5),(60,240,-1.4),(300,340,2.4),(400,352,3.0),(250,420,2.6),(150,430,1.8),(90,440,.9),(50,470,.0),(10,480,-1.2),(20,380,-.6),(250,500,2.6),(150,545,1.2),(110,570,.3),(60,600,-1.4),(200,605,.8),(235,660,.1),(180,680,-1.6),(300,600,2.2),(340,515,3.1),(280,475,3.0),(450,600,2.4),(400,700,1.5),(330,700,.5),(290,760,.0),(230,780,-1.8),(330,815,.2),(290,850,-1.8),(450,760,1.6),(500,700,2.1),(600,650,2.5),(700,600,2.8),(760,560,3.0),(560,780,1.5),(650,740,2.0),(740,700,2.5),(620,830,1.0),(500,840,.7),(420,862,.25),(370,900,-1.2),(470,890,.0),(470,940,-1.6),(600,868,.3),(600,920,-1.2),(700,842,.9),(690,880,.25),(700,930,-1.0),(780,830,1.0),(850,780,1.4),(950,750,1.5),(1030,690,1.6),(900,690,2.3),(950,600,2.6),(870,560,3.0),(820,640,2.9),(1060,560,2.2),(1050,640,1.8)]),
  high(near_,[(700,662,2.7),(745,658,2.8),(800,648,2.9),(860,622,3.2),(905,596,3.6),(940,582,4.4),(700,540,1.3),(600,470,1.0),(850,500,1.6),(950,470,2.8),(930,550,3.0),(870,560,2.0),(770,600,1.6),(600,400,.55),(400,400,.35),(330,480,.0),(300,440,-.2),(250,420,-.6),(200,400,-2.),(160,480,-2.5),(240,500,-.9),(330,520,.5),(420,520,.8),(500,540,1.1),(800,392,.8),(700,400,.7),(900,362,1.1),(1000,325,1.3),(1130,298,1.6),(1200,285,1.8),(1235,255,1.9),(1290,180,2.1),(1350,110,2.2),(1420,60,2.3),(1480,40,2.6),(1400,20,2.4),(600,300,1.6),(450,300,1.1),(300,330,.6),(700,200,1.7),(600,130,1.3),(560,60,.8),(520,110,.9),(620,190,1.0),(900,250,2.1),(1000,250,3.0),(1060,262,4.4),(1130,285,4.2),(860,230,3.0),(800,260,2.4),(740,200,2.6),(690,110,2.6),(640,40,2.6),(1050,400,3.6),(1120,345,3.4),(1200,345,4.4),(1130,390,5.6),(1060,450,5.6),(1000,400,2.4),(1000,480,4.6),(970,540,4.5),
   (680,760,1.1),(760,740,1.3),(850,760,1.7),(920,740,2.7),(950,700,4.2),(945,640,4.3),(960,790,4.0),(990,800,5.2),(690,880,.5),(640,900,.2),(600,905,-.3),(540,920,-1.5),(800,900,1.1),(900,900,1.9),(960,900,3.3),(1000,900,5.0),(1040,905,6.0),(620,1000,-1.2),(680,1000,.2),(720,1000,.6),(800,1000,1.),(900,1000,1.8),(980,1000,3.3),(1020,1000,5.0),(1070,1000,6.3),(640,1100,-2.),(700,1120,-.1),(760,1120,.6),(850,1120,1.3),(950,1120,2.2),(1020,1120,3.8),(1060,1120,5.3),(1110,1120,6.5),(680,1230,-2.),(740,1240,-.1),(800,1240,.6),(900,1240,1.5),(1000,1240,2.5),(1060,1240,4.0),(1100,1240,5.5),(1145,1240,6.6),(730,1350,-2.),(780,1350,-.1),(840,1350,.6),(950,1350,1.5),(1050,1350,2.8),(1090,1350,4.2),(1140,1350,5.7),(1185,1350,6.8),(770,1480,-2.),(820,1480,-.1),(880,1480,.6),(1000,1480,1.6),(1080,1480,2.8),(1120,1480,4.2),(1170,1480,5.7),(1215,1480,6.9),(1060,820,6.2),(1100,990,7.3),(1145,1120,7.3),(1180,1240,7.3),(1215,1350,7.3),(1245,1480,7.3)])]
# edge of the drawn flats on the land side, from the root of the mole round the creek to the dunes, and the open sea that closes it
LAND=near_([(628,-6),(662,42),(702,100),(730,158),(764,192),(812,240),(900,172),(980,207),(1060,247),(1130,272),(1180,268),(1204,256),(1232,212),(1292,132),(1312,62),(1306,-6),(1496,-6),(1496,132),(1450,122),(1368,142),(1342,202),(1302,272),(1258,328),(1202,367),(1132,417),(1062,472),(1012,512),(986,538),(972,562),(974,582),(960,600),(947,612),(950,626),(958,636),(952,652),(945,664),(947,678),(962,690),(977,702),(988,724),(1000,758),(1014,784),(1042,806),(1078,880),(1108,960),(1138,1050),(1166,1140),(1190,1240),(1216,1340),(1246,1496)])
OPEN=near_([(740,1496),(690,1330),(620,1120),(560,980),(470,960),(330,930),(200,800),(90,690),(60,560),(150,470),(190,380),(262,330),(330,240),(470,110),(600,-6)])
RING=Polygon(np.r_[LAND,OPEN]).buffer(0)
BOXES=[(-352.,-240.),(-240.,-150.),(-150.,-22.)]; LOW,HIGH=-90.,136.   # pieces of the reef that carry fine detail
NORTH=near_([(570,455),(640,440),(700,430),(790,408),(850,404),(800,432),(740,466),(690,497),(640,497),(600,482)]); WEED=near_([(290,335),(420,235),(520,200),(680,190),(760,240),(900,262),(905,330),(800,372),(600,385),(420,390),(320,392)])   # stones and weed on the flats towards the harbour
RIDGED=reef_([(250,640),(330,590),(420,560),(520,520),(620,500),(700,500),(760,520),(800,560),(800,600),(850,640),(940,640),(1030,640),(1045,660),(1010,715),(900,765),(800,805),(700,842),(600,870),(480,900),(330,830),(300,720)]); WORN=reef_([(70,420),(160,390),(290,340),(330,420),(330,520),(300,560),(170,600),(90,560)]); KNOLL=reef_([(700,400),(830,386),(925,402),(930,440),(860,452),(760,446)])
CREEK=near_([(1393,40),(1313,133),(1267,200),(1227,280),(1140,303),(1047,307),(987,333),(893,363),(727,383),(560,407),(400,402),(332,455),(262,452),(215,440)]); CREEKZ=A_([1.9,1.75,1.65,1.55,1.4,1.3,1.2,1.05,.75,.5,.25,.1,.05,.0])   # the stream that runs out of the harbour, and the height of its water
def noise(seed,n=128): r=np.random.default_rng(seed); w=gaussian_filter(r.normal(size=(n,n)),1.3,mode='wrap'); return w/w.std()
_W=[noise(k) for k in range(6)]
def wave(x,y,k,i=0): return map_coordinates(_W[i],[(A_(x)/k+17*i)%128,(A_(y)/k+31*i)%128],order=1,mode='grid-wrap')
def creek(step=6.):
    """middle line of the stream, the height of its water and half its width"""
    from scipy.ndimage import gaussian_filter1d as soft
    s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(CREEK,axis=0),axis=1))]; u=np.linspace(0,s[-1],int(s[-1]/step)); return soft(np.c_[np.interp(u,s,CREEK[:,0]),np.interp(u,s,CREEK[:,1])],3.,axis=0,mode='nearest'),np.interp(u,s,CREEKZ),5.5+2.2*wave(u,0*u,40.,2)
def dig(Z,q):
    """the bed the stream has cut into the sand, a little deeper than its water"""
    c,h,w=creek(); d,i=cKDTree(c).query(q); k=np.clip(1-(d/(w[i]*1.9))**2,0,1).reshape(Z.shape); Z=Z+(.22*wave(q[:,0],q[:,1],9.,2)*np.exp(-(d/22.)**2)).reshape(Z.shape); return Z*(1-k)+np.minimum(Z,(h[i]-.45).reshape(Z.shape))*k
@lru_cache(1)
def field():
    """grids of 3 m: height of the flats without beds, distance across the beds, share of ridged rock, distance inside the reef"""
    from scipy.interpolate import RBFInterpolator; from scipy.sparse import coo_matrix; from scipy.sparse.linalg import lsqr
    ax,ay=np.arange(-456,457,3.),np.arange(-456,457,3.); X,Y=np.meshgrid(ax,ay,indexing='ij'); q=np.c_[X.ravel(),Y.ravel()]; Z=RBFInterpolator(TOPS[:,:2],TOPS[:,2],kernel='thin_plate_spline',smoothing=.6,neighbors=28)(q).reshape(X.shape); Z=gaussian_filter(Z,.8); Z=dig(Z,q)
    m,D=[],[]
    for l in BEDS:
        s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(l,axis=0),axis=1))]; u=np.arange(0,s[-1],4.); p=np.c_[np.interp(u,s,l[:,0]),np.interp(u,s,l[:,1])]; d=np.gradient(p,axis=0); d/=np.linalg.norm(d,axis=1)[:,None]; m.append(p); D.append(d)
    m,D=np.concatenate(m),np.concatenate(D); k=cKDTree(m); gx,gy=np.arange(-372,61,6.),np.arange(-114,163,6.); G=np.stack(np.meshgrid(gx,gy,indexing='ij'),2); d,i=k.query(G.reshape(-1,2),k=9); w=1/(d+5.)**2.4; e=(D[i]*w[...,None]).sum(1); e/=np.linalg.norm(e,axis=1)[:,None]; n=np.c_[e[:,1],-e[:,0]].reshape(*G.shape)
    a,b=len(gx),len(gy); id_=np.arange(a*b).reshape(a,b); r,c,v,y=[],[],[],[]; t=0
    for p,o,j in((id_[:-1],id_[1:],0),(id_[:,:-1],id_[:,1:],1)):
        g=(n[:-1,:,0]+n[1:,:,0])/2 if j==0 else (n[:,:-1,1]+n[:,1:,1])/2; c0=p.size; rr=np.arange(t,t+c0); r+=[rr,rr]; c+=[p.ravel(),o.ravel()]; v+=[np.full(c0,-1/6.),np.full(c0,1/6.)]; y.append(g.ravel()); t+=c0
    r+=[np.array([t])]; c+=[np.array([0])]; v+=[np.array([1.])]; y.append(np.array([0.])); s=lsqr(coo_matrix((np.concatenate(v),(np.concatenate(r),np.concatenate(c))),shape=(t+1,a*b)).tocsr(),np.concatenate(y),iter_lim=4000)[0].reshape(a,b); s-=s.mean()
    P=points(q); ins=lambda g,f:np.where(contains_xy(Polygon(g).buffer(0),q[:,0],q[:,1]),1,-1)*distance(Polygon(g).exterior,P); sh=lambda d_,w_:np.clip(.5+d_/w_,0,1)
    R=np.maximum(ins(REEF,0),ins(NORTH,0)).reshape(X.shape); G_=gaussian_filter(sh(ins(WEED,0),30.).reshape(X.shape),1.); K=np.maximum.reduce([sh(ins(RIDGED,0),16.),.92*sh(ins(WORN,0),14.),.7*sh(ins(KNOLL,0),8.),.34*sh(ins(REEF,0)-3.,8.)]).reshape(X.shape)
    return dict(ax=ax,Z=Z,R=R,G=G_,K=gaussian_filter(K,.7),gx=gx,gy=gy,s=s)
def at_(G,x,y,x0=-456.,y0=-456.,d=3.): return map_coordinates(G,[(A_(x)-x0)/d,(A_(y)-y0)/d],order=1,mode='nearest')
def across(x,y): f=field(); return map_coordinates(f['s'],[(A_(x)+372)/6,(A_(y)+114)/6],order=1,mode='nearest')
@lru_cache(1)
def beds():
    """profile across the beds: place, height from 0 to 1. Each bed climbs slowly and breaks off on its seaward side"""
    r=np.random.default_rng(8); s=-170.; P=[]
    while s<170.: near=44.<s<98.; w=r.uniform(1.7,3.4) if r.random()<(.85 if near else .58) else r.uniform(3.4,6.4); h=r.uniform(.45,1.) if r.random()<(.88 if near else .74) else r.uniform(.05,.3); P+=[(s,0.),(s+w*r.uniform(.10,.22),h),(s+w*r.uniform(.40,.62),h*r.uniform(.55,.95))]; s+=w
    return A_(P)
@lru_cache(1)
def masses():
    """beds so hard that a whole band of bare, broken rock is left of them: first and last metre across the beds"""
    b=beds()[::3,0]; r=np.random.default_rng(4); w=np.diff(b); i=np.flatnonzero((w>3.4)&(r.random(len(w))<.62)); return np.c_[b[i]+.10*w[i],b[i]+.92*w[i]]
def massive(x,y,s):
    """how much of a place belongs to such a band, from 0 to 1. A band ends and starts again along its run"""
    m=masses(); return np.clip(np.minimum(s[:,None]-m[None,:,0],m[None,:,1]-s[:,None]).max(1)/.5+.5,0,1)*np.clip(.5+1.5*(wave(x+1.7*s,y-2.3*s,12.,1)+.15)+.5*wave(x,y,3.5,2),0,1)
def shape(x,y):
    """height, way across the beds, and what lies there: -1 the bed of the stream, 0 sand, 1 stones, 2 bare rock, 8 broken shells"""
    f=field(); x,y=np.ravel(x),np.ravel(y); z=at_(f['Z'],x,y); R=at_(f['R'],x,y); K=at_(f['K'],x,y); s=across(x,y)+.9*wave(x,y,9.,0)+.35*wave(x,y,3.,1); b=beds(); h=np.interp(s,b[:,0],b[:,1]); l=np.clip(.62+.42*wave(x,y,11.,2)+.22*wave(x,y,4.,3),0.,1.25)   # a bed is broken along its run
    low=np.clip((z+.9)/1.7,.35,1.); ms=massive(x,y,s)*np.clip(K*1.9-.55,0,1); rug=np.clip(1.+.34*wave(x,y,2.6,5)+.2*wave(x,y,1.3,1),.3,1.8); up=K*h*l*low*rug+.42*ms*low*rug; z=z+1.55*up-.34*K*low+np.clip(R/8,0,1)*(.12*wave(x,y,5.,4)+.05*wave(x,y,2.2,5))
    k=np.clip(.5+(R+2.2*wave(x,y,8.,1)+1.2*wave(x,y,3.,2))/7.,0,1)+np.clip(np.maximum(K*(.74+1.25*h*l)-.38+.30*wave(x,y,7.,3),1.3*ms),0,1)*np.clip(R/4,0,1); k=np.maximum(k,at_(f['G'],x,y)*np.clip(.34+.42*wave(x,y,13.,5)+.22*wave(x,y,4.,0),0,1))
    d=distance(LineString(PATH),points(np.c_[x,y])); w=np.interp(x,[-195,-140,-60,40],[1.2,1.3,1.6,1.8])+.5*wave(x,y,7.,4)+.35*wave(x,y,2.6,1); on=np.clip((w+.8-d)/1.5,0,1)*np.clip(1.15+.25*wave(x,y,5.,2),0,1); k=k*(1-on)+8.*on; z=np.where(d<w+1,z-.5*up*on+.06*on,z)
    b,_,w=creek(); d,i=cKDTree(b).query(np.c_[x,y]); wet=np.clip(1.25-d/(w[i]*1.45)+.28*wave(x,y,7.,3)+.16*wave(x,y,2.8,5),0,1); k=np.where(k<.5,k*(1-wet)-wet,k)
    return z,s,k
def scatter(P,cell,seed,snap=False):
    """points spread evenly over an area, pulled on to the edges of the beds where they lie close"""
    r=np.random.default_rng(seed); x0,y0,x1,y1=P.bounds; X,Y=(v.ravel() for v in np.meshgrid(np.arange(x0,x1,cell),np.arange(y0,y1,cell*.87))); j=np.floor((Y-y0)/(cell*.87)+.5)%2; X=X+j*cell/2+r.uniform(-.2,.2,len(X))*cell; Y=Y+r.uniform(-.2,.2,len(Y))*cell; q=np.c_[X,Y]; q=q[contains_xy(P,X,Y)]
    if snap:
        b=beds()[:,0]; s=shape(*q.T)[1]; e=.3; g=np.c_[across(q[:,0]+e,q[:,1])-across(q[:,0]-e,q[:,1]),across(q[:,0],q[:,1]+e)-across(q[:,0],q[:,1]-e)]/(2*e); i=np.clip(np.searchsorted(b,s),1,len(b)-1); d=np.where(np.abs(b[i]-s)<np.abs(b[i-1]-s),b[i],b[i-1])-s; m=(np.abs(d)<.5*cell)&(at_(field()['K'],*q.T)>.2); q[m]+=(g*(d/np.maximum((g**2).sum(1),.3))[:,None])[m]; q=q[contains_xy(P,q[:,0],q[:,1])]
    return q
def sheet(g,P,pts,rim,skirt=.7):
    """ground over scattered points and the given points of its rim; a skirt hides the seam to the next piece"""
    Q=np.r_[pts,rim]; T_=Delaunay(Q).simplices; c=Q[T_].mean(1); a=Q[T_[:,1]]-Q[T_[:,0]]; b=Q[T_[:,2]]-Q[T_[:,0]]; cr=a[:,0]*b[:,1]-a[:,1]*b[:,0]; T_=T_[contains_xy(P,c[:,0],c[:,1])&(np.abs(cr)>.02)]; cr=cr[contains_xy(P,c[:,0],c[:,1])&(np.abs(cr)>.02)]; T_=np.where((cr<0)[:,None],T_[:,::-1],T_)
    z,s,k=shape(*Q.T); V=np.c_[Q,z]; uv=np.c_[s/2,k]; g.add(V,T_.tolist(),uv[T_],I['reefbed'],0.,True)
    if skirt: n=len(rim); W=np.r_[V[-n:],V[-n:]-[0,0,skirt]]; U=np.r_[uv[-n:],uv[-n:]]; F=[[i,(i+1)%n,n+(i+1)%n,n+i] for i in range(n)]; F=F if Polygon(rim).exterior.is_ccw else [f[::-1] for f in F]; F=[f[::-1] for f in F]; g.add(W,F,[U[f] for f in F],I['reefbed'],0.,True)
def rim_of(P,step):
    """points along the edge of a piece, the same ones whichever side asks"""
    out=[]; c=np.array(P.exterior.coords)
    for a,b in zip(c[:-1],c[1:]): n=max(1,int(round(np.linalg.norm(b-a)/step))); out+=[a+(b-a)*i/n for i in range(n)]
    return np.array(out)
@lru_cache(1)
def cells():
    """the pieces: three over the reef and the plain flats round them. Corners where two pieces meet belong to both"""
    B=[rect(a,LOW,b,HIGH).intersection(RING) for a,b in BOXES]; rest=RING.difference(unary_union(B)); B=[max(getattr(b,'geoms',[b]),key=lambda q:q.area) for b in B]; return B,[q for q in getattr(rest,'geoms',[rest]) if q.area>60]
def tideflat(piece=0,at=(0.,0.),stones=True):
    """one piece of the shore at low tide. piece: 0 to 2 reef from the sea to the land, 3 the flats and the beach round it"""
    B,rest=cells(); out=[]
    for lite in(True,False):
        S=H.Scene(); g=S.g('b')
        if piece==3:
            if not lite: out.append(None); continue
            u=np.arange(0,LineString(PATH).length,2.2); c=np.array([LineString(PATH).interpolate(v).coords[0] for v in u]); n=np.gradient(c,axis=0); n=np.c_[-n[:,1],n[:,0]]/np.linalg.norm(n,axis=1)[:,None]; fine=np.concatenate([c+n*o for o in(-9.,-5.5,-3.2,-2.,-1.,0.,1.,2.,3.2,5.5,9.)]); b,_,w=creek(5.); m=np.gradient(b,axis=0); m=np.c_[-m[:,1],m[:,0]]/np.linalg.norm(m,axis=1)[:,None]; fine=np.r_[fine,np.concatenate([b+m*(w*o)[:,None] for o in(-1.9,-1.,0.,1.,1.9)])]
            for i,P in enumerate(rest): q=scatter(P.buffer(-2.),9.,40+i); near=scatter(P.buffer(-2.),3.4,60+i); R=at_(field()['R'],*near.T); near=near[(R>-9)&(R<14)]; f=fine[contains_xy(P.buffer(-1.5),*fine.T)]; q=q[cKDTree(np.r_[f,near,[[1e5,1e5]]]).query(q)[0]>4.]; near=near[cKDTree(np.r_[f,[[1e5,1e5]]]).query(near)[0]>1.8]; sheet(g,P,np.r_[q,near,f],rim_of(P,4.),0)
        else:
            P=B[piece]; K=field(); hard=scatter(P.buffer(-.8),2.9 if lite else 1.3,7,True); w=at_(K['K'],*hard.T); R=at_(K['R'],*hard.T); r=np.random.default_rng(3); keep=r.random(len(hard))<np.where(w>.12,1.,np.where(R>-3,.42 if not lite else .6,.10 if not lite else .25)); sheet(g,P,hard[keep],rim_of(P,4.))
            if stones: pebbles(S,P,lite,piece); ribs(S,P,lite)
        out.append(S)
    return home((out[0],out[1],[]),(*at,0.))
def ribs(S,P,lite):
    """what the sea has left of each bed along its crest: a row of slabs, tipped the way the bed dips"""
    r=np.random.default_rng(17); n=5; b=beds(); top,ht=b[1::3,0],b[1::3,1]; q=scatter(P,3.1 if lite else 1.75,19); s=shape(*q.T)[1]; e=.3; g=np.c_[across(q[:,0]+e,q[:,1])-across(q[:,0]-e,q[:,1]),across(q[:,0],q[:,1]+e)-across(q[:,0],q[:,1]-e)]/(2*e); i=np.abs(s[:,None]-top[None]).argmin(1); d=top[i]-s; q=q+g*(d/np.maximum((g**2).sum(1),.3))[:,None]; z,_,k=shape(*q.T); f=field(); K=at_(f['K'],*q.T); w=K*ht[i]; ok=(np.abs(d)<(2.2 if lite else 1.3))&(w*(.55+.9*r.random(len(q)))>.27)&(k>.9)&(at_(f['R'],*q.T)>-3)
    for v in range(n): m=M(); a=np.random.default_rng(30+v); V,t=block(a,1.,(1.,.62,.72)); t=topside(V,t,-.6); m.add(V,t,[np.c_[V[list(c)][:,1]*.5+v*3.1,np.full(3,2.)] for c in t],I['reefbed'],0.); S.lib[f'rib{v}']=('m',m)
    L=[[] for _ in range(n)]; a=scatter(P,2.9 if lite else 1.55,23); sa=shape(*a.T)[1]; ka=at_(f['K'],*a.T); ma=massive(*a.T,sa)*np.clip(ka*1.9-.55,0,1)*(at_(f['R'],*a.T)>0); a=a[ma>.45]; az=shape(*a.T)[0]; ga=np.c_[across(a[:,0]+e,a[:,1])-across(a[:,0]-e,a[:,1]),across(a[:,0],a[:,1]+e)-across(a[:,0],a[:,1]-e)]
    for j,(p,h) in enumerate(zip(a,az)): l=(.8+1.1*r.random()**1.6)*(1.6 if lite else 1.); L[j%n].append(T((*p,h+.12*l),rz=np.arctan2(ga[j,0],-ga[j,1])+r.normal()*.38,rx=.35+r.normal()*.4,s=(l,l*r.uniform(.55,.95),l*r.uniform(.45,1.))))
    q=q+(g/np.maximum(np.linalg.norm(g,axis=1),.3)[:,None])*r.normal(size=len(q))[:,None]*.38; z=shape(*q.T)[0]
    for j in np.flatnonzero(ok): h=np.clip(w[j],.25,1.)*r.uniform(.75,1.25); l=r.uniform(1.1,2.5)*(1.45 if lite else 1.); L[j%n].append(T((*q[j],z[j]+.10*h),rz=np.arctan2(g[j,0],-g[j,1])+r.normal()*.14,rx=.42+r.normal()*.16,s=(l,r.uniform(.8,1.5)*(1.2 if lite else 1.),h*1.35)))
    for v,t in enumerate(L): t and S.put(f'rib{v}',t)
def pebbles(S,P,lite,seed):
    """loose stones on the reef, the large ones seen from afar as well"""
    r=np.random.default_rng(90+seed); n=5; f=field()
    for v in range(n): m=M(); q=np.random.default_rng(v); V,t=block(q,1.,(1.,.8,.55)); t=topside(V,t,-.35); m.add(V,t,[np.array([[.0,1.4]]*3)]*len(t),I['reefbed'],0.); S.lib[f'peb{v}']=('m',m)
    x0,y0,x1,y1=P.bounds; c=int(P.area/(60 if lite else 7)); q=np.c_[r.uniform(x0,x1,c),r.uniform(y0,y1,c)]; q=q[contains_xy(P,*q.T)]; z,_,k=shape(*q.T); R=at_(f['R'],*q.T); ok=(k>.55)&(k<2.4)&(z>.1)&(R>1.); q,z=q[ok],z[ok]; s=(.38 if not lite else .9)+1.3*r.random(len(q))**6; L=[[] for _ in range(n)]
    for i,(p,h,e) in enumerate(zip(q,z,s)): L[i%n].append(T((*p,h+.05*e),rz=r.random()*6.28,rx=r.normal()*.25,s=(e,e*r.uniform(.7,1.),e*r.uniform(.5,.9))))
    for v,t in enumerate(L): t and S.put(f'peb{v}',t)
def home(r,at):
    """a maker's answer written round another point, the one its distance to the viewer is measured from"""
    o=A_(at)
    for S in r[:2]:
        if S is None: continue
        for g in S.m.values(): g.v=[A_(v)-o for v in g.v] if isinstance(g.v,list) else A_(g.v)-o
        for L in S.inst.values():
            for t in L: t=np.asarray(t).reshape(-1,4,4); t[:,:3,3]-=o
    return r[0],r[1],[(p[0],p[1]-o,*p[2:]) for p in r[2]]
# ------------------------------------------------------------------ the two rocks
def chips(q,size,seed,deep,tall=1.35,out=True):
    """how far a broken face stands out at the points q. Each piece of the face is a leaning plate; out: plates stand proud with crevices between them, otherwise they are hollows that meet in edges"""
    r=np.random.default_rng(seed); lo,hi=q.min(0)-size*2,q.max(0)+size*2; S_=A_([size,size,size*tall]); n=(np.ceil((hi-lo)/S_)).astype(int); G=np.stack(np.meshgrid(*[np.arange(k) for k in n],indexing='ij'),3).reshape(-1,3); C=lo+(G+r.random((len(G),3)))*S_; d,i=cKDTree(C/S_).query(q/S_,k=12); g=r.normal(size=(len(C),3))*[.24,.24,.20]; a=r.normal(size=len(C))*.16*size
    Q=np.linalg.qr(r.normal(size=(len(C),3,3)))[0]; x=np.abs(np.einsum('ijkl,ijl->ijk',Q[i],(q[:,None]-C[i])/S_)).max(2)   # each plate is a cut block: a flat leaning face with its edges broken off
    f=(a[i]+np.einsum('ijk,ijk->ij',g[i],q[:,None]-C[i])+.95*size*np.maximum(x-.26,0)).min(1); f-=f.mean(); return deep*np.clip(-f if out else f,-.7*size,.6*size)
def ringed(rows,a,p=2.9):
    """cross sections of a rock: rows of height and the reach towards +u, -u, +v, -v; rounded rectangles in between"""
    z,e,w,n,s=A_(rows).T; c,t=np.cos(a),np.sin(a); R=lambda k:(np.abs(c)**k+np.abs(t)**k)**(-1/k); d=R(p); u,v=c*d,t*d; cu,cv=((e-w)/2)[:,None],((n-s)/2)[:,None]; hu,hv=((e+w)/2)[:,None],((n+s)/2)[:,None]; return cu+hu*u[None],cv+hv*v[None],z
def crag_(g,rows,turn,at,cell,mat,chip,tone,fresh,p=2.9,top=True,seed=3,count=20000,tall=1.,cleft=()):
    """a rock from its cross sections, its face broken into facets. chip: [size, depth] pairs; tone and fresh: what the shader is told at each point. tall: how far the pieces are drawn out upwards. cleft: [spacing, half width, depth] of the upright cracks"""
    rows=A_(rows); zz=np.arange(rows[0,0],rows[-1,0]+.01,cell); R=np.c_[zz,[np.interp(zz,rows[:,0],rows[:,j]) for j in(1,2,3,4)][0],[np.interp(zz,rows[:,0],rows[:,j]) for j in(1,2,3,4)][1],[np.interp(zz,rows[:,0],rows[:,j]) for j in(1,2,3,4)][2],[np.interp(zz,rows[:,0],rows[:,j]) for j in(1,2,3,4)][3]]
    L=(rows[:,1]+rows[:,2]).max()+(rows[:,3]+rows[:,4]).max(); m=int(L*1.75/cell); a=np.linspace(0,2*np.pi,m+1); u,v,_=ringed(R,a,p); Z=np.broadcast_to(zz[:,None],u.shape); P=np.stack([u,v,Z],2); du=np.gradient(P,axis=1); dz=np.gradient(P,axis=0); N=np.cross(du,dz); N/=np.linalg.norm(N,axis=2)[...,None]+1e-9; q=P.reshape(-1,3)*[1,1,1/tall]; d=sum(chips(q,s_,seed+i*7,k,out=i!=1) for i,(s_,k) in enumerate(chip)).reshape(u.shape)
    for i,(s_,h,k) in enumerate(cleft): d=d-k*np.clip(1-np.abs(wave(u+.10*Z,v-.16*Z,s_,i%len(_W)))/h,0,1)*(.45+.55*(wave(u+.3*Z,v+.2*Z,s_*2.2,(i+1)%len(_W))>-.25))
    d=d*np.clip(1+Z/1.5,.35,1); d[:,-1]=d[:,0]; P=P+N*d[...,None]
    if top: c=P[-1,:-1].mean(0)+[0,0,.35]; P=np.concatenate([P,(P[-1]*.5+c*.5)[None]+[0,0,.1],np.broadcast_to(c,(1,m+1,3))+np.stack([np.cos(a),np.sin(a),0*a],1)[None]*.02])
    t=np.radians(turn); c,s=np.cos(t),np.sin(t); out=lambda P:np.stack([at[0]+P[...,0]*c-P[...,1]*s,at[1]+P[...,0]*s+P[...,1]*c,at[2]+P[...,2]],-1); W=out(P)
    def uv(v): q=v-A_(at); q=np.stack([q[:,0]*c+q[:,1]*s,-q[:,0]*s+q[:,1]*c,q[:,2]],1); return np.c_[tone(q),fresh(q)]
    facet(g,W,count,mat,uv); return P,W
def needle(m,c,o_,k,r,sp,mat='blackpine'):
    d=unit_(r.normal(size=3)); d[2]=abs(d[2]); o=c+d*sp*r.uniform(.45,1.); u=unit_(d*.8+o_); v=unit_(np.cross(u,r.normal(size=3))); k=k*r.uniform(.75,1.25)
    for w in(v,np.cross(u,v)): w=w*k*.62; e=u*k; m.add([o-e*.5-w,o+e*1.5-w,o+e*1.5+w,o-e*.5+w],[[0,1,2,3]],[[(0,0),(1,0),(1,1),(0,1)]],I[mat],.25+.75*float(r.random()))
def mound(m,c,rad,n,size,mat,r,low=.04,under=-1.):
    """a rounded mass of leaves: cards that face outwards, darker underneath. under: how far round the underside they go, -1 all of it. The outermost come first and hide the rest from the card that draws them"""
    L=[]
    for _ in range(n):
        d=unit_(r.normal(size=3)+[0,0,.35])
        while d[2]<under: d=unit_(r.normal(size=3)+[0,0,.35])
        o=A_(c)+d*A_(rad)*r.uniform(.62,1.); w=unit_(d+r.normal(size=3)*.45); u=unit_(np.cross(w,r.normal(size=3))); v=np.cross(w,u); k=size*r.uniform(.75,1.3); L.append((-float((((o-A_(c))/A_(rad))**2).sum()),len(L),([o-u*k-v*k,o+u*k-v*k,o+u*k+v*k,o-u*k+v*k],[[0,1,2,3]],[[(0,0),(1,0),(1,1),(0,1)]],I[mat],float(np.clip(low+(.25+.27*d[2])*r.uniform(.4,1.5),0,.99)))))
    for _,_,a in sorted(L): m.add(*a)
def topside(V,t,low):
    """faces of a stone without those turned to the ground"""
    t=A_(t).astype(int); n=np.cross(V[t[:,1]]-V[t[:,0]],V[t[:,2]]-V[t[:,0]]); return [list(f) for f in t[n[:,2]/np.linalg.norm(n,axis=1)>low]]
def unhidden(X,least=.12):
    """lists of bushes without those that stand inside their neighbours"""
    P=[t for x in X for t in x]; c=A_([t[:3,3] for t in P]); s=A_([np.linalg.norm(t[:3,0]) for t in P]); h=A_([np.linalg.norm(t[:3,2]) for t in P])*.72; a=np.arange(60)+.5; f=1-1.1*a/60; b=np.pi*(1+5**.5)*a; d=np.c_[np.cos(b)*np.sqrt(1-f*f),np.sin(b)*np.sqrt(1-f*f),f]; on=np.ones(len(P),bool)
    for i in np.argsort(s):
        q=c[i]+d*[s[i],s[i],h[i]]*.92; j=np.flatnonzero(on&(np.hypot(*(c[:,:2]-c[i,:2]).T)<s+s[i])&(np.arange(len(P))!=i)); w=(((q[:,None]-c[j])/np.c_[s[j],s[j],h[j]])**2).sum(2)<.72; on[i]=(~w.any(1)).mean()>=least
    on=iter(on); return [[t for t in x if next(on)] for x in X]
def thicket(S,fine):
    """what grows on the two rocks: three kinds of bush, a metre in reach, and three pines, a metre tall"""
    for v in range(2): m=M(); mound(m,(0,0,0),(1.,1.,.72),60 if fine else 18,.143 if fine else .40,'coastleaf',np.random.default_rng(80+v),-.13,-.3); S.lib[f'bush{v}']=('m',m)
    m=M(); mound(m,(0,0,0),(1.,1.,.72),48 if fine else 17,.183 if fine else .42,'seapine',np.random.default_rng(82),.04,-.3); S.lib['bush2']=('m',m)
    for v in range(3):
        m=M(); r=np.random.default_rng(90+v); lean=A_([.10*np.cos(v*2.),.10*np.sin(v*2.),0]); rod(m,(0,0,-.12),tuple(lean*.8+[0,0,.72]),.022,'bark',5 if fine else 3)
        for i in range(7): z=.36+.60*(i+.4)/7; a=i*2.4+v; w=.37*(1.16-z)*r.uniform(.85,1.2)+.05; c=lean*z+[np.cos(a)*w*.95,np.sin(a)*w*.95,z]; mound(m,c,(w*1.05,w*1.05,w*.30),24 if fine else 5,.060 if fine else .125,'seapine',r,.05)
        S.lib[f'wp{v}']=('m',m)
def crowns(S,fine,n=4):
    """heads of pines as they are seen over a wood by the sea: flat plates of needles that overlap like tiles, dark between and beneath them. A metre in reach, the middle of the head at the origin"""
    for v in range(n):
        m=M(); r=np.random.default_rng(300+v); lean=A_([np.cos(v*1.9),np.sin(v*1.9)])*.10; L=[((*(lean*1.6),.56),.40)]
        for k,d,z,w,t0 in((4,.40,.36,.37,.3),(7,.74,.08,.34,0.),(5,.56,-.20,.33,.6)):
            for i in range(k): a=(i+t0)/k*2*np.pi+r.normal()*.16; e=d*r.uniform(.82,1.18); L.append(((np.cos(a)*e+lean[0],np.sin(a)*e+lean[1],z+r.normal()*.06),w*r.uniform(.82,1.2)))
        for (x,y,z),w in L: mound(m,(x,y,z),(w*1.06,w*1.06,w*.66),29 if fine else 9,.106 if fine else .25,'seapine',r,.10,-.25)
        for _ in range(90 if fine else 16):   # the dark inside
            a,e=r.uniform(0,6.283),np.sqrt(r.random())*.74; needle(m,A_([np.cos(a)*e,np.sin(a)*e,r.uniform(-.42,.18)*(1-.5*e)]),A_([np.cos(a)*.4,np.sin(a)*.4,-.1]),.11 if fine else .22,r,A_([.05,.05,.04]),'pineshade')
        for i in range(4 if fine else 2): a=i*1.7+v; rod(m,(0,0,-1.),(np.cos(a)*.42,np.sin(a)*.42,.06),.030,'woodfloor',5 if fine else 3)
        rod(m,(0,0,-1.5),(0,0,-.55),.045,'woodfloor',6 if fine else 3); S.lib[f'hd{v}']=('m',m)
def cliffpine(S,fine,name,v,seed=2):
    """a pine bent by the wind: the trunk leaves the rock sideways along +x, flat plates of needles sit one above another at the ends of its limbs. The size given to a copy is the reach of the tree in metres"""
    from sights import branch
    r=np.random.default_rng(seed+v*5); m=M(); t=np.linspace(0,1,7 if fine else 4); rise=(.45,.95,.15,.7)[v]; C=np.c_[t**1.1*(.62-.18*rise),.05*np.sin(t*5+v),rise*t**(.8 if v!=2 else 1.7)*.62-.04]; branch(m,C,.030*(1-t*.72)+.002,6 if fine else 4,'bark'); n=(8,9,7,8)[v]
    for i in range(n):
        f=.34+.66*(i+.5)/n; o=A_([np.interp(f,t,C[:,j]) for j in range(3)]); a=(i*2.4+r.uniform(-.5,.5)); l=(.34-.16*f)*r.uniform(.7,1.2); e=o+A_([np.cos(a)*l+.07,np.sin(a)*l*.9,.05+.05*r.random()]); branch(m,[o,(o+e)/2+[0,0,.018],e],[.011,.008,.004],5 if fine else 3,'bark'); w=r.uniform(.12,.17)*(1.15 if i==n-1 else 1.)
        for _ in range(int((96 if fine else 12)*(w/.15)**2)): b=r.uniform(0,6.283); k=np.sqrt(r.random()); needle(m,e+[np.cos(b)*k*w*1.25,np.sin(b)*k*w,.066*(1-k*k)*r.random()-.030*k*k],A_([np.cos(b)*.45,np.sin(b)*.45,.75]),.040 if fine else .088,r,A_([.010,.010,.006]),'seapine')
    S.lib[name]=('m',m)
# reach of the small rock at each height over its foot: towards the land, towards the sea, north, south. Axis points to the land; long side from the picture taken on its north side, short side from the beach
SMALL=[(-1.2,18.2,18.6,8.2,8.6),(0.,17.6,17.9,7.1,7.6),(1.2,16.9,17.2,6.2,6.6),(2.4,16.5,16.9,5.7,6.1),(5.,16.3,16.5,5.5,5.6),(8.,15.9,14.8,5.3,5.3),(9.6,15.0,12.2,5.1,5.1),(11.6,13.6,9.6,4.7,4.8),(13.4,12.2,6.6,4.1,4.5),(15.2,10.7,3.4,3.4,4.1),(16.6,9.0,.6,2.5,3.6),(17.8,7.4,-1.2,1.5,3.2),(18.8,5.8,-2.4,.6,2.8),(19.3,5.0,-3.2,.2,2.4)]
SAT=(-98.2,6.6,2.9); SAX=19.6   # middle of its foot, heading of its long axis
def facet(g,P,count,mat,uv,loop=True):
    """a finely broken face drawn with few triangles: flat parts grow together and the edges between them stay sharp. uv: what the shader is told, asked at each corner that is left"""
    import fast_simplification as fs
    a,b,_=P.shape; n=b-1 if loop else b; V=P[:,:n].reshape(-1,3); i,j=np.meshgrid(np.arange(a-1),np.arange(b-1),indexing='ij'); k=lambda u,v:(u*n+(v%n if loop else v)).ravel(); q=np.c_[k(i,j),k(i,j+1),k(i+1,j+1),k(i+1,j)]; F=np.r_[q[:,[0,1,2]],q[:,[0,2,3]]]; c=V.mean(0); x=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]); ok=np.linalg.norm(x,axis=1)>1e-7; F=F[ok]
    v,f=fs.simplify((V-c).astype(np.float32),F.astype(np.int32),max(0.,1-count/len(F)),agg=7); v=v.astype(float)+c; x=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]); f=f[np.linalg.norm(x,axis=1)>1e-6]; U=uv(v); g.add(v,f.tolist(),U[f],I[mat],0.,False)
def onrock(W,P,z,side):
    """the point of a rock face at a height and a heading round its middle, in the turned axes"""
    i=int(np.abs(P[:,0,2]-z).argmin()); a=np.degrees(np.arctan2(P[i,:,1]-P[i,:,1].mean(),P[i,:,0]-P[i,:,0].mean())); j=int(np.abs((a-side+180)%360-180).argmin()); return W[i,j]
def halmi(part=0,at=None):
    """the small rock: ochre stone broken into blocks, black and worn where the tide reaches it, pines on its seaward shoulder and a fan of fallen stones on its north side. part: 0 the rock, 1 the fan and all that grows on it, a file of its own"""
    out=[]
    for fine in(0,1):
        S=H.Scene(); g=S.g('b'); tone=lambda P:2+np.clip(.10+.5*np.exp(-((P[...,0]+6)/5.)**2-((P[...,2]-6)/4.)**2)*(P[...,1]>0),0,1); fresh=lambda P:np.clip(1.35*np.exp(-((P[...,0]-3.5+.55*(P[...,2]-14))/2.8)**2)*(P[...,1]>-1.5)*np.clip((P[...,2]-5)/3,0,1)*np.clip((17.5-P[...,2])/3,0,1)+.06,0,1)
        P,W=crag_(g,SMALL,SAX,SAT,.20 if fine else .5,'stackrock',[(3.8,.70),(1.8,.95)]+([(.9,.80)] if fine else []),tone,fresh,p=3.1,seed=11,count=30000 if fine else 5000,tall=1.75,cleft=[(3.4,.13,.95)]+([(1.5,.15,.34)] if fine else []))
        t=np.radians(SAX); ex,ey=A_([np.cos(t),np.sin(t),0]),A_([-np.sin(t),np.cos(t),0]); o=A_(SAT); r=np.random.default_rng(5)
        # the boulder that sits on the ridge towards the sea
        for c,s_,k in((o+ex*-5.6+ey*.4+[0,0,14.9],(2.3,1.9,2.9),1),(o+ex*-3.3+ey*.6+[0,0,15.2],(1.7,1.6,1.5),4)): V,f=block(np.random.default_rng(k),1.,(1.,.9,.9)); g.add(V*A_(s_)+c,f,[np.array([[2.2,.2]]*3)]*len(f),I['stackrock'],0.)
        if part==0: out.append(S); continue
        S=H.Scene(); g=S.g('b')
        # stones that came down on the north side lie in a fan
        m,k=(30,15) if fine else (12,6); a=np.linspace(-.28*np.pi,1.10*np.pi,m+1); u=np.linspace(0,1,k+1); R=12.5+1.6*np.sin(a*3+1)+1.1*np.sin(a*7); ap=o+ex*-3.6+ey*4.8; zt=5.9; F=np.zeros((k+1,m+1,3))
        for i,q in enumerate(u): x,y=ap[0]+(ex[0]*np.cos(a)+ey[0]*np.sin(a))*R*q*1.15,ap[1]+(ex[1]*np.cos(a)+ey[1]*np.sin(a))*R*q; gz=shape(x,y)[0]; F[i]=np.c_[x,y,gz-.35+np.maximum(zt*(1-q)**1.25,0)+.12*wave(x,y,1.6,2)*(q<.97)+.3*(1-q)]
        grid(g,F,I['stackrock'],uv=np.stack([np.full(F.shape[:2],.08),np.full(F.shape[:2],.5)],2),smooth=fine>0,rnd=0.,flip=False)
        for v in range(5): mm=M(); V,f=block(np.random.default_rng(40+v),1.,(1.,.8,.62)); mm.add(V,f,[np.array([[.08+.1*(v%3),.45+.15*(v%2)]]*3)]*len(f),I['stackrock'],0.); S.lib[f'fall{v}']=('m',mm)
        L=[[] for _ in range(5)]
        for i in range(430 if fine else 70):
            q=r.random()**.55*1.12; b=r.uniform(a[0],a[-1]); d=R.mean()*q; p=ap+ex*np.cos(b)*d*1.15+ey*np.sin(b)*d; z=float(shape(p[0],p[1])[0][0])+max(zt*(1-min(q,1))**1.25,0)+.25*(1-min(q,1)); s_=(.28+.75*r.random()**3) if fine else .7+.6*r.random(); L[i%5].append(T((p[0],p[1],z-.02),rz=r.random()*6.28,rx=r.normal()*.5,s=(s_,s_*r.uniform(.6,1.),s_*r.uniform(.5,.9))))
        for i,(du,dv,s_) in enumerate([(-5.5,19.,2.9),(-9.5,17.8,3.1),(-12.5,16.2,2.5),(-2.,18.,1.5),(-15.,14.,1.7),(-7.5,21.5,1.4),(1.5,16.5,1.3),(-17.5,11.,1.9)]): p=o+ex*du+ey*(dv-4.); L[i%5].append(T((p[0],p[1],float(shape(p[0],p[1])[0][0])+.28*s_),rz=i*1.7,rx=.2*np.sin(i*3.),s=(s_,s_*.85,s_*.82)))
        for v,t_ in enumerate(L): S.put(f'fall{v}',t_)
        for v in range(4): cliffpine(S,fine,f'cp{v}',v)
        X=[[] for _ in range(4)]
        for v,z,side,out_,len_,dip in((1,18.7,35,48,3.0,0.),(3,17.2,-98,-104,3.4,.12),(2,12.9,-106,-112,3.4,.25),(3,16.2,64,70,2.7,.1),(1,13.4,72,74,3.0,.05),(0,8.8,172,178,6.4,0.),(3,14.9,150,120,3.4,0.),(3,12.6,140,120,2.8,0.)):
            p=onrock(W,P,z,side); X[v].append(T(tuple(p-[0,0,.1]),rz=np.radians(out_+SAX),ry=dip,s=(len_,len_,len_)))
        for v,t_ in enumerate(X): t_ and S.put(f'cp{v}',t_)
        thicket(S,fine); r=np.random.default_rng(14); X=[[] for _ in range(3)]; Y=[[] for _ in range(3)]
        for z in np.arange(15.2,19.,1.2):
            for b in np.arange(-150,10,17.):
                if r.random()>np.interp(z,[8,11,14,18.5],[.25,.55,.92,1.])*np.interp(b,[-150,-115,-40,20],[.35,1,1,.35]): continue
                p=onrock(W,P,z+r.uniform(-.6,.6),b+r.uniform(-7,7)); s_=r.uniform(.8,1.4); X[r.choice(3,p=(.4,.3,.3))].append(T((*p[:2],p[2]+.1),rz=r.random()*6.28,s=(s_,s_,s_*.85)))
        crowns(S,fine,3); mid=W[:,:-1].mean((0,1))
        # the crown covers the upper third and hangs down the slope: heading, height, reach, how far out and up its middle stands, how far it tips over the edge
        for n,(z,b,w,out_,up,dip) in enumerate(((18.6,-80,2.1,.5,.7,.25),(18.5,-122,2.2,.5,.7,.25),(18.2,-165,2.1,.1,.9,.2),(17.9,-40,1.8,.2,.5,.4),(17.6,-92,2.3,.3,.7,.35),(17.3,-58,2.2,.3,.5,.45),(17.0,-22,1.8,.2,.4,.5),(17.2,-128,2.1,.4,.6,.4),(16.2,-76,2.0,.35,.3,.6),(15.9,-102,2.1,.4,.3,.6),(15.5,-44,1.5,.25,.1,.7),(15.2,-4,1.5,.3,.2,.6),(14.7,-28,1.5,.35,.15,.6),(14.4,-62,1.6,.35,.1,.65),(14.5,-112,1.8,.7,.1,.6),(14.3,-88,1.5,.35,0.,.75),(13.0,-116,1.7,.9,.1,.5),(11.5,-110,1.5,1.0,0.,.45),(18.4,38,1.8,.3,.9,.25),(17.3,48,1.7,.2,.5,.5),(17.9,82,1.6,.1,.6,.3),(16.5,104,1.4,.2,.4,.4),(15.6,62,1.2,.2,.1,.7),(14.8,-146,1.7,.3,.3,.5))): p=onrock(W,P,z,b); d=unit_((p-mid)*[1,1,0]); Y[n%3].append(T((*(p+d*out_)[:2],p[2]+up),rz=float(np.arctan2(d[1],d[0])),ry=dip,s=(w,w*1.05,w*.80)))
        for v in range(3): X[v] and S.put(f'bush{v}',X[v]); Y[v] and S.put(f'hd{v}',Y[v])
        S.lib={k:v for k,v in S.lib.items() if S.inst.get(k)}; out.append(S)
    return home((out[0],out[1],[] if part else [pt('halmi',SAT[0]+3.4,SAT[1]-1.3,24.)]),(SAT[0],SAT[1],0.))
# foot of the large rock, read from the reef picture and moved back by the lean of that picture
BIG=reef_([(343,478),(350,440),(368,402),(398,384),(440,378),(482,390),(516,406),(540,434),(552,462),(545,488),(520,506),(494,520),(460,528),(424,522),(404,530),(374,514),(352,500)]); BAT=(-223.,58.4,2.9)
@lru_cache(1)
def girth():
    """reach of the large rock from its middle, by heading"""
    a=np.radians(np.arange(-180,181,4.)); c=A_(BAT[:2]); e=Polygon(BIG).buffer(0).exterior; return np.degrees(a),gaussian_filter(np.array([max(np.hypot(*(A_(p)-c)) for p in np.concatenate([np.array(g.coords) for g in getattr(h,'geoms',[h])])) for h in(e.intersection(LineString([c,c+60*A_([np.cos(b),np.sin(b)])])) for b in a)]),1.,mode='wrap')
def dome(x,y):
    """height of the large rock's own ground over its foot, under the wood"""
    c=A_(BAT[:2]); u,v=A_(x)-c[0],A_(y)-c[1]; d=np.hypot(u,v)/np.interp(np.degrees(np.arctan2(v,u)),*girth()); return np.interp(d,[0,.15,.33,.51,.69,.85,1.],[24.8,24.4,22.6,19.6,15.8,11.4,6.4])
HEADS=[(.05,40,4.2,4.1),(.26,200,3.8,3.5),(.28,318,4.0,3.7),(.31,95,3.8,3.4),   # heads of the pines on the large rock: share of the way to its rim, heading, reach, height over the ground. Read from the photographs of its landward side, guessed on the other
  (.53,-12,3.8,3.3),(.50,-52,4.1,3.5),(.55,-92,3.7,3.1),(.50,-135,4.0,3.3),(.54,178,3.8,3.2),(.50,136,4.1,3.4),(.56,76,3.7,3.1),(.50,32,4.1,3.4),
  (.80,-2,3.5,2.6),(.74,-29,4.0,3.0),(.82,-55,3.3,2.4),(.76,-80,3.8,2.9),(.82,-105,3.3,2.4),(.77,-131,3.7,2.7),(.81,-158,3.4,2.5),(.77,172,3.7,2.8),(.82,146,3.3,2.4),(.76,120,3.9,2.9),(.82,96,3.3,2.4),(.77,71,3.7,2.8),(.80,45,3.6,2.7)]
CLIFF=A_([(-180,5.2),(-166,3.0),(-152,6.4),(-138,7.6),(-120,4.4),(-106,2.5),(-90,4.4),(-74,3.6),(-60,4.6),(-49,5.4),(-37,7.0),(-27,5.9),(-15,3.5),(-5,4.8),(6,6.5),(16,4.6),(26,3.6),(36,6.6),(49,5.8),(62,4.2),(78,5.6),(94,8.3),(110,4.8),(126,2.8),(142,6.6),(160,3.9),(180,5.2)])   # height of its bare foot, by heading
def slope(x,y):
    """height of the ground under the wood: the dome in the middle, the uneven top of the cliff at the rim"""
    c=A_(BAT[:2]); u,v=A_(x)-c[0],A_(y)-c[1]; a=np.degrees(np.arctan2(v,u)); d=np.hypot(u,v)/np.interp(a,*girth()); return dome(x,y)+(np.interp(a,*CLIFF.T)-6.)*np.clip((d-.45)/.55,0,1)**1.5
def harabi():
    """the large rock: grey stone with upright joints at its foot, a patch of ochre on the landward side and a wood that covers the rest down to the cliff"""
    from shapely.geometry import LinearRing
    out=[]; P=Polygon(BIG).buffer(0); e=LinearRing(BIG)
    for fine in(0,1):
        S=H.Scene(); g=S.g('b'); cell=.24 if fine else .7; n=int(e.length/cell); q=np.array([e.interpolate(i/n,normalized=True).coords[0] for i in range(n)]); q=np.r_[q,q[:1]]; w=max(1,int(4/cell)); pad=np.r_[q[-1-w:-1],q,q[1:w+1]]; q=np.array([np.convolve(pad[:,j],np.ones(2*w+1)/(2*w+1),'valid') for j in(0,1)]).T; c=A_(BAT[:2]); o=q-c; rho=np.hypot(*o.T); o/=rho[:,None]; ang=np.degrees(np.arctan2(o[:,1],o[:,0])); gz=shape(*q.T)[0]
        high=np.interp(ang,*CLIFF.T)+.8*wave(q[:,0],q[:,1],3.2,1)   # the cliff under the wood, by heading
        prof=[(-1.2,1.0),(0.,.55),(.10,.15),(.35,.0),(.65,-.35),(.90,-.75),(1.,-1.5)] if 0 else [(v,np.interp(v,[-.25,0,.10,.35,.65,.90,1.],[1.1,.55,.15,.0,-.35,-.75,-1.5])) for v in np.r_[-.25,np.linspace(0,1,27)]]
        R_=np.stack([np.c_[q+o*out_,BAT[2]+np.where(f<0,f*5,f*high)+(gz-BAT[2])*np.clip(1-f,0,1)] for f,out_ in prof]); k=R_.reshape(-1,3); d=sum(chips(k*[1,1,.45],s_,20+i,a,out=i!=1) for i,(s_,a) in enumerate([(4.6,.8),(1.9,1.)]+([(.95,.85)] if fine else []))).reshape(R_.shape[:2]); d[:,-1]=d[:,0]; R_=R_+np.r_[o.T,[0*rho]].T[None]*d[...,None]; rust=np.exp(-((ang-6)/15.)**2)
        def uv(v): b=np.degrees(np.arctan2(v[:,1]-c[1],v[:,0]-c[0])); k=np.exp(-((b-6)/15.)**2); return np.c_[np.clip(1.-1.3*k,0,1),np.clip(.10+.5*k,0,1)]
        facet(g,R_,19600 if fine else 4500,'stackrock',uv)
        # the ground under the trees
        m=9 if fine else 5; U=[]; keep=np.r_[np.arange(0,len(q)-1,4),len(q)-1]
        for i in range(m+1): f=i/m; xy=R_[-1,:,:2]*(1-f)+c*f; z=BAT[2]+slope(*xy.T); z=np.where(i==0,R_[-1,:,2],np.maximum(z,0)+.5*wave(xy[:,0],xy[:,1],4.,2)*(f<.95)); U.append(np.c_[xy,z])
        grid(g,np.stack(U)[:,keep],I['woodfloor'],smooth=True,rnd=.2,flip=True)
        # scrub covers the slope and hangs over the top of the cliff, the heads of pines stand over it one by one
        thicket(S,fine); crowns(S,fine); r=np.random.default_rng(9); X=[[] for _ in range(3)]; Y=[[] for _ in range(4)]; low=np.interp(ang,*CLIFF.T)
        for i in range(0,len(q)-1,int(2.1/cell)): p=R_[-1,i,:2]-o[i]*r.uniform(-.1,.7); s_=r.uniform(1.1,1.9); r.random()<.92 and X[r.choice(3,p=(.34,.34,.32))].append(T((*p,R_[-1,i,2]+.25*s_),rz=r.random()*6.28,s=(s_,s_,s_*r.uniform(.8,1.15))))
        for i in range(0,len(q)-1,int(1.5/cell)):
            dn=float(np.interp(wave(q[i:i+1,0],q[i:i+1,1],5.,3)[0],[-.7,.7],[.2,3.6]))*np.interp(abs(ang[i]-6),[8,20],[.1,1.])*min(1.,low[i]/5.); s_=r.uniform(.9,1.7)
            if r.random()<.86: X[r.choice(3,p=(.40,.36,.24))].append(T((*(q[i]+o[i]*.15),R_[-1,i,2]-dn*r.uniform(.35,1.)),rz=r.random()*6.28,s=(s_,s_,s_*1.05)))
        for f_ in(.95,.87,.79,.70):   # rows of scrub down the steep edge of the wood
            for i in range(int(f_*13)%7,len(q)-1,int((1.9 if fine else 2.9)/cell)): p=c+(q[i]-c)*(f_+r.uniform(-.03,.03)); s_=r.uniform(1.4,2.4)*(1. if fine else 1.3); X[r.choice(3,p=(.30,.28,.42))].append(T((*p,BAT[2]+float(slope(*p))+.05*s_),rz=r.random()*6.28,s=(s_,s_,s_*r.uniform(.8,1.1))))
        W=np.stack(U)   # where the wood floor climbs steeply from the top of the cliff, scrub clings to the face between its first rows
        for j in range(2):
            a_,b_=W[j],W[j+1]
            for i in range(j%2,len(q)-1,int((1.9 if fine else 2.3)/cell)):
                for u in np.arange(.18,1.,min(1.,1.5/max(.1,np.linalg.norm(b_[i]-a_[i])))): s_=r.uniform(1.1,1.9)*(1. if fine else 1.2); X[r.choice(3,p=(.34,.33,.33))].append(T((*(a_[i]*(1-u)+b_[i]*u+[0,0,.05*s_]),),rz=r.random()*6.28,s=(s_,s_,s_*r.uniform(.8,1.1))))
        for p in scatter(P.buffer(-5.),2.3 if fine else 3.5,31): s_=r.uniform(1.6,2.5)*(1. if fine else 1.35); X[2 if r.random()<.62 else int(r.integers(2))].append(T((*p,BAT[2]+float(slope(*p))+.1*s_),rz=r.random()*6.28,s=(s_,s_,s_*r.uniform(.7,1.))))
        ga,gr=girth()
        for n,(f_,b,w,up) in enumerate(HEADS): a_=np.radians(b); d=f_*np.interp((b+180)%360-180,ga,gr); p=c+A_([np.cos(a_),np.sin(a_)])*d; Y[n%4].append(T((*p,BAT[2]+float(slope(*p))+up),rz=n*2.1,rx=.20*f_*np.sin(a_)*-1,s=(w,w,w*(.80+.18*((n*7)%5)/4))))
        X=unhidden(X,.28)
        for v in range(3): S.put(f'bush{v}',X[v])
        for v in range(4): S.put(f'hd{v}',Y[v])
        # blocks standing free at the seaward end of the cliff
        for v in range(4): mm=M(); V,f=block(np.random.default_rng(60+v),1.,(.8,.7,1.)); mm.add(V,f,[np.array([[.95,.12]]*3)]*len(f),I['stackrock'],0.); S.lib[f'slab{v}']=('m',mm)
        L=[[] for _ in range(4)]; r=np.random.default_rng(12)
        for i in range(150 if fine else 60):
            b=np.radians(r.normal(-118,26) if i%3 else r.uniform(0,360)); d=27.+(r.random()**1.6)*(17. if i%3 else 7.); p=c+[np.cos(b)*d*1.08,np.sin(b)*d*.96]; s_=r.uniform(1.1,3.3)*np.interp(d,[27,44],[1.15,.55]); L[i%4].append(T((*p,float(shape(*p)[0][0])+.22*s_),rz=np.radians(20)+r.normal()*.3,rx=.25+r.normal()*.18,s=(s_*.9,s_*.7,s_*r.uniform(.45,.8))))
        for i,(b,d,s_) in enumerate(((-72,27.5,4.2),(-79,29,4.8),(-86,28,5.2),(-92,31,4.6),(-98,29,5.0),(-104,32,4.4),(-110,29.5,4.8),(-88,34.5,3.9),(-96,35.5,3.6),(-117,31,4.0),(-82,32.5,3.6))): b=np.radians(b); d=d-27.+float(np.interp(np.degrees(b),*girth())); p=c+[np.cos(b)*d,np.sin(b)*d]; L[i%4].append(T((*p,float(shape(*p)[0][0])+.30*s_),rz=np.radians(16)+.25*np.sin(i*2.),rx=.18*np.sin(i*3.),s=(s_*.85,s_*.62,s_*(.78+.2*np.sin(i*5.)))))
        for v,t_ in enumerate(L): S.put(f'slab{v}',t_)
        for v in range(4): cliffpine(S,fine,f'cp{v}',v)
        X=[[] for _ in range(4)]; r=np.random.default_rng(21)   # pines that reach out of the wood
        for b,d,z_,l in((-20,9,2.,7.),(-60,8,1.5,6.5),(-100,8,2.,6.5),(-140,9,1.5,6.5),(30,10,1.5,7.),(75,10,1.5,7.),(120,10,1.,7.),(165,9,1.5,6.5),(-35,14,1.,4.2),(-5,14,1.,4.6),(60,14,.5,4.6)): l=l*(1.15 if d<9 else .95); z_=.4*z_; p=c+[np.cos(np.radians(b))*d+1.5,np.sin(np.radians(b))*d-.5]; X[r.integers(2)*1 if d<15 else 3].append(T((*p,BAT[2]+float(slope(*p))+z_),rz=np.radians(b)+r.normal()*.3,s=(l,)*3))
        for v,t_ in enumerate(X): t_ and S.put(f'cp{v}',t_)
        S.lib={k:v for k,v in S.lib.items() if S.inst.get(k)}; out.append(S)
    return home((out[0],out[1],[pt('harabi',BAT[0],BAT[1],35.)]),(BAT[0],BAT[1],0.))
# ------------------------------------------------------------------ the harbour side
def both(make,*a):
    out=[]
    for fine in(0,1): S=H.Scene(); make(S,S.g('b'),fine,*a); out.append(S)
    return out
def rustarch(l=62.,deck=76.,w=3.6,foot=-6.4,top=9.6,z=10.2,land=7.5):
    """arched footbridge over the harbour mouth, along x: two rust-red ribs spring from below the deck, rise past it near either end and carry it on slanting cables. z: height of the deck at its ends; land: height of the ground there; foot and top: springing and crown of the ribs from the deck"""
    def make(S,g,fine):
        m='ruststeel'; n=49 if fine else 25; x=np.linspace(-l/2,l/2,n); u=2*x/l; rise=z+foot+(top-foot)*(1-u**2)**.94; zd=lambda x:z+.9*(1-(2*A_(x)/deck)**2); X=np.linspace(-deck/2,deck/2,39 if fine else 15); D=zd(X)
        P=np.stack([np.c_[X,0*X-w/2,D],np.c_[X,0*X+w/2,D]],1); grid(g,P,I['deckwood'],smooth=False,rnd=.5,flip=False); grid(g,P-[0,0,.5],I[m],smooth=False,rnd=.3,flip=True)
        for s in(-1,1):
            y=s*(w/2+.75); tube(g,np.c_[x,0*x+y,rise],.44,m,10 if fine else 6); grid(g,np.stack([np.c_[X,0*X+s*w/2,D+.06],np.c_[X,0*X+s*w/2,D-.5]],1),I[m],smooth=False,rnd=.5,flip=s>0); tube(g,np.c_[X,0*X+s*(w/2-.06),D+1.2],.05,m,5)
            if fine:
                for h in(.3,.6,.9): tube(g,np.c_[X,0*X+s*(w/2-.06),D+h],.018,'boomyellow',3,cap=False)
            for k in np.linspace(-deck/2,deck/2,39 if fine else 13): h=float(zd(k)); rod(g,(k,s*(w/2-.06),h),(k,s*(w/2-.06),h+1.2),.035,m,4)
            for k in np.linspace(-17.5,17.5,8):   # two cables leave each point of the rib and part on the way down
                a=(k,y,float(np.interp(k,x,rise))-.3)
                for d in(-2.3,2.3): rod(g,a,(k+d,s*w/2,float(zd(k+d))),.035 if fine else .05,'steel',4)
            for e in(-1,1): box(g,(e*(l/2+.2),y,z+foot-1.6),(3.2,2.2,4.2),0,I['stonepanel'],.4)
        for k in(-1,1):
            for q in(.79,.90): a=k*q*l/2; h=float(np.interp(a,x,rise)); rod(g,(a,-w/2-.75,h),(a,w/2+.75,h),.16,m,6)
        for e in(-1,1):
            box(g,(e*(deck/2+1.),0,z/2-.2),(2.6,w+1.,z-.1),0,I['stonepanel'],.5); n_=16 if fine else 4; a0=deck/2+2.3; run=5.4
            for i in range(n_): box(g,(e*(a0+run*(i+.5)/n_),0,(land+z-(z-land)*(i+1)/n_)/2-.3),(run/n_,w,z-(z-land)*(i+1)/n_-land+.6),0,I['stepgrey'],.4+.2*(i%2))
            for s in(-1,1): tube(g,[(e*a0,s*(w/2-.06),z+1.1),(e*(a0+run),s*(w/2-.06),land+1.1)],.05,m,5); [rod(g,(e*(a0+run*t),s*(w/2-.06),z-(z-land)*t-.2),(e*(a0+run*t),s*(w/2-.06),z-(z-land)*t+1.1),.035,m,4) for t in np.linspace(0,1,6 if fine else 3)]
    F,N=both(make); return F,N,[pt('kkotdari',0,-w/2-.8,z+top)]
def rubble(S,name,rows,size,seed,mat=('stackrock',.9,.1),fine=True):
    """broken stones thrown on a bank. rows: x, y, z of the places; each stone lies near one of them"""
    r=np.random.default_rng(seed); L=[[] for _ in range(4)]
    for v in range(4): m=M(); V,f=block(np.random.default_rng(seed*7+v),1.,(1.,.82,.7)); m.add(V,f,[np.array([mat[1:]]*3)]*len(f),I[mat[0]],0.); S.lib[f'{name}{v}']=('m',m)
    for i,p in enumerate(rows): e=size*r.uniform(.65,1.35); L[i%4].append(T(tuple(p+r.normal(size=3)*[.35*size,.35*size,.10*size]),rz=r.random()*6.28,rx=r.normal()*.6,s=(e,e*r.uniform(.7,1.),e*r.uniform(.6,.95))))
    for v,t in enumerate(L): t and S.put(f'{name}{v}',t)
def along(line,step):
    """points at even steps along a line and the way to its left there"""
    q=A_(line); s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(q,axis=0),axis=1))]; u=np.linspace(0,s[-1],max(2,int(s[-1]/step)+1)); c=np.c_[np.interp(u,s,q[:,0]),np.interp(u,s,q[:,1])]; d=np.gradient(c,axis=0); d/=np.linalg.norm(d,axis=1)[:,None]; return c,np.c_[-d[:,1],d[:,0]]
MOLE=near_([(614,3),(440,150),(322,238),(262,284),(238,302)]); QUAY=near_([(251,293),(246,313),(213,345),(192,352),(168,318),(120,272),(86,243),(77,225),(80,195),(112,188),(119,190),(104,234),(150,247),(175,257),(174,268),(215,282),(240,290)]); WALLED=near_([(80,233),(108,266),(150,312),(190,350)]); BANK=near_([(75,188),(62,205),(54,225),(56,262),(78,298),(114,334),(160,364),(210,379),(236,350),(256,328)]); LAMP=near_([(208,330)])[0]
def bangpomole(at=(0.,0.),top=7.5):
    """the harbour mole: a road on a stone bank, a quay at its end behind a thick parapet, rough stones on the sea side and a white light at the corner"""
    def make(S,g,fine):
        c,n=along(MOLE,9.); o=[(-13.5,-1.),(-3.7,top),(3.7,top),(13.5,-1.)]; P=[np.c_[c+n*a,np.full(len(c),h)] for a,h in o]; side=lambda a,b:grid(g,np.stack([a,b],1),I['stackrock'],uv=np.tile(np.array([.8,.1]),(len(a),2,1)),smooth=False,rnd=0.,flip=True); side(P[0],P[1]); side(P[2],P[3]); grid(g,np.stack([P[1],P[2]],1),I['tideconcrete'],smooth=False,rnd=.5,flip=True)
        from landmarks import prism
        prism(g,QUAY,-1.,top,'tideconcrete'); w,m=along(WALLED,6.); sec=[(-1.5,0.),(-1.5,1.5),(1.5,1.5),(1.5,0.)]; grid(g,np.stack([np.c_[w+m*a,np.full(len(w),top+h)] for a,h in sec],1),I['cleanwhite'],smooth=False,rnd=.5,flip=True); [quad(g,[(*(w[e]+m[e]*a),top+h) for a,h in sec][::1 if e else -1],'cleanwhite') for e in(0,-1)]
        r=np.random.default_rng(3); R=[]
        for s in(-1,1):
            for k in range(4 if fine else 2): q,m_=along(MOLE,2.6 if fine else 6.); f=(k+.5)/(4 if fine else 2); R.append(np.c_[q+m_*(s*(4.2+9.*f)),np.full(len(q),top-.5-(top+.3)*f)])
        rubble(S,'bank',np.concatenate(R),1.5 if fine else 2.9,5); B,m_=along(BANK,2.4 if fine else 5.); B2,_=along(BANK,2.4 if fine else 5.); cn=QUAY.mean(0); inw=cn-B; inw/=np.linalg.norm(inw,axis=1)[:,None]; rows=5 if fine else 3; rubble(S,'arm',np.concatenate([np.c_[B+inw*(1.+9.5*k/rows),np.full(len(B),.1+(top-.1)*k/rows)] for k in range(rows+1)]),2.1 if fine else 3.6,6,('tideconcrete',0.,0.))
        C_,_=along(BANK,6.); i_=cn-C_; i_/=np.linalg.norm(i_,axis=1)[:,None]; grid(g,np.stack([np.c_[C_-i_*1.5,0*C_[:,0]-1.2],np.c_[C_+i_*10.,0*C_[:,0]+top-.3]],1),I['stackrock'],uv=np.tile(np.array([1.,.1]),(len(C_),2,1)),smooth=False,rnd=0.,flip=True)
        x,y=LAMP; z=top; n_=16 if fine else 8; lathe(g,[(2.4,z),(2.4,z+.8),(1.25,z+.8),(1.02,z+6.6),(1.5,z+6.9),(1.5,z+7.1),(.0,z+7.1)],n_,I['cleanwhite'],c=(x,y,0),smooth=False,rnd=.7); lathe(g,[(.62,z+7.1),(.62,z+8.2)],8,I['glass'],c=(x,y,0),smooth=False); lathe(g,[(.85,z+8.2),(.7,z+8.45),(.05,z+8.9)],n_,I['cleanwhite'],c=(x,y,0))
        if fine: a=np.linspace(0,2*np.pi,13); tube(g,np.c_[x+np.cos(a)*1.42,y+np.sin(a)*1.42,0*a+z+8.05],.03,'cleanwhite',4); [rod(g,(x+np.cos(t)*1.42,y+np.sin(t)*1.42,z+7.1),(x+np.cos(t)*1.42,y+np.sin(t)*1.42,z+8.05),.025,'cleanwhite',4) for t in a[:-1]]
    F,N=both(make); return home((F,N,[]),(*at,0.))
def farreef(red=(-108.,50.)):
    """a low reef off the shore that the sea covers at high water, with a red beacon on a round base. Round its own middle"""
    def make(S,g,fine):
        r=np.random.default_rng(8); n=34; a=np.linspace(-1,1,n); X,Y=np.meshgrid(a*138,a*88,indexing='ij'); d=np.hypot(X/126,Y/78)+.16*wave(X,Y,22.,3)+.10*wave(X,Y,9.,1); Z=np.clip(1-d,-.3,1)*4.2+.5*wave(X,Y,6.,2)*(d<1)+.35*wave(X*.3+Y,X,4.,4)*(d<1); P=np.stack([X,Y,Z-.35],2); grid(g,P,I['reefbed'],uv=np.stack([(X*.5+Y*.85)/2,np.full(X.shape,2.)],2),smooth=True,rnd=0.,flip=False)
        q=np.c_[r.uniform(-120,120,1100),r.uniform(-74,74,1100)]; i=np.round((q/[138,88]+1)/2*(n-1)).astype(int); z=P[i[:,0],i[:,1],2]; k=z>.25; rubble(S,'skerry',np.c_[q,z][k][:330],3.6,4,('reefbed',0.,2.))
        x,y=red; z=1.2; lathe(g,[(3.4,-1.),(3.2,z+2.2),(2.5,z+2.4),(2.5,z+4.),(1.3,z+4.2),(1.05,z+10.4),(1.5,z+10.7),(1.5,z+10.9),(0.,z+10.9)],14 if fine else 8,I['postred'],c=(x,y,0),smooth=False,rnd=.6); lathe(g,[(.6,z+10.9),(.6,z+12.),(.05,z+12.7)],8,I['postred'],c=(x,y,0),smooth=False,rnd=.5)
    return both(make)[0],None,[]
DECK=near_([(1030,500),(1005,515),(985,535),(970,560),(972,580),(975,595),(960,602),(948,610),(950,620),(958,632),(955,648),(946,662),(947,675),(960,687),(975,698),(985,720),(997,755),(1010,780),(1030,800),(1038,800),(1030,770),(1015,740),(1005,700),(1000,660),(1000,610),(1010,570),(1030,535),(1050,515),(1040,503)]); BASINS=[near_(q) for q in([(953,607),(975,605),(977,618),(965,625),(955,620)],[(950,672),(962,655),(977,650),(980,690),(965,688),(952,680)])]; ISLES=near_([(1014,527),(1003,548),(996,566),(992,668),(1003,706),(1012,733),(1022,764)])
TIP=near_([(632,4),(662,42),(702,100),(730,158),(764,192),(795,228)])
def seaside(at=(0.,0.),heap=()):
    """the made shore: a white terrace with two basins over the beach and the stony edge of the filled ground"""
    def make(S,g,fine):
        from landmarks import prism
        from shapely.geometry import Polygon as Q
        d=Q(DECK).buffer(0); prism(g,DECK,.5,8.,'wallpale','whitewalk')
        for k,b in enumerate(BASINS): c=b.mean(0); prism(g,c+(b-c)*1.10,7.9,8.28,'wallpale'); q=b; t,_=tri(q); g.add(np.c_[q,np.full(len(q),8.31)],[[int(i) for i in(x if np.cross(q[x[1]]-q[x[0]],q[x[2]]-q[x[0]])>0 else x[::-1])] for x in t],None,I['tileaqua'],.95-.75*k)
        r=np.random.default_rng(5)
        for p in ISLES: a=np.linspace(0,2*np.pi,11)[:-1]; e=p+np.c_[np.cos(a)*1.5,np.sin(a)*3.6]; prism(g,e,7.9,8.45,'cleanwhite','turfgrass' if 'turfgrass' in I else 'lawn')
        edge=rim_of(Q(DECK),2.4 if fine else 6.); [rod(g,(*p,8.),(*p,9.05),.03,'satinsteel',4) for p in edge[:int(len(edge)*.58)]]; tube(g,np.c_[edge[:int(len(edge)*.58)],np.full(int(len(edge)*.58),9.05)],.035,'satinsteel',4)
        [prism(g,A_(q),-1.,7.5,'stonepanel','quaypave') for q in heap]
        c,n=along(TIP,2.6 if fine else 5.5); rubble(S,'tip',np.concatenate([np.c_[c+n*(k*2.1-1.),7.2-k*1.35+0*c[:,0]] for k in range(5)]),1.5 if fine else 2.8,9,('tideconcrete',0.,0.))
    F,N=both(make); return home((F,N,[]),(*at,0.))
# roofs by the harbour, read from the satellite picture: middle, width, depth, turn, height of the eaves, roof, wall
SHEDS=[((1217,126),30.,8.,-50.,4.5,'greendk','sheetgrey'),((1073,167),19.,18.,-20.,6.5,'terracotta','wallwhite'),((1053,160),9.,16.,-20.,7.5,'cleanwhite','wallwhite'),((1037,148),11.,9.,-20.,4.,'tarpblue','wallwhite'),((897,120),16.,8.,0.,3.6,'cleanwhite','cleanwhite'),((868,153),17.,15.,35.,4.,'tarpblue','wallwhite'),((1203,37),14.,10.,10.,4.,'tileorange','wallwhite'),((1223,65),15.,9.,50.,4.,'tileorange','wallwhite'),((1245,83),19.,12.,-25.,4.5,'orangered','wallwhite'),((1262,105),13.,20.,-30.,5.,'slateblue','wallwhite'),((1177,12),14.,9.,15.,4.,'tarpblue','wallwhite'),((1235,30),11.,10.,20.,5.,'sheetgrey','wallwhite'),((1277,20),12.,10.,40.,4.5,'tileblue','wallwhite'),((1113,724),48.,9.,10.,3.6,'orangered','wallwhite'),((1130,752),44.,7.,10.,3.4,'greendk','wallwhite'),((1100,772),40.,9.,15.,3.6,'orangered','wallwhite'),((1253,884),66.,9.,17.,4.6,'reddk','cleanwhite'),((1173,750),19.,15.,15.,4.6,'reddk','wallwhite'),((1183,955),26.,24.,17.,6.,'sheetgrey','wallwhite')]
def bangpo(at=(0.,0.)):
    """sheds and cottages behind the harbour and the houses by the car park"""
    def make(S,g,fine):
        for k,(c,w,d,a,h,roof,wall) in enumerate(SHEDS):
            W=T((*near_(c)[0],7.2),rz=np.radians(a)); up=min(w,d)*.16; box(g,(0,0,h/2-1),(w,d,h+2),0,I[wall],.4+.05*(k%5),T=W); e=.5; w_,d_=w/2+e,d/2+e; f=lambda P,m:g.add(A_(P)@W[:3,:3].T+W[:3,3],[list(range(len(P)))],None,I[m],.5); f([(-w_,-d_,h),(w_,-d_,h),(w_,0,h+up),(-w_,0,h+up)],roof); f([(w_,d_,h),(-w_,d_,h),(-w_,0,h+up),(w_,0,h+up)],roof); f([(w_,-d_,h),(w_,d_,h),(w_,0,h+up)],wall); f([(-w_,d_,h),(-w_,-d_,h),(-w_,0,h+up)],wall)
            n=max(2,int(w/4.5))
            for s in(-1,1):
                for i in range(n): x=-w/2+w*(i+.5)/n; y=s*(d/2+.04); q=[(x-1.3,y,.9),(x+1.3,y,.9),(x+1.3,y,min(h-.6,2.9)),(x-1.3,y,min(h-.6,2.9))]; f(q if s<0 else q[::-1],'smokeglass')
        for c,a,w,d,fl,side in(((1313,530),-78.,30.,22.,4,'cleanwhite'),):   # the hotel behind the car park
            W=T((*near_(c)[0],7.2),rz=np.radians(a)); top=1.+3.3*fl; box(g,(0,0,top/2-1.),(w,d,top+2.),0,I['cleanwhite'],.5,T=W); box(g,(w*.27,1,top+1.3),(8,7,2.6),0,I['wallwhite'],.5,T=W); box(g,(-w/2+1.2,0,top/2),(2.6,d+.3,top+1.2),0,I[side],.5,T=W)
            for k in range(fl):
                z=1.+3.3*k
                for e_,l,o in((0,w,d/2),(90,d,w/2)):
                    R_=W@T((0,0,0),rz=np.radians(e_)); n=max(2,int((l-4.)/4.2))
                    for s in(-1,1):
                        for i in range(n): x=(i-(n-1)/2)*4.2+(1. if e_==0 else 0.); y=s*(o+.06); q=[(x-1.4,y,z),(x+1.4,y,z),(x+1.4,y,z+1.9),(x-1.4,y,z+1.9)]; g.add(A_(q if s<0 else q[::-1])@R_[:3,:3].T+R_[:3,3],[[0,1,2,3]],None,I['smokeglass'],.5)
    F,N=both(make); return home((F,N,[]),(*at,0.))
MAKE=dict(tideflat=tideflat,halmi=halmi,harabi=harabi,rustarch=rustarch,bangpomole=bangpomole,farreef=farreef,seaside=seaside,bangpo=bangpo)
