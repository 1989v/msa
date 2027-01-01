"""The lie of the six hills of the lake garden, above the water (metres, map frame). Lines traced on the aerial picture, heights read off the oblique photograph."""
import numpy as np, scipy.sparse as sp
from scipy.sparse.linalg import spsolve
from shapely.geometry import Polygon,LineString,Point
from shapely import points,contains,prepare
WATER=-1.2; SHORE=.75
LAKE=[(-50.5,-137.2),(12.7,-69.0),(23.4,-52.1),(25.3,-48.5),(28.4,-38.5),(29.2,-33.8),(29.4,-28.2),(28.5,-19.0),(26.4,-8.1),(24.4,-3.2),(22.3,1.1),(20.2,4.9),(14.7,12.1),(10.9,15.5),(5.3,19.0),(-3.2,22.4),(-8.5,23.4),(-13.4,24.0),(-20.0,25.9),(-24.9,27.7),(-26.8,30.4),(-28.0,33.5),(-28.7,40.3),(-28.2,53.8),(-28.3,62.0),(-29.1,66.2),(-30.4,70.0),(-33.9,76.5),(-36.9,79.5),(-52.5,87.7),(-42.8,91.5),(-26.0,81.3),(-22.9,81.0),(-14.2,84.8),(-11.5,93.1),(15.1,102.5),(21.9,101.5),(37.9,108.2),(46.0,115.0),(54.9,118.2),(63.0,121.0),(72.6,118.5),(93.3,123.7),(91.1,131.3),(114.3,139.0),(116.4,134.5),(137.2,141.3),(140.0,135.6),(140.2,128.8),(138.0,117.1),(136.9,106.3),(137.2,99.7),(141.3,87.4),(147.3,77.9),(152.8,70.7),(159.2,64.2),(169.0,60.8),(187.3,60.8),(196.0,63.8),(209.4,72.8),(224.5,84.0),(233.9,88.8),(231.8,82.0),(235.9,71.0),(239.8,71.4),(242.1,62.1),(234.2,38.4),(231.0,28.7),(227.8,18.6),(234.5,-8.6),(239.3,-11.6),(239.8,-19.1),(242.0,-28.5),(242.3,-33.4),(241.6,-39.0),(232.2,-58.0),(226.8,-62.4),(221.8,-64.8),(209.3,-64.1),(211.4,-60.4),(213.4,-55.9),(213.3,-50.9),(211.7,-45.0),(208.5,-39.9),(204.0,-36.9),(196.2,-34.0),(187.6,-33.9),(76.9,-53.7),(45.1,-63.3),(30.3,-70.8),(12.7,-82.7),(-44.3,-142.8),(-46.8,-141.5),(-53.1,-147.1),(-56.3,-144.2)]
ISLE=[(63.9,34.8),(67.4,24.7),(71.4,15.3),(79.3,3.1),(84.8,-1.2),(96.9,-5.7),(109.6,-5.3),(122.5,-1.0),(136.2,9.0),(142.1,14.5),(144.2,20.4),(134.8,57.4),(130.2,72.7),(126.2,79.8),(118.4,83.2),(112.2,83.5),(97.1,78.8),(86.2,73.2),(71.9,61.7),(66.2,52.6),(63.5,41.5)]
P0=[(86,2.5),(90,1.3),(97,.3),(105,2),(112,5.5),(118,11),(122.5,19),(125.5,28),(126,34),(125,44),(122,55),(118.5,61.5),(113,66),(108,67.3),(102,66.5),(95,65),(88,62),(82,56),(78.5,50),(77,44),(77,36),(79,28),(83,21),(88,16),(93,14.5),(100,15.2),(106,20),(109,26),(110,33),(109,42),(106,49),(103,53),(99,54.2),(94,53.8),(89.5,50.5),(87.3,45),(86.5,38),(87.3,32),(89,28.5),(91.5,26.5),(93,28)]
Q0=[(72.5,27),(75,21.5),(79,15.5),(84,11),(89,8),(95,7),(102,8),(109,11.5),(114,17.5),(117,25),(117.7,33),(116.5,43),(113,51),(108,57),(102,60.3),(97,60),(91,57.5),(86,53),(83,46),(82.3,38),(83,31),(86,25),(90,21),(94.5,19.5),(99,21.5),(103,26),(105.5,32),(105.5,38),(104,44),(101,47.8),(98,48.5)]
SUMMIT=[(91,29),(94,28.2),(96.6,30.5),(98.6,35),(99.8,41),(99.5,46.5),(97.5,49.3),(94.6,49),(92.4,46),(90.6,41),(89.6,35.5),(89.6,31.5)]
def along(l,ks):
    """a line with a height at each of its points, from heights given at distances along it"""
    l=np.array(l,float); s=np.r_[0,np.cumsum(np.hypot(*np.diff(l,axis=0).T))]; a,b=np.array(ks,float).T; return [[round(float(x),2),round(float(y),2),round(float(z),2)] for (x,y),z in zip(l,np.interp(s,a,b))]
