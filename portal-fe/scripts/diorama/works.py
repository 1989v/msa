"""Stonework of a precinct: sunken ponds and channels with their banks, railings, bridges, platforms in front of halls, chimneys, court stones.
Makers follow landmarks.py: local axes front = -Y, x right, z up, metres, returning (far, near, parts)."""
import numpy as np, hanok as H
from kit import *
from parts import I
FR=(0,-1.,0)
pt=lambda k,x,y,z,n=FR:(k,np.array([x,y,z],float),np.asarray(n,float))
def beam(g,a,b,w,h,mat):
    """square bar between two points"""
    a,b=np.asarray(a,float),np.asarray(b,float); d=b-a; L=np.linalg.norm(d); y=d/L; x=np.cross(y,(0,0,1.)); x/=np.linalg.norm(x); z=np.cross(x,y); box(g,(0,0,0),(w,L,h),0,I[mat],T=frame((a+b)/2,x,y,z))
def octo(g,a,b,r,mat,n=8):
    a,b=np.asarray(a,float),np.asarray(b,float); d=b-a; L=np.linalg.norm(d); z=d/L; x=np.cross(z,(0,0,1.)); x/=np.linalg.norm(x); m=M(); lathe(m,[(r,0),(r,L)],n,I[mat],cap=False,rot=np.pi/n,smooth=False); g.merge(m,frame(a,x,np.cross(z,x),z))
def along(p,step):
    """points at even spacing on every leg of a path, corners included; each with the direction of its leg"""
    p=np.asarray(p,float); o=[]
    for a,b in zip(p[:-1],p[1:]): n=max(1,int(round(np.linalg.norm(b-a)/step))); o+=[(a+(b-a)*i/n,(b-a)/np.linalg.norm(b-a)) for i in range(n)]
    return o+[(p[-1],o[-1][1])]
def rail(g,p,h=.95,step=1.9,mat='stone',fine=False):
    """railing on a path (x, y, z of the floor). Stone: posts with rounded heads, lotus struts and an eight-sided bar. Red: timber with three bars"""
    P_=along(p,step)
    if mat!='stone':
        for q,d in P_: box(g,q+[0,0,h/2],(.10,.10,h),0,I[mat])
        for (a,_),(b,_) in zip(P_[:-1],P_[1:]): [beam(g,a+[0,0,h*k],b+[0,0,h*k],.06,.07,mat) for k in((.12,.5,.92) if fine else (.5,.92))]
        return
    for q,d in P_:
        a=np.arctan2(d[1],d[0]); box(g,q+[0,0,h*.42],(.21,.21,h*.84),0,I['stone'],T=None) if abs(np.sin(2*a))<.1 else box(g,(0,0,h*.42),(.21,.21,h*.84),0,I['stone'],T=T(q,rz=a)); lathe(g,[(.08,0),(.125,.06),(.12,.17),(.04,.24)] if fine else [(.10,0),(.12,.12),(.04,.22)],8 if fine else 5,I['stone'],c=q+[0,0,h*.84])
    for (a,_),(b,_) in zip(P_[:-1],P_[1:]):
        octo(g,a+[0,0,h*.66],b+[0,0,h*.66],.075,'stone',8 if fine else 4); beam(g,a+[0,0,.05],b+[0,0,.05],.24,.14,'stone')
        if np.linalg.norm(b-a)>1.2: m=(a+b)/2; lathe(g,[(.10,.1),(.05,h*.32),(.12,h*.58)],6 if fine else 4,I['stone'],c=m)
def flight(g,c,y,z,wd,h,sides=True,W=np.eye(4)):
    """stone steps running down to the front from (c, y) at height z+h"""
    m=max(2,int(round(h/.17)))
    for k in range(m): zz=h*(1-(k+1)/(m+1)); box(g,(c,y-.17-.33*k,z+zz/2-.1),(wd,.35,zz+.2),0,I['stone'],T=W)
    for s in(-1,1) if sides else (): extrude(g,np.array([(0,-.1),(.33*(m+.7),-.1),(.33*(m+.7),.12),(0,h+.05)]),.32,I['stone'],T=W@T((0,0,z))@frame((c+s*(wd/2+.16),y,0),(0,-1,0),(1,0,0),(0,0,1)))
