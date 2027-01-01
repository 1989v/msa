"""Round N Seoul Tower on the ridge of Namsan: the plaza that falls away in broad steps, the orange and white broadcasting mast on its station, the five beacon mounds and the upper station of the cable car.
Makers follow landmarks.py: local axes front = -Y, x right, z up, metres; z is the height above the zero of the site. The plaza shares the frame of seoultower.py, each of the others has its own origin."""
import numpy as np, hanok as H
from kit import *
from parts import I
from masonry import quad,bump,poly
from steam import tube
from square import deck
from tilemuseum import side
from museumgrounds import turn,along
from nationalmuseum import rail
from seoultower import bar,at,spin,dish,section
from namsantop import PALE,STEEL,GREEN,BOARD,TIMBER,slats,glazed,wallface,parapet,bench,globes
pt=lambda k,x,y,z,n=(0,-1.,0):(k,np.array([x,y,z],float),np.asarray(n,float))
E4=np.eye(4)
# ---------------------------------------------------------------- plaza
# foot of each run of three low steps: x, its two ends, the level above it. The ground drops by .45 m at every one
STEPS=[(-16.2,40.2,49.2,13.30),(-10.3,39.6,58.5,12.85),(-4.1,39.6,64.5,12.40),(1.7,39.6,67.,11.95),(7.0,39.,68.,11.50),(12.8,44.6,68.,11.05),(18.6,45.2,68.,10.60),(24.3,45.2,68.,10.15),(30.2,45.2,67.,9.70),(36.,45.2,65.5,9.25),(41.9,45.2,63.,8.80)]
PAV=(-38.,59.)        # middle of the eight-sided pavilion
DROP=.45; RINGC,RINGR=(3.4,54.4),4.7
SEATS=[(-20.1,42.4),(-19.5,57.)]; SEATN,SEATW,SEATH=5,.74,.30       # broad granite seats up to the court of the pavilion
def _plaza(lite):
    S=H.Scene(); g=S.g('p'); R=np.random.default_rng(2)
    for k,(u,a,b,z) in enumerate(STEPS):
        quad(g,E4,(u-.95,a,z+.012),(u-.42,a,z+.012),(u-.42,b,z+.012),(u-.95,b,z+.012),'darkgranite',.5)
        for i in range(3):
            x=u-.36+.36*i; zz=z-.15*i; bar(g,(x+.05,a,zz-.045),(x+.05,b,zz-.045),.11,'whitesett' if i else 'palegranite',4) if not lite else None
            V=[(x+.1,a,zz-.15),(x+.1,b,zz-.15),(x+.1,b,zz),(x+.1,a,zz)]; quad(g,E4,*V,'seamgrey',.4); quad(g,E4,(x+.1,a,zz-.145),(x+.5,a,zz-.145),(x+.5,b,zz-.145),(x+.1,b,zz-.145),('darkgranite','seamgrey','darkgranite')[i],.5)
        quad(g,E4,(u+.86,a,z-DROP+.012),(u+1.25,a,z-DROP+.012),(u+1.25,b,z-DROP+.012),(u+.86,b,z-DROP+.012),'darkgranite',.5)
    U=[s[0] for s in STEPS]; lv=lambda x:13.30-DROP*sum(x>u+.3 for u in U)
    for t0,t1 in zip(np.linspace(0,2*np.pi,61)[:-1],np.linspace(0,2*np.pi,61)[1:]):       # circle let into the paving, and a line across it
        P=[np.array([RINGC[0]+RINGR*np.cos(t),RINGC[1]+RINGR*np.sin(t)]) for t in(t0,t1)]; Q=[p+(p-RINGC)/RINGR*.24 for p in P]; z=lv((P[0][0]+P[1][0])/2)+.018
        if all(abs((P[0][0]+P[1][0])/2-u)>.55 for u in U): quad(g,E4,(*P[0],z),(*Q[0],z),(*Q[1],z),(*P[1],z),'darkgranite',.5)
    for a,b in zip([-15.]+[u+1.3 for u in U[1:5]],[u-1. for u in U[1:6]]): z=lv((a+b)/2)+.018; quad(g,E4,(a,46.1,z),(b,46.1,z),(b,46.26,z),(a,46.26,z),'darkgranite',.5)
    (ax,ay),(bx,by)=SEATS; d=np.array([bx-ax,by-ay]); L=np.hypot(*d); W=side((ax,ay),(bx,by))[0]
    for i in range(SEATN):
        z=13.3+SEATH*(i+1); y=SEATW*i; quad(g,W,(0,y,z-SEATH-.05),(L,y,z-SEATH-.05),(L,y,z),(0,y,z),'plazastone',.45); quad(g,W,(0,y,z),(L,y,z),(L,y+SEATW+.02,z),(0,y+SEATW+.02,z),'palegranite',.5)
        for s in(0,L): p,q=((0,y+SEATW,z-.9),(0,y,z-.9)) if s==0 else ((L,y,z-.9),(L,y+SEATW,z-.9)); quad(g,W,p,q,(q[0],q[1],z),(p[0],p[1],z),'plazastone',.45)
        if not lite: [bar(g,W[:3,:3]@[x,y-.004,z-SEATH]+W[:3,3],W[:3,:3]@[x,y-.004,z]+W[:3,3],.02,'seamgrey',4) for x in np.arange(1.2+.5*(i%2),L,1.35)]
    top=13.3+SEATH*SEATN; quad(g,W,(0,SEATW*SEATN-.02,top),(L,SEATW*SEATN-.02,top),(L,SEATW*SEATN+.9,top),(0,SEATW*SEATN+.9,top),'palegranite',.5)
    # low kerbs of the planted beds, rails of the terrace on the slope
    quad(g,E4,(-19.4,46.3,13.318),(-16.7,49.,13.318),(-16.7,56.2,13.318),(-19.4,56.4,13.318),'seamgrey',.5); quad(g,E4,(-15.2,49.6,12.868),(-12.1,50.9,12.868),(-12.4,55.4,12.868),(-15.2,56.,12.868),'seamgrey',.5)
    for r0,r1,z,mat in((9.95,8.1,15.1,'palegranite'),(8.1,.5,15.06,'seamgrey')):       # broad eight-sided terrace under the pavilion
        A_=np.arange(8)*np.pi/4+np.pi/8
        for a,b in zip(A_,A_+np.pi/4): c=lambda q,t,h:(PAV[0]+q*np.cos(t),PAV[1]+q*np.sin(t),h); quad(g,E4,c(r0,a,z),c(r0,b,z),c(r1,b,z),c(r1,a,z),mat,.5); r0>9 and quad(g,E4,c(r0,a,z-2.),c(r0,b,z-2.),c(r0,b,z),c(r0,a,z),'plazastone',.5)
    for P,z0,z1 in BEDS: along(g,P,z0,z1,.34,'plazastone',cap='palegranite',over=.02,ch=.05)
    for P,z in RAILS:
        if lite: continue
        for p,q in zip(P[:-1],P[1:]): L_=np.hypot(*np.subtract(q,p)); n=max(1,int(L_/1.7)); [tube(g,[(*p,z+h),(*q,z+h)],.03,'sheetgrey',5,cap=False) for h in(.35,.7,1.05)]; [tube(g,[(*(np.array(p)+np.subtract(q,p)*i/n),z-.1),(*(np.array(p)+np.subtract(q,p)*i/n),z+1.05)],.035,'sheetgrey',5,cap=False) for i in range(n+1)]
    for i in range(6): a,b=np.array([14.2,79.6]),np.array([11.4,82.8]); w=(b-a)/np.linalg.norm(b-a); o=np.array([-w[1],w[0]])*-1; p,q=a+o*.34*i,b+o*.34*i; z=8.2-.25*(i+1); deck(g,[tuple(p),tuple(q),tuple(q+o*.36),tuple(p+o*.36)],z-.4,z,'plazastone')
    along(g,[(9.1,85.2),(11.3,82.9)],6.2,8.25,.3,'plazastone'); along(g,[(14.3,79.4),(15.4,78.1)],6.2,8.25,.3,'plazastone')
    if not lite: bench(S); [S.put('deckbench',T((x,y,z),rz=a)) for x,y,z,a in((20.,85.,6.7,.9),(24.,83.4,6.7,.9),(30.,81.4,6.7,-.45),(46.,76.,6.7,-.45),(-7.,42.,12.4,1.57),(21.,46.6,10.15,0.),(33.,46.6,9.25,0.),(-26.,60.,14.8,.2))]
    _yard(S,S.g('y'),lite); return S