P=along(P0,[(0,1.5),(30,1.35),(60,1.5),(85,2.1),(273,14.0)]); Q=along(Q0,[(0,1.7),(12,1.9),(110,7.5),(142,9.4),(194,13.7),(215,14.0)])
INJE=[(-52,-115.5,.9),(-47,-112,1.7),(-43,-108,2.6),(-37,-101,4.),(-30,-94,5.4),(-20,-83,7.1),(-12,-74,8.4),(-7,-64,9.4),(-4,-54,10.2),(-2.6,-44,10.9),(-3,-34,11.9),(-5.5,-26,12.7),(-9,-20,13.2)]
INJE_TOP=[(-1.5,-30),(-1.6,-22),(-2.5,-14),(-5,-8),(-9,-4),(-13,-2.6),(-17,-4.5),(-19,-9),(-18,-14),(-14,-18.5),(-9.5,-22),(-6.5,-26),(-4.6,-30)]
HAE=[(-34,-157,.9),(-30,-151,1.6),(-20,-138,3.3),(-10,-126,4.9),(0,-114.5,6.4),(10,-104,7.8),(20,-96,9.),(30,-89,10.),(40,-83.5,10.9),(50,-80,11.7),(58,-78,12.3)]
HAE_TOP=[(58,-76.6),(66,-75.2),(74,-75),(82,-76),(89,-78.5),(93.5,-82),(94,-85.5),(91,-88),(86,-88.7),(80,-87),(75,-83.5),(70,-81),(62,-79.6),(58,-79.4)]
LOW=[(-33,-157,.9),(-24,-148,1.1),(-10,-135,1.7),(0,-127.5,2.2),(10,-118,2.9),(16,-110,3.5),(24,-103.5,4.1),(32,-101.2,4.4),(40,-100.8,4.4),(48,-102.5,4.1),(56,-106,3.6),(63,-111,3.1),(71,-115.5,2.7),(80,-118.3,2.4),(90,-119.2,2.2),(98,-118,2.),(108,-114.5,1.8),(117,-110,1.6),(123,-104,1.5),(127,-97,1.4),(128,-84,1.3),(128.5,-75,1.3),(127,-72.5,1.3)]
FAN=[(199,-68.5,1.1),(192,-70,1.9),(186,-73.5,3.),(183,-79,4.2),(181,-88,6.),(179.5,-97,7.4),(177.5,-106,8.6),(174,-114,9.5),(169,-121,10.),(160,-129,10.2),(152,-132.5,10.2),(143,-132,9.8),(130,-130.3,8.5),(120,-129.5,7.4),(110,-130,6.2),(100,-132.5,5.1),(88,-139,3.7),(72,-149.5,2.),(60,-159,1.)]
ANG=[(150,-57.5,8.),(155,-54,7.8),(162,-50.8,7.2),(170,-48.6,6.5),(180,-47,5.5),(187,-46.8,4.7),(193,-48.2,3.9),(198,-51.5,3.),(200.5,-56,2.2),(200.5,-61,1.6),(199.5,-67,1.1)]
NAN=[(-61,87,.9),(-56,80,1.6),(-52,74,2.7),(-48.5,68,4.),(-46.6,64,4.7)]
SOUTH=[(198,-66.5,1.1),(196,-62,1.2),(191,-58.3,1.3),(184,-57.6,1.4),(179,-60,1.4),(174,-65.5,1.4),(167,-73.5,1.4),(162,-78.8,1.4),(153,-81,1.35),(146,-80.5,1.3),(139,-77.5,1.25),(132.5,-71.5,1.2)]
LAND=[(128.5,-72.5,1.2),(122,-70,1.2),(117,-63.5,1.1),(110,-58.5,1.),(98,-53.4,.8)]
circ=lambda x,y,r,n=24:[(x+r*np.cos(a),y+r*np.sin(a)) for a in np.arange(n)*2*np.pi/n]
Wshore=LINE=None
def field(ring,rimz,lines,flats,feet=(),step=2.,stiff=120.,swell=()):
    """heights inside a ring: a stretched plate that passes through the lines and the level places. Returns x0, y0, step, Z"""
    R=np.array(ring,float); pad=4*step; x0,y0=np.floor(R.min(0)/step)*step-pad; x1,y1=R.max(0)+pad; X=np.arange(x0,x1,step); Y=np.arange(y0,y1,step); nx,ny=len(X),len(Y); N=nx*ny; G=np.stack(np.meshgrid(X,Y,indexing='ij'),-1).reshape(-1,2); poly=Polygon(R); prepare(poly); inn=contains(poly,points(G))
    D=lambda n:sp.diags([1.,-2.,1.],[-1,0,1],shape=(n,n)).tolil()
    def lap(n):
        d=D(n); d[0,:3]=0; d[-1,-3:]=0; return d.tocsr()
    L=(sp.kron(lap(nx),sp.eye(ny))+sp.kron(sp.eye(nx),lap(ny)))/step**2
    g1=sp.kron(sp.diags([-1.,1.],[0,1],shape=(nx-1,nx)),sp.eye(ny))/step; g2=sp.kron(sp.eye(nx),sp.diags([-1.,1.],[0,1],shape=(ny-1,ny)))/step
    rows,cols,vals,rhs,w=[],[],[],[],[]; k=0
    def pin(x,y,z,wt):
        nonlocal k
        i,j=(x-x0)/step,(y-y0)/step; a,b=int(np.clip(i,0,nx-2)),int(np.clip(j,0,ny-2)); u,v=i-a,j-b
        for di,dj,c in((0,0,(1-u)*(1-v)),(1,0,u*(1-v)),(0,1,(1-u)*v),(1,1,u*v)): rows.append(k); cols.append((a+di)*ny+b+dj); vals.append(c*wt)
        rhs.append(z*wt); k+=1
    def walk(l,wt,d=1.):
        l=np.array(l,float); s=np.r_[0,np.cumsum(np.hypot(*np.diff(l[:,:2],axis=0).T))]; t=np.linspace(0,s[-1],int(s[-1]/d)+2); [pin(*(np.interp(t_,s,l[:,i]) for i in range(3)),wt) for t_ in t]
    c=np.c_[R,rimz]; walk(np.r_[c,c[:1]],8.); [walk(l,8.) for l in lines]; [walk(l,3.) for l in feet]
    for q,z in flats:
        p=Polygon(q); prepare(p); [pin(x,y,z,8.) for x,y in G[contains(p,points(G))]]; walk([(x,y,z) for x,y in [*q,q[0]]],8.)
    for n,(x,y) in enumerate(G):
        if not inn[n] and poly.distance(Point(x,y))>3*step: pin(x,y,SHORE,.3)
    C=sp.csr_matrix((vals,(rows,cols)),shape=(k,N)); A=stiff*(L.T@L)+(g1.T@g1+g2.T@g2)+C.T@C; z=spsolve(A.tocsc(),C.T@np.array(rhs)); return X,Y,z.reshape(nx,ny)
