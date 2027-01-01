"""The fish pond of Cheongnamdae: water lilies, three floating fountains, a zigzag deck on concrete piers, and the wood of dawn redwoods with its plank walk on the far bank.
Outline, deck and fountains are read off the aerial view, heights off a photograph whose camera was solved from the same points; the south bank is an estimate.
World axes of the site turned by nothing: x east, y north, z=0 the water. `O`: the point the maker stands on. Makers return (far, near, parts)."""
import numpy as np, hanok as H
from kit import *
from parts import I
from masonry import poly,quad,pt
from cheongnam import frame,tuft,rod
from presidents import strip_,ease,bushes
from sights import branch,spray
O=np.array([-400.,-165.]); E_=np.eye(4)
RING=np.array([(-431.6,-121.4),(-425.2,-122.2),(-413.3,-127.3),(-396.,-134.9),(-385.2,-141.6),(-371.5,-148.6),(-357.,-158.),(-360.5,-170.),(-364.5,-180.),(-369.7,-189.1),(-376.2,-196.5),(-390.9,-197.5),(-405.7,-196.5),(-411.2,-194.6),(-422.3,-189.1),(-436.2,-184.5),(-444.3,-181.),(-444.3,-167.),(-441.2,-161.4),(-436.2,-139.2),(-434.2,-128.)])
for _ in range(2): RING=np.stack([RING*.78+np.roll(RING,-1,0)*.22,RING*.22+np.roll(RING,-1,0)*.78],1).reshape(-1,2)   # corners worn round
DECK=dict(upper=[(-444.5,-163.2),(-437.6,-165.4)],a=[(-435.2,-166.2),(-430.1,-175.7),(-425.1,-186.3),(-407.5,-190.9)],b=[(-435.2,-166.2),(-423.7,-168.9),(-421.4,-174.3),(-413.,-172.5),(-405.7,-176.6),(-405.3,-183.),(-407.5,-190.9),(-410.3,-196.)])
HALL=np.array([-375.1,-41.15]); N_=np.array([-.4115,-.9114])   # the presidents' hall and the way it looks: its promenade bounds the north bank
def inside(x,y,q=RING):
    a,b=q,np.roll(q,-1,0); x,y=np.asarray(x,float)[...,None],np.asarray(y,float)[...,None]; c=((a[:,1]>y)!=(b[:,1]>y))&(x<(b[:,0]-a[:,0])*(y-a[:,1])/(b[:,1]-a[:,1]+1e-12)+a[:,0]); return c.sum(-1)%2==1
def shore(x,y,q=RING):
    """distance to the water's edge, negative over the water"""
    a,b=q,np.roll(q,-1,0); p=np.stack(np.broadcast_arrays(np.asarray(x,float),np.asarray(y,float)),-1)[...,None,:]; d=b-a; t=np.clip(((p-a)*d).sum(-1)/(d*d).sum(-1),0,1); r=np.linalg.norm(p-a-d*t[...,None],axis=-1).min(-1); return np.where(inside(x,y,q),-r,r)
def sides(x,y):
    """share of the north, west, south and east bank at a point"""
    a=np.degrees(np.arctan2(np.asarray(y,float)+163,np.asarray(x,float)+403)); W=[]
    for lo,hi in((22,128),(128,203),(-157,-52),(-52,22)): m,h=(lo+hi)/2,(hi-lo)/2; W.append(np.clip((h-np.abs((a-m+180)%360-180)+7)/14,0,1))
    W=np.array(W); return W/W.sum(0)
def height(x,y):
    """ground of the banks above the water"""
    d=shore(x,y); e=np.maximum(d,0); p=lambda t:.6*np.clip(t,0,1)+.4*ease(t); w=sides(x,y); s=[.15+3.0*p(e/4.6),.15+2.45*p(e/3.2),.15+1.2*p(e/2.6)+.22*np.maximum(e-2.6,0),.15+3.2*p(e/7.5)+.10*np.maximum(e-7.5,0)]
    return np.where(d<0,np.maximum(d,-2.2)*.45+.15*np.clip(1+d,0,1),sum(a*b for a,b in zip(w,s)))
