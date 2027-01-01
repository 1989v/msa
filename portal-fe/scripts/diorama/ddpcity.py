"""Streets round Dongdaemun Design Plaza: the shopping towers across the two big roads and the blocks behind the park.
Same frame as ddp.py, x east, y north, z above the plaza on the first floor. Outlines follow the map; fronts, storeys and roofs were judged by eye from photographs taken on the plaza, in the park and from a roof, so depth and everything behind the fronts is simplified."""
import numpy as np, hanok as H
from shapely.geometry import Polygon,LineString,Point
from kit import *
from parts import I
from masonry import quad,bump
from seoultower import bar
from seomun import word
from ddp import ccw
from ddpground import centred
from lottemall import face,glaze,flat,curved,parapet
A_=lambda v:np.asarray(v,float)
def wall(g,W,x0,x1,z0,z1,mat,f=False,y=0.,jx=3.,jz=1.05,ink='seamgrey'):
    """flat wall, near by with the joints of its panels"""
    quad(g,W,(x0,y,z0),(x1,y,z0),(x1,y,z1),(x0,y,z1),mat)
    if not f: return
    for z in np.arange(z0+jz,z1-.3,jz): quad(g,W,(x0,y-.012,z-.016),(x1,y-.012,z-.016),(x1,y-.012,z+.016),(x0,y-.012,z+.016),ink)
    n=max(1,round((x1-x0)/jx)); [quad(g,W,(x-.014,y-.012,z0),(x+.014,y-.012,z0),(x+.014,y-.012,z1),(x-.014,y-.012,z1),ink) for x in np.linspace(x0,x1,n+1)[1:-1]]
def holes(g,W,x0,x1,z0,fh,n,bw,w,h,sill,glass,f,y=0.,rim=None):
    """n storeys of windows w by h, one in each bay"""
    k=max(1,round((x1-x0)/bw))
    for i in range(n):
        z=z0+i*fh+sill
        for x in np.linspace(x0,x1,2*k+1)[1::2]: 
            quad(g,W,(x-w/2,y-.03,z),(x+w/2,y-.03,z),(x+w/2,y-.03,z+h),(x-w/2,y-.03,z+h),glass,.2+.6*((i*7+int(x*3))%5)/5)
            if f and rim: bump(g,W,x-w/2-.1,x+w/2+.1,z-.14,z,.16,rim); quad(g,W,(x-.03,y-.045,z),(x+.03,y-.045,z),(x+.03,y-.045,z+h),(x-.03,y-.045,z+h),rim)
def drum(g,c,r,Z,mat,f,uv=None,a0=0.,a1=360.,n=None,smooth=True):
    """upright round wall between two bearings, counter-clockwise from the east"""
    n=n or (28 if f else 14); t=np.radians(np.linspace(a0,a1,max(3,int(n*(a1-a0)/360))+1)); curved(g,np.c_[c[0]+r*np.cos(t),c[1]+r*np.sin(t)],Z,mat,uv,smooth=smooth)
def hoop(g,c,r,z0,z1,p,mat,f,a0=0.,a1=360.):
    """band that stands p out of a round wall"""
    n=28 if f else 14; t=np.radians(np.linspace(a0,a1,max(3,int(n*(a1-a0)/360))+1)); R=lambda q,z:np.c_[c[0]+q*np.cos(t),c[1]+q*np.sin(t),np.full(len(t),z)]
    grid(g,np.array([R(r,z0),R(r+p,z0),R(r+p,z1),R(r,z1)]),I[mat],smooth=False,rnd=.5,flip=True)
def dish(g,c,z,r,mat,top='zincsteel'):
    """shallow bowl on struts, as the two round towers carry it"""
    lathe(g,[(.8,z-2.2),(r*.55,z-1.5),(r,z),(r,z+.25),(r*.55,z-1.2),(.8,z-1.8)],20,I[mat],c=(*c,0),smooth=False,rnd=.5)
def mast(g,c,z0,z1,r,f): lathe(g,[(r,z0),(r*.55,(z0+z1)/2),(.05,z1)],6,I['steel'],c=(*c,0),smooth=True,cap=False,rnd=.5)
def panelled(g,P,z0,z1,mat,f,roof='sheetgrey',jx=3.,jz=1.05,lip=1.,skip=()):
    P=ccw(A_(P)); n=len(P)
    for i in range(n):
        if i in skip: continue
        W,l=face(P[i],P[(i+1)%n]); wall(g,W,0,l,z0,z1,mat,f and l>6,jx=jx,jz=jz)
    flat(g,P,z1-lip*.6,roof); lip and parapet(g,P,z1-lip,mat,lip,.4)
    return P
def plantroom(g,P,z,f,seed,step=9.):
    """coolers, ducts and lift houses scattered over a flat roof"""
    from seomun import bx
    r=np.random.default_rng(seed); q=Polygon(P).buffer(-3.); x0,y0,x1,y1=q.bounds; a=np.arctan2(*(A_(P[1])-A_(P[0]))[::-1]); k=0
    for x in np.arange(x0,x1,step):
        for y in np.arange(y0,y1,step):
            p=(x+r.uniform(-2,2),y+r.uniform(-2,2)); k+=1
            if not q.contains(Point(p)) or r.random()<.35 or(not f and k%3): continue
            w,d,h=r.uniform(1.6,4.6),r.uniform(1.4,3.),r.uniform(1.1,2.6); bx(g,(0,0,h/2),(w,d,h),('zincsteel','sheetgrey','cleanwhite')[k%3],T((*p,z),rz=a),.5); f and w>2.6 and bx(g,(0,0,h+.14),(w*.5,d*.6,.28),'blackmetal',T((*p,z),rz=a),.5)
def shops(g,W,x0,x1,z0,z1,f,seed=1,out=.4,pier='paleslab'):
    """row of shop fronts between piers, a board over each"""
    bump(g,W,x0,x1,z0,z1,out,'inkfront'); n=max(1,round((x1-x0)/6.)); X=np.linspace(x0,x1,n+1); C=('cleanwhite','blushpaint','skypaint','cleanwhite','postred','cleanwhite','bluepaint','boomyellow')
    for i,(a,b) in enumerate(zip(X,X[1:])): bump(g,W,a-.3,a+.3,z0,z1,out+.25,pier); bump(g,W,a+.5,b-.5,z1-1.3,z1-.3,out+.18,C[(i*3+seed)%8]); f and [bump(g,W,x-.04,x+.04,z0,z1-1.3,out+.05,'zincsteel') for x in np.linspace(a,b,5)[1:-1]]
    bump(g,W,x1-.3,x1+.3,z0,z1,out+.25,pier)
