"""What stands in and round a town lake with a pleasure ground: the bank that holds the water, walks of boards through the reeds, landing stages under white sails, pedal boats shaped like swans, a fountain on a floating gangway, and an airliner set down beside it.
Makers follow landmarks.py: local axes front = -Y, x right, z up, metres, returning (far, near, parts). Heights count from the water where nothing else is said."""
import numpy as np, hanok as H
from kit import *
from parts import I
from masonry import pt
from sights import rod
from seafront import quad, pane, bar, cap
A_=lambda a:np.asarray(a,float)
def ring(g,Q0,Q1,mat,rnd=.5,smooth=False,flip=False):
    """skin between two closed outlines of points"""
    Q0,Q1=A_(Q0),A_(Q1); grid(g,np.stack([np.r_[Q0,Q0[:1]],np.r_[Q1,Q1[:1]]]),I[mat],smooth=smooth,rnd=rnd,flip=flip)
def loft(g,sections,mat,rnd=.5,smooth=True,ends=(True,True),flip=False):
    """skin over closed sections, all with the same number of points"""
    P=np.stack([np.r_[A_(s),A_(s)[:1]] for s in sections]); grid(g,P,I[mat],smooth=smooth,rnd=rnd,flip=flip)
    for e,k in zip(ends,(0,-1)):
        if e: q=A_(sections[k]); c=q.mean(0); n=len(q); f=(k==0)!=flip; g.add(np.r_[q,[c]],[[i,(i+1)%n,n][::1 if f else -1] for i in range(n)],None,I[mat],rnd)
def plate(g,outer,holes,y,t,mat,rnd=.5):
    """upright plate in the plane y with openings, t thick"""
    o=A_(outer); o=o if area(o)>0 else o[::-1]; hs=[A_(h) if area(A_(h))<0 else A_(h)[::-1] for h in holes]; f,V=tri(o,hs)
    for s in(-1,1):
        P=np.c_[V[:,0],np.full(len(V),y+s*t/2),V[:,1]]; T0=[list(k) for k in f]; a=V[T0[0]]; up=np.cross(a[1]-a[0],a[2]-a[0])>0; g.add(P,[k if (up==(s<0)) else k[::-1] for k in T0],None,I[mat],rnd)
    for r in(o,*hs): n=len(r); g.add(np.r_[np.c_[r[:,0],np.full(n,y-t/2),r[:,1]],np.c_[r[:,0],np.full(n,y+t/2),r[:,1]]],[[i,n+i,n+(i+1)%n,(i+1)%n][::-1] for i in range(n)],None,I[mat],rnd)
# ---------------------------------------------------------------- bank
def spike(seed,mat='bloomv',h=.95,lite=False):
    """clump of upright stems with narrow leaves and a spike of small flowers on each"""
    m=M(); r=np.random.default_rng(seed)
    for i in range(3 if lite else 7):
        a=r.uniform(0,6.28); o=A_([np.cos(a),np.sin(a),0]); b=o*r.uniform(.02,.26); t=b+o*r.uniform(.02,.16)+[0,0,h*r.uniform(.72,1.1)]; c=b+(t-b)*.66; w=np.cross(o,[0,0,1]); k=.055 if lite else .032
        m.add([b-w*k*2,b+w*k*2,c+w*k,c-w*k],[[0,1,2,3]],None,I['culm'],r.uniform(.2,.9)); rows=1 if lite else 3
        for j in range(0 if lite else 4): p=b+(t-b)*r.uniform(.15,.6); d=A_([np.cos(a+j*1.9),np.sin(a+j*1.9),.55]); u=np.cross(d,[0,0,1]); m.add([p-u*.02,p+u*.02,p+d*.22],[[0,1,2]],None,I['culm'],r.uniform(.1,.7))
        for j in range(rows):
            f=A_([np.cos(a+j*np.pi/rows),np.sin(a+j*np.pi/rows),0])*(.075 if lite else .05); m.add([c-f,c+f,t+f*.25,t-f*.25],[[0,1,2,3]],None,I[mat],r.uniform(.3,1.))
    return m
def weed(seed,lite=False):
    """rank growth at the water's edge: a low mound of broad leaves"""
    m=M(); r=np.random.default_rng(seed)
    for i in range(9 if lite else 84):
        a=r.uniform(0,6.28); o=A_([np.cos(a),np.sin(a),0]); k=r.random()**.6; b=o*.56*k+[0,0,r.uniform(.05,.62)*(1-.55*k*k)]; d=o*r.uniform(.3,1.)+[0,0,r.uniform(.1,1.)]; d/=np.linalg.norm(d); L=r.uniform(.12,.25)*(3.2 if lite else 1); w=np.cross(d,[0,0,1]); w/=np.linalg.norm(w)+1e-9; w*=L*(.34 if lite else .22); e=b+d*L-[0,0,.10*L]; c=b+d*L*.5; m.add([b,c+w,e,c-w],[[0,1,2,3]],None,I['culm'],r.uniform(.1,.9))
    return m
def reedclump(seed,h=1.75,lite=False,mat='culm'):
    """reed or reed mace: blades that rise and bend over, a few brown heads"""
    m=M(); r=np.random.default_rng(seed)
    for i in range(5 if lite else 14):
        a=r.uniform(0,6.28); o=A_([np.cos(a),np.sin(a),0]); b=o*r.uniform(.0,.42); k=h*r.uniform(.62,1.12); c=b+o*.10*k+[0,0,k*.62]; e=c+o*k*r.uniform(.08,.30)+[0,0,k*r.uniform(.14,.36)]; w=np.cross(o,[0,0,1])*(.055 if lite else .024); q=r.uniform(.05,.95)
        m.add([b-w,b+w,c+w*.8,c-w*.8,e],[[0,1,2,3],[3,2,4]],None,I[mat],q)
    for i in range(0 if lite else 2): a=r.uniform(0,6.28); p=A_([np.cos(a)*.2,np.sin(a)*.2,0]); rod(m,p,p+[0,0,h*.96],.008,mat,3); rod(m,p+[0,0,h*.80],p+[0,0,h*.94],.026,'brownsteel',5)
    return m
