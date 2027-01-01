"""Reed marsh at the head of a tidal bay: bare mud with branching gullies, a river that winds through it, round islands and broad beds of reed, the boardwalk with its low rails, the arched footbridge, the lookout on the hill and the excursion boat.
The river, the banks and the walks come from the map; outlines of the islands were read by eye from the lookout and laid on the map.
x east, y north, z up, metres. Makers return (far, near, parts)."""
import numpy as np, hanok as H
from scipy.ndimage import gaussian_filter1d
from kit import *
from parts import I
from masonry import pt
from cheongnam import rod
from namisum import Way
unit=lambda v:np.asarray(v,float)/(np.linalg.norm(v)+1e-9)
WATER,MUD,TALL=-1.45,-.62,2.15   # height of the river at half tide, of the mud under the reeds, and of the reeds
# ------------------------------------------------------------------ outlines
def waves(X,Y,seed,lens,amp):
    """smooth noise made of a few long waves"""
    r=np.random.default_rng(seed); X,Y=np.asarray(X,float),np.asarray(Y,float); o=np.zeros(np.broadcast(X,Y).shape)
    for l,a in zip(lens,amp):
        for _ in range(3): t,p=r.uniform(0,2*np.pi,2); o+=a/3**.5*np.sin((X*np.cos(t)+Y*np.sin(t))*2*np.pi/l+p)
    return o
def even(q,step,closed=True):
    q=np.asarray(q,float); q=np.r_[q,q[:1]] if closed else q; L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(q,axis=0),axis=1))]; n=max(3,int(round(L[-1]/step))); s=np.linspace(0,L[-1],n+1)[:n if closed else n+1]; return np.c_[np.interp(s,L,q[:,0]),np.interp(s,L,q[:,1])]
def ragged(P,seed,step=5.,amp=1.):
    """the edge of a bed of reed: lobes that grow out over the mud"""
    from shapely.geometry import Polygon
    from shapely.ops import unary_union
    P=P.buffer(0); P=P.buffer(-5).buffer(10).buffer(-5); out=[]
    for p in getattr(P,'geoms',[P]):
        if p.area<60: continue
        rings=[]
        for k,l in enumerate([p.exterior,*p.interiors]):
            if k and Polygon(l).area<150: continue
            q=even(np.array(l.coords)[:-1],step); d=np.roll(q,-1,0)-np.roll(q,1,0); n=np.c_[d[:,1],-d[:,0]]/np.maximum(np.linalg.norm(d,axis=1),1e-6)[:,None]; rings.append(q+n*(amp*waves(q[:,0],q[:,1],seed+k,(64,27,15),(1.9,1.2,.7)))[:,None])
        q=Polygon(rings[0],rings[1:]).buffer(0); out+=[o for o in getattr(q,'geoms',[q]) if o.area>60]
    return out
def mesh2(P,inner,rims,far=None):
    """triangles over a polygon: points on lines that have to show, and a loose grid between them"""
    import shapely; from scipy.spatial import Delaunay
    V=np.concatenate([np.asarray(r,float) for r in rims]+[np.asarray(inner,float).reshape(-1,2)]); _,k=np.unique(np.round(V,2),axis=0,return_index=True); V=V[np.sort(k)]; t=Delaunay(V).simplices; c=V[t].mean(1); ok=shapely.contains_xy(P,c[:,0],c[:,1]); t=t[ok]; a=V[t]; s=(a[:,1,0]-a[:,0,0])*(a[:,2,1]-a[:,0,1])-(a[:,1,1]-a[:,0,1])*(a[:,2,0]-a[:,0,0]); t[s<0]=t[s<0][:,::-1]; return V,t[np.abs(s)>.05]
def rings(P): return [np.array(l.coords)[:-1] for p in getattr(P,'geoms',[P]) if p.geom_type=='Polygon' for l in (p.exterior,*p.interiors)]
def dots(P,step,seed,clear=0.):
    import shapely; x0,y0,x1,y1=P.bounds; r=np.random.default_rng(seed); X,Y=np.meshgrid(np.arange(x0,x1+step,step),np.arange(y0,y1+step*.866,step*.866)); X=X+(np.arange(len(X))%2)[:,None]*step/2; X,Y=(X+r.uniform(-.2,.2,X.shape)*step).ravel(),(Y+r.uniform(-.2,.2,Y.shape)*step).ravel(); Q=P.buffer(-clear) if clear else P
    k=shapely.contains_xy(Q,X,Y); return np.c_[X[k],Y[k]]
def drape(g,V,t,z,mat,uv=None,rnd=.5):
    g.add(np.c_[V,z],t.tolist(),[np.asarray(uv)[f].tolist() for f in t] if uv is not None else None,I[mat],rnd,smooth=True)
# ------------------------------------------------------------------ mud and water
class Bay:
    """river: [x, y, half width], basin: outline of the tidal flat, creeks: gullies [[x, y, half width], …], reeds: list of outlines"""
    def __init__(s,basin,river,reeds,creeks=(),low=0.):
        import shapely; from shapely.geometry import Polygon,LineString; from shapely.ops import unary_union
        s.B=Polygon(basin).buffer(0); w=Way([(x,y,h) for x,y,h in river]); u=np.arange(0,w.L,14.); s.C=gaussian_filter1d(np.array([w.at(a) for a in u]),3.4,axis=0,mode='nearest')   # the map draws the river with corners
        d=np.gradient(s.C[:,:2],axis=0); d/=np.linalg.norm(d,axis=1)[:,None]; s.N=np.c_[-d[:,1],d[:,0]]; s.W=Polygon(np.r_[s.C[:,:2]+s.N*s.C[:,2:],(s.C[:,:2]-s.N*s.C[:,2:])[::-1]]).buffer(0); s.reeds=unary_union([Polygon(q).buffer(0) for q in reeds]); s.sh=shapely; s.low=low; shapely.prepare(s.W); shapely.prepare(s.reeds)
    def bank(s,X,Y):
        """metres from the water, below zero in the river"""
        p=s.sh.points(X,Y); return np.where(s.sh.contains_xy(s.W,X,Y),-1,1)*s.sh.distance(s.W.boundary,p)
    def at(s,X,Y):
        X,Y=np.asarray(X,float),np.asarray(Y,float); d=s.bank(X,Y); e=s.sh.distance(s.reeds,s.sh.points(X,Y)); up=np.clip(d/45.,0,1)**.7*.62+.16*np.clip(1-e/14.,0,1)+waves(X,Y,5,(170,70),(.06,.04))*np.clip(d/20,0,1); return np.where(d<0,WATER+np.maximum(d*.10,-.9),WATER+np.minimum(up,.95)+.02)
