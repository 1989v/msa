"""Imjingak: what stands along the railway that ends at the river. The shelter over the shot-up locomotive, the timber footbridge, the walk out on the piers of the lost bridge, the altar, the wire fence with its ribbons and the buildings round them.
Makers follow landmarks.py: local axes front = -Y, x right, z up, metres, returning (far, near, parts)."""
import numpy as np, hanok as H
from kit import *
from parts import I
from sights import rod
from garden import curve, unit, sides
from masonry import poly, quad, bump, frame_y
from steam import tube, turned, bar, seat, small, plate_x, plate_y, lap
pt=lambda k,x,y,z,n=(0,-1.,0):(k,np.array([x,y,z],float),np.asarray(n,float))
E4=np.eye(4)
def lib(S,n,make):
    if n not in S.lib: m=M(); make(m); S.lib[n]=('m',m)
def both(f):
    """run a maker for the distant and the near version"""
    out=[]
    for lite in(True,False): S=H.Scene(); f(S,S.g('b'),lite); out.append(S)
    return out
def isec(g,a,b,h0,h1,w,mat,web=.02,fl=.03):
    """rolled girder from a to b under the line a-b, h0 and h1 deep at its ends, w wide"""
    a,b=np.asarray(a,float),np.asarray(b,float); d=b-a; L=np.linalg.norm(d); d/=L; s=unit(np.cross(d,(0,0,1.) if abs(d[2])<.95 else (0,1.,0))); u=np.cross(s,d); u=u if u[2]>=0 or abs(d[2])>.95 else -u
    def beam(p,q,wd,t):
        V=[]; 
        for c in(p,q): V+=[c-s*wd/2-u*t/2,c+s*wd/2-u*t/2,c+s*wd/2+u*t/2,c-s*wd/2+u*t/2]
        F=[[0,1,2,3],[7,6,5,4],[0,4,5,1],[1,5,6,2],[2,6,7,3],[3,7,4,0]]; V=np.array(V); c=V.mean(0); F=[f if np.dot(np.cross(V[f[1]]-V[f[0]],V[f[2]]-V[f[0]]),V[f].mean(0)-c)>0 else f[::-1] for f in F]; g.add(V,F,None,I[mat],.5)
    beam(a-u*fl/2,b-u*fl/2,w,fl); beam(a-u*(h0-fl/2),b-u*(h1-fl/2),w,fl); V=np.array([a-u*fl,b-u*fl,b-u*(h1-fl),a-u*(h0-fl)]); [g.add(V+s*e*web/2,[[0,1,2,3] if np.dot(np.cross(V[1]-V[0],V[2]-V[0]),s*e)>0 else [3,2,1,0]],None,I[mat],.45) for e in(-1,1)]
def boards(S,g,q,z,lite,w=.14,mat='walkwood',along=0,t=.04,gap=.008):
    """boarded floor over the rectangle q=(x0,x1,y0,y1); along=0 lays the boards along X"""
    x0,x1,y0,y1=q
    if lite: box(g,((x0+x1)/2,(y0+y1)/2,z-t/2),(x1-x0,y1-y0,t),0,I[mat],.5); return
    a,b=(y0,y1) if along==0 else (x0,x1); n=max(1,int(round((b-a)/w))); e=(b-a)/n; r=np.random.default_rng(int(abs(x0*7+y0*13))%997)
    for i in range(n): c=a+(i+.5)*e; box(g,((x0+x1)/2,c,z-t/2),(x1-x0,e-gap,t),0,I[mat],.3+.4*r.random()) if along==0 else box(g,(c,(y0+y1)/2,z-t/2),(e-gap,y1-y0,t),0,I[mat],.3+.4*r.random())
def woodrail(g,p,h=1.05,every=1.9,bars=(.30,.62,.94),mat='walkwood',w=.11,lite=False):
    """deck railing of square posts and flat bars along the points p (x, y, z of the floor)"""
    p=np.asarray(p,float)
    for a,b in zip(p[:-1],p[1:]):
        L=np.linalg.norm(b-a); n=max(1,int(round(L/every)))
        for i in range(n+1): c=a+(b-a)*i/n; box(g,c+[0,0,h/2],(w,w,h),0,I[mat],.5); lite or box(g,c+[0,0,h+.012],(w+.03,w+.03,.024),0,I[mat],.4)
        for k in bars: bar(g,a+[0,0,k],b+[0,0,k],.035,.075,mat)
