"""Expo Science Park, Daejeon: the tower of granite and steel, the round court it stands in, the halls left from the 1993 exposition on either side and the jet plaza in front.
Makers follow landmarks.py: local axes front = -Y, x right, z up, metres, returning (far, near, parts). z=0 of the tower and of the court is the floor of the inner court; the ground outside lies RIM above it.
Heights and radii of the tower come from three photographs solved together, scaled by its height of 93 m."""
import numpy as np, hanok as H
from kit import *
from parts import I
from sights import face,rod,slab
from memorial import poly3,taper,pt
from works import beam
def prism(*a,**k): import landmarks as L; return L.prism(*a,**k)
RIM=1.25; TAU=2*np.pi; SKIN='satinsteel'
def turn(g,prof,mat,a0=0.,a1=TAU,n=48,smooth=True,z=0.,rnd=None):
    """surface of revolution over an arc; the outside is on the right hand of the profile, which runs from low to high on an outer wall"""
    q=np.asarray(prof,float); a=np.linspace(a0,a1,n+1); P=np.stack([np.stack([r*np.cos(a),r*np.sin(a),0*a+h+z],1) for r,h in q]); d=np.diff(q,axis=0); m=(a[1:]+a[:-1])/2
    to=np.stack([np.stack([dz*np.cos(m),dz*np.sin(m),0*m-dr],1) for dr,dz in d]); face(g,P,mat,to,smooth=smooth,rnd=rnd)
def words(g,W,text,at,e,y,mat='white',t=.12):
    """raised Hangul like prison.letters, with the closing chieut its table lacks"""
    import prison as Q
    for i,c in enumerate(text):
        x,z,_=at(i); n=ord(c)-0xAC00; st=Q.syllable(c)
        if n%28==23: st=Q.syllable(chr(0xAC00+n-23+16))[:-4]+[(.18+.68*a,.34*b,.18+.68*c_,.34*d) for a,b,c_,d in Q.JAMO['ㅊ']]
        for s in st: p,q=(np.array(s).reshape(2,2)-.5)*e+[x,z]; L=np.linalg.norm(q-p); u=(q-p)/L; box(g,(0,0,0),(L+t*e*.8,.05,t*e),0,I[mat],.5,T=W@frame(((p+q)[0]/2,y,(p+q)[1]/2),(u[0],0,u[1]),(0,1,0),(-u[1],0,u[0])))
def side(k,z=0.): a=(k-1)*np.pi/2; o=np.array([np.cos(a),np.sin(a),0]); return frame((0,0,z),(-o[1],o[0],0),-o,(0,0,1.))   # k=0 looks along -y; in this frame x runs along the face and -y points out
# ------------------------------------------------------------------ the tower
BODY=lambda z:10.19-.0787*np.asarray(z,float); CONE=lambda z:.108*(93.-np.asarray(z,float)); TOP=33.8
WIDE=[(3.7,.86),(8.,1.2),(12.3,1.5),(16.6,1.9),(20.9,2.28),(25.2,2.72),(29.5,3.15)]     # half width of the smooth band beside the red strip, by the height where it begins
FACES=[(3.7,8.,10.08),(8.,16.6,9.30),(16.6,25.2,8.42),(25.2,39.9,7.62)]                  # the band stands upright and steps back every other course group
HULL=np.array([(15.28,43.1),(15.72,42.45),(16.02,41.6),(16.15,40.7),(16.15,39.7),(16.0,38.8),(15.65,38.0)])[::-1]; HN=np.gradient(HULL,axis=0); HN=np.stack([HN[:,1],-HN[:,0]],1); HN/=np.linalg.norm(HN,axis=1)[:,None]
ROOF=[(15.34,43.1),(14.75,43.6),(13.7,43.98),(12.2,44.2),(9.6,44.25)]; BOWL=[(10.7,36.08),(12.2,36.12),(13.4,36.3),(14.4,36.66),(15.15,37.22),(15.65,38.0)]
def red_strip(g,W,d,z0,z1,cols,w,row=.86,lite=False,tilt=0.):
    """red-framed glazing d out from the axis between two heights"""
    if tilt: c=np.cos(tilt); W=W@frame((0,-d,z0),(1.,0,0),(0,np.cos(tilt),-np.sin(tilt)),(0,np.sin(tilt),np.cos(tilt))); d,z1,z0=0.,(z1-z0)/c,0.
    h=z1-z0; tilt and [box(g,(s*(w/2+.12),-d-.09,(z0+z1)/2),(.12,.28,h),0,I[SKIN],T=W) for s in(-1,1)]
    box(g,(0,-d-.03,(z0+z1)/2),(w,.10,h),0,I['wineglass'],T=W)
    if lite: return
    for x in np.linspace(-w/2,w/2,cols+1): box(g,(x,-d-.09,(z0+z1)/2),(.10,.16,h),0,I['wineframe'],0.,T=W)
    n=max(1,int(round(h/row))); [box(g,(0,-d-.10,z0+h*i/n),(w+.10,.16,.10),0,I['wineframe'],0.,T=W) for i in range(n+1)]
def _stone(u):
    m=M(); b,e,o=.045,.022,.05; V=[(-.5+b,0,-.5+b),(.5-b,0,-.5+b),(.5-b,0,.5-b),(-.5+b,0,.5-b),(-.5+e/2,o,-.5+e/2),(.5-e/2,o,-.5+e/2),(.5-e/2,o,.5-e/2),(-.5+e/2,o,.5-e/2)]
    F=[(0,1,2,3),(4,5,1,0),(5,6,2,1),(6,7,3,2),(7,4,0,3)]; m.add(V,[list(f) for f in F],[[(u*1.5+.75,.31)]*4 for _ in F],I['palegranite'],.5); return m
def _half_ring():
    """half of the observation ring round its front: the plain plate with two portholes and the upright box, ribs with glass to both sides as far as the narrow plates of the two other sides, a smooth roof, a bowl with round lights below, the wall of the opening in the middle and the bridges to the tower"""
    g=M(); D=np.radians; f0=-90.; pl=12.2; step=65.6/9; end=pl+10*step; polar=lambda a,r,z:(r*np.cos(a),r*np.sin(a),z); on=lambda h,o:np.array([np.interp(h,np.arange(7),HULL[:,i]+HN[:,i]*o) for i in(0,1)]); a0,a1=D(f0-90),D(f0+90)
    turn(g,HULL+HN*.10,'polishsteel',D(f0-pl),D(f0+pl),6); [turn(g,HULL+HN*.14,SKIN,D(f0+min(s*end,s*90)),D(f0+max(s*end,s*90)),2) for s in(-1,1)]
    v=np.array([-.38,-.26,0,.26,.38]); b=np.array([-.05,.25,.36,.25,-.05])
    for s0 in(-1,1):
        b0,b1=sorted((D(f0+s0*pl),D(f0+s0*end))); turn(g,HULL+HN*-.10,'glass',b0,b1,20)
        for h in(1.2,2.15,4.0): p=on(h,.02); turn(g,[(p[0]-.05,p[1]-.06),(p[0]+.06,p[1]-.06),(p[0]+.06,p[1]+.06),(p[0]-.05,p[1]+.06)],'polishsteel',b0,b1,20,smooth=False)
        for i in range(11):
            a=D(f0+s0*(pl+step*i)); P=np.array([[(lambda q,t:(q[0]*np.cos(t),q[0]*np.sin(t),q[1]))(HULL[k]+HN[k]*o*(.45 if k==6 else 1),a+s/HULL[k,0]) for s,o in zip(v,b)] for k in range(7)]); to=np.array([[(np.cos(a)*(HN[k,0]),np.sin(a)*HN[k,0],HN[k,1]) for _ in range(4)] for k in range(6)]); face(g,P,'polishsteel',to,smooth=True)
        a=D(f0+s0*7.8); p=on(3.0,0.); n=on(3.0,1.)-p; n/=np.linalg.norm(n); z=np.array([n[0]*np.cos(a),n[0]*np.sin(a),n[1]]); x=np.array([-np.sin(a),np.cos(a),0]); W=frame(polar(a,p[0],p[1]),x,np.cross(z,x),z)   # porthole
        m=M(); lathe(m,[(1.02,.0),(1.02,.22),(.86,.25),(.82,.10)],16,I['polishsteel'],cap=False); g.merge(m,W); t=np.arange(16)/16*TAU; m=M(); m.add(np.c_[np.cos(t)*.84,np.sin(t)*.84,0*t+.14],[[0,i,i+1] for i in range(1,15)],None,I['glass'],.4); g.merge(m,W)
    turn(g,ROOF[::-1],SKIN,a0,a1,36); turn(g,[(15.24,43.02),(15.50,43.04),(15.50,43.16),(15.30,43.2)],SKIN,a0,a1,36,smooth=False)
    turn(g,BOWL,SKIN,a0,a1,36); [turn(g,[(r,z-.012),(r+.05,z-.004)],'blackmetal',a0,a1,36) for r,z in((14.72,36.86),)]; turn(g,[(9.6,44.25),(9.6,39.4),(10.0,37.6),(10.45,36.5)],'metal',a0,a1,18,smooth=False)
    for r,z,w in((10.58,36.06,.17),(11.5,36.07,.11)): turn(g,[(r+w,z+.06),(r+.5*w,z-.5*w),(r-.5*w,z-.5*w),(r-w,z+.10 if r>11 else z+.5)][::-1],'polishsteel',a0,a1,36)
    turn(g,[(13.95,36.43),(14.12,36.50)],'blackmetal',a0,a1,36); turn(g,[(15.55,37.85),(15.82,37.95),(15.82,38.16),(15.6,38.22)],'polishsteel',a0,a1,36,smooth=False)
    for i in range(-5,5):   # round lights let into the bowl
        a=D(f0+18*i); z=float(np.interp(12.95,[q[0] for q in BOWL],[q[1] for q in BOWL])); lathe(g,[(.47,z-.09),(.47,z+.15)],12,I['blackmetal'],c=polar(a,12.95,0),cap=True); lathe(g,[(.66,z+.06),(.62,z-.12),(.50,z-.13),(.46,z+.06)],12,I['polishsteel'],c=polar(a,12.95,0),cap=False)
    W=side(0); box(g,(0,-13.1,43.0),(1.7,6.5,2.5),0,I[SKIN],T=W); box(g,(0,-16.2,42.55),(1.7,.5,3.4),.02,I[SKIN],T=W); box(g,(0,-16.47,42.0),(1.66,.02,.05),0,I['steel'],T=W)
    box(g,(0,-7.9,41.7),(6.3,5.0,4.4),0,I[SKIN],T=W); [box(g,(e*3.17,-7.7,41.8),(.06,2.6,1.9),0,I['glass'],T=W) for e in(-1,1)]
    W=side(1); box(g,(0,-7.7,42.0),(2.5,5.4,3.6),0,I[SKIN],T=W); [box(g,(e*1.27,-7.9,42.1),(.06,2.6,1.9),0,I['glass'],T=W) for e in(-1,1)]
    return g