def fork(line,w,seed,r=None,deep=0):
    """a gully with its side branches, like a bare tree lying on the mud"""
    r=r or np.random.default_rng(seed); q=even(line,7.,False); d=np.gradient(q,axis=0); n=np.c_[-d[:,1],d[:,0]]/np.maximum(np.linalg.norm(d,axis=1),1e-6)[:,None]; q=q+n*(np.cumsum(r.normal(size=len(q)))*.5*np.sin(np.linspace(0,np.pi,len(q))))[:,None]; W=w*(1-np.linspace(0,1,len(q)))**.7+.18; out=[np.c_[q,W]]
    if deep<2:
        for i in range(2,len(q)-2,2 if deep else 3):
            if r.random()<.75:
                s=r.choice((-1,1)); a=r.uniform(.6,1.15)*s; t=unit(d[i]); v=np.array([t[0]*np.cos(a)-t[1]*np.sin(a),t[0]*np.sin(a)+t[1]*np.cos(a)]); L=r.uniform(28,84)*(1-.55*i/len(q))*(.45 if deep else 1.); m=q[i]+v*L*.5+np.array([-v[1],v[0]])*r.normal()*L*.12; out+=fork([q[i],m,q[i]+v*L],W[i]*.55,0,r,deep+1)
    return out
def flat(bay,creeks=(),cell=17.,seed=2,R=1100.):
    """the bare mud, the gullies in it and the river. Beyond the detailed square the mud runs on in larger pieces"""
    from shapely.geometry import Polygon,box as rect
    S=H.Scene(); g=S.g('b'); sq=rect(-R+1,-R+1,R-1,R-1)
    for P,c in ((bay.B.intersection(sq),cell),(bay.B.difference(sq),90.)):
        if P.is_empty: continue
        lines=[]
        for o in (-5.,0.,5.,16.):
            b=bay.W.buffer(o) if o else bay.W; l=b.boundary.intersection(P.buffer(-.5))
            for k in getattr(l,'geoms',[l]):
                if k.geom_type=='LineString' and k.length>c: lines.append(np.array([k.interpolate(u).coords[0] for u in np.arange(0,k.length,(5. if not o else 12.) if c<50 else 45.)]))
        rim=[even(q,c*1.2) for q in rings(P)]; I_=dots(P,c,seed,c*.4); d=bay.bank(I_[:,0],I_[:,1]); I_=I_[(np.abs(d)>7)&(np.abs(d-16)>5)]; V,t=mesh2(P.buffer(.5),I_,rim+lines); d=bay.bank(V[:,0],V[:,1]); z=bay.at(V[:,0],V[:,1]); z[np.abs(d)<.6]=WATER-.01; drape(g,V,t,z,'tidemud',np.c_[np.clip(d,-20,120),np.zeros(len(V))])
    C,N=bay.C,bay.N; P=np.stack([np.c_[C[:,:2]+N*(C[:,2:]+6)*k,np.full(len(C),WATER)] for k in(-1,-.5,0,.5,1)],1); grid(g,P,I['siltwater'],np.stack([np.repeat((np.arange(len(C))*.14)[:,None],5,1),np.repeat(np.linspace(-1,1,5)[None],len(C),0)],2),smooth=True)
    for i,(w,*l) in enumerate(creeks):
        for c in fork(l,w,seed+i*7):
            k=~bay.sh.contains_xy(bay.W.buffer(-3),c[:,0],c[:,1])&bay.sh.contains_xy(bay.B,c[:,0],c[:,1])
            if k.sum()<3: continue
            c=c[k]; d=np.gradient(c[:,:2],axis=0); n=np.c_[-d[:,1],d[:,0]]/np.maximum(np.linalg.norm(d,axis=1),1e-6)[:,None]; P=np.stack([np.c_[c[:,:2]+n*c[:,2:]*v,bay.at(*(c[:,:2]+n*c[:,2:]*v).T)+h] for v,h in((-1.5,.02),(-.75,.11),(.75,.11),(1.5,.02))],1); grid(g,P,I['tidemud'],np.stack([np.zeros(P.shape[:2]),np.repeat(np.array([[1.,4.,4.,1.]]),len(c),0)],2),smooth=True)
    return S
# ------------------------------------------------------------------ reeds
DITCH=((-6.,.14),(-3.2,.62),(-1.2,.55),(-.55,-1.6),(.55,-1.6),(1.2,-.10),(3.2,.05),(6.,.02))   # metres to the left of a gully, height added to the reeds there
def wander(l,seed):
    """a gully drawn by a few points, with the small bends of running water"""
    q=even(l,3.,False); q=np.c_[gaussian_filter1d(q[:,0],2.,mode='nearest'),gaussian_filter1d(q[:,1],2.,mode='nearest')]; d=np.gradient(q,axis=0); n=np.c_[-d[:,1],d[:,0]]/np.maximum(np.linalg.norm(d,axis=1),1e-6)[:,None]; return q+n*(waves(q[:,0],q[:,1],5,(38,17),(1.5,.7))*np.sin(np.linspace(0,np.pi,len(q)))**.5)[:,None]