# ---------------------------------------------------------------- the block with the round glass tower
def glasstower(g,f):
    B='panelivory'; P1,P0=(-175.,29.),(-137.,88.); Q=A_([P1,P0,(-180.,112.),(-215.,50.),(-229.,44.),(-229.,34.),(-214.,18.),(-196.,14.)]); W,L=face(P1,P0); FL=[9.+4.15*k for k in range(9)]; R=46.5; TOP=53.
    put=lambda x,y,z=0.:(W@A_([x,y,z,1.]))[:3]; n=len(Q)
    def ledge(x0,x1,Z,p=.75,mat='towerwhite'): [bump(g,W,x0,x1,z-.16,z+.14,p,mat) for z in Z]
    flat(g,Q,R,'paleslab'); plantroom(g,[(-210,45),(-190,45),(-170,80),(-186,100)],R,f,7)
    # front on the road, from the south end to the corner at the north
    bump(g,W,.2,1.8,-3,TOP+.6,.9,B); glaze(g,W,1.8,7.,-3,R,'tealfront',1.3,2.07,.7); wall(g,W,7.,18.,-3,R,B,f,0.,4.,1.05)
    if f: [bump(g,W,7.4,17.8,z,z+.16,.28,'paleslab') for z in np.arange(12.,R-1,2.07)]
    glaze(g,W,33.,38.5,-3,R,'tealfront',1.4,2.07,.5); glaze(g,W,38.5,64.,-3,31.,'inkfront',1.6,2.07,.9); ledge(32.4,39.,FL)
    bump(g,W,38.5,62.,31.,R,1.3,B); bump(g,W,38.5,62.,26.8,31.,.9,'tealfront'); glaze(g,W,38.6,61.9,26.9,30.9,'azurefront',1.5,4.,-.93); [bump(g,W,38.4,62.1,z,z+.2,1.42,'paleslab') for z in(36.9,37.5)]
    V=W.copy(); V[:3,3]=put(0,-1.3)
    if f: wall(g,V,38.5,62.,31.,R,B,True,-.03,4.,1.05); t=np.linspace(np.radians(65),np.radians(262),16); ring=[put(46.3+2.9*np.cos(a),-1.5,41.9+2.9*np.sin(a)) for a in t]; [bar(g,a,b,.34,'ringorange') for a,b in zip(ring,ring[1:])]; word(g,V,'쇼핑몰',52.6,40.2,3.1,'bluepaint',.16,.25)
    bump(g,W,41.,53.4,11.,25.6,1.5,'zincsteel'); quad(g,W,(41.7,-1.53,11.7),(52.7,-1.53,11.7),(52.7,-1.53,24.9),(41.7,-1.53,24.9),'panelwhite'); bump(g,W,40.6,55.2,5.6,9.8,1.2,'blushpaint'); ledge(56.,64.,FL[:5],.9)
    bump(g,W,60.2,64.,-3,31.,.7,B); wall(g,W,64.,L,-3,TOP,B,f,0.,3.1,1.05); ledge(60.,L+.5,FL,.8)
    bump(g,W,33.,64.,4.2,5.2,2.2,'sheetgrey'); quad(g,W,(33.,-.9,-3.),(64.,-.9,-3.),(64.,-.9,4.2),(33.,-.9,4.2),'glass')
    for x in np.linspace(34.,63.,7): bump(g,W,x-.4,x+.4,-3,4.3,1.5,B)
    # open storey under the roof beam
    S=lambda x0,x1,y0,y1,z0,z1,mat,top='sheetgrey':panelled(g,[put(a,b)[:2] for a,b in((x0,y0),(x1,y0),(x1,y1),(x0,y1))],z0,z1,mat,f,top,lip=0)
    S(18.,64.5,-.9,5.6,TOP-2.,TOP,B); flat(g,[put(a,b)[:2] for a,b in((18.,-.9),(64.5,-.9),(64.5,5.6),(18.,5.6))],TOP-2.,B,False); S(0.,18.,-.6,1.2,TOP-1.3,TOP,B); S(0.,1.8,1.,14.,TOP-1.3,TOP,B); flat(g,[put(a,b)[:2] for a,b in((0.,-.6),(18.,-.6),(18.,1.2),(0.,1.2))],TOP-1.3,B,False)
    for x in(40.,46.,52.,58.): lathe(g,[(.5,R-.6),(.5,TOP-1.9)],8,I[B],c=tuple(put(x,.6)[:2])+(0,),cap=False,rnd=.5)
    for x in(3.,8.,13.): a,b=put(x,.3,R),put(x+2.6,.3,TOP-1.2); bar(g,a,b,.35,'steel'); bar(g,put(x+2.6,8.,R),b,.3,'steel')
    if f:
        for x in np.arange(41.,62.,3.): bar(g,put(x,4.,R),put(x+1.5,4.,TOP-2),.16,'inkmetal'); bar(g,put(x+1.5,4.,TOP-2),put(x+3,4.,R),.16,'inkmetal')
    for x in(54.,58.,62.): lathe(g,[(1.5,R),(1.5,R+4.2),(1.1,R+4.6)],10,I['zincsteel'],c=tuple(put(x,8.)[:2])+(0,),rnd=.6)
    # corner block along the side street
    N,l=face(P0,Q[2]); put2=lambda x,y:(N@A_([x,y,0,1.]))[:2]
    wall(g,N,0,6.,-3,TOP,B,f); [bump(g,N,-.5,6.2,z-.16,z+.14,.8,'towerwhite') for z in FL]; quad(g,N,(6.,.9,-3),(9.2,.9,-3),(9.2,.9,TOP-.4),(6.,.9,TOP-.4),'inkmetal'); [quad(g,N,*((x,0,-3),(x,.9,-3),(x,.9,TOP),(x,0,TOP))[::1 if x<7 else -1],B) for x in(6.,9.2)]; wall(g,N,9.2,l,-3,TOP,B,f); holes(g,N,14.,18.,8.,4.15,10,4.,1.5,1.3,1.4,'azurefront',f); holes(g,N,30.,46.,8.,4.15,9,8.,1.5,1.3,1.4,'azurefront',f); bump(g,N,9.5,l,-3,2.6,.5,'inkfront')
    C=[P0,put2(l,0),put2(l,11.),put2(6.,11.),put(64.,11.)[:2],put(64.,0)[:2]]; flat(g,C,TOP-.5,'sheetgrey'); parapet(g,C,TOP-.9,B,.9,.5); K=ccw(A_(C)); [(lambda w_:wall(g,w_[0],0,w_[1],R,TOP,B))(face(K[i],K[(i+1)%len(K)])) for i in range(len(K))]
    # remaining sides
    for i in range(2,n):
        w_,l_=face(Q[i],Q[(i+1)%n]); wall(g,w_,0,l_,-3,R+.9,B,f and i>5); l_>8 and holes(g,w_,1.,l_-1,6.,4.15,9,5.2,2.6,1.7,1.2,'inkfront',False)
    parapet(g,Q,R-.1,B,1.,.4)
    # boxes on the roof: the large frame with its red lattice, the lift house beside it
    S(39.4,65.,5.,17.,R,66.,B); S(33.,39.4,4.,16.,R,60.,B); V=W.copy(); V[:3,3]=put(0,5.); quad(g,V,(43.6,-.02,54.),(57.6,-.02,54.),(57.6,-.02,64.7),(43.6,-.02,64.7),'blackmetal'); [bump(g,V,a,b,c,d,.5,B) for a,b,c,d in((42.9,43.6,53.3,65.4),(57.6,58.3,53.3,65.4),(42.9,58.3,64.7,65.4),(42.9,58.3,53.3,54.))]
    for x in np.linspace(44.6,56.6,8 if f else 5): bump(g,V,x-.11,x+.11,54.,64.7,.35,'winepaint')
    for z in np.linspace(55.6,63.2,5 if f else 3): bump(g,V,43.6,57.6,z-.11,z+.11,.42,'winepaint')
    if f: [(bar(g,put(x,4.75,54.),put(x+1.7,4.75,64.7),.14,'winepaint'),bar(g,put(x+1.7,4.75,54.),put(x,4.75,64.7),.14,'winepaint')) for x in np.linspace(44.6,54.9,7)]
    U=W.copy(); U[:3,3]=put(0,4.); holes(g,U,33.4,39.,R+1,4.15,3,5.6,1.6,1.4,1.2,'azurefront',f)
    # round towers
    c=put(25.2,-3.6)[:2]; r=7.8; w=np.degrees(np.arctan2(*(W[:2,0][::-1]))); drum(g,c,r,[-3.,64.8],'tealglaze',f,(1.63,2.07)); drum(g,c,r,[64.8,71.3],'clearfront',f,(1.63,3.25)); drum(g,c,r+.12,[71.2,73.6],B,f); flat(g,[(c[0]+r*np.cos(a),c[1]+r*np.sin(a)) for a in np.linspace(0,2*np.pi,15)[:-1]],73.2,'sheetgrey')
    for z in np.arange(48.,64.5,2.62): hoop(g,c,r,z-.14,z+.16,.75,'towerwhite',f,-8.,w+55.)
    for z in(64.7,-3+9.,10.1): hoop(g,c,r,z-.2,z+.2,.14,'towerwhite',f)
    if f:
        [hoop(g,c,r,z-.05,z+.05,.05,'zincsteel',f) for z in np.arange(14.3,64.,4.15)]
        for k in range(14): a,b=np.radians(k*360/14),np.radians((k+.5)*360/14); u=lambda q,z:(c[0]+(r+.06)*np.cos(q),c[1]+(r+.06)*np.sin(q),z); bar(g,u(a,65.2),u(b,71.),.16,'towerwhite'); bar(g,u(b,71.),u(2*b-a,65.2),.16,'towerwhite')
    hoop(g,c,r,15.,24.2,.55,'blackmetal',f,-52.,66.); drum(g,c,r+.58,[15.5,23.7],'blackstone',f,a0=-51,a1=65)
    for k in range(6): a=np.radians(k*60+20); bar(g,(c[0]+5.3*np.cos(a),c[1]+5.3*np.sin(a),73.2),(c[0]+4.*np.cos(a),c[1]+4.*np.sin(a),78.2),.45,'towerwhite')
    dish(g,c,79.8,7.2,'silverskin'); q=c+np.array([2.,3.2]); mast(g,q,73.,97.,.28,f)
    c=np.array((-200.,24.)); r=5.; drum(g,c,r,[-3.,47.],B,f); drum(g,c,r-.1,[47.,55.],'tealfront',f,(1.3,2.)); drum(g,c,r,[55.,59.],B,f); flat(g,[(c[0]+r*np.cos(a),c[1]+r*np.sin(a)) for a in np.linspace(0,2*np.pi,15)[:-1]],58.8,'sheetgrey'); [hoop(g,c,r,z-.12,z+.12,.18,'paleslab',f) for z in(FL if f else FL[::3])]
    for k in range(5): a=np.radians(k*72); bar(g,(c[0]+3.6*np.cos(a),c[1]+3.6*np.sin(a),58.8),(c[0]+2.8*np.cos(a),c[1]+2.8*np.sin(a),63.),.35,'towerwhite')
    dish(g,c,64.6,5.9,'silverskin'); mast(g,c+np.array([1.5,1.5]),59.,76.,.2,f)
