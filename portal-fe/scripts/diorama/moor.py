"""Silver-grass moor on a mountain saddle: the grass itself, a rest house under a steep gable, a cairn, broad decks, boardwalks and stepped paths.
Makers follow landmarks.py: local axes front = -Y, x right, z up, metres, returning (far, near, parts)."""
import numpy as np, cv2, hanok as H
from kit import *
from parts import I
from sights import rod, run, UP
from garden import tube, unit
from prison import syllable, JAMO
from cape import lay, LAY0, write
pt=lambda k,x,y,z,n=(0,-1.,0):(k,np.array([x,y,z],float),np.asarray(n,float))
ID=np.eye(4)
# ---------------------------------------------------------------- the grass
def tufts():
    """two sheets of blades for the moor: a round tuft of crossed cards for the ground near the walks, and long rows for the slopes further off. The blades are drawn by the surface, whose first axis runs in metres and whose second runs from root to tip"""
    r=np.random.default_rng(4); out=[]
    for n,w,h,off,lean in((4,1.9,1.34,.22,(.45,.75)),(3,5.0,1.22,.95,(.45,.80))):
        m=M()
        for i in range(n):
            a=(i+r.uniform(-.2,.2))/n*2*np.pi if n==4 else r.uniform(-.4,.4)+i*np.pi; s=np.array([np.cos(a),np.sin(a),0]); d=np.array([-s[1],s[0],0]); c=s*off*(1 if n==4 else (i>0)*.9)+d*r.uniform(-.2,.2); q=s*r.uniform(*lean); u=r.uniform(0,40); f=np.array([-.5,r.uniform(-.12,.12),.5]); k=h*r.uniform(.88,1.10)*np.array([r.uniform(.60,.80),1.08,r.uniform(.60,.80)])   # the cards lean outward, as a tuft falls apart, so that the ground is covered from above as well
            P=np.stack([c+d*w*f[:,None]+[0,0,-.12],c+d*w*f[:,None]*1.12+q+np.c_[np.zeros((3,2)),k]]); U=np.array([[(u+w*g,0.) for g in f],[(u+w*g,1.) for g in f]]); grid(m,P,I['moor'],uv=U,smooth=False,rnd=float(r.uniform(.1,.9)))
        out.append(m)
    return out
