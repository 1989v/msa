"""The island in Seokchon Lake and the edge of the lake: banks, quay walls, paving, balustrades and small bridges.
Outlines come from the map, the walls and banks from aerial views and one view from the bridge. All positions are given in the frame of the place and moved to the middle of the island."""
import numpy as np, shapely, hanok as H
from shapely.geometry import Polygon,LineString,Point
from shapely.ops import unary_union,substring
from kit import *
from parts import I
from masonry import pt
from ddpground import sheet,cut,centred
from magicisland import rails,balustermesh,lampmesh,turn,CL
O=(186.,-267.5); TOP=-2.; WATER=-6.08; BANK,SOIL,WALK,YARD,PATH='lawn','lawn','rosestone','darkpaver','redpaver'
G_=lambda *a:unary_union([x.buffer(0) for x in a])
sm=lambda v:(lambda w:w*w*(3-2*w))(np.clip(v,0,1))
def upright(g,P,lo,hi,mat,flip=False,t=0.,rnd=.5):
    """wall below a line of points, seen from its right-hand side"""
    P=np.asarray(P,float); s=np.r_[0,np.cumsum(np.hypot(*np.diff(P,axis=0).T))]; lo,hi=np.broadcast_to(lo,len(P)),np.broadcast_to(hi,len(P)); X=np.stack([np.c_[P,lo],np.c_[P,hi]],1); U=np.stack([np.c_[s,lo],np.c_[s,hi]],1)
    for i in range(0,len(P)-1,20): u=U[i:i+21]; grid(g,X[i:i+21],I[mat],uv=u-[np.round(u[:,:,0].mean()/16)*16,0],smooth=False,rnd=rnd,flip=flip)
def coping(g,P,z,w,h,mat,side):
    """flat stones along the top of a wall; they reach over it by 6 cm. side: +1 when the land lies to the left"""
    l=LineString(P); q=Polygon(P).buffer(0) if l.is_ring else None; a=(q.difference(q.buffer(-w,join_style=2)) if (side>0)==bool(shapely.is_ccw(l)) else q.buffer(w,join_style=2).difference(q)) if l.is_ring else l.buffer(w if side>0 else -w,single_sided=True); a=G_(a,l.buffer(.06,cap_style=2)); sheet(g,a,lambda q:np.full(len(q),z+h),mat,30.,edge=8.); upright(g,np.asarray(l.parallel_offset(.06,'right' if side>0 else 'left').coords),z,z+h,mat)
def closed(m,g,path,z):
    """parapet of render, open only in a low row under its rail"""
    path=np.asarray(path,float); rails(m,g,path,z+.60,h=.46,pitch=.40)
    for a,b in zip(path,path[1:]): L=np.hypot(*(b-a)); box(g,(L/2,0,.32),(L+.1,.24,.66),0,I[CL],.5,T=frame((*a,z),(*(b-a)/L,0),(-(b-a)[1]/L,(b-a)[0]/L,0),(0,0,1)))
def span(S,g,a,b,w,fine,z=TOP,rise=.9):
    """small footbridge: a shallow arch of render between two walls, balustrades on both sides"""
    a,b=np.asarray(a,float),np.asarray(b,float); L=np.hypot(*(b-a)); d=(b-a)/L; n=np.array([-d[1],d[0]]); W=frame((*a,z),(*d,0),(*n,0),(0,0,1)); t=np.linspace(0,1,13 if fine else 7); arch=[(L*(.06+.88*u),-.55-(1.25)*(2*u-1)**2) for u in t]; q=np.array([(-.3,0),(-.3,-2.6),(L*.06,-2.6)]+arch[:]+[(L*.94,-2.6),(L+.3,-2.6),(L+.3,0)]); extrude(g,q,w,I[CL],T=W@T((0,0,0)))
    box(g,(L/2,0,.02),(L+.6,w-.5,.06),0,I[YARD],.5,T=W)
    for e in(-1,1): p=[a+n*e*(w/2-.15)-d*.2,b+n*e*(w/2-.15)+d*.2]; closed(S.BL,g,p,z) if fine else box(g,(L/2,e*(w/2-.15),.52),(L+.4,.18,1.04),0,I[CL],.5,T=W)