# ---------------------------------------------------------------- the block in a white net, with a round tower at two of its corners
def net(w,h0,h1,screen,seed,gap):
    """bars of an uneven web over a strip w wide: list of two end points; the web leaves the screen free"""
    from scipy.spatial import Voronoi
    r=np.random.default_rng(seed); P=[]
    for _ in range(9000):
        p=np.array([r.uniform(-gap,w+gap),r.uniform(h0-gap,h1+gap)])
        if all(np.hypot(*(p-q))>gap*.86 for q in P): P.append(p)
    P=A_(P); V=Voronoi(P); x0,x1,z0,z1=screen; E=[]; inside=lambda p:-gap*.2<p[0]<w+gap*.2 and h0<p[1]<h1-gap*.35
    for (a,b),(i,j) in zip(V.ridge_points,V.ridge_vertices):
        if i<0 or j<0 or not(inside(P[a]) or inside(P[b])): continue
        s=LineString([V.vertices[i],V.vertices[j]]).intersection(Polygon([(0,h0-2),(w,h0-2),(w,h1+3),(0,h1+3)]))
        if s.is_empty or s.length<.2 or s.geom_type!='LineString': continue
        s=s.difference(Polygon([(x0,z0),(x1,z0),(x1,z1),(x0,z1)]))
        for q in(s.geoms if hasattr(s,'geoms') else [s]):
            if q.geom_type=='LineString' and q.length>.2: E.append(A_(q.coords))
    return E