def fore(g,h,f,fine=False):
    """platform in front of a hall: half width w, depth d, height h, steps [[x, width]…] in front, side steps, railing"""
    t=H.tiers(h)[0]; y0=-(h.d/2+(t.cor-.55)); w,d,z=f['w'],f['d'],f['h']; W=np.eye(4)
    H.ashlar(g,W,-w+.08,w-.08,y0-d+.08,y0+.1,-2.4,z-.2); H.ashlar(g,W,-w,w,y0-d,y0+.1,z-.2,z,'stone','slab')
    for x,wd in f.get('steps',[[0,3.6]]): flight(g,x,y0-d,0,wd,z)
    if f.get('side'): [flight(g,0,0,0,f['side'],z,W=T((s*w,y0-d*.45,0),rz=s*np.pi/2)) for s in(-1,1)]
    if f.get('rail'):
        st=sorted((x-wd/2-.2,x+wd/2+.2) for x,wd in f.get('steps',[[0,3.6]])); e=.18; q=[(-w+e,y0-d*.02,z),(-w+e,y0-d+e,z)]; runs=[]
        for a,b in st: q.append((a,y0-d+e,z)); runs.append(q); q=[(b,y0-d+e,z)]
        q+=[(w-e,y0-d+e,z),(w-e,y0-d*.02,z)]; runs.append(q); [rail(g,r_,.72 if f['rail']!='stone' else .95,1.5,f['rail'],fine) for r_ in runs if np.linalg.norm(np.subtract(r_[-1],r_[0]))>.4]
    return [('woldae',np.array([w*.55,y0-d,z*.55]),np.array(FR))]
def bridge(l=13.,w=10.,deep=1.7,arches=2,camber=.35,railing='stone',thick=.6,lanes=True):
    """deck along y. With arches the sides are solid masonry; without, a slab on stone piers"""
    def make(fine):
        S=H.Scene(); g=S.g('far' if not fine else 'bridge'); n=9; Y=np.linspace(-l/2,l/2,n); Z=.06+camber*(1-(2*Y/l)**2); W=T(rz=np.pi/2)   # profile axis u runs along +y
        if arches:
            pr=[(-l/2,-deep)]; a_=(l-2.4)/arches; aw=a_*.80
            for i in range(arches): c=-l/2+1.2+a_*(i+.5); hh=min(aw/2,deep*.86); t=np.linspace(np.pi,0,9); pr+=[(c+np.cos(t_)*aw/2,-deep+np.sin(t_)*hh) for t_ in t]
            pr+=[(l/2,-deep)]+[(y,z-.02) for y,z in zip(Y[::-1],Z[::-1])]; m=M(); extrude(m,np.array(pr),w,I['ashlar'],T=W); import place as PL; PL.metric(m); g.merge(m)
        else:
            m=M(); extrude(m,np.r_[np.c_[Y,Z-thick],np.c_[Y,Z-.02][::-1]],w,I['ashlar'],T=W); import place as PL; PL.metric(m); g.merge(m); k=max(1,int(l/4))
            for i in range(k): y=-l/2+l*(i+1)/(k+1); [box(g,(x,y,-deep/2-.1),(.6,.5,deep),0,I['stone']) for x in np.linspace(-w/2+.5,w/2-.5,max(2,int(w/1.8)))]
        X=np.array([-w/2,-w*.16,w*.16,w/2]) if lanes and w>6 else np.array([-w/2,w/2]); 
        for a,b,up in [(X[i],X[i+1],.10 if len(X)==4 and i==1 else 0) for i in range(len(X)-1)]:
            grid(g,np.stack([np.c_[np.full(n,a),Y,Z+up],np.c_[np.full(n,b),Y,Z+up]],0),I['slab'],uv=np.stack([np.c_[np.full(n,a),Y],np.c_[np.full(n,b),Y]]),smooth=False,flip=False)
            if up: [grid(g,np.stack([np.c_[np.full(n,x),Y,Z],np.c_[np.full(n,x),Y,Z+up]],0),I['stone'],smooth=False,flip=x>0) for x in(a,b)]
        for s in(-1,1): rail(g,np.c_[np.full(n,s*(w/2-.2)),Y,Z],1.0,1.25 if n<3 else 1.6,railing,fine)
        return S
    F=make(False); return F,make(True),[pt('dongjaseokju',w/2-.2,-l*.2,.75+camber*.8,(1,0,0))]+([pt('hongye',w/2,-l/2+1.2+(l-2.4)/arches*.5,-.3,(1,0,0))] if arches else [])
