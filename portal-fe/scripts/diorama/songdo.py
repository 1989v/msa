"""Songdo Central Park: the bent glass towers, the towers with rippling fronts and the tower that turns from a square into a triangle, the three-bowled hall, the folded city museum, the museum of ribbon walls, the canal with its banks, bridges and boats.
Same axes as works.py: front = -Y, x right, z up, metres. Makers return (far, near, parts)."""
import numpy as np, hanok as H
from kit import *
from parts import I
from works import pt
from sights import rod
from steam import tube
from seafront import quad,cap
from lightisle import both,boulder
from supertall import skin,slabs,off
from yeosuexpo import loft,face_,prism
A_=lambda v:np.asarray(v,float)
# ---------------------------------------------------------------- lettering made of bars
_L=dict(C=[(1,1,0,1),(0,1,0,0),(0,0,1,0)],E=[(0,0,0,1),(0,1,1,1),(0,.5,.8,.5),(0,0,1,0)],N=[(0,0,0,1),(0,1,1,0),(1,0,1,1)],T=[(0,1,1,1),(.5,0,.5,1)],R=[(0,0,0,1),(0,1,1,1),(1,1,1,.5),(0,.5,1,.5),(.4,.5,1,0)],A=[(0,0,.5,1),(.5,1,1,0),(.2,.4,.8,.4)],L=[(0,0,0,1),(0,0,1,0)],P=[(0,0,0,1),(0,1,1,1),(1,1,1,.5),(0,.5,1,.5)],K=[(0,0,0,1),(0,.45,1,1),(.3,.65,1,0)],I=[(.5,0,.5,1)],H=[(0,0,0,1),(1,0,1,1),(0,.5,1,.5)],O=[(0,0,0,1),(1,0,1,1),(0,0,1,0),(0,1,1,1)],S=[(1,1,0,1),(0,1,0,.5),(0,.5,1,.5),(1,.5,1,0),(1,0,0,0)])
def sign(g,W,text,h,mat='cleanwhite',t=.16,pitch=.92):
    """letters h tall in the x-z plane of W, from its origin to the right"""
    x=0.
    for c in text:
        w=.30 if c=='I' else .62
        for x0,y0,x1,y1 in _L.get(c,()): a,b=[A_((x+(.15 if c=='I' else u*w)*h,0,v*h)) for u,v in((x0,y0),(x1,y1))]; d=b-a; box(g,(0,0,0),(np.linalg.norm(d)+t*h,.14,t*h),0,I[mat],.5,T=W@T((a+b)/2,ry=-np.arctan2(d[2],d[0])))
        x+=(w+.24)*h if c!=' ' else .42*h
# ---------------------------------------------------------------- towers with a bent glass slab in front of a white frame
def strips(w,h,seed,fine,d=.34):
    """dark windows between upright strips of white panel, one row of them: x along the wall, front -y"""
    m=M(); r=np.random.default_rng(seed); quad(m,[(0,-.02,0),(w,-.02,0),(w,-.02,h),(0,-.02,h)],'parkdark',[(0,0),(w/1.5,0),(w/1.5,h/3.2),(0,h/3.2)]); x=r.uniform(.2,1.4)
    while x<w-.7: b=r.choice([.55,.75,1.05]); box(m,(x+b/2,-d/2,h/2),(b,d,h),0,I['panelivory'],.5); x+=b+(r.choice([.55,.7]) if r.random()<.42 else r.choice([1.7,2.3,2.9]))
    box(m,(w/2,-.26,h-.24),(w,.52,.48),0,I['panelivory'],.6); return m
def parktower(w=39.5,d=32.,h=175.,rear=17.,top=11.,left=((0,0),(.37,.5),(.72,-3.),(1,1.5)),right=((0,0),(.37,-.5),(.72,-4.5),(1,-4.)),back=((0,-4.5),(.30,-3.),(.52,0),(.68,2.6),(1,0)),lean=((0,0),(.42,-.4),(.68,1.6),(1,0)),name=None,side=-1):
    """left, right: how far the glass slab leaves the plain box at the two ends of its front, by height; back: how far its rear edge moves over the white frame; lean: the same for its face"""
    zt=h-top; y1=d/2; ym=y1-rear; y0=-d/2; P=lambda K,z:np.interp(z/zt,*zip(*K))
    def make(S,g,fine):
        # the white frame behind: rows of three storeys
        n=max(1,round(zt/9.6)); e=zt/n; L=[(w,np.eye(4),(w/2,y1),np.pi),(rear,None,(-w/2,y1),-np.pi/2),(rear,None,(w/2,ym),np.pi/2)]
        prism(g,[(-w/2+.1,ym-1),(w/2-.1,ym-1),(w/2-.1,y1-.1),(-w/2+.1,y1-.1)],0,h-1.2,'parkdark',top='roof_grey')
        for k,(l,_,at,a) in enumerate(L):
            for v in(0,1):
                key=f'parkstrip{l:.0f}{v}{int(fine)}'
                if key not in S.lib: S.lib[key]=('m',strips(l,e,5+v+int(l),fine))
                S.put(key,[T((*at,i*e),rz=a) for i in range(v,n,2)])
        # its crown of alternating strips
        for l,_,at,a in L+[(w,None,(-w/2,ym),0.)]:
            W=T((*at,zt),rz=a); m=max(3,round(l/2.5)); [box(g,((j+.5)*l/m,-.16,top/2),(l/m*.52,.32,top),0,I['panelivory'],.5,T=W) for j in range(m)]
        box(g,(0,(y1+ym)/2,h-1.2),(w-1,rear-1,.3),0,I['roof_grey'],.4); [box(g,(x,(y1+ym)/2,h-.2),(7,8,2.2),0,I['sheetgrey'],.5) for x in(-9,8)]
        # bare white end wall between the frame and the glass, and the glass slab
        Z=np.linspace(0,zt,23 if fine else 12); X0=-w/2+P(left,Z); X1=w/2+P(right,Z); Y0=y0+P(lean,Z); Y1=ym+P(back,Z)
        for s,x in((-1,-w/2),(1,w/2)): box(g,(x-s*.3,ym-2.4,zt*.27),(.5,5.0,zt*.54),0,I['panelivory'],.5)
        nz=np.stack([Z,Z],1)/3.2
        def face(A,B,l,flip,mat): U=np.stack([np.zeros(len(Z)),np.full(len(Z),l/1.5)],1); grid(g,np.stack([A,B],1),I[mat],uv=np.stack([U,nz],-1),smooth=False,rnd=.5,flip=flip)
        fl,fr,bl,br=[np.c_[x,y,Z] for x,y in((X0,Y0),(X1,Y0),(X0,Y1),(X1,Y1))]; face(fl,fr,w,False,'parkglass'); face(bl,fl,d-rear,False,'parkdeep'); face(fr,br,d-rear,False,'parkdeep')
        quad(g,[(X0[-1],Y0[-1],zt),(X1[-1],Y0[-1],zt),(X1[-1],ym,zt),(X0[-1],ym,zt)],'roof_grey'); r=.09 if fine else .16
        for a,b,c in((fl,fr,13 if not fine else 27),(bl,fl,9),(br,fr,9)):
            end=c==9
            if not fine and not end: continue
            for t in np.linspace(0,1,c): q=a*(1-t)+b*t; o=(0,-.10,0) if not end else ((-.10 if a is bl else .10),0,0); tube(g,(q+A_(o))[::1 if fine else 2],r,'panelivory' if end else 'satinsteel',3,cap=False)
        for q in(fl,fr): tube(g,q,.16,'satinsteel',4,cap=False)
        loop=[(X0[-1],Y0[-1]),(X1[-1],Y0[-1])]; tube(g,[(*p,zt) for p in loop],.2,'satinsteel',4)
        if name:
            x=X1[-1]-1.2-len(name)*1.62 if side>0 else X0[-1]+1.2; sign(g,T((x,Y0[-1]-.25,zt-3.4)),name,2.1)
    F,N=both(make); return F,N,[pt('bentglass',0,y0-1,zt*.62),pt('whiteframe',-w/2-.5,y1-rear/2,zt*.4,(-1,0,0)),pt('bentglass',w/2+.5,-d/4,zt*.66,(1,0,0))]
