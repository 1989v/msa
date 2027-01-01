"""The top of Namsan round N Seoul Tower: the building under the tower with its timber decks, the sloping plaza, the broadcasting mast, the five beacon mounds and the upper station of the cable car.
Makers follow landmarks.py: local axes front = -Y, x right, z up, metres; z is the height above the zero of the site. The building and the plaza share the frame of seoultower.py: origin on the axis of the tower, x along the south front."""
import numpy as np, hanok as H
from kit import *
from parts import I
from masonry import quad,bump,poly
from steam import tube
from square import deck
from tilemuseum import side,latin,GLYPH
from museumgrounds import turn,along,flight
from nationalmuseum import rail
from seoultower import bar,at,spin,dish,section,baluster
pt=lambda k,x,y,z,n=(0,-1.,0):(k,np.array([x,y,z],float),np.asarray(n,float))
GLYPH.setdefault('W',(1.06,[[(0,1),(.22,0),(.46,.78),(.70,0),(.92,1)]]))
E4=np.eye(4); BOARD,TIMBER,PALE,DARK,STEEL,GREEN='deckwood','decking','cleanwhite','postdark','tubegrey','frame'
MAIN,LOWER,HIGH,GROUND=14.2,13.68,18.2,-5.       # main deck, deck below its three steps, raised deck on the west, court at the foot of the east front
F1,F2=10.7,6.9                                   # floors behind the east front
LDECK=[(-7.6,36.2),(-15.5,36.2),(-15.6,10.9),(-28.4,6.4),(-28.9,-13.),(-28.9,-21.3),(-19.4,-21.3),(-20.2,-6.6),(-15.8,3.6),(-12.9,9.4),(-7.9,14.)]
MDECK=[(-15.6,-15.1),(23.4,-15.1),(23.4,-10.6),(30.1,-10.6),(30.1,-1.2),(26.9,-1.2),(20.3,-1.),(20.2,22.4),(17.,22.4),(17.,25.4),(7.,25.4),(7.,27.5),(-7.7,27.5),(-7.9,10.),(-15.7,10.)]
def slats(g,W,x0,x1,z0,z1,lite,mat='ironbrown',step=.42,p=.09,y=0.,back='umber'):
    """upright boards with a gap between them"""
    quad(g,W,(x0,y,z0),(x1,y,z0),(x1,y,z1),(x0,y,z1),back,.5)
    if not lite: [bump(g,W,x+.05,x+step-.06,z0,z1,p,mat,y,cap=False) for x in np.arange(x0,x1-step*.6,step)]
def glazed(g,W,x0,x1,z0,z1,lite,cw=1.6,y=0.,mat='coatedglass',fr=STEEL,rows=1):
    quad(g,W,(x0,y,z0),(x1,y,z0),(x1,y,z1),(x0,y,z1),mat,.5)
    if lite: return
    n=max(1,round((x1-x0)/cw)); [bump(g,W,x-.04,x+.04,z0,z1,.10,fr,y,cap=False) for x in np.linspace(x0+.04,x1-.04,n+1)]; [bump(g,W,x0,x1,z-.04,z+.04,.08,fr,y) for z in np.linspace(z0+.04,z1-.04,rows+1)]
def wallface(g,W,x0,x1,z0,z1,mat=PALE,y=0.,wins=(),lite=False):
    """plain painted wall with windows (x,z,w,h) set into it"""
    quad(g,W,(x0,y,z0),(x1,y,z0),(x1,y,z1),(x0,y,z1),mat,.5)
    for x,z,w,h in wins: quad(g,W,(x,y-.02,z),(x+w,y-.02,z),(x+w,y-.02,z+h),(x,y-.02,z+h),'coatedglass',.5); lite or ([bump(g,W,a-.05,a+.05,z-.05,z+h+.05,.07,STEEL,y) for a in(x,x+w/2,x+w)],[bump(g,W,x,x+w,b-.05,b+.05,.07,STEEL,y) for b in(z,z+h)])
def parapet(g,P,z,lite,h=1.1,mat=TIMBER,cap=True,lock=None,S=None,base=None):
    """timber breast wall along P, its outside on the right hand, with a pale coping"""
    for p,q in zip(P[:-1],P[1:]):
        W,L=side(p,q); z0=z if base is None else base; quad(g,W,(0,0,z0),(L,0,z0),(L,0,z+h),(0,0,z+h),mat,.5); quad(g,W,(L,.16,z),(0,.16,z),(0,.16,z+h),(L,.16,z+h),mat,.5); box(g,(L/2,.08,z+h+.03),(L+.16,.24,.07),0,I['sheetgrey'],T=W,rnd=.5)
        if lite: continue
        [bump(g,W,0,L,b,b+.20,.035,mat,0.) for b in np.arange(z0+.05,z+h-.1,.26)]; [bump(g,W@T((L,.16,0),rz=np.pi),0,L,b,b+.20,.03,mat,0.) for b in np.arange(z+.05,z+h-.1,.26)]
def planks(g,P,z,step=.29,along=0):
    """joints between the boards of a timber deck, parallel to x (along=0) or y"""
    from shapely.geometry import Polygon,LineString
    A=Polygon(P).buffer(-.05); x0,y0,x1,y1=A.bounds; lo,hi=((y0,y1),(x0,x1))[along]
    for t in np.arange(lo+step/2,hi,step):
        l=A.intersection(LineString([(x0-1,t),(x1+1,t)] if along==0 else [(t,y0-1),(t,y1+1)]))
        for q in getattr(l,'geoms',[l]):
            if q.length<.2: continue
            (a,b),(c,d)=q.coords[0],q.coords[-1]; w=.011; quad(g,E4,*(((a,b-w,z),(c,d-w,z),(c,d+w,z),(a,b+w,z)) if along==0 else ((a+w,b,z),(c+w,d,z),(c-w,d,z),(a-w,b,z))),'umber',.3)
