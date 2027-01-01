"""Burial mounds on a mown hill and the paved ways round them. Turf and paving are faces of one sheet of land, so they share their edges: no paving lies over the turf and no gap opens between the two.
Same axes as works.py: front = -Y, x right, z up, metres. Makers return (far, near, parts)."""
import numpy as np, hanok as H
from kit import *
from parts import I
from works import pt
ease=lambda t:(lambda c:c*c*(3-2*c))(np.clip(t,0,1))
class Way:
    """a line on the ground with a height at each point; s runs along it, u to its left"""
    def __init__(w,line,half,soft=4.,step=.5):
        from scipy.interpolate import make_interp_spline,PchipInterpolator
        q=np.array(line,float); d=np.r_[0,np.cumsum(np.hypot(*np.diff(q[:,:2],axis=0).T))]; t=np.linspace(0,d[-1],int(d[-1]/step)+2); p=make_interp_spline(d,q[:,:2],k=min(3,len(q)-1))(t)
        w.p=p; w.z=PchipInterpolator(d,q[:,2])(t); w.s=np.r_[0,np.cumsum(np.hypot(*np.diff(p,axis=0).T))]; w.half,w.soft,w.long=half,soft,w.s[-1]; e=np.gradient(p,axis=0); w.n=np.c_[-e[:,1],e[:,0]]/np.hypot(*e.T)[:,None]
    def at(w,s,u): s,u=np.asarray(s,float),np.asarray(u,float); return np.stack([np.interp(s,w.s,w.p[:,k])+u*np.interp(s,w.s,w.n[:,k]) for k in(0,1)],-1)
    def foot(w,q):
        """distance from the line and place along it"""
        from scipy.spatial import cKDTree
        i=np.clip(cKDTree(w.p).query(q)[1],1,len(w.p)-2); best=np.full(len(q),1e9); s=np.zeros(len(q))
        for a in(i-1,i):
            v=w.p[a+1]-w.p[a]; t=np.clip(((q-w.p[a])*v).sum(1)/(v*v).sum(1),0,1); d=np.hypot(*(w.p[a]+v*t[:,None]-q).T); m=d<best; best[m]=d[m]; s[m]=(w.s[a]+t*(w.s[a+1]-w.s[a]))[m]
        return best,s
    def band(w,s0,s1,u0,u1,step=.9):
        t=np.linspace(s0,s1,max(2,int((s1-s0)/step)+2)); return np.r_[w.at(t,np.full(len(t),u0)),w.at(t[::-1],np.full(len(t),u1))]
def plate(g,P,z,t,mat):
    """flat piece: outline P (x, y) lying at height z, t thick"""
    P=np.asarray(P,float); n=len(P); g.add(np.r_[np.c_[P,np.full(n,z+t)],np.c_[P,np.full(n,z-.1)]],[list(range(n))]+[[i+n,(i+1)%n+n,(i+1)%n,i] for i in range(n)],None,I[mat],.5)
_c=lambda x,y,r,n=16,a=0.,b=2*np.pi,f=lambda t:1.:np.array([(x+np.cos(t)*r*f(t),y+np.sin(t)*r*f(t)) for t in np.linspace(a,b,n+1)])
EMBLEM=dict(beast=[np.array([(-.42,0),(-.42,.30),(-.48,.52),(-.42,.70),(-.18,.79),(.08,.77),(.18,.90),(.24,.80),(.38,.80),(.49,.64),(.50,.48),(.40,.42),(.38,.28),(.36,0),(.20,0),(.17,.24),(-.18,.24),(-.22,0),(-.42,0)])-[0,.45],_c(.36,.20,.04,8),_c(-.26,.10,.13,8,.4,5.2),_c(.12,.08,.12,8,-1.,3.6),np.array([(-.30,.28),(-.20,.20),(-.10,.29),(0,.20),(.10,.27)])],
 lotus=[_c(0,0,.40,64,f=lambda t:.80+.20*np.abs(np.cos(4*t))),_c(0,0,.14,20),_c(0,0,.05,10),*[np.array([(np.cos(a)*.17,np.sin(a)*.17),(np.cos(a)*.33,np.sin(a)*.33)]) for a in np.arange(8)*np.pi/4]],
 niche=[np.array([(0,.52),(.05,.36),(.18,.20),(.33,.04),(.38,-.14),(.30,-.34),(.14,-.44),(-.14,-.44),(-.30,-.34),(-.38,-.14),(-.33,.04),(-.18,.20),(-.05,.36),(0,.52)]),np.array([(0,.26),(.10,.10),(.22,-.04),(.24,-.18),(.16,-.30),(-.16,-.30),(-.24,-.18),(-.22,-.04),(-.10,.10),(0,.26)]),_c(0,-.12,.07,10)])   # stone beast, lotus and lamp niche
