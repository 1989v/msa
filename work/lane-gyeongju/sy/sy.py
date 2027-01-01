"""region and site files of the garden: python sy.py (run in scripts/diorama)"""
import sys,os,json,numpy as np; sys.path[:0]=['.',os.path.dirname(os.path.abspath(__file__))]
import land; from shapely.geometry import Polygon,Point,LineString; from shapely.ops import unary_union
from scipy.sparse import lil_matrix; from scipy.sparse.linalg import lsqr
SID='tour-2815446'; LAT,LON,RA=36.0954,128.6872,600.; r2=lambda q:[[round(float(v),2) for v in p] for p in q]; rg=np.random.default_rng(11); A_=np.array
hz=land.Relief(LAT,LON,RA,hill=True); T_=lambda x,y:float(hz.at(float(x),float(y))); n=101; ax=np.linspace(-RA,RA,n)
def fr(o,a):   # local metres of a maker to the metres of the region
    c,s=np.cos(np.radians(a)),np.sin(np.radians(a)); return lambda x,y:(o[0]+c*x-s*y,o[1]+s*x+c*y)
ccw=lambda q:A_(q)[::-1] if sum(a[0]*b[1]-a[1]*b[0] for a,b in zip(q,np.roll(q,-1,0)))<0 else A_(q)
face=lambda d:np.degrees(np.arctan2(d[0],-d[1]))
# ---- the places of the buildings: middle, turn, height of their zero
SO=(11.3,-335.5); SA=75.5; SZ=40.8; so=fr(SO,SA); i_=lambda x,y:so(30.5-(x-967)*.0792,-3.17+(y-384)*.0805)
DO=(-94.,-396.); DA=face((np.cos(np.radians(212)),np.sin(np.radians(212)))); DZ=16.4
HO=(-5.,-58.); HA=41.-90.; ho=fr(HO,HA); HZ=11.3
PO=(214.,273.); PA=22.; po=fr(PO,PA); PZ=22.55; PW=22.05
MO=(209.,508.5); MZ=58.5; WZ=23.0   # court; water of the pond under the long wall
GO=(92.,501.3); GA=180.; go=fr(GO,GA); GZ=54.5; NW=53.9; RO=(104.6,528.7); RT=-28.
YO=(158.7,416.3); YA=12.5; yo=fr(YO,YA); YZ=37.2
# ---- ground
tg=[]; t=lambda x,y,z,w=2.:tg.append((x,y,z,w))
for x,y,z in((30,0,-5.7),(36,0,-5.7),(36,8,-5.8),(36,-7,-5.9),(30,-9,-6.1),(22,-7,-6.4),(12,-7,-7.4),(2,-7,-8.6),(-8,-7,-9.8),(-18,-7,-11.2),(-25,-7,-12.4),(22,-16,-7.6),(8,-16,-9.4),(-8,-16,-11.6),(-22,-16,-13.8),(-27,0,-12.0),(-27,6,-11.6),(-34,0,-13.8),(-42,0,-16.8),(26,9,-5.9),(20,14,-6.6),(12,19,-7.8),(4,26,-9.6),(-4,28,-10.9),(-10,24,-11.4),(-20,12,-11.7),(-30,14,-14.),(-20,24,-13.8),(4,34,-12.),(16,28,-9.4),(44,10,-5.5),(50,-10,-5.5),(60,-9,-5.4),(70,-3,-5.3),(80,6,-5.7),(86,8,-5.3),(72,12,-5.5),(64,16,-5.7),(56,18,-6.2),(46,18,-6.3),(38,18,-6.5),(50,24,-7.2),(64,-16,-6.8),(48,-18,-7.2)): t(*so(x,y),SZ+z,3.)
for k in range(13): t(*so(-11.5+1.5*k/12,2.7+12.3*k/12),SZ-10.62,7.); t(*so(-13.5+1.5*k/12,2.7+12.3*k/12),SZ-10.7,4.)
for a in range(0,360,30): t(DO[0]+7*np.cos(np.radians(a)),DO[1]+7*np.sin(np.radians(a)),DZ-.1,3.); t(DO[0]+15*np.cos(np.radians(a)),DO[1]+15*np.sin(np.radians(a)),DZ-.9 if 150<a<280 else DZ-1.6,1.5)
t(*DO,DZ,4.)
for d in(24,34,46): t(DO[0]+d*np.cos(np.radians(225)),DO[1]+d*np.sin(np.radians(225)),DZ-1.2-.10*(d-15),1.5)
for x,y,z in((0,1,-.1),(-3,2,-.1),(3,2,-.1),(-5,8,.5),(5,8,.5),(-5,16,1.9),(5,16,1.9),(-5,26,4.0),(5,26,4.0),(-5,36,4.5),(5,36,4.5),(0,43,4.6),(0,50,4.7),(0,-4,-1.6),(0,-10,-5.),(-8,-4,-2.2),(8,-4,-2.2),(0,-18,-9.)): t(*ho(x,y),HZ+z,3.)
POND=dict(sadam=[po(-17,-4.1),po(13.5,-4.1),po(22,-1),(250,281.5),(262,281),(274,289),(287,302),(296,300),(293,288),(279,276),(262,265),(246,255),(229,249),(212,248),(201,254),(196,262)],wall=[(144.5,-2.55),(177.5,2.3),(179,13),(173,27),(164,38),(153,41),(146,29),(142.5,12)],lower=[(-148,-3),(-144,6),(-136,10.5),(-128,10.5),(-122,6),(-120,-1),(-125,-9),(-134,-12),(-143,-10)],upper=[(-87,39),(-78,37),(-69,41),(-65,50),(-67,61),(-76,68),(-87,67),(-92,59),(-91,51)],yuwon=[(147,381),(146.5,387),(150,393.5),(155,394.5),(160.5,390),(160,383),(155,378.5)],yard=[(166.4,420.),(169.6,418.6),(172.4,414),(171.6,408),(167.8,404.8),(164.8,406.8),(164.2,411),(165.4,415)],nammyeong=[(109,518.4),(100.5,520.6),(94,521),(85,522.6),(80.5,525),(81,531),(84.5,537.5),(87.5,542),(90,542),(100.5,539.6),(109.6,535.2),(116.5,531.6),(120.5,528),(124,523),(122.5,518.5),(117.5,516.4),(113,516.9)],small=[(162,-27),(168,-22),(175,-25),(174,-31),(166,-33)])
def soft(P,keep=0,n=2):   # rounded outline; the first corners stay when a building stands on that edge
    P=[A_(p,float) for p in P]
    for _ in range(n):
        o=P[:1] if keep else []; N=len(P)
        for i in range(N):
            a,b=P[i],P[(i+1)%N]
            if keep and i<1: o.append(b); continue
            if keep and i==1: o+=[a*.3+b*.7]; continue
            if keep and i==N-1: o+=[a*.7+b*.3]; continue
            o+=[a*.75+b*.25,a*.25+b*.75]
        P=o
    return [tuple(p) for p in P]