def battens(g,P0,P1,z): bar(g,(*P0,z+.015),(*P1,z+.015),.10,PALE,4)
# ---------------------------------------------------------------- padlocks
LOCKS=('bloomr','bloomr','rosepaint','bloomp','orangered','leafred','crimsonglass','postdark','postdark','goldpaint','sheetgrey','sheetgrey','tubegrey','cleanwhite','tubeblue','millgreen')
def lockmesh(S,name,w=1.2,h=1.0,n=150,seed=1):
    """panel of a rail hidden under padlocks: small bodies of every colour with a few heart-shaped tags"""
    R=np.random.default_rng(seed); m=M(); [tube(m,[(x,0,0),(x,0,h)],.02,STEEL,4) for x in(0,w)]
    for i in range(n):
        x,z=R.uniform(.03,w-.03),R.uniform(.06,h); s=R.uniform(.045,.085); y=R.choice((-1,1))*R.uniform(.03,.10); box(m,(0,0,0),(s*R.uniform(.9,1.3),.045,s*R.uniform(.9,1.5)),0,I[LOCKS[R.integers(len(LOCKS))]],T=T((x,y,z),rz=R.uniform(-.5,.5),ry=R.uniform(-.6,.6)),rnd=float(R.random()))
    quad(m,E4,(0,.0,0),(w,.0,0),(w,.0,h),(0,.0,h),'netting'); quad(m,E4,(w,.0,0),(0,.0,0),(0,.0,h),(w,.0,h),'netting'); S.lib[name]=('m',m)
def locktree(S,name,h=3.1,r=.84,n=1000,seed=3):
    """steel tree covered with padlocks: a shaggy cone that bulges over its foot"""
    R=np.random.default_rng(seed); m=M(); prof=lambda t:np.interp(t,(0,.06,.2,.5,.8,.95,1.),(.66,.94,1.,.72,.40,.26,.08))*r
    turn(m,[(prof(t)*.93,.22+t*(h-.22)) for t in(0,.06,.2,.5,.8,.95,1.)],14,'umberbrick'); tube(m,[(0,0,0),(0,0,.4)],.09,'postdark',7)
    for i in range(n):
        t=1-R.random()**.62; a=R.uniform(0,6.283); q=prof(t)+R.uniform(-.03,.05); s=R.uniform(.05,.088); box(m,(0,0,0),(s*1.1,.05,s*R.uniform(1.,1.6)),0,I[LOCKS[R.integers(len(LOCKS))]],T=T((q*np.cos(a),q*np.sin(a),.22+t*(h-.22)),rz=a+np.pi/2+R.uniform(-.5,.5),rx=R.uniform(-.5,.3),ry=R.uniform(-.7,.7)),rnd=float(R.random()))
    S.lib[name]=('m',m)
