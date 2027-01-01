"""The park east of Dongdaemun Design Plaza: folded lawns, the city wall with its water gate, gardens laid over excavated foundations, the exhibition halls of cast concrete and the two floodlight towers of the old stadium. Same frame as ddpground.py."""
import numpy as np, hanok as H, functools
from shapely.geometry import Polygon,LineString,LinearRing,Point,box as rect
from shapely.ops import unary_union
import shapely
from kit import *
from parts import I
from masonry import quad,poly,bump,wall,hole,head,ring as arch
from square import deck
from steam import tube
from museumgrounds import along
from steelmuseum import clump
from bamboogrove import hangul
from ddp import _field,ccw,foot_,HALL,MUSE,LAB,pt,normals
from ddpground import centred,kerb,COURT,GATE,RAMPW,RAMPE,SITE,lev,PO,big,cut,sheet,ramp,slope,plan,lay,sized,stones,CAST,MOSAIC,STONE,parapet
EARTH,TRAIL='wetsand','resingravel'; DEEP=-6.5; GROVE,YARD=-2.0,-1.0
WALLIN=[(66.1,224.1),(68.2,214.3),(70.5,206.8),(79.9,184.3),(91.3,164.7),(94.3,160.7),(101.5,152.4),(106.6,147.4),(111.5,150.2)]
WALLOUT=[(111.5,150.2),(118.9,154.5),(114.6,162.4),(107.,159.2),(93.8,179.6),(90.3,188.5),(82.6,208.1),(77.6,222.),(76.2,226.3),(74.5,230.5)]; FOOT=[1.7,-.2,-.6,-1.,-2.6,-3.2,-4.6,-6.,DEEP,DEEP]
WING=[(7.4,-.4),(10.5,-1.3),(13.5,-2.5),(17.,-3.7),(23.2,-5.0),(28.2,-5.0)]; WINGZ=[2.9,2.8,2.5,1.9,1.4,.9]   # boulders that hold the foot of the bank south of the gate: height over the floor
CREST=[((71,226),-1.25),((80,205),-.3),((86,190),.6),((96,172),1.5),((106,156),2.1),((117,157),2.1)]
BANK=[(70.9,250.8),(80,243.5),(87.5,231.5),(93.2,221),(94.6,213),(100.5,199),(104.5,190.5)]; BANKZ=[DEEP,DEEP,-6.1,-5.2,-4.4,-3.1,-2.]
H9=np.array(big(PO([(89.3,231.8),(97.3,227.5),(108.9,225.2),(136.8,208.4),(143.4,202.2),(144.5,199.6),(144.5,197.4),(143.5,194.8),(111.6,187.8),(106.2,189.6),(102.7,195.9),(94.8,216.2),(94.0,221.0),(91.8,225.0),(87.6,228.8)]).difference(LineString(BANK).buffer(2.5,cap_style='flat')).buffer(-.8).buffer(.8)).simplify(.15).exterior.coords)[:-1]   # event hall, standing back from the retaining wall
H10=[(140.4,175.1),(144.0,178.1),(157.3,183.4),(163.6,183.4),(173.5,175.6),(175.0,173.6),(174.8,170.8),(173.7,169.0),(162.6,167.2),(161.8,165.5),(161.4,158.8),(160.1,156.5),(156.9,156.5),(152.4,158.5),(141.9,170.2),(140.2,172.5)]
H12=[(146.0,89.4),(154.2,97.5),(158.9,105.8),(162.1,114.7),(161,116.6),(167.6,115.8),(174.3,115.5),(183.0,116.8),(185.5,117.6),(186.4,108),(184.6,99.8),(184.4,94.3),(183,90),(178.6,85),(176.8,85.9),(173.0,90.5),(170.6,90.9),(165.0,90.5),(156.9,87.4),(153.2,84.9)]
G11=[(150.5,162.5),(146,164.2),(137.5,162.5),(131.5,154.4),(132,146),(136,140),(142.7,137),(145.5,132.5),(143.8,124),(148,118.5),(158,117.4),(167.6,115.4),(183,116.3),(185.6,119),(189.4,129.5),(190.6,139.3),(188.2,154.4),(184,164.5),(177.5,171.5),(173.9,169.2),(162.6,167.2),(161.6,165),(161.4,158.8),(160.1,156.5),(156.9,156.5),(152.4,158.5)]
G13=[(157,64),(153.4,78),(153.4,84.4),(157,86.8),(165,89.8),(172.6,89.8),(176.4,85.6),(186,70),(191.5,60),(192.6,52),(189,47),(177.5,42.5),(171,39.5),(167.5,41),(163.5,48)]
POND=[(173.1,167.1),(178.7,149.4),(168.1,146.1),(162.6,163.9)]
LAWNA=[(67.7,126.5),(67.3,170.8),(69.3,170.8),(77.2,158.5),(82.8,147.8),(87.8,137.3),(90.0,130.4),(90.8,126.1),(90.6,121.3),(88.0,118.4),(72.5,103.3),(68.5,101.8),(66.3,103.5),(66.1,106.9)]
LAWNB=[(80.1,99.8),(98.8,114.3),(104.1,117.5),(114.8,122.5),(119.8,123.9),(126.2,108.0),(128.4,96.6),(100.7,104.3),(96.8,104.3),(78.8,97.6)]
LAWND=[(126.3,129.0),(134.5,134.9),(137.7,135.7),(139.8,135.2),(140.8,132.2),(138.8,122.7),(138.8,119.0),(142.0,116.6),(151.1,112.7),(155.2,111.4),(157.1,110.1),(156.8,108.2),(153.2,103.4),(139.8,94.6),(136.7,93.8),(134.8,94.4),(133.8,97.8),(133.8,100.6),(133.1,105.1),(132.0,109.4),(125.6,126.7)]
LAWNC=[(67.3,76.8),(70.3,77.8),(70.9,81.0),(84.8,89.3),(87.0,84.0),(92.1,85.5),(90.8,92.5),(100.0,94.0),(103.2,93.8),(128.4,86.4),(134.4,65.0),(140.2,52.3),(147.1,40.4),(156.3,23.5),(150.9,21.9),(144.3,21.7),(138.2,23.6),(133.4,31.7),(126.6,46.4),(122.5,49.1),(118.3,49.3),(66.3,43.4),(64.1,44.4),(63.5,47.2)]
LAWNE=[(138.1,80.1),(144.2,61.5),(162.2,24.3),(157.1,22.4),(142.1,52.4),(133.0,78.5)]
HILLS=((LAWNA,[(71,119,2.7),(70.5,126,2.5),(73.5,140,2.6),(71.5,152,2.2),(80,130,1.6),(77,113,1.3)]),(LAWNB,[(98.7,109.5,1.2),(112,112,2.3),(119.5,111,2.5),(122,104,1.3)]),(LAWND,[(141.5,106.5,3.1),(135,116,1.8),(132,127,1.3),(147,106,2.2)]),(LAWNC,[(74,57,3.9),(77,70,3.8),(88,62,5.4),(88,74,4.8),(103,66,5.8),(104,82,3.3),(113,56,5.6),(120,75,2.6),(126,62,2.5),(138,49,4.6),(147,33,4.9),(72,48,2.4),(96,52,4.9)]),(LAWNE,[(146,58,2.7),(153,42,3.7)]))
def crest(P):
    """height of the grass on top of the wall"""
    C=np.array([a for a,_ in CREST],float); return ramp(C,[z for _,z in CREST])(P)
