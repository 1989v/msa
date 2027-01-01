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
def drawn(g,z):
    """height of the sheets already laid in g: paint that follows the smooth surface z sinks under their flat triangles here and there"""
    V=np.concatenate(g.v); F=[f for f in g.f if len(f)==3]; C=V[np.array(F)]; flat_=np.abs(np.cross(C[:,1,:2]-C[:,0,:2],C[:,2,:2]-C[:,0,:2]))>1e-3; C=C[flat_]; K=shapely.STRtree(shapely.polygons(C[:,:,:2]))
    def f(P):
        P=np.asarray(P,float)[:,:2]; h=z(P)
        for i,j in K.query(shapely.points(P),predicate='intersects').T: a,b,c=C[j]; n=np.cross(b-a,c-a); h[i]=a[2]-((P[i]-a[:2])@n[:2])/n[2]
        return h
    return f
def strip(g,L,z,a,b,o,h,mat,up=.022,step=14.):
    """painted line between two lengths a and b of a line, o metres to its left"""
    n=max(2,int((b-a)/step)+2); S=np.linspace(a,b,n); p=np.array([L.interpolate(s).coords[0] for s in S]); q=np.array([L.interpolate(min(s+.5,L.length)).coords[0] for s in S])-np.array([L.interpolate(max(s-.5,0)).coords[0] for s in S]); q/=np.maximum(np.hypot(*q.T),1e-6)[:,None]; m=np.c_[-q[:,1],q[:,0]]; l,r=p+m*(o+h),p+m*(o-h); V=np.r_[np.c_[r,z(r)+up],np.c_[l,z(l)+up]]; g.add(V,[[i,i+1,i+1+n,i+n] for i in range(n-1)],None,I[mat],.5)
