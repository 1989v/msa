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
RIDGED=reef_([(250,640),(330,590),(420,560),(520,520),(620,500),(700,500),(760,520),(810,560),(780,620),(800,670),(900,680),(1000,700),(1000,722),(900,765),(800,805),(700,842),(600,870),(480,900),(330,830),(300,720)]); WORN=reef_([(70,420),(160,390),(290,340),(330,420),(330,520),(300,560),(170,600),(90,560)]); KNOLL=reef_([(700,400),(830,386),(925,402),(930,440),(860,452),(760,446)])
def noise(seed,n=128): r=np.random.default_rng(seed); w=gaussian_filter(r.normal(size=(n,n)),1.3,mode='wrap'); return w/w.std()
_W=[noise(k) for k in range(6)]
def wave(x,y,k,i=0): return map_coordinates(_W[i],[(A_(x)/k+17*i)%128,(A_(y)/k+31*i)%128],order=1,mode='grid-wrap')
@lru_cache(1)
def field():
    """grids of 3 m: height of the flats without beds, distance across the beds, share of ridged rock, distance inside the reef"""
    from scipy.interpolate import RBFInterpolator; from scipy.sparse import coo_matrix; from scipy.sparse.linalg import lsqr
    ax,ay=np.arange(-456,457,3.),np.arange(-456,457,3.); X,Y=np.meshgrid(ax,ay,indexing='ij'); q=np.c_[X.ravel(),Y.ravel()]; Z=RBFInterpolator(TOPS[:,:2],TOPS[:,2],kernel='thin_plate_spline',smoothing=.6,neighbors=28)(q).reshape(X.shape); Z=gaussian_filter(Z,.8)
    m,D=[],[]
    for l in BEDS:
        s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(l,axis=0),axis=1))]; u=np.arange(0,s[-1],4.); p=np.c_[np.interp(u,s,l[:,0]),np.interp(u,s,l[:,1])]; d=np.gradient(p,axis=0); d/=np.linalg.norm(d,axis=1)[:,None]; m.append(p); D.append(d)
    m,D=np.concatenate(m),np.concatenate(D); k=cKDTree(m); gx,gy=np.arange(-372,61,6.),np.arange(-114,163,6.); G=np.stack(np.meshgrid(gx,gy,indexing='ij'),2); d,i=k.query(G.reshape(-1,2),k=9); w=1/(d+5.)**2.4; e=(D[i]*w[...,None]).sum(1); e/=np.linalg.norm(e,axis=1)[:,None]; n=np.c_[e[:,1],-e[:,0]].reshape(*G.shape)
    a,b=len(gx),len(gy); id_=np.arange(a*b).reshape(a,b); r,c,v,y=[],[],[],[]; t=0
    for p,o,j in((id_[:-1],id_[1:],0),(id_[:,:-1],id_[:,1:],1)):
        g=(n[:-1,:,0]+n[1:,:,0])/2 if j==0 else (n[:,:-1,1]+n[:,1:,1])/2; c0=p.size; rr=np.arange(t,t+c0); r+=[rr,rr]; c+=[p.ravel(),o.ravel()]; v+=[np.full(c0,-1/6.),np.full(c0,1/6.)]; y.append(g.ravel()); t+=c0
    r+=[np.array([t])]; c+=[np.array([0])]; v+=[np.array([1.])]; y.append(np.array([0.])); s=lsqr(coo_matrix((np.concatenate(v),(np.concatenate(r),np.concatenate(c))),shape=(t+1,a*b)).tocsr(),np.concatenate(y),iter_lim=4000)[0].reshape(a,b); s-=s.mean()
    P=points(q); ins=lambda g,f:np.where(contains_xy(Polygon(g).buffer(0),q[:,0],q[:,1]),1,-1)*distance(Polygon(g).exterior,P); sh=lambda d_,w_:np.clip(.5+d_/w_,0,1)
    R=np.maximum(ins(REEF,0),ins(NORTH,0)).reshape(X.shape); G_=gaussian_filter(sh(ins(WEED,0),30.).reshape(X.shape),1.); K=np.maximum.reduce([sh(ins(RIDGED,0),16.),.75*sh(ins(WORN,0),14.),.7*sh(ins(KNOLL,0),8.)]).reshape(X.shape)
    return dict(ax=ax,Z=Z,R=R,G=G_,K=gaussian_filter(K,.7),gx=gx,gy=gy,s=s)