def bed(S,bay,P,seed,seams=(),cell=10.,tall=TALL,paths=(),skirt=1.,walks=None):
    """a bed of reed seen from far off: its top rises and falls a little and its edge stands on the mud like a hedge. seams: gaps and ditches through it, paths: [line, half width] kept open"""
    from shapely.geometry import LineString; from shapely.ops import unary_union
    g=S.g('reeds'); cut=unary_union([LineString(l).buffer(w) for l,w in paths]) if paths else None; Q=P.difference(cut) if cut is not None else P
    for p in getattr(Q,'geoms',[Q]):
        if p.area<25 or p.geom_type!='Polygon': continue
        R0=[even(q,5.) for q in rings(p)]; R1=rings(p.buffer(-1.3).simplify(.05)); R1=[even(q,5.) for q in R1 if len(q)>3]; sm=[]; ln=[]; inn=p.buffer(-.7)
        for l in seams:
            b=LineString(wander(l,seed)).intersection(inn)
            for k in getattr(b,'geoms',[b]):
                if k.geom_type!='LineString' or k.length<8: continue
                u=np.linspace(0,k.length,int(k.length/2.6)+2); c=np.array([k.interpolate(v).coords[0] for v in u]); d=np.gradient(c,axis=0); m=np.c_[-d[:,1],d[:,0]]/np.maximum(np.linalg.norm(d,axis=1),1e-6)[:,None]; ln.append((k,c,m,u))
                for o,_ in DITCH: q=c+m*o; sm.append(q[bay.sh.contains_xy(inn,q[:,0],q[:,1])])
        I_=dots(p,cell,seed,3.); J_=bay.sh.MultiLineString([k for k,*_ in ln]) if ln else None; I_=I_[bay.sh.distance(J_,bay.sh.points(I_))>8.] if ln and len(I_) else I_
        V,t=mesh2(p,I_,R0+R1+[q for q in sm if len(q)]); e=bay.sh.distance(p.boundary,bay.sh.points(V)); z0=np.maximum(bay.at(V[:,0],V[:,1]),MUD-.25); top=tall*(1+waves(V[:,0],V[:,1],seed+3,(46,19,90),(.045,.05,.05)))*np.clip(.80+e/1.3*.20,.8,1.); off=np.full(len(V),30. if len(seams) else 60.)
        for k,c,m,u in ln:
            f=bay.sh.distance(k,bay.sh.points(V)); w=np.nonzero(f<11.)[0]
            if not len(w): continue
            n_=np.array([np.hypot(*(c-v).T).argmin() for v in V[w]]); s_=np.where(((V[w]-c[n_])*m[n_]).sum(1)<0,-1,1); end=np.clip(np.minimum(u[n_],k.length-u[n_])/6.,.12,1.); dz=np.interp(s_*f[w],[-11.,*[o for o,_ in DITCH],11.],[0.,*[h for _,h in DITCH],0.]); top[w]+=np.where(f[w]<off[w],dz*end,0.); off[w]=np.minimum(off[w],f[w]/np.maximum(end,.2))
        if walks is not None: top*=np.clip(.34+bay.sh.distance(walks,bay.sh.points(V))/18*.66,.34,1.)   # clumps stand over it there
        drape(g,V,t,z0+top,'reedtop',np.c_[np.clip(e,0,120),off])
        for q in R0:
            q=np.r_[q,q[:1]]; d=np.gradient(q,axis=0); n=np.c_[d[:,1],-d[:,0]]/np.maximum(np.linalg.norm(d,axis=1),1e-6)[:,None]; n*=-1 if bay.sh.contains_xy(p,*(q+n*.4).T).mean()>.5 else 1; zb=np.maximum(bay.at(*q.T),MUD-.25); k=np.argmin(np.hypot(V[:,0][:,None]-q[None,:,0],V[:,1][:,None]-q[None,:,1]),0) if len(V)*len(q)<4e7 else np.array([np.hypot(*(V-v).T).argmin() for v in q]); zt=zb+top[k]; s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(q,axis=0),axis=1))]%120; L=np.cumsum(np.r_[0,np.linalg.norm(np.diff(q,axis=0),axis=1)]); W=np.stack([np.c_[q+n*.35*skirt,zb-.35],np.c_[q+n*.55*skirt,zb+(zt-zb)*.55],np.c_[q,zt]]); uv=np.stack([np.c_[L%64-32+0*L,np.full(len(q),v)] for v in(0.,.55,1.)]); j=np.nonzero(np.diff(L%64)<0)[0]; uv[:,j+1,0]=np.where(uv[:,j+1,0]<uv[:,j,0],uv[:,j+1,0],uv[:,j+1,0]); flip=bool(np.cross(np.r_[d[0],0],[0,0,1.])@np.r_[n[0],0]<0)
            for i in range(len(q)-1):
                u=uv[:,i:i+2].copy(); u[:,1,0]=u[:,0,0]+np.linalg.norm(q[i+1]-q[i]); grid(g,W[:,i:i+2],I['reededge'],u,smooth=True,rnd=.5,flip=not flip)
def cards(name,S,n,w,h,seed,rows=False,lean=(.06,.22)):
    """a clump of reeds on a few upright sheets: stalks, leaves and plumes are drawn by the surface. u runs in metres, v from root to tip"""
    r=np.random.default_rng(seed); m=M()
    for i in range(n):
        a=(i+r.uniform(-.2,.2))/n*(np.pi if not rows else 0)+(r.uniform(-.25,.25) if rows else 0); d=np.array([np.cos(a),np.sin(a),0]); s=np.array([-d[1],d[0],0])*r.choice((-1,1)); c=s*(r.uniform(-.35,.35) if not rows else (i-(n-1)/2)*1.15)+d*r.uniform(-.25,.25); u=8.*r.integers(0,11)+(2.4 if w>2.5 else 0.)+w/2; f=np.array([-.5,0,.5]); k=h*r.uniform(.90,1.10); q=s*r.uniform(*lean)
        # from the remainder of u by eight the surface reads how near the side of a sheet is, and frays it there
        P=np.stack([c+d*w*f[:,None]+[0,0,-.10],c+d*w*f[:,None]+q*.25+[0,0,k*.5],c+d*w*f[:,None]+q+[0,0,k]]); grid(m,P,I['reedcard'],uv=np.array([[(u+w*g,v) for g in f] for v in(0.,.5,1.)]),smooth=False,rnd=float(r.uniform(.1,.9)))
    S.lib[name]=('m',m)
def stalks(S,lite=False):
    """reeds with every leaf: a stalk with two rows of long drooping leaves and a plume that nods to one side"""
    for v in range(5):
        r=np.random.default_rng(520+v); m=M()
        for i in range(6):
            b=np.append(r.normal(size=2)*.23,-.1); a0=r.uniform(0,6.28); h=r.uniform(1.75,2.45); q=np.append(np.array([np.cos(a0),np.sin(a0)])*r.uniform(.05,.28),0); f=lambda t:b+[0,0,h*t]+q*t**2
            for s,t in((0.,.5),(.5,1.)): A,B=f(s),f(t); rod(m,A,B,.0044*(1-.4*s),'reedleaf',3)
            k=m.n; n_=r.integers(9,13); az=r.uniform(0,6.28)
            for j in range(n_):
                t=.16+.82*j/(n_-1); p=f(t); a=az+np.pi*j+r.normal()*.35; o=np.array([np.cos(a),np.sin(a),0]); w=np.array([-o[1],o[0],0]); L=r.uniform(.34,.60)*(1.15-.5*abs(t-.55)); rise=r.uniform(.55,1.25); T_=np.array([0,.20,.44,.70,1.]); wd=np.array([.45,.95,1.,.66,.03])*r.uniform(.0085,.0145)
                C=p+np.outer(T_*L*(1-.18*T_),o)+np.outer(L*(rise*T_-.80*rise*T_**2.3-.16*T_**3),[0,0,1.]); P=np.stack([C-w*wd[:,None],C+w*wd[:,None]],1); grid(m,P,I['reedleaf'],np.stack([np.repeat(T_[:,None],2,1),np.repeat(np.array([[2.,3.]]),5,0)],2),smooth=True,rnd=float(r.uniform(.05,.95)))
            p=f(1.); o=unit(np.append(q[:2],0)+np.append(r.normal(size=2)*.1,0)); l=r.uniform(.22,.33)
            for j in range(3):
                e=j*np.pi/3+r.uniform(0,.4); w=np.array([np.cos(e),np.sin(e),0]); C=np.array([p+[0,0,-.02],p+[0,0,l*.36]+o*l*.08,p+[0,0,l*.72]+o*l*.30,p+[0,0,l*.94]+o*l*.66]); wd=np.array([.052,.060,.056,.036])*l/.28; P=np.stack([C-w*wd[:,None],C+w*wd[:,None]],1); grid(m,P,I['reedleaf'],np.stack([np.repeat(np.array([0,.36,.72,1.])[:,None],2,1),np.repeat(np.array([[6.,7.]]),4,0)],2),smooth=True,rnd=float(r.random()))
        S.lib[f'reedn{v}']=('m',m)