POND={k:soft(q,k in('sadam','wall')) for k,q in POND.items()}
LEVEL=dict(sadam=PW,wall=WZ,lower=-22.9,upper=-13.9,yuwon=35.2,yard=35.25,nammyeong=NW,small=20.6)
for k,q in POND.items():
    P=Polygon(q)
    for d in(1.5,6.):
        for p in P.buffer(d).exterior.segmentize(5.).coords[:-1]: t(*p,LEVEL[k]+.45+(.35 if d>2 else 0),2. if d<2 else 1.2)
for x,y in((-15,0),(-5,0),(5,0),(15,0),(-15,5),(0,5),(15,5),(-10,9),(8,9)): t(*po(x,y),PZ-.25,2.5)
for x in np.linspace(140,180,9): t(x,-3+(x-143)*.147-3.,WZ-1.2,2.); t(x,-3+(x-143)*.147-9.,WZ-2.3,1.5)
for x,d in((-38,3.6),(-28,4.),(-20,3.8),(-12,3.2),(-4,2.6),(4,2.),(12,1.4)): t(MO[0]+x,MO[1]-14.5,MZ-d,3.); t(MO[0]+x,MO[1]-22,MZ-d-1.2,2.)
for x in(-34,-26,-18): t(MO[0]+x,MO[1]-3,MZ-.1,3.); t(MO[0]+x,MO[1]+6,MZ,2.)
for x in(-16,-8,0,8,16):
    for y in(11.5,16,24,32): t(MO[0]+x,MO[1]+y,MZ-(y-16)*.05 if y>16 else MZ,2.5)
for y in(-8,0,8):
    for x in(-17,-13,13,17): t(MO[0]+x,MO[1]+y,MZ,2.5)
for x in np.linspace(-20,22,8):
    for y in(-8,-3,3,8): t(*go(x,y),GZ,2.)
for x,y,z in((-4,5,36.75),(1,5,36.75),(5,5.4,36.6),(-8.5,4.5,36.8),(-4,9,37.5),(2,9,37.5),(7,9,37.3),(-9,0,36.5),(-12,-3,36.4),(-12,4,36.6),(-6,-6.5,35.7),(0,-6.8,35.6),(5,-6.8,35.5),(-12,-9,36.),(0,-12,35.5),(-6,-13,35.6),(-3,0,36.3),(3,0,36.3)): t(*yo(x,y),z,2.5)
for x,y,z in((195,390,39.5),(203,384,41.5),(190,375,38.8),(186,365,37.2),(184,381,37.6),(200,372,40.5),(210,392,41.),(206,402,39.5),(188,400,37.),(193,409,37.),(200,358,38.),(214,380,41.),(213,366,38.5),(178,396,36.2),(174,380,35.9),(172,366,35.6),(204,412,38.2),(226,380,37.),(224,398,38.)): t(x,y,z,1.6)
t(176,418,37.3,1.5); t(182,414,36.8,1.); t(177,430,38.4,1.); t(163,437,40.6,1.); t(170,438,40.2,1.)
for c,z in(((43,416),56.8),((-14,430),64.9),((259,287),22.9),((132,512),54.6)):
    for a in range(0,360,60): t(c[0]+5*np.cos(np.radians(a)),c[1]+5*np.sin(np.radians(a)),z,1.5)