# ---------------------------------------------------------------- towers whose floors swell and draw back in turn
def wavetower(ring,h,low=None,group=6.8,bulge=1.35,wave=15.5,cut=None,name=None):
    """low: {ring, h}: a part of the plan that ends lower"""
    def curve(q,ph,fine):
        q=A_(q); q=q if area(q)>0 else q[::-1]; O=[]; s=0
        for a,b in zip(q,np.roll(q,-1,0)):
            L=np.linalg.norm(b-a); t=(b-a)/L; n=np.array([t[1],-t[0]]); k=max(1,round(L/wave*2))/2; m=max(4,int(round(k*(14 if fine else 8)))); u=np.linspace(0,1,m+1)[:-1]; f=.5+.5*np.cos(2*np.pi*k*u+(np.pi if ph else 0)); e=np.minimum(1,np.minimum(u,1-u)*L/1.1); O+=[(*(a+t*L*x+n*(.12+bulge*y*v)),s+L*x) for x,y,v in zip(u,f,e)]; s+=L
        return A_(O)
    def module(q,ph,fine):
        m=M(); a,b=curve(q,ph,fine),curve(q,1-ph,fine); n=len(a); J=[(i,(i+1)%n) for i in range(n)]; tot=a[-1,2]+np.linalg.norm(a[0,:2]-a[-1,:2]); S_=np.r_[a[:,2],tot]; fh=group/2
        for z0 in((0,fh) if fine else (0,)):
            z1=z0+fh if fine else group; V=np.r_[np.c_[a[:,:2],np.full(n,z0)],np.c_[a[:,:2],np.full(n,z1)]]; m.add(V,[[i,j,n+j,n+i] for i,j in J],[[((S_[i]%90)/1.15,z0/fh),((S_[i]%90+S_[i+1]-S_[i])/1.15,z0/fh),((S_[i]%90+S_[i+1]-S_[i])/1.15,z1/fh),((S_[i]%90)/1.15,z1/fh)] for i,_ in J],I['waveglass'],.5,True)
        c=q_=A_(q).mean(0); d=lambda p:np.linalg.norm(p[:2]-c)   # the sheet between this group and the one below it: a dark soffit where this one stands out, a pale ledge where the other does
        V=np.r_[np.c_[a[:,:2],np.zeros(n)],np.c_[b[:,:2],np.zeros(n)]]; F=[]; Mt=[]
        for i,j in J: out=d(a[i])+d(a[j])>d(b[i])+d(b[j]); F.append([i,n+i,n+j,j] if out else [i,j,n+j,n+i]); Mt.append(I['parksoffit'] if out else I['zincsteel'])
        m.add(V,F,None,Mt,.5)
        for z,hh,mat in(((fh-.16,.32,'waveband'),(group-.22,.22,'zincsteel'),(0,.24,'waveband')) if fine else ((fh-.25,.5,'waveband'),)):
            o=A_(a); nn=o[:,:2]-c; nn/=np.linalg.norm(nn,axis=1)[:,None]; p=o[:,:2]+nn*.07; V=np.r_[np.c_[p,np.full(n,z)],np.c_[p,np.full(n,z+hh)]]; m.add(V,[[i,j,n+j,n+i] for i,j in J],None,I[mat],.5,True)
        if fine:   # sashes pushed open
            r=np.random.default_rng(3+ph)
            for i in r.choice(n,max(3,n//11),replace=False): j=(i+1)%n; t=a[j,:2]-a[i,:2]; L=np.linalg.norm(t); t/=L; nv=np.array([t[1],-t[0]]); z=r.choice([1.0,1.0+fh]); p=a[i,:2]+t*min(L,.9)*.1; w_=min(L*.9,.95); quad(m,[(*(p+nv*.42),z),(*(p+t*w_+nv*.42),z),(*(p+t*w_+nv*.05),z+.62),(*(p+nv*.05),z+.62)],'frostglass')
        return m
    def make(S,g,fine):
        for k,(q,hh) in enumerate([(ring,h)]+([(low['ring'],low['h'])] if low else [])):
            q=A_(q); q=q if area(q)>0 else q[::-1]; n=int((hh-4.)//group); z0=hh-4.-n*group
            for ph in(0,1):
                key=f'wavegroup{k}{ph}{int(fine)}{int(abs(area(q)))}'; S.lib[key]=('m',module(q,ph,fine)); S.put(key,[T((0,0,z0+i*group)) for i in range(ph,n,2)])
            prism(g,q,0,z0,'deepglass'); a=curve(q,n%2,fine); m=len(a); V=np.r_[np.c_[a[:,:2],np.full(m,hh-4.)],np.c_[a[:,:2],np.full(m,hh)]]; g.add(V,[[i,(i+1)%m,m+(i+1)%m,m+i] for i in range(m)],[[(x/1.15,0),(y/1.15,0),(y/1.15,1.2),(x/1.15,1.2)] for x,y in((a[i,2]%90,a[i,2]%90+1.2) for i in range(m))],I['waveglass'],.5,True); g.add(V[:,:],[[m+i,m+(i+1)%m,(i+1)%m,i] for i in range(m)],None,I['sheetgrey'],.4,True)
            cap(g,q,hh-2.2,'roof_grey'); c=q.mean(0); box(g,(*c,hh-.6),(12,9,3.4),0,I['sheetgrey'],.5); tube(g,[(*p[:2],hh) for p in np.r_[a,a[:1]]],.16,'zincsteel',4)
    F,N=both(make); q=A_(ring); q=q if area(q)>0 else q[::-1]; i=int(np.argmin((q+np.roll(q,-1,0))[:,1])); c=(q[i]+q[(i+1)%len(q)])/2; return F,N,[pt('waveglass',c[0],c[1]-2,h*.55)]
# ---------------------------------------------------------------- the tower that is square at its foot and three-cornered at its head
def tritower(h=305.,base=((-26,25),(26,25),(33,12.5),(16,-32.5),(-18,-32.5),(-33,13)),top=((-2.2,22),(2.2,22),(19.5,-10.5),(16.5,-13),(-16.5,-13),(-19.5,-10.5)),ztop=(305,305,286,284,284,286),fh=4.5,plant=(131,151,246)):
    B=A_(base)*[1,-1]; U=A_(top)*[1,-1]; zt=A_(ztop)   # written with the front at +y, turned over here
    at=lambda z:B+(U-B)*min(1,z/286.)
    def make(S,g,fine):
        Z=np.linspace(6.,284.,22 if fine else 12); n=6; R=np.array([np.c_[at(z),np.full(n,z)] for z in Z]); R=np.concatenate([R,np.c_[U,zt][None]])
        for j in range(n):
            k=(j+1)%n; P=np.stack([R[:,j],R[:,k]],1); L=np.linalg.norm(P[:,1,:2]-P[:,0,:2],axis=1); uv=np.stack([np.stack([-L/2,L/2],1)/1.5+30,P[...,2]/fh],-1); front=j==0; grid(g,P,I['parktall' if not front else 'parkglass'],uv=uv,smooth=False,rnd=.5,flip=True)
        out=lambda p,z,d:p+(p-A_((0,0)))/np.linalg.norm(p,axis=1)[:,None]*d
        for i,z in enumerate(np.arange(6.+fh,283.,fh if fine else fh)):
            q=at(z); a=out(q,z,.30)
            for j in range(n):
                k=(j+1)%n
                if np.linalg.norm(q[k]-q[j])<2.: continue
                hh=(1.15 if z<150 else .55) if j==0 else .55
                if j not in(0,1,5) and not fine and i%2: continue
                V=np.r_[np.c_[a[[j,k]],[z,z]],np.c_[a[[j,k]],[z+hh]*2]]; g.add(V,[[0,1,3,2]],None,I['zincsteel' if j==0 else 'slatepanel'],.5)
                if fine: V=np.r_[np.c_[a[[j,k]],[z+hh]*2],np.c_[q[[j,k]],[z+hh]*2]]; g.add(V,[[0,1,3,2]],None,I['zincsteel'],.5)
        for p in plant:   # plant floors behind louvres
            for zz in np.arange(p,p+fh*(2 if p<200 else 1),fh): q=out(at(zz+fh*.3),zz,.16); q2=out(at(zz+fh*.9),zz,.16); [g.add(np.r_[np.c_[q[[j,(j+1)%n]],[zz+fh*.3]*2],np.c_[q2[[j,(j+1)%n]],[zz+fh*.95]*2]],[[0,1,3,2]],None,I['blackmetal'],.3) for j in range(n)]
        for j in range(n): tube(g,np.c_[out(R[:,j,:2],0,.18),R[:,j,2]],.42 if j<2 else .30,'satinsteel',5 if fine else 4,cap=False)
        cap(g,U[::-1],282.,'roof_grey'); tube(g,np.c_[out(U,0,.18),zt][[0,1,2,3,4,5,0]],.34,'satinsteel',4); box(g,(0,6,286),(10,9,7),0,I['cleanwhite'],.5)
        for s in(-1,1):   # dark bare heads of the two side faces
            a,b=(A_((*U[1],0)),A_((*U[2],0))) if s>0 else (A_((*U[5],0)),A_((*U[0],0))); o=.34; d=(b-a)/np.linalg.norm(b-a); nn=A_((d[1],-d[0],0)); za,zb=(305,286) if s>0 else (286,305); g.add([a+nn*o+[0,0,277],b+nn*o+[0,0,277],b+nn*o+[0,0,zb-.6],a+nn*o+[0,0,za-.6]],[[0,1,2,3]],None,I['slatepaint'],.3)
        # the open foot: columns and a glass hall set back
        q=at(0.); i=q*.90; prism(g,i[::-1],0,6.2,'deepglass'); ql=out(q,0,1.6); prism(g,ql[::-1],5.4,6.6,'zincsteel',top='zincsteel',under='sheetgrey')
        for j in range(n):
            a,b=q[j],q[(j+1)%n]; L=np.linalg.norm(b-a); m=max(1,round(L/8.5)); [lathe(g,[(.55,0),(.55,5.6)],10 if fine else 6,I['cleanwhite'],c=(*(a+(b-a)*t/m),0),cap=False) for t in range(m)]
    F,N=both(make); return F,N,[pt('tritwist',0,-25,120),pt('tritwist',-16,-4,238,(-1,0,0))]
# ---------------------------------------------------------------- shared by the park's buildings
def polys(p): return [q for q in getattr(p,'geoms',[p]) if q.geom_type=='Polygon' and q.area>.02]
def flat(g,p,z,mat,rnd=.5,down=False,zf=None):
    """a flat sheet over any shape, holes and all"""
    for q in polys(p):
        q=q.simplify(.01); R=[np.array(r.coords)[:-1] for r in(q.exterior,*q.interiors)]; f,V=tri(R[0],R[1:]); up=lambda k:k if (np.cross(V[k[1]]-V[k[0]],V[k[2]]-V[k[0]])>0)!=down else k[::-1]; Z=np.full(len(V),z) if zf is None else zf(V); g.add(np.c_[V,Z],[[int(a) for a in up(k)] for k in f],None,I[mat],rnd)
def ribs(g,p,z,step,w,h,mat,a=0.,zf=None,rnd=.5):
    """narrow raised lines across a shape, a: direction they run in"""
    from shapely.geometry import LineString
    d=np.array([np.cos(a),np.sin(a)]); n=np.array([-d[1],d[0]]); C=np.array(p.envelope.exterior.coords); t=C@n; s=C@d
    for k in np.arange(np.ceil(t.min()/step)*step,t.max(),step):
        L=p.intersection(LineString([n*k+d*(s.min()-1),n*k+d*(s.max()+1)]))
        for l in getattr(L,'geoms',[L]):
            if l.geom_type!='LineString' or l.length<.6: continue
            a_,b_=np.array(l.coords[0]),np.array(l.coords[-1]); za,zb=(z,z) if zf is None else zf(np.array([a_,b_])); o=n*w/2; V=[(*(a_-o),za),(*(b_-o),zb),(*(b_+o),zb),(*(a_+o),za)]; V=np.r_[np.array(V)+[0,0,h],np.array(V)]; g.add(V,[[0,1,2,3],[4,5,1,0],[6,7,3,2]] if np.dot(d,b_-a_)>0 else [[3,2,1,0],[0,1,5,4],[2,3,7,6]],None,I[mat],rnd)
def sheet(g,p,zf,mat,step,rnd=.5,down=True):
    """curved sheet over a shape: zf gives its height"""
    from scipy.spatial import Delaunay; from shapely import contains_xy
    L=p.exterior.length; E=np.array([p.exterior.interpolate(t).coords[0] for t in np.arange(0,L,step)]); x0,y0,x1,y1=p.bounds; X,Y=np.meshgrid(np.arange(x0,x1,step),np.arange(y0,y1,step*.87)); X[1::2]+=step/2; q=np.c_[X.ravel(),Y.ravel()]; q=q[contains_xy(p.buffer(-step*.45),*q.T)]; V=np.r_[E,q]; F=Delaunay(V).simplices; c=V[F].mean(1); F=F[contains_xy(p,*c.T)]; A=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]); F=[list(map(int,f if (k>0)!=down else f[::-1])) for f,k in zip(F,A)]; g.add(np.c_[V,zf(V)],F,None,I[mat],rnd,True)
# ---------------------------------------------------------------- the hall of three bowls
def threebowls(ring,feet,lights,h=20.,rim=2.9,band=2.7):
    """ring: outline of the roof, feet: where each bowl stands [x, y, radius], lights: three-cornered roof lights [x, y]"""
    from shapely.geometry import Polygon; from shapely import distance,points
    p=Polygon(ring); K=h-rim
    def zf(V):
        db=distance(points(V),p.exterior); T_=[]
        for x,y,r in feet: df=np.maximum(0,np.hypot(V[:,0]-x,V[:,1]-y)-r); T_.append(df/np.maximum(df+db,1e-6))
        return -.3+(K+.3)*np.min(T_,0)**1.22
    def make(S,g,fine):
        sheet(g,p,zf,'bowlconcrete',.85 if fine else 1.9); q=np.array(p.exterior.coords)[:-1]; q=q if area(q)>0 else q[::-1]; n=len(q)
        o=off(q,.28); loft(g,[np.c_[q,np.full(n,K)],np.c_[o,np.full(n,h-.25)],np.c_[o,np.full(n,h)]],'cleanwhite',rnd=.5,smooth=True)
        po=Polygon(o); inn=po.buffer(-band); flat(g,po.difference(inn),h,'sheetgrey',.45); flat(g,inn,h-.42,'seamgrey',.75)
        for r in [inn.exterior]: w=np.array(r.coords); [quad(g,[(*b,h-.42),(*a,h-.42),(*a,h),(*b,h)],'slatepanel') for a,b in zip(w[:-1],w[1:])]
        ribs(g,inn,h-.42,9.2,.34,.06,'darkpaver',np.radians(-8)); fine and ribs(g,inn,h-.42,1.15,.07,.05,'sheetgrey',np.radians(82))
        if fine:   # the edge band is made of narrow sheets
            L=po.exterior.length; [box(g,(0,0,0),(band,.06,.05),0,I['zincsteel'],.3,T=frame((*(a*.5+b*.5),h+.02),(*u,0),(-u[1],u[0],0),(0,0,1))) for a,b,u in ((a,b,(b-a)/np.linalg.norm(b-a)) for a,b in ((np.array(po.exterior.interpolate(t).coords[0]),np.array(inn.exterior.interpolate(inn.exterior.project(po.exterior.interpolate(t))).coords[0])) for t in np.arange(0,L,1.3)))]
        for x,y in lights: V=[(x-1.7,y-1.1,h-.42),(x+1.7,y-1.3,h-.42),(x+.5,y+1.6,h-.42),(x+.1,y-.1,h+1.05)]; g.add(V,[[0,1,3]],None,I['blackmetal'],.3); g.add(V,[[1,2,3],[2,0,3]],None,I['cleanwhite'],.6)
        for x,y,r in feet: a=np.linspace(0,2*np.pi,29)[:-1]; loft(g,[np.c_[x+r*np.cos(a),y+r*np.sin(a),np.full(28,z)] for z in(-.6,.05)],'bowlconcrete',rnd=.4,smooth=True)
    F,N=both(make); q=A_(ring); i=int(np.argmin(q[:,1])); return F,N,[pt('bowlhall',*q[i]*1.02,h-1.5),pt('bowlfoot',feet[0][0],feet[0][1]-feet[0][2]-1,2.5)]
def stripeplaza(ring,a=0.,wide=(1.6,2.6),mats=('longgranite','darkpaver'),z=.03,step=0):
    """paving laid in long strips of two stones, one darker"""
    from shapely.geometry import Polygon
    S=H.Scene(); g=S.g('b'); p=Polygon(ring); d=np.array([np.cos(a),np.sin(a)]); n=np.array([-d[1],d[0]]); t=A_(ring)@n; s=A_(ring)@d; k=t.min(); i=0; r=np.random.default_rng(3)
    while k<t.max():
        w=wide[i%2]*r.uniform(.75,1.3); P=[n*k+d*s.min(),n*k+d*s.max(),n*(k+w)+d*s.max(),n*(k+w)+d*s.min()]; flat(g,p.intersection(Polygon(P)),z,mats[i%2],.3+.5*r.random()); k+=w; i+=1
    return S,None,[]
# ---------------------------------------------------------------- the city museum: a folded metal roof on white ribbed walls and a lattice front
def foldedhall(roof,centre,walls,lattice=(.42,.95),foot=4.4,skylight=None,dip=0.):
    """roof: corners [x, y, z] the way round, first the high corner; centre: the point its folds meet in; walls: the plan of the walls, same order; lattice: the stretch of the first side behind the white net"""
    R=A_(roof); C=A_(centre); W=A_(walls); n=len(R)
    def make(S,g,fine):
        c2=C[:2]; J=[(i,(i+1)%n) for i in range(n)]; top=lambda p:None
        m=R[0]*(1-lattice[0])+R[n-1]*lattice[0]-[0,0,dip]   # the roof breaks where the net begins
        P=list(R)+[m]; P=A_(P); ring=P; k=len(ring); ccw_=area(ring[:,:2])>0
        F=[[i,(i+1)%k,k] if ccw_ else [(i+1)%k,i,k] for i in range(k)]
        V=np.r_[ring,C[None]]; [g.add(V,[f],[V[f][:,:2]],I['seamslate'],.25+.14*j) for j,f in enumerate(F)]; U=V-[0,0,1.1]; g.add(U,[f[::-1] for f in F],None,I['sheetgrey'],.5)
        for i in range(k): a,b=ring[i],ring[(i+1)%k]; q=[a-[0,0,1.1],b-[0,0,1.1],b,a]; quad(g,q if ccw_ else q[::-1],'zincwhite'); rod(g,C+[0,0,.05],a+[0,0,.05],.13,'zincsteel',4)
        if fine:
            for f in F:   # standing seams
                a,b,c=V[f]; e=(b-a); L=np.linalg.norm(e[:2]); m_=int(L/1.5)
                for t in(np.arange(1,m_)/m_): u=c*(1-.985)+(a+e*t)*.985; w=c; d=t; v=a+e*t; q=v*.02+w*.98 if False else None; g.add(np.array([v,c*.9+v*.1])[[0,0,1,1]]+np.array([(0,0,.0),(0,0,.09),(0,0,.09),(0,0,0)]),[[0,1,2,3],[3,2,1,0]],None,I['zincsteel'],.5)
        if skylight is not None: q=A_(skylight); V2=np.c_[q,[np.interp(0,[0,1],[1,1])*0+_z(V,F,p)+.5 for p in q]]; g.add(V2,[[0,1,2,3] if area(q)>0 else [3,2,1,0]],None,I['parkdark'],.3); [box(g,(0,0,0),(.16,np.linalg.norm(V2[3]-V2[0]),.14),0,I['zincsteel'],.5,T=frame((V2[0]*(1-t)+V2[1]*t+V2[3]*(1-t)+V2[2]*t)/2,_u(V2[1]-V2[0]),_u(V2[3]-V2[0]),(0,0,1))) for t in np.linspace(0,1,9)]
        zt=lambda p:_z(V,F,p)-1.05
        for i in range(n):
            j=(i+1)%n; a,b=W[i],W[j]; first=i==n-1; T_=np.linspace(0,1,9)
            span=[(0,1-lattice[1]),(1-lattice[0],1.)] if first else [(0,1.)]
            for s0,s1 in span:
                t=s0+(s1-s0)*T_; q=a+(b-a)*t[:,None]; z1=A_([zt(p) for p in q]); L=np.linalg.norm(b-a); V_=np.r_[np.c_[q,np.zeros(9)],np.c_[q,z1]]; g.add(V_,[[e,e+1,10+e,9+e] if not ccw_ else [e+1,e,9+e,10+e] for e in range(8)],[[(t[e]*L,0),(t[e+1]*L,0),(t[e+1]*L,z1[e+1]),(t[e]*L,z1[e])] for e in range(8)],I['ribwall'],.5)
                if fine:   # level ribs of the cladding
                    o=_n(a,b,ccw_); [g.add(np.array([[*(q[e]+o*.05),z],[*(q[e+1]+o*.05),z],[*(q[e+1]+o*.05),z+.07],[*(q[e]+o*.05),z+.07]]),[[0,1,2,3],[3,2,1,0]],None,I['sheetgrey'],.4) for z in np.arange(1.2,z1.max(),.9) for e in range(0,8) if z+.1<min(z1[e],z1[e+1])]
        # the net
        a,b=W[n-1],W[0]; o=_n(a,b,ccw_); u=(b-a)/np.linalg.norm(b-a); L=np.linalg.norm(b-a); s0,s1=(1-lattice[1])*L,(1-lattice[0])*L; A,B=a+u*s0,a+u*s1; Zt=lambda s:zt(a+u*s)
        back=lambda p:p-o*3.2; quad(g,[(*back(B),0),(*back(A),0),(*back(A),Zt(s0)),(*back(B),Zt(s1))] if (np.cross(u,-o)>0) else [(*back(A),0),(*back(B),0),(*back(B),Zt(s1)),(*back(A),Zt(s0))],'parkdark',[(0,0),(18,0),(18,6),(0,6)])
        flatq=[(*A,foot),(*B,foot),(*back(B),foot),(*back(A),foot)]; g.add(flatq,[[0,1,2,3],[3,2,1,0]],None,I['sheetgrey'],.4)
        M_=int((s1-s0)/2.1); w=(s1-s0)/M_; hh=1.95
        for i in range(M_+1):
            s=s0+i*w; z1=Zt(s); p=a+u*s; rod(g,(*p,foot),(*p,z1),.10,'cleanwhite',4)
            if i==M_: break
            for r_ in range(int((min(z1,Zt(s+w))-foot)/hh)):
                z=foot+r_*hh; l,m_,r2=(*p,z),(*(p+u*w/2),z+hh),(*(p+u*w),z); q=[(l,m_),(m_,r2)] if r_%2==0 else [((*p,z+hh),(*(p+u*w/2),z)),((*(p+u*w/2),z),(*(p+u*w),z+hh))]; [rod(g,x,y,.15,'cleanwhite',4 if fine else 3) for x,y in q]
                if i==0: rod(g,(*A,z),(*B,z),.09,'cleanwhite',4)
        for t in np.linspace(.04,.96,6): p=(A*(1-t)+B*t)-o*.8; lathe(g,[(.38,0),(.38,foot)],8,I['cleanwhite'],c=(*p,0),cap=False)
    F,N=both(make); a,b=W[n-1],W[0]; m=a+(b-a)*(1-sum(lattice)/2); o=_n(a,b,area(R[:,:2])>0); e=(W[0]+W[1])/2; return F,N,[pt('whitenet',*(m+o*.6),12.,(*o,0)),pt('foldedroof',*C[:2],C[2]+.5,(0,0,1)),pt('foldedroof',*(R[0][:2]),R[0][2]-1,(*o,0))]
def _u(v): return v/np.linalg.norm(v)
def _n(a,b,ccw_): d=_u(A_(b)-A_(a)); return A_((d[1],-d[0])) if ccw_ else A_((-d[1],d[0]))
def _z(V,F,p):
    """height of the folded roof over a point"""
    best=None
    for f in F:
        a,b,c=V[f][:,:2]; d=np.cross(b-a,c-a)
        if abs(d)<1e-9: continue
        u=np.cross(b-p,c-p)/d; v=np.cross(c-p,a-p)/d; w=1-u-v; m=min(u,v,w)
        if best is None or m>best[0]: best=(m,u*V[f[0]][2]+v*V[f[1]][2]+w*V[f[2]][2])
    return best[1]
# ---------------------------------------------------------------- the museum of the world's writing: white walls that wind like ribbons of paper
def ribbonwalls(walls,roofs=(),glass=(),t=1.05):
    """walls: [points x, y, height]; roofs: [outline, height, material]; glass: [points of a curved window x, y, height]"""
    from scipy.interpolate import splprep,splev
    def smooth(P,step):
        P=A_(P); shut=np.hypot(*(P[0,:2]-P[-1,:2]))<.6; tck,u=splprep(P.T,s=0,per=int(shut),k=min(3,len(P)-1)); L=np.linalg.norm(np.diff(P[:,:2],axis=0),axis=1).sum(); return A_(splev(np.linspace(0,1,max(6,int(L/step))),tck)).T,shut
    def make(S,g,fine):
        for P in walls:
            C,shut=smooth(P,.9 if fine else 2.2); d=np.gradient(C[:,:2],axis=0)
            if shut: d[0]=d[-1]=C[1,:2]-C[-2,:2]
            d/=np.linalg.norm(d,axis=1)[:,None]; n=np.c_[d[:,1],-d[:,0]]*t/2; a,b=C[:,:2]+n,C[:,:2]-n; z=np.maximum(C[:,2],.15); O=np.zeros(len(C)); s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(C[:,:2],axis=0),axis=1))]
            for L,R,k in((a,b,1),(b,a,-1)): grid(g,np.stack([np.c_[L,O-.3],np.c_[L,z]],1),I['paperwall'],uv=np.stack([np.stack([s,s],1),np.stack([O,z],1)],-1),smooth=True,rnd=.5,flip=k>0)
            grid(g,np.stack([np.c_[a,z],np.c_[b,z]],1),I['paperwall'],smooth=True,rnd=.55,flip=True)
            if not shut: [quad(g,q,'paperwall') for e,v in((0,1),(-1,-1)) for q in([(*b[e],-.3),(*a[e],-.3),(*a[e],z[e]),(*b[e],z[e])][::v],)]
        for P,z,mat in roofs:
            from shapely.geometry import Polygon
            C,_=smooth(list(P)+[P[0]],1.2 if fine else 2.4); flat(g,Polygon(C[:,:2]).buffer(0),z,mat)
        for P in glass:
            C,_=smooth(P,1.2); s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(C[:,:2],axis=0),axis=1))]; O=np.zeros(len(C)); [grid(g,np.stack([np.c_[C[:,:2],O],np.c_[C[:,:2],C[:,2]]],1),I['parkdark'],uv=np.stack([np.stack([s,s],1)/1.5,np.stack([O,C[:,2]],1)/3.],-1),smooth=True,rnd=.5,flip=f) for f in(False,True)]
            [rod(g,(*c[:2],0),(*c[:2],c[2]),.05,'cleanwhite',4) for c in C[::2]]
    F,N=both(make); c=A_(walls[0][len(walls[0])//2]); return F,N,[pt('paperwall',*c[:2],c[2]*.6)]
# ---------------------------------------------------------------- hotels and blocks round the park
def banded(blocks,glass='bronzeglass',band='goldband',fh=3.5,bay=1.5):
    """blocks of dark glass with a raised band at every floor. blocks: {q: outline, z0, h, head: height of the plain band at the top, garden: trees on the roof, glass, band}"""
    def make(S,g,fine):
        for b in blocks:
            q=A_(b['q']); q=q if area(q)>0 else q[::-1]; z0,h=b.get('z0',0.),b['h']; hd=b.get('head',0.); skin(g,q,z0,h,b.get('glass',glass),b.get('fh',fh),bay); cap(g,q,h-.5,'roof_grey'); B=b.get('band',band); f=b.get('fh',fh)
            if B: slabs(g,q,np.arange(z0+f,h-hd-.5,f),f*b.get('wide',.34),.32,B,fine,True)
            if hd: slabs(g,q,[h-hd],hd,.45,B or 'sheetgrey',True,True)
            if b.get('plant'): c=q.mean(0); e=c+(q-c)*.5; prism(g,e,h-.4,h+b['plant'],'sheetgrey')
            if b.get('fins'): L=np.linalg.norm(np.roll(q,-1,0)-q,axis=1); [box(g,(*(q[i]+(q[(i+1)%len(q)]-q[i])*t/m),(z0+h)/2),(.35,.35,h-z0),0,I[b['fins']],.5) for i in range(len(q)) for m in [max(1,int(L[i]/b.get('every',6.)))] for t in range(m)]
    F,N=both(make); q=A_(blocks[0]['q']); i=int(np.argmin(q[:,1])); return F,N,[pt('floorband',*q[i],blocks[0]['h']*.6)]
def slabtower(w=60.,d=23.,h=147.,fh=2.95,crown=10.):
    """tall thin block of flats: white floor edges, brown piers at its ends and an open frame on the roof"""
    def make(S,g,fine):
        n=int((h-crown-6)//(fh*3)); z0=h-crown-n*fh*3; q=A_([(-w/2,-d/2),(w/2,-d/2),(w/2,d/2),(-w/2,d/2)]); prism(g,q,0,h-crown,'parkdark',top='roof_grey'); m=M(); r=np.random.default_rng(5)
        for k in range(3):
            slabs(m,q,[k*fh],fh*.36,.42,'panelwhite',fine,True)
            if fine: [box(m,(x,s*(d/2+.25),k*fh+fh*.5),(r.choice([1.1,1.7,2.6]),.5,fh),0,I['panelwhite'],.5) for s in(-1,1) for x in np.arange(-w/2+5,w/2-4,5.4)+r.uniform(-.8,.8)]
        for s in(-1,1):
            for x in(w/2-.9,w/2-4.2): [box(m,(e*x,s*(d/2+.35),fh*1.5),(1.5,.9,fh*3),0,I['brownpier'],.5) for e in(-1,1)]
            for y in np.linspace(-d/2+1,d/2-1,4): box(m,(s*(w/2+.35),y,fh*1.5),(.9,1.6,fh*3),0,I['brownpier'],.5)
        key=f'slab{int(w)}{int(d)}{int(fine)}'; S.lib[key]=('m',m); S.put(key,[T((0,0,z0+i*fh*3)) for i in range(n)])
        for x in np.linspace(-w/2+.6,w/2-.6,12): [box(g,(x,s*(d/2-.4),h-crown/2),(1.1,1.0,crown),0,I['brownpier'],.5) for s in(-1,1)]
        for s in(-1,1): box(g,(0,s*(d/2-.4),h-.8),(w,1.2,1.6),0,I['brownpier'],.5); box(g,(s*(w/2-.6),0,h-.8),(1.2,d,1.6),0,I['brownpier'],.5); [box(g,(s*(w/2-.6),y,h-crown/2),(1.0,1.1,crown),0,I['brownpier'],.5) for y in np.linspace(-d/2+5,d/2-5,3)]
        box(g,(0,0,h-crown+2.5),(w*.7,d*.55,5),0,I['sheetgrey'],.5)
    F,N=both(make); return F,N,[pt('crownframe',0,-d/2-.5,h-4)]
def pierflats(blocks):
    """far flats with upright strips of wall and glass and a pale box on the roof. blocks: [outline, height, wall, strip step, height of the box]"""
    S=H.Scene(); g=S.g('b')
    for q,h,wall,step,hat in blocks:
        q=A_(q); q=q if area(q)>0 else q[::-1]; prism(g,q,0,h-hat,'parkdark',top='roof_grey'); n=len(q)
        for i in range(n):
            a,b=q[i],q[(i+1)%n]; L=np.linalg.norm(b-a); m=max(1,round(L/step)); u=(b-a)/L; o=A_((u[1],-u[0]))
            for t in range(m): p=a+u*L*(t+.5)/m; W=frame((*p,(h-hat)/2),(*u,0),(*-o,0),(0,0,1)); box(g,(0,-.3,0),(L/m*.58,.6,h-hat),0,I[wall],.45+.1*(t%2),T=W)
            slabs(g,A_([a,b]),np.arange(12,h-hat,12.),.8,.7,wall,0,False)
        c=q.mean(0); e=c+(q-c)*.72; hat and prism(g,e,h-hat-.5,h,'panelivory',top='roof_grey')
    return S,None,[]
# ---------------------------------------------------------------- bridges
def tiedarch(l=36.,w=5.2,rise=13.,lean=8.5,deck=1.0,out=1):
    """white footbridge hung from one arch that leans out over the water. Runs along x, the arch on the side out"""
    def make(S,g,fine):
        x=np.linspace(-l/2,l/2,25); u=2*x/l; zd=deck+.9*(1-u**2); y0=out*(w/2+.35); A=np.c_[x*1.0,y0+out*lean*(1-u**2),deck-.4+(rise+.4)*(1-u**2)**.86]; tube(g,A,.34,'cleanwhite',10 if fine else 6)
        for s in(-1,1): tube(g,np.c_[x,np.full(25,s*w/2),zd-.25],.24,'cleanwhite',6)
        P=np.stack([np.c_[x,np.full(25,-w/2),zd],np.c_[x,np.full(25,w/2),zd]],1); grid(g,P,I['deckwood'],smooth=False,rnd=.5,flip=False); grid(g,P-[0,0,.35],I['sheetgrey'],smooth=False,rnd=.5,flip=True)
        for k in range(2,23,1 if fine else 2): rod(g,A[k],(x[k]*.72,out*w/2,np.interp(x[k]*.72,x,zd)),.035 if fine else .06,'cleanwhite',4)
        for s in(-1,1):
            tube(g,np.c_[x,np.full(25,s*(w/2-.1)),zd+1.15],.045,'satinsteel',5)
            [rod(g,(x[k],s*(w/2-.1),zd[k]),(x[k],s*(w/2-.1),zd[k]+1.15),.035,'satinsteel',4) for k in range(0,25,1 if fine else 3)]
            if fine: [tube(g,np.c_[x,np.full(25,s*(w/2-.1)),zd+z],.018,'satinsteel',3,cap=False) for z in(.3,.55,.8)]
            box(g,(s*(l/2+1.),0,deck/2-.6),(2.6,w+1.6,deck+1.3),0,I['tideconcrete'],.5)
    F,N=both(make); return F,N,[pt('leanarch',0,out*(w/2+lean),rise-.5)]
def tubebridge(l=55.,w=5.,rise=2.3,low=3.2,over=1.5,mat='satinsteel',deck=1.3):
    """arched footbridge between two big tubes that start under the deck and rise past it in the middle"""
    def make(S,g,fine):
        n=41; x=np.linspace(-l/2,l/2,n); u=2*x/l; zd=deck+rise*(1-u**2); za=deck-low+(low+rise+over)*(1-np.abs(u)**2.2)
        P=np.stack([np.c_[x,np.full(n,-w/2),zd],np.c_[x,np.full(n,w/2),zd]],1); grid(g,P,I['greydeck'],smooth=False,rnd=.5,flip=False); grid(g,P-[0,0,.4],I['sheetgrey'],smooth=False,rnd=.4,flip=True)
        for s in(-1,1):
            y=s*(w/2+.55); tube(g,np.c_[x,np.full(n,y),za],.36,mat,10 if fine else 6); tube(g,np.c_[x,np.full(n,s*w/2),zd-.2],.16,mat,6); tube(g,np.c_[x*.98,np.full(n,s*w*.30),np.minimum(zd-.5,za-.2)-.5*(1-u**2)],.18,mat,6)
            for k in range(1,n-1,1 if fine else 2):
                if abs(za[k]-zd[k])>.25: rod(g,(x[k],y,za[k]),(x[k]+(.5 if x[k]<0 else -.5),s*w/2,zd[k]-.15),.10,mat,4)
            rl=zd+1.2; tube(g,np.c_[x,np.full(n,s*(w/2-.12)),rl],.05,mat,5)
            for k in range(0,n,1 if fine else 3): rod(g,(x[k],s*(w/2-.12),zd[k]),(x[k],s*(w/2-.12),rl[k]),.04,mat,4)
            if fine: [tube(g,np.c_[x,np.full(n,s*(w/2-.12)),zd+z],.018,mat,3,cap=False) for z in(.25,.48,.71,.94)]
            for t in(-.5,0,.5): [rod(g,(s*(l/2-1),t*w*1.2,deck-low),(s*(l/2-5),t*w,deck-.1),.16,mat,5)]
            box(g,(s*(l/2+1.1),0,deck/2-1.),(3.4,w+2.2,deck+2.),0,I['tideconcrete'],.5)
    F,N=both(make); return F,N,[pt('tubearch',0,-w/2-1,deck+rise+over)]
# ---------------------------------------------------------------- on the water and along it
def watertaxi(at):
    """yellow boats with a long glass cabin: [x, y, turn]"""
    S=H.Scene(); g=S.g('b'); m=M()
    X=np.array([-6.2,-5.6,-3,1.5,4.6,6.4]); B=np.array([.2,1.35,1.55,1.55,1.15,.05]); K=np.array([.35,.1,0,0,.1,.55]); R=np.array([1.15,1.1,1.05,1.1,1.25,1.5]); [grid(m,np.stack([np.c_[X,s*B*.72,K-.35],np.c_[X,s*B,R]],1),I['taxiyellow'],smooth=True,rnd=.5,flip=s>0) for s in(-1,1)]; g_=np.stack([np.c_[X,-B,R-.1],np.c_[X,B,R-.1]],1); grid(m,g_,I['cleanwhite'],smooth=False,rnd=.5)
    for s in(-1,1): quad(m,[(-4.9,s*1.25,1.2),(3.1,s*1.25,1.2),(1.9,s*1.1,2.75),(-4.7,s*1.1,2.75)][::s*-1],'parkdark',[(0,0),(4,0),(4,1),(0,1)]); [rod(m,(x,s*1.28,1.15),(x-.1,s*1.13,2.8),.07,'taxiyellow',4) for x in(-4.9,-3.1,-1.3,.5,2.1)]
    quad(m,[(3.2,-1.2,1.2),(3.2,1.2,1.2),(1.95,1.05,2.75),(1.95,-1.05,2.75)],'parkdark',[(0,0),(2,0),(2,1),(0,1)]); box(m,(-1.4,0,2.86),(7.0,2.5,.16),.05,I['taxiyellow'],.5); tube(m,[(5.9,0,1.4),(4.1,0,2.05),(2.1,0,2.85)],.09,'taxiyellow',5); S.lib['taxiboat']=('m',m); S.put('taxiboat',[T((x,y,0),np.radians(a)) for x,y,a in at]); box(g,(at[0][0],at[0][1],.5),(.1,.1,.1),0,I['cleanwhite'],.5); return S,None,[pt('taxiboat',at[0][0],at[0][1],3.1,(0,0,1))]
def pedalboats(at,seed=4):
    """little white and blue boats with a canopy, some moored in rows"""
    S=H.Scene(); g=S.g('b'); r=np.random.default_rng(seed)
    for v,(hull,top) in enumerate((('cleanwhite','tarpblue'),('cleanwhite','cleanwhite'),('tarpblue','cleanwhite'))):
        m=M(); X=np.array([-1.5,-1.2,0,1.1,1.75]); B=np.array([.55,.72,.78,.6,.05]); [grid(m,np.stack([np.c_[X,s*B*.7,np.full(5,-.1)],np.c_[X,s*B,[.5,.5,.48,.52,.66]]],1),I[hull],smooth=True,rnd=.5,flip=s>0) for s in(-1,1)]; grid(m,np.stack([np.c_[X,-B,np.full(5,.44)],np.c_[X,B,np.full(5,.44)]],1),I['tarpblue' if v!=2 else 'cleanwhite'],smooth=False,rnd=.5); box(m,(-.3,0,.68),(.35,1.1,.5),.05,I['tarpblue'],.4); [rod(m,(x,y,.45),(x,y,1.72),.025,'satinsteel',4) for x in(-1.,.6) for y in(-.6,.6)]; box(m,(-.2,0,1.76),(2.1,1.45,.07),.03,I[top],.5); S.lib[f'pedal{v}']=('m',m)
    for v in range(3): L=[T((x,y,0),np.radians(a)) for i,(x,y,a) in enumerate(at) if i%3==v]; L and S.put(f'pedal{v}',L)
    box(g,(at[0][0],at[0][1],.3),(.1,.1,.1),0,I['cleanwhite'],.5); return S,None,[]
def paintedcourt(ring,rim,balls,z=.5,wall='greydeck'):
    """terrace by the water painted with big rounds of colour. rim: part of its edge [points] that carries steps down, balls: [x, y, radius, material] laid one over the other"""
    from shapely.geometry import Polygon,Point
    S=H.Scene(); g=S.g('b'); p=Polygon(ring); q=A_(ring); q=q if area(q)>0 else q[::-1]; prism(g,q,-1.2,z,'tideconcrete',top='shellcream'); left=p; L=[]
    for x,y,r,mat in balls[::-1]: c=Point(x,y).buffer(r,24).intersection(left); flat(g,c,z+.03,mat); left=left.difference(c.buffer(.001))
    for a,b in zip(rim[:-1],rim[1:]):
        a,b=A_(a),A_(b); u=_u(b-a); o=A_((u[1],-u[0])); Lw=np.linalg.norm(b-a)
        for k in range(4): W=frame((*((a+b)/2+o*(.35+k*.7)),z-.16-.22*k),(*u,0),(*-o,0),(0,0,1)); box(g,(0,0,0),(Lw,.7,.3),0,I[wall],.4+.1*(k%2),T=W)
    return S,None,[pt('paintcourt',*p.centroid.coords[0],z+.3,(0,0,1))]
def reliefhouse(w=17.,d=8.,h=6.,low=(9.,7.,3.6)):
    """pale green house with a slanting rack of dark panels on its roof and a lower wing with a bright green roof"""
    def make(S,g,fine):
        for (x0,x1,hh) in((-w/2,w/2,h),(w/2,w/2+low[0],low[2])):
            box(g,((x0+x1)/2,0,hh/2),(x1-x0,d,hh),0,I['mintpaint'],.5); box(g,((x0+x1)/2,0,hh+.05),(x1-x0-.5,d-.5,.12),0,I['roof_green'],.9); [box(g,((x0+x1)/2,s*(d/2-.1),hh+.3),(x1-x0,.2,.6),0,I['tealpaint'],.5) for s in(-1,1)]; [box(g,(x,0,hh+.3),(.2,d,.6),0,I['tealpaint'],.5) for x in(x0+.1,x1-.1)]
            for x in np.arange(x0+1.6,x1-1,3.1): [(box(g,(x,s*(d/2+.02),z),(1.9,.08,1.2),0,I['parkdark'],.5),fine and box(g,(x,s*(d/2+.05),z),(.07,.1,1.2),0,I['cleanwhite'],.5)) for s in(-1,1) for z in np.arange(1.7,hh-.6,2.9)]
        A=np.radians(17); W=T((-1.2,-.4,h+1.9),rx=A); box(g,(0,0,0),(w*.72,d*.95,.14),0,I['solarblue'],.35,T=W)
        if fine: [box(g,(x,0,.09),(.05,d*.95,.03),0,I['satinsteel'],.5,T=W) for x in np.arange(-w*.36,w*.37,1.02)]; [box(g,(0,y,.09),(w*.72,.05,.03),0,I['satinsteel'],.5,T=W) for y in np.linspace(-d*.47,d*.47,5)]
        [rod(g,(x,y,h),(x,y,h+1.9+np.tan(A)*(y+.4)),.07,'satinsteel',4) for x in(-w*.34,0-1.2,w*.28) for y in(-d*.4,d*.4)]
    F,N=both(make); return F,N,[pt('solarrack',-1,-d/2,h+1.6)]
def crescent(r=12.,w=5.,a0=0.,a1=140.,h=3.4,n=9):
    """curved white shelter: a thin roof over one row of posts and a low wall behind"""
    def make(S,g,fine):
        A=np.radians(np.linspace(a0,a1,24 if fine else 12)); P=lambda q,z:np.c_[q*np.cos(A),q*np.sin(A),z]; U=np.linspace(0,1,5); Z=[h+.75*np.sin(np.pi*u*.9) for u in U]; G=np.stack([P(r-w/2+w*u,np.full(len(A),z)) for u,z in zip(U,Z)],1); grid(g,G,I['cleanwhite'],smooth=True,rnd=.5,flip=False); grid(g,G-[0,0,.16],I['cleanwhite'],smooth=True,rnd=.5,flip=True); tube(g,P(r-w/2,np.full(len(A),h-.08)),.12,'cleanwhite',6); tube(g,P(r+w/2,np.full(len(A),Z[-1]-.08)),.12,'cleanwhite',6)
        B=np.stack([P(r+w*.3,np.zeros(len(A))),P(r+w*.3,np.full(len(A),1.1))],1); [grid(g,B,I['fairgrey'] if 'fairgrey' in I else I['tideconcrete'],smooth=True,rnd=.5,flip=f) for f in(False,True)]
        for a in np.radians(np.linspace(a0+3,a1-3,n)): rod(g,((r+w*.2)*np.cos(a),(r+w*.2)*np.sin(a),0),((r+w*.05)*np.cos(a),(r+w*.05)*np.sin(a),h+.6),.13,'cleanwhite',6)
    F,N=both(make); return F,N,[]
def leafpod(h=8.,w=5.,d=3.,lean=.9):
    """dark leaf of steel mesh standing on the grass"""
    def make(S,g,fine):
        Z=np.linspace(0,h,15 if fine else 8); u=Z/h; k=np.sin(np.pi*np.clip(u*.86+.14,0,1))**.75; a=np.linspace(0,2*np.pi,(24 if fine else 12)+1)[:-1]; ring=lambda s,z,t:np.c_[np.sign(np.cos(a))*np.abs(np.cos(a))**1.4*w/2*s+lean*t*t,np.sin(a)*d/2*s,np.full(len(a),z)]; R=[ring(max(s,.02),z,t) for s,z,t in zip(k,Z,u)]; loft(g,R,'parkdark',rnd=.35,smooth=True)
        for j in range(0,len(a),2 if fine else 3): tube(g,[r[j]*[1.01,1.02,1] for r in R],.05,'blackmetal',4)
        if fine: [tube(g,np.r_[r,r[:1]]*[1.01,1.02,1],.035,'blackmetal',3) for r in R[1:-1]]
    F,N=both(make); return F,N,[pt('leafpod',0,-d/2-.2,h*.5)]
def whitecage(w=6.,d=5.,h=4.6):
    """white frame of slats round a vent, a cross of beams on top"""
    def make(S,g,fine):
        for x in(-w/2,w/2): [box(g,(x,y,h/2),(.28,.28,h),0,I['cleanwhite'],.5) for y in(-d/2,d/2)]
        for z in(h-.15,.35): [box(g,(0,s*d/2,z),(w,.26,.3),0,I['cleanwhite'],.5) for s in(-1,1)]; [box(g,(s*w/2,0,z),(.26,d,.3),0,I['cleanwhite'],.5) for s in(-1,1)]
        for s in(-1,1): rod(g,(-w/2,s*d/2,h-.15),(w/2,-s*d/2,h-.15),.13,'cleanwhite',4)
        for z in np.arange(.8,h-.4,.45 if fine else .9): [box(g,(0,s*d/2,z),(w,.06,.2),0,I['cleanwhite'],.45) for s in(-1,1)]; [box(g,(s*w/2,0,z),(.06,d,.2),0,I['cleanwhite'],.45) for s in(-1,1)]
        box(g,(0,0,h*.35),(w*.55,d*.55,h*.7),0,I['sheetgrey'],.5)
    F,N=both(make); return F,N,[]
def glassvault(l=30.,w=11.,h=6.5,every=2.2):
    """long glass barrel over the steps down to the station"""
    def make(S,g,fine):
        a=np.linspace(0,np.pi,13 if fine else 8); n=int(round(l/every)); X=np.linspace(-l/2,l/2,n+1); pr=np.c_[-np.cos(a)*w/2,np.sin(a)**.9*h]; grid(g,np.stack([np.c_[np.full(len(a),x),pr] for x in(-l/2,l/2)],0),I['vaultglass'],uv=np.stack([np.c_[np.full(len(a),x),a*w/2] for x in(-l/2,l/2)],0),smooth=True,rnd=.5,flip=False)
        for x in X: tube(g,np.c_[np.full(len(a),x),pr*1.01],.11,'cleanwhite',5 if fine else 4)
        for k in range(1,len(a)-1,2): rod(g,(-l/2,*pr[k]*1.01),(l/2,*pr[k]*1.01),.06,'cleanwhite',4)
        for s in(-1,1): box(g,(0,s*w/2,.4),(l,.3,.8),0,I['tideconcrete'],.5)
    F,N=both(make); return F,N,[]
def woodraft(ring,z=-.55,t=.6,rail=(),top='deckwood'):
    """low timber deck on the water with a rail along the lines given"""
    S=H.Scene(); g=S.g('b'); q=A_(ring); q=q if area(q)>0 else q[::-1]; prism(g,q,z-t,z,'blackmetal',top=top)
    for L in rail:
        L=A_(L)
        for a,b in zip(L[:-1],L[1:]):
            n=max(1,int(np.linalg.norm(b-a)/2.)); [rod(g,(*(a+(b-a)*k/n),z),(*(a+(b-a)*k/n),z+1.1),.04,'brownrail',4) for k in range(n+1)]; [rod(g,(*a,z+y),(*b,z+y),r,'brownrail',4) for y,r in((1.1,.05),(.55,.03))]
    return S,None,[]
def tiles(g,p,z,mat,size=45.):
    """fill a wide web of paths square by square; one outline with hundreds of holes does not fill cleanly"""
    from shapely.geometry import box as rect
    x0,y0,x1,y1=p.bounds
    for x in np.arange(x0,x1,size):
        for y in np.arange(y0,y1,size):
            q=p.intersection(rect(x,y,x+size,y+size)); q.is_empty or flat(g,q,z,mat,.5)
def parkways(groups,z=.05,cut=None,curb='longgranite'):
    """paths laid as clean bands. groups: [lines [[points, width]...], material, height above the grass]; an earlier group lies over a later one. cut: outlines kept free"""
    from shapely.geometry import LineString,Polygon; from shapely.ops import unary_union
    S=H.Scene(); g=S.g('b'); hole=unary_union([Polygon(c).buffer(0) for c in cut or []]); done=None
    for L,mat,up in groups:
        p=unary_union([LineString(q).buffer(w/2,quad_segs=3,cap_style=2,join_style=1) for q,w in L]).buffer(.6,quad_segs=2).buffer(-.6,quad_segs=2).difference(hole)
        if done is not None: p=p.difference(done)
        p=p.simplify(.12); tiles(g,p,z+up,mat); done=p if done is None else done.union(p.buffer(.01))
        for q in polys(p):
            for r in (q.exterior,*q.interiors):
                R=np.array(r.coords); [quad(g,[(*a,-.05),(*b,-.05),(*b,z+up),(*a,z+up)],curb) for a,b in zip(R[:-1],R[1:]) if np.linalg.norm(b-a)>.3] if up>0 else None
    return S,None,[]
def canaledge(rings,top=.14,low=-1.9,cope=.75,rail=(),wall='granitewall'):
    """granite walls of the canal under a flat coping, with posts and a cable along some stretches. rings: [outline, 1 for the outer bank or -1 for an island]"""
    S=H.Scene(); g=S.g('b')
    for q,s in rings:
        q=A_(q); q=q if (area(q)>0)==(s>0) else q[::-1]; i_=off(q,-.22); o=off(q,cope); n=len(q); L=np.r_[0,np.cumsum(np.linalg.norm(np.roll(q,-1,0)-q,axis=1))]
        for k in range(n):
            j=(k+1)%n; a,b=i_[k],i_[j]; quad(g,[(*b,low),(*a,low),(*a,top),(*b,top)],wall,[(L[k+1],low),(L[k],low),(L[k],top),(L[k+1],top)]); quad(g,[(*a,top),(*o[k],top),(*o[j],top),(*b,top)],'longgranite',[(L[k],0),(L[k],cope),(L[k+1],cope),(L[k+1],0)]); quad(g,[(*o[k],top),(*o[k],-.1),(*o[j],-.1),(*o[j],top)],'longgranite')
    for q in rail:
        q=A_(q); L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(q,axis=0),axis=1))]; t=np.linspace(0,L[-1],max(2,int(L[-1]/2.6))+1); P=np.c_[np.interp(t,L,q[:,0]),np.interp(t,L,q[:,1])]; [rod(g,(*a,top),(*a,top+1.05),.06,'satinsteel',4) for a in P]; [rod(g,(*a,top+h),(*b,top+h),r,'satinsteel',3) for a,b in zip(P[:-1],P[1:]) for h,r in((1.02,.035),(.62,.02),(.3,.02))]
    return S,None,[]