def roads(lines,without=(),across=(),islands=(),bounds=446.,lane=3.2,mat='asphalt',paint=1.,decks=(),merge=False,pave='paleslab'):
    """lines: [width, lanes, kind, points [x, y, z]] in the direction of travel, traffic on the right; kind 'main' has a yellow line on its left, 'two' runs both ways with a yellow pair in the middle, 'side' has only white ones, 'bus' is a single lane. without: outlines kept free. across: middle lines of crossings. islands: lines of bus stops in the road. paint: how wide the painted lines are. decks: outlines of bridges that bring their own surface; the road meets them without a kerb. merge: leave out the lines of a slip road where it already runs inside the wider one. pave: stone of the refuges"""
    box_=shapely.box(-bounds,-bounds,bounds,bounds); z=lie([l[3] for l in lines]); G=[LineString(np.array(l[3])[:,:2]) for l in lines]; off=unary_union([Polygon(p).buffer(0) for p in [*without,*decks]]) if len(without)+len(decks) else Polygon(); rim=unary_union([Polygon(p).exterior for p in decks]).buffer(.4) if len(decks) else None
    R=unary_union([l.buffer(w[0]/2,cap_style=1 if w[2]!='main' else 1) for l,w in zip(G,lines)]).buffer(2.2).buffer(-2.2).intersection(box_).difference(off); R=[p for p in(R.geoms if hasattr(R,'geoms') else [R]) if p.area>60]; R=[Polygon(p.exterior,[h for h in p.interiors if Polygon(h).area>14]).simplify(.12) for p in R]; whole=unary_union(R)
    Z_=[LineString(a) for a in across]; stop=unary_union([a.buffer(3.4,cap_style=2) for a in Z_]) if Z_ else Polygon()
    def turn(l,s): a,b=np.array(l.interpolate(max(s-1,0)).coords[0]),np.array(l.interpolate(min(s+1,l.length)).coords[0]); d=b-a; return d/max(np.hypot(*d),1e-6)
    def free(i,s):
        p=G[i].interpolate(s); d=turn(G[i],s)
        if stop.contains(p): return False
        for j,l in enumerate(G):
            if j!=i and lines[j][2]!='bus' and l.distance(p)<lines[j][0]/2+1.5 and abs(d@turn(l,l.project(p)))<.86: return False
        return True
    def over(i,q):
        """the point lies well inside a road that is wider than this one, or drawn before it"""
        return merge and any(j!=i and lines[j][2]!='bus' and (lines[j][0]>lines[i][0] or lines[j][0]==lines[i][0] and j<i) and G[j].distance(q)<lines[j][0]/2-.9 for j in range(len(G)))
    def make(lite):
        S=H.Scene(); g=S.g('road'); m=S.g('marks')
        for p in R:
            sheet(g,p,lambda P:z(P),mat,26. if lite else 13.,edge=14. if lite else 7.)
            for r in [p.exterior,*p.interiors]:
                q=ccw(cut(Polygon(r).simplify(.25 if lite else .1),16. if lite else 7.)); q=q if r is not p.exterior else q[::-1]; q=np.r_[q,q[:1]]; h=z(q)
                if rim is None: kerb(g,q,h-.5,h+.14,.24,'granite')
                else:
                    on=[not rim.contains(Point(*(a+b)/2)) for a,b in zip(q[:-1],q[1:])]; i=0
                    while i<len(on):
                        j=i
                        while j<len(on) and on[j]==on[i]: j+=1
                        on[i] and kerb(g,q[i:j+1],h[i:j+1]-.5,h[i:j+1]+.14,.24,'granite'); i=j
                if r is not p.exterior and Polygon(r).area<900: I_=Polygon(r).buffer(-.2); I_=max(I_.geoms,key=lambda a:a.area) if hasattr(I_,'geoms') else I_; (I_.area>4) and sheet(g,I_,lambda P:z(P)+.12,pave,26. if lite else 13.)
        y=drawn(g,z) if merge and not lite else z
        for i,(l,w) in enumerate(zip(G,lines)):
            W,n,kind=w[:3]; o0=W/2-.35; st=8.
            rows=[(-o0,'cleanwhite',0)]+([(o0,'boomyellow' if kind=='main' else 'cleanwhite',0)] if kind!='side' or n>1 else [])+[(W/2-k*W/n,'cleanwhite',1) for k in range(1,n) if kind!='two' or 2*k!=n]+([(-.14,'boomyellow',0),(.14,'boomyellow',0)] if kind=='two' else [])
            for o,ink,dash in rows:
                if lite and dash: continue
                s=2.; run=None; A=[]
                e=2. if merge and not dash else st
                while s<l.length-1:
                    q=Point(*(np.array(l.interpolate(s).coords[0])+np.array([-turn(l,s)[1],turn(l,s)[0]])*o))
                    if free(i,s) and whole.contains(q) and not over(i,q):
                        if dash: A.append((s,min(s+3.,l.length)))
                        else: run=run if run is not None else s
                    elif run is not None: A.append((run,s-e/2)); run=None
                    s+=e
                if run is not None: A.append((run,l.length))
                for a,b in A: b>a+.5 and strip(m,l,y,a,b,o,(.075 if dash else .09)*paint,ink,step=24. if lite else 14.)
            if kind!='bus' and not lite:          # stop lines before the crossings
                for s in np.arange(3.,l.length-3,1.):
                    if not stop.contains(l.interpolate(s)) and stop.contains(l.interpolate(s+1.)): strip(m,l,y,s-.9,s-.3,0.,W/2-.6,'cleanwhite')
        for a in Z_:
            if lite: continue
            for s in np.arange(.5,a.length-.4,.98): p=a.interpolate(s+.22); whole.contains(p) and strip(m,a,y,s,s+.46,0.,1.9,'cleanwhite',.024)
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
def underpass(axis,half,fall,top,rise=None,mat='asphalt'):
    """road that goes down between white walls to a portal. axis: where the fall begins and the middle of the portal; half: half the width; fall: depth of the road at the portal under the start; top: height of the ground beside both ends"""
    a,b=np.array(axis[0],float),np.array(axis[1],float); L=np.hypot(*(b-a)); d=(b-a)/L; n=np.array([-d[1],d[0]]); w=lambda u:u*u*(3-2*u); zr=lambda s:top[0]-fall*(.55*(s/L)+.45*w(np.clip(s/L,0,1))); zt=lambda s:top[0]+(top[1]-top[0])*s/L
    def make(lite):
        S=H.Scene(); g=S.g('ramp'); k=7 if lite else 19; s=np.linspace(0,L,k); P=lambda o,z:np.c_[a+d*s[:,None]+n*o,np.broadcast_to(z,k)]
        G=np.array([P(o,zr(s)) for o in np.linspace(-half,half,3 if lite else 7)]); grid(g,G,I[mat],uv=G[:,:,:2]-np.round(a/16)*16,smooth=True,rnd=.5,flip=True)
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
        for x0,x1 in((-half,-.5),(.5,half)): quad(g,[X(x0,3.,e-.2),X(x1,3.,e-.2),X(x1,3.,e+4.5),X(x0,3.,e+4.5)],'inkmetal'); quad(g,[X(x0,0,e),X(x1,0,e),X(x1,3.,e),X(x0,3.,e)],mat); quad(g,[X(x0,0,e+4.5),X(x1,0,e+4.5),X(x1,3.,e+4.5),X(x0,3.,e+4.5)],'concrete'); lite or quad(g,[X(x0+.9,.6,e+4.44),X(x1-.9,.6,e+4.44),X(x1-.9,.8,e+4.44),X(x0+.9,.8,e+4.44)],'ledline')
        quad(g,[X(-half,-.02,e+4.5),X(half,-.02,e+4.5),X(half,-.02,top[1]+1.),X(-half,-.02,top[1]+1.)],'panelwhite'); along(g,[X(half+.2,.15,0)[:2],X(-half-.2,.15,0)[:2]],[top[1]-.4]*2,[top[1]+1.]*2,.4,'panelwhite',cap='cleanwhite',ch=.06); quad(g,[X(-.5,0,e),X(.5,0,e),X(.5,0,e+4.5),X(-.5,0,e+4.5)],'concrete')
        return S
    return make(True),make(False),[]