def hill(R,pts):
    o=cut(PO(R),6.); f=_field([*np.c_[o,lev(o)+.1],*pts],.4); return lambda P:np.maximum(f(P),lev(P)+.06)
PATHZ=(-5.5,-4.4,-3.2,-1.9,-.8,0)
def path(P):
    """height of the sunken path, measured along its east side"""
    L=LineString(RAMPE); return np.interp([L.project(Point(p),True) for p in np.atleast_2d(P)[:,:2]],np.linspace(0,1,6),PATHZ)
@functools.lru_cache(None)
def west_():
    """grass between the sunken path and the top of the wall"""
    f0=[GW(*p) for p in WING]; top=[(8.4,-3.5),(11,-2.3),(13.4,-1.35),(15.6,-1.2)]; R=[*[GW(x,0) for x,_ in top[::-1]],*f0,*RAMPE,(117.1,133.1),(120.5,134.5),*WALLIN[::-1]]; q=cut(LineString(RAMPE),5.); w=cut(LineString(WALLIN),5.)
    f=_field([*np.c_[q,path(q)+.1],*np.c_[w,crest(w)],*[(*GW(x,0),z) for x,z in top],*[(*a,DEEP+z-.25) for a,z in zip(f0,WINGZ)],(117.1,133.1,0),(120.5,134.5,0),(113,142.5,1.5)],.3); return R,f