def lakebank(rows,at,bands,rails=(),clumps=(),lamps=(),seats=(),seed=4):
    """ground that rises from the water to a walk and falls or runs on behind it. rows: [x, y of the water's edge, way out from the lake in degrees, a height for every distance in `at`]; at: distances from the edge, one list for all rows or one list per row; bands: [from, to, material] over the numbers of those distances; rails: [number of the distance, kind]; clumps: [x, y, z, size, kind] plants; lamps, seats: [x, y, z, heading]"""
    out=[]; X=A_([r[:3] for r in rows]); Z=A_([r[3:] for r in rows]); at=A_(at); at=np.broadcast_to(at,Z.shape); n=np.c_[np.cos(np.radians(X[:,2])),np.sin(np.radians(X[:,2]))]; V=np.concatenate([X[:,None,:2]+n[:,None]*at[:,:,None],Z[...,None]],2); R_=np.random.default_rng(seed)
    for fine in(0,1):
        S=H.Scene(); g=S.g('b'); k=1 if fine else 2; w_=np.unique(np.r_[np.arange(0,len(V),k),len(V)-1]); W=V[w_]; s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(W[:,0,:2],axis=0),axis=1))]
        for a,b,mat in bands: grid(g,W[:,a:b+1],I[mat],uv=np.stack([np.broadcast_to(s[:,None],(len(s),b-a+1)),at[w_][:,a:b+1]],2),smooth=mat in('lawn','turfsett','grass'),rnd=.5,flip=True)
        for j,kind in rails:
            P=V[:,j]; l=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P[:,:2],axis=0),axis=1))]; e=2. if fine else 4.; u=np.linspace(0,l[-1],max(2,int(round(l[-1]/e))+1)); Q=np.c_[[np.interp(u,l,P[:,c]) for c in range(3)]].T; mt,pm=('cleanwhite','cleanwhite') if kind=='white' else ('blackmetal','blackmetal')
            for p in Q: box(g,p+[0,0,.52],(.07,.07,1.12),0,I[pm],.5)
            for h,rr in(((.38,.022),(.70,.022),(1.04,.034)) if fine else ((.55,.04),(1.04,.055))): [rod(g,p+[0,0,h],q+[0,0,h],rr,mt,5 if fine else 3) for p,q in zip(Q[:-1],Q[1:])]
        for kind in sorted({c[4] for c in clumps}):
            C=[c for c in clumps if c[4]==kind]; C=C if fine else C[::2]; f=1. if fine else 1.35
            for v in range(4 if fine else 2): S.lib[f'{kind}{v}']=('m',(spike(v+3,'bloomv',lite=not fine) if kind=='spike' else spike(v+9,'bloomp',.7,lite=not fine) if kind=='pink' else weed(v+3,lite=not fine) if kind=='weed' else reedclump(v+5,lite=not fine,mat='reed' if kind=='dry' else 'culm')))
            G={}; [G.setdefault(f'{kind}{i%(4 if fine else 2)}',[]).append(T((c[0],c[1],c[2]-.06),rz=R_.uniform(0,6.28),s=(c[3]*f,c[3]*f,c[3]))) for i,c in enumerate(C)]; [S.put(a,b) for a,b in G.items()]
        if len(lamps):
            m=M(); rod(m,(0,0,0),(0,0,4.1),.075 if fine else .10,'zincwhite',8 if fine else 4); q=[A_([.95*np.sin(t)**1.2,0,4.1+1.1*np.sin(t)-.25*np.sin(t)**4]) for t in np.linspace(0,np.pi/2,6)]; [rod(m,a,b,.055,'zincwhite',6 if fine else 3) for a,b in zip(q[:-1],q[1:])]; box(m,q[-1]+[.28,0,.02],(.72,.22,.09),0,I['zincwhite'],.6); box(m,q[-1]+[.30,0,-.035],(.56,.15,.03),0,I['honeypanel'],.9); box(m,(0,0,.12),(.34,.34,.24),0,I['zincwhite'],.4); S.lib['lamp']=('m',m); S.put('lamp',[T((x,y,z),rz=np.radians(a)) for x,y,z,a in lamps])
        if len(seats) and fine:
            m=M(); [box(m,(0,-.17+.115*i,.44),(1.7,.10,.045),0,I['deckwood'],.3+.1*i) for i in range(4)]; [box(m,(0,.27,.60+.15*i),(1.7,.04,.11),0,I['deckwood'],.4+.1*i) for i in range(3)]; [box(m,(x,.05,.21),(.07,.50,.42),0,I['blackmetal'],.5) for x in(-.7,.7)]; [box(m,(x,.28,.68),(.06,.05,.52),0,I['blackmetal'],.5) for x in(-.7,.7)]; S.lib['seat']=('m',m); S.put('seat',[T((x,y,z),rz=np.radians(a+90)) for x,y,z,a in seats])
        out.append(S)
    return out[0],out[1],[]
