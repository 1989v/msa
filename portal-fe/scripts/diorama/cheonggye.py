"""A stream opened again in the middle of a city: the square with its waterfall and spiral shell, granite banks that step down to the water in curves,
the arched bridge with lotus railings, the old beam bridge on carved stone pillars and the greener reach below it.
Every maker takes plan coordinates of the precinct (x east, y north) and is anchored on the middle line of the stream. Makers return (far, near, parts)."""
import numpy as np, hanok as H
from scipy.interpolate import PchipInterpolator
from kit import *
from parts import I
from masonry import pt
from sights import rod,tuft,spray,flowing,mistcloud
from sayuwon import bushtree
from seomun import bx,put_
from square import ridge
from lakepark import reedclump
from twinriver import _block
A_=lambda v:np.asarray(v,float)
E4=np.eye(4)
MID=PchipInterpolator([-280,-167.9,-91.8,-27.9,172.3,259.6,416.6,470],[18.8,12.5,8.3,4.5,-15.2,-24.5,-63.5,-77.])
WALK,WATER,WALL,SLOPE=-3.7,-4.3,-2.05,-.95     # walkway, water, top of the lower wall, top of the grass
FOOT,EDGE=9.3,13.05                            # lower wall and street edge, measured from the middle line
NORTH=PchipInterpolator([-130,-121,-94,-80,-70,-60,-50,-45,-40,-35,-30,-25,-20,-10,0,10,20,28,42,60],[5.3,5.2,4.8,4.5,4.1,3.3,2.8,3.,4.2,5.,4.4,3.5,3.1,3.9,4.2,4.3,4.6,5.,5.,5.])
SOUTH=PchipInterpolator([-130,-121,-94,-80,-70,-65,-60,-55,-50,-40,-30,-25,-20,-10,0,20,28,42,60],[4.4,4.5,4.2,3.9,3.5,3.6,4.6,5.2,4.8,3.8,3.9,4.7,5.6,6.2,6.,6.,6.2,6.2,6.2])
def quad(g,P,mat,rnd=.5): g.add(A_(P),[[0,1,2,3]],None,I[mat],rnd)
def anchor(x): return float(x),float(MID(x))
def made(f,x):
    """far and near model, moved so that the anchor is the origin"""
    o=A_([*anchor(x),0]); out=[]
    for fine in(0,1):
        S=H.Scene(); f(S,S.g('b'),fine)
        for m in S.m.values(): m.v=[v-o for v in m.v]
        for k in S.inst:
            for a in S.inst[k]: a[:,:3,3]-=o
        S.lib={k:v if isinstance(v,tuple) else ('works',v) for k,v in S.lib.items()}; out.append(S)
    return out
PLAN={'greypaver','streampaver','streamband','pinkpath','tarmac','lawn','soil','whitesett'}      # laid by plan coordinates, the rest by the length of the strip
FINE={'streampaver':1.9,'streamband':1.9,'streamwall':1.6}      # stones smaller than the surface draws them
def sheet(g,P,mat,uv=None,to=(0,0,1),rnd=.5,smooth=False):
    """quads between rows of points, one material or one for each row, turned to face a direction"""
    P=A_(P); a,b=P.shape[:2]; uv=P[...,:2] if uv is None else A_(uv); n=np.cross(P[1:,:-1]-P[:-1,:-1],P[:-1,1:]-P[:-1,:-1]); turn=(n*A_(to)).sum()>0; F=[];U=[];M_=[]
    for i in range(a-1):
        for j in range(b-1): q=[(i,j),(i+1,j),(i+1,j+1),(i,j+1)]; q=q if turn else q[::-1]; F.append([x*b+y for x,y in q]); k_=mat if isinstance(mat,str) else mat[i]; U.append([uv[x,y]*FINE.get(k_,1.) for x,y in q]); M_.append(I[k_])
    g.add(P.reshape(-1,3),F,U,M_,rnd,smooth)
def along(xs,t,z): xs=A_(xs); return np.c_[xs,MID(xs)+np.broadcast_to(t,xs.shape),np.broadcast_to(z,xs.shape)]
def strip(g,xs,rows,mats,smooth=False):
    """long profile along the stream: rows of (distance from the middle line, height), a material between each two"""
    L=[along(xs,t,z) for t,z in rows]; s=np.r_[0,np.cumsum(np.hypot(np.diff(L[0][:,0]),np.diff(L[0][:,1])))]
    for a,b,m,(ta,za),(tb,zb) in zip(L[:-1],L[1:],mats,rows[:-1],rows[1:]):
        k=float(np.mean(np.hypot(A_(tb)-ta,A_(zb)-za))); flat=abs(np.mean(A_(zb)-za))<.5*k; to=(0,0,1) if flat else (0,-np.sign(np.mean(ta)) or 1,0); o=np.ones(len(xs))
        sheet(g,np.stack([a,b],1),m,np.stack([a[:,:2],b[:,:2]],1) if flat and m in PLAN else np.stack([np.c_[s,o*.06],np.c_[s,o*(.06+k)]],1) if flat else np.stack([np.c_[s,a[:,2]],np.c_[s,b[:,2]]],1),to,smooth=smooth)
# ------------------------------------------------------------------ pieces that repeat
def railpanel(L,fine):
    """black railing of bars that lean out over the water in a curve; the street is behind (+y)"""
    m=M(); P=A_([(.10,0),(-.02,.30),(.02,.62),(-.14,.98)]) if fine else A_([(.10,0),(-.14,.98)])
    def bar(x,w,d):
        for (ya,za),(yb,zb) in zip(P[:-1],P[1:]): m.add([(x-w,ya-d,za),(x+w,ya-d,za),(x+w,yb-d,zb),(x-w,yb-d,zb),(x-w,ya+d,za),(x+w,ya+d,za),(x+w,yb+d,zb),(x-w,yb+d,zb)],[[0,1,2,3],[5,4,7,6],[4,0,3,7],[1,5,6,2]],None,I['blackmetal'],.4)
    bar(0,.055,.05); [bar(x,.014 if fine else .022,.014) for x in np.linspace(0,L,13 if fine else 7)[1:-1]]
    bx(m,(L/2,-.15,1.02),(L,.10,.075),'blackmetal'); bx(m,(L/2,-.02,.30),(L,.035,.05),'blackmetal')
    return m
def flowers(seed,L,fine):
    """box of petunias that swells over the coping of the lower wall and hangs down it, the stream is at -y"""
    r=np.random.default_rng(seed); m=M(); tone=(('pinkbloom',.36),('bloomr',.05),('bloomw',.20),('bloomv',.10),('bloomp',.16),('sprig',.13)); N=[t[0] for t in tone]; W=A_([t[1] for t in tone]); W/=W.sum(); n=int((150 if fine else 34)*L/2.2); ph=r.uniform(0,6.28,len(N))
    for i in range(n):
        u=r.uniform(-.5,.5); e=(1-abs(2*u)**5); a=r.uniform(-.62,1.)*np.pi*.60; q=r.uniform(.74,1.)*(.43+.09*np.sin(u*9+seed))*e+.05; p=(u*L,-.05-q*np.cos(a-.2),.04+q*1.05*np.sin(a)); w=W*np.exp(1.1*np.sin(u*7+ph)); tuft(m,p,(.105 if fine else .24)*r.uniform(.8,1.25),N[int(r.choice(len(N),p=w/w.sum()))],r)
    return m
def grasses(seed,fine):
    """tussock of long soft grass"""
    r=np.random.default_rng(seed); m=M()
    for i in range(30 if fine else 8):
        a=r.uniform(0,6.28); o=A_([np.cos(a),np.sin(a),0]); b=A_([*r.uniform(-.55,.55,2),0]); h=r.uniform(.14,.33); c=b+o*.07+[0,0,h*.7]; e=c+o*h*.45+[0,0,h*.18]; w=np.cross(o,[0,0,1])*(.016 if fine else .055); m.add([b-w,b+w,c+w*.8,c-w*.8,e],[[0,1,2,3],[3,2,4]],None,I['palmblade' if r.random()<.15 else 'streamgrass'],float(r.uniform(.1,.95)))
    return m