BEDS=[([(45.3,44.7),(15.8,45.1)],[8.2,10.6],[9.3,11.5]),([(-15.3,57.4),(-10.6,59.4),(-4.5,65.4),(8.,68.6),(30.,68.2),(44.,62.8)],[12.4,12.3,11.8,10.9,9.1,8.],[13.4,12.95,12.5,11.7,9.9,8.8])]
RAILS=[([(-3.,76.2),(9.1,85.2)],8.2),([(9.3,85.4),(17.8,89.),(28.5,88.4),(57.,73.6),(63.,65.6)],6.7)]
YARD,YC=-5.,(41.5,-4.6)        # court at the foot of the east front and the middle of its rings
FALL=lambda u:float(np.interp(u,(30.,69.),(-4.6,-7.4)))       # long flight of shallow steps along its south side
def _yard(S,g,lite):
    """court with rings let into the paving, its timber walk, the shallow steps beside it and the red kiosk on the bank"""
    z=YARD+.016; inside=lambda x,y:30.9<x<50.1 and -17.<y<-1.7
    def band(r0,r1,mat,n,dz=0.):
        for t0,t1 in zip(np.linspace(0,2*np.pi,n+1)[:-1],np.linspace(0,2*np.pi,n+1)[1:]):
            P=[(YC[0]+r*np.cos(t),YC[1]+r*np.sin(t)) for r,t in((r0,t0),(r1,t0),(r1,t1),(r0,t1))]
            if all(inside(*p) for p in P): quad(g,E4,*[(*p,z+dz) for p in P],mat,.5)
    n=32 if lite else 72
    for a,b in((3.25,4.6),(4.85,8.0),(8.3,10.9)): band(a,b,'whitesett',n)
    for a,b in((3.0,3.25),(4.6,4.85),(8.0,8.3),(10.9,11.2)): band(a,b,'darkgranite',n,.004)
    band(.02,3.0,'seamgrey',n)
    def flat(x0,y0,x1,y1,mat,h=.02,d=0.): deck(g,[(x0,y0),(x1,y0),(x1,y1),(x0,y1)],YARD-.1,YARD+h+d,mat)
    flat(32.1,-4.2,49.8,-3.2,'deckwood',.10); flat(30.6,-1.5,50.,3.2,'greypaver',.02)
    if not lite:
        [quad(g,E4,(x,3.2,z),(x+.7,3.2,z),(x+.7,3.5,z),(x,3.5,z),'darkgranite',.5) for x in np.arange(31.,49.5,1.4)]
        for i,x in enumerate(np.arange(31.2,44.6,1.05)):       # carpet of pale and dark panels beside the steps
            m=i%4
            if m<2: [quad(g,E4,(x,y,z),(x+.55,y,z),(x+.55,y+.62,z),(x,y+.62,z),'cleanwhite',.5) for y in np.arange(-17.9,-13.2,.95)]
            elif m==2:
                for y in(-16.9,-14.5): P=[(x+.5+.62*np.cos(t),y+.62*np.sin(t),z) for t in np.linspace(0,2*np.pi,17)]; Q=[(x+.5+.46*np.cos(t),y+.46*np.sin(t),z) for t in np.linspace(0,2*np.pi,17)]; [quad(g,E4,Q[k],P[k],P[k+1],Q[k+1],'cleanwhite',.5) for k in range(16)]
        for x in np.arange(31.2,49.6,1.3): quad(g,E4,(x,-12.9,z),(x+.9,-12.9,z),(x+.9,-12.3,z),(x,-12.3,z),'darkgranite',.5); quad(g,E4,(x,-12.2,z),(x+.9,-12.2,z),(x+.9,-12.,z),(x,-12.,z),'cleanwhite',.5)
    flat(45.2,-18.2,50.1,-12.9,'palegranite',.025); flat(46.,-17.8,49.2,-15.4,'decking',.42)
    # walls of the court, pale copings
    along(g,[(50.5,-18.5),(50.5,-1.)],-8.,YARD+.75,.4,'plazastone',cap='cleanwhite'); along(g,[(30.6,-18.6),(50.5,-18.6),(73.,-18.6)],-9.5,-4.1,.4,'plazastone',cap='cleanwhite')
    # shallow steps running down to the east, a pale line along their middle
    N=26; U=np.linspace(30.,69.,N+1); H=[FALL(u) for u in U]
    for i in range(N):
        a,b=U[i],U[i+1]; h=FALL(a); v0,v1=(-28.6,-18.9) if b<47 else (-26.6,-18.9)
        deck(g,[(a,v0),(b,v0),(b,v1),(a,v1)],h-1.4,h,'blockpaver','plazastone'); quad(g,E4,(b-.42,v0,h+.01),(b,v0,h+.01),(b,v1,h+.01),(b-.42,v1,h+.01),'darkgranite',.5); quad(g,E4,(a,-22.95,h+.016),(b,-22.95,h+.016),(b,-22.65,h+.016),(a,-22.65,h+.016),'palegranite',.5)
    along(g,[(69.,-26.9),(47.,-26.9),(47.,-28.9),(30.,-28.9)],-9.5,-3.9,.35,'plazastone',cap='cleanwhite')
    if not lite: [tube(g,[(x,-22.8,FALL(x)),(x,-22.8,FALL(x)+.95)],.03,'polishsteel',5) for x in np.arange(31.,69.,2.1)]; tube(g,[(30.5,-22.8,FALL(30.5)+.95),(68.5,-22.8,FALL(68.5)+.95)],.03,'polishsteel',5)
    # timber stand over the bank at the head of the steps
    P=[(26.4,-19.),(30.2,-19.),(30.2,-27.),(32.3,-27.2),(31.6,-33.),(28.6,-33.),(28.,-27.),(26.4,-26.)]; deck(g,P,-3.5,-3.1,BOARD,PALE); parapet(g,[(30.2,-19.2),(30.2,-27.),(32.3,-27.2),(31.6,-33.),(28.6,-33.),(28.,-27.)][::1],-3.1,lite,.95,PALE); [box(g,(x,y,-7.),(.25,.25,7.),0,I[PALE],rnd=.5) for x,y in((31.3,-32.6),(28.9,-32.6),(31.9,-27.6))]
    tube(g,[(29.,-21.4,-3.1),(29.,-21.4,-.6)],.04,STEEL,5); t=np.linspace(0,2*np.pi,9); [g.add(np.array([(29.+1.5*np.cos(a),-21.4+1.5*np.sin(a),-.95),(29.+1.5*np.cos(b),-21.4+1.5*np.sin(b),-.95),(29.,-21.4,-.45)]),[[0,1,2],[2,1,0]],None,I['tubeblue'],.5) for a,b in zip(t[:-1],t[1:])]
    # brown ramp on the bank to the north and the red kiosk beside it
    R_=[(44.,11.6),(36.4,7.4),(31.,5.6),(25.6,5.)]; w=1.25
    for p,q,z0,z1 in zip(R_[:-1],R_[1:],(-5.2,-4.3,-3.6),(-4.3,-3.6,-3.2)): W,L=side(p,q); quad(g,W,(0,-w,z0),(L,-w,z1),(L,w,z1),(0,w,z0),TIMBER,.5); [(quad(g,W,(0,s*w,z0-2.5),(L,s*w,z1-2.5),(L,s*w,z1),(0,s*w,z0),PALE,.5) if s<0 else quad(g,W,(L,s*w,z1-2.5),(0,s*w,z0-2.5),(0,s*w,z0),(L,s*w,z1),PALE,.5),[tube(g,[W[:3,:3]@[0,s*w,z0+h]+W[:3,3],W[:3,:3]@[L,s*w,z1+h]+W[:3,3]],.035,PALE,5) for h in(.5,1.)],[tube(g,[W[:3,:3]@[L*k,s*w,z0+(z1-z0)*k]+W[:3,3],W[:3,:3]@[L*k,s*w,z0+(z1-z0)*k+1.]+W[:3,3]],.03,PALE,4) for k in np.linspace(0,1,max(2,int(L/1.6)))]) for s in(-1,1)]
    box(g,(29.,9.2,-1.9),(3.,3.,2.7),0,I['postred'],rnd=.5); box(g,(29.,9.2,-.5),(3.3,3.3,.16),0,I['crimsonglass'],rnd=.5); quad(g,E4,(30.52,8.2,-2.2),(30.52,10.2,-2.2),(30.52,10.2,-.9),(30.52,8.2,-.9),'dark',.5); box(g,(29.,9.2,-.36),(1.1,1.1,.14),0,I['cleanwhite'],rnd=.5)
