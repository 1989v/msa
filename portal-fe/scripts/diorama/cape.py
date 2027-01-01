"""Headland park by the sea: a lighthouse with a tiled roof, a postbox the size of a hut, a ring arch over timber stairs and what stands on the lawns round them.
Makers follow landmarks.py: local axes front = -Y, x right, z up, metres, returning (far, near, parts)."""
import numpy as np, hanok as H
from kit import *
from parts import I
from sights import rod, branch, mast, spray, UP
from garden import sides, tube, unit, octo, curve
from prison import syllable, JAMO
pt=lambda k,x,y,z,n=(0,-1.,0):(k,np.array([x,y,z],float),np.asarray(n,float))
flat=lambda a:a/np.cos(np.pi/8)   # corner radius of an octagon whose sides lie a from the middle
def turned(g,prof,mat,n=40,c=(0,0),a0=0.,a1=360.,rnd=None,out=True):
    """surface of revolution in as many facets as a wide one needs. prof: r, z going up"""
    a=np.radians(np.linspace(a0,a1,n+1)); P=np.array([[(c[0]+r*np.cos(t),c[1]+r*np.sin(t),z) for t in a] for r,z in prof]); grid(g,P,I[mat],smooth=True,rnd=rnd,flip=out)
def lay(ground):
    """height of the drawn ground at a point. ground: x and y of the first corner, size of a square, heights by column"""
    x0,y0,e,Z=ground; Z=np.asarray(Z,float)
    def at(x,y):
        x,y=np.broadcast_arrays(np.asarray(x,float),np.asarray(y,float)); i=np.floor((x-x0)/e).astype(int).clip(0,Z.shape[0]-2); j=np.floor((y-y0)/e).astype(int).clip(0,Z.shape[1]-2); u,v=(x-x0)/e-i,(y-y0)/e-j; a,b,c,d=Z[i,j],Z[i+1,j],Z[i+1,j+1],Z[i,j+1]; return np.where(u>=v,a+u*(b-a)+v*(c-b),a+u*(c-d)+v*(d-a))
    return at if ground is not None else (lambda x,y:np.zeros(np.shape(x)))
LAY0=(0,0,1.,((0,0),(0,0)))
# ---------------------------------------------------------------- lettering
LATIN={'P':((.16,0,.16,1),(.16,1,.70,1),(.70,1,.88,.86),(.88,.86,.88,.62),(.88,.62,.70,.48),(.70,.48,.16,.48)),'O':((.32,1,.68,1),(.68,1,.92,.72),(.92,.72,.92,.28),(.92,.28,.68,0),(.68,0,.32,0),(.32,0,.08,.28),(.08,.28,.08,.72),(.08,.72,.32,1)),
 'I':((.5,0,.5,1),),'M':((.10,0,.10,1),(.10,1,.5,.25),(.5,.25,.90,1),(.90,1,.90,0)),'J':((.72,1,.72,.24),(.72,.24,.52,0),(.52,0,.30,0),(.30,0,.12,.22)),'N':((.14,0,.14,1),(.14,1,.86,0),(.86,0,.86,1)),'G':((.86,.82,.66,1),(.66,1,.34,1),(.34,1,.10,.74),(.10,.74,.10,.26),(.10,.26,.34,0),(.34,0,.70,0),(.70,0,.88,.18),(.88,.18,.88,.46),(.88,.46,.56,.46)),'K':((.14,0,.14,1),(.84,1,.14,.38),(.38,.60,.88,0)),
 'S':((.86,.84,.66,1),(.66,1,.34,1),(.34,1,.14,.84),(.14,.84,.16,.64),(.16,.64,.84,.38),(.84,.38,.88,.18),(.88,.18,.68,0),(.68,0,.32,0),(.32,0,.10,.17)),'T':((.04,1,.96,1),(.5,1,.5,0)),
 'B':((.16,0,.16,1),(.16,1,.66,1),(.66,1,.84,.88),(.84,.88,.84,.64),(.84,.64,.66,.52),(.66,.52,.16,.52),(.66,.52,.88,.38),(.88,.38,.88,.14),(.88,.14,.68,0),(.68,0,.16,0)),'E':((.16,0,.16,1),(.16,1,.88,1),(.16,.52,.78,.52),(.16,0,.88,0)),'A':((.04,0,.5,1),(.5,1,.96,0),(.22,.34,.78,.34)),
 '1':((.26,.78,.54,1),(.54,1,.54,0)),'3':((.12,.86,.34,1),(.34,1,.68,1),(.68,1,.86,.84),(.86,.84,.84,.64),(.84,.64,.62,.52),(.62,.52,.40,.52),(.62,.52,.88,.36),(.88,.36,.86,.14),(.86,.14,.66,0),(.66,0,.32,0),(.32,0,.10,.14))}
def strokes(c):
    if c in LATIN: return LATIN[c]
    if (ord(c)-0xAC00)%28==22: return syllable(chr(ord(c)-21))[:-2]+[(.18+.68*a,.30*b,.18+.68*p,.30*q) for a,b,p,q in JAMO['ㅈ']]   # a final ㅈ
    return syllable(c)
def write(g,W,text,at,e,mat='edgewhite',t=.10,deep=.02,wide=1.):
    """letters e high lying on the plane y=0 of W. at(i): x, z and lean of the middle of letter i"""
    for i,c in enumerate(text):
        if c==' ': continue
        x,z,a=at(i); R=np.array([[np.cos(a),-np.sin(a)],[np.sin(a),np.cos(a)]])
        for s in strokes(c):
            p,q=((np.array(s).reshape(2,2)-.5)*[e*wide,e])@R.T+[x,z]; L=np.linalg.norm(q-p); u=(q-p)/L; box(g,(0,0,0),(L+t*e*.8,deep,t*e),0,I[mat],.5,T=W@frame(((p+q)[0]/2,-deep/2,(p+q)[1]/2),(u[0],0,u[1]),(0,1,0),(-u[1],0,u[0])))
# ---------------------------------------------------------------- lighthouse
def porthole(g,W,r=.30):
    """round window in a raised ring"""
    a=np.arange(17)/16*2*np.pi; f=lambda k,y:np.c_[np.cos(a)*k,np.full(17,y),np.sin(a)*k]; P=np.stack([f(r+.09,0),f(r+.09,-.09),f(r+.02,-.11),f(r,-.07),f(r-.02,.0)]); m=M(); grid(m,P,I['white'],smooth=False,flip=False); m.add(f(r-.01,-.015)[:-1],[list(range(16))],None,I['glass'],.35); g.merge(m,W)
