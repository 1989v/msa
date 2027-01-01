"""The grounds of the National Museum of Korea at Yongsan: the paved upper court with its square lamps, the broad stair and the ramp that lead up to it, the walled banks over the pond,
the tea house under the edge of the court and the eight-sided pavilion on stone legs.
Makers follow landmarks.py: local axes front = -Y, x right, z up, metres. They share the origin of nationalmuseum.py, the foot of the great wall; z=0 is the upper court."""
import numpy as np, hanok as H
from kit import *
from parts import I
from masonry import quad,bump
from steam import tube
from square import deck
from tilemuseum import side,sheet
from nationalmuseum import WALL,STEEL,DIM,face,flank,glaze,rail,under
pt=lambda k,x,y,z,n=(0,-1.,0):(k,np.array([x,y,z],float),np.asarray(n,float))
E4=np.eye(4); LOW,MID,PROM,WATER=-4.5,-3.55,-5.2,-5.92     # lower court, bank under the ivy wall, walk beside the pond, water
RIGHT=np.array([(-38.6,-86.4),(-31.3,-76.7),(-26.6,-70.6),(-12.9,-59.1),(-7.7,-57.2),(7.5,-52.1)]); LEFT=np.array([(-49.,-81.8),(-42.8,-70.4),(-33.2,-60.8),(-19.8,-51.9),(-12.2,-47.9),(3.4,-40.9)]); LEVEL=(-4.5,-3.,-3.,-1.5,-1.5,0.)   # the two edges of the stair at the foot and head of its three flights
IVY=[(-43.6,-102.9),(-41.6,-94.),*map(tuple,RIGHT),(67.8,-46.5),(67.8,-52.5)]; IVYTOP=[-3.45,-3.45,-3.45,-1.95,-1.95,-.45,-.45,1.05,1.05,1.05]
def soft(P,n=2):
    """rounded line through the same bends, its ends kept"""
    P=np.array(P,float)
    for _ in range(n): P=np.r_[P[:1],np.stack([P[:-1]*.75+P[1:]*.25,P[:-1]*.25+P[1:]*.75],1).reshape(-1,2)[1:-1],P[-1:]]
    return [(round(float(x),2),round(float(y),2)) for x,y in P]
CURVE=soft([(-31.,-124.),(-33.6,-115.),(-33.9,-106.),(-32.2,-97.5),(-28.9,-89.6),(-24.9,-83.2),(-13.7,-73.4),(-1.8,-66.6),(10.4,-63.1),(22.8,-60.7),(33.8,-60.4),(44.1,-61.),(53.,-62.8)])+[(51.,-77.3)]
QUAY=[(51.,-77.3),(59.2,-79.4),(65.3,-82.4),(66.9,-81.4),(79.5,-94.8),(87.3,-90.9),(94.9,-86.4),(103.,-82.)]
ROOF=[(72.,-55.5),(68.5,-60.8),(89.,-82.2),(98.3,-75.),(152.,-49.)]
TEABOX=[(5.,-71.2,24.,-63.9),(28.,-70.6,47.,-63.9)]         # low stone beds beside the walk
DARK=((-67.6,-105.3),(-55.6,-75.5))                         # the dark wall between ramp and stair
STAIRLAMPS=[(-63.6,-105.6,LOW),(-57.,-92.7,-3.6),(-51.2,-79.2,-3.1),(-45.2,-65.,-3.)]
COURTLAMPS=[(7.6,-28.,0.),(66.,-28.,0.),(121.,-28.,0.),(147.,-28.,0.),(171.,-28.,0.),(222.,-26.,0.)]
def along(g,P,z0,z1,t,mat,cap='seamgrey',back=None,over=.05,ch=.10,open_=(),out=0.):
    """wall along a line, its face on the right-hand side as one walks: z0 and z1 may differ from point to point"""
    P=np.asarray(P,float); n=len(P); z0=np.broadcast_to(np.asarray(z0,float),n); z1=np.broadcast_to(np.asarray(z1,float),n); d=np.diff(P,axis=0); d/=np.linalg.norm(d,axis=1)[:,None]; nn=np.c_[-d[:,1],d[:,0]]; o=np.r_[nn[:1],(nn[1:]+nn[:-1])/np.maximum(1+np.sum(nn[1:]*nn[:-1],1),.3)[:,None],nn[-1:]]; P=P-o*out; t=t+out; Q=P+o*t; F=P-o*over; B=Q+o*over; s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]
    v=lambda p,z:(p[0],p[1],z); uvs=(1.5/1.7,.62/1.015) if mat==WALL else (1.,1.)
    for i in range(n-1):
        if i in open_: continue
        for A,a,b,m in((P,i,i+1,mat),(Q,i+1,i,back or mat)): g.add(np.array([v(A[a],z0[a]),v(A[b],z0[b]),v(A[b],z1[b]),v(A[a],z1[a])]),[[0,1,2,3]],[[(s[a]*uvs[0],z0[a]*uvs[1]),(s[b]*uvs[0],z0[b]*uvs[1]),(s[b]*uvs[0],z1[b]*uvs[1]),(s[a]*uvs[0],z1[a]*uvs[1])] if A is P else [(-s[a]*uvs[0],z0[a]*uvs[1]),(-s[b]*uvs[0],z0[b]*uvs[1]),(-s[b]*uvs[0],z1[b]*uvs[1]),(-s[a]*uvs[0],z1[a]*uvs[1])]],I[m],.5)
        if cap:
            lo,hi=z1-.005,z1+ch
            for A,a,b in((F,i,i+1),(B,i+1,i)): g.add(np.array([v(A[a],lo[a]),v(A[b],lo[b]),v(A[b],hi[b]),v(A[a],hi[a])]),[[0,1,2,3]],[[(s[a],.1),(s[b],.1),(s[b],.1+ch),(s[a],.1+ch)]],I[cap],.5)
            g.add(np.array([v(F[i],hi[i]),v(F[i+1],hi[i+1]),v(B[i+1],hi[i+1]),v(B[i],hi[i])]),[[0,1,2,3]],[[(s[i],.1),(s[i+1],.1),(s[i+1],.55),(s[i],.55)]],I[cap],.5)
    for i,e in((0,0),(n-1,1)):
        a,b=(Q[i],P[i]) if e==0 else (P[i],Q[i]); g.add(np.array([v(a,z0[i]),v(b,z0[i]),v(b,z1[i]+(ch if cap else 0)),v(a,z1[i]+(ch if cap else 0))]),[[0,1,2,3]],None,I[mat],.5)
    return s
def handrail(g,P,lite,h=.95,step=1.6,r=.028,double=False):
    P=np.asarray(P,float); up=np.array([0,0,h])
    if lite: return
    tube(g,P+up,r,STEEL,6); double and tube(g,P+up*.62,r*.8,STEEL,5)
    for p,q in zip(P[:-1],P[1:]): n=max(1,int(np.linalg.norm(q-p)/step)); [tube(g,[p+(q-p)*t,p+(q-p)*t+up],r*.85,STEEL,5,cap=False) for t in np.linspace(0,1,n+1)]