def plaza(): return _plaza(True),_plaza(False),[]
# ---------------------------------------------------------------- broadcasting mast
ORANGE='ruststeel'
def octstage(g,z,r,mat,lite,h=1.15):
    """eight-sided working platform: kerb, floor and braced rail"""
    A=np.arange(9)*np.pi/4+np.pi/8; P=[np.array([r*np.cos(t),r*np.sin(t),z]) for t in A]; deck(g,[tuple(p[:2]) for p in P[:-1]],z-.18,z,mat)
    for p,q in zip(P[:-1],P[1:]):
        [bar(g,p+[0,0,k*h],q+[0,0,k*h],.12,mat,4) for k in((1.,) if lite else (.5,1.))]; bar(g,p,p+[0,0,h],.12,mat,4); lite or [bar(g,p+(q-p)*a,p+(q-p)*b+[0,0,h],.07,mat,4) for a,b in((0,.5),(1.,.5))]
def brace(g,z0,z1,h0,h1,mat,lite,leg=.34,n=3):
    """foot of the mast: each leg a pair of chords, big diagonals between them"""
    Q=[(-1,-1),(1,-1),(1,1),(-1,1)]; Z=np.linspace(z0,z1,n+1); h=np.linspace(h0,h1,n+1); P=lambda i,j:np.array([Q[j%4][0]*h[i],Q[j%4][1]*h[i],Z[i]])
    for j in range(4):
        bar(g,P(0,j),P(n,j),leg,mat,4)
        for i in range(n+1): i and bar(g,P(i,j),P(i,j+1),leg*.62,mat,4)
        for i in range(n):
            a,b,c,d=P(i,j),P(i,j+1),P(i+1,j),P(i+1,j+1); m=(c+d)/2; bar(g,a,m,leg*.62,mat,4); bar(g,b,m,leg*.62,mat,4)
            if not lite:
                for s,e in((a,c),(b,d)): o=m; p=(s+o)/2; q=(s+e)/2; bar(g,p,q,leg*.38,mat,4); bar(g,p,e,leg*.38,mat,4); r=s+(o-s)*.25; bar(g,r,s+(e-s)*.25,leg*.3,mat,3); bar(g,r,q,leg*.3,mat,3)
        i=n//2+1; lite or bar(g,P(i,j),P(i,j+2),leg*.4,mat,4)
