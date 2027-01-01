"""The pavement of Insadong-gil and what stands on it: grey stone slabs laid along the street, a rough pale kerb on each side of the lane, drain grates and covers, iron lamps, granite blocks to sit on, street-name arrows, stalls and the great brush at the north end.
The line of the street and the walls beside it come from the map; the widths of the lane and the kerb, the lamps and the blocks are read from photographs, and their places along the street are partly estimated.
Coordinates are metres from the anchor, x east, y north; heights from the ground at the anchor. Returns (far, near, parts)."""
import numpy as np, hanok as H
from shapely.geometry import Polygon,LineString,Point,box
from shapely.ops import unary_union
from kit import *
from parts import I
from masonry import pt
from sights import rod
from seafront import quad
from seomun import bx,put_,beam,twin,pane
from chinatown import A_,E4,both
from insadong import letters,label,garment,STOCK,CLOTH,bush,table,cards
class Way:
    """a line with the distance along it, positive to the left"""
    def __init__(s,P): s.P=A_(P)[:,:2]; s.Z=A_(P)[:,2:]; s.c=np.r_[0,np.cumsum(np.linalg.norm(np.diff(s.P,axis=0),axis=1))]
    def at(s,t,o=0.):
        i=int(np.clip(np.searchsorted(s.c,t)-1,0,len(s.P)-2)); d=s.P[i+1]-s.P[i]; L=np.linalg.norm(d); return s.P[i]+d*(t-s.c[i])/L+A_([-d[1],d[0]])/L*o
    def z(s,t,o=0.):
        """height t along and o across, from the middle and the two sides 8 m off"""
        m,l,r=(float(np.interp(t,s.c,s.Z[:,i])) for i in range(3)); return m+((l if o>0 else r)-m)*min(1.5,abs(o)/8)
    def near(s,p):
        b=(1e9,0,0)
        for i in range(len(s.P)-1):
            a,d=s.P[i],s.P[i+1]-s.P[i]; L=np.linalg.norm(d); t=np.clip((p-a)@d/L**2,0,1); e=p-a-d*t; q=float(np.linalg.norm(e)); b=min(b,(q,s.c[i]+t*L,np.sign(d[0]*e[1]-d[1]*e[0])*q))
        return b[1],b[2]
    def turn(s,t): i=int(np.clip(np.searchsorted(s.c,t)-1,0,len(s.P)-2)); d=s.P[i+1]-s.P[i]; return float(np.arctan2(d[1],d[0]))
LANE=2.55
def paving(line=(),walls=(),reach=11.,cut=None,lift=.07,step=5.,more=()):
    """line: [x, y, height, height 8 m to the left, 8 m to the right] of the street; walls: outlines it stops at; cut: [from, to] along it; more: extra outlines laid the same way"""
    w=Way(line); t0,t1=cut or (0,w.c[-1]); W_=unary_union([Polygon(q).buffer(.02) for q in walls]) if walls else Polygon()
    def lay(g,P,mat,up,rnd):
        for p in getattr(P,'geoms',[P]):
            if p.geom_type!='Polygon' or p.area<.02: continue
            t,V=tri(A_(p.exterior.coords)[:-1],[A_(h.coords)[:-1] for h in p.interiors]); S_=[w.near(v) for v in V]; X=np.c_[V,[w.z(s,o)+lift+up for s,o in S_]]; F=[]
            for f in t: a,b,c=X[f]; F.append(list(map(int,f if np.cross(b[:2]-a[:2],c[:2]-a[:2])>0 else f[::-1])))
            g.add(X,F,[[(S_[i][0],S_[i][1]) for i in f] for f in F],I[mat],rnd)
    def make(g,fine):
        r=np.random.default_rng(3); n=max(1,int(round((t1-t0)/step))); T_=np.linspace(t0,t1,n+1)
        for a,b in zip(T_[:-1],T_[1:]):
            strip=lambda o0,o1:Polygon([w.at(a,o0),w.at(b,o0),w.at(b,o1),w.at(a,o1)]).buffer(0).difference(W_); rough=int(a/step)%7==3
            lay(g,strip(-LANE,LANE),'pebbledark' if rough else 'darkgranite',0.,.5)
            for s in(-1,1): lay(g,strip(*sorted((s*(LANE+.34),s*reach))),'ashstone',.02,.45); lay(g,strip(*sorted((s*LANE,s*(LANE+.34)))),'palegranite',.035,.5)
        for q in more: lay(g,Polygon(q).difference(W_),'ashstone',.02,.45)
        if not fine: return
        for t in np.arange(t0+6,t1-2,17.):
            for s in(-1,1): V=T((*w.at(t+s*3,s*(LANE-.34)),w.z(t,s*LANE)+lift+.01),rz=w.turn(t)); bx(g,(0,0,0),(.95,.42,.02),'drumgrey',V); [bx(g,(-.39+i*.11,0,.012),(.055,.34,.012),'blackmetal',V) for i in range(8)]
        for t in np.arange(t0+11,t1-2,23.):
            o=r.uniform(-1.6,6); p=w.at(t,o)
            if not W_.buffer(.6).contains(Point(p)): a=np.arange(12)*np.pi/6; [g.add(np.c_[p[0]+R*np.cos(a),p[1]+R*np.sin(a),np.full(12,w.z(t,o)+lift+u)],[list(range(12))],None,I[m],.5) for R,u,m in((.42,.026,'ironbrown'),(.35,.032,'drumgrey'))]
    F,N=both(make); return F,N,[]
