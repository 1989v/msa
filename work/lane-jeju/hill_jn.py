"""terrain of Juknokwon: the surface model smooths the spur over the road; heights are corrected at the corners of the drawn grid"""
import sys,json,os; sys.path.insert(0,os.getcwd()); import numpy as np,land
from scipy.interpolate import RBFInterpolator
sid='tour-128834'; d=json.load(open(f'../../public/dioramas/tours/{sid}.json')); base=land.Relief(d['origin']['lat'],d['origin']['lon'],450); base.settle(pins=[])
# [east, north, height]: the gate yard is five metres over the road and the yard of the pavilion thirteen, read from a photograph taken across the road
WANT=[(66,-284,-41),(74,-291,-41),(58,-276,-41),(52,-286,-41.6),(82,-284,-41),(66,-270,-40.8),(50,-262,-40.6),(48,-250,-40.2),(58,-240,-39.2),(66,-226,-36.9),(70,-205,-34.2),(78,-181,-31),(90,-165,-28.6),(95,-150,-26.6),
 (72,-246,-36.6),(84,-251,-34.2),(92,-252,-33),(100,-246,-33),(112,-240,-33),(122,-235,-33),(104,-238,-32.6),(109,-257,-33.3),(128,-238,-32.8),(130,-222,-31.4),(127,-208,-30.2),(112,-180,-28.4),(118,-268,-38.5),(104,-273,-38.5),(130,-256,-37),(100,-225,-31.6),(112,-210,-30),(92,-215,-32),(86,-232,-34.6)]
HOLD=[(40,-265),(36,-250),(36,-228),(47,-190),(60,-172),(30,-280),(44,-300),(60,-312),(75,-322),(88,-318),(104,-306),(120,-294),(136,-283),(150,-273),(160,-262),(160,-240),(164,-222),(152,-196),(146,-180),(136,-168),(136,-150),(96,-130),(76,-140),(60,-150),(118,-140),(90,-300),(110,-290),(130,-276)]
W=np.array(WANT,float); A=np.array(HOLD,float); P=np.r_[W[:,:2],A]; D=np.r_[W[:,2]-base.at(W[:,0],W[:,1]),np.zeros(len(A))]; f=RBFInterpolator(P,D,kernel='linear',smoothing=.5)
u_=np.array([-.337,.9415]); FOOT=np.array([80.1,-314.4]); HEAD=FOOT+u_*15; GATE=HEAD+u_*1.3; PH=np.array([109.2,-256.9]); e1=np.array([.8973,.4415]); e2=np.array([-.4415,.8973])   # steps, gate, pavilion and its axes
YARDS=[(-41.,[(66.6,-303.3),(83.5,-297.3),(84.5,-284),(72,-270.5),(57,-262),(46,-266),(49,-284),(56,-298)]),(-33.,[(PH+e1*a+e2*b).round(1).tolist() for a,b in((-16,5.),(14,5.),(16.5,10.),(15.5,15.5),(8,18.),(-5,18.),(-12.5,16.),(-15.5,11.))])]
ax,Z=base.drawn; E,N=np.meshgrid(ax,ax,indexing='ij'); from shapely.geometry import MultiPoint; from shapely import contains_xy
ins=contains_xy(MultiPoint(P).convex_hull,E,N); dz=np.where(ins,f(np.c_[E.ravel(),N.ravel()]).reshape(E.shape),0); from shapely.geometry import Polygon,Point
for z_,q in YARDS:
    m=np.array([[Polygon(q).distance(Point(a,b))<(8 if z_<-40 else 7) and not (z_<-40 and b<-300) for b in ax] for a in ax]); dz=np.where(m,z_-.14-Z,dz)
pins=[[int(round(a)),int(round(b)),round(float(z+q),2)] for a,b,z,q in zip(E.ravel(),N.ravel(),Z.ravel(),dz.ravel()) if abs(q)>.12]
rel=land.Relief(d['origin']['lat'],d['origin']['lon'],450); rel.settle(pins=pins)
if __name__=='__main__':
    print(len(pins)); print('       ',*[f'{x:6d}' for x in range(30,175,12)])
    for y in range(-138,-330,-12): print(f'{y:6d}',*[f'{float(rel.at(x,y)):6.1f}' for x in range(30,175,12)])
    print([(x,y,z,round(float(rel.at(x,y)),1)) for x,y,z in WANT])
    import cv2; G=np.arange(-20,180,.5); X,Y=np.meshgrid(G,np.arange(-120,-340,-.5)); H=rel.at(X,Y); im=np.full((*H.shape,3),255,np.uint8); im[(np.floor(H)!=np.floor(np.roll(H,1,0)))|(np.floor(H)!=np.floor(np.roll(H,1,1)))]=(60,60,200); cv2.imwrite(os.path.expandvars('$S/hill_jn.png'),im)