def scatter(P,each,seed,jit=.36):
    """points over an outline, one for each so many square metres"""
    import shapely; e=each**.5; x0,y0,x1,y1=P.bounds; r=np.random.default_rng(seed); X,Y=np.meshgrid(np.arange(x0,x1+e,e),np.arange(y0,y1+e,e)); X=X+(np.arange(len(X))%2)[:,None]*e/2; X,Y=(X+r.uniform(-jit,jit,X.shape)*e).ravel(),(Y+r.uniform(-jit,jit,Y.shape)*e).ravel(); k=shapely.contains_xy(P,X,Y); return X[k],Y[k],r
def clumps(S,bay,P,walks,rims=(),near=(3.0,17.,2.1),far=(17.,70.,7.5),seed=7):
    """clumps of reed that stand above the bed beside the walks: metres from the walk, and square metres for one of them. rims: outlines whose edge gets a fringe of its own"""
    from shapely.geometry import LineString; from shapely.ops import unary_union
    cards('leafreed0',S,4,1.9,2.32,31); cards('leafreed1',S,4,1.9,2.18,32); cards('leafreedr',S,3,5.2,2.26,33,True); W=unary_union([LineString(np.asarray(l)[:,:2]) for l in walks]); n=0
    for (a,b,each),names in((near,('leafreed0','leafreed1')),(far,('leafreedr',))):
        A=W.buffer(b).difference(W.buffer(a)).intersection(P)
        if A.is_empty: continue
        X,Y,r=scatter(A,each,seed); Z=np.maximum(bay.at(X,Y),MUD-.25); s=.86+r.integers(0,6,len(X))*.05; q=r.integers(0,24,len(X))*np.pi/12; v=r.integers(0,len(names),len(X)); n+=len(X)
        for j,nm in enumerate(names): k=v==j; S.put(nm,[T((x,y,z),rz=t,s=(1,1,h)) for x,y,z,t,h in zip(X[k],Y[k],Z[k],q[k],s[k])])
    for i,p in enumerate(rims):
        for l in rings(p):
            q=even(l,1.6); d=np.roll(q,-1,0)-np.roll(q,1,0); u=np.c_[-d[:,1],d[:,0]]/np.maximum(np.linalg.norm(d,axis=1),1e-6)[:,None]; r=np.random.default_rng(seed+90+i); u*=1 if bay.sh.contains_xy(p,*(q+u*.5).T).mean()>.5 else -1
            k=(bay.sh.distance(W,bay.sh.points(q))>5.)&(np.abs(q).max(1)<1090); q,d,u=q[k],d[k],u[k]; i_=np.nonzero(r.random(len(q))<.55)[0]; q=np.r_[q+u*r.uniform(-1.05,.15,len(q))[:,None],q[i_]+u[i_]*r.uniform(.5,2.3,len(i_))[:,None]]; up=np.r_[np.zeros(len(d)),np.full(len(i_),.24)]; d=np.r_[d,d[i_]]; Z=np.maximum(bay.at(*q.T),MUD-.25); a=np.round((np.arctan2(d[:,1],d[:,0])+r.normal(size=len(q))*.3)*12/np.pi)*np.pi/12; s=.80+up+r.integers(0,5,len(q))*.05; n+=len(q); v=r.integers(0,2,len(q)); [S.put(nm,[T((x,y,z),rz=t,s=(1,1,h)) for (x,y),z,t,h in zip(q[v==j],Z[v==j],a[v==j],s[v==j])]) for j,nm in enumerate(('leafreed0','leafreed1'))]
    return n
def litter(S,bay,l,wide=5.2):
    """dark floor of dead stalks under the reeds beside a walk, rising to meet the bed"""
    g=S.g('reeds'); C,N,L=course(l,4.)
    for s in(1,-1):
        P=np.stack([np.c_[C[:,:2]+N*s*o,np.maximum(bay.at(*(C[:,:2]+N*s*o).T),MUD-.1)+h] for o,h in((.9,.02),(2.4,.10),(wide*.75,.34),(wide,.80))],1); u=np.r_[0,np.cumsum(np.linalg.norm(np.diff(C[:,:2],axis=0),axis=1))]%100; grid(g,P,I['reededge'],np.stack([np.repeat(u[:,None],4,1),np.repeat(np.array([[0.,0.,.08,.25]]),len(C),0)],2),smooth=True,flip=s>0)
def seablite(S,bay,P,cell=15.,seed=21):
    """low red seablite over the open mud, thinning out towards its edge: the surface leaves gaps by the distance to it"""
    g=S.g('reeds')
    for i,p in enumerate(getattr(P,'geoms',[P])):
        if p.geom_type!='Polygon' or p.area<200: continue
        V,t=mesh2(p,dots(p,cell,seed+i,5.),[even(q,9.) for q in rings(p)]+[even(q,9.) for q in rings(p.buffer(-7.))]); e=bay.sh.distance(p.boundary,bay.sh.points(V)); drape(g,V,t,bay.at(V[:,0],V[:,1])+.04+np.clip(e/7,0,1)*.17,'glasswort',np.c_[np.clip(e,0,120),np.zeros(len(V))])
def estuary(basin,river,beds,islands=(),creeks=(),seams=(),walks=(),open_=(),label=(0,0),clear=4.6,pools=(),salt=()):
    """the whole marsh in one piece. beds: outlines along the banks, islands: outlines on the open mud, walks: lines of the boardwalk, pools: bare mud inside the beds, salt: outlines of seablite"""
    from shapely.geometry import Polygon,LineString; from shapely.ops import unary_union
    A=[Polygon(q).buffer(0) for q in beds]; E=ragged(unary_union(A).difference(unary_union([Polygon(q).buffer(0) for q in pools])) if len(pools) else unary_union(A),11,5.,1.); J=[p for i,q in enumerate(islands) for p in ragged(Polygon(q),40+i,4.5,1.15)]; allr=[np.array(p.exterior.coords) for p in E+J]; bay=Bay(basin,river,allr,creeks); S=flat(bay,creeks=creeks); pa=[(np.asarray(l,float)[:,:2],clear) for l in walks]+[(np.asarray(l,float)[:,:2],w) for l,w in open_]
    L_=unary_union([LineString(np.asarray(l)[:,:2]) for l in walks]) if len(walks) else None
    for i,p in enumerate(E): bed(S,bay,p,60+i,seams,13.,TALL,pa,walks=L_)
    for i,p in enumerate(J): bed(S,bay,p,90+i,(),10.,TALL*1.04,())
    print('reed clumps',clumps(S,bay,unary_union(E).difference(unary_union([LineString(l).buffer(w) for l,w in pa[len(walks):]])) if open_ else unary_union(E),walks,E+J) if len(walks) else 0); [litter(S,bay,np.asarray(l,float)[:,:2]) for l in walks]
    if len(salt): seablite(S,bay,unary_union([Polygon(q).buffer(0) for q in salt]).difference(unary_union(E+J).buffer(1.5)).intersection(bay.B).difference(bay.W.buffer(20)).buffer(-2).buffer(2))
    return S,None,([pt('seablite',*label[4],WATER+1.4)] if len(salt) else [])+[pt('reedbed',*label[0],MUD+TALL+.5),pt('tidalflat',*label[1],WATER+1.),pt('tidalriver',*label[2],WATER+.6),pt('reedisland',*label[3],MUD+TALL+.5)]