def _relay(lite):
    S=H.Scene(); g=S.g('m'); G=-3.2
    for sx in(-1,1):
        for sy in(-1,1):       # leaning piers of concrete
            A=np.array([[10.6,1.35],[9.15,.85]]); V=[[(sx*(c+a*w),sy*(c+b*w),z) for a,b in((-1,-1),(1,-1),(1,1),(-1,1))] for (c,w),z in zip(A,(G-1.,4.6))]
            for i in range(4): j=(i+1)%4; f=[V[0][i],V[0][j],V[1][j],V[1][i]]; quad(g,E4,*(f if sx*sy>0 else f[::-1]),'brownbronze',.5)
            g.add(np.array(V[1] if sx*sy>0 else V[1][::-1]),[[0,1,2,3]],None,I['concrete'],.5)
    brace(g,4.6,23.0,9.1,4.95,ORANGE,lite,.52)
    deck(g,[(-5.9,-5.9),(5.9,-5.9),(5.9,5.9),(-5.9,5.9)],22.7,23.1,PALE); deck(g,[(-5.6,-5.6),(5.6,-5.6),(5.6,5.6),(-5.6,5.6)],23.1,23.14,'stepgrate')
    for k in range(4): W=T(rz=k*np.pi/2); quad(g,W,(-5.9,-5.9,23.1),(5.9,-5.9,23.1),(5.9,-5.9,24.35),(-5.9,-5.9,24.35),PALE); quad(g,W,(5.9,-5.82,23.1),(-5.9,-5.82,23.1),(-5.9,-5.82,24.35),(5.9,-5.82,24.35),PALE); lite or [bump(g,W,x-.07,x+.07,23.,24.45,.1,PALE,-5.9) for x in np.linspace(-5.8,5.8,9)]
    section(g,23.1,38.4,4.5,2.55,.19,PALE,lite,2.55); octstage(g,38.5,4.7,ORANGE,lite,1.5); section(g,38.5,52.,2.35,1.4,.16,ORANGE,lite,2.2); section(g,52.,68.,1.36,1.08,.12,PALE,lite,1.33); octstage(g,68.,2.65,ORANGE,lite); section(g,68.,83.5,.86,.76,.12,ORANGE,lite,1.3); octstage(g,83.5,2.,PALE,lite); section(g,83.5,97.6,.72,.60,.10,PALE,lite,1.1); octstage(g,97.8,1.9,ORANGE,lite)
    for a,b,w,mat in((97.8,102.2,.62,ORANGE),(102.2,104.4,.30,PALE),(104.4,108.6,.80,ORANGE),(108.6,113.6,.26,PALE)): bar(g,(0,0,a),(0,0,b),w,mat,6)
    [bar(g,(x,0,105),(x,0,113.2),.10,PALE,4) for x in(-.3,.3)]
    S.lib['bigdish']=('m',dish(1.5)); 
    for (x,y),z,a in(((-6.4,-3.4),20.6,205),((-5.6,-6.2),18.8,232),((6.8,2.),19.5,20),((6.,5.6),17.,48),((-7.4,3.),16.4,170),((3.8,-6.9),20.4,290)): S.put('bigdish',T((x,y,z),rz=spin(a),s=.85 if z>19 else 1.))
    if not lite:
        from seoultower import ladder,patch
        S.lib['mastladder']=('m',ladder(12.4,1.7)); S.lib['mastpatch']=('m',patch())
        for k in range(4): S.put('mastladder',T((*at(1.28,90*k,0)[:2],53.),rz=spin(90*k),s=(.62,.8,1.15))); [S.put('mastpatch',T((*at(.95,90*k,0)[:2],z),rz=spin(90*k),s=.9)) for z in np.arange(85.2,96.6,1.25)]
        tube(g,[(1.9,1.2,70.),(1.9,1.2,86.)],.08,PALE,5); [(tube(g,[(1.9,1.2,z),(.7,.5,z)],.05,PALE,4),tube(g,[(2.5,1.2,z+.3),(1.9,1.2,z+.3)],.05,ORANGE,4),box(g,(2.6,1.2,z+.3),(.16,1.2,.5),0,I[ORANGE],rnd=.5)) for z in np.arange(71.,86.,2.9)]
        tube(g,[(-.9*8.6,-.9*8.6,4.6),(-4.4,-4.4,22.9)],.12,'stepgrate',4)
    # station under the mast and the one beside it
    def flat(x0,x1,y0,y1,z0,z1,wall='plazastone',roof=GREEN,win=()):
        R=[(x0,y0),(x1,y0),(x1,y1),(x0,y1)]; deck(g,R,z0,z1,roof,wall)
        for i,(p,q) in enumerate(zip(R,R[1:]+R[:1])): W,L=side(p,q); quad(g,W,(0,-.06,z1-.35),(L,-.06,z1-.35),(L,-.06,z1+.55),(0,-.06,z1+.55),PALE,.5); quad(g,W,(L,.24,z1),(0,.24,z1),(0,.24,z1+.55),(L,.24,z1+.55),PALE,.5); quad(g,W,(0,-.06,z1+.55),(L,-.06,z1+.55),(L,.24,z1+.55),(0,.24,z1+.55),PALE,.5); quad(g,W,(L,-.06,z1-.35),(0,-.06,z1-.35),(0,0,z1-.35),(L,0,z1-.35),PALE,.5); i in win and wallface_(g,W,L,z0,z1,lite)
    flat(-8.3,8.3,-8.6,-1.,G-1,3.2,win=(0,1,2,3)); flat(-8.3,3.,-.8,8.4,G-1,2.6,wall='mintpaint',win=(1,2,3)); flat(3.2,8.3,-.8,8.2,G-1,1.9,win=(1,2)); flat(11.6,26.8,-2.3,11.4,G-1,5.,wall='stonepanel',win=(0,1,2,3))
    for c,s,mat,top in(((14.6,8.9,5.),(2.6,1.9,1.9),PALE,'sheetroof'),((20.,2.6,5.),(1.6,1.1,1.1),'sheetgrey',None),((24.,7.6,5.),(1.2,.9,.9),PALE,None),((-3.,-5.,3.2),(3.4,2.2,1.5),'sheetgrey',None),((4.4,-6.4,3.2),(1.8,1.2,1.1),PALE,None),((-5.4,4.4,2.6),(2.2,1.4,1.3),PALE,None)): box(g,(c[0],c[1],c[2]+s[2]/2),s,0,I[mat],rnd=.5); top and box(g,(c[0],c[1],c[2]+s[2]+.06),(s[0]+.5,s[1]+.5,.12),0,I[top],rnd=.5)
    turn(g,[(1.25,2.6),(1.25,4.9),(.9,5.25),(.05,5.35)],10 if lite else 20,PALE,c=(5.9,3.9,0)); tube(g,[(-4.6,-3.2,3.9),(1.2,2.4,3.9),(4.8,2.4,3.9)],.42,ORANGE,8 if lite else 12)
    # shed, steel racks and a small hut with a blue roof on the grass beside the yard, low wall between them
    W=T((17.7,-18.6,0),rz=.05); box(g,(0,0,-1.2),(8.,5.2,3.4),0,I['concrete'],T=W,rnd=.5); V=np.array([(-4.4,-3.,.45),(4.4,-3.,.45),(4.4,3.,.75),(-4.4,3.,.75)]); quad(g,W,*V,'stonepanel',.5); quad(g,W,*(V[::-1]-[0,0,.18]),'sheetgrey',.5); [quad(g,W,a-[0,0,.18],b-[0,0,.18],b,a,'sheetgrey',.5) for a,b in zip(V,np.roll(V,-1,0))]
    box(g,(11.9,-22.4,-.9),(2.6,2.4,4.),0,I[PALE],rnd=.5); P=[(10.1,-24.),(13.7,-24.),(13.7,-20.8),(10.1,-20.8)]; [g.add(np.array([(*a,1.1),(*b,1.1),(11.9,-22.4,2.0)]),[[0,1,2],[2,1,0]],None,I['tubeblue'],.5) for a,b in zip(P,P[1:]+P[:1])]
    along(g,[(8.6,-12.6),(16.,-13.6),(25.6,-12.4)],G-1.,G+.9,.3,'concrete',cap='palegranite')
    lite or [(bar(g,(x,-20.6+y,G),(x,-20.6+y,G+3.),.10,'sheetgrey',4),bar(g,(x,-20.6,G+3.),(x,-15.6,G+3.),.08,'sheetgrey',4)) for x in(23.6,26.2,28.8) for y in(0.,5.)]; lite or [bar(g,(23.6,y,G+3.),(28.8,y,G+3.),.08,'sheetgrey',4) for y in(-20.6,-15.6)]
    if not lite:
        from seabridge import car
        for i,(mat,van) in enumerate((('cleanwhite',False),('sheetgrey',False),('blackmetal',False),('cleanwhite',True))): m=M(); car(mat,van)(m); S.lib[f'yardcar{i}']=('m',m)
        for i,(x,y,a) in enumerate(((22.4,-7.6,1.25),(19.,-7.6,1.25),(14.2,-7.4,1.25))): S.put(f'yardcar{(0,0,2)[i]}',T((x,y,G+.14),rz=a))
    return S