# ---------------------------------------------------------------- walks of boards
def deckway(strips=(),pads=(),z=.75,gaps=(),post='blackmetal',floor='walkwood',lights=True,bars=(.22,.46,.70,.94),tall=1.14,every=1.3,foot=1.6,skirt=.26,tone=.55):
    """decks over the water: strips [[x, y] along the middle..., width] and pads (outlines) grow together into one floor; the railing follows the edge of the whole and leaves out the gaps [x, y, radius]. Every second post carries a small lamp"""
    from shapely.geometry import LineString,Polygon,Point; from shapely.ops import unary_union
    U=unary_union([LineString(A_(l)).buffer(w/2,cap_style=2,join_style=2) for l,w in strips]+[Polygon(A_(p)).buffer(.01) for p in pads]); out=[]; G_=[Point(x,y).buffer(r) for x,y,r in gaps]; G_=unary_union(G_) if G_ else Point(1e6,1e6)
    for fine in(0,1):
        S=H.Scene(); g=S.g('b'); k=0
        for l,w in strips:
            P=A_(l); L=LineString(P); u=np.linspace(0,L.length,max(2,int(L.length/2.4)+1)); C=A_([L.interpolate(v).coords[0] for v in u]); t=np.gradient(C,axis=0); t/=np.linalg.norm(t,axis=1)[:,None]; N=np.c_[-t[:,1],t[:,0]]; grid(g,np.stack([np.c_[C-N*w/2,0*u+z],np.c_[C+N*w/2,0*u+z]],1),I[floor],uv=np.stack([np.c_[0*u,u],np.c_[0*u+w,u]],1),smooth=False,rnd=.5,flip=True)
        for p in pads: cap(g,A_(p)*1.,z+.012,floor,tone)
        for poly in getattr(U,'geoms',[U]):
            for r in(poly.exterior,*poly.interiors):
                q=A_(r.coords)[:-1]; q=q if area(q)>0 else q[::-1]; outer=r is poly.exterior; q=q if outer else q[::-1]; n=len(q); [quad(g,[(*a,z-skirt),(*b,z-skirt),(*b,z+.012),(*a,z+.012)],post,rnd=.4) for a,b in zip(q,np.roll(q,-1,0))]
                E=LineString(np.r_[q,q[:1]]).difference(G_)
                for l in getattr(E,'geoms',[E]):
                    c=A_(l.coords); d=np.linalg.norm(np.diff(c,axis=0),axis=1); keep=np.r_[True,d>.05]; c=c[keep]
                    if len(c)<2: continue
                    L=LineString(c); m=max(1,int(round(L.length/(every if fine else every*2)))); u=np.unique(np.r_[np.linspace(0,L.length,m+1),np.r_[0,np.cumsum(np.linalg.norm(np.diff(c,axis=0),axis=1))]]); u=u[np.r_[True,np.diff(u)>.18]]; Q=A_([L.interpolate(v).coords[0] for v in u])
                    for i,p in enumerate(Q):
                        big=i%2==0; box(g,(*p,z+tall/2-.06),((.13,.13) if big else (.07,.07))+(tall+.12 if big else tall-.06,),0,I[post],.5); k+=1
                        if big and lights: box(g,(*p,z+tall+.10),(.125,.125,.20),0,I['whiteglass'],.9); box(g,(*p,z+tall+.215),(.14,.14,.035),0,I[post],.5)
                        if k%3==0: rod(g,(*p,-foot),(*p,z-.1),.10,post,6 if fine else 4)
                    for a,b in zip(Q[:-1],Q[1:]):
                        for h in(bars if fine else bars[1::2]): rod(g,(*a,z+h),(*b,z+h),.017 if fine else .032,post,4 if fine else 3)
                        box(g,(*((a+b)/2),z+tall-.03),(np.linalg.norm(b-a),.075,.045),0,I[post],.55,T=T((0,0,0))@np.eye(4)) if abs(b[1]-a[1])<1e-3 else rod(g,(*a,z+tall-.03),(*b,z+tall-.03),.036 if fine else .05,post,4)
        out.append(S)
    return out[0],out[1],[]
# ---------------------------------------------------------------- pedal boats
HULLS=('skypaint','yellow','winepaint','jadepaint','postred')
def swan(hull,lite=False):
    """pedal boat with the body of a swan: a tub in a strong colour, a white shell whose sides are cut open between neck and wing, tail feathers turned up, a slender neck with a bow tie"""
    m=M(); wh='cleanwhite'; u=np.linspace(-1.72,1.62,7 if lite else 15); w=.80*np.clip(1-np.clip((u-.35)/1.34,0,1)**2.3,.10,1)*np.clip(1-.28*np.clip((-u-.9)/.85,0,1)**2,.1,1); zk=-.16+.20*np.clip((u-.5)/1.2,0,1)**2+.10*np.clip((-u-1.1)/.7,0,1); zt=.44+.10*np.clip((u-.4)/1.2,0,1)**2
    sec=lambda i:[(u[i],-w[i],zt[i]),(u[i],-w[i]*.96,zt[i]-.16),(u[i],-w[i]*.70,zk[i]),(u[i],w[i]*.70,zk[i]),(u[i],w[i]*.96,zt[i]-.16),(u[i],w[i],zt[i])]
    P=np.stack([A_(sec(i)) for i in range(len(u))]); grid(m,P,I[hull],smooth=True,rnd=.5,flip=False); m.add(P[0],[[0,1,2,3,4,5]],None,I[hull],.5); m.add(P[-1],[[5,4,3,2,1,0]],None,I[hull],.5); m.add(np.r_[P[:,0],P[::-1,5]],[list(range(2*len(u)))],None,I['zincwhite'],.45)
    if not lite:
        for s in(-1,1): [rod(m,(u[i],s*(w[i]+.015),zt[i]+.01),(u[i+1],s*(w[i+1]+.015),zt[i+1]+.01),.035,hull,4) for i in range(len(u)-1)]
    top=[(-2.08,1.44),(-1.72,1.50),(-1.30,1.56),(-.75,1.63),(-.15,1.64),(.38,1.58),(.72,1.44),(.94,1.18)]; side=[(-1.56,.42),(1.28,.48),(1.30,.64),(1.06,.86),*top[::-1],(-1.98,1.27),(-1.86,1.16),(-1.90,1.05),(-1.74,.94),(-1.76,.82),(-1.62,.72)]
    win=[[(-.52,.70),(.02,.70),(.04,1.34),(-.48,1.34)],[(.14,.70),(.84,.74),(.78,1.14),(.50,1.33),(.16,1.36)],[(-1.14,.80),(-.80,.78),(-.68,1.02),(-.80,1.26),(-1.10,1.24),(-1.26,1.02)]]; y=.72
    for s in(-1,1): plate(m,side,win[:1] if lite else win,s*y,.055,wh,.7)
    t=A_(top); c=[0.] if lite else [-.7,0.,.7]; Y=np.r_[-1,c,1]*y; grid(m,np.stack([np.c_[t[:,0],0*t[:,0]+v,t[:,1]+.10*(1-(v/y)**2)] for v in Y],1),I[wh],smooth=True,rnd=.7,flip=True); grid(m,np.stack([np.c_[t[:,0],0*t[:,0]+v,t[:,1]+.10*(1-(v/y)**2)-.04] for v in Y],1),I[wh],smooth=True,rnd=.5)
    if not lite:
        for s in(-1,1):   # rows of wing feathers in low relief, and the tail fan
            for j in range(3):
                for i in range(4-j): a=-1.62+i*.17+j*.05; z0=.66+j*.17; m.add(A_([(a,s*(y+.034),z0),(a+.15,s*(y+.05),z0+.02),(a+.11,s*(y+.05),z0+.13),(a-.04,s*(y+.034),z0+.12)]),[[0,1,2,3] if s<0 else [3,2,1,0]],None,I['zincwhite'],.4)
        for v in(-.5,-.17,.17,.5): m.add(A_([(-1.66,v-.17,1.50),(-1.66,v+.17,1.50),(-2.20,v*1.25+.08,1.66),(-2.26,v*1.25,1.60),(-2.20,v*1.25-.08,1.66)]),[[0,1,2,3,4],[4,3,2,1,0]],None,I[wh],.6)
    q=A_([(1.16,0,.50),(1.34,0,.74),(1.44,0,1.02),(1.41,0,1.34),(1.32,0,1.66),(1.30,0,1.94),(1.37,0,2.14)]); k=np.linspace(0,1,len(q)); v=np.linspace(0,1,5 if lite else 11); C=np.c_[[np.interp(v,k,q[:,i]) for i in range(3)]].T; n=6 if lite else 9; a=np.arange(n)*2*np.pi/n
    sweep(m,np.c_[np.cos(a),np.sin(a)],C,I[wh],up=(0,1,0),smooth=True,scale=np.interp(v,[0,.25,.6,1],[.30,.19,.125,.12]),rnd=.7)
    hd=A_([1.46,0,2.20]); b=np.linspace(-np.pi/2,np.pi/2,4 if lite else 7); loft(m,[np.c_[np.full(n,hd[0]+.25*np.sin(t_)),hd[1]+.155*np.cos(t_)*np.cos(a)+0*a,hd[2]+.17*np.cos(t_)*np.sin(a)+.02*np.sin(t_)] for t_ in b],wh,.7,ends=(False,False))
    bk=[(1.64,.078,.055,2.19),(1.78,.072,.036,2.155),(1.98,.052,.016,2.115)]; loft(m,[[(x,-w_,zz),(x,0,zz-h_),(x,w_,zz),(x,0,zz+h_*1.3)] for x,w_,h_,zz in bk],'yellow',.5,smooth=False)
    if not lite: [lathe(m,[(0,-.03),(.030,0),(0,.03)],6,I['blackmetal'],c=(1.56,s*.132,2.25),cap=False) for s in(-1,1)]; [m.add(A_([(1.47,0,1.66),(1.50,s*.20,1.74),(1.50,s*.20,1.58)]),[[0,1,2],[2,1,0]],None,I['postred'],.5) for s in(-1,1)]; rod(m,(1.33,0,1.63),(1.33,0,1.70),.15,'postred',8)
    box(m,(-.55,0,.60),(.46,1.24,.10),0,I['zincwhite'],.4); box(m,(-.80,0,.84),(.08,1.24,.44),0,I['zincwhite'],.4)
    if not lite: rod(m,(.42,0,.44),(.26,0,.94),.022,'steel',5); [rod(m,(.26+.10*np.cos(t0),.14*np.sin(t0)*1.2,.94+.07*np.cos(t0)),(.26+.10*np.cos(t1),.14*np.sin(t1)*1.2,.94+.07*np.cos(t1)),.014,'blackmetal',4) for t0,t1 in zip(np.arange(8)*np.pi/4,(np.arange(8)+1)*np.pi/4)]
    return m