# ------------------------------------------------------------------ timber
def strip(g,C,N,a,b,za,zb,mat,u=1.,rnd=.5,flip=False):
    """a band along a line between two offsets to the left of it"""
    s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(C[:,:2],axis=0),axis=1))]; P=np.stack([np.c_[C[:,:2]+N*a,C[:,2]+za],np.c_[C[:,:2]+N*b,C[:,2]+zb]],1); grid(g,P,I[mat],np.stack([np.repeat(s[:,None]%100,2,1),np.repeat(np.array([[0,np.hypot(b-a,zb-za)]])*u,len(C),0)],2),smooth=False,rnd=rnd,flip=flip)
def course(l,step):
    """points along a line with the unit normal to the left"""
    l=np.asarray(l,float); l=np.c_[l,np.zeros(len(l))] if l.shape[1]==2 else l; L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(l[:,:2],axis=0),axis=1))]; n=max(1,int(round(L[-1]/step))); s=np.linspace(0,L[-1],n+1); C=np.stack([np.interp(s,L,l[:,i]) for i in range(3)],1); d=np.gradient(C[:,:2],axis=0); d/=np.maximum(np.linalg.norm(d,axis=1),1e-9)[:,None]; return C,np.c_[-d[:,1],d[:,0]],L[-1]
def lowrail(S,g,l,z,fine,every=1.86,h=.50,mat='umber',top='agedwood'):
    """the low rail of the boardwalk: stout square posts on the edge and one broad beam along their outer faces. The deck lies to the left of the line"""
    C,N,L=course(l,every); C[:,2]+=z; d=np.c_[N[:,1],-N[:,0]]; a=np.arctan2(d[:,1],d[:,0])
    if 'railpost' not in S.lib:
        m=M(); w=.165; box(m,(0,0,h/2-.20),(w,w,h+.40),.008 if fine else 0,I[mat],.5); box(m,(0,0,h+.012),(w+.03,w+.03,.035),.006 if fine else 0,I['postdark'],.4); S.lib['railpost']=('m',m)
    S.put('railpost',[T((*(c[:2]+n*.10),c[2]),rz=t) for c,n,t in zip(C,N,a)])
    D,K,_=course(l,.93 if fine else 3.7); D[:,2]+=z; o,i=-.085,.012; zt,zb=h-.055,h-.195
    strip(g,D,K,o,i,zt,zt,top,rnd=.75,flip=False); strip(g,D,K,o,o,zb,zt,mat,rnd=.55); strip(g,D,K,i,i,zt,zb,mat,rnd=.55); fine and strip(g,D,K,i,o,zb,zb,mat,rnd=.3)
    for e,w_ in((0,1),(-1,-1)): c,k=D[e],np.r_[K[e],0]; q=[c+k*o+[0,0,zb],c+k*i+[0,0,zb],c+k*i+[0,0,zt],c+k*o+[0,0,zt]]; g.add(np.array(q if w_<0 else q[::-1]),[[0,1,2,3]],[[(0,0),(.1,0),(.1,.14),(0,.14)]],I[mat],.3)
def boards(g,l,z,w,fine,seed,mat='walkwood',pitch=.146):
    """deck of boards laid across the walk, with a dark beam under each edge"""
    r=np.random.default_rng(seed)
    if fine:
        C,N,L=course(l,pitch); C[:,2]+=z
        for k in range(len(C)-1):
            a,b=C[k],C[k+1]; e=.004/pitch; p,q=a+(b-a)*e,b-(b-a)*e; h=np.array([0,0,r.normal()*.0012]); n0,n1=np.r_[N[k],0],np.r_[N[k+1],0]; j=w/2+r.uniform(-.006,.01); g.add([p-n0*j+h,q-n1*j+h,q+n1*j+h,p+n0*j+h],[[0,1,2,3]],[[(0,0),(0,.14),(w,.14),(w,0)]],I[mat],float(r.uniform(.12,.92)))
        C[:,2]-=.03; C,N=C[::9],N[::9]; strip(g,C,N,w/2,-w/2,0,0,'bogwood',rnd=.1,flip=True)
    else: C,N,L=course(l,3.7); C[:,2]+=z; strip(g,C,N,w/2,-w/2,0,0,mat,rnd=.5,flip=True)
    for s in(1,-1): strip(g,C,N,s*(w/2-.03),s*(w/2-.03),-.25,-.005 if not fine else .022,'umber',rnd=.4,flip=s>0)
def stilts(S,l,z,w,foot,every=3.72):
    C,N,L=course(l,every); m=M(); box(m,(0,0,-(z-foot)/2-.05),(.15,.15,z-foot+.1),0,I['bogwood'],.35); S.lib['stilt']=('m',m); S.put('stilt',[T((*(c[:2]+n*s*(w/2-.18)),z-.1)) for c,n in zip(C,N) for s in(1,-1)])
def reedwalk(lines,rails=(),reeds=(),z=.45,w=2.7,seed=3,label=None,each=.50):
    """a stretch of the boardwalk. lines: middle lines, rails: edges that carry a rail, with the deck to the left, reeds: outlines beside it where every reed is modelled"""
    from shapely.geometry import Polygon; out=[]
    for fine in(0,1):
        S=H.Scene(); g=S.g('b')
        for i,l in enumerate(lines): boards(g,l,z-.006*i,w,fine,seed+i); stilts(S,l,z,w,MUD-.3)
        for l in rails: lowrail(S,g,l,z,fine)
        if fine and len(reeds):
            stalks(S)
            for q in reeds:
                X,Y,r=scatter(Polygon(q).buffer(0),each,seed+7); s=.84+r.integers(0,6,len(X))*.055; a=r.integers(0,24,len(X))*np.pi/12; v=r.integers(0,5,len(X))
                for j in range(5): k=v==j; k.any() and S.put(f'reedn{j}',[T((x,y,MUD),rz=t,s=(1,1,h)) for x,y,t,h in zip(X[k],Y[k],a[k],s[k])])
        out.append(S)
    P=[] if label is None else [pt('boardwalk',*label[0],z+.3)]+([pt('reedstalk',*label[1],z+1.1)] if len(label)>1 else [])
    return out[0],out[1],P