X,Y=np.meshgrid(ax,ax,indexing='ij'); Z=A_([[T_(x,y) for y in ax] for x in ax]); idx=lambda i,j:i*n+j; M=lil_matrix((len(tg)+n*n+(n-1)*n*2,n*n)); b=np.zeros(M.shape[0]); k=0; near=np.zeros((n,n),bool)
for x,y,z,w in tg:
    i,j=int((x+RA)//12),int((y+RA)//12); u,v=(x+RA)/12-i,(y+RA)/12-j; near[max(i-2,0):i+4,max(j-2,0):j+4]=True
    for a_,b_,q in[(i,j,1-max(u,v)),(i+1,j+1,min(u,v)),((i+1,j,u-v) if u>=v else (i,j+1,v-u))]: M[k,idx(a_,b_)]+=w*q
    b[k]=w*z; k+=1
for i in range(n):
    for j in range(n):
        M[k,idx(i,j)]=.12 if near[i,j] else 2.; b[k]=(.12 if near[i,j] else 2.)*Z[i,j]; k+=1
for i in range(n):
    for j in range(n):   # between two corners the change follows the surface model
        for a_,b_ in((i+1,j),(i,j+1)):
            if a_<n and b_<n: M[k,idx(a_,b_)]=.18; M[k,idx(i,j)]=-.18; b[k]=.18*(Z[a_,b_]-Z[i,j]); k+=1
sol=lsqr(M.tocsr()[:k],b[:k],atol=1e-9,btol=1e-9,iter_lim=4000,x0=Z.ravel())[0].reshape(n,n); PIN={}
for i in range(n):
    for j in range(n):
        if abs(sol[i,j]-Z[i,j])>.2: PIN[round(float(ax[i]),1),round(float(ax[j]),1)]=round(float(sol[i,j]),2)
for a in range(-588,589,12):
    for f in(lambda u,v:(u,v),lambda u,v:(u,-v),lambda u,v:(v,u),lambda u,v:(-v,u)):
        rim=max(T_(*f(float(np.clip(a+d,-599,599)),599.9)) for d in(-12,-6,0,6,12)); p=f(float(a),588.)
        if T_(*p)<rim-.1: PIN[p]=max(PIN.get(p,-9e9),round(rim+.1,2)); q=f(float(a),576.); w_=T_(*q); w_<rim-3 and PIN.setdefault(q,round(w_+(rim-3-w_)*.6,2))
CORNER=Polygon([(-660,-550),(-540,-550),(-470,-600),(-470,-660),(-660,-660)]); PINS=[[*p,z] for p,z in PIN.items() if not CORNER.buffer(12).contains(Point(*p[:2]))]; hz.settle(pins=PINS); H=lambda x,y:float(hz.at(float(x),float(y)))
bad=[(round(x),round(y),round(z,1),round(H(x,y)-z,2)) for x,y,z,w in tg if abs(H(x,y)-z)>.9]; print('pins',len(PINS),'off',len(bad),'of',len(tg),bad[:24])
works=[]
def W(id,name,make,p,turn=0.,z=None,**k): works.append({a:b for a,b in dict(id=id,name=name,make=make,at=[round(float(v),2) for v in p],turn=round(float(turn)-90,1),clear=False,keep=.5,z=z if z is None else round(float(z),2),**k).items() if b is not None})
# ---- buildings
W('sy-soyoheon','소요헌','forkhouse',SO,SA,SZ,r=90.); W('sy-sodae','소대','leantower',DO,DA,DZ,r=12.); W('sy-hyeonam','현암','steelhouse',HO,HA,HZ,r=46.)
WS=[([(-126,6),(-117.4,12.4)],['ww']),([(-116.2,13.6),(-113.6,18.6),(-107.2,20.2)],['lw','wl']),([(-108.,21.6),(-109.,30.2),(-101.6,32.2)],['wl','lw']),([(-100.8,33.2),(-96,40.),(-90,47)],['lw','ww'])]; wc=(-108.,26.); wz=-18.; runs=[]; fz=lambda p:max(H(*p)+.75,np.interp(p[1],[6,47],[-21.4,-13.0]))
for P,K in WS: runs.append([[[round(x-wc[0],2),round(y-wc[1],2),round(fz((x,y))-wz,2)] for x,y in P],K])
W('sy-wasa','와사','steelway',wc,0.,wz,r=30.,args=dict(runs=runs,deck=[[*runs[0][0][0],float(round(np.degrees(np.arctan2(-6.4,-8.6)),1)),5.2]],tower=[round(-102.6-wc[0],2),round(6.5-wc[1],2),round(H(-102.6,6.5)-wz,2),25.,6.6]))
W('sy-myeongjeong','명정','sunkcourt',MO,0.,MZ,r=17.); W('sy-sadam','사담','pondhall',PO,PA,PZ,r=20.); W('sy-josa','조사','birdtower',(259,287),12.,H(259,287),r=6.)
W('sy-naesim','내심낙원','foldchapel',(43,416),20.,H(43,416)-.05,r=9.); W('sy-cheomdan','첨단','slabcube',(-14,430),15.,H(-14,430)-.05,r=8.)
W('sy-yuwon','유원','yuwon',YO,YA,YZ,r=12.); W('sy-gaga','가가빈빈','glasscafe',GO,GA,GZ,r=22.); W('sy-raft','','raft',RO,RT,NW,r=12.); W('sy-nammyeong','남명','foldframe',(134,513),-62.,H(134,513)-.02,r=13.)
# ---- walls: the long wall over the pond, strips of steel that hold the slopes of the garden
def walls(id,rows,c,**k): W(id,'',"gardenwalls",c,0.,0.,r=float(np.ceil(max(np.hypot(p[0]-c[0],p[1]-c[1]) for *_,P in rows for p in P)+1)),args=dict(rows=[[m,t_,[[round(x-c[0],2),round(y-c[1],2),round(f,2),round(h,2)] for x,y,f,h in P]] for m,t_,P in rows]),**k)
walls('sy-wall',[['boardcast',.42,[(143,-3.,18.,WZ+3.55),(177.6,2.1,18.,WZ+3.55)]],['boardcast',.42,[(143,-3.,18.,WZ+2.6),(144.6,-14.6,18.,WZ+2.6),(153.6,-13.4,18.,WZ+2.6),(152.2,-2.,18.,WZ+2.6)]],['boardcast',.3,[(177.6,2.1,18.,WZ+2.2),(184,4.,18.,WZ+1.4),(190,8.,18.,WZ+.9)]]],(162,-3.))
walls('sy-yard',[['fieldstone',.5,[(x,y,H(x,y)-.5,H(x,y)+1.05) for x,y in((146.6,417.6),(143.2,419.3),(139.6,420.2),(135.4,420.)) ]]],(141,419))
walls('sy-slabs',[['concrete',2.5,[(90.9,543.1,53.2,NW+.85),(99.2,540.1,53.2,NW+.85)]],*[['concrete',.55,[(x,y,H(x,y)-.3,H(x,y)+.42),(x+1.15*np.cos(a),y+1.15*np.sin(a),H(x,y)-.3,H(x,y)+.42)]] for x,y,a in((109.4,538.9,.4),(111.6,538.,.4),(114.2,539.2,.4),(116.1,538.4,.4),(115.4,540.6,.4))]],(104,540))
def strips(C,N,seed,keep,Lr=(9,24)):   # along the contour, at the spots that are left free
    r=np.random.default_rng(seed); out=[]; tree=[]; tries=0
    while len(out)<N and tries<4000:
        tries+=1; c=A_([r.uniform(C[0],C[1]),r.uniform(C[2],C[3])]); gx,gy=(H(c[0]+6,c[1])-H(c[0]-6,c[1]))/12,(H(c[0],c[1]+6)-H(c[0],c[1]-6))/12; g=np.hypot(gx,gy)
        if g<.03: continue
        d=A_([-gy,gx])/g; L=r.uniform(*Lr); l=LineString([c-d*L/2,c+d*L/2])
        if not keep(l) or any(l.distance(o)<7.5 for o in out): continue
        out.append(l); up=A_([gx,gy])/g; m=int(L//7)+1
        for i in range(m): p=c+d*(L*((i+.5)/m-.5)+r.uniform(-1,1))+up*r.uniform(2.6,4.6); tree.append((*p,r.uniform(.46,.72)))
        if r.random()<.5: p=c+d*r.uniform(-.4,.4)*L-up*r.uniform(3.,5.); tree.append((*p,r.uniform(.4,.66)))
    return out,tree
water=unary_union([Polygon(q).buffer(2.5) for q in POND.values()]); ROAD={k:LineString(v) for k,v in dict(
 binari=[(-370,-515),(-335,-478),(-300,-435),(-240,-380),(-180,-330),(-138,-282),(-100,-240),(-58,-198),(-20,-160),(14,-134),(50,-110),(104,-74),(155,-32)],
 simji=[(-88,-388),(-88,-340),(-66,-302),(-40,-265),(-20,-228),(0,-195),(28,-154),(60,-115),(92,-86),(125,-62)],
 choharu=[(26,-256),(28,-215),(55,-196),(90,-180),(101,-160),(105,-140),(113,-118),(125,-98),(140,-87),(155,-80),(161,-60),(158,-40)],
 loop=[(34,-252),(44,-290),(46,-326),(36,-358),(2,-374),(-40,-380),(-80,-386)],
 north=[(155,-32),(138,-22),(128,-8),(116,20),(108,50),(104,86),(112,124),(124,152),(150,186),(176,214),(196,238)],
 west=[(-90,-28),(-62,-4),(-40,15),(-41,32),(-38,48),(0,74),(40,100),(50,130),(78,158),(120,180)],
 service=[(-200,-120),(-150,-76),(-118,-44),(-90,-28)],
 east=[(155,-32),(190,-45),(186,-88),(170,-130),(176,-178),(185,-225),(175,-260)],
 top=[(196,238),(190,262),(190,292),(200,320),(208,342),(202,358),(195,372),(194,380),(196,392),(204,408),(214,419),(232,428),(246,440)],
 top5=[(246,440),(225,440),(205,447),(182,452),(160,455),(138,456),(118,462),(112,488)],
 gaga=[(125,504.5),(113.7,506.6),(104,510.5),(95,511.6),(86,513.6),(72,517.5),(58,512)],
 yu1=[(160,405),(168,401.5),(172,390),(177,385),(193,379)],
 yu2=[(143.5,411),(132,412),(120,410),(106,402),(112,396),(121,386),(122,352)],
 top2=[(122,500),(112,488),(84,484),(62,470),(48,446),(40,426),(18,420),(-8,420)],
 top3=[(122,500),(150,497),(180,492),(202,486)],
 top4=[(262,300),(282,330),(280,372),(262,410),(246,444),(240,480),(226,500)],
 pond=[(196,238),(222,240),(252,248),(278,264),(296,282)],
 hyeon=[(28,-22),(40,-10),(33,2),(6,8),(-20,10),(-40,15)]).items()}
roads=unary_union([v.buffer(3.) for v in ROAD.values()]); ok=lambda l:not l.intersects(water) and not l.intersects(roads)
st1,tr1=strips((112,216,44,132),24,4,ok); st2,tr2=strips((182,216,-8,44),5,6,ok,(8,15)); st3,tr3=strips((60,112,-10,50),0,7,ok)
def steel(l,z0=.75,z1=1.05): c=A_(l.coords); q=[c[0]+(c[1]-c[0])*u for u in np.linspace(0,1,max(2,int(l.length//6)+1))]; top=max(H(*p) for p in q)+.55; return ['weathersteel',.05,[(*p,H(*p)-.5,max(top,H(*p)+.35)) for p in q]]
walls('sy-strips',[steel(l) for l in st1+st2],(164,70))
# ---- entrance
ec=A_([-380.,-520.]); ez=H(*ec); q=lambda x,y,d=.04:[round(x,2),round(y,2),round(H(ec[0]+x,ec[1]+y)+d-ez,2)]; dv=A_([70,80])/np.hypot(70,80); nv=A_([-dv[1],dv[0]]); sl=[]
for i in range(-3,6):
    for j in range(-2,2): a=dv*i*6.+nv*j*4.6; sl.append([q(*(a+dv*u+nv*v)) for u,v in((.03,.03),(5.97,.03),(5.97,4.57),(.03,4.57))])
wl=lambda P,h:[[*q(*(dv*u+nv*v),-.6),q(*(dv*u+nv*v),h)[2]] for u,v in P]
W('sy-gate','치허문','entrycourt',ec,0.,ez,r=36.,args=dict(sign=[*np.round(dv*-6+nv*.6,2).tolist(),round(H(*(ec+dv*-6+nv*.6))-ez,2),round(float(face(-dv)),1)],walls=[wl([(-16,10.2),(-4,10.2),(6,11.)],1.7),wl([(-14,-10.),(-6,-10.),(-6,-15.)],1.5),wl([(16,10.5),(30,10.5)],1.3)],booth=[*np.round(dv*5-nv*12.4,2).tolist(),round(H(*(ec+dv*5-nv*12.4))-ez,2),round(float(face(-dv)),1)],slabs=sl))
# ---- rocks
def rocks(id,Q,make='boulders',sink=.35,lean=False,**k):
    Q=A_(Q,float); c=np.round((Q[:,:2].min(0)+Q[:,:2].max(0))/2); W(id,'',make,c,0.,0.,r=float(np.ceil(np.hypot(*np.ptp(Q[:,:2],axis=0))/2+4)),args=dict(**{'at' if lean else 'stones':[[round(x-c[0],2),round(y-c[1],2),round(H(x,y)-sink*h,2),round(w,2),round(d,2),round(h,2),round(a),*([round((x*7+y*3)%16-8,1)] if lean else [])] for x,y,w,d,h,a in Q.tolist()]},**k))
def around(P,N,lo=.5,hi=1.7,off=(.2,1.6),seed=1,skip=lambda p:False):
    r=np.random.default_rng(seed); l=Polygon(P).exterior; o=[]
    while len(o)<N:
        p=l.interpolate(r.uniform(0,l.length)); a=r.uniform(0,6.28); d=r.uniform(*off); p=A_([p.x+np.cos(a)*d,p.y+np.sin(a)*d])
        if Polygon(P).buffer(-.4).contains(Point(p)) or skip(p): continue
        w=r.uniform(lo,hi); o.append((*p,w,w*r.uniform(.6,.95),w*r.uniform(.45,.8),r.uniform(0,180)))
    return o
hall=Polygon([po(-18,-10),po(17,-10),po(17,5),po(-18,5)]); r=np.random.default_rng(5)
rocks('sy-rock1',around(POND['sadam'],46,seed=2,skip=lambda p:hall.contains(Point(p)))); rocks('sy-rock2',around(POND['wall'],30,seed=3,skip=lambda p:p[1]<-3+(p[0]-143)*.147+1.6)); rocks('sy-rock3',around(POND['upper'],20,seed=4)); rocks('sy-rock4',around(POND['lower'],22,seed=5)); rocks('sy-rock5',around(POND['yuwon'],22,.5,1.5,seed=6)+around(POND['yard'],22,.5,1.5,(.1,1.1),seed=16,skip=lambda p:Point(p).distance(Polygon([yo(-9,-7),yo(6,-7),yo(6,3),yo(-9,3)]))<.4),sink=.45);
rocks('sy-rock10',[(170.6,440.2,2.2,1.4,1.1,12),(165.7,442.3,1.2,.9,.9,40),(165.,443.5,1.3,.9,1.,100),(166.8,443.5,.9,.8,.6,60),(177.9,438.3,1.9,1.3,1.1,8),(164.4,427.,1.8,1.1,1.,20),(158.6,420.7,2.1,1.2,1.2,15),(166.5,431.,1.6,1.2,1.,70),(166.8,438.2,1.7,1.1,1.,120),(166.3,421.9,1.8,1.3,1.,30),(154.1,419.3,2.,1.2,1.,5),(165.2,435.2,1.9,1.3,1.2,150),(167.5,434.8,1.4,1.1,.9,80),(168.2,437.,1.2,.9,.8,20),(165.8,432.9,1.2,1.,.8,50),(167.3,428.8,1.3,1.,.9,110),(165.2,424.8,1.5,1.,.9,140),(162.3,423.7,1.5,1.,.9,25),(168.1,426.3,1.1,.9,.7,70),(164.2,438.9,1.4,1.,.9,35),(169.2,435.6,1.,.8,.7,10),(163.2,430.1,1.3,.9,.8,90),(167.9,408.3,2.2,1.5,1.2,10),(169.3,403.2,1.6,1.1,.6,40),(168.,404.,1.3,1.,.5,100),(170.8,404.6,1.4,1.,.6,70),(172.5,406.6,1.5,1.1,.8,20),(166.3,404.3,1.2,.9,.6,130),(173.1,410.2,1.3,1.,.7,60),(172.6,416.6,1.5,1.,.8,15),(170.9,419.,1.2,.9,.7,100),(164.6,402.2,1.1,.8,.5,0),(162.9,399.6,1.3,.9,.6,50),(161.8,397.2,1.2,.9,.6,80)],'brokenrock',sink=.05,seed=12,lean=True,mats=['slabrock']);
rocks('sy-rock11',[(x+r.normal()*.9,y+r.normal()*.9,w,w*.75,w*.6,a) for x,y in zip(np.interp(np.linspace(0,1,46),[0,.35,.62,1.],[166.3,166.8,165.6,167.]),np.linspace(443,421.5,46)) for w,a in [(r.uniform(.3,.8),r.uniform(0,180))]],'brokenrock',sink=.05,seed=13,lean=True,mats=['slabrock']); rocks('sy-rock6',around(POND['nammyeong'],30,seed=7))
b_=[(DO[0]+np.cos(a)*d,DO[1]+np.sin(a)*d,w,w*.8,w*.7,c) for a,d,w,c in zip(r.uniform(0,6.28,64),r.uniform(3.9,9.5,64),r.uniform(.35,1.25,64),r.uniform(0,180,64))]; rocks('sy-rock7',b_,sink=.3,seed=8)
rocks('sy-rock8',[(*ho(x,y),w,w*.8,w*.75,c) for x,y,w,c in((-5,-3,2.6,20),(-2,-5,3.2,50),(3,-4,2.4,80),(6,-2,2.8,10),(-7,1,2.,40),(1,-8,2.6,130),(7,4,1.8,60),(-4,-10,2.2,0),(5,-9,1.8,110),(4.5,1,1.2,20),(-4.6,0.6,1.,70))],'crags',sink=.4,seed=9)
rocks('sy-rock9',[(*so(x,y),w,w*.8,w*.7,c) for x,y,w,c in((-17,5,1.4,20),(-15,7,1.,60),(-12,4.4,.8,0),(-20,9,1.2,90),(-7,15,1.1,30),(-6,13,.8,50),(-25,7,1.5,15),(34,2,.9,10),(33,-1.4,.7,70),(36.5,1.,.8,120))],seed=10)
def brook(id,line,w,N,seed):   # bed of a hillside brook: big stones along it, smaller ones between
    l=LineString(line); q=np.random.default_rng(seed); Q=[]
    for i in range(N):
        d=q.uniform(0,l.length); p,e=A_(l.interpolate(d).coords[0]),A_(l.interpolate(min(d+1,l.length)).coords[0]); u=e-p; n_=A_([-u[1],u[0]])/max(np.hypot(*u),1e-6); big=q.random()<.3; o=q.choice([-1,1])*w*q.uniform(.55,1.) if big else q.uniform(-1,1)*w*.7; s_=q.uniform(.9,1.8) if big else q.uniform(.3,.8); Q.append((*(p+n_*o),s_,s_*q.uniform(.6,.95),s_*q.uniform(.45,.75),q.uniform(0,180)))
    rocks(id,Q,sink=.35,seed=seed)
BROOK=dict(a=[(-88,40),(-90,30),(-97,19),(-106,10),(-114,4),(-121,0)],b=[(156,40),(158,52),(154,66),(160,82),(158,100)]); brook('sy-brook1',BROOK['a'],1.9,90,21); brook('sy-brook2',BROOK['b'],1.5,70,22)
# ---- planting
pl=[]; P_=lambda x,y,k,s:pl.append([round(float(x),1),round(float(y),1),k,round(float(s),2)])
for x,y,s in tr1+tr2: P_(x,y,'broadleaved',s)
tall=[(-17,10.5,.62),(-12,13.5,.7),(-8,9.5,.6),(-5,14.5,.66),(-21,15,.66),(-14,7.6,.5),(-1,16.5,.66),(2.5,11.5,.56),(-30,17,.55),(-36,21,.6),(-43,15,.6),(-27,21.5,.62),(-35,11,.46),(-31,-9.5,.5),(-24,-12,.52),(-38,-7,.52),(-17,-13,.55),(-9,-14,.6),(-44,2,.5),(-41,-13,.55),(-49,8,.55),(-51,-5,.58),(-33,6,.36),(-31,2.5,.3),(-36,-1,.36),(-29,8,.36),(-46,-9,.52),(-57,2,.6),(-55,12,.55),(-1,-14,.6),(8,-15,.6)]   # red pines round the open end of the long house
for a,d,s in((110,13,.34),(140,15,.3),(170,17,.36),(75,12,.38),(40,14,.34),(300,13,.3),(265,18,.28),(205,40,.3),(240,42,.32),(222,50,.3)): P_(DO[0]+d*np.cos(np.radians(a)),DO[1]+d*np.sin(np.radians(a)),'broadleaved',s)
gk=[(70,494),(78,491),(87,491.5),(96,493),(64,500),(62,508),(67,516)]; [P_(x,y,'broadleaved',r.uniform(.7,.95)) for x,y in gk]
for x,y,s in((105,494.5,.5),(114.9,513.6,.3),(117.4,508.1,.34),(125,509.3,.36),(118.5,502.7,.34),(91.9,515.6,.32),(113,497.5,.4),(121,499,.36),(123.5,513.4,.3),(128,505,.38),(111,508.5,.24),(82,512.5,.3)): P_(x,y,'broadleaved',s)
pn=[(177.4,429.3,190,1.22,0),(155.2,424.7,180,1.12,1),(162.9,425.7,200,1.1,3),(181.7,422.3,40,1.5,3),(182.7,414.8,20,1.,2),(193.1,408.7,120,1.1,2),(195,390.4,0,1.,2),(203,384,70,.95,2),(190.6,366,10,.72,1),(184,363,160,.76,1),(194.6,378.4,200,.95,2),(191,373.4,300,.9,2),(183.9,381.4,90,1.4,3),
 (201,395,150,1.05,2),(208,376,30,1.,2),(199,362,250,.9,2),(186,392,210,.8,1),(178,374,80,.9,2),(171,378,310,1.5,3),(188,420,60,1.05,2),(197,418,170,.95,1),(155.5,438.5,0,1.9,3),(151,433,100,1.7,3),(141,416.5,20,.95,2),(137,423,200,1.,1),(144,427,130,1.,2),(134,408,90,1.,2),(139,400,260,.95,2),(131,394,10,.9,1),(128,414,150,1.05,2),(142,378,50,.95,2),(150,368,190,1.,2),(163,372,20,.9,1),(147,440,240,1.,2)]
pc=(168.,402.); loc=lambda x,y,c,d=.05:[round(x-c[0],2),round(y-c[1],2),round(H(x,y)-d,2)]
W('sy-pines','','gardenpines',pc,0.,0.,r=54.,args=dict(at=[[*loc(x,y,pc),a,s_,k] for x,y,a,s_,k in pn],poles=[[*loc(155.2,424.7,pc),2.3,2.7,4],[*loc(181.7,422.3,pc),1.2,1.7,3],[*loc(193.1,408.7,pc),1.7,1.9,3]]))
bt=[(169.3,441.2,30,1.15,0,'maplesprig'),(161.6,433.6,140,.95,0,'maplesprig'),(177,439.3,0,1.3,1,'maplesprig'),(186.5,415.9,60,.85,0,'redsprig'),(184,407.5,200,.8,0,'redsprig'),(190.5,403.6,10,1.,0,'redsprig'),(149.2,416.6,90,1.3,1,'boxsprig'),(172.3,400.4,70,1.35,1,'maplesprig'),(178.5,390.5,10,1.2,1,'maplesprig'),(174.7,371,100,1.55,1,'maplesprig'),(168.5,368,200,1.45,1,'maplesprig'),(157.8,421.3,15,.5,0,'maplesprig'),(160.6,422.8,95,.48,0,'maplesprig'),(173.8,432.7,0,1.1,2,'sprig'),(171.6,434.,80,.8,2,'sprig'),(164.9,429.5,50,.55,0,'maplesprig'),(167.8,432.6,20,.5,2,'boxsprig'),(154.2,420.6,0,.7,2,'boxsprig'),(168.6,424.,0,.6,2,'boxsprig'),(171.5,421.6,30,.6,0,'maplesprig'),(146.3,403.8,70,1.1,1,'maplesprig')]
W('sy-bushes','','bushtrees',pc,0.,0.,r=42.,args=dict(at=[[*loc(x,y,pc),a,s_,k,m_] for x,y,a,s_,k,m_ in bt],poles=[[*loc(161.6,433.6,pc),1.6,1.5,3],[*loc(149.2,416.6,pc),1.7,1.9,3]]))
sc=so(-22,2); W('sy-redpines','','tallpines',sc,0.,0.,r=46.,args=dict(at=[[*(lambda p:(round(p[0]-sc[0],2),round(p[1]-sc[1],2),round(H(*p)-.1,2)))(so(x,y)),round((x*37+y*11)%360),z] for x,y,z in tall]))
nl=fr((43,416),20.); cd=fr((-14,430),15.); nc=(43,416); cc=(-14,430)
W('sy-shrubs','','undergrowth',nc,0.,0.,r=12.,args=dict(at=[[*loc(*nl(x,y),nc,.15),a,w,h] for x,y,a,w,h in((-3.4,-4.9,0,2.6,2.1),(-5.2,-3.6,80,2.4,2.3),(3.3,-5.2,40,1.9,1.7),(4.9,-4.4,150,2.5,2.1),(5.9,-2.2,200,2.4,3.),(-6.2,-1.2,10,2.2,2.2))]))
W('sy-cdtrees','','bushtrees',cc,0.,0.,r=14.,args=dict(at=[[*loc(*cd(x,y),cc),a,s_,3,'sprig'] for x,y,a,s_ in((-.5,-7.1,0,1.),(2.1,-4.9,70,1.15),(-.6,-5.3,140,1.1),(-3.,-6.2,220,.9),(4.6,-5.6,300,.9))],poles=[[*loc(*cd(x,y),cc),1.3,1.5,3] for x,y in((-.5,-7.1),(2.1,-4.9),(-3.,-6.2))]))
kp=[(-7.5,-1.5,9.),(-9,3,10.),(-7,6.5,11.),(-11.5,-.5,8.5),(-13,4,10.),(-10.5,8.5,11.),(-3.5,8.2,11.),(.5,7.6,10.),(4.5,8.6,11.5),(7.6,5.6,11.),(10.2,-1.5,12.),(13.5,1.,11.),(11.5,5.5,10.5),(16.5,-3.,10.),(17.5,3.5,11.),(-1.5,12.,12.),(3.5,13.,11.),(8.5,11.,12.),(-6.5,12.5,12.),(-16.5,1.5,9.),(-17.,7.,10.),(14.,9.5,12.),(-13.5,12.5,11.),(20.5,0.,10.5),(-20.5,4.,9.5)]
W('sy-conifers','','conifers',cc,0.,0.,r=26.,args=dict(at=[[*loc(*cd(x,y),cc,.1),round((x*53+y*17)%360),h] for x,y,h in kp],poles=[[*loc(*cd(x,y),cc),1.5,2.,3] for x,y,h in kp if y<2]))
for x,y,s in((146,394,.42),(132,402,.5),(168,360,.5),(146,442,.6),(212,408,.5),(218,388,.55),(160,362,.44),(206,410,.5),(118,424,.5)): P_(x,y,'broadleaved',s)
for x,y,s in((56,410,.6),(52,420,.64),(34,408,.6),(30,420,.7),(36,428,.66),(50,430,.6)): P_(x,y,'broadleaved',s)
q_=np.random.default_rng(31)
for i in range(7):
    for j in range(7):   # seedlings of pine in loose rows on the bare field round the court
        x,y=-34+i*8.+q_.uniform(-1.1,1.1),13.5+j*5.6+q_.uniform(-1.,1.)
        if (i*2+j)%5 and not(-14<x<14 and y<12): P_(MO[0]+x,MO[1]+y,'needleleaved',q_.uniform(.08,.13))
for i in range(3):
    for j in range(3): P_(MO[0]-32+i*7+q_.uniform(-.9,.9),MO[1]-5+j*6.+q_.uniform(-.9,.9),'needleleaved',q_.uniform(.08,.13))
for x,y,s in((-131,18,1.25),(-122,21,1.15),(-116,26,1.3),(-99,44,1.15),(-106,39,1.25),(-88,32,.95),(-137,16,1.1),(-122,-14,1.1),(-118,34,1.2),(-127,28,1.3),(-86,24,1.05)): P_(x,y,'broadleaved',s)
for x,y,s in((6,-6.8,.9),(16,-6.8,.95),(25,-7,1.05),(34,-7,1.)): P_(*so(x,y),'needleleaved',s)
for x,y,s in((-6.5,4,.85),(6.8,3,.9),(-7,11,.95),(7.2,12,1.),(-7.2,20,1.),(7,21,.95),(-6.8,29,1.),(7,30,1.05),(-7.5,-4,.8),(8,-5,.75)): P_(*ho(x,y),'needleleaved',s)
EARTH=[r2(soft([(MO[0]+x,MO[1]+y) for x,y in((-11.7,-9.7),(-28,-12),(-40,-8),(-44,10),(-40,34),(-22,50),(4,52),(20,42),(18,12),(14,-9.7))],0,1)),r2(soft([ho(x,y) for x,y in((-8,-1),(-10,-9),(-6,-17),(5,-18),(10,-9),(8,-1))])),r2(soft([(-146,13),(-124,16),(-118,24),(-112,34),(-100,40),(-92,50),(-84,36),(-88,24),(-100,8),(-112,-2),(-124,-16),(-150,-10)]))]
COURT=Polygon([(MO[0]-13.5,MO[1]-30),(MO[0]+30,MO[1]-30),(MO[0]+30,MO[1]+11.2),(MO[0]-13.5,MO[1]+11.2)]); cutout=lambda q,o:(lambda g:r2(A_(max(getattr(g,'geoms',[g]),key=lambda w:w.area).exterior.coords)[:-1]))(Polygon(q).buffer(0).difference(o))
EARTH=[cutout(EARTH[0],COURT),EARTH[1],cutout(EARTH[2],unary_union([Polygon(POND[k]).buffer(2.) for k in('lower','upper')]))]
# ---- files
decks=[]; D=lambda q,z:decks.append(dict(ring=r2(ccw(A_(Polygon(q).exterior.coords)[:-1] if not hasattr(q,'exterior') else A_(q.exterior.coords)[:-1])),z=round(z,2),wall='none'))
im=lambda *q:Polygon([i_(*p) for p in q]).buffer(0)
yard=unary_union([im((340,504),(440,483),(637,442),(652,424),(700,414),(775,401),(845,391),(910,459),(843,458),(770,502),(834,609),(805,625),(765,557),(775,583),(628,583),(628,561),(623,561),(623,500),(608,502),(575,527),(440,531),(372,540))]).buffer(.05); D(yard.simplify(.05),SZ-9.3)
D(im((967,386),(921,387),(953,471),(969,458),(1003,424)),SZ-8.2)
lawn=[so(-11.5,2.7),so(24.2,2.7),i_(1103,520),i_(1152,570),i_(1176,597),i_(1196,613),i_(1215,625),i_(1241,634),i_(1290,640),i_(1420,641),so(-10.,15.)]; D(lawn,SZ-10.6)
D([(MO[0]+x,MO[1]+y) for x,y in((-11.3,-9.3),(11.3,-9.3),(11.3,9.3),(-11.3,9.3))],MZ-7.6)
ch=[dict(ring=r2(ccw(q)),top=LEVEL[k],depth=.45) for k,q in POND.items()]+[dict(ring=r2(ccw([(MO[0]+x,MO[1]+y) for x,y in((-9.9,-5.3),(10.7,-5.3),(10.7,7.9),(-9.9,7.9))])),top=round(MZ-6.97,2),depth=.06)]
paths=[dict(kind='path' if k in('gaga','yu1') else 'service' if k in('binari','east','north','top','service','top3','top5') else 'track',osm=f'drawn/sy-{k}',line=[round(float(v),2) for p in l.coords for v in(p[0],-p[1])]) for k,l in ROAD.items()]+[dict(kind='path',osm='drawn/sy-sodae',line=[round(float(v),2) for p in((-80,-386),(-88,-388),(-90,-391)) for v in(p[0],-p[1])])]
bld=[]
reg=dict(name='사유원',origin=dict(lat=LAT,lon=LON),zones=[r2([(140,396),(176,396),(176,430),(140,430)])],style='sa',soil=False,face=-90,pins=PINS,decks=decks,channels=ch,edge='earth',willows=[[116.5,532.9,.5],[117.5,513.9,.66],[123.3,514.3,.74],[126.,521.2,.7]],lotus=[[87,533,'lily'],[104.6,528.7,'off',12.2],[93,540.6,'off',3.6],[97,521.5,'off',4.5],[84,524.5,'off',3.]],works=works)
json.dump(reg,open('regions/sayuwon.json','w'),ensure_ascii=False,separators=(',',':'))
clear=[*[[*so(x,0),5.2] for x in range(-28,36,5)],*[[*so(x,y),5.4] for x,y in((22,8),(17,12),(11,17),(5,20),(-1,20.5),(-5,20))],[*so(4,9),8],[*so(-7,10),6.],[*so(-18,9),7],[*so(-36,5),14],[*so(-50,11),13],[*so(-34,-9),9],[*so(-20,-13),8],[*so(-48,-4),10],[*so(-30,16),9],[*so(-16,13),9],[*so(-62,18),11],[*so(-74,26),9],*[[*so(x,y),r_] for x,y,r_ in((40,4,5.5),(46,3,6),(52,2,6.4),(56,8,7),(60,2,6.5),(66,3,5),(72,4,4.5),(79,6,4),(48,13,5.5))],[*DO,8],[DO[0]-13,DO[1]-12,7],*[[*ho(0,y),r_] for y,r_ in((0,6.5),(8,5.),(16,5.),(24,5.),(32,5.),(40,5.))],[*ho(0,-9),9],[*ho(8,-7),8],[*ho(13,-16),9],[*ho(9,3),6],[*ho(15,-4),9],[*ho(22,-12),8],[*ho(-9,-4),7],[*ho(-3,-19),7],*[[x,y,5.] for x,y in((-126,6),(-121,10),(-116,15),(-109,20),(-108,26),(-104,32),(-99,37),(-94,43))],[-103,6,11],[-96,20,10],[-88,30,6],[-113,-4,7],[-79,54,16],[-134,0,15],[160,10,30],[170,-20,20],[160,60,34],[185,80,34],[150,100,34],[190,110,24],[214,268,24],[240,266,20],[275,288,16],[MO[0],MO[1],19],[MO[0]-20,MO[1]+2,16],[MO[0]-30,MO[1]+6,14],[MO[0]-22,MO[1]+24,20],[MO[0],MO[1]+28,20],[91,505,26],[100,530,24],[134,513,14],[157,408,30],[150,385,24],[178,400,20],[176,430,15],[196,386,24],[168,446,13],[90,532,16],[43,414,9],[-14,430,21],[-14,414,12],[-4,408,12],[-380,-520,22],[-345,-470,18],[259,287,5]]
bank=lambda k,a,b,w=1.5:[round(float(v),2) for v in ()] or r2(A_(LineString([Polygon(POND[k]).buffer(w*.75).exterior.interpolate(u%1.,normalized=True).coords[0] for u in np.linspace(a,b,18)]).buffer(w*.7).exterior.coords)[:-1])
site=dict(beds=[*[dict(ring=q,mat=m_,up=.1,cell=c) for q,c,m_ in zip(EARTH,(3.,1.5,2.),('chipfloor','duff','duff'))],dict(ring=r2([yo(*p) for p in((-8.2,5.4),(-12.6,5.),(-15.4,2.),(-15.6,-7.),(-11.,-9.6),(-4.,-9.2),(3.,-9.),(3.2,-6.7),(-9.4,-6.7),(-9.4,3.6))]),mat='farsand',up=.06,cell=.9)],scrub=[[[round(float(v),1) for v in(*so(-36,5),15)],40,.2,'broadleaved',1.6],[[round(float(v),1) for v in(*so(-34,4),17)],110,.24,'broadleaved',1.6],[[round(float(v),1) for v in(*so(-56,14),17)],60,.5,'needleleaved',1.6],[[round(float(v),1) for v in(*DO,13)],26,.2,'broadleaved',1.6],[[round(float(v),1) for v in(*ho(0,-6),15)],26,.2,'broadleaved',2.],[[round(float(v),1) for v in(*ho(14,-8),12)],44,.26,'needleleaved',2.5],[[round(float(v),1) for v in(*ho(-11,-3),7)],16,.5,'needleleaved',2.5],[[-110,20,34],70,.22,'broadleaved',1.4],[[MO[0]-22,MO[1]-17,17],34,.5,'needleleaved',1.6],[[MO[0]+6,MO[1]-18,12],24,.6,'needleleaved',1.6]],main='sy-soyoheon',dist=150,hill=True,infill=False,towers=False,low_suburbs=True,round=False,dirt='paths',clear=[[round(float(v),1) for v in c] for c in clear],trees=32000,rim=12000,pine=.96,hour=15,still=True,river=-70.4,floors=[[[[-660,-550],[-540,-550],[-470,-600],[-470,-660],[-660,-660]],-70.4,8.]],turf=.5,meadow=True,reeds=[bank('sadam',.45,.62),bank('sadam',.70,.84),bank('wall',.42,.55),bank('wall',.68,.8),bank('upper',.1,.3),bank('upper',.55,.8),bank('lower',.52,.7),r2(A_(LineString([(84,523.2),(94,520.4),(101,519.9),(108.6,517.6)]).buffer(.9).exterior.coords)[:-1]),r2(A_(LineString([(81,527),(82.2,533),(85.4,538.5)]).buffer(.7).exterior.coords)[:-1]),bank('yuwon',.2,.4),r2([(165.9,413.2),(167.2,412.4),(167.9,415.4),(167.2,418.4),(165.9,417.6)]),r2([(171.9,410.),(173.2,410.6),(173.3,414.6),(172.2,416.)])],reed=.8,fresh=True,pinetone=[.74,.72,.74],thick=[[*np.round(so(5,0),1).tolist(),200],[*DO,150],[*HO,140],[-105,20,90],[209,500,110],[230,280,110],[165,405,100],[60,440,110]],plant=pl,more=dict(paths=paths,buildings=bld),grass=[[*np.round(so(2,9),1).tolist(),9],[*DO,9],[160,70,62],[188,40,30],[214,268,30],[157,404,38],[194,388,28],[172,432,14],[100,520,44],[43,414,8],[-20,412,24],[MO[0]-62,MO[1]+16,18]])
site['view']=[round(v,1) for v in(*so(-82,34),SZ+22.,*so(2,3),SZ-4.)]
json.dump(site,open(f'sites/{SID}.json','w'),ensure_ascii=False,separators=(',',':')); print('works',len(works),'strips',len(st1)+len(st2),'plant',len(pl),'region KB',os.path.getsize('regions/sayuwon.json')//1024,'site KB',os.path.getsize(f'sites/{SID}.json')//1024)