def footbridge(l=32.,w=1.65,rise=1.9,deep=1.2,mat='white'):
    """arched timber bridge along y"""
    def make(fine):
        S=H.Scene(); g=S.g('far' if not fine else 'bridge'); n=17; Y=np.linspace(-l/2,l/2,n); z=lambda y:.15+rise*(1-(2*y/l)**2); P_=np.c_[Y*0,Y,z(Y)]
        grid(g,np.stack([P_+[-w/2,0,0],P_+[w/2,0,0]],0),I['pine'],smooth=False); grid(g,np.stack([P_+[-w/2,0,-.1],P_+[w/2,0,-.1]],0),I['pine'],smooth=False,flip=True)
        for s in(-1,1):
            for dz,h in((-.17,.30),(.42,.05),(.88,.08)): sweep(g,[(-.05,-h/2),(.05,-h/2),(.05,h/2),(-.05,h/2)],P_+[s*w/2,0,dz],I[mat])
            for y in np.linspace(-l/2,l/2,int(l/1.6)+1): box(g,(s*w/2,y,z(y)+.42),(.09,.09,.95),0,I[mat])
        for y in np.arange(-l/2+3,l/2-2.9,(l-6)/7): [box(g,(s*w*.42,y,(z(y)-deep)/2-.05),(.18,.18,z(y)+deep),0,I[mat]) for s in(-1,1)]; box(g,(0,y,z(y)-.35),(w,.14,.16),0,I[mat])
        return S
    return make(False),make(True),[pt('dongjaseokju',w/2,-l*.2,rise*.8+.9,(1,0,0))]
def smoke(g,c,s=.17):
    lathe(g,[(s,0),(s*1.05,.30),(s*.85,.34)],6,I['tile'],c=c); lathe(g,[(s*1.3,.34),(s*.9,.44),(s*.2,.56)],6,I['tile'],c=c)
def chimney(r=.88,h=2.6,sides=6):
    """brick chimney with pictures set in lime, small tiled roof and clay smoke pots"""
    S=H.Scene(); g=S.g('far'); n=sides; ph=np.pi/n; ap=r*np.cos(np.pi/n); lathe(g,[(r*1.12,-.8),(r*1.12,.22)],n,I['stone'],smooth=False,rot=ph)
    for k in range(n):
        a=k*2*np.pi/n; W=T(rz=a); s=r*np.sin(np.pi/n); quad=lambda x0,x1,z0,z1,o,m,uv=None:g.add(np.array([(x0,-ap-o,z0),(x1,-ap-o,z0),(x1,-ap-o,z1),(x0,-ap-o,z1)])@W[:3,:3].T,[[0,1,2,3]],[uv or [(x0,z0),(x1,z0),(x1,z1),(x0,z1)]],I[m])
        quad(-s,s,.22,h,0,'brickred'); quad(-s*.72,s*.72,h*.34,h*.80,.015,'plaster'); quad(-s*.60,s*.60,h*.38,h*.76,.025,'brickwall'); quad(-s*.70,s*.70,h*.12,h*.27,.015,'brickwall'); quad(-s*.70,s*.70,h*.85,h*.95,.015,'plaster')
    lathe(g,[(r*1.02,h),(r*1.30,h+.10),(r*1.32,h+.16)],n,I['wood'],smooth=False,rot=ph,cap=False); lathe(g,[(r*1.36,h+.14),(r*.9,h+.38),(r*.42,h+.62)],n,I['tile'],smooth=False,rot=ph); [smoke(g,(x*r*.22,y*r*.22,h+.58)) for x,y in((-1,-1),(1,-1),(1,1),(-1,1))]
    return S,None,[pt('gulttuk',0,-ap,h*.6)]