def carpet(w,s0,n,half,r,white=6.3,red=5.6):
    """the ornamental paving of a way as [outline, material, uv]: pale setts with a brown arch lying on its side round a picture, rows of brown setts, then a red panel with a framed picture; and the pictures [name, x, y, turn, size]"""
    F,E=[],[]; sett=lambda q:np.c_[q[:,1]*.224/.23,q[:,0]*.068/.10]; one=lambda q:np.tile([.75,.31],(len(q),1))
    def lay(q,mat,uv): q=np.asarray(q,float); F.append((q,mat,uv))
    rect=lambda s,u,a,b:[(s-a/2,u-b/2),(s+a/2,u-b/2),(s+a/2,u+b/2),(s-a/2,u+b/2)]
    for k in range(n):
        o=s0+k*(white+red)
        for row in(.25,.45,.65,.95,1.25): [lay(rect(o+row,u,.10,.23),'tansett',sett) for u in np.arange(-half+.3+r.random()*.5,half-.2,.23*3) if r.random()<.6]
        c,top,A,B,t=.50,o+4.6,2.05,2.75,.50; th=np.linspace(0,np.pi,17); In,Out=[np.c_[top-np.sin(th)*b,c-np.cos(th)*a] for a,b in((A-t,B-t),(A,B))]
        for i in range(16):
            q=np.array([In[i],In[i+1],Out[i+1],Out[i]]); a0=(th[i]*(A+B)/2-.3)/.23*.224
            if q[:,1].max()>half: q[:,1]=np.minimum(q[:,1],half)
            if abs(area(q))>.02: lay(q,'tansett',lambda p,q=q,a0=a0:np.c_[a0+(np.hypot(*(p-(q[0]+q[3])/2).T)*.97),np.hypot((p[:,0]-top)/B,(p[:,1]-c)/A)*2.4*.068/.17])
        lay([(top,c-A),(top+.12,c-A),(top+.12,half),(top,half)],'tansett',sett)
        lay(rect(top-1.05,c+.35,1.12,1.34),'oldgranite',one); lay(rect(top-1.05,c+.35,.94,1.16),'stone',one); E.append((('beast','niche','lotus')[k%3],top-1.05,c+.35,.92))
        [lay(rect(o+white-1.25,u,.10,.23),'tansett',sett) for u in np.arange(-half+.2,half-.2,.23*2) if r.random()<.6]
        lay([(o+white-.85,-half),(o+white-.14,-half),(o+white-.14,half),(o+white-.85,half)],'tansett',sett); lay([(o+white-.14,-half),(o+white,-half),(o+white,half),(o+white-.14,half)],'oldgranite',one)
        if k==n-1: break
        a,b=o+white,o+white+red; lay([(a,-half),(b-.14,-half),(b-.14,half),(a,half)],'redpave',one); [lay([(a,u-.014),(b-.14,u-.014),(b-.14,u+.014),(a,u+.014)],'timber',one) for u in(-.82,.82)]; lay([(b-.14,-half),(b,-half),(b,half),(b-.14,half)],'oldgranite',one)
        m=(a+b)/2; lay(rect(m,0,1.05,1.75),'granite',one); lay(rect(m,0,.72,1.42),'stone',one); E.append((('lotus','beast','niche')[k%3],m,0,.70))
    return F,E
def _doorline(d):
    """outline cut out of the turf for a doorway: as wide as its cheeks, then the width of the passage"""
    x,y,z,tu,w,k,h,s,L,o,t=d; a=np.radians(tu); f=np.array([np.cos(a),np.sin(a)]); l=np.array([-f[1],f[0]]); e=(k-1)*s+o+.02; W=w/2+t-.06; q=[(-W,-.12),(W,-.12),(W,e),(w/2+.02,e),(w/2+.02,L),(-w/2-.02,L),(-w/2-.02,e),(-W,e)]; return np.array([np.array([x,y])+l*u+f*v for u,v in q]),f,l