def swanboats(at):
    """pedal boats on the water or tied up in rows: [x, y, heading in degrees, number of the hull colour]"""
    out=[]
    for fine in(0,1):
        S=H.Scene(); G={}
        for x,y,a,c in at: G.setdefault(int(c)%len(HULLS),[]).append(T((x,y,0.),rz=np.radians(a)))
        for c,v in G.items(): S.lib[f'swan{c}']=('m',swan(HULLS[c],not fine)); S.put(f'swan{c}',v)
        box(S.g('b'),(at[0][0],at[0][1],-.4),(.1,.1,.1),0,I['concrete']); out.append(S)
    return out[0],out[1],[]
# ---------------------------------------------------------------- landing stage
def boatstage(sails=((-12.2,19.),(12.2,19.)),quay=(-34.,34.),top=2.1,rows=6,booth=(0.,4.6),stairs=(-24.2,24.2),front=3.6):
    """landing stage for pedal boats: a low quay along the water, broad steps to sit on under sails drawn over arches of white tube, a ticket booth between them and stairs at the ends. sails: middle and width of each; quay: where the quay begins and ends; top: height of the walk the steps lead up to"""
    out=[]; z0=.38; tread=.86; d=front+rows*tread
    for fine in(0,1):
        S=H.Scene(); g=S.g('b'); q0,q1=quay; box(g,((q0+q1)/2,front/2,z0/2-.5),(q1-q0,front,z0+1.),0,I['concrete'],.5); box(g,((q0+q1)/2,.14,z0+.05),(q1-q0,.28,.12),0,I['tideconcrete'],.5); rise=(top-z0)/rows
        for c,w in sails:
            for i in range(rows): box(g,(c,(front+i*tread+d+.6)/2,z0+(i+.5)*rise-.25),(w,d+.6-front-i*tread,rise+.5),0,I['palestone'],.35+.08*(i%3)); fine and box(g,(c,front+i*tread+.24,z0+(i+1)*rise+.022),(w-.3,.44,.045),0,I['bridgeboard'],.4+.1*(i%2))
            # sail: a high arch in front, a lower one behind, the cloth hollowed between ribs
            u=np.linspace(-1,1,9 if not fine else 25); hw=w/2+.5; rib=.30*np.abs(np.sin(np.pi*3*(u+1)))*(np.abs(u)<.999); F=np.c_[c+u*hw,np.full(len(u),front-1.0)+.9*u**2,z0+2.1+3.5*(1-u**2)]; K=np.c_[c+u*hw*.92,np.full(len(u),d+1.2)-1.5*u**2,top+.7+2.3*(1-u**2)]; V=[]
            for t in np.linspace(0,1,3 if not fine else 7): p=F*(1-t)+K*t; p[:,2]+=.55*np.sin(np.pi*t)*(1-u**2)-rib*.35*np.sin(np.pi*min(t*1.2+.1,1)); p[:,1]-=rib*(1-t)**4; V.append(p)
            V=np.stack(V); grid(g,V,I['milkroof'],smooth=True,rnd=.6); grid(g,V-[0,0,.03],I['milkroof'],smooth=True,rnd=.5,flip=True)
            for P,off in((F,(0,-.10,.02)),(K,(0,.1,-.05))):
                P=P+A_(off); [rod(g,a,b,.085 if fine else .12,'cleanwhite',6 if fine else 4) for a,b in zip(P[:-1],P[1:])]
                if fine: Q=P+[0,-.42,-.30]; [rod(g,a,b,.05,'cleanwhite',5) for a,b in zip(Q[:-1],Q[1:])]; [rod(g,a,b,.028,'cleanwhite',4) for a,b in zip(P[::2],Q[1::2])]
            for s in(-1,1): e=F[0 if s<0 else -1]; rod(g,(e[0],e[1],z0),e,.13,'cleanwhite',8 if fine else 5); rod(g,(e[0]+s*.1,e[1]+1.9,z0),e,.07,'cleanwhite',5); b=K[0 if s<0 else -1]; rod(g,(b[0],b[1],top-.3),b,.10,'cleanwhite',6)
        x,w=booth; box(g,(x,front+2.1,z0+1.3),(w,3.6,2.6),0,I['wallwhite'],.5); box(g,(x,front+1.9,z0+2.72),(w+.7,4.4,.22),0,I['slatepaint'],.5); [box(g,(x+k*.46-.3,front+.28,z0+1.02),(.88,.06,2.02),0,I['cleanwhite'],.6) for k in(-1,1)]; box(g,(x+w*.33,front+.28,z0+1.5),(1.1,.06,.9),0,I['smokeglass'],.5); box(g,(x+w*.33,front+.1,z0+.98),(1.3,.36,.06),0,I['steel'],.5)
        if fine: [box(g,(x+k*.46-.3,front+.235,z0+1.02),(.70,.03,1.74),0,I['wallpale'],.5) for k in(-1,1)]
        for x in stairs:
            n=rows*2; [box(g,(x,front+(i+.5)*(d-front)/n+(d-front)*.0,z0+(i+1)*(top-z0)/n/2-.2),(3.,(d-front)/n,(i+1)*(top-z0)/n+.4),0,I['palestone'],.4+.1*(i%2)) for i in range(n)]
            for s in(-1,1): a,b=A_([x+s*1.45,front,z0]),A_([x+s*1.45,d,top]); [rod(g,a+[0,0,h],b+[0,0,h],.03 if fine else .05,'steel',5) for h in((.5,.95) if fine else (.95,))]; [rod(g,a+(b-a)*k,a+(b-a)*k+[0,0,.95],.03 if fine else .05,'steel',5) for k in np.linspace(0,1,5 if fine else 2)]
        if fine:
            for x in np.arange(q0+1.5,q1-1,3.2): lathe(g,[(.10,0),(.10,.26),(.16,.28),(.16,.36)],7,I['blackmetal'],c=(x,.34,z0),smooth=False)
        out.append(S)
    return out[0],out[1],[pt('boatstage',sails[0][0],front-1.,z0+6.2)]