def waveroofs(l=120.,w=90.,h=(20.,15.,11.),low=6.,mat='seamgrey',at=(0.,0.)):
    """hall under long roofs that rise and fall like swells, glass at the ends"""
    def make(S,g,fine):
        n=len(h); W=w/n; x=np.linspace(-l/2,l/2,33 if fine else 17)
        for k in range(n):
            y0=-w/2+k*W; v=np.linspace(0,1,13 if fine else 8); Z=low+(h[k]-low)*np.sin(np.pi*v)[None]*(.72+.28*np.cos((x/l*2+.25*k)*np.pi))[:,None]; G=np.stack([np.broadcast_to(x[:,None],Z.shape),np.broadcast_to(y0+W*v,Z.shape),Z],-1); uv=np.stack([G[...,0],np.broadcast_to(v*W*1.1,Z.shape)],-1); grid(g,G,I[mat],uv=uv,smooth=True,rnd=.4+.2*(k%2),flip=False); grid(g,G-[0,0,.5],I['sheetgrey'],smooth=True,rnd=.4,flip=True)
            for e,f in((0,1),(-1,-1)): R=G[e]-[0,0,.4]; B=R*[1,1,0]; grid(g,np.stack([B,R],1),I['parkdark'],uv=np.stack([np.c_[R[:,1]/1.5,0*R[:,2]],np.c_[R[:,1]/1.5,R[:,2]/3.]],1),smooth=False,rnd=.5,flip=f>0)
            fine and [tube(g,G[i]+[0,0,.1],.09,'zincsteel',3) for i in range(0,len(x),2)]
        for s in(-1,1): quad(g,[(-l/2*s,s*w/2,0),(l/2*s,s*w/2,0),(l/2*s,s*w/2,low),(-l/2*s,s*w/2,low)][::-1],'parkdark',[(0,0),(l/1.5,0),(l/1.5,2),(0,2)])
        for m in S.m.values(): m.v=[np.asarray(v)+[*at,0] for v in m.v]
    F,N=both(make); return F,N,[pt('waveroof',at[0]-l/2,at[1],h[0]-2)]