def lamp(S,name,h,w,foot):
    """square post of fluted steel with a lit glass head, on a block of stone"""
    m=M(); box(m,(0,0,foot/2),(w*1.62,w*1.62,foot),0,I['oldgranite'],rnd=.5); z0,z1=foot,h*.735
    for s in(-1,1):
        for a in(0,1):   # four corner posts with a sunk strip between each pair
            box(m,(s*w*.34,(a*2-1)*w*.34,(z0+z1)/2),(w*.30,w*.30,z1-z0),0,I['sheetgrey'],rnd=.55)
        box(m,(0,s*w*.36,(z0+z1)/2),(w*.40,w*.16,z1-z0),0,I['sheetgrey'],rnd=.3); box(m,(s*w*.36,0,(z0+z1)/2),(w*.16,w*.40,z1-z0),0,I['sheetgrey'],rnd=.3)
    box(m,(0,0,z1+.04),(w*1.06,w*1.06,.08),0,I['tubegrey'],rnd=.5); hh=h*.955; box(m,(0,0,(z1+hh)/2),(w*.94,w*.94,hh-z1-.08),0,I['milkroof'],rnd=.5)
    for sx in(-1,1):
        for sy in(-1,1): box(m,(sx*w*.49,sy*w*.49,(z1+hh)/2),(.05,.05,hh-z1),0,I['tubegrey'],rnd=.5)
    box(m,(0,0,(hh+h)/2),(w*1.08,w*1.08,h-hh),0,I['sheetgrey'],rnd=.6); S.lib[name]=('m',m)
def horns(S):
    m=M(); lathe(m,[(.05,0),(.09,.10),(.20,.30),(.21,.33)],8,I['postdark'],cap=False); S.lib['courthorn']=('m',m)
# ---------------------------------------------------------------- stair, ramp and planted banks on the west
def flight(g,a0,b0,a1,b1,z0,z1,n,lite,mat='oldgranite'):
    """steps between two edges that need not run parallel: a on the left, b on the right, foot first"""
    a0,b0,a1,b1=(np.asarray(v,float) for v in(a0,b0,a1,b1)); P=lambda t,z:(np.r_[a0+(a1-a0)*t,z],np.r_[b0+(b1-b0)*t,z]); W=np.linalg.norm(b0-a0); D=np.linalg.norm((a1+b1-a0-b0)/2)
    for i in range(n):
        za,zb=z0+(z1-z0)*i/n,z0+(z1-z0)*(i+1)/n; t,u=i/n,(i+1)/n; l,r=P(t,za); l2,r2=P(t,zb); l3,r3=P(u,zb); g.add(np.array([l,r,r2,l2]),[[0,1,2,3]],[[(0,.06),(W,.06),(W,.06+zb-za),(0,.06+zb-za)]],I[mat],.25); g.add(np.array([l2,r2,r3,l3]),[[0,1,2,3]],[[(0,D*t),(W,D*t),(W,D*u),(0,D*u)]],I['courtpave'],.5)
def turn(m,prof,n,mat,c=(0,0,0),rnd=.5):
    """turned body with as many sides as asked for; prof from the outside foot up and over"""
    a=np.linspace(0,2*np.pi,n+1); grid(m,np.array([[(c[0]+r*np.cos(t),c[1]+r*np.sin(t),c[2]+z) for r,z in prof] for t in a]),I[mat],smooth=True,rnd=rnd,flip=True)
def bowls(S):
    """flower bowl of pale concrete, heaped with pansies in the warm months"""
    from sights import tuft
    R=np.random.default_rng(9); m=M(); turn(m,[(.26,0),(.34,.03),(.52,.14),(.66,.30),(.735,.45),(.745,.50),(.70,.505),(.66,.46)],28,'cleanwhite'); turn(m,[(.68,.45),(.35,.53),(.01,.56)],20,'duff'); S.lib['courtbowl']=('m',m)
    for k,mat in enumerate(('bloomv','bloomp')):
        m=M()
        for j in range(330): r=.72*R.random()**.5; a=R.random()*6.283; tuft(m,(r*np.cos(a),r*np.sin(a),.50+.17*(1-(r/.74)**2)+(.035 if j%5 else 0)),.074 if j%5 else .08,mat if j%5 else 'leaf2',R)
        S.lib[f'pansy{k}']=('m',m)
def _stairs(lite):
    S=H.Scene(); g=S.g('b'); R=np.random.default_rng(12)
    for k in range(0,6,2): flight(g,LEFT[k],RIGHT[k],LEFT[k+1],RIGHT[k+1],LEVEL[k],LEVEL[k+1],10,lite)
    for k in(1,3): deck(g,np.array([LEFT[k],RIGHT[k],RIGHT[k+1],LEFT[k+1]]),LEVEL[k]-.1,LEVEL[k],'courtpave')
    along(g,[tuple(p) for p in LEFT[::-1]],[LOW-.3]*6,[z+.02 for z in LEVEL[::-1]],.35,WALL,None)
    along(g,[tuple(p) for p in LEFT[2:][::-1]],[z-.1 for z in LEVEL[2:][::-1]],[z+.55 for z in LEVEL[2:][::-1]],.45,WALL)        # kerb of the beds on the left of the upper flights
    IN=[np.r_[p+(q-p)/np.linalg.norm(q-p)*.12,z] for p,q,z in zip(RIGHT,LEFT,LEVEL)]; handrail(g,IN,lite,.85,2.2)
    bowls(S); lamp(S,'stairlamp',8.65,.90,.75)
    if not lite:
        m=M(); box(m,(0,0,.34),(.17,.17,.68),0,I['postdark'],rnd=.5); box(m,(0,0,.56),(.18,.11,.17),0,I['ledline'],rnd=.5); S.lib['stepbollard']=('m',m)
        C_=(LEFT+RIGHT)/2
        for k in range(0,6,2):
            d=C_[k+1]-C_[k]; u=d/np.linalg.norm(d)
            for i in range(10): p=C_[k]+d*(i+.5)/10; z=LEVEL[k]+.15*(i+1); S.put('courtbowl',T((*p,z),s=(.92,)*3)); S.put(f'pansy{(i+k)//3%2}',T((*p,z),rz=R.random()*6.28,s=(.92,)*3)); i%2==0 and S.put('stepbollard',T((*(p-u*.72),z),rz=np.arctan2(u[1],u[0])+np.pi/2))
    for x,y,z in STAIRLAMPS: S.put('stairlamp',T((x,y,z),rz=np.radians(66)))
    # ramp beside a dark wall, a narrow stair on the other side of it
    (ax,ay),(bx,by)=DARK; u=np.array([bx-ax,by-ay]); L=np.hypot(*u); u/=L; n=np.array([-u[1],u[0]]); a=np.array([ax,ay]); at=lambda s,o,z:np.r_[a+u*s+n*o,z]
    g.add(np.array([at(0,7.2,LOW),at(0,.0,LOW),at(L,.0,-3.),at(L,7.2,-3.)]),[[0,1,2,3]],[[(0,0),(7,0),(7,L),(0,L)]],I['courtpave'],.5); along(g,[tuple(at(L,7.5,0)[:2]),tuple(at(0,7.5,0)[:2])],[LOW-.4]*2,[-2.6,-4.1],.35,WALL)
    along(g,[tuple(at(0,-.55,0)[:2]),tuple(at(L,-.55,0)[:2])],LOW-.3,-1.35,.55,'darkgranite','darkgranite',over=.02,ch=.06)
    handrail(g,[at(.3,3.6,LOW),at(L-.3,3.6,-3.)],lite,.9,.62,double=True); lite or tube(g,[at(.6,.10,LOW+.9),at(L-.5,.10,-3.+.9)],.03,STEEL,6)
    for i in range(3): s=5.+i*9.; flight(g,at(s,-.55,0)[:2],at(s,-5.9,0)[:2],at(s+1.6,-.55,0)[:2],at(s+1.6,-5.9,0)[:2],LOW+.5*i,LOW+.5*(i+1),4,lite); t=s+1.6; e=L if i==2 else s+9.; z=LOW+.5*(i+1); g.add(np.array([at(t,-.55,z),at(t,-5.9,z),at(e,-5.9,z),at(e,-.55,z)]),[[0,1,2,3]],[[(0,0),(5.3,0),(5.3,e-t),(0,e-t)]],I['courtpave'],.5)
    deck(g,np.array([(-55.7,-75.6),(-50.1,-77.8),(-44.7,-71.9),(-44.4,-71.3),(-55.2,-74.7)]),-3.1,-2.98,'courtpave'); along(g,[(-45.,-72.),(-50.,-77.6),(-55.6,-91.),(-61.7,-105.)],LOW-.3,-2.55,.3,WALL); along(g,[(-75.,-46.),(-75.,-71.),(-62.3,-71.3)],LOW-.8,-3.,.35,WALL); along(g,YARDRING,LOW-1.5,-3.25,.35,WALL)
    # four walls of split granite stepping up behind the landing
    for i in range(4): y=-46.+1.25*i; z0,z1=-3.1+1.1*i,-3.+1.1*(i+1); along(g,[(-75.,y),(-27.,y)],z0,z1,.35,WALL); sheet(g,-75.,-27.,y+.3,y+1.3,z1-.02,'duff' if i%2 else 'courtpave')
    for x,o in((-75.,-1),(-27.,1)): flank(g,x,-46.,-40.5,-3.1,1.4,o)
    along(g,[(-27.,-41.),(-75.,-41.)],-.3,1.4,.4,WALL)
    # beds: their retaining walls, tubs of bamboo on the landing
    for P,z0,z1 in BEDWALLS: along(g,P,z0,z1,.40,WALL)
    bamboo(S,lite); k_=1 if lite else 2; RB=np.random.default_rng(78); [S.put(f'tubbamboo{i%k_}',T((x,y,z),rz=a)) for i,(x,y,z,a) in enumerate([(-37.6,-63.6,-2.,.78),(-35.,-61.2,-2.,.78),(-44.4,-52.,-2.,.1),(-49.,-52.4,-2.,.1)]+[(x,-42.6-.9*(i%2)+(x+27)*.02,.42,RB.random()*6) for i,x in enumerate(np.arange(-25.5,-4.,1.9))])]
    for x,y,a in((-37.6,-63.6,.78),(-35.,-61.2,.78),(-44.4,-52.,.1),(-49.,-52.4,.1)): box(g,(0,0,.5),(3.,1.5,1.),0,I['bark'],rnd=.5,T=T((x,y,-3.),rz=a))
    return S