# ---------------------------------------------------------------- fountain
def lakefountain(line,rings,fan,pods=(),seed=4):
    """show fountain on a floating gangway: line of the gangway, rings [x, y, radius, height of the jets] at its ends, fan [x, y, heading of its plane in degrees, [[how far to the side a jet turns over, how high], ...]], pods [x, y, width, heading] moored beside it"""
    out=[]; P=A_(line); l=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]
    for fine in(0,1):
        S=H.Scene(); g=S.g('b'); r=np.random.default_rng(seed); u=np.linspace(0,l[-1],max(4,int(l[-1]/(2.4 if fine else 5.)))); C=np.c_[np.interp(u,l,P[:,0]),np.interp(u,l,P[:,1])]; C=np.c_[[np.convolve(np.pad(C[:,k],3,'edge'),np.ones(7)/7,'valid') if fine else C[:,k] for k in(0,1)]].T; sweep(g,A_([(-.62,-.30),(.62,-.30),(.62,.22),(-.62,.22)]),np.c_[C,0*u+.06],I['zincsteel'],rnd=.45)
        if fine:
            t=np.gradient(C,axis=0); t/=np.linalg.norm(t,axis=1)[:,None]; N=np.c_[-t[:,1],t[:,0]]
            for s in(-.50,.50): [rod(g,(*a,.40),(*b,.40),.055,'sheetgrey',5) for a,b in zip((C+N*s)[:-1],(C+N*s)[1:])]
            for p,n in zip(C,N): [rod(g,(*(p+n*s),.28),(*(p+n*s),.66),.035,'steel',5) for s in(-.50,.50)]; lathe(g,[(.13,.28),(.13,.44),(.09,.47)],7,I['blackmetal'],c=(*p,0),smooth=False)
        def strand(Q,r0,r1,seg):   # one jet: a thread that thickens and frays
            Q=A_(Q); k=np.linspace(0,1,len(Q)); rr=r0+(r1-r0)*k; n=3 if not fine else 5; a=np.arange(n)*2*np.pi/n; sweep(g,np.c_[np.cos(a),np.sin(a)],Q,I['foam'],up=(0,.02,1) if abs(Q[-1][2]-Q[0][2])<abs(Q[-1][0]-Q[0][0]) else (0,1,.02),smooth=True,scale=rr,rnd=r.random())
        def drop(p,v,w,L): v=A_(v); v=v/np.linalg.norm(v); a=np.cross(v,(.3,.2,.9)); a/=np.linalg.norm(a)+1e-9; b=np.cross(v,a); g.add(A_([p+a*w,p-a*w*.5+b*w*.87,p-a*w*.5-b*w*.87,p-v*L,p+v*L*.6]),[[1,0,3],[2,1,3],[0,2,3],[0,1,4],[1,2,4],[2,0,4]],None,I['foam'],float(r.random()),True)
        def veil(Q,low,d,k=1.,v0=0.,up=.25):   # drops that leave a jet: a sheet from it that thins out with the distance; up: how far above the jet it begins
            Q=A_(Q); m=len(Q); v=np.linspace(0,1,4); w=np.linspace(-1,1,m); V=np.stack([np.c_[Q[:,0]+d[0]*.16*t*(Q[:,2]-low),Q[:,1]+d[1]*.16*t*(Q[:,2]-low),Q[:,2]+up*(1-t)-(Q[:,2]-low)*t*k] for t in v]); uv=np.stack([np.broadcast_to(w,(4,m)),np.broadcast_to(v0+(.97-v0)*v[:,None],(4,m))],2); grid(g,V,I['spray'],uv=uv,rnd=float(r.random())); grid(g,V+[.25*d[1],-.25*d[0],0],I['spray'],uv=uv,rnd=float(r.random()),flip=True)
        x0,y0,a,J=fan; e=A_([np.cos(np.radians(a)),np.sin(np.radians(a))]); n_=A_([-e[1],e[0]]); box(g,(x0,y0,.25),(3.4,2.6,.5),0,I['zincsteel'],.5,T=None)
        for i,(dx,h) in enumerate(J):
            o=(i-(len(J)-1)/2)*.24; s=np.linspace(0,1.72,12 if not fine else 26); w=o+dx*s+.0*s; z=.5+h*(1-(s-1)**2); z=np.maximum(z,.05); Q=np.c_[x0+e[0]*w,y0+e[1]*w,z]; j=s<=1.02; strand(Q[j],.045 if fine else .09,.10 if fine else .17,0); q=Q[(s>=.50)&(s<=1.46)]; lo=q[:,2]*.42; veil(q,lo,e*np.sign(dx),v0=.34,up=0.); veil(q,q[:,2]+.9,e*np.sign(dx)*.0,v0=.50,up=0.); q=Q[(s>=.86)&(s<=1.62)]; veil(q,q[:,2]*.10,e*np.sign(dx),v0=.52,up=0.)
            for _ in range(70 if not fine else 420):
                t=.45+1.10*r.random(); c=A_([x0,y0])+e*(o+dx*t); zz=max(.1,.5+h*(1-(t-1)**2)); k=max(0,t-.5); fall=abs(r.normal())*k*.9; p=A_([*c,zz-min(fall,zz-.1)])+r.normal(size=3)*[.16,.16,.20]*(.2+k); drop(p,(e[0]*dx,e[1]*dx,-2*h*(t-1)-2*fall),r.uniform(.018,.040) if fine else r.uniform(.05,.09),r.uniform(.10,.30) if fine else .35)
        for x,y,R,h in rings:
            m_=16 if fine else 8; t=np.arange(m_+1)*2*np.pi/m_; grid(g,np.stack([np.c_[x+R*np.cos(t),y+R*np.sin(t),0*t+.30],np.c_[x+(R-1.3)*np.cos(t),y+(R-1.3)*np.sin(t),0*t+.30]]),I['zincsteel'],smooth=False,rnd=.5); [grid(g,np.stack([np.c_[x+q*np.cos(t),y+q*np.sin(t),0*t-.3],np.c_[x+q*np.cos(t),y+q*np.sin(t),0*t+.30]]),I['zincsteel'],smooth=True,rnd=.4,flip=f) for q,f in((R,True),(R-1.3,False))]
            for i in range(6):
                c=A_([x,y])+e*(i-2.5)*1.25; H_=h*(1-.05*abs(i-2.5)); z=np.linspace(.4,H_,6); strand(np.c_[c[0]+.02*z,0*z+c[1],z],.06 if fine else .11,.16 if fine else .24,0); k=np.linspace(-1,1,5)
                for b in(e,n_): v=np.linspace(0,1,4); grid(g,np.stack([np.c_[c[0]+b[0]*k*(.34+.55*(1-t_)),c[1]+b[1]*k*(.34+.55*(1-t_)),0*k+.2+t_*(H_+.3)] for t_ in v]),I['spray'],uv=np.stack([np.broadcast_to(k,(4,5)),np.broadcast_to(v[:,None]*.72,(4,5))],2),rnd=float(r.random()))
                for _ in range(24 if not fine else 150): q=r.random(); f=abs(r.normal())*.30*(1.1-q*.7); b=r.uniform(0,6.28); drop(A_([c[0]+np.cos(b)*f,c[1]+np.sin(b)*f,.2+H_*q]),(np.cos(b)*.2,np.sin(b)*.2,1 if f<.1 else -1),.022 if fine else .06,r.uniform(.08,.26))
        for x,y,w,a_ in pods: W=T((x,y,0),rz=np.radians(a_)); box(g,(0,0,.18),(w,w*.8,.62),0,I['zincsteel'],.5,T=W); box(g,(w*.1,0,.95),(w*.42,w*.36,.9),0,I['sheetgrey'],.5,T=W); [rod(g,(W@[a*w*.46,b*w*.37,.45,1])[:3],(W@[a*w*.46,b*w*.37,1.35,1])[:3],.03 if fine else .05,'steel',4) for a in(-1,1) for b in(-1,1)]
        out.append(S)
    return out[0],out[1],[pt('lakefountain',x0,y0,max(h for _,h in J)+1.)]