def streets(ways,zebra=(),z=.17,mat='tarmac'):
    """wide avenues: asphalt with a low kerb, lane lines and crossings. ways: [line, width, number of lanes, 1 when both directions share it]; zebra: [start, end] as one walks"""
    from shapely.geometry import LineString; from shapely.ops import unary_union
    S=H.Scene(); g=S.g('b'); L=[LineString(q) for q,*_ in ways]; p=unary_union([l.buffer(w/2,quad_segs=4,cap_style=1,join_style=1) for l,(_,w,*_) in zip(L,ways)]).buffer(2.5,quad_segs=3).buffer(-2.5,quad_segs=3).simplify(.12); tiles(g,p,z,mat,60.)
    for q in polys(p):
        for r in (q.exterior,*q.interiors):
            R=np.array(r.coords); [quad(g,[(*a,-.05),(*b,-.05),(*b,z),(*a,z)],'longgranite') for a,b in zip(R[:-1],R[1:]) if np.linalg.norm(b-a)>.3]
    Z=unary_union([LineString(a_).buffer(4.6) for a_ in zebra]) if len(zebra) else None
    def stripe(a,b,w,m): u=_u(b-a); n=np.array([-u[1],u[0]])*w/2; quad(g,[(*(a-n),z+.02),(*(b-n),z+.02),(*(b+n),z+.02),(*(a+n),z+.02)],m)
    for i,(l,(_,w,n,two)) in enumerate(zip(L,ways)):
        rest=unary_union([m.buffer(k[1]/2+1.) for j,(m,k) in enumerate(zip(L,ways)) if j!=i and not (m.touches(l) and abs(_bend(l,m))<.35)]+([Z] if Z is not None else []))
        for k in range(1,n):
            o=-w/2+.4+(w-.8)*k/n; c=l.offset_curve(o) if abs(o)>.05 else l; c=c.difference(rest); mid=two and k*2==n
            for c_ in getattr(c,'geoms',[c]):
                if c_.length<8: continue
                for t in np.arange(1.,c_.length-4,400. if mid else 9.):
                    e=min(t+(c_.length if mid else 3.4),c_.length); ts=[t,*[d for d in np.cumsum(np.linalg.norm(np.diff(np.array(c_.coords),axis=0),axis=1)) if t<d<e],e]; P=[A_(c_.interpolate(x).coords[0]) for x in ts]; [stripe(a,b,.3 if mid else .2,'yellow' if mid else 'white') for a,b in zip(P[:-1],P[1:]) if np.linalg.norm(b-a)>.05]
    for a_ in zebra:
        a,b=A_(a_[0]),A_(a_[-1]); d=np.linalg.norm(b-a); u=_u(b-a); n=np.array([-u[1],u[0]])
        for t in np.arange(.6,d-.6,1.1): c=a+u*(t+.27); stripe(c-n*2.6,c+n*2.6,.55,'white')
    return S,None,[]