def wallface_(g,W,L,z0,z1,lite):
    n=max(1,int(L/3.2)); wallface(g,W,0,L,z0,z1-.36,'stonepanel',-.02,[((i+.5)*L/n-.8,z1-2.5,1.6,1.25) for i in range(n)],lite)
def relay(): return _relay(True),_relay(False),[pt('relaymast',3.,-3.,46.,(.6,-.8,0))]
# ---------------------------------------------------------------- beacon mounds
FIRE=(1.24,2.42)      # opening for the fire
def _mound(lite,seed=1):
    """chimney of dark split blocks laid in pale mortar, with an opening for the fire on one side"""
    R=np.random.default_rng(seed); m=M(); Z=[0,.8,1.7,2.4,2.9,3.2,3.4]; Q=[1.36,1.33,1.20,1.01,.84,.72,.58]; r=lambda z:float(np.interp(z,Z,Q)); k=12 if lite else 26
    turn(m,[(r(z),z) for z in np.linspace(0,3.4,5 if lite else 9)]+[(.52,3.48),(.36,3.48),(.34,2.9)],k,'umberbrick' if lite else 'seamgrey'); turn(m,[(.36,2.95),(.02,2.95)],10,'dark')
    if lite: return m
    N_=22; h=3.4/N_
    for i in range(N_):
        z=h*i; rr=r(z+h/2); n=max(8,int(2*np.pi*rr/.60)); o=R.uniform(0,1)
        for j in range(n):
            a0=(j+o*.5+.5*(i%2))*2*np.pi/n; lo,hi=a0+.045/rr,a0+2*np.pi/n-.045/rr
            if FIRE[0]<z+h/2<FIRE[1]:       # the courses stop at the sides of the opening
                e=.25/rr; c=1.5*np.pi; turn_=2*np.pi*round((c-(lo+hi)/2)/(2*np.pi)); lo,hi=lo+turn_,hi+turn_
                if lo>c-e and hi<c+e: continue
                if lo<c-e<hi: hi=c-e
                elif lo<c+e<hi: lo=c+e
                if hi-lo<.05/rr: continue
            a=np.array([lo,(lo+hi)/2,hi]); p=R.uniform(.035,.075,3)+[0,.02,0]; P0=[(r(z+.02)*np.cos(t),r(z+.02)*np.sin(t),z+.022) for t in a]; P1=[(r(z+h-.02)*np.cos(t),r(z+h-.02)*np.sin(t),z+h-.022) for t in a]; M0=[((rr+q)*np.cos(t),(rr+q)*np.sin(t),z+h/2+R.normal()*.012) for t,q in zip(a,p)]
            V=np.array(P0+M0+P1); m.add(V,[[0,1,4,3],[1,2,5,4],[3,4,7,6],[4,5,8,7],[0,3,6],[2,8,5]],None,I[('tidestone','lavastone','tidestone')[R.integers(3)]],float(R.uniform(.25,.75)))
    Y=[(-r(v)-.012,v) for v in np.linspace(FIRE[0],FIRE[1],6)]; [quad(m,E4,(-.235,a,u),(.235,a,u),(.235,b,v),(-.235,b,v),'dark') for (a,u),(b,v) in zip(Y,Y[1:])]
    return m