def ahead(x,y): return 60.8-((np.asarray(x,float)-HALL[0])*N_[0]+(np.asarray(y,float)-HALL[1])*N_[1])
def out_(step=1.5):
    """points along the water's edge, the way out from it, and how far out the banks are drawn"""
    q=np.r_[RING,RING[:1]]; l=np.r_[0,np.cumsum(np.linalg.norm(np.diff(q,axis=0),axis=1))]; u=np.linspace(0,l[-1],int(l[-1]/step)+1)[:-1]; P=np.c_[np.interp(u,l,q[:,0]),np.interp(u,l,q[:,1])]; k=max(1,int(round(4/step))); t=np.roll(P,-k,0)-np.roll(P,k,0); t/=np.linalg.norm(t,axis=1)[:,None]; n=np.c_[-t[:,1],t[:,0]]; n=n if area(RING)<0 else -n
    w=sides(*(P+n*3).T); D=w[0]*9+w[1]*8+w[2]*6.5+w[3]*44; f=n@N_*-1; r=ahead(*P.T); lim=np.where(f>.15,(-28.15-r)/np.maximum(f,.15),1e9); across=(P+n*lim[:,None]-HALL)@np.array([.9114,-.4115]); D=np.where((lim<14)&(across>-36)&(across<33),lim,D); D=np.where(n[:,0]<-.2,np.minimum(D,(P[:,0]+449.6)/np.maximum(-n[:,0],.2)),D); return P,n,np.maximum(D,1.5)
_o=out_(); RIM=_o[0]+_o[1]*_o[2][:,None]
def zone(x,y):
    """where the banks are drawn"""
    return inside(x,y,RIM)
# dawn redwoods
def redwood(lite,seed,bare=.22,tall=26.):
    """dawn redwood grown in a row: a straight trunk with a fluted foot, thin limbs that rise a little, a narrow crown of feathery twigs"""
    m=M(); R=np.random.default_rng(seed); z=np.array([-.3,.25,.9,2.2,6,11,16,21,24.6,26])[::3 if lite else 1]; z=np.where(z>1,z*tall/26,z) if tall<20 else np.minimum(z,tall); rr=np.interp(z,[-.3,.3,1.2,3,12,21,tall],[.30,.22,.175,.155,.105,.045,.010]); C=np.c_[np.sin(z*.21+seed)*.05,np.cos(z*.17+seed)*.05,z]
    if lite: [rod(m,p,q,r,'redwoodbark',4) for p,q,r in zip(C[:-1],C[1:],rr)]
    else: branch(m,C,rr,8,'redwoodbark',.16,seed)
    n=46 if lite else 118
    for i in range(n):
        t=bare+(1-bare)*((i+.5)/n)**.92; h=t*tall*.985; a=i*2.399+R.normal()*.3; full=np.clip((t-bare)/.16,.0,1); l=(2.55*(1-t)**.92+.10)*(.55+.45*full)*R.uniform(.80,1.14); o=np.array([np.cos(a),np.sin(a),0]); up=R.uniform(.55,1.0); p=np.array([0,0,h]); e=p+o*l+[0,0,l*up]
        lite or rod(m,p,e,.026*(1-t)+.007,'redwoodbark',3)
        for k in ((.42,.70,.98) if lite else (.24,.38,.52,.66,.80,.92,1.04)):
            if R.random()<.22+.70*full: c=p+(e-p)*k; spray(m,c+R.normal(size=3)*[.10,.10,.08],o*(1 if R.random()<.6 else .3)+R.normal(size=3)*[.6,.6,.05],(.52 if lite else .33)*R.uniform(.75,1.25)*(1-.45*t),R,'redwoodtwig',.50)
    return m