def grounds(ring,field,humps=(),ways=(),pads=(),floors=(),carpets=(),kerbs=(),drains=(),doors=(),cell=3.,fine=1.,seed=5,main=None,turf='ground'):
    """ring: [x, y, ground height] round the whole piece. field: {x, y, step, z: rows of centimetres} the lie of the land. humps: [x, y, radius, height] mounds that run out softly into it.
    ways: {line: [x, y, z], w, soft, verge} level across their width and for a verge beyond it; pads: {ring, plane: [a, b, c], soft} yards with the height a + b x + c y.
    floors: {ring | way, w, mat, turn, tile: [length, width]} paving, the later over the earlier; carpets: {way, from, n, half} ornamental paving along a way.
    own: count the joints of a long floor from its middle. field ribs: [rise of one terrace, half its swell, from, to] low terraces round a hill.
    kerbs: {line, kind: cut | rough, in: point on the turf side, fade: ends of the line where the turf comes down to the ground}; drains: {way, u, from, to} stone-lined channels beside a way; doors: [x, y, floor, turn, width, courses, course height, step, passage, front, cheek, own] openings with stepped stone cheeks, own for one whose walls are another model"""
    from scipy.interpolate import RectBivariateSpline
    from scipy.spatial import cKDTree
    from shapely.geometry import Polygon,LineString,Point,MultiLineString,box as rect
    from shapely.ops import unary_union,polygonize
    from shapely import STRtree,distance,points,segmentize,union_all,line_locate_point,line_interpolate_point,get_coordinates
    S=H.Scene(); g=S.g('b'); r=np.random.default_rng(seed); R=np.array(ring,float); P=Polygon(R[:,:2]); Z=np.array(field['z'],float)/100; fx=field['x']+field['step']*np.arange(Z.shape[0]); fy=field['y']+field['step']*np.arange(Z.shape[1]); F0=RectBivariateSpline(fx,fy,Z); W=[Way(v['line'],v['w']/2,v.get('soft',4.)) for v in ways]; verge=[v.get('verge',.65) for v in ways]
    pad=[(Polygon(v['ring']),v['plane'],v.get('soft',4.)) for v in pads]; D=[(d[:11],*_doorline(d[:11]),len(d)>11 and d[11]) for d in doors]
    def lie(q):
        x,y=q.T; z=F0.ev(x,y)
        if field.get('ribs'): e,h,lo,hi=field['ribs']; z=z+h*np.sin(z*2*np.pi/e)*ease((z-lo)/1.)*ease((hi-z)/1.)   # low terraces that run round a hill
        if len(humps): z=z+(sum((h*np.clip(1-((x-a)**2+(y-b)**2)/ra**2,0,1)**2)**5 for a,b,ra,h in humps)+1e-12)**.2
        for w,e in zip(W,verge): d,s=w.foot(q); z=z+(np.interp(s,w.s,w.z)-z)*(1-ease((d-w.half-e)/w.soft))
        for p,(a,b,c),so in pad: d=distance(p,points(q)); z=z+(a+b*x+c*y-z)*(1-ease((d-.8)/so))
        return z
    rim=LineString(np.r_[R[:,:2],R[:1,:2]]); rs=np.r_[0,np.cumsum(np.hypot(*np.diff(np.r_[R,R[:1]][:,:2],axis=0).T))]; rz=np.r_[R[:,2],R[0,2]]
    rough=[(LineString([p[:2] for p in k['line']]),k.get('rise',.20),k.get('fade',())) for k in kerbs if k['kind']=='rough']
    def up(q,turf):
        q=np.atleast_2d(q); z=lie(q); s=line_locate_point(rim,points(q)); e=get_coordinates(line_interpolate_point(rim,s)); z=z+(np.interp(s,rs,rz)-lie(e))*(1-ease(np.hypot(*(q-e).T)/9.))
        for l,h,fade in rough: d=distance(l,points(q)); e=np.clip(np.min([distance(Point(l.coords[k]),points(q)) for k in fade],0)/5.,0,1) if fade else 1.; z=z+h*np.clip(d/.33,0,1)*np.exp(-np.clip(d-.33,0,None)/3.)*turf*e
        for (x,y,zf,tu,w,k,h,s,L,o,t),_,f,l,own in D:
            a,b=np.abs((q-(x,y))@l),(q-(x,y))@f; line=zf+h*np.clip(k-(b-o)/s,0,k)-(.22 if own else .02); line=line-.72*h*(b>=0)*(b<(k-.2)*s+o); line=np.where(b<-.1,zf+k*h+(.30 if own else .34),line); m=np.exp(-(np.clip(a-w/2-t,0,None)/((2.6 if own else 1.3)+.5*k*h))**2)*ease((b+5.)/4.6)*ease(((k*s+o+1.0 if own else L+1.2)-b)/1.3)*turf; z=z+(line-z)*m
        return z
    way=lambda i:W[i]; tile=lambda t,mat:np.array([(1.5,.62) if mat in('resingravel','redpave','oldgranite','granite') else (.224,.068)])[0]/np.array(t)
    A=[]   # paving: outline, material, uv from the map
    for v in floors:
        k=tile(v.get('tile',(.2,.1)),v['mat'])
        if 'way' in v: w=W[v['way']]; s_=v.get('from',0.),min(v.get('to',w.long),w.long); m_=sum(s_)/2 if v.get('own') else 0.; q=w.band(*s_,-v['w']/2,v['w']/2); uv=lambda p,w=w,k=k,m_=m_:(lambda d,s:np.c_[((p-np.c_[np.interp(s,w.s,w.p[:,0]),np.interp(s,w.s,w.p[:,1])])*np.c_[np.interp(s,w.s,w.n[:,0]),np.interp(s,w.s,w.n[:,1])]).sum(1)*k[0],(s-m_)*k[1]])(*w.foot(p))
        else: q=np.array(v['ring'],float); a=np.radians(v.get('turn',0.)); m_=q.mean(0).round() if v.get('own') else np.zeros(2); uv=lambda p,a=a,k=k,m_=m_:(p-m_)@np.array([[np.cos(a),-np.sin(a)],[np.sin(a),np.cos(a)]])*k
        A.append((Polygon(q).buffer(0),v['mat'],uv,v.get('wide',False)))
    E=[]
    for c in carpets:
        w=W[c['way']]; F_,E_=carpet(w,c['from'],c['n'],c['half'],r,c.get('white',6.3),c.get('red',5.6)); E+=[(w,*e) for e in E_]
        for q,mat,uv in F_:
            p=Polygon(np.array(segmentize(Polygon(q),.8).exterior.coords)[:-1]); p=Polygon(w.at(*np.array(p.exterior.coords)[:-1].T))
            def back(x,w=w,uv=uv): d,s=w.foot(x); return uv(np.c_[s,((x-np.c_[np.interp(s,w.s,w.p[:,0]),np.interp(s,w.s,w.p[:,1])])*np.c_[np.interp(s,w.s,w.n[:,0]),np.interp(s,w.s,w.n[:,1])]).sum(1)])
            A.append((p,mat,back,False))
    laid=unary_union([a[0] for a in A if a[1]!='timber']) if A else Polygon(); holes=[Polygon(q) for _,q,*_ in D]; trench=[]
    for v in drains: w=W[v['way']]; trench.append((w,v,Polygon(w.band(v['from'],v['to'],v['u']-.18,v['u']+.18,.8))))
    cut=unary_union(holes+[t[2] for t in trench]) if holes or trench else Polygon(); bold=[Point(a,b).buffer(ra*1.05) for a,b,ra,h in humps]+[Point(d[0][0],d[0][1]).buffer(5.2) for d in D]
    x0,y0,x1,y1=P.bounds; nx,ny=int((x1-x0)/cell)+2,int((y1-y0)/cell)+2; wide=unary_union([a[0] for a in A if a[3]]) if any(a[3] for a in A) else Polygon(); plain=P.difference(unary_union([laid.difference(wide),cut])); L=[]
    zone=unary_union(bold) if bold else Polygon(); cells=unary_union([rect(x0+i*cell,y0+j*cell,x0+(i+1)*cell,y0+(j+1)*cell) for i in range(nx) for j in range(ny) if zone.intersects(rect(x0+i*cell,y0+j*cell,x0+(i+1)*cell,y0+(j+1)*cell))]) if bold else Polygon(); m=round(cell/fine)
    for i in range(nx*m+1): l=LineString([(x0+i*cell/m,y0),(x0+i*cell/m,y1)]); L.append(l.intersection(plain if i%m==0 else plain.intersection(cells).difference(wide)))
    for j in range(ny*m+1): l=LineString([(x0,y0+j*cell/m),(x1,y0+j*cell/m)]); L.append(l.intersection(plain if j%m==0 else plain.intersection(cells).difference(wide)))
    edge=lambda p,d:segmentize(p.boundary,d); B=[edge(P,.8)]+[edge(a[0].intersection(P),.9).difference(cut.buffer(-1e-4)) for a in A]+[edge(h,.3) for h in holes]+[edge(t[2],.8) for t in trench]
    if A: B.append(segmentize(laid.buffer(.62).boundary,1.1).intersection(plain))   # a level shoulder: the turf meets the paving flush before it falls away
    for k in kerbs:
        if k['kind']=='rough': l=LineString(k['line']); s=1 if l.parallel_offset(.33,'left').distance(Point(k['in']))<l.parallel_offset(.33,'right').distance(Point(k['in'])) else -1; B.append(segmentize(l.offset_curve(.33*s),.6).intersection(plain))
    net=union_all(B+[l for l in L if not l.is_empty],grid_size=.002); faces=[f for f in polygonize(net) if f.area>2e-4]; tree=STRtree([a[0] for a in A]) if A else None; V=[]; index={}; Tr=[]; U=[]; Mt=[]; on=[]
    def vid(p,turf):
        k=(round(p[0]*500),round(p[1]*500))
        if k not in index: index[k]=len(V); V.append(p); on.append(turf)
        elif not turf: on[index[k]]=0.
        return index[k]
    for f in faces:
        c=f.representative_point()
        if not P.contains(c) or cut.contains(c): continue
        hit=[int(i) for i in tree.query(c,predicate='within')] if tree is not None else []; a=A[max(hit)] if hit else None; q=np.array(f.exterior.coords)[:-1]; hs=[np.array(h.coords)[:-1] for h in f.interiors]; t,v=tri(q,hs); v=np.asarray(v,float)[:,:2]; ids=[vid(p,0. if a else 1.) for p in v]; uv=a[2](v) if a else None
        for t_ in t:
            t_=[int(i) for i in t_]; n=np.cross(v[t_[1]]-v[t_[0]],v[t_[2]]-v[t_[0]])
            if abs(n)<1e-6: continue
            t_=t_ if n>0 else t_[::-1]; Tr.append([ids[i] for i in t_]); Mt.append(I[a[1]] if a else I[turf]); U.append(uv[t_] if a else np.zeros((3,2)))
    V=np.array(V); V=np.c_[V,up(V,np.array(on))]; g.add(V,Tr,U,Mt,.5,True); S.over=dict(rings=[R[:,:2]],foot=V+0,inner=V+0,w=(np.zeros(len(V)),)*2,n=len(V)); level=lambda x,y,t=0.:float(up([[x,y]],np.array([t]))[0])
    q=np.array(segmentize(P.exterior,.8).coords)[:-1]; q=q if area(q)>0 else q[::-1]; e=np.roll(q,-1,0)-np.roll(q,1,0); o=q+np.c_[e[:,1],-e[:,0]]/np.hypot(*e.T)[:,None]*.45; n=len(q); g.add(np.r_[np.c_[q,up(q,np.ones(n))],np.c_[o,up(o,np.ones(n))-.05]],[[i+n,(i+1)%n+n,(i+1)%n,i] for i in range(n)],None,I[turf],.5,True)   # a lip that runs on under the land outside
    for h,d in zip(holes,D):   # the turf turns down behind the cheeks, so that nothing shows between stone and grass
        q=np.array(segmentize(h.exterior,.3).coords); z=up(q,np.ones(len(q))); n=len(q); u=(q-d[0][:2])@d[2]; c=(q[:-1]+q[1:])/2; e=np.array([[(p-d[0][:2])@d[3] for p in c]]).ravel(); fc=[[i,i+1,n+i+1,n+i] for i in range(n-1) if (u[i]+u[i+1])/2>-.11 and not((u[i]+u[i+1])/2>d[0][8]-.02 and abs(e[i])<d[0][4]/2)]; g.add(np.r_[np.c_[q,z],np.c_[q,np.minimum(z,d[0][2])-.4]],fc+[f[::-1] for f in fc],[[(0,0),(1,0),(1,.5),(0,.5)]]*(2*len(fc)),I['duff'],.5)
    for k in kerbs:
        l=LineString(k['line']); L_=l.length; s=0.; side=0
        if k['kind']=='rough': side=1 if l.parallel_offset(.33,'left').distance(Point(k['in']))<l.parallel_offset(.33,'right').distance(Point(k['in'])) else -1
        while s<L_-.08:
            w=1.0 if k['kind']=='cut' else r.uniform(.36,.80); w=min(w,L_-s) if L_-s-w>.25 else L_-s; a,b=[np.array(l.interpolate(v).coords[0]) for v in(s,s+w)]; d=(b-a)/np.linalg.norm(b-a); c=(a+b)/2; no=np.array([-d[1],d[0]]); s+=w
            if any(h.buffer(.04).contains(Point(c)) for h in holes): continue
            if k['kind']=='cut': o=k.get('off',0.); c=c+no*o; z0,z1=level(*(a+no*o)),level(*(b+no*o)); box(g,(0,0,-.10),(w-.008,k.get('w',.30),.32),0,I['oldgranite'],r.random(),jit=.006,T=T((*c,(z0+z1)/2),rz=np.arctan2(d[1],d[0]),ry=-np.arctan2(z1-z0,w)))
            else: t=r.uniform(.28,.36); h=k.get('rise',.20)+r.uniform(.01,.05); z0,z1=level(*a),level(*b); c=c+no*side*(t/2-.03); box(g,(0,0,h/2-.16),(w+.012,t,h+.32),0,I[r.choice(['oldgranite','stone','slate'],p=[.66,.18,.16])],r.random(),jit=.035,T=T((*c,(z0+z1)/2),rz=np.arctan2(d[1],d[0]),ry=-np.arctan2(z1-z0,w)))
    for w,v,p in trench:   # channel: a bed of earth between two courses of rough stone
        t=np.linspace(v['from'],v['to'],int((v['to']-v['from'])/1.2)+2); a,b=[w.at(t,np.full(len(t),v['u']+e)) for e in(-.18,.18)]; z=up((a+b)/2,np.ones(len(t)))-.34; n=len(t); g.add(np.r_[np.c_[a,z],np.c_[b,z]],[[i,i+1,n+i+1,n+i] for i in range(n-1)],None,I['duff'],.5)
        for e in(-1,1):
            s=v['from']
            while s<v['to']-.1: k=min(r.uniform(.4,.85),v['to']-s); a,b=w.at(s,v['u']+e*.23),w.at(s+k,v['u']+e*.23); d=(b-a)/np.linalg.norm(b-a); c=(a+b)/2; z0,z1=level(*a,1.),level(*b,1.); box(g,(0,0,-.19),(np.linalg.norm(b-a)+.02,.15,.40),0,I['slate' if r.random()<.35 else 'basalt'],r.random(),jit=.02,T=T((*c,(z0+z1)/2),rz=np.arctan2(d[1],d[0]),ry=-np.arctan2(z1-z0,k))); s+=k
        for s in(v['from'],v['to']): c=w.at(s,v['u']); a=w.at(s,v['u']+.5)-c; box(g,(*c,level(*c,1.)-.17),(.5,.14,.40),0,I['oldgranite'],r.random(),T=None) if abs(a[0])>abs(a[1]) else box(g,(*c,level(*c,1.)-.17),(.14,.5,.40),0,I['oldgranite'],r.random())
    for w,name,s,u,k in E:
        c=w.at(s,u); e=w.at(s+.5,u)-w.at(s-.5,u); e/=np.linalg.norm(e); l_=np.array([e[1],-e[0]])
        for q in EMBLEM[name]:
            q=Polygon(LineString(q).buffer(.036,cap_style=2,join_style=2).exterior) if len(q)<5 or np.hypot(*(q[0]-q[-1]))>.01 else LineString(q).buffer(.036,join_style=2); q=q if q.geom_type=='Polygon' else max(q.geoms,key=lambda v:v.area); t,v=tri(np.array(q.exterior.coords)[:-1],[np.array(h.coords)[:-1] for h in q.interiors]); v=np.asarray(v)[:,:2]*k; p=c+v[:,:1]*l_+v[:,1:]*e; t=[[int(i) for i in (f if np.cross(p[f[1]]-p[f[0]],p[f[2]]-p[f[0]])>0 else f[::-1])] for f in t]; g.add(np.c_[p,np.full(len(p),level(*c)+.006)],t,None,I['goldleaf'],.5)
    for (x,y,zf,tu,w,k,h,s,L_,o,t),_,f,l,own in D:
        if own: continue   # a cutting whose walls are another model
        M_=np.eye(4); M_[:3,0]=[-l[0],-l[1],0]; M_[:3,1]=[-f[0],-f[1],0]; M_[:3,3]=[x,y,zf]; b_=lambda c,z,mat,j=.02,q=None:box(g,c,z,0,I[mat],r.random() if q is None else q,jit=j,T=M_)   # local: front -y
        for e in(-1,1):
            for i in range(k):
                v=(k-i-1)*s+o+r.uniform(-.05,.05); n=max(1,round((v+.35)/.95)); c=np.r_[0,np.sort(np.linspace(0,1,n+1)[1:-1]+r.uniform(-.08,.08,n-1)),1]*(v+.35)
                for a,b in zip(c[:-1],c[1:]): b_((e*(w/2+t/2),.35-(a+b)/2,h*(i+.5)-(.1 if i==0 else 0)),(t+r.uniform(0,.04),b-a-.014,h-.014+(.2 if i==0 else 0)),'oldgranite')
        b_((0,-.02,k*h+.17),(w+1.5,.62,.34),'oldgranite'); b_((0,.62,k*h*.5),(w+2*t,.08,k*h),'dark',0); b_((0,.42,.08),(w,.3,.16),'oldgranite',0)
        for e in(-1,1): b_((e*(w/2-.05),.44,k*h/2),(.09,.10,k*h),'blackmetal',0)
        b_((0,.44,k*h-.05),(w,.10,.10),'blackmetal',0); b_((0,.46,k*h*.5+.05),(w-.2,.05,k*h-.32),'maroon',0,.4); [b_((0,.425,.42+.055*i),((w-.5)*(1 if i%3 else .7),.012,.016),'white',0,.5) for i in range(5)]
        v=(k-1)*s+o; [b_((e*(w/2+.07),-(v+L_)/2-.05,-.02),(.18,L_-v+.16,.34),'oldgranite') for e in(-1,1)]
        n=max(1,round((L_+.3)/.9)); u=(L_+.3)/n
        for j in range(n): b_((0,.3-(j+.5)*u,-.05),(w-.01,u-.012,.12),'resingravel',0)
    q=np.array(main) if main else np.array([*R[:,:2].mean(0)]); return S,None,[pt('bongbun',*q,level(*q)-.2,(0,-.6,.8))] if len(humps) else []