def _beacons(lite,l=18.6,d=5.2,front=1.15,back=3.9):
    """platform of field stone that stands low towards the path and high over the slope behind it"""
    S=H.Scene(); g=S.g('b'); e=l/2; t=np.linspace(-np.pi/2,np.pi/2,7); West=[(-e+2.0-2.0*np.cos(a),-d/2*np.sin(a)) for a in t]; P=[(e,-d/2),(e,d/2)]+West        # counter-clockwise, the west end round
    foot=lambda p:0. if p[1]<-d/2+.05 else -(back-front) if p[1]>d/2-.05 else -(back-front)*(p[1]+d/2)/d
    n=len(P)
    for i in range(n):
        p,q=np.array(P[i]),np.array(P[(i+1)%n]); o=lambda v:v*(1+.055) if v[1]>-.5 else v; z0,z1=foot(p),foot(q); a,b=o(p),o(q); L=np.linalg.norm(q-p)
        g.add(np.array([(*a,z0-.8),(*b,z1-.8),(*q,front),(*p,front)]),[[0,1,2,3]],[[(0,z0),(L,z1),(L,front+4),(0,front+4)]],I['flagstone'],.5)
    deck(g,P,front-.1,front,'courtpave'); W_=[(P[i],P[(i+1)%n]) for i in range(n)]
    for p,q in W_:       # breast wall of field stone along the edge
        W,L=side(p,q)
        if p[1]==q[1]==-d/2: h=.42
        else: h=.62
        quad(g,W,(0,0,front),(L,0,front),(L,0,front+h),(0,0,front+h),'flagstone',.5); quad(g,W,(L,.42,front),(0,.42,front),(0,.42,front+h),(L,.42,front+h),'flagstone',.5); quad(g,W,(0,0,front+h),(L,0,front+h),(L,.42,front+h),(0,.42,front+h),'concrete',.5)
    S.lib['beaconmound']=('m',_mound(lite))
    for i in range(5): S.put('beaconmound',T(((i-2)*3.62+.35,.35,front),rz=.02*(i-2)))
    # iron fence on the path side
    F=M(); w=1.9; [tube(F,[(x,0,0),(x,0,1.72)],.045,'sheetgrey',5) for x in(0,)]; [tube(F,[(0,0,z),(w,0,z)],.026,'sheetgrey',4,cap=False) for z in(.14,.62,1.28,1.56)]
    if not lite:
        for x in np.arange(.19,w,.19): tube(F,[(x,0,.05),(x,0,1.66)],.016,'sheetgrey',4)
        for x in np.arange(.285,w-.1,.38): a=np.linspace(0,2*np.pi,11); tube(F,np.c_[x+.085*np.cos(a),0*a,.95+.2*np.sin(a)],.014,'sheetgrey',4,cap=False); tube(F,np.c_[x+.07*np.cos(a),0*a,1.42+.07*np.sin(a)],.012,'sheetgrey',4,cap=False)
    S.lib['beaconfence']=('m',F); [S.put('beaconfence',T((-e-.4+w*i,-d/2-1.7,0))) for i in range(10)]; [S.put('beaconfence',T((x,-d/2-1.7,0),rz=np.pi/2,s=(.89,1,1))) for x in(-e-.4,-e-.4+19.)]
    return S
def beacons(**k): return _beacons(True,**k),_beacons(False,**k),[pt('beaconmound',.35-3.62,-1.2,3.3)]
# ---------------------------------------------------------------- eight-sided pavilion
def pavilion(spec):
    """open pavilion with eight columns: the hips of the roof are plastered white over the top, carved boards hang under the beams"""
    import landmarks as L, place as PL
    plain=H.ridge_cap; caps=M(); size=[]
    def plastered(g,path,w,h,mat):
        size[:]=[w,h,mat]; path=np.asarray(path,float); t=np.gradient(path,axis=0); t/=np.linalg.norm(t,axis=1)[:,None]; s=np.cross(t,(0,0,1)); s/=np.linalg.norm(s,axis=1)[:,None]
        for q in(g,caps): plain(q,path,w,h,mat); grid(q,np.stack([path+s*w*a+[0,0,h+b] for a,b in((-.53,-.05),(-.50,.07),(-.26,.15),(.26,.15),(.50,.07),(.53,-.05))],1),I['edgewhite'],smooth=False)
    H.ridge_cap=plastered
    try: F,N,P=L.hall(spec)
    finally: H.ridge_cap=plain
    t=H.tiers(PL.spec_hall({**spec,'key':'lm'}))[0]; upper=M()
    for k in range(t.N):       # the hips run on up to the finial
        _,_,A,B=H.dims(t,k); s=np.linspace(B-.30,A-.10,9); X,O=A-s*t.tn,B-s; plastered(upper,np.c_[X,-O,H.surf(t,A,B,X,O)+.02]@H.rz(t,k)[:3,:3].T,*size)
    N.g('ridge').merge(upper,np.eye(4)); F.g('ridge').merge(caps,np.eye(4))
    g=N.g('carving'); co,a,top=4.30,1.60,3.44       # distance of the beams from the centre, half a bay, underside of the beam
    U=np.linspace(-a,a,25); low=lambda u:top-.24-.05*np.cos(u/a*np.pi*5)-.62*max(0.,(abs(u)/a-.80)/.20)**1.5
    leg=[(a,top-.3),(a,1.95),(a-.07,1.86),(a-.15,2.02),(a-.12,2.35),(a-.22,2.55),(a-.16,2.85),(a-.30,3.02)]
    for k in range(8):
        for W,o in((T(rz=k*np.pi/4),-co),(T(rz=k*np.pi/4+np.pi),co)):
            for y,mat,e in((o-.03,'edgewhite',0.),(o-.042,'tealpaint',.035)):
                [quad(g,W,(p,y,low(p)+e),(q,y,low(q)+e),(q,y,top),(p,y,top),mat,.5) for p,q in zip(U,U[1:])]
                for sx in(-1,1): Q=[(sx*(u-(e if u>a-.01 else -e*.8)),v+(e if v<1.9 else 0)) for u,v in leg]; poly(g,W,Q if sx<0 else Q[::-1],y,mat)
            [poly(g,W,[(u+.05*np.cos(t),top-.15+.05*np.sin(t)) for t in np.linspace(0,2*np.pi,9)[:-1]],o-.055,m_) for u,m_ in zip(np.linspace(-a*.72,a*.72,7),('bloomr','goldpaint')*4)]
    return F,N,P