def at_(G,x,y,x0=-456.,y0=-456.,d=3.): return map_coordinates(G,[(A_(x)-x0)/d,(A_(y)-y0)/d],order=1,mode='nearest')
def across(x,y): f=field(); return map_coordinates(f['s'],[(A_(x)+372)/6,(A_(y)+114)/6],order=1,mode='nearest')
@lru_cache(1)
def beds():
    """profile across the beds: place, height from 0 to 1. Each bed climbs slowly and breaks off on its seaward side"""
    r=np.random.default_rng(8); s=-170.; P=[]
    while s<170.: w=r.uniform(2.6,7.2); h=r.uniform(.35,1.) if r.random()<.72 else r.uniform(.05,.3); P+=[(s,0.),(s+w*r.uniform(.10,.22),h),(s+w*r.uniform(.40,.62),h*r.uniform(.55,.95))]; s+=w
    return A_(P)
def shape(x,y):
    """height, way across the beds, and what lies there: -1 broken shells, 0 sand, 1 stones, 2 bare rock"""
    f=field(); x,y=np.ravel(x),np.ravel(y); z=at_(f['Z'],x,y); R=at_(f['R'],x,y); K=at_(f['K'],x,y); s=across(x,y)+.9*wave(x,y,9.,0)+.35*wave(x,y,3.,1); b=beds(); h=np.interp(s,b[:,0],b[:,1]); l=np.clip(.62+.42*wave(x,y,11.,2)+.22*wave(x,y,4.,3),0.,1.25)   # a bed is broken along its run
    low=np.clip((z+.2)/1.4,.35,1.); up=K*h*l*low; z=z+.95*up-.16*K*low+np.clip(R/8,0,1)*(.10*wave(x,y,5.,4)+.05*wave(x,y,2.2,5))
    k=np.clip(.5+(R+2.2*wave(x,y,8.,1)+1.2*wave(x,y,3.,2))/7.,0,1)+np.clip(K*(.62+1.3*h*l)-.34+.26*wave(x,y,7.,3),0,1)*np.clip(R/4,0,1); k=np.maximum(k,at_(f['G'],x,y)*np.clip(.34+.42*wave(x,y,13.,5)+.22*wave(x,y,4.,0),0,1))
    d=distance(LineString(PATH),points(np.c_[x,y])); w=1.9+.5*wave(x,y,7.,4); on=np.clip((w+.8-d)/1.2,0,1); k=k*(1-on)-on; z=np.where(d<w+1,z+.08*on,z)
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
            for i,P in enumerate(rest): sheet(g,P,scatter(P.buffer(-2.),9.,40+i),rim_of(P,4.),0)
        else:
            P=B[piece]; K=field(); hard=scatter(P.buffer(-.8),2.9 if lite else 1.3,7,True); w=at_(K['K'],*hard.T); R=at_(K['R'],*hard.T); r=np.random.default_rng(3); keep=r.random(len(hard))<np.where(w>.12,1.,np.where(R>-3,.42 if not lite else .6,.10 if not lite else .25)); sheet(g,P,hard[keep],rim_of(P,4.))
            if stones: pebbles(S,P,lite,piece)
        out.append(S)
    return home((out[0],out[1],[]),(*at,0.))