def netblock(g,f):
    w='towerwhite'; G0=-5.; Q=A_([(-188.,-49.),(-211.,-14.),(-226.,-11.),(-246.,-21.),(-250.,-43.),(-231.,-68.),(-224.,-71.),(-202.,-74.),(-191.,-61.)]); n=len(Q); Z1=27.; TOP=51.4; FH=4.05; U=[]; x=0.
    for i in(8,0,1): W,l=face(Q[i],Q[(i+1)%n]); U.append((W,l,x)); x+=l
    flat(g,Polygon(Q).buffer(1.5,join_style=2).exterior.coords[:-1],TOP+.9,'greenroof'); flat(g,Polygon(Q).buffer(1.5,join_style=2).exterior.coords[:-1],TOP,w,False); K=ccw(A_(Polygon(Q).buffer(1.5,join_style=2).exterior.coords[:-1])); [(lambda a:quad(g,a[0],(0,0,TOP),(a[1],0,TOP),(a[1],0,TOP+1.3),(0,0,TOP+1.3),'paleslab'))(face(K[i],K[(i+1)%len(K)])) for i in range(len(K))]
    for W,l,x0 in U:
        glaze(g,W,0,l,1.,Z1,'inkfront',1.6,FH/2,.9); quad(g,W,(0,.4,G0),(l,.4,G0),(l,.4,1.),(0,.4,1.),'panelwhite'); [bump(g,W,0,l,z-.25,z+.25,-.3,'zincsteel',.9) for z in(1.,)]
        for x in np.arange(2.,l-1,5.): quad(g,W,(x,.36,G0),(x+3.2,.36,G0),(x+3.2,.36,-.6),(x,.36,-.6),'inkfront')
    W,l,_=U[1]; s=4.; wall(g,W,0,s,Z1-.5,TOP,'panelwhite',f,-.9,2.,2.02); quad(g,W,(s,-.9,Z1),(s,1.2,Z1),(s,1.2,TOP),(s,-.9,TOP),'panelwhite'); glaze(g,W,s,l,Z1,TOP,'tealfront',1.9,FH/2,1.2); b=(l-s)/6
    rows=[Z1+FH*k for k in range(7)]
    for z in rows[:-1]: bump(g,W,s,l+.4,z-.28,z+.28,2.1,w,1.2); f and bump(g,W,s,l,z+1.0,z+1.1,.1,w,1.15)
    for k in range(7): x=s+.3+k*b*(1-.02); bump(g,W,x-.28,x+.28,Z1-1.,TOP-(4.1 if f else 0),.9,w,-.35)
    if f:
        for k in range(6):
            x=s+.3+(k+.5)*b; bump(g,W,x-.1,x+.1,Z1,TOP,.25,w,1.2)
            for z in rows[:-1]: bar(g,(W@A_([x-b/2,-.9,z+3.4,1]))[:3],(W@A_([x-b/2,1.2,z+3.9,1]))[:3],.16,'steel')
    for (W,l,_),sg in((U[0],1),(U[2],-1)):        # side bevels: open steel frame in front of the glass
        glaze(g,W,0,l,Z1,TOP,'tealfront',1.9,FH/2,1.2); k=3
        for z in rows[:-1]: bump(g,W,0,l,z-.25,z+.25,2.,w,1.2)
        for x in np.linspace(.4,l-.4,k): bump(g,W,x-.28,x+.28,Z1-1.,TOP-(4. if f else 0),.9,w,-.35)
        if f: [bar(g,(W@A_([x0_,-.8,z,1]))[:3],(W@A_([x0_+(l-.8)/(k-1),-.8,z+FH,1]))[:3],.2,'steel') for x0_ in np.linspace(.4,l-.4,k)[:-1] for z in rows[:-1]]
    a=U[1][2]; wl=sum(u[1] for u in U); E=net(wl,1.,Z1+1.,(a+8.,a+25.5,8.5,18.5),5,4.1 if f else 4.7); W,l,_=U[1]
    wall(g,W,8.2,25.3,8.7,18.3,'panelwhite',f,-.55,3.,2.); bump(g,W,10.6,23.4,9.9,16.9,.35,'blackstone',-.55)
    for e in E:
        for W,l,x0 in U:
            s_=LineString(e).intersection(Polygon([(x0,-9),(x0+l,-9),(x0+l,99),(x0,99)]))
            if s_.is_empty or s_.geom_type!='LineString' or s_.length<.15: continue
            p,q=A_(s_.coords)[[0,-1]]-[x0,0]; d=(q-p)/np.hypot(*(q-p)); m=np.array([-d[1],d[0]])*.36; y0,y1=-.85,-.25; c=[p-d*.2-m,q+d*.2-m,q+d*.2+m,p-d*.2+m]; T_=lambda v,y:(W@A_([v[0],y,v[1],1]))[:3]; V=[T_(v,y0) for v in c]+[T_(v,y1) for v in c]; g.add(np.array(V),[[0,1,2,3],[0,4,5,1],[2,6,7,3]] if f else [[0,1,2,3]],None,I[w],.5)
    for i in range(2,8):
        W,l=face(Q[i],Q[(i+1)%n]); wall(g,W,0,l,G0,TOP,'panelwhite',False); [glaze(g,W,.6,l-.6,z+.9,z+3.,'inkfront',1.8,2.1,-.03) for z in np.arange(3.,TOP-3,FH)]
    for c,top,tall in(((-194.,-68.),57.5,True),((-234.6,-10.8),58.8,False)):
        c=A_(c); r=5.7; zs=[G0+1+FH*k for k in range(15)]; drum(g,c,r-.35,[G0,top-3.4],'inkfront',f,(2.,FH/2)); drum(g,c,r,[G0,zs[1]-.6],'panelwhite',f)
        for z in zs[1:]: 
            if z<top-3: hoop(g,c,r-.35,z-.62,z+.62,.38,w,f); f and hoop(g,c,r,z+.5,z+.72,.35,'zincsteel',f)
        for k in range(10): a=np.radians(k*36+9); u=np.array([np.cos(a),np.sin(a)]); bar(g,(*(c+u*(r-.1)),G0),(*(c+u*(r-.1)),top-3.),.62,w)
        h=top-3.6; lathe(g,[(r,h),(r+.15,h+.5),(r+1.9,top-.5),(r+2.,top-.2),(r+1.9,top),(r-1.,top+.1),(r-1.2,top+1.2 if not tall else top+.1)],20,I[w],c=(*c,0),smooth=False,rnd=.5)
        if f: [bar(g,(*(c+u*(r+.1)),h),(*(c+u*(r+1.9)),top-.6),.3,'zincsteel') for u in(np.array([np.cos(a),np.sin(a)]) for a in np.radians(np.arange(0,360,24)))]
        if not tall: continue
        for k in range(4):
            a=np.radians(k*90+40); u=np.array([np.cos(a),np.sin(a)]); v=np.array([-u[1],u[0]]); p=lambda q,s,z:(*(c+u*q+v*s),z); [bar(g,p(1.9,s,top),p(3.2,s*1.3,top+4.3),.5,'zincsteel') for s in(-1.1,1.1)]; bar(g,p(3.2,-1.7,top+4.2),p(3.2,1.7,top+4.2),.6,'zincsteel')
        lathe(g,[(.55,top),(.45,top+10.)],8,I['zincsteel'],c=(*c,0),rnd=.5); [lathe(g,[(.3,top+10+k*.85),(1.25,top+10.1+k*.85),(1.25,top+10.6+k*.85),(.3,top+10.7+k*.85)],10,I['tanboard'],c=(*c,0),smooth=False,rnd=.5) for k in range(6)]; [lathe(g,[(.9,top+4.+k*1.2),(.9,top+4.35+k*1.2)],8,I['zincsteel'],c=(*c,0),smooth=False,rnd=.5) for k in range(5) if f]; mast(g,c,top+15.,top+27.,.2,f)