YARDRING=[(-73.,-102.),(-142.,-110.),(-137.,-119.),(-133.,-119.),(-132.,-122.),(-77.,-115.),(-73.,-102.)]     # raised yard over the long low building
BEDWALLS=[([(-44.4,-72.),(-49.8,-82.8),(-57.6,-104.6),(-61.8,-104.6)],LOW-.2,-2.55),([(-20.,-52.6),(-33.6,-61.4),(-34.6,-50.),(-27.,-46.)],-3.2,-1.7),([(3.4,-40.7),(-12.3,-47.6),(-19.9,-51.6),(-19.9,-46.05),(-27.,-46.05)],[-.1,-1.6,-1.9,-1.9,-1.9],.50)]
def stairs(): return _stairs(True),_stairs(False),[pt('broadstair',-38.,-80.,-3.2),pt('stairlamps',-57.,-92.9,4.2)]
# ---------------------------------------------------------------- banks over the pond and the tea house
def creeper(S,g,P,z0,z1,lite,R,cover=.62,step=.52,tag='bankivy',out=0.):
    """creeper on a wall face: leafy clumps, thick in places and bare in others"""
    from steelmuseum import clump
    if lite: return
    if tag+'0' not in S.lib:
        for i in range(3): clump(S,f'{tag}{i}',56,.115,(.48,.09,.46),('boxsprig','sprig',.85),R)
    P=np.asarray(P,float); z0=np.broadcast_to(z0,len(P)).astype(float); z1=np.broadcast_to(z1,len(P)).astype(float); k=0
    for i in range(len(P)-1):
        W,L=side(P[i],P[i+1])
        for x in np.arange(.2,L,step):
            k+=1; f=.5+.5*np.sin(k*.21+1.7*np.sin(k*.053)); top=z1[i]+(z1[i+1]-z1[i])*x/L; bot=z0[i]+(z0[i+1]-z0[i])*x/L
            for z in np.arange(top-.15,bot+.2,-step):
                if R.random()<cover*(.35+f): S.put(f'{tag}{R.integers(3)}',W@T((x+R.normal()*.12,-.07-out,z+R.normal()*.12))@frame((0,0,0),*(lambda a:((np.cos(a),0,np.sin(a)),(0,1,0),(-np.sin(a),0,np.cos(a))))(R.uniform(0,6.28))))
def bench(S,lite):
    if 'quaybench' in S.lib: return
    m=M(); [box(m,(0,-.16+.11*i,.43),(1.7,.09,.04),0,I['bark'],rnd=.5) for i in range(4)]; [box(m,(0,.24+.02*i,.58+.13*i),(1.7,.035,.10),0,I['bark'],rnd=.5) for i in range(3)]
    for s in(-1,1): box(m,(s*.72,.02,.21),(.06,.42,.42),0,I['postdark'],rnd=.5); box(m,(s*.72,.27,.62),(.05,.05,.5),0,I['postdark'],rnd=.5)
    S.lib['quaybench']=('m',m)
def _bank(lite):
    S=H.Scene(); g=S.g('b'); R=np.random.default_rng(7); P=np.array(IVY); top=np.array(IVYTOP); n=len(P)
    foot=np.array([LOW-.2]*2+[MID-.2]*(n-2)); low=np.minimum(top-.95,np.array([LOW,LOW,LOW,-3.,-3.,-1.5,-1.5,0,0,0])+.05)
    Q=P[::-1]; along(g,Q,foot[::-1],low[::-1],.55,'seongdol',None); along(g,Q,low[::-1],top[::-1],.45,WALL,over=.04)
    creeper(S,g,Q[2:-2],MID,low[2:-2][::-1]*0+np.array(low[::-1][2:-2])+.55,lite,R,.95)
    C=np.array(CURVE); along(g,C[:-1][::-1],PROM-.25,MID+.05,.45,WALL,over=.05,ch=.12); along(g,[C[-1],C[-2]],PROM-.3,MID+.05,.45,WALL,over=.05,ch=.12)
    creeper(S,g,C[6:36][::-1],PROM,MID-.1,lite,R,.24)
    along(g,[(-43.6,-103.2),(-37.5,-114.),(-31.3,-124.2)],LOW-.3,MID+.02,.4,WALL)
    Y=np.array(QUAY); along(g,Y,WATER-1.,MID+.06,.5,'darkgranite','oldgranite',over=.06,ch=.12,out=.16); creeper(S,g,Y,MID-.9,MID+.25,lite,R,.55,out=.18)
    for x0,y0,x1,y1 in TEABOX:
        along(g,[(x0,y0),(x1,y0),(x1,y1),(x0,y1),(x0,y0)],PROM-.15,PROM+.38,.34,'longgranite',over=.02,ch=.08)
    _pines(S,lite); bench(S,lite)
    if not lite:
        D=np.cumsum(np.r_[0,np.linalg.norm(np.diff(C,axis=0),axis=1)]); pos=lambda s:np.array([np.interp(s,D,C[:,i]) for i in(0,1)])
        for s in(30.,35.5,41.,46.5,52.,57.5,99.,111.): p,q=pos(s-.5),pos(s+.5); u=(q-p)/np.linalg.norm(q-p); m=np.array([u[1],-u[0]]); c=pos(s)+m*.85; S.put('quaybench',T((*c,PROM+.02),rz=np.arctan2(u[1],u[0])))
    # steps from the bank up to the court beside the tea house, and from the lower court on to the bank
    flight(g,(55.4,-52.4),(55.4,-56.6),(67.4,-52.4),(67.4,-56.6),MID,0.,23,lite); along(g,[(68.,-56.9),(55.4,-56.9)],[MID-.2]*2,[1.,MID+1.],.3,WALL); handrail(g,[(55.4,-52.7,MID+.1),(67.4,-52.7,.05)],lite,.9,1.5)
    for p,q in(((67.9,-52.3),(67.9,-57.)),((67.9,-57.),(72.1,-55.4))): W,L=side(p,q); face(g,W,0,L,MID-.2,.03,0.,WALL)
    for p,q in zip([(67.8,-52.3),(72.,-55.4),(74.6,-55.6)],[(72.,-55.4),(74.6,-55.6),(152.5,-48.8)]): W,L=side(p,q); face(g,W,0,L,MID-.3,.03,0.,'sheetgrey')
    sheetpoly(g,[(67.7,-52.3),(67.7,-57.),(68.6,-60.7),(72.2,-55.4)],.045,'courtpave'); _kerb(S,g,lite,R); _teahouse(S,g,lite,R); return S
