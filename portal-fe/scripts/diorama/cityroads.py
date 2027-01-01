"""Wide city roads drawn as sheets of asphalt with their kerbs, lane lines, crossings and bus islands. Lines and widths come with the call, so the same maker serves any place.
Lines run in the frame of the landmark; z is the height of the road surface."""
import numpy as np, hanok as H, shapely
from scipy.spatial import cKDTree
from shapely.geometry import Polygon,LineString,Point
from shapely.ops import unary_union
from kit import *
from parts import I
from masonry import quad
from seoultower import bar
from ddpground import sheet,cut,kerb
from ddp import ccw
def dense(P,step=4.):
    P=np.array(P,float); s=np.r_[0,np.cumsum(np.hypot(*np.diff(P[:,:2],axis=0).T))]; t=np.linspace(0,s[-1],max(2,int(s[-1]/step)+1)); return np.c_[[np.interp(t,s,P[:,k]) for k in range(3)]].T
def lie(lines):
    """height of the road surface at any point, from the nearest points of the lines"""
    Q=np.concatenate([dense(l) for l in lines]); k=cKDTree(Q[:,:2])
    def f(P): d,i=k.query(np.asarray(P,float)[:,:2],k=8); w=1/(d*d+9.); return (Q[i,2]*w).sum(1)/w.sum(1)
    return f
def strip(g,L,z,a,b,o,h,mat,up=.022,step=14.):
    """painted line between two lengths a and b of a line, o metres to its left"""
    n=max(2,int((b-a)/step)+2); S=np.linspace(a,b,n); p=np.array([L.interpolate(s).coords[0] for s in S]); q=np.array([L.interpolate(min(s+.5,L.length)).coords[0] for s in S])-np.array([L.interpolate(max(s-.5,0)).coords[0] for s in S]); q/=np.maximum(np.hypot(*q.T),1e-6)[:,None]; m=np.c_[-q[:,1],q[:,0]]; l,r=p+m*(o+h),p+m*(o-h); V=np.r_[np.c_[r,z(r)+up],np.c_[l,z(l)+up]]; g.add(V,[[i,i+1,i+1+n,i+n] for i in range(n-1)],None,I[mat],.5)