# ---------------------------------------------------------------- the shelter
def engineshed(l=21.,long_=8.0,short=3.9,valley=6.0,tip=7.35,low=6.95,col=-2.6,posts=(-8.1,-2.7,2.7,8.1)):
    """gull-wing roof of milky sheets on a single row of steel posts, the bed with the rails the locomotive stands on, tubular guards along it and the boarded walk beside it. z=0 the top of the rails"""
    C='brownsteel'
    def make(S,g,lite):
        xl,xs=col+long_,col-short; y0,y1=-l/2,l/2; zl=lambda x:valley+(tip-valley)*(x-col)/long_ if x>=col else valley+(low-valley)*(col-x)/short
        for xa,xb in((col,xl),(col,xs)):
            n=2 if lite else 9; X=np.linspace(xa,xb,n); P=np.array([[(x,y,zl(x)+.10) for y in(y0,y1)] for x in X]); f=xb<xa
            grid(S.g('clear'),P,I['milkroof'],smooth=False,rnd=.5,flip=f)
            m=max(2,int(round(abs(xb-xa)/1.0))); XP=np.linspace(xa,xb,m+1)[1:-1]; [box(g,(x,0,zl(x)-.02),(.09,l-.1,.17),0,I[C],.45) for x in XP]
            for y in posts: isec(g,(xa,y,zl(xa)-.10),(xb,y,zl(xb)-.10),.56,.26,.20,C)
            for y in(y0,y1): a,b=np.array((xa,y,zl(xa)+.05)),np.array((xb,y,zl(xb)+.05)); bar(g,a,b,.09,.34,C,.5)
            box(g,(xb,0,zl(xb)+.05),(.09,l+.09,.34),0,I[C],.5)
            if not lite: [box(g,((xa+xb)/2,y,zl((xa+xb)/2)+.115),(.001,.001,.001),0,I[C],.5) for y in()]; [bar(g,(xa,y,zl(xa)+.125),(xb,y,zl(xb)+.125),.05,.03,C,.5) for y in np.linspace(y0,y1,12)[1:-1]]
        box(g,(col,0,valley+.06),(.34,l,.10),0,I[C],.4)
        for y in posts:
            [box(g,(col+e*.20,y,(valley-.45)/2-.05),(.03,.34,valley-.45),0,I[C],.55) for e in(-1,1)]; box(g,(col,y,(valley-.45)/2-.05),(.40,.03,valley-.45),0,I[C],.45); box(g,(col,y,.0),(.62,.56,.05),0,I[C],.5)
            isec(g,(col+.2,y,3.95),(col+2.5,y,zl(col+2.5)-.55),.24,.24,.18,C); isec(g,(col-.2,y,4.35),(col-1.6,y,zl(col-1.6)-.5),.20,.20,.16,C)
        # bed and rails
        for x in(-1.80,1.95): box(g,(x,0,-.35),(.18,19.2,.74),0,I['concrete'],.5)
        for y in(-9.52,9.52): box(g,(.075,y,-.35),(3.93,.18,.74),0,I['concrete'],.5)
        box(g,(.075,0,-.30),(3.6,18.9,.30),0,I['railstone'],.5)
        for x in(-.72,.72): box(g,(x,0,-.02),(.072,18.7,.045),0,I['rustiron'],.6); box(g,(x,0,-.085),(.02,18.7,.09),0,I['rustiron'],.4); box(g,(x,0,-.135),(.13,18.7,.018),0,I['rustiron'],.5)
        for y in np.arange(-9.1,9.2,.82): box(g,(0,y,-.165),(2.75,.20,.05),0,I['rustiron'],.35); lite or box(g,(0,y,-.20),(2.75,.03,.05),0,I['rustiron'],.3)
        if not lite:
            r=np.random.default_rng(3)
            def stone(m): V=np.array([(-1,-.7,-.5),(.8,-.9,-.5),(1,.6,-.5),(-.7,.9,-.5),(-.5,-.5,.6),(.6,-.4,.5),(.4,.6,.7),(-.6,.5,.5)]); m.add(V,[[0,1,5,4],[1,2,6,5],[2,3,7,6],[3,0,4,7],[4,5,6,7]],None,I['railstone'],.6)
            lib(S,'ballast',stone); S.put('ballast',[T((r.uniform(-1.65,1.8),r.uniform(-9.3,9.3),-.14),rz=r.uniform(0,6),rx=r.uniform(-.5,.5),ry=r.uniform(-.5,.5),s=r.uniform(.022,.042)) for _ in range(2600)])
        for x in(-1.80,1.95):
            Y=np.linspace(-9.4,9.4,15); [box(g,(x,y,.50),(.05,.06,1.0),0,I['zincsteel'],.5) for y in Y]; tube(g,[(x,-9.5,1.03),(x,9.5,1.03)],.028,'zincsteel',5 if lite else 8)
            if not lite: [[box(g,(x,(a+b)/2,z),(.012,b-a-.14,.012),0,I['greenglass'],.6) for z in(.12,.93)]+[box(g,(x,y,.52),(.012,.012,.80),0,I['greenglass'],.6) for y in(a+.07,b-.07)]+[box(g,(x,y,z),(.035,.07,.05),0,I['zincsteel'],.5) for y in(a+.05,b-.05) for z in(.28,.78)] for a,b in zip(Y[:-1],Y[1:])]
        # the walk on the side of the posts and behind the locomotive, with its rail and steps
        boards(S,g,(-6.9,-1.92,-10.4,12.6),-.03,lite,.145,along=1); boards(S,g,(-1.92,3.1,9.64,12.6),-.03,lite,.145,along=1); box(g,(-4.4,1.1,-.42),(4.9,22.9,.70),0,I['umber'],.3); box(g,(.6,11.1,-.42),(4.9,2.9,.70),0,I['umber'],.3)
        woodrail(g,[(-6.8,-10.3,-.03),(-6.8,8.6,-.03)],lite=lite); woodrail(g,[(3.0,9.8,-.03),(3.0,12.5,-.03)],lite=lite)
        for i in range(3): box(g,(-.4,12.75+.32*i,-.16-.15*i),(6.8,.34,.05),0,I['walkwood'],.5); box(g,(-.4,12.62+.32*i,-.26-.15*i),(6.8,.03,.16),0,I['umber'],.4)
        # boards that tell the story
        for x,y,a in((-2.35,9.9,0.),(3.4,-6.2,1.57),(2.75,-9.9,.3)): W=T((x,y,-.05 if x<3 else -.6),rz=a); box(g,(0,0,.62),(.10,.10,1.2),0,I['blackmetal'],T=W); box(g,(0,0,0),(.86,.05,.60),0,I['blackmetal'],T=W@T((0,-.05,1.22),rx=-.7)); box(g,(0,-.032,0),(.78,.004,.52),0,I['white'],.5,T=W@T((0,-.05,1.22),rx=-.7))
    a,b=both(make); return a,b,[pt('gullroof',col+long_,-2.,tip-.1,(1,0,0))]