PINES=[(-36.9,-94.2,1.0),(-35.,-88.6,1.08),(-31.4,-84.,.95),(-29.2,-78.6,1.12),(-25.,-73.6,1.02),(-21.4,-69.2,1.1),(-17.6,-65.8,.96),(-13.4,-63.4,1.08),(-9.,-61.4,1.12),(-4.4,-59.8,1.),(.4,-58.,1.1),(5.,-56.8,.94),(10.6,-55.4,1.06),(16.,-55.,.98),(21.6,-54.6,.84),(-33.,-91.8,.86),(-26.6,-79.6,.9),(-14.6,-67.,.84)]
LOWPINES=[(7.6,-68.8,.62),(11.6,-65.9,.5),(16.,-68.6,.66),(20.8,-66.2,.56),(31.,-67.6,.62),(36.,-66.,.52),(41.,-68.4,.64),(45.,-65.6,.5)]
def _pines(S,lite):
    """tall red pines in a row on the bank, low spreading ones in the beds by the water"""
    from steelmuseum import _tall; from drive import redpine
    for k in range(3): S.lib[f'bankpine{k}']=('m',_tall(lite,seed=k+11)); m=redpine(lite,seed=k+3); m.mat=[I['bark'] if q==I['pine'] else q for q in m.mat]; S.lib[f'quaypine{k}']=('m',m)
    for i,(x,y,s) in enumerate(PINES): S.put(f'bankpine{i%3}',T((x,y,MID),rz=i*2.1,s=(s*1.08,s*1.08,s)))
    for i,(x,y,s) in enumerate(LOWPINES): S.put(f'quaypine{i%3}',T((x,y,PROM+.33),rz=i*1.7,s=(s,s,s*.9)))
def sheetpoly(g,P,z,mat): deck(g,np.array(P),z-.04,z,mat)
def _stones(g,P,lite,h=.225):
    """courses of squared grey stones laid dry round the island"""
    R=np.random.default_rng(41); P=np.array(P); mats=('seamgrey','oldgranite','darkgranite'); along(g,np.r_[P,P[:1]],WATER-.4,PROM+.26,.44,'darkgranite','darkgranite',over=0.,ch=.01,out=.12)
    if lite: return
    for i in range(len(P)):
        W,L=side(P[i],P[(i+1)%len(P)])
        for j in range(6):
            x=-R.uniform(0,.3); z=WATER-.06+h*j
            while x<L:
                w=R.uniform(.28,.72); a,b=max(x,-.1)+.008,min(x+w,L+.1)-.008; x+=w; y=-.14-R.uniform(.0,.05); m=mats[R.choice(3,p=(.56,.28,.16))]; r=R.random()
                if b-a<.08: continue
                quad(g,W,(a,y,z+.008),(b,y,z+.008),(b,y,z+h-.008),(a,y,z+h-.008),m,r); quad(g,W,(a,y,z+h-.008),(b,y,z+h-.008),(b,.46 if j==5 else -.10,z+h-.008),(a,.46 if j==5 else -.10,z+h-.008),m,r)
def _kerb(S,g,lite,R):
    """pale kerb round the water with a broad low step on the north side, squared stone round the island, bowls of flowers along the south bank"""
    P=np.array(POND); along(g,P,WATER-.5,PROM+.10,.48,'longgranite','oldgranite',over=.03,ch=.10,out=.15); _stones(g,ISLE,lite)
    if 'courtbowl' not in S.lib: bowls(S)
    for k,(x,y) in enumerate(SOUTHBOWLS): S.put('courtbowl',T((x,y,PROM+.05))); lite or S.put(f'pansy{k%2}',T((x,y,PROM+.05),rz=k*1.3))
from shapely.geometry import LineString as _LS
POND=soft([(87.3,-90.9),(92.,-109.),(96.9,-116.),(99.9,-122.7),(101.3,-128.4),(101.4,-134.7),(97.8,-140.6),(88.1,-151.7),(82.2,-155.8),(72.9,-157.6),(57.5,-159.3),(51.6,-159.9),(42.6,-159.3),(22.7,-153.7),(6.2,-147.9),(-4.4,-142.5),(-13.2,-136.2),(-22.3,-126.5),(-27.,-117.5),(-28.1,-109.8),(-27.,-103.4),(-25.8,-99.4),(-21.9,-93.),(-15.,-86.9),(-5.3,-81.5),(1.7,-79.1),(11.5,-77.),(22.7,-75.8),(33.9,-75.8),(51.,-77.3)])
ISLE=[(28.5,-137.2),(29.3,-139.8),(31.1,-142.2),(32.7,-143.6),(38.6,-146.5),(43.0,-154.2),(45.4,-156.4),(50.1,-156.4),(57.8,-155.7),(72.8,-153.3),(77.6,-152.0),(78.8,-150.9),(80.1,-148.0),(79.7,-144.6),(78.9,-141.7),(78.5,-141.4),(73.4,-139.5),(64.0,-139.0),(60.7,-139.5),(59.9,-139.4),(55.7,-137.6),(39.7,-128.4),(37.1,-127.8),(34.4,-128.2),(31.7,-129.6),(29.8,-131.7),(28.7,-134.1)]
SOUTHBOWLS=[tuple(_LS(POND).parallel_offset(1.3,'left').interpolate(s).coords[0]) for s in np.arange(60.,214.,2.84)]; SOUTHBOWLS=[q for q in SOUTHBOWLS if q[1]<-140. and q[0]>0.]
def _teahouse(S,g,lite,R):
    """low glazed room under a broad slab that carries the edge of the court, its terrace on a dark stone quay"""
    K=np.array(ROOF); z1,z0=.06,-1.05; V=np.c_[K,np.full(5,z1)]; o,_=tri(K); up=lambda f:f if np.cross(K[f[1]]-K[f[0]],K[f[2]]-K[f[0]])>0 else f[::-1]; g.add(V,[[int(i) for i in up(f)] for f in o],[[tuple(K[int(i)]) for i in up(f)] for f in o],I['courtpave'],.5); g.add(np.c_[K,np.full(5,z0)],[[int(i) for i in up(f)[::-1]] for f in o],None,I['sheetgrey'],.5)
    for p,q in zip(K[:-1],K[1:]): W,L=side(p,q); face(g,W,0,L,z0,z1,0.,WALL); bump(g,W,0,L,z0-.02,z0+.10,.05,'sheetgrey'); bump(g,W,0,L,z1-.06,z1+.06,.06,'seamgrey')
    in_=lambda p,q,d:(lambda a,b,n:(a+n*d,b+n*d))(np.array(p),np.array(q),np.array([-(q[1]-p[1]),q[0]-p[0]])/np.hypot(q[0]-p[0],q[1]-p[1]))
    A,B,C=np.array((75.,-56.5)),np.array((94.2,-76.2)),np.array((150.,-49.9))
    for p,q in((A,B),(B,C)): W,L=side(p,q); glaze(g,W,0,L,MID,z0,3.6 if p is A else 3.4,2.6,lite,bold=1,p=.09,mat='smokeglass',frame_='tubegrey')
    if not lite:
        for p,q in((K[1],K[2]),(K[2],K[3])):
            a,b=in_(p,q,.9); L=np.linalg.norm(b-a); [lathe(g,[(.13,MID),(.13,z0)],10,I['cleanwhite'],c=(*(a+(b-a)*t),0),cap=False) for t in np.linspace(.04,.96,max(2,int(L/5.4)+1))]
        rail(g,[(*in_(K[1],K[2],.35)[0],z1),(*in_(K[1],K[2],.35)[1],z1),(*in_(K[2],K[3],.35)[1],z1),(*in_(K[3],K[4],.35)[1],z1)],lite,1.05,2.2)
        from steelmuseum import clump
        for i in range(2): clump(S,f'eaveshrub{i}',70,.12,(.55,.42,.40),('boxsprig','sprig',.8),R)
        for p,q,d in((K[1],K[2],1.3),(K[2],K[3],1.3),(K[3],K[4],1.3)):
            a,b=in_(p,q,d); L=np.linalg.norm(b-a); [S.put(f'eaveshrub{R.integers(2)}',T((*(a+(b-a)*t/L+R.normal(size=2)*.1),z1+.28),rz=R.random()*6.28,s=(1,1,R.uniform(.7,1.4)))) for t in np.arange(1.2,L-1,.85)]
        u=np.array([.726,-.688]); v=np.array([.688,.726]); o=np.array((80.5,-60.5)); pos=lambda a,b,z:np.r_[o+u*a+v*b,z]      # pergola of dark timber
        for a in np.arange(0,20.1,3.33):
            for b in(0.,5.): box(g,(0,0,1.4),(.16,.16,2.8),0,I['bark'],rnd=.4,T=T(pos(a,b,z1),rz=np.arctan2(u[1],u[0])))
            box(g,(0,0,2.8),(.12,6.4,.22),0,I['bark'],rnd=.4,T=T(pos(a,2.5,z1),rz=np.arctan2(u[1],u[0])))
        for b in np.arange(-.6,5.7,.42): box(g,(0,0,2.96),(21.4,.07,.12),0,I['bark'],rnd=.6,T=T(pos(10.,b,z1),rz=np.arctan2(u[1],u[0])))
        for _ in range(46): S.put(f'eaveshrub{R.integers(2)}',T(pos(R.uniform(0,20),R.uniform(-.4,5.4),z1+3.05),rz=R.random()*6.28,s=(1.2,1.2,.55)))
