"""Sea cliffs of thin beds and what lies at the foot of a cliff: heaps of fallen rock under turf, and low shelves the waves have cut.
Makers follow landmarks.py: local axes front = -Y, x right, z up, metres, returning (far, near, parts)."""
import numpy as np, hanok as H
from functools import lru_cache
from kit import *
from parts import I
def block(r,size,long=(1.,.72,.55)):
    """a broken stone: the hull of a dented box turned at random"""
    from scipy.spatial import ConvexHull
    V=r.normal(size=(13,3)); V=np.sign(V)*np.abs(V/np.linalg.norm(V,axis=1)[:,None])**.60*long*r.uniform(.80,1.12,(13,1))*size*.62; t,u=r.uniform(0,6.28),r.normal()*.35; A=np.array([[np.cos(t),np.sin(t),0],[-np.sin(t),np.cos(t),0],[0,0,1]])@np.array([[1,0,0],[0,np.cos(u),np.sin(u)],[0,-np.sin(u),np.cos(u)]]); V=V@A; h=ConvexHull(V); c=V.mean(0)
    return V,[[int(i) for i in (f if np.cross(V[f[1]]-V[f[0]],V[f[2]]-V[f[0]])@(V[f].mean(0)-c)>0 else f[::-1])] for f in h.simplices]
def froth(g,line,out,w,z,r,step=1.5):
    """an unbroken belt of white water along a shore. out: the way to the open water at each point; z: height of the water there"""
    from scipy.ndimage import gaussian_filter1d
    C=np.asarray(line,float); L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(C,axis=0),axis=1))]; s=np.arange(0,L[-1],step); n=len(s)
    if n<4: return
    at=lambda v:np.stack([np.interp(s,L,np.asarray(v,float)[:,j]) for j in(0,1)],1); c=gaussian_filter1d(at(C),1.,axis=0,mode='nearest'); N=gaussian_filter1d(at(out),1.5,axis=0,mode='nearest'); N/=np.linalg.norm(N,axis=1)[:,None]+1e-9; h=np.interp(s,L,np.broadcast_to(z,len(C))); a,b=(gaussian_filter1d(r.normal(size=n),k_,mode='nearest') for k_ in(2.,9.)); v=w*np.clip(1+.55*a/(a.std()+1e-9)*.6+.55*b/(b.std()+1e-9),.35,2.4); p0=c-N*.45*v[:,None]; p1=c+N*v[:,None]; u=0*s-1
    grid(g,np.stack([np.c_[p0,h],np.c_[p1,h]],1),I['surffroth'],uv=np.stack([np.c_[u,0*u-1],np.c_[u,0*u+1]],1),smooth=False,rnd=.8,flip=bool(np.cross(p1[1]-p0[1],c[2]-c[1])<0))