def citylamps(at):
    """tall street lights. at: [x, y, z, direction of the arm in degrees]"""
    def make(lite):
        S=H.Scene(); m=M(); lathe(m,[(.13,0),(.12,.3),(.085,3.),(.065,9.)],5 if lite else 8,I['tubegrey']); t=np.linspace(0,1,3 if lite else 7); tube(m,np.c_[2.1*t,0*t,9.+.75*np.sin(t*np.pi/2)],.05,'tubegrey',3 if lite else 5); box(m,(2.3,0,9.7),(.75,.26,.10),0,I['sheetgrey'],rnd=.5); box(m,(2.3,0,9.645),(.55,.18,.02),0,I['ledline'],rnd=.5)
        S.lib['citylamp']=('m',m); S.put('citylamp',[T((x,y,z),rz=np.radians(a)) for x,y,z,a in at]); return S
    return make(False),None,[]
def coach(mat,band=None,tall=False):
    """city bus standing on z=0 with its nose at +x; tall: two decks, the rear half of the upper one open"""
    def f(m):
        l,w,h=(11.2,2.5,3.1) if not tall else (11.6,2.5,2.55); e,s=l/2,w/2; ex=lambda q,w_,k,r=.5:extrude(m,np.array(q,float),w_,I[k],rnd=r); face=lambda y,x0,x1,z0,z1,k,r=.4:m.add(np.array([(x0,y,z0),(x1,y,z0),(x1,y,z1),(x0,y,z1)]),[[0,1,2,3] if y<0 else [3,2,1,0]],None,I[k],r)
        ex([(-e,.34),(e,.34),(e+.05,1.3),(e-.08,h-.22),(e-.3,h),(-e+.2,h),(-e,h-.2)],w,mat,.6); ex([(-e+.05,.2),(e-.05,.2),(e-.05,.36),(-e+.05,.36)],w-.1,'blackmetal',.3)
        for y in(-s-.012,s+.012):
            face(y,-e+.35,e-.25,1.22,h-.42,'glass'); band and face(y,-e+.02,e-.02,.52,.86,band); [face(y*1.004,x-.035,x+.035,1.22,h-.42,'blackmetal') for x in np.linspace(-e+1.6,e-1.7,7)]
            for x in(-e*.52,e*.62): W=np.eye(4); W[:3,:3]=np.array([[1,0,0],[0,0,-np.sign(y)],[0,np.sign(y),0]],float).T; W[:3,3]=(x,np.sign(y)*(s-.22),.48); k=M(); lathe(k,[(.48,0),(.48,.235),(.27,.24),(.02,.2)],12,I['blackmetal'],smooth=False,rnd=.2,cap=False); m.merge(k,W)
        g=.02; m.add(np.array([(e+.05+g,-s+.16,1.25),(e+.05+g,s-.16,1.25),(e-.07+g,s-.16,h-.3),(e-.07+g,-s+.16,h-.3)]),[[0,1,2,3]],None,I['glass'],.4); m.add(np.array([(-e-g,s-.3,1.5),(-e-g,-s+.3,1.5),(-e-g,-s+.3,h-.4),(-e-g,s-.3,h-.4)]),[[0,1,2,3]],None,I['glass'],.4)
        for y in(-1,1): box(m,(e+.02,y*(s-.34),.62),(.09,.44,.2),0,I['cleanwhite'],rnd=.9); box(m,(-e-.01,y*(s-.2),.95),(.06,.2,.42),0,I['postred'],rnd=.7)
        if not tall: box(m,(-.6,0,h+.11),(4.6,1.6,.24),0,I['sheetgrey'],rnd=.5); return
        ex([(.3,h),(e-.12,h),(e-.22,h+1.55),(e-.5,h+1.7),(.3,h+1.7)],w,mat,.6)
        for y in(-s-.012,s+.012): face(y,.5,e-.45,h+.5,h+1.4,'glass'); face(y,-e+.2,.3,h-.02,h+.72,mat,.6); face(-y+np.sign(y)*.06,-e+.2,.3,h-.02,h+.72,mat,.5)
        m.add(np.array([(e-.14+g,-s+.16,h+.3),(e-.14+g,s-.16,h+.3),(e-.2+g,s-.16,h+1.45),(e-.2+g,-s+.16,h+1.45)]),[[0,1,2,3]],None,I['glass'],.4); [box(m,(x,y,h+.35),(.5,.9,.7),0,I['bluepaint'],rnd=.4) for x in np.arange(-e+.9,0,.95) for y in(-.62,.62)]
    return f