def bank(): return _bank(True),_bank(False),[pt('ivybank',24.,-50.8,-1.8),pt('teahouse',79.5,-72.6,-.5)]
def bamboo(S,lite):
    """clump of thin yellow-green canes with feathery leaves, as grown in tubs"""
    from cheongnam import tuft
    for k in range(1 if lite else 2):
        R=np.random.default_rng(60+k); m=M()
        for _ in range(7 if lite else 15):
            x,y=R.uniform(-.7,.7),R.uniform(-.32,.32); h=R.uniform(2.6,4.7); a=R.random()*6.28; l=R.uniform(.15,.55); C=np.array([(x+np.cos(a)*l*u**2,y+np.sin(a)*l*u**2,h*u) for u in(0,.35,.7,1.)]); tube(m,C,np.array([.016,.014,.011,.004]),'culm',4,cap=False)
            for u in np.linspace(.28,1.,5 if lite else 17): c=np.array([np.interp(u,(0,.35,.7,1.),C[:,i]) for i in range(3)]); [tuft(m,c+R.normal(size=3)*[.13,.13,.07],.24 if lite else .135,'sprig' if R.random()<.7 else 'boxsprig',R) for _ in range(2)]
        S.lib[f'tubbamboo{k}']=('m',m)
# ---------------------------------------------------------------- the upper court
def _court(lite):
    """paving of long grey runs, lamps, the low walls of the children's wing and the row of tubs and sunshades below the great wall"""
    S=H.Scene(); g=S.g('b'); R=np.random.default_rng(31); z=.045
    for x0,x1,y0,y1 in((-.4,300.,-40.5,-.0),(8.9,70.,0.,37.9),(-60.,-.4,-40.5,-31.)): g.add(np.array([(x0,y0,z),(x1,y0,z),(x1,y1,z),(x0,y1,z)]),[[0,1,2,3]],[[((x0-c)*.9,y0),((x1-c)*.9,y0),((x1-c)*.9,y1),((x0-c)*.9,y1)] for c in[(x0+x1)/2]],I['courtpave'],.5)
    if not lite:
        for _ in range(2600):
            x=R.uniform(0,262); y=-.62*R.integers(1,64); w=.833*R.integers(1,7); m='oldgranite' if R.random()<.84 else 'darkgranite'; c=np.round(x); g.add(np.array([(x,y-.60,z+.008),(x+w,y-.60,z+.008),(x+w,y,z+.008),(x,y,z+.008)]),[[0,1,2,3]],[[(.02,.01),(w*.9,.01),(w*.9,.60),(.02,.60)]],I[m],R.uniform(.2,.8))
        for _ in range(560):
            x=R.uniform(9.2,60); y=.62*R.integers(0,60); w=.833*R.integers(1,7); m='oldgranite' if R.random()<.84 else 'darkgranite'
            if np.hypot(x+w-77.4,y-33.3)<31.5 or y>37. or x<24. and y>35.: continue
            g.add(np.array([(x,y,z+.008),(x+w,y,z+.008),(x+w,y+.60,z+.008),(x,y+.60,z+.008)]),[[0,1,2,3]],[[(.02,.01),(w*.9,.01),(w*.9,.60),(.02,.60)]],I[m],R.uniform(.2,.8))
    lamp(S,'courtlamp',15.6,1.06,.55); horns(S)
    for k,(x,y,zz) in enumerate(COURTLAMPS):
        S.put('courtlamp',T((x,y,zz)))
        if k in(0,1,2) and not lite: [S.put('courthorn',T((x+.53,y,h))@frame((0,0,0),(0,1,0),(0,0,1),(1,0,0))) for h in(8.6,9.25,9.9,10.5)]
    along(g,[(152.,-49.),(158.,-44.),(296.,-41.),(300.,-36.)],-6.,0.,.4,WALL)
    # terrace in front of the glass wing
    H_=1.3; along(g,[(-.3,-.1),(-.3,-14.8),(-.6,-20.)],-.2,H_,.45,WALL); along(g,[(-.6,-25.),(-.7,-27.8),(-95.4,-30.7),(-95.4,2.)],[-.2,-.2,-2.9,-2.9],H_,.45,WALL); flight(g,(-.6,-20.),(-.6,-25.),(-4.2,-20.),(-4.2,-25.),0.,H_-.02,8,lite)
    for y,f in((-20.,1),(-25.,-1)): W,L=side((-4.2,y),(-.6,y)) if f<0 else side((-.6,y),(-4.2,y)); face(g,W,0,L,-.2,H_,0.,WALL)
    handrail(g,[(-.8,-22.5,.1),(-4.2,-22.5,H_)],lite)
    along(g,[(-34.,-18.4),(-4.6,-15.6),(-4.6,-.1)],H_-.1,H_+.55,.4,WALL); along(g,[(-90.,-19.),(-47.,-18.4),(-47.,-26.6),(-34.,-26.),(-34.,-18.4)],H_-.1,H_+.55,.4,WALL)
    # glass shelter over the way down to the children's museum
    for x in np.linspace(-45.6,-35.4,5): lite or [box(g,(x,y,H_+1.6),(.10,.10,3.2),0,I[STEEL],rnd=.5) for y in(-24.6,-20.2)]
    sheet(g,-46.2,-34.8,-25.2,-19.6,H_+3.25,'glass'); F=frame((0,-25.2,0),(1,0,0),(0,1,0),(0,0,1)); bump(g,F,-46.2,-34.8,H_+3.1,H_+3.3,.05,STEEL); lite or [box(g,(x,-22.4,H_+3.3),(.06,5.6,.10),0,I[STEEL],rnd=.5) for x in np.linspace(-46.2,-34.8,9)]
    # row below the great wall: a long low bed, tubs of bamboo, sunshades with tables, blocks to sit on
    along(g,[(122.,-13.6),(222.,-13.6),(222.,-3.4),(122.,-3.4),(122.,-13.6)],-.1,.46,.42,WALL,ch=.08); sheet(g,122.3,221.7,-13.3,-3.7,.40,'duff')
    for x in TUBS: box(g,(x,-5.4,.42),(1.9,1.1,.84),0,I['bark'],rnd=.45); box(g,(x,-5.4,.85),(1.7,.9,.06),0,I['duff'],rnd=.5)
    bamboo(S,lite); k_=1 if lite else 2; [S.put(f'tubbamboo{i%k_}',T((x,-5.4,.84),rz=(i%2)*np.pi)) for i,x in enumerate(TUBS)]; RB=np.random.default_rng(77); [S.put(f'tubbamboo{i%k_}',T((x+RB.normal()*.5,y,.38),rz=RB.random()*6.28,s=(1.1,1.1,RB.uniform(.8,1.15)))) for i,(x,y) in enumerate((x,y) for x in np.arange(124.,221.,5.2) for y in(-6.2,-10.6))]
    shade(S,lite); [S.put('sunshade',T((x,y,0),rz=a)) for x,y,a in SHADES]
    for x in(72.,76.,98.,104.,110.,230.,236.,242.): box(g,(x,-3.2,.24),(2.2,.6,.42),0,I['granite'],rnd=.5)
    return S
