# ---------------------------------------------------------------- way in
WAY=lambda x:np.interp(x,[4,49.4,75,90],[0,-1.23,-1.75,-2.3])            # height of the yard and of the lawn beside the way in, x metres east of the front
RAMP=lambda x:np.interp(x,[49.4,62.6,76,90],[-1.23,-2.31,-2.75,-2.9])    # height of the way in itself
def slabs_(g,R,x0,x1,y0,y1,a,b,z,mats,lite,e=.012,rough=.004,chip=0.):
    """paving of slabs laid in rows across the way: a along y, b along x; every slab a little higher or lower than the next"""
    n=max(1,int(round((x1-x0)/b))); b=(x1-x0)/n
    for i in range(n):
        u,v=x0+b*i,x0+b*(i+1); m=max(1,int(round((y1-y0)/a))); w=(y1-y0)/m; o=R.uniform(.15,.85); Y=np.r_[y0,[y0+w*(j+o) for j in range(m)],y1]; Y=Y[np.r_[True,np.diff(Y)>.12]]; Y[-1]=y1
        for p,q in zip(Y[:-1],Y[1:]):
            d=R.normal()*rough; c=[R.uniform(0,chip) for _ in range(4)]; t=np.array([(u+e+c[0],p+e+c[1],z(u)+d),(v-e-c[2],p+e+c[3],z(v)+d),(v-e-c[1],q-e-c[0],z(v)+d),(u+e+c[3],q-e-c[2],z(u)+d)]); k=I[mats[0] if R.random()<.78 else mats[1]]; r=R.random()
            g.add(t,[[0,1,2,3]],[t[:,:2]],k,r)
            if not lite: f=t-[0,0,.05]; g.add(np.r_[t,f],[[1,0,4,5],[2,1,5,6],[3,2,6,7],[0,3,7,4]],None,k,r)
def walled(g,P,top,foot,lite,mat='palestone',t=.34):
    """wall of dressed stone with a broad cap along P; top and foot: heights at both ends of each length"""
    for (p,q),(a,b),(c,d) in zip(zip(P[:-1],P[1:]),top,foot):
        W,L=side(p,q); poly(g,W,[(0,c),(L,d),(L,b),(0,a)],0.,mat)
        if not lite:
            for z in np.arange(max(a,b)-.42,min(c,d),-.38): u0=0 if z>c else L*(c-z)/max(c-d,1e-3); quad(g,W,(u0,-.004,z-.007),(L,-.004,z-.007),(L,-.004,z+.007),(u0,-.004,z+.007),'ledger')
            for k,z in enumerate(np.arange(max(a,b)-.42,min(c,d)-.3,-.38)):
                for u in np.arange(.5+.55*(k%2),L-.1,1.2):
                    if z-.05>c+(d-c)*u/L: quad(g,W,(u-.006,-.004,max(z-.38,c+(d-c)*u/L)),(u+.006,-.004,max(z-.38,c+(d-c)*u/L)),(u+.006,-.004,z),(u-.006,-.004,z),'ledger')
        n=1 if lite else max(1,int(round(L/1.3)))
        for i in range(n): u,v=L*i/n+(.005 if i else 0),L*(i+1)/n-.005; h=a+(b-a)*(i+.5)/n; box(g,((u+v)/2,t/2-.05,h+.02),(v-u,t+.10,.20),0,I[mat],.3+.4*((i*7)%5)/5,T=W)