def railings(S,xs,side,fine,t=12.42,z=.12,gaps=()):
    """railing along the street edge on one side (1 north, -1 south) from xs[0] to xs[1]"""
    L=2.0; n=max(1,int(round((xs[1]-xs[0])/L))); k=(xs[1]-xs[0])/n; nm=f'rail{round(k,2)}'
    if nm not in S.lib: S.lib[nm]=('m',railpanel(k,fine))
    X=[]
    for i in range(n):
        a,b=xs[0]+i*k,xs[0]+(i+1)*k
        if any(g0<(a+b)/2<g1 for s,g0,g1 in gaps if s==side): continue
        p,q=along([a,b],side*t,z); d=np.arctan2(q[1]-p[1],q[0]-p[0]); X.append(T(p,rz=d) if side>0 else T(q,rz=d+np.pi))
    X and S.put(nm,X)
def scatter(S,names,rows,seed=1):
    r=np.random.default_rng(seed); D={}
    for x,y,z,s in rows: D.setdefault(names[int(r.integers(len(names)))],[]).append(T((x,y,z),rz=r.uniform(0,6.28),s=s*r.uniform(.85,1.2)))
    for k,v in D.items(): S.put(k,v)
def bank(S,g,fine,x0,x1,side,boxes=True,wallmat='streamwall',lush=1.,cut=(),seed=1,WALL=WALL):
    """from the walkway up to the street on one side: coursed wall with flower boxes, grass slope, upper wall, coping and railing"""
    xs=np.linspace(x0,x1,max(2,int((x1-x0)/6)+1)); q=side; strip(g,xs,[(q*FOOT,WALK-.9),(q*FOOT,WALL-.16)],[wallmat]); strip(g,xs,[(q*(FOOT-.06),WALL-.16),(q*(FOOT-.06),WALL),(q*(FOOT+.36),WALL),(q*(FOOT+.36),WALL-.1)],['rawgranite']*3); strip(g,xs,[(q*(FOOT-.06),WALL-.16),(q*FOOT,WALL-.16)],['oldgranite'])
    strip(g,xs,[(q*(FOOT+.34),WALL-.06),(q*10.6,WALL+.345*(SLOPE-WALL)),(q*12.25,SLOPE)],['lawn','lawn'],True); strip(g,xs,[(q*12.25,SLOPE-.2),(q*12.25,-.05)],['streamwall']); strip(g,xs,[(q*12.17,-.06),(q*12.17,.12),(q*12.72,.12),(q*12.72,.02)],['oldgranite']*3); strip(g,xs,[(q*12.72,.045),(q*EDGE,.045)],['streampaver'])
    railings(S,(x0,x1),side,fine,gaps=cut)
    for v in range(3): S.lib.setdefault(f'tuss{v}',('m',grasses(v+3,fine)))
    r=np.random.default_rng(seed*7+side+3); n=int((x1-x0)*(5.2 if fine else 2.6)*lush); X=r.uniform(x0,x1,n); u=r.uniform(.05,.97,n); t=9.75+2.4*u; z=np.interp(t,[9.64,10.6,12.25],[WALL-.06,WALL+.345*(SLOPE-WALL),SLOPE]); scatter(S,[f'tuss{v}' for v in range(3)],[(a,float(MID(a))+q*b,c-.03,1.) for a,b,c in zip(X,t,z)],seed)
    if boxes:
        for v in range(3): S.lib.setdefault(f'petunia{v}',('m',flowers(v*5+2,2.5,fine)))
        for i,x in enumerate(np.arange(x0+1.6,x1-1.2,2.72)):
            if any(s==side and a<x<b for s,a,b in cut): continue
            p=along([x-.5,x+.5],q*(FOOT+.02),WALL); d=np.arctan2(p[1,1]-p[0,1],1.); S.put(f'petunia{(i*2+(side>0))%3}',[T(p.mean(0),rz=d+(0 if side>0 else np.pi),s=(1,1.05,r.uniform(.92,1.12)))])
def steps(g,fine,xs,side,line,fan,mat='rawgranite'):
    """three curved steps from the walkway into the water; they fan out where `fan` is above nought"""
    q=side; w=.42+A_(fan); t=line; h=(WALK-WATER)/3
    for k in range(3):
        z=WALK-k*h; a=t-w*k; strip(g,xs,[(q*(a+(.5 if k==0 else w)),z),(q*a,z),(q*a,z-h-(.35 if k==2 else .01))],[mat,'slatestone'])
def paving(g,xs,side,line,band=6.1,phase=2.,mat='streampaver'):
    """walkway of small pavers crossed by dark bands"""
    lo,hi=xs[0],xs[-1]; B=[b for b in np.arange(lo+phase,hi-.6,band)]; X=np.unique(np.r_[xs,B,A_(B)+.5]); a=line(X)+.5; L=[along(X,side*(a+(FOOT-a)*v),WALK) for v in(0,.5,1)]; P=np.stack(L,1); sheet(g,P,['streamband' if any(b-1e-6<=x<b+.5-1e-6 for b in B) else mat for x in X[:-1]])
def lowstone(g,c,s,turn,z,h,mat='palegranite',r=.5): bx(g,(0,0,z+h/2),(s[0],s[1],h),mat,T((c[0],c[1],0),rz=turn))
def woodstair(g,fine,x0,x1,t,w=2.0,top=0.05,n=19):
    """timber stair on steel strings from a landing on the street edge (x0) down to the walkway (x1)"""
    y=float(MID((x0+x1)/2))+t; s=np.sign(x1-x0); run=(x1-x0-s*2.6)/n; rise=(top-WALK)/n
    bx(g,(x0+s*1.3,y,top-.08),(2.6,w+.3,.16),'deckwood'); [bx(g,(x0+s*a,y+b*(w/2+.1),(top+WALK)/2-.1),(.12,.12,top-WALK-.1),'steel') for a in(.15,2.45) for b in(-1,1)]
    a0=x0+s*2.6
    for i in range(n if fine else 7):
        k=1 if fine else n/7; x=a0+run*(i+.5)*k; bx(g,(x,y,top-rise*(i+1)*k-.03),(abs(run)*k*1.08,w,.055),'deckwood')
    for b in(-1,1):
        rod(g,(a0,y+b*w/2,top-.18),(x1,y+b*w/2,WALK-.02),.10,'steel',4); R_=[(x0,top),(a0,top),(x1,WALK)]
        for h in((.45,.72,1.0) if fine else (.55,1.0)): [rod(g,(p[0],y+b*(w/2+.06),p[1]+h),(q[0],y+b*(w/2+.06),q[1]+h),.028 if h==1. else .016,'polishsteel',5 if fine else 3) for p,q in zip(R_[:-1],R_[1:])]
        for u in np.linspace(0,1,7): x=x0+(x1-x0)*u; z=np.interp(abs(x-x0),[0,2.6,abs(x1-x0)],[top,top,WALK]); rod(g,(x,y+b*(w/2+.06),z),(x,y+b*(w/2+.06),z+1.),.024,'polishsteel',5 if fine else 3)