@functools.lru_cache(None)
def east_():
    """hollow outside the wall, falling to the water gate"""
    R=[(80,229),(84.6,232.2),(88.2,230.2),*BANK[3:],(106,184),(120.2,172.6),(120.6,166.1),(125.2,140.5),(124.8,138.3),(120.5,134.5),(111.5,150.2),*WALLOUT[1:]]; w=np.c_[WALLOUT,FOOT]; b=np.c_[BANK,BANKZ][2:]; o=np.array([(106,184),(113,178),(120.2,172.6),(120.6,166.1),(123,152),(125.2,140.5),(124.8,138.3),(120.5,134.5)]); f=_field([*w,*b,*np.c_[o,lev(o)+.05],(80,229,DEEP+.05),(84.6,232.2,-6.2),(84,222,-6.),(88,210,-4.9),(95,196,-3.7),(101,186,-2.9),(110,172,-1.6),(117,165,-.8)],.3); return R,f
SIDE=[(52.7,241.5),(52.5,247),(54.9,252.6),(57.2,256.1),(58.3,256.3),(58.7,254.),(58.2,250),(56.6,246),(55.2,242)]; TOE=LineString([(53.2,240.2),(55.2,242),(56.6,246),(58.2,250),(58.7,254.),(58.5,257.)])
def mound(P): return DEEP+np.minimum(.82*shapely.distance(shapely.points(np.atleast_2d(P)[:,:2]),TOE),2.7)
def courts(S,g,lite):
    """paved floor before the gate and behind it"""
    E=[(61.1,252.5),(70.6,249.5),*BANK[:2],(88.2,230.2),(84.6,232.2),(80,229),(76.2,226.3),(66.1,224.1),(59,243.6)]; f=lambda P:np.interp(P[:,1],[211,227],[-5.5,DEEP]); sheet(g,PO(COURT),f,'soil',5.,edge=4.); sheet(g,PO(E),lambda P:np.full(len(P),DEEP),'soil',5.,edge=4.); sheet(g,PO(SIDE),lambda P:mound(P)+.03,'duff',1.6,edge=1.5)
    r=np.random.default_rng(12); q=PO(SIDE).buffer(-.45); X=[[],[],[]]; x0,y0,x1,y1=q.bounds   # shrubs on the bank beside the gate
    for i in range(3): clump(S,f'ddpshrub{i}',46,.17,(.62,.56,.50),('boxsprig','sprig',.8),r)
    while sum(map(len,X))<34:
        p=np.array([r.uniform(x0,x1),r.uniform(y0,y1)])
        if q.contains(Point(p)): X[int(r.integers(3))].append(T((*p,float(mound(p)[0])+.34),r.uniform(0,6.3),s=r.uniform(.8,1.5)))
    for i in range(3): S.put(f'ddpshrub{i}',X[i])