def talus(ring,tops,cell=2.2,turf=None,rough=.5,blocks=(),mat='tuffbed',edge='turftuff',green='lawn',gloom=(),foam=None,seed=5):
    """ground at the foot of a cliff inside an outline. tops: x, y, z the surface passes through; outside them it runs on level. turf: height above which grass covers it, left out for a bare shelf; blocks: outline, number, smallest and largest size, how far up the slope they thin out; gloom: x, y, reach of ground under a roof; foam: line, width and height of the froth along the water"""
    from scipy.interpolate import RBFInterpolator; from scipy.spatial import Delaunay; from scipy.ndimage import gaussian_filter, map_coordinates; from shapely.geometry import Polygon,Point; from shapely import contains_xy
    S=H.Scene(); g=S.g('b'); r=np.random.default_rng(seed); P=Polygon(np.asarray(ring,float)).buffer(0); x0,y0,x1,y1=P.bounds; tp=np.asarray(tops,float); f=RBFInterpolator(tp[:,:2],tp[:,2],kernel='linear',smoothing=.5); w=gaussian_filter(r.normal(size=(96,96)),1.3,mode='wrap'); w/=w.std(); n2=lambda x,y,k:map_coordinates(w,[(np.asarray(x)/k)%96,(np.asarray(y)/k)%96],order=1,mode='grid-wrap')
    z=lambda x,y:f(np.c_[np.ravel(x),np.ravel(y)])+rough*(1.5*n2(np.ravel(x),np.ravel(y),6.)+.6*n2(np.ravel(x)+31,np.ravel(y),2.2))
    X,Y=(v.ravel() for v in np.meshgrid(np.arange(x0,x1,cell),np.arange(y0,y1,cell))); X=X+r.uniform(-.34,.34,len(X))*cell; Y=Y+r.uniform(-.34,.34,len(Y))*cell; k=contains_xy(P.buffer(-.45*cell),X,Y); B=np.array([P.exterior.interpolate(t).coords[0] for t in np.arange(0,P.length,cell)]); Q=np.r_[np.c_[X[k],Y[k]],B]; Z=z(*Q.T); V=np.c_[Q,Z]
    T_=Delaunay(Q).simplices; c=Q[T_].mean(1); T_=T_[contains_xy(P,c[:,0],c[:,1])]; n=np.cross(V[T_[:,1]]-V[T_[:,0]],V[T_[:,2]]-V[T_[:,0]]); T_=np.where((n[:,2]<0)[:,None],T_[:,::-1],T_)
    e=np.full(len(V),-9.) if turf is None else np.clip((Z-turf)*.16+.30*n2(Q[:,0],Q[:,1],5.)+.16*n2(Q[:,0],Q[:,1]+17,2.)+(.30 if turf is not None else 0),-.5,.5); et=e[T_]; on=(et.min(1)<.5)&(et.max(1)>-.5); up=et.min(1)>=.5; gl=np.zeros(len(V))
    for x_,y_,r_ in gloom: gl=np.maximum(gl,np.clip(1.6*(1-np.hypot(Q[:,0]-x_,Q[:,1]-y_)/r_),0,1))
    uv=np.stack([np.where(on[:,None],et,0),np.where(up[:,None],0,gl[T_])],2); g.add(V,T_.tolist(),uv,np.where(up,I[green],np.where(on,I[edge],I[mat])),.5,True); g.sm=(up|on).tolist()
    for q,m,a,b,hi in blocks:
        A=Polygon(q).buffer(0); i=0
        for _ in range(m*30):
            p=r.uniform(A.bounds[:2],A.bounds[2:]); h=float(z(*p)[0])
            if i>=m: break
            if not A.contains(Point(p)) or h>hi*r.random()**.6: continue
            i+=1; s=a*(b/a)**(r.random()**2.1); v,t=block(r,s); d=float(np.clip(1.6*(1-min([np.hypot(p[0]-x_,p[1]-y_)/r_ for x_,y_,r_ in gloom] or [9])),0,1)); g.add(v+[*p,h+.16*s],t,[np.array([[0.,d]]*3)]*len(t),I[mat],float(r.uniform(.1,.95)))
    if foam:
        for q in (foam[0] if np.ndim(foam[0][0][0]) else [foam[0]]):
            q=np.asarray(q,float); t=np.gradient(q,axis=0); N=np.c_[t[:,1],-t[:,0]]; N/=np.linalg.norm(N,axis=1)[:,None]+1e-9; N=N if sum(P.contains(Point(a+b*2)) for a,b in zip(q,N))<len(q)/2 else -N; froth(g,q,N,foam[1],foam[2],r)
    return S,None,[]