TUBS=[74.5,81.,95.,101.5,108.5,115.]; SHADES=[(70.5,-9.6,.2),(77.,-9.9,.5),(84.5,-9.4,.1),(91.5,-9.8,.4),(98.,-9.5,.0),(105.,-9.9,.6),(112.,-9.5,.3)]
def shade(S,lite):
    """green sunshade over a round table with three stools"""
    m=M(); k=8; a=np.arange(k)/k*2*np.pi; r,z=1.45,2.35; V=np.r_[[(0,0,2.95)],np.c_[r*np.cos(a),r*np.sin(a),np.full(k,z)]]; m.add(V,[[0,1+i,1+(i+1)%k] for i in range(k)]+[[0,1+(i+1)%k,1+i] for i in range(k)],None,I['greendk'],.5); tube(m,[(0,0,0),(0,0,3.05)],.03,'postdark',6)
    if not lite:
        for i in range(k): p,q=V[1+i],V[1+(i+1)%k]; m.add(np.array([p,q,q-[0,0,.16],p-[0,0,.16]]),[[0,1,2,3],[3,2,1,0]],None,I['greendk'],.4)
        lathe(m,[(.45,.72),(.46,.75),(.01,.75)],14,I['cleanwhite'],cap=False); lathe(m,[(.01,.72),(.45,.72)],14,I['cleanwhite'],cap=False); [lathe(m,[(.17,0),(.17,.43),(.01,.44)],10,I['bark'],c=(.85*np.cos(t),.85*np.sin(t),0),cap=False) for t in(.4,2.5,4.6)]; lathe(m,[(.30,0),(.28,.10),(.01,.11)],12,I['postdark'],cap=False)
    S.lib['sunshade']=('m',m)
def court(): return _court(True),_court(False),[pt('courtlamps',66.,-28.6,11.6)]
# ---------------------------------------------------------------- the pavilion over the water
TAN=np.tan(np.pi/8); octa=lambda f:[(x*f/2,y*f/2) for x,y in((-TAN,-1),(TAN,-1),(1,-TAN),(1,TAN),(TAN,1),(-TAN,1),(-1,TAN),(-1,-TAN))]
APEX,EAVE=7.3,6.05
def _tiles(t,w):
    """height of the tiled roof: t from the top to the eave, w across one face from hip to hip"""
    return APEX-np.interp(t,[0,.055,.234,.474,.713,.88,1.],[0,.02,.60,1.33,1.93,2.30,2.50])-.42*t**2.5*(1-np.minimum(w*w,1.))
def _eave(u): w=np.clip(u/(EAVE*TAN),-1,1); return EAVE-.06+.16*w*w
def _bracket(m,lite):
    """bracket set on a post: four tiers of arms that reach outwards, each with a curled tongue, and bearing blocks between them"""
    X=frame((0,0,0),(1,0,0),(0,1,0),(0,0,1)); box(m,(0,0,.06),(.34,.34,.12),0,I['jadepaint'],rnd=.3); box(m,(0,0,.17),(.44,.44,.12),0,I['tealpaint'],rnd=.5)
    for k in range(4):
        z=.23+.30*k; r=.24+.27*k; P=[(-.34,.20),(-.34,0),(r-.06,0),(r+.06,.03),(r+.20,.12),(r+.33,.27),(r+.20,.235),(r+.05,.20)]   # along the reach, which is -Y
        Y=frame((0,0,z),(0,-1.,0),(1.,0,0),(0,0,1)); extrude(m,P,.12,I['tealpaint'],I['jadepaint'],T=Y,rnd=.5)
        if lite and k%2==0: continue
        for j in range(k+1):
            l=.92+.20*(k-j)+.12*j; h=.17; A=[(-l/2,h),(-l/2,.085),(-l/2+.05,.03),(-l/2+.15,0),(l/2-.15,0),(l/2-.05,.03),(l/2,.085),(l/2,h)]; W=frame((0,-.27*j,z),(1,0,0),(0,1,0),(0,0,1)); extrude(m,A,.10,I['tealpaint'],I['jadepaint'],T=W,rnd=.5)
            if lite: continue
            box(m,(0,-.27*j-.052,z+.10),(l-.24,.006,.045),0,I['tilev'],rnd=.7)
            for x in(-l/2+.09,0,l/2-.09): box(m,(x,-.27*j,z+.235),(.17,.17,.11),0,I['jadepaint'],rnd=.6)