def roads(lines,without=(),across=(),islands=(),bounds=446.,lane=3.2):
    """lines: [width, lanes, kind, points [x, y, z]] in the direction of travel, traffic on the right; kind 'main' has a yellow line on its left, 'side' only white ones, 'bus' a single lane. without: outlines kept free. across: middle lines of crossings. islands: lines of bus stops in the road"""
    box_=shapely.box(-bounds,-bounds,bounds,bounds); z=lie([l[3] for l in lines]); G=[LineString(np.array(l[3])[:,:2]) for l in lines]; off=unary_union([Polygon(p).buffer(0) for p in without]) if len(without) else Polygon()
    R=unary_union([l.buffer(w[0]/2,cap_style=1 if w[2]!='main' else 1) for l,w in zip(G,lines)]).buffer(2.2).buffer(-2.2).intersection(box_).difference(off); R=[p for p in(R.geoms if hasattr(R,'geoms') else [R]) if p.area>60]; R=[Polygon(p.exterior,[h for h in p.interiors if Polygon(h).area>14]).simplify(.12) for p in R]; whole=unary_union(R)
    Z_=[LineString(a) for a in across]; stop=unary_union([a.buffer(3.4,cap_style=2) for a in Z_]) if Z_ else Polygon()
    def turn(l,s): a,b=np.array(l.interpolate(max(s-1,0)).coords[0]),np.array(l.interpolate(min(s+1,l.length)).coords[0]); d=b-a; return d/max(np.hypot(*d),1e-6)
    def free(i,s):
        p=G[i].interpolate(s); d=turn(G[i],s)
        if stop.contains(p): return False
        for j,l in enumerate(G):
            if j!=i and lines[j][2]!='bus' and l.distance(p)<lines[j][0]/2+1.5 and abs(d@turn(l,l.project(p)))<.86: return False
        return True
    def make(lite):
        S=H.Scene(); g=S.g('road'); m=S.g('marks')
        for p in R:
            sheet(g,p,lambda P:z(P),'asphalt',26. if lite else 13.,edge=14. if lite else 7.)
            for r in [p.exterior,*p.interiors]:
                q=ccw(cut(Polygon(r).simplify(.25 if lite else .1),16. if lite else 7.)); q=q if r is not p.exterior else q[::-1]; q=np.r_[q,q[:1]]; h=z(q); kerb(g,q,h-.5,h+.14,.24,'granite')
                if r is not p.exterior and Polygon(r).area<900: I_=Polygon(r).buffer(-.2); I_=max(I_.geoms,key=lambda a:a.area) if hasattr(I_,'geoms') else I_; (I_.area>4) and sheet(g,I_,lambda P:z(P)+.12,'paleslab',26. if lite else 13.)
        for i,(l,w) in enumerate(zip(G,lines)):
            W,n,kind=w[:3]; o0=W/2-.35; st=8.
            rows=[(-o0,'cleanwhite',0)]+([(o0,'boomyellow' if kind=='main' else 'cleanwhite',0)] if kind!='side' or n>1 else [])+[(W/2-k*W/n,'cleanwhite',1) for k in range(1,n)]
            for o,mat,dash in rows:
                if lite and dash: continue
                s=2.; run=None; A=[]
                while s<l.length-1:
                    if free(i,s) and whole.contains(Point(*(np.array(l.interpolate(s).coords[0])+np.array([-turn(l,s)[1],turn(l,s)[0]])*o))):
                        if dash: A.append((s,min(s+3.,l.length)))
                        else: run=run if run is not None else s
                    elif run is not None: A.append((run,s-st/2)); run=None
                    s+=st
                if run is not None: A.append((run,l.length))
                for a,b in A: b>a+.5 and strip(m,l,z,a,b,o,.075 if dash else .09,mat,step=24. if lite else 14.)
            if kind!='bus' and not lite:          # stop lines before the crossings
                for s in np.arange(3.,l.length-3,1.):
                    if not stop.contains(l.interpolate(s)) and stop.contains(l.interpolate(s+1.)): strip(m,l,z,s-.9,s-.3,0.,W/2-.6,'cleanwhite')
        for a in Z_:
            if lite: continue
            for s in np.arange(.5,a.length-.4,.98): p=a.interpolate(s+.22); whole.contains(p) and strip(m,a,z,s,s+.46,0.,1.9,'cleanwhite',.024)
        t=S.g('stops')
        for J in islands:
            l=LineString(J); q=np.array(l.buffer(1.6,cap_style=2).exterior.coords)[:-1]; P=ccw(cut(Polygon(q),9.)); P_=np.r_[P,P[:1]]; kerb(t,P_,z(P_)-.3,z(P_)+.24,.2,'granite'); sheet(t,Polygon(q).buffer(-.18),lambda P:z(P)+.22,'paleslab',14.,edge=9.)
            n=max(2,int(l.length/5.4)); A=np.array([l.interpolate((i+.5)/n,True).coords[0] for i in range(n)]); h=z(A)+.22; d=(A[-1]-A[0])/np.hypot(*(A[-1]-A[0])); o=np.array([-d[1],d[0]])
            for i in range(n):
                if i%7==6: continue      # gap between two shelters
                c=A[i]; u=2.55; x=[(c-d*u-o*1.1,2.72),(c+d*u-o*1.1,2.72),(c+d*u+o*1.1,2.95),(c-d*u+o*1.1,2.95)]; V=np.array([[*p,h[i]+k] for p,k in x]); t.add(np.r_[V,V+[0,0,.10]],[[3,2,1,0],[4,5,6,7],[0,1,5,4],[1,2,6,5],[2,3,7,6],[3,0,4,7]],None,I['slatepanel'],.5)
                if lite: continue
                for s in(-1,1): bar(t,(*(c+d*s*2.2),h[i]),(*(c+d*s*2.2),h[i]+2.8),.13,'sheetgrey')
                a,b=c-d*2.1,c+d*2.1; t.add(np.array([(*a,h[i]+.35),(*b,h[i]+.35),(*b,h[i]+2.3),(*a,h[i]+2.3)]),[[0,1,2,3],[3,2,1,0]],None,I['clearpane'],.5); box(t,(*(c+o*.45),h[i]+.42),(1.7,.38,.07),np.arctan2(d[1],d[0]),I['deckwood'],rnd=.5)
        return S
    return make(True),make(False),[]
MAKE=dict(cityroads=roads)