def capelight(h=17.):
    """white eight-sided lighthouse: a straight shaft on four steps, a round gallery on a shallow stepped dish with small blocks round its rim, and a ten-sided glazed lantern under a tiled roof with ten ridges. h: to the top of the roof"""
    S=H.Scene(); g=S.g('tower'); e=np.pi/8; k=h/17.35
    for i in range(4): sides(g,octo(flat(3.72-.36*i)*k),(-.8 if i==0 else .325*i)*k,.325*(i+1)*k,'concrete','concrete',rnd=.62+.05*i)
    for i in range(4): y=-(3.72-.36*i)*k; box(g,(0,y+.17,.325*(i+1)*k+.012),(1.75,.38,.024),0,I['green'],.7); box(g,(0,y-.012,.325*(i+.5)*k),(1.75,.024,.325*k),0,I['green'],.55)
    R=[(1.98,1.3),(1.98,1.72),(1.90,1.80),(1.86,1.80),(1.86,10.94),(1.93,11.01),(1.93,11.12),(1.88,11.16),(1.88,11.26),(1.94,11.32),(1.94,11.43),(1.88,11.47),(1.88,11.56),(1.92,11.64),(1.99,11.71),(2.07,11.76)]; lathe(g,[(flat(r)*k,z*k) for r,z in R],8,I['cleanwhite'],rot=e,smooth=False,rnd=.55)
    # the dish: nearly level under the rim, a step half way in, then hollowed down to the head of the shaft
    tr=lambda Q,rnd:turned(g,[(r*k,z*k) for r,z in Q],'cleanwhite',60,rnd=rnd)
    tr([(1.9,11.755),(2.25,11.76),(2.27,11.79),(2.25,11.82)],.62); tr([(2.25,11.82),(2.36,11.85),(2.48,11.91),(2.60,12.01),(2.67,12.11),(2.70,12.20)],.50); tr([(2.70,12.20),(2.75,12.19),(2.77,12.24)],.62); tr([(2.77,12.24),(2.98,12.25),(3.22,12.29),(3.44,12.35),(3.58,12.42),(3.66,12.49)],.50)
    tr([(3.66,12.49),(3.66,13.52)],.6); tr([(3.66,13.52),(3.50,13.52)],.6); tr([(3.50,13.52),(3.50,12.80),(1.5,12.81)],.55)
    for i in range(20): a=(i+.8)*np.pi/10; extrude(g,np.array([(0,0),(.07,0),(.25,.56),(0,.56)])*k,.20*k,I['cleanwhite'],T=frame((np.cos(a)*3.64*k,np.sin(a)*3.64*k,12.69*k),(np.cos(a),np.sin(a),0),(-np.sin(a),np.cos(a),0),(0,0,1)),rnd=.6)
    a=np.linspace(0,2*np.pi,41); tube(g,np.c_[np.cos(a)*3.58*k,np.sin(a)*3.58*k,np.full(41,13.90*k)],.038,'copper',6,rnd=.4); [rod(g,(np.cos(t)*3.58*k,np.sin(t)*3.58*k,13.45*k),(np.cos(t)*3.58*k,np.sin(t)*3.58*k,13.90*k),.017,'copper',4) for t in a[:-1]]
    # lantern: a white base, one sheet of glass to a side between dark posts, a beam above them. Curtains hang on the three sides that look inland
    e10=np.pi/10; lan=lambda Q,mat,rnd:lathe(g,[(r*k,z*k) for r,z in Q],10,I[mat],rot=e10,smooth=False,rnd=rnd); q=np.array([(np.cos(t),np.sin(t)) for t in e10+np.arange(10)*np.pi/5])*1.90*k
    lan([(1.89,12.8),(1.89,14.22),(1.93,14.23),(1.93,14.29),(1.80,14.31)],'cleanwhite',.5); lan([(1.84,14.28),(1.84,15.92)],'glass',.3); lan([(1.88,15.86),(1.96,15.87),(1.96,16.10)],'brownsteel',.35)
    for a_,b in zip(q,np.roll(q,-1,0)):
        d=b-a_; L=np.linalg.norm(d); W=T((*((a_+b)/2),0),rz=np.arctan2(d[1],d[0])); box(g,(*a_*.985,15.08*k),(.11,.11,1.60*k),0,I['brownsteel'],.25,T=None); box(g,(0,0,14.32*k),(L,.08,.06),0,I['brownsteel'],.25,T=W); n_=(a_+b)/2
        if n_[0]<-1.4*k:
            for u0,u1 in((-.43,-.04),(.05,.43)): u=np.linspace(u0,u1,33); w=.018*np.sin(np.arange(33)*np.pi/2); P=np.stack([np.c_[u*L,.018+w,np.full(33,z*k)] for z in(14.34,15.62)]); m=M(); grid(m,P,I['limewash'],smooth=True,rnd=.35,flip=False); g.merge(m,W)
    # roof: ten slopes laid with tiles over a level white soffit, a ridge on every hip with an upright end tile
    c8,s8,tn=np.cos(e10),np.sin(e10),np.tan(e10); r0,r1,z0,z1=2.54*c8*k,.20*k,16.20*k,17.35*k; rise=lambda v:z0+(z1-z0)*(.84*v+.16*np.maximum(v,0)**2.); af=lambda v:r0*(1-v)+r1*v; ZS=15.99*k
    def at(u,v): x=af(v)*tn*u; return np.array([x,-af(v),rise(v)+.05*k*abs(u)**3*(1-v)**2])
    U,V=np.linspace(-1,1,9),np.linspace(0,1,7); arch=np.array([(-.15,-.10),(.15,-.10),(.15,.12)]+[(.15*np.cos(t),.12+.19*np.sin(t)) for t in np.linspace(0,np.pi,9)[1:-1]]+[(-.15,.12)])
    for i in range(10):
        W=T(rz=e10+i*np.pi/5); m=M(); P=np.array([[at(u,v) for u in U] for v in V]); grid(m,P,I['stonepanel'],smooth=True,rnd=.5,flip=True); E=P[0]; F_=E.copy(); F_[:,1]+=.05; F_[:,0]*=.985; F_[:,2]=ZS; grid(m,np.stack([F_,E]),I['oldcopper'],smooth=False,rnd=.45,flip=True); O=np.array([[x*.76,-1.90*c8*k,16.06*k] for x in F_[:,0]]); grid(m,np.stack([F_,O]),I['cleanwhite'],smooth=False,rnd=.6,flip=False)
        w=af(0)*tn; n=8
        for j in range(n):   # a row of round tiles runs up the slope until it meets a hip, and a curved tile hangs over the eave between two rows
            x=(j-(n-1)/2)/(n/2)*w; ve=min(1.,(r0-abs(x)/tn)/(r0-r1))-.03; vs=np.linspace(0,ve,6 if ve>.5 else 4); C=np.array([at(x/(af(v)*tn),v)+[0,0,.035] for v in vs]); C[0,1]-=.05; tube(m,C[1:],.058*k,'seamgrey',6,rnd=.45+.25*(j%3)); tube(m,C[:2],.062*k,'tilej',6,rnd=.35+.10*(j%3)); a=np.arange(8)*np.pi/4; m.add(np.c_[x+np.cos(a)*.07,np.full(8,C[0,1]-.004),C[0,2]+np.sin(a)*.07],[list(range(8))],None,I['tilej'],.75)
            if j<n-1: xm=x+w/n; zc=at(xm/w,0)[2]; t=np.linspace(np.pi,2*np.pi,7); Y=-r0-.035; m.add([*[(xm+np.cos(s_)*w/n*.95,Y,zc+.045+np.sin(s_)*.095) for s_ in t]],[list(range(7))],None,I['oldcopper'],.85)
        C=np.array([at(1,v)+[0,0,.05] for v in np.linspace(.03,1,9)]); sweep(m,[(-.10,-.10),(.10,-.10),(.10,.05),(.06,.12),(-.06,.12),(-.10,.05)],C,I['tilej'],rnd=.42)
        extrude(m,arch*.82*k,.12*k,I['tilej'],T=frame(at(1,.035)+[0,0,.05],(c8,s8,0),(-s8,c8,0),(0,0,1)),rnd=.40); g.merge(m,W)
    lathe(g,[(r*k,(z+.47)*k) for r,z in((0.30,16.84),(0.31,16.92),(0.23,16.97),(0.245,17.05),(0.18,17.10),(0.195,17.17),(0.14,17.21),(0.155,17.28),(0.10,17.32),(0.115,17.38),(0.07,17.42),(0.075,17.47),(0.035,17.50),(0.028,17.74),(0,17.76))],12,I['tilej'],smooth=False,rnd=.85); [rod(g,(0,0,18.18*k),(.17*np.cos(t)*k,.17*np.sin(t)*k,18.36*k),.008,'tilej',3) for t in(.6,2.7,4.5)]
    # aerial, horn loudspeakers and lamps on the gallery
    lathe(g,[(.05,12.85*k),(.045,17.6*k),(.02,20.6*k)],6,I['steel'],c=(-1.5*k,-2.75*k,0))
    for t,z,j in((-.07,13.10,.1),(.03,13.44,-.1),(.13,13.08,.0),(.23,13.40,.15)): m=M(); lathe(m,[(.0,0),(.05,.0),(.06,.14),(.09,.24),(.17,.36),(.15,.36),(.05,.2),(0,.2)],10,I['postdark'],rnd=.4); u=np.array([np.cos(t+j),np.sin(t+j),-.08]); u/=np.linalg.norm(u); v=np.array([-u[1],u[0],0]); v/=np.linalg.norm(v); g.merge(m,frame((np.cos(t)*3.66*k,np.sin(t)*3.66*k,z*k),v,np.cross(u,v),u))
    # door and round windows, a pair on the front and a pair on the side to its right
    y=-1.86*k; box(g,(0,y-.01,2.40*k),(1.16,.10,2.20*k),0,I['cleanwhite'],.42); box(g,(0,y-.055,2.36*k),(.92,.05,2.02*k),0,I['limewash'],.35); box(g,(.34,y-.09,2.30*k),(.05,.04,.16),0,I['steel']); extrude(g,[(-1.02,3.56*k),(1.02,3.56*k),(1.02,3.68*k),(0,3.98*k),(-1.02,3.68*k)],.62,I['cleanwhite'],T=T((0,y-.31,0)),rnd=.6)
    [porthole(g,T(rz=i*np.pi/2)@T((0,y,z*k))) for i,Z in((0,(6.27,9.5)),(1,(6.85,10.1))) for z in Z]
    return S,None,[pt('giwajibung',.6,-2.2*k,16.6*k,(.2,-.8,.6))]
# ---------------------------------------------------------------- postbox
def postbox(w=2.4,d=2.1,h=5.):
    """giant postbox: green box with a red barrel top, a deep red slot in front, white lettering on the front and both flanks"""
    S=H.Scene(); g=S.g('b'); x,y=w/2,d/2; zc=h-y; q=lambda P,mat,r=.5:g.add(P,[[0,1,2,3]],None,I[mat],r); a=np.linspace(np.pi,0,15); A=np.c_[np.cos(a)*y,zc+np.sin(a)*y]
    hx,h0,h1,dp=.99,2.40,3.44,.36; F=[(-x,x,0,h0),(-x,x,h1,zc),(-x,-hx,h0,h1),(hx,x,h0,h1)]
    for a0,a1,b0,b1 in F: q([(a0,-y,b0),(a1,-y,b0),(a1,-y,b1),(a0,-y,b1)],'postgreen')
    for s in(-1,1): P=[(s*x,-s*y,0),(s*x,s*y,0),(s*x,s*y,zc),(s*x,-s*y,zc)]; q(P,'postgreen',.44); V=np.c_[np.full(15,s*x),A]; g.add(V,[list(range(15))[::(1 if s<0 else -1)]],None,I['postred'],.45)
    q([(x,y,0),(-x,y,0),(-x,y,zc),(x,y,zc)],'postgreen',.4); grid(g,np.stack([np.c_[np.full(15,-x),A],np.c_[np.full(15,x),A]]),I['postred'],smooth=True,rnd=.5,flip=False)
    # the slot
    i=-y+dp; q([(-hx,i,h0),(hx,i,h0),(hx,i,h1),(-hx,i,h1)],'postred',.45); q([(-hx,-y,h0),(hx,-y,h0),(hx,i,h0),(-hx,i,h0)],'postred',.6); q([(-hx,i,h1),(hx,i,h1),(hx,-y,h1),(-hx,-y,h1)],'postred',.25); q([(-hx,-y,h0),(-hx,i,h0),(-hx,i,h1),(-hx,-y,h1)],'postred',.35); q([(hx,i,h0),(hx,-y,h0),(hx,-y,h1),(hx,i,h1)],'postred',.35)
    [box(g,(0,i-.03,z),(1.62,.05,.05),0,I['postred'],.75) for z in(h0+.28,h1-.24)]; [box(g,(s*.81,i-.03,(h0+h1)/2),(.05,.05,h1-h0-.5),0,I['postred'],.75) for s in(-1,1)]
    m=M(); m.add([(-x,-y-.17,h1+.05),(x,-y-.17,h1+.05),(x,-y,h1+.21),(-x,-y,h1+.21),(-x,-y-.17,h1),(x,-y-.17,h1),(x,-y,h1),(-x,-y,h1)],[[0,1,2,3],[4,5,1,0],[7,6,5,4],[4,0,3,7],[5,6,2,1]],None,I['postgreen'],.95); g.merge(m)
    # seams of the steel sheets and the kerb it stands on
    for s in(-1,1): [box(g,(s*(x+.004),t*(y-.02),zc/2),(.03,.05,zc),0,I['postgreen'],.75) for t in(-1,1)]; sweep(g,[(-.02,-.02),(.02,-.02),(.02,.02),(-.02,.02)],np.c_[np.full(15,s*x),A],I['postred'],up=(1.,0,0),rnd=.7)
    box(g,(0,0,-.2),(w+.10,d+.10,.56),0,I['postgreen'],.2); box(g,(0,y+.02,1.12),(.96,.05,2.06),0,I['postgreen'],.72); box(g,(.36,y+.06,1.1),(.05,.05,.22),0,I['steel'])
    E=np.eye(4); W=T((0,-y,0)); t=np.radians(24.); write(g,T((0,-y*np.cos(t),zc+y*np.sin(t)),rx=-t),'POST',lambda i:((i-1.5)*.46,0,0),.34,t=.13); write(g,W,'간절곶 소망우체통',lambda i:((i-4)*.205,3.79,0),.185,t=.13); write(g,W,'우편',lambda i:((i-.5)*1.26,1.44,0),.33,t=.12)
    for s in(-1,1): write(g,T((s*x,0,0),rz=s*np.pi/2),'간절곶 소망우체통',lambda i:(0,3.62-i*.265,0),.215,t=.13)
    return S,None,[pt('usutong',0,-y,3.0)]
