import re
p='coast.py'; t=open(p).read()
def sub(a,b,n=1):
    global t; assert t.count(a)==n,(t.count(a),a[:80]); t=t.replace(a,b)
# beds: most of them stand within a hand of each other, a few hang over
sub("B=np.where(u<.16,r.uniform(.20,.50,m),np.where(u<.38,-r.uniform(.12,.36,m),r.normal(size=m)*.07))*k","B=np.where(u<.13,r.uniform(.16,.46,m),np.where(u<.32,-r.uniform(.10,.28,m),r.normal(size=m)*.05))*k")
sub("lambda c:r.normal(size=c)*.13*k[j]-(r.random(c)<.08)*r.uniform(.3,.75,c)*k[j])+.05*r.normal(size=n)","lambda c:r.normal(size=c)*.10*k[j]-(r.random(c)<.07)*r.uniform(.3,.75,c)*k[j])+.03*r.normal(size=n)")
# blocks between two joints: flat faces that meet at corners, and an upper storey set back behind a ledge
sub("butt=r.uniform(.6,1.7,len(xs))[j]*(.35-np.abs(u)**3.6)+r.normal(size=len(xs))[j]*.55;","butt=r.uniform(.5,1.3,len(xs))[j]*(.25-np.abs(u)**9)+r.normal(size=len(xs))[j]*.85+r.normal(size=len(xs))[j]*.40*u; hb=r.uniform(.42,.85,len(xs))[j]*zt; sb=np.where(r.random(len(xs))<.6,r.uniform(.5,1.7,len(xs)),0)[j];")
sub("d=1.25*map_coordinates(M,[zz,k_],order=1)+.50*map_coordinates(M2,[zz,k_],order=1)+butt[k_]+E[i,k_]-.05*(z-5)","d=.95*map_coordinates(M,[zz,k_],order=1)+.38*map_coordinates(M2,[zz,k_],order=1)+butt[k_]+E[i,k_]-.05*(z-5)-sb[k_]*np.clip((z-hb[k_])/.5,0,1)")
sub("(1+.35*ed[i,0])","(1+.14*ed[i,0])"); sub("(1+.28*ed[i,1])","(1+.07*ed[i,1])")
# the floor
a=t.index("def ledges("); b=t.index("MAKE=dict(")
t=t[:a]+'''def ledges(path,at,span,width,rock=None,rise=2.5,shelf=1.25,low=.35,drop=1.3,steps=64,seed=9,fine=(.7,1),far=(2.4,3),pools=3,mat='shale'):
    """floor of rock before a cliff of thin beds, planed off by the sea: a stair of broken beds at the foot of the cliff, then long narrow treads that follow the shore, each the top of one bed. path: as for strata; width: of the floor at each point of the path; rock: cuts and slots of the strata behind it, so that the stair follows their foot; rise, shelf, low, drop: height over the sea at the cliff, where the stair ends, at the far side of the floor, and depth under it at the outer edge; pools: places where water is left standing"""
    from scipy.ndimage import gaussian_filter1d,gaussian_filter
    r=np.random.default_rng(seed); q=np.array(path,float); L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(q[:,:2],axis=0),axis=1))]; st=.25; s=np.arange(0,L[-1],st); n=len(s); g1=lambda v,w:gaussian_filter1d(v,w/st,axis=-1,mode='nearest'); P=np.stack([g1(np.interp(s,L,q[:,j]),2.) for j in(0,1)],1); t=np.gradient(np.stack([g1(P[:,j],9.) for j in(0,1)],1),axis=0); t/=np.linalg.norm(t,axis=1)[:,None]; N=np.c_[t[:,1],-t[:,0]]; W=g1(np.interp(s,L,width),5.); K=steps+1
    nz=lambda a,b,k=K:(lambda v:v/v.std())(gaussian_filter(r.normal(size=(k,n)),(a,b/st),mode='nearest')); runs=lambda a,b,f:(lambda c:f(len(c)+1)[np.searchsorted(c,s)])(np.cumsum(r.uniform(a,b,int(s[-1]/a)+2))); u=np.arange(steps); stair=u<11; edge=u>=steps-11
    wd=np.where(stair,r.uniform(.22,.85,steps),np.where(edge,r.uniform(.3,1.1,steps),np.exp(r.normal(size=steps)*.62))); m_=wd*np.exp((.50*nz(.8,6.,steps)+.22*nz(.6,1.6,steps)).clip(-1.6,1.3)); small=np.clip(W/18,.08,1); m_[stair]*=small; mid=~stair; m_[mid]*=(np.maximum(W-m_[stair].sum(0),.3)/m_[mid].sum(0)); Y=np.r_[np.zeros((1,n)),np.cumsum(m_,0)]; f=Y/Y[-1]
    gap=np.minimum(np.diff(Y,axis=0)[:-1],np.diff(Y,axis=0)[1:])
    for k in range(1,steps): Y[k]+=runs(1.,6.5,lambda c:r.uniform(-.46,.46,c))*gap[k-1]   # every slab is broken off at places of its own
    if rock: R=_rock(tuple(map(tuple,path)),tuple(map(tuple,rock[0])),tuple(map(tuple,rock[1])),17,.9); z0=np.array([.9,1.5,2.1,2.7]); foot=np.max([R['D'](np.clip((R['Z'][:,::4].mean(1)<z_).sum(),0,R['m']-1),np.arange(len(R['s'])),np.full(len(R['s']),z_))[0] for z_ in z0],0); foot=g1(np.interp(s,R['s'],foot),.8); Y+=(foot-.3)*np.clip(1-f*1.8,0,1)
    Y+=f*(1-f)*4*np.clip(W/30,0,1)*1.3*nz(1,12.,1); Y[0]=-7.
    d=np.r_[r.uniform(.6,1.4,11),np.zeros(steps-22),r.uniform(.5,1.5,11)]; z=np.zeros(steps); z[:11]=rise-(rise-shelf)*np.cumsum(d[:11])/d[:11].sum(); w_=np.where(r.random(steps-22)<.64,-r.uniform(.05,.24,steps-22),r.uniform(.05,.30,steps-22)); w_-=w_.mean(); z[11:-11]=np.linspace(shelf,low,steps-22)+np.cumsum(w_)*.8; z[-11:]=z[-12]-(z[-12]+drop)*np.cumsum(d[-11:])/d[-11:].sum(); z=np.r_[rise+.35,z]; zz=z[:,None]+.07*nz(1.5,11.)+.035*nz(.6,2.5)
    for k in range(steps-1,0,-1): gone=runs(1.5,7.,lambda c:(r.random(c)<(.24 if k<14 else .15)).astype(float)); zz[k]=np.where(gone>0,zz[k+1]+.03,zz[k])
    pl=sorted(r.permutation([k for k in range(13,steps-12) if z[k+1]>z[k]+.05 and .2<z[k]])[:pools]) if pools else []
    def build(ds,g_):
        S=H.Scene(); g=S.g('b'); c=np.linspace(*span,max(2,int(round((span[1]-span[0])/ds)))+1); k=np.round(c/st).astype(int).clip(0,n-1); E=[];U=[]; idx=list(range(0,K,g_)); pt_=lambda y,h:np.c_[P[k]+N[k]*y[:,None],h]-np.array([*at,0.])
        for a,b in zip(idx,idx[1:]+[None]):
            y0=Y[a][k]; y1=Y[b][k] if b is not None else y0+.4; h0=zz[a][k]; wet=200. if h0.mean()<.34 else 0.; E+=[pt_(y0,h0),pt_(y1,h0+.05*np.minimum(y1-y0,2.))]; U+=[np.c_[c-span[0],4+wet+y0.clip(0)],np.c_[c-span[0],4+wet+y1.clip(0)]]
            if g_==1 and a in pl and b is not None and len(c)>6: h=np.full(len(c),np.quantile(h0,.45)+.02); grid(g,np.stack([pt_(y0-.05,h),pt_(y1+.02,h)],1),I['water'],uv=np.zeros((len(c),2,2)),smooth=True,rnd=.5,flip=True)
        E.append(pt_(Y[-1][k]+.9,0*c-2.6)); U.append(U[-1]); grid(g,np.array(E),I[mat],uv=np.array(U),smooth=True,rnd=.55,flip=True); return S
    return build(*far),build(*fine),[]
'''+t[b:]
open(p,'w').write(t)