def screen(w=3.81,d=.65,h=2.36):
    """wide brick chimney standing out of a wall, its face a picture in clay"""
    S=H.Scene(); g=S.g('far'); H.ashlar(g,np.eye(4),-w/2-.1,w/2+.1,-d-.1,.1,-.8,.28); H.ashlar(g,np.eye(4),-w/2,w/2,-d,0,.28,h,'brickred','brickred'); q=lambda x0,x1,z0,z1,o,m:g.add([(x0,-d-o,z0),(x1,-d-o,z0),(x1,-d-o,z1),(x0,-d-o,z1)],[[0,1,2,3]],[[(x0,z0),(x1,z0),(x1,z1),(x0,z1)]],I[m]); q(-w*.42,w*.42,.75,1.85,.02,'plaster'); q(-w*.40,w*.40,.79,1.81,.03,'orange')
    import landmarks as L; L.pitched(g,w,d,h,.34,'tile',.22,T((0,-d/2,0))); [smoke(g,(-w*.40+w*.8*i/9,-d/2,h+.30),.12) for i in range(10)]; return S,None,[pt('gulttuk',0,-d,1.3)]
def steps_garden(w=30.,rows=((2.2,.75),(2.2,.7),(2.3,.7),(4.,.65)),chimneys=()):
    """planted stone terraces climbing to the back"""
    S=H.Scene(); g=S.g('far'); y=z=0; at=[]
    for d,h in rows: at.append((y+d*.62,z+h)); H.ashlar(g,np.eye(4),-w/2,w/2,y,y+d+.4,-.8,z+h-.02,'ashlar','lawn'); H.ashlar(g,np.eye(4),-w/2-.04,w/2+.04,y-.05,y+.38,z+h-.18,z+h+.02,'stone','stone'); y+=d; z+=h
    P=[pt('hwagye',w*.3,0,rows[0][1]*.6)]
    for x,i in chimneys:
        c=chimney(); g.merge(c[0].g('far'),T((x,*at[i]))); P=P if len(P)>1 else P+[pt('gulttuk',x,at[i][0]-.8,at[i][1]+1.6)]
    return S,None,P
def ranks(a=6.4,l=44.,n=12):
    """two rows of rank stones beside the royal way"""
    S=H.Scene(); g=S.g('far')
    for s in(-1,1):
        for i in range(n): y=l/2-l*i/(n-1); box(g,(s*a,y,.10),(.62,.46,.24),0,I['stone']); box(g,(s*a,y,.62),(.34,.22,.90),0,I['granite'])
    return S,None,[pt('pumgyeseok',a,-l/2,.8)]
def haetae(h=1.75,base=1.45):
    """seated guardian beast on a pedestal"""
    import landmarks as L
    def make(tris):
        S=H.Scene(); g=S.g('far'); H.ashlar(g,np.eye(4),-1.05,1.05,-1.5,1.5,-.6,.35,'granite','granite'); H.ashlar(g,np.eye(4),-.82,.82,-1.25,1.25,.35,base-.18,'granite','granite'); H.ashlar(g,np.eye(4),-.95,.95,-1.4,1.4,base-.18,base,'granite','granite'); return S
    S=make(0); g=S.g('far'); a=h/1.75
    n=48; ax=np.linspace(-1.25,1.25,n); Z=np.linspace(-.05,1.95,n); X,Y,Zz=np.meshgrid(ax,ax,Z,indexing='ij'); d=np.full(X.shape,9.)
    def ball(c,r,k=.12):
        nonlocal d; c,r=np.array(c,float),np.broadcast_to(np.array(r,float),3); q=np.sqrt(((X-c[0])/r[0])**2+((Y-c[1])/r[1])**2+((Zz-c[2])/r[2])**2); e=(q-1)*r.min(); h_=np.clip(.5+.5*(d-e)/k,0,1); d=d*(1-h_)+e*h_-k*h_*(1-h_)
    ball((0,.45,.52),(.52,.62,.50)); ball((0,-.05,.86),(.44,.50,.62)); ball((0,-.42,1.38),(.43,.42,.40)); ball((0,-.80,1.28),(.30,.24,.22),.07); ball((0,-.74,1.06),(.24,.20,.09),.04); ball((0,-.30,1.72),(.13,.16,.10),.06)
    for s in(-1,1): ball((s*.30,-.50,.42),(.17,.19,.46),.06); ball((s*.30,-.72,.08),(.20,.28,.12),.05); ball((s*.44,.30,.30),(.24,.46,.32),.07); ball((s*.46,-.12,.08),(.18,.30,.12),.05); ball((s*.20,-.78,1.47),.085,.02); ball((s*.38,-.28,1.52),(.09,.12,.14),.04)
    ball((0,1.02,.62),(.16,.16,.42),.08); q=type('Q',(),dict(d=d,h=np.array([ax[1]-ax[0],ax[1]-ax[0],Z[1]-Z[0]]),lo=np.array([ax[0],ax[0],Z[0]]))); m=L.solid(q,None,'granite',2600); g.merge(m,T((0,0,base),s=a)); return S,None,[pt('haetae',0,-.8*a,base+1.2*a)]