def _ground(fine,outer,islet,walks,quay,spans,beds,tubs=(),lamps=()):
    from steelmuseum import clump
    S=H.Scene(); S.BL=[]; g=S.g('a'); A=Polygon(outer).buffer(0); C=Polygon(islet).buffer(0); ring=LineString(list(outer)+[outer[0]]); i0,i1=quay; qx=np.array(outer[i0:i1+1] if i0<i1 else outer[i0:]+outer[:i1+1],float); wall=LineString(qx); soft=ring.difference(wall.buffer(.05)); rng=np.random.default_rng(5)
    def h(P): return TOP-(TOP-WATER+.5)*(1-sm(shapely.distance(shapely.points(P[:,0],P[:,1]),soft)/5.2))
    rim=A.intersection(soft.buffer(5.4)); inner=A.difference(soft.buffer(5.4)); sheet(g,rim,h,'roofmoss',2.6 if fine else 4.,edge=2.6 if fine else 5.)
    way=unary_union([LineString(q).buffer(w/2) if k=='way' else Polygon(q).buffer(0) for k,w,q in walks]).intersection(inner); flat_=lambda P,m,z=TOP:sheet(g,P,lambda q:np.full(len(q),z),m,9.,edge=7.); sq=unary_union([Polygon(q).buffer(0) for k,w,q in walks if k=='area']).intersection(inner)
    if not fine or sq.is_empty: flat_(way,WALK)
    else:       # the squares are laid in panels between pale bands; the bands are cut where they meet, so that no piece has a hole
        c0=np.array(sq.centroid.coords[0]); ax=np.array([np.cos(.5),np.sin(.5)]); ay=np.array([-ax[1],ax[0]]); one,two=[unary_union([LineString([c0-u*90+k*8.*v,c0+u*90+k*8.*v]).buffer(.22,cap_style=2) for k in range(-9,10)]) for u,v in((ax,ay),(ay,ax))]; rim_=sq.difference(sq.buffer(-.8))
        flat_(way.difference(sq).buffer(-.06,join_style=2).buffer(.06,join_style=2),WALK); flat_(sq,'sandpaver',TOP-.05); flat_(sq.difference(unary_union([one,two,rim_])),WALK)
        for P in(one.intersection(sq),two.intersection(sq).difference(one),rim_.difference(unary_union([one,two]))): flat_(P,'sandpaver')
    for p in tubs: turn(g,p,[(1.45,TOP-.1),(1.45,TOP+.42),(1.55,TOP+.42),(1.55,TOP+.56),(1.15,TOP+.56),(1.15,TOP+.4)],'granite',14 if fine else 8); turn(g,p,[(1.15,TOP+.44),(.0,TOP+.50)],BANK,14 if fine else 8)
    if fine and lamps: from lotteworld import lantern; S.lib['isle_lamp']=('m',lantern()); S.put('isle_lamp',[T((*p,TOP)) for p in lamps])
    sheet(g,inner.difference(way),lambda P:np.full(len(P),TOP),SOIL,9.,edge=7.)   # level with the paving: a corner that lies under another sheet gets no light
    bed=unary_union([Polygon(q).buffer(0) for q in beds]); sheet(g,C.difference(bed),lambda P:np.full(len(P),TOP),YARD,9.,edge=6.); sheet(g,bed,lambda P:np.full(len(P),TOP+.22),BANK,6.,edge=4.)
    for p in(bed.geoms if hasattr(bed,'geoms') else [bed]): q=np.array(p.exterior.coords); upright(g,q if not p.exterior.is_ccw else q[::-1],TOP,TOP+.24,'granite',flip=True)
    # walls of the moat round the castle
    ci=np.array(islet+[islet[0]],float); ci=ci if Polygon(islet).exterior.is_ccw else ci[::-1]; qo=qx if Polygon(outer).exterior.is_ccw else qx[::-1]; gap=unary_union([LineString([a,b]).buffer(w/2-.1,cap_style=2) for a,b,w in spans])
    for P in(ci,qo):
        P=np.array(shapely.segmentize(LineString(P),3.).coords); upright(g,P,WATER-.7,TOP-1.1,'ashlar'); upright(g,np.array(LineString(P).parallel_offset(.12,'right').coords),TOP-1.1,TOP-.72,'granite'); upright(g,P,TOP-.72,TOP+.16,'ashlar'); coping(g,P,TOP+.02,.42,.16,'granite',1)
        line=LineString(P).parallel_offset(.20,'left').difference(gap.buffer(.25))
        for l in(line.geoms if hasattr(line,'geoms') else [line]):
            if l.length<1.2: continue
            q=np.array(l.simplify(.05).coords)
            if fine: closed(S.BL,g,q,TOP+.12); [box(g,(*p,TOP+.72),(.34,.34,1.12),0,I[CL],.5) for p in q]
            else: upright(g,q,TOP+.18,TOP+1.16,CL); upright(g,q,TOP+.18,TOP+1.16,CL,flip=True)
    for a,b,w in spans: span(S,g,a,b,w,fine)
    # bushes down the bank
    for k in range(3): clump(S,f'islebush{k}{"" if fine else "_far"}',64 if fine else 15,.20 if fine else .42,(1.05,1.05,.75),(('boxsprig','boxsprig',1.),('hedgesprig','sprig',.9),('boxsprig','sprig',.85))[k],rng)
    X={0:[],1:[],2:[]}
    for s in(soft.geoms if hasattr(soft,'geoms') else [soft]):
        for u in np.arange(0,s.length,1.15 if fine else 2.1):
            p=np.array(s.interpolate(u+rng.uniform(-.5,.5)).coords[0]); n=np.array(s.interpolate(min(u+.5,s.length)).coords[0])-np.array(s.interpolate(max(u-.5,0)).coords[0]); n=np.array([-n[1],n[0]])/max(np.hypot(*n),1e-6); q=p+n*rng.uniform(1.,6.4)
            if not A.contains(Point(q)): q=2*p-q
            if A.contains(Point(q)): k=rng.uniform(.7,1.55)*(1. if fine else 1.25); X[int(rng.integers(3))].append(T((*q,float(h(q[None])[0])+.28*k),rz=rng.uniform(0,6.3),s=(k,k,k*rng.uniform(.8,1.2))))
    for k,x in X.items(): S.put(f'islebush{k}{"" if fine else "_far"}',x)
    if S.BL: S.lib['isle_baluster']=('m',balustermesh()); S.put('isle_baluster',S.BL)
    del S.BL; return S