# ------------------------------------------------------------------ the formal reach between the two bridges
def formal(x0=-94.5,x1=40.,stones=-27.,stair=(-41.,-32.)):
    """granite walkways on both banks, steps in S-curves, stepping stones and a riffle"""
    xa=(x0+x1)/2
    def make(S,g,fine):
        xs=np.linspace(x0,x1,int((x1-x0)/(1.1 if fine else 2.4))+1); bell=lambda a,w:np.exp(-((xs-a)/w)**2)
        steps(g,fine,xs,1,NORTH(xs),.85*bell(16,9)+.30*bell(-44,6)); steps(g,fine,xs,-1,SOUTH(xs),.75*bell(-61,8)+.15*bell(-20,9))
        paving(g,xs,1,NORTH); paving(g,xs,-1,SOUTH,phase=3.4)
        bank(S,g,fine,x0,x1,1,seed=2,cut=((1,-79.5,-73.5),)); bank(S,g,fine,x0,x1,-1,seed=3,cut=((-1,stair[0]-.2,stair[0]+3.),))
        woodstair(g,fine,*stair,-8.15); y=float(MID(stair[0]+1.3)); bx(g,(stair[0]+1.3,y-10.9,-.03),(2.6,3.6,.16),'deckwood'); [bx(g,(stair[0]+a,y-10.2,-1.6),(.12,.12,3.),'steel') for a in(.2,2.4)]; [rod(g,(stair[0]+a,y-12.3,.05+h),(stair[0]+a,y-9.2,.05+h),.022,'polishsteel',4) for a in(0,2.6) for h in(.5,1.)]
        # plain block that breaks the north wall
        y=float(MID(-76.5)); bx(g,(-76.5,y+FOOT+1.1,-2.15),(5.6,3.0,3.6),'rawgranite'); bx(g,(-76.5,y+FOOT-.43,-2.55),(4.4,.06,2.1),'greypaver')
        r=np.random.default_rng(5); ym=float(MID(stones)); n=9; a,b=ym-float(SOUTH(stones))+1.1,ym+float(NORTH(stones))-1.0
        for i in range(n): u=(i+.5)/n; lowstone(g,(stones+.35*np.sin(i*2.1)*.3,a+(b-a)*u),(1.02,(b-a)/n*.74),r.normal(0,.03),WATER-.5,.88,'rawgranite')
        for k in range(46 if fine else 24):
            x=stones+r.uniform(5.5,13.5); u=r.uniform(-.9,.9); y=float(MID(x))+(u>0)*u*float(NORTH(x)-1.4)+(u<0)*u*float(SOUTH(x)-1.5); lowstone(g,(x,y),(r.uniform(.5,1.15),r.uniform(.4,.8)),r.uniform(-.5,.5),WATER-.4,r.uniform(.40,.52),'ashrock')
    F,N=made(make,xa); p=lambda x,t,z:(x-xa,float(MID(x)-MID(xa))+t,z); return F,N,[pt('cg_steps',*p(-14,-5.6,WALK),(0,0,1)),pt('cg_stones',*p(stones,-.6,WATER+.4),(0,0,1)),pt('cg_flowers',*p(-52,FOOT,WALL+.1),(0,-1,0))]
# ------------------------------------------------------------------ bridges
def lotuspost(g,c,h,fine,W=E4,bud=True):
    """square post with a lotus bud on a ring of petals"""
    bx(g,(c[0],c[1],c[2]+h*.33),(.30,.30,h*.66),'longgranite',W); k=10 if fine else 6; lathe(g,[(.13,h*.66),(.19,h*.70),(.20,h*.74),(.13,h*.78),(.17,h*.83),(.20,h*.90),(.16,h*.98),(.05,h*1.06),(0,h*1.08)] if fine else [(.15,h*.66),(.19,h*.74),(.20,h*.90),(0,h*1.08)],k,I['longgranite'],c=tuple(put_(W,c)))
def lotusrail(S,g,fine,a,b,n,h=.98,key='lr',post=True,mat='longgranite',ends=True):
    """stone railing between two points: a round rail on lotus-shaped supports, posts with buds"""
    a,b=A_(a),A_(b); d=b-a; L=float(np.hypot(*d[:2])); k=L/n; rz=np.arctan2(d[1],d[0])
    if key not in S.lib:
        m=M(); w=.17; t=np.linspace(0,1,7 if fine else 3)
        for u in(.5,) if k<1.6 else (.26,.74): x=u*k; [lathe(m,[(.20*q,z*h) for q,z in P],8 if fine else 5,I[mat],sx=1.35,sy=.55,c=(x,0,0),cap=False) for P in([(1.1,.10),(.75,.22),(.42,.34),(.62,.44),(1.2,.56),(1.45,.66),(1.2,.72)] if fine else [(1.1,.10),(.45,.34),(1.45,.68)],)]
        bx(m,(k/2,0,.06),(k,.30,.13),mat); a_=np.linspace(0,2*np.pi,9 if fine else 6)[:-1]; sweep(m,np.c_[np.cos(a_)*.115,np.sin(a_)*.10],[(0,0,h*.80),(k,0,h*.80)],I[mat],cap=False)
        if post: lotuspost(m,(0,0,0),h*1.28,fine)
        S.lib[key]=('m',m)
    for i in range(n):
        p,q=a+d*i/n,a+d*(i+1)/n; c=frame(p,(q-p)/k,(-np.sin(rz),np.cos(rz),0),(0,0,1)); S.put(key,[c])
    if post and ends: lotuspost(g,tuple(b),h*1.28,fine)
def arched(x0=-120.7,x1=-93.,span=19.,rise=2.55,crown=.62,spring=-2.95):
    """one flat granite arch the width of a road, its deck swelling over the stream, lotus railings and beasts at the ends (모전교)"""
    xa=(x0+x1)/2; w=x1-x0; y0=float(MID(xa)); hs=span/2; over=14.6
    deck=lambda t:crown*(1-np.clip(np.abs(t)/over,0,1)**2)
    def make(S,g,fine):
        n=29 if fine else 13; R=(hs*hs+rise*rise)/(2*rise); a0=np.arcsin(hs/R); a=np.linspace(-a0,a0,n+1); arc=np.c_[R*np.sin(a),spring+rise-R+R*np.cos(a)]; out=np.c_[(R+.78)*np.sin(a),spring+rise-R+(R+.78)*np.cos(a)]
        sheet(g,np.stack([np.c_[np.full(n+1,x0+.05),y0+arc[:,0],arc[:,1]],np.c_[np.full(n+1,x1-.05),y0+arc[:,0],arc[:,1]]],1),'rawgranite',np.stack([np.c_[np.zeros(n+1),a*R],np.c_[np.full(n+1,w),a*R]],1),(0,0,-1),smooth=True)
        for x,s in((x0,-1),(x1,1)):
            o=lambda P,d=0.:np.c_[np.full(len(P),x+s*d),y0+P[:,0],P[:,1]]
            for i in range(n):      # ring stones
                P=A_([arc[i],arc[i+1],out[i+1],out[i]]); c=P.mean(0); P=c+(P-c)*(.985 if fine else 1.); q=o(P,.10); quad(g,q if s>0 else q[::-1],'rawgranite',.25+.5*((i*7)%5)/5)
            e=np.linspace(-over,over,41); top=deck(e)-.12; low=np.where(np.abs(e)<hs+.5,np.interp(e,out[:,0],out[:,1]),WALK-.8); low=np.minimum(low,top-.02); sheet(g,np.stack([o(np.c_[e,low],.02),o(np.c_[e,top],.02)],1),'rawgranite',np.stack([np.c_[e,low],np.c_[e,top]],1),(s,0,0))
            sheet(g,np.stack([o(out,.02),o(out,.10)],1),'rawgranite',None,(0,0,1)); sheet(g,np.stack([o(np.c_[e,top],.02),o(np.c_[e,top],.24),o(np.c_[e,top+.26],.24),o(np.c_[e,top+.26],-.6)],1),'longgranite',np.stack([np.c_[e,top*0],np.c_[e,top*0+.2],np.c_[e,top*0+.46],np.c_[e,top*0+1.]],1),(s*.7,0,.7))
            m=13; E=np.linspace(-over+1.2,over-1.2,m+1); key='mj'
            for i in range(m): lotusrail(S,g,fine,(x-s*.12,y0+E[i],deck(E[i])+.14),(x-s*.12,y0+E[i+1],deck(E[i+1])+.14),1,h=1.02,key=key,post=False)
            for b in(-1,1):
                yb=y0+b*(over-.75); z=float(deck(over-.75))+.12; bx(g,(x-s*.12,yb,z+.62),(.52,.62,1.24),'longgranite'); bx(g,(x-s*.12,yb,z+1.30),(.66,.76,.13),'longgranite'); c=A_([x-s*.12,yb,z+1.36])
                lathe(g,[(.24,0),(.27,.16),(.21,.34),(.14,.42)],8,I['longgranite'],sx=1.,sy=1.35,c=tuple(c)); lathe(g,[(.10,0),(.19,.10),(.20,.22),(.12,.33),(0,.36)],8,I['longgranite'],c=tuple(c+[0,-b*.22,.34])); fine and [lathe(g,[(.05,0),(.06,.05),(0,.10)],6,I['longgranite'],c=tuple(c+[d,-b*.18,.62]),cap=False) for d in(-.11,.11)]
            bx(g,(x+s*.13,y0,crown+.02),(.10,2.3,.62),'blackstone'); bx(g,(x+s*.19,y0,crown+.02),(.02,1.3,.07),'goldpaint'); [bx(g,(x+s*.19,y0+d,crown+.02),(.02,.34,.36),'goldpaint') for d in(-.52,0,.52)]
        e=np.linspace(-over,over,15); z=deck(e)+.14; X=[x0+.3,x0+3.6,x1-3.6,x1-.3]; sheet(g,np.stack([np.c_[np.full(15,x),y0+e,z] for x in X[:2]],1),'greypaver'); sheet(g,np.stack([np.c_[np.full(15,x),y0+e,z] for x in X[2:]],1),'greypaver'); sheet(g,np.stack([np.c_[np.full(15,x),y0+e,z-.10] for x in X[1:3]],1),'tarmac')
        for x,s in((X[1],1),(X[2],-1)): sheet(g,np.stack([np.c_[np.full(15,x),y0+e,z],np.c_[np.full(15,x),y0+e,z-.10]],1),'granite',None,(s,0,0))
        for d in(-.12,.12): sheet(g,np.stack([np.c_[np.full(15,xa+d-.06),y0+e,z-.09],np.c_[np.full(15,xa+d+.06),y0+e,z-.09]],1),'yellow')
        # walkways and abutments under the arch
        xs=np.linspace(x0-.5,x1+.5,9); steps(g,fine,xs,1,NORTH(xs),0*xs); steps(g,fine,xs,-1,SOUTH(xs),0*xs); [strip(g,xs,[(q*(f(xs)+.45),WALK),(q*(hs+.1),WALK)],['streampaver']) for q,f in((1,NORTH),(-1,SOUTH))]; [strip(g,xs,[(q*hs,WALK-.5),(q*hs,spring+.3)],['rawgranite']) for q in(1,-1)]
    F,N=made(make,xa); return F,N,[pt('cg_mojeon',x1-xa+.2,0,crown-1.0,(1,0,0)),pt('cg_lotusrail',x1-xa,-6.2,1.2,(1,0,0))]