ROW=np.array([-.35,-.937]); OUT=np.array([.937,-.35]); FIRST=np.array([-348.5,-162.5])
def grove(S,g,lite,R):
    """rows of redwoods either side of a plank walk with resting platforms"""
    for v in range(3): S.lib[f'redwood{v}']=('works',redwood(lite,v+2,(.20,.27,.24)[v]))
    G=lambda q:float(height(*q)); at=lambda u,v:FIRST+ROW*u+OUT*v; L=lambda q,z:(q[0]-O[0],q[1]-O[1],z)
    for j,v in enumerate((0,3.3,10.8,14.1,17.4,20.7,24.,27.3,30.6)):
        for i in range(15):
            if R.random()<.04: continue
            q=at(i*3.1+(j%2)*.3,v)+R.normal(size=2)*.16; k=R.uniform(.90,1.05); S.put(f'redwood{R.integers(3)}',[T(L(q,G(q)),rz=R.uniform(0,6.28),s=(k,k,k*R.uniform(.96,1.04)))])
    U=np.arange(-6.,53.,4. if lite else 2.); V_=np.r_[-3.,-1.,np.arange(1.,34.,4. if lite else 2.),35.]; q=np.array([[at(u,w)+R.normal(size=2)*(.35 if 0<i<len(V_)-1 else .7) for i,w in enumerate(V_)] for u in U]); grid(g,np.stack([np.array([[L(p,G(p)+(-.12 if j in(0,len(V_)-1) or i in(0,len(U)-1) else .07)) for j,p in enumerate(r)] for i,r in enumerate(q)])],0)[0],I['needlefloor'],smooth=True,flip=True)
    v=5.7; us=np.arange(-4,50.1,2.); P=[at(u,v) for u in us]; z=np.array([G(p) for p in P])+.42; z=np.convolve(np.pad(z,2,'edge'),np.ones(5)/5,'valid'); fl=lambda u:float(np.interp(u,us,z)); V=frame((0,0,0),(*ROW,0),(-ROW[1],ROW[0],0),(0,0,1))
    def boards(u0,u1,v0,v1,dz=0.):
        for u in np.arange(u0,u1,1.6 if lite else .16): d=1.58 if lite else .148; box(g,(u+d/2,0,0),(d,v1-v0,.035),0,I['decking'],T=frame((*(at(0,(v0+v1)/2)-O),fl(u)+dz),(*ROW,0),(-ROW[1],ROW[0],0),(0,0,1)))
    def rail(pts):
        for (a,za),(b,zb) in zip(pts[:-1],pts[1:]):
            l=np.linalg.norm(b-a); n=max(1,int(round(l/1.8)))
            for h in((.80,) if lite else (.42,.62,.86)): rod(g,L(a,za+h),L(b,zb+h),.045 if h>.8 else .030,'decking',4)
            for k in range(n+1):
                if lite and k%2: continue
                p=a+(b-a)*k/n; zz=za+(zb-za)*k/n; box(g,L(p,zz+.36),(.105,.105,1.34),0,I['decking'],T=E_); lite or box(g,L(p,zz+1.06),(.15,.15,.06),0,I['decking'],T=E_)
    boards(-4,50,v-.9,v+.9); rail([(at(u,v-.9),fl(u)) for u in np.arange(-4,50.1,9)]); T0=[4,13,22,31,40]
    for u0 in T0: boards(u0,u0+4.6,v+.9,v+3.7,-.02); rail([(at(u0,v+.95),fl(u0)),(at(u0,v+3.7),fl(u0)),(at(u0+4.6,v+3.7),fl(u0+4.6)),(at(u0+4.6,v+.95),fl(u0+4.6))]); W=frame((*(at(u0+2.3,v+2.9)-O),fl(u0+2.3)),(*ROW,0),(-ROW[1],ROW[0],0),(0,0,1)); box(g,(0,0,.44),(2.4,.42,.06),0,I['decking'],T=W); [box(g,(s*.95,0,.21),(.10,.38,.42),0,I['decking'],T=W) for s in(-1,1)]
    e=[-4]+[k for u0 in T0 for k in(u0,u0+4.6)]+[50]
    for a,b in zip(e[::2],e[1::2]): b-a>.5 and rail([(at(a,v+.9),fl(a)),(at(b,v+.9),fl(b))])