def lecterns(at,w=1.0,d=.66):
    """slanted notice boards on two grey posts: [x, y, z, turn]"""
    S=H.Scene(); g=S.g('b')
    for x,y,z,t in at:
        W=T((x,y,z),rz=np.radians(t)); [box(g,(s*w*.32,.06,.42),(.075,.05,1.0),0,I['metal'],.5,T=W) for s in(-1,1)]; Q=W@T((0,0,.98),rx=.95)
        box(g,(0,0,0),(w+.05,d+.05,.05),0,I['metal'],.5,T=Q); box(g,(0,0,.03),(w,d,.014),0,I['white'],.5,T=Q); box(g,(-.04,d*.36,.04),(w*.5,.045,.006),0,I['timber'],.5,T=Q)
        for i in range(9): box(g,(-w*.5+.07+(w-.14)*(.5 if i%4<3 else .32),d*(.24-.07*i),.04),((w-.14)*(1 if i%4<3 else .64),.014,.006),0,I['iron'],.5,T=Q)
    return S,None,[]
def wedges(at,w=.95,d=.55,h=.34):
    """low markers of dark polished stone with a slanted face: [x, y, z, turn]"""
    S=H.Scene(); g=S.g('b')
    for x,y,z,t in at:
        W=T((x,y,z),rz=np.radians(t)); q=np.array([(-d/2,-.2),(d/2,-.2),(d/2,h),(d/2-.16,h),(-d/2,.10)]); V=np.array([(sx*w/2,a,b) for sx in(-1,1) for a,b in q]); g.add(V@W[:3,:3].T+W[:3,3],[[4,3,2,1,0],[5,6,7,8,9],*[[i,(i+1)%5,5+(i+1)%5,5+i] for i in range(5)]],None,I['slate'],.5)
        a=np.array([-d/2,.10]); e=np.array([d/2-.16,h])-a; e/=np.linalg.norm(e); [box(g,(0,0,0),(w*(.62 if i==0 else .44),.03 if i==0 else .016,.006),0,I['white'],.5,T=W@frame((-w*(.12 if i==0 else .21),*(a+e*(.31-.07*i-(.04 if i else 0))+np.array([-e[1],e[0]])*.004)),(1,0,0),(0,*e),(0,-e[1],e[0]))) for i in range(4)]
    return S,None,[]