# ---------------------------------------------------------------- ring arch and timber stairs
def ringarch(r=2.65,inner=1.80,up=.6,deep=.5,seed=4):
    """arch of polished steel: two rings joined by a froth of circles of every size, a dark display across the top of the opening"""
    S=H.Scene(); g=S.g('b'); q=np.random.default_rng(seed); th=lambda R:np.linspace(-np.arcsin(up/R),np.pi+np.arcsin(up/R),37)
    for R,w in((r-.08,.16),(inner+.06,.12)): a=th(R); sweep(g,[(-deep/2,-w/2),(deep/2,-w/2),(deep/2,w/2),(-deep/2,w/2)],np.c_[np.cos(a)*R,np.zeros(37),up+np.sin(a)*R],I['zincsteel'],up=np.c_[np.cos(a),np.zeros(37),np.sin(a)],rnd=.8)
    lo,hi=inner+.12,r-.16; C=[]
    for _ in range(9000):
        a=q.uniform(-.24,np.pi+.24); s=q.uniform(lo+.05,hi-.05); p=np.array([np.cos(a)*s,up+np.sin(a)*s]); m=min([hi-s,s-lo,p[1]+.02,.225]+[np.linalg.norm(p-c)-k for *c,k in C])
        if m>.052: C.append((*p,m))
    for x,z,k in C:
        n=12 if k>.13 else 8; a=np.arange(n+1)/n*2*np.pi; f=lambda R,y:np.c_[x+np.cos(a)*R,np.full(n+1,y),z+np.sin(a)*R]; t=min(.030,k*.32); y=.17; grid(g,np.stack([f(k-t,-y),f(k,-y)]),I['zincsteel'],smooth=False,rnd=.75,flip=True); grid(g,np.stack([f(k,y),f(k-t,y)]),I['zincsteel'],smooth=False,rnd=.75,flip=True); grid(g,np.stack([f(k-t,y),f(k-t,-y)]),I['zincsteel'],smooth=True,rnd=.45,flip=True); grid(g,np.stack([f(k,-y),f(k,y)]),I['zincsteel'],smooth=True,rnd=.5,flip=True)
    c=.95; a=np.arcsin(c/inner); a=np.linspace(a,np.pi-a,15); extrude(g,np.c_[np.cos(a)*inner,up+np.sin(a)*inner],.22,I['blackmetal'],rnd=.35); print('rings',len(C)); return S,None,[]
def deckstairs(w=3.0,run=9.8,rise=4.,n=24,land=2.2):
    """timber stairs in two flights, climbing from the front to the origin, with post-and-rail fences"""
    S=H.Scene(); g=S.g('b'); m1=n//2; Y=[]; y,z=-run-land,-rise; f=run/n; prof=[(y-.9,z)]
    for i in range(n):
        if i==m1: y+=land
        z+=rise/n; box(g,(0,y+f/2,z-.03),(w,f+.05,.07),0,I['timber'],.55+.3*((i*.618)%1)); box(g,(0,y+.02,z-.06-rise/n/2),(w-.1,.04,rise/n),0,I['timber'],.25); prof.append((y+f/2,z)); y+=f
        if i==m1-1: [box(g,(0,y+(j+.5)*land/8,z-.03),(w,land/8-.012,.07),0,I['timber'],.5+.3*((j*.618)%1)) for j in range(8)]; prof+=[(y,z),(y+land,z)]
    prof=np.array(prof+[(.5,0)]); Z=lambda v:np.interp(v,prof[:,0],prof[:,1]); P=[-run-land-.7,*np.linspace(-run-land,-run/2-land,4)[1:-1],-run/2-land,-run/2,*np.linspace(-run/2,0,4)[1:-1],.1]
    for s in(-1,1):
        x=s*(w/2+.08); [(box(g,(x,v,Z(v)+.30),(.17,.17,1.70),0,I['lilacwood'],.5),box(g,(x,v,Z(v)+1.16),(.13,.13,.08),0,I['lilacwood'],.7)) for v in P]
        for a,b in zip(P[:-1],P[1:]):
            for hh,e in((.98,.07),(.55,.05)): p0,p1=np.array([x,a,Z(a)+hh]),np.array([x,b,Z(b)+hh]); L=np.linalg.norm(p1-p0); u=(p1-p0)/L; box(g,(0,0,0),(L,.055,e*2),0,I['lilacwood'],.6,T=frame((p0+p1)/2,u,(1.,0,0),np.cross(u,(1.,0,0))))
        q=[(v,Z(v)-.05) for v in(-run-land,-run/2-land,-run/2,0)]; [g.add([(x-s*.05,a[0],a[1]-.34),(x-s*.05,b[0],b[1]-.34),(x-s*.05,b[0],b[1]),(x-s*.05,a[0],a[1])],[[0,1,2,3],[3,2,1,0]],None,I['lilacwood'],.2) for a,b in zip(q[:-1],q[1:])]
    return S,None,[]
# ---------------------------------------------------------------- buildings on the hill
def pane(g,W,x,z,w,h,n=2,mat='glass',frame_='white',y=0.):
    """window set in a wall of the plane y=0"""
    box(g,(x,y+.03,z+h/2),(w,.05,h),0,I[mat],.4,T=W); [box(g,(x+(i/n-.5)*w,y-.03,z+h/2),(.07,.10,h+.07),0,I[frame_],.5,T=W) for i in range(n+1)]; [box(g,(x,y-.03,z+j*h),(w+.07,.10,.07),0,I[frame_],.5,T=W) for j in(0,1)]; box(g,(x,y-.06,z-.06),(w+.24,.18,.08),0,I['limewash'],.4,T=W)