def _celadon(lite,leg=2.75):
    S=H.Scene(); g=S.g('deck'); O,C_=octa(7.8),octa(5.8); edge=lambda R_,i:side(np.array(R_[i]),np.array(R_[(i+1)%8])); wine='winepaint'
    # legs of white stone with beams on them, the floor and the broad rim
    deck(g,octa(7.8),-.10,0.,'plank')
    for i in range(8):
        c=np.array(C_[i]); a=np.arctan2(c[1],c[0]); F=T((*c,0),rz=a)
        for r0,r1,z0,z1 in((.43,.43,-.52-leg-.4,-.52-leg+.72),(.34,.31,-.52-leg+.72,-.50)): V=np.array([(x*r,y*r,z) for r,z in((r0,z0),(r1,z1)) for x,y in((-1,-1),(1,-1),(1,1),(-1,1))]); g.add(V@F[:3,:3].T+F[:3,3],[[0,1,5,4],[1,2,6,5],[2,3,7,6],[3,0,4,7],[4,5,6,7]],None,I['palegranite'],.6)
        W,L=edge(C_,i); box(g,(L/2,0,-.40),(L,.30,.34),0,I[wine],rnd=.35,T=W); b=np.array(octa(7.5)[i]); d=b-c; l=np.linalg.norm(d); box(g,(0,0,-.40),(l,.24,.30),0,I[wine],rnd=.35,T=T((*((b+c)/2),0),rz=np.arctan2(d[1],d[0])))
        if not lite: extrude(g,[(0,0),(.55,0),(.50,-.10),(.34,-.16),(.28,-.30),(.12,-.36),(.06,-.52),(0,-.56)],.10,I[wine],T=frame((*(c+c/np.linalg.norm(c)*.31),-.55),(*(c/np.linalg.norm(c)),0),(-c[1]/np.linalg.norm(c),c[0]/np.linalg.norm(c),0),(0,0,1)),rnd=.4)
    for i in range(8):
        W,L=edge(O,i); quad(g,W,(0,0,-.52),(0,1.2,-.52),(L,1.2,-.52),(L,0,-.52),wine); bump(g,W,0,L,-.52,.02,.03,wine)
        if not lite: [box(g,(x,-.045,-.25),(.24,.02,.42),0,I['seamgrey'],rnd=.5,T=W) for x in(.12,L-.12)]
        if i==GAP: continue
        # railing: a strip of pale painted panels, fretwork, and a round rail held on lotus heads
        n=3; X=np.linspace(.06,L-.06,n+1); bump(g,W,0,L,.02,.07,.0,wine,.10); bump(g,W,0,L,.29,.345,.0,wine,.09); bump(g,W,0,L,.575,.63,.0,wine,.09); tube(g,[(W@np.array([x,.05,1.02,1]))[:3] for x in(0,L)],.042,wine,8 if not lite else 5)
        quad(g,W,(0,.05,.07),(L,.05,.07),(L,.05,.29),(0,.05,.29),wine)
        for x in X: box(g,(x,.05,.34),(.09,.09,.66),0,I[wine],rnd=.4,T=W); box(g,(x,.05,.80),(.045,.045,.36),0,I['jadepaint'],rnd=.5,T=W)
        for a,b in zip(X[:-1],X[1:]):
            m_=(a+b)/2; w=(b-a-.09)/2
            for s in(-1,1): c=m_+s*w/2; quad(g,W,(c-w*.43,.038,.105),(c+w*.43,.038,.105),(c+w*.43,.038,.255),(c-w*.43,.038,.255),'mintpaint',.5)
            if lite: quad(g,W,(a,.05,.44),(b,.05,.44),(b,.05,.49),(a,.05,.49),wine); continue
            for s in(-1,1): c=m_+s*w/2; box(g,(c,.034,.18),(w*.5,.006,.05),0,I['tealpaint'],rnd=.6,T=W)
            for v in(.405,.515): box(g,(m_,.05,v),(b-a-.2,.03,.028),0,I[wine],rnd=.3,T=W)
            U=np.linspace(a+.10,b-.10,7); [box(g,(u,.05,[.375,.545,.46][j%3]),(.028,.03,[.07,.07,.13][j%3]),0,I[wine],rnd=.3,T=W) for j,u in enumerate(U)]; [box(g,((u+v)/2,.05,.46),(v-u,.03,.028),0,I[wine],rnd=.3,T=W) for u,v in zip(U[2::3],U[3::3])]
        if not lite:
            for x in X[:-1]: c=(W@np.array([x,.05,0,1]))[:3]; lathe(g,[(.03,.84),(.085,.90),(.10,.955),(.05,.985)],10,I['tealpaint'],c=c,cap=False)
    # stair down to the island on the far side
    W,L=edge(O,GAP); n=10; rise=1.83/n
    for i in range(n): box(g,(L/2,-.16-.28*i,-rise*(i+1)),(L-1.1,.32,.05),0,I['plank'],rnd=.5,T=W)
    for s in(.45,L-.45):
        a,b=(W@np.array([s,0,-.1,1]))[:3],(W@np.array([s,-.28*n,-rise*n-.1,1]))[:3]; h=np.array([0,0,1.]); g.add(np.array([a-h*.25,b-h*.25,b+h*.12,a+h*.12]),[[0,1,2,3],[3,2,1,0]],None,I[wine],.5); tube(g,[a+h*.98,b+h*.98],.045,wine,6); lite or [tube(g,[a+(b-a)*t,a+(b-a)*t+h*.98],.035,wine,5,cap=False) for t in(0,.33,.66,1.)]
    # posts with a painted band, the beams between them and the brackets
    f=S.g('frame'); z=3.0
    for i in range(8):
        c=(*C_[i],0); k=8 if lite else 16; turn(f,[(.255,0),(.245,z-.42)],k,wine,c,.35)
        for z0,z1,mat in((z-.42,z-.38,'tilev'),(z-.38,z-.27,'rosepaint'),(z-.27,z-.24,'edgewhite'),(z-.24,z-.10,'mintpaint'),(z-.10,z,'jadepaint')): turn(f,[(.248,z0),(.248,z1)],k,mat,c)
        lathe(f,[(.34,0),(.34,.05),(.27,.10)],14,I['palegranite'],c=c,cap=False)
        W,L=edge(C_,i); box(f,(L/2,0,z-.19),(L,.20,.34),0,I['tealpaint'],rnd=.45,T=W); box(f,(L/2,0,z+.06),(L+.24,.42,.12),0,I['jadepaint'],rnd=.5,T=W)
        if not lite:
            for s in(-1,1):
                for o,w,mat in((.43,.05,'edgewhite'),(.50,.07,'skypaint'),(.57,.05,'goldpaint'),(.66,.10,'jadepaint')):
                    for y in(-.103,.103): box(f,(L/2+s*(L/2-o),y,z-.19),(w,.006,.30),0,I[mat],rnd=.5,T=W)
            box(f,(L/2,0,z-.19),(L-1.5,.212,.06),0,I['tilev'],rnd=.6,T=W)
            extrude(f,[(-.62,0),(-.50,.14),(-.34,.20),(-.20,.38),(0,.50),(.20,.38),(.34,.20),(.50,.14),(.62,0)],.08,I['tealpaint'],I['mintpaint'],T=W@frame((L/2,0,z+.12),(1,0,0),(0,1,0),(0,0,1)),rnd=.6)
    b=M(); _bracket(b,lite); S.lib['celadonarms']=('m',b); S.put('celadonarms',[T((*C_[i],z+.12),rz=np.arctan2(C_[i][1],C_[i][0])+np.pi/2) for i in range(8)]); top=z+.12+1.43
    for i in range(8):
        W,L=edge(octa(5.8),i); box(f,(L/2,0,z+.12+.72),(L,.07,1.30),0,I['tealdeck'],rnd=.25,T=W)   # boards behind the brackets
        for d in(.27,.54,.81): W2,L2=edge(octa(5.8+2*d),i); tube(f,[(W2@np.array([x,0,z+.12+.30*(d/.27)+.62 if d<.8 else top+.05,1]))[:3] for x in(0,L2)],.07 if d<.8 else .12,'tealpaint',5 if lite else 8)
    # eaves: a board ceiling, round rafters and square ones over them
    r=S.g('eaves'); soff=lambda s,w:_tiles(1.,w)-.24+(EAVE-s)*.24-.20*(1-np.minimum(w*w,1.))*0
    for i in range(8):
        p,q=np.array(octa(2.)[i]),np.array(octa(2.)[(i+1)%8]); m_=(p+q)/2; n_=m_/np.linalg.norm(m_); t_=(q-p)/np.linalg.norm(q-p); at=lambda s,u,zz:np.r_[n_*s+t_*u,zz]
        U=np.linspace(-1,1,5 if lite else 11); SS=(3.3,4.6,5.95); grid(r,np.array([[at(s,w*s*TAN,soff(s,w)+.10) for s in SS] for w in U]),I['tealdeck'],smooth=False,rnd=.3,flip=False)
        fr=lambda o,z0,z1,mat:[r.add(np.array([at(_eave(a*EAVE*TAN)+o,a*(EAVE+o)*TAN,_tiles(1.,a)+z0),at(_eave(b_*EAVE*TAN)+o,b_*(EAVE+o)*TAN,_tiles(1.,b_)+z0),at(_eave(b_*EAVE*TAN)+o,b_*(EAVE+o)*TAN,_tiles(1.,b_)+z1),at(_eave(a*EAVE*TAN)+o,a*(EAVE+o)*TAN,_tiles(1.,a)+z1)]),[[0,1,2,3]],None,I[mat],.4) for a,b_ in zip(U[:-1],U[1:])]
        fr(-.08,-.20,-.02,'jadepaint')
        if not lite:
            for u in np.linspace(-2.3,2.3,16):
                s0=max(3.45,abs(u)/TAN+.05); w=u/(EAVE*TAN)
                if s0<5.3: a,b_=at(s0,u,soff(s0,w)),at(5.42,u,soff(5.42,w)-.02); tube(r,[a,b_],.062,'tealpaint',6); r.add(np.array([b_+np.r_[n_*.004,0]+np.r_[t_,0]*.05*np.cos(v)+np.array([0,0,.05*np.sin(v)]) for v in np.arange(6)*np.pi/3]),[[0,1,2,3,4,5]],None,I['mintpaint'],.5)
                s1=max(5.0,abs(u)/TAN+.05)
                if s1<5.8: a,b_=at(s1,u,soff(s1,w)+.06),at(5.93,u,soff(5.93,w)+.05); d=b_-a; l=np.linalg.norm(d); box(r,(l/2,0,0),(l,.085,.085),0,I['jadepaint'],rnd=.6,T=frame(a,d/l,np.r_[t_,0],np.cross(d/l,np.r_[t_,0])))
        h_=np.array(octa(2.)[i]); h_/=np.linalg.norm(h_); R_=lambda s:s/np.cos(np.pi/8)     # hip rafter under the corner
        tube(r,[np.r_[h_*R_(3.2),soff(3.2,1.)-.05],np.r_[h_*R_(5.9),soff(5.9,1.)-.02]],.12,'tealpaint',6)
        # tiles: pans under rows of covers, closed with round ends at the eave
        k=S.g('tiles'); ts=np.linspace(.07,1.,5 if lite else 12); wv=np.linspace(-1,1,5 if lite else 9); P=np.array([[at(t*(_eave(w*EAVE*TAN)),w*t*EAVE*TAN,_tiles(t,w)) for t in ts] for w in wv]); grid(k,P,I['tilecv'],uv=np.stack([np.array([[w*t*EAVE*TAN for t in ts] for w in wv]),np.array([[t*6.6 for t in ts] for w in wv])],-1),smooth=True,rnd=.5,flip=True)
        step=.50 if lite else .288; rows=int(EAVE*TAN/step)
        for u in np.arange(-rows,rows+1)*step:
            s0=max(.42,abs(u)/TAN+.03); e=_eave(u); 
            if s0>e-.3: continue
            ss=np.linspace(s0,e+.03,3 if lite else 9); a_=np.linspace(0,np.pi,3 if lite else 6); rr=.13 if lite else .082; G_=np.array([[at(s,u+rr*np.cos(v),_tiles(min(s/EAVE,1.),u/max(s*TAN,1e-6))+rr*np.sin(v)*1.05-.01) for s in ss] for v in a_]); grid(k,G_,I['tilev'],uv=np.stack([np.array([[v*rr for s in ss] for v in a_]),np.array([[s for s in ss] for v in a_])],-1),smooth=True,rnd=.35+.3*((int(round(u/step))*7+i*3)%5)/4,flip=False)
            if not lite: zc=_tiles(min(e/EAVE,1.),u/(EAVE*TAN)); k.add(np.array([at(e+.035,u+.086*np.cos(v),zc-.005+.086*np.sin(v)) for v in np.arange(10)*np.pi/5]),[list(range(10))],None,I['tilev'],.75)
        if not lite:
            for u in np.arange(-rows-.5,rows+1)*step:
                if abs(u)<2.45: e=_eave(u); zc=_tiles(1.,u/(EAVE*TAN)); k.add(np.array([at(e+.02,u-.06,zc+.01),at(e+.02,u+.06,zc+.01),at(e+.03,u+.04,zc-.09),at(e+.03,u-.04,zc-.09)]),[[3,2,1,0]],None,I['tilev'],.3)
        # hip ridge: two courses and a round cover, a stub with an upright end tile, then the covers alone to the tip
        tt=np.linspace(.07,.90,4 if lite else 12); path=np.array([np.r_[h_*R_(EAVE*t),_tiles(t,1.)+.02] for t in tt]); sweep(k,[(-.16,0),(.16,0),(.16,.10),(.12,.12),(.12,.17),(.06,.245),(-.06,.245),(-.12,.17),(-.12,.12),(-.16,.10)],path,I['tilev'],rnd=.55)
        t2=np.linspace(.90,1.03,2 if lite else 5); sweep(k,[(-.13,0),(.13,0),(.13,.06),(.05,.13),(-.05,.13),(-.13,.06)],np.array([np.r_[h_*R_(EAVE*t),_tiles(min(t,1.),1.)+.02+max(0,t-.95)*1.4] for t in t2]),I['tilev'],rnd=.5)
        E=frame((*(h_*R_(EAVE*.905)),_tiles(.905,1.)),(-h_[1],h_[0],0),(-h_[0],-h_[1],0),(0,0,1)); extrude(k,[(-.19,.0),(.19,.0),(.21,.22),(.13,.42),(0,.50),(-.13,.42),(-.21,.22)],.07,I['tilev'],T=E,rnd=.7)
    # collar of pierced tiles and the gilt lotus bud
    k=S.g('tiles'); q_=12 if lite else 28; turn(k,[(.66,APEX-.16),(.66,APEX-.06),(.60,APEX-.04),(.60,APEX+.34),(.66,APEX+.36),(.66,APEX+.44),(.30,APEX+.46)],q_,'tilev')
    if not lite: [box(k,(.60,0,APEX+h),(.05,.10,.10),0,I['dark'],rnd=.5,T=T(rz=a+o)) for h,o in((.04,0),(.17,.131),(.29,0)) for a in np.arange(24)*np.pi/12]; [box(k,(.615,0,APEX+h),(.05,.158,.028),0,I['tilev'],rnd=.7,T=T(rz=a)) for h in(-.02,.105,.23) for a in np.arange(24)*np.pi/12]
    turn(S.g('gilt'),[(r_,APEX+.44+h) for r_,h in((.46,0),(.46,.18),(.42,.23),(.30,.27),(.29,.33),(.35,.38),(.35,.45),(.27,.51),(.20,.58),(.24,.64),(.35,.76),(.38,.86),(.33,.89),(.35,.98),(.36,1.10),(.32,1.26),(.23,1.40),(.11,1.51),(.01,1.56))],12 if lite else 30,'goldpaint')
    return S
def celadon(): return _celadon(True),_celadon(False),[pt('celadonroof',0,-4.,5.9),pt('stonelegs',-1.2,-3.3,-1.6)]
GAP=2
def oldbell():
    """open hall over the great bell that once hung at Bosingak"""
    from landmarks import hall; from peacepark import grandbell
    F,N,P=hall(dict(w=7.2,d=7.2,nx=1,ny=1,roof='pal',steps=1,col=3.8,base=.5,over=1.7,front='O',back='O',side='O'))
    for S,lite in((F,True),(N,False)): m=M(); grandbell(m,3.18,lite); S.g('bell').merge(m,T((0,0,1.15)))
    return F,N,P
MAKE=dict(museumbell=oldbell,museumstairs=stairs,museumbank=bank,museumcourt=court,celadonpavilion=celadon)