# ---------------------------------------------------------------- north-west corner
def leaningcrown(g,f):
    """glass front between white piers under a leaning screen of blades, a mast on the roof"""
    Q=A_([(-128.,119.),(-106.,155.),(-142.,172.),(-161.,137.)]); w='panelwhite'; R=52.; G0=-3.
    W,L=face(Q[0],Q[1]); k=L/521.; X=[a*k for a in(0,12,80,95,163,177,332,347,418,434,507,521)]; glaze(g,W,0,L,G0,R,'mintfront',1.35,1.98,.35)
    for a,b in zip(X[::2],X[1::2]): bump(g,W,a,b,G0,R+6.,.75,w,.35)
    bump(g,W,0,L,R,R+2.6,.5,'panelivory',.35); f and [bump(g,W,0,L,z,z+.1,.56,'paleslab',.35) for z in np.arange(R+.4,R+2.5,.55)]; quad(g,W,(0,.3,R),(L,.3,R),(L,.3,R+8.),(0,.3,R+8.),'sheetgrey')
    P=lambda x,y,z:(W@A_([x,y,z,1.]))[:3]
    for z in np.linspace(R+3.1,R+8.3,8 if f else 4): y=-.4-(z-R-2.6)*.30; h=.24 if f else .5; g.add(np.array([P(.3,y,z-h),P(L-.3,y,z-h),P(L-.3,y-.25,z+h),P(.3,y-.25,z+h)]),[[0,1,2,3]],None,I['tanboard'],.5)
    for x in(0.35,X[3]+.6,X[7]+.6,L-.35): bar(g,P(x,-.4,R+2.4),P(x,-2.4,R+8.9),.9,w)
    bar(g,P(0,-2.5,R+8.9),P(L,-2.5,R+8.9),.8,w); bar(g,P(0,-.5,R+2.7),P(L,-.5,R+2.7),.5,w)
    for a,b,z in((0,X[2],13.),(X[8],L,20.)): bump(g,W,a-.3,b+1.,8.,z,1.6,'mintfront'); glaze(g,W,a-.3,b+1.,8.,z,'mintfront',1.35,1.98,-1.63)
    bump(g,W,0,L,6.6,8.2,1.9,w); quad(g,W,(0,-.9,G0),(L,-.9,G0),(L,-.9,6.6),(0,-.9,6.6),'glass'); [bump(g,W,x-.4,x+.4,G0,6.6,1.4,w) for x in np.linspace(.6,L-.6,7)]; bump(g,W,X[4],X[7],9.,21.,.9,'blackstone')
    W,l=face(Q[1],Q[2]); wall(g,W,0,4.,G0,R+7.5,w,f); glaze(g,W,4.,13.,G0,R,'inkfront',1.5,1.98); wall(g,W,13.,l,G0,R,w,f); holes(g,W,15.,l-1,5.,3.96,11,3.6,1.9,1.7,1.1,'inkfront',f); bump(g,W,0,l,R,R+1.4,.4,w)
    for i in(2,3): W,l=face(Q[i],Q[(i+1)%4]); wall(g,W,0,l,G0,R+1.4,w,f); holes(g,W,2.,l-2,5.,3.96,11,4.4,2.2,1.7,1.1,'inkfront',f)
    flat(g,Q,R+.3,'sheetgrey'); plantroom(g,Q,R+.3,f,8,8.); panelled(g,[(-146,142),(-136,137),(-130,148),(-140,153)],R,R+5.5,w,f,lip=0)
    c=A_((-133.,124.)); H1=R+24.
    for sx,sy in((-1,-1),(1,-1),(1,1),(-1,1)): bar(g,(c[0]+sx*.9,c[1]+sy*.9,R),(c[0]+sx*.6,c[1]+sy*.6,R+18.),.28,'towerwhite')
    for z in(8.,12.5): lathe(g,[(1.9,R+z),(1.9,R+z+1.1)],8,I['zincsteel'],c=(*c,0),smooth=False,rnd=.5)
    f and [bar(g,(c[0]-.8*s,c[1]-.8,R+z),(c[0]+.8*s,c[1]-.8,R+z+2),.14,'towerwhite') for z in range(0,18,2) for s in(1,-1)]; mast(g,c,R+17,H1,.16,f)
def curvedhotel(g,f):
    """tower with a bowed front of green glass and sides of grey stone over a wide stone base"""
    B=[(-114.,242.),(-62.,235.),(-84.,172.),(-130.,189.)]; st='stonepanel'; b='panelivory'; Z=27.; TOP=87.; K=panelled(g,B,-3.,Z,b,f,'paleslab')
    for i in range(4):
        W,l=face(K[i],K[(i+1)%4]); bump(g,W,0,l,-3,3.4,.3,'glass'); bump(g,W,0,l,3.4,4.5,1.6,'sheetgrey'); f and [bump(g,W,x-.4,x+.4,-3,3.4,.6,b) for x in np.arange(1.,l,6.)]
        a,c=K[i],K[(i+1)%4]; m=(a+c)/2
        if m[0]>-80: bump(g,W,l*.30,l*.66,17.,24.,.5,'cleanwhite'); bump(g,W,l*.66,l*.9,7.,23.,.4,'inkfront')
        elif m[1]<190: bump(g,W,l*.25,l*.75,15.,23.,.5,'cleanwhite'); holes(g,W,2.,l-2,5.,4.2,2,5.,3.2,2.2,.9,'inkfront',f)
    C=A_([(-102.,183.),(-95.,184.6),(-88.,189.6),(-82.,196.3),(-76.,206.3),(-71.6,218.),(-68.5,231.)]); curved(g,C,[Z,TOP],'mintfront',(1.5,1.8),smooth=True); fh=3.53
    for z in np.arange(Z+fh,TOP+.1,fh): curved(g,C,[z-.16,z+.16],'inkmetal',out=lambda q:.85); t=np.gradient(C,axis=0); t/=np.hypot(*t.T)[:,None]; o=C+np.c_[t[:,1],-t[:,0]]*.85; [g.add(np.array([(*C[i],z+s*.16),(*o[i],z+s*.16),(*o[i+1],z+s*.16),(*C[i+1],z+s*.16)]),[[0,1,2,3] if s>0 else [3,2,1,0]],None,I['inkmetal'],.5) for i in range(len(C)-1) for s in(-1,1)]
    R=[tuple(C[-1]),(-111.,237.),(-125.,191.),tuple(C[0])]
    for i in range(3):
        W,l=face(R[i],R[i+1]); wall(g,W,0,l,Z,TOP+2.,st,False); k=max(1,round(l/3.1)); n=17
        holes(g,W,.6,l-.6,Z,fh,n-3,3.1,1.9,2.,.85,'inkfront',f,rim='slatepanel'); holes(g,W,.6,l-.6,Z+(n-3)*fh,fh,3,3.1,2.3,2.7,.4,'blackmetal',False)
        if f: [bump(g,W,x-.28,x+.28,Z,TOP+2,.14,st) for x in np.linspace(.3,l-.3,k+1)]
    flat(g,np.r_[C,A_(R[1:3])],TOP,'sheetgrey'); o=C[1:]+np.array([1.2,-.6]); P=[(*p,TOP+2.6) for p in o]
    for a,b_ in zip(P,P[1:]): bar(g,a,b_,.35,'postred'); bar(g,(a[0],a[1],TOP+.2),a,.22,'inkmetal'); bar(g,(a[0],a[1],TOP+.2),b_,.16,'inkmetal'); bar(g,(a[0]-3.,a[1]+1.6,TOP+.2),a,.16,'inkmetal')
    c=A_((-69.5,229.)); lathe(g,[(.9,TOP-30),(.8,TOP+4),(.35,TOP+4.2),(.1,TOP+16)],8,I['towerwhite'],c=(*c,0),rnd=.5)