def lighthall(tall=(5.6,3.8,8.7),wing=(15.8,6.8,5.5)):
    """exhibition hall by the lighthouse: a narrow tall block of rough white stone with a slanting strip of glass over the entrance and a painted panel on its side, and a long lower wing with a roof terrace that comes forward of it. The corner by the entrance is at (w/2, -d/2)"""
    S=H.Scene(); g=S.g('b'); w,d,h=tall; x,y=w/2,d/2; m='mosaic'
    H.ashlar(g,np.eye(4),-x,x,-y,y,-1.,h,m,'concrete'); [box(g,(s*(x-.12),0,h+.12),(.36,d+.12,.26),0,I['limewash'],.5) for s in(-1,1)]; [box(g,(0,s*(y-.12),h+.12),(w,.36,.26),0,I['limewash'],.5) for s in(-1,1)]
    # front: the glass narrows from the entrance to the top corner
    R_,b0,t0,zt=x-.22,x-2.55,x-.85,h-.75; f=-y-.02; g.add([(a,f,b) for a,b in((b0,0),(R_,0),(R_,2.75),(b0,2.75))],[[0,1,2,3]],None,I['glass'],.45); g.add([(a,f,b) for a,b in((b0,2.75),(R_,2.75),(R_,zt),(t0,zt))],[[0,1,2,3]],None,I['curtainglass'],.55)
    for t in np.linspace(0,1,8): a=b0+(t0-b0)*t; z=2.75+(zt-2.75)*t; box(g,((a+R_)/2,f-.03,z),(R_-a,.08,.06),0,I['white'],.5)
    for p,q in(((b0,0),(b0,2.75)),((b0,2.75),(t0,zt)),((R_,0),(R_,zt)),((b0+.8,0),(b0+.8,2.3)),((b0+1.6,0),(b0+1.6,2.3))): rod(g,(p[0],f-.03,p[1]),(q[0],f-.03,q[1]),.06,'white',4)
    box(g,(b0+.8,f-.03,2.3),(1.6,.08,.07),0,I['white'],.5); c=(b0+R_)/2; box(g,(c,f-.28,2.95),(2.75,.56,.52),0,I['navy'],.5); write(g,T((c,f-.57,2.97)),'간절곶등대',lambda i:((i-2)*.36,0,0),.27,t=.13); porthole(g,T((x-3.3,-y,6.9)),.42); box(g,(c,f-1.1,.08),(3.,2.2,.16),0,I['concrete'],.5)
    # side: a tall painted panel, a red sun over bands of sea and field
    n=1.35; z0,z1=1.1,h-.95; zs=z0+(z1-z0)*.60; X=x+.05; strip=lambda a,b,c: g.add([(X,-n,a),(X,n,a),(X,n,b),(X,-n,b)],[[0,1,2,3]],None,I[c],.45); E=[0,.10,.16,.24,.30,.37,.42,.50,.58,.66,.74,.82,.90,1.]
    for a,b,c in zip(E,E[1:],('patina','copper','slateblue','limewash','slateblue','copper','stucco','ochrepanel','stucco','ochrepanel','sheetgrey','ochrepanel','sheetgrey')): strip(z0+(z1-z0)*a,z0+(z1-z0)*b,c)
    a=np.linspace(0,2*np.pi,25)[:-1]; g.add(np.c_[np.full(24,X+.02),np.cos(a)*.88,zs+np.sin(a)*.88],[list(range(24))],None,I['orangered'],.55); [box(g,(x+.04,s*(n+.03),(z0+z1)/2),(.10,.08,z1-z0),0,I['white'],.5) for s in(-1,1)]; [box(g,(x+.04,0,v),(.10,2*n+.1,.08),0,I['white'],.5) for v in(z0,z1)]
    # wing with its terrace; it stands in front of the block up to the entrance
    l,e,k=wing; x1=b0-.35; x0=x1-l; y1=y; y0=y1-e; H.ashlar(g,np.eye(4),x0,x1,y0,y1,-1.,k-.9,m,'concrete'); H.ashlar(g,np.eye(4),x0,-x,y0+2.6,y1,k-.9,k+1.1,m,'concrete'); H.ashlar(g,np.eye(4),x0-.3,x1+.3,y0-.7,y0,2.75,k-.5,m,'concrete'); box(g,((x0+x1)/2,y0-.35,2.70),(l+.6,.8,.14),0,I['limewash'],.4); box(g,((x0+x1)/2,y0-.35,k-.46),(l+.6,.9,.10),0,I['limewash'],.5)
    P=[(x0-.2,y0-.6),(x1+.2,y0-.6),(x1+.2,-y-.2)]
    for (a,b),(a1,b1) in zip(P,P[1:]):
        L=np.hypot(a1-a,b1-b); W=T(((a+a1)/2,(b+b1)/2,k-.42),rz=np.arctan2(b1-b,a1-a)); [box(g,(0,0,z),(L,.05,.05),0,I['zincsteel'],.5,T=W) for z in(.5,.95)]; [box(g,(u,0,.47),(.05,.05,.95),0,I['zincsteel'],.5,T=W) for u in np.linspace(-L/2,L/2,max(2,int(L/1.3)+1))]
    [pane(g,T((0,y0,0)),a,.95,2.3,1.35,3) for a in np.linspace(x0+2.2,x1-2.,5)]; [pane(g,T((0,y0+2.6,0)),a,k-.5,2.0,1.1,3) for a in np.linspace(x0+2.2,-x-1.8,4)]; W=T((0,y1,0),rz=np.pi); [pane(g,W,-a,z,1.5,1.1,2) for z in(1.,3.9) for a in np.linspace(x0+2.,-x-1.6,5)]; W=T((x0,0,0),rz=-np.pi/2); [pane(g,W,-v,1.,1.8,1.3,2) for v in(y0+1.8,y1-1.8)]
    [box(g,((x0-x)/2,v,k+1.18),(-x-x0,.30,.20),0,I['limewash'],.5) for v in(y0+2.7,y1-.1)]; box(g,(x0+.1,(y0+2.6+y1)/2,k+1.18),(.30,e-2.6,.20),0,I['limewash'],.5); [lathe(g,[(.03,k+1),(.02,k+1+r)],5,I['steel'],c=(a,b,0)) for a,b,r in((x0+2,y0+4,4.2),(x0+3.4,y0+5,5.0),(x0+5,y0+4.,3.8),(x0+6.4,y0+5.2,3.0))]; return S,None,[]

def lensroom(turn=0.):
    """lantern of the older lighthouse, kept as a lookout: a white dome with a ball vent over a glazed drum, on an eight-sided room with a railed platform and a flight of steps"""
    S=H.Scene(); g=S.g('b'); e=np.pi/8; lathe(g,[(flat(1.95),-.6),(flat(1.95),2.25)],8,I['limewash'],rot=e,smooth=False,rnd=.5); sides(g,octo(flat(2.62)),2.25,2.55,'white','concrete',.6); g.add(np.c_[octo(flat(2.62)),np.full(8,2.25)],[list(range(8))[::-1]],None,I['white'],.3); q=octo(flat(2.52)); box(g,(.4,-1.99,1.0),(.9,.08,1.9),0,I['limewash'],.25)
    for i,(a,b) in enumerate(zip(q,np.roll(q,-1,0))):
        box(g,(*a,3.05),(.20,.20,1.05),0,I['white'],.5); lathe(g,[(.05,3.55),(.085,3.63),(.05,3.72),(0,3.73)],8,I['white'],c=(*a,0)); L=np.linalg.norm(b-a); u=(b-a)/L; W=frame((*(a+b)/2,0),(*u,0),(-u[1],u[0],0),(0,0,1))
        if i==3: continue   # the head of the steps
        [box(g,(0,0,z),(L,.13,.15),0,I['white'],.55,T=W) for z in(2.86,3.16,3.46)]; box(g,(0,0,3.05),(.13,.14,.9),0,I['white'],.5,T=W); rod(g,(W@[-L/2,0,3.68,1])[:3],(W@[L/2,0,3.68,1])[:3],.025,'copper',5)
    turned(g,[(1.42,2.55),(1.42,2.98),(1.34,3.0)],'white',28,rnd=.5); turned(g,[(1.27,3.0),(1.27,4.42)],'glass',28,a0=-190,a1=10,rnd=.3); turned(g,[(1.30,3.0),(1.30,4.42)],'white',28,a0=10,a1=170,rnd=.5); [box(g,(np.cos(t)*1.30,np.sin(t)*1.30,3.7),(.08,.08,1.5),0,I['white'],.6) for t in np.radians(np.arange(-190,11,33.3))]
    turned(g,[(1.50,4.38),(1.50,4.50),(1.38,4.54)]+[(1.38*np.cos(t),4.54+1.24*np.sin(t)) for t in np.linspace(.08,1.24,7)]+[(.46,5.74),(.42,5.90),(.27,5.94),(.27,6.10)],'white',28,rnd=.6); turned(g,[(np.cos(t)*.31,6.34+np.sin(t)*.31) for t in np.linspace(-1.0,1.5,8)],'white',14,rnd=.6); lathe(g,[(.03,6.6),(.02,7.7)],5,I['white']); box(g,(.12,0,7.55),(.42,.02,.16),0,I['white']); lathe(g,[(.18,3.05),(.40,3.3),(.44,3.62),(.38,3.9),(.14,4.1)],12,I['steel'],rnd=.8)
    # steps against the wall, their outer side closed
    a,b=q[3],q[4]; m_=(a+b)/2; o=unit(m_); W=frame((*m_,0),(-o[1],o[0],0),(-o[0],-o[1],0),(0,0,1)); n=13; w=1.1
    for i in range(n): z=2.55*(n-i)/(n+1); box(g,(0,-.30*(i+.5),z-.09),(w,.33,.18),0,I['concrete'],.5,T=W)
    for s in(-1,1): P=np.array([(s*w/2,0,-.4),(s*w/2,-.30*n,-.4),(s*w/2,-.30*n,.12),(s*w/2,0,2.5),(s*(w/2+.12),0,-.4),(s*(w/2+.12),-.30*n,-.4),(s*(w/2+.12),-.30*n,.12),(s*(w/2+.12),0,2.5)]); mm=M(); f=[[0,1,2,3],[7,6,5,4],[2,6,7,3],[1,5,6,2]]; mm.add(P,f+[t[::-1] for t in f],None,I['white'],.5); g.merge(mm,W); [rod(g,(W@[s*(w/2+.06),-.30*n*t,2.5-2.38*t,1])[:3],(W@[s*(w/2+.06),-.30*n*t,3.5-2.38*t,1])[:3],.025,'zincsteel',5) for t in np.linspace(0,1,6)]; [rod(g,(W@[s*(w/2+.06),0,2.5+z,1])[:3],(W@[s*(w/2+.06),-.30*n,.12+z,1])[:3],.022,'zincsteel',5) for z in(.5,1.)]
    return S,None,[]
