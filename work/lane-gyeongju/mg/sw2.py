import sys,re; sys.path.insert(0,'.')
def ed(p,R):
    s=open(p).read()
    for a,b in R: assert s.count(a)==1,(p,s.count(a),a[:90]); s=s.replace(a,b)
    open(p,'w').write(s)
D='../../src/pages/place/tour3d/diorama/'
ed('parts.py',[("'ledline','stepgrate']","'ledline','stepgrate','greypaver']")])
ed('pack.py',[("'bogwood','stepgrate'}","'bogwood','stepgrate','greypaver'}")])
ed(D+'palette.ts',[("ledline: 24, stepgrate: 24,","ledline: 24, stepgrate: 24, greypaver: 17,"),("ledline: 4, stepgrate: 5,","ledline: 4, stepgrate: 5, greypaver: 2,"),("zincsteel: [172, 176, 178]","zincsteel: [150, 154, 157]"),("stepgrate: [150, 153, 154],","stepgrate: [128, 131, 133], greypaver: [212, 213, 214],")])
s=open('sights.py').read(); i=s.index('def spacewalk('); j=s.index('def coaster('); f=s[i:j]
for a,b in [
 ("foot=np.array([(1.7,9.6,0),(5.25,9.4,1.),(9.,10.2,2.75),(12.65,11.5,4.5),(16.2,13.1,6.3),(19.0,14.2,7.86)]); u=np.r_[0,np.cumsum(np.linalg.norm(np.diff(foot[:,:2],axis=0),axis=1))]; ga=CubicSpline(u,foot);",
  "foot=np.array([(1.2,9.5,.75),(2.6,9.85,2.2),(4.2,10.3,3.6),(6.1,10.8,4.75),(8.4,11.4,5.75),(11.,12.1,6.55),(13.8,12.8,7.2),(16.6,13.6,7.6),(19.0,14.2,7.86)]); u=np.r_[0,np.cumsum(np.linalg.norm(np.diff(foot,axis=0),axis=1))]; ga=CubicSpline(u,foot);"),
 ("m=46; L_=","m=64; L_="),("[1.12,.92,.86]","[1.30,1.12,.84]"),
 ("plain_box(g,(0,0,-.02),(.42,2*w[i,0],.035)","plain_box(g,(0,0,-.02),(.30,2*w[i,0],.035)"),
 ("np.interp(L_,[0,1.2,u[-1]],[.10,.42,.42])","np.interp(L_,[0,1.2,u[-1]],[.10,.40,.40])"),
 ("[v[[0,3,2,1]][:,1:],v[:,1:]],I['zincsteel'],.5)","[v[[0,3,2,1]][:,1:],v[:,1:]],I['steel'],.5)"),
 ("[v[:,[0,2]],v[::-1][:,[0,2]]],I['zincsteel'],.5)","[v[:,[0,2]],v[::-1][:,[0,2]]],I['steel'],.5)")]:
    assert f.count(a)==1,(f.count(a),a[:80]); f=f.replace(a,b)