def bushes(tint,n=20):
    """crown of a low tree: ragged sprays of small leaves over four or five lobes of unequal height that run into one another. The random number of a spray is its height in the crown; the tint (0-5) is read from the steps of four metres along the first axis"""
    r=np.random.default_rng(6+tint); m=M(); g=np.pi*(3-5**.5); k=4+tint%2; L=[(np.cos(a)*d,np.sin(a)*d,h,q) for a,d,h,q in zip(np.arange(k)*2*np.pi/k+r.uniform(-.4,.4,k),r.uniform(.75,1.5,k),r.uniform(.75,1.75,k),r.uniform(1.15,1.6,k))]; top=max(h+q for _,_,h,q in L)
    for i in range(n):
        x,y,h,q=L[i%k]; v=1-(i//k+.45)/np.ceil(n/k)*.95; a=i//k*g+i*1.7+r.uniform(-.3,.3); w=np.sqrt(1-v*v); e=np.array([np.cos(a)*w,np.sin(a)*w,v]); c=np.array([x,y,h])+e*q*r.uniform(.80,1.10); f=unit(e+[0,0,.25]+r.normal(size=3)*.34); s=unit(np.cross([0,0,1.],f) if abs(f[2])<.98 else np.array([1.,0,0])); u=np.cross(f,s); w=r.uniform(.95,1.5)
        P=np.array([[c-s*w-u*w,c+s*w-u*w],[c-s*w+u*w,c+s*w+u*w]]); o=4.*tint; grid(m,P,I['brake'],uv=np.array([[(o,0.),(o+3.,0.)],[(o,3.),(o+3.,3.)]]),smooth=False,rnd=float(np.clip(c[2]/top,.03,.97)),flip=True)
    return m
def turf(S,rel,sheets,low=.07):
    """ground between the tufts: [outline, size of a square, height over the land, material if not that of the grass]. Outlines of one kind become one sheet, cut exactly along its edge, whose squares share their corners and are counted from the border like those of the drawn land, so that no ridge of the land falls inside one. Where a hump stands up inside a large square its corners are lifted over it. The outer edge of all the sheets is closed down into the ground"""
    from shapely.geometry import Polygon,box as rect
    from shapely.ops import unary_union
    from shapely.prepared import prep
    from masonry import tri
    G=S.g('beds'); kind=lambda t:(t[1],t[2],t[3] if len(t)>3 else 'moorbed'); many=lambda g:[p for p in getattr(g,'geoms',[g]) if p.geom_type=='Polygon']; W=[]; R=rel.R; e_=R-1.2
    def z(x,y): X,Y=np.clip(x,-e_,e_),np.clip(y,-e_,e_); return 2*rel.at(X.ravel(),Y.ravel()).reshape(X.shape)-rel.at((2*X-x).ravel(),(2*Y-y).ravel()).reshape(X.shape)   # in the last metre rel.at leaves the drawn land, so the slope inside is carried on
    for cell,up,mat in sorted({kind(t) for t in sheets}):
        A=unary_union([Polygon(q).buffer(.03,join_style=2) for q,*t in sheets if kind((q,*t))==(cell,up,mat)]).intersection(rect(-R,-R,R,R)); W.append(A); P=prep(A); x0,y0,x1,y1=A.bounds; at={}; edge=set(); F=[]; C=[]; own=[]; no=lambda x,y:at.setdefault((round(float(x),2),round(float(y),2)),len(at))
        for i in range(int((x0+R)//cell),int(np.ceil((x1+R)/cell))):
            for j in range(int((y0+R)//cell),int(np.ceil((y1+R)/cell))):
                c=rect(i*cell-R,j*cell-R,(i+1)*cell-R,(j+1)*cell-R)
                if not P.intersects(c): continue
                C.append((i*cell-R,j*cell-R))
                if P.contains(c): n=[no((i+a)*cell-R,(j+b)*cell-R) for a,b in((0,0),(1,0),(1,1),(0,1))]; F.append(n); own.append(n); continue
                own.append([])
                for g in many(A.intersection(c)):
                    if g.area<1e-3: continue
                    V=np.array(g.exterior.coords)[:-1]; V=V if g.exterior.is_ccw else V[::-1]; T_,_=tri(V); n=[no(*v) for v in V]; edge.update(n); own[-1]+=n; F+=[[n[int(k)] for k in (t if np.cross(V[t[1]]-V[t[0]],V[t[2]]-V[t[0]])>0 else t[::-1])] for t in T_]
        V=np.array(list(at),float); u=np.full(len(V),up); u[[i for i in edge if np.abs(V[i]).max()<e_]]=low; C=np.array(C); t=np.linspace(0,1,int(round(cell))+1); a,b=[g.ravel() for g in np.meshgrid(t,t)]; B=np.stack([(1-a)*(1-b),a*(1-b),a*b,(1-a)*b]); e=(z(C[:,:1]+a*cell,C[:,1:]+b*cell)-z(C[:,:1]+np.array([0,1,1,0])*cell,C[:,1:]+np.array([0,0,1,1])*cell)@B).max(1).clip(0,.15*cell)
        if cell>2: k=np.zeros(len(V)); [np.maximum.at(k,np.array(n),h) for n,h in zip(own,e) if n]; u+=k
        m=M(); m.add(np.c_[V,z(V[:,0],V[:,1])+u],[f for f in F if len(set(f))==len(f)],None,I[mat],.3,True); G.merge(m,np.eye(4))
    m=M()
    for g in many(unary_union(W)):
        for o in (g.exterior,*g.interiors):
            if o.length<3: continue
            V=np.array(o.simplify(.1).segmentize(4.).coords); V=V if (o is g.exterior)==o.is_ccw else V[::-1]; n=len(V); T_=np.c_[V,z(V[:,0],V[:,1])+low]; m.add(np.r_[T_,T_-[0,0,.35]],[[n+k,n+k+1,k+1,k] for k in range(n-1)],None,I['moorbed'],.3)
    G.merge(m,np.eye(4))
def field(S,rel,gr,R,near,far,brake=None,paths=(),seed=9,eye=None,under=()):
    """silver grass over the open slopes. near, far: [outlines, square metres for one tuft], brake: the same for bushes; nothing grows within the given distance of a path: [line, metres]. eye: where the opening view stands; the rows are listed from its side of the moor, so that those in front are drawn first and hide the rest. under: the ground between them, as turf takes it"""
    if under: turf(S,rel,under)
    r=np.random.default_rng(seed); f=gr.f; px=lambda q:np.round(np.c_[np.asarray(q,float)[:,0]+R,R-np.asarray(q,float)[:,1]]*f*16).astype(np.int32); cut=np.zeros((gr.hi,gr.hi),np.uint8); n_=0
    for l,w in paths: cv2.polylines(cut,[px(l)],False,1,max(1,int(round(2*w*f))),cv2.LINE_8,4)
    for name,(rings,each),m in zip(('leafmoor','leafmoorw','leafbrake'),(near,far)+((brake,) if brake else ()),tufts()+[None]):
        z_=np.zeros_like(cut); [cv2.fillPoly(z_,[px(q)],1,cv2.LINE_8,4) for q in rings]; ok=(z_>0)&(cut==0)&(gr.M['road']==0)&(gr.M['paved']==0)&(gr.M['lane']==0); e=float(each)**.5; k=int(R/e); X,Y=np.meshgrid(np.arange(-k,k+1)*e,np.arange(-k,k+1)*e*1.0); X=(X+(np.arange(X.shape[0])%2)[:,None]*e*.5+r.uniform(-.34,.34,X.shape)*e).ravel(); Y=(Y+r.uniform(-.34,.34,Y.shape)*e).ravel(); i=((R-Y)*f).astype(int); j=((X+R)*f).astype(int); g=(i>=0)&(i<gr.hi)&(j>=0)&(j<gr.hi); g[g]=ok[i[g],j[g]]; X,Y=X[g],Y[g]; Z=rel.at(X,Y); s=.80+r.integers(0,7,len(X))*.0625; wood=name=='leafbrake'; w=r.choice([.82,1.04,1.24,1.46,1.74],len(X),p=[.18,.25,.28,.19,.10]) if wood else np.ones(len(X)); P_=[T((a,b,c),rz=q,s=(k_,k_,t*k_)) for a,b,c,q,t,k_ in zip(X,Y,Z,r.integers(0,24,len(X))*np.pi/12,s,w)]; v=r.choice(6,len(X),p=[.28,.25,.15,.17,.08,.07]) if wood else np.zeros(len(X),int)
        if eye and eye[1]>0: o_=np.argsort(-np.round(Y/e),kind='stable'); P_=[P_[i] for i in o_]; v=v[o_]
        for t in range(6 if wood else 1): S.lib[name+(str(t) if wood else '')]=('m',bushes(t) if wood else m); S.put(name+(str(t) if wood else ''),[p for p,q in zip(P_,v) if q==t])
        n_+=len(X); print(name,len(X))
    return n_
# ---------------------------------------------------------------- timber
def siding(g,W,poly,mat,step=.145,holes=(),r=None,lap=.012):
    """horizontal boards that fill an outline on the plane y=0 of W, each leaning out a little at its foot"""
    from shapely.geometry import Polygon,box as rect
    A=Polygon(poly).buffer(0)
    for q in holes: A=A.difference(rect(*q))
    x0,z0,x1,z1=A.bounds; r=r or np.random.default_rng(1)
    for i in range(int(np.ceil((z1-z0)/step))):
        a=z0+i*step; c=A.intersection(rect(x0-1,a+.006,x1+1,min(a+step,z1)))
        for p in getattr(c,'geoms',[c]):
            if p.geom_type!='Polygon' or p.area<.002: continue
            q=np.array(p.exterior.coords)[:-1]; q=q if area(q)>0 else q[::-1]; y=-lap*(1-(q[:,1]-a)/step)-.004; g.add(np.c_[q[:,0],y,q[:,1]]@W[:3,:3].T+W[:3,3],[list(range(len(q)))],[q],I[mat],float(r.uniform(.25,.75)))
def sheet(g,W,poly,mat,rnd=.5,y=0.,holes=()):
    """flat face with an outline on the plane y of W, seen from -Y"""
    from shapely.geometry import Polygon,box as rect
    from masonry import tri as cut
    A=Polygon(poly).buffer(0)
    for q in holes: A=A.difference(rect(*q))
    for p in getattr(A,'geoms',[A]):
        q=np.array(p.exterior.coords)[:-1]; q=q if area(q)>0 else q[::-1]; hs=[np.array(h.coords)[:-1] for h in p.interiors]
        if not hs and len(q)<5: g.add(np.c_[q[:,0],np.full(len(q),y),q[:,1]]@W[:3,:3].T+W[:3,3],[list(range(len(q)))],[q],I[mat],rnd); continue
        t,v=tri(q,hs); F=[[int(k) for k in (f if np.cross(v[f[1]]-v[f[0]],v[f[2]]-v[f[0]])>0 else f[::-1])] for f in t]; g.add(np.c_[v[:,0],np.full(len(v),y),v[:,1]]@W[:3,:3].T+W[:3,3],F,[v[f] for f in F],I[mat],rnd)
def dots(ring,seed,every=.34,gap=.10):
    """round holes of many sizes scattered over a panelled wall: x, z, radius"""
    x0,z0,x1,z1=ring; r=np.random.default_rng(seed); out=[]
    for _ in range(int((x1-x0)*(z1-z0)*26)):
        k=float(r.choice([.05,.07,.09,.12,.16,.20],p=[.22,.26,.22,.15,.09,.06])); p=np.array([r.uniform(x0+k+.05,x1-k-.05),r.uniform(z0+k+.05,z1-k-.05)])
        if all(np.hypot(*(p-q[:2]))>k+q[2]+gap*(.6+2.2*r.random()) for q in out): out.append((*p,k))
        if len(out)>(x1-x0)*(z1-z0)/every: break
    return out
def perforated(g,W,x0,x1,z0,z1,skip=(),seed=3,fine=True):
    """wall of tan sheets with dark round holes. skip: boxes x0, z0, x1, z1 left free"""
    sheet(g,W,[(x0,z0),(x1,z0),(x1,z1),(x0,z1)],'honeypanel',.5)
    for x,z,k in dots((x0,z0,x1,z1),seed,.30 if fine else .6):
        if any(a-k-.05<x<c+k+.05 and b-k-.05<z<d+k+.05 for a,b,c,d in skip): continue
        a=np.arange(12 if fine else 7)/(12 if fine else 7)*2*np.pi; q=np.c_[x+np.cos(a)*k,z+np.sin(a)*k]; P=np.c_[q[:,0],np.full(len(a),-.004),q[:,1]]; g.add(P@W[:3,:3].T+W[:3,3],[list(range(len(a)))],None,I['blackmetal'],.12)
        if fine: L=np.c_[x+np.cos(a)*k*.84-k*.10,np.full(len(a),-.006),z+np.sin(a)*k*.84-k*.12]; g.add(L@W[:3,:3].T+W[:3,3],[list(range(len(a)))],None,I['slatepaint'],.05)
    if fine:
        for x in np.arange(x0+2.42,x1-.3,2.42): box(g,(0,0,0),(.022,.008,z1-z0),0,I['timber'],.2,T=W@T((x,-.002,(z0+z1)/2)))
        for z in np.arange(z1-1.22,z0+.2,-1.22): box(g,(0,0,0),(x1-x0,.008,.022),0,I['timber'],.2,T=W@T(((x0+x1)/2,-.002,z)))
def glazed(g,W,x0,x1,z0,z1,n=2,mat='white',deep=.05,bar=.06):
    """window: panes behind a frame with upright bars"""
    sheet(g,W,[(x0,z0),(x1,z0),(x1,z1),(x0,z1)],'glass',.3,y=-.012)
    for x in np.linspace(x0,x1,n+1): box(g,(0,0,0),(bar,deep,z1-z0+bar),0,I[mat],.6,T=W@T((x,-deep/2,(z0+z1)/2)))
    for z in(z0,z1): box(g,(0,0,0),(x1-x0+bar,deep,bar),0,I[mat],.6,T=W@T(((x0+x1)/2,-deep/2,z)))
def soft(c):
    """strokes of a syllable, with the vowel that the shared alphabet lacks"""
    return [(.06+.50*a,.45+.55*b,.06+.50*p,.45+.55*q) for a,b,p,q in JAMO['ㅅ']]+[(0,.38,.62,.38),(.32,.38,.32,.02),(.86,1,.86,0)] if c=='쉬' else syllable(c)
def line_(g,W,text,x,z,e,gap=1.12,mat='edgewhite',t=.13,drop=0.):
    """one row of raised letters starting at x"""
    for i,c in enumerate(text):
        if c==' ': continue
        for s in soft(c):
            p,q=(np.array(s).reshape(2,2)-.5)*[e*.92,e]+[x+(i+.5)*e*gap,z-drop*i*e]; L=np.linalg.norm(q-p); u=(q-p)/L; box(g,(0,0,0),(L+t*e*.8,.045,t*e),0,I[mat],.6,T=W@frame(((p+q)[0]/2,-.03,(p+q)[1]/2),(u[0],0,u[1]),(0,1,0),(-u[1],0,u[0])))
# ---------------------------------------------------------------- rest house
def alpinerest(side=-1.2,back=1.9):
    """rest house of the saddle: a steep gable whose long slope runs down to the ground across the front of a flat-roofed box faced with perforated sheets, and a deck on posts beside it. side, back: height of the ground at the east end and behind the gable"""
    out=[]; X=lambda u:u-7.; Y=lambda v:6.2-v
    for fine in(0,1):
        S=H.Scene(); g=S.g('b'); r=np.random.default_rng(7); ap=np.array([4.6,8.1]); w_=np.array([.55,2.55]); e_=np.array([13.62,.18]); uf=9.0; zf=4.32   # apex, foot of the short slope, foot of the long one, where that meets the flat roof
        F=T((X(0),Y(11.5),0)); B=frame((X(0),Y(.75),0),(-1.,0,0),(0,-1.,0),(0,0,1.)); mb=lambda q:[(-x,z) for x,z in q]; rise=lambda u:np.interp(u,[w_[0],ap[0],e_[0]],[w_[1],ap[1],e_[1]]); t=.36
        # slopes: outer face, white underside, thick white edge
        def slope(a,b,v0,v1,mat='leadroof',under=True):
            a,b=np.asarray(a,float),np.asarray(b,float); d=(b-a)/np.linalg.norm(b-a); n=np.array([-d[1],d[0]]); n=n if n[1]>0 else -n; f=lambda p,v:(X(p[0]),Y(v),p[1]); hi=[f(a+n*t,v0),f(b+n*t,v0),f(b+n*t,v1),f(a+n*t,v1)]; flip=np.cross(np.subtract(hi[1],hi[0]),np.subtract(hi[3],hi[0]))[2]<0; g.add(hi,[[3,2,1,0] if flip else [0,1,2,3]],None,I[mat],.5); lo=[f(a,v0),f(b,v0),f(b,v1),f(a,v1)]; under and g.add(lo,[[0,1,2,3] if flip else [3,2,1,0]],None,I['cleanwhite'],.35)
            L=np.linalg.norm(b-a)
            for v,s in((v0,-1),(v1,1)):   # edge boards
                P=[f(a+n*(t-.02),v),f(b+n*(t-.02),v),f(b-n*.10,v),f(a-n*.10,v)]; P=[np.add(p,(0,-s*.02,0)) for p in P]; k=np.cross(P[1]-P[0],P[3]-P[0])[1]; g.add(P,[[0,1,2,3] if k*(-s)>0 else [3,2,1,0]],None,I['cleanwhite'],.7); C=[f((a+b)/2+n*(t+.01),v)]; u3=np.array([d[0],0,d[1]]); n3=np.array([n[0],0,n[1]]); box(g,(0,0,0),(L,.10,.07),0,I['roofbrown'],.2,T=frame(C[0],u3,np.cross(n3,u3),n3))
            if fine or v1-v0>3:   # seams of the roofing sheets
                u3=np.array([d[0],0,d[1]]); n3=np.array([n[0],0,n[1]]); y3=np.cross(n3,u3)
                for v in np.arange(v0+1.2,v1-.3,2.35 if v1-v0>3 else 9.): box(g,(0,0,0),(L,.06,.03),0,I['blackmetal'],.6,T=frame(f((a+b)/2+n*(t+.012),v),u3,y3,n3))
                if v1-v0>3 and fine:
                    for k in np.arange(1.15,L-.2,1.15): box(g,(0,0,0),(.022,v1-v0,.018),0,I['blackmetal'],.4,T=frame(f(a+d*k+n*(t+.008),(v0+v1)/2),u3,y3,n3))
        slope(ap,w_,0.,12.75,'roofbrown'); slope(ap,(uf,rise(uf)),0.,12.75); slope((uf,rise(uf)),e_,11.75,12.75); slope((uf,rise(uf)),(e_[0]+1.2,e_[1]+(e_[1]-ap[1])/(e_[0]-ap[0])*1.2),0.,.95)
        nn=[]
        for q in(w_,(uf,rise(uf))): d=(np.asarray(q,float)-ap)/np.linalg.norm(np.asarray(q,float)-ap); n=np.array([-d[1],d[0]]); n=n if n[1]>0 else -n; nn.append((ap+n*t,d))
        (p0,d0),(p1,d1)=nn; k=np.linalg.solve(np.array([d0,-d1]).T,p1-p0)[0]; top_=p0+d0*k   # the two slopes meet in a point above the wall
        for v,s_ in((0.,1),(12.75,-1)): q=np.array([ap-[0,.13],p0,top_,p1]); P=[(X(a),Y(v)-(-s_)*.02*1.,b) for a,b in q]; g.add(P,[[0,1,2,3] if np.cross(np.subtract(P[1],P[0]),np.subtract(P[2],P[0]))[1]*s_>0 else [3,2,1,0]],None,I['cleanwhite'],.7)
        for a_,b_ in((p0,top_),(top_,p1)): P=[(X(a_[0]),Y(0),a_[1]),(X(b_[0]),Y(0),b_[1]),(X(b_[0]),Y(12.75),b_[1]),(X(a_[0]),Y(12.75),a_[1])]; g.add(P,[[0,1,2,3] if np.cross(np.subtract(P[1],P[0]),np.subtract(P[2],P[0]))[2]>0 else [3,2,1,0]],None,I['roofbrown'],.5)
        box(g,(X(top_[0]),Y(6.375),top_[1]+.01),(.26,12.85,.08),0,I['roofbrown'],.4)
        # front gable: boarded middle, entrance recess to its left, a low wall under the eave
        top=lambda u:float(rise(u))-.02; mid=[(4.07,0),(7.82,0),(7.82,top(7.82)),(4.6,top(4.6)),(4.07,top(4.07))]; win=(4.62,1.18,7.48,1.98); fill=(lambda W,q,h=(): siding(g,W,q,'umber',holes=h,r=r)) if fine else (lambda W,q,h=(): sheet(g,W,q,'umber',.5,holes=h))
        sheet(g,F,mid,'umber',.2,y=.01,holes=[win]); fine and fill(F,mid,[win]); low=[(.85,0),(2.05,0),(2.05,top(2.05)),(.85,top(.85))]; sheet(g,F,low,'umber',.2,y=.01); fine and fill(F,low)
        for W,u in((frame((X(4.07),Y(9.2),0),(0,-1.,0),(1.,0,0),(0,0,1.)),4.07),(frame((X(2.05),Y(11.5),0),(0,1.,0),(-1.,0,0),(0,0,1.)),2.05)): sheet(g,W,[(0,0),(2.3,0),(2.3,top(u)),(0,top(u))],'umber',.3,y=.01); fine and fill(W,[(0,0),(2.3,0),(2.3,min(3.4,top(u))),(0,min(3.4,top(u)))])
        D=T((X(0),Y(9.2),0)); sheet(g,D,[(2.05,0),(4.07,0),(4.07,top(4.07)),(2.05,top(2.05))],'umber',.15); fine and fill(D,[(2.05,0),(4.07,0),(4.07,3.4),(2.05,3.4)]); box(g,(X(3.06),Y(11.42),3.56),(2.02,.12,.36),0,I['umber'],.7); box(g,(X(3.06),Y(10.4),3.42),(2.02,2.2,.06),0,I['umber'],.3); box(g,(X(3.06),Y(10.5),.11),(2.0,2.5,.22),0,I['greypaver'],.5)
        box(g,(X(2.62),Y(9.24),1.25),(.90,.06,2.06),0,I['slate'],.2); fine and (box(g,(X(2.62),Y(9.27),2.31),(1.02,.05,.07),0,I['blackmetal'],.4),box(g,(X(2.95),Y(9.30),1.22),(.04,.05,.30),0,I['zincsteel'],.7),box(g,(X(3.06),Y(10.9),3.36),(.30,.30,.06),0,I['cleanwhite'],.7))
        glazed(g,F@T((0,.05,0)),4.62,7.48,1.18,1.98,1,'white',.10,.07); [box(g,(X(u),Y(11.52),1.58),(.07,.08,.80),0,I['white'],.7) for u in(5.28,6.86)]; box(g,(X(6.05),Y(11.66),1.10),(3.05,.36,.07),0,I['sheetgrey'],.6)
        if fine: line_(g,F,'영남알프스',4.62,4.72,.27); line_(g,F,'바람도 쉬어가는',4.62,4.22,.20); [box(g,(X(u),Y(11.6),z),(.14,.22,.12),0,I['cleanwhite'],.6) for u,z in((2.2,3.2),(1.6,2.4))]
        line_(g,F,'간월재휴게소',5.20,3.66,.40,1.08,t=.15)
        # vestibule of glass in front of the door
        vx0,vx1,vy=7.86,10.55,12.55; W=T((X(0),Y(vy),.30)); glazed(g,W,vx0,vx1,0.05,2.25,4 if fine else 2,'blackmetal',.06,.07); glazed(g,frame((X(vx0),Y(10.75),.30),(0,-1.,0),(1.,0,0),(0,0,1.)),0.,1.8,.05,2.25,1,'blackmetal',.05,.06); glazed(g,frame((X(vx1),Y(vy),.30),(0,1.,0),(-1.,0,0),(0,0,1.)),0.,1.8,.05,2.25,1,'blackmetal',.05,.06); box(g,(X((vx0+vx1)/2),Y(vy-.7),2.66),(vx1-vx0+.22,1.62,.16),0,I['cleanwhite'],.6); fine and [box(g,(X(u),Y(vy+.05),1.35),(.05,.06,.55),0,I['zincsteel'],.6) for u in(9.1,9.32)]
        # flat-roofed box
        a0,a1,v0,v1=7.82,16.1,1.1,10.75; W=T((X(0),Y(v1),0)); sk=[(8.2,-2,10.3,2.6),(11.3,1.10,13.55,2.62)]; perforated(g,W,a0,a1,side-.6,zf-.12,sk,3,fine); glazed(g,W,11.35,13.5,1.15,2.55,2,'white',.07,.08); fine and box(g,(X(10.9),Y(v1+.05),1.1),(.34,.12,.5),0,I['postred'],.5)
        W=frame((X(a1),Y(v1),0),(0,1.,0),(-1.,0,0),(0,0,1.)); perforated(g,W,0.,v1-v0,side-1.4,zf-.12,[(3.2,1.0,6.6,2.5)],5,fine); glazed(g,W,3.3,6.5,1.05,2.45,3,'white',.07,.08)
        W=frame((X(a1),Y(v0),0),(-1.,0,0),(0,-1.,0),(0,0,1.)); perforated(g,W,0.,a1-7.2,side-1.6,zf-.12,[(1.3,.62,4.5,1.78)],8,fine); glazed(g,W,1.4,4.4,.70,1.70,3,'white',.07,.07); fine and box(g,(X(14.9),Y(v0-.35),side+.5),(.95,.45,1.0),0,I['cleanwhite'],.5)
        box(g,(X((uf+a1)/2-.05),Y((v0+v1)/2),zf-.09),(a1-uf+.25,v1-v0+.24,.18),0,I['honeyroof'],.55); [box(g,(X(u),Y((v0+v1)/2),zf+.012),(.05,v1-v0+.2,.02),0,I['umber'],.6) for u in np.arange(uf+2.1,a1-.5,2.4)]; [box(g,(X((uf+a1)/2),Y(v),zf+.012),(a1-uf,.05,.02),0,I['umber'],.6) for v in np.arange(v0+2.4,v1-.5,2.4)]
        # back gable, half sunk in the slope
        q=[(1.0,back-1.6),(9.55,side-1.4),(9.55,top(9.55)),(4.6,top(4.6)),(1.0,top(1.0))]; ws=[(-4.1,2.3,-3.1,2.96),(-6.9,2.3,-5.87,2.96)]; sheet(g,B,mb(q),'duskpaint',.25,y=.01,holes=ws); fine and siding(g,B,mb(q),'duskpaint',holes=ws,r=r); [glazed(g,B@T((0,.04,0)),*w[::2],*w[1::2],3 if fine else 1,'white',.06,.06) for w in ws]
        line_(g,B,'간월재 휴게소',-6.0,5.8,.34,1.02,t=.15); box(g,(X(1.35),Y(.45),2.75),(.85,.34,.62),0,I['cleanwhite'],.5)
        W=frame((X(1.0),Y(0),0),(0,-1.,0),(1.,0,0),(0,0,1.)); q=[(.75,-.4),(11.5,-.4),(11.5,top(1.0)),(.75,top(1.0))]; sheet(g,W,q,'umber',.3)
        out.append(S)
    return out[0],out[1],[pt('alpineroof',X(2.4),Y(11.),6.2,(-.7,-.7,.4)),pt('restwindow',X(6.),Y(11.8),1.6),pt('dotpanel',X(14.6),Y(10.8),2.6)]

def planks(g,ring,zf,along=0.,mat='deckwood',width=.145,piece=3.6,r=None,gap=.008):
    """deck of narrow boards cut to an outline. along: heading of the boards in degrees, zf(x,y): height"""
    from shapely.geometry import Polygon,box as rect
    from shapely import affinity
    A=affinity.rotate(Polygon(ring).buffer(0),-along,origin=(0,0)); c,s=np.cos(np.radians(along)),np.sin(np.radians(along)); x0,y0,x1,y1=A.bounds; r=r or np.random.default_rng(2)
    for i in range(int(np.ceil((y1-y0)/width))):
        o=r.uniform(0,piece); x=x0-o
        while x<x1:
            p=A.intersection(rect(x+gap/2,y0+i*width+gap/2,x+piece-gap/2,y0+(i+1)*width-gap/2)); x+=piece
            for q in getattr(p,'geoms',[p]):
                if q.geom_type!='Polygon' or q.area<.01: continue
                q=np.array(q.exterior.coords)[:-1]; q=q if area(q)>0 else q[::-1]; w=np.c_[q[:,0]*c-q[:,1]*s,q[:,0]*s+q[:,1]*c]; g.add(np.c_[w,zf(w[:,0],w[:,1])],[list(range(len(q)))],[q],I[mat],float(r.uniform(.15,.9)))
def skirt(g,line,zf,drop,mat='deckwood',boards=1,closed=True,r=None):
    """boarded side under the edge of a deck, walked with the deck on the left"""
    q=np.asarray(line,float); n=len(q); r=r or np.random.default_rng(3)
    for a,b in [(q[i],q[(i+1)%n]) for i in range(n if closed else n-1)]:
        L=np.linalg.norm(b-a)
        if L<.05: continue
        za,zb=float(zf(*a)),float(zf(*b))
        for k in range(boards): u,v=drop*k/boards,drop*(k+1)/boards-.012*(boards>1); g.add([(*a,za-v),(*b,zb-v),(*b,zb-u),(*a,za-u)],[[0,1,2,3]],[[(0,0),(L,0),(L,v-u),(0,v-u)]],I[mat],float(r.uniform(.2,.6)))
def posts(S,name,P,w,top,foot,mat):
    """square posts at P (x, y, height of the deck, heading), from foot below the deck to top above it"""
    a=M(); box(a,(0,0,(top-foot)/2),(w,w,top+foot),0,I[mat],.45); top>.3 and box(a,(0,0,top+.02),(w*.72,w*.72,.04),0,I[mat],.7); S.lib[name]=('m',a); S.put(name,[T((x,y,z),rz=t) for x,y,z,t in P])
def rails(S,g,rows,h=1.12,every=2.,bars=(.98,.56),mat='brownrail',name='mpost',w=.12,foot=.35,size=(.045,.115),off=.075):
    """fence of squared posts with two flat rails screwed to their inner faces. rows: lines of x, y, z with the walk on the left"""
    X=[]
    for l in rows:
        l=np.asarray(l,float); d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(l[:,:2],axis=0),axis=1))]
        for i in range(len(l)-1):
            L=d[i+1]-d[i]; n=max(1,int(round(L/every))); P=l[i]+(l[i+1]-l[i])*np.linspace(0,1,n+1)[:,None]; t=(l[i+1]-l[i])/max(np.linalg.norm(l[i+1]-l[i]),1e-6); a=float(np.arctan2(t[1],t[0])); X+=[(*p,a) for p in (P if i==len(l)-2 else P[:-1])]; v=np.array([-np.sin(a),np.cos(a),0]); m=(l[i]+l[i+1])/2; K=np.linalg.norm(l[i+1]-l[i])
            for k in bars: box(g,(0,0,0),(K+.06,size[0],size[1]),0,I[mat],.6,T=frame(m+v*off+[0,0,k],t,v,np.cross(t,v)))
    posts(S,name,X,w,h,foot,mat)
def restdeck(low=-2.3):
    """deck of the rest house: a landing in front of the glass door, a terrace on posts beside the box with a row of tables, steps down to the paving. Shares its axes with the rest house"""
    out=[]; loc=lambda q:[(u-7.,6.2-v) for u,v in q]; z=lambda x,y:np.full(np.shape(x),.15)
    ring=loc([(7.2,10.8),(7.3,14.4),(15.6,14.6),(17.5,17.4),(20.5,17.4),(20.5,-1.1),(16.15,-1.2),(16.15,10.8)]); f=np.array(ring)
    for fine in(0,1):
        S=H.Scene(); g=S.g('b')
        if fine: planks(g,ring,z,0.,'umber',.145,3.2)
        sheet_=np.array(ring); t,v=tri(sheet_ if area(sheet_)>0 else sheet_[::-1]); g.add(np.c_[v,np.full(len(v),.15-.03*fine)],[[int(k) for k in (q if np.cross(v[q[1]]-v[q[0]],v[q[2]]-v[q[0]])>0 else q[::-1])] for q in t],None,I['umber'],.3 if fine else .6)
        e=loc([(7.2,10.8),(7.3,14.4),(15.6,14.6),(17.5,17.4),(20.5,17.4),(20.5,-1.1),(16.15,-1.2)]); skirt(g,e,z,1.15,'umber',7 if fine else 1,False)
        fence=np.array([(*p,.15) for p in loc([(11.3,14.52),(15.6,14.6),(17.5,17.36),(20.44,17.36),(20.44,-1.04),(16.2,-1.14)])]); d=0
        for a,b in zip(fence[:-1],fence[1:]):
            L=np.linalg.norm(b-a); t_=(b-a)/L; n=max(1,int(round(L/1.9))); v_=np.array([-t_[1],t_[0],0]); W=frame(a,t_,v_,(0,0,1.))
            for i in range(n+1): box(g,(0,0,0),(.10,.10,1.12),0,I['umber'],.5,T=W@T((L*i/n,0,.54)))
            for k,s in((1.10,.07),(.12,.05),(.92,.045)): box(g,(0,0,0),(L,.08,s),0,I['umber'],.6,T=W@T((L/2,0,k)))
            if fine: [box(g,(0,0,0),(.035,.035,.82),0,I['umber'],.55,T=W@T((x,0,.52))) for x in np.arange(.2,L-.1,.24)]
        for i in range(5): u0,u1,v=8.2,11.2,14.45+.33*i; box(g,((u0+u1)/2-7,6.2-v-.165,.0-.17*i-.03),(u1-u0,.33,.06),0,I['umber'],.75); box(g,((u0+u1)/2-7,6.2-v-.32,-.17*i-.12),(u1-u0,.02,.17),0,I['umber'],.35)
        for i in range(2): box(g,(7.05-7+i*.0,6.2-12.6,.02-.0*i),(.5,3.6,.16),0,I['umber'],.6) if i==0 else None
        P=[(u-7.,6.2-v,.15) for u,v in((18.9,.6),(18.9,2.9),(18.9,5.2),(18.9,7.5),(18.9,9.8),(18.9,12.1),(18.7,14.6))]; long_table(S,[(x,y,a,0.) for x,y,a in P],fine); X=[(x,y,.0,0.) for x,y in loc([(20.3,17.2),(20.3,12.6),(20.3,8.),(20.3,3.4),(20.3,-.9),(16.4,-1.),(17.6,17.2)])]; posts(S,'under',X,.20,0.,-low,'umber')
        out.append(S)
    return out[0],out[1],[]
# ---------------------------------------------------------------- tables and benches
def long_table(S,at,fine):
    """square-cut picnic table with a bench on either side: x, y, z, heading in radians"""
    a=M()
    for y,w,z,n in((0,.74,.74,5),(-.62,.30,.44,2),(.62,.30,.44,2)): [box(a,(0,y-w/2+w*(i+.5)/n,z),(1.7,w/n-.012*fine,.045),0,I['brownrail'],.35+.08*i) for i in range(n)] if fine else box(a,(0,y,z),(1.7,w,.05),0,I['brownrail'],.5)
    for x in(-.62,.62): box(a,(x,0,.40),(.08,1.36,.09),0,I['brownrail'],.3); box(a,(x,0,.70),(.08,.70,.07),0,I['brownrail'],.3); [box(a,(0,0,0),(.09,.07,.86),0,I['brownrail'],.35,T=T((x,s*.42,.36),rx=s*.42)) for s in(-1,1)]
    S.lib['ltab']=('m',a); S.put('ltab',[T((x,y,z),rz=t) for x,y,z,t in at])
def round_tables(at):
    """round tables of heavy dark timber with four curved benches on splayed legs: x, y, z, heading in degrees"""
    out=[]
    for fine in(0,1):
        S=H.Scene(); a=M(); n=24 if fine else 12; r=.72; t=np.arange(n)/n*2*np.pi
        a.add(np.c_[np.cos(t)*r,np.sin(t)*r,np.full(n,.76)],[list(range(n))],[np.c_[np.cos(t)*r,np.sin(t)*r]],I['brownrail'],.55); q=np.linspace(0,2*np.pi,n+1); grid(a,np.stack([np.c_[np.cos(q)*r,np.sin(q)*r,np.full(n+1,z)] for z in(.69,.76)]),I['brownrail'],smooth=False,rnd=.3)
        if fine: [box(a,(0,y,.7615),(2*np.sqrt(r*r-y*y)-.02,.012,.003),0,I['blackmetal'],.2) for y in np.arange(-.54,.6,.18)]
        for i in range(4):
            c=np.pi/4+i*np.pi/2; W=T(rz=c); [box(a,(0,0,0),(.09,.11,.80),0,I['brownrail'],.4,T=W@T((.46,s*.16,.36),ry=.36)) for s in(0,)]; box(a,(0,0,0),(.66,.08,.09),0,I['brownrail'],.35,T=W@T((.86,0,.33)))
            b=np.linspace(-.52,.52,7 if fine else 4)+c; A=[np.c_[np.cos(b)*k,np.sin(b)*k] for k in(.98,1.34)]; m=len(b); hi=np.r_[np.c_[A[0],np.full(m,.44)],np.c_[A[1],np.full(m,.44)]]; lo=hi-[0,0,.07]; F=[[j,m+j,m+j+1,j+1] for j in range(m-1)]; a.add(hi,F,[hi[f][:,:2] for f in F],I['brownrail'],.6); a.add(np.r_[hi,lo],[[m+j,2*m+m+j,2*m+m+j+1,m+j+1] for j in range(m-1)]+[[j+1,2*m+j+1,2*m+j,j] for j in range(m-1)]+[[0,2*m,3*m,m],[2*m-1,4*m-1,3*m-1,m-1]],None,I['brownrail'],.35); [box(a,(np.cos(b[k])*1.16,np.sin(b[k])*1.16,.19),(.08,.08,.40),0,I['brownrail'],.35) for k in(1,-2)]
        S.lib['rtab']=('m',a); S.put('rtab',[T((x,y,z),rz=np.radians(k)) for x,y,z,k in at]); out.append(S)
    return out[0],out[1],[]
def benches(at):
    """low timber benches: x, y, z, heading in degrees"""
    S=H.Scene(); a=M(); [box(a,(0,y,.42),(1.5,.125,.05),0,I['agedwood'],.4+.2*i) for i,y in enumerate((-.135,0,.135))]; [box(a,(x,0,.20),(.09,.36,.40),0,I['agedwood'],.3) for x in(-.58,.58)]; S.lib['bench']=('m',a); S.put('bench',[T((x,y,z),rz=np.radians(k)) for x,y,z,k in at]); return S,None,[]
# ---------------------------------------------------------------- decks and walks
def plaza(ring,slope,along,fences=(),steps=(),drop=1.1,ground=LAY0):
    """broad timber deck. ring: outline anticlockwise, slope: height at the origin and its change per metre along x and y, along: heading of the boards, fences: lines on it with the deck on the left, steps: flights at an edge [x0, y0, x1, y1 of the top nosing with the deck on the left, number, tread, riser]"""
    out=[]; zf=lambda x,y:slope[0]+slope[1]*np.asarray(x,float)+slope[2]*np.asarray(y,float); q=np.asarray(ring,float); q=q if area(q)>0 else q[::-1]
    for fine in(0,1):
        S=H.Scene(); g=S.g('b')
        if fine: planks(g,q,zf,along)
        t,v=tri(q); z=zf(v[:,0],v[:,1]); g.add(np.c_[v,z-.03*fine],[[int(k) for k in (f if np.cross(v[f[1]]-v[f[0]],v[f[2]]-v[f[0]])>0 else f[::-1])] for f in t],None,I['deckwood'],.25 if fine else .5); skirt(g,q,zf,drop,'deckwood',6 if fine else 1)
        rails(S,g,[[(x,y,float(zf(x,y))) for x,y in l] for l in fences],name='dpost')
        for x0,y0,x1,y1,n,tr,ri in steps:
            a,b=np.array([x0,y0]),np.array([x1,y1]); L=np.linalg.norm(b-a); d=(b-a)/L; o=np.array([d[1],-d[0]]); z=float(zf(*((a+b)/2)))
            for i in range(n): c=(a+b)/2+o*tr*(i+.5); W=frame((*c,z-ri*(i+1)),(*d,0),(-o[0],-o[1],0),(0,0,1.)); [box(g,(0,0,0),(L,tr/2-.01,.05),0,I['deckwood'],.45+.2*k,T=W@T((0,(.25-.5*k)*tr,-.025))) for k in(0,1)]; box(g,(0,0,0),(L,.03,ri),0,I['umber'],.35,T=W@T((0,tr/2-.02,ri/2-.02)))
            for s in(a,b): c=s+o*tr*n/2; box(g,(0,0,0),(.06,tr*n,.30),0,I['deckwood'],.35,T=frame((*c,z-ri*(n+1)/2-.10),(*d,0),unit(np.array([-o[0]*tr*n,-o[1]*tr*n,ri*n])),unit(np.cross((*d,0),np.array([-o[0]*tr*n,-o[1]*tr*n,ri*n])))))
        out.append(S)
    return out[0],out[1],[]
def decktrail(rows,ground=LAY0,w=1.7,up=.30,fence=(1,1),tie=()):
    """narrow timber walks laid over the moor, with a fence on both sides. tie: heights given for the first and last point of each walk, or null"""
    from scipy.ndimage import gaussian_filter1d
    out=[]; zg=lay(ground)
    for fine in(0,1):
        S=H.Scene(); g=S.g('b'); r=np.random.default_rng(6); F=[]
        for j,l in enumerate(rows):
            s,C,d,N=run(l,.153); z=np.max([zg(*(C[:,:2]+N[:,:2]*w/2*k).T) for k in(-1,0,1)],0); z=np.maximum(gaussian_filter1d(z,14,mode='nearest'),z-.18)+up; k=np.linspace(0,1,len(z)); a,b=(tie[j] if j<len(tie) else (None,None)); D=s if np.ndim(s) else np.arange(len(z))*.153
            for e,t in((a,D),(b,D[-1]-D)): z=z if e is None else z+(e-(z[0] if t is D else z[-1]))*np.clip(1-t/6.,0,1)**1.5
            C=np.c_[C[:,:2],z]; n=np.c_[N[:,:2],np.zeros(len(N))]; dd=np.gradient(C,axis=0); dd/=np.linalg.norm(dd,axis=1)[:,None]; h=.0725
            if fine:
                for c,m_,t in zip(C,n,dd): t2=np.array([t[0],t[1],0])/max(np.hypot(t[0],t[1]),1e-6); A,B=c+m_*w/2,c-m_*w/2; q=[B-t2*h,B+t2*h,A+t2*h,A-t2*h]; g.add(q,[[0,1,2,3]],[[(0,0),(0,.145),(w,.145),(w,0)]],I['deckwood'],float(r.uniform(.15,.9)))
            K=np.unique(np.r_[np.arange(0,len(C),13),len(C)-1]); E=[C[K]+n[K]*w/2,C[K]-n[K]*w/2]; grid(g,np.stack([E[1],E[0]],0)-[0,0,.03*fine],I['deckwood'],smooth=False,rnd=.5 if not fine else .2)
            for e,sg in((E[0],1),(E[1],-1)): P=np.stack([e-[0,0,.24],e] if sg>0 else [e,e-[0,0,.24]]); grid(g,P,I['deckwood'],smooth=False,rnd=.3); F+=[(p-[0,0,.2]) for p in e]
            s_=[E[0][::-1],E[1]]; rails(S,g,[e for e,on in zip(s_,fence) if on],name=f'bpost{j}')
        a=M(); box(a,(0,0,-.35),(.12,.12,.9),0,I['deckwood'],.2); S.lib['stilt']=('m',a); S.put('stilt',[T(tuple(p)) for p in F]); out.append(S)
    return out[0],out[1],[]
def sleepers(rows,ground=LAY0,w=2.2,tread=.98,seed=8,mat='agedgrey',miss=.0):
    """hillside path in broad steps, each a few weathered planks behind a riser, laid a little askew on trodden soil"""
    from cape import lay as l_
    out=[]; zg=l_(ground)
    for fine in(0,1):
        S=H.Scene(); g=S.g('b'); r=np.random.default_rng(seed)
        for l in rows:
            s,C,d,N=run(l,.5); D=np.r_[0,np.cumsum(np.linalg.norm(np.diff(C[:,:2],axis=0),axis=1))]; at=lambda v:np.array([np.interp(v,D,C[:,0]),np.interp(v,D,C[:,1])]); v=0.
            while v<D[-1]-tread:
                a,b=at(v),at(v+tread); t=(b-a)/max(np.linalg.norm(b-a),1e-6); za,zb=float(zg(*a)),float(zg(*b)); steep=(zb-za)/tread; n_=np.array([-t[1],t[0]])*w*.47; side=[max(float(zg(*(a+e*n_))),float(zg(*(b+e*n_)))) for e in(-1,1)]; z=max(za,zb,*side)+.03 if max(abs(steep),abs(side[1]-side[0])/w)>.12 else (za+zb)/2+.05; k=r.normal()*.05; o=np.array([t[0]*np.cos(k)-t[1]*np.sin(k),t[0]*np.sin(k)+t[1]*np.cos(k)]); W=frame((*((a+b)/2),z),(o[1],-o[0],0),(*o,0),(0,0,1.)); v+=tread
                if r.random()<miss: continue
                m=5 if fine else 1; e=tread/m
                for i in range(m): L=w*r.uniform(.94,1.04) if fine else w; box(g,(0,0,0),(L,e-(.03 if fine else .06),.05),0,I[mat],float(r.uniform(.15,.95)) if fine else .5,T=W@T((r.normal()*.03*fine,-tread/2+e*(i+.5),0),rz=r.normal()*.006*fine))
                if abs(steep)>.12: h=abs(steep)*tread+.05; y=(-1 if steep>0 else 1)*(tread/2-.03); box(g,(0,0,0),(w,.07,h),0,I[mat],.3,T=W@T((0,y,-h/2)))
                for e,q in zip((1,-1),side if fine else ()):   # boards along the side where the ground falls away
                    if z-q>.16: box(g,(0,0,0),(.06,tread,z-q+.22),0,I[mat],.25,T=W@T((e*(w/2-.04),0,-(z-q+.22)/2)))
        out.append(S)
    return out[0],out[1],[]
# ---------------------------------------------------------------- stones
def stonecairn(r=3.1,h=6.1,text='간월재'):
    """tall round cairn of rough stones laid in uneven courses, with a small upright stone on its top and a white name stone set in its foot"""
    from scipy.spatial import Voronoi
    from shapely.geometry import Polygon,box as rect
    out=[]; PZ=np.array([0,.25,.5,.75,.88,.96,1.]); PR=np.array([1.,.88,.74,.565,.42,.28,.08])*r; rad=lambda z:np.interp(z/h,PZ,PR)
    for fine in(0,1):
        S=H.Scene(); g=S.g('b'); q=np.random.default_rng(12); a_,b_=(.36,.145) if fine else (.72,.30); s=np.linspace(0,h,60); arc=np.r_[0,np.cumsum(np.hypot(np.diff(s),np.diff(rad(s))))]; zz=lambda t:np.interp(t,arc,s); P=[]; W_=2*np.pi*r
        for j in range(-1,int(arc[-1]/b_)+2):
            t=(j+.5)*b_; n=max(6,int(round(2*np.pi*rad(np.clip(zz(t),0,h*.985))/a_))); P+=[((i+.5*(j%2)+q.uniform(-.34,.34))/n*W_,t+q.uniform(-.22,.22)*b_) for i in range(n)]
        P=np.array(P); m=len(P); V=Voronoi(np.r_[P,P-[W_,0],P+[W_,0]]); lim=rect(-W_,-.02,2*W_,arc[-1]); grid(g,np.array([[(np.cos(u)*max(rad(z)-.10,.02),np.sin(u)*max(rad(z)-.10,.02),z) for u in np.linspace(0,2*np.pi,33)] for z in np.linspace(-.6,h-.03,14)]),I['stone'],smooth=True,rnd=.02,flip=True); mats=('limestone','limestone','limestone','greypaver','oldgranite','concrete')
        for i in range(m):
            c=V.regions[V.point_region[i]]
            if -1 in c or not c: continue
            z0=zz(P[i,1]); k0=max(rad(z0),.25)/r; p=Polygon(V.vertices[c]).intersection(lim)
            if p.is_empty: continue
            p=np.array(Polygon(np.array(p.exterior.coords)*[k0,1.]).buffer(-.013 if fine else -.02).simplify(.03).exterior.coords)[:-1] if p.geom_type=='Polygon' else []
            if len(p)<3: continue
            p=p if area(p)>0 else p[::-1]; m_=p.mean(0); push=q.uniform(-.035,.05); f=lambda q_,d: np.stack([np.cos(q_[:,0]/k0/r)*(rad(zz(q_[:,1]))+d),np.sin(q_[:,0]/k0/r)*(rad(zz(q_[:,1]))+d),zz(q_[:,1])],1); mt=I[mats[int(q.integers(len(mats)))]]; rn=float(q.uniform(.05,.98)); n=len(p); lo=f(p,-.10); hi=f(m_+(p-m_)*(.90 if fine else .93),push+q.normal(size=n)*.014); g.add(np.r_[lo,hi],[[j,(j+1)%n,n+(j+1)%n,n+j] for j in range(n)],None,mt,rn); g.add(hi,[list(range(n))],None,mt,rn)
        box(g,(.03,.02,h+.16),(.22,.17,.46),.03,I['stone'],.8,T=T(rx=.05,ry=-.06)); y=-r*.985
        A=T((.35,y-.14,.86),rx=-.18); q_=np.array([(-.37,-.86),(.37,-.86),(.39,.10),(.34,.42),(.20,.60),(-.04,.63),(-.26,.52),(-.38,.22)]); sheet(g,A,q_,'cleanwhite',.55); n=len(q_); g.add(np.r_[np.c_[q_[:,0],np.zeros(n),q_[:,1]],np.c_[q_[:,0],np.full(n,.5),q_[:,1]]]@A[:3,:3].T+A[:3,3],[[(j+1)%n,j,n+j,n+(j+1)%n] for j in range(n)],None,I['stone'],.7); fine and write(g,A,text,lambda i:(0,.30-.34*i,0.),.27,'blackmetal',.14,.02); out.append(S)
    return out[0],out[1],[pt('cairnstone',.35,-r-.2,.9),pt('cairn',0,-r*.8,h*.55)]
def loosestones(at,ground=LAY0,seed=4,mats=('limestone','limestone','limestone','stone','stucco','bluestone')):
    """broken stones strewn on the ground: outlines with a number, a smallest and a largest size"""
    from scipy.spatial import ConvexHull
    from shapely.geometry import Polygon,Point
    S=H.Scene(); g=S.g('b'); r=np.random.default_rng(seed); z=lay(ground)
    for ring,n,a,b in at:
        A=Polygon(ring); x0,y0,x1,y1=A.bounds; k=0
        while k<n:
            p=r.uniform((x0,y0),(x1,y1))
            if not A.contains(Point(p)): continue
            k+=1; e=a*(b/a)**(r.random()**1.8); V=r.normal(size=(11,3)); V/=np.linalg.norm(V,axis=1)[:,None]; V=V*r.uniform(.8,1.1,(11,1))*[e*.62,e*.45,e*.34]; t=r.random()*6.28; V=V@np.array([[np.cos(t),np.sin(t),0],[-np.sin(t),np.cos(t),0],[0,0,1]])+[*p,float(z(*p))+e*.12]; q=ConvexHull(V); c=V.mean(0); mt=I[mats[int(r.integers(len(mats)))]]; g.add(V,[[int(i) for i in (f if (np.cross(V[f[1]]-V[f[0]],V[f[2]]-V[f[0]])@(V[f].mean(0)-c))>0 else f[::-1])] for f in q.simplices],None,mt,float(r.uniform(.1,.95)))
    return S,None,[]
def stoneposts(stones,seed=5,mat='crag'):
    """outcrop split into upright columns: x, y, z of the foot, width, depth, height, turn in degrees. Each block falls apart into a handful of leaning stoneposts of unequal height"""
    from scipy.spatial import Voronoi
    from shapely.geometry import Polygon,box as rect
    out=[]
    for fine in(0,1):
        S=H.Scene(); g=S.g('b'); r=np.random.default_rng(seed)
        for x,y,z,w,d,h,t in stones:
            e=max(w/4.5,.7); n=max(5,int(w*d/e/e)); P=r.uniform(-.5,.5,(n,2))*[w,d]; V=Voronoi(np.r_[P,P*[-1,1]+[w,0],P*[-1,1]-[w,0],P*[1,-1]+[0,d],P*[1,-1]-[0,d]]); b=np.radians(t); R_=np.array([[np.cos(b),np.sin(b)],[-np.sin(b),np.cos(b)]]); lean=r.normal(size=2)*.05
            for i in range(n):
                q=Polygon(V.vertices[V.regions[V.point_region[i]]]).intersection(Polygon([(np.cos(a)*w*.52,np.sin(a)*d*.52) for a in np.arange(14)/14*2*np.pi])).buffer(-.05)
                if q.geom_type!='Polygon' or q.area<.12: continue
                q=np.array(q.simplify(.06).exterior.coords)[:-1]; q=q if area(q)>0 else q[::-1]; m=q.mean(0); k=1-.55*(np.hypot(m[0]/w,m[1]/d)*2)**2; hh=h*k*r.uniform(.72,1.08); L=5 if fine else 3; rn=float(r.uniform(.1,.9)); Q=[]
                if fine: q=np.concatenate([np.stack([a,a*.5+c*.5+r.normal(size=2)*.03]) for a,c in zip(q,np.roll(q,-1,0))])
                for j in range(L+1): u=j/L; s_=(1-.10*u-.14*(j==L))*(1+r.uniform(-.045,.045)); o=lean*hh*u+r.normal(size=2)*.02; c=(m+(q-m)*s_+o)@R_; Q.append(np.c_[c[:,0]+x,c[:,1]+y,np.full(len(c),z-.6+(hh+.6)*u)+(r.normal(size=len(c))*.10*hh/3 if j==L else 0)])
                Q=np.array(Q); Q=np.concatenate([Q,Q[:,:1]],1); grid(g,Q,I[mat],smooth=False,rnd=rn,flip=True); g.add(Q[-1][:-1],[list(range(len(q)))],None,I[mat],rn)
        out.append(S)
    return out[0],out[1],[]
# ---------------------------------------------------------------- signs
def noticeboards(at):
    """boards in timber frames beside the road: x, y, z of the foot, heading of the face in degrees, width, height, kind 0 map, 1 text, 2 low desk"""
    out=[]
    for fine in(0,1):
        S=H.Scene(); g=S.g('b'); r=np.random.default_rng(2)
        for x,y,z,t,w,h,k in at:
            W=T((x,y,z),rz=np.radians(t+90)); z0=.75 if k<2 else .55; [box(g,(0,0,0),(.13,.13,z0+h+.45),0,I['brownrail'],.4,T=W@T((s*(w/2+.07),0,(z0+h+.25)/2-.1))) for s in(-1,1)]; [box(g,(0,0,0),(w+.14,.09,.12),0,I['brownrail'],.6,T=W@T((0,0,q))) for q in(z0,z0+h)]; box(g,(0,0,0),(w,.05,h),0,I['patina' if k==0 else 'cleanwhite'],.3,T=W@T((0,0,z0+h/2)))
            box(g,(0,0,0),(w+.5,.42,.05),0,I['brownrail'],.7,T=W@T((0,-.02,z0+h+.30),rx=.10))
            if fine and k==0:
                for j in range(5): c=np.array([(-w*.42+w*.84*u,-.034,z0+h*(.24+.12*j)+.10*h*np.sin(u*5+j*1.3)) for u in np.linspace(0,1,9)]); tube(g,(np.c_[c,np.ones(9)]@W.T)[:,:3],.010 if j%2 else .016,'edgewhite' if j%2 else 'yellow',4,rnd=.6)
                box(g,(0,0,0),(w*.5,.012,.10),0,I['cleanwhite'],.8,T=W@T((0,-.03,z0+h*.90)))
            if fine and k: [box(g,(0,0,0),(w*(.76 if j%4 else .45)*r.uniform(.85,1),.010,.022),0,I['slate'],.4,T=W@T((0,-.03,z0+h*(.80-.10*j)))) for j in range(7)]
        out.append(S)
    return out[0],out[1],[]
def windarch(w=3.3,h=2.35):
    """photo arch: two white posts under a bowed blue board with a mountain outline on it"""
    S=H.Scene(); g=S.g('b')
    for s in(-1,1): box(g,(s*(w/2-.18),0,h/2-.1),(.34,.34,h+.2),0,I['cleanwhite'],.6); box(g,(s*(w/2-.18),0,h+.03),(.42,.42,.06),0,I['cleanwhite'],.8)
    x=np.linspace(-w/2-.12,w/2+.12,15); lo=h-.42+.10*(1-(x/w*2)**2); hi=h+.02+.17*(1-(x/w*2)**2)
    for sg,y in((1,-.21),(-1,.21)):
        P=np.stack([np.c_[x,np.full(15,y),lo],np.c_[x,np.full(15,y),hi]]); grid(g,P,I['paint'],smooth=False,rnd=.45,flip=sg<0); m=np.array([(-1.0,.10),(-.62,.27),(-.42,.18),(-.05,.36),(.30,.16),(.55,.25),(.95,.10)]); m=np.c_[m[:,0],m[:,1]+h-.40]; P=np.stack([np.c_[m[:,0],np.full(7,y-sg*.012),np.full(7,h-.31)],np.c_[m[:,0],np.full(7,y-sg*.012),m[:,1]]]); grid(g,P,I['cleanwhite'],smooth=False,rnd=.8,flip=sg<0)
    grid(g,np.stack([np.c_[x,np.full(15,-.21),hi],np.c_[x,np.full(15,.21),hi]]),I['cleanwhite'],smooth=False,rnd=.8); grid(g,np.stack([np.c_[x,np.full(15,.21),lo],np.c_[x,np.full(15,-.21),lo]]),I['cleanwhite'],smooth=False,rnd=.3); return S,None,[]
# ---------------------------------------------------------------- shelter
def shelter(w=17.,d=10.6,h=7.4):
    """two-storey mountain shelter: charcoal fin walls, a panelled bay with dark windows, a white corner with tall glass and a thin flat roof that reaches out over a terrace on one post"""
    out=[]
    for fine in(0,1):
        S=H.Scene(); g=S.g('b'); F=T((0,-d/2,0)); x0,x1=-w/2,w/2; tb=lambda q,z0,z1,m,r_=.5: box(g,((q[0]+q[2])/2,(q[1]+q[3])/2,(z0+z1)/2),(q[2]-q[0],q[3]-q[1],z1-z0),0,I[m],r_)
        tb((x0,-d/2+.6,-2.2,d/2),-2.5,h-.35,'stucco'if 0 else 'cleanwhite',.45); tb((-2.2,-d/2+.5,x1-3.2,d/2),2.95,h-.35,'honeypanel',.5); tb((-2.2,-d/2+1.2,x1-1.2,d/2),-2.5,2.95,'sheetgrey',.4)
        # sloping charcoal wall between the two halves, thin roof, terrace
        for a,b,s_ in((-3.6,-2.2,.55),(-5.35,-4.75,.0)): P=[(a,-d/2-.55),(b,-d/2-.55),(b,d/2+.1),(a,d/2+.1)]; V=[(x-s_*(1-k),y,z) for z,k in((-2.5,0),(h+.15,1)) for x,y in P]; g.add(V,[[0,1,5,4],[1,2,6,5],[2,3,7,6],[3,0,4,7],[4,5,6,7]],None,I['slate'],.35)
        box(g,((x0-.2+x1+1.0)/2,-.35,h+.02),(w+1.2,d+2.0,.26),0,I['slate'],.2); box(g,((x0+x1+.8)/2,-.35,h-.13),(w+.9,d+1.7,.05),0,I['timber'],.7); box(g,(x1+.55,-d/2-.75,(h+2.95)/2),(.30,.30,h-2.95),0,I['slate'],.4); tb((x1-3.4,-d/2-1.,x1+.9,d/2),2.70,2.95,'greypaver'); [box(g,(x1-1.25,-d/2-.95,3.0+k),(4.2,.05,.06),0,I['slate'],.5) for k in(.35,.70,1.05)]; [box(g,(x1+.85,-.4,3.0+k),(.05,d+1.1,.06),0,I['slate'],.5) for k in(.35,.70,1.05)]; [box(g,(x,-d/2-.95,3.5),(.06,.06,1.1),0,I['slate'],.5) for x in np.arange(x1-3.3,x1+.9,1.05)]
        W=T((0,-d/2+.5,0)); [glazed(g,W,a,b,c,e,n,'slate',.08,.07) for a,b,c,e,n in((-1.5,-.5,3.9,5.0,1),(1.0,3.7,3.6,5.9,3),(-1.4,1.0,.2,1.9,2),(2.,4.6,.2,1.9,2))]; W=T((0,-d/2+.6,0)); [glazed(g,W,a,b,c,e,n,'white',.08,.07) for a,b,c,e,n in((x0+.6,-6.0,.4,2.4,1),(x0+.6,-6.0,3.6,6.4,1),(-4.7,-4.3,.4,6.4,1))]
        W=frame((x0,d/2,0),(0,-1.,0),(1.,0,0),(0,0,1.)); [glazed(g,W,a,b,c,e,2,'white',.07,.07) for a,b,c,e in((1.5,3.7,.4,2.2),(1.5,3.7,3.7,5.6),(6.,8.4,.4,2.2),(6.,8.4,3.7,5.6))]; W=frame((x1-3.2,-d/2+.5,0),(0,1.,0),(-1.,0,0),(0,0,1.)); [glazed(g,W,a,b,3.0,5.4,2,'slate',.07,.07) for a,b in((.8,3.2),(5.,7.4))]
        W=frame((0,d/2,0),(-1.,0,0),(0,-1.,0),(0,0,1.)); [glazed(g,W,a,b,c,e,2,'slate',.07,.07) for a,b,c,e in((-4.,-1.6,3.7,5.5),(0,2.0,3.7,5.5),(4.2,6.4,3.7,5.5),(4.2,6.4,.6,2.2))]
        if fine: [box(g,(x,-d/2+.485,4.98),(.018,.012,4.0),0,I['timber'],.3) for x in np.arange(-2.2+1.2,x1-3.3,1.2)]; [box(g,((-2.2+x1-3.2)/2,-d/2+.485,z),(x1-1.0,.012,.018),0,I['timber'],.3) for z in(4.2,5.6)]
        out.append(S)
    return out[0],out[1],[pt('refuge',1.5,-d/2-.2,4.6)]
MAKE=dict(loosestones=loosestones,alpinerest=alpinerest,restdeck=restdeck,round_tables=round_tables,benches=benches,plaza=plaza,decktrail=decktrail,sleepers=sleepers,stonecairn=stonecairn,stoneposts=stoneposts,noticeboards=noticeboards,windarch=windarch,shelter=shelter)