def umbrellapines(at,h=2.05,reach=2.12,seed=6):
    """garden pines trained into broad flat crowns: layered pads of needles on a fan of bare branches one can see through: [x, y, z, turn, size]"""
    from sights import rod,spray
    S=H.Scene(); r=np.random.default_rng(seed); m=M(); top=lambda q:h*(.58+.34*np.clip(1-q*q,0,1)**.6); pads=[(q*np.cos(a),q*np.sin(a),w) for q,n,w in((0,1,.30),(.42,6,.28),(.79,11,.22)) for a in np.arange(n)*2*np.pi/n+q*2+r.uniform(-.12,.12,n)]
    stems=[np.array([np.cos(a)*.30,np.sin(a)*.30,0])*reach+[0,0,h*.36] for a in np.arange(6)*np.pi/3+.3]; bow=lambda a,b,l,n=4:[a+(b-a)*t+[0,0,l*np.sin(np.pi*t)] for t in np.linspace(0,1,n)]
    for s in stems: P=bow(np.zeros(3)-[0,0,.05],s,-.10); [rod(m,p,w,k*.075,'bogwood',6) for p,w,k in zip(P[:-1],P[1:],(1.25,1.,.8))]
    for x,y,w in pads:
        c=np.array([x*reach,y*reach,top(min(np.hypot(x,y),1))]); s=min(stems,key=lambda s:np.hypot(*(s[:2]-c[:2]*.55))); P=bow(s,c-[0,0,.06],-.09); [rod(m,p,q,k,'bogwood',5) for p,q,k in zip(P[:-1],P[1:],(.045,.032,.02))]; [rod(m,P[2],c+np.array([np.cos(b),np.sin(b),0])*w*reach*.6-[0,0,.05],.014,'bogwood',4) for b in r.uniform(0,6.28,3)]
        for _ in range(int(13500*w*w)):
            v=r.normal(size=2)*.5; v/=max(1,np.hypot(*v)); e=np.hypot(*v); k=r.random(); spray(m,[c[0]+v[0]*w*reach,c[1]+v[1]*w*reach,c[2]+h*(.13*(1-e*e)-.15*k)],[v[0]*.8+1e-3,v[1]*.8,1.7-.6*e],.095,r,'pineneedle' if k<.78 else 'frond',1.1)
    g=S.g('b'); [plate(g,[(x+np.cos(b)*.16*k,y+np.sin(b)*.16*k) for b in np.arange(8)*np.pi/4],z-.05,.02,'duff') for x,y,z,_,k in at]
    S.lib['umbrella']=('m',m); S.put('umbrella',[T((x,y,z-.05),rz=np.radians(t),s=(k,k,k)) for x,y,z,t,k in at]); return S,None,[]