# deck over the water
def zigzag(S,g,lite,w=1.95,z=1.10,top=2.02):
    """deck of two arms that part and meet again over the lilies, boards across, five-board railings between capped posts, on round concrete piers"""
    from shapely.geometry import LineString,Polygon,Point; from shapely.ops import unary_union
    up=LineString(DECK['upper']).buffer(w/2,cap_style='flat'); low=unary_union([LineString(DECK[k]).buffer(w/2,cap_style='flat',join_style='mitre') for k in('a','b')]+[Point(DECK['a'][0]).buffer(1.35,1),Point(DECK['a'][-1]).buffer(1.9,2)])
    P=lambda q,h:(q[0]-O[0],q[1]-O[1],h); done=Polygon()
    for k,zf in(('upper',top),('a',z),('b',z)):
        for a,b in zip(DECK[k][:-1],DECK[k][1:]):
            a,b=np.array(a),np.array(b); l=np.linalg.norm(b-a); d=(b-a)/l; n=np.array([-d[1],d[0]]); whole=up if k=='upper' else low; st=l if lite else .150
            for u in np.arange(-1.9,l+1.9,st) if not lite else (0,):
                q=Polygon([a+d*u+n*2.2,a+d*u-n*2.2,a+d*(u+st*(1 if lite else .93))-n*2.2,a+d*(u+st*(1 if lite else .93))+n*2.2]).intersection(whole).difference(done)
                for f in getattr(q,'geoms',[q]):
                    if f.geom_type=='Polygon' and f.area>.01: c=np.array(f.exterior.coords)[:-1]-O; c=c if area(c)>0 else c[::-1]; g.add(np.c_[c,np.full(len(c),zf)],[list(range(len(c)))],None,I['decking'],float(np.random.default_rng(int(abs(u)*997+l*13)).random()))
            done=done.union(LineString([a,b]).buffer(2.2,cap_style='flat').intersection(whole))
    ends=[np.array(DECK['b'][-1],float),np.array(DECK['upper'][0],float)]; mid=(np.array(DECK['upper'][1])+np.array(DECK['a'][0]))/2
    for whole,zf in((up,top),(low,z)):
        for ring in [whole.exterior,*whole.interiors]:
            q=np.array(ring.simplify(.12).coords); hole=ring is not whole.exterior
            for a,b in zip(q[:-1],q[1:]):
                l=np.linalg.norm(b-a)
                if l<.25: continue
                d=(b-a)/l; W=frame(P((a+b)/2,zf),(*d,0),(-d[1],d[0],0),(0,0,1)); box(g,(0,0,-.16),(l+.05,.07,.28),0,I['decking'],T=W); m_=(a+b)/2
                if min(np.linalg.norm(m_-e) for e in ends)<.75 and l<w+.3: continue
                n=max(1,int(round(l/1.75))); open_=lambda p:np.linalg.norm(p-mid)<1.55
                if open_(m_) and l<w+.5: continue
                for h in((.95,.5) if lite else (.24,.42,.60,.78,.98)): box(g,(0,0,h),(l,.035,.10),0,I['decking'],T=W)
                for i in range(0,n+1,2 if lite else 1):
                    x=-l/2+l*i/n; box(g,(x,0,.44),(.115,.115,1.30),0,I['decking'],T=W); lite or (box(g,(x,0,1.12),(.17,.17,.07),0,I['decking'],T=W),box(g,(x,-.06,-.17),(.15,.05,.20),0,I['zincwhite'],T=W))
    a,b=np.array(DECK['upper'][1]),np.array(DECK['a'][0]); d=(b-a)/np.linalg.norm(b-a); L_=np.linalg.norm(b-a)
    for i in range(5): box(g,(L_*(i+.5)/5,0,0),(L_/5+.03,w-.1,.06),0,I['decking'],T=frame(P(a,top-(top-z)*(i+.5)/5),(*d,0),(-d[1],d[0],0),(0,0,1)))
    for s in(-1,1):
        o=np.array([-d[1],d[0]])*s*(w/2); [rod(g,P(a+o,top+h),P(b+o,z+h),.045,'decking',4) for h in((.95,) if lite else (.42,.68,.95))]
    e=np.array(DECK['b'][-1],float); d=e-np.array(DECK['b'][-2],float); d/=np.linalg.norm(d); hz=float(height(*(e+d*3)))
    for i in range(6): box(g,(.25+i*.5,0,0),(.52,w,.07),0,I['decking'],T=frame(P(e,z+(hz-z+.1)*(i+.5)/6),(*d,0),(-d[1],d[0],0),(0,0,1)))
    for k,zf in(('upper',top),('a',z),('b',z)):
        q=np.array(DECK[k]); l=np.r_[0,np.cumsum(np.linalg.norm(np.diff(q,axis=0),axis=1))]
        for u in np.arange(1.,l[-1],3.6): lathe(g,[(.24,-.6),(.24,zf-.29)],6 if lite else 12,I['concrete'],c=P([np.interp(u,l,q[:,0]),np.interp(u,l,q[:,1])],0))