# ---------------------------------------------------------------- upper station of the cable car
def _station(lite):
    """terrace with a planter on the ridge, the white hall behind it and the landings that step down the slope towards +x"""
    S=H.Scene(); g=S.g('c'); z=16.5; A=[(-5.5,-6.),(4.9,-6.),(4.6,2.6),(-5.6,2.6)]
    deck(g,A,z-.4,z,BOARD,TIMBER); rail(g,[(4.85,-5.9,z),(4.5,2.5,z),(1.,2.5,z)],lite); W,L=side((4.9,-6.),(4.6,2.6)); quad(g,W,(0,-.06,z-.5),(L,-.06,z-.5),(L,-.06,z+.1),(0,-.06,z+.1),'sheetgrey',.5)
    along(g,[(-5.6,2.6),(-5.5,-6.)],z-5.,z+.75,.45,'flagstone',cap='stonepanel')
    for x,y in((4.3,-5.6),(4.3,-1.7),(4.2,2.2)): box(g,(x,y,(z-4.5)/2+4.),(.4,.4,z-4.5-4.),0,I['brownsteel'],rnd=.5)
    deck(g,[(-5.5,-6.),(4.,-6.),(4.,2.6),(-5.6,2.6)],3.,z-.4,TIMBER,'umber'); W,L=side((4.,-6.),(4.,2.6)); glazed(g,W,.2,L-.2,12.6,z-.6,lite,1.7,y=-.03)
    k=16 if lite else 40; t=np.linspace(0,2*np.pi,k+1)
    for a,b,z0,z1,mat in((2.3,1.75,z,z+.55,'palegranite'),):
        for p,q in zip(t[:-1],t[1:]): c=lambda a_,b_,u,zz:(.4+a_*np.cos(u),-1.7+b_*np.sin(u),zz); quad(g,E4,c(a,b,p,z0),c(a,b,q,z0),c(a,b,q,z1),c(a,b,p,z1),mat,.5); quad(g,E4,c(a,b,p,z1),c(a,b,q,z1),c(a-.3,b-.3,q,z1),c(a-.3,b-.3,p,z1),mat,.5); g.add(np.array([c(a-.3,b-.3,p,z1-.06),c(a-.3,b-.3,q,z1-.06),(.4,-1.7,z1+.25)]),[[0,1,2]],None,I['duff'],.5)
    if not lite:
        from sights import tuft
        R=np.random.default_rng(5); m=S.g('f')
        for i in range(520): a,r=R.uniform(0,6.283),R.random()**.5; tuft(m,(.4+1.95*r*np.cos(a),-1.7+1.4*r*np.sin(a),z+.72+.22*(1-r)),.13,('bloomy','bloomr','leaf2','bloomy','bloomy')[R.integers(5)] if r<.9 else 'leaf2',R)
        bench(S); [S.put('deckbench',T((x,y,z),rz=a)) for x,y,a in((3.4,-4.8,-1.57),(3.2,.6,-1.57),(-3.4,1.7,3.14))]
    # lower court of red boards with a stair up, glass cabin at the corner
    deck(g,[(-7.5,-13.2),(.6,-13.2),(.6,-6.),(-7.5,-6.)],13.9,14.5,'redpave',TIMBER); [deck(g,[(-3.6,-7.9+.32*i),(-.9,-7.9+.32*i),(-.9,-7.9+.32*(i+1)),(-3.6,-7.9+.32*(i+1))],14.5,14.5+.33*(i+1),BOARD,TIMBER) for i in range(6)]
    [glazed(g,side(p,q)[0],0,side(p,q)[1],13.7,18.1,lite,1.05,mat='coatedglass',rows=3) for p,q in(((.9,-10.15),(5.1,-10.15)),((5.1,-10.15),(5.1,-7.05)),((5.1,-7.05),(.9,-7.05)),((.9,-7.05),(.9,-10.15)))]; box(g,(3.,-8.6,18.2),(4.9,3.8,.24),0,I[PALE],rnd=.5); [box(g,(3.+sx*2.1,-8.6+sy*1.55,15.9),(.16,.16,4.4),0,I[PALE],rnd=.5) for sx in(-1,1) for sy in(-1,1)]; box(g,(6.4,-8.4,11.4),(2.5,2.9,5.6),0,I['cleanwhite'],rnd=.5); box(g,(6.4,-8.4,14.28),(2.8,3.2,.16),0,I['sheetgrey'],rnd=.5)
    # yard of plant between terrace and hall
    deck(g,[(-5.6,2.6),(4.6,2.6),(4.6,9.),(-5.6,9.)],3.,14.6,'seamgrey',PALE); R=np.random.default_rng(9)
    for i in range(8 if lite else 20): x,y=R.uniform(-2.6,4.),R.uniform(3.2,8.4); s=R.uniform(.7,1.5); box(g,(x,y,14.6+s/2),(s,R.uniform(.7,1.2),s),0,I[('cleanwhite','sheetgrey','cleanwhite','tubegrey')[i%4]],rnd=.5)
    box(g,(-4.4,5.6,17.4),(1.9,5.,.14),0,I[PALE],rnd=.5); [box(g,(-3.3,3.3+.62*i,16.9),(1.,.22,.08),0,I[PALE],rnd=.5) for i in range(8)]; [tube(g,[(x,y,14.6),(x,y,17.4)],.06,PALE,5) for x in(-5.2,-3.6) for y in(3.2,8.)]
    # white hall with strips of glass in its roof
    x0,x1,y0,y1,top=-5.8,4.4,9.,22.6,19.5; R_=[(x0,y0),(x1,y0),(x1,y1),(x0,y1)]; deck(g,[(x0-.5,y0-.4),(x1+.5,y0-.4),(x1+.5,y1+.5),(x0-.5,y1+.5)],top-.45,top,PALE)
    for i,(p,q) in enumerate(zip(R_,R_[1:]+R_[:1])): W,L=side(p,q); quad(g,W,(0,0,3.),(L,0,3.),(L,0,top-.4),(0,0,top-.4),PALE,.5); glazed(g,W,.8,L-.8,top-3.,top-1.,lite,1.6,y=-.04)
    for a,b in((10.,15.),(16.4,21.2)):
        quad(g,E4,(-3.6,a,top+.02),(-1.7,a,top+.02),(-1.7,b,top+.02),(-3.6,b,top+.02),'coatedglass',.5); [bar(g,(-3.7,y,top+.05),(-1.6,y,top+.05),.16,PALE,4) for y in np.linspace(a,b,4)]; [bar(g,(x,a,top+.05),(x,b,top+.05),.16,PALE,4) for x in(-3.7,-2.65,-1.6)]
    # lean-to roofs over the landings, each lower than the last
    for (xa,xb,ya,yb,za,zb,mat) in((4.9,8.2,9.2,22.4,17.6,16.2,'sheetgrey'),(8.2,11.6,9.2,22.6,15.6,13.9,'zincwhite'),(4.6,8.4,2.8,9.,15.,14.6,'sheetgrey')):
        V=np.array([(xa,ya,za),(xb,ya,zb),(xb,yb,zb),(xa,yb,za)]); quad(g,E4,*V,mat,.5); quad(g,E4,*(V[::-1]-[0,0,.22]),'sheetgrey',.5); [quad(g,E4,a-[0,0,.22],b-[0,0,.22],b,a,PALE) for a,b in zip(V,np.roll(V,-1,0))]
        lite or [bar(g,(xa,y,za+.03),(xb,y,zb+.03),.07,'seamgrey',4) for y in np.arange(ya+.6,yb,1.1)]
    for x,a,b,z0,z1 in((7.9,9.2,22.3,9.,16.),(11.3,9.2,22.4,9.,13.8)): W,L=side((x,a),(x,b)); wallface(g,W,0,L,z0,z1,PALE,0.,[(.6+2.55*i,z1-2.6,1.9,1.4) for i in range(5)],lite); W,L=side((x-3.3,a),(x,a)); quad(g,W,(0,0,z0),(L,0,z0),(L,0,z1),(0,0,z1),PALE,.5); W,L=side((x,b),(x-3.3,b)); quad(g,W,(0,0,z0),(L,0,z0),(L,0,z1),(0,0,z1),'blackmetal' if x>9 else PALE,.5)
    deck(g,[(4.,-6.),(13.6,-3.5),(13.6,9.2),(4.,9.2)],10.4,11.,BOARD,TIMBER); deck(g,[(11.3,6.),(15.4,6.),(15.4,23.),(11.3,23.)],8.5,9.,BOARD,PALE); rail(g,[(13.5,-3.4,11.),(13.5,6.,11.)],lite); rail(g,[(15.3,6.1,9.),(15.3,22.9,9.)],lite)
    for x,y,zt in((13.3,-3.,10.4),(13.3,2.,10.4),(15.,7.,8.5),(15.,12.,8.5),(15.,17.,8.5),(15.,22.4,8.5),(11.6,12.,8.5),(11.6,17.,8.5),(11.6,22.4,8.5),(7.,-4.4,10.4),(7.,2.,10.4)): box(g,(x,y,zt/2-5.),(.42,.42,zt+10.),0,I[PALE if y>5 else 'brownsteel'],rnd=.5)
    if not lite: [bar(g,(15.,a,-4.),(15.,b,8.4),.16,PALE,4) for a,b in((7.,12.),(17.,12.),(17.,22.4))]
    # frame of the landing where the cables run out over the slope, with a cabin waiting
    for y in(16.,21.6): bar(g,(11.5,y,13.4),(17.4,y,12.6),.34,'sheetgrey',4); bar(g,(17.2,y,2.),(17.2,y,12.8),.34,'sheetgrey',4)
    if not lite: [tube(g,[(11.,y,12.9),(17.3,y,12.3),(34.,y,4.)],.035,'postdark',5) for y in(17.2,20.4)]
    gondola(S); S.put('gondola',T((15.2,20.4,9.2),rz=0)); return S
def gondola(S):
    """square cabin with windows all round, hung from its carriage"""
    m=M(); l,w,h=4.4,2.3,2.35; box(m,(0,0,.45),(l,w,.9),0,I[PALE],rnd=.5); box(m,(0,0,1.45),(l-.06,w-.06,1.15),0,I['coatedglass'],rnd=.5); box(m,(0,0,2.2),(l+.06,w+.06,.35),0,I['postred'],rnd=.5); box(m,(0,0,.06),(l+.04,w+.04,.14),0,I['postred'],rnd=.5)
    for x in np.linspace(-l/2,l/2,5):
        for s in(-1,1): box(m,(x*.985,s*w/2*.985,1.45),(.12,.08,1.15),0,I[PALE],rnd=.5)
    bar(m,(0,0,2.3),(0,0,3.9),.16,'sheetgrey',4); box(m,(0,0,3.95),(1.9,.3,.28),0,I['postdark'],rnd=.5); S.lib['gondola']=('m',m)
def station(): return _station(True),_station(False),[pt('namsanstation',5.2,16.,17.4,(1.,0,0))]
MAKE={'namsanpavilion':pavilion,'towerplaza':plaza,'relaymast':relay,'beaconmounds':beacons,'namsancablecar':station}