def deckplate(ring,rails=(),z=.45,along=0.,seats=(),seed=5):
    """a platform beside the walk with benches"""
    import moor; out=[]
    for fine in(0,1):
        S=H.Scene(); g=S.g('b'); q=np.asarray(ring,float); q=q if area(q)>0 else q[::-1]
        if fine: moor.planks(g,q,lambda a,b:np.full(np.shape(a),z-.012),along,'walkwood',.146,3.4,np.random.default_rng(seed),.008)
        else: g.add(np.c_[q,np.full(len(q),z-.012)],[list(range(len(q)))],[q.tolist()],I['walkwood'],.5)
        moor.skirt(g,q,lambda a,b:z-.014,.24,'umber')
        for l in rails: lowrail(S,g,l,z,fine)
        for x,y,a in seats:
            W=T((x,y,z),rz=np.radians(a)); [box(g,(0,o,.43),(1.8,.125,.045),0,I['agedwood'],.4+.1*i,T=W) for i,o in enumerate((-.15,0,.15))]; [box(g,(s*.68,0,.20),(.10,.36,.41),0,I['umber'],.4,T=W) for s in(-1,1)]
        out.append(S)
    return out[0],out[1],[]
def archbridge(a,b,za,zb,rise=3.6,w=3.6,low=WATER):
    """long footbridge that rises over the river so that the boats can pass: boarded deck on two dark girders, slender piers, timber rails as high as the chest"""
    a,b=np.array(a,float),np.array(b,float); L=np.linalg.norm(b-a); z=lambda t:za+(zb-za)*t+rise*4*t*(1-t); line=lambda n:np.array([[*(a+(b-a)*t),z(t)] for t in np.linspace(0,1,n)]); d=(b-a)/L; n=np.array([-d[1],d[0]]); out=[]; rz=np.arctan2(d[1],d[0])
    for fine in(0,1):
        S=H.Scene(); g=S.g('b'); l=line(61); boards(g,l,0.,w,fine,11); C,N,_=course(l,3.)
        for s in(1,-1):
            o=s*(w/2-.32); strip(g,C,N,o-.14,o+.14,-.95,-.95,'umber',flip=False); strip(g,C,N,o+.14*s,o+.14*s,-.95,-.05,'umber',flip=s>0); strip(g,C,N,o-.14*s,o-.14*s,-.95,-.05,'umber',flip=s<0)
        D,K,_=course(l,1.9)
        if 'tallpost' not in S.lib: m=M(); box(m,(0,0,.45),(.13,.13,1.5),0,I['umber'],.5); box(m,(0,0,1.215),(.17,.17,.05),0,I['bogwood'],.4); S.lib['tallpost']=('m',m)
        S.put('tallpost',[T((*(c[:2]+k*s*(w/2+.02)),c[2]),rz=rz) for c,k in zip(D,K) for s in(1,-1)]); E,Q,_=course(l,1.9 if fine else 4.)
        for s in(1,-1):
            for h,t,b_ in((1.10,.10,.14),(.74,.05,.10),(.40,.05,.10)): o=s*(w/2-.06); strip(g,E,Q,o-b_/2*0-t/2,o+t/2,h,h,'agedwood',rnd=.6,flip=True); strip(g,E,Q,o-t/2,o-t/2,h-b_,h,'umber',flip=False); strip(g,E,Q,o+t/2,o+t/2,h-b_,h,'umber',flip=True)
        for t in np.linspace(0,1,9)[1:-1]:
            c=a+(b-a)*t; h=z(t)-.95; W=T((*c,0),rz=rz)
            for s in(1,-1): lathe(g,[(.34,low-1.2),(.34,h-.5)],12 if fine else 7,I['concrete'],c=tuple((c+n*s*(w/2-.5)).tolist()+[0]),cap=False)
            box(g,(0,0,h-.28),(.8,w+.5,.56),0,I['concrete'],.5,T=W)
        out.append(S)
    c=(a+b)/2; return out[0],out[1],[pt('mujinbridge',*c,z(.5)+1.2)]
def levee(line,top=1.25,foot=(-.9,-.4),crown=4.6,slope=(2.1,2.1),mat='grovepath'):
    """earthen sea wall with a track along its top. The marsh lies to the right of the line"""
    S=H.Scene(); g=S.g('b'); C,N,L=course(line,7.); C=C.copy(); k=np.ones(5)/5; h=crown/2; wr,wl=(top-foot[0])*slope[0],(top-foot[1])*slope[1]
    C[:,2]=top; strip(g,C,N,h-.35,-h+.35,.02,.02,mat,flip=True)
    for s,w_,f in((1,wl,foot[1]),(-1,wr,foot[0])):
        o=np.array([h-.35,h+.15,h+w_*.5,h+w_])*s; v=np.array([.02,-.06,(f-top)*.52,f-top]); P=np.stack([np.c_[C[:,:2]+N*a+(N*(waves(C[:,0],C[:,1],9,(31,13),(.25,.15))*min(1,i))[:,None]),C[:,2]+b] for i,(a,b) in enumerate(zip(o,v))],1); grid(g,P,I['lawn'],smooth=True,flip=s>0)
    return S,None,[]
def lookout(ring,z=4.1,inner=5,seed=4):
    """two-storey lookout of timber on the hill top. ring: outline, first the side towards the bay. Square posts carry a boarded terrace with a rail; a stair leads up on the land side"""
    import moor; q=np.asarray(ring,float); q=q if area(q)>0 else q[::-1]; out=[]
    from shapely.geometry import Polygon
    P=Polygon(q)
    for fine in(0,1):
        S=H.Scene(); g=S.g('b')
        for zz,mat in((.32,'deckwood'),(z,'deckwood')):
            p=np.array(P.buffer(.0 if zz<1 else .45,join_style=2).exterior.coords)[:-1]; p=p if area(p)>0 else p[::-1]
            if fine: moor.planks(g,p,lambda a,b:np.full(np.shape(a),zz),62.,mat,.145,3.6,np.random.default_rng(seed),.008)
            else: g.add(np.c_[p,np.full(len(p),zz)],[list(range(len(p)))],[p.tolist()],I[mat],.5)
            g.add(np.c_[p,np.full(len(p),zz-.30)],[list(range(len(p)))[::-1]],[p[::-1].tolist()],I['agedwood'],.3); moor.skirt(g,p,lambda a,b:zz,.34,'agedwood')
            if zz>1: moor.rails(S,g,[[(*v,zz) for v in np.r_[p,p[:1]]][::1]],h=1.15,every=1.5,bars=(1.06,.80,.55,.30),mat='agedwood',name='upost',off=.07)
        inn=np.array(P.buffer(-.45,join_style=2).exterior.coords); C,_,L=course(inn,3.2)
        for c in C[:-1]: box(g,(c[0],c[1],z/2-.5),(.24,.24,z+.7),0,I['agedwood'],.45); box(g,(c[0],c[1],.42),(.34,.34,.2),0,I['umber'],.4)
        for u,v in zip(C[:-1],C[1:]):
            for k,e in((u,v),(v,u)):
                t=unit((e-k)[:2]); A=np.array([*k[:2],z-1.35]); B=np.array([*(k[:2]+t*.95),z-.36]); rod(g,A,B,.055,'agedwood',4)
        out.append((S,g))
    i=int(np.argmax(q[:,1])); return out[0][0],out[1][0],[pt('yongsanlookout',*P.centroid.coords[0],z+1.6)]