def ground(**k): return centred(O,_ground(False,**k),_ground(True,**k),[pt('islemoat',163.,-274.,-4.,(-1,0,0))])
def _shore(lake,width,walk,gaps):
    """edge of the lake: a low bank with reeds of stone at the water, the path for walkers and the foot of the slope behind it"""
    S=H.Scene(); g=S.g('s'); L=Polygon(lake).buffer(0); ring=L.exterior; B=L.buffer(width).difference(L).difference(unary_union([Polygon(q).buffer(0) for q in gaps]) if gaps else Polygon())
    f=lambda P:np.interp(shapely.distance(shapely.points(P[:,0],P[:,1]),L),[0,.5,1.5,walk[0],walk[1],width-3.,width],[WATER-.5,WATER+.25,WATER+.62,WATER+.78,WATER+.78,WATER+1.05,WATER+.5]); a,b=[L.buffer(k) for k in walk]
    for q,m,s in((B.intersection(a),BANK,2.4),(B.intersection(b).difference(a),PATH,5.),(B.difference(b),BANK,5.)): sheet(g,q,f,m,s,edge=4.)
    return S
def shore(lake,width=15.,walk=(3.,6.6),gaps=()): return _shore(lake,width,walk,gaps),None,[]
MAKE=dict(isleground=ground,lakeshore=shore)