# ---------------------------------------------------------------- the water gate
def blocks(g,W,x0,x1,z0,z1,hs,ws,pool,r,avoid=None,p=(.03,.12),y=0.):
    """squared stones in rough courses, each standing a little differently out of the wall"""
    z=z0
    while z<z1-.08:
        h=min(r.uniform(*hs),z1-z); h=z1-z if z1-z-h<.18 else h; x=x0-r.uniform(0,ws[0])
        while x<x1:
            w=r.uniform(*ws); a,b=max(x,x0),min(x+w,x1); x+=w
            if b-a<.12: continue
            if avoid and avoid((a+b)/2,z+h/2,(b-a)/2,h/2): continue
            bump(g,W,a+.012,b-.012,z+.01,z+h-.012,r.uniform(*p),pool[int(r.integers(len(pool)))],y)
        z+=h
POOL=['gatehewn','gatehewn','ochrehewn','gatehewn']; LOW=['boulderhewn','gatehewn','boulderhewn','ochrehewn']; GW=lambda x,y:(61.9+.208*x+.978*y,241.4-.978*x+.208*y)   # plan of the gate: x to the south along its face, y into it
def gate(S,lite):
    g=S.g('gate'); D=10.; W=frame((61.9,241.4,DEEP),(.208,-.978,0),(.978,.208,0),(0,0,1)); A=(-2.75,2.75); w,rise,sp=3.3,1.65,1.75; X0,X1,TOP=-15.,15.6,5.35; r=np.random.default_rng(5); H_=[hole(a,0,w,sp+rise,rise) for a in A]; clear=lambda x,z,a,b:any((abs(x-c)-a<w/2+.0 and z-b<sp) or (z+b>sp and max(abs(x-c)-a*.55,0)**2+max(z-sp-b*.3,0)**2<2.42**2) for c in A)
    for s,y,V in((1,0.,W),(-1,D,frame((61.9+.978*D,241.4+.208*D,DEEP),(-.208,.978,0),(-.978,-.208,0),(0,0,1)))):
        a,b=(X0,X1) if s>0 else (-15.2,13.); wall(g,V,a,b,-.2,TOP,H_,'gatehewn',.3)
        for c in A: arch(g,V,c,sp,w/2,2.42,-90,90,7 if lite else 13,['gatehewn','ochrehewn'],.14)
        if not lite: blocks(g,V,a,b,-.1,1.75,(.62,.95),(.9,1.9),LOW,r,clear,(.06,.26)); blocks(g,V,a,b,1.75,TOP-.02,(.40,.56),(.6,1.5),POOL,r,clear,(.03,.08))
    t=np.linspace(0,np.pi,7 if lite else 15)
    for c in A:
        P=np.array([(c+w/2*np.cos(a),sp+rise*np.sin(a)) for a in t]); P=np.r_[[(c+w/2,0)],P,[(c-w/2,0)]]; ys=np.linspace(.0,D,3 if lite else 9); Q=np.array([[(W@np.array([x,y,z,1]))[:3] for x,z in P] for y in ys]); L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]; grid(g,Q,I['ochrehewn'],uv=np.array([[(y,l) for l in L] for y in ys]),smooth=False,rnd=.5,flip=True)
    if not lite:
        c=A[0]
        for i in range(15): x=c-w/2+.12+i*(w-.24)/14; h=sp+(max(0,rise**2-(x-c)**2))**.5-.14; tube(g,[(W@np.array([x,3.2,.05,1]))[:3],(W@np.array([x,3.2,h-.12,1]))[:3]],.022,'blackmetal',5); tube(g,[(W@np.array([x,3.2,h-.12,1]))[:3],(W@np.array([x,3.2,h,1]))[:3]],[.03,.004],'blackmetal',5)
        for z in(.35,1.95): box(g,(c,3.2,z),(w-.06,.09,.10),0,I['oldbark'],.5,T=W)
    X=[]; at=lambda x,y,z,a,s:X.append(sized(W@T((x,y,z),a),s))
    for z,h_ in((.42,.95),(1.34,.98),(2.24,.90)):   # pointed pier that parts the stream
        for x,y,a,s in((-.52,-.45,0,(1.2,1.3)),(.52,-.45,0,(1.2,1.3)),(-.46,-1.55,.12,(1.1,1.25)),(.46,-1.55,-.12,(1.1,1.25)),(0,-2.35,.78,(1.0,1.0))): at(x+r.normal(0,.03),y,z+r.normal(0,.02),a+r.normal(0,.03),(*s,h_*1.08))
    for x,y,s in((0,-2.9,(1.6,1.1,.3)),(-1.2,-2.2,(1.1,1.5,.26)),(1.25,-2.1,(1.2,1.4,.28)),(.9,-3.6,(1.4,.9,.2)),(-1.5,-3.4,(1.1,.8,.2))): at(x,y,.06,r.normal(0,.2),s)
    for (x0,y0),(x1,y1) in(((X0,D),(X0,0)),): p,q=((W@np.array([x,y,0,1]))[:2] for x,y in((x0,y0),(x1,y1))); g.add(np.array([(*p,DEEP-.2),(*q,DEEP-.2),(*q,DEEP+TOP),(*p,DEEP+TOP)]),[[0,1,2,3]],[[(0,0),(10,0),(10,5.5),(0,5.5)]],I['seongdol'],.5)
    # soil on top, wing walls of boulders
    T_=[(W@np.array([x,y,0,1]))[:2] for x,y in((X0,.02),(X1,.02),(13.2,D-.02),(-13.,D-.02))]; sheet(g,PO(T_),lambda P:np.full(len(P),DEEP+TOP-.06),'lawn',4.); w_=lambda x,y:tuple((W@np.array([x,y,0,1]))[:2])
    for L,za in(([GW(*p) for p in WING],WINGZ),([w_(-4.7,-.3),w_(-8,-.7),w_(-11.5,-1.9)],[3.1,3.0,2.4]),([(71.2,250.2),(73.8,246.5),(75.6,242.8)],[2.6,1.8,1.]),([(76.4,226.6),(78.8,229.),(81.6,230.6)],[2.8,1.9,1.])):
        l=LineString(L); f=ramp(L,za); z=.36; row=0
        while z<max(za):
            h_=r.uniform(.62,.86); t_=r.uniform(-.5,0)
            while t_<l.length:
                b=r.uniform(.85,1.5); c=t_+b/2; t_+=b*.94; q=np.array(l.interpolate(np.clip(c,0,l.length)).coords[0]); e=np.array(l.interpolate(np.clip(c+.1,0,l.length)).coords[0])-np.array(l.interpolate(np.clip(c-.1,0,l.length)).coords[0])
                if z+h_*.25<float(f(q[None])[0]): X.append(sized(T((*q,DEEP+z),np.arctan2(e[1],e[0])+r.normal(0,.05)),(b*1.06,.95,h_*1.12)))
            z+=h_*.95; row+=1
    q=np.random.default_rng(9); C=PO([GW(x,y) for x,y in((-9,-.4),(7,-.4),(12,-2.8),(12,-6),(-9,-6))]); n=0
    while n<46:
        x,y=q.uniform(-9,12),q.uniform(-6,-.4); p=GW(x,y)
        if C.contains(Point(p)): at(x,y,.0,q.uniform(0,3),(q.uniform(.5,1.2),q.uniform(.4,.8),.16)); n+=1
    lay(S,X,'boulderhewn','ddpboulder')