# ---------------------------------------------------------------- things on the pavement
def lamp(g,fine,V,h=4.6):
    """iron post with a cross of arms and four square lanterns"""
    bx(g,(0,0,.25),(.36,.36,.5),'blackmetal',V); rod(g,put_(V,(0,0,.3)),put_(V,(0,0,h)),.075,'blackmetal',8 if fine else 5); bx(g,(0,0,1.15),(.2,.2,.1),'blackmetal',V)
    for x,y in((1,0),(-1,0),(0,1),(0,-1)):
        bx(g,(x*.42,y*.42,h-.05),(.84 if x else .07,.84 if y else .07,.07),'blackmetal',V); fine and bx(g,(x*.30,y*.30,h-.22),(.60 if x else .04,.60 if y else .04,.04),'blackmetal',V); c=(x*.78,y*.78,h-.48); bx(g,c,(.28,.28,.46),'ledline' if fine else 'discream',V)
        if fine: [bx(g,(c[0]+a*.15,c[1]+b*.15,c[2]),(.035,.035,.56),'blackmetal',V) for a in(-1,1) for b in(-1,1)]; [bx(g,(c[0],c[1],c[2]+s*.27),(.38,.38,.05),'blackmetal',V) for s in(-1,1)]; [bx(g,(c[0]+(a*.15 if a else 0),c[1]+(b*.15 if b else 0),c[2]),(.02 if a else .30,.02 if b else .30,.03),'blackmetal',V) for a,b in((1,0),(-1,0),(0,1),(0,-1))]
def sign(g,fine,V,text='인사동길'):
    """arrow with the name of a street"""
    rod(g,put_(V,(0,0,0)),put_(V,(0,0,3.3)),.05,'blackmetal',6); z=3.0; P=A_([(.1,z-.18),(1.45,z-.18),(1.68,z),(1.45,z+.18),(.1,z+.18)])
    for s in(-1,1): g.add(put_(V,np.c_[P[:,0],np.full(5,s*.02),P[:,1]]),[[0,1,2,3,4][::-s]],None,I['navy'],.5); fine and s<0 and letters(g,V,.78,z+.02,.22,text,'edgewhite',-.021,1.06)
def block(g,fine,V,w=1.5,d=.55,h=.46):
    """rough granite to sit on"""
    r=np.random.default_rng(int(abs(V[0,3]*7+V[1,3]*3))); bx(g,(0,0,h/2),(w,d,h),'palegranite',V,r.random()); fine and bx(g,(0,0,h+.012),(w-.08,d-.08,.025),'ashstone',V,r.random())
def tub(g,fine,V,R=.62):
    """stone trough with a small shrub"""
    bx(g,(0,0,.28),(1.5,.8,.56),'palegranite',V); bx(g,(0,0,.57),(1.3,.6,.04),'umber',V); r=np.random.default_rng(5); [bush(g,put_(V,(x,0,.58)),.42,40 if fine else 10,r,'boxsprig',1.) for x in(-.35,.35)]