@lru_cache(4)
def _rock(path,cuts,slots,seed,wash,STEP=.25):
    """the face of a cliff of thin level beds along a shore, worked out once for the whole line so that its pieces meet: where the beds lie and how far each of them stands out at every quarter metre"""
    from scipy.ndimage import gaussian_filter1d,gaussian_filter,map_coordinates
    r=np.random.default_rng(seed); q=np.array(path,float); L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(q[:,:2],axis=0),axis=1))]; s=np.arange(0,L[-1],STEP); n=len(s); nz=lambda w,k=None:(lambda v:v/(v.std()+1e-9))(gaussian_filter1d(r.normal(size=n if k is None else (k,n)),w/STEP,axis=-1,mode='nearest'))
    P=np.stack([gaussian_filter1d(np.interp(s,L,q[:,j]),2./STEP,mode='nearest') for j in(0,1)],1); t=np.gradient(np.stack([gaussian_filter1d(P[:,j],3./STEP,mode='nearest') for j in(0,1)],1),axis=0); t/=np.linalg.norm(t,axis=1)[:,None]; N=np.c_[t[:,1],-t[:,0]]; zt=gaussian_filter1d(np.interp(s,L,q[:,2]),2./STEP)+.45*nz(5.)+.25*nz(1.2)
    th=[]
    while sum(th)<zt.max()+8: th+=r.uniform(.09,.24,r.integers(4,11)).tolist() if r.random()<(.80 if sum(th)<9 else .42) else r.uniform(.28,.66,r.integers(2,5)).tolist()   # packs of thin beds between a few thick ones, which lie higher up
    th=np.array(th); m=len(th); w=1+.42*(lambda v:v/v.std())(gaussian_filter(r.normal(size=(m,n)),(1.1,7./STEP),mode='nearest')).clip(-1.9,1.9); fold=1.5*nz(85.)+.55*nz(24.)+.20*nz(7.); Z=np.concatenate([np.zeros((1,n)),np.cumsum(th[:,None]*w,0)])-2.6+fold-fold.min()*0
    runs=lambda a,b,f:(lambda c:f(len(c)+1)[np.searchsorted(c,s)])(np.cumsum(r.uniform(a,b,int(s[-1]/a)+2)))
    k=np.clip(th/.26,.45,1.35); u=r.random(m); B=np.where(u<.13,r.uniform(.16,.46,m),np.where(u<.32,-r.uniform(.10,.28,m),r.normal(size=m)*.05))*k; E=np.repeat(B[:,None],n,1); i=0
    for j in range(m): E[j]+=runs(.5,3.3,lambda c:r.normal(size=c)*.10*k[j]-(r.random(c)<.07)*r.uniform(.3,.75,c)*k[j])+.03*r.normal(size=n)   # every bed is broken at places of its own
    while i<m: g=int(r.integers(4,15)); E[i:i+g]+=runs(2.4,7.5,lambda c:r.normal(size=c)*.34); i+=g   # joints that run through several beds
    M=gaussian_filter(r.normal(size=(100,n)),(11,6.5/STEP),mode='nearest'); M/=M.std(); M2=gaussian_filter(r.normal(size=(100,n)),(4,2.1/STEP),mode='nearest'); M2/=M2.std()
    C=sorted([list(c) for c in cuts]); x=r.uniform(3,9)
    while x<s[-1]: 
        if all(abs(x-c[0])>6 for c in C): h=r.uniform(.45,1.5)*np.interp(x,s,zt); C.append([x,r.uniform(.3,1.3),r.uniform(.7,2.8),h,r.normal()*.10])
        x+=r.uniform(6,19)
    C=sorted(C); xs=np.array([-9]+[c[0] for c in C]+[s[-1]+9]); j=np.searchsorted(xs,s).clip(1,len(xs)-1); u=2*(s-xs[j-1])/(xs[j]-xs[j-1])-1; butt=r.uniform(.5,1.3,len(xs))[j]*(.25-np.abs(u)**9)+r.normal(size=len(xs))[j]*.85+r.normal(size=len(xs))[j]*.40*u; hb=r.uniform(.42,.85,len(xs))[j]*zt; sb=np.where(r.random(len(xs))<.6,r.uniform(.5,1.7,len(xs)),0)[j]; ed=r.uniform(-1,1,(m,2)); plin=np.clip(1.1+.9*nz(6.),0,2.6)*(1-np.clip(np.interp(s,L,q[:,3]),0,1)); wet=np.clip(np.interp(s,L,q[:,3]),0,1)*(.75+.35*nz(3.))
    def D(i,k_,z):
        """how far bed i stands out at the places k_ and heights z, and how deep that lies inside an opening"""
        zz=np.clip((z+4)/.5,0,98); d=.95*map_coordinates(M,[zz,k_],order=1)+.38*map_coordinates(M2,[zz,k_],order=1)+butt[k_]+E[i,k_]-.05*(z-5)-sb[k_]*np.clip((z-hb[k_])/.5,0,1)+plin[k_]*np.clip(1-z/1.7,0,1)**.8-1.1*np.clip((z-zt[k_]+2.6)/2.6,0,1)**1.7-wash*wet[k_]*np.exp(-((z-.55)/.75)**2); o=0*d; x=s[k_]
        for x0,w0,dp,h,ln in C:
            a=np.abs(x-x0)<w0*2+6
            if a.any(): w1=w0*(1+.7*np.clip(1-z[a]/h,0,1))*(1+.14*ed[i,0]); c=dp*np.clip(1.7*(1-np.abs(x[a]-x0-ln*(z[a]-3))/w1),0,1)*np.clip((h-z[a])/1.4+.5,0,1); d[a]-=c; o[a]=np.maximum(o[a],.55*c)
        for x0,w0,h,dp,ln in slots:   # a cave is widest at the water and closes upwards to a slit; the beds round its mouth hang over it
            a=np.abs(x-x0)<w0*1.6+8
            if a.any(): f=np.clip(1-np.clip(z[a],0,None)/h,0,1); w1=(w0*f**.62+.05)*(1+.07*ed[i,1]); g_=np.abs(x[a]-x0-ln*z[a])/w1; c=dp*np.clip(2.6*(1-g_),0,1)*(f>.02); d[a]+=.28*np.exp(-((g_-1.25)/.3)**2)*(f>.02)-c; o[a]=np.maximum(o[a],c)
        return d,o
    return dict(s=s,P=P,N=N,zt=zt,Z=Z,th=th,D=D,STEP=STEP,m=m)