def whorldoors(bays):
    """plank doors of a shrine gate, a red and blue whorl across each pair of leaves, facing -y: [x, width, height of the leaves, radius, height of the middle, height of the beam]"""
    S=H.Scene(); g=S.g('b'); m=M(); box(m,(0,0,0),(.045,.03,.03),0,I['dark']); S.lib['stud']=('m',m); a=np.linspace(0,np.pi,15); half=np.r_[np.c_[np.cos(a),np.sin(a)],np.c_[-.5-.5*np.cos(a),-.5*np.sin(a)][1:],np.c_[.5-.5*np.cos(a),.5*np.sin(a)][1:-1]]; Q=[]
    for x,w,h,r,z,b in bays:
        bx=lambda x0,x1,y,z0,z1,d,n:box(g,(x+(x0+x1)/2,y,(z0+z1)/2),(x1-x0,d,z1-z0),0,I[n],.95); e=w/2; bx(-e,e,0,0,.16,.22,'red'); bx(-e,e,0,h,h+.16,.20,'red'); bx(-e,e,0,b-.12,b,.18,'red'); bx(-e,e,.03,h+.16,b-.12,.05,'ochrepanel')
        for s in(-1,1): c=s*(e-.07); bx(c-.07,c+.07,0,.16,b,.18,'red'); bx(*sorted((s*.003,s*(e-.14))),.02,.16,h,.07,'red'); [bx(s*(e-.14)*k-.006,s*(e-.14)*k+.006,-.017,.18,h,.01,'dark') for k in(.34,.67)]; Q+=[T((x+s*u,-.03,y)) for y in(h*.24,z+r*.52) for u in np.linspace(.09,e-.22,7)]; bx(*sorted((s*(e-.16),s*(e-.52))),-.02,h*.17,h*.17+.05,.03,'dark')
        for k,n in((1,'orange'),(-1,'blue')): extrude(g,half*k*r,.012,I[n],T=T((x,-.024,z)))
    S.put('stud',Q); return S,None,[pt('panmun',0,-.1,1.2)]