def stairs(a,b,z0,z1,w=1.7,mat='deckwood'):
    """straight timber stair between two points"""
    S=H.Scene(); g=S.g('b'); a,b=np.array(a,float),np.array(b,float); L=np.linalg.norm(b-a); d=(b-a)/L; n=np.array([-d[1],d[0]]); k=max(2,int(round((z1-z0)/.17))); rz=np.arctan2(d[1],d[0])
    for i in range(k): t=(i+.5)/k; c=a+(b-a)*t; box(g,(*c,z0+(z1-z0)*(i+1)/k-.025),(L/k+.03,w,.05),0,I[mat],.3+.4*((i*7)%5)/5,T=None) if abs(d[1])<1e-6 else box(g,(0,0,0),(L/k+.03,w,.05),0,I[mat],.3+.4*((i*7)%5)/5,T=T((*c,z0+(z1-z0)*(i+1)/k-.025),rz=rz))
    for s in(1,-1):
        A=np.array([*(a+n*s*w/2),z0]); B=np.array([*(b+n*s*w/2),z1]); m=(A+B)/2; t=unit(B-A); v=np.array([-d[1],d[0],0]); u=np.cross(t,v); K=np.linalg.norm(B-A); W=frame(m,t,v,u); box(g,(0,0,-.08),(K,.06,.30),0,I['agedwood'],.5,T=W)
        for h in(1.0,.55): box(g,(0,0,h*.86),(K,.05,.10),0,I['agedwood'],.6,T=W)
        for t_ in np.linspace(0,1,max(2,int(K/1.5)+1)): c=A+(B-A)*t_; box(g,(c[0],c[1],c[2]+.5),(.10,.10,1.1),0,I['agedwood'],.45)
    return S,None,[]
def tourboat(l=14.5,w=4.2,seed=2):
    """the excursion boat: a low white hull with a long cabin of windows under a flat roof, and a rail along the roof"""
    S=H.Scene(); g=S.g('b'); n=15; x=np.linspace(-l/2,l/2,n); k=np.clip(1-np.maximum(0,(x-l*.18)/(l*.32))**2.2,0.02,1); P=np.stack([np.stack([x,-w/2*k*.82,np.full(n,-.35)+.0*x],1),np.stack([x,-w/2*k,.55+.35*np.maximum(0,(x-l*.1)/(l*.4))**2],1)]); 
    for s in(1,-1): Q=P*[1,s,1]; grid(g,Q,I['cleanwhite'],smooth=True,flip=s>0); R_=Q+[0,0,0]; grid(g,np.stack([Q[1]-[0,0,.14],Q[1]*[1,1.012,1]-[0,0,.02]]),I['navy'],smooth=False,flip=s>0)
    top=P[1]; grid(g,np.stack([top,top*[1,-1,1]]),I['agedwood'],smooth=False); box(g,(-l/2,0,.1),(.06,w*.82,.95),0,I['cleanwhite'])
    x0,x1=-l*.40,l*.20; c=(x0+x1)/2; box(g,(c,0,.85),(x1-x0,w*.80,.60),0,I['cleanwhite']); box(g,(c,0,1.55),(x1-x0-.1,w*.78,.85),0,I['glass']); box(g,(c,0,2.05),(x1-x0+.7,w*.90,.14),0,I['cleanwhite'])
    for u in np.linspace(x0+.06,x1-.06,9): [box(g,(u,s*w*.395,1.55),(.12,.05,.9),0,I['cleanwhite']) for s in(1,-1)]
    for s in(1,-1):
        for u in np.linspace(x0,x1,8): rod(g,(u,s*w*.42,2.1),(u,s*w*.42,2.75),.02,'metal',4)
        rod(g,(x0,s*w*.42,2.75),(x1,s*w*.42,2.75),.022,'metal',4)
    box(g,(x1-.9,0,2.5),(1.1,1.5,.75),0,I['cleanwhite']); box(g,(x1-.42,0,2.6),(.2,1.3,.35),0,I['glass']); rod(g,(x1-1.2,0,2.8),(x1-1.2,0,4.1),.03,'metal',5); return S,None,[pt('tourboat',0,-w/2,1.2)]
# ------------------------------------------------------------------ land behind the sea wall
def paddies(blocks,size=(31.,96.),turn=6.,z=0.,seed=8):
    """rice fields: every block between the farm tracks is cut into long plots with a low bank between them. blocks: outlines"""
    from shapely.geometry import Polygon,box as rect; from shapely.affinity import rotate
    S=H.Scene(); g=S.g('b'); r=np.random.default_rng(seed); a=np.radians(turn); Q=np.array([[np.cos(a),np.sin(a)],[-np.sin(a),np.cos(a)]])
    for b in blocks:
        P=rotate(Polygon(b).buffer(0),-turn,origin=(0,0)); x0,y0,x1,y1=P.bounds; x0+=r.uniform(-8,0); ny=max(1,int(round((y1-y0)/size[1]))); h=(y1-y0)/ny; x=x0
        while x<x1:
            w=size[0]*r.choice((.55,1.,1.,1.5)); tone=r.uniform(.1,.9)
            for j in range(ny):
                tone=tone if r.random()<.35 else r.uniform(.05,.95); c=P.intersection(rect(x+.5,y0+j*h+.5,x+w-.5,y0+(j+1)*h-.5)).simplify(.4)
                for p in getattr(c,'geoms',[c]):
                    if p.geom_type!='Polygon' or p.area<90: continue
                    q=np.array(p.exterior.coords)[:-1]; q=q if area(q)>0 else q[::-1]; v,t_=(q,None) if len(q)<5 and not p.interiors else tri(q,[np.array(k.coords)[:-1] for k in p.interiors])[::-1]; F=[list(range(len(q)))] if t_ is None else [[int(k) for k in (f if np.cross(v[f[1]]-v[f[0]],v[f[2]]-v[f[0]])>0 else f[::-1])] for f in t_]; w_=v@Q; o=q.mean(0); g.add(np.c_[w_,np.full(len(w_),z+r.uniform(-.02,.03))],F,[((v[f]-o).clip(-120,120)).tolist() for f in F],I['paddy'],float(tone))
            x+=w
    return S,None,[]