def strata(path,at,span,cuts=(),slots=(),seed=17,wash=.9,back=8.,fine=(.52,1),far=(1.6,3),mat='shale',top='ground'):
    """one piece of a sea cliff of thin beds. path: x, y, height of the crest over the sea, share of the foot that stands in water, with the land on its left, for the whole cliff; at: the origin of this piece; span: from and to along the path;
    cuts: place, half width, depth, height, lean of clefts that are not left to chance; slots: place, half width at the water, height, depth, lean of caves; fine, far: metres between two columns and number of beds to a row, for the near and the distant version"""
    R=_rock(tuple(map(tuple,path)),tuple(map(tuple,cuts)),tuple(map(tuple,slots)),seed,wash); s,P,N,zt,Z,th,m=(R[k] for k in('s','P','N','zt','Z','th','m')); o_=np.array([*at,0.])
    def build(ds,g_):
        S=H.Scene(); g=S.g('b'); r=np.random.default_rng(seed+int(span[0])); c=np.linspace(span[0],span[1],max(2,int(round((span[1]-span[0])/ds)))+1); nc=len(c); z_=[];d_=[];o=[];k_=[];u_=[]
        for a in range(0,m,g_):
            b=min(a+g_,m); e=c+np.r_[0,r.uniform(-.36,.36,nc-2)*ds,0]; k=np.round(e/R['STEP']).astype(int).clip(0,len(s)-1); i=a+int(np.argmax(np.abs(th[a:b]))) if b-a>1 else a; lo,hi=Z[a][k],Z[b][k]
            if lo.min()>zt.max() or hi.max()<-1.6: continue
            for f,pr in(((0.,-.10),(.3,.02),(.78,.05),(1.,-.07)) if th[a:b].sum()>.27 and g_==1 else ((0.,-.03),(1.,0.))): z=lo+(hi-lo)*f; d,oo=R['D'](i,k,z); z_.append(z); d_.append(d+pr*(.4+1.2*r.random(nc))); o.append(oo); k_.append(k); u_.append(np.full(nc,(a+(b-a)*f)*.46))
        z_,d_,o,k_,u_=(np.array(v) for v in(z_,d_,o,k_,u_)); T=zt[k_]; last=np.maximum((z_<T).sum(0)-1,0); J=np.arange(nc); R_=len(z_); ab=np.arange(R_)[:,None]>last; z_=np.where(ab,T[last,J],z_); d_=np.where(ab,d_[last,J],d_); o=np.where(ab,o[last,J],o); k_=np.where(ab,k_[last,J],k_); z_=np.maximum(z_,-1.4)
        V=np.concatenate([P[k_]+N[k_]*d_[...,None],z_[...,None]],2)-o_; uv=np.stack([u_-30.,1+np.clip(o/3.4,0,1)],2); grid(g,V,I[mat],uv=uv,smooth=True,rnd=.55)
        k=k_[-1]; dc=d_[-1]; E_=[V[-1]]; w=r.normal(size=(5,nc))
        for j,f in enumerate((.10,.28,.56,1.)): dd=dc+(np.minimum(-back,dc-2.)-dc)*f; E_.append(np.c_[P[k]+N[k]*dd[:,None],zt[k]+.10+.35*np.sin(f*3.1)+.10*w[j]*(f<1)-.9*(f==1)]-o_)   # it dips under the strip of land behind
        grid(g,np.array(E_),I[top],uv=np.zeros((5,nc,2)),smooth=True,rnd=.5); return S
    return build(*far),build(*fine),[]