def studwall(line,h=1.65,t=.44,ends=True):
    """garden wall of a shrine under a tiled coping: cobbles in white plaster, courses of dark brick, white-filled tile ends. line: x, y, z on the ground; ends: red boards close both ends"""
    S=H.Scene(); g=S.g('b'); P=[np.asarray(line[0],float)]
    for a,b in zip(line[:-1],line[1:]): a,b=np.asarray(a,float),np.asarray(b,float); n=max(1,int(np.ceil(np.hypot(*(b-a)[:2])/4.))); P+=[a+(b-a)*(i+1)/n for i in range(n)]
    P=np.array(P); d=np.diff(P[:,:2],axis=0); d/=np.linalg.norm(d,axis=1)[:,None]; n=np.c_[d[:,1],-d[:,0]]; N=np.r_[n[:1],n[:-1]+n[1:],n[-1:]]; N/=np.linalg.norm(N,axis=1)[:,None]; N/=np.r_[1,np.einsum('ij,ij->i',N[1:-1],n[1:]),1][:,None]; L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P[:,:2],axis=0),axis=1))]; body=h-.42; at=lambda i,o,z:np.r_[P[i,:2]+N[i]*o,P[i,2]+z]
    def strip(i,s,o0,z0,o1,z1,mat,uv): a,b=(i,i+1) if s>0 else (i+1,i); u=lambda k:L[i]%60+(L[i+1]-L[i])*(k>i); g.add([at(a,s*o0,z0),at(b,s*o0,z0),at(b,s*o1,z1),at(a,s*o1,z1)],[[0,1,2,3]],[[uv(u(a),0),uv(u(b),0),uv(u(b),1),uv(u(a),1)]],I[mat],.5)
    for i in range(len(P)-1):
        for s in(1,-1):
            strip(i,s,t/2,-.6,t/2,body,'studplaster',lambda u,k:(u,0. if k else -body-.6)); strip(i,s,t/2,body,t/2+.2,body+.05,'slab',lambda u,k:(u,k*.2)); strip(i,s,t/2+.2,body+.05,t/2+.22,body+.20,'studplaster',lambda u,k:(u,.15 if k else .002)); strip(i,s,t/2+.22,body+.20,.08,body+.50,'roofpat',lambda u,k:(k*.62,u/.30))
    sweep(g,[(-.10,.44),(.10,.44),(.09,.66),(-.09,.66)],P+[0,0,body],I['ridgetile'],cap=True)
    if ends:
        for i,j in((0,1),(len(P)-1,len(P)-2)): u=(P[j]-P[i])[:2]; u/=np.hypot(*u); box(g,(0,0,h*.40),(.08,t+.10,h*.92),0,I['red'],T=T((*(P[i,:2]-u*.04),P[i,2]),rz=np.arctan2(u[1],u[0]))); g.add([at(i,-t/2-.2,body+.05),at(i,t/2+.2,body+.05),at(i,0,body+.54)][::(1 if i else -1)],[[0,1,2]],None,I['tile'],.4)
    return S,None,[]