def flags(g,box_,z,size=.95,seed=4):
    """irregular flat stones with open joints over a rectangle, z: height at y"""
    from scipy.spatial import Voronoi; from shapely.geometry import Polygon,box as rect
    r=np.random.default_rng(seed); a,b,c,d=box_; R=rect(a,c,b,d); X,Y=np.meshgrid(np.arange(a-2,b+2,size*1.25),np.arange(c-2,d+2,size*.85)); p=np.c_[X.ravel(),Y.ravel()]+r.uniform(-.36,.36,(X.size,2))*size; V=Voronoi(p)
    for k in V.point_region:
        q=V.regions[k]
        if not q or -1 in q: continue
        q=Polygon(V.vertices[q]).intersection(R).buffer(-.045,join_style=2)
        if q.is_empty or q.geom_type!='Polygon' or q.area<.06: continue
        q=A_(q.exterior.coords)[:-1]; q=q if area(q)>0 else q[::-1]; n=len(q); h=r.uniform(.035,.06); T_=np.c_[q,[z(y)+h for y in q[:,1]]]; m=('ashrock','pierstone','rawgranite','slatestone')[int(r.choice(4,p=[.34,.30,.22,.14]))]; rn=float(r.random())
        g.add(T_,[list(range(n))],None,I[m],rn); B_=T_-[0,0,.07]; g.add(np.r_[T_,B_],[[i,i+n,(i+1)%n+n,(i+1)%n] for i in range(n)],None,I[m],rn)
def beamed(x0=39.8,x1=54.2):
    """old slab bridge on two rows of stone pillars, and the newer span with carved cloud panels where the water runs (광통교)"""
    xa=(x0+x1)/2; w=x1-x0; y0=float(MID(xa)); N_=y0+FOOT; rows=(N_-4.3,N_-8.0); wall_=(N_-11.35,N_-12.9); S_=y0-FOOT; under=-.95
    def make(S,g,fine):
        r=np.random.default_rng(8)
        for y in rows:
            for i,x in enumerate(np.linspace(x0+.75,x1-.75,7)):
                h=(under-.55)-(WALK-.35); z=WALK-.35
                for f0,f1,k in((0,.24,1.06),(.24,.62,1.),(.62,1.,.94)): a=.80*k; bx(g,(x+r.normal(0,.012),y+r.normal(0,.012),z+h*(f0+f1)/2),(a,a*.96,h*(f1-f0)-.012),'gatestone'); (f0==0) and bx(g,(x,y,z+h*.235),(.90,.87,.16),'slatestone')
            for a,b in zip(np.linspace(x0-.25,x1+.25,4)[:-1],np.linspace(x0-.25,x1+.25,4)[1:]): bx(g,((a+b)/2,y,under-.27),(b-a-.02,.72,.54),'gatestone')
        for a,b in((N_+.6,rows[0]),(rows[0],rows[1]),(rows[1],wall_[0])):       # floor stones laid from beam to beam
            X=np.linspace(x0-.1,x1+.1,8 if fine else 4)
            for p,q in zip(X[:-1],X[1:]): bx(g,((p+q)/2,(a+b)/2,under+.21),(q-p-.02,abs(a-b)-.02,.42),('gatestone','rawgranite')[int(r.random()<.35)])
        bx(g,(xa,(wall_[0]+wall_[1])/2,(WALK-.8+under)/2),(w+.3,wall_[0]-wall_[1],under-WALK+.8),'rawgranite'); bx(g,(xa,(wall_[1]+S_)/2,under+.16),(w,wall_[1]-S_+.6,.62),'rawgranite')
        # abutments: old and new blocks
        for y,s in((N_,-1),(S_,1)):
            z=WALK-.6; i=0
            while z<under+.3:
                h=.52; X=x0-.1
                while X<x1: l=min(r.uniform(.8,1.9),x1+.1-X); bx(g,(X+l/2,y-s*.45,z+h/2),(l-.015,1.,h-.015),('gatestone','rawgranite','pierstone')[int(r.choice(3,p=[.45,.35,.20]))]); X+=l
                z+=h
        bx(g,(xa,(N_+1.2+S_-1.2)/2,-.27),(w-.5,N_-S_+2.4,.50),'greypaver')
        for x,s in((x0,-1),(x1,1)):
            bx(g,(x-s*.16,(N_+1.+wall_[1])/2,-.14),(.75,N_+1.-wall_[1],.40),'longgranite'); n=6; lotusrail(S,g,fine,(x-s*.15,N_+.7,.06),(x-s*.15,wall_[0]-.2,.06),n,h=.95,key='gt')
            L=wall_[0]-.5-S_+.3; k=4 if L>6 else 3; bx(g,(x-s*.15,wall_[0]-.5-L/2,.10),(.62,L,.62),'rawgranite')
            for i in range(k):
                y=wall_[0]-.5-L*(i+.5)/k; bx(g,(x-s*.15,y,.86),(.34,L/k-.16,.92),'rawgranite'); [bx(g,(x-s*.15,wall_[0]-.5-L*j/k,.95),(.46,.30,1.25),'longgranite') for j in(i,i+1)]
                if fine:
                    f=lambda u,v,h,x=x,s=s,y=y:np.stack(np.broadcast_arrays(x+s*(.02+A_(h)),y+A_(u),.86+A_(v)),-1)
                    for cx,cz,rr,q in((-.34,.10,.20,1),(.10,-.08,.24,-1),(.48,.14,.17,1),(-.02,.27,.13,1),(-.62,-.20,.14,-1)): t=np.linspace(0,1,14); a=q*t*1.5*2*np.pi; R=rr*(1-.78*t); ridge(g,f,np.c_[cx+R*np.cos(a),cz+R*np.sin(a)],.055,.035,'longgranite',3)
            bx(g,(x-s*.15,wall_[1]+1.4,1.32),(.50,.34,.34),'longgranite')
        # flagstones in pale mortar below, dry except where the water runs by the south side
        z=lambda y:float(np.interp(y,[wall_[1],N_],[WATER+.17,WATER+.31])); quad(g,[(x0-3.,wall_[1]+.5,z(wall_[1])),(x1+3.,wall_[1]+.5,z(wall_[1])),(x1+3.,N_+.1,z(N_)),(x0-3.,N_+.1,z(N_))],'rawgranite' if fine else 'ashrock',.5)
        if fine: flags(g,(x0-3.,x1+3.,wall_[1]+.5,N_),z)
        for k in range(120 if fine else 40): x=r.uniform(x0-2.8,x1+2.8); y=r.uniform(wall_[1]+.4,N_-.4); lowstone(g,(x,y),(r.uniform(.5,1.2),r.uniform(.4,.9)),r.uniform(0,3),WATER+.05,.17+.15*(y-wall_[1])/(N_-wall_[1])+r.uniform(0,.05),('bluestone','ashrock','oldgranite')[k%3])
        bx(g,(xa,S_+1.5,WALK-.35),(w+6,3.,.7),'greypaver'); strip(g,np.linspace(x0-3,x1+3,4),[(-(FOOT-3.),WALK),(-(FOOT-3.),WATER-.3)],['palegranite'])
    F,N=made(make,xa); return F,N,[pt('cg_pillars',x0-xa-.5,rows[0]-y0,WALK+1.5,(-1,0,0)),pt('cg_gwangtong',x0-xa-.2,rows[1]-y0,.75,(-1,0,0)),pt('cg_clouds',x0-xa-.1,(wall_[1]+S_)/2-y0,.9,(-1,0,0))]
