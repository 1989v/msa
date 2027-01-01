"""terrain, ground classes, city blocks and planting from the open map extract and Copernicus GLO-30"""
import numpy as np, cv2, os, glob
from scipy.ndimage import map_coordinates, gaussian_filter, grey_opening, distance_transform_edt, maximum_filter, minimum_filter
from kit import *
from parts import I
DEM=os.environ.get('DIORAMA_DEM','dem')
from scipy.spatial import cKDTree
class Relief:
    """height above the site centre; valley floors come from a morphological opening so that roofs do not leak in"""
    def __init__(s,lat,lon,R,flat=(),court=(),rise=(),hill=False):
        import tifffile; s.drawn=s.split=None; s.low=[]; s.decks=[]; s.over=[]; s.holes=[]; s.lat,s.lon,s.R=lat,lon,R; s.ml=111320*np.cos(np.radians(lat)); s.t={}
        for f in glob.glob(f'{DEM}/n*e*.tif'): b=os.path.basename(f); s.t[(int(b[1:3]),int(b[4:7]))]=f
        s.img={}; s.tf=tifffile; n=int(2*(R+500)/15)+1; ax=np.linspace(-R-500,R+500,n); E,N=np.meshgrid(ax,ax,indexing='ij'); Z=s.raw(E,N); step=ax[1]-ax[0]; k=int(160/step); op=gaussian_filter(grey_opening(Z,(k,k)),45/step); rg=maximum_filter(gaussian_filter(Z,1),int(260/step))-minimum_filter(gaussian_filter(Z,1),int(260/step)); w=np.ones_like(Z) if hill else gaussian_filter(np.clip((rg-38)/40,0,1),30/step); s.Z=op*(1-w)+gaussian_filter(Z,.8)*w; s.ax=ax; s.w=w; s.step=step
        for q in court: # tree crowns and roofs round a precinct leave bumps in the surface model: keep only its broad slope
            m=np.zeros(Z.shape,np.uint8); c=np.round((np.asarray(q,float)-ax[0])/step*16).astype(np.int32)[:,::-1]; cv2.fillPoly(m,[c],1,cv2.LINE_8,4); m=m.astype(float); lo=np.minimum(s.Z,op); a=gaussian_filter(m,48/step); w=np.clip(gaussian_filter(m,10/step)*2-.7,0,1); s.Z=s.Z*(1-w)+gaussian_filter(lo*m,48/step)/np.maximum(a,1e-3)*w
        s.z0=float(s.at(0,0,False)); s.Z=s.Z-s.z0
        for x,y,r,h in rise: s.Z=s.Z+h*np.exp(-(np.hypot(E-x,N-y)/r)**4)   # steps in the ground that a 30 m surface model has lost
        for x,y,r,*h in flat: d=np.hypot(E-x,N-y); f=np.exp(-(d/r)**4); s.Z=s.Z*(1-f)+(h[0] if h else float(s.at(x,y)))*f
        s.first=s.Z.copy()
    def rest(s,z):
        """count heights from z metres above the sea instead of from the ground at the centre, which a surface model may have taken from a roof"""
        s.Z=s.Z+s.z0-z; s.first=s.Z.copy(); s.z0=float(z)
    def raw(s,E,N):
        la=s.lat+N/110574.; lo=s.lon+E/s.ml; out=np.zeros(np.shape(la)); 
        for key in {(int(a),int(b)) for a,b in zip(np.floor(la).ravel(),np.floor(lo).ravel())}:
            m=(np.floor(la)==key[0])&(np.floor(lo)==key[1])
            if key not in s.t: continue
            if key not in s.img: s.img[key]=s.tf.imread(s.t[key]).astype(np.float32)
            im=s.img[key]; r=(key[0]+1-la[m])*im.shape[0]-.5; c=(lo[m]-key[1])*im.shape[1]-.5; out[m]=map_coordinates(im,[r,c],order=1,mode='nearest')
        for q,z,w in s.low: k=np.clip(1+s.within(q,E,N,w)/w,0,1); out=out*(1-k)+np.minimum(out,z)*k
        return out
    def within(s,q,E,N,w):
        """distance inside an outline, negative outside, looked up no farther out than w"""
        q=np.asarray(q,float); E,N=np.broadcast_arrays(np.asarray(E,float),np.asarray(N,float)); d=np.full(E.shape,-float(w)); lo,hi=q.min(0)-w,q.max(0)+w; c=q.astype(np.float32).reshape(-1,1,2)
        for i in zip(*np.nonzero((E>lo[0])&(E<hi[0])&(N>lo[1])&(N<hi[1]))): d[i]=cv2.pointPolygonTest(c,(float(E[i]),float(N[i])),True)
        return d
    def laid(s,x,y): return np.any([s.within(q,x,y,1.)>0 for q,*_ in s.low],0) if s.low else np.zeros(np.shape(x),bool)
    def at(s,x,y,deck=True):
        x,y=np.broadcast_arrays(np.asarray(x,float),np.asarray(y,float)); r=map_coordinates(s.Z,[(np.atleast_1d(x)-s.ax[0])/s.step,(np.atleast_1d(y)-s.ax[0])/s.step],order=1,mode='nearest').reshape(x.shape)
        if s.drawn is not None:
            ax,Z=s.drawn; e=ax[1]-ax[0]; m=np.maximum(np.abs(x),np.abs(y))<s.R-1; i=((x-ax[0])/e).astype(int).clip(0,len(ax)-2); j=((y-ax[0])/e).astype(int).clip(0,len(ax)-2); u,v=(x-ax[i])/e,(y-ax[j])/e; a,b,c,d=(Z[i+p,j+q] if s.split is None else np.where(s.seaward(x,y),s.split[1][i+p,j+q],Z[i+p,j+q]) for p,q in((0,0),(1,0),(1,1),(0,1))); r=np.where(m,np.where(u>=v,a+u*(b-a)+v*(c-b),a+u*(c-d)+v*(d-a)),r)
        for Q,z in [*(([q],z) for q,z in s.decks),*s.over] if deck else ():
            q=Q[0]; m=(x>=q[:,0].min())&(x<=q[:,0].max())&(y>=q[:,1].min())&(y<=q[:,1].max())
            if not m.any(): continue
            px,py=x[m],y[m]; c=np.zeros(px.shape,bool)
            for q in Q:
                for (x0,y0),(x1,y1) in zip(q,np.roll(q,-1,0)):
                    if y0!=y1: c^=((y0>py)!=(y1>py))&(px<x0+(py-y0)*(x1-x0)/(y1-y0))
            r=np.array(r); r[m]=np.where(c,z(px,py) if callable(z) else z,r[m])
        return r if x.ndim else float(r)
    def settle(s,cell=12.,pins=()):
        """from here on heights are read off the triangles that are drawn, so that nothing floats over them or sinks in. pins: [x, y, height] given to the nearest corner of those triangles"""
        ax=np.linspace(-s.R,s.R,int(2*s.R/cell)+1); Z=s.at(*np.meshgrid(ax,ax,indexing='ij'),False)
        for x,y,h in pins: Z[np.abs(ax-x).argmin(),np.abs(ax-y).argmin()]=h
        s.drawn=(ax,Z)
    def shore(s,l):
        """a 30 m surface model smears a sea cliff over the rocks at its foot: outside a piece of land that ends in the sea the ground lies just above the water"""
        o,c=l['far'].over,np.array(l['c'],float); f=o['foot'][:,:2]+c; z=o['foot'][:,2]; E,N=np.meshgrid(s.ax,s.ax,indexing='ij'); m=(E>f[:,0].min()-130)&(E<f[:,0].max()+130)&(N>f[:,1].min()-130)&(N<f[:,1].max()+130)
        P_=np.c_[E[m],N[m]]; d=np.linalg.norm(P_[:,None]-f[None,::4],axis=2); i=d.argmin(1); away_=((P_-f[::4][i])*o['out'][::4][i]).sum(1)>-o['reach'][::4][i]; low=(z[::4][i]<-s.z0+4)&(d.min(1)<130)&away_; s.Z[m]=np.where(low,np.minimum(s.Z[m],-s.z0+.7),s.Z[m])
    def hold(s,l):
        """a sea cliff parts the drawn ground in two: on the land side it stands at the height of the surface model right up to the edge, on the sea side it keeps the shore level. One grid for both would climb from one to the other inside a square"""
        o,c=l['far'].over,np.array(l['c'],float); f=o['foot'][:,:2]+c; ax,Z=s.drawn; ti,to=cKDTree(o['inner'][:,:2]+c),cKDTree(f)
        def land_(E,N): P_=np.c_[E.ravel(),N.ravel()]; a,(b,i)=ti.query(P_)[0],to.query(P_); e=(i<2)|(i>len(f)-3); a=np.where(e,1e4,a); b=np.where(e,1e4,b); return (a<b).reshape(E.shape),np.minimum(a,b).reshape(E.shape)   # past the two ends of the cliff there are no sides
        E,N=np.meshgrid(ax,ax,indexing='ij'); u,d=land_(E,N); m=d<130; up=np.array(Z); up[m]=np.maximum(Z[m],map_coordinates(s.first,[(E[m]-s.ax[0])/s.step,(N[m]-s.ax[0])/s.step],order=1,mode='nearest'))
        E,N=np.meshgrid(s.ax,s.ax,indexing='ij'); u,d=land_(E,N); m=u&(d<130)&(np.maximum(np.abs(E),np.abs(N))>s.R-1-s.step); s.Z[m]=np.maximum(s.Z[m],s.first[m])   # land that runs out of the detailed square
        g=np.arange(-s.R,s.R+1.,1.); u,d=land_(*np.meshgrid(g,g,indexing='ij')); s.split=(~u&(d<130),Z); s.drawn=(ax,up)
    def seaward(s,x,y):
        """whether points lie on the sea side of a cliff that parts the ground"""
        M_=s.split[0]; return M_[np.clip(np.round(np.asarray(x)+s.R).astype(int),0,len(M_)-1),np.clip(np.round(np.asarray(y)+s.R).astype(int),0,len(M_)-1)]
    def strand(s,q,up=1.4,z=None,reach=7.,fill=False):
        """a beach under a sea cliff or the floor of a gorge, which a 30 m surface model has filled with the slope behind it. up: height over the sea, z: height over the site centre instead, reach: how far past the outline it goes on, fill: lift lower ground as well"""
        E,N=np.meshgrid(s.ax,s.ax,indexing='ij'); q=np.asarray(q,np.float32).reshape(-1,1,2); lo,hi=q.min((0,1))-reach-13,q.max((0,1))+reach+13
        for i,j in zip(*np.nonzero((E>lo[0])&(E<hi[0])&(N>lo[1])&(N<hi[1]))):
            if cv2.pointPolygonTest(q,(float(s.ax[i]),float(s.ax[j])),True)>-reach: s.Z[i,j]=z if fill else min(s.Z[i,j],up-s.z0 if z is None else z)
    def adopt(s,l):
        """a landmark that is a piece of land: its feet are brought to the ground they meet, and heights inside its outline are read off it from here on"""
        from scipy.interpolate import LinearNDInterpolator
        o,c=l['far'].over,np.array(l['c'],float); V=l['far'].m['b'].v[0]; i=np.arange(len(V))%o['n']; e=2.
        low,s.split=s.split,None   # the land side of the parted ground first
        V[:,2]+=o['w'][1]*(s.at(*(o['inner'][:,:2]+c).T,False)+(.07 if low is None else .01)-o['inner'][:,2])[i]
        if 'lay' in o and low is not None:   # behind the edge the strip settles onto the lie of the land
            r0,w=o['lay']; n=o['n']
            for k,a in enumerate(w): q=slice((r0+k)*n,(r0+k+1)*n); V[q,2]+=a*(s.at(*(V[q,:2]+c).T,False)+.01-V[q,2])
        s.split=low; V[:,2]+=o['w'][0]*(s.at(*(o['foot'][:,:2]+c+(0 if low is None else o['out']*3)).T,False)+.07-o['foot'][:,2])[i]   # the foot stands on the shore side
        lo=V[:,:2].min(0)-e; u=o.get('seen',np.ones(len(V),bool)); f=LinearNDInterpolator(V[u][:,:2]+0,V[u][:,2]); X,Y=np.meshgrid(*(np.arange(a,b+e,e) for a,b in zip(lo,V[:,:2].max(0))),indexing='ij'); Z=np.nan_to_num(f(X,Y),nan=float(V[:,2].min())); s.holes.append([q+c for q in o['rings']]); s.over.append(([q+c for q in o.get('tops',o['rings'])],lambda x,y:map_coordinates(Z,[(x-c[0]-lo[0])/e,(y-c[1]-lo[1])/e],order=1,mode='nearest')))
    def bench(s,x,y,r,h):
        """a terrace that stands over the water beside it"""
        E,N=np.meshgrid(s.ax,s.ax,indexing='ij'); f=np.exp(-(np.hypot(E-x,N-y)/r)**4); s.Z=s.Z*(1-f)+h*f
    def water(s,gr,cover,sea=None,wide=False):
        """water lies level: the surface model smears banks and sea cliffs over it, so every water cell takes the lowest height nearby"""
        E,N=np.meshgrid(s.ax,s.ax,indexing='ij'); w=cover.at('water',E,N)>.5; m=cv2.boxFilter(gr.M['water'].astype(np.float32),-1,(max(3,int(s.step*gr.f)),)*2); i=((s.R-N)*gr.f).astype(int).clip(0,gr.hi-1); j=((E+s.R)*gr.f).astype(int).clip(0,gr.hi-1); w=np.where(np.maximum(np.abs(E),np.abs(N))<s.R,m[i,j]>.10,w)
        if wide: w=maximum_filter(w,3)   # the shore cells too, so that no water is drawn up the slope of the bank
        if not w.any(): return
        if sea is not None:   # the sea lies at zero, and so does the shore next to it, unless a height was given for it
            hold=np.zeros(w.shape,bool)
            for x,y,r_ in sea: hold|=np.hypot(E-x,N-y)<r_
            s.Z=np.where(w|(maximum_filter(w,3)&~hold),-s.z0,s.Z); return
        lo=minimum_filter(np.where(w,s.Z,1e6),max(3,int(110/s.step)|1)); q=np.where(w,lo,0); g=55/s.step; s.Z=np.where(w,gaussian_filter(q,g)/np.maximum(gaussian_filter(w.astype(float),g),1e-3),s.Z)
    def still(s,gr,cover):
        """a slow river stands at one height from bend to bend: every connected stretch of water takes its own middle height"""
        from scipy.ndimage import label
        E,N=np.meshgrid(s.ax,s.ax,indexing='ij'); w=cover.at('water',E,N)>.5; m=cv2.boxFilter(gr.M['water'].astype(np.float32),-1,(max(3,int(s.step*gr.f)),)*2); i=((s.R-N)*gr.f).astype(int).clip(0,gr.hi-1); j=((E+s.R)*gr.f).astype(int).clip(0,gr.hi-1); w=np.where(np.maximum(np.abs(E),np.abs(N))<s.R,m[i,j]>.10,w); L,n=label(w,np.ones((3,3)))
        for k in range(1,n+1):
            c=L==k
            if c.sum()*s.step**2>20000: s.Z[c]=np.median(s.Z[c&(np.maximum(np.abs(E),np.abs(N))<s.R)] if (c&(np.maximum(np.abs(E),np.abs(N))<s.R)).any() else s.Z[c])
    def level(s,q,near=20.,far=42.):
        """the bank of a dressed pond is level: bring the ground round its outline to one height"""
        q=np.asarray(q,np.float32); z=float(np.percentile(s.at(q[:,0],q[:,1]),35)); i0,j0=np.searchsorted(s.ax,q.min(0)-far); i1,j1=np.searchsorted(s.ax,q.max(0)+far)
        for i in range(i0,i1):
            for j in range(j0,j1): d=-cv2.pointPolygonTest(q.reshape(-1,1,2),(float(s.ax[i]),float(s.ax[j])),True); w=np.clip((far-d)/(far-near),0,1); w=w*w*(3-2*w); s.Z[i,j]+=(z-s.Z[i,j])*w
    def cliff(s,x,y,t,half,h):
        """ground behind and beside a modelled rock face stands at its top, ground in front lies at its foot"""
        E,N=np.meshgrid(s.ax,s.ax,indexing='ij'); u=(E-x)*np.cos(t)+(N-y)*np.sin(t); v=-(E-x)*np.sin(t)+(N-y)*np.cos(t)+np.minimum(np.abs(u)/half,1)**2*half*.44; S=lambda a:np.clip(a,0,1)**2*(3-2*np.clip(a,0,1)); side=1-S((np.abs(u)-half)/75); near=(np.abs(u)<half)&(np.abs(v+18)<18); z=float(np.percentile(s.Z[near],10)); front=side*S((v+110)/40)*(v<8); s.Z=s.Z*(1-front)+np.minimum(s.Z,z)*front; s.Z=np.where(v>=8,np.maximum(s.Z,z+h*1.06*side*(1-S((v-90)/170))),s.Z)
    def shelf(s,path,w,sea,gr,wood=False,back=16.,band=46.):
        """ground behind a modelled cliff that follows a path (land on its left). A 30 m surface model turns the drop into a slope that would show in front of the rock, so the step moves inland, under the top of the model. The foot lies at the lowest height in front of the rock, or at the water when the cliff stands in the sea"""
        out=110. if sea else 34.; q=np.asarray(path,float); L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(q,axis=0),axis=1))]; a=np.arange(0,L[-1]+.1,6.); c=np.c_[np.interp(a,L,q[:,0]),np.interp(a,L,q[:,1])]; d=np.gradient(c,axis=0); d/=np.linalg.norm(d,axis=1)[:,None]; n=np.c_[-d[:,1],d[:,0]]
        f=gaussian_filter(np.min([s.at(*(c-n*k).T) for k in(6,14,22,30)],0),2); f=np.full(len(f),f.min()) if sea else f; top=gaussian_filter(s.at(*(c+n*w).T),3); E,N=np.meshgrid(s.ax,s.ax,indexing='ij'); g=band+out; m=(E>q[:,0].min()-g)&(E<q[:,0].max()+g)&(N>q[:,1].min()-g)&(N<q[:,1].max()+g); P_=np.c_[E[m],N[m]]; D=np.linalg.norm(P_[:,None]-c[None],axis=2); i=D.argmin(1); dist=D[np.arange(len(i)),i]; land_=((P_-c[i])*n[i]).sum(1)>=0; fade=np.clip(np.minimum(a[i],L[-1]-a[i])/40,0,1); Z=s.Z[m]
        low=(land_&(dist<back))|(~land_&(dist<out)); up=np.where(land_&(dist>=back)&(dist<band),np.maximum(Z,top[i]),Z); dn=np.minimum(Z,f[i]); k=np.where(land_,1,np.clip((out-dist)/12,0,1)); s.Z[m]=Z+(np.where(low,Z+(dn-Z)*k,up)-Z)*fade
        px=lambda u,v:np.round((np.r_[c+n*u,(c+n*v)[::-1]]*[1,-1]+s.R)*gr.f*16).astype(np.int32)
        def paint(u,v,k):
            b=np.zeros((gr.hi,gr.hi),np.uint8); q_=px(u,v); h=len(q_)//2
            for j in range(h-1): cv2.fillConvexPoly(b,np.array([q_[j],q_[j+1],q_[-j-2],q_[-j-1]]),1,cv2.LINE_8,4)
            for o in('road','green','water','paved','soil','forest','lane'): gr.M[o][b>0]=0
            gr.M[k][b>0]=1
        if sea: paint(-out*.8,0,'water')
        paint(0,band,'green'); wood or paint(0,back+8,'paved'); gr.planes()
    def crag(s,x,y,r,amp,seed=7):
        """broken rock along a rim that a 30 m surface model has rounded off. The spacing of the teeth is not surveyed"""
        E,N=np.meshgrid(s.ax,s.ax,indexing='ij'); g=np.random.default_rng(seed); n=gaussian_filter(g.normal(size=s.Z.shape),.75); n=np.abs(n/n.std()); rim=np.clip((s.Z-gaussian_filter(s.Z,80/s.step))/14,0,1); s.Z=s.Z+amp*rim*(n-.55)*np.exp(-(np.hypot(E-x,N-y)/r)**8)