def science_tower():
    F,N=H.Scene(),H.Scene(); D=np.radians
    for S,fine in((F,False),(N,True)):
        g=S.g('b'); ns=48 if fine else 24
        Z=np.r_[-1.5,2.62,2.64,3.7,np.repeat([z for z,_ in WIDE[1:]],2)+np.tile([-.01,.01],6),TOP]; az=np.unique(np.r_[np.linspace(0,TAU,(96 if fine else 48)+1),[k*np.pi/2+s*np.arcsin((w+e)/BODY(z)) for k in range(5) for s in(-1,1) for z,w in WIDE+[(1.3,1.95)] for e in(-.01,.03)]]); az=az[(az>=0)&(az<=TAU)]   # what lies behind the stones, let in behind the smooth bands
        def back(z):
            r=np.full(len(az),float(BODY(z))-(.085 if fine else 0)); w=next((w for q,w in WIDE[::-1] if z>q),0); d=next((q for a,b,q in FACES if a<=z<b),99.); e=(az+np.pi/4)%(np.pi/2)-np.pi/4; i=(np.abs(r*np.sin(e))<w)&(w>0); r[i]=np.minimum(r[i],(d-.25)/np.cos(e[i])); i=np.abs(r*np.sin(e))<1.95; r[i]=np.minimum(r[i],8.4) if z<2.63 else r[i]; return np.stack([r*np.cos(az),r*np.sin(az),0*az+z],1)
        P_=np.stack([back(z) for z in Z]); m_=(az[1:]+az[:-1])/2; face(g,P_,'greybrick' if fine else 'palegranite',np.tile(np.stack([np.cos(m_),np.sin(m_),0*m_],1),(len(Z)-1,1,1)),smooth=False,uv=None if fine else np.stack([np.stack([az/TAU*96,0*az+z/1.075*.62],1) for z in Z])); turn(g,[(BODY(TOP),TOP),(6.,TOP)],'palegranite',n=24)
        turn(g,[(CONE(33.),33.),(CONE(49.6),49.6)],SKIN,n=ns//2,smooth=False)
        if fine:   # cladding of the cone in rings with a sunk joint
            Z=np.linspace(49.6,86.,18)
            for a,b in zip(Z[:-1],Z[1:]): turn(g,[(CONE(a)-.05,a),(CONE(a),a+.05),(CONE(b-.05),b-.05),(CONE(b)-.05,b)],SKIN,n=24,smooth=True,rnd=.35+.3*((a*7.3)%1))
            turn(g,[(CONE(86.)-.04,86.),(CONE(86.04),86.04),(CONE(89.)+.02,89.),(CONE(89.05)-.04,89.05),(.07,92.4),(.03,93.)],SKIN,n=12)
        else: turn(g,[(CONE(49.6),49.6),(CONE(75.),75.),(.05,93.)],SKIN,n=16)
        for k in range(4):
            W=side(k); red=k%2==0   # the two other sides have a band of plain coursed stone and plain sheets
            for i,(z0,w) in enumerate(WIDE):   # upright band of smooth stone, one slab to each side of the strip
                z1=z0+4.3; d=next(q for a,b,q in FACES if a-.1<=z0<b-.1)
                if not red:
                    m=max(1,int(round(w*2/1.5))) if fine else 1; c_=4 if fine else 1; [box(g,(-w+(q_+.5)*2*w/m,-d+.9+.008*((q_*7+e_*3)%3),z0+(e_+.5)*4.3/c_),(2*w/m-.02*fine,1.8,4.3/c_-.02*fine),.02*fine,I['palegranite'],T=W) for q_ in range(m) for e_ in range(c_)]
                elif fine: [box(g,(s*(w+.86)/2,-d+.9,(z0+z1)/2),(w-.86-.02,1.8,4.28),.02,I['palegranite'],T=W) for s in(-1,1) if w>.9]; box(g,(0,-d+1.18,(z0+z1)/2),(1.72,1.76,4.3),0,I['palegranite'],T=W); w<.9 and [box(g,(s*.69,-d+.4,(z0+z1)/2),(.34,.8,4.3),0,I['palegranite'],T=W) for s in(-1,1)]
                else: box(g,(0,-d+1.18,(z0+z1)/2),(2*w-.02,1.76,4.3),0,I['palegranite'],T=W); [box(g,(s*(w+.52+.34*(w>.9))/2,-d+.9,(z0+z1)/2),(w-.52-.34*(w>.9),1.8,4.3),0,I['palegranite'],T=W) for s in(-1,1)]
                for s_ in(-1,1):   # cheek of the stones where the band lies deeper than they do
                    q=[(z,np.sqrt(BODY(z)**2-w*w)) for z in np.linspace(z0,z1,5)]; [poly3(g,(lambda v:[(W@np.r_[p,1.])[:3] for p in(v if s_<0 else v[::-1])])([(s_*w,-d+.2,za),(s_*w,-ra,za),(s_*w,-rb,zb),(s_*w,-d+.2,zb)]),'palegranite') for (za,ra),(zb,rb) in zip(q[:-1],q[1:]) if min(ra,rb)>d-.15]
                if not red: continue
                if z0>5: red_strip(g,W,d-.27,z0,z1,2,1.66,lite=not fine)
                else: red_strip(g,W,d-.27,z0,z1-.05,1,.95,lite=not fine)
            if red:
                box(g,(0,-6.45,36.9),(6.3,1.8,6.2),0,I[SKIN],T=W); [box(g,(s*2.02,-6.7,36.9),(2.26,1.8,6.2),0,I[SKIN],T=W) for s in(-1,1)]; box(g,(0,-6.72,36.45),(1.8,1.8,1.5),0,I[SKIN],T=W); red_strip(g,W,7.36,TOP,35.7,2,1.66,lite=not fine); red_strip(g,W,7.36,37.2,39.5,2,1.66,lite=not fine); [box(g,(s*2.98,-7.2,38.2),(.72,1.7,10.4),0,I[SKIN],T=W) for s in(-1,1)]
            else: box(g,(0,-5.35,38.6),(5.6,1.7,9.8),0,I[SKIN],T=W); [box(g,(s*2.6,-5.5,38.6),(.5,1.8,9.8),0,I['polishsteel'],T=W) for s in(-1,1)]
            for zt,r,w,u in((83.4,1.55,.42,.27),(74.6,2.51,.80,.55),(65.6,3.5,.86,.55),(56.8,4.4,1.26,.96),(48.2,5.45,1.26,.96)):   # pairs of upright sheets beside the glazing that stand proud of the cone at their head
                zb=max(93-r/.108,43.); [box(g,(s*(w+u)/2,-r/2,(zt+zb)/2),(w-u,r,zt-zb),0,I[SKIN],T=W) for s in(-1,1)] if red else box(g,(0,-r/2,(zt+zb)/2),(2*w,r,zt-zb),0,I[SKIN],T=W)
            for z0,z1,w,c in((74.7,83.3,.46,1),(57.0,74.5,1.0,2),(44.5,56.8,1.8,2)) if red else (): red_strip(g,W,CONE(z0)+.03,z0,z1,c,w,row=.62,lite=not fine,tilt=np.arctan(.108))   # lies on the cone and runs on between the sheets
            for a in(22.5,45.,67.5):   # the small upper observatory
                t=D(a+90*k); r=float(CONE(55.65)); o=np.array([np.cos(t),np.sin(t),0]); q=np.arctan(.108); up=np.array([0,0,np.cos(q)])-o*np.sin(q); y=np.cross(up,(-o[1],o[0],0)); Q=frame(o*r+[0,0,55.65],(-o[1],o[0],0),y,up); box(g,(0,-.02,0),(1.16,.14,2.0),0,I['glass'],T=Q); fine and [box(g,(x,-.06,z),(a_,.18,b_),0,I['metal'],T=Q) for x,z,a_,b_ in((-.62,0,.12,2.2),(.62,0,.12,2.2),(0,1.04,1.3,.12),(0,-1.04,1.3,.12))]
            for s in(-1,):   # fins that carry the ring
                t=D(22.5+90*k); 
                for t_ in(t,t+D(45)): o=np.array([np.cos(t_),np.sin(t_),0]); x=np.array([-o[1],o[0],0]); q=[(o*3.6+[0,0,z],o*(6.05+.17*(48.2-z))+[0,0,z]) for z in(48.2,43.9)]; A=[q[1][0]-x*.38,q[1][0]+x*.38,q[1][1]+x*.38,q[1][1]-x*.38]; B=[q[0][0]-x*.38,q[0][0]+x*.38,q[0][1]+x*.38,q[0][1]-x*.38]; A,B=(A[::-1],B[::-1]); taper(g,A,B,SKIN,SKIN); poly3(g,A[::-1],SKIN)
            # way in: a deep porch cut through the lowest courses
            d=float(BODY(1.3)); box(g,(0,-d+1.45,1.3),(3.9,.2,3.9),0,I['dark'],T=W); [box(g,(s*2.05,-d+.62,1.2),(.24,1.5,3.6),0,I['palegranite'],T=W) for s in(-1,1)]; box(g,(0,-d+.62,2.80),(4.3,1.5,.34),0,I['palegranite'],T=W); box(g,(0,-d+.4,-.35),(4.0,2.2,.74),0,I['slab'],T=W); box(g,(0,-d+.55,3.36),(4.3,1.3,.70),0,I['palegranite'],T=W)
            box(g,(0,-d+1.30,1.10),(2.3,.10,2.2),0,I['pane'],T=W)
            if fine: [box(g,(x,-d+1.22,1.10),(.10,.12,2.2),0,I['steel'],T=W) for x in(-1.15,-.02,1.15)]; [box(g,(0,-d+1.22,z),(2.4,.12,.10),0,I['steel'],T=W) for z in(.08,2.2)]
            if k==0: box(g,(0,-d+.95,2.38),(2.6,.12,.44),0,I['navy'],T=W); fine and words(g,W,'한빛탑',lambda i:((i-1)*.62,2.38,0),.32,-d+.87,'white',.12)
            if k==3: [box(g,(x,-d-1.,1.25),(.10,2.6,2.5),0,I['pane'],T=W) for x in(-1.7,1.7)]; box(g,(0,-d-2.3,1.25),(3.4,.10,2.5),0,I['pane'],T=W); box(g,(0,-d-1.,2.62),(3.9,3.0,.22),0,I['satinsteel'],T=W); [box(g,(x,-d-2.3,1.25),(.10,.14,2.5),0,I['satinsteel'],T=W) for x in(-1.7,-.6,.6,1.7)]
        S.lib['hring']=('m',_half_ring()) if fine else None
        if fine: S.put('hring',[T((0,0,0),rz=k*np.pi) for k in range(2)])
        else:
            del S.lib['hring']; turn(g,HULL,'glass',n=36); turn(g,ROOF[::-1],SKIN,n=24); turn(g,BOWL,SKIN,n=24); turn(g,[(9.6,44.25),(9.6,39.4),(10.0,37.6),(10.7,36.08)],'metal',n=24)
            for k in range(4):
                W=side(k); pl_=12.2 if k%2==0 else 4.9; turn(g,HULL+HN*.1,'polishsteel',D(-90+90*k-pl_),D(-90+90*k+pl_),3)
                if k%2==0: box(g,(0,-13.1,43.0),(1.7,6.5,2.5),0,I[SKIN],T=W); box(g,(0,-16.2,42.55),(1.7,.5,3.4),0,I[SKIN],T=W); box(g,(0,-7.9,41.7),(6.3,5.0,4.4),0,I[SKIN],T=W)
                else: box(g,(0,-7.7,42.0),(2.5,5.4,3.6),0,I[SKIN],T=W)
                for i in range(11): a=D(-90+90*k+(12.2+65.6/9*i if k%2==0 else 4.9+65.6/9*i)); q=[np.array([r*np.cos(a),r*np.sin(a),z]) for r,z in (HULL+HN*.2)[[0,2,3,4,5,6]]]; [beam(g,u,v,.72,.3,'metal') for u,v in zip(q[:-1],q[1:])]
        if fine:   # the granite, stone by stone
            for v in range(4): S.lib[f'hstone{v}']=('m',_stone(v))
            r3=np.random.default_rng(93); bed=[-.6,.475,1.55,2.625]+[3.7+1.075*i for i in range(29)]; Q=[[],[],[],[]]; half=TAU/64/2
            for i,(z0,z1) in enumerate(zip(bed[:-1],bed[1:])):
                zc=(z0+z1)/2; r=float(BODY(zc)); lim=next((w for z,w in WIDE[::-1] if zc>z),2.17 if zc<2.7 else 0.)
                for j in range(64):
                    a=(j+.5*(i%2))*TAU/64; k=round((a+np.pi/2)/(np.pi/2)); a0=-np.pi/2+k*np.pi/2; u=r*np.sin(a-a0); w=r*np.tan(half); lo,hi=abs(u)-w,abs(u)+w
                    if lim and hi<lim+.15: continue
                    if lim and lo<lim: c=(hi+lim)/2; w=(hi-lim)/2; a=a0+np.sign(u or 1)*np.arcsin(c/r)
                    o=np.array([np.cos(a),np.sin(a),0]); q=np.arctan(.0787); up=np.array([0,0,np.cos(q)])-o*np.sin(q); x=np.array([-o[1],o[0],0]); m=frame(o*(r+r3.uniform(-.012,.012))+[0,0,zc],x,np.cross(up,x),up); m[:3,0]*=2*w; m[:3,2]*=1.075; Q[r3.integers(4)].append(m)
            for v in range(4): S.put(f'hstone{v}',Q[v])
    return F,N,[pt('jeonmang',5.,-16.2,41.5),pt('cheomtap',0,-3.,68.)]
# ------------------------------------------------------------------ the round court
def flat(g,prof,mat,a0=0.,a1=TAU,n=96,rnd=None):
    """rings of paving or their risers over an arc, paved in plan so that joints run straight through"""
    q=np.asarray(prof,float); a=np.linspace(a0,a1,n+1)
    for (r0,z0),(r1,z1) in zip(q[:-1],q[1:]):
        P=np.stack([np.stack([r*np.cos(a),r*np.sin(a),0*a+z],1) for r,z in((r0,z0),(r1,z1))]); up=abs(r1-r0)>1e-6; m=(a[1:]+a[:-1])/2; to=np.array([0,0,1.]) if up else np.stack([np.cos(m),np.sin(m),0*m],1)*(-1 if r0>9 and z1>z0 else 1)
        face(g,P,mat,to,uv=P[...,:2] if up else np.stack([np.stack([a*r0,0*a+z],1) for z in(z0,z1)]),rnd=rnd)
GAP=lambda r:np.arcsin(min(3.45/r,.99))
def round_court():
    """sunken court round the tower: a dark ring in the paving, a battered granite wall with four flights of steps, the wide outer ring with its arcs, and stone posts with painted tops along the rim"""
    F,N=H.Scene(),H.Scene()
    for S,fine in((F,False),(N,True)):
        g=S.g('b'); n=96 if fine else 48; q=TAU/4
        flat(g,[(8.,0),(17.2,0)],'ashlar',n=n); flat(g,[(17.2,.004),(22.8,.004)],'asphalt',n=n); flat(g,[(22.8,0),(26.6,0)],'ashlar',n=n)
        if fine: [flat(g,[(r,.012),(r+.16,.012)],'granite',n=n) for r in(17.15,22.7)]; [flat(g,[(13.4,.012),(15.6,.012)],'whitesett',k*TAU/12-.10,k*TAU/12+.10,4) for k in range(12)]
        for k in range(4):   # wall between the flights
            a0,a1=k*q+GAP(27.),(k+1)*q-GAP(27.); turn(g,[(26.4,0),(28.1,RIM+.10)][::-1],'granite',a0,a1,n//4); face_top=[(28.1,RIM+.10),(28.7,RIM+.10)]; flat(g,face_top,'granite',a0,a1,n//4); flat(g,[(28.7,RIM+.10),(28.7,RIM)],'granite',a0,a1,n//4)
            W=side(k)
            for i in range(8): box(g,(0,-26.3-.32*(i+.5),(i+1)*RIM/8-.3),(6.4,.34,.6),.0,I['stone'],T=W)
            box(g,(0,-29.4,RIM-.29),(6.9,1.2,.6),0,I['stone'],T=W)
            for s in(-1,1):
                for i in range(4): box(g,(s*3.5,-25.7-.85*(i+.5),(.62+.40*i)/2-.2),(.62,.86,.62+.40*i+.4),.02,I['granite'],T=W)
        flat(g,[(28.7,RIM),(50.9,RIM)],'whitesett',n=n); turn(g,[(50.9,RIM-1.6),(50.9,RIM)],'granite',n=n)
        flat(g,[(55.5,RIM+.16),(65.,RIM+.16)],'brickred',-np.radians(117),-np.radians(63),n//5)
        arcs=[31.5,34.,36.4,38.7,40.9,43.,45.,46.9]
        for k in range(4):
            for i,r in enumerate(arcs):
                a=GAP(r)*1.12; flat(g,[(r,RIM+.015),(r+.24,RIM+.015)],'greybrick',k*q+a,(k+1)*q-a,n//4)
            W=side(k)
            for i in range(8): r=35.8+i*1.8; box(g,(0,-r,RIM-.08),(7.,1.0,.20),0,I['white'],T=W)
        if fine:
            m=round(TAU*50.3/3.9); g2=[M() for _ in range(3)]
            for j,c in enumerate((('housepaint',.5/16),('yellow',.5),('orangered',.5))): box(g2[j],(0,0,.21),(.62,.62,.50),.02,I['granite']); box(g2[j],(0,0,.50),(.66,.66,.11),0,I['navy' if j==0 else c[0]],c[1]); S.lib[f'cpost{j}']=('m',g2[j])
            Q=[[],[],[]]
            for i in range(m):
                a=(i+.5)*TAU/m
                if min(abs(((a+q/2)%q-q/2)*50.3),9)<3.6: continue
                Q[i%3].append(T((50.3*np.cos(a),50.3*np.sin(a),RIM),rz=a))
            [S.put(f'cpost{j}',Q[j]) for j in range(3)]
            p=M(); lathe(p,[(.34,0),(.38,.08),(.48,.58),(.54,.62),(.54,.72),(.46,.72),(.44,.60)],12,I['concrete'],cap=False); lathe(p,[(.55,.61),(.56,.72)],12,I['slateblue'],cap=False); lathe(p,[(.45,.63),(.05,.65)],12,I['soil'],cap=False); S.lib['cpot']=('m',p); S.put('cpot',[T((s*4.5,-y,RIM)) for s in(-1,1) for y in np.arange(34.5,51,2.6)])
    return F,N,[]
# ------------------------------------------------------------------ the halls to the west
def glass_ridge_hall(l0=81.4,l1=81.7,sign='대전이스포츠경기장'):
    """long hall under a ridge of blue glass; a white barrel shell lies against each slope, cut back in a sweep towards the middle, and a grey hull carries the shells over tapering legs. x across, y along the ridge, z=0 the ground of the forecourt"""
    F,N=H.Scene(),H.Scene(); RZ=24.6; slope=lambda x:RZ-1.03*abs(x); LINK=17.4; cut=lambda x:8.6+10.4*np.sqrt(max(1-(x/19.5)**2,0))
    t=np.linspace(0,1,9); SH=np.stack([3.9+15.9*np.sin(t*np.pi/2*.97)**1.0, 11.2+9.4*np.cos(t*np.pi/2)**.85],1); HL=np.array([(19.7,10.2),(19.2,8.6),(17.6,6.8),(15.4,5.4),(13.2,4.9)])
    for S,fine in((F,False),(N,True)):
        g=S.g('b'); ends=((-1,l0),(1,l1)); n=9 if fine else 5; sh=SH if fine else SH[::2]; X=lambda s,p:np.array(p)*[s,1]
        for e,L in ends:
            g0=7.6; gl=lambda z:g0+(RZ-z)*.10   # foot of the leaning gable next to the middle
            for s in(-1,1):   # glass slopes
                P=np.array([[(s*x,e*y,slope(x)) for y in(gl(slope(x)),L-1.)] for x in(0,3.5,7.,11.,15.4)]); face(g,P,'cobaltglass',(s,0,.9))
                if fine:
                    for x in np.arange(0,15.5,1.5): rod(g,(s*x,e*gl(slope(x)),slope(x)+.04),(s*x,e*(L-1.),slope(x)+.04),.05,'steel',4)
                    ys=np.arange(9.4,L-1.,1.6); [box(g,(0,0,0),(15.6*np.hypot(1,1.03),.07,.07),0,I['steel'],T=frame((s*7.8,e*y,slope(7.8)+.04),(s*.6966,0,-.7175),(0,1.,0),(s*.7175,0,.6966))) for y in ys]
                # shell
                Y=[[e*(cut(x)+(L-3.4-cut(x))*v) for v in np.linspace(0,1,n)] for x,_ in sh]; P=np.array([[(s*x,y,z) for y in row] for (x,z),row in zip(sh,Y)]); to=np.array([[(s*.7,0,.7)]*(n-1)]*(len(sh)-1)); face(g,P,'limewash',to,smooth=True); face(g,P-[0,0,.55],'limewash',-to,smooth=True)
                rim=np.array([(s*x,e*cut(x),z) for x,z in SH]); [beam(g,a+[0,0,-.25],b+[0,0,-.25],.7,.75,'limewash') for a,b in zip(rim[:-1],rim[1:])]
                [beam(g,(s*a[0],e*(L-3.3),a[1]-.25),(s*b[0],e*(L-3.3),b[1]-.25),.35,.7,'limewash') for a,b in zip(sh[:-1],sh[1:])]
                if fine:   # standing seams of the shell
                    m=M(); [box(m,(0,0,0),(np.linalg.norm(b-a)+.02,.05,.07),0,I['slateblue'],T=frame((a+b)/2+[0,0,.02],(b-a)/np.linalg.norm(b-a),(0,1.,0),np.cross((b-a)/np.linalg.norm(b-a),(0,1.,0)))) for a,b in zip(np.c_[s*SH[:-1,0],SH[:-1,0]*0,SH[:-1,1]],np.c_[s*SH[1:,0],SH[1:,0]*0,SH[1:,1]])]; S.lib[f'seam{s}']=('m',m); S.put(f'seam{s}',[T((0,e*y,0)) for y in np.arange(19.2,L-3.6,1.5)])
                c=[np.array([s*x,e*(L-3.4),z]) for x,z in sh]; d=[np.array([s*x,e*(L-3.4),slope(min(x,15.4))]) for x,_ in sh]; [face(g,np.array([[a0,a1],[b0,b1]]),'limewash',(0,e,0)) for a0,a1,b0,b1 in zip(d[:-1],d[1:],c[:-1],c[1:])]
                # ribbon window under the eave, then the hull
                y0,y1=cut(19.4),L-3.4; P=lambda x,z0,z1,a=y0,b=y1:np.array([[(s*x,e*a,z),(s*x,e*b,z)] for z in(z0,z1)]); face(g,P(18.9,10.1,11.4),'glass',(s,0,0)); box(g,(s*19.35,e*(y0+y1)/2,10.15),(1.2,y1-y0,.18),0,I['limewash']); box(g,(s*19.5,e*(y0+y1)/2,11.28),(1.0,y1-y0,.30),0,I['limewash'])
                if fine: [box(g,(s*19.0,e*y,10.7),(.16,.10,1.1),0,I['steel']) for y in np.arange(y0+1.5,y1,3.0)]; [box(g,(s*19.05,e*y,10.7),(.24,.9,1.1),0,I['limewash']) for y in np.arange(y0+9,y1,12.)]
                hy=lambda z:y0-.4+(10.2-z)*.55; hu=HL if fine else HL[::2]; P=np.array([[(s*x,e*y,z) for y in np.linspace(hy(z),y1,3)] for x,z in hu]); face(g,P,'limewash',np.array([[(s*1.,0,-.8)]*2]*(len(hu)-1)),smooth=True); face(g,np.array([[(s*x,e*hy(z) if a<9 else e*y1,4.9) for a in(0,10)] for x,z in((13.2,4.9),(0,4.9))]),'concrete',(0,0,-1.))
                for y,o in((hy,-e),(lambda z:y1,e)): q=[(s*x,e*y(z),z) for x,z in HL]+[(0,e*y(4.9),4.9),(0,e*y(10.2),10.2)]; c=np.array(q); [g.add(np.array([c[-1],c[i],c[i+1]]),[[0,1,2],[0,2,1]],[[(0,0),(1,0),(1,1)]]*2,I['limewash'],.5) for i in range(len(c)-2)]
                # legs, the glazed ground floor set back between them
                gy=np.arange(y0+3.2,y1-1,8.2)
                for y in gy: A=[(s*a,e*y+b,0.) for a,b in((9.2,-.75),(16.6,-.75),(16.6,.75),(9.2,.75))]; B=[(s*a,e*y+b,5.1) for a,b in((9.2,-.55),(13.4,-.55),(13.4,.55),(9.2,.55))]; A,B=(A,B) if s>0 else (A[::-1],B[::-1]); taper(g,A,B,'limewash')
                face(g,np.array([[(s*9.4,e*9.,z),(s*9.4,e*y1,z)] for z in(0,4.95)]),'pane' if fine else 'glass',(s,0,0)); fine and [box(g,(s*9.45,e*y,2.45),(.16,.12,4.9),0,I['steel']) for y in np.arange(9.,y1,2.05)]; box(g,(s*9.42,e*(9.+y1)/2,.18),(.3,y1-9.,.4),0,I['granite'])
            # gables: the inner one white-barred, the outer one over a panelled end wall
            a,b,c=np.array([(0,e*gl(RZ),RZ),(-(RZ-LINK)/1.03,e*gl(LINK),LINK),((RZ-LINK)/1.03,e*gl(LINK),LINK)]); g.add(np.array([a,b,c]),[[0,1,2],[0,2,1]],[[(0,0),(1,0),(1,1)]]*2,I['glass'],.5); [rod(g,p,q,.16,'limewash',5) for p,q in((a,b),(a,c),(b,c))]
            if fine:
                for k in range(1,6): z=LINK+(RZ-LINK)*k/6; w=(RZ-z)/1.03; rod(g,(-w,e*(gl(z)-.05),z),(w,e*(gl(z)-.05),z),.055,'limewash',4)
                for x in np.arange(-6,6.1,1.5): rod(g,(x,e*(gl(LINK)-.05),LINK),(x,e*(gl(slope(x))-.05),slope(x)),.055,'limewash',4)
            y=e*(L-1.); q=np.array([(0,y,RZ),(-15.4,y,slope(15.4)),(-13.2,y,4.9),(13.2,y,4.9),(15.4,y,slope(15.4))]); g.add(q,[[0,1,2],[0,2,3],[0,3,4],[0,2,1],[0,3,2],[0,4,3]],None,I['cobaltglass'],.5); [box(g,(s*17.,y-e*1.2,7.7),(5.,2.2,5.4),0,I['limewash']) for s in(-1,1)]; [rod(g,(0,y,RZ),(s*15.4,y,slope(15.4)),.2,'limewash',5) for s in(-1,1)]; box(g,(0,y-e*2,2.45),(18.6,4.,4.9),0,I['concrete'])
            if fine: [box(g,(x,y+e*.05,(4.9+slope(x))/2),(.09,.12,slope(x)-4.9),0,I['steel']) for x in np.arange(-13.5,13.6,1.5)]; [box(g,(0,y+e*.05,z),(2*min(13.2+(z-4.9)*.58,(RZ-z)/1.03),.12,.09),0,I['steel']) for z in np.arange(5.,24,1.5)]
            box(g,(0,e*(gl(RZ)+L-1)/2,RZ+.10),(1.1,L-1-gl(RZ),.34),0,I['limewash']); fine and [box(g,(0,e*y_,RZ+.36),(1.3,.16,.36),0,I['steel']) for y_ in np.arange(9,L-1,1.6)]
        for y in(-24.,-43.,-48.6,-54.2):   # glazed half-barrels over the ways in from the west
            a=np.linspace(0,np.pi,9 if fine else 5); P=np.array([[(x,y+2.3*np.cos(t_),1.2+2.3*np.sin(t_)) for t_ in a] for x in(-23.6,-15.)]); face(g,P,'pane',np.array([[(0,np.cos(t_),np.sin(t_)) for t_ in(a[1:]+a[:-1])/2]]),smooth=True); [rod(g,p,q,.07,'steel',4) for x in((-23.6,-21.5,-19.4,-17.3) if fine else(-23.6,)) for p,q in zip([(x,y+2.3*np.cos(t_),1.2+2.3*np.sin(t_)) for t_ in a][:-1],[(x,y+2.3*np.cos(t_),1.2+2.3*np.sin(t_)) for t_ in a][1:])]; [box(g,(-19.3,y+o*2.3,.55),(8.6,.16,1.3),0,I['granite']) for o in(-1,1)]
        # the lower middle
        g1=9.2
        for s in(-1,1):
            x0,x1=(RZ-LINK)/1.03,14.4; P=np.array([[(s*x,y,slope(x)) for y in np.linspace(-g1,g1,5)] for x in(x0,(x0+x1)/2,x1)]); face(g,P,'cobaltglass',(s,0,.9)); zb=slope(x1)
            if fine: [rod(g,(s*x0,y,LINK+.04),(s*x1,y,zb+.04),.05,'steel',4) for y in np.arange(-8.8,9,1.6)]; [rod(g,(s*x,-g1,slope(x)+.04),(s*x,g1,slope(x)+.04),.05,'steel',4) for x in np.arange(x0,x1,1.5)]
            box(g,(s*13.2,0,zb-1.),(4.4,19.,1.9),0,I['limewash']); box(g,(s*13.6,0,zb-3.2),(6.4,17.,.35),0,I['limewash']); box(g,(s*11.2,0,(zb-3)/2),(.3,17.6,zb-3),0,I['pane']); [box(g,(s*12.4,y,(zb-3)/2),(3.2,1.3,zb-3),0,I['limewash']) for y in(-8.6,-2.9,2.9,8.6)]; fine and [box(g,(s*11.45,y,(zb-3)/2),(.16,.12,zb-3),0,I['steel']) for y in np.arange(-8,8.1,1.35)]
            if s>0:   # board over the way in from the court
                box(g,(15.5,0,zb-1.),(.25,12.4,1.7),0,I['navy']); W=frame((15.66,0,zb-1.),(0,1.,0),(-1.,0,0),(0,0,1.)); fine and words(g,W,sign,lambda i:((i-(len(sign)-1)/2)*1.22,0,0),.86,-.02,'white',.11)
        box(g,(0,0,LINK-.1),(2*(RZ-LINK)/1.03,2*g1-.6,.3),0,I['frame']); box(g,(1.,1.,LINK+1.),(4.6,6.,1.9),0,I['limewash'])
    return F,N,[]
# ------------------------------------------------------------------ the halls to the east; x east, y north of the point (140,3) of the site
def _curve(P,n): t=np.linspace(0,1,n)[:,None]; P=np.asarray(P,float); return (1-t)**3*P[0]+3*(1-t)**2*t*P[1]+3*(1-t)*t*t*P[2]+t**3*P[3]
def _stonehall(g,q,z0,z1): prism(g,q,z0,z1,'tanstone','granite')
def expo_memorial(sign='대전엑스포기념관'):
    """stone hall under a wing-shaped roof that floats on splayed steel legs"""
    F,N=H.Scene(),H.Scene(); q=np.array([(-3.2,12.6),(14.,12.6),(12.2,38.4),(-9.6,38.4)]); WH=13.4
    west=lambda t:np.array([-20.5+(-5.+20.5)*t,49.-(49-10.5)*t]); east=lambda t:np.array([14.7+(16.5-14.7)*t,42.5-(42.5-10.5)*t]); top=lambda t:26.4-1.1*t; deep=lambda t:np.interp(t,[0,.08,.2,.35,.5,.62,.74,.88,1.],[.12,1.2,2.5,3.7,3.9,3.0,1.7,1.1,.9])
    for S,fine in((F,False),(N,True)):
        g=S.g('b'); _stonehall(g,q,-1.2,WH); t=np.linspace(0,1,19 if fine else 10)
        A=np.array([[*west(v),top(v)] for v in t]); B=np.array([[*east(v),top(v)+.5] for v in t]); a=A-np.array([[0,0,deep(v)] for v in t]); b=B-np.array([[0,0,deep(v)*.8+.3] for v in t])
        face(g,np.stack([A,B],1),'sheetgrey'); face(g,np.stack([a,b],1),'limewash',(0,0,-1.),smooth=True); face(g,np.stack([A,a],1),'limewash',(-1.,-.3,0)); face(g,np.stack([B,b],1),'limewash',(1.,0,0)); [poly3(g,p,'plaster') for p in([a[-1],b[-1],B[-1],A[-1]],[b[0],a[0],A[0],B[0]])]
        [rod(g,p,r,.09,'steel',4) for p,r in zip(A[:-1],A[1:])]
        if fine:
            for v in np.linspace(.04,.97,26): p=np.r_[west(v),top(v)]; rod(g,p+[-.03,-.01,0],p-[.03,.01,deep(v)],.035,'oldcopper',4)
            [box(g,(0,0,0),(np.linalg.norm(B[i]-A[i]),.09,.08),0,I['steel'],T=frame((A[i]+B[i])/2+[0,0,.03],(B[i]-A[i])/np.linalg.norm(B[i]-A[i]),(0,1.,0),(0,0,1.))) for i in range(1,len(A)-1)]
        for y in(36.,29.,22.,15.5):   # legs splay from the wall head to the belly of the wing
            v=(49-y)/38.5; zt=top(v)-deep(v)+.2; xw=-9.4+(38.4-y)/25.8*6.4
            for x in(xw+.8,xw+8.5,12.2): [rod(g,(x,y,WH-.2),(x+dx,y+dy,zt+.1),.24 if fine else .3,'slatepaint',7 if fine else 4) for dx,dy in((-1.2,2.6),(.6,-2.6))]
            fine and rod(g,(xw+.8,y,WH+3.4),(12.2,y,WH+3.4),.12,'slatepaint',5)
        box(g,(2.,25.4,WH+1.9),(11.,20.,3.9),0,I['pane'])
        a_,b_=q[3],q[0]; x=np.r_[(b_-a_)/np.linalg.norm(b_-a_),0]; L=np.linalg.norm(b_-a_); W=frame(np.r_[a_,0],x,(-x[1],x[0],0),(0,0,1.))
        if fine:
            box(g,(6.2,-.06,6.6),(4.6,.12,6.4),0,I['white'],T=W); g.add(np.array([(W@np.r_[p,1.])[:3] for p in((4.1,-.16,9.6),(4.1,-.16,5.6),(8.2,-.16,3.6),(8.2,-.16,8.1))]),[[0,1,2,3]],None,I['white'],.5)
            box(g,(20.3,-.05,8.7),(3.4,.14,4.0),0,I['glass'],T=W); [box(g,(20.3+u,-.12,8.7+v),(w,.10,h),0,I['white'],T=W) for u,v,w,h in((0,.5,3.5,.10),(0,0,.10,4.),(-1.7,0,.12,4.1),(1.7,0,.12,4.1),(0,2.,3.5,.12),(0,-2.,3.5,.12))]
            words(g,W,sign,lambda i:(12.4+i*1.12,11.4,0),.82,-.03,'blackmetal',.12)
        else: box(g,(20.3,-.05,8.7),(3.4,.14,4.0),0,I['glass'],T=W); box(g,(6.2,-.06,6.6),(4.6,.12,6.4),0,I['white'],T=W)
    return F,N,[]
def _through(P,n):
    """smooth curve through points, evenly spaced along its length"""
    import scipy.interpolate as si; P=np.asarray(P,float); u=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]; return si.PchipInterpolator(u,P)(np.linspace(0,u[-1],n))
def glass_sail():
    """entrance under a leaning sail of green glass: two white ribs run from its tip down to the porch in front of a glazed bay; a white awning lies behind"""
    F,N=H.Scene(),H.Scene(); tip=(-12.6,1.7,28.2); B0=3.9; BT=13.2
    for S,fine in((F,False),(N,True)):
        g=S.g('b'); n=21 if fine else 9; r1=_through([tip,(-8.8,4.5,24.4),(-6.4,6.1,20.),(-5.2,6.6,16.),(-5.3,6.6,12.),(-5.2,6.8,8.),(-4.2,6.3,B0)],n); r2=_through([tip,(-8.5,3.6,25.6),(-5.,4.2,21.8),(-4.,3.2,16.3),(-4.1,2.3,11.2),(-3.8,1.3,7.),(-1.7,1.2,B0)],n)
        k=int(n*.6); cr=_through([tip,(-7.,2.,26.4),(-1.,2.,23.8),(4.5,2.,20.9),(9.,1.8,17.4),(11.,1.6,14.)],k+1); ks,kn=[np.r_[cr,np.linspace(cr[-1],(11.,y,B0),n-k)[1:]] for y in(1.6,9.)]
        def web(A,B,m,to):
            u=np.linspace(0,1,m+1)[:,None,None]; P=A[None]*(1-u)+B[None]*u; face(g,P,'tealglass',to,smooth=True)
            if fine: [rod(g,p,q,.035,'white',4) for i in range(1,m) for p,q in zip(P[i][:-1],P[i][1:])]; [rod(g,P[i][j],P[i+1][j],.05,'white',4) for j in range(1,n) for i in range(m)]
        web(r1,r2,2,(-1.,-.2,-.2)); web(r2,ks,8 if fine else 4,(-.1,-1.,.3)); web(r1,kn,6 if fine else 3,(-.2,1.,.3))
        for r in(r1,r2): [rod(g,p,q,.19 if fine else .24,'white',6 if fine else 4) for p,q in zip(r[:-1],r[1:])]
        [rod(g,p,q,.13,'white',4) for p,q in zip(cr[:-1],cr[1:])]; rod(g,np.array(tip)+[-.7,-.05,.35],tip,.07,'white',4)
        # glazed bay between the two stone halls, over an open porch
        L_=_through([(-3.2,12.5,0),(-4.,6.3,0),(-1.5,1.2,0),(-.6,-4.,0),(-.5,-9.2,0)],13 if fine else 7)[:,:2]; q=np.r_[L_,[(9.,-9.2),(11.,12.5)]]; prism(g,q,B0-.4,B0,'white','greypaver'); poly3(g,[(*p,B0-.41) for p in q[::-1]],'concrete'); face(g,np.array([[(*p,z) for p in L_] for z in(B0,BT)]),'tealglass',(-1.,0,0)); prism(g,q,BT,BT+.3,'white','roof_grey')
        for i,(a,b) in enumerate(zip(L_[:-1],L_[1:])):
            L=np.linalg.norm(b-a); x=np.r_[(b-a)/L,0]; W=frame(np.r_[a,0],x,(-x[1],x[0],0),(0,0,1.))
            if fine: [box(g,(L/2,-.06,z),(L+.05,.14,.11),0,I['white'],T=W) for z in np.linspace(B0,BT,8)]; box(g,(0,-.06,(B0+BT)/2),(.09,.14,BT-B0),0,I['white'],T=W); [box(g,(L/2,-.03,z),(L,.08,.62),0,I['dark'],T=W) for z in(6.4,9.1)]
        for x_,y_ in((-3.4,10.6),(-3.7,6.4),(-1.2,1.4),(-.1,-4.6),(1.2,9.),(1.6,-.6)): lathe(g,[(.50,-.2),(.50,B0-.3)],12 if fine else 8,I['concrete'],c=(x_,y_,0),cap=False)
        box(g,(4.2,1.6,B0/2-.2),(.2,21.6,B0),0,I['pane']); fine and [box(g,(4.05,y,B0/2-.2),(.14,.10,B0),0,I['steel']) for y in np.arange(-8.8,12.4,1.5)]; box(g,(0.,1.6,-.02),(9.,21.6,.14),0,I['greypaver'])
        u,v=np.linspace(0,1,9 if fine else 5),np.linspace(0,1,7 if fine else 4); P=np.array([[(12.+15.6*a_,(9.6+3.4*a_)*(1-b_)+(-1.6-3.2*a_)*b_,16.2-5.6*a_**.8+1.3*np.sin(b_*np.pi)*(1-.3*a_)) for b_ in v] for a_ in u]); face(g,P,'limewash',smooth=True); face(g,P-[0,0,.3],'white',(0,0,-1.),smooth=True); [rod(g,p-[0,0,.15],q_-[0,0,.15],.17,'white',4) for E in(P[:,0],P[:,-1],P[-1],P[0]) for p,q_ in zip(E[:-1],E[1:])]
        [rod(g,(x,y,-.3),(x,y,z),.22,'white',8 if fine else 5) for x,y,z in((26.8,11.8,10.8),(26.8,-3.6,10.8),(19.,10.4,13.),(19.,-2.4,13.))]; prism(g,[(11.,-3.),(23.,-1.6),(23.,9.6),(11.,10.4)],-.4,8.2,'tanstone','granite'); box(g,(23.1,4.,3.2),(.2,7.,5.),0,I['pane'])
    return F,N,[]
def wave_hall():
    """stone hall in two steps under a corrugated roof that rises and falls like a wave; steel trusses follow its eaves over dark green glass"""
    import scipy.interpolate as si
    F,N=H.Scene(),H.Scene(); Y0,Y1=-3.6,-50.; Y=np.array([-3.6,-8,-12,-16,-20,-24,-29,-34,-39,-44,-47,-50.]); ZR=np.array([14.8,17.4,19.5,20.7,20.9,19.9,17.,14.2,12.7,12.,11.9,12.2]); f_=si.PchipInterpolator(-Y,ZR); z=lambda y:float(f_(np.clip(-y,3.6,50)))
    w=lambda y:-8.2; e=lambda y:12.+(Y0-y)/47.*15.6; ww=lambda y:-9.; we=lambda y:11.+(Y0-y)/47.*15.; B1,B2=(-9.2,-27.,13.4),(-27.,-46.4,7.4)
    for S,fine in((F,False),(N,True)):
        g=S.g('b'); ys=np.linspace(Y0,Y1,27 if fine else 14); m=26 if fine else 8; u=np.linspace(0,1,m+1); P=np.array([[(w(y)+(e(y)-w(y))*a,y,z(y)+(.10*(i%2) if fine else 0)) for i,a in enumerate(u)] for y in ys]); face(g,P,'limewash'); face(g,np.array([[(w(y)+(e(y)-w(y))*a,y,z(y)-.45) for a in(0,.5,1)] for y in ys]),'limewash',(0,0,-1.),smooth=True)
        for i,o in((0,(-1.,0,0)),(-1,(1.,0,0))): A=P[:,i]+[0,0,.12]; face(g,np.stack([A,A-[0,0,.62]],1),'white',o)
        for y,o in((Y0,1.),(Y1,-1.)): A=np.array([[w(y),y,z(y)+.12],[e(y),y,z(y)+.12]]); face(g,np.stack([A,A-[0,0,.62]],1),'white',(0,o,0))
        for y0,y1,h in(B1,B2):
            q=np.array([(ww(y0),y1),(we(y1),y1),(we(y0),y0),(ww(y0),y0)]); _stonehall(g,q,-1.2,h); yk=np.linspace(y0-.6,y1+.6,9); X=lambda s,y:(ww(y)+2.4 if s<0 else we(y)-1.6)
            for s in(-1,1):
                face(g,np.array([[(X(s,y),y,h-.05) for y in yk],[(X(s,y),y,max(z(y)-.5,h)) for y in yk]]),'tealglass',(s,0,0))
                if fine: [rod(g,(X(s,y)+s*.05,y,h),(X(s,y)+s*.05,y,z(y)-.5),.05,'steel',4) for y in np.linspace(y0-.6,y1+.6,14) if z(y)-.6>h]; [rod(g,(X(s,a)+s*.05,a,zf),(X(s,b)+s*.05,b,zf),.045,'steel',4) for zf in np.arange(h+1.4,20,1.5) for a,b in zip(yk[:-1],yk[1:]) if min(z(a),z(b))-.5>zf]
            fine and [box(g,(ww(0)-.03,y,h-.9),(.08,.34,.34),0,I['ashbrick']) for y in np.arange(y0-1.6,y1+1,2.9)]
        for y,o,h in((B1[0]-.6,1.,13.4),(B2[1]+.6,-1.,7.4),(B1[1],-1.,13.4)):
            if y==B1[1]: continue
            face(g,np.array([[(ww(y)+2.4,y,h),(we(y)-1.6,y,h)],[(ww(y)+2.4,y,z(y)-.5),(we(y)-1.6,y,z(y)-.5)]]),'tealglass',(0,o,0)); fine and [rod(g,(x,y+o*.05,h),(x,y+o*.05,z(y)-.5),.05,'steel',4) for x in np.arange(-6,20,1.7) if x<we(y)-1.7]
        for s in(-1,1):   # lattice under each eave, stayed from the wall head
            E=lambda y,d:np.array([(w(y)+.35 if s<0 else e(y)-.35),y,z(y)-d]); yy=np.linspace(Y0-.4,Y1+.4,31 if fine else 11); [rod(g,E(a,1.7),E(b,1.7),.10,'white',5 if fine else 3) for a,b in zip(yy[:-1],yy[1:])]; fine and [rod(g,E(a,.5 if i%2 else 1.7),E(b,1.7 if i%2 else .5),.06,'white',4) for i,(a,b) in enumerate(zip(yy[:-1],yy[1:]))]
            for y,yb,h in((-5.,-9.8,13.4),(-14.,-10.,13.4),(-21.,-26.2,13.4),(-32.,-27.8,7.4),(-41.,-45.4,7.4),(-48.6,-45.8,7.4)): x=ww(yb)+.6 if s<0 else we(yb)-.6; rod(g,(x,yb,h),E(y,1.7),.16,'white',7 if fine else 4)
        for x_,y_,w_,h0,h1 in((-9.,-11.8,2.4,.5,3.3),(-9.,-36.,2.4,.9,3.4)): box(g,(x_-.02,y_,(h0+h1)/2),(.2,w_,h1-h0),0,I['glass']); fine and [box(g,(x_-.10,y_+a,(h0+h1)/2),(.12,.1,h1-h0),0,I['white']) for a in(-w_/2,0,w_/2)]; box(g,(x_-.10,y_,(h0+h1)/2),(.12,w_,.1),0,I['white'])
        fine and box(g,(ww(0)-.02,-18.1,6.9),(.10,17.8,.22),0,I['ashbrick']); box(g,(6.,-46.5,1.9),(6.4,.24,3.8),0,I['pane']); box(g,(6.,-47.5,4.1),(8.,2.2,.3),0,I['white'])
    return F,N,[]
MAKE=dict(science_tower=science_tower,round_court=round_court,glass_ridge_hall=glass_ridge_hall,expo_memorial=expo_memorial,glass_sail=glass_sail,wave_hall=wave_hall)
# ------------------------------------------------------------------ the plaza of fountains
BAYS=((-61.,-72.),(-75.,-87.),(-90.,-106.),(-115.,-137.),(-140.,-157.),(-160.,-181.),(-185.,-197.),(-200.,-218.))
FILM=.20   # the skin of water on the paving, above the ground
def stripe_plaza(x0=-15.,x1=15.,deck=10.,bays=BAYS,dark=3):
    """water plaza: bays of level paving under a skin of water, crossed by dark and white stone bands of uneven spacing. Timber terraces close the east side, stepped and darker in the first bays; paths of pale stone run between the bays"""
    F,N=H.Scene(),H.Scene(); q=lambda g,a,b,c,d,z,mat:face(g,np.array([[(x,y,z) for x in(a,b)] for y in(c,d)]),mat)
    for S,fine in((F,False),(N,True)):
        g=S.g('b'); lid=[]; r=np.random.default_rng(17)
        for k,(top,bot) in enumerate(bays):
            q(g,x0,deck,bot,top,FILM,'wetpave'); y=top-1.1
            while y>bot+.6: w=float(r.choice([.16,.24,.40])); q(g,x0,deck,y-w,y,FILM+.012,'whitesett' if r.random()<.18 else 'charbrick'); lid+=[(x,y-w/2,FILM+.015) for x in np.arange(x0+2.5,deck-1,5.)] if w>.3 else []; y-=w+float(r.uniform(.9,2.3))
            for i,(a,b,z) in enumerate(((deck+.3,deck+2.,.34),(deck+2.,deck+3.6,.48),(deck+3.6,x1,.62))): box(g,((a+b)/2,(top+bot)/2,z/2),(b-a,top-bot,z),0,I['bogwood' if k<dark else 'bark'],.3+.2*i); fine and [box(g,(a+.1+j*.42,(top+bot)/2,z+.004),(.03,top-bot-.1,.01),0,I['dark']) for j in range(1,int((b-a)/.42))]
            for a,b,c,d in((x0-.5,x0,bot-.3,top+.3),(deck,deck+.3,bot-.3,top+.3),(x0,x1,top,top+.3),(x0,x1,bot-.3,bot)): box(g,((a+b)/2,(c+d)/2,.13),(b-a,d-c,.24),0,I['granite'])
        for a,b in zip(bays[:-1],bays[1:]): m=(a[1]+b[0])/2; [box(g,(0,m+o,.11),(x1-x0+4,.5,.22),0,I['whitesett']) for o in((-2.6,0,2.6) if a[1]-b[0]>6 else (0,))]
        if fine: m_=M(); lathe(m_,[(.17,0),(.16,.02)],8,I['steel']); S.lib['jetlid']=('m',m_); S.put('jetlid',[T(p) for p in lid])
    return F,N,[]
def sun_canopies(rows=()):
    """car park roofs of sun panels: rows (x from, x to, y) on a line of steel posts, 9 m deep and tipped to the south"""
    F,N=H.Scene(),H.Scene()
    for S,fine in((F,False),(N,True)):
        g=S.g('b')
        for a,b,y in rows:
            z=lambda v:3.5+(v-y)*.10; P=np.array([[(x,v,z(v)) for x in(a,b)] for v in(y-4.5,y+4.5)]); face(g,P,'blackmetal'); face(g,P-[0,0,.12],'steel',(0,0,-1.)); [face(g,np.array([E,E-[0,0,.16]]),'steel',o) for E,o in((P[0],(0,-1.,0)),(P[1],(0,1.,0)),(P[:,0],(-1.,0,0)),(P[:,1],(1.,0,0)))]
            for x in np.linspace(a+1,b-1,max(2,round((b-a)/8)+1)): rod(g,(x,y,-.3),(x,y,z(y)-.1),.13,'steel',6 if fine else 4); fine and rod(g,(x,y-4.2,z(y-4.2)-.22),(x,y+4.2,z(y+4.2)-.22),.09,'steel',4)
            if fine: [face(g,np.array([[(x+o,v,z(v)+.012) for o in(-.03,.03)] for v in(y-4.5,y+4.5)]),'seamgrey') for x in np.arange(a+1.13,b,1.13)]; [face(g,np.array([[(x,v+o,z(v+o)+.013) for x in(a,b)] for o in(-.03,.03)]),'seamgrey') for v in np.arange(y-2.25,y+4,2.25)]
    return F,N,[]
def shade_row(n=21,step=5.,w=5.4,d=3.6,lamps=1):
    """row of white cloths, each slung between two pairs of posts and sagging in the middle; street lamps stand along the far side (lamps: +1 east, -1 west)"""
    F,N=H.Scene(),H.Scene()
    for S,fine in((F,False),(N,True)):
        g=M(); k=7 if fine else 4; u=np.linspace(-1,1,k); P=np.array([[(a*(w/2-.25-.28*(1-b*b)),b*(d/2-.10*(1-a*a)),3.9-.50*(1-a*a)+.12*b*b) for b in np.linspace(-1,1,5 if fine else 3)] for a in u]); face(g,P,'white',smooth=True); face(g,P-[0,0,.03],'white',(0,0,-1.),smooth=True)
        for a in(-1,1):
            for b in(-1,1): rod(g,(a*w/2,b*(d/2+.15),-.2),(a*w/2,b*(d/2+.15),4.15),.075,'blackmetal',6 if fine else 4)
            box(g,(a*w/2,0,.46),(.45,2.4,.09),0,I['plank']) if a==-lamps else None; a==-lamps and [box(g,(a*w/2,b,.2),(.36,.10,.44),0,I['steel']) for b in(-.9,.9)]
        at=[T((0,(i-(n-1)/2)*step,0)) for i in range(n)]; [S.g('b').merge(g,t) for t in at] if not fine else (S.lib.update(shade=('m',g)),S.put('shade',at),box(S.g('b'),(0,0,-.1),(.1,.1,.05),0,I['steel']))
        p=M(); x=lamps*(w/2+1.3); rod(p,(x,0,-.2),(x,0,7.2),.08,'blackmetal',6 if fine else 4); box(p,(x-lamps*.55,0,7.15),(1.3,.20,.10),0,I['blackmetal']); box(p,(x-lamps*.75,0,7.08),(.8,.18,.06),0,I['ledline']); [S.g('b').merge(p,t) for t in at[::3]] if not fine else (S.lib.update(shadelamp=('m',p)),S.put('shadelamp',at[::3]))
    return F,N,[]
def convention_hall():
    """exhibition hall, 120 by 149 m: a metal roof that dips in the middle carries sun panels and a sunken garden; long side walls of upright slats over a plain grey base, a glazed corner by the main road. x east, y north of its middle"""
    F,N=H.Scene(),H.Scene(); x0,x1,y0,y1=-59.,57.,-73.,74.; ev=lambda y,x=0.:21.4+(5.4*((y+4)/78)**2 if y>-4 else 3.0*((y+4)/70)**2)+.030*(x-x0)
    for S,fine in((F,False),(N,True)):
        g=S.g('b'); prism(g,[(x0+3,y0+7.1),(x1-3,y0+7.1),(x1-3,y1-3),(x0+3,y1-3)],-1.5,5.0,'panel')
        ys=np.linspace(y0+1,y1-1,25 if fine else 9)
        for s,X in((-1,x0+1.6),(1,x1-1.6)):
            face(g,np.array([[(X,y,5.) for y in ys],[(X,y,ev(y,X)-.9) for y in ys]]),'zincsteel',(s,0,0)); face(g,np.array([[(X,y,5.) for y in ys],[(X-s*1.6,y,5.) for y in ys]]),'panel',(0,0,-1.))
            r=np.random.default_rng(5+s); y=y0+(23. if s<0 else 4.); Q=[[],[],[]]
            while y<y1-3:   # slats of uneven width in two storeys
                b=float(r.choice([.5,.8,1.2,1.7])); z=ev(y+b/2,X)-1.7; mid=13.2+.4*np.sin(y/19); c=r.integers(3)
                if fine: [Q[(c+k)%3 if r.random()<.35 else c].append(frame((X+s*.16,y+b/2,(p+q)/2),(0,s*b,0),(-s*.30,0,0),(0,0,q-p))) for k,(p,q) in enumerate(((5.6,mid),(mid+.9,z)))]
                elif c<2: box(g,(X+s*.1,y+b/2,(5.6+z)/2),(.2,b,z-5.6),0,I[('tanstone','plasterd')[c]])
                y+=b+float(r.choice([.15,.3,.6]))
            if fine:
                for k,mt in enumerate(('tanstone','plasterd','seamgrey')): m=M(); box(m,(0,0,0),(1,1,1),0,I[mt]); S.lib[f'slat{k}']=('m',m); Q[k] and S.put(f'slat{k}',Q[k])
                [box(g,(X+s*.1,y,2.4),(.3,5.,4.6),0,I['sheetgrey']) for y in np.arange(y0+24,y1-8,17.)]; [box(g,(X+s*.27,y,z),(.06,5.,.06),0,I['steel']) for y in np.arange(y0+24,y1-8,17.) for z in np.arange(.8,4.6,.8)]
        xs=np.linspace(x0+1.6,x1-1.6,9)
        SF=18.8   # the glazed south front stops short of the roof, which floats over a terrace
        face(g,np.array([[(x,y1-1,5.) for x in xs],[(x,y1-1,ev(y1-1,x)-.9) for x in xs]]),'zincsteel',(0,1.,0)); face(g,np.array([[(x0+1.6,y0+3.5,5.),(x1-1.6,y0+3.5,5.)],[(x0+1.6,y0+3.5,SF),(x1-1.6,y0+3.5,SF)]]),'tealglass',(0,-1.,0)); box(g,(-1.,y0+3.,SF+.2),(x1-x0-2.6,2.4,.5),0,I['white']); box(g,(-1.,y0+3.,5.1),(x1-x0-2.6,2.4,.5),0,I['white']); face(g,np.array([[(x0+1.6,y0+9.,SF),(x1-1.6,y0+9.,SF)],[(x,y0+9.,ev(y0+9,x)-.8) for x in(x0+1.6,x1-1.6)]]),'pane',(0,-1.,0))
        [lathe(g,[(.32,SF),(.32,ev(y0+3,x)-.7)],8 if fine else 5,I['white'],c=(x,y0+3.2,0),cap=False) for x in np.arange(x0+4,x1-2,9.5)]; fine and [[box(g,(x,y0+3.4,(5.+SF)/2),(.12,.18,SF-5.),0,I['white']) for x in np.arange(x0+2.6,x1-1.6,2.)],[box(g,(-1.,y0+3.4,z),(x1-x0-3.4,.16,.12),0,I['white']) for z in np.arange(7.2,SF,2.1)]]
        box(g,(x0+7.6,y0+13.6,(5.6+18.4)/2),(12.4,20.4,12.8),0,I['tealglass']); fine and [[box(g,(x0+1.36,y,12.),(.14,.12,12.8),0,I['white']) for y in np.arange(y0+3.6,y0+23.9,2.2)],[box(g,(x0+1.36,y0+13.6,z),(.14,20.4,.12),0,I['white']) for z in np.arange(5.8,18.6,2.1)]]
        face(g,np.array([[(x0+3.5,y0+7.,.2),(x1-4,y0+7.,.2)],[(x0+3.5,y0+7.,4.8),(x1-4,y0+7.,4.8)]]),'pane',(0,-1.,0)); [lathe(g,[(.5,-.5),(.5,5.)],10 if fine else 6,I['white'],c=(x,y0+3.2,0),cap=False) for x in np.arange(x0+5,x1-3,9.5)]; fine and [box(g,(x,y0+6.9,2.4),(.12,.16,4.8),0,I['steel']) for x in np.arange(x0+4,x1-4,1.9)]
        # roof with its two openings
        gx=(-39.,28.); gy=(-55.,-3.); X=np.r_[x0-1.5,-46.,gx[0],-10.,gx[1],x1+1.5]; Y=np.unique(np.r_[np.linspace(y0-2.5,y1+1.5,15 if fine else 8),gy]); 
        for i,(a,b) in enumerate(zip(X[:-1],X[1:])):
            for c,d in zip(Y[:-1],Y[1:]):
                if gx[0]<=a and b<=gx[1] and gy[0]<=c and d<=gy[1]: continue
                face(g,np.array([[(x,y,ev(y,x)) for x in(a,b)] for y in(c,d)]),'zincsteel'); face(g,np.array([[(x,y,ev(y,x)-.8) for x in(a,b)] for y in(c,d)]),'panel',(0,0,-1.))
        for p,o in(([(X[0],y) for y in Y],(-1.,0,0)),([(X[-1],y) for y in Y],(1.,0,0)),([(x,Y[0]) for x in X],(0,-1.,0)),([(x,Y[-1]) for x in X],(0,1.,0))): face(g,np.array([[(x,y,ev(y,x)+.25) for x,y in p],[(x,y,ev(y,x)-.8) for x,y in p]]),'white',o)
        if fine: [face(g,np.array([[(x+o,y,ev(y,x)+.07) for o in(-.05,.05)] for y in Y]),'steel') for x in np.arange(-56,58,4.) if not(gx[0]<x<gx[1])]
        face(g,np.array([[(x,y,17.2) for x in gx] for y in gy]),'turfsett'); [face(g,np.array([[(*p,17.2),(*q,17.2)],[(*p,ev(p[1],p[0])),(*q,ev(q[1],q[0]))]]),'panel',o) for p,q,o in(((gx[0],gy[0]),(gx[1],gy[0]),(0,1.,0)),((gx[0],gy[1]),(gx[1],gy[1]),(0,-1.,0)),((gx[0],gy[0]),(gx[0],gy[1]),(1.,0,0)),((gx[1],gy[0]),(gx[1],gy[1]),(-1.,0,0)))]
        r=np.random.default_rng(12); [box(g,(r.uniform(-30,20),y,17.35),(r.uniform(14,30),1.5,.3),0,I['white']) for y in np.arange(-50,-8,3.4)]; fine and [box(g,(r.uniform(-34,24),r.uniform(-52,-6),17.55),(r.uniform(4,9),r.uniform(1.5,3),.5),0,I['lawn']) for _ in range(14)]
        for i in range(5): a=-44+i*17.6; P=np.array([[(x,y,ev(y,x)+.5) for x in(a,a+16.4)] for y in np.linspace(15,56,5)]); face(g,P,'blackmetal'); face(g,P-[0,0,.12],'steel',(0,0,-1.)); fine and [[rod(g,(x,p,ev(p,x)+.53),(x,q,ev(q,x)+.53),.05,'seamgrey',3) for p,q in((15,35.5),(35.5,56))] for x in np.linspace(a,a+16.4,9)]; fine and [box(g,(a+8.2,y,ev(y,a+8.2)+.53),(16.4,.08,.05),0,I['steel']) for y in np.linspace(15,56,14)]
    return F,N,[]
def energy_drum():
    """office with a drum of dark glass under a green ring roof and a glass dome, a low wing with a rounded corner and red steel frames beside it. x east, y north of the middle of the drum"""
    F,N=H.Scene(),H.Scene(); R=17.6; ZD=27.; ZW=24.6; a_=np.linspace(0,TAU,49)
    wing=[(-37.,14.),(-37.,-9.),(-40.,-17.),(-34.,-28.),(-26.,-38.),(-14.,-45.),(-2.,-47.),(9.,-44.),(13.,-38.),(13.,-14.),(4.,-6.)]
    for S,fine in((F,False),(N,True)):
        g=S.g('b'); n=48 if fine else 20
        e=_through([(*p,0.) for p in wing[1:9]],25 if fine else 13)[:,:2]; q=np.r_[wing[:1],e,wing[9:]]; prism(g,q,-1.2,ZW,'limewash','frame'); prism(g,[(-44.,14.),(-44.,-14.),(-30.,-14.),(-30.,14.)],-1.2,14.4,'pane','frame')
        turn(g,[(R,-1.2),(R,ZD)],'glass',n=n,rnd=.5); flat(g,[(9.6,ZD+.6),(R+.5,ZD+.6)],'frame',n=n); turn(g,[(R+.5,ZD-.2),(R+.5,ZD+.6)],'patina',n=n)
        dome=[(9.8*np.cos(t),ZD+.5+5.4*np.sin(t)) for t in np.linspace(0,np.pi/2*.985,8 if fine else 5)]; turn(g,dome,'glass',n=n//2)
        if fine:
            [turn(g,[(R+.02,z-.06),(R+.09,z-.06),(R+.09,z+.06),(R+.02,z+.06)],'blackmetal',n=n,smooth=False) for z in np.arange(1.4,ZD-.5,2.)]; m=M(); box(m,(0,0,0),(.12,.12,1.),0,I['blackmetal']); S.lib['drumbar']=('m',m); Q=[]
            for a in np.arange(56)/56*TAU: M_=T((np.cos(a)*(R+.04),np.sin(a)*(R+.04),ZD/2-.5),rz=a); M_[:3,2]*=ZD+1; Q.append(M_)
            S.put('drumbar',Q); [rod(g,(np.cos(a)*p[0],np.sin(a)*p[0],p[1]+.02),(np.cos(a)*q_[0],np.sin(a)*q_[0],q_[1]+.02),.05,'steel',4) for a in np.arange(20)/20*TAU for p,q_ in zip(dome[:-1],dome[1:])]; [turn(g,[(r-.04,z),(r+.06,z),(r+.02,z+.10)],'steel',n=24,smooth=False) for r,z in dome[1:-1]]
            tile=M(); box(tile,(0,0,0),(1.,.03,1.),0,I['seamgrey']); S.lib['tileseam']=('m',tile); Q=[]   # large pale tiles: a square net of joints round the blank curved wall
            for a,b in zip(e[:-1],e[1:]):
                L=np.linalg.norm(b-a); x=np.r_[(b-a)/L,0]; y=np.array([-x[1],x[0],0]); Q+=[frame(np.r_[(a+b)/2,z],x*L,y,(0,0,.045)) for z in np.arange(.2,ZW,1.22)]
                Q+=[frame(np.r_[a+(b-a)*(k+.5)/max(1,round(L/1.22)),ZW/2-.6],x*.045,y,(0,0,ZW+1.2)) for k in range(max(1,round(L/1.22)))]
            S.put('tileseam',Q)
        c=(e[len(e)*5//9]+e[len(e)*5//9+1])/2; o=e[len(e)*5//9+1]-e[len(e)*5//9]; o=np.r_[o/np.linalg.norm(o),0]; box(g,(0,-.5,2.9),(.9,1.6,8.2),0,I['red'],T=frame(np.r_[c,0],o,(-o[1],o[0],0),(0,0,1.)))
        for y in(-19.,-24.5):
            for i in range(11): box(g,(-27+i*2.2,y-1.5,ZW+.8),(1.7,6.6,.10),0,I['navy'],T=np.eye(4)); fine and box(g,(-27+i*2.2,y-1.5,ZW+.45),(.12,5.6,.7),0,I['steel'])
        for y in np.arange(-10.,-37.,-6.6): beam(g,(3.,y,ZW-3.),(18.,y,ZW-3.),.7,.9,'red'); beam(g,(18.,y,ZW-2.8),(23.5,y-3.2,-.8),.7,.9,'red')
        beam(g,(18.,-10,ZW-3.),(18.,-36.4,ZW-3.),.6,.8,'red')
    return F,N,[]
def folded_annex():
    """small stone annex with raking walls and a red steel roof on a blue frame between it and the drum"""
    S=H.Scene(); g=S.g('b')
    for q,h0,h1 in(([(14.,28.),(-1.,16.),(18.,-3.5),(20.5,-1.)],4.2,8.5),([(18.,22.),(1.5,13.),(20.,-4.5),(27.,2.),(27.,13.)],3.8,6.6)): A=[(*p,-1.2) for p in q]; B=[(*p,h1 if i in(0,1) else h0) for i,p in enumerate(q)]; A,B=(A,B) if area(np.array(q))>0 else (A[::-1],B[::-1]); taper(g,A,B,'concrete','oldcopper')
    P=np.array([(-4.5,12.),(-13.,1.),(-1.5,-10.5),(8.,0.)]); poly3(g,[(*p,6.8) for p in P],'redpave'); poly3(g,[(*p,6.6) for p in P[::-1]],'redpave'); [beam(g,(*P[i],6.5),(*P[(i+1)%4],6.5),.4,.6,'slatepaint') for i in range(4)]; [rod(g,(*p,-1.),(*p,6.4),.2,'slatepaint',6) for p in P]
    return S,None,[]
def kumdori(h=6.2):
    """the exposition's mascot drawn in one steel outline, a gold star over its head and a gold bow at its neck, stayed by four wires"""
    S=H.Scene(); g=S.g('b'); c=lambda P:np.array([(x*h/6.2,0,z*h/6.2) for x,z in P])
    head=[(1.25*np.cos(t),4.25+.98*np.sin(t)) for t in np.radians(np.linspace(-62,242,22))]; r=[(.59,3.38),(1.15,3.2),(1.75,2.75),(1.9,2.35),(1.55,2.15),(1.0,2.35),(1.0,1.5),(1.55,.75),(1.9,.35),(1.6,.05),(.7,.1),(.35,.75),(0,.95)]; L=head[::1]+[(-x,z) for x,z in r]+[(x,z) for x,z in r[::-1][1:]]; P=c(L+[head[0]])
    [rod(g,a,b,.075,'zincsteel',6) for a,b in zip(P[:-1],P[1:])]; st=[]; 
    for i in range(10): a=np.pi/2+i*np.pi/5; q=.52 if i%2==0 else .21; st.append((1.05+q*np.cos(a),5.95+q*np.sin(a)))
    for y,o in((-.06,1),(.06,-1)): V=c(st)+[0,y,0]; [g.add(np.array([c([(1.05,5.95)])[0]+[0,y,0],V[i],V[(i+1)%10]]),[[0,1,2][::o]],None,I['goldleaf'],.5) for i in range(10)]
    [rod(g,a,b,.05,'zincsteel',5) for a,b in(zip(c([(.3,5.2),(.55,5.6)]),c([(.55,5.6),(.85,5.75)])))]; [box(g,(e*.42*h/6.2,0,3.3*h/6.2),(.62,.14,.42),0,I['goldleaf']) for e in(-1,1)]; [lathe(g,[(.02,0),(.16,.03),(.02,.06)],8,I['blackmetal'],c=(e*.42*h/6.2,-.06,4.4*h/6.2)) for e in(-1,1)]; [rod(g,c([(x,z)])[0],(x*2.4,y,.02),.022,'steel',4) for x,z in((-1.25,4.2),(1.25,4.2)) for y in(-2.6,2.6)]; box(g,(0,0,.02),(3.4,.8,.12),0,I['granite'])
    return S,None,[]
def expo_bridge(l=341.,w=19.,water=-11.5):
    """footbridge over the river, x east and y north: two steel arches, one red and one blue, each step across the deck from one side to the other and pass through one another; ropes run from them to both edges. z=0 is the deck"""
    F,N=H.Scene(),H.Scene(); y0=-l/2+.5; mid=-28.5; feet=(((17.5,48.),(-16.,-17.),'orangered'),((-16.,8.),(17.5,-57.),'cobaltpaint')); rng=np.random.default_rng(7)
    for S,fine in((F,False),(N,True)):
        g=S.g('b'); box(g,(0,0,-.55),(w,l,1.1),0,I['concrete']); box(g,(0,0,-1.7),(w-6,l,1.4),0,I['concrete']); q=lambda a,b,c,d,z,mat:face(g,np.array([[(x,y,z) for x in(a,b)] for y in(c,d)]),mat); q(-w/2+.3,w/2-.3,-l/2,l/2,.02,'redpaver')
        y=-l/2+2
        while y<l/2-4:   # carpet of coloured tiles between the kerbs
            d=float(rng.uniform(5,11)); a,b=(('ochrepanel','greypaver'),('greybrick','greypaver'),('redpave','greybrick'))[rng.integers(3)]; m=float(rng.uniform(-1.5,1.5)); d=min(d,l/2-2-y); q(-4.2,m,y,y+d,.05,a); q(m,4.2,y,y+d*.5,.05,b); q(m,4.2,y+d*.5,y+d,.05,a); y+=d
        [box(g,(s*4.5,0,.16),(.5,l-3,.34),0,I['white']) for s in(-1,1)]; [box(g,(s*(w/2-.15),0,.55),(.22,l,.95 if not fine else .12),0,I['concrete']) for s in(-1,1)]
        if fine: [box(g,(s*(w/2-.15),0,z),(.10,l,.07),0,I['steel']) for s in(-1,1) for z in(.28,1.12)]; m=M(); box(m,(0,0,.55),(.24,.28,1.2),0,I['concrete']); S.lib['brpost']=('m',m); S.put('brpost',[T((s*(w/2-.15),y,0)) for s in(-1,1) for y in np.arange(-l/2+.4,l/2,3.)]); m=M(); box(m,(0,0,.62),(.08,.05,.95),0,I['steel']); S.lib['brbar']=('m',m); S.put('brbar',[T((s*(w/2-.15),y,0)) for s in(-1,1) for y in np.arange(-l/2+.8,l/2,.5)])
        m=M(); [lathe(m,[(.15,0),(.15,h)],8 if fine else 5,I['white'],c=(0,o,0)) for o,h in((-.7,3.2),(0,3.6),(.7,4.0))]; at_=[T((s*4.9,y,.1)) for s in(-1,1) for y in np.arange(-l/2+6,l/2-4,12.)]; [g.merge(m,t) for t in at_] if not fine else (S.lib.update(brpipe=('m',m)),S.put('brpipe',at_))
        for y in np.arange(-l/2+21,l/2-10,38.): lathe(g,[(1.5,water-3),(1.5,-2.3)],12 if fine else 7,I['concrete'],c=(-4.6,y,0),cap=False); lathe(g,[(1.5,water-3),(1.5,-2.3)],12 if fine else 7,I['concrete'],c=(4.6,y,0),cap=False); box(g,(0,y,-2.9),(w-3,3.,1.3),0,I['concrete'])
        for (ax_,ay),(bx,by),col in feet:
            A,B=np.array([ax_,ay+0.,water+.6]),np.array([bx,by+0.,water+.6]); t=np.linspace(-1,1,33 if fine else 17); P=np.array([(A+B)/2+(B-A)/2*v+[0,0,40.*(1-abs(v)**2.25)] for v in t]); d=np.gradient(P,axis=0); d/=np.linalg.norm(d,axis=1)[:,None]; n=np.cross((B-A)/np.linalg.norm(B-A),(0,0,1.)); o=np.cross(d,n)
            c=[P+n*u*(1.25-.35*(1-abs(t[:,None])))+o*v*(1.5-.45*(1-abs(t[:,None]))) for u,v in((-1,-1),(1,-1),(1,1),(-1,1))]; mt,rn=('housepaint',9.5/16) if col=='cobaltpaint' else (col,.5)
            for i in range(4): a,b=c[i],c[(i+1)%4]; face(g,np.stack([a,b],1),mt,((a+b)/2-P)[:-1,None],rnd=rn,smooth=False)
            for f in(A,B): lathe(g,[(3.2,water-3),(3.0,water+1.0),(2.2,water+1.6)],12 if fine else 7,I['concrete'],c=(f[0],f[1],0))
            k=np.linspace(-.72,.72,23 if fine else 12)
            for i,v in enumerate(k):
                p=(A+B)/2+(B-A)/2*v+[0,0,40.*(1-abs(v)**2.25)-1.]
                for s in(-1,1): e=np.array([s*(w/2+.2),p[1]+s*np.sign(B[0]-A[0])*4.*(1-v*v),.1]); rod(g,p,e,.05 if fine else .06,'white',3); fine and box(g,e+[0,0,-.1],(.7,.4,.4),0,I['steel'])
    return F,N,[]
MAKE.update(stripe_plaza=stripe_plaza,sun_canopies=sun_canopies,shade_row=shade_row,convention_hall=convention_hall,energy_drum=energy_drum,folded_annex=folded_annex,kumdori=kumdori,expo_bridge=expo_bridge)