# ---------------------------------------------------------------- building under the tower
def _south(g,lite):
    """white front to the south: bands of wall and window that step out a little on the way down, on columns"""
    y=lambda z:np.interp(z,(1.5,17.),(-25.2,-24.5)); xa=lambda z:np.interp(z,(1.5,17.),(-19.8,-18.6)); xb=lambda z:np.interp(z,(1.5,17.),(25.6,24.))
    Z=[(1.5,4.4,PALE),(4.4,7.5,'duskglass'),(7.5,10.1,PALE),(10.1,11.3,'duskglass'),(11.3,13.7,PALE),(13.7,14.9,'duskglass'),(14.9,16.9,PALE)]
    for a,b,mat in Z:
        gl=mat!=PALE; d=.35 if gl else 0.
        for p,q in(((xa,y),(xb,y)),((xb,y),(xb,lambda z:-15.1)),((xa,lambda z:-15.1),(xa,y))):
            f=lambda c,z:np.array([c[0](z),c[1](z),z]); A,B,C_,D=f(p,a),f(q,a),f(q,b),f(p,b); n=np.cross(B-A,D-A); n/=np.linalg.norm(n); o=-n*d; V=[A+o,B+o,C_+o,D+o]; quad(g,E4,*V,mat,.5)
            if not gl: quad(g,E4,A-n*.35,B-n*.35,B,A,'sheetgrey'); quad(g,E4,D,C_,C_-n*.35,D-n*.35,'sheetgrey')
            L=np.linalg.norm(B-A); k=int(L/1.5)
            if not lite and gl: [bar(g,A+(B-A)*t+o+n*.04,D+(C_-D)*t+o+n*.04,.07,STEEL,4) for t in np.linspace(0,1,k+1)]
            if not lite and not gl: m_=(a+b)/2; bar(g,f(p,m_)+n*.005,f(q,m_)+n*.005,.03,'seamgrey',4); [bar(g,A+(B-A)*t+n*.005,D+(C_-D)*t+n*.005,.025,'seamgrey',4) for t in np.linspace(0,1,max(2,k//3)+1)]
    deck(g,[(-18.4,-24.3),(23.8,-24.3),(23.8,-21.),(-18.4,-21.)],15.4,15.8,'sheetgrey')
    R=np.random.default_rng(12)
    for i in range(7 if lite else 17): x=-17.+i*(35./(6 if lite else 16))*.62; h=R.uniform(.8,1.5); box(g,(x,-22.8+.4*(i%2),15.8+h/2),(R.uniform(.9,1.5),R.uniform(1.,1.6),h),0,I[('cleanwhite','cleanwhite','sheetgrey')[i%3]],rnd=.5); lite or box(g,(x,-22.8+.4*(i%2),15.84+h),(.7,.7,.08),0,I['postdark'],rnd=.5)
    deck(g,[(xa(1.5),-24.6),(xb(1.5),-24.6),(xb(1.5),-15.1),(xa(1.5),-15.1)],1.2,1.5,PALE)
    for x in np.linspace(-18.6,24.4,9): box(g,(x,-23.6,(GROUND-3+1.3)/2),(.8,.8,1.3-GROUND+3),0,I[PALE],rnd=.5)
    W,L=side((-19.,-19.),(25.,-19.)); glazed(g,W,0,L,-7.6,1.3,lite,2.2,mat='coatedglass',rows=3); deck(g,[(-19.8,-26.4),(25.6,-26.4),(25.6,-19.),(-19.8,-19.)],-8.6,-5.2,'concrete')
    rail(g,[(-19.6,-26.2,-5.2),(25.4,-26.2,-5.2)],lite)
def _strip(S,g,lite):
    """long glass room along the south edge of the main deck"""
    x0,x1,y0,y1,e0,e1=-15.4,30.2,-21.1,-15.1,19.65,19.35
    W,L=side((x1,y1),(x0,y1)); glazed(g,W,0,L,MAIN,e1-.25,lite,1.52,mat='coatedglass',rows=2); W,L=side((x0,y0),(x1,y0)); glazed(g,W,0,L,16.9,e0-.25,lite,1.5,mat='coatedglass')
    V=np.array([(x0-.3,y0-.35,e0),(x1+.3,y0-.35,e0),(x1+.3,y1+.5,e1),(x0-.3,y1+.5,e1)]); quad(g,E4,*V,'sheetgrey'); quad(g,E4,*(V[::-1]-[0,0,.28]),'sheetgrey'); [quad(g,E4,a-[0,0,.28],b-[0,0,.28],b,a,PALE) for a,b in zip(V,np.roll(V,-1,0))]
    if not lite:
        for t in np.linspace(0,1,19): a,b=V[0]+(V[1]-V[0])*t,V[3]+(V[2]-V[3])*t; bar(g,a+[0,0,.03],b+[0,0,.03],.09,STEEL,4)
        for t in(.0,.25,.5,.75,1.): a,b=V[0]+(V[3]-V[0])*t,V[1]+(V[2]-V[1])*t; bar(g,a+[0,0,.03],b+[0,0,.03],.08,STEEL,4)
        R=np.random.default_rng(4)
        for i in range(11): t,u=(R.integers(18)+.5)/18,(R.integers(4)+.5)/4; c=V[0]+(V[1]-V[0])*t+(V[3]-V[0])*u; box(g,(*c[:2],c[2]+.03),(2.2,1.3,.03),0,I['cleanwhite'],rnd=.5)
    # its east end: boards in two bays between white floors
    W=side((x1,y0),(x1,y1))[0]; slats(g,W,0,6.,GROUND+4.5,19.2,lite)
    for z,h in((6.4,.9),(11.1,.8),(15.0,.5),(18.9,.5)): bump(g,W,-.1,6.1,z,z+h,.5,PALE,0.)
    for z in(7.9,12.4,16.2): glazed(g,W,.5,5.5,z,z+2.0,lite,1.25,y=-.12)
    for y in(y0+.1,y1-.1): box(g,(x1+.25,y,(GROUND+19.3)/2),(.45,.4,19.3-GROUND),0,I[PALE],rnd=.5)
def _east(S,g,lite):
    """east front: floors that hang out over a court, a glass lift, an open frame and terraces"""
    X=30.1
    # back wall under the overhang, its glass and boards
    W,L=side((26.6,-21.),(26.6,-1.2)); slats(g,W,0,5.,GROUND,F2,lite); glazed(g,W,5.,L,GROUND,F2-.4,lite,1.6,rows=3)
    for z,a in((F2,-21.1),(F1,-13.9)):
        deck(g,[(20.,a),(X,a),(X,-1.2),(20.,-1.2)],z-.42,z,TIMBER,PALE); box(g,(X+.06,(a-1.2)/2,z+.02),(.26,-1.2-a,.95),0,I[PALE],rnd=.5); rail(g,[(X,a,z+.35),(X,-1.3,z+.35)],lite)
        W,L=side((25.2,a),(25.2,-1.2)); glazed(g,W,0,L,z,z+3.3,lite,1.6,rows=2)
        if not lite: [box(g,(26.6+.6*(k%2),y,z+.24),(1.1,.5,.46),0,I[('postred','cleanwhite','bark')[k%3]],rnd=.5) for k,y in enumerate(np.arange(a+1.5,-2.5,1.7))]
    for y in(-20.6,-14.,-7.6,-1.6): box(g,(29.6,y,(GROUND+F2)/2),(.5,.5,F2-GROUND),0,I[PALE],rnd=.5)
    deck(g,[(26.6,-21.1),(30.2,-21.1),(30.2,-1.2),(26.6,-1.2)],GROUND-.5,GROUND+.62,TIMBER); along(g,[(30.5,-21.1),(30.5,-1.2)],GROUND-.5,GROUND+1.35,.34,'plazastone')
    # open bay beside the glass room: white beams over a balcony
    for y in(-14.4,-12.6,-10.9): bar(g,(23.4,y,16.9),(X,y,16.9),.34,PALE,4); bar(g,(23.4,y,14.35),(X,y,14.35),.30,PALE,4)
    bar(g,(X,-15.,16.9),(X,-10.7,16.9),.34,PALE,4); bar(g,(X,-10.9,F1),(X,-10.9,17.),.32,PALE,4); W,L=side((23.4,-15.1),(23.4,-10.6)); glazed(g,W,0,L,F1,MAIN,lite,1.5); rail(g,[(23.4,-15.,MAIN),(23.4,-10.6,MAIN),(X-.1,-10.6,MAIN)],lite)
    box(g,(X+.06,-5.9,MAIN-.3),(.3,9.5,.75),0,I[PALE],rnd=.5); rail(g,[(X,-10.6,MAIN),(X,-1.3,MAIN)],lite)
    # lift
    x0,x1,y0,y1,top=26.9,30.3,-1.15,1.95,19.5
    for p,q in(((x0,y0),(x1,y0)),((x1,y0),(x1,y1)),((x1,y1),(x0,y1)),((x0,y1),(x0,y0))):
        W,L=side(p,q); quad(g,W,(0,0,GROUND-1),(L,0,GROUND-1),(L,0,top),(0,0,top),'duskglass',.5); box(g,(0,0,(GROUND-1+top)/2),(.22,.22,top-GROUND+1),0,I[PALE],T=W,rnd=.5)
        for i,z in enumerate(np.arange(GROUND,top+.1,1.96)):
            bar(g,W[:3,:3]@[0,-.05,z]+W[:3,3],W[:3,:3]@[L,-.05,z]+W[:3,3],.11,'sheetgrey',4)
            if not lite and z+1.9<top: m_=W[:3,:3]@[L/2,-.05,z]+W[:3,3]; [bar(g,m_,W[:3,:3]@[u,-.05,z+1.2]+W[:3,3],.075,PALE,4) for u in(0,L)]
    deck(g,[(x0-.15,y0-.15),(x1+.15,y0-.15),(x1+.15,y1+.15),(x0-.15,y1+.15)],top-.1,top+.22,'sheetgrey')
    deck(g,[(20.2,-1.2),(26.9,-1.2),(26.9,1.9),(20.2,1.9)],MAIN-.45,MAIN,BOARD,PALE)
    # walkway along the edge, and what shows below it
    deck(g,[(20.3,1.9),(23.3,1.9),(23.3,27.6),(20.3,27.6)],MAIN-.4,MAIN+.14,'greypaver',PALE); rail(g,[(20.35,2.,MAIN+.1),(20.35,22.5,MAIN+.1)],lite); rail(g,[(23.2,27.5,MAIN+.1),(23.2,2.,MAIN+.1)][::-1],lite)
    W,L=side((21.6,1.9),(21.6,27.4)); glazed(g,W,0,16.,F1,MAIN-.4,lite,1.6); glazed(g,W,0,16.,F2,F1-.45,lite,1.6); slats(g,W,0,16.,GROUND-3,F2,lite,step=.5); quad(g,W,(16.,0,GROUND-3),(L,0,GROUND-3),(L,0,MAIN),(16.,0,MAIN),'plazastone',.5)
    for z,x,y0_,y1_ in((F1,26.6,2.,11.2),(F2,25.5,2.,17.6)):
        deck(g,[(20.3,y0_),(x,y0_),(x,y1_),(20.3,y1_)],z-.42,z,TIMBER,PALE); box(g,(x+.03,(y0_+y1_)/2,z+.05),(.28,y1_-y0_,.95),0,I[PALE],rnd=.5); box(g,((20.3+x)/2,y1_,z+.05),(x-20.3,.28,.95),0,I[PALE],rnd=.5)
    for y in(3.,7.,11.): bar(g,(23.2,y,MAIN),(26.6,y,MAIN),.36,PALE,4); bar(g,(26.6,y,GROUND-1),(26.6,y,MAIN),.34,PALE,4)
    bar(g,(26.6,2.8,MAIN),(26.6,11.2,MAIN),.36,PALE,4)
    W,L=side((26.4,3.1),(26.4,10.9)); [slats(g,W,a,a+1.15,GROUND-1,F1-.3,lite,step=.3) for a in(.1,3.3,6.5)]; [bump(g,W,1.3,3.2,z,z+.5,.1,PALE) for z in(-1.6,1.,3.6)]; [bump(g,W,4.6,6.4,z,z+.5,.1,PALE) for z in(-1.6,1.,3.6)]
def _west(S,g,lite):
    """raised deck, its boarded walls and the lower parts on the west"""
    deck(g,LDECK,HIGH-.5,HIGH,BOARD,TIMBER); lite or planks(g,LDECK,HIGH+.006)
    # shop front below the deck, facing the tower
    for p,q in(((-7.9,14.),(-7.6,27.5)),((-7.6,27.5),(-7.6,36.2)),((-12.9,9.4),(-7.9,14.)),((-15.8,3.6),(-12.9,9.4)),((-20.2,-6.6),(-15.8,3.6))):
        W,L=side(p,q); glazed(g,W,0,L,MAIN-.6,HIGH-1.5,lite,1.7,y=.9,mat='blackmetal' if p[1]>27 else 'coatedglass'); quad(g,W,(0,0,HIGH-1.55),(L,0,HIGH-1.55),(L,0,HIGH-.45),(0,0,HIGH-.45),'slatepanel' if p[1]>27 else 'sheetgrey',.5); quad(g,W,(0,.9,HIGH-1.55),(L,.9,HIGH-1.55),(L,0,HIGH-1.55),(0,0,HIGH-1.55),'sheetgrey')
        if not lite and p[1]<27: [bump(g,W,x,x+1.2,HIGH-1.35,HIGH-.7,.05,('sheetgrey','cleanwhite','seamgrey')[int(x)%3]) for x in np.arange(.3,L-1.3,1.75)]
    W,L=side((-7.6,27.5),(-7.6,36.2))
    if not lite: latin(g,W,'TICKET',4.6,6.7,HIGH-1.26,.56,'limepaint',-.06,.17); [bump(g,W,a,b,HIGH-1.28,HIGH-1.21,.05,'limepaint') for a,b in((.1,4.4),(6.9,8.5))]; latin(g,W,'N',.8,1.5,HIGH-.25,1.15,'limepaint',-.12,.20); latin(g,W,'SEOUL TOWER',1.7,6.4,HIGH-.42,.78,'sheetgrey',-.12,.15); [(bump(g,W,x,x+1.55,z0,z1,p,m_,y=.9)) for x in(2.9,4.6,6.3) for z0,z1,p,m_ in((MAIN+.1,MAIN+.95,.16,'umber'),(MAIN+.95,MAIN+1.75,.05,'paleaqua'),(MAIN+1.8,HIGH-1.62,.10,'ironbrown'))]
    W,L=side((-7.6,36.2),(-15.5,36.2)); slats(g,W,0,L,8.,HIGH-.5,lite,step=.5,back='umber'); W,L=side((-15.5,36.2),(-15.6,10.9)); slats(g,W,0,L,8.,HIGH-.5,lite,step=.5,mat='ironbrown')
    # breast walls: the outer ones carry the orange boards, all are hung with locks inside
    parapet(g,[LDECK[i] for i in(0,1)],HIGH,lite); parapet(g,[LDECK[i] for i in(1,2)],HIGH,lite); parapet(g,[LDECK[i] for i in(2,3,4,5,6)],HIGH,lite,mat='ochrepanel',base=15.2); parapet(g,[LDECK[i] for i in(6,7,8,9,10,0)],HIGH,lite)
    V=np.array([(-20.6,-6.,17.3),(-16.,4.1,17.3),(-13.6,8.9,17.3),(-12.6,8.2,17.1),(-14.9,3.4,17.1),(-19.5,-6.4,17.1)]); g.add(V,[[0,5,4,1],[1,4,3,2]],None,I['curtainglass'],.5); g.add(V-[0,0,.06],[[1,4,5,0],[2,3,4,1]],None,I['sheetgrey'],.5)
    # white floors with small windows under the orange boards
    for p,q,ws in(((-28.4,6.4),(-28.9,-21.3),((1.,11.6),(4.2,11.6),(8.,11.6),(12.,11.6),(16.,11.6),(20.,11.6),(24.,11.6),(21.,8.),(22.,4.),(2.,8.),(6.4,8.),(10.,8.),(15.,8.),(2.,4.),(8.,4.),(14.,4.),(3.,.4),(11.,.4))),((-28.9,-21.3),(-19.2,-21.3),((.8,11.6),(4.2,11.6),(7.2,11.6),(1.2,8.),(5.,8.),(1.2,4.),(5.,4.))),((-15.6,10.9),(-28.4,6.4),((1.5,11.6),(5.,11.6),(9.,11.6),(2.4,8.),(8.,8.),(4.,4.)))):
        W,L=side(p,q); wallface(g,W,0,L,-7.,15.2,PALE,0.,[(x,z,1.9,1.5) for x,z in ws],lite); lite or [bump(g,W,0,L,z,z+.12,.06,'sheetgrey') for z in(-.8,3.,6.8,10.6)]
    box(g,(-14.4,37.5,HIGH-2.1),(3.2,2.4,4.4),0,I['crimsonglass'],rnd=.5); box(g,(-14.4,37.5,HIGH+.2),(3.5,2.7,.2),0,I['postred'],rnd=.5); box(g,(-14.,38.72,HIGH-1.1),(1.9,.06,1.3),0,I['cleanwhite'],rnd=.5); box(g,(-18.,38.,HIGH-3.),(3.4,2.6,3.),0,I['blackmetal'],rnd=.5)
    # lower green roof with its hut beside the long arm, a pale flue and the annexe at the foot
    deck(g,[(-20.5,36.2),(-20.3,7.5),(-15.6,7.5),(-15.6,36.2)],3.,12.2,BOARD,PALE); rail(g,[(-20.4,36.,12.2),(-20.3,14.2,12.2)],lite); deck(g,[(-29.3,8.2),(-23.2,8.2),(-23.2,13.6),(-29.3,13.6)],-7.,10.2,GREEN,'sheetgrey'); [(parapet(g,[a,b],10.2,True,.35,PALE)) for a,b in(((-29.3,8.2),(-23.2,8.2)),((-23.2,8.2),(-23.2,13.6)),((-23.2,13.6),(-29.3,13.6)),((-29.3,13.6),(-29.3,8.2)))]; [turn(g,[(.62,10.2),(.62,11.5),(.3,11.75),(.05,11.8)],10 if lite else 16,'cleanwhite',c=(x,y,0)) for x,y in((-24.4,9.6),(-24.6,12.4),(-27.6,9.4))]
    for c,s,z0,mat in(((-18.,15.6),(3.2,5.4,2.4),12.2,'sheetgrey'),((-18.2,25.),(2.4,3.,1.9),12.2,PALE)): box(g,(*c,z0+s[2]/2),s,0,I[mat],rnd=.5); box(g,(*c,z0+s[2]+.06),(s[0]+.3,s[1]+.3,.12),0,I[GREEN],rnd=.5); lite or [box(g,(c[0]+dx,c[1]+dy,z0+s[2]+.4),(.7,.9,.6),0,I['cleanwhite'],rnd=.5) for dx,dy in((-.6,-1.),(.6,.6))]
    turn(g,[(1.25,-6.),(1.25,19.4),(1.05,19.6),(.1,19.65)],12 if lite else 24,PALE,c=(-30.6,-4.,0)); deck(g,[(-37.6,5.),(-37.4,-26.4),(-19.9,-26.4),(-19.9,-21.3),(-28.9,-21.3),(-28.4,5.)],-9.,3.2,'seamgrey','mintpaint')
    for p,q in(((-37.6,5.),(-37.4,-26.4)),((-37.4,-26.4),(-19.9,-26.4))): W,L=side(p,q); parapet(g,[p,q],3.2,lite,.6,PALE); glazed(g,W,1.,L-1.,-1.,1.9,lite,1.8,y=-.03)
    R=np.random.default_rng(6)
    for i in range(6 if lite else 15): x,y=R.uniform(-36.4,-30.4),R.uniform(-25.,3.6); w,d,h=R.uniform(.9,2.6),R.uniform(.8,1.9),R.uniform(.8,2.1); box(g,(x,y,3.2+h/2),(w,d,h),0,I[('cleanwhite','sheetgrey','tubegrey')[i%3]],rnd=.5)
    if not lite:
        [battens(g,a,b,HIGH) for a,b in(((-22.5,-6.3),(-28.8,-6.1)),((-20.7,-1.5),(-28.3,-.8)),((-22.5,-6.3),(-18.6,2.4)),((-15.3,30.5),(-7.8,30.3)),((-15.3,24.),(-7.9,23.8)),((-15.3,17.5),(-7.9,17.3)),((-15.4,11.2),(-9.6,12.6)),((-28.5,-12.),(-20.2,-12.)))]
        box(g,(-9.9,34.4,HIGH+1.2),(2.6,2.2,2.4),0,I['blackmetal'],rnd=.5); box(g,(-9.9,34.4,HIGH+2.46),(3.2,2.8,.14),0,I['cleanwhite'],rnd=.5); box(g,(-9.9,35.55,HIGH+1.5),(1.9,.08,1.2),0,I['hedgegreen'],rnd=.5)
        for i in range(3): lockmesh(S,f'lockrail{i}',seed=20+i)
        k=0
        for p,q in((1,2),(2,3),(3,4),(10,0)):
            W,L=side(LDECK[p],LDECK[q]); n=int((L-.8)/1.2)
            for i in range(n): S.put(f'lockrail{k%3}',W@T((.4+1.2*i,.36,HIGH+.06))); k+=1
        for i in range(2): locktree(S,f'locktree{i}',seed=30+i)
        for i,(x,y) in enumerate([(-27.,-19.6+2.6*j) for j in range(4)]+[(-23.6,-19.8+2.7*j) for j in range(3)]): S.put(f'locktree{i%2}',T((x,y,HIGH),rz=i*1.7,s=(.92,.92,.9)))
def _deck(S,g,lite):
    """main deck between the glass room and the plaza, with what stands on it"""
    deck(g,MDECK,MAIN-.35,MAIN,BOARD,TIMBER); lite or planks(g,MDECK,MAIN+.006); R=np.random.default_rng(8)
    for i in range(3): y=27.5+.82*i; z=MAIN-.173*(i+1); deck(g,[(-7.7,y),(7.,y),(7.,y+.85),(-7.7,y+.85)],z-.2,z+.0,BOARD,TIMBER); bar(g,(-7.6,y+.0,z+.19),(7.,y+.0,z+.19),.11,'creampaint',4)
    r=np.array([(-15.5,29.9,LOWER),(7.,29.9,LOWER),(7.,34.,LOWER),(9.4,34.5,LOWER-.1),(3.2,39.4,12.3),(-15.5,39.4,12.75)]); g.add(r,[[0,1,2],[0,2,3],[0,3,4],[0,4,5]],[[tuple(r[i][:2]) for i in f] for f in([0,1,2],[0,2,3],[0,3,4],[0,4,5])],I[BOARD],.5)
    lite or planks(g,[(-15.5,29.9),(7.,29.9),(7.,34.)],LOWER+.006)
    for a,b in zip(r[2:],r[3:]): quad(g,E4,(*a[:2],a[2]-4),(*a[:2],a[2]),(*b[:2],b[2]),(*b[:2],b[2]-4),TIMBER); quad(g,E4,(*b[:2],b[2]-4),(*b[:2],b[2]),(*a[:2],a[2]),(*a[:2],a[2]-4),TIMBER)
    # way down to the entrance: stair, slanted wall under a tilted roof, round glass shaft
    n=17; [deck(g,[(7.,33.8-.42*(i+1)),(17.,33.8-.42*(i+1)),(17.,33.8-.42*i),(7.,33.8-.42*i)],LOWER-.175*(i+1)-.3,LOWER-.175*(i+1),'plazastone') for i in range(n)]
    if not lite:
        for x in(7.25,13.2,16.5): tube(g,[(x,33.8,LOWER+.9),(x,26.66,F1+.95)],.03,'polishsteel',5); [tube(g,[(x,33.8-.42*i,LOWER-.175*i),(x,33.8-.42*i,LOWER-.175*i+.9)],.022,'polishsteel',4) for i in range(0,18,3)]
    deck(g,[(7.,22.),(17.,22.),(17.,26.7),(7.,26.7)],F1-.3,F1,TIMBER); deck(g,[(7.,33.8),(17.,33.8),(17.6,36.),(9.4,36.3),(7.,34.)],LOWER-4.,LOWER,BOARD,TIMBER); lite or planks(g,[(7.,33.8),(17.,33.8),(17.6,36.),(9.4,36.3),(7.,34.)],LOWER+.006); quad(g,E4,(17.,25.38,F1),(7.,25.38,F1),(7.,25.38,MAIN-.3),(17.,25.38,MAIN-.3),'blackmetal',.5); quad(g,E4,(7.,25.4,F1),(7.,34.,F1),(7.,34.,LOWER),(7.,27.5,MAIN),'plazastone',.5)
    W=side((17.,25.42),(7.,25.42))[0]; bump(g,W,0,10.,MAIN-.95,MAIN+.02,.16,PALE); lite or latin(g,W,'ENTRANCE',1.4,4.2,MAIN-.66,.40,'postdark',-.17)
    z=lambda y,t:np.interp(y,(22.6,36.4),(16.9,17.9))+t; lean=lambda zz:-.03*(zz-F1)
    f=lambda y,zz:(17.1+lean(zz),y,zz); quad(g,E4,f(36.2,F1),f(22.6,F1),f(22.6,z(22.6,-.3)),f(36.2,z(36.2,-.3)),'shadegranite',.5); quad(g,E4,(18.6,23.2,8.),(18.6,36.2,8.),(18.6,36.2,z(36.2,-.3)),(18.6,23.2,z(23.2,-.3)),'shadegranite',.5); quad(g,E4,(18.6,36.2,8.),(17.1,36.2,8.),f(36.2,z(36.2,-.3)),(18.6,36.2,z(36.2,-.3)),'shadegranite',.5)
    if not lite:
        # joints of the stone: courses that fall towards the door and close up, with staggered cross joints
        course=lambda k,y:np.interp(y,(22.7,36.1),(F1-.6+.72*k,F1+.25+.98*k)); rj=np.random.default_rng(4)
        for k in range(8):
            Y=np.linspace(36.1,22.7,12); [bar(g,f(a,course(k,a)),f(b,course(k,b)),.03,'seamgrey',4) for a,b in zip(Y,Y[1:]) if F1<min(course(k,a),course(k,b)) and max(course(k,a)-z(a,-.34),course(k,b)-z(b,-.34))<0]
            for y in np.arange(23.4+rj.uniform(0,1.6),36.,2.3): lo,hi=max(F1,course(k,y)),min(course(k+1,y-.12),z(y,-.34)); hi-lo>.2 and bar(g,f(y,lo),f(y-.12,hi),.03,'seamgrey',4)
        q=lambda y,zz,o=.03:np.array(f(y,zz))-[o,0,0]
        quad(g,E4,q(35.9,16.62),q(30.5,15.52),q(30.5,16.16),q(35.9,17.3),'millgreen',.5)
        for a,b,c_ in((29.8,26.6,15.5),(26.9,24.2,15.9),(31.2,27.4,14.3),(26.8,24.4,13.9)): quad(g,E4,q(a,c_),q(b,c_-.5),q(b,c_-.27),q(a,c_+.25),'postdark',.5)
        Wl=np.eye(4); Wl[:3,0]=(0,-1,-.208); Wl[:3,1]=(1,0,0); Wl[:3,2]=(-.03,0,1); Wl[:3,3]=q(35.6,16.66,.05); latin(g,Wl,'TOWER',0,1.9,0,.46,'cleanwhite',0.,.14); latin(g,Wl,'ENTRANCE',2.15,4.85,0,.46,'cleanwhite',0.,.14)
    B=np.array([(19.3,23.2,z(23.2,-.25)),(19.1,36.6,z(36.6,-.25)),(15.6,36.5,z(36.5,.2)),(15.6,23.,z(23.,.2))]); quad(g,E4,*B,'cleanwhite',.5); quad(g,E4,*(B[::-1]-[0,0,.42]),'sheetgrey',.5); [quad(g,E4,a-[0,0,.42],b-[0,0,.42],b,a,'sheetgrey') for a,b in zip(B,np.roll(B,-1,0))]
    G=np.array([B[3],B[2],B[2]+[-.75,-.3,.10],B[3]+[-.75,0,.10]])+[0,0,.04]; g.add(G,[[0,1,2,3],[3,2,1,0]],None,I['curtainglass'],.5)
    if not lite: [bar(g,B[0]+(B[1]-B[0])*t+[0,0,.03],B[3]+(B[2]-B[3])*t+[0,0,.03],.05,'sheetgrey',4) for t in np.linspace(0,1,11)]; bar(g,(B[0]+B[3])/2+[0,0,.03],(B[1]+B[2])/2+[0,0,.03],.05,'sheetgrey',4)
    k=14 if lite else 40; turn(g,[(1.5,F1),(1.5,17.1),(1.62,17.15),(1.62,17.45),(.05,17.55)],k,'aquaglass',c=(11.1,25.6,0)); turn(g,[(1.56,17.1),(1.66,17.16),(1.66,17.48),(.05,17.6)],k,PALE,c=(11.1,25.6,0)); [turn(g,[(1.53,a),(1.57,a+.03),(1.57,a+.10),(1.53,a+.13)],k,STEEL,c=(11.1,25.6,0)) for a in np.arange(F1+.6,17.,.95 if not lite else 2.)]
    # big N beside the stair
    Wn=T((6.3,35.3,LOWER),rz=np.pi)
    for a,b in(((0,0),(0,3.1)),((0,3.1),(2.3,0)),((2.3,0),(2.3,3.1))): p,q=np.array([a[0],0,a[1]]),np.array([b[0],0,b[1]]); d=(q-p)/np.linalg.norm(q-p); W=Wn@frame((p+q)/2,d,(0,1.,0),np.cross(d,(0,1.,0))); L=np.linalg.norm(q-p); box(g,(0,0,0),(L+.3,.75,.46),0,I['cleanwhite'],T=W,rnd=.5); box(g,(0,0,0),(L+.1,.79,.20),0,I['postgreen'],T=W,rnd=.5)
    # lawn with flowers, white bird cage, tents, planters along the edge
    poly_=[(10.3,14.),(4.6,14.9),(4.6,20.8),(10.,19.4)]; deck(g,poly_,MAIN,MAIN+.07,'lawn'); cage_(S); S.put('birdcage',T((3.9,23.3,MAIN)))
    for c,mat,w in(((12.6,16.9),'cleanwhite',3.0),((12.3,20.2),'blushpaint',3.0)): tent(S,f'tent{mat}',mat); S.put(f'tent{mat}',T((*c,MAIN),rz=.06))
    tent(S,'tentblushpaint','blushpaint'); S.put('tentblushpaint',T((-20.4,8.9-1.6,HIGH),rz=.35,s=.9)); S.put('tentcleanwhite',T((-21.,5.,HIGH),rz=.35,s=.5))
    globes(S,lite); [S.put('globepot',T((19.55+.35*np.sin(i*2.3),.6+.52*i,MAIN),rz=i*1.3,s=.85+.3*((i*7)%5)/5)) for i in range(0,31,2 if lite else 1)]; lite or [S.put('globepot',T((R.uniform(5.2,9.8),R.uniform(15.3,19.3),MAIN-.25),rz=i,s=.62)) for i in range(11)]
    if not lite:
        [battens(g,a,b,MAIN) for a,b in(((7.1,25.5),(7.1,27.5)),((14.6,22.9),(14.6,25.4)),((-7.,20.),(3.,24.8)))]; rail(g,[(7.,27.5,MAIN),(7.,25.45,MAIN),(14.6,25.45,MAIN)],lite); rail(g,[(17.7,22.3,MAIN),(20.2,22.4,MAIN)],lite)
        table(S); [S.put('picnicset',T((x,y,z),rz=a)) for x,y,z,a in((1.8,33.4,LOWER-.2,.5),(-24.6,-10.6,HIGH,.4))]; bench(S); [S.put('deckbench',T((x,y,z),rz=a)) for x,y,z,a in((-10.4,28.2,HIGH,1.5),(-13.6,26.4,HIGH,1.6),(-9.4,18.4,HIGH,1.5),(-23.,2.6,HIGH,.2),(-26.,-3.4,HIGH,1.5),(0.,16.2,MAIN,.3),(-5.,20.5,MAIN,1.4),(15.6,10.,MAIN,1.5),(16.2,-3.,MAIN,1.6))]
def tent(S,name,mat):
    if name in S.lib: return
    m=M(); [tube(m,[(x,y,0),(x,y,2.1)],.04,'cleanwhite',5) for x in(-1.45,1.45) for y in(-1.45,1.45)]; E=[(-1.55,-1.55),(1.55,-1.55),(1.55,1.55),(-1.55,1.55)]
    for p,q in zip(E,E[1:]+E[:1]): quad(m,E4,(*p,1.95),(*q,1.95),(*q,2.25),(*p,2.25),mat); m.add(np.array([(*p,2.25),(*q,2.25),(0,0,3.0)]),[[0,1,2]],None,I[mat],.5)
    for s in(-1,1): quad(m,E4,(-1.45*s,1.45,.0),(1.45*s,1.45,.0),(1.45*s,1.45,1.0),(-1.45*s,1.45,1.0),mat)
    box(m,(0,-.9,.48),(2.3,.7,.95),0,I['cleanwhite'],rnd=.5); S.lib[name]=('m',m)
def cage_(S):
    """white open summer house shaped like a bird cage"""
    if 'birdcage' in S.lib: return
    m=M(); turn(m,[(1.75,0),(1.75,.16),(1.6,.18),(.05,.18)],24,'blushpaint'); n=12
    for i in range(n): t=2*np.pi*i/n; c,s=np.cos(t),np.sin(t); tube(m,[(1.55*c,1.55*s,.15),(1.55*c,1.55*s,2.2),(1.38*c,1.38*s,2.72),(.92*c,.92*s,3.12),(.30*c,.30*s,3.36),(.06*c,.06*s,3.55)],.04,'cleanwhite',5)
    for z,r in((.9,1.55),(1.9,1.55),(2.2,1.55),(2.95,1.14)): P=[(r*np.cos(t),r*np.sin(t),z) for t in np.linspace(0,2*np.pi,25)]; tube(m,P,.035,'cleanwhite',5)
    tube(m,[(0,0,3.5),(0,0,3.95)],.05,'cleanwhite',5); box(m,(0,.8,.5),(1.7,.45,.08),0,I['cleanwhite'],rnd=.5); S.lib['birdcage']=('m',m)
def globes(S,lite):
    """clay pot with a clipped round bush and white flowers"""
    from sights import tuft
    if 'globepot' in S.lib: return
    R=np.random.default_rng(3); m=M(); turn(m,[(.17,0),(.25,.34),(.28,.36),(.28,.42),(.05,.42)],10,'maroon')
    for i in range(40 if lite else 110):
        d=R.normal(size=3); d/=np.linalg.norm(d); tuft(m,(d[0]*.26,d[1]*.26,.68+d[2]*.25),.105,'bloomw' if i%4 else 'leaf2',R)
    S.lib['globepot']=('m',m)
def table(S):
    m=M(); box(m,(0,0,.74),(1.1,1.1,.05),0,I['deckwood'],rnd=.5); tube(m,[(0,0,0),(0,0,2.45)],.035,STEEL,6)
    for i in range(4):
        a=i*np.pi/2; c,s=np.cos(a),np.sin(a); box(m,(c*.95,s*.95,.44),(.42,.42,.05),0,I['deckwood'],rnd=.5); tube(m,[(c*.95,s*.95,0),(c*.95,s*.95,.44)],.03,'postdark',5); t=[(1.3*np.cos(a+k*np.pi/4),1.3*np.sin(a+k*np.pi/4),2.12) for k in(-1,0,1)]; m.add(np.array([*t,(0,0,2.55)]),[[0,1,3],[1,2,3]],None,I['tealpaint' if i%2 else 'cleanwhite'],.5)
    S.lib['picnicset']=('m',m)
def bench(S):
    if 'deckbench' in S.lib: return
    m=M(); [box(m,(0,-.18+.12*i,.44),(1.8,.10,.05),0,I['cleanwhite'],rnd=.5) for i in range(4)]; [box(m,(s*.7,0,.21),(.07,.42,.42),0,I['postdark'],rnd=.5) for s in(-1,1)]; S.lib['deckbench']=('m',m)
def _podium(lite):
    S=H.Scene(); g=S.g('p'); _south(g,lite); _strip(S,g,lite); _east(S,S.g('e'),lite); _west(S,S.g('w'),lite); _deck(S,S.g('d'),lite)
    for p,q in(((19.8,35.9),(17.6,36.3)),((23.3,27.6),(19.8,35.9))): along(S.g('d'),[q,p][::-1],GROUND-3,MAIN-.4,.3,'plazastone',None)
    deck(S.g('d'),[(17.6,22.4),(23.3,22.4),(23.3,27.6),(19.8,35.9),(17.6,36.2)],MAIN-.6,MAIN-.25,'greypaver')
    return S
def podium(): return _podium(True),_podium(False),[pt('timberdeck',-7.5,27.6,19.,(.7,.7,0)),pt('lovelocks',-15.5,24.,19.6,(-1.,0,0)),pt('towerentrance',13.2,33.,16.2,(0,1.,0)),pt('glasslift',30.4,.4,12.,(1.,0,0))]
MAKE={'towerpodium':podium}