f+='''def skygarden(ground,paths=(),holes=(),seats=(),mound=None,shrubs=(),shelter=None,z0=-66.,cell=12.,seed=5):
    """lawn round a sculpture on a hilltop: walks of grey paving blocks laid on the ground that is drawn, curved granite seats that hold the lawn up in steps, a grass mound, clipped shrubs in rings of stone and a flat roofed shelter.
    ground: heights at the corners of the drawn triangles from (z0, z0) on, one list for each step to the east. seats: lines, the lower lawn to their right. mound, shelter: [x, y, length, width, turn in degrees, height]"""
    from shapely.geometry import Polygon,LineString; from shapely.ops import unary_union
    S=H.Scene(); g=S.g('b'); r=np.random.default_rng(seed); G=np.asarray(ground,float); n=len(G)
    def at(v):
        v=np.atleast_2d(np.asarray(v,float)); p=(v[:,:2]-z0)/cell; i=p.astype(int).clip(0,n-2); u,w=(p-i).T; a,b,c,d=G[i[:,0],i[:,1]],G[i[:,0]+1,i[:,1]],G[i[:,0]+1,i[:,1]+1],G[i[:,0],i[:,1]+1]; return np.where(u>=w,a+u*(b-a)+w*(c-b),a+u*(c-d)+w*(d-a))
    U=unary_union([Polygon(q).buffer(0) for q in paths]).buffer(.6).buffer(-.6).difference(unary_union([Polygon(q).buffer(0) for q in holes])).simplify(.04)
    for i in range(n-1):
        for j in range(n-1):
            q=[(z0+cell*(i+a),z0+cell*(j+b)) for a,b in((0,0),(1,0),(1,1),(0,1))]
            for k in((0,1,2),(0,2,3)):
                P=Polygon([q[t] for t in k]).intersection(U)
                for v in getattr(P,'geoms',[P]):
                    if v.geom_type!='Polygon' or v.area<.02: continue
                    E,F=np.array(v.exterior.coords)[:-1],[np.array(h.coords)[:-1] for h in v.interiors]; t,V=tri(E,F); V=np.asarray(V,float)[:,:2]; t=[[int(a) for a in (f if np.cross(V[f[1]]-V[f[0]],V[f[2]]-V[f[0]])>0 else f[::-1])] for f in t]; g.add(np.c_[V,at(V)+.06],t,[[(V[a][0]*.5+.01,V[a][1]*.25+.01) for a in f] for f in t],I['greypaver'],.5)
    for v in getattr(U,'geoms',[U]):
        for q in(v.exterior,*v.interiors): C,_,_=run(np.array(q.coords),1.5); z=at(C); g_=np.stack([np.c_[C[:,:2],z+.06],np.c_[C[:,:2],z-.2]],1); c=np.gradient(C,axis=0); face(g,g_,'granite',np.c_[c[:-1,1],-c[:-1,0],np.zeros(len(C)-1)][:,None]*(1 if q.is_ccw else -1))
    for q,h in seats:
        C,d,N=run(smooth_line(q),.8); z=gaussian_filter1d(at(C),3)*0+at(C).mean()+h; W=.42; top=np.c_[C[:,:2],z]; a,b=top+N*0,top-N*W; b=b*[1,1,1]
        face(g,np.stack([a,b],1),'granite',uv=np.stack(np.meshgrid(np.arange(len(C))*.8,[0,W],indexing='ij'),-1)); face(g,np.stack([b,b-UP*1.1],1),'granite',-N[:-1,None],uv=np.stack(np.meshgrid(np.arange(len(C))*.8,[1,2.1],indexing='ij'),-1)); [face(g,np.stack([p[[0,0]],p[[1,1]]],1)[:0+2] if 0 else np.array([[p[0],p[1]],[p[0]-UP*1.1,p[1]-UP*1.1]]),'granite',s*d[k]) for k,s in((0,-1),(-1,1)) for p in[(a[k],b[k])]]
        w=np.array([0,1.,2.2,3.6]); f=lambda t:1-t*t*(3-2*t); e=np.minimum(np.arange(len(C)),np.arange(len(C))[::-1])*.8; e=np.clip(e/2.2,0,1); e=e*e*(3-2*e); B=np.stack([np.c_[C[:,:2]+N[:,:2]*k,at(C+N*k)*(1-f(k/3.6))+(z-.03)*f(k/3.6)-.05*(k/3.6)] for k in w],1); face(g,B,'ground',smooth=True)
    if mound:
        x,y,a,b,t,h=mound; t=np.radians(t); k=np.arange(28)/28*2*np.pi; R_=np.array([(1.,-.05),(.86,.42),(.6,.80),(.3,.97),(.0,1.)]); X=[np.c_[x+np.cos(k)*np.cos(t)*a/2*q-np.sin(k)*np.sin(t)*b/2*q,y+np.cos(k)*np.sin(t)*a/2*q+np.sin(k)*np.cos(t)*b/2*q] for q,_ in R_]; B=np.stack([np.c_[c,at(c)+h*u] for c,(_,u) in zip(X,R_)],0); B=np.concatenate([B,B[:,:1]],1); face(g,B,'ground',smooth=True)
    for x,y,s in shrubs:
        z=float(at((x,y))[0]); lathe(g,[(.62,z),(.62,z+.16),(.50,z+.16),(.50,z+.10)],14,I['granite'],c=(x,y,0),cap=False); lathe(g,[(.5,z+.1),(.01,z+.11)],14,I['bark'],c=(x,y,0),cap=False); [tuft(g,np.array([x,y,z+.55*s])+v/np.linalg.norm(v)*r.uniform(.12,.36)*s*[1,1,1.1],.26*s,'leaf2',r) for v in r.normal(size=(34,3))]
    if shelter:
        x,y,a,b,t,h=shelter; z=float(at((x,y))[0]); W=T((x,y,z),rz=np.radians(t)); box(g,(0,0,h),(a,b,.22),.01,I['blackmetal'],T=W); box(g,(0,0,h-.16),(a-.3,b-.3,.10),.0,I['timber'],T=W); [box(g,(u*(a/2-.35),v*(b/2-.3),h/2),(.14,.14,h),0,I['blackmetal'],T=W) for u in(-1,-.33,.33,1) for v in(-1,1)]; [box(g,(u*a*.25,v*b*.12,.44),(a*.34,.45,.07),.0,I['timber'],T=W) for u in(-1,1) for v in(-1,1)]; [box(g,(u*a*.25+k*a*.13,v*b*.12,.2),(.08,.36,.42),.0,I['blackmetal'],T=W) for u in(-1,1) for v in(-1,1) for k in(-1,1)]
    return S,None,[]
def smooth_line(q,k=6):
    """a line drawn with a few points made into a curve"""
    from scipy.interpolate import CubicSpline
    q=np.asarray(q,float); u=np.r_[0,np.cumsum(np.linalg.norm(np.diff(q,axis=0),axis=1))]; return CubicSpline(u,q)(np.linspace(0,u[-1],k*len(q)))
'''
f=f.replace("; [face(g,np.stack([p[[0,0]],p[[1,1]]],1)[:0+2] if 0 else np.array([[p[0],p[1]],[p[0]-UP*1.1,p[1]-UP*1.1]]),'granite',s*d[k]) for k,s in((0,-1),(-1,1)) for p in[(a[k],b[k])]]","; [face(g,np.array([[a[k],b[k]],[a[k]-UP*1.1,b[k]-UP*1.1]]),'granite',s*d[k]) for k,s in((0,-1),(-1,1))]")
f=f.replace("z=gaussian_filter1d(at(C),3)*0+at(C).mean()+h; W=.42; top=np.c_[C[:,:2],z]; a,b=top+N*0,top-N*W; b=b*[1,1,1]","z=np.full(len(C),at(C).mean()+h); W=.42; a=np.c_[C[:,:2],z]; b=a-N*W").replace(" e=np.minimum(np.arange(len(C)),np.arange(len(C))[::-1])*.8; e=np.clip(e/2.2,0,1); e=e*e*(3-2*e);","")
open('sights.py','w').write(s[:i]+f+s[j:])