def tablet(at,plates=()):
    """standing board with columns of fine writing [x, y, z, turn, width, height] and low stone plates [x, y, z, turn, width, depth]"""
    S=H.Scene(); g=S.g('b')
    for x,y,z,a,w,h in at: q=T((x,y,z),rz=np.radians(a)); extrude(g,np.array([(-w/2,-.3),(w/2,-.3),(w/2,h*.96),(-w/2,h)]),.14,I['stone'],T=q); [box(g,(u,-.074,h*.52),(.007,.004,h*l),0,I['clay'],T=q) for u,l in zip(np.linspace(-w*.38,w*.38,11),(.80,.78,.80,.72,.80,.80,.66,.80,.76,.80,.40))]
    for x,y,z,a,w,d in plates: q=T((x,y,z),rz=np.radians(a)); box(g,(0,0,.02),(w,d,.28),0,I['granite'],T=q); box(g,(0,0,.165),(w*.72,d*.62,.02),0,I['dark'],T=q)
    return S,None,[]
def low_steps(w=4.8,h=.83,run=1.6,edge=.30,rise=.07,land=0,down=.5):
    """granite steps under a kerb flush with the landing, a flat sloping stone along each side that stands only a hand's breadth above the treads; land: length of the landing paved in dark brick between edging stones"""
    S=H.Scene(); g=S.g('b'); n=max(2,int(round(h/.14))); d=run/(n-1); m=I['granite']; r=h/n; box(g,(0,edge/2-.02,-.285),(w+.60,edge+.04,.60),0,m); [box(g,(s*(w/2+.21),(land+edge)/2,-.285),(.18,land-edge,.60),0,m) for s in(-1,1) if land]
    if land: X=w/2+.13; Q=np.array([(-X,edge),(X,edge),(X,land+.1),(-X,land+.1)]); g.add(np.c_[Q,np.zeros(4)],[[0,1,2,3]],[Q*(1.12,.68)],I['greybrick'])
    for i in range(1,n): z=-r*i; box(g,(0,-(i-.5)*d,z-.30),(w,d+.03,.60),0,m); box(g,(0,-(i-1)*d-.006,z+.006),(w,.014,.012),0,I['dark'])
    for s in(-1,1): extrude(g,np.array([(edge,.01),(edge,-h-down),(-run-.10,-h-down),(-run-.10,-h+.10),(-run+.02,-h+r+rise-.02),(-.02,rise),(.10,.0)]),.30,m,T=frame((s*(w/2+.15),0,0),(0,1,0),(-1,0,0),(0,0,1)))
    return S,None,[pt('gyedan',0,-run*.5,-h*.5)]
def sungdeok():
    """name board of the shrine, white characters on black, read from right to left"""
    import clinic
    clinic.WORDS['sungdeok']=('sung','deok','jeon'); clinic.INK.update(sung=((.5,1,.5,.77),(.26,.93,.26,.77),(.74,.93,.74,.77),(.26,.77,.74,.77),(.5,.73,.5,.66),(.12,.65,.88,.65),(.12,.65,.10,.55),(.88,.65,.90,.55),(.30,.51,.70,.51),(.14,.37,.86,.37),(.5,.37,.5,.02),(.30,.26,.16,.08),(.70,.26,.84,.08)),
     deok=((.26,1,.08,.80),(.28,.78,.06,.54),(.19,.62,.19,.02),(.40,.90,.96,.90),(.68,1,.68,.78),(.42,.76,.94,.76),(.42,.76,.42,.58),(.94,.76,.94,.58),(.42,.58,.94,.58),(.59,.76,.59,.58),(.77,.76,.77,.58),(.40,.48,.96,.48),(.42,.32,.36,.12),(.54,.36,.58,.06),(.58,.06,.84,.06),(.84,.06,.86,.18),(.70,.36,.74,.24),(.88,.34,.96,.20)))
    return clinic.nameplate('sungdeok',w=1.75,h=.62,ink='white')
MAKE=dict(grounds=grounds,lecterns=lecterns,wedges=wedges,sungdeok=sungdeok,low_steps=low_steps,umbrellapines=umbrellapines,whorldoors=whorldoors,studwall=studwall,tablet=tablet)