def radartower(h=21.8,s=1.6):
    """lattice tower with a landing half way up, spreading into a square platform with a turning aerial on top. s: width of the lattice"""
    S=H.Scene(); g=S.g('b'); n0=h-2.4*s; mast(g,0,0,-.6,n0,2.6*s,'white',9,.72); q=np.array([(-1,-1),(1,-1),(1,1),(-1,1)],float); r0,r1=.94*s,1.75*s; z1=h-.6
    for i in range(4):
        p,o=q[i],q[(i+1)%4]; a,c,d=(*p*r0,n0),(*p*r1,z1),(*o*r1,z1); rod(g,a,c,.10,'white',4); rod(g,a,d,.06,'white',4); rod(g,(*o*r0,n0),c,.06,'white',4); rod(g,c,d,.10,'white',4); [rod(g,(*p*r1,z1+z),(*o*r1,z1+z),.03,'white',4) for z in(.55,1.1)]; [rod(g,(*(p*(1-t)+o*t)*r1,z1),(*(p*(1-t)+o*t)*r1,z1+1.1),.03,'white',4) for t in(0,.25,.5,.75)]
        m_=1.28*s; zl=.40*h; rod(g,(*p*m_,zl),(*o*m_,zl),.08,'white',4); [rod(g,(*p*m_,zl+z),(*o*m_,zl+z),.03,'white',4) for z in(.55,1.1)]; [rod(g,(*(p*(1-t)+o*t)*m_,zl),(*(p*(1-t)+o*t)*m_,zl+1.1),.03,'white',4) for t in(0,.33,.67)]
    box(g,(0,0,z1+.05),(2*r1,2*r1,.10),0,I['zincsteel'],.4); box(g,(0,0,.40*h),(2.5*s,2.5*s,.08),0,I['zincsteel'],.4); lathe(g,[(.5,z1+.1),(.45,z1+1.5),(.24,z1+1.6),(.24,z1+2.3)],10,I['white']); box(g,(0,0,z1+2.5),(6.2,.45,.40),0,I['white'],.6,T=T((0,0,0),rz=.5)); rod(g,(r1*.9,r1*.9,z1),(r1*.9,r1*.9,z1+6.5),.04,'steel',5); [box(g,(-r1-.25,y,z1-.8),(.6,.6,.5),0,I['white'],.5) for y in(-1.2,.9)]; box(g,(0,0,-.1),(3.6*s,3.6*s,.7),0,I['concrete'],.4); return S,None,[]

def ringmast(h=20.):
    """steel mast with a ring of aerials round its head"""
    S=H.Scene(); g=S.g('b'); lathe(g,[(.34,-.3),(.30,.6),(.20,h-2)],10,I['zincsteel'],rnd=.4); a=np.linspace(0,2*np.pi,17)
    for z,r in((h-2.4,1.25),(h-1.3,1.55)): tube(g,np.c_[np.cos(a)*r,np.sin(a)*r,np.full(17,z)],.05,'zincsteel',5)
    for t in a[:-1:2]: c,s=np.cos(t),np.sin(t); rod(g,(0,0,h-3.4),(c*1.25,s*1.25,h-2.4),.04,'zincsteel',4); rod(g,(c*1.25,s*1.25,h-2.4),(c*1.55,s*1.55,h-1.3),.035,'zincsteel',4); box(g,(c*1.62,s*1.62,h-1.2),(.20,.20,1.1),0,I['white'],.5)
    rod(g,(0,0,h-2),(0,0,h+1.4),.03,'steel',5); return S,None,[]
def drumhall(w=15.,d=8.,r=4.6):
    """one-storey hall of pale brick with a round panelled drum on its roof and a cluster of aerials"""
    S=H.Scene(); g=S.g('b'); x,y=w/2,d/2; H.ashlar(g,np.eye(4),-x,x,-y,y,-1.,2.9,'ashbrick','concrete'); box(g,(0,-.3,3.12),(w+.9,d+1.3,.46),0,I['limewash'],.6); c=(1.8,.6)
    box(g,(-x+3.4,-y-.03,1.15),(3.4,.10,2.3),0,I['glass'],.4); [box(g,(-x+3.4+a,-y-.08,1.15),(.08,.10,2.35),0,I['white'],.5) for a in(-1.7,-.6,.6,1.7)]; [pane(g,T((0,-y,0)),a,1.25,1.9,1.1,2) for a in(1.2,4.6)]; box(g,(-x+3.4,-y-.42,2.62),(3.0,.10,.42),0,I['paint'],.6); [pane(g,T((x,0,0),rz=np.pi/2),a,1.2,1.7,1.1,2) for a in(-1.8,1.8)]
    turned(g,[(r,3.3),(r,5.9)],'limewash',36,c,rnd=.5); turned(g,[(r+.18,5.86),(r+.18,6.40)],'limewash',36,c,rnd=.62); turned(g,[(r,5.86),(r+.18,5.86)],'limewash',36,c,rnd=.3); turned(g,[(r+.18,6.4),(.01,6.42)],'concrete',36,c,rnd=.5); [box(g,(0,0,0),(.05,.03,2.6),0,I['concrete'],.2,T=T((c[0]+np.cos(t)*(r+.005),c[1]+np.sin(t)*(r+.005),4.6),rz=t+np.pi/2)) for t in np.arange(36)*np.pi/18]
    q=np.random.default_rng(6)
    for i in range(6): t=i*np.pi/3+.3; p=np.array([c[0]+np.cos(t)*1.7,c[1]+np.sin(t)*1.7]); z=q.uniform(8.6,10.2); rod(g,(*p,6.4),(*p,z),.06,'zincsteel',5); rod(g,(*p,z-1.2),(*c,z-1.8),.03,'zincsteel',4); [box(g,(0,0,0),(.30,.16,1.35),0,I['white'],.5,T=T((p[0]+np.cos(t+k)*.35,p[1]+np.sin(t+k)*.35,z-.6),rz=t+k+np.pi/2)) for k in(-.8,0.,.8)]
    rod(g,(c[0]-2.9,c[1],6.4),(c[0]-2.9,c[1],12.),.07,'zincsteel',5); [rod(g,(c[0]-2.9+a,c[1],10.8),(c[0]-2.9+a,c[1],11.9),.03,'zincsteel',4) for a in(-.8,-.4,.4,.8)]; rod(g,(c[0]-3.8,c[1],11.),(c[0]-2.,c[1],11.),.05,'zincsteel',4); return S,None,[]
# ---------------------------------------------------------------- stones
def capestone(text='간절곶'):
    """boulder with the name of the cape cut into its flat face, on a kerb of small flat stones"""
    from sdf import S as D; from landmarks import solid
    S=H.Scene(); g=S.g('b'); st=.05; s=D((-2.1,-.95,-.5),(2.1,.95,3.0),st); x,y,z=(s.P[...,i] for i in range(3)); n=np.random.default_rng(14)
    P=np.array([(-1.62,-.45),(1.05,-.45),(1.30,.55),(1.74,1.20),(1.60,1.55),(.95,2.02),(.42,2.52),(-.18,2.62),(-.80,2.30),(-1.35,1.55),(-1.62,.75)]); d=np.full(s.d.shape,-9.,np.float32)
    for a,b in zip(P,np.roll(P,-1,0)): t=(b-a)/np.linalg.norm(b-a); d=np.maximum(d,((x-a[0])*t[1]-(z-a[1])*t[0]).astype(np.float32))
    back=.62-.24*np.clip(z/2.6,0,1); q=np.maximum(np.abs(y+.02)-back,0)
    for _ in range(6): v=n.normal(size=3); v/=np.linalg.norm(v); d=d+(.022*np.sin(2*np.pi*(s.P@v)/n.uniform(.5,1.5)+n.uniform(0,6))).astype(np.float32)
    e=.22; k=np.maximum(d+e,0); f=np.maximum(np.abs(y)-(back-e),0); s.d=(np.sqrt(k*k+f*f)-e+np.minimum(np.maximum(d+e,np.abs(y)-(back-e)),0)).astype(np.float32); fy=lambda X,Z:(lambda c:s.lo[1]+st*(np.argmax(c<0)-c[np.argmax(c<0)]/(c[np.argmax(c<0)]-c[np.argmax(c<0)-1]+1e-9)-0.) if (c<0).any() else -.4)(s.d[int(round((X-s.lo[0])/st)),:,int(round((Z-s.lo[2])/st))]); g.merge(solid(s,st,'stone',2600))
    for i,c in enumerate(text):
        cx,cz,a=((-.86,1.50,.16),(-.05,1.74,.0),(.74,1.52,-.16))[i]; R=np.array([[np.cos(a),-np.sin(a)],[np.sin(a),np.cos(a)]])
        for q in strokes(c):
            p,r=((np.array(q).reshape(2,2)-.5)*[.60,.58])@R.T+[cx,cz]; m=max(1,int(np.ceil(np.linalg.norm(r-p)/.14)))
            for j in range(m): u,v=p+(r-p)*j/m,p+(r-p)*(j+1)/m; l=np.linalg.norm(v-u); t=(v-u)/l; o=(u+v)/2; box(g,(0,0,0),(l+.035,.05,.064),0,I['dark'],.5,T=frame((o[0],fy(*o)-.012,o[1]),(t[0],0,t[1]),(0,1,0),(-t[1],0,t[0])))
    for z,w,o in((1.02,1.45,-.12),(.88,1.65,-.12),(.70,1.0,-.12)):
        for j in range(int(w/.075)): X=o-w/2+j*.075; n.random()<.82 and box(g,(X,fy(X,z)-.006,z),(.040,.016,.048),0,I['dark'],.6)
    for i in range(34):   # kerb
        t=i/34*2*np.pi; px,py=np.sign(np.cos(t))*abs(np.cos(t))**.6*2.15,np.sign(np.sin(t))*abs(np.sin(t))**.6*1.15; [box(g,(0,0,0),(n.uniform(.30,.46),n.uniform(.22,.32),.11),0,I['stone'],n.random(),T=T((px*(1-.02*k),py*(1-.02*k),.02+.115*k),rz=np.arctan2(1.15*np.cos(t),-2.15*np.sin(t))+n.normal()*.08)) for k in(0,1)]
    sides(g,[(np.sign(np.cos(t))*abs(np.cos(t))**.6*2.05,np.sign(np.sin(t))*abs(np.sin(t))**.6*1.05) for t in np.arange(24)/12*np.pi],-.4,.14,'stone','gravel'); return S,None,[pt('pyoseok',0,-.6,1.7)]