def stall(g,fine,V,mat='awninggreen',pal='sweet',stripe=None):
    """cart under a small tent"""
    r=np.random.default_rng(int(abs(V[0,3]*5)+3)); w,d=2.3,1.6
    for x in(-1,1): [rod(g,put_(V,(x*w/2,y*d/2,0)),put_(V,(x*w/2,y*d/2,2.15)),.022,'satinsteel',4) for y in(-1,1)]
    a=A_([(-w/2-.1,-d/2-.1,2.12),(w/2+.1,-d/2-.1,2.12),(w/2+.1,d/2+.1,2.12),(-w/2-.1,d/2+.1,2.12)]); [twin(g,put_(V,[a[i],a[(i+1)%4],(0,0,2.75)]),mat,.4+.1*i) for i in range(4)]; [twin(g,put_(V,[a[i],a[(i+1)%4],a[(i+1)%4]-[0,0,.22],a[i]-[0,0,.22]]),stripe or mat,.3) for i in range(4)]
    bx(g,(0,-.2,.45),(w-.3,.8,.9),'satinsteel',V); bx(g,(0,-.62,.5),(w-.4,.02,.6),'boomyellow',V); table(g,fine,V,0,-.2,w-.4,.7,.9,STOCK[pal],r,'satinsteel',2,.07)
def stand(g,fine,V,mat='yellow'):
    """board with a menu, on a stone foot"""
    bx(g,(0,0,.95),(.62,.06,1.7),mat,V); bx(g,(0,0,.06),(.7,.4,.12),'blackmetal',V)
    if fine: r=np.random.default_rng(int(abs(V[1,3]*11))); [bx(g,((i-.5)*.26,-.04,.35+j*.27),(.2,.015,.2),STOCK['sweet'][int(r.integers(7))],V,r.random()) for i in range(2) for j in range(5)]; letters(g,V,0,1.68,.14,'한정식','maroon',-.035)
def bollard(g,fine,V): lathe(g,[(.13,0),(.13,.62),(.16,.66),(.15,.80),(.08,.90),(0,.92)],9 if fine else 6,I['ashstone'],c=put_(V,(0,0,0)))
def scarves(g,fine,V):
    """rail of cloth by a shop door"""
    r=np.random.default_rng(int(abs(V[0,3]*13))); [rod(g,put_(V,(x,0,0)),put_(V,(x,0,1.45)),.018,'satinsteel',4) for x in(-.9,.9)]; rod(g,put_(V,(-.9,0,1.45)),put_(V,(.9,0,1.45)),.018,'satinsteel',4); [garment(g,V,x,0,1.42,.42,r.uniform(.8,1.1),CLOTH[int(r.integers(len(CLOTH)))],1.2+r.uniform(-.1,.1),r.random(),int(r.integers(1,3))) for x in np.arange(-.8,.85,.15 if fine else .5)]
def brushwork(g,fine,V):
    """the great writing brush of the north yard, its tip just touching the stroke it has drawn on the ground"""
    a=np.radians(64); d=A_([np.cos(a),0,np.sin(a)]); p=A_([0,0,.25]); R=14 if fine else 8; pts=[(0,.02),(.35,.16),(.9,.33),(1.5,.40),(2.0,.36),(2.15,.27)]; W_=frame(p,(0,1,0),np.cross(d,(0,1,0)),d); g.merge(turned([(r,h) for h,r in pts],R,'blackstone'),W_)
    g.merge(turned([(.27,2.15),(.30,2.25),(.17,2.35),(.15,5.4),(.20,5.45),(.20,5.6),(0,5.62)],R,'inkmetal'),W_)
    th=np.linspace(.25,5.6,40 if fine else 16); w=.55-.25*np.sin(th*1.1); c=A_([1.9,0]); i_=np.c_[c[0]+(2.1-w)*np.cos(th+2.9),c[1]+(2.1-w)*np.sin(th+2.9)]; o=np.c_[c[0]+(2.1+w*.6)*np.cos(th+2.9),c[1]+(2.1+w*.6)*np.sin(th+2.9)]
    for k in range(len(th)-1): quad(g,put_(V,[(*i_[k],.06),(*o[k],.06),(*o[k+1],.06),(*i_[k+1],.06)]),'blackstone')
def turned(prof,seg,mat): m=M(); lathe(m,prof,seg,I[mat]); return m
def jangseung(g,fine,V,mat='ashstone'):
    """stone guardian"""
    lathe(g,[(.34,0),(.32,1.1),(.30,1.5),(.34,1.75),(.33,2.1),(.24,2.3),(.20,2.45),(0,2.6)],10 if fine else 6,I[mat],c=put_(V,(0,0,0)))
    if fine: [lathe(g,[(.085,-.02),(.085,.05),(.0,.06)],7,I['palegranite'],c=put_(V,(s*.12,-.31,1.9))) for s in(-1,1)]; bx(g,(0,-.34,1.78),(.10,.12,.22),mat,V); bx(g,(0,-.32,1.58),(.26,.06,.05),'drumgrey',V)