def inset(l,d):
    q=LineString(l).offset_curve(d); return [(round(x,2),round(y,2)) for x,y in q.coords]
def shore(a,b): i=[LAKE.index(p) for p in(a,b)]; return LAKE[i[0]:i[1]+1]
# ---- the three pieces of land: outline and the height of its edge
w=inset(shore((-50.5,-137.2),(-52.5,87.7)),.40); WEST=[*w,(-57,86),(-60.5,78),(-62.5,66),(-61.5,54),(-55,45),(-47,41.5),(-41.5,37),(-38.6,22),(-39.4,6),(-47,-4),(-48,-20),(-44,-32),(-38.5,-39.5),(-32.4,-46.5),(-28.8,-55),(-28.3,-65),(-30,-76),(-35,-88.5),(-42.6,-102),(-51.5,-114),(-59.5,-126),(-62.6,-136),(-59.5,-147.5),(-57.2,-145)]
e=inset(shore((213.4,-55.9),(-44.3,-142.8)),.40); SOUTHR=[(207,-63.5),*e,(-47,-145.5),(-53.2,-148.3),(-54.5,-150.5),(-47,-154.5),(-39,-160),(-31,-167),(-15,-172.6),(10,-175),(38,-172.6),(56,-168.5),(68,-162),(84,-151.5),(100,-144),(118,-142.2),(135,-146),(150,-150),(164,-146),(177,-134.5),(187,-120),(191,-105),(193.5,-90),(196,-76),(201.5,-71.3)]
def west():
    n=len(w); z=[SHORE]*n+[.9]*(len(WEST)-n); lawn=[[(-36,40,.95),(-34,20,1.0),(-36,4,1.3),(-42,-8,1.6)],[(-44,46,1.2),(-38,46,1.)]]
    return field(WEST,z,[INJE,NAN],[(INJE_TOP,13.3),(circ(-47,61.6,2.6),4.9)],lawn)