def flagpaving(rings,ground=LAY0,size=.95,gap=.15,seed=5,mat='bluestone',holes=()):
    """irregular flat stones laid with wide joints inside the outlines, following the ground"""
    from scipy.spatial import Voronoi; from shapely.geometry import Polygon,Point; from shapely.ops import unary_union
    S=H.Scene(); g=S.g('b'); r=np.random.default_rng(seed); z=lay(ground); A=unary_union([Polygon(q).buffer(0) for q in rings]); A=A.difference(unary_union([Polygon(q) for q in holes])) if holes else A; x0,y0,x1,y1=A.bounds; X,Y=np.meshgrid(np.arange(x0-3,x1+3,size),np.arange(y0-3,y1+3,size*.80)); X=X+(np.arange(X.shape[0])%2)[:,None]*size*.5; P=np.c_[X.ravel(),Y.ravel()]+r.uniform(-.30,.30,(X.size,2))*size; V=Voronoi(P); n=0
    for i,k in enumerate(V.point_region):
        c=V.regions[k]
        if -1 in c or not c or not A.contains(Point(P[i])): continue
        q=Polygon(V.vertices[c]).buffer(-gap*r.uniform(.35,.65)).simplify(.05)
        if q.geom_type!='Polygon' or q.area<.10: continue
        q=np.array(q.exterior.coords)[:-1]; q=q if area(q)>0 else q[::-1]; m=q.mean(0); t=z(q[:,0],q[:,1])+.082; b=np.roll(np.arange(len(q)),-1); s=float(r.uniform(.15,.95)); g.add(np.c_[q,t],[list(range(len(q)))],None,I[mat],s); lo=m+(q-m)*1.03; k_=len(q); g.add(np.r_[np.c_[lo,t-.12],np.c_[q,t]],[[j,int(b[j]),k_+int(b[j]),k_+j] for j in range(k_)],None,I[mat],s); n+=1
    print('flags',n); return S,None,[]
def dragonstele(h=5.):
    """tall square stone on a tortoise. A scaly body lies in a ring round its head, folds over itself and lifts two claws that nearly meet; the tail hangs down one corner"""
    from works import ball
    S=H.Scene(); g=S.g('b'); m='oldgranite'; r=np.random.default_rng(3); box(g,(0,.1,.0),(2.5,3.0,.34),0,I['stone'],.5)
    turned(g,[(1.12,.10),(1.20,.26),(1.12,.36),(.98,.52),(.80,.72),(.66,.82),(.66,.90),(.74,.92),(.74,1.02),(.60,1.04)],m,28,(0,.1),rnd=.5); [box(g,(0,0,0),(.10,.07,.12),0,I[m],.7,T=T((np.cos(a)*.75,.1+np.sin(a)*.75,.97),rz=a+np.pi/2)) for a in np.arange(20)*np.pi/10]
    [ball(g,(s*.92,y,.26),.30,m,(.95,1.3,.62),8) for s in(-1,1) for y in(-.66,.86)]; branch(g,[(0,-.85,.42),(0,-1.25,.60),(0,-1.55,.90)],[.27,.21,.19],9,m); ball(g,(0,-1.74,.98),.26,m,(.85,1.25,.75),12); [ball(g,(s*.15,-1.86,1.06),.05,m,(1,1,1),6) for s in(-1,1)]
    z0,z1=1.0,h*.68; q=np.array([(-1,-1),(1,-1),(1,1),(-1,1)],float); w=lambda z:np.interp(z,[z0,z1],[.47,.43]); P=np.r_[np.c_[q*w(z0)*[1,.86],np.full(4,z0)],np.c_[q*w(z1)*[1,.86],np.full(4,z1)]]; P[:,1]+=.1; g.add(P,[[i,(i+1)%4,4+(i+1)%4,4+i] for i in range(4)]+[[4,5,6,7]],None,I[m],.5)
    zr=z1+.02; a=np.linspace(0,2*np.pi,33); branch(g,np.c_[np.cos(a)*.43,.1+np.sin(a)*.40,np.full(33,zr)],np.full(33,.25),11,m)
    for a_ in np.arange(30)*np.pi/15:   # scales
        for b in(-.75,-.25,.25,.75): c=a_+(.105 if b in(-.75,.25) else 0); R=.43+np.cos(b)*.245; ball(g,(np.cos(c)*(R-.02),.1+np.sin(c)*(R-.02)*.95,zr+np.sin(b)*.225),.072,m,(1,1,.95),7)
    for i in range(6): a_=i*np.pi/3+.3; ball(g,(np.cos(a_)*.33,.1+np.sin(a_)*.31,zr+.42+.05*(i%2)),.235,m,(1.05,1.05,.92),10)
    ball(g,(0,.1,zr+.42),.40,m,(1,1,.75),10); top=h
    for s in(-1,1):
        branch(g,[(s*.28,.1,zr+.50),(s*.43,.1,zr+.80),(s*.42,.1,zr+1.08),(s*.27,.1,top-.26),(s*.10,.1,top-.16)],[.17,.145,.13,.115,.08],9,m); [branch(g,[(s*.24,.1+k*.05,top-.27),(s*.20,.1+k*.12,top-.10),(s*.08,.1+k*.10,top+.0)],[.06,.045,.015],6,m) for k in(-1,0,1)]
    branch(g,[(-.33,-.32,zr-.05),(-.47,-.36,zr-.34),(-.30,-.40,zr-.62),(-.44,-.37,zr-1.0),(-.49,-.33,zr-1.42)],[.13,.115,.095,.07,.02],8,m); [branch(g,[(-.33,-.41,zr-.60),(-.12,-.40,zr-.52),(-.02,-.39,zr-.42)],[.06,.045,.015],6,m)]; return S,None,[]
def stonemound(r=3.6,h=.75,seed=6):
    """low mound with uneven courses of flat stones round it and creeping juniper between them"""
    from sights import tuft
    S=H.Scene(); g=S.g('b'); q=np.random.default_rng(seed); X=[]; f=lambda a:1+.13*np.sin(a*2+1)+.07*np.sin(a*5); a=np.linspace(0,2*np.pi,41); L=[(1.06,-1.0),(1.0,.05),(.86,h*.55),(.70,h*.92),(.55,h),(.01,h)]; grid(g,np.stack([np.c_[np.cos(a)*r*k*f(a),np.sin(a)*r*k*f(a)*.86,np.full(41,z)] for k,z in L]),I['duff'],smooth=True,rnd=.4,flip=True)
    for k,z,n in((1.0,-.05,24),(.86,h*.42,19),(.70,h*.74,14)):
        for i in range(n):
            b=(i+q.uniform(-.25,.25))/n*2*np.pi; R=r*k*f(b)*q.uniform(.96,1.05); q.random()<.86 and X.append((np.cos(b)*R,np.sin(b)*R*.86,z,q.uniform(.65,1.25),q.uniform(.42,.7),q.uniform(.26,.44),np.degrees(np.arctan2(np.cos(b)*.86,-np.sin(b)))+q.normal()*12))
    g.merge(crags(X,seed)[1].m['b'],np.eye(4))
    for i in range(20):
        b=q.random()*2*np.pi; k=q.uniform(.72,.98); c=np.array([np.cos(b)*r*k*f(b),np.sin(b)*r*k*f(b)*.86,np.interp(k,[.70,.86,1.],[h*.92,h*.55,.05])+.10])
        for _ in range(34): v=q.normal(size=2)*.24; spray(g,c+[v[0],v[1],.14*q.random()],[v[0],v[1],.1],q.uniform(.10,.17),q,'frond',.6)
    return S,None,[]
# ---------------------------------------------------------------- along the walks
def ropefence(rows,ground=LAY0,h=.88,every=2.3,ropes=(.80,.50),post='timber',cap=True):
    """timber posts with pale ropes between them, following the ground"""
    S=H.Scene(); g=S.g('b'); z=lay(ground); a=M(); box(a,(0,0,h/2-.15),(.13,.13,h+.3),0,I[post],.5); cap and box(a,(0,0,h+.02),(.16,.16,.05),0,I['blackmetal'],.4); S.lib[f'rp{post}{h}']=('m',a); X=[]
    for l in rows:
        l=np.asarray(l,float); d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(l,axis=0),axis=1))]; n=max(1,int(round(d[-1]/every))); q=np.linspace(0,d[-1],n+1); P=np.c_[np.interp(q,d,l[:,0]),np.interp(q,d,l[:,1])]; P=np.c_[P,z(P[:,0],P[:,1])]; t=np.gradient(P,axis=0); X+=[T(tuple(p),rz=float(np.arctan2(v[1],v[0]))) for p,v in zip(P,t)]
        for p,r in zip(P[:-1],P[1:]):
            for k in ropes: C=np.array([p+(r-p)*u+[0,0,k-.30*u*(1-u)] for u in(0,.33,.67,1)]); tube(g,C,.018,'edgewhite',4,rnd=.4)
    S.put(f'rp{post}{h}',X); return S,None,[]
def railfence(rows,ground=LAY0,h=1.15,every=2.2,rails=(1.02,.58),mat='timber',w=.12):
    """post-and-rail fence of squared timber, following the ground"""
    S=H.Scene(); g=S.g('b'); z=lay(ground); a=M(); box(a,(0,0,h/2-.15),(w,w,h+.3),0,I[mat],.5); box(a,(0,0,h+.02),(w*.8,w*.8,.05),0,I[mat],.7); S.lib[f'rf{mat}{h}']=('m',a); X=[]
    for l in rows:
        l=np.asarray(l,float); d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(l,axis=0),axis=1))]; n=max(1,int(round(d[-1]/every))); q=np.linspace(0,d[-1],n+1); P=np.c_[np.interp(q,d,l[:,0]),np.interp(q,d,l[:,1])]; P=np.c_[P,z(P[:,0],P[:,1])]; t=np.gradient(P,axis=0); X+=[T(tuple(p),rz=float(np.arctan2(v[1],v[0]))) for p,v in zip(P,t)]
        for p,r in zip(P[:-1],P[1:]):
            L=np.linalg.norm(r-p); u=(r-p)/L; v=unit(np.cross(UP,u)); [box(g,(0,0,0),(L,.05,.09),0,I[mat],.6,T=frame((p+r)/2+[0,0,k],u,v,np.cross(u,v))) for k in rails]
    S.put(f'rf{mat}{h}',X); return S,None,[]