def bandtower(g,f):
    """office tower of white bands and blue glass with cut corners, on a white base with a stepped glass hall"""
    w='towerwhite'; T_=A_([(-60.,249.),(-52.5,256.),(-53.5,305.),(-60.,311.),(-88.,311.),(-95.,304.),(-95.,259.),(-84.,249.)]); n=len(T_); Z=33.; TOP=146.; fh=4.; P=ccw(T_); G0=-3.
    for i in range(n):
        W,l=face(P[i],P[(i+1)%n]); wall(g,W,0,l,G0,Z,w,f,jx=2.4,jz=1.35); l>9 and holes(g,W,1.,l-1,13.,4.,5,4.,2.9,1.9,1.,'bluefront',f); glaze(g,W,0,l,Z,TOP-9.,'bluefront',2.,fh/2,.12); wall(g,W,0,l,TOP-9.,TOP,w,f,jx=2.4,jz=1.35); [quad(g,W,(x,-.03,TOP-8.6),(x+1.5,-.03,TOP-8.6),(x+1.5,-.03,TOP-7.4),(x,-.03,TOP-7.4),'inkfront') for x in np.arange(.6,l-1.6,2.)]
        for j,z in enumerate(np.arange(Z,TOP-9.,fh)): bump(g,W,0,l,z,z+1.25,.22,w,.12); f and quad(g,W,(0,.08,z+2.2),(l,.08,z+2.2),(l,.08,z+2.3),(0,.08,z+2.3),w)
        for z in(Z+4*fh,Z+13*fh): bump(g,W,0,l,z+1.3,z+fh-.2,.1,'blackmetal',.12)
        bump(g,W,0,l,G0,5.5,.3,'inkfront'); bump(g,W,0,l,5.5,6.8,.8,w)
    flat(g,P,TOP-.8,'sheetgrey'); c=A_((-84.,292.))
    for sx,sy in((-1,-1),(1,-1),(1,1),(-1,1)): bar(g,(c[0]+sx*1.6,c[1]+sy*1.6,TOP-1),(c[0]+sx*.5,c[1]+sy*.5,TOP+20),.3,'steel')
    f and [bar(g,(c[0]-1.3*s,c[1]-1.3,TOP+z),(c[0]+1.3*s,c[1]-1.3,TOP+z+3),.16,'steel') for z in range(0,18,3) for s in(1,-1)]; mast(g,c,TOP+19,TOP+31,.16,f)
    B=[(-88.,313.),(-88.,321.),(-79.,337.),(-69.,337.),(-69.,349.),(-28.,350.),(-29.,325.),(-35.,325.),(-54.,306.)]; K=panelled(g,B,G0,31.,w,f,'paleslab',2.4,1.35)
    for i in range(len(K)): W,l=face(K[i],K[(i+1)%len(K)]); l>8 and (holes(g,W,1.,l-1,21.,4.3,2,4.2,3.2,2.1,1.1,'bluefront',f),bump(g,W,0,l,G0,5.,.3,'inkfront'))
    a,b=A_((-52.5,300.)),A_((-35.,325.)); W,l=face(a,b); S=[(26.,.0),(18.5,-.4),(12.,-5.5),(5.,-10.)]
    for (z1,y1),(z0,y0) in zip(S,S[1:]):
        m=1. if y0<-1 else 0.; V=[(W@A_([x,y,z,1]))[:3] for x,y,z in((0-m*(-y0)*.35,y0,z0),(l+m*(-y0)*.35,y0,z0),(l+(-y1)*.35*(y1<-1),y1,z1),(0-(-y1)*.35*(y1<-1),y1,z1))]; g.add(np.array(V),[[0,1,2,3]],[[(0,0),(18,0),(18,4),(0,4)]],I['inkfront'],.5); [bar(g,V[0]*(1-t)+V[1]*t,V[3]*(1-t)+V[2]*t,.5,w) for t in np.linspace(0,1,7 if f else 5)]; bar(g,V[0],V[1],.8,w)
    flat(g,[(W@A_([x,y,0,1]))[:2] for x,y in((0,0),(l,0),(l,9),(0,9))],26.,'paleslab')
def outlet(g,f):
    """shopping block of pale panels under a broad grey tower whose middle is a field of dark glass"""
    Q=[(-126.,321.),(-192.,322.),(-190.,261.),(-128.,260.)]; K=panelled(g,Q,-2.,40.,'panelwhite',f,'paleslab',jx=4.,jz=2.1); P=panelled(g,[(-132.,314.),(-186.,315.),(-184.,273.),(-134.,272.)],39.,92.,'stonepanel',False)
    for i in range(4):
        W,l=face(K[i],K[(i+1)%4]); bump(g,W,l*.2,l*.55,16.,34.,.4,'inkfront'); bump(g,W,0,l,-2,5.,.4,'glass'); W,l=face(P[i],P[(i+1)%4]); holes(g,W,1.,l*.2,42.,3.9,12,3.4,2.,1.9,1.,'inkfront',f); holes(g,W,l*.8,l-1,42.,3.9,12,3.4,2.,1.9,1.,'inkfront',f)
        for k,(a,b) in enumerate(((.22,.78),(.27,.73),(.32,.68))): z=40.+k*15; glaze(g,W,l*a,l*b,z,z+15.,'inkfront',1.8,1.95,-.05-.0*k); [bump(g,W,l*a,l*b,q,q+.9,.5,'stonepanel') for q in np.arange(z+3.,z+15.5,3.9)]; [bump(g,W,l*c-.6,l*c+.6,z,z+15.,1.1,'stonepanel') for c in(a,b)]
    panelled(g,[(-175,285),(-145,285),(-145,304),(-175,304)],91.,98.,'stonepanel',False,lip=0)