def court(w=29.7,l=48.7,h=.62,way=7.):
    """long stone platform in front of a main gate, railed on three sides, the royal way along its middle; the gate stands at its back edge"""
    def make(fine):
        S=H.Scene(); g=S.g('far' if not fine else 'court'); W=np.eye(4); H.ashlar(g,W,-w/2,w/2,-l,0,-1.2,h-.2); H.ashlar(g,W,-w/2-.08,w/2+.08,-l-.08,0,h-.2,h,'stone','court'); grid(g,np.array([[(-way/2,-l,h+.08),(-way/2,0,h+.08)],[(way/2,-l,h+.08),(way/2,0,h+.08)]]),I['slab'],uv=np.array([[(-way/2,-l),(-way/2,0)],[(way/2,-l),(way/2,0)]]),smooth=False,flip=False)
        for c,wd in((0,way),(-w*.32,3.4),(w*.32,3.4)): flight(g,c,-l,0,wd,h)
        e=.35
        for s in(-1,1): rail(g,[(s*(w/2-e),-.6,h),(s*(w/2-e),-l+e,h),(s*(w*.32+2.1),-l+e,h)],1.05,1.95,'stone',fine); rail(g,[(s*(w*.32-2.1),-l+e,h),(s*(way/2+.5),-l+e,h)],1.05,1.95,'stone',fine)
        return S
    return make(False),make(True),[pt('woldae',w*.42,-l,h*.6),pt('dongjaseokju',w/2-.35,-l*.6,h+.7,(1,0,0))]
MAKE=dict(bridge=bridge,footbridge=footbridge,chimney=chimney,screen=screen,steps_garden=steps_garden,ranks=ranks,haetae=haetae,court=court)
# ------------------------------------------------------------------ ponds and channels cut into the ground
def basins(d,RG,R,rel,inside):
    """ponds of the precincts and drawn channels: [outline, islands, depth, level, dry]"""
    import land; out=[]
    for r in RG:
        if r.get('village') or r.get('banks') is False: continue
        for a in d['areas']:
            if a['kind']!='water': continue
            q=land.ring(a['ring'])[:-1]
            if 60<abs(area(q))<40000 and np.abs(q).max()<R-15 and any(inside(z,q.mean(0)) for z in r['z']): out.append([q,[land.ring(h)[:-1] for h in a.get('holes',[])],r.get('bank',1.25),False])
        for c in r.get('channels',[]):   # a ring, or the course of a mapped brook and its width
            if 'osm' in c:
                from shapely.geometry import LineString
                q=next((land.ring(p['line']) for p in d['paths'] if p.get('osm')==c['osm']),None)
                if q is None: continue   # a neighbouring site shows only part of the precinct
                q=q if 'keep' not in c else q[c['keep'][0]:c['keep'][1]]; q=np.array(LineString(q).simplify(.6).buffer(c['w']/2,cap_style='flat',join_style='mitre').exterior.coords)[:-1]
            else: q=np.array(c['ring'],float)+r['o']
            if np.abs(q).max()<R-5: out.append([q,[],c.get('depth',1.6),c.get('dry',False)])
    done=[]
    for q,h,dp,dry in out:
        if any(np.hypot(*(q.mean(0)-p[0].mean(0)))<2 for p in done): continue
        done.append((q,h,dp,float(np.min(rel.at(q[:,0],q[:,1]))),dry))
    return done