def south():
    n=len(e); z=[SHORE]*(n+1)+[.9]*(len(SOUTHR)-n-1); flat=[[(133,-95),(140,-103),(146,-103),(148,-96),(140,-91),(134,-90)],[(162,-90),(172,-80),(180,-70),(186,-64),(176,-72),(164,-84),(157,-92)],[(112,-54),(117,-56),(122,-64),(116,-60)],[(147,-107),(154,-106.5),(153,-98),(149,-98)]]
    fan=[[(x0*(1-t)+150.5*t,y0*(1-t)-108*t,z0*(1-t)+1.25*t) for t in np.linspace(0,1,9)] for x0,y0,z0 in((123,-129.5,7.8),(143,-132,9.8),(152,-132.5,10.2),(160,-129,10.2),(169,-121,10.),(174,-114,9.5),(178,-101,7.9))]
    return field(SOUTHR,z,[HAE,LOW,FAN,ANG,SOUTH,LAND,*fan],[(HAE_TOP,12.9),(circ(147.5,-60,4.2),8.1),*[(q,1.15) for q in flat]],[[(110,-113.5,1.7),(130,-113.6,1.5),(143,-112.6,1.4)],[(30,-130,3.4),(34,-124,3.6),(20,-136,2.8),(45,-122,3.3)],[(-10,-146,1.1),(5,-155,1.1),(25,-163,1.1),(45,-158,1.2),(60,-148,1.4),(70,-135,1.9),(66,-125,2.2)],[(100,-123,2.3),(115,-121,2.1)]])
def profile(x,y,q,s,top=14.0,foot=.95,k=1.55):
    """the even slope seen in the side view of the hill: height by the share of the way from its foot to the top"""
    a,b=q.exterior.distance(Point(x,y)) if q.contains(Point(x,y)) else 0.,s.distance(Point(x,y)); return foot+(top-foot)*(1-b/(a+b+1e-9))**k
def isle():
    global P,Q
    r=LineString([*ISLE,ISLE[0]]); q=Polygon(ISLE).buffer(-.7); ring=np.array(q.exterior.coords)[:-1].round(2).tolist(); s=Polygon(SUMMIT)
    x0,y0,x1,y1=q.bounds; X=np.arange(x0-4,x1+5.5,1.5); Y=np.arange(y0-4,y1+5.5,1.5); Z=np.array([[profile(x,y,q,s) for y in Y] for x in X])
    def lay(l):
        l=np.array(l,float); z=np.array([profile(x,y,q,s) for x,y in l[:,:2]]); z=np.convolve(np.pad(z,4,mode='edge'),np.ones(9)/9,'valid'); z=np.maximum.accumulate(z) if z[-1]>z[0] else np.maximum.accumulate(z[::-1])[::-1]; return np.c_[l[:,:2],z]
    P,Q=lay(P),lay(Q); return ring,(X,Y,Z)
if __name__=='__main__':
    import os,cv2; S=os.environ['S']; from sc_cam2 import proj,Q as cam
    im=cv2.imread(S+'/sc/doc/obl.jpg'); cols=[(60,60,255),(255,120,40),(40,220,255)]
    for c,(ring,(X,Y,Z)) in zip(cols,((WEST,west()),(SOUTHR,south()),isle())):
        print(Z.max().round(1)); up=cv2.resize(Z,None,fx=6,fy=6,interpolation=cv2.INTER_CUBIC); h=X[1]-X[0]
        for z in (1.2,2,4,6,8,10,12,13.5):
            for l in cv2.findContours((up>z).astype(np.uint8),cv2.RETR_LIST,cv2.CHAIN_APPROX_NONE)[0]:
                l=[(X[0]+(b+.5)/6*h-h/2,Y[0]+(a+.5)/6*h-h/2) for a,b in l[:,0]]; l=[p for p in l if Polygon(ring).contains(Point(*p))]
                if len(l)<4: continue
                p=proj(cam,np.c_[np.array(l),np.full(len(l),z)]); [cv2.circle(im,tuple(int(v) for v in k),0,c,-1) for k in p if 0<k[0]<1600 and 0<k[1]<1122]
        gy,gx=np.gradient(Z,Y[1]-Y[0],axis=1),np.gradient(Z,X[1]-X[0],axis=0); m=np.array([[Polygon(ring).contains(Point(x,y)) for y in Y] for x in X]); s=np.degrees(np.arctan(np.hypot(gx,gy)))[m]; print('slope 50/90/99%',np.percentile(s,[50,90,99]).round(0))
    for l in(P,Q,INJE,HAE,LOW,FAN,ANG,NAN): p=proj(cam,np.array(l)); cv2.polylines(im,[p.round().astype(np.int32)],False,(255,0,255),1,cv2.LINE_AA)
    cv2.imwrite(S+'/sc/land.jpg',im[440:960,520:1600])