def pebbles(S,P,lite,seed):
    """loose stones on the reef, the large ones seen from afar as well"""
    r=np.random.default_rng(90+seed); n=5; f=field()
    for v in range(n): m=M(); q=np.random.default_rng(v); V,t=block(q,1.,(1.,.8,.55)); m.add(V,t,[np.array([[.0,1.4]]*3)]*len(t),I['reefbed'],0.); S.lib[f'peb{v}']=('m',m)
    x0,y0,x1,y1=P.bounds; c=int(P.area/(60 if lite else 9)); q=np.c_[r.uniform(x0,x1,c),r.uniform(y0,y1,c)]; q=q[contains_xy(P,*q.T)]; z,_,k=shape(*q.T); R=at_(f['R'],*q.T); ok=(k>.55)&(z>.1)&(R>1.); q,z=q[ok],z[ok]; s=(.55 if not lite else 1.0)+1.3*r.random(len(q))**4; L=[[] for _ in range(n)]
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
def crag_(g,rows,turn,at,cell,mat,chip,tone,fresh,p=2.9,top=True,seed=3,count=20000):
    """a rock from its cross sections, its face broken into facets. chip: [size, depth] pairs; tone and fresh: what the shader is told at each point"""
    rows=A_(rows); zz=np.arange(rows[0,0],rows[-1,0]+.01,cell); R=np.c_[zz,[np.interp(zz,rows[:,0],rows[:,j]) for j in(1,2,3,4)][0],[np.interp(zz,rows[:,0],rows[:,j]) for j in(1,2,3,4)][1],[np.interp(zz,rows[:,0],rows[:,j]) for j in(1,2,3,4)][2],[np.interp(zz,rows[:,0],rows[:,j]) for j in(1,2,3,4)][3]]
    L=(rows[:,1]+rows[:,2]).max()+(rows[:,3]+rows[:,4]).max(); m=int(L*1.75/cell); a=np.linspace(0,2*np.pi,m+1); u,v,_=ringed(R,a,p); Z=np.broadcast_to(zz[:,None],u.shape); P=np.stack([u,v,Z],2); du=np.gradient(P,axis=1); dz=np.gradient(P,axis=0); N=np.cross(du,dz); N/=np.linalg.norm(N,axis=2)[...,None]+1e-9; q=P.reshape(-1,3); d=sum(chips(q,s_,seed+i*7,k,out=i!=1) for i,(s_,k) in enumerate(chip)).reshape(u.shape)*np.clip(1+Z/1.5,.35,1); d[:,-1]=d[:,0]; P=P+N*d[...,None]
    if top: c=P[-1,:-1].mean(0)+[0,0,.35]; P=np.concatenate([P,(P[-1]*.5+c*.5)[None]+[0,0,.1],np.broadcast_to(c,(1,m+1,3))+np.stack([np.cos(a),np.sin(a),0*a],1)[None]*.02])
    t=np.radians(turn); c,s=np.cos(t),np.sin(t); out=lambda P:np.stack([at[0]+P[...,0]*c-P[...,1]*s,at[1]+P[...,0]*s+P[...,1]*c,at[2]+P[...,2]],-1); W=out(P)
    def uv(v): q=v-A_(at); q=np.stack([q[:,0]*c+q[:,1]*s,-q[:,0]*s+q[:,1]*c,q[:,2]],1); return np.c_[tone(q),fresh(q)]
    facet(g,W,count,mat,uv); return P,W
def needle(m,c,o_,k,r,sp,mat='blackpine'):
    d=unit_(r.normal(size=3)); d[2]=abs(d[2]); o=c+d*sp*r.uniform(.45,1.); u=unit_(d*.8+o_); v=unit_(np.cross(u,r.normal(size=3))); k=k*r.uniform(.75,1.25)
    for w in(v,np.cross(u,v)): w=w*k*.62; e=u*k; m.add([o-e*.5-w,o+e*1.5-w,o+e*1.5+w,o-e*.5+w],[[0,1,2,3]],[[(0,0),(1,0),(1,1),(0,1)]],I[mat],.25+.75*float(r.random()))