def brow(path,back,sea,inset=5.5,dry=()):
    """strip of land behind the edge of a cliff made of strata, which ties it to the ground of the place. path: as for strata; back: how far the strip reaches at each point of the path; sea: height of the water over the centre of the place; dry: x, y, r of places where no water reaches the foot"""
    from scipy.ndimage import gaussian_filter1d
    from sights import outline
    S=H.Scene(); g=S.g('b'); q=np.array(path,float); L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(q[:,:2],axis=0),axis=1))]; s=np.arange(0,L[-1],2.); n=len(s); g1=lambda v,w:gaussian_filter1d(v,w/2,axis=0,mode='nearest'); P=g1(np.stack([np.interp(s,L,q[:,j]) for j in(0,1)],1),2.); t=np.gradient(g1(P,3.),axis=0); t/=np.linalg.norm(t,axis=1)[:,None]; N=np.c_[t[:,1],-t[:,0]]; zt=g1(np.interp(s,L,q[:,2]),5.)+sea; bk=g1(np.interp(s,L,back),5.); foot=np.c_[P-N*np.minimum(inset,.5*bk)[:,None],0*s+sea+.2]
    a=np.minimum(5.,.6*bk); O=[a,a+.15*(bk-a),a+.35*(bk-a),a+.6*(bk-a),a+.85*(bk-a),bk]; rise=(-1.6,-.5,.05,.25,.25,.1); Q=[np.c_[P-N*o[:,None],zt+e] for o,e in zip(O,rise)]; l=Q[-1].copy(); Q+=[np.c_[l[:,:2]+N*1.5,l[:,2]-2.5]]; R_=len(Q)
    grid(g,np.array(Q),I['ground'],uv=np.zeros((R_,n,2)),smooth=True,rnd=.5); m_=g.v[0].reshape(-1,3) if isinstance(g.v[0],np.ndarray) else np.array(g.v[0],float); g.v[0]=m_.copy(); w=np.repeat(np.clip((np.arange(R_)-2)/3,0,1),n)
    wet=np.all([np.hypot(P[:,0]-x,P[:,1]-y)>r_ for x,y,r_ in dry],0) if dry else np.ones(n,bool)
    S.over=dict(rings=outline(foot[:,:2],l[:,:2]),tops=outline(Q[0][:,:2],l[:,:2]),foot=foot,inner=l,w=(0*w,w),n=n,out=N,reach=np.full(n,3.),hold=True,lay=(0,(0.,0.,.1,.45,.92,1.)),seen=np.repeat(np.arange(R_)<R_-1,n),wet=wet); return S,None,[]