def observatory(body,r=10.8,h=20.,seed=3):
    """round observatory: four storeys of glass held between two belts of timber louvres, a silver dome beside a dark drum on the roof, and the long exhibition hall in a white frame behind it. body: outlines of the hall"""
    out=[]
    for fine in(0,1):
        S=H.Scene(); g=S.g('b'); n=48 if fine else 40; ring=lambda R,z0,z1,mat,k=n,rnd=.5,c=(0,0,0):lathe(g,[(R,z0),(R,z1)],k,I[mat],c=c,cap=False,rnd=rnd)
        lathe(g,[(r-1.3,0),(r-1.3,h-4)],16,I['plaster'],cap=False); ring(r,0.,10.2,'smokeglass'); ring(r,13.2,16.4,'smokeglass')
        for z0,z1 in((10.0,13.2),(16.4,20.4)):
            k=int((z1-z0)/.29) if fine else 1
            if fine: lathe(g,[(r+.20,z0),(r+.20,z1)],n,I['umber'],cap=False,rnd=.2); [lathe(g,[(r+.20,z0+(i+.1)*(z1-z0)/k),(r+.52,z0+(i+.2)*(z1-z0)/k),(r+.52,z0+(i+.72)*(z1-z0)/k),(r+.20,z0+(i+.82)*(z1-z0)/k)],n,I['palewood'],cap=False,smooth=False,rnd=.3+.1*(i%5)) for i in range(k)]
            else: lathe(g,[(r+.50,z0),(r+.50,z1)],n,I['palewood'],cap=False,rnd=.4)
        lathe(g,[(0,h+.35),(r+.5,h+.35)],n,I['concrete'],cap=False); lathe(g,[(0,10.),(r+.4,10.)][::-1],n,I['plaster'],cap=False)
        for a in np.linspace(0,2*np.pi,30 if fine else 12,endpoint=False):
            c,s=np.cos(a),np.sin(a); big=int(round(a/(2*np.pi)*30))%6==0
            for z0,z1 in((0,10.),(13.2,16.4)): box(g,(0,0,0),(.55 if big else .09,.50 if big else .09,z1-z0),0,I['cleanwhite'],.5,T=T(((r+.02)*c,(r+.02)*s,(z0+z1)/2),rz=a))
        if fine: [lathe(g,[(r+.03,z),(r+.09,z),(r+.09,z+.10),(r+.03,z+.10)],n,I['cleanwhite'],cap=False,smooth=False) for z in(2.6,5.1,7.6,14.3)]
        c=(-4.2,-2.,0); lathe(g,[(5.3,h),(5.3,h+3.0)],28,I['palewood'],c=c,cap=False,rnd=.9); a=np.linspace(0,np.pi/2,9); R=4.75; lathe(g,[(R+.5,h+3.),(R,h+3.05)]+[(R*np.cos(v),h+3.05+R*np.sin(v)) for v in a],28,I['steel'],c=c,cap=False)
        for s in(-.62,.62):
            P=np.array([[np.array([c[0],c[1],h+3.05])+(R+e)*np.array([np.cos(v)*np.cos(.5),np.cos(v)*np.sin(.5),np.sin(v)])+np.array([-np.sin(.5),np.cos(.5),0])*(s+w) for e,w in((-.1,-.07),(.28,-.07),(.28,.07),(-.1,.07))] for v in np.linspace(.0,1.9,13)]); grid(g,P,I['postgrey'],smooth=False); grid(g,P,I['postgrey'],smooth=False,flip=True)
        lathe(g,[(4.6,h),(4.6,h+4.6),(0,h+4.6)],28,I['seamgrey'],c=(5.6,1.5,0),cap=False); box(g,(.6,2.2,h+1.5),(7.,6.,3.),0,I['ochrepanel'])
        for q,z1,mat in body:
            q=np.asarray(q,float); q=q if area(q)>0 else q[::-1]; L=np.r_[q,q[:1]]; e=np.r_[0,np.cumsum(np.linalg.norm(np.diff(L,axis=0),axis=1))]
            for i in range(len(q)): u,v=L[i],L[i+1]; w=e[i+1]-e[i]; g.add(np.array([[*u,-.3],[*v,-.3],[*v,z1],[*u,z1]]),[[0,1,2,3]],[[(0,0),(w,0),(w,z1),(0,z1)]],I[mat],.5)
            t_,v=tri(q); F=[[int(k) for k in (f if np.cross(v[f[1]]-v[f[0]],v[f[2]]-v[f[0]])>0 else f[::-1])] for f in t_]; g.add(np.c_[v,np.full(len(v),z1-.35)],F,[v[f].tolist() for f in F],I['concrete'],.5)
            for i in range(len(q)):
                u,v=L[i],L[i+1]; w=np.linalg.norm(v-u); d=(v-u)/max(w,1e-6)
                if w<5: continue
                rz=np.arctan2(d[1],d[0]); m=(u+v)/2; box(g,(0,0,0),(w+.3,.5,.7),0,I['cleanwhite'],.5,T=T((*m,z1+.1),rz=rz))
                for k in np.linspace(0,1,max(2,int(w/5)+1)): box(g,(0,0,0),(.55,.55,z1),0,I['cleanwhite'],.5,T=T((*(u+(v-u)*k),z1/2),rz=rz))
                for k in np.arange(2.5,w-1.5,5.): box(g,(0,0,0),(3.2,.3,2.2),0,I['ochrepanel' if int(k)%2 else 'smokeglass'],.5,T=T((*(u+d*k+np.array([d[1],-d[0]])*.02),z1*.55),rz=rz))
        out.append(S)
    return out[0],out[1],[pt('marshobservatory',-4.2,-2.,h+8.)]
class Level:
    """stands in for the bay where reeds grow on level ground"""
    def __init__(s,z): import shapely; s.sh=shapely; s.z=z
    def at(s,X,Y): return np.full(np.shape(X),s.z)
def saltpond(rings,z=0.,wide=17.,seed=3,skip=()):
    """old salt pans behind the shore: shallow grey water in a belt of reeds. skip: outlines kept free of the reeds"""
    from shapely.geometry import Polygon; from shapely.ops import unary_union
    S=H.Scene(); g=S.g('b'); P=[Polygon(q).buffer(0) for q in rings]; lake=unary_union(P); 
    for p in P: q=np.array(p.buffer(1.6).simplify(.3).exterior.coords)[:-1]; q=q if area(q)>0 else q[::-1]; t,v=tri(q); t=np.array([[int(i) for i in(f if np.cross(v[f[1]]-v[f[0]],v[f[2]]-v[f[0]])>0 else f[::-1])] for f in t]); drape(g,v,t,np.full(len(v),z+.04),'duskpond')
    b=unary_union([p.buffer(wide) for p in P]).difference(lake).difference(unary_union([Polygon(q).buffer(0) for q in skip])) if len(skip) else unary_union([p.buffer(wide) for p in P]).difference(lake)
    for i,q in enumerate(ragged(b,seed,5.,.7)): bed(S,Level(z),q,seed+i,(),9.,1.75)
    return S,None,[]
MAKE=dict(saltpond=saltpond,estuary=estuary,reedwalk=reedwalk,deckplate=deckplate,marshbridge=archbridge,levee=levee,lookout2=lookout,timberstairs=stairs,tourboat=tourboat,paddies=paddies,marshobservatory=observatory)