def cliffpine(S,fine,name,v,seed=2):
    """a pine bent by the wind: the trunk leaves the rock sideways along +x, flat plates of needles sit one above another at the ends of its limbs. The size given to a copy is the reach of the tree in metres"""
    from sights import branch
    r=np.random.default_rng(seed+v*5); m=M(); t=np.linspace(0,1,7 if fine else 4); rise=(.45,.95,.15,.7)[v]; C=np.c_[t**1.1*(.62-.18*rise),.05*np.sin(t*5+v),rise*t**(.8 if v!=2 else 1.7)*.62-.04]; branch(m,C,.030*(1-t*.72)+.002,6 if fine else 4,'bark'); n=(8,9,7,8)[v]
    for i in range(n):
        f=.34+.66*(i+.5)/n; o=A_([np.interp(f,t,C[:,j]) for j in range(3)]); a=(i*2.4+r.uniform(-.5,.5)); l=(.34-.16*f)*r.uniform(.7,1.2); e=o+A_([np.cos(a)*l+.07,np.sin(a)*l*.9,.05+.05*r.random()]); branch(m,[o,(o+e)/2+[0,0,.018],e],[.011,.008,.004],5 if fine else 3,'bark'); w=r.uniform(.12,.17)*(1.15 if i==n-1 else 1.)
        for _ in range(int((62 if fine else 10)*(w/.15)**2)): b=r.uniform(0,6.283); k=np.sqrt(r.random()); needle(m,e+[np.cos(b)*k*w*1.25,np.sin(b)*k*w,.030*(1-k*k)*r.random()],A_([np.cos(b)*.45,np.sin(b)*.45,.75]),.036 if fine else .080,r,A_([.010,.010,.006]))
    S.lib[name]=('m',m)
# reach of the small rock at each height over its foot: towards the land, towards the sea, north, south. Axis points to the land; long side from the picture taken on its north side, short side from the beach
SMALL=[(-1.2,18.2,18.6,9.2,9.6),(0.,17.6,17.9,8.0,8.6),(1.2,16.9,17.2,7.0,7.5),(2.4,16.5,16.9,6.5,7.0),(5.,16.3,16.5,6.3,6.6),(8.,15.9,14.8,6.0,6.3),(9.6,15.0,12.2,5.6,6.1),(11.6,13.6,9.6,4.8,5.9),(13.4,12.2,6.6,3.5,5.5),(15.2,10.7,3.4,2.0,4.9),(16.6,9.0,.6,.6,4.3),(17.8,7.4,-1.2,-.7,3.8),(18.8,5.8,-2.4,-1.6,3.3),(19.3,5.0,-3.2,-2.0,2.9)]
SAT=(-98.2,6.6,2.9); SAX=19.6   # middle of its foot, heading of its long axis
def facet(g,P,count,mat,uv,loop=True):
    """a finely broken face drawn with few triangles: flat parts grow together and the edges between them stay sharp. uv: what the shader is told, asked at each corner that is left"""
    import fast_simplification as fs
    a,b,_=P.shape; n=b-1 if loop else b; V=P[:,:n].reshape(-1,3); i,j=np.meshgrid(np.arange(a-1),np.arange(b-1),indexing='ij'); k=lambda u,v:(u*n+(v%n if loop else v)).ravel(); q=np.c_[k(i,j),k(i,j+1),k(i+1,j+1),k(i+1,j)]; F=np.r_[q[:,[0,1,2]],q[:,[0,2,3]]]; c=V.mean(0); x=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]); ok=np.linalg.norm(x,axis=1)>1e-7; F=F[ok]
    v,f=fs.simplify((V-c).astype(np.float32),F.astype(np.int32),max(0.,1-count/len(F)),agg=3); v=v.astype(float)+c; x=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]); f=f[np.linalg.norm(x,axis=1)>1e-6]; U=uv(v); g.add(v,f.tolist(),U[f],I[mat],0.,False)