# ---------------------------------------------------------------- airliner
def airliner(L=46.6,span=44.4,R=1.88,lift=2.6,stripe='postred',tail='orangered',annex=(6.4,4.2)):
    """retired four-engined airliner without its engines, set on its wheels as a restaurant: nose towards -Y. Swept wings low on the body, tail fin in colour, and a plain box built on behind the wing. annex: length and height of that box"""
    out=[]; yn=-L*.5
    for fine in(0,1):
        S=H.Scene(); g=S.g('b'); n=10 if not fine else 20; a=np.arange(n)*2*np.pi/n; zc=lift+R
        y=np.r_[0,.35,1.0,2.1,3.6,5.6,L*.35,L*.66,L*.78,L*.88,L*.96,L]; k=np.r_[.06,.30,.52,.76,.94,1,1,1,.86,.60,.30,.10]; up=np.r_[-.42,-.36,-.26,-.14,-.03,0,0,0,.16,.46,.78,.98]*R*.9
        loft(g,[np.c_[R*q*np.cos(a),np.full(n,yn+v),zc+u+R*q*np.sin(a)*1.04] for v,q,u in zip(y,k,up)],'wallwhite',.6,flip=False)
        for s in(-1,1):   # wing, tailplane, cheat line, windows, doors
            def foil(x0,y0,c0,z0,t0,x1,y1,c1,z1,t1,mat):
                A=[(x0*s,y0,z0),(x0*s,y0+c0*.3,z0+t0),(x0*s,y0+c0,z0+t0*.1),(x0*s,y0+c0*.4,z0-t0*.5)]; B=[(x1*s,y1,z1),(x1*s,y1+c1*.3,z1+t1),(x1*s,y1+c1,z1+t1*.1),(x1*s,y1+c1*.4,z1-t1*.5)]; loft(g,[A,B],mat,.55,smooth=False,flip=s>0)
            yr=yn+L*.32; foil(R*.5,yr,9.6,zc-.95,.95,span*.19,yr+span*.19*.66,5.6,zc-.35,.55,'wallwhite'); foil(span*.19,yr+span*.19*.66,5.6,zc-.35,.55,span/2,yr+span*.5*.70,2.1,zc+1.15,.20,'wallwhite'); foil(R*.25,yn+L*.865,4.5,zc+1.05,.34,span*.16,yn+L*.965,1.9,zc+1.75,.14,'wallwhite')
            yy=np.linspace(yn+3.2,yn+L*.80,2 if not fine else 9); rr=R*1.012; z_=lambda h:(rr*np.sqrt(max(0,1-(h/R/1.04)**2)),zc+h)
            for h0,h1,mt in((-.02,.22,stripe),): x0,Z0=z_(h0); x1,Z1=z_(h1); V=np.stack([np.c_[0*yy+s*x0,yy,0*yy+Z0],np.c_[0*yy+s*x1,yy,0*yy+Z1]]); grid(g,V,I[mt],smooth=False,rnd=.5,flip=s>0)
            if fine:
                x0,Z0=z_(.42); x1,Z1=z_(.74)
                for v in np.arange(yn+6.6,yn+L*.76,.98): P=[(s*x0*1.004,v,Z0),(s*x0*1.004,v+.34,Z0),(s*x1*1.004,v+.34,Z1),(s*x1*1.004,v,Z1)]; g.add(A_(P),[[0,1,2,3] if s>0 else [3,2,1,0]],None,I['deepglass'],.4)
                for v in(yn+5.0,yn+L*.77): x0,Z0=z_(-.35); x1,Z1=z_(1.35); g.add(A_([(s*x0*1.006,v,Z0),(s*x0*1.006,v+.86,Z0),(s*x1*1.02,v+.86,Z1),(s*x1*1.02,v,Z1)]),[[0,1,2,3] if s>0 else [3,2,1,0]],None,I['sheetgrey'],.6)
                for j in(0,1,2): b=.24+j*.42; P=[(s*np.sin(t)*R*.80,yn+2.25+.42*(1-np.cos(t)),zc+h) for t,h in((b,.72),(b+.36,.70),(b+.34,1.14),(b,1.20))]; g.add(A_(P)*[1,1,1]+[0,-.16,0],[[0,1,2,3] if s>0 else [3,2,1,0]],None,I['deepglass'],.3)
            for v,x in((yn+L*.47,3.3),): [lathe_wheel(g,(s*(x+o),v+e,.55),.55,.36,fine) for o in(-.38,.38) for e in(-.62,.62)]; rod(g,(s*x,v,.6),(s*x*.86,v,zc-1.1),.14,'steel',6)
        [lathe_wheel(g,(o,yn+5.6,.44),.44,.26,fine) for o in(-.3,.3)]; rod(g,(0,yn+5.6,.5),(0,yn+5.9,zc-1.6),.10,'steel',6)
        F=[(yn+L*.80,zc+R*.86),(yn+L*.90,zc+R+2.6),(yn+L*.985,zc+R+6.7),(yn+L*1.045,zc+R+6.7),(yn+L*.995,zc+R*.9)]; [g.add(A_([(s*.13*(1 if i in(0,1,4) else .5),p,q) for i,(p,q) in enumerate(F)]),[[0,1,2,3,4][::-s]],None,I[tail],.5) for s in(-1,1)]; [quad(g,[(-.10,*F[i]),(.10,*F[i]),(.10,*F[(i+1)%5]),(-.10,*F[(i+1)%5])],tail) for i in range(4)]
        w,h=annex; W=(-(R+w/2)*.96,yn+L*.63,0); box(g,(W[0],W[1],lift+h/2-.4),(w,11.5,h),0,I['sheetgrey'],.5); box(g,(W[0],W[1],lift+h-.3),(w+.3,11.8,.2),0,I['zincsteel'],.5); [rod(g,(W[0]+i*w*.42,W[1]+j*5.2,0),(W[0]+i*w*.42,W[1]+j*5.2,lift),.14,'steel',6) for i in(-1,1) for j in(-1,0,1)]; pane(g,(W[0]-w/2-.03,W[1]+5.2),(W[0]-w/2-.03,W[1]-5.2),lift+.7,lift+h-1.,'smokeglass',7,1,.4)
        m=10; [box(g,(W[0]-w/2-1.1,W[1]-5.+i*.42,(i+.5)*lift/m-.1),(1.5,.40,.10),0,I['steel'],.5) for i in range(m if fine else 0)]
        out.append(S)
    return out[0],out[1],[]