def barsfence(rows,ground=LAY0,h=1.2,every=2.4,mat='white'):
    """white steel fence of upright bars between posts"""
    S=H.Scene(); z=lay(ground); W_={}
    X=[]
    for l in rows:
        l=np.asarray(l,float); d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(l,axis=0),axis=1))]; n=max(1,int(round(d[-1]/every))); q=np.linspace(0,d[-1],n+1); P=np.c_[np.interp(q,d,l[:,0]),np.interp(q,d,l[:,1])]; P=np.c_[P,z(P[:,0],P[:,1])]
        for p,r in zip(P[:-1],P[1:]): t=r-p; L=float(np.hypot(*t[:2])); W=np.eye(4); W[:3,0]=t/every; W[:3,1]=[-t[1]/L,t[0]/L,0]; W[:3,3]=p; X.append(W)
    a=M(); box(a,(0,0,h/2-.1),(.10,.10,h+.3),0,I[mat],.5); [box(a,(every/2,0,k),(every,.05,.06),0,I[mat],.5) for k in(h-.05,.16)]; [box(a,(every*(i+.5)/12,0,h/2+.05),(.028,.028,h-.2),0,I[mat],.55) for i in range(12)]; S.lib['bars']=('m',a); S.put('bars',X); return S,None,[]
def hoops(at,colour='skypaint',w=1.9,h=.78):
    """steel hoops that keep cars off the pavement: x, y, z, heading in degrees"""
    S=H.Scene(); a=M(); r=.16; t=np.linspace(np.pi,np.pi/2,4); C=[(-w/2,0,-.2),(-w/2,0,h-r)]+[(-w/2+r+np.cos(k)*r,0,h-r+np.sin(k)*r) for k in t[1:]]; C=np.array(C+[(-x,y,z) for x,y,z in C[::-1]]); t=np.arange(8)*np.pi/4; sweep(a,np.c_[np.cos(t)*.055,np.sin(t)*.055],C,I[colour],up=(0,1.,0),smooth=True,rnd=.6); [box(a,(s*w/2,0,.42),(.135,.135,.10),0,I['yellow'],.5) for s in(-1,1)]; rod(a,(-w/2,0,.36),(w/2,0,.36),.03,colour,6); S.lib['hoop']=('m',a); S.put('hoop',[T((x,y,z),rz=np.radians(k)) for x,y,z,k in at]); return S,None,[]
def winglamps(at,h=6.4):
    """street lamps with two lifted wings: x, y, z, heading in degrees"""
    S=H.Scene(); a=M(); lathe(a,[(.12,-.3),(.12,.7),(.075,.8),(.05,h)],8,I['blackmetal'],rnd=.6)
    for s in(-1,1): C=curve(np.array([(0,0,h-1.3),(s*.45,0,h-.55),(s*1.25,0,h-.12),(s*1.65,0,h-.10)]),7); tube(a,C,.035,'zincsteel',6,rnd=.4); rod(a,(0,0,h-.1),(s*.8,0,h-.32),.025,'zincsteel',5); box(a,(s*1.45,0,h-.10),(.72,.26,.07),0,I['zincsteel'],.6); box(a,(s*1.45,0,h-.145),(.60,.20,.02),0,I['ledline'],.5)
    S.lib['wing']=('m',a); S.put('wing',[T((x,y,z),rz=np.radians(k)) for x,y,z,k in at]); return S,None,[]
def bollards(at,h=.85):
    """short dark light posts beside the paving: x, y, z"""
    S=H.Scene(); a=M(); lathe(a,[(.075,-.2),(.075,h-.22)],8,I['blackmetal'],rnd=.5); lathe(a,[(.06,h-.22),(.06,h-.08)],8,I['whiteglass'],rnd=.6); lathe(a,[(.085,h-.08),(.085,h-.02),(.02,h)],8,I['blackmetal'],rnd=.5); S.lib['bollard']=('m',a); S.put('bollard',[T((x,y,z)) for x,y,z in at]); return S,None,[]
def flowerbank(bands,ground=LAY0,seed=9):
    """low flowers in long bands of one colour each on a slope: [outline, colour]"""
    from shapely.geometry import Polygon,Point
    S=H.Scene(); r=np.random.default_rng(seed); z=lay(ground); X={}
    for q,mat in bands:
        P=Polygon(q); x0,y0,x1,y1=P.bounds; nm=f'bank{mat}'
        if nm not in S.lib:
            m=M()
            for _ in range(26): c=np.append(r.uniform(-.40,.40,2),r.uniform(.08,.19)); n=unit([*r.normal(size=2)*.5,1.]); u=unit(np.cross(n,(1.,.2,0))); v=np.cross(n,u); s=r.uniform(.09,.135); m.add([c-u*s-v*s,c+u*s-v*s,c+u*s+v*s,c-u*s+v*s],[[0,1,2,3]],[[(0,0),(1,0),(1,1),(0,1)]],I[mat],r.random())
            for _ in range(9): c=np.append(r.uniform(-.42,.42,2),.02); a=r.random()*6.28; d=np.array([np.cos(a),np.sin(a),1.])*.09; k=np.array([-np.sin(a),np.cos(a),0])*.035; m.add([c,c+d-k,c+d*1.5,c+d+k],[[0,1,2,3]],[[(0,.5),(.5,0),(1,.5),(.5,1)]],I['palmblade'],r.random())
            S.lib[nm]=('m',m)
        for x in np.arange(x0+.2,x1,.52):
            for y in np.arange(y0+.2,y1,.52):
                p=(x+r.uniform(-.12,.12),y+r.uniform(-.12,.12)); P.contains(Point(p)) and X.setdefault(nm,[]).append(T((*p,float(z(*p))),rz=r.random()*6.28,s=(1,1,r.uniform(.8,1.3))))
    [S.put(k,v) for k,v in X.items()]; return S,None,[]
def whitemill(h=9.,r0=2.7,r1=1.55,arm=4.6,spin=.55):
    """windmill clad in white boards with sky-blue corners and a blue cap, four lattice arms and arched windows under blue hoods"""
    S=H.Scene(); g=S.g('b'); n=6; b=h*.74; a=np.arange(n)/n*2*np.pi+np.pi/n-np.pi/2; Q=lambda z:np.c_[np.cos(a),np.sin(a)]*np.interp(z,[0,b],[r0,r1]); Z=np.linspace(-.3,b,25)
    for z0,z1 in zip(Z[:-1],Z[1:]):   # lapped boards
        A,B=Q(max(z0,0))*1.014,Q(max(z1,0)); g.add(np.r_[np.c_[A,np.full(n,z0)],np.c_[B,np.full(n,z1)]],[[i,(i+1)%n,n+(i+1)%n,n+i] for i in range(n)],None,I['cleanwhite'],.62)
    for i in range(n): p,q=Q(0)[i],Q(b)[i]; rod(g,(*p*1.01,-.3),(*q*1.02,b),.075,'skypaint',5)
    P=lambda k,z:np.c_[np.cos(a)*k,np.sin(a)*k,np.full(n,z)]; R=np.concatenate([P(r1*1.24,b-.05),P(r1*1.16,b+.10),P(r1*.74,b+1.15),P(.18,b+1.62)]); g.add(R,[[j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i] for j in range(3) for i in range(n)]+[[3*n+i for i in range(n)]],None,I['skypaint'],.62); g.add(P(r1*1.24,b-.05),[list(range(n))[::-1]],None,I['skypaint'],.3); rod(g,(0,0,b+1.5),(0,0,b+4.2),.03,'steel',5)
    W0=T((0,-r1*.866-.55,b+.15),rx=-.10); lathe_=M(); lathe(lathe_,[(.16,-1.3),(.16,.1),(.24,.12),(.24,.34),(0,.36)],8,I['blackmetal']); g.merge(lathe_,W0@T(rx=np.pi/2))
    for k in range(4):
        W=W0@T((0,-.28,0))@T(ry=k*np.pi/2+spin); [box(g,(x,0,arm/2+.3),(.07,.06,arm),0,I['steel'],.3,T=W) for x in(-.05,.42,.86)]; [box(g,(.40,0,z),(.98,.045,.05),0,I['steel'],.35,T=W) for z in np.arange(.95,arm+.31,.33)]
    def hood(W,z,w=1.0,t=1.25):
        a_=np.linspace(0,np.pi,9); O=np.c_[np.cos(a_)*w/2,z+t-w/2+np.sin(a_)*w/2]; F=np.r_[[(-w/2,z),(w/2,z)],O]; g.merge((lambda m:(m.add(np.c_[F[:,0],np.full(len(F),-.03),F[:,1]],[list(range(len(F)))],None,I['glass'],.4),m)[1])(M()),W); G=np.c_[O[:,0]*1.18,O[:,1]*1.0+.03]; grid_=M(); grid(grid_,np.stack([np.c_[G[:,0],np.full(9,-.34),G[:,1]-.10],np.c_[G[:,0]*.98,np.full(9,.04),G[:,1]+.05]]),I['skypaint'],smooth=True,rnd=.55,flip=True); grid(grid_,np.stack([np.c_[G[:,0]*.98,np.full(9,.04),G[:,1]+.05],np.c_[G[:,0],np.full(9,-.34),G[:,1]-.10]]),I['skypaint'],smooth=True,rnd=.3,flip=True); g.merge(grid_,W)
        [box(g,(x,-.05,z+(t-.1)/2),(.05,.05,t-.1),0,I['cleanwhite'],.5,T=W) for x in(-w/2,0,w/2)]; [box(g,(0,-.05,z+k),(w,.05,.05),0,I['cleanwhite'],.5,T=W) for k in(0,t*.45)]
    ap=lambda z:np.interp(z,[0,b],[r0,r1])*np.cos(np.pi/n); tilt=np.arctan((r0-r1)*np.cos(np.pi/n)/b)
    for i,z in((0,4.0),(1,.9),(2,3.6),(4,3.9),(5,1.0)): hood(T(rz=i*2*np.pi/n)@T((0,-ap(z),z),rx=-tilt)@T((0,-.02,-z)),z)
    return S,None,[]