def _bend(l,m):
    """turn in radians between two lines that meet end to end"""
    f=lambda c:np.array(c.coords); a,b=f(l),f(m); E=[(a[0]-a[1],b[0]-b[1],a[0],b[0]),(a[0]-a[1],b[-1]-b[-2],a[0],b[-1]),(a[-1]-a[-2],b[0]-b[1],a[-1],b[0]),(a[-1]-a[-2],b[-1]-b[-2],a[-1],b[-1])]; u,v,*_=min(E,key=lambda e:np.linalg.norm(e[2]-e[3])); return np.arccos(np.clip(-_u(u)@_u(v),-1,1))
def shorestones(at,mat='pebblegrey',seed=3):
    """weathered boulders set close together. at: [x, y, size, height of its foot]"""
    S=H.Scene(); g=S.g('b'); r=np.random.default_rng(seed)
    for v in range(4): m=M(); boulder(m,(0,0,0),(1.,.72,.8+.22*v),mat,seed+v,9); S.lib[f'rock{v}']=('m',m)
    L=[[] for _ in range(4)]
    for k,(x,y,d,z) in enumerate(at): W=T((x,y,z),r.uniform(0,6.3)); W[:3,:3]*=d; L[k%4].append(W)
    for v in range(4): L[v] and S.put(f'rock{v}',L[v])
    box(g,(at[0][0],at[0][1],at[0][3]),(.1,.1,.1),0,I[mat],.5); return S,None,[]