# ---------------------------------------------------------------- what stands round the lake
TOWN=[((10.5,9.5,6.4),'facade_house','flat','roof_green'),((9.5,10.,9.2),'facade_white','flat','roof_green'),((10.,9.,6.2),'facade_tan','flat','roof_grey'),((11.,10.,9.4),'facade_brick','flat','roof_green'),((9.8,8.6,4.4),'facade_house','hip','redroof'),((10.4,9.2,4.2),'facade_white','hip','skypaint'),((12.5,10.5,12.4),'facade_white','flat','roof_grey'),((13.,11.,12.8),'facade_brick','flat','milkroof'),((9.6,8.8,4.3),'facade_tan','hip','leadroof')]
def townhouses(at):
    """close-set houses of a quarter of low flats: two to four storeys, most of them with flat roofs sealed in green or grey behind a low wall, with a stair hut and a water tank on top, a few small ones under hipped sheets in red or blue. at: [x, y, z, turn in degrees, kind 0 to 8, size]"""
    S=H.Scene()
    for i,((w,d,h),mt,rf,rm) in enumerate(TOWN):
        p=[a for a in at if a[4]==i]
        if not p: continue
        m=M(); q=np.array([(-w/2,-d/2),(w/2,-d/2),(w/2,d/2),(-w/2,d/2)]); s=np.r_[0,np.cumsum([w,d,w,d])]; top=h+(.9 if rf=='flat' else 0); m.add(np.r_[np.c_[q,np.full(4,-3.)],np.c_[q,np.full(4,h)]],[[j,(j+1)%4,4+(j+1)%4,4+j] for j in range(4)],[[(s[j],-3),(s[j+1],-3),(s[j+1],h),(s[j],h)] for j in range(4)],I[mt],.2+.08*i)
        if rf=='flat':
            e=q*(1-.44/min(w,d)); wl='wallwhite' if 'white' in mt else 'brownbrick' if 'brick' in mt else 'beigepaint'; V=np.r_[np.c_[q,np.full(4,h)],np.c_[q,np.full(4,top)],np.c_[e,np.full(4,top)],np.c_[e,np.full(4,h+.05)]]; m.add(V,[[b+j,b+(j+1)%4,b+4+(j+1)%4,b+4+j] for b in(0,4,8) for j in range(4)],None,I[wl],.5); m.add(np.c_[e,np.full(4,h+.05)],[[0,1,2,3]],None,I[rm],.3+.05*i); box(m,(w*.22,d*.20,h+1.25),(3.1,2.7,2.4),0,I[wl],.4); box(m,(w*.22,d*.20,h+2.5),(3.5,3.1,.14),0,I[rm],.4); lathe(m,[(.75,0),(.80,1.2),(.5,1.5)],7,I['boomyellow' if i%2 else 'skypaint'],c=(w*.22,d*.20,h+2.57),smooth=True)
            [bar(m,A_(a),A_(b),h*k-.1,h*k+.12,.35,wl,0,.5) for k in((.5,) if h<7 else (.36,.68)) for a,b in((q[0],q[1]),)]
        else: e=q*1.09; k=d*.42; V=np.r_[np.c_[e,np.full(4,h-.1)],[(-w/2+k,0,h+d*.24),(w/2-k,0,h+d*.24)]]; m.add(V,[[0,1,5,4],[1,2,5],[2,3,4,5],[3,0,4]],None,I[rm],.5); m.add(np.c_[e,np.full(4,h-.1)],[[3,2,1,0]],None,I['wallpale'],.5)
        S.lib[f'town{i}']=('m',m); S.put(f'town{i}',[T((x,y,z),rz=np.radians(a),s=(k,k,.85+.15*k)) for x,y,z,a,_,k in p])
    box(S.g('b'),(at[0][0],at[0][1],at[0][2]-2.),(.1,.1,.1),0,I['concrete']); return S,None,[]