def willow(g,fine,V,h=9.5,seed=1):
    """street willow: a tall bent stem, a few upright limbs, strands that hang from their ends"""
    q=np.random.default_rng(seed); k=h/9.5; lean=q.normal(size=2)*.35; top=A_([*lean,4.6*k]); m=M(); mid=A_([lean[0]*.2,lean[1]*.2,2.2*k]); pipe(m,[(0,0,-.3),mid,top],(.20*k,.15*k,.12*k),'bark',7 if fine else 5); E_=[]
    for i in range(8):
        a=i*2.4+q.random()*.6; R=q.uniform(.5,1.9)*k; e=top+[np.cos(a)*R,np.sin(a)*R,(q.uniform(2.,4.4)-R*.5)*k]; c=(top+e)/2+[np.cos(a)*.1,np.sin(a)*.1,.45*k]; pipe(m,[top-[0,0,.5*k*q.random()],c,e],(.07*k,.045*k,.02*k),'bark',5 if fine else 3); E_.append((e,q.uniform(.6,1.05)*k))
    for i in range(300 if fine else 64):
        e,R=E_[i%8]; a=q.random()*6.2832; o=A_([np.cos(a),np.sin(a),0]); s=q.random()**.5; c=e+o*R*s+[0,0,R*.6*np.sqrt(1-s*s)]; L=q.uniform(1.2,3.6)*k*(.55+.45*s); b=a+q.normal()*1.2; w=q.uniform(.05,.10) if fine else q.uniform(.18,.30); u=A_([-np.sin(b),np.cos(b),0])*w; x=q.uniform(0,.6); P=[c,c+o*.22*k-[0,0,L*.45],c+o*.30*k+A_([*(q.normal(size=2)*.10),-L])]; tone=q.uniform(.1,1.)
        for j in range(2): m.add([P[j]-u,P[j]+u,P[j+1]+u*.8,P[j+1]-u*.8],[[0,1,2,3]],[[(x,0),(x+.36,0),(x+.36,1),(x,1)]],I['willow'],tone)
    for i in range(70 if fine else 26):
        e,R=E_[i%8]; d=q.normal(size=3); d[2]=abs(d[2])*.9; d/=np.linalg.norm(d); c=e+d*R*q.uniform(.5,1.); n=d+q.normal(size=3)*.5; n/=np.linalg.norm(n); u=np.cross(n,q.normal(size=3)); u/=np.linalg.norm(u); w=np.cross(n,u); z=q.uniform(.26,.42) if fine else q.uniform(.45,.65); m.add([c-u*z-w*z,c+u*z-w*z,c+u*z+w*z,c-u*z+w*z],[[0,1,2,3]],[[(0,0),(1,0),(1,1),(0,1)]],I['willow'],q.uniform(.1,1.))
    g.merge(m,V)
def pipe(g,P,R,mat,n=6):
    """tapering stem through the points"""
    for p,q,a,b in zip(P[:-1],P[1:],R[:-1],R[1:]):
        p,q=A_(p),A_(q); d=(q-p)/np.linalg.norm(q-p); u=np.cross(d,[.3,.2,1.] if abs(d[2])<.95 else [1.,.2,0]); u/=np.linalg.norm(u); v=np.cross(d,u); t=np.arange(n)*2*np.pi/n; C=np.cos(t)[:,None]*u+np.sin(t)[:,None]*v; g.add(np.r_[p+C*a,q+C*b],[[j,(j+1)%n,n+(j+1)%n,n+j] for j in range(n)],None,I[mat],.5)
THINGS=dict(willow=willow,lamp=lamp,sign=sign,block=block,tub=tub,stall=stall,stand=stand,bollard=bollard,scarves=scarves,guardian=jangseung)
def furniture(items=()):
    """items: [kind, x, y, z, degrees, arguments]"""
    def make(g,fine):
        for k,x,y,z,a,*e in items:
            V=T((x,y,z),rz=np.radians(a))
            if k=='brush': m=M(); brushwork(m,fine,E4); g.merge(m,V)
            else: THINGS[k](g,fine,V,**(e[0] if e else {}))
    F,N=both(make); return F,N,[]
MAKE=dict(insapaving=paving,insathings=furniture)