def jets(R,r,h,lite,out,mid=0.):
    """floating fountain: a crown of drops thrown out in a V, that fall in a ring, and a tall jet in the middle"""
    m=M(); n=24 if lite else 46; lathe(m,[(.55,-.05),(.55,.10),(.18,.16),(.10,.30)],8 if lite else 14,I['blackmetal'],smooth=False)
    def drop(p,v,w,l): v=v/np.linalg.norm(v); a=np.cross(v,(.3,.2,.9)); a/=np.linalg.norm(a); b=np.cross(v,a); m.add(np.array([p+a*w,p-a*w*.5+b*w*.87,p-a*w*.5-b*w*.87,p-v*l,p+v*l*.6]),[[1,0,3],[2,1,3],[0,2,3],[0,1,4],[1,2,4],[2,0,4]],None,I['foam'],float(R.random()),True)
    # path of a drop: height h at the top reached after r, back on the water at `out`
    for i in range(n):
        a=i/n*2*np.pi; o=np.array([np.cos(a),np.sin(a),0])
        for k in range(8 if lite else 24):
            t=R.random()**.8; x=out*t; tp=r/out; z=.25+(h-.25)*(1-((t-tp)/(tp if t<tp else 1-tp))**2) if t<tp else h*(1-((t-tp)/(1-tp))**2); s=.12+.9*t; p=o*x+R.normal(size=3)*[.10,.10,.09]*s+[0,0,z]; v=o+[0,0,(1.5 if t<tp*.5 else .5 if t<tp else -1.2)]; drop(p,v,(.045 if lite else .017)*R.uniform(.7,1.4),(.40 if lite else .17)*R.uniform(.6,1.3))
    for _ in range(0 if not mid else 120 if lite else 1100): t=R.random()**.8; q=abs(R.normal())*(.06+.20*t)+.01; a=R.uniform(0,6.28); drop(np.array([np.cos(a)*q,np.sin(a)*q,.2+mid*t]),np.array([np.cos(a)*.1,np.sin(a)*.1,1.]),.024 if not lite else .06,R.uniform(.08,.26))
    for _ in range(60 if lite else 620): a=R.uniform(0,6.28); q=out*(1+R.normal()*.05); drop(np.array([np.cos(a)*q,np.sin(a)*q,abs(R.normal())*.07]),np.array([np.cos(a)*.4,np.sin(a)*.4,1.]),.05 if lite else .022,R.uniform(.04,.13))
    return m
def lamp(m,h=3.5):
    """lamp with a hooked pole and a white bowl"""
    rod(m,(0,0,-.3),(0,0,h),.05,'zincwhite',8); q=[(0,0,h)]+[(.42-.42*np.cos(a),0,h+.42*np.sin(a)) for a in np.linspace(0,np.pi*.98,8)[1:]]; [rod(m,a,b,.035,'zincwhite',6) for a,b in zip(q[:-1],q[1:])]; lathe(m,[(.05,h-.02),(.21,h-.10),(.22,h-.16)],12,I['zincwhite'],c=(.84,0,0)); lathe(m,[(.0,h-.40),(.13,h-.36),(.19,h-.26),(.20,h-.16)],12,I['marble'],c=(.84,0,0))