def crags(stones,seed=3,mat='stone'):
    """angular blocks of rock split along joints, half sunk in the ground: [x, y, z of the foot, width, depth, height, turn in degrees]"""
    out=[]
    for fine in(0,1):
        S=H.Scene(); g=S.g('b'); r=np.random.default_rng(seed)
        for x,y,z,w,d,h,a in stones:
            m=int(np.clip(w*(11 if fine else 5),16 if fine else 10,40)); k=int(m*.62); p=(46 if fine else 40)
            q=np.array([[1,0,.10],[-1,0,.05],[0,1,.12],[0,-1,-.02],[.10,.05,1]],float)+r.normal(size=(5,3))*.16; c=r.normal(size=(9,3)); c[:,2]=np.abs(c[:,2])*.8+.15; q=np.r_[q,c,[[0,0,-1]]]; q/=np.linalg.norm(q,axis=1)[:,None]; e=np.r_[r.uniform(.80,1.0,5),r.uniform(.80,1.12,9),1.3]
            t=np.linspace(0,2*np.pi,m+1); f=np.linspace(-.5,np.pi/2,k)[:,None]; U=np.stack([np.cos(f)*np.cos(t),np.cos(f)*np.sin(t),np.broadcast_to(np.sin(f),(k,m+1))],2); R=(np.maximum(np.einsum('ijk,lk->ijl',U,q)/e,0)**p).sum(2)**(-1/p)
            v=r.normal(0,1,3); v/=np.linalg.norm(v); s_=(U*R[...,None])@v; R=R*(1-.05*np.exp(-((s_-r.uniform(-.3,.3))/.035)**2))*(1+.012*np.sin(U@r.normal(0,9,3)+r.uniform(0,6))); R[:,-1]=R[:,0]; b=np.radians(a); L=U*R[...,None]*[w/2,d/2,h]
            P_=np.stack([x+L[...,0]*np.cos(b)-L[...,1]*np.sin(b),y+L[...,0]*np.sin(b)+L[...,1]*np.cos(b),z+L[...,2]],2); grid(g,P_,I[mat],smooth=True,rnd=float(r.uniform(.1,.9)),flip=True)
        out.append(S)
    return out[0],out[1],[]
def windpines(at,seed=5):
    """black pines by the sea: a leaning trunk that forks low and a broad domed crown of needle pads. at: [x, y, z of the foot, turn in degrees, height]"""
    S=H.Scene()
    for v in range(3):
        r=np.random.default_rng(seed+v); m=M(); lean=np.array([r.uniform(.05,.16),r.uniform(-.05,.05)]); T_=np.array([[lean[0]*t**1.4+.015*np.sin(t*7+v),lean[1]*t+.02*np.sin(t*5+v*2),t*.52] for t in np.linspace(0,1,7)]); branch(m,[np.r_[T_[0,:2],-.04],*T_[1:]],[.034,.030,.028,.026,.024,.022,.019],8,'bark'); pads=[]
        for i in range(15):   # limbs end on a low dome, one pad of needles after another
            f=np.arccos(1-(i+.5)/15*1.12); a=i*2.4+r.uniform(-.3,.3); d=r.uniform(.86,1.08); e=np.array([T_[-1,0]*.8+np.sin(f)*np.cos(a)*.50*d,T_[-1,1]*.8+np.sin(f)*np.sin(a)*.46*d,.53+.40*np.cos(f)*d]); o=T_[int(np.clip(6-f*2.2,2,6))]; c=o*.45+e*.55+[0,0,-.03]; branch(m,[o,(o+c)/2+[0,0,.01],c,(c+e)/2+[0,0,.015],e],[.015,.013,.011,.008,.004],6,'bark'); w=r.uniform(.15,.20); pads.append((e,w)); k=c*.3+e*.7+[*r.normal(size=2)*.08,r.uniform(.0,.05)]; branch(m,[c,(c+k)/2,k],[.008,.006,.004],5,'bark'); pads.append((k,w*.7))
        for c,w in pads:
            for _ in range(int(300*w)): q=r.normal(size=2)*.44; d=np.array([q[0]*w,q[1]*w,w*(.66*r.random()-.40*np.hypot(*q)-.12)]); spray(m,c+d,d+(c-[lean[0]*.8,0,.45])*.35+[0,0,.05],r.uniform(.036,.052),r,'frond',.55)
        S.lib[f'pine{v}']=('m',m)
    for i,(x,y,z,t,h) in enumerate(at): S.put(f'pine{i%3}',[T((x,y,z-.05),rz=np.radians(t),s=(h,h,h))])
    return S,None,[]
def breakwater(line,wide=5.,top=3.4,seed=2):
    """concrete mole with a parapet on its sea side, armoured on both sides with four-legged blocks and a red light at the end. Heights above the sea, line: from the shore to the head"""
    S=H.Scene(); g=S.g('b'); r=np.random.default_rng(seed); q=np.asarray(line,float); d=np.gradient(q,axis=0); d/=np.hypot(*d.T)[:,None]; n=np.c_[-d[:,1],d[:,0]]; C=np.c_[q,np.zeros(len(q))]
    sweep(g,[(-wide/2,-2.),(wide/2,-2.),(wide/2,top+1.1),(wide/2-.6,top+1.1),(wide/2-.6,top),(-wide/2,top)],C,I['concrete'],rnd=.55); e=q[-1]; box(g,(*e,top/2-1),(wide+.6,wide+.6,top+2.),0,I['concrete'],.5)
    m=M(); N=np.array([(0,0,1),(.943,0,-.333),(-.471,.816,-.333),(-.471,-.816,-.333)])
    for v in N: u=unit(np.cross(v,(.3,.9,.1))); w=np.cross(v,u); a=np.arange(8)/8*2*np.pi; R=[c[None]+np.outer(np.cos(a),u*k)+np.outer(np.sin(a),w*k) for c,k in((v*0,.40),(v*1.05,.27))]; m.add(np.r_[R[0],R[1]],[[i,(i+1)%8,8+(i+1)%8,8+i] for i in range(8)]+[[8+i for i in range(8)]],None,I['concrete'],.12)
    S.lib['tetra']=('m',m); X=[]; L=np.r_[0,np.cumsum(np.hypot(*np.diff(q,axis=0).T))]; at=lambda v:(np.array([np.interp(v,L,q[:,i]) for i in(0,1)]),np.array([np.interp(v,L,n[:,i]) for i in(0,1)]))
    for v in np.arange(0,L[-1]+2,1.75):
        for s_ in(-1,1):
            for k in range(4): c,m_=at(v+r.uniform(-.5,.5)); p=c+m_*s_*(wide/2+.7+k*1.55+r.uniform(-.3,.3)); X.append(T((*p,top-.2-k*1.05+r.uniform(-.25,.25)),rz=r.random()*6.28,rx=r.random()*6.28,s=(1.05,)*3))
    for a in np.arange(0,2*np.pi,.42):
        for k in range(4): R=wide/2+1.+k*1.5; X.append(T((e[0]+np.cos(a)*R,e[1]+np.sin(a)*R,top-.3-k*1.05),rz=r.random()*6.28,rx=r.random()*6.28,s=(1.05,)*3))
    S.put('tetra',X); z=top; lathe(g,[(1.5,z),(1.5,z+.7),(1.05,z+.75),(.86,z+5.2),(1.30,z+5.5),(1.30,z+5.62),(.5,z+5.64)],16,I['postred'],c=(*e,0),smooth=False,rnd=.6); lathe(g,[(.46,z+5.6),(.46,z+6.5)],10,I['glass'],c=(*e,0),smooth=False); lathe(g,[(.62,z+6.5),(.50,z+6.7),(.05,z+7.05)],12,I['postred'],c=(*e,0)); a=np.linspace(0,2*np.pi,17); tube(g,np.c_[e[0]+np.cos(a)*1.24,e[1]+np.sin(a)*1.24,np.full(17,z+6.5)],.03,'postred',5); [rod(g,(e[0]+np.cos(t)*1.24,e[1]+np.sin(t)*1.24,z+5.6),(e[0]+np.cos(t)*1.24,e[1]+np.sin(t)*1.24,z+6.5),.025,'postred',4) for t in a[:-1:2]]; return S,None,[]
MAKE=dict(stonemound=stonemound,breakwater=breakwater,crags=crags,windpines=windpines,capelight=capelight,postbox=postbox,ringarch=ringarch,deckstairs=deckstairs,lighthall=lighthall,lensroom=lensroom,radartower=radartower,ringmast=ringmast,drumhall=drumhall,capestone=capestone,dragonstele=dragonstele,flagpaving=flagpaving,ropefence=ropefence,railfence=railfence,barsfence=barsfence,hoops=hoops,winglamps=winglamps,bollards=bollards,flowerbank=flowerbank,whitemill=whitemill)