def ledges(path,at,span,width,rock=None,rise=2.5,shelf=1.25,low=.35,drop=1.3,steps=64,seed=9,fine=(.7,1),far=(2.4,3),pools=3,mat='shale'):
    """floor of rock before a cliff of thin beds, planed off by the sea: a stair of broken beds at the foot of the cliff, then long narrow treads that follow the shore, each the top of one bed. path: as for strata; width: of the floor at each point of the path; rock: cuts and slots of the strata behind it, so that the stair follows their foot; rise, shelf, low, drop: height over the sea at the cliff, where the stair ends, at the far side of the floor, and depth under it at the outer edge; pools: places where water is left standing"""
    from scipy.ndimage import gaussian_filter1d,gaussian_filter
    r=np.random.default_rng(seed); q=np.array(path,float); L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(q[:,:2],axis=0),axis=1))]; st=.25; s=np.arange(0,L[-1],st); n=len(s); g1=lambda v,w:gaussian_filter1d(v,w/st,axis=-1,mode='nearest'); P=np.stack([g1(np.interp(s,L,q[:,j]),2.) for j in(0,1)],1); t=np.gradient(np.stack([g1(P[:,j],9.) for j in(0,1)],1),axis=0); t/=np.linalg.norm(t,axis=1)[:,None]; N=np.c_[t[:,1],-t[:,0]]; W=g1(np.interp(s,L,width),5.); K=steps+1
    nz=lambda a,b,k=K:(lambda v:v/v.std())(gaussian_filter(r.normal(size=(k,n)),(a,b/st),mode='nearest')); runs=lambda a,b,f:(lambda c:f(len(c)+1)[np.searchsorted(c,s)])(np.cumsum(r.uniform(a,b,int(s[-1]/a)+2))); u=np.arange(steps); stair=u<11; edge=u>=steps-11
    wd=np.where(stair,r.uniform(.22,.85,steps),np.where(edge,r.uniform(.3,1.1,steps),np.exp(r.normal(size=steps)*.62))); m_=wd[:,None]*np.exp((.50*nz(.8,6.,steps)+.22*nz(.6,1.6,steps)).clip(-1.6,1.3)); small=np.clip(W/18,.08,1); m_[stair]*=small; mid=~stair; m_[mid]*=(np.maximum(W-m_[stair].sum(0),.3)/m_[mid].sum(0)); Y=np.r_[np.zeros((1,n)),np.cumsum(m_,0)]; f=Y/Y[-1]
    gap=np.minimum(np.diff(Y,axis=0)[:-1],np.diff(Y,axis=0)[1:])
    for k in range(1,steps): Y[k]+=runs(1.,6.5,lambda c:r.uniform(-.46,.46,c))*gap[k-1]   # every slab is broken off at places of its own
    if rock: R=_rock(tuple(map(tuple,path)),tuple(map(tuple,rock[0])),tuple(map(tuple,rock[1])),17,.9); z0=np.array([.9,1.5,2.1,2.7]); foot=np.max([R['D'](np.clip((R['Z'][:,::4].mean(1)<z_).sum(),0,R['m']-1),np.arange(len(R['s'])),np.full(len(R['s']),z_))[0] for z_ in z0],0); foot=g1(np.interp(s,R['s'],foot),.8); Y+=(foot-.3)*np.exp(-Y/4.5)
    Y+=f*(1-f)*4*np.clip(W/30,0,1)*1.3*nz(1,12.,1); Y[0]=np.minimum(-7.,Y[1]-1.)
    d=np.r_[r.uniform(.6,1.4,11),np.zeros(steps-22),r.uniform(.5,1.5,11)]; z=np.zeros(steps); z[:11]=rise-(rise-shelf)*np.cumsum(d[:11])/d[:11].sum(); w_=np.where(r.random(steps-22)<.64,-r.uniform(.05,.24,steps-22),r.uniform(.05,.30,steps-22)); w_-=w_.mean(); z[11:-11]=np.linspace(shelf,low,steps-22)+np.cumsum(w_)*.55; z[-11:]=z[-12]-(z[-12]+drop)*np.cumsum(d[-11:])/d[-11:].sum(); z=np.r_[rise+.35,z]; zz=z[:,None]+.07*nz(1.5,11.)+.035*nz(.6,2.5)
    for k in range(steps-1,0,-1): gone=runs(1.5,7.,lambda c:(r.random(c)<(.24 if k<14 else .15)).astype(float)); zz[k]=np.where(gone>0,zz[k+1]+.03,zz[k])
    for _ in range(int(s[-1]/4.5)):   # where a block of several beds is gone
        a=int(r.integers(1,steps-9)); b=a+int(r.integers(3,8)); i=int(r.integers(0,n)); j=i+int(r.uniform(1.4,5.5)/st); zz[a:b,i:j]=np.minimum(zz[a:b,i:j],zz[b,i:j]+.02*np.arange(b-a)[::-1,None])
    pl=sorted(r.permutation([k for k in range(13,steps-12) if z[k+1]>z[k]+.05 and .2<z[k]])[:pools]) if pools else []
    def build(ds,g_):
        S=H.Scene(); g=S.g('b'); c=np.linspace(*span,max(2,int(round((span[1]-span[0])/ds)))+1); k=np.round(c/st).astype(int).clip(0,n-1); E=[];U=[]; idx=list(range(0,K,g_)); pt_=lambda y,h:np.c_[P[k]+N[k]*y[:,None],h]-np.array([*at,0.])
        for a,b in zip(idx,idx[1:]+[None]):
            y0=Y[a][k]; y1=Y[b][k] if b is not None else y0+.4; h0=zz[a][k]; wet=64. if h0.mean()<.34 else 0.; lip=np.clip(.34*(y1-y0),0,.20); E+=[pt_(y0,h0),pt_(y1-lip,h0+.05*np.minimum(y1-y0,2.))]; U+=[np.c_[c-span[0],4+wet+y0.clip(0)],np.c_[c-span[0],4+wet+y1.clip(0)]]
            if g_==1 and a in pl and b is not None and len(c)>6: h=np.full(len(c),np.quantile(h0,.45)+.02); grid(g,np.stack([pt_(y0-.05,h),pt_(y1+.02,h)],1),I['water'],uv=np.zeros((len(c),2,2)),smooth=True,rnd=.5,flip=True)
        E.append(pt_(Y[-1][k]+.9,0*c-2.6)); U.append(U[-1]); grid(g,np.array(E),I[mat],uv=np.array(U),smooth=True,rnd=.55,flip=True); return S
    return build(*far),build(*fine),[]
MAKE=dict(talus=talus,strata=strata,brow=brow,ledges=ledges)