def onrock(W,P,z,side):
    """the point of a rock face at a height and a heading round its middle, in the turned axes"""
    i=int(np.abs(P[:,0,2]-z).argmin()); a=np.degrees(np.arctan2(P[i,:,1]-P[i,:,1].mean(),P[i,:,0]-P[i,:,0].mean())); j=int(np.abs((a-side+180)%360-180).argmin()); return W[i,j]
def halmi():
    """the small rock: ochre stone broken into blocks, black and worn where the tide reaches it, pines on its seaward shoulder and a fan of fallen stones on its north side"""
    out=[]
    for fine in(0,1):
        S=H.Scene(); g=S.g('b'); tone=lambda P:np.clip(.16+.5*np.exp(-((P[...,0]+6)/5.)**2-((P[...,2]-6)/4.)**2)*(P[...,1]>0),0,1); fresh=lambda P:np.clip(1.35*np.exp(-((P[...,0]-3.5+.55*(P[...,2]-14))/2.8)**2)*(P[...,1]>-1.5)*np.clip((P[...,2]-5)/3,0,1)*np.clip((17.5-P[...,2])/3,0,1)+.06,0,1)
        P,W=crag_(g,SMALL,SAX,SAT,.20 if fine else .5,'stackrock',[(5.0,.62),(2.3,.85)]+([(1.05,.85)] if fine else []),tone,fresh,p=3.1,seed=11,count=7500 if fine else 1500)
        t=np.radians(SAX); ex,ey=A_([np.cos(t),np.sin(t),0]),A_([-np.sin(t),np.cos(t),0]); o=A_(SAT); r=np.random.default_rng(5)
        # the boulder that sits on the ridge towards the sea
        for c,s_,k in((o+ex*-5.6+ey*.4+[0,0,14.9],(2.3,1.9,2.9),1),(o+ex*-3.3+ey*.6+[0,0,15.2],(1.7,1.6,1.5),4)): V,f=block(np.random.default_rng(k),1.,(1.,.9,.9)); g.add(V*A_(s_)+c,f,[np.array([[.2,.2]]*3)]*len(f),I['stackrock'],0.)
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
        for v,z,side,out_,len_ in((1,18.2,-60,-75,7.6),(1,18.6,20,40,5.6),(0,16.4,-80,-95,8.6),(2,14.2,-75,-100,7.4),(0,17.6,-130,-120,7.2),(2,11.6,-65,-85,6.6),(3,15.4,-35,-50,6.0),(0,12.4,62,75,5.6),(0,8.6,172,178,8.4),(3,15.6,150,120,3.8),(2,9.2,-88,-110,5.2)):
            p=onrock(W,P,z,side); X[v].append(T(tuple(p-[0,0,.1]),rz=np.radians(out_+SAX),s=(len_,len_,len_)))
        for v,t_ in enumerate(X): t_ and S.put(f'cp{v}',t_)
        for v in range(3):
            mm=M(); q=np.random.default_rng(70+v); [needle(mm,q.normal(size=3)*[.34,.34,.18],A_([0,0,.9]),.20 if fine else .34,q,A_([.05,.05,.03]),'boxsprig') for _ in range(46 if fine else 9)]; S.lib[f'tuft{v}']=('m',mm)
        S.put('tuft0',[T(tuple(onrock(W,P,z,b)),rz=i*1.1,s=(s_,)*3) for i,(z,b,s_) in enumerate(((4.6,-28,1.5),(4.1,-20,1.2),(9.,-5,1.1),(11.2,12,1.2),(12.8,-10,1.),(7.6,5,.9),(13.6,70,1.1),(10.,90,1.),(6.2,-60,1.1),(11.,-120,1.2)))]); S.put('tuft1',[T(tuple(onrock(W,P,z,b)),rz=i*.7,s=(s_,)*3) for i,(z,b,s_) in enumerate(((5.,-35,1.3),(10.4,-15,1.),(14.6,40,1.1),(15.6,10,.9),(8.8,-45,1.),(12.,140,1.1)))])
        out.append(S)
    return home((out[0],out[1],[pt('halmi',SAT[0]+3.4,SAT[1]-1.3,24.)]),(SAT[0],SAT[1],0.))