# ---------------------------------------------------------------- wire
def ribbonfence(line,h=2.6,every=2.6,lean=.62,coils=2,cloth=1.,seed=2,ends=()):
    """frontier fence along line (x, y, z of the ground): dark net on posts whose arms lean outwards and carry coils of barbed wire; visitors tie strips of cloth to it. cloth: share of its length that is covered"""
    q=np.asarray(line,float)
    def make(S,g,lite):
        r=np.random.default_rng(seed); s=0.
        for a,b in zip(q[:-1],q[1:]):
            d=b-a; L=np.linalg.norm(d); n=max(1,int(round(L/every))); u=d/L; o=unit(np.array([-u[1],u[0],0.])); K=[a+d*i/n for i in range(n+1)]
            for c in K: box(g,c+[0,0,h/2],(.07,.07,h),0,I['postdark'],.5); [bar(g,c+[0,0,h],c+o*e*lean*.62+[0,0,h+lean],.035,.05,'postdark') for e in(-1,1)]
            for k in(.12,h*.5,h-.04): bar(g,a+[0,0,k],b+[0,0,k],.045,.05,'postdark')
            for e in(-1,1): V=np.array([a+o*e*.03+[0,0,.12],b+o*e*.03+[0,0,.12],b+o*e*.03+[0,0,h-.04],a+o*e*.03+[0,0,h-.04]]); g.add(V,[[0,1,2,3][::-e]],[[(0,0),(L,0),(L,h-.16),(0,h-.16)][::-e]],I['netting'],.5)
            for t in np.arange(0,L,2.2):
                if r.random()>cloth: continue
                m=min(2.2,L-t); z0=r.uniform(.25,1.1); z1=h-r.uniform(.0,.5)
                for e in(-1,1):
                    for off in((.06,) if lite else (.06,.11,.16)): p,w=a+u*t+o*e*(off+.03*r.random()),a+u*(t+m)+o*e*(off+.03*r.random()); w0=r.uniform(0,9); V=np.array([p+[0,0,z0],w+[0,0,z0],w+[0,0,z1],p+[0,0,z1]]); g.add(V,[[0,1,2,3][::-e]],[[(w0,z0),(w0+m,z0),(w0+m,z1),(w0,z1)][::-e]],I['ribbons'],r.random())
            if not lite:
                for j,(e,zz,rad) in enumerate(((0.,h+.44,.34),(1.,h+.40,.26),(-1.,h+.40,.26))[:1+coils]):
                    m=int(L/.40); t=np.linspace(0,2*np.pi*m,m*11); P=a+u*(np.linspace(0,L,len(t))[:,None])+o*(np.cos(t)*rad+e*.42)[:,None]+np.array([0,0,1.])*(np.sin(t)*rad+zz)[:,None]
                    for c0 in range(0,len(P)-1,90): tube(g,P[c0:c0+91],.0045,'postdark',3,cap=False)
            s+=L
    a,b=both(make); m=q[len(q)//2]; return a,b,[pt('ribbon',*(m+[0,0,1.4]),(0,-1.,0))]
# ---------------------------------------------------------------- the footbridge
LAND=np.array([(124.4,40.0),(125.0,40.5),(126.0,41.1),(126.9,41.7),(128.1,41.4),(128.0,42.0),(129.0,42.1),(129.8,42.8),(130.6,42.4),(129.8,41.6),(129.7,40.9),(128.4,40.2),(127.5,39.6),(127.5,39.2),(128.3,38.6),(129.0,37.7),(129.4,37.0),(129.5,36.0),(129.2,35.2),(128.4,34.9),(127.6,34.7),(126.6,34.4),(126.3,34.8),(126.5,35.5),(126.6,36.2),(126.2,36.8),(126.8,37.2),(126.6,37.7),(125.7,37.8),(124.9,38.0),(125.2,38.6),(125.3,39.4),(124.8,39.7)])
def cloth(g,W,w,h,kind,lite,seed=0):
    """flag hung flat on the plane y=0 of W, w by h: the peninsula in blue or the national flag"""
    n=2 if lite else 9; u=np.linspace(-.5,.5,n); wob=lambda x,z:-.02-.018*np.sin(x*7+seed)*(1-z/h)-.012*np.sin(z*9+seed*2); P=np.array([[(x*w,wob(x*w,z),z) for z in np.linspace(0,h,n)] for x in u]); grid(g,P@W[:3,:3].T+W[:3,3],I['wallwhite'],smooth=True,rnd=.6,flip=False)
    if kind=='land': q=(LAND-[127.5,38.6])*[.79,1]/9.0; q=q*h; poly(g,W,q+[0,h*.5],-.055,'skypaint' if seed%2 else 'blue',.5); a=np.linspace(0,2*np.pi,9)[:-1]; poly(g,W,np.c_[np.cos(a)*.035*h-.09*h,np.sin(a)*.022*h+h*(.5-.585)],-.055,'skypaint' if seed%2 else 'blue',.5)
    else: from oldstreet import taegeuk; k=w/h; taegeuk(g,lambda a,b,s:np.c_[(np.asarray(a)-.5)*w,np.full(np.shape(a),-.055 if s<0 else -.054),np.asarray(b)*h]@W[:3,:3].T+W[:3,3],k)
def postrail(S,g,a,b,lite,h=1.12,every=2.05,mat='trestle'):
    """timber parapet: square posts with a cap and a foot, two bars at the top and square balusters under them"""
    a,b=np.asarray(a,float),np.asarray(b,float); L=np.linalg.norm(b-a); d=(b-a)/L; W=frame(a,d,(-d[1],d[0],0),(0,0,1.)); n=int(round(L/every)); e=L/n
    def post(m): box(m,(0,0,h/2),(.17,.17,h),0,I[mat],.5); box(m,(0,0,h+.02),(.21,.21,.05),0,I[mat],.42); box(m,(0,0,h+.06),(.15,.15,.04),0,I[mat],.5); box(m,(0,0,.06),(.25,.25,.12),0,I[mat],.45)
    def bay(m):
        for z,q in((h-.10,.085),(h-.31,.07),(.15,.08)): box(m,(0,0,z),(e-.16,.07,q),0,I[mat],.5)
        for i in range(1 if not lite else 0,10 if not lite else 0): box(m,((i/10-.5)*(e-.16),0,(h-.16)/2),(.055,.045,h-.46),0,I[mat],.45)
        box(m,(0,0,h-.205),(.09,.06,.14),0,I[mat],.5)
    lib(S,f'post{int(h*100)}',post); lib(S,f'bay{int(h*100)}{int(e*1000)}',bay); S.put(f'post{int(h*100)}',[W@T((i*e,0,0)) for i in range(n+1)]); S.put(f'bay{int(h*100)}{int(e*1000)}',[W@T(((i+.5)*e,0,0)) for i in range(n)])
def freedombridge(l=81.,w=4.9,ground=((-41,-1.5),(-34,-4.4),(-28,-5.3),(28,-5.3),(35,-3.6),(41,-1.2)),bay=4.5):
    """timber trestle bridge along X, its deck at z=0: legs in rows of five with battered outer ones, braced crosswise and along, stringers, boards laid lengthwise, a parapet on either side; its far end (-X) is shut by a fence hung with flags and strips of cloth. ground: [x, height] of the bed under it"""
    G=np.array(ground,float); at=lambda x:np.interp(x,G[:,0],G[:,1]); K='trestle'
    def make(S,g,lite):
        r=np.random.default_rng(4); n=int(round(l/bay)); X=np.linspace(-l/2,l/2,n+1)
        for y in np.linspace(-w/2+.35,w/2-.35,6): box(g,(0,y,-.27),(l,.16,.36),0,I[K],.35+.3*r.random())
        for x in X:
            z0=at(x)-.3; z1=-.45; box(g,(x,0,z1-.15),(.30,w+.5,.30),0,I[K],.5)
            if z1-z0<1.: box(g,(x,0,(z0+z1)/2),(.8,w+.2,z1-z0),0,I['oldgranite'],.5); continue
            legs=[(y,y*(1+.10*(z1-z0)/w)) for y in(-w*.42,-w*.21,0.,w*.21,w*.42)]
            for a,b in legs: rod(g,(x,b,z0),(x,a,z1-.28),.145,K,6 if lite else 10)
            box(g,(x,0,at(x)+.10),(.34,w*1.45,.30),0,I[K],.4); m=z1-z0
            for s in(-1,1): bar(g,(x+s*.20,-w*.47*s,z1-.4),(x+s*.20,w*.50*s,z0+.6),.06,.22,K,.55)
            if m>3.2: [box(g,(x+s*.20,0,z0+m*.52),(.07,w*1.12,.20),0,I[K],.5) for s in(-1,1)]
        for i,(a,b) in enumerate(zip(X[:-1],X[1:])):
            za,zb=at(a),at(b)
            if min(-za,-zb)<2.2: continue
            for s in(-1,1): y=s*w*.46; bar(g,(a,y,-.75),(b,y*1.06,zb+.6),.06,.20,K,.5) if i%2 else bar(g,(b,y,-.75),(a,y*1.06,za+.6),.06,.20,K,.5)
        m=17; e=w/m
        for j in range(m):
            y=(j+.5)*e-w/2; c=-l/2
            if lite: box(g,(0,y,-.04),(l,e-.005,.08),0,I['bridgeboard'],.3+.4*r.random()); continue
            while c<l/2-.01: q=min(l/2,c+r.uniform(2.6,4.6)); box(g,((c+q)/2,y,-.04),(q-c-.012,e-.014,.08),0,I['bridgeboard'],r.random()); c=q
        for s in(-1,1): box(g,(0,s*(w/2+.10),-.03),(l,.18,.14),0,I[K],.4); postrail(S,g,(-l/2,s*(w/2+.02),.02),(l/2,s*(w/2+.02),.02),lite)
        if not lite:
            def nail(m): a=np.arange(6)/6*2*np.pi; m.add(np.c_[np.cos(a)*.011,np.sin(a)*.011,np.full(6,.003)],[list(range(6))],None,I['dark'],.3)
            lib(S,'nail',nail); S.put('nail',[T((x+q,(j+.5)*e-w/2+p*e*.28,0)) for x in np.arange(-l/2+.6,l/2,1.5) for j in range(m) for p in(-1,1) for q in(0,)])
        # the shut end
        x=-l/2+1.4; W=frame((x,0,0),(0,1.,0),(-1.,0,0),(0,0,1.)); ribbon=ribbonfence([(x-.12,w/2+.9,0),(x-.12,-w/2-.9,0)],h=2.9,every=2.2,coils=0,cloth=1.,seed=5)[0 if lite else 1]
        for k,m in ribbon.m.items(): g.merge(m)
        for q,m,s,z in(('land',(1.5,1.0),0,1.75),('land',(1.25,1.65),1,1.05),('land',(1.05,1.55),2,1.15),('nation',(1.15,.78),3,1.95),('land',(1.55,1.02),4,.55),('land',(1.4,.95),5,.35)):
            y=(-.75,-2.05,.75,2.25,-.7,1.45)[s]; cloth(g,W@T((y,-.26,z)),*m,q,lite,s)
        for s in(-1,1): box(g,(l/2-.2,s*(w/2+.02),.75),(.42,.42,1.5),0,I[K],.5); box(g,(l/2-.2,s*(w/2+.02),1.53),(.54,.54,.08),0,I[K],.4)
    a,b=both(make); return a,b,[pt('trestle',l*.12,-w/2-.2,-2.2),pt('unityflag',-l/2+1.7,-.7,1.2,(1,0,0))]
# ---------------------------------------------------------------- the walk on the old piers
def oldpier(g,x,y,top,foot,lite,w=5.6,d=2.3,turn=0.,seed=0,shots=True):
    """pier of the bridge that was blown up: round-ended, battered, on a stepped foot, streaked and pitted"""
    r=np.random.default_rng(seed); n=5 if lite else 9; a=np.linspace(-np.pi/2,np.pi/2,n)
    def oval(w,d,z): k=(w-d)/2; q=np.r_[np.c_[k+np.cos(a)*d/2,np.sin(a)*d/2],np.c_[-k-np.cos(a)*d/2,-np.sin(a)*d/2]]; q=np.vstack([q,q[:1]]); return np.c_[q,np.full(len(q),z)]
    h=top-foot; W=T((x,y,foot),rz=turn); steps=[(w+2.2,d+1.7,0),(w+2.1,d+1.6,h*.16),(w+1.35,d+.95,h*.16),(w+1.2,d+.85,h*.30),(w+.62,d+.40,h*.30),(w+.02,d+.02,h-.55),(w+.42,d+.40,h-.55),(w+.42,d+.40,h-.03),(w+.36,d+.34,h)]
    P=np.array([oval(*s) for s in steps])
    for i in range(len(P)-1): grid(g,P[i:i+2]@W[:3,:3].T+W[:3,3],I['pierstone'],smooth=False,rnd=.35+.25*r.random(),flip=False)
    q=P[-1][:-1]@W[:3,:3].T+W[:3,3]; g.add(q,[list(range(len(q)))],None,I['pierstone'],.6)
    if shots and not lite:
        for _ in range(34): s=r.choice([-1,1]); u=r.uniform(-w*.42,w*.42); z=r.uniform(h*.34,h-.8); k=(z-h*.30)/(h*.70); y_=(d+.40+(.02-.40)*k)/2; c=np.array([u,s*(y_+.004),z]); t=np.arange(8)/8*2*np.pi; e=r.uniform(.05,.16)*(1+.3*np.sin(t*3+r.uniform(0,6))); V=np.c_[c[0]+np.cos(t)*e,np.full(8,c[1]),c[2]+np.sin(t)*e]; g.add(V@W[:3,:3].T+W[:3,3],[list(range(8))[::-s]],None,I['darkgranite'],.4)
def brokenpiers(at=((0,0),),top=0.,foot=-9.,turn=0.,falls=(0,)):
    """piers of the lost bridge standing alone, at: [along, across] of each, falls: how much lower the top of each is"""
    def make(S,g,lite): [oldpier(g,x,y,top-(falls[i%len(falls)]),foot,lite,turn=np.pi/2+turn,seed=i+3) for i,(x,y) in enumerate(at)]
    a,b=both(make); return a,b,[pt('oldpier',at[0][0],at[0][1]-3.,top-1.6)]
def skywalk(l=109.8,w=5.0,drop=7.6,approach=23.,low=-2.0,piers=(-46.,-25.6,-5.2,15.2,35.6),boxes=((-54,-48),(-40.5,-34.5),(-32,-23.5)),pane=(4.,13.)):
    """walk along X on the piers of the lost railway bridge: steps up at -X, frames of weathering steel like the cars of a train, a boarded deck with the rails let in, a pane of glass underfoot, nets along both sides and a white frame at the open end. z=0 the deck"""
    C='corten'
    def make(S,g,lite):
        r=np.random.default_rng(8); x0,x1=-l/2,l/2
        for p in piers: oldpier(g,p,0,-1.35,-drop-.5,lite,turn=np.pi/2,seed=int(p)%9)
        for y in(-1.75,-.6,.6,1.75): isec(g,(x0+.1,y,-.14),(x1-.1,y,-.14),1.05,1.05,.32,'postgrey',.03,.05)
        for x in np.arange(x0+1.,x1,4.4): box(g,(x,0,-.75),(.10,3.5,.75),0,I['postgrey'],.4)
        a=x0
        if lite: box(g,(0,0,-.06),(l,w,.12),0,I['agedgrey'],.5)
        else:
            for x in np.arange(x0+.07,x1,.15):
                if pane[0]<x<pane[1]: [box(g,(x,s*(w/2-.65),-.03),(.142,1.3,.05),0,I['agedgrey'],r.random()) for s in(-1,1)]
                else: box(g,(x,0,-.03),(.142,w,.05),0,I['agedgrey'],r.random())
        pm=(pane[0]+pane[1])/2; box(g,(pm,0,-.05),(pane[1]-pane[0],w-2.62,.05),0,I['aquaglass'],.5); [box(g,(x,0,-.02),(.08,w-2.6,.05),0,I['zincsteel'],.5) for x in np.linspace(pane[0],pane[1],5)]; [box(g,(pm,s*(w/2-1.31),-.02),(pane[1]-pane[0],.08,.05),0,I['zincsteel'],.5) for s in(-1,1)]
        for s in(-1,1): box(g,((x0+pane[0])/2,s*.72,.0),(pane[0]-x0,.09,.035),0,I['corten'],.4); box(g,((x1+pane[1])/2,s*.72,.0),(x1-pane[1],.09,.035),0,I['corten'],.4)
        inside=lambda x:any(a-.05<x<b+.05 for a,b in boxes)
        for s in(-1,1):
            y=s*(w/2-.08); X=[x for x in np.arange(x0+.2,x1-13.5,2.05)]
            for x in X: box(g,(x,y,1.15),(.09,.13,2.6),0,I['zincwhite'],.5); box(g,(x,y+s*.10,-.35),(.09,.12,.9),0,I['zincwhite'],.45)
            for z in(.10,1.10,2.05): box(g,((X[0]+X[-1])/2,y,z),(X[-1]-X[0],.05,.06),0,I['zincwhite'],.5)
            q=[(X[0],0,.08),(X[-1],0,.08),(X[-1],0,2.05),(X[0],0,2.05)]; L=X[-1]-X[0]; [g.add([(a_,y+e*.045,c) for a_,_,c in q],[[0,1,2,3][::e]],[[(0,0),(L,0),(L,2.),(0,2.)][::e]],I['whitenet'],.5) for e in(-1,1)]
            box(g,((X[0]+X[-1])/2,y,.30),(X[-1]-X[0],.07,.42),0,I['agedgrey'],.5)
        for i,(a,b) in enumerate(boxes):    # car-like frames
            h=3.35; o=w/2+.18
            for s in(-1,1):
                n=2 if b-a<7 else 3; e=(b-a)/n
                for z0,z1 in((-.1,.95),(2.45,h)): box(g,((a+b)/2,s*o,(z0+z1)/2),(b-a,.16,z1-z0),0,I[C],.5)
                for k in range(n+1): xx=a+k*e; box(g,(min(max(xx,a+.18),b-.18),s*o,1.7),(.36 if k in(0,n) else .5,.16,1.52),0,I[C],.45)
                for k in range(n):
                    c0,c1=a+k*e+(.36 if k==0 else .25),a+(k+1)*e-(.36 if k==n-1 else .25)
                    for z in np.arange(1.02,2.42,.14 if not lite else .28): box(g,(0,0,0),(c1-c0,.02,.12 if not lite else .22),0,I['zincwhite'],.5,T=T(((c0+c1)/2,s*o,z),rx=-s*.7))
            box(g,((a+b)/2,0,h+.09),(b-a+.1,2*o+.2,.18),0,I[C],.5); [box(g,(x,0,h-.2),(.16,2*o,.4),0,I[C],.5) for x in(a+.08,b-.08)]
            if not lite: [box(g,(x,0,h-.05),(.08,2*o,.12),0,I[C],.4) for x in np.linspace(a,b,6)[1:-1]]
        # white frame at the open end
        a,b=x1-13.6,x1-.1; H_=3.0
        for x in np.linspace(a,b,4 if lite else 6): [box(g,(x,s*(w/2-.05),H_/2),(.14,.14,H_),0,I['zincwhite'],.5) for s in(-1,1)]; box(g,(x,0,H_),(.14,w,.14),0,I['zincwhite'],.5)
        for s in(-1,1):
            for z in(.15,1.15,H_): box(g,((a+b)/2,s*(w/2-.05),z),(b-a,.09,.09),0,I['zincwhite'],.5)
            for x in np.arange(a+.3,b,.30 if not lite else .9): box(g,(x,s*(w/2-.05),.65),(.03,.03,.95),0,I['zincwhite'],.5)
        for y in np.linspace(-w/2,w/2,4): box(g,(x1-.08,y,.62),(.07,.09,1.3),0,I['zincsteel'],.5)
        box(g,(x1-.08,0,1.28),(.09,w,.06),0,I['zincsteel'],.5); box(g,(x1-.16,0,.70),(.03,2.7,.55),0,I['smokeglass'],.5)
        from cape import write
        lite or write(g,frame((x1-.18,0,.70),(0,1.,0),(1.,0,0),(0,0,1.)),'임진강 독개다리',lambda i:((i-3.5)*.31,0,0),.27,t=.13)
        # steps down to the walk beside the locomotive
        n=12; run=.31; rise=-low/n
        for i in range(n): box(g,(x0-(i+.5)*run,0,-(i+.5)*rise-.03),(run,2.9,.05),0,I['walkwood'],.5); box(g,(x0-i*run-.02,0,-(i+.5)*rise),(.03,2.9,rise),0,I['umber'],.4)
        xs=x0-n*run; [postslope(g,(x0,s*1.5,0),(xs,s*1.5,low),lite) for s in(-1,1)]; boards(S,g,(xs-approach,xs,-1.55,1.55),low,lite,.145); [woodrail(g,[(xs-approach,s*1.5,low),(xs,s*1.5,low)],lite=lite) for s in(-1,1)]
        for x in np.arange(xs-approach+.5,xs,2.6): [box(g,(x,s*1.3,low-1.4),(.14,.14,2.7),0,I['umber'],.4) for s in(-1,1)]; box(g,(x,0,low-.16),(.12,3.,.2),0,I['umber'],.4)
    a,b=both(make); return a,b,[pt('skywalk',-28,-w/2-.4,2.),pt('oldpier',piers[3],-3.,-3.)]
def postslope(g,a,b,lite,h=1.05,mat='walkwood'):
    a,b=np.asarray(a,float),np.asarray(b,float); n=3
    for i in range(n+1): c=a+(b-a)*i/n; box(g,c+[0,0,h/2],(.11,.11,h),0,I[mat],.5)
    for k in(.35,.68,.98): bar(g,a+[0,0,k],b+[0,0,k],.035,.075,mat)
# ---------------------------------------------------------------- the railway
def track(S,g,x0,x1,z,lite,bed=False):
    """single track along X, z the top of the rails"""
    for s in(-1,1): box(g,((x0+x1)/2,s*.755,z-.075),(x1-x0,.07,.15),0,I['rail'],.5); box(g,((x0+x1)/2,s*.755,z-.005),(x1-x0,.05,.012),0,I['steel'],.6)
    lib(S,'sleeper',lambda m:box(m,(0,0,0),(.24,2.5,.2),0,I['concrete' if bed else 'umber'],.5)); S.put('sleeper',[T((x,0,z-.25)) for x in np.arange(x0+.3,x1,.6)])
def railviaduct(l=183.,spans=10,drop=6.5):
    """plate girder viaduct of a single line along X, z=0 the top of the rails: broad round-ended piers, two riveted girders, walks with railings on brackets"""
    def make(S,g,lite):
        x0,x1=-l/2,l/2; e=l/spans; track(S,g,x0,x1,0,lite)
        for y in(-1.1,1.1): isec(g,(x0,y,-.35),(x1,y,-.35),1.75,1.75,.42,'postgrey',.03,.06)
        for x in np.arange(x0+e/2,x1,e/6 if not lite else e/2): box(g,(x,0,-1.2),(.12,2.1,1.2),0,I['postgrey'],.4); [box(g,(x,s*1.25,-1.2),(.10,.26,1.6),0,I['postgrey'],.45) for s in(-1,1)]
        for s in(-1,1):
            box(g,(0,s*2.35,-.30),(l,.95,.06),0,I['stepgrate'],.5); h=1.15
            for z in(.12,.62,h): box(g,(0,s*2.78,z-.27),(l,.05,.05),0,I['zincwhite'],.5)
            def stanchion(m): box(m,(0,0,h/2-.27),(.07,.07,h),0,I['zincwhite'],.5); bar(m,(0,-.1,-.32),(0,-1.4,-1.0),.06,.08,'postgrey')
            lib(S,'stanchion',stanchion); S.put('stanchion',[T((x,s*2.78,0),rz=0 if s>0 else np.pi) for x in np.arange(x0+.5,x1,2.0)])
        for i in range(spans+1): oldpier(g,x0+i*e,0,-2.16,-drop-.6,lite,w=5.4,d=2.5,turn=np.pi/2,seed=i,shots=False); [box(g,(x0+i*e+q,y,-2.12),(.5,.5,.10),0,I['postdark'],.4) for y in(-1.1,1.1) for q in(-.45,.45)]
    a,b=both(make); return a,b,[]
def railtruss(l=514.,spans=8,drop=11.,h=7.6,w=5.6):
    """white through trusses of the same line across the river: panels with crossing diagonals, laced on top, one broad pier under every joint"""
    def make(S,g,lite):
        C='zincwhite'; x0,x1=-l/2,l/2; e=l/spans; n=8; p=(e-.8)/n; z0,z1=-1.0,h-1.0
        def span(m):
            a=-e/2+.4
            for s in(-1,1):
                y=s*w/2; box(m,(0,y,z0),(e-.8,.40,.52),0,I[C],.5); box(m,(0,y,z1),(e-.8,.40,.48),0,I[C],.55)
                for i in range(n+1): box(m,(a+i*p,y,(z0+z1)/2),(.38 if i in(0,n) else .26,.32,z1-z0),0,I[C],.5)
                for i in range(n):
                    f=i%2==0; bar(m,(a+i*p,y,z0 if f else z1),(a+(i+1)*p,y,z1 if f else z0),.30,.30,C,.5); lite or bar(m,(a+i*p,y,z1 if f else z0),(a+(i+1)*p,y,z0 if f else z1),.14,.14,C,.45)
                    if not lite: box(m,(a+(i+.5)*p,y,(z0+z1)/2),(p,.12,.12),0,I[C],.5)
            for i in range(n+1): box(m,(a+i*p,0,z1),(.28,w,.34),0,I[C],.5); box(m,(a+i*p,0,z0-.05),(.34,w,.60),0,I[C],.45)
            for i in range(n): bar(m,(a+i*p,-w/2,z1),(a+(i+1)*p,w/2,z1),.16,.14,C); bar(m,(a+i*p,w/2,z1),(a+(i+1)*p,-w/2,z1),.16,.14,C)
            for y in(-.9,.9): box(m,(0,y,-.55),(e-.8,.26,.62),0,I['postgrey'],.45)
            for i in(0,n): [bar(m,(a+i*p,s*w/2,z1-1.4),(a+i*p,s*(w/2-1.5),z1-.1),.16,.16,C) for s in(-1,1)]
        lib(S,'span',span); S.put('span',[T((x0+(i+.5)*e,0,0)) for i in range(spans)]); track(S,g,x0,x1,0,lite)
        for i in range(spans+1): oldpier(g,x0+i*e,0,-1.62,-drop,lite,w=7.2,d=3.2,turn=np.pi/2,seed=i+20,shots=False)
    a,b=both(make); return a,b,[]
MAKE=dict(engineshed=engineshed,ribbonfence=ribbonfence,freedombridge=freedombridge,brokenpiers=brokenpiers,skywalk=skywalk,railviaduct=railviaduct,railtruss=railtruss)