def leaning():
    """how far the retaining wall has gone back where it meets the pavement"""
    B=np.array(BANK,float); return normals_(B)*(.16*(lev(B)-np.array(BANKZ))+.62)[:,None]
def _park(lite):
    S=H.Scene(); g=S.g('floor'); w=S.g('walls'); K=plan(); st,ed=(13.,7.) if lite else (5.,3.4)
    LW,LE=west_(),east_(); off=[*K['feet'],PO(COURT),PO(LW[0]),PO(LE[0]),PO([*RAMPW,*RAMPE[::-1]]),PO([GW(15.6,0),*WALLIN,*WALLOUT]),PO(GATE),PO([(61.1,254.8),(57.1,255.9),(64.1,223),(66.1,224.1),(76.2,226.3),(80,229),(84.6,232.2),(88.2,230.2),*BANK[:3][::-1]]),PO(G11),PO(G13),*[PO(h).buffer(-.3) for h in(H9,H10,H12)],*[PO(r) for r,_ in HILLS]]
    sheet(g,K['site'].intersection(rect(61,-70,230,290)).difference(K['open']).difference(unary_union([*off,PO([*BANK,*(np.array(BANK)+leaning())[::-1].tolist()]),PO([GW(14,0),GW(14,9),(76.2,226.3),(66.1,224.1)])]).buffer(.9,join_style='mitre').buffer(-.87,join_style='mitre')).buffer(-.25).buffer(.25),lev,MOSAIC,st*1.5,edge=ed*1.3)
    for R,pts in HILLS:
        sheet(g,PO(R),hill(R,pts),'lawn',st,edge=ed)
        if not lite: q=cut(PO(R),3.); q=np.r_[q,q[:1]]; q=q if LinearRing(R).is_ccw else q[::-1]; kerb(w,q,lev(q)-.1,lev(q)+.13)
    t=LineString([(118.3,135.4),(122.8,125.5),(129,108.7),(131.1,97.2),(131,83),(136.5,66),(141.2,52.3),(147.5,41),(157,22.9),(160,18)]); sheet(g,t.buffer(1.9,cap_style='flat').difference(unary_union([PO(r) for r,_ in HILLS]).buffer(.3)).intersection(K['site'].buffer(-.5)),lambda P:lev(P)+.025,STONE,st,edge=ed)   # the line of the wall laid in the pavement
    for R,f in(LW,LE): sheet(g,PO(R),f,'lawn',st,edge=ed)
    for q in([(104.5,190.5),(106,184),(120.2,172.6),(120.6,166.1),(125.2,140.5),(124.8,138.3),(120.5,134.5),(117.1,133.1),(115,131.5)],): q=cut(LineString(q),3.); kerb(w,q,lev(q)-.5,lev(q)+.13,.22)
    sheet(g,PO([GW(15.6,0),*WALLIN,*WALLOUT[1:]]),lambda P:crest(P),'lawn',st,edge=ed)
    o=cut(LineString(WALLOUT),3.4); o=np.r_[o,[WALLOUT[-1]]]; z=ramp(WALLOUT,FOOT)(o); top=crest(o)+.18; top[-1]=-1.34; along(w,o,z-.3,top,.7,'boulderhewn',cap='gatehewn')
    if not lite:
        r=np.random.default_rng(11); c=LineString(WALLOUT)
        for a,b in zip(WALLOUT[:-1],WALLOUT[1:]):
            a,b=np.array(a),np.array(b); L=np.hypot(*(b-a)); n=(b-a)/L; W=frame((*a,0),(*n,0),(-n[1],n[0],0),(0,0,1)); za,zb=ramp(WALLOUT,FOOT)(np.array([a,b])); ta,tb=crest(np.array([a,b]))+.18
            for i in range(5):
                x=0
                while x<L:
                    d=r.uniform(.8,1.9); m=min(x+d/2,L)/L; lo=za+(zb-za)*m; hi=ta+(tb-ta)*m; h=(hi-lo)/5
                    if h>.24: bump(w,W,x+.015,min(x+d,L)-.015,lo+h*i+.012,lo+h*(i+1)-.012,r.uniform(.03,.17) if i<3 else r.uniform(.02,.07),POOL[int(r.integers(4))] if i>2 else LOW[int(r.integers(4))])
                    x+=d
    courts(S,g,lite); a,b,z=slope(g,RAMPW,RAMPE,PATHZ,MOSAIC,n=10 if lite else 36)
    L=cut(LineString([(70.9,251.2),(69.4,256.3),(58.6,256.4),(55,253.),(52.6,247),(52.8,240),(57.2,226),*RAMPW]),3.4); L=np.r_[L,[RAMPW[-1]]]; zl=np.where(L[:,1]>226,np.where(L[:,0]>60,-1.6,DEEP),np.interp(L[:,1],[123.5,142,160.5,180,198,212,226],[0,-.8,-1.9,-3.2,-4.4,-5.5,DEEP])); parapet(w,L[::-1],zl[::-1]-.2,lev(L)[::-1]+1.05)
    B=cut(LineString(BANK),3.); B=np.r_[B,[BANK[-1]]]; zb=ramp(BANK,BANKZ)(B)-.3; tb=lev(B)+1.0; split(w,B,zb,tb,lite); gate(S,lite)
    return S