# foot of the large rock, read from the reef picture and moved back by the lean of that picture
BIG=reef_([(343,478),(350,440),(368,402),(398,384),(440,378),(482,390),(516,406),(540,434),(552,462),(545,488),(520,506),(494,520),(460,528),(424,522),(404,530),(374,514),(352,500)]); BAT=(-223.,58.4,2.9)
def dome(x,y):
    """height of the large rock's own ground over its foot, under the wood"""
    c=A_(BAT[:2]); d=np.hypot(A_(x)-c[0]-1.5,(A_(y)-c[1]+.5)*1.06); return np.interp(d,[0,4,9,14,19,23.5,27.5],[24.8,24.2,21.4,16.8,11.4,7.2,5.2])
def harabi():
    """the large rock: grey stone with upright joints at its foot, a patch of ochre on the landward side and a wood that covers the rest down to the cliff"""
    from shapely.geometry import LinearRing
    out=[]; P=Polygon(BIG).buffer(0); e=LinearRing(BIG)
    for fine in(0,1):
        S=H.Scene(); g=S.g('b'); cell=.24 if fine else .7; n=int(e.length/cell); q=np.array([e.interpolate(i/n,normalized=True).coords[0] for i in range(n)]); q=np.r_[q,q[:1]]; w=max(1,int(4/cell)); pad=np.r_[q[-1-w:-1],q,q[1:w+1]]; q=np.array([np.convolve(pad[:,j],np.ones(2*w+1)/(2*w+1),'valid') for j in(0,1)]).T; c=A_(BAT[:2]); o=q-c; rho=np.hypot(*o.T); o/=rho[:,None]; ang=np.degrees(np.arctan2(o[:,1],o[:,0])); gz=shape(*q.T)[0]
        high=np.interp(ang,[-180,-140,-95,-55,-20,10,35,70,110,150,180],[6.2,5.0,5.4,6.6,5.2,4.4,7.0,7.6,6.6,6.4,6.2])+.7*wave(q[:,0],q[:,1],5.,1)   # the cliff under the wood, by heading
        prof=[(-1.2,1.0),(0.,.55),(.10,.15),(.35,.0),(.65,-.35),(.90,-.75),(1.,-1.5)] if 0 else [(v,np.interp(v,[-.25,0,.10,.35,.65,.90,1.],[1.1,.55,.15,.0,-.35,-.75,-1.5])) for v in np.r_[-.25,np.linspace(0,1,27)]]
        R_=np.stack([np.c_[q+o*out_,BAT[2]+np.where(f<0,f*5,f*high)+(gz-BAT[2])*np.clip(1-f,0,1)] for f,out_ in prof]); k=R_.reshape(-1,3); d=sum(chips(k*[1,1,.45],s_,20+i,a,out=i!=1) for i,(s_,a) in enumerate([(4.6,.8),(1.9,1.)]+([(.95,.85)] if fine else []))).reshape(R_.shape[:2]); d[:,-1]=d[:,0]; R_=R_+np.r_[o.T,[0*rho]].T[None]*d[...,None]; rust=np.exp(-((ang-6)/15.)**2)
        def uv(v): b=np.degrees(np.arctan2(v[:,1]-c[1],v[:,0]-c[0])); k=np.exp(-((b-6)/15.)**2); return np.c_[np.clip(1.-1.3*k,0,1),np.clip(.10+.5*k,0,1)]
        facet(g,R_,8500 if fine else 1700,'stackrock',uv)
        # the ground under the trees
        m=9 if fine else 5; U=[]; keep=np.r_[np.arange(0,len(q)-1,4),len(q)-1]
        for i in range(m+1): f=i/m; xy=R_[-1,:,:2]*(1-f)+c*f; z=BAT[2]+dome(*xy.T); z=np.where(i==0,R_[-1,:,2],np.maximum(z,0)+.5*wave(xy[:,0],xy[:,1],4.,2)*(f<.95)); U.append(np.c_[xy,z])
        grid(g,np.stack(U)[:,keep],I['duff'],smooth=True,rnd=.4,flip=True)
        # bushes hang over the top of the cliff
        for v in range(3):
            mm=M(); r=np.random.default_rng(80+v); [needle(mm,unit_(r.normal(size=3))*[1.,1.,.62]*r.random()**.4,unit_(r.normal(size=3))*.5+[0,0,.5],.24 if fine else .48,r,A_([.05,.05,.03]),'boxsprig') for _ in range(150 if fine else 22)]; S.lib[f'bush{v}']=('m',mm)
        r=np.random.default_rng(9); X=[[] for _ in range(3)]
        for i in range(0,len(q)-1,int(1.9/cell)):
            for back in(.2,2.6,5.2): p=R_[-1,i,:2]-o[i]*(back+r.uniform(-.6,.6)); s_=r.uniform(1.2,2.1)*(1.15 if back>1 else 1.); z=BAT[2]+float(dome(*p)) if back>1 else R_[-1,i,2]; r.random()<.9 and X[r.integers(3)].append(T((p[0]+r.normal()*.4,p[1]+r.normal()*.4,z+.35*s_),rz=r.random()*6.28,s=(s_,s_,s_*r.uniform(.8,1.1))))
        for v,t_ in enumerate(X): S.put(f'bush{v}',t_)
        # blocks standing free at the seaward end of the cliff
        for v in range(4): mm=M(); V,f=block(np.random.default_rng(60+v),1.,(.8,.7,1.)); mm.add(V,f,[np.array([[.95,.12]]*3)]*len(f),I['stackrock'],0.); S.lib[f'slab{v}']=('m',mm)
        L=[[] for _ in range(4)]; r=np.random.default_rng(12)
        for i in range(150 if fine else 60):
            b=np.radians(r.normal(-118,26) if i%3 else r.uniform(0,360)); d=27.+(r.random()**1.6)*(17. if i%3 else 7.); p=c+[np.cos(b)*d*1.08,np.sin(b)*d*.96]; s_=r.uniform(1.1,3.3)*np.interp(d,[27,44],[1.15,.55]); L[i%4].append(T((*p,float(shape(*p)[0][0])+.22*s_),rz=np.radians(20)+r.normal()*.3,rx=.25+r.normal()*.18,s=(s_*.9,s_*.7,s_*r.uniform(.7,1.25))))
        for v,t_ in enumerate(L): S.put(f'slab{v}',t_)
        for v in range(4): cliffpine(S,fine,f'cp{v}',v)
        X=[[] for _ in range(4)]; r=np.random.default_rng(21)   # pines that reach out of the wood
        for b,d,z_,l in((-20,10,2.,8.),(-60,13,1.5,8.5),(-100,12,2.,9.),(-140,13,1.5,8.),(30,12,1.5,8.),(75,13,1.5,8.5),(120,13,1.,8.),(165,13,1.5,8.),(-35,19,1.,7.5),(-78,19,1.,7.5),(-5,18,1.,7.5),(-120,20,.5,7.),(50,20,.5,7.),(100,20,.5,7.),(200,19,.5,7.),(10,4,4.,8.),(130,4,4.5,8.),(250,5,4.,8.)): l=l*1.2; z_=.4*z_; p=c+[np.cos(np.radians(b))*d+1.5,np.sin(np.radians(b))*d-.5]; X[r.integers(2)*1 if d<15 else 3].append(T((*p,BAT[2]+float(dome(*p))+z_),rz=np.radians(b)+r.normal()*.3,s=(l,)*3))
        for v,t_ in enumerate(X): t_ and S.put(f'cp{v}',t_)
        out.append(S)
    return home((out[0],out[1],[pt('harabi',BAT[0],BAT[1],35.)]),(BAT[0],BAT[1],0.))
MAKE=dict(tideflat=tideflat,halmi=halmi,harabi=harabi)