FAR=9000
class Cover:
    """ESA WorldCover 2021 around the place, resampled to local metres: tree, built, water, bare fractions"""
    def __init__(s,sid,lat,lon):
        f=f'{DEM}/lc-{sid}.npy'; s.n=1024
        if not os.path.exists(f):
            import rasterio
            from rasterio.windows import from_bounds
            ml=111320*np.cos(np.radians(lat)); ax=(np.arange(s.n)+.5)/s.n*2*FAR-FAR; E,N=np.meshgrid(ax,ax,indexing='ij'); lo=lon+E/ml; la=lat+N/110574.; out=np.full(E.shape,80,np.uint8)
            for a in sorted({int(v//3*3) for v in(la.min(),la.max())}):
                for b in sorted({int(v//3*3) for v in(lo.min(),lo.max())}):
                    m=(la//3*3==a)&(lo//3*3==b)
                    if not m.any(): continue
                    try:
                        with rasterio.open(f'/vsicurl/https://esa-worldcover.s3.eu-central-1.amazonaws.com/v200/2021/map/ESA_WorldCover_10m_2021_v200_N{a:02d}E{b:03d}_Map.tif') as t:
                            w=from_bounds(max(b,lo[m].min()-.001),max(a,la[m].min()-.001),min(b+3,lo[m].max()+.001),min(a+3,la[m].max()+.001),t.transform).round_offsets().round_lengths(); x=t.read(1,window=w,boundless=True,fill_value=80); q=t.window_transform(w); c=((lo[m]-q.c)/q.a).astype(int).clip(0,x.shape[1]-1); r=((la[m]-q.f)/q.e).astype(int).clip(0,x.shape[0]-1); out[m]=x[r,c]
                    except rasterio.errors.RasterioIOError as e: print('no land cover tile',a,b,str(e)[:80])
            np.save(f,out)
        s.c=np.load(f); s.share()
    def share(s): s.p={k:gaussian_filter(np.isin(s.c,v).astype(np.float32),1.1) for k,v in dict(tree=(10,20,95),built=(50,),water=(80,),bare=(60,70,100),crop=(40,),grass=(30,90)).items()}
    def flood(s,rings):
        """open water inside the rings: a narrow mole counts as grass in cells this coarse"""
        m=np.zeros((s.n,s.n),np.uint8); [cv2.fillPoly(m,[np.round((np.array(q,float)[:,::-1]+FAR)*s.n/(2*FAR)-.5).astype(np.int32)],1) for q in rings]; s.c[m>0]=80; s.share()
    def at(s,k,x,y): f=s.n/(2*FAR); x,y=np.broadcast_arrays(np.asarray(x,float),np.asarray(y,float)); return map_coordinates(s.p[k],[((x+FAR)*f-.5).ravel(),((y+FAR)*f-.5).ravel()],order=1,mode='nearest').reshape(x.shape)
def sea_level(s,rel):
    """whether the open water round here lies at sea level"""
    ax=(np.arange(s.n)+.5)/s.n*2*FAR-FAR; E,N=np.meshgrid(ax,ax,indexing='ij'); w=s.c==80
    return bool(w.mean()>.02 and (rel.raw(E[w],N[w])<1.5).mean()>.5)
Cover.sea=sea_level
def edge_z(rel,R,x,y):
    """ground height that also holds in the first metres outside the detailed square"""
    x,y=np.asarray(x,float),np.asarray(y,float); t=np.maximum(np.abs(x),np.abs(y))/R; k=np.clip((t-1)/.12,0,1); return rel.at(np.clip(x,-R-480,R+480),np.clip(y,-R-480,R+480))*(1-k)+(lambda h:h*k*np.where((h>45)|(h<0),1,.9))(rel.raw(x,y)-rel.z0)
def ground_mesh(S,rel,R,cell=12.):
    n=int(2*R/cell)+1; ax=np.linspace(-R,R,n); X,Y=np.meshgrid(ax,ax,indexing='ij'); grid(S.g('ground'),np.stack([X,Y,rel.at(X,Y)],-1),I['ground'],uv=np.stack([X,Y],-1)*0)
def offshore(L):
    """test for points off the foot of the sea cliffs L or under the land drawn with them, out of the detailed square as well. None without such a cliff"""
    if not L: return None
    T_=[[cKDTree(l['far'].over[k][:,:2]+np.array(l['c'],float)) for k in('inner','foot')] for l in L]
    def under(p): return np.array([sum(cv2.pointPolygonTest((q+np.array(l['c'],float)).astype(np.float32).reshape(-1,1,2),(float(a),float(b)),False)>0 for q in l['far'].over['rings'])%2 for l in L for a,b in p],bool).reshape(len(L),-1).any(0)
    def sea(x,y): P_=np.c_[x.ravel(),y.ravel()]; q=[(a.query(P_)[0],*b.query(P_),b.n) for a,b in T_]; return (np.any([(b<a)&(b<220)&(i>1)&(i<n-2) for a,b,i,n in q],0)|under(P_)).reshape(x.shape)
    return sea
def horizon(S,rel,R,far=FAR,seed=1,sea=None,river=None,tuck=False,fine=(241,46),level=False):
    """the land beyond the detailed square. tuck: the strip that lies under the edge follows the ground there, for a place whose ground falls away from its edge. river: water mask and height of a river that runs on past the edge, its banks start from the same height. fine: steps round about and outwards. level: the strip under the edge is a piece of its own, so that still water outside mirrors straight from the edge on"""
    th=np.radians(np.linspace(-180,180,fine[0])); sq=lambda a:R/np.maximum(np.abs(np.sin(a)),np.abs(np.cos(a))); t=np.geomspace(1,far/R,fine[1]); TH,Tt=np.meshgrid(th,t,indexing='ij'); r=sq(TH)*Tt; X=r*np.sin(TH); Y=r*np.cos(TH); raw=rel.raw(X,Y)-rel.z0; k=np.clip((Tt-1)/.12,0,1); near=rel.at(np.clip(X,-R-480,R+480),np.clip(Y,-R-480,R+480)); Z=near*(1-k)+np.where((raw>45)|(raw<0),raw,raw*.9)*k
    rr=np.random.default_rng(seed); a=gaussian_filter(rr.normal(size=Z.shape),(.7,.6)); a/=a.std(); Z=Z+a*2.2*k*np.clip((raw-40)/40,0,1); Z=Z if sea is None else np.where(sea(X,Y),np.minimum(Z,-rel.z0),Z); Z=Z if river is None else np.where(cv2.dilate(river[0](X,Y).astype(np.uint8),np.ones((3,3),np.uint8))>0,np.minimum(Z,river[1]),Z); G=np.stack([X,Y,Z],-1); G=np.concatenate([G[:,:1]*[.985,.985,1]-[0,0,.6],G],1); G[:,0,2]=np.minimum(G[:,0,2],rel.at(G[:,0,0],G[:,0,1])-.6) if tuck else G[:,0,2]; [grid(S.g('mount'),q,I['rock'],uv=q[...,:2]*0,flip=True) for q in((G[:,:2],G[:,1:]) if level else (G,))]   # the first ring lies under the edge of the detailed square, so that no sky shows through the seam
def dress(S,mat):
    """gives the mountains round about another material, where a place asks for one"""
    if mat: m=S.g('mount'); m.mat=[I[mat]]*len(m.mat)
W_=dict(motorway=14,trunk=14,primary=13,primary_link=6,secondary=11,secondary_link=6,tertiary=8.5,tertiary_link=5,residential=5.5,living_street=5,unclassified=5.5,service=4,construction=5,track=3)
F_=dict(pedestrian=6,footway=2.4,path=1.8,steps=2.6,cycleway=2.4,corridor=2)
ring=lambda r:np.c_[np.asarray(r[::2],float),-np.asarray(r[1::2],float)]
def sea_side(lines,R):
    """outlines of the sea in the detailed square: whatever lies to the right of the mapped coastline"""
    from shapely.geometry import LineString,Point,box; from shapely.ops import unary_union,polygonize
    C=[LineString(l['line']) for l in lines if l['kind']=='coastline']; sq=box(-R-60,-R-60,R+60,R+60); out=[]
    for g in polygonize(unary_union([sq.exterior]+[c.intersection(sq) for c in C])):
        p=g.representative_point(); c=min(C,key=p.distance); s=c.project(p); a,b=np.array(c.interpolate(max(0,s-.5)).coords[0]),np.array(c.interpolate(min(c.length,s+.5)).coords[0]); d,v=b-a,np.array(p.coords[0])-(a+b)/2
        if d[0]*v[1]-d[1]*v[0]<0: out.append(np.array(g.exterior.coords)[:-1])
    return out
class Ground:
    """signed distances of road, planting, water, paving and bare soil, plus open-sky visibility"""
    def __init__(s,d,R,soil=(),paved=(),px=1024,x=None,cover=None,forest=True,heritage=(),grass=None,dirt=False,bare=None,slab=(),earth=(),dry=(),turf=False):
        s.px,s.R,s.sea=px,R,'sea' in (x or {}); hi=px*2; f=hi/(2*R); P=lambda q:np.round((np.c_[q[:,0]+R,R-q[:,1]])*f*16).astype(np.int32); M={k:np.zeros((hi,hi),np.uint8) for k in('road','green','water','paved','soil','forest','meadow','lane','pond')}
        for q in soil: cv2.fillPoly(M['soil'],[P(np.asarray(q,float))],1,cv2.LINE_8,4)
        yard=M['soil'].copy(); ex=(x or {}).get('areas',[])   # a walk across an earthen yard leaves no mark; on grass it is bare earth
        for a in ex:
            if a['kind'] in('sand','beach','construction','playground'): cv2.fillPoly(M['soil'],[P(np.array(a['ring']))],1,cv2.LINE_8,4)
            elif a['kind'] in('farmland','orchard','pitch','cemetery','scrub','wetland'): cv2.fillPoly(M['green'],[P(np.array(a['ring']))],1,cv2.LINE_8,4)
        if cover:
            ax=(np.arange(hi)+.5)/hi*2*R-R; X,Y=np.meshgrid(ax,ax[::-1]); up=lambda k,sg:gaussian_filter(cover.at(k,X[::4,::4],Y[::4,::4]),sg); big=lambda a:cv2.resize(a.astype(np.float32),(hi,hi),interpolation=cv2.INTER_CUBIC)
            M['water']|=(big(up('water',2.4))>.55).astype(np.uint8); [cv2.fillPoly(M['water'],[P(np.asarray(q,float))],0,cv2.LINE_8,4) for q in dry]   # rock in the shade of a cliff that the land cover takes for water
            if forest: t=big(up('tree',1.6)); M['forest']|=(t>.62).astype(np.uint8); M['green']|=(t>.62).astype(np.uint8); M['green']|=(big(up('crop',2))>.55).astype(np.uint8)
            M['meadow']=(big(up('grass',2))>.55).astype(np.uint8); M['meadow'][M['forest']>0]=0; M['green']|=M['meadow']
            if grass is True: t=big(up('tree',1.6))>.5; M['meadow']|=t.astype(np.uint8); M['green']|=t.astype(np.uint8)
            M['soil']|=(big(up('built',2.4))<.36).astype(np.uint8)  # open country is bare earth, not paving
            M['soil']|=(big(up('bare',2))>.6).astype(np.uint8)
            if turf: M['green']|=M['soil']; M['meadow']|=M['soil']&(1-M['forest']); M['soil'][:]=0   # open ground among houses in gardens is grass, not sand
            if 'sea' in (x or {}): M['water'][:]=0; [cv2.fillPoly(M['water'],[P(np.asarray(q,float))],1,cv2.LINE_8,4) for q in x['sea']]
            M['forest'][M['water']>0]=0; M['green'][M['water']>0]=0
        for a in sorted(d['areas'],key=lambda a:a['kind']=='water'):
            k='soil' if a['kind']=='plaza' and any(cv2.pointPolygonTest(np.asarray(z,np.float32).reshape(-1,1,2),tuple(map(float,ring(a['ring']).mean(0))),False)>=0 for z in heritage) else dict(grass='green',forest='green',park='green',garden='green',wood='green',water='water',plaza='paved',parking='road',sand='soil',beach='soil').get(a['kind'],'green'); q=[P(ring(a['ring']))]+[P(ring(h)) for h in a.get('holes',[])]; cv2.fillPoly(M[k],q,1,cv2.LINE_8,4)
            if a['kind'] in('forest','wood'): cv2.fillPoly(M['forest'],q,1,cv2.LINE_8,4)
        if bare is not None: # open plots of a place whose missing buildings are not filled in: turf, not paving
            b=np.zeros((hi,hi),np.uint8); [cv2.fillPoly(b,[P(np.asarray(q,float))],1,cv2.LINE_8,4) for q in bare]; e=(distance_transform_edt(b==0)/f>16)&(M['paved']==0)&(M['water']==0)&(M['soil']==0)&(M['green']==0); M['green'][e]=1; M['meadow'][e]=1
        for q in(grass if isinstance(grass,list) else ()): z=[P(circle(*q) if len(q)==3 and np.ndim(q)==1 else np.array(q,float))]; [cv2.fillPoly(M[k],z,v,cv2.LINE_8,4) for k,v in(('green',1),('meadow',1),('forest',0),('soil',0))]
        if grass is True: M['meadow']|=M['forest']; M['forest'][:]=0
        s.lines=[]
        for p in d['paths']:
            q=ring(p['line']); k=p['kind']
            if k=='living_street' and len(q)>3 and np.allclose(q[0],q[-1]): cv2.fillPoly(M['paved'],[P(q)],1,cv2.LINE_8,4)   # the outline of a stone way, not a street
            elif dirt and W_.get(k,9)<=5.5: cv2.polylines(M['lane'],[P(q)],False,1,max(1,int(round(W_[k]*.7*f))),cv2.LINE_8,4)
            elif k in W_: cv2.polylines(M['road'],[P(q)],False,1,max(1,int(round(W_[k]*f))),cv2.LINE_8,4); s.lines.append((k,q))
            elif k in F_: t=np.zeros_like(yard); cv2.polylines(t,[P(q)],False,1,max(1,int(round(F_[k]*f))),cv2.LINE_8,4); y=np.ones_like(yard) if dirt=='paths' else yard; M['paved']|=t&(1-y); M['lane']|=t&y
            elif k in('stream','river','drain'): cv2.polylines(M['water'],[P(q)],False,1,max(1,int(round((8 if k=='river' else 2.4)*f))),cv2.LINE_8,4)
        for q in paved: cv2.fillPoly(M['paved'],[P(np.asarray(q,float))],1,cv2.LINE_8,4)
        M['soil']|=M['lane']; M['green'][(M['road']>0)|(M['paved']>0)|(M['lane']>0)]=0; M['forest'][(M['road']>0)|(M['paved']>0)]=0; M['soil'][M['road']>0]=0; sand=np.zeros_like(M['soil']); [cv2.fillPoly(sand,[P(np.array(a['ring']))],1,cv2.LINE_8,4) for a in ex if a['kind'] in('sand','beach')]; M['green'][sand>0]=0; M['soil'][M['green']>0]=0
        for q in(grass if isinstance(grass,list) else ()):   # a drawn lawn holds even where the map calls the whole yard sand
            z=np.zeros_like(sand); cv2.fillPoly(z,[P(circle(*q) if len(q)==3 and np.ndim(q)==1 else np.array(q,float))],1,cv2.LINE_8,4); z=(z>0)&(sand>0)&(M['lane']==0)&(M['paved']==0)&(M['road']==0); M['green'][z]=1; M['soil'][z]=0
        for q in earth: z=[P(np.asarray(q,float))]; [cv2.fillPoly(M[k],z,v,cv2.LINE_8,4) for k,v in(('green',0),('forest',0),('meadow',0),('soil',1))]   # swept earth where woodland seen from space covers a courtyard
        for q in slab: z=[P(np.asarray(q,float))]; [cv2.fillPoly(M[k],z,v,cv2.LINE_8,4) for k,v in(('paved',1),('soil',0),('green',0),('forest',0))]   # paving on earth shows field stones, here cut slabs
        s.M=M; s.laid=(earth,slab); s.f=f; s.hi=hi; s.planes()
    def relay(s):
        """swept earth and paving laid again where a modelled cliff has turned the ground behind it to grass"""
        P=lambda q:np.round((np.c_[q[:,0]+s.R,s.R-q[:,1]])*s.f*16).astype(np.int32); M=s.M
        for Q,on in zip(s.laid,('soil','paved')):
            for q in Q: [cv2.fillPoly(M[k],[P(np.asarray(q,float))],int(k==on),cv2.LINE_8,4) for k in('green','forest','meadow','soil','paved')]
        s.planes()
    def planes(s):
        sd=lambda m:np.clip(cv2.resize((distance_transform_edt(m)-distance_transform_edt(1-m)).astype(np.float32)/s.f,(s.px,s.px),interpolation=cv2.INTER_AREA)/6*127+128,0,255); s.pl=[sd(s.M[k]&(1-s.M['pond']) if k=='water' else s.M[k]|s.under if k=='soil' and hasattr(s,'under') else s.M[k]) for k in('road','green','water','paved','soil')]   # a dressed pond has a surface of its own
    def soften(s,zones,worn=.09,seed=7):
        """turf of a village: it wears through to earth in patches, and the earth runs on beneath its edge so that no strip of paving shows between the two"""
        f=s.f; z=np.zeros((s.hi,s.hi),np.uint8); [cv2.fillPoly(z,[np.round((np.c_[q[:,0]+s.R,s.R-q[:,1]])*f*16).astype(np.int32)],1,cv2.LINE_8,4) for q in(np.asarray(v,float) for v in zones)]
        n=np.random.default_rng(seed).normal(size=z.shape); n=sum(k*(lambda a:a/a.std())(gaussian_filter(n,g*f)) for k,g in((1.,2.2),(.8,6.))); y,x=np.nonzero(z); t=np.quantile(n[y[::7],x[::7]],1-worn); w=(n>t)&(z>0)&(s.M['green']>0); s.M['green'][w]=0; s.M['meadow'][w]=0; s.M['soil'][w]=1; s.under=((distance_transform_edt(s.M['soil']==0)/f<1.4)&(s.M['green']>0)&(z>0)).astype(np.uint8); s.planes()
    def hit(s,k,x,y): i=np.clip(((s.R-np.asarray(y))*s.f).astype(int),0,s.hi-1); j=np.clip(((np.asarray(x)+s.R)*s.f).astype(int),0,s.hi-1); return s.M[k][i,j]>0
    def dry(s,L):
        """rings of land that the map or the land cover draws as water"""
        for q in L: m=np.zeros((s.hi,s.hi),np.uint8); cv2.fillPoly(m,[np.round((np.c_[q[:,0]+s.R,s.R-q[:,1]])*s.f*16).astype(np.int32)],1,cv2.LINE_8,4); s.M['water'][m>0]=0; s.M['green'][m>0]=1
        s.planes()
    def basins(s,L):
        """a cut pond is water right up to its wall; a dry channel shows its earthen bed"""
        f=s.f; P=lambda q:np.round((np.c_[q[:,0]+s.R,s.R-q[:,1]])*f*16).astype(np.int32)
        for q,h,dry in L:
            m=np.zeros((s.hi,s.hi),np.uint8); cv2.fillPoly(m,[P(np.asarray(v)) for v in [q]+list(h)],1,cv2.LINE_8,4)
            near=distance_transform_edt(m==0)/f; s.M['water'][near<(0 if s.sea else 3 if dry else 14)]=0   # land cover seen from space spills over the edge
            if not dry: s.M['water'][near<.4]=s.M['pond'][near<.4]=1
            else: s.M['soil'][m>0]=1; s.M['paved'][m>0]=0; s.M['green'][m>0]=0; s.M['lane'][near<.5]=1
        s.planes()
    def save(s,vis,path,cover=None):
        v=cv2.resize(vis.astype(np.float32),(s.px,s.px),interpolation=cv2.INTER_CUBIC); a=[*s.pl,np.clip(v*255,0,255)]; 
        h=s.px//2; f=[cv2.resize(cover.p[k].T[::-1],(h,h),interpolation=cv2.INTER_AREA)*255 for k in('tree','built','water')]; cv2.imwrite(path,np.vstack([np.hstack(a[:3]),np.hstack(a[3:]),np.hstack(f+[np.zeros((h,s.px*3-h*3))])]).round().astype(np.uint8))
def height_of(b,q):
    a=cv2.contourArea(q.astype(np.float32)); r=np.random.default_rng(abs(hash(b['osm']))%2**32 if False else int(''.join(c for c in b['osm'] if c.isdigit()))%2**32); L=float(np.max(q.max(0)-q.min(0)))
    if b.get('height'): return float(b['height']),a,r
    if b.get('levels'): return float(b['levels'])*3.3+1.2,a,r
    k=b['kind']
    if k in('house','detached','terrace'): h=r.uniform(5.6,8.4)
    elif k=='apartments': h=r.uniform(20,44)
    elif k=='roof': h=r.uniform(3.2,4.4)
    elif a<70: h=r.uniform(3.4,6.5)
    elif a<180: h=r.uniform(7,13)
    elif a<500: h=r.uniform(9.5,20)
    else: h=r.uniform(12,24)
    return float(h),a,r
def low_rise(b,q,wet=False,top=None):
    """height in metres for a building without one that stands in a park, on the water or in a quarter known to be low"""
    a=cv2.contourArea(q.astype(np.float32)); r=np.random.default_rng(int(''.join(c for c in b['osm'] if c.isdigit()) or 0)%2**32); h=3.5 if a<80 else r.uniform(4,5) if a<400 else r.uniform(5.5,8) if a<1500 else r.uniform(8,11); h=r.choice([3.6,6.6],p=[.45,.55])+r.uniform(-.3,.5) if top and a<400 else h; return float(round(min(h,6. if wet else top or 99),1))
FACADES=['facade_apt','facade_office','facade_glass','facade_shop','facade_brick','facade_house','facade_paint','roof']
def block(occ,rows,rel,b,q,paint=False):
    """ordinary building: one drawing record for the viewer, one plain prism for the light bake.
    record = [facade, height dm, base dm, random 0-255, green roof, corners, x0,y0,dx,dy,...] in decimetres"""
    h,a,r=height_of(b,q); q=np.round(q*10)/10; q=q[np.linalg.norm(q-np.roll(q,1,0),axis=1)>.15]; n=len(q)
    if a<6 or n<3: return
    if area(q)<0: q=q[::-1]
    z=float(rel.at(q[:,0],q[:,1]).min())-.6; k=b['kind']; rn=float(r.random())
    f=7 if k=='roof' else 6 if paint and h<13 else 0 if k=='apartments' else 5 if k in('house','detached','terrace','residential') and h<11 else 2 if h>38 and rn<.55 else 1 if h>17 else (4 if rn<.42 else 3); g=int(r.random()<.38 and h<34); f,rn=(FACADES.index('facade_'+b['facade'][0]),b['facade'][1]) if b.get('facade') else (f,rn); d=np.round(q*10).astype(int); e=np.diff(d,axis=0); rows+=[f,int(round(h*10)),int(round(z*10)),int(rn*255),g,n,*d[0],*e.ravel()]
    V=np.r_[np.c_[q,np.full(n,z+(h-.3 if f==7 else 0))],np.c_[q,np.full(n,z+h+.6)]]; m=occ.g('city'); m.add(V,[[i,(i+1)%n,n+(i+1)%n,n+i] for i in range(n)],None,I['concrete'],.5); t,_=tri(q); m.add(np.c_[q,np.full(n,z+h+.6)],[[int(i) for i in x] for x in t],None,I['concrete'],.5)
def prism(occ,q,z0,z1):
    """plain body that only casts shade in the light bake"""
    n=len(q); m=occ.g('city'); m.add(np.r_[np.c_[q,np.full(n,z0)],np.c_[q,np.full(n,z1)]],[[i,(i+1)%n,n+(i+1)%n,n+i] for i in range(n)],None,I['concrete'],.5); t,_=tri(q); m.add(np.c_[q,np.full(n,z1)],[[int(i) for i in x] for x in t],None,I['concrete'],.5)
def trees_lib(S,bamboo=False):
    """five species, each as a light version and a close-up version ('tree0' / 'tree0h')"""
    for v,(Hh,mat,tr,sp) in enumerate(((9.5,'leaf',.30,.34),(12.5,'leaf',.30,.30),(6.8,'leaf',.26,.40),(12,'leaf2',.52,.24))):
        for hi in(0,1):
            r=np.random.default_rng(40+v); m=M(); lathe(m,[(.026*Hh,0),(.018*Hh,.10*Hh),(.014*Hh,Hh*.45),(.006*Hh,Hh*.86)],7 if hi else 4,I['bark'],cap=False); L=[]; n=(15 if v<3 else 11)
            for i in range(n):
                h=tr+(0.97-tr)*((i+.5)/n)**.85; prof=np.sin(np.pi*min(1,.18+.86*(h-tr)/(1-tr)))**.6 if v<3 else (1.1-h)*1.3+.25; a=i*2.4+r.random()*.8; q=sp*Hh*prof*(.30+.70*r.random()**.5)*(0 if i==n-1 else 1); L.append((np.cos(a)*q,np.sin(a)*q,h*Hh,Hh*(.150 if v<3 else .145)*r.uniform(.85,1.2),.78 if v<3 else .34))
                if hi or i%3==0: e=np.array([np.cos(a)*q,np.sin(a)*q,h*Hh]); b=np.array([0,0,max(.2,h-.16-.1*r.random())*Hh]); w=.0055*Hh; m.add([b+[w,0,0],b+[-w*.5,w*.87,0],b+[-w*.5,-w*.87,0],e],[[0,1,3],[1,2,3],[2,0,3]],None,I['bark'],.5)
            for x,y,z,s,fl in L:
                k=22 if hi else 5; q=r.normal(size=(k,3)); q/=np.linalg.norm(q,axis=1)[:,None]
                for d in q*[1,1,fl]: c=np.array([x,y,z])+d*s*(.72 if hi else .45); nn=d+r.normal(size=3)*.5+[0,0,.5*(fl<.5)]; nn/=np.linalg.norm(nn); u=np.cross(nn,r.normal(size=3)); u/=np.linalg.norm(u); w=np.cross(nn,u); e=s*(r.uniform(.50,.66) if hi else r.uniform(.95,1.2)); m.add([c-u*e-w*e,c+u*e-w*e,c+u*e+w*e,c-u*e+w*e],[[0,1,2,3]],[[(0,0),(1,0),(1,1),(0,1)]],I[mat],r.random())
            S.lib[f'tree{v}'+('h' if hi else '')]=('m',m)
    S.lib.update({'tree5'+k:S.lib['tree0'+k] for k in('','h')})   # the same crown, drawn as an evergreen
    for hi in((0,1) if bamboo else ()): # a clump of tall culms, leaves on the upper part and the tops bent over
        r=np.random.default_rng(77); m=M(); n=9 if hi else 6
        for i in range(n):
            a=i*2.4; b=np.array([np.cos(a),np.sin(a),0])*(.25+1.15*r.random()**.5); Hh=r.uniform(8.6,11.4); l=np.array([np.cos(a+.5),np.sin(a+.5),0]); L=[(0,0),(.35,.04),(.62,.18),(.84,.62),(.97,1.35)]; C=[b+l*q*1.1+[0,0,Hh*h] for h,q in L]; rad=[.055,.05,.042,.03,.012]
            for c0,c1,r0,r1 in zip(C[:-1],C[1:],rad[:-1],rad[1:]):
                k=5 if hi else 3; ph=np.arange(k)/k*2*np.pi; ring_=np.c_[np.cos(ph),np.sin(ph),0*ph]; m.add(np.r_[c0+ring_*r0,c1+ring_*r1],[[j,(j+1)%k,k+(j+1)%k,k+j] for j in range(k)],None,I['culm'],r.random())
            for j in range(64 if hi else 22):
                h=r.uniform(.30,1.); c=np.array([np.interp(h,[q[0] for q in L],[p[x] for p in C]) for x in range(3)])+r.normal(size=3)*[.42,.42,.3]; nn=r.normal(size=3)+[0,0,.3]; nn/=np.linalg.norm(nn); u=np.cross(nn,r.normal(size=3)); u/=np.linalg.norm(u); w=np.cross(nn,u); e=r.uniform(.34,.5) if hi else r.uniform(.55,.8); u=u-[0,0,.5]; u/=np.linalg.norm(u); q_=w*e*.34; m.add([c-u*e-q_,c+u*e-q_,c+u*e+q_,c-u*e+q_],[[0,1,2,3]],[[(0,0),(1,0),(1,1),(0,1)]],I['leaf'],r.random())
        S.lib['tree4'+('h' if hi else '')]=('m',m)
def leaf_light(L):
    """crown shading: normals point out of the crown, the inside and underside are darker"""
    p=L['p']; lf=np.isin(L['m'],[I[k] for k in('leaf','leaf2','willow','bloomr','bloomp','bloomv','bloomy','bloomw','blossom','frond','redwoodtwig','azaleasprig','boxsprig','pinetuft','blackpine','fern','sprig','palmblade','redblade','pineneedle','bambooleaf','bamboosun','bambooshade','zelkleaf','seapine','pineshade','coastleaf','youngpine')]); c=np.array([0,0,(p[lf][:,2].min()*1.4+p[lf][:,2].max())/2.4]); ex=np.abs(p[lf]-c).max(0)+1e-6; q=(p-c)/ex; ln=np.linalg.norm(q,axis=1); n=(p-c)/ex**1.3; n/=np.maximum(np.linalg.norm(n,axis=1),1e-6)[:,None]; L['n']=np.where(lf[:,None],n,L['n']); up=np.clip(q[:,2]*.5+.5,0,1); L['vs']=np.clip((.16+.84*up)*(.35+.65*np.clip(ln,0,1)**1.5),0,1); L['vg']=np.clip((1-up)*.5*np.clip(ln,0,1),0,1)
    if (np.asarray(L['m'])==I['sprig']).any(): n=.55*L['n']+[0,0,.8]; L['n']=np.where(lf[:,None],n/np.linalg.norm(n,axis=1)[:,None],L['n']); L['vs']=.26+.20*up; L['vg']=.22*(1-up)   # a thin crown lets the light through
CROWN=((.62,.36,.40),(.62,.31,.38),(.66,.42,.34),(.56,.22,.44),(.62,.16,.40),(.62,.36,.40))  # centre height, half width, half height as a share of the tree height
HEIGHT=(9.5,12.5,6.8,12.,11.,9.5)
circle=lambda x,y,r,n=28:np.c_[x+r*np.cos(np.arange(n)/n*2*np.pi),y+r*np.sin(np.arange(n)/n*2*np.pi)]
def spaced(P,n,r):
    """the numbers of about n of the points P, as far from one another as that many allow, in random order"""
    from scipy.spatial import cKDTree
    o=r.permutation(len(P)); k=cKDTree(P); lo,hi,best=0.,60.,o[:n]
    for _ in range(12):
        d=(lo+hi)/2; free=np.ones(len(P),bool); out=[]
        for i,q in zip(o,k.query_ball_point(P[o],d)):
            if free[i]: out.append(i); free[q]=False
        if len(out)>=n: lo=d; best=np.array(out)
        else: hi=d
    return best[:n]
def plant(S,rel,gr,R,rings,cap=6500,pine=.35,keep=lambda x,y:True,singles=(),cover=None,quiet=(),bamboo=(),rim=None,near=(),evergreen=0.,even=False):
    """trees on green ground and along wide streets. `quiet` are heritage precincts: there a crown must not reach over a roof. `rim`: how many trees stand past the square, or circles there that stay bare. `near`: circles [x, y, r] whose trees are the last to be left out when there are too many. `evergreen`: share of the broadleaved trees that keep their leaves in winter. `even`: trees are left out where they stand closest together, so that a wood of few trees has no gaps. Returns x, y, z, scale, kind, surveyed"""
    trees_lib(S,bool(len(bamboo)) or any(t[2]=='bamboo' for t in singles)); r=np.random.default_rng(3); occ_=np.zeros((gr.hi,gr.hi),np.uint8); f=gr.f; fill=lambda m,Q:[cv2.fillPoly(m,[np.round(np.c_[np.asarray(q)[:,0]+R,R-np.asarray(q)[:,1]]*f*16).astype(np.int32)],1,cv2.LINE_8,4) for q in Q]
    fill(occ_,rings); q_=np.zeros_like(occ_); fill(q_,quiet); bm=np.zeros_like(occ_); fill(bm,bamboo)
    clear=distance_transform_edt((occ_==0)&(gr.M['road']==0)&(gr.M['water']==0)&(gr.M['paved']==0)&(gr.M['lane']==0))/f; house=distance_transform_edt(occ_==0)/f; n=int((2*R)**2/16); x,y=r.uniform(-R+1,R-1,(2,n)); i=((R-y)*f).astype(int).clip(0,gr.hi-1); j=((x+R)*f).astype(int).clip(0,gr.hi-1); fo=gr.M['forest'][i,j]>0; g=(gr.M['green'][i,j]>0)&~fo&(gr.M['meadow'][i,j]==0); known=len(singles)>30
    p=np.where(fo,16/46.,np.where(g,16/(420. if known else 170.),0)); ok=(r.random(n)<p)&(clear[i,j]>1.9)&(house[i,j]>np.where(q_[i,j]>0,6.5,3.2))&(bm[i,j]==0); x,y,fo=x[ok],y[ok],fo[ok]
    k=np.array([keep(a,b) for a,b in zip(x,y)],bool) if len(x) else np.zeros(0,bool); x,y,fo=x[k],y[k],fo[k]; s=np.where(fo,1.12,1.); X=[(a,b,c,-1) for a,b,c in zip(x,y,s)]
    if len(X)>cap*.8:
        o_=spaced(np.array(X)[:,:2],int(cap*.8),r) if even else r.permutation(len(X)); by=lambda i:any(np.hypot(X[i][0]-a,X[i][1]-b)<q for a,b,q in near); o_=sorted(o_,key=lambda i:not by(i)) if len(near) else o_; X=[(*X[i][:2],X[i][2]*(1. if len(near) and by(i) else 1.25),X[i][3]) for i in o_[:int(cap*.8)]]
    for t in singles:
        a,b=t[:2]; k_=t[3] if len(t)>3 else 1.   # a drawn tree with its own size stands where it is put
        if abs(a)<R-1 and abs(b)<R-1 and (len(t)>3 or keep(a,b)): X.append((a,b,k_,3.5 if t[2]=='needleleaved' else 4.5 if t[2]=='bamboo' else 2.5 if k_<.7 else -1.5))
    if len(bamboo):
        n=int((2*R)**2/7); a,b=r.uniform(-R+1,R-1,(2,n)); i=((R-b)*f).astype(int).clip(0,gr.hi-1); j=((a+R)*f).astype(int).clip(0,gr.hi-1); w=np.nonzero((bm[i,j]>0)&(clear[i,j]>1.2)&(house[i,j]>2))[0][:cap]; X+=[(a[i],b[i],1.,4) for i in w]
    if cover is not None: # the wood runs on past the detailed square
        n=int(((2*R+520)**2-(2*R)**2)/60); a,b=r.uniform(-R-260,R+260,(2,n)); m=(np.maximum(np.abs(a),np.abs(b))>R+2)&(cover.at('tree',a,b)>.6); bald=rim if isinstance(rim,list) else []; m&=np.all([np.hypot(a-x_,b-y_)>r_ for x_,y_,r_ in bald],0) if bald else True; w=np.nonzero(m)[0]; c_=int(cap*.35) if rim is None or bald else rim; w=w[spaced(np.c_[a,b][w],c_,r)] if even and len(w)>c_ else w[:c_]; X+=[(a[i],b[i],1.3,-1) for i in w]
    wet=distance_transform_edt(gr.M['water']==0)/f
    for kd,q in gr.lines: # rows along wide streets, never on a bridge
        if W_[kd]<8: continue
        L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(q,axis=0),axis=1))]
        for a in np.arange(5,L[-1],9.5):
            c=np.array([np.interp(a,L,q[:,0]),np.interp(a,L,q[:,1])]); e=np.array([np.interp(a+1,L,q[:,0]),np.interp(a+1,L,q[:,1])])-c; e=e/(np.linalg.norm(e)+1e-9)
            for sd in(-1,1):
                t=c+np.array([-e[1],e[0]])*sd*(W_[kd]/2+1.6); i,j=int((R-t[1])*f),int((t[0]+R)*f)
                if 0<=i<gr.hi and 0<=j<gr.hi and house[i,j]>2 and not gr.M['road'][i,j] and wet[i,j]>7 and keep(*t): X.append((*t,.9,-2))
    if not X: return np.zeros((0,6))
    X=np.array(X,float); X=X[r.permutation(len(X))]; own_=X[:,3]%1!=0; X[:,3]=np.where(own_,np.trunc(X[:,3]),X[:,3]); kinds=np.where(X[:,3]>=3,X[:,3],np.where((X[:,3]==-1)&(r.random(len(X))<pine),3,r.integers(0,3,len(X)))).astype(int); kinds=np.where((kinds<3)&(r.random(len(X))<evergreen),5,kinds) if evergreen else kinds; z=edge_z(rel,R,X[:,0],X[:,1])-.15; put={(t[0],t[1]):t[4] for t in singles if len(t)>4}; z=np.array([put.get((a,b),c) for a,b,c in zip(X[:,0],X[:,1],z)]); sc=X[:,2]*r.uniform(.7,1.2,len(X))
    for v in range(len(HEIGHT)):
        w=np.nonzero(kinds==v)[0]
        if len(w): S.put(f'tree{v}',[T((X[i,0],X[i,1],z[i]),rz=r.random()*6.28,s=sc[i]) for i in w])
    return np.c_[X[:,:2],z,sc,kinds,own_]
def thin(o,X,gone):
    """take out planted trees that stand in a line of sight. Surveyed trees stay"""
    for v in range(len(HEIGHT)):
        w=np.nonzero(X[:,4]==v)[0]
        if len(w): o.inst[f'tree{v}']=o.inst[f'tree{v}'][~gone[w]]
def reeds(S,rel,gr,R,zones,cap=9000,seed=9,size=1.35,fresh=False):
    """clumps of silver grass or reed on green ground inside the given outlines; fresh: green stalks of early summer"""
    r=np.random.default_rng(seed); m=M()
    for i in range(15):
        a=r.random()*6.28; b=np.array([np.cos(a),np.sin(a),0])*r.random()**.5*.75; h=r.uniform(1.25,1.95); l=np.array([np.cos(a+.6),np.sin(a+.6),0])*r.uniform(.12,.5); w=np.array([-np.sin(a),np.cos(a),0])*.075; c=b+l*.45+[0,0,h*.72]; e=b+l+[0,0,h]
        m.add([b-w,b+w,c+w*.8,c-w*.8],[[0,1,2,3]],[[(0,0),(.2,0),(.2,1),(0,1)]],I['reed'],r.uniform(.1,.5)); m.add([c-w*1.5,c+w*1.5,e],[[0,1,2]],[[(0,0),(.2,0),(.1,.6)]],I['reed'],r.uniform(.75,1.))
    if fresh: m.mat=[np.full_like(np.asarray(q),I['culm']) for q in m.mat]
    S.lib['reed']=('m',m); z_=np.zeros((gr.hi,gr.hi),np.uint8); [cv2.fillPoly(z_,[np.round(np.c_[np.asarray(q,float)[:,0]+R,R-np.asarray(q,float)[:,1]]*gr.f*16).astype(np.int32)],1,cv2.LINE_8,4) for q in zones]
    ok=(z_>0)&(gr.M['road']==0)&(gr.M['paved']==0)&(gr.M['water']==0); i,j=np.nonzero(ok)
    if not len(i): return 0
    k=r.choice(len(i),min(cap,int(len(i)/gr.f**2/2.2)),replace=False); x=(j[k]+r.random(len(k)))/gr.f-R; y=R-(i[k]+r.random(len(k)))/gr.f; z=rel.at(x,y); S.put('reed',[T((a,b,c-.1),rz=q*6.28,s=(size,size,s*(size/1.35)**.4)) for a,b,c,q,s in zip(x,y,z,r.random(len(k)),r.uniform(.8,1.25,len(k)))]); return len(k)
def tufts(S,rel,gr,R,ways,seed=15):
    """tufts of rough grass beside paths, thick at the edge and thinner farther off. ways: line, dict(n for each metre, reach to either side, size, share of dry ones)"""
    r=np.random.default_rng(seed)
    for v in range(4):
        m=M(); n_=(10,12,9,12)[v]
        for i in range(n_):
            a=(i+r.random())/n_*6.28; o=np.array([np.cos(a),np.sin(a),0]); b=o*r.uniform(.02,.17); h=r.uniform(.55,1.); l=o*r.uniform(.10,.46)+[r.normal()*.05,r.normal()*.05,0]; w=np.array([-o[1],o[0],0])*r.uniform(.020,.038); c=b+l*.38+[0,0,h*.66]; e=b+l+[0,0,h*(1-.25*np.linalg.norm(l))]
            m.add([b-w,b+w,c+w*.75,c-w*.75],[[0,1,2,3]],None,I['reed' if v==3 else 'culm'],r.uniform(.1,.9)); m.add([c-w*.75,c+w*.75,e],[[0,1,2]],None,I['reed' if v==3 or v==2 and i%2 else 'culm'],r.uniform(.4,1.))
        S.lib[f'tuft{v}']=('m',m)
    P_=[]
    for q,t in ways:
        d=np.linalg.norm(np.diff(q,axis=0),axis=1); L=np.r_[0,np.cumsum(d)]; k=int(L[-1]*t.get('n',3)); s=r.uniform(0,L[-1],k); j=np.clip(np.searchsorted(L,s)-1,0,len(d)-1); u=(q[j+1]-q[j])/np.maximum(d[j],1e-6)[:,None]; o=(t.get('off',1.25)+t.get('reach',9.)*r.random(k)**1.8)*r.choice([-1,1],k); P_.append(np.c_[q[j]+u*(s-L[j])[:,None]+np.c_[-u[:,1],u[:,0]]*o[:,None],t.get('size',.45)*r.uniform(.7,1.45,k),r.random(k)<t.get('dry',.1)])
    P_=np.concatenate(P_); P_=P_[np.abs(P_[:,:2]).max(1)<R-2]; c=np.clip(((P_[:,0]+R)*gr.f).astype(int),0,gr.hi-1); i=np.clip(((R-P_[:,1])*gr.f).astype(int),0,gr.hi-1); far=np.ones(len(P_),bool)
    for q,t in ways: far&=np.array([_away(q,p)>t.get('off',1.25)*.9 for p in P_[:,:2]])
    P_=P_[far&(gr.M['green'][i,c]>0)&(gr.M['road'][i,c]==0)&(gr.M['paved'][i,c]==0)&(gr.M['water'][i,c]==0)]; z=rel.at(P_[:,0],P_[:,1]); kd=np.where(P_[:,3]>0,3,r.choice(3,len(P_),p=[.42,.36,.22])); a=r.random(len(P_))*6.28
    for v in range(4): S.put(f'tuft{v}',[T((P_[i,0],P_[i,1],z[i]-.04),rz=a[i],s=P_[i,2]) for i in np.nonzero(kd==v)[0]])
    return len(P_)
def _away(q,p): a,b=q[:-1],np.diff(q,axis=0); t=np.clip(((p-a)*b).sum(1)/np.maximum((b*b).sum(1),1e-9),0,1); return np.linalg.norm(a+b*t[:,None]-p,axis=1).min()
def stones(S,rel,zones,seed=12):
    """rounded boulders lying in an outline: [outline or x, y, r; number; smallest; largest; material; how deep they sit]"""
    r=np.random.default_rng(seed); lib={}
    for z,n,a,b,mt,*dp in zones:
        q=circle(*z) if len(z)==3 and np.ndim(z)==1 else np.asarray(z,float); p=r.uniform(q.min(0),q.max(0),(int(n*2.2*np.prod(np.ptp(q,0))/max(abs(area(q)),1))+9,2)); p=p[np.array([cv2.pointPolygonTest(q.astype(np.float32).reshape(-1,1,2),(float(x),float(y)),False)>0 for x,y in p])][:n]; s=a*(b/a)**(r.random(len(p))**2.2); k=r.integers(0,4,len(p)); h=rel.at(p[:,0],p[:,1])
        for v in range(4):
            nm=f'stone{v}{mt}'
            if nm not in S.lib:
                m=M(); u=np.arange(10)/9*2*np.pi; t=np.linspace(-1.25,np.pi/2,6)[:,None]; w=1+.20*gaussian_filter(r.normal(size=(6,9)),(.7,.8),mode=('nearest','wrap'))*2; w=np.c_[w,w[:,:1]]; w[-1]=w[-1,0]; grid(m,np.stack([np.cos(u)*np.cos(t)*w,np.sin(u)*np.cos(t)*w*.82,np.sin(t)*w*.62+0*u],2),I[mt],smooth=True); m=m if v%2 else m; S.lib[nm]=('m',m)
            w=np.nonzero(k==v)[0]
            if len(w): S.put(nm,[T((p[i,0],p[i,1],h[i]+s[i]*(.30-(dp[0] if dp else 0))),rz=r.random()*6.28,rx=r.normal()*.2,ry=r.normal()*.2,s=(s[i],s[i]*r.uniform(.8,1.1),s[i]*r.uniform(.75,1.15))) for i in w])
def scrub(rel,gr,zones,seed=17):
    """bushes and low trees on open land, as trees that stand by themselves: [outline or x, y, r; number; size; leaf; steepest slope]"""
    r=np.random.default_rng(seed); out=[]
    for z,n,size,leaf,*st in zones:
        q=circle(*z) if len(z)==3 and np.ndim(z)==1 else np.asarray(z,float); lo,hi=q.min(0),q.max(0); p=r.uniform(lo,hi,(int(n*3*np.prod(hi-lo)/max(abs(area(q)),1))+9,2)); a=map_coordinates(gaussian_filter(r.random((64,64)),1.6),((p-lo)/(hi-lo)*63).T,order=1); p=p[(a>np.quantile(a,.33))&np.array([cv2.pointPolygonTest(q.astype(np.float32).reshape(-1,1,2),(float(x),float(y)),False)>0 for x,y in p])]
        sl=np.hypot(rel.at(p[:,0]+1.5,p[:,1])-rel.at(p[:,0]-1.5,p[:,1]),rel.at(p[:,0],p[:,1]+1.5)-rel.at(p[:,0],p[:,1]-1.5))/3; i=((gr.R-p[:,1])*gr.f).astype(int).clip(0,gr.hi-1); j=((p[:,0]+gr.R)*gr.f).astype(int).clip(0,gr.hi-1); ok=(sl<(st[0] if st else 1.2))&(gr.M['lane'][i,j]==0)&(gr.M['paved'][i,j]==0)&(gr.M['water'][i,j]==0)&(gr.M['road'][i,j]==0); out+=[[float(x),float(y),leaf,float(size*k)] for (x,y),k in zip(p[ok][:n],r.uniform(.6,1.35,n))]
    return out
def willows(S,rel,at,near=115.,seed=11):
    """weeping willows along a bank: [x, y, scale]. Those far from the middle of the place are lighter"""
    r=np.random.default_rng(seed)
    for v in range(3):
        for hi in(0,1):
            m=M(); q=np.random.default_rng(60+v); lean=q.normal(size=2)*.35; top=np.array([*lean,3.0]); lathe(m,[(.42,-.4),(.30,.5),(.25,1.8),(.24,3.0)],8 if hi else 5,I['bark'],cap=False); m.v[:]=[np.asarray(p,float)+np.maximum(0,np.asarray(p,float)[...,2:])/3*[*lean,0] for p in m.v]; E_=[]
            for i in range(9):   # limbs, each with a crown of its own from which the strands fall
                a=i*2.4+q.random()*.5; R=q.uniform(.6,3.0); e=top+[np.cos(a)*R,np.sin(a)*R,q.uniform(3.6,6.6)-R*.55]; k=(top+e)/2+[0,0,.7]; E_.append((e,q.uniform(1.1,1.7)))
                for p0,p1,w in((top-[0,0,.3],k,.10),(k,e,.055)): d=np.cross(p1-p0,[.3,.2,1.]); d/=np.linalg.norm(d); f=np.cross(p1-p0,d); f/=np.linalg.norm(f); c=[d,-d*.5+f*.87,-d*.5-f*.87]; m.add([p0+u*w for u in c]+[p1+u*w*.6 for u in c],[[j,(j+1)%3,3+(j+1)%3,3+j] for j in range(3)],None,I['bark'],.5)
            tone=lambda:q.uniform(.1,1.)
            for i in range(330 if hi else 84):
                e,k=E_[i%9]; a=q.random()*6.2832; o=np.array([np.cos(a),np.sin(a),0]); g=q.random()**.5; c=e+o*k*g+[0,0,k*.75*np.sqrt(1-g*g)]; out=np.hypot(*(c-top)[:2])/3.6; L=max(1.2,(c[2]-q.uniform(.9,4.2))*(.35+.6*min(1,out))); b=a+q.normal()*1.2; w=q.uniform(.07,.12) if hi else q.uniform(.22,.36); u=np.array([-np.sin(b),np.cos(b),0])*w; n=2 if L<3.4 or not hi else 3; x=q.uniform(0,.6); t=tone(); s_=np.linspace(0,1,n+1); P_=[c+o*.55*np.sin(min(1,h*2.4)*1.57)-[0,0,L*h**1.3] for h in s_]
                for j in range(n): m.add([P_[j]-u,P_[j]+u,P_[j+1]+u*.8,P_[j+1]-u*.8],[[0,1,2,3]],[[(x,0),(x+.36,0),(x+.36,1),(x,1)]],I['willow'],t)
            for i in range(80 if hi else 40):
                e,k=E_[i%9]; d=q.normal(size=3); d[2]=abs(d[2])*.9; d/=np.linalg.norm(d); c=e+d*k*q.uniform(.6,1.05); nn=d+q.normal(size=3)*.5; nn/=np.linalg.norm(nn); u=np.cross(nn,q.normal(size=3)); u/=np.linalg.norm(u); w=np.cross(nn,u); z=q.uniform(.42,.62) if hi else q.uniform(.7,.95); m.add([c-u*z-w*z,c+u*z-w*z,c+u*z+w*z,c-u*z+w*z],[[0,1,2,3]],[[(0,0),(1,0),(1,1),(0,1)]],I['willow'],tone())
            S.lib[f'willow{"n" if hi else "f"}{v}']=('m',m)
    for x,y,k in at: S.put(f'willow{"n" if np.hypot(x,y)<near else "f"}{r.integers(3)}',[T((x,y,float(rel.at(x,y))-.05),rz=r.random()*6.28,s=k*r.uniform(.9,1.15))])
def lotus(S,cuts,spots,near=125.,seed=12):
    """leaves over the cut ponds that hold the spots [x, y, kind]: tall lotus, or lily pads that float. A fourth number keeps them within that distance of the spot"""
    r=np.random.default_rng(seed)
    def flower(m,c,s,shut):   # two rings of pointed petals that cup the seed head; a bud holds them closed
        tilt=r.normal(size=2)*.16
        for ring,(k,out,up) in enumerate(((6,.98,.62),(5,.66,.86)) if not shut else ((5,.30,1.05),)):
            for i in range(k):
                a=(i+.5*ring)*2*np.pi/k+r.normal()*.07; d=np.array([np.cos(a),np.sin(a),0]); t=np.array([-d[1],d[0],0]); L=[(.10,.0,.10),(.62*out+.1,.26*up,.30),(.92*out+.04,.66*up,.27),(.86*out,1.06*up,.0)]; P=[c+(d*x+t*g*w+[0,0,z+(d[:2]@tilt)*x])*s for x,z,w in L for g in((-1,1) if w else (0,))]
                m.add(P,[[0,1,3,2],[2,3,5,4],[4,5,6]],[[(0,0),(1,0),(1,.4),(0,.4)],[(0,.4),(1,.4),(1,.75),(0,.75)],[(0,.75),(1,.75),(.5,1)]],I['petal'],r.uniform(.2,1),True)
        if not shut: b=np.arange(8)/8*2*np.pi; m.add(np.r_[[c+[0,0,.36*s]],np.c_[c[0]+np.cos(b)*.17*s,c[1]+np.sin(b)*.17*s,np.full(8,c[2]+.34*s)],np.c_[c[0]+np.cos(b)*.07*s,c[1]+np.sin(b)*.07*s,np.full(8,c[2])]],[[0,1+i,1+(i+1)%8] for i in range(8)]+[[9+i,9+(i+1)%8,1+(i+1)%8,1+i] for i in range(8)],None,I['lotuspad'],.9)
        stalk(m,c)
    def stalk(m,c): b=r.random()*3.14; w=np.array([np.cos(b),np.sin(b),0])*.012; m.add([c-w,c+w,[c[0]+w[0],c[1]+w[1],-.2],[c[0]-w[0],c[1]-w[1],-.2]],[[0,1,2,3]],[[(.5,.5)]*4],I['lotuspad'],.3)
    def clump(n,rad,size,z,flowers,flat=False,k=14,tilt=.02,tone=(0,1)):
        m=M()
        for i in range(n):
            a=i*2.4+r.random()*.6; q=rad*((i+.5)/n)**.5; s=r.uniform(*size); c=np.array([np.cos(a)*q,np.sin(a)*q,r.uniform(*z)]); t=r.normal(size=2)*(tilt if flat else .20); b=np.arange(k)/k*2*np.pi+r.random(); wave=0 if flat else (np.sin(b*2+r.random()*6)*.07+np.sin(b*3+r.random()*6)*.05)*s; e=np.c_[np.cos(b),np.sin(b)]; d=e*s*(1+.03*np.sin(b*5+r.random()*6))[:,None]; V=np.r_[[c-[0,0,0 if flat else s*.20]],np.c_[c[0]+d[:,0],c[1]+d[:,1],c[2]+d@t+wave]]
            m.add(V,[[0,1+j,1+(j+1)%k] for j in range(k)],[[(.5,.5),tuple(e[j]*.5+.5),tuple(e[(j+1)%k]*.5+.5)] for j in range(k)],I['lotuspad'],r.uniform(*tone),True); flat or i%3 or stalk(m,V[0])
        for i in range(flowers): a=r.random()*6.28; q=rad*r.random()**.5; flower(m,np.array([np.cos(a)*q,np.sin(a)*q,.03 if flat else z[1]+r.uniform(.02,.26)]),r.uniform(.10,.13) if flat else r.uniform(.15,.20),not flat and i%3==2)
        return m
    for v in range(3): S.lib[f'lotus{v}']=('m',clump(12,1.05,(.22,.40),(.35,1.15),(2,1,3)[v])); S.lib[f'lotusw{v}']=('m',clump(10,2.0,(.62,.95),(.5,1.2),int(v<1),k=12)); S.lib[f'lily{v}']=('m',clump(9,1.3,(.14,.30),(.05,.08),1,True)); S.lib[f'nymph{v}']=('m',clump(16,.95,(.075,.155),(.05,.075),int(v<1),True,8)); S.lib[f'pads{v}']=('m',clump(24,1.25,(.13,.25),(.05,.24),int(v<1),True,10,.30,(0,.22)))   # packed floats are drawn a hand above the water: positions are stored to about 2 cm
    n_=0; off=[s for s in spots if s[2]=='off']
    for x,y,kind,*reach in (s for s in spots if s[2]!='off'):
        w=[c for c in cuts if not c[4] and cv2.pointPolygonTest(c[0].astype(np.float32).reshape(-1,1,2),(float(x),float(y)),False)>0]
        if not w: print('no pond for the lotus at',x,y); continue
        q,h,dp,lv,_=w[0]; Q_=q.astype(np.float32).reshape(-1,1,2); lo,hi=q.min(0),q.max(0); z=lv-dp; far=kind=='lotus' and np.hypot(x,y)>near; nm={'lily':'lily','pads':'pads','nymph':'nymph'}.get(kind,'lotusw' if far else 'lotus'); st=2.5 if far else 2.3 if kind=='lily' else 1.7 if kind in('pads','nymph') else 1.42; X,Y=np.meshgrid(np.arange(lo[0],hi[0],st),np.arange(lo[1],hi[1],st)); X=X.ravel()+r.uniform(-.4,.4,X.size)*st; Y=Y.ravel()+r.uniform(-.4,.4,Y.size)*st; patch=np.sin(X*.13+x)+np.sin(Y*.17+y)+r.normal(size=len(X))*.4
        for a,b,p in zip(X,Y,patch):
            if reach and np.hypot(a-x,b-y)>reach[0]*(.82+.10*p): continue
            if cv2.pointPolygonTest(Q_,(float(a),float(b)),True)<(1.2 if far else .5) or p<dict(lily=.1,nymph=-.2,pads=-1.3).get(kind,-1.7) or any(cv2.pointPolygonTest(i.astype(np.float32).reshape(-1,1,2),(float(a),float(b)),True)>-.8 for i in h) or any(np.hypot(a-s[0],b-s[1])<s[3] for s in off): continue
            S.put(f'{nm}{r.integers(3)}',[T((a,b,z),rz=r.random()*6.28,s=r.uniform(.85,1.15))]); n_+=1
    return n_
def infill(gr,cover,R,rings,avoid=(),cap=None,seed=21,large=(),town=0):
    """ordinary low buildings for built-up blocks where the map has streets but few outlines. They stand for the missing ones and carry no name. large: outlines of big or tall buildings, whose open grounds stay open. town: radius round the middle that is filled before the rest"""
    if cover is None: return []
    cap=cap or int(1500*max(1,(R/450)**2)); r=np.random.default_rng(seed); f=gr.f; hi=gr.hi; P=lambda q:np.round(np.c_[np.asarray(q,float)[:,0]+R,R-np.asarray(q,float)[:,1]]*f*16).astype(np.int32); occ=np.zeros((hi,hi),np.uint8); no=np.zeros((hi,hi),np.uint8)
    for q in rings: cv2.fillPoly(occ,[P(q)],1,cv2.LINE_8,4)
    for q in avoid: cv2.fillPoly(no,[P(q)],1,cv2.LINE_8,4)
    ax=(np.arange(hi//4)+.5)/(hi//4)*2*R-R; X,Y=np.meshgrid(ax,ax[::-1]); built=cv2.resize(cover.at('built',X,Y).astype(np.float32),(hi,hi))>.6; street=gr.M['road']>0
    land_=built&~street&(gr.M['water']==0)&(gr.M['paved']==0)&(gr.M['green']==0)&(gr.M['soil']==0)&(no==0); s=34*f/4; small=lambda a:cv2.resize(a.astype(np.float32),(hi//4,hi//4),interpolation=cv2.INTER_AREA); cov=gaussian_filter(small(occ),s)/np.maximum(gaussian_filter(small(built&~street),s),.05); wideb=np.zeros((hi,hi),np.uint8); [cv2.fillPoly(wideb,[P(q)],1,cv2.LINE_8,4) for q in large]; near=small(distance_transform_edt(wideb==0)/f)<38 if len(large) else np.zeros(cov.shape,bool); empty=cv2.resize((cov<np.where(near,.13,.27)).astype(np.float32),(hi,hi))>.5
    way=distance_transform_edt(~street)/f; gy,gx=np.gradient(gaussian_filter(way,3*f)); free=land_&(distance_transform_edt(occ==0)/f>1.6)&(way>1.4); w=np.nonzero(free&empty&(way>4)&(way<46)); out=[]
    if not len(w[0]): return out
    k=r.permutation(len(w[0]))[:60000]; i,j=w[0][k],w[1][k]; o=np.argsort(np.round(way[i,j]/9)+r.random(len(k))*.3+(99*(np.hypot(j/f-R,R-i/f)>town) if town else 0)); wide=np.zeros((hi,hi),np.uint8)
    for kd,q in gr.lines:
        if W_[kd]>=11: cv2.polylines(wide,[P(q)],False,1,max(1,int(26*2*f)),cv2.LINE_8,4)
    u=np.linspace(-.5,.5,7); U,V=map(np.ravel,np.meshgrid(u,u))
    for k_,(a,b) in enumerate([*zip(i[o],j[o])]*2):
        if not free[a,b]: continue
        late=k_>=len(o); big=wide[a,b]>0 and not late; lw,ld=(r.uniform(12,20),r.uniform(11,16)) if big else (r.uniform(8,12.5),r.uniform(8,11.5)) if not late else (r.uniform(6.5,9),r.uniform(6,8.5)); n=np.array([gx[a,b],-gy[a,b]]); n/=np.linalg.norm(n)+1e-9; t=np.array([n[1],-n[0]]); q=(U[:,None]*(lw+1.6)*t+V[:,None]*(ld+1.6)*n)*f; ii=np.round(a-q[:,1]).astype(int); jj=np.round(b+q[:,0]).astype(int)
        if ii.min()<0 or jj.min()<0 or ii.max()>=hi or jj.max()>=hi or not free[ii,jj].all(): continue
        c=np.array([b/f-R,R-a/f]); g=np.array([c+t*sx*lw/2+n*sy*ld/2 for sx,sy in((-1,-1),(1,-1),(1,1),(-1,1))]); g=g if area(g)>0 else g[::-1]; e=np.array([c+t*sx*(lw/2+.8)+n*sy*(ld/2+.8) for sx,sy in((-1,-1),(1,-1),(1,1),(-1,1))]); fr=free.view(np.uint8); cv2.fillPoly(fr,[P(e)],0,cv2.LINE_8,4)
        out.append(dict(b=dict(osm=f'fill/{len(out)*7919+1}',kind='yes' if big else 'house',height=float(np.round(r.uniform(10,21) if big else r.choice([4.2,7.2,7.4,10.2],p=[.25,.35,.2,.2])+r.uniform(-.4,.5),1))),q=g))
        if len(out)>=cap: break
    return out
def outcrops(S,rel,gr,R,rings,seed=4):
    """bare rock drawn on the map: slabs swelling a little above the soil, with joints. The outline is surveyed, the relief on it is not"""
    from landmarks import field
    r=np.random.default_rng(seed); nz=[gaussian_filter(r.normal(size=(128,128)),1.5,mode='wrap') for _ in range(2)]; nz=[v/v.std() for v in nz]; at=lambda v,X,Y,w:map_coordinates(v,[(X/w)%127,(Y/w)%127],order=1,mode='wrap'); f_=gr.f
    for q in rings:
        q=np.clip(np.asarray(q,float),-R+5,R-5); a=abs(area(q))
        if a<25: continue
        s=np.sqrt(a); cell=float(np.clip(s/16,1.4,4.5)); up=min(6.5,s*.13)
        def f(t,X,Y,D): u,v=at(nz[0],X,Y,9.),at(nz[1],X,Y,3.6); e=np.clip(D/(cell*1.5),0,1); return rel.at(X,Y)-.5+e*(.8+up*np.clip(D/(s*.22),0,1)**.55*(.62+.24*np.round(u*1.6)/1.6)+.30*np.abs(v))
        m=field(q,cell,f,'slabrock',-9999.)
        for p in m.v: k=p[:,2]==-9999.; p[k,2]=rel.at(p[k,0],p[k,1])-1.6
        S.g('rocks').merge(m,np.eye(4)); z=[np.round(np.c_[q[:,0]+R,R-q[:,1]]*f_*16).astype(np.int32)]; [cv2.fillPoly(gr.M[k],z,v,cv2.LINE_8,4) for k,v in(('green',0),('forest',0),('meadow',0),('soil',1))]
    gr.planes()
def reef(S,rel,gr,R,rings,seed=6,cell=1.05,mat='searock'):
    """shore rock broken along its joints: blocks of two sizes, each with its own height and tilt, sinking into the water at the rim. The outline comes from the coastline, the blocks are not surveyed"""
    from landmarks import field
    from scipy.spatial import cKDTree
    r=np.random.default_rng(seed)
    for q in rings:
        q=np.clip(np.asarray(q,float),-R+5,R-5); a=abs(area(q)); lo,hi=q.min(0)-3,q.max(0)+3
        if a<20: continue
        P_=[r.uniform(lo,hi,(max(3,int(np.prod(hi-lo)/s)),2)) for s in(46.,7.5)]; K=[cKDTree(p) for p in P_]; up=[r.normal(0,1,len(p)) for p in P_]; tilt=[r.normal(0,1,(len(p),2)) for p in P_]
        def f(t,X,Y,D):
            z=rel.at(X,Y,not rel.over); z=np.minimum(z,.8-rel.z0) if rel.over and gr.sea else z; e=np.clip(D/6.5,0,1)**.7; c=np.c_[X.ravel(),Y.ravel()]; h=0
            for k,p,u,g,w,sl,gap in zip(K,P_,up,tilt,(.95,.42),(.10,.16),(1.1,.38)): d,i=k.query(c,2); o=c-p[i[:,0]]; h=h+w*u[i[:,0]]+sl*(g[i[:,0]]*o).sum(1)-w*.8*np.clip(1-(d[:,1]-d[:,0])/gap,0,1)
            return z-.9*(1-e)+e*np.maximum(.3,1.25+np.reshape(h,X.shape))
        q=q+[1e-3,0]; m=field(q,cell,f,mat,-9999.); m.sm=[False]*len(m.sm); m.uv=[np.zeros((len(f_),2)) for f_ in m.f] if mat=='tuffbed' else m.uv
        for p in m.v: k=p[:,2]!=-9999.; p[k]+=r.uniform(-.42,.42,(int(k.sum()),3))*[cell,cell,.12]   # the grid must not show in the breaks
        for p in m.v: k=p[:,2]==-9999.; p[k,2]=rel.at(p[k,0],p[k,1])-1.8
        S.g('rocks').merge(m,np.eye(4)); z=[np.round(np.c_[q[:,0]+R,R-q[:,1]]*gr.f*16).astype(np.int32)]; land_=np.zeros_like(gr.M['green']); cv2.fillPoly(land_,z,1,cv2.LINE_8,4); land_&=1-gr.M['water']
        for k,v in(('green',0),('forest',0),('meadow',0),('paved',0),('soil',1)): gr.M[k][land_>0]=v
    gr.planes()
def far_house(i,w=11.,d=7.5,h=3.4,rise=1.9,o=.5):
    """plain low house with a pitched roof, one colour a kind"""
    m=M(); a,b=w/2,d/2; q=np.array([(-a,-b),(a,-b),(a,b),(-a,b)]); m.add(np.r_[np.c_[q,np.full(4,-3.)],np.c_[q,np.full(4,h)]],[[j,(j+1)%4,4+(j+1)%4,4+j] for j in range(4)],None,I['white'],.4); m.add([(-a,-b,h),(-a,b,h),(-a,0,h+rise),(a,-b,h),(a,b,h),(a,0,h+rise)],[[0,2,1],[3,4,5]],None,I['white'],.4)
    mt,r=(('sheetroof',.5/16),('claytile',.06),('sheetroof',4.5/16),('sheetroof',1.5/16),('claytile',.18))[i]; z=h-rise*o/b; V=[(-a-o,-b-o,z),(a+o,-b-o,z),(a+o,0,h+rise+.1),(-a-o,0,h+rise+.1),(a+o,b+o,z),(-a-o,b+o,z)]; m.add(V,[[0,1,2,3],[4,5,3,2]],None,I[mt],r); return m
def suburbs(S,rel,R,cover,n=4200,seed=5,out=4200,towers=True,low=False):
    """simplified buildings on built-up land outside the detailed square. Without towers for old towns with a height limit, or with a distance within which there are none; n: how many, or [how many, distance between them as a share of the usual]; low: houses of a farming or fishing village under coloured pitched roofs"""
    n,gap=n if np.ndim(n) else (n,1.)
    r=np.random.default_rng(seed); kinds=[((9,8,6.5),'facade_house',.30),((13,10,11),'facade_brick',.24),((16,12,14),'facade_shop',.24),((26,18,24),'facade_office',.10),((46,12.5,44),'facade_apt',.12)]
    for i,((w,d,h),mt,_) in enumerate(kinds):
        m=M(); q=np.array([(-w/2,-d/2),(w/2,-d/2),(w/2,d/2),(-w/2,d/2)]); s=np.r_[0,np.cumsum([w,d,w,d])]; m.add(np.r_[np.c_[q,np.full(4,-3.)],np.c_[q,np.full(4,h)]],[[j,(j+1)%4,4+(j+1)%4,4+j] for j in range(4)],[[(s[j],0),(s[j+1],0),(s[j+1],h),(s[j],h)] for j in range(4)],I[mt],.3+.1*i); m.add(np.c_[q,np.full(4,h)],[[0,1,2,3]],None,I['roof_green' if i in(1,2) else 'roof_grey'],.4); S.lib[f'far{i}']=('m',far_house(i) if low else m)
    u=r.random(n*7); d=R+14+(out-R)*u**1.75; a=r.uniform(-np.pi,np.pi,n*7); sq=d/np.maximum(np.abs(np.cos(a)),np.abs(np.sin(a))); x,y=sq*np.cos(a),sq*np.sin(a); x,y=x/np.sqrt(1+0*d),y; ok=(np.maximum(np.abs(x),np.abs(y))>R+12)&(cover.at('built',x,y)>.72)&~rel.laid(x,y); z=edge_z(rel,R,x,y); e=8.; sl=np.hypot(edge_z(rel,R,x+e,y)-z,edge_z(rel,R,x,y+e)-z)/e; w=np.nonzero(ok&(sl<.22))[0]; keep=[]; cell=set()
    for i in w:
        g=gap*max(17.,17*(np.hypot(x[i],y[i])/R)**.5); c=(int(x[i]//g),int(y[i]//g))
        if c in cell: continue
        cell.add(c); keep.append(i)
        if len(keep)>=n: break
    keep=np.array(keep,int)
    if not len(keep): return 0
    tall=map_coordinates(gaussian_filter(r.random((64,64)),2),[(x[keep]+out)/(2*out)*63,(y[keep]+out)/(2*out)*63],order=1); tq=np.quantile(tall,[.72]); k=r.choice(5,len(keep),p=[v[2] for v in kinds]); k=np.where((tall>tq[0])&(r.random(len(keep))<.6),4,np.where(k==4,2,k)); k=k if towers is True else np.where(np.maximum(np.abs(x[keep]),np.abs(y[keep]))<R+float(towers or 1e9),k%2,k); an=np.round(map_coordinates(gaussian_filter(r.random((64,64)),3),[(x[keep]+out)/(2*out)*63,(y[keep]+out)/(2*out)*63],order=1)*40)*.4
    for v in range(5):
        q=np.nonzero(k==v)[0]
        if len(q): S.put(f'far{v}',[T((x[keep[i]],y[keep[i]],z[keep[i]]),rz=an[i]+r.integers(0,2)*np.pi/2,s=(r.uniform(.8,1.35),r.uniform(.8,1.25),r.uniform(.75,1.3))) for i in q])
    return len(keep)
WALLS=['heritage','fortress','plain','retaining','earth','field','straw','alley','parapet','fence','mural','picket','rubble','brick','lava']   # field: piled rough stones; lava: the same of dark lava; straw: mud and stone under a straw coping; rubble: the same under tiles
def wall(occ,rows,rel,q,h,t,style,parapet=0,R=1e9,step=9.):
    """wall that follows the ground. record = [style, height dm, thickness cm, parapet dm, points, x0,y0,z0,dx,dy,dz,...] in decimetres"""
    q=np.asarray(q,float); P=[q[0]]
    for a,b in zip(q[:-1],q[1:]): n=max(1,int(np.ceil(np.linalg.norm(b-a)/step))); P+=[a+(b-a)*(i+1)/n for i in range(n)]
    P=np.array(P); ok=np.abs(P).max(1)<=R; runs=np.split(np.arange(len(P)),np.nonzero(np.diff(ok.astype(int)))[0]+1)
    for w in runs:
        if not ok[w[0]] or len(w)<2: continue
        p=P[w]; z=rel.at(p[:,0],p[:,1]); d=np.round(np.c_[p,z]*10).astype(int); rows+=[WALLS.index(style),int(round(h*10)),int(round(t*100)),int(round(parapet*10)),len(d),*d[0],*np.diff(d,axis=0).ravel()]
        m=occ.g('walls')
        for a,b,za,zb in zip(p[:-1],p[1:],z[:-1],z[1:]): m.add([(*a,za-.5),(*b,zb-.5),(*b,zb+h),(*a,za+h)],[[0,1,2,3]],None,I['stone'],.5)
def elders(S,rel,spots,light=False):
    """old spreading trees that stand among the planted ones: [x, y, height, turn]. light: fewer limbs and sprays, for trees seen from farther off"""
    from sights import old_tree
    for v,(h,w,girth,stems,limbs) in enumerate(((11.,12.,3.0,2,4),(12.,11.,2.6,1,6),(10.,13.,3.4,3,3))):
        P_=spots[v::3]; k_='grove' if light else 'elder'
        if not P_: continue
        for nm in('wood','crown'): S.lib[f'{k_}{v}{nm}']=('m',M())
        old_tree(S.lib[f'{k_}{v}wood'][1],S.lib[f'{k_}{v}crown'][1],h,w,girth*(.8 if light else 1),*((2,2) if light and stems>1 else (1,4) if light else (stems,limbs)),seed=(60 if light else 50)+v,**(dict(cards=21,size=.66,n=6,rings=5) if light else dict(cards=44,size=.42,n=9,burl=3))); q=[T((x,y,float(rel.at(x,y))-.1),rz=t,s=a/h) for x,y,a,t in P_]; [S.put(f'{k_}{v}{nm}',q) for nm in('wood','crown')]
LUMP=[[8,0,1],[8,1,3],[8,3,2],[8,2,0],[9,4,6],[9,6,7],[9,7,5],[9,5,4],[10,0,4],[10,4,5],[10,5,1],[10,1,0],[11,2,3],[11,3,7],[11,7,6],[11,6,2],[12,0,2],[12,2,6],[12,6,4],[12,4,0],[13,1,5],[13,5,7],[13,7,3],[13,3,1]]
def lump(r):
    """a rough field stone about two units across: corners drawn in, faces swollen"""
    q=np.array([(i,j,l) for i in(-1,1) for j in(-1,1) for l in(-1,1)],float)*.70; f=np.array([(-1,0,0),(1,0,0),(0,-1,0),(0,1,0),(0,0,-1),(0,0,1)],float); return np.r_[q,f]*(1-.26*r.random((14,1)))+r.normal(size=(14,3))*.05
def dyke(S,rel,line,off=0.,h=.45,w=.5,mat='basalt',near=None,gap=.0,seed=4):
    """dry wall of loose lava stones beside a way, following the ground. off: distance to the left of the line, near: x, y, r of the stretch that is built"""
    from sights import run
    r=np.random.default_rng(seed); L=2.; k=f'dyke{mat}{h:.2f}'
    for v in range(3):
        if k+str(v) in S.lib: continue
        m=M(); z=0.; row=0
        while z<h-.02:
            s=r.uniform(.26,.36) if h>.5 else r.uniform(.24,.40); x=-L/2-r.random()*.2
            while x<L/2:
                a=s*r.uniform(.9,1.7); t=r.normal()*.2; q=lump(r)*[a*.56,w*(1-.22*z/h)*.55,s*.60]@np.array([[np.cos(t),0,np.sin(t)],[0,1,0],[-np.sin(t),0,np.cos(t)]]); m.add(q+[x+a/2,r.normal()*.05,z+s*.42],LUMP,None,I[mat],r.random()); x+=a*.94
            z+=s*.84; row+=1
        S.lib[k+str(v)]=('m',m)
    s,C,d,N=run(line,L); P_=C[:,:2]+N[:,:2]*off; ok=np.ones(len(P_),bool) if near is None else np.hypot(P_[:,0]-near[0],P_[:,1]-near[1])<near[2]; ok&=r.random(len(P_))>=gap; ok&=np.abs(P_).max(1)<rel.R-2
    ok&=np.array([np.hypot(*(C[:,:2]-p).T).min()>abs(off)*.86 for p in P_]); a=np.arctan2(d[:,1],d[:,0]); e=rel.at(*(P_+d[:,:2]).T); f=rel.at(*(P_-d[:,:2]).T); kd=r.integers(0,3,len(P_))
    for v in range(3):
        i=np.nonzero(ok&(kd==v))[0]
        if len(i): S.put(k+str(v),[T((*P_[j],(e[j]+f[j])/2-.06),rz=a[j],ry=-np.arctan2(e[j]-f[j],2.),s=(1.03,1,1)) for j in i])
def ferns(S,rel,zones,seed=12):
    """ferns on a shaded forest floor, each a rosette of arching fronds: [outline or x, y, r; number; length of a frond]"""
    r=np.random.default_rng(seed); K=4
    for v in range(K):
        m=M()
        for a in np.arange(7+v%2)/(7+v%2)*2*np.pi+r.random():
            b=a+r.normal()*.2; L=r.uniform(.7,1.05); t=np.array([0,.45,1.]); u=np.array([np.cos(b),np.sin(b),0]); w=np.array([-u[1],u[0],r.normal()*.25])*.17; C=u*(L*(.06+.94*t))[:,None]+np.array([0,0,1.])*(L*(r.uniform(.95,1.35)*t-r.uniform(.85,1.15)*t*t))[:,None]; c=.3+.7*r.random()
            for i in range(2): m.add([C[i]-w,C[i+1]-w,C[i+1]+w,C[i]+w],[[0,1,2,3]],[[(t[i],0),(t[i+1],0),(t[i+1],1),(t[i],1)]],I['fern'],c)
        S.lib[f'fern{v}']=('m',m)
    P_=[]
    for z,n,size in zones:
        q=circle(*z) if len(z)==3 and np.ndim(z)==1 else np.asarray(z,float); lo,hi=q.min(0),q.max(0); p=r.uniform(lo,hi,(int(n*3*np.prod(hi-lo)/max(abs(area(q)),1))+9,2)); a=map_coordinates(gaussian_filter(r.random((64,64)),1.6),((p-lo)/(hi-lo)*63).T,order=1); p=p[a>np.quantile(a,.33)]
        p=p[[cv2.pointPolygonTest(q.astype(np.float32).reshape(-1,1,2),(float(x),float(y)),False)>0 for x,y in p]][:n]; P_+=[(x,y,size*s) for (x,y),s in zip(p,r.uniform(.65,1.25,len(p)))]
    for v in range(K): S.put(f'fern{v}',[T((x,y,float(rel.at(x,y))+.05),rz=r.random()*6.28,s=s) for x,y,s in P_[v::K]])
    print('ferns',len(P_))
def under_bridges(cover,lines):
    """the land cover map shows a wide road bridge as built ground and cuts the river in two: [x0, y0, x1, y1, width] of water to put back under each"""
    f=cover.n/(2*FAR); ax=(np.arange(cover.n)+.5)/f-FAR; E,N=np.meshgrid(ax,ax,indexing='ij'); w=np.zeros(E.shape,bool)
    for a,b,c,d,r in lines: u=np.array([c-a,d-b],float); t=np.clip(((E-a)*u[0]+(N-b)*u[1])/(u@u),0,1); w|=np.hypot(E-a-t*u[0],N-b-t*u[1])<r
    cover.c=np.where(w,80,cover.c); cover.p['water']=gaussian_filter((cover.c==80).astype(np.float32),1.1); cover.p['built']=gaussian_filter((cover.c==50).astype(np.float32),1.1)