# ---------------------------------------------------------------- south side
def glassbox(g,f):
    """white wall with small windows, a tall glass box beside it on the road and a fin-lined crown"""
    Q=A_([(-75.,-62.),(-104.,-50.),(-130.,-117.),(-102.,-128.)]); w='panelwhite'; TOP=50.; G0=-4.; W,l=face(Q[0],Q[1])
    wall(g,W,0,12.5,G0,TOP+2,w,f); holes(g,W,1.,12.,8.,3.9,11,3.6,1.5,1.9,1.,'inkfront',f); glaze(g,W,12.5,l,G0,TOP,'mintfront',1.5,1.95,.4); bump(g,W,14.5,l+1.,G0+8,TOP-9.,2.2,'mintfront'); glaze(g,W,14.5,l+1.,G0+8,TOP-9.,'mintfront',1.5,1.95,-2.23); bump(g,W,24.,l+.6,8.,34.,2.6,'inkfront')
    for z in np.arange(7.8,TOP,3.9): bump(g,W,12.5,l,z-.1,z+.1,.12,'towerwhite',.4); f and bump(g,W,14.5,l+1.,z-.08,z+.08,2.3,'towerwhite') if z<TOP-9 else None
    for i in(1,2,3):
        W,l=face(Q[i],Q[(i+1)%4]); a=26. if i==1 else 0.
        if a: glaze(g,W,0,a,G0,TOP,'mintfront',1.5,1.95); bump(g,W,3.,a-3,10.,36.,.5,'cleanwhite'); [bump(g,W,0,a,z-.1,z+.1,.15,'towerwhite') for z in np.arange(7.8,TOP,3.9)]
        wall(g,W,a,l,G0,TOP,w,f); holes(g,W,a+1,l-1,8.,3.9,10,4.2,2.,1.9,1.,'inkfront',f)
    flat(g,Q,TOP-.3,'sheetgrey'); plantroom(g,Q,TOP-.3,f,9); C=Polygon(Q).buffer(-.6).exterior.coords[:-1]; K=ccw(A_(C))
    for i in range(4): W,l=face(K[i],K[(i+1)%4]); [bump(g,W,x-.1,x+.1,TOP-.4,TOP+3.4,.3,'towerwhite') for x in np.arange(.3,l,1.5 if f else 4.)]; bump(g,W,0,l,TOP+3.4,TOP+4.,1.4,'towerwhite',.7)
    c=A_((-94.,-62.)); [bar(g,(c[0]+2.4*np.cos(a),c[1]+2.4*np.sin(a),TOP),(c[0]+.35*np.cos(a),c[1]+.35*np.sin(a),TOP+17),.3,'towerwhite') for a in np.radians((45,135,225,315))]; [lathe(g,[(2.3-k*.38,TOP+2+k*3),(2.3-k*.38,TOP+2.3+k*3)],8,I['towerwhite'],c=(*c,0),smooth=False,rnd=.5) for k in range(5)]; mast(g,c,TOP+16,TOP+38,.2,f)
def darkmiddle(g,f):
    """office with a dark green glass front between two white end walls"""
    Q=A_([(86.,-47.),(60.,-37.),(46.,-72.),(72.,-82.)]); w='panelwhite'; TOP=49.; G0=0.
    for i in range(4):
        W,l=face(Q[i],Q[(i+1)%4])
        if i%2: c=l-5.5 if i==1 else 0.; glaze(g,W,5.5 if i==3 else 0.,l if i==3 else l-5.5,G0,TOP,'greenfront',1.5,1.85,.3); bump(g,W,c,c+5.5,G0,TOP+3.5,.6,w,.3); [bump(g,W,5.5 if i==3 else 0.,l if i==3 else l-5.5,z-.08,z+.08,.08,'inkmetal',.3) for z in np.arange(4.5,TOP,3.7)]; bump(g,W,l*.42,l*.5,20.,42.,.35,'bluefront',.3)
        else: wall(g,W,0,l,G0,TOP+2,w,f); holes(g,W,1.,l-1,4.5,3.7,12,3.6,1.5,1.8,1.,'inkfront',f); bump(g,W,l-4.5 if i==0 else 0.,l if i==0 else 4.5,G0,TOP+4.,.5,w)
    flat(g,Q,TOP-.4,'sheetgrey'); parapet(g,Q,TOP-.6,w,1.2,.4); panelled(g,[(62,-62),(74,-66),(70,-76),(58,-71)],TOP-.4,TOP+4,w,False,lip=0)
def ribbonhotel(g,f):
    Q=A_([(-123.,-134.),(-144.,-126.),(-159.,-139.),(-164.,-156.),(-141.,-161.),(-129.,-154.)]); K=panelled(g,Q,-3.,72.,'wallpale',False)
    for i in range(len(K)): W,l=face(K[i],K[(i+1)%len(K)]); l>6 and holes(g,W,.8,l-.8,7.,3.35,19,3.2,2.1,1.9,.8,'inkfront',False); bump(g,W,0,l,-3,5.,.3,'inkfront')
# ---------------------------------------------------------------- behind the park
def loggiahall(g,f):
    """low hall of pale stone: two rows of upright windows, a dark open gallery under a thin wide roof"""
    Q=A_([(204.,84.),(232.,87.),(235.,97.),(241.,95.),(255.,165.),(243.,177.),(204.,173.),(211.,112.),(202.,111.)]); K=ccw(Q); n=len(K); s='panelivory'; Z=22.; TOP=28.; G0=-1.
    for i in range(n):
        W,l=face(K[i],K[(i+1)%n]); wall(g,W,0,l,G0,Z,s,f,jx=2.4,jz=1.1)
        if l<8: continue
        for a in np.arange(5.,l-7,12.6): [(quad(g,W,(a+x,-.03,z),(a+x+1.2,-.03,z),(a+x+1.2,-.03,z+h),(a+x,-.03,z+h),'inkfront'),f and bump(g,W,a+x-.1,a+x+1.3,z-.2,z,.18,'paleslab')) for x in(0,2.1,4.2,6.3) for z,h in((13.6,4.2),(7.6,3.6))]
        glaze(g,W,.6,l-.6,Z,TOP-.4,'inkfront',2.4,2.8,2.2); [bump(g,W,x-.25,x+.25,Z,TOP-.2,.5,'inkmetal',.8) for x in np.linspace(.8,l-.8,max(2,round(l/(4. if f else 8.))))]; bump(g,W,0,l,Z,Z+.9,.25,s); shops(g,W,l*.2,l*.8,G0,4.4,f,i,.3,s)
    plantroom(g,[(210,125),(236,125),(244,170),(210,166)],TOP+.5,f,4,8.); flat(g,K,Z+.02,'paleslab'); R=ccw(A_(Polygon(K).buffer(1.9,join_style=2).simplify(.8).exterior.coords[:-1])); flat(g,R,TOP+.5,'sheetgrey'); flat(g,R,TOP,'inkmetal',False); [(lambda a:quad(g,a[0],(0,0,TOP),(a[1],0,TOP),(a[1],0,TOP+.5),(0,0,TOP+.5),'inkmetal'))(face(R[i],R[(i+1)%len(R)])) for i in range(len(R))]; panelled(g,[(215,120),(232,120),(235,140),(216,140)],TOP+.4,TOP+4.4,'zincsteel',False,lip=0); bump(g,face(K[0],K[1])[0],0,7.,Z+1,TOP-.5,.9,'goldsand' if False else 'tanboard')