def split(g,P,z0,z1,lite):
    """retaining wall leaning back, faced with thin courses of split stone that stick out unevenly"""
    r=np.random.default_rng(3); N=normals_(P); k,t=.16,.5
    for i in range(len(P)-1):
        a,b,m,n=P[i],P[i+1],N[i],N[i+1]; l=np.hypot(*(b-a)); lo,hi=max(z0[i],z0[i+1]),min(z1[i],z1[i+1]); B=lambda q,v,z,o=0.:(*(q+v*((z-lo)*k+o)),z); A1,B1,A2,B2_=B(a,m,z1[i]),B(b,n,z1[i+1]),B(a,m,z1[i],t),B(b,n,z1[i+1],t)
        g.add(np.array([(*a,z0[i]),(*b,z0[i+1]),B1,A1]),[[0,1,2,3]],[[(0,z0[i]),(l,z0[i+1]),(l,z1[i+1]),(0,z1[i])]],I['boulderhewn'],.5); g.add(np.array([A1,B1,B2_,A2]),[[0,1,2,3]],None,I[CAST],.5); d=np.array([0,0,1.4]); g.add(np.array([B2_-d,A2-d,A2,B2_]),[[0,1,2,3]],None,I[CAST],.5)
        if lite: continue
        u=(b-a)/l; c=(m+n)/2; W=frame((*a,lo),(u[0],u[1],0),(c[0],c[1],0),(0,0,1)); S_=np.eye(4); S_[1,2]=k; W=W@S_; z=.1
        while z<hi-lo-.15:
            h=r.uniform(.10,.20); x=r.uniform(-.6,0)
            while x<l:
                d=r.uniform(.5,1.6); p=r.uniform(.03,.16); x0,x1=max(x,0),min(x+d,l)
                if x1-x0>.06: bump(g,W,x0,x1,z,z+h*.93,p if r.random()<.62 else .03,('gatehewn','boulderhewn','stone','gatehewn')[int(r.integers(4))])
                x+=d
            z+=h
def normals_(P):
    """unit vectors pointing to the left of an open line, towards the ground a wall holds"""
    d=np.diff(P,axis=0); d/=np.linalg.norm(d,axis=1)[:,None]; n=np.c_[-d[:,1],d[:,0]]; m=np.r_[n[:1],n[1:]+n[:-1],n[-1:]]; return m/np.linalg.norm(m,axis=1)[:,None]
def ddppark(): return centred((98.,150.),_park(True),_park(False),[pt('fortresswall',98,173,0,(.6,.8,0)),pt('watergate',62,241,-3.2,(-.97,-.2,0)),pt('walltrace',123,128,.3,(0,0,1.))])
MAKE=dict(ddppark=ddppark)