def promenade(benches=(),shades=(),lamps=(),parasols=(),tents=()):
    """things that stand along the water: long red-brown benches, dark slatted shades over seats, lamps, white parasols. each: [x, y, turn]"""
    S=H.Scene(); g=S.g('b'); put=lambda k,m,L:(S.lib.__setitem__(k,('m',m)),S.put(k,[T((x,y,0),np.radians(a)) for x,y,a in L])) if len(L) else None
    m=M(); [box(m,(x,0,.2),(.3,.5,.4),0,I['tideconcrete'],.5) for x in(-2.6,0,2.6)]; [box(m,(0,y,.45),(6.,.12,.07),0,I['redwood'],.5) for y in(-.2,-.05,.1,.25)]; put('longbench',m,benches)
    m=M(); [box(m,(x,y,1.35),(.16,.16,2.7),0,I['blackmetal'],.5) for x in(-2.7,2.7) for y in(-1.2,1.2)]; [box(m,(0,y,2.72),(6.2,.14,.2),0,I['blackmetal'],.5) for y in(-1.2,1.2)]; [box(m,(x,0,2.87),(.07,3.1,.13),0,I['plumdeck'],.5) for x in np.arange(-2.9,2.95,.42)]; box(m,(0,.7,.45),(4.6,.5,.1),0,I['redwood'],.5); [box(m,(x,.7,.2),(.2,.4,.4),0,I['tideconcrete'],.5) for x in(-1.8,1.8)]; put('shade',m,shades)
    m=M(); lathe(m,[(.11,0),(.07,.6),(.055,4.6)],6,I['blackmetal'],cap=False); lathe(m,[(.05,4.6),(.24,4.75),(.20,5.05),(.33,5.1),(.05,5.3)],8,I['cleanwhite']); put('parklamp',m,lamps)
    m=M(); lathe(m,[(1.75,2.35),(.9,2.72),(.06,3.0)],8,I['cleanwhite'],cap=False); lathe(m,[(1.72,2.3),(.05,2.9)],8,I['shellcream'],cap=False); lathe(m,[(.05,0),(.05,2.9)],5,I['satinsteel'],cap=False); lathe(m,[(.55,.72),(.55,.76)],8,I['cleanwhite']); [box(m,(np.cos(a)*1.05,np.sin(a)*1.05,.24),(.42,.42,.48),0,I['blackmetal'],.5) for a in np.arange(4)*np.pi/2+.4]; put('parasol',m,parasols)
    for L in(benches,shades,lamps,parasols):
        if len(L): box(g,(L[0][0],L[0][1],.3),(.1,.1,.1),0,I['tideconcrete'],.5); break
    return S,None,[]
