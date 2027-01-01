"""Wide city roads drawn as sheets of asphalt with their kerbs, lane lines, crossings and bus islands. Lines and widths come with the call, so the same maker serves any place.
Lines run in the frame of the landmark; z is the height of the road surface."""
import numpy as np, hanok as H, shapely
from scipy.spatial import cKDTree
from shapely.geometry import Polygon,LineString,Point
from shapely.ops import unary_union
from kit import *
from parts import I
quad=lambda g,V,mat,rnd=.5:g.add(np.array(V,float),[[0,1,2,3]],None,I[mat],rnd)
from seoultower import bar
from steam import tube
from museumgrounds import along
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
    return make(False),None,[]
def underpass(axis,half,fall,top,rise=None):
    """road that goes down between white walls to a portal. axis: where the fall begins and the middle of the portal; half: half the width; fall: depth of the road at the portal under the start; top: height of the ground beside both ends"""
    a,b=np.array(axis[0],float),np.array(axis[1],float); L=np.hypot(*(b-a)); d=(b-a)/L; n=np.array([-d[1],d[0]]); w=lambda u:u*u*(3-2*u); zr=lambda s:top[0]-fall*(.55*(s/L)+.45*w(np.clip(s/L,0,1))); zt=lambda s:top[0]+(top[1]-top[0])*s/L
    def make(lite):
        S=H.Scene(); g=S.g('ramp'); k=7 if lite else 19; s=np.linspace(0,L,k); P=lambda o,z:np.c_[a+d*s[:,None]+n*o,np.broadcast_to(z,k)]
        G=np.array([P(o,zr(s)) for o in np.linspace(-half,half,3 if lite else 7)]); grid(g,G,I['asphalt'],uv=G[:,:,:2]-np.round(a/16)*16,smooth=True,rnd=.5,flip=True)
        l=LineString([a,b]); z=lambda P:zr((np.asarray(P)[:,:2]-a)@d)
        for o in(-half+.5,-.55,.55,half-.5): strip(g,l,z,0.,L,o,.09,'cleanwhite')
        if not lite: [strip(g,l,z,v,v+3.,o,.075,'cleanwhite') for o in(-half/2,half/2) for v in np.arange(3.,L-4,8.)]
        along(g,P(0,0)[:,:2],zr(s)-.1,zr(s)+.82,.34,'concrete',cap='concrete')
        for o in(1,-1):
            q=P(o*(half+.2),0)[:,:2]; lo,hi=zr(s)-.3,zt(s)+.9; q,lo,hi=(q[::-1],lo[::-1],hi[::-1]) if o>0 else (q,lo,hi); along(g,q,lo,hi,.4,'panelwhite',cap='cleanwhite',ch=.06)
            if lite: continue
            tube(g,np.c_[q,hi+.42],.04,'sheetgrey',5); [bar(g,(*p,h),(*p,h+.42),.05,'sheetgrey') for p,h in zip(q,hi)]
            m=int(L/3.2); u=np.linspace(0,L,m+1)[1:]; f=a+d*u[:,None]+n*o*(half-.01); [zt(x)-zr(x)>.7 and quad(g,[(*(y-d*.03),zr(x)),(*(y+d*.03),zr(x)),(*(y+d*.03),zt(x)+.85),(*(y-d*.03),zt(x)+.85)],'seamgrey') for x,y in zip(u,f)]
        e=zr(L); W=np.array([[-n[0],-d[0],0,b[0]],[-n[1],-d[1],0,b[1]],[0,0,1,0],[0,0,0,1]]); X=lambda x,y,z:(b+n*x+d*y).tolist()+[z]
        for x0,x1 in((-half,-.5),(.5,half)): quad(g,[X(x0,3.,e-.2),X(x1,3.,e-.2),X(x1,3.,e+4.5),X(x0,3.,e+4.5)],'inkmetal'); quad(g,[X(x0,0,e),X(x1,0,e),X(x1,3.,e),X(x0,3.,e)],'asphalt'); quad(g,[X(x0,0,e+4.5),X(x1,0,e+4.5),X(x1,3.,e+4.5),X(x0,3.,e+4.5)],'concrete'); lite or quad(g,[X(x0+.9,.6,e+4.44),X(x1-.9,.6,e+4.44),X(x1-.9,.8,e+4.44),X(x0+.9,.8,e+4.44)],'ledline')
        quad(g,[X(-half,-.02,e+4.5),X(half,-.02,e+4.5),X(half,-.02,top[1]+1.),X(-half,-.02,top[1]+1.)],'panelwhite'); along(g,[X(half+.2,.15,0)[:2],X(-half-.2,.15,0)[:2]],[top[1]-.4]*2,[top[1]+1.]*2,.4,'panelwhite',cap='cleanwhite',ch=.06); quad(g,[X(-.5,0,e),X(.5,0,e),X(.5,0,e+4.5),X(-.5,0,e+4.5)],'concrete')
        return S
    return make(True),make(False),[]
def citylamps(at):
    """tall street lights. at: [x, y, z, direction of the arm in degrees]"""
    def make(lite):
        S=H.Scene(); m=M(); lathe(m,[(.13,0),(.12,.3),(.085,3.),(.065,9.)],5 if lite else 8,I['tubegrey']); t=np.linspace(0,1,3 if lite else 7); tube(m,np.c_[2.1*t,0*t,9.+.75*np.sin(t*np.pi/2)],.05,'tubegrey',3 if lite else 5); box(m,(2.3,0,9.7),(.75,.26,.10),0,I['sheetgrey'],rnd=.5); box(m,(2.3,0,9.645),(.55,.18,.02),0,I['ledline'],rnd=.5)
        S.lib['citylamp']=('m',m); S.put('citylamp',[T((x,y,z),rz=np.radians(a)) for x,y,z,a in at]); return S
    return make(False),None,[]
MAKE=dict(cityroads=roads,underpass=underpass,citylamps=citylamps)