def _court(lite):
    """the way in: a ramp of dressed slabs that comes down from the yard, a lower court of rough slabs with grass in the joints, parted by two bands of long stones, stepped walls with turf between clipped hedges on the south side, and the sloping lawn of the stone sheep"""
    S=H.Scene(); g=S.g('court'); R=np.random.default_rng(17); y0,y1=46.95,58.7; xa,xb,xc=49.6,62.6,72.7; z=lambda x:float(RAMP(x))
    V=np.array([(42.,42.4,float(WAY(42.))+.012),(xa,42.4,float(WAY(xa))+.012),(xa,62.,float(WAY(xa))+.012),(42.,62.,float(WAY(42.))+.012)]); g.add(V,[[0,1,2,3]],[V[:,:2]],I['plazastone'],.5)
    X=np.linspace(xa,xb,5); grid(g,np.array([[(x,y,z(x)-.022) for y in(y0,y1)] for x in X]),I['ledger'],smooth=False); X=np.linspace(xb,86.,7); grid(g,np.array([[(x,y,z(x)-.020) for y in(y0,y1+.6)] for x in X if x<=xc+.01 or True][:4]),I['moss' if 'moss' in I else 'lawn'],smooth=False)
    slabs_(g,R,xa+.36,xb-.34,y0,y1,1.8 if lite else .92,.84 if lite else .42,z,('gatestone','rawgranite'),lite)
    for x in(xa+.17,xb-.17): [g.add(t,[[0,1,2,3]],[t[:,:2]],I['palestone'],R.random()) for p,q in zip(np.linspace(y0,y1,10)[:-1],np.linspace(y0,y1,10)[1:]) for t in [np.array([(x-.16,p+.006,z(x-.16)+.012),(x+.16,p+.006,z(x+.16)+.012),(x+.16,q-.006,z(x+.16)+.012),(x-.16,q-.006,z(x-.16)+.012)])]]
    B=(51.15,55.4)
    for p,q in((y0,B[0]-.19),(B[0]+.19,B[1]-.19),(B[1]+.19,y1)): slabs_(g,R,xb,xc,p,q,1.15,.84,z,('palestone','rawgranite'),lite,.030 if not lite else .02,.010,.035 if not lite else 0.)
    for y in B:
        X=np.linspace(xb,xc,4 if lite else 9); [g.add(t,[[0,1,2,3]],[t[:,:2]],I['palestone'],R.random()) for a,b in zip(X[:-1],X[1:]) for t in [np.array([(a+.008,y-.18,z(a)+.014),(b-.008,y-.18,z(b)+.014),(b-.008,y+.18,z(b)+.014),(a+.008,y+.18,z(a)+.014)])]]
    # stepped wall on the south side, turf on each step
    T_=[(48.6,57.3,-1.22),(57.3,63.4,-1.58),(63.4,69.3,-1.80),(69.3,72.7,-2.16)]
    walled(g,[(a,y0) for a,_,_ in T_]+[(T_[-1][1],y0)],[(t,t) for *_,t in T_],[(z(max(a,xa))-.06,z(b)-.06) for a,b,_ in T_],lite)
    for i,(a,b,t) in enumerate(T_):
        V=np.array([(a,43.4,t-.03),(b,43.4,t-.03),(b,y0+.0,t-.03),(a,y0+.0,t-.03)]); g.add(V,[[0,1,2,3]],[V[:,:2]],I['lawn'],.5)
        if i: walled(g,[(a,y0),(a,43.4)][::-1] if False else [(a+.02,43.4),(a+.02,y0)],[(T_[i-1][2],)*2],[(t-.1,t-.1)],lite)
    walled(g,[(72.7,43.4),(72.7,y0)],[(-2.16,-2.16)],[(-3.4,-3.4)],lite)
    # lawn of the sheep: a skin over the ground with a low kerb toward the walk
    Q=[(56.3,42.8),(68.3,31.3),(78.,35.8),(77.,43.0),(72.7,43.6),(58.4,43.6)]; f=lambda x:float(WAY(x))+.03
    from shapely.geometry import Polygon,box as rect
    A=Polygon(Q); s=2.2
    for x in np.arange(56.,79.,s):
        for y in np.arange(31.,44.,s):
            c=A.intersection(rect(x,y,x+s,y+s))
            if c.is_empty or c.geom_type!='Polygon' or c.area<.02: continue
            v=np.array(c.exterior.coords[:-1]); v=v if c.exterior.is_ccw else v[::-1]; v=np.array([(a,b,f(a)+.03*np.sin(a*.7+b*.5)) for a,b in v]); g.add(v,[list(range(len(v)))],[v[:,:2]],I['lawn'],.5)
    for p,q in zip(Q[:3],Q[1:4]): W,L=side(p,q); poly(g,W,[(0,f(p[0])-.9),(L,f(q[0])-.9),(L,f(q[0])+.02),(0,f(p[0])+.02)],0.,'palestone')
    return S