def wallsign(text='',e=1.6,pitch=1.5,mat='cleanwhite'):
    """separate letters e high fixed to a wall that faces the front, as a building carries its name"""
    from cape import write,LATIN; from peacefield import spaced
    for c,k in dict(H=[(.14,1,.14,0),(.86,1,.86,0),(.14,.5,.86,.5)],U=[(.14,1,.14,.22),(.86,1,.86,.22),(.14,.22,.34,.0),(.34,.0,.66,.0),(.66,.0,.86,.22)],L=[(.16,1,.16,0),(.16,0,.84,0)]).items(): LATIN.setdefault(c,k)
    S=H.Scene(); write(S.g('b'),np.eye(4),text,spaced(text,pitch,e/2),e,mat,t=.14,deep=.18); return S,None,[]
def golfnet(line,h=42.,every=15.,foot=0.,mat='jadepaint'):
    """high net of a golf range: steel masts with cross pieces along a line and green net between them"""
    S=H.Scene(); g=S.g('b'); P=A_(line); l=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]; u=np.linspace(0,l[-1],max(2,int(l[-1]/every)+1)); C=np.c_[np.interp(u,l,P[:,0]),np.interp(u,l,P[:,1])]
    for p in C: [rod(g,(p[0]+a,p[1]+b,foot),(p[0]+a*.4,p[1]+b*.4,foot+h),.22,mat,4) for a,b in((-.9,0),(.9,0),(0,.9))]; [rod(g,(p[0]-.9*k,p[1],foot+z),(p[0]+.9*k,p[1],foot+z),.10,mat,3) for z,k in zip(np.arange(3,h,5.),np.linspace(1,.4,int(h/5)+1))]
    for a,b in zip(C[:-1],C[1:]):
        L=float(np.linalg.norm(b-a)); V=A_([(*a,foot+2),(*b,foot+2),(*b,foot+h),(*a,foot+h)])
        for e in(1,-1): g.add(V,[[0,1,2,3][::e]],[[(0,0),(L,0),(L,h),(0,h)][::e]],I['netting'],.5)
        [rod(g,(*a,foot+z),(*b,foot+z),.11,mat,3) for z in(h,h*.66,h*.33)]
    return S,None,[]
def monorail(line,top=12.,foot=0.,every=30.,gap=3.7):
    """two concrete beams of a straddle monorail on single columns with a crosshead: line of its middle, height of the beams' upper edge"""
    S=H.Scene(); g=S.g('b'); P=A_(line); l=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]; u=np.linspace(0,l[-1],max(2,int(l[-1]/10)+1)); C=np.c_[np.interp(u,l,P[:,0]),np.interp(u,l,P[:,1])]; C=np.c_[[np.convolve(np.pad(C[:,k],4,'edge'),np.ones(9)/9,'valid') for k in(0,1)]].T; t=np.gradient(C,axis=0); t/=np.linalg.norm(t,axis=1)[:,None]; N=np.c_[-t[:,1],t[:,0]]
    for s in(-1,1): sweep(g,A_([(-.43,-1.6),(.43,-1.6),(.43,0),(-.43,0)]),np.c_[C+N*s*gap/2,0*u+top],I['palestone'],rnd=.6)
    for i in range(1,len(C),max(1,int(every/10))): a=np.arctan2(N[i][1],N[i][0]); W=T((*C[i],0),rz=a); box(g,(0,0,top-2.1),(gap+1.5,1.5,1.1),0,I['concrete'],.5,T=W); box(g,(0,0,(top-2.6+foot)/2),(1.7,1.5,top-2.6-foot),0,I['concrete'],.5,T=W)
    return S,None,[]
def lathe_wheel(g,c,r,w,fine):
    """wheel whose axle lies along X"""
    n=12 if fine else 6; a=np.arange(n)*2*np.pi/n; P=lambda x,k:np.c_[np.full(n,c[0]+x),c[1]+r*k*np.cos(a),c[2]+r*k*np.sin(a)]; loft(g,[P(-w/2,.82),P(-w/2*.8,1),P(w/2*.8,1),P(w/2,.82)],'blackmetal',.4,smooth=False)
MAKE=dict(lakebank=lakebank,deckway=deckway,swanboats=swanboats,boatstage=boatstage,lakefountain=lakefountain,airliner=airliner,townhouses=townhouses,golfnet=golfnet,wallsign=wallsign,monorail=monorail)