def poolthings(walks,ring):
    """narrow golden walk and white bridge over the black pool, and the round well that stands in it. walks: [x0, y0, x1, y1, width, material]"""
    S=H.Scene(); g=S.g('b')
    for x0,y0,x1,y1,w,mat in walks:
        a,b=A_((x0,y0)),A_((x1,y1)); u=_u(b-a); L=np.linalg.norm(b-a); W=frame((*((a+b)/2),.1),(*u,0),(-u[1],u[0],0),(0,0,1)); box(g,(0,0,0),(L,w,.22),0,I[mat],.5,T=W); [box(g,(0,s*w/2,.5),(L,.05,.9),0,I['vaultglass'],.5,T=W) for s in(-1,1)]
    x,y,r=ring; a=np.linspace(0,2*np.pi,25)[:-1]; c=lambda k,z:np.c_[x+k*np.cos(a),y+k*np.sin(a),np.full(24,z)]; loft(g,[c(r,-.5),c(r,1.5),c(r-.35,1.5),c(r-.35,-.4)],'zincwhite',rnd=.5,smooth=False); return S,None,[]
MAKE=dict(streets=streets,shorestones=shorestones,promenade=promenade,poolthings=poolthings,parkways=parkways,canaledge=canaledge,waveroofs=waveroofs,crescent=crescent,leafpod=leafpod,whitecage=whitecage,glassvault=glassvault,woodraft=woodraft,parktower=parktower,wavetower=wavetower,tritower=tritower,threebowls=threebowls,stripeplaza=stripeplaza,foldedhall=foldedhall,ribbonwalls=ribbonwalls,banded=banded,slabtower=slabtower,pierflats=pierflats,tiedarch=tiedarch,tubebridge=tubebridge,watertaxi=watertaxi,pedalboats=pedalboats,paintedcourt=paintedcourt,reliefhouse=reliefhouse)