def ground(S,rel,R,cuts,cell=12.):
    """the ground sheet with the ponds and channels cut out of it exactly along their outlines and laid in below"""
    n=int(2*R/cell)+1; ax=np.linspace(-R,R,n); X,Y=np.meshgrid(ax,ax,indexing='ij'); Z=rel.at(X,Y); g=S.g('ground'); m=I['ground']
    if not cuts: grid(g,np.stack([X,Y,Z],-1),m,uv=np.stack([X,Y],-1)*0); return
    from shapely.geometry import Polygon, box as rect; from shapely.ops import unary_union; from shapely.prepared import prep
    P_=[(Polygon(q,h).buffer(0),lv-dp) for q,h,dp,lv,dry in cuts]; U=unary_union([p for p,_ in P_]); pu=prep(U); V=np.stack([X,Y,Z],-1).reshape(-1,3); F=[]; e=ax[1]-ax[0]
    def lay(p,z):
        for q in getattr(p,'geoms',[p]):
            if q.geom_type!='Polygon' or q.area<1e-3: continue
            o=np.array(q.exterior.coords)[:-1]; hs=[np.array(h.coords)[:-1] for h in q.interiors]; t,v=tri(o,hs); v=np.asarray(v,float)[:,:2]; zz=z(v) if callable(z) else np.full(len(v),z)
            f=[[int(i) for i in (x if np.cross(v[x[1]]-v[x[0]],v[x[2]]-v[x[0]])>0 else x[::-1])] for x in t]; g.add(np.c_[v,zz],f,None,m,.5,True)
    def flat(v,i,j): u,w=(v[:,0]-ax[i])/e,(v[:,1]-ax[j])/e; return Z[i,j]*(1-u)*(1-w)+Z[i+1,j]*u*(1-w)+Z[i,j+1]*(1-u)*w+Z[i+1,j+1]*u*w
    for i in range(n-1):
        for j in range(n-1):
            c=rect(ax[i],ax[j],ax[i+1],ax[j+1])
            if not pu.intersects(c): a=i*n+j; F.append([a,a+n,a+n+1,a+1]); continue
            lay(c.difference(U),lambda v,i=i,j=j:flat(v,i,j)); [lay(c.intersection(p),z) for p,z in P_ if p.intersects(c)]
    g.add(V,F,None,m,.5,True)
def banks(S,rel,cuts):
    """dressed stone walls round every pond, island and channel, with a coping at ground level"""
    g=S.g('banks')
    for q,hs,dp,lv,dry in cuts:
        for ring,s in [(q,1)]+[(h,-1) for h in hs]:
            ring=np.asarray(ring,float); ring=ring if area(ring)>0 else ring[::-1]; n=len(ring); L=0
            for i in range(n):
                a,b=ring[i],ring[(i+1)%n]; l=np.linalg.norm(b-a)
                if l<.05: continue
                t=(b-a)/l; nn=np.array([-t[1],t[0]])*s; k=max(1,int(l/12)); u=np.linspace(0,1,k+1); p=a+(b-a)*u[:,None]; top=np.maximum(rel.at(p[:,0],p[:,1]),lv)+.14; o=p-nn*.02; face=np.stack([np.c_[o,np.full(k+1,lv-dp-.3)],np.c_[o,top-.16]],1); uu=L+l*u
                grid(g,face,I['ashlar'],uv=np.stack([np.stack([uu,np.full(k+1,-dp)],1),np.stack([uu,top-lv],1)],1),smooth=False,flip=s<0); w0,w1=p+nn*.10,p-nn*.42; T_=lambda q_,dz:np.c_[q_,top+dz]; c_=[T_(w0,-.18),T_(w0,0),T_(w1,0),T_(w1,-.18)]; e=t*.12*0
                for A,B in((0,1),(1,2),(2,3)): grid(g,np.stack([c_[A],c_[B]],1),I['stone'],smooth=False,flip=s<0,uv=np.stack([np.stack([uu,uu*0+A*.5],1),np.stack([uu,uu*0+A*.5+.5],1)],1))
                L+=l