def traffic(at):
    """cars and buses standing in their lanes: [x, y, z, heading in degrees, kind]. c saloon, v van, b blue city bus, g green city bus, w white coach, y yellow tour bus with two decks"""
    from seabridge import CARS,car
    S=H.Scene(); S.g('b'); K=dict(v=car('cleanwhite',True),b=coach('bluepaint','cleanwhite'),g=coach('green','cleanwhite'),w=coach('cleanwhite','bluepaint'),y=coach('boomyellow',None,True)); A={}
    for i,(x,y,z,a,k) in enumerate(at): A.setdefault(f'c{(i*7+i//3)%4}' if k=='c' else k,[]).append(T((x,y,z),rz=np.radians(a)))
    for n,W in A.items(): m=M(); (K[n] if n in K else car(CARS[int(n[1])][1],False))(m); S.lib['ct-'+n]=('m',m); S.put('ct-'+n,W)
    return S,None,[]
def streetcars(at):
    """cars and buses with rounded bodies in their lanes: [x, y, z, heading in degrees, kind]. c saloon, v high estate car, t small truck with an open bed, b blue city bus, g green city bus, w white coach"""
    from seomun import autobody
    S=H.Scene(); S.g('b'); K=dict(b=coach('bluepaint','cleanwhite'),g=coach('green','cleanwhite'),w=coach('cleanwhite','bluepaint')); A={}
    for i,(x,y,z,a,k) in enumerate(at): A.setdefault(k+str(i%3) if k=='t' else k,[]).append(T((x,y,z),rz=np.radians(a)))
    for n,W in A.items(): m=M(); K[n](m) if n in K else autobody(m,dict(c='c',v='s',t='t')[n[0]],int(n[1:] or 0),0); S.lib['sc-'+n]=('m',m); S.put('sc-'+n,W)
    return S,None,[]
def streetbeds(beds,hedge='hedgegreen'):
    """planted strips between the two sides of a road. beds: outlines as [x, y, z]; a stone edge, grass and a clipped hedge along the middle"""
    S=H.Scene(); g=S.g('b'); R=np.random.default_rng(12); from steelmuseum import clump; C=[]
    for i in range(2): clump(S,f'bedbush{i}',64,.15,(.85,.55,.34),(('boxsprig','sprig',.9),('boxsprig','boxsprig',1.))[i],R)
    for b in beds:
        b=np.array(b,float); p=Polygon(b[:,:2]).buffer(0); k=cKDTree(b[:,:2])
        def z(P): d,i=k.query(np.asarray(P,float)[:,:2],k=min(4,len(b))); w=1/(d*d+1.); return (b[i,2]*w).sum(1)/w.sum(1)
        q=ccw(cut(p,7.)); q=np.r_[q,q[:1]]; h=z(q); kerb(g,q,h-.3,h+.2,.22,'granite'); sheet(g,p.buffer(-.18),lambda P:z(P)+.16,'lawn',12.,edge=6.)
        for c in (lambda e:e.geoms if hasattr(e,'geoms') else [e])(p.buffer(-.75)):
            if c.is_empty or c.area<1.5: continue
            o=ccw(cut(c.simplify(.1),5.)); n=len(o); h=z(o); g.add(np.r_[np.c_[o,h+.1],np.c_[o,h+.72]],[[i,(i+1)%n,(i+1)%n+n,i+n] for i in range(n)],None,I[hedge],.5); sheet(g,c,lambda P:z(P)+.72,hedge,9.,edge=5.)
            for _ in range(int(c.area*.55)): i=int(R.integers(n)); u=R.random(); x=o[i]+(o[(i+1)%n]-o[i])*u; x=x+(np.array(c.representative_point().coords[0])-x)*R.uniform(0,.06); C.append((*x,float(z([x])[0])+.55))
    for i in range(2): S.put(f'bedbush{i}',[T(c,rz=R.uniform(0,6.3)) for c in C[i::2]])
    return S,None,[]
MAKE=dict(cityroads=roads,streetcars=streetcars,streetbeds=streetbeds,underpass=underpass,citylamps=citylamps,citytraffic=traffic)