# ------------------------------------------------------------------ the fall and the square above it
def falls(x0=-172.5,lip=-164.3,x1=-120.9,stair=(-157.2,-164.9)):
    """two-stepped fall under four dark blocks, the pool with its tilted slabs, side walls and the stairs up to the square"""
    xa=(lip+x1)/2; yl=float(MID(lip)); a,b=yl-4.6,yl+8.2; top=-.05; NW,SW=12.3,-9.6
    def make(S,g,fine):
        r=np.random.default_rng(4)
        # basin above the fall
        for p,q,z,s in(((x0+lip)/2,(a+b)/2,(top)/2-.2,(lip-x0+.5,b-a+.9,top+.4)),): bx(g,(p,q,z),s,'blackstone')
        quad(g,[(x0+.35,a,top+.03),(lip,a,top+.02),(lip,b,top+.02),(x0+.35,b,top+.02)],'olivewater',.5); [bx(g,(x0+.1,(a+b)/2,.20),(.5,b-a+.9,.62),'blackstone')]+[bx(g,((x0+lip)/2,y,.20),(lip-x0+.3,.45,.62),'blackstone') for y in(a-.2,b+.2)]
        n=4
        for i in range(n): y=a+(b-a)*(i+.5)/n; bx(g,(lip-.25,y,top+.30),(.95,.95,.70),'blackmetal')
        # the two drops
        bx(g,(lip+.1,(a+b)/2,(-.97+WATER)/2-.2),(1.6,b-a+.2,-.97-WATER+.6),'blackstone'); bx(g,(lip-.55,(a+b)/2,-1.8),(1.2,b-a+.2,4.3),'darkgranite')
        f_=S.g('falls')
        def fall(x,z0,z1,out,thin,k,gap):
            v=np.linspace(0,1,6 if fine else 4); u=np.linspace(-1,1,5 if fine else 3); q=np.random.default_rng(k)
            for y in np.arange(a+.3,b-.2,gap):
                h=q.uniform(.34,.62)*(1.5 if thin<.3 else 1.); o=q.uniform(-.05,.07); P=np.stack([np.c_[x+(out+o)*w**.55+.05*(1-u*u),np.clip(y+u*h*(1+.12*w),a+.03,b-.03),0*u+z0+(z1-z0)*w**1.5] for w in v]); P=np.concatenate([P[:1]-[.55,0,-.015],P]); w_=np.r_[0,.02,v[1:]]*96; grid(f_,P,I['falls'],uv=np.stack([np.broadcast_to(u+flowing(h,thin),P.shape[:2]),np.broadcast_to(w_[:,None],P.shape[:2])],2),rnd=float(q.random()))
        for i,(th_,gp) in enumerate(((0.,.62),(.33,.50)) if fine else ((0.,.85),)): fall(lip+.02+.05*i,top+.02,-.95,.30,th_,11+i,gp); fall(lip+.90+.06*i,-.95,WATER+.02,.55,th_,21+i,gp)
        for y in np.arange(a+1.,b,1.9 if fine else 3.2): mistcloud(f_,r,(lip+1.75,float(y),WATER),1.5,.75,2 if fine else 1)
        for k in range(130 if fine else 30): x=lip+1.3+abs(r.normal(0,1.5)); y=r.uniform(a,b); s=r.uniform(.05,.20); quad(g,[(x-s,y-s*.4,WATER+.03),(x+s*.2,y-s*.6,WATER+.035),(x+s,y+s*.3,WATER+.03),(x-s*.3,y+s*.6,WATER+.035)],'foam')
        R_=np.random.default_rng(9); X=[]
        for v in range(2):
            j=M(); 
            for k in range(16 if fine else 5): h=R_.uniform(.25,.85); t=R_.uniform(0,6.28); rod(j,(.05*np.cos(t),.05*np.sin(t),0),(.16*np.cos(t)*h,.16*np.sin(t)*h,h),.022 if fine else .045,'foam',3)
            S.lib[f'jet{v}']=('m',j)
        for i,y in enumerate(np.arange(a+.5,b-.3,.55)): S.put(f'jet{i%2}',[T((lip-1.9,float(y),top),rz=i*1.3,s=1.15)])
        # side walls straight up to the street
        xs=np.linspace(lip-.8,x1+.3,9)
        for t,s in((NW,1),(SW-.0,-1)):
            strip(g,xs,[(t,WALK-.9),(t,-.02)],['streamwall']); strip(g,xs,[(t-s*.05,-.03),(t-s*.05,.16),(t+s*.5,.16),(t+s*.5,.02)],['oldgranite']*3); strip(g,xs,[(t+s*.5,.045),(s*max(abs(t)+1.,EDGE),.045)],['streampaver'])
        posts=np.arange(lip-.6,x1+.2,1.9)
        for t,s in((NW+.2,1),(SW-.2,-1)):
            P=along(posts,t,.16); [rod(g,p,p+[0,0,1.05],.032,'steel',5 if fine else 3) for p in P]; [[rod(g,p+[0,0,h],q+[0,0,h],.036 if h>1 else .014,'steel',5 if h>1 else 3) for p,q in zip(P[:-1],P[1:])] for h in((.25,.45,.65,.85,1.05) if fine else (.45,.75,1.05))]
        # dark plaques, and the niche south of the fall
        y=float(MID(-139)); bx(g,(-139,y+SW+.05,-1.7),(4.0,.10,1.5),'blackstone'); bx(g,(-146,y+NW-.05,-1.75),(2.5,.10,1.1),'blackstone'); [bx(g,(-142.4+.42*(k%8),y+NW-.05,-1.45-.34*(k//8)),(.34,.08,.27),('bronze','blackstone','oldgranite')[k%3]) for k in range(24)]
        bx(g,(lip-.35,yl+(SW+a-yl)/2-.1,-.35),(1.5,a-yl-SW+.1,.95),'darkgranite'); bx(g,(lip-1.1,yl+(SW+a-yl)/2,-2.2),(.4,a-yl-SW,3.2),'dark')
        # stairs to the square on the north side
        n=25; y1,y2=yl+NW-.02,yl+8.9; run=(stair[1]-stair[0])/n; rise=-WALK/n; k=1 if fine else 5
        for i in range(0,n,k): z=WALK+rise*(i+k); x=stair[0]+run*i; quad(g,[(x,y2,z-rise*k),(x,y1,z-rise*k),(x,y1,z),(x,y2,z)],'rawgranite',.3+.1*(i%4)); quad(g,[(x,y2,z),(x,y1,z),(x+run*k,y1,z),(x+run*k,y2,z)],'palegranite',.3+.1*(i%3))
        bx(g,((stair[1]+lip-.8)/2-.6,(y1+y2)/2,-.1),(2.2,y1-y2,.24),'greypaver')
        pr=[(stair[0]+.5,WALK-.6),(stair[1],WALK-.6),(stair[1],.10),(stair[1]-.1,.10),(stair[0],WALK+.25),(stair[0]+.5,WALK+.25)]; 
        for yy,s in((y2-.28,-1),(y2,1)): P=[(x,yy,z) for x,z in pr]; g.add(A_(P),[[0,1,2],[0,2,4],[2,3,4],[0,4,5]] if s<0 else [[2,1,0],[4,2,0],[4,3,2],[5,4,0]],None,I['granitewall'],.5); g.add(A_(P),[[2,1,0],[4,2,0],[4,3,2],[5,4,0]] if s<0 else [[0,1,2],[0,2,4],[2,3,4],[0,4,5]],None,I['granitewall'],.5)
        sheet(g,A_([[(x,y2-.34,z+.03) for x,z in((stair[1]-.1,.10),(stair[0],WALK+.25),(stair[0]+.5,WALK+.25))],[(x,y2+.06,z+.03) for x,z in((stair[1]-.1,.10),(stair[0],WALK+.25),(stair[0]+.5,WALK+.25))]]),'palegranite')
        for h in((.35,.6,1.) if fine else (.5,1.)): rod(g,(stair[1],y2-.14,.12+h),(stair[0],y2-.14,WALK+.27+h),.034 if h==1. else .016,'polishsteel',5 if fine else 3)
        for u in np.linspace(0,1,6): x=stair[0]+(stair[1]-stair[0])*u; z=WALK+.25+(.10-WALK-.25)*u; rod(g,(x,y2-.14,z),(x,y2-.14,z+1.),.026,'polishsteel',5 if fine else 3)
        # north walkway with its curved edge; on the south tilted slabs that fan out into the pool
        X=np.linspace(lip+2.4,x1+.2,48 if fine else 22); e=PchipInterpolator([-165,-157,-153,-147,-141,-136,-132.4,-130.8,-128,-126,-120],[8.3,7.3,7.2,8.3,8.6,7.9,5.9,6.8,6.5,5.8,5.2])(X); strip(g,X,[(e+.55,WALK),(NW,WALK)],['streampaver']); strip(g,X,[(e+.55,WALK),(e,WALK),(e,WATER-.4)],['rawgranite','slatestone'])
        e2=PchipInterpolator([-165,-158,-150,-144,-138,-133,-128,-120],[-6.6,-6.,-5.3,-5.2,-6.2,-6.,-6.,-4.7])(X); strip(g,X,[(e2-.5,WALK),(SW,WALK)],['streampaver']); strip(g,X,[(e2-.5,WALK),(e2,WALK),(e2,WATER-.4)],['rawgranite','slatestone'])
        def slab(c,l,w_,turn,z0,z1,bend=0.):
            k=7; u=np.linspace(0,1,k); ang=np.radians(turn)+bend*(u-.5); cx=np.r_[0,np.cumsum(np.cos(ang[:-1])*l/(k-1))]; cy=np.r_[0,np.cumsum(np.sin(ang[:-1])*l/(k-1))]; z=z0+(z1-z0)*u; n_=np.c_[-np.sin(ang),np.cos(ang)]; C=A_(c)+np.c_[cx,cy]; A,B=C+n_*w_/2,C-n_*w_/2; top_=np.stack([np.c_[A,z],np.c_[B,z]],1); sheet(g,top_,'rawgranite'); 
            for Q,s in((A,1),(B,-1)): sheet(g,np.stack([np.c_[Q,z],np.c_[Q,np.full(k,WATER-.4)]],1),'slatestone',None,(*(n_[k//2]*s),0))
            for j,s in((0,-1),(-1,1)): q=[(*A[j],z[j]),(*B[j],z[j]),(*B[j],WATER-.4),(*A[j],WATER-.4)]; quad(g,q if s>0 else q[::-1],'slatestone')
        L=lambda x,t:(x,float(MID(x))+t)
        for x,t,l,w_,tr,z0,z1,bd in((-134.4,-5.9,9.3,2.1,16,.02,0.,.10),(-134.6,-4.5,8.1,1.7,24,.03,.02,-.06),(-135.6,-6.3,7.0,2.2,131,.02,.02,0.),(-131.9,-4.2,5.9,1.3,136,-.26,-.45,0.),(-142.6,-5.4,3.4,1.5,154,.02,-.1,0.),(-150.2,-5.6,6.6,1.8,35,.02,-.54,.1),(-153.,7.3,8.6,1.6,-17,.02,-.52,.05),(-132.3,6.2,3.3,2.,-68,.02,-.30,0.)): slab(L(x,t),l,w_,tr,WALK+z0,WALK+z1,bd)
        bx(g,(-130.1,float(MID(-130.1))+2.9,WATER+.02),(1.7,1.,.34),'rawgranite'); bx(g,(-122.8,float(MID(-122.8))+1.6,WATER-.05),(4.6,6.2,.36),'rawgranite')
        c=(*L(-127.7,2.2),WATER); disc=[(.72,-.3),(.72,.08),(.67,.11),(.50,.15),(.50,.20),(.34,.23),(.32,.17),(.02,.18)]; an=np.linspace(0,2*np.pi,37 if fine else 17); [grid(g,A_(c)+np.stack([np.stack([r_*np.cos(an),r_*np.sin(an),np.full(len(an),z_)],-1) for r_,z_ in e_],1),I['rawgranite'],smooth=True) for e_ in zip(disc[:-1],disc[1:])]
        for k in range(26 if fine else 10): x=r.uniform(lip+3,-148); t=r.uniform(-3,5); lowstone(g,L(x,t),(r.uniform(.3,.8),r.uniform(.25,.5)),r.uniform(0,3),WATER-.35,r.uniform(.28,.38),'ashrock')
    F,N=made(make,xa); ya=float(MID(xa)); return F,N,[pt('cg_falls',lip-xa+1.6,(a+b)/2-ya,-1.9,(1,0,0)),pt('cg_blocks',lip-xa+.3,a+(b-a)*.625-ya,top+.4,(1,0,0)),pt('cg_fan',-130.5-xa,float(MID(-130.5))-ya-3.6,WALK+.1,(0,0,1))]
def springshell(h=20.,whorls=13,q0=.81):
    """painted steel sculpture: a marsh snail shell that winds up to a point in ribbed bands with open seams between them, its mouth open at the foot"""
    RZ=PchipInterpolator([-4.,0,1.5,3.6,6.6,9.5,12.4,15.4,18.,19.4,20.],[2.3,2.72,3.05,3.07,2.52,2.05,1.58,1.0,.46,.16,.02]); s_=np.r_[0,np.cumsum(q0**np.arange(whorls+1))]; s_=s_/s_[whorls]*h; Z=lambda p:np.interp(p,np.arange(-1,whorls+2),np.r_[-s_[1],s_])
    def make(S,g,fine):
        per=32 if fine else 14; t=np.linspace(0,2*np.pi*(whorls+1),per*(whorls+1)+1); p=t/(2*np.pi)-1.; lo,hi=Z(p),Z(p+1); hi=hi-.115*(hi-lo); gone=lo>h*.985
        ribs=8; E=[]
        for j in range(ribs if fine else 4): k=ribs if fine else 4; E+=[(j/k,0,'bluepaint'),((j+(.62 if fine else .55))/k,.05 if fine else 0,'postred')]
        E.append((1.,0,None))
        def line(v,o,n): z=lo+(hi-lo)*v; k=np.clip(1-z/h,0,1)**.5; R=np.maximum(RZ(np.minimum(z,h))*(.90+.15*np.sin(np.pi*min(v,1.)))+o*k,0); return np.c_[R*np.cos(t),R*np.sin(t),np.minimum(z,h)]
        for (v,o,m),(v2,_,_) in zip(E[:-1],E[1:]):
            A_r,B_r=line(v,o,0),line(v2,o,0)
            for i in range(len(t)-1):
                if gone[i] or max(A_r[i,2],B_r[i,2])<-.4: continue
                g.add(A_([A_r[i],A_r[i+1],B_r[i+1],B_r[i]]),[[0,1,2,3]],None,I[m],.5,True)
            if o and fine:       # the ribs stand proud: their upper and lower edges
                for v_ in(v,v2):
                    C0,C1=line(v_,0,0),line(v_,o,0)
                    for i in range(0,len(t)-1):
                        if gone[i] or C0[i,2]<-.3 or C0[i,2]>h*.8: continue
                        w=[C0[i],C0[i+1],C1[i+1],C1[i]]; g.add(A_(w if v_==v2 else w[::-1]),[[0,1,2,3]],None,I[m],.35,True)
        z=np.linspace(-.3,19.6,14); lathe(g,[(float(RZ(a))*.84,a) for a in z],20 if fine else 10,I['boomyellow'],smooth=True)      # inside of the shell, seen through the seams
        m=40 if fine else 18; d=A_([.95,-.30,.03]); d/=np.linalg.norm(d); c=A_([0,0,2.05])+d*1.7; u=np.cross([0,0,1.],d); u/=np.linalg.norm(u); w=np.cross(d,u); a=np.linspace(0,2*np.pi,m+1); wave=1+.030*np.cos(a*20) if fine else 1+0*a
        ring=lambda R,o,f=1.:(c+d*o+np.cos(a)[:,None]*u*(R*1.0)*(1+(wave-1)*f)[:,None]+np.sin(a)[:,None]*w*(R*1.2)*(1+(wave-1)*f)[:,None])
        G=np.stack([ring(1.35,-1.1,.2),ring(1.66,.3),ring(1.88,1.25),ring(1.93,1.42)])
        for i in range(3):
            for j in range(m): g.add(A_([G[i,j],G[i,j+1],G[i+1,j+1],G[i+1,j]]),[[0,1,2,3],[3,2,1,0]],None,I['shellcream' if i==2 else 'postred' if (j%2 if fine else j%3==0) else 'bluepaint'],.5,True)
        G=np.stack([ring(1.93,1.42),ring(1.70,1.28),ring(1.42,.3,.3),ring(1.0,-.7,0.),ring(.02,-1.0,0.)]); P=G.reshape(-1,3); k=m+1; F=[[i*k+j,i*k+j+1,(i+1)*k+j+1,(i+1)*k+j] for i in range(4) for j in range(m)]; g.add(P,F,None,I['shellcream'],.5,True); g.add(P,[f[::-1] for f in F],None,I['shellcream'],.5,True)
        R=A_([6.9,6.2,4.4,2.6,.0]); ZM=A_([.42,.70,1.12,1.30,1.35]); a=np.linspace(0,2*np.pi,33); east=lambda q,x:np.clip(1-.55*np.clip((x-1.2)/3.,0,1),.3,1)
        sheet(g,np.stack([np.c_[q*1.18*np.cos(a),q*np.sin(a),.42+(z-.42)*east(q,q*1.18*np.cos(a))] for q,z in zip(R,ZM)]),'lawn',None,(0,0,1),smooth=True); ring2=lambda q,z:np.c_[q*1.18*np.cos(a),q*np.sin(a),np.full(33,z)]; sheet(g,np.stack([ring2(7.4,0),ring2(7.4,.46),ring2(6.9,.46),ring2(6.9,-.3)]),'blackstone',None,(0,0,1))
        for v in range(3): S.lib[f'tuss{v}']=('m',grasses(v+3,fine))
        r=np.random.default_rng(2); q=6.7*np.sqrt(r.uniform(.10,1,420 if fine else 150)); y=r.uniform(0,6.28,len(q)); X,Y=q*1.18*np.cos(y),q*np.sin(y); scatter(S,[f'tuss{v}' for v in range(3)],[(a_,b_,float(.42+(np.interp(k_,R[::-1],ZM[::-1])-.42)*east(k_,a_))-.05,1.5) for a_,b_,k_ in zip(X,Y,q) if not(a_>1.5 and abs(b_+.6)<1.9)],3)
    out=[]
    for fine in(0,1): S=H.Scene(); make(S,S.g('b'),fine); out.append(S)
    return (*out,[pt('cg_spring',0,-3.1,7.),pt('cg_mouth',3.0,-1.,2.2,(.95,-.3,0))])
# ------------------------------------------------------------------ the greener reach
def natural(x0=54.2,x1=176.,bridge=118.5,stones=(64.5,),seed=6,detail=1.):
    """reach below the old bridge: straight walls with planted tops, a pink path and a grey one, field stones, reeds and bushes at the water, a small steel bridge"""
    xa=(x0+x1)/2
    def make(S,g,fine):
        fine=fine and detail>0; r=np.random.default_rng(seed); xs=np.linspace(x0,x1,int((x1-x0)/4)+1); bed=lambda s,x:3.5+.55*np.sin(x*.11+s)+.35*np.sin(x*.27+2*s)
        for s,mat in((1,'pinkpath'),(-1,'streampaver')):
            bank(S,g,fine,x0,x1,s,boxes=False,lush=1.1,seed=seed+s,WALL=-1.3); strip(g,xs,[(s*6.1,WALK),(s*FOOT,WALK)],[mat]); strip(g,xs,[(s*6.1,WALK+.02),(s*5.75,WALK+.01),(s*5.5,WALK-.25)],['whitesett','whitesett']); strip(g,xs,[(s*5.55,WALK-.18),(s*4.7,WALK-.42),(s*(bed(s,xs)-.5),WATER-.25)],['lawn','soil'],True)
        for i in range(3): S.lib[f'fs{i}']=('m',(lambda b:(_block(b,np.random.default_rng(31+i),('slatestone','ashrock','slatestone')[i],46 if fine else 20),b)[1])(M())); S.lib[f'rd{i}']=('m',reedclump(i+2,1.35,lite=not fine)); S.lib[f'bs{i}']=('m',bush(i+4,fine)); S.lib[f'tw{i}']=('m',bushtree(not fine,(0,1,0)[i],('sprig','sprig','boxsprig')[i])); S.lib[f'iv{i}']=('m',ivy(i+2,fine)); S.lib.setdefault(f'tuss{i}',('m',grasses(i+3,fine)))
        for s in(1,-1):
            n=int((x1-x0)*1.15*detail+.5*(1-detail)*(x1-x0)); X=r.uniform(x0+.5,x1-.5,n)
            for x in X: k=r.uniform(.35,1.05); t=float(bed(s,x))+r.normal(.35,.35); S.put(f'fs{r.integers(3)}',[T((x,float(MID(x))+s*t,WATER+.05+.10*max(0,t-3.5)),rz=r.uniform(0,6.28),s=(k*1.25,k,k*.72))])
            for k in range(int((x1-x0)*(.75 if detail else .4))): x=r.uniform(x0+4,x1-2); t=float(bed(s,x))+r.uniform(.25,1.9); near=abs(x-bridge)<3.2 or any(abs(x-c)<4 for c in stones); near or S.put(f'rd{r.integers(3)}',[T((x,float(MID(x))+s*t,WATER+.20+.18*(t-3.5)),rz=r.uniform(0,6.28),s=r.uniform(.6,1.05))])
            for k in range(int((x1-x0)*(.62 if detail else .35))): x=r.uniform(x0+12,x1-2); t=float(bed(s,x))+r.uniform(.5,1.7); abs(x-bridge)<4. or S.put(f'bs{r.integers(3)}',[T((x,float(MID(x))+s*t,WATER+.22),rz=r.uniform(0,6.28),s=r.uniform(.45,1.0))])
            for x in np.arange(x0+15+4*(s>0),x1-4,8.5): x=x+r.uniform(-2.5,2.5); t=float(bed(s,x))+r.uniform(.5,1.3); abs(x-bridge)<4.5 or S.put(f'tw{r.integers(3)}',[T((x,float(MID(x))+s*t,WATER+.25),rz=r.uniform(0,6.28),s=r.uniform(.72,1.25))])
            for x in r.uniform(x0+2,x1-2,int((x1-x0)*(.16 if detail else .1))*(3 if s<0 else 1)): w=int(x/9)%3; (w==0 or s>0) and S.put(f'iv{r.integers(3)}',[T((x,float(MID(x))+s*(FOOT-.03),WALK),rz=np.arctan(float(MID(x+.5)-MID(x-.5)))+(0 if s>0 else np.pi),s=(1.15,1,r.uniform(.8,1.1)))])
            n=int((x1-x0)*(2.6 if fine else 1.5)); X=r.uniform(x0+.5,x1-.5,n); scatter(S,['tuss0','tuss1','tuss2'],[(x,float(MID(x))+s*(float(bed(s,x))+.5+q),WATER+.26+.14*q,1.25) for x,q in zip(X,r.uniform(0,1.3,n)) if abs(x-bridge)>2.2 and all(abs(x-c)>3.4 for c in stones)],seed+7)
        for c in stones:
            y=float(MID(c)); [lowstone(g,(c+.1*np.sin(i*1.7),y-4.6+9.2*(i+.5)/10),(.95,.70),r.normal(0,.04),WATER-.4,.80,'rawgranite') for i in range(10)]
            for s in(1,-1): [bx(g,(c,y+s*(4.9+.42*k),WALK-.20*(3-k)+.09),(6.,.44,.2),'palegranite') for k in range(3)]
        for k in range(70 if fine else 24): x=r.uniform(x0+12,x0+40); u=r.uniform(-.8,.8); y=float(MID(x))+u*3.; l=r.uniform(.4,1.2); quad(g,[(x-l/2,y-.07,WATER+.02),(x,y-.03,WATER+.025),(x+l/2,y+.03,WATER+.02),(x,y+.09,WATER+.025)],'foam')
        if bridge:       # plank deck on two steel arches between leaning posts
            y=float(MID(bridge)); u=np.linspace(-1,1,15 if fine else 7); Y=y+6.3*u; Z=WALK+.18+.62*(1-u*u); D=3.1
            sheet(g,np.stack([np.c_[np.full(len(u),bridge-D/2),Y,Z],np.c_[np.full(len(u),bridge+D/2),Y,Z]],1),'deckwood',None,(0,0,1)); 
            for s in(-1,1):
                e=bridge+s*D/2; sheet(g,np.stack([np.c_[np.full(len(u),e),Y,Z],np.c_[np.full(len(u),e),Y,Z-.34]],1),'slateblue',None,(s,0,0)); W_=np.c_[np.full(len(u),e),Y,Z+.86]; [rod(g,p,q,.030,'polishsteel',6 if fine else 4) for p,q in zip(W_[:-1],W_[1:])]; [[rod(g,p-[0,0,h],q-[0,0,h],.008,'polishsteel',3) for p,q in zip(W_[:-1],W_[1:])] for h in((.25,.5) if fine else (.45,))]
                for v in(-1,1): a=A_([e,y+v*6.0,WALK-.1]); b=a+[s*.35,-v*.35,1.25]; [rod(g,a+[d,0,0],b+[d,0,0],.085,'slateblue',5) for d in(-.07,.07)]
            sheet(g,np.stack([np.c_[np.full(len(u),bridge-D/2),Y,Z-.34],np.c_[np.full(len(u),bridge+D/2),Y,Z-.34]],1),'slateblue',None,(0,0,-1)); [bx(g,(bridge,y+v*6.4,WALK-.25),(D+1.2,1.1,.85),'rawgranite') for v in(-1,1)]
    F,N=made(make,xa); return (F,N if detail else None,[pt('cg_arch',bridge-xa,float(MID(bridge)-MID(xa)),WALK+.9,(0,0,1)),pt('cg_green',bridge+14-xa,float(MID(bridge+14)-MID(xa))+4.6,WATER+.9,(0,0,1))] if detail else [])
def bush(seed,fine,h=1.5):
    """waterside shrub: sprays of small leaves on rods that spread from the foot"""
    r=np.random.default_rng(seed); m=M()
    for i in range(9 if fine else 4):
        a=r.uniform(0,6.28); d=A_([np.cos(a),np.sin(a),0])*r.uniform(.35,1.05); e=d+[0,0,h*r.uniform(.55,1.05)]; rod(m,(0,0,-.1),e,.016,'oldbark',3)
        for k in range(30 if fine else 7): u=r.uniform(.25,1.05); spray(m,A_(e)*u+r.normal(size=3)*[.20,.20,.13],d+r.normal(size=3)*.6,r.uniform(.07,.12)*(1 if fine else 2.6),r,'sprig' if (seed+i)%3 else 'boxsprig',.9)
    return m
def ivy(seed,fine,w=5.4,h=2.4):
    """ivy on a wall: several shoots of different height that run into one another, hanging leaves thinner towards the top; the wall is at +y"""
    r=np.random.default_rng(seed); m=M(); k=5; C=np.linspace(-.38,.38,k)*w+r.uniform(-.3,.3,k); R=r.uniform(.45,.95,k); Hs=h*r.uniform(.35,1.,k)
    for i in range(620 if fine else 90):
        j=r.integers(k); v=r.uniform(0,1)**1.25; x=C[j]+r.normal()*R[j]*(.62-.30*v)+.25*np.sin(v*4+j); z=Hs[j]*v; tuft(m,(x,-.04-r.uniform(0,.12)*(1-v),z),r.uniform(.06,.10)*(1 if fine else 2.3),'sprig' if r.random()<.7 else 'boxsprig',r)
    return m
def roadbridge(x0=177.,x1=223.,name='광교'):
    """plain concrete road bridge with stone parapets over the whole cut"""
    xa=(x0+x1)/2
    def make(S,g,fine):
        y=float(MID(xa)); bx(g,(xa,y,-.42),(x1-x0,2*EDGE+.6,.95),'fairface'); bx(g,(xa,y,.07),(x1-x0-1.,2*EDGE+.6,.08),'tarmac')
        for x,s in((x0,-1),(x1,1)):
            bx(g,(x-s*1.7,y,.12),(3.4,2*EDGE+.6,.16),'greypaver'); bx(g,(x-s*.15,y,-.35),(.5,2*EDGE+.4,1.15),'rawgranite'); n=12; lotusrail(S,g,fine,(x-s*.15,y-EDGE,.22),(x-s*.15,y+EDGE,.22),n,key='gg')
        for t in(-5.2,5.2): [bx(g,(x,y+t,(WALK-1.5)/2-.2),(1.1,1.1,-WALK-.4),'fairface') for x in np.arange(x0+3,x1-1,6.4)]
        for s in(1,-1): strip(g,np.linspace(x0,x1,5),[(s*5.9,WALK),(s*EDGE,WALK)],['streampaver']); strip(g,np.linspace(x0,x1,5),[(s*5.9,WALK),(s*5.9,WATER-.3)],['rawgranite']); strip(g,np.linspace(x0,x1,5),[(s*(EDGE-.1),WALK-.4),(s*(EDGE-.1),-.4)],['granitewall'])
    return (*made(make,xa),[])
MAKE=dict(cgformal=formal,cgarched=arched,cgbeamed=beamed,cgfalls=falls,cgspring=springshell,cgnatural=natural,cgroadbridge=roadbridge)