def louvreblock(g,f):
    """white panelled market hall: louvres in a grid along its top, narrow strips of glass lower down, a plain bay in front"""
    Q=A_([(133.,238.),(142.,238.),(181.,217.),(184.,219.),(180.,296.),(130.,294.)]); w='panelwhite'; K=panelled(g,Q,-2.,33.,w,f,jx=2.2,jz=1.5); n=len(K)
    for i in range(n):
        W,l=face(K[i],K[(i+1)%n])
        if l<12: continue
        for z in(12.6,17.2,21.8,26.4): [(bump(g,W,x,x+3.,z,z+3.5,-.05,'blackmetal',.0) if False else quad(g,W,(x,-.03,z),(x+3.,-.03,z),(x+3.,-.03,z+3.5),(x,-.03,z+3.5),'inkmetal'),f and [quad(g,W,(x,-.05,z+k*.5),(x+3.,-.05,z+k*.5),(x+3.,-.05,z+k*.5+.14),(x,-.05,z+k*.5+.14),'zincsteel') for k in range(1,7)]) for x in np.arange(l*.74,l-3.4,3.8)]
        bump(g,W,l*.06,l*.58,-2,28.,2.6,'panelivory'); V=W.copy(); V[:3,3]=(W@A_([0,-2.6,0,1]))[:3]; f and wall(g,V,l*.06,l*.58,-2,28.,'panelivory',True,-.03,2.2,1.5)
        for x in(l*.40,l*.53): glaze(g,V,x,x+1.9,2.,24.,'tealfront',1.,2.2,-.05)
        shops(g,W,l*.6,l,-2,4.5,f,i); bump(g,W,0,l,4.5,5.4,1.6,'sheetgrey')
    panelled(g,[(150,262),(168,262),(168,278),(150,278)],32.4,37.,w,False,lip=0); plantroom(g,K,32.4,f,3)
def crescent(g,f):
    """curved mall of plain grey panels with a ribbon of glass under its rim and a pair of round glass lifts; a tower of silver and glass chequers beside a dark slab"""
    M_=A_([(71,350),(47,349),(51,328),(53,318),(57,303),(62,291),(71,283),(90,270),(113,261),(120,284),(102,292),(85,304),(79,319),(75,334)]); K=ccw(M_); n=len(K); r=np.random.default_rng(4); c='stonepanel'; TOP=36.
    for i in range(n):
        W,l=face(K[i],K[(i+1)%n]); wall(g,W,0,l,-2,TOP,c,f,jx=2.4,jz=1.8); shops(g,W,0,l,-2,4.6,f,i); bump(g,W,0,l,4.6,5.4,1.4,'sheetgrey')
        if max(K[i][1],K[(i+1)%n][1])<330 and K[i][0]<95: glaze(g,W,0,l,27.5,30.,'tealfront',1.6,2.5,-.03)
        if f and l>8: [quad(g,W,(x-e,-.04,z-e),(x+e,-.04,z-e),(x+e,-.04,z+e),(x-e,-.04,z+e),'whiteglass') for x,z,e in zip(r.uniform(1,l-1,int(l*.7)),r.uniform(8,26,int(l*.7)),r.uniform(.12,.26,int(l*.7)))]
    flat(g,K,TOP-.5,'paleslab'); parapet(g,K,TOP-.8,c,1.2,.4); plantroom(g,[(66,290),(90,272),(112,264),(117,282),(86,300),(66,300)],TOP-.5,f,6)
    for p in((80.6,274.4),(77.6,276.9)): drum(g,p,1.9,[-2.,41.],'clearfront',f,(1.2,2.)); [hoop(g,p,1.9,z,z+.25,.12,'towerwhite',f) for z in np.arange(2.,41.,4. if f else 13.)]; lathe(g,[(2.1,40.6),(2.1,42.2)],12,I['zincsteel'],c=(*p,0),rnd=.5)
    T_=A_([(68,350),(72,334),(75,321),(71,311),(65,309),(57,315),(52,321),(50,335)]); K=ccw(T_); n=len(K); z1=lambda p:86.-(p[1]-309)*.12
    for i in range(n):
        a,b=K[i],K[(i+1)%n]; W,l=face(a,b); za,zb=z1(a),z1(b); z=min(za,zb)-1.; glaze(g,W,0,l,TOP,z,'clearfront',1.5,1.75); m=max(1,round(l/1.5)); k=int((z-TOP)/1.75)
        m=max(1,round(l/1.15)); cells=[(u,v) for u in range(m) for v in range(k) if r.random()<.5] if f else []; [quad(g,W,(u*l/m,-.05,TOP+v*1.75),((u+1)*l/m,-.05,TOP+v*1.75),((u+1)*l/m,-.05,TOP+(v+1)*1.75),(u*l/m,-.05,TOP+(v+1)*1.75),'silverskin',r.uniform(.2,.9)) for u,v in cells]
        f or [bump(g,W,0,l,q-.4,q+.5,.06,'silverskin') for q in np.arange(TOP+3.5,z,3.5)]
        bar(g,(*a,za+5),(*b,zb+5),.5,'towerwhite'); [bar(g,(*(a+(b-a)*s),z),(*(a+(b-a)*s),za+(zb-za)*s+5),.26,'towerwhite') for s in np.arange(0,1,1/max(1,round(l/(2.4 if f else 5.))))]; [bar(g,(*a,z+h),(*b,z+h),.2,'towerwhite') for h in((2.,4.) if f else (3.,))]
    flat(g,K,z1((60,349))-2.5,'sheetgrey'); P=panelled(g,[(46.6,349.),(50.4,328.),(52.4,318.5),(56.6,321.),(52.6,350.)],-2.,85.,'inkmetal',False)
    for i in range(len(P)): W,l=face(P[i],P[(i+1)%len(P)]); l>9 and holes(g,W,1.,l-1,8.,3.5,21,5.,.9,2.6,.4,'clearfront',f)
def lowmarket(g,f):
    Q=A_([(229,235),(230,222),(227,212),(220,206),(212,204),(204,206),(195,213),(192,220),(191,233)]); K=panelled(g,Q,-2.,14.,'wallpale',f); plantroom(g,Q,13.4,f,5,7.); [(lambda a,i:(a[1]>5 and [glaze(g,a[0],.4,a[1]-.4,z,z+2.2,'inkfront',1.6,2.2,-.03) for z in(6.5,10.3)],shops(g,a[0],0,a[1],-2,5.,f and a[1]>5,i,.3)))(face(K[i],K[(i+1)%len(K)]),i) for i in range(len(K))]
def group(c,*B):
    def make():
        S=[H.Scene(),H.Scene()]
        for s,f in zip(S,(False,True)): [b(s.g(b.__name__),f) for b in B]
        F,N,P=centred(c,S[0],S[1],[]); return F,N,P
    return make
MAKE=dict(ddpwest=group((-190.,10.),glasstower,netblock),ddpnorthwest=group((-100.,230.),leaningcrown,curvedhotel,bandtower,outlet),ddpsouth=group((-45.,-80.),glassbox,darkmiddle,ribbonhotel),ddpeast=group((165.,215.),loggiahall,louvreblock,crescent,lowmarket))