def pond(lite=False):
    S=H.Scene(); g=S.g('b'); R=np.random.default_rng(17); L=lambda q,z:(q[0]-O[0],q[1]-O[1],z)
    P,n,D=out_(3. if lite else 1.5); f=np.r_[-2.3,-1.,-.3,.25,.9] if not lite else np.r_[-2.3,.25]; m=26 if not lite else 9; t=np.linspace(0,1,m)[1:]**1.25; K=[np.full(len(P),k) for k in f]+[f[-1]+(D-f[-1])*k for k in t]+[D+.9]; X=np.stack([P[:,0]+n[:,0]*k for k in K],1); Y=np.stack([P[:,1]+n[:,1]*k for k in K],1); Z=height(X,Y); Z[:,-1]-=1.0; X=np.r_[X,X[:1]]; Y=np.r_[Y,Y[:1]]; Z=np.r_[Z,Z[:1]]; N,k=X.shape
    V=np.stack([X-O[0],Y-O[1],Z],-1).reshape(-1,3); mid=lambda A:(A[:-1,:-1]+A[1:,:-1]+A[1:,1:]+A[:-1,1:])/4; mx,my=mid(X),mid(Y); md=shore(mx,my); w=sides(mx,my); duff=((w[3]>.5)&(md>5.4+.5*np.sin(mx*.9+my*.7)))|((w[2]>.5)&(md>2.6)); turn=area(RING)>0
    for mask,mat in((~duff,'lawn'),(duff,'duff')): i,j=np.nonzero(mask); a=i*k+j; q=np.stack([a,a+k,a+k+1,a+1],1); g.add(V,(q if not turn else q[:,::-1]).tolist(),None,I[mat],.5,True)
    S.lib['jet_side']=('works',jets(np.random.default_rng(3),2.4,1.65,lite,4.4)); S.lib['jet_main']=('works',jets(np.random.default_rng(4),3.7,2.6,lite,6.4,4.6)); [S.put('jet_side',[T(L(q,0),rz=a)]) for q,a in(((-415.8,-159.5),0),((-392.3,-171.5),1.))]; S.put('jet_main',[T(L((-401.8,-165.5),0))])
    b=[(-412.2,-145.7),(-408.9,-140.2),(-382.2,-155.1),(-386.3,-162.1)]; [rod(g,L(p,.05),L(q,.05),.15,'boomyellow',5 if lite else 10) for p,q in zip(b[:-1],b[1:])]
    zigzag(S,g,lite); grove(S,g,lite,R); bushes(S,lite,R)
    for q,a in(((-428.3,-198.),1.2),((-408.3,-203.1),1.6),((-390.,-203.),1.9),((-437.,-191.),1.)): m=M(); lamp(m); S.lib.setdefault('hooklamp',('works',m)); S.put('hooklamp',[T(L(q,float(height(*q))),rz=a)])
    # long dry grass at the water's edge
    m=M()
    for _ in range(26 if lite else 120): a=R.uniform(0,6.283); q=np.sqrt(R.random())*.5; h=R.uniform(.45,1.); o=np.array([np.cos(a)*q,np.sin(a)*q,-.05]); d=np.array([np.cos(a+R.normal()*.8),np.sin(a+R.normal()*.8),0]); w=np.array([-d[1],d[0],0])*(.016 if lite else .008); m.add(np.array([o-w,o+w,o+d*h*.16+[0,0,h*.6]+w*.8,o+d*h*.16+[0,0,h*.6]-w*.8,o+d*h*.62+[0,0,h*.86]]),[[0,1,2,3],[3,2,4]],None,I['reed'],float(R.random()))
    S.lib['sedge']=('works',m); u=0; pe=P[:,None]*0
    for p_,n_ in zip(P[::1 if not lite else 1],n[::1]):
        w_=sides(*(p_+n_)); thick=float(w_[1]*1.+w_[0]*.55+w_[3]*.35+w_[2]*.2)
        for d in(.35,.9,1.5,2.2,3.0):
            if R.random()<thick*(1.05-d*.24): q=p_+n_*(d+R.normal()*.2)+R.normal(size=2)*.3; k=R.uniform(.7,1.25); S.put('sedge',[T(L(q,float(height(*q))-.03),rz=R.uniform(0,6.28),s=(k,k,k*R.uniform(.8,1.2)))])
    # shrubs along the foot of the wood and on the north bank
    t=np.r_[0,np.cumsum(np.linalg.norm(np.diff(RING,axis=0),axis=1))]
    def along(lo,hi,d,step,keys,s,p=1.):
        u=lo
        while u<hi:
            q=np.array([np.interp(u,t,RING[:,0]),np.interp(u,t,RING[:,1])]); e=np.array([np.interp(u+.5,t,RING[:,0]),np.interp(u+.5,t,RING[:,1])])-q; e/=np.linalg.norm(e); q=q+np.array([-e[1],e[0]])*(1 if area(RING)<0 else -1)*(d+R.normal()*.35); h=float(height(*q)); w_=R.uniform(*s)
            if R.random()<p and ahead(*q)<-29.: S.put(keys[R.integers(len(keys))],[T(L(q,h-.05),rz=R.uniform(0,6.28))@np.diag([w_,w_,w_*R.uniform(1.2,1.7),1.])])
            u+=step*R.uniform(.8,1.2)
    near=lambda x,y:t[int(np.linalg.norm(RING-np.array([x,y]),axis=1).argmin())]; e0,e1=near(-357,-159),near(-374,-194); [along(e0,e1,d,.85,['azalea','azalea2'],(.42,.62),.92) for d in(5.2,6.0)]; [along(near(-420,-124),near(-374,-147),d,1.5,['azalea','azalea2','boxbush'],(.45,.8),.55) for d in(2.4,3.6)]; [along(near(-378,-197),near(-434,-185),d,1.1,['boxbush','azalea2'],(.5,.8),.75) for d in(3.6,4.6)]
    # steps with white rails down the north bank
    a=np.array([-384.9,-137.4]); b=np.array([-388.1,-142.]); d=b-a; l=np.linalg.norm(d); d/=l; za,zb=float(height(*a))+.05,.18; nst=16
    for i in range(nst): z=za-(za-zb)*(i+1)/nst; box(g,(l*(i+.5)/nst,0,-.12),(l/nst+.01,1.6,.26),0,I['concrete'],T=frame(L(a,z),(*d,0),(-d[1],d[0],0),(0,0,1)))
    for s in(-1,1):
        o=np.array([-d[1],d[0]])*s*.84; [rod(g,L(a+o,za+h),L(b+o,zb+h),.032,'zincwhite',4 if lite else 8) for h in(.45,.95)]
        for i in range(0,9,2 if lite else 1): p=a+o+(b-a)*i/8; z=za-(za-zb)*i/8; rod(g,L(p,z-.2),L(p,z+.95),.026,'zincwhite',4 if lite else 6)
    # crest of the dam
    q=np.array([(-437.6,-117.5),(-438.4,-126.),(-440.6,-138.),(-444.6,-152.),(-447.6,-161.5)]); strip_(g,[tuple(p-O+[0,60.8]) for p in q],1.9,np.array([float(height(*p)) for p in q])+.06,'slab',lite); return S
def pond_():
    p=lambda x,y,z:(x-O[0],y-O[1],z); return pond(True),pond(),[pt('musicfountain',*p(-401.8,-165.5,3.2)),pt('zigzagdeck',*p(-422.6,-171.5,2.2)),pt('dawnredwood',*p(-352.6,-173.7,14.)),pt('grovewalk',*p(-357.,-189.,4.6))]
MAKE={'cheongnam_pond':pond_}
