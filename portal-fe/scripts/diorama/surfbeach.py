"""A bathing beach beside a wooded headland: an octagonal pavilion on stone posts, the walled terrace round it, the headland itself, a house on piles over the water, and the old railway with its trams.
Makers follow landmarks.py: local axes front = -Y, x right, z up, metres, returning (far, near, parts)."""
import numpy as np, hanok as H
from kit import *
from parts import I
from sights import rod
from seafront import quad,pane,bar,wall,cap,shops
A_=lambda p:np.asarray(p,float)
pt=lambda k,x,y,z,n=(0,-1.,0):(k,np.array([x,y,z],float),np.asarray(n,float))
def poly(g,P,mat,rnd=.5):
    """flat outline in space, counted so that it faces the side it is seen from"""
    g.add(A_(P),[list(range(len(P)))],None,I[mat],rnd)
def octa(r,z,f=1.): a=(np.arange(8)+.5)*np.pi/4-np.pi/2; r=r/np.cos(np.pi/8)*f; return np.c_[r*np.cos(a),r*np.sin(a),np.full(8,z)]   # r: from the middle to a side; side 7 faces -Y
# ---------------------------------------------------------------- the pavilion
def gyeja(m,low=-.50,rail=.60,out=.20):
    """carved post of a leaning balustrade: a green scroll with a beaded white edge. Stands at x=0 with the outside towards -Y"""
    z=np.linspace(0,1,11); o=np.array([.02,.055,.115,.155,.150,.105,.075,.085,.125,.17,out]); w=np.array([.05,.085,.125,.14,.125,.10,.085,.085,.085,.085,.085]); Z=low+(rail-low)*z; t=.032
    for s in(-1,1): grid(m,np.stack([np.c_[np.full(11,s*t),-o,Z],np.c_[np.full(11,s*t),-o+w,Z]],1),I['greendk'],smooth=False,rnd=.5,flip=s<0)
    grid(m,np.stack([np.c_[np.full(11,t),-o+w,Z],np.c_[np.full(11,-t),-o+w,Z]],1),I['greendk'],smooth=False,rnd=.3)
    for i in range(10):
        a,b=(o[i],Z[i]),(o[i+1],Z[i+1]); k='cleanwhite' if i<5 or i>7 else 'green'; d=.014 if i%2 else .026
        quad(m,[(-t*1.15,-a[0]-d,a[1]),(t*1.15,-a[0]-d,a[1]),(t*1.15,-b[0]-d,b[1]),(-t*1.15,-b[0]-d,b[1])],k,rnd=.7 if i%2 else .35); quad(m,[(t*1.15,-a[0]-d,a[1]),(t*1.15,-a[0]+.012,a[1]),(t*1.15,-b[0]+.012,b[1]),(t*1.15,-b[0]-d,b[1])],k,rnd=.5); quad(m,[(-t*1.15,-a[0]+.012,a[1]),(-t*1.15,-a[0]-d,a[1]),(-t*1.15,-b[0]-d,b[1]),(-t*1.15,-b[0]+.012,b[1])],k,rnd=.5)
    for x,zz,r in((.0,low+.27,.045),(.0,low+.62,.030)):
        for s in(-1,1): c=(s*(t+.003),-float(np.interp(zz,Z,o))+.065,zz); a=np.arange(8)*np.pi/4*s; m.add(np.c_[np.full(8,c[0]),c[1]+r*np.cos(a),c[2]+r*np.sin(a)],[list(range(8))],None,I['green'],.9)
    box(m,(0,-out+.035,rail-.02),(.10,.15,.09),0,I['green'],.6)
def cloudhole(m,w=.36,h=.12):
    """cloud-shaped opening in the apron board: green field, white line, dark hole"""
    f=np.array([(-.5,0),(-.40,-.30),(-.27,-.30),(-.22,-.5),(.22,-.5),(.27,-.30),(.40,-.30),(.5,0),(.40,.30),(.27,.30),(.22,.5),(-.22,.5),(-.27,.30),(-.40,.30)])
    quad(m,[(-w*.64,0,-h*.72),(w*.64,0,-h*.72),(w*.64,0,h*.72),(-w*.64,0,h*.72)],'green',rnd=.5)
    for k,d,mt in((1.12,-.004,'cleanwhite'),(.90,-.008,'blackmetal')): t,A=tri(f*[w*k,h*(k if k<1 else 1.22)]); m.add(np.c_[A[:,0],np.full(len(A),d),A[:,1]],[list(q) if area(A[list(q)])>0 else list(q)[::-1] for q in t],None,I[mt],.5)
def bald(S):
    """take the dark clay finial off a finished roof, where a white one of its own follows"""
    for m in S.m.values():
        k=[i for i,a in enumerate(m.mat) if a!=I['clay']]
        if len(k)<len(m.mat): m.f,m.uv,m.mat,m.rnd,m.sm=([L[i] for i in k] for L in(m.f,m.uv,m.mat,m.rnd,m.sm))
    return S
def gourd(g,z,fine=1):
    """white double gourd on a collar of overlapping round tiles"""
    lathe(g,[(.40,z-.1),(.42,z+.34),(.30,z+.44)],8,I['clay'],smooth=False,rnd=.3); lathe(g,[(.27,z+.40),(.285,z+.48),(.25,z+.56),(.17,z+.60),(.225,z+.67),(.235,z+.74),(.16,z+.83),(.085,z+.90),(.115,z+.97),(.115,z+1.01),(.05,z+1.06),(.01,z+1.09)],12,I['cleanwhite'],rnd=.8)
    for k in range(3) if fine else ():
        for i in range(10):
            a=(i+.5*(k%2))*np.pi/5; b=np.linspace(0,np.pi,6); r0,zz=.45+.025*k,z+.02+.15*k; c=np.array([np.cos(a),np.sin(a),0]); s=np.array([-np.sin(a),np.cos(a),0]); P=[c*(r0+.05*np.sin(v))+s*.155*np.cos(v)+[0,0,zz+(.17 if k<2 else .24)*np.sin(v)] for v in b]; g.add(P,[list(range(6))],None,I['clay'],.2+.25*(i%3))
def seapavilion(across=4.1,deck=2.15,col=2.30,over=2.15,board=2.8,stair=(1.35,1.85),pitch=.36,lift=.42,sign='松日亭'):
    """octagonal pavilion whose floor stands on stone posts. across: between opposite sides of the ring of columns; deck: height of the floor; board: from the middle to the apron board; stair: width, and how far it reaches out from the board"""
    import rampart,hwaseong
    h=H.Hall(w=across,d=across,nx=1,ny=1,roof='moim',sides=8,col=col,base=0.,over=over,front='O',back='O',side='O',stair=0,podium=False,pads=False,pitch=pitch,lift=lift,cr=.165); K=(bald(H.far(h)),bald(H.make(h)),H.parts(h)); t=H.tiers(h)[0]; _,_,A,Bc=H.dims(t,0); za=deck+float(H.surf(t,A,Bc,np.zeros(1),np.zeros(1))[0]); F,N=H.Scene(),H.Scene(); P=rampart.merge(F,N,K,T((0,0,deck)))
    R=[octa(across/2,0)[i] for i in range(8)]; sw,sr=stair; z0=.34; n=9
    for fine,S in((0,F),(1,N)):
        g=S.g('b'); r=np.random.default_rng(4); gourd(g,za-.06,fine)
        for q in R: lathe(g,[(.33,-.1),(.33,.06),(.285,.08),(.265,deck-.48)],8,I['granite'],c=(q[0],q[1],0),rot=np.pi/8,smooth=False,rnd=float(r.uniform(.35,.6)))
        for q in R[:] if fine else (): lathe(g,[(.19,deck),(.195,deck+.05),(.168,deck+.10)],10,I['stone'],c=(q[0],q[1],0),smooth=False,rnd=.5)
        pv=octa(board+.55,.10); cap(g,pv[:,:2],.10,'plazastone'); [quad(g,[(*pv[i][:2],-.4),(*pv[(i+1)%8][:2],-.4),(*pv[(i+1)%8][:2],.10),(*pv[i][:2],.10)],'plazastone') for i in range(8)]
        o=octa(board,0)[:,:2]; cap(g,o,deck,'timber',.6); cap(g,o[::-1],deck-.44,'reddk',.4)
        for i in range(8):   # beams under the floor, and the apron board round it
            a,b=o[i],o[(i+1)%8]; L=np.linalg.norm(b-a); t=(b-a)/L; nn=np.array([t[1],-t[0]]); rod(g,(*R[i][:2],deck-.36),(*R[(i+1)%8][:2],deck-.36),.13,'reddk',6); rod(g,(*R[i][:2],deck-.34),(*(-R[i][:2]),deck-.34),.11,'reddk',6) if i<4 and fine else None
            opening=i==7; parts_=[(a,b)] if not opening else [(a,a+t*(L/2-sw/2)),(b-t*(L/2-sw/2),b)]
            for p,q in parts_:
                l=np.linalg.norm(q-p)
                if l<.05: continue
                bar(g,p,q,deck-.50,deck-.20,.0,'red',fine,.45,True); bar(g,p,q,deck-.20,deck+.02,.0,'red',fine,.65,True); bar(g,p,q,deck+.02,deck+.07,.03,'reddk',1,.5,True,.06); bar(g,p,q,deck-.53,deck-.48,.025,'reddk',1,.5,True,.05); quad(g,[(*q,deck-.5),(*p,deck-.5),(*p,deck+.05),(*q,deck+.05)],'reddk')
                m=max(1,round(l/.40)); top=nn*.20
                for j in range(m+1):
                    if j==m and not opening: continue
                    u=p+t*(l*j/m); S.put('gyeja',[T((*u,deck),rz=np.arctan2(t[1],t[0]))]) if fine else (j%2==0 and box(g,(0,-.10,.05),(.07,.10,1.06),0,I['green' if j%4 else 'cleanwhite'],.5,T=T((*u,deck),rz=np.arctan2(t[1],t[0]))))
                if fine: S.put('cloudhole',[T((*(p+t*(l*(j+.5)/m)+nn*.012),deck-.09),rz=np.arctan2(t[1],t[0])) for j in range(m)])
                e0=p+top+(t*-.20*np.tan(np.pi/8) if not(opening and p is not a and np.allclose(p,parts_[1][0])) else 0); e1=q+top+(t*.20*np.tan(np.pi/8) if not(opening and np.allclose(q,parts_[0][1])) else 0); rod(g,(*e0,deck+.63),(*e1,deck+.63),.042,'reddk',7 if fine else 4); fine and bar(g,p+nn*.08,q+nn*.08,deck+.17,deck+.22,.0,'reddk',1,.5,True,.05)
        y0=-board; zt=(deck-z0)/n; run=sr/n                      # straight stair between red strings
        for i in range(n): z=deck-zt*(i+1); y=y0-run*(i+.5); box(g,(0,y,z+.02),(sw-.10,run+.05,.05),0,I['timber'],float(r.uniform(.2,.6))); fine and box(g,(0,y+run/2,z-zt/2+.02),(sw-.10,.03,zt),0,I['timber'],.15)
        for s in(-1,1):
            x=s*sw/2; a,b=(x,y0+.05,deck),(x,y0-sr,z0); d=.13; grid(g,np.array([[(x-.04,a[1],a[2]+d),(x-.04,b[1],b[2]+d+.02)],[(x+.04,a[1],a[2]+d),(x+.04,b[1],b[2]+d+.02)]]),I['red'],smooth=False,rnd=.5,flip=True)
            for e in(-1,1): q=[(x+e*.04,a[1],a[2]-.30),(x+e*.04,b[1],b[2]-.02),(x+e*.04,b[1],b[2]+d+.02),(x+e*.04,a[1],a[2]+d)]; quad(g,q if e<0 else q[::-1],'red',rnd=.45)
            for (y,z,hh) in((a[1]-.05,a[2],.84),(b[1]+.10,b[2],.96)): box(g,(x,y,z+hh/2),(.13,.13,hh),0,I['reddk'],.5); box(g,(x,y,z+hh+.03),(.17,.17,.07),0,I['red'],.5)
            rod(g,(x,a[1]-.05,a[2]+.72),(x,b[1]+.10,b[2]+.82),.036,'reddk',6); fine and rod(g,(x,a[1]-.05,a[2]+.40),(x,b[1]+.10,b[2]+.50),.026,'reddk',5)
            if fine: [rod(g,(x,a[1]+(b[1]-a[1])*k,a[2]+(b[2]-a[2])*k+.1),(x,a[1]+(b[1]-a[1])*k,a[2]+(b[2]-a[2])*k+.74),.026,'reddk',5) for k in(.25,.5,.75)]
        for i in range(2): box(g,(0,y0-sr+.05-.21*i,.245-.27*i),(2.2,1.0+.42*i,.19+.25*i),0,I['plazastone'],.6-.2*i)
        if fine:
            for k in(-1,1): a=np.radians(-90+k*58); x,y=3.55*np.cos(a),3.55*np.sin(a); W=T((x,y,0),rz=a+np.pi/2); extrude(g,np.array([(-.24,-.1),(.24,-.1),(.20,.62),(-.20,.80)]),.95,I['granite'],T=W@T(rz=np.pi/2))
    gyeja(N.lib.setdefault('gyeja',('m',M()))[1]); cloudhole(N.lib.setdefault('cloudhole',('m',M()))[1])
    hwaseong.board(N.g('sign'),T((0,-across/2-.30,deck+col+.20)),sign,1.34,.46,ink='beigepaint',frame_='blackmetal',lean=.12)
    return F,N,P
# ---------------------------------------------------------------- the terrace and its wall
def along_(line,step):
    """points every `step` metres along a line of x, y, z, with the way it runs there"""
    L=A_(line); s=np.r_[0,np.cumsum(np.hypot(*np.diff(L[:,:2],axis=0).T))]; return s,(lambda u:np.array([np.interp(u,s,L[:,k]) for k in range(3)]))
def capwall(line,high=1.06,gaps=(),thick=.34,foot=1.6,seed=3):
    """low wall of rough grey stone with a band of black brick pierced by white crosses and a pale coping; black lattice rails fill the gaps. line: x, y, z of its foot; gaps: [from, to] in metres along it"""
    F,N=H.Scene(),H.Scene(); s,at=along_(line,1.); L=s[-1]; cut=sorted([tuple(g) for g in gaps]); runs=[]; u=0.
    for a,b in cut+[(L,L)]:
        if a>u+.2: runs.append((u,a))
        u=b
    zs=(.56,.60,.90,.94,high)
    for fine,S in((0,F),(1,N)):
        g=S.g('b'); r=np.random.default_rng(seed)
        for a,b in runs:
            U=np.r_[a,s[(s>a+.25)&(s<b-.25)],b]; U=np.unique(np.concatenate([np.linspace(p,q,max(2,int((q-p)/2.2)+1)) for p,q in zip(U[:-1],U[1:])]))
            for p,q in zip(U[:-1],U[1:]):
                A,B=at(p),at(q); t=B-A; l=np.hypot(*t[:2]); rz=np.arctan2(t[1],t[0]); W=T(tuple((A+B)/2),rz=rz); ln=l+.05
                box(g,(0,0,-foot/2+.28),(ln,thick-.05,foot+.56),0,I['granite'],.35,T=W); box(g,(0,0,.75),(ln,thick-.10,.34),0,I['charbrick'],.5,T=W); box(g,(0,0,.58),(ln,thick+.02,.05),0,I['plazastone'],.6,T=W); box(g,(0,0,.94),(ln,thick-.04,.05),0,I['greybrick'],.5,T=W)
                grid(g,np.array([[W[:3,:3]@A_(v)+W[:3,3] for v in((e*ln/2,-thick/2-.07,.97),(e*ln/2,-thick/2-.07,1.06),(e*ln/2,0,1.12),(e*ln/2,thick/2+.07,1.06),(e*ln/2,thick/2+.07,.97))] for e in(-1,1)]),I['plazastone'],smooth=False,rnd=float(r.uniform(.5,.9)))
                if fine:
                    for e in(-1,1):
                        for k,z in enumerate((.14,.42)):
                            x=-l/2-(.2 if k else 0)
                            while x<l/2: w=float(r.uniform(.5,.9)); x0,x1=max(x,-l/2),min(x+w,l/2); x+=w; d=float(r.uniform(.03,.075)); x1-x0>.12 and box(g,((x0+x1)/2,e*(thick/2-.02+d/2),z),(x1-x0-.02,d,.262),.02,I['granite'],float(r.uniform(.25,.8)),T=W)
                    if l>1.1: [box(g,(0,0,z),(w,thick-.02,h),0,I['cleanwhite'],.75,T=W) for w,h,z in((.10,.28,.75),(.24,.09,.76))]
        for a,b in cut:
            A,B=at(a),at(b); t=B-A; l=np.hypot(*t[:2]); W=T(tuple((A+B)/2),rz=np.arctan2(t[1],t[0])); [box(g,(0,0,z),(l,.05,.05),0,I['blackmetal'],.5,T=W) for z in(.12,1.02)]; [box(g,(x,0,.5),(.06,.06,1.1),0,I['blackmetal'],.5,T=W) for x in np.linspace(-l/2+.03,l/2-.03,max(2,int(l/1.6)+1))]; box(g,(0,0,-.5),(l,thick,1.1),0,I['granite'],.4,T=W)
            if fine:
                for x in np.arange(-l/2-.8,l/2,.17):
                    for d in(1,-1):
                        x0,x1=np.clip([x,x+.85],-l/2,l/2); z0,z1=[.14+(v-x)/.85*.86 for v in(x0,x1)]; x1-x0>.05 and rod(g,(W[:3,:3]@A_((x0,0,z0 if d>0 else 1.14-z0))+W[:3,3]),(W[:3,:3]@A_((x1,0,z1 if d>0 else 1.14-z1))+W[:3,3]),.011,'blackmetal',3)
    return F,N,[]
def slabwalk(line,w=2.3,step=1.2,mat='plazastone'):
    """path of pale stone slabs, three across, with fine joints. line: x, y, z of its middle"""
    S=H.Scene(); g=S.g('b'); r=np.random.default_rng(5); s,at=along_(line,1.); U=np.linspace(0,s[-1],max(2,int(s[-1]/step)+1)); L=A_(line); d=np.gradient(np.array([at(u) for u in U]),axis=0)[:,:2]; d/=np.linalg.norm(d,axis=1)[:,None]; N_=np.c_[-d[:,1],d[:,0]]
    grid(g,np.stack([np.array([at(u) for u in U])+np.c_[N_*o,np.full(len(U),.05)] for o in(-w/2-.02,w/2+.02)],1),I['stone'],smooth=False,rnd=.2,flip=True)
    for i in range(len(U)-1):
        for j in range(3):
            o0,o1=-w/2+w*j/3+.015,-w/2+w*(j+1)/3-.015; P=[at(U[i])+np.r_[N_[i]*o0+d[i]*.015,.075],at(U[i+1])+np.r_[N_[i+1]*o0-d[i+1]*.015,.075],at(U[i+1])+np.r_[N_[i+1]*o1-d[i+1]*.015,.075],at(U[i])+np.r_[N_[i]*o1+d[i]*.015,.075]]; quad(g,P[::-1],mat,rnd=float(r.uniform(.25,.8)))
    return S,None,[]
def globelamps(at,h=5.6,mat='umber'):
    """cast posts painted brown with two white globes on scrolled arms: x, y, z, heading in degrees"""
    S=H.Scene(); m=M(); lathe(m,[(.24,-.2),(.24,.10),(.17,.16),(.15,.75),(.11,.85),(.085,1.1),(.075,2.4),(.095,2.45),(.07,2.5),(.055,h-.5),(.08,h-.45),(.05,h-.35),(.05,h-.05),(.07,h),(.01,h+.14)],8,I[mat],smooth=False)
    for s in(-1,1): P=np.array([(0,0,h-.62),(s*.22,0,h-.36),(s*.42,0,h-.34),(s*.50,0,h-.50)]); [rod(m,a,b,.024,mat,5) for a,b in zip(P[:-1],P[1:])]; a=np.linspace(-1.45,1.57,8); lathe(m,[(max(.19*np.cos(v),.01),h-.68+.19*np.sin(v)) for v in a],10,I['cleanwhite'],c=(s*.50,0,0)); lathe(m,[(.11,h-.52),(.07,h-.46),(.03,h-.44)],8,I[mat],c=(s*.50,0,0),smooth=False)
    S.lib['globelamp']=('m',m); S.put('globelamp',[T((x,y,z),rz=np.radians(a)) for x,y,z,a in at]); return S,None,[]
# ---------------------------------------------------------------- the headland
def _dist(q,X,Y):
    import cv2; q=A_(q); p=np.stack([X.ravel(),Y.ravel()],1); a=q; b=np.roll(q,-1,0); d=b-a; out=np.full(len(p),1e9)
    for A,D in zip(a,d): t=np.clip(((p-A)@D)/max(D@D,1e-9),0,1); out=np.minimum(out,np.hypot(*(p-A-t[:,None]*D).T))
    c=q.astype(np.float32).reshape(-1,1,2); s=np.array([cv2.pointPolygonTest(c,(float(x),float(y)),False) for x,y in p]); return (out*np.where(s>=0,1,-1)).reshape(X.shape)
def knoll(X,Y,D,hills=(),flats=(),rocks=(),foot=2.4,rim=8.,bare=11.,**_):
    """height of a headland before its rock is broken up, how rocky and how level it is. D: distance from the shore line, positive inside"""
    Z=-1.9+(foot+1.9)*np.clip((D+1.6)/rim,0,1)**.75
    for h in hills:
        dx,dy=X-h['c'][0],Y-h['c'][1]; a=h['a']; rr=np.sqrt((dx/np.where(dx<0,a[0],a[1]))**2+(dy/np.where(dy<0,a[2],a[3]))**2); Z=Z+h['h']*np.clip(1-rr**h.get('p',2.3),0,1)**h.get('q',1.)*np.clip((D+1)/5.,0,1)
    rock=np.clip((bare-D)/3.,0,1); lev=np.zeros_like(Z)
    for o,z,w in flats: d=-_dist(o,X,Y); k=np.where(d<=0,1,np.clip(1-d/w,0,1)**1.15); Z=Z*(1-k)+z*k; lev=np.maximum(lev,d<=.2); rock=np.where(d<2.2,0,rock)
    for k in rocks: b=np.radians(k.get('turn',0)); dx,dy=X-k['c'][0],Y-k['c'][1]; u,v=dx*np.cos(b)+dy*np.sin(b),-dx*np.sin(b)+dy*np.cos(b); rr=np.sqrt((u/k['a'][0])**2+(v/k['a'][1])**2); z=-2.+(k['h']+2.)*np.clip(1-rr**k.get('p',1.8),0,1)**k.get('q',.8); m=(z>Z-.2)&(lev<.5); Z=np.where(lev<.5,np.maximum(Z,z),Z); rock=np.where(m,1,rock)
    return Z,rock,lev
def knollheight(a,x,y):
    """height at single points, for what stands on the headland"""
    X,Y=np.atleast_2d(np.asarray(x,float)),np.atleast_2d(np.asarray(y,float)); return knoll(X,Y,_dist(a['ring'],X,Y),**{k:v for k,v in a.items() if k!='ring'})[0].ravel()
def headland(ring,hills=(),flats=(),rocks=(),foot=2.4,rim=8.,bare=11.,cell=1.5,seed=5,quay=(),turf=(),top='duff',stone='searock',wet='basalt',rough=.45):
    """a wooded knoll that stands in the sea on a rim of jointed rock, as one surface. ring: shore line; hills: {c: middle, a: half widths along -x, +x, -y, +y, h: height, p, q: how full the slope is}; flats: [outline, height, reach] levelled ground and how far its slope runs out; rocks: {c, a, turn, h} bare knobs; rough: how far the blocks of the ground itself stand out, quay: outlines cut level with a wall; turf: outlines where grass grows instead of needles; bare: width of the rocky rim"""
    from scipy.spatial import cKDTree
    q=A_(ring); out=[]
    for fine in(0,1):
        e=cell if fine else cell*2.; S=H.Scene(); g=S.g('b'); r=np.random.default_rng(seed); lo,hi=q.min(0)-5,q.max(0)+5; X,Y=np.meshgrid(np.arange(lo[0],hi[0]+e,e),np.arange(lo[1],hi[1]+e,e)); D=_dist(q,X,Y); Z,rock,lev=knoll(X,Y,D,hills,flats,rocks,foot,rim,bare)
        # blocks of two sizes along the joints, each with its own height and tilt
        c=np.c_[X.ravel(),Y.ravel()]; add=0
        for size,w,sl,gap in((6.6,.95,.13,1.1),(2.7,.42,.16,.5)):
            n=int(np.prod(hi-lo)/size**2); p=np.random.default_rng(seed+int(size*10)).uniform(lo,hi,(n,2)); R_=np.random.default_rng(seed+int(size*7)); up,tl=R_.normal(0,1,n),R_.normal(0,1,(n,2)); d,i=cKDTree(p).query(c,2); o=c-p[i[:,0]]; add=add+w*up[i[:,0]]+sl*(tl[i[:,0]]*o).sum(1)-w*.9*np.clip(1-(d[:,1]-d[:,0])/gap,0,1)
        Z=Z+rough*np.reshape(add,X.shape)*rock*np.clip((D+4)/4.,0,1)+(1-rock)*(1-lev)*.25*np.sin(X*.31+1)*np.sin(Y*.27)
        for o,z in quay: d=_dist(o,X,Y); Z=np.where(d>-e*.9,np.minimum(Z,z-.5),Z)
        J=np.where(rock[...,None]>.4,np.random.default_rng(seed+1).uniform(-.30,.30,(*X.shape,2))*e,0); V=np.c_[(X+J[...,0]).ravel(),(Y+J[...,1]).ravel(),Z.ravel()]; H_,W_=X.shape; ix=np.arange(H_*W_).reshape(H_,W_); f=np.stack([ix[:-1,:-1],ix[:-1,1:],ix[1:,1:],ix[1:,:-1]],2).reshape(-1,4); mean=lambda A:A.ravel()[f].mean(1); zm,rm,dm,lm=mean(Z),mean(rock),mean(D),mean(lev); cx=mean(X),mean(Y); keep=(dm>-3.5)|(zm>-.9); gr=np.zeros(len(f),bool)
        for o in turf: gr|=_dist(o,cx[0][None],cx[1][None])[0]>0
        kind=np.where(rm>.45,np.where(zm<.75,0,1),np.where(gr,2,np.where(lm>.6,3,4)))
        for k,mt in enumerate((wet,stone,'turftuff','tuffbed',top)):
            i=np.nonzero(keep&(kind==k))[0]
            if not len(i): continue
            u=np.unique(f[i]); j=np.full(len(V),-1); j[u]=np.arange(len(u)); F_=j[f[i]]
            if k<2:   # flat faces, split the short way
                F_=np.concatenate([F_[:,[0,1,2]],F_[:,[0,2,3]]]); 
            g.add(V[u],[list(t) for t in F_],None,I[mt],float((.5,.5,.5,.5,.45)[k]),k>1)
        out.append(S)
    return out[0],out[1],[]
def splitblock(seed,cuts=7):
    """one block of granite split along its joints: an uneven box whose corners and edges are broken off in flat faces. Half widths 1, top at 1"""
    from scipy.spatial import HalfspaceIntersection,ConvexHull
    r=np.random.default_rng(seed); q=np.array([[1,.05,.10],[-1,.04,.12],[.05,1,.12],[-.06,-1,.08],[.08,.05,1]],float)+r.normal(size=(5,3))*.10; c=r.normal(size=(cuts,3)); c[:,2]=np.abs(c[:,2])*.75+.1; q=np.r_[q,c,[[0,0,-1]]]; q/=np.linalg.norm(q,axis=1)[:,None]; e=np.r_[r.uniform(.84,1.,5),r.uniform(.98,1.30,cuts),.8]
    P=HalfspaceIntersection(np.c_[q,-e],np.zeros(3)).intersections; h=ConvexHull(P); out=[]
    for n in np.unique(np.round(h.equations,5),axis=0):   # the corners of every flat face, in order round its middle
        w=P[np.abs(P@n[:3]+n[3])<1e-4]; m=w.mean(0); u=w[0]-m; u/=np.linalg.norm(u)+1e-9; v=np.cross(n[:3],u); w=w[np.argsort(np.arctan2((w-m)@v,(w-m)@u))]; w=w[np.r_[True,np.linalg.norm(np.diff(w,axis=0),axis=1)>1e-3]]
        if len(w)>2: out.append((w,n[:3]))
    return out
def brokenrock(at,mats=('searock','searock','searock','crag'),seed=3,kinds=8):
    """broken rock: many blocks of a few shapes, each turned, tilted and stretched in its own way, half sunk. at: [x, y, z of the middle, width, depth, height, turn, lean in degrees]"""
    S=H.Scene(); r=np.random.default_rng(seed); W=[[] for _ in range(kinds)]
    for k in range(kinds):
        m=M()
        for w,n in splitblock(seed*31+k): m.add(w,[list(range(len(w)))],None,I[mats[k%len(mats)]],float(r.uniform(.15,.9)))
        S.lib[f'brokenrock{k}']=('m',m)
    for i,(x,y,z,w,d,h,a,l) in enumerate(at): W[int(r.integers(kinds))].append(T((x,y,z),rz=np.radians(a))@T(rx=np.radians(l),ry=np.radians(l*.6*(1 if i%2 else -1)))@np.diag([w/2,d/2,h,1.]))
    [S.put(f'brokenrock{k}',v) for k,v in enumerate(W) if v]; return S,None,[]
def undergrowth(at,seed=5,mats=('boxsprig','azaleasprig')):
    """evergreen shrubs and bushy young trees, dense down to the ground: [x, y, z of the foot, turn in degrees, width, height]"""
    from cheongnam import tuft
    out=[]
    for fine in(0,1):
        S=H.Scene()
        for v in range(4):
            r=np.random.default_rng(seed+v); m=M(); lob=[(r.uniform(-.22,.22),r.uniform(-.22,.22),r.uniform(.30,.66),r.uniform(.20,.32)) for _ in range(6)]+[(0,0,.42,.34)]; mt=mats[v%len(mats)]
            for cx,cy,cz,k in lob:
                for _ in range(46 if fine else 9): n=r.normal(size=3); n/=np.linalg.norm(n); n[2]=abs(n[2])*1.25-.35; tuft(m,A_([cx,cy,cz])+n*k*[1,1,.95],.085 if fine else .19,mt,r)
            for _ in range(0 if not fine else 4): a=r.uniform(0,6.28); rod(m,(0,0,-.05),(.16*np.cos(a),.16*np.sin(a),.45),.012,'bark',4)
            S.lib[f'undergrowth{v}']=('m',m); w=[a for i,a in enumerate(at) if i%4==v]
            if w: S.put(f'undergrowth{v}',[T((x,y,z),rz=np.radians(a))@np.diag([k,k,h,1.]) for x,y,z,a,k,h in w])
        out.append(S)
    return out[0],out[1],[]
# ---------------------------------------------------------------- things on the sand and by the walk
def slidetowers(at):
    """lookouts on the sand with a tube slide that winds once round its mast: x, y, z, heading in degrees, paint"""
    S=H.Scene(); g=S.g('summertoys')
    for x,y,z,a,c in at:
        W=T((x,y,z),rz=np.radians(a)); m=M(); lathe(m,[(.16,-.3),(.16,3.3)],8,I['cleanwhite']); box(m,(0,0,3.15),(1.5,1.5,.12),0,I[c],.5); lathe(m,[(1.25,5.0),(.05,5.8)],8,I[c],smooth=False,rnd=.6); [rod(m,(u*.68,v*.68,3.2),(u*.68,v*.68,5.0),.04,'cleanwhite',4) for u in(-1,1) for v in(-1,1)]; [rod(m,(p[0]*.68,p[1]*.68,4.05),(q[0]*.68,q[1]*.68,4.05),.03,'cleanwhite',4) for p,q in zip(((-1,-1),(1,-1),(1,1)),((1,-1),(1,1),(-1,1)))]
        t=np.linspace(-.4,2*np.pi*1.12,26); P=np.c_[1.55*np.cos(t),1.55*np.sin(t),np.linspace(3.15,.35,26)]; sec=np.array([(-.42,.36),(-.34,.0),(-.15,-.08),(.15,-.08),(.34,.0),(.42,.36),(.36,.36),(.28,.05),(0,-.01),(-.28,.05),(-.36,.36)]); sweep(m,sec,P,I[c],smooth=False,rnd=.55); k=P[-1]; [rod(m,(1.55*np.cos(v),1.55*np.sin(v),-.2),(1.55*np.cos(v),1.55*np.sin(v),float(np.interp(v%6.28,t,P[:,2]))),.035,'zincsteel',4) for v in(1.2,2.8,4.4)]
        [rod(m,(-.95-.5*(1-v),s*.28,3.2*v),(-.95-.5*(1-v),-s*.28,3.2*v),.022,'zincsteel',4) for v in np.linspace(.08,.96,9) for s in(1,)]; [rod(m,(-1.45,s*.28,0),(-.95,s*.28,4.0),.03,'cleanwhite',4) for s in(-1,1)]; g.merge(m,W)
    return S,None,[]
def peaktents(at):
    """square event tents with a peaked roof: x, y, z, heading in degrees, size, roof, 1 with side cloths"""
    S=H.Scene(); g=S.g('summertents')
    for x,y,z,a,s,c,w in at:
        m=M(); e=s/2; [rod(m,(u*e,v*e,0),(u*e,v*e,2.3),.035,'cleanwhite',4) for u in(-1,1) for v in(-1,1)]; R=[(-e-.1,-e-.1),(e+.1,-e-.1),(e+.1,e+.1),(-e-.1,e+.1)]
        for i in range(4): p,q=R[i],R[(i+1)%4]; mid=.30; A,B=np.r_[p,2.35],np.r_[q,2.35]; C,D=np.r_[np.array(q)*mid,2.95],np.r_[np.array(p)*mid,2.95]; quad(m,[A,B,C,D],c,rnd=.55+.1*(i%2)); m.add([D,C,(0,0,4.0)],[[0,1,2]],None,I[c],.5); quad(m,[(*p,2.05),(*q,2.05),(*q,2.35),(*p,2.35)],c,rnd=.7); w and i in(0,1,3) and quad(m,[(*(np.array(p)*.96),0),(*(np.array(q)*.96),0),(*(np.array(q)*.96),.95 if i==0 else 2.1),(*(np.array(p)*.96),.95 if i==0 else 2.1)],c,rnd=.35)
        g.merge(m,T((x,y,z),rz=np.radians(a)))
    return S,None,[]
BOARDS=('cleanwhite','postred','cleanwhite','skycloth','cleanwhite','ringorange','paleaqua','beigepaint','postred','mintpaint')
def surfboard(mat,l=2.75,w=.56):
    """one surfboard lying on its back along x, its nose lifted, with a darker strip down the middle"""
    m=M(); u=np.linspace(-1,1,13); h=w/2*np.clip(1-np.abs(u)**2.6,0,1)**.62; x=u*l/2; z=.05+.14*np.clip(u-.45,0,1)**1.5; top=np.stack([np.c_[x,-h,z],np.c_[x,h*0,z+.045],np.c_[x,h,z]],1); grid(m,top,I[mat],smooth=True,rnd=.7,flip=True); grid(m,top*[1,1,1]-[0,0,.055],I[mat],smooth=True,rnd=.4); k=slice(1,12); grid(m,np.stack([np.c_[x[k],-h[k]*.12,z[k]+.050],np.c_[x[k],h[k]*.12,z[k]+.050]],1),I['slatepaint' if mat!='postred' else 'cleanwhite'],smooth=False,flip=True); m.add([(-l*.40,0,-.01),(-l*.46,0,-.16),(-l*.34,0,-.01)],[[0,1,2]],None,I['slatepaint'],.3); m.add([(-l*.40,0,-.01),(-l*.46,0,-.16),(-l*.34,0,-.01)],[[2,1,0]],None,I['slatepaint'],.3); return m
def surfracks(racks=(),lying=(),seed=3):
    """timber frames in which surfboards stand in a row, and boards left on the sand. racks: x, y, z, heading in degrees, number of boards; lying: x, y, z, heading"""
    S=H.Scene(); r=np.random.default_rng(seed); g=S.g('b'); put={}
    for i,c in enumerate(dict.fromkeys(BOARDS)): S.lib['surf'+c]=('m',surfboard(c))
    for x,y,z,a,n in racks:
        n=int(n)
        W=T((x,y,z),rz=np.radians(a)); L=n*.27+.3
        for v in(-.55,.55):
            [rod(g,(W@np.r_[u,v,-.1,1])[:3],(W@np.r_[u,v,1.85 if v>0 else 1.6,1])[:3],.045,'honeypanel',4) for u in(-L/2,L/2)]; [rod(g,(W@np.r_[-L/2,v,h,1])[:3],(W@np.r_[L/2,v,h,1])[:3],.04,'honeypanel',4) for h in(.14,1.5 if v<0 else 1.75)]
        [rod(g,(W@np.r_[u,-.55,h,1])[:3],(W@np.r_[u,.55,h+(.25 if h>1 else 0),1])[:3],.04,'honeypanel',4) for u in(-L/2,L/2) for h in(.14,1.5)]; rod(g,(W@np.r_[-L/2,-.55,.14,1])[:3],(W@np.r_[-L/2,.55,1.7,1])[:3],.035,'honeypanel',4)
        for i in range(n): c=BOARDS[int(r.integers(len(BOARDS)))]; put.setdefault(c,[]).append(W@T((-L/2+.25+.27*i,.05+r.uniform(-.06,.06),1.38),rx=-.12)@T(ry=-np.pi/2+r.uniform(-.03,.03)))
    for x,y,z,a in lying: c=BOARDS[int(r.integers(len(BOARDS)))]; put.setdefault(c,[]).append(T((x,y,z+.03),rz=np.radians(a)))
    for c,A in put.items(): S.put('surf'+c,A)
    if not S.m['b'].v: box(g,(lying[0][0],lying[0][1],lying[0][2]-.3),(.1,.1,.1),0,I['sand'])
    return S,None,[]
def parkedcars(rows,lines=(),seed=3):
    """cars standing side by side. rows: [x, y, x, y, z, heading of the cars in degrees, share of the places taken]; lines: painted rows of places, x, y, x, y, z, heading, width of a place, depth"""
    from seabridge import CARS,car
    S=H.Scene(); g=S.g('b'); r=np.random.default_rng(seed); A={}
    for k,mt in CARS: m=M(); car(mt,False)(m); S.lib[k]=('m',m)
    m=M(); car('cleanwhite',True)(m); S.lib['van']=('m',m)
    for x0,y0,x1,y1,z,a,f in rows:
        L=np.hypot(x1-x0,y1-y0); n=max(1,int(round(L/2.45)))
        for i in range(n+1):
            if r.random()>f: continue
            k='van' if r.random()<.07 else CARS[int(r.choice(4,p=[.44,.27,.24,.05]))][0]; t=i/max(n,1); A.setdefault(k,[]).append(T((x0+(x1-x0)*t+r.uniform(-.12,.12),y0+(y1-y0)*t+r.uniform(-.12,.12),z+.02),rz=np.radians(a+r.uniform(-1.6,1.6)+(180 if r.random()<.3 else 0))))
    for k,v in A.items(): S.put(k,v)
    for x0,y0,x1,y1,z,a,w,d in lines:
        L=np.hypot(x1-x0,y1-y0); n=int(L/w); t=A_([x1-x0,y1-y0])/L; e=A_([np.cos(np.radians(a)),np.sin(np.radians(a))])*d/2; stripe=lambda p,q,h:quad(g,[(*(p-h),z+.03),(*(q-h),z+.03),(*(q+h),z+.03),(*(p+h),z+.03)] if (q-p)[0]*h[1]-(q-p)[1]*h[0]>0 else [(*(p+h),z+.03),(*(q+h),z+.03),(*(q-h),z+.03),(*(p-h),z+.03)],'cleanwhite',rnd=.4)
        for i in range(n+1): c=A_([x0,y0])+t*w*(i-.5); stripe(c-e,c+e,t*.06)
        for s in(-1,1): stripe(A_([x0,y0])-t*w*.5+e*s,A_([x0,y0])+t*w*(n+.5)+e*s,A_([-t[1],t[0]])*.06)
    if not m.v or not g.v: box(g,(rows[0][0],rows[0][1],rows[0][4]-.4),(.1,.1,.1),0,I['tarmac'])
    return S,None,[]
# ---------------------------------------------------------------- house on piles, small pier
def pilehouse(w=15.5,d=11.,deck=2.6,n=4,fh=3.05,stage=(20.,16.)):
    """white four-storey cafe that stands over the water on a concrete stage: an open ground floor, glass fronts between white frames, and a balcony with a white rail on every floor. The sea lies in front and on its left"""
    F,N=H.Scene(),H.Scene(); sw,sd=stage
    for fine,S in((0,F),(1,N)):
        g=S.g('b'); box(g,(1.5,-1.,deck-.3),(sw,sd,.6),0,I['tideconcrete'],.5)
        for x in np.linspace(-sw/2+2.3,sw/2+.7,6 if fine else 4):
            for y in(-sd/2-.2,-sd/2+4.5,0.): lathe(g,[(.34,-3.),(.34,deck-.6)],6,I['concrete'],c=(x,y,0),rnd=.25,cap=False)
        q=A_([(-w/2,-d/2),(w/2,-d/2),(w/2,d/2),(-w/2,d/2)]); z=deck
        for k in range(n):
            s=0. if k<2 else .9*(k-1); P=q+[(s*.0,s),(-s,s),(-s,0),(s*.0,0)]; z0=z+k*fh
            for i in range(4):
                a,b=P[i],P[(i+1)%4]; L=np.linalg.norm(b-a); t=(b-a)/L
                if k==0 and i!=2: pane(g,a+(P.mean(0)-a)*.16,b+(P.mean(0)-b)*.16,z0,z0+fh,'smokeglass',4,1,.4); m=max(2,int(L/3.8)); [box(g,(*(a+t*(.25+(L-.5)*j/m)),z0+fh/2),(.45,.45,fh),0,I['wallwhite'],.6) for j in range(m+1)]
                else:
                    wall(g,a,b,z0,1,fh,'grid' if i in(0,3) else 'punch','wallwhite','aquaglass' if i in(0,3) else 'smokeglass',fine,.6,rail=0.)
            box(g,(*P.mean(0),z0+fh-.12),(P[1][0]-P[0][0]+(1.8 if k<n-1 else .5),P[2][1]-P[1][1]+(1.8 if k<n-1 else .5),.24),0,I['wallwhite'],.7)
            if k<n-1:   # balcony rails
                e=P+[(-.85,-.85),(.85,-.85),(.85,.85),(-.85,.85)]
                for i in(0,1,3): a,b=e[i],e[(i+1)%4]; L=np.linalg.norm(b-a); [rod(g,(*a,z0+fh+h),(*b,z0+fh+h),.03,'cleanwhite',4) for h in((.35,.7,1.05) if fine else (1.05,))]; fine and [rod(g,(*(a+(b-a)*v),z0+fh),(*(a+(b-a)*v),z0+fh+1.05),.03,'cleanwhite',4) for v in np.linspace(0,1,max(2,int(L/1.8)+1))]
        zt=z+n*fh; P=q+[(0,1.8),(-1.8,1.8),(-1.8,0),(0,0)]; cap(g,P,zt+.13,'roof_grey'); [bar(g,P[i],P[(i+1)%4],zt-.05,zt+.9,.05,'wallwhite',1,.6,True,.2) for i in range(4)]; box(g,(P.mean(0)[0]+2.,P.mean(0)[1]+1.5,zt+1.3),(5.,4.,2.4),0,I['wallwhite'],.5); box(g,(-w/2+.0,d/2-2.5,zt+.3),(.35,4.,1.2),0,I['skycloth'],.5)
        for a,b in((A_((-sw/2+1.6,-sd/2-.9)),A_((sw/2+1.4,-sd/2-.9))),(A_((sw/2+1.4,-sd/2-.9)),A_((sw/2+1.4,sd/2-2)))): L=np.linalg.norm(b-a); [rod(g,(*a,deck+h),(*b,deck+h),.03,'cleanwhite',4) for h in(.5,1.05)]; [rod(g,(*(a+(b-a)*v),deck),(*(a+(b-a)*v),deck+1.05),.03,'cleanwhite',4) for v in np.linspace(0,1,int(L/2.)+1)]
        if fine: [box(g,(x,-sd/2+1.4+.9*(i%2),deck+.72),(.8,.8,.05),0,I['honeypanel'],.5) or rod(g,(x,-sd/2+1.4+.9*(i%2),deck),(x,-sd/2+1.4+.9*(i%2),deck+.7),.04,'blackmetal',4) for i,x in enumerate(np.arange(-sw/2+3.5,sw/2,2.6))]
    return F,N,[pt('glass',0,-d/2+.9,deck+fh*2.5)]
def pilepier(line,w=3.2,top=3.,bay=7.5,head=7.):
    """narrow pier on pairs of piles with a wider head. line: x, y from the shore to the head, heights above the sea"""
    S=H.Scene(); g=S.g('b'); a,b=A_(line[0]),A_(line[-1]); L=np.linalg.norm(b-a); t=(b-a)/L; W=T((*((a+b)/2),0),rz=np.arctan2(t[1],t[0])); box(g,(0,0,top-.3),(L,w,.6),0,I['tideconcrete'],.45,T=W); box(g,(L/2,0,top-.3),(head,head,.62),0,I['tideconcrete'],.4,T=W)
    for i in range(int(L/bay)+1):
        for s in(-1,1): p=(W@np.r_[-L/2+i*bay,s*w*.32,0,1])[:3]; lathe(g,[(.28,-3.5),(.28,top-.5)],6,I['concrete'],c=tuple(p),rnd=.2,cap=False)
    [lathe(g,[(.32,-3.5),(.32,top-.5)],6,I['concrete'],c=tuple((W@np.r_[L/2+u*head*.38,v*head*.38,0,1])[:3]),rnd=.2,cap=False) for u in(-1,1) for v in(-1,1)]
    for s in(-1,1): p,q=(W@np.r_[-L/2,s*w*.46,top,1])[:3],(W@np.r_[L/2-head/2,s*w*.46,top,1])[:3]; [rod(g,p+[0,0,h],q+[0,0,h],.035,'zincsteel',4) for h in(.55,1.05)]; [rod(g,p+(q-p)*v,p+(q-p)*v+[0,0,1.05],.035,'zincsteel',4) for v in np.linspace(0,1,int(L/3)+1)]
    return S,None,[]
# ---------------------------------------------------------------- the old railway
def railtrack(line,gauge=1.435,bed=3.4,pitch=.62,seed=2):
    """single track: ballast with sloped sides, timber sleepers and steel rails. line: x, y, z of its middle at the top of the ballast"""
    F,N=H.Scene(),H.Scene(); s,at=along_(line,1.); n=max(2,int(s[-1]/3.)+1); U=np.linspace(0,s[-1],n); C=np.array([at(u) for u in U]); d=np.gradient(C,axis=0); d[:,2]=0; d/=np.linalg.norm(d,axis=1)[:,None]; nn=np.c_[-d[:,1],d[:,0],0*U]
    for fine,S in((0,F),(1,N)):
        g=S.g('b'); g_=lambda P,m,r:grid(g,np.stack([C+nn*o+[0,0,z] for o,z in P],1),I[m],smooth=False,rnd=r,flip=True); g_([(-bed/2-.7,-.5),(-bed/2,0.),(bed/2,0.),(bed/2+.7,-.5)][::-1],'greygravel',.45)
        for e in(-1,1): o=e*gauge/2; g_([(o+.036,.05),(o+.036,.20),(o-.036,.20),(o-.036,.05)],'zincsteel' if fine else 'sheetgrey',.35)
        if fine: m=M(); box(m,(0,0,.02),(.24,2.45,.13),0,I['bogwood'],.45); S.lib['sleeper']=('m',m); S.put('sleeper',[T(tuple(at(u)),rz=np.arctan2(*(at(min(u+.5,s[-1]))-at(max(u-.5,0)))[[1,0]])) for u in np.arange(.3,s[-1],pitch)])
    return F,N,[]
def tramcar(m,upper,lower,l=10.6,w=2.45,cab=0,fine=1):
    """one car of a retro tram along x: two-coloured body with a round dark roof. cab: 1 where the driver sits at +x"""
    z0,z1,z2,z3=.42,1.45,2.55,2.95; e=l/2; y=w/2; box(m,(0,0,.38),(l-.6,w-.5,.35),0,I['blackmetal'],.3)
    R=.55; nose=np.array([(e-R+R*np.sin(a),-(y-R)-R*np.cos(a)) for a in np.linspace(0,np.pi/2,4)]); q=np.r_[nose,nose[::-1]*[1,-1]]; q=np.r_[q,-q]; s=np.r_[0,np.cumsum(np.linalg.norm(np.roll(q,-1,0)-q,axis=1))]
    for a,b,mt in((z0,z1,lower),(z1,z1+.07,'cleanwhite'),(z1+.07,z2,'smokeglass'),(z2,z3,upper)): m.add(np.r_[np.c_[q,np.full(len(q),a)],np.c_[q,np.full(len(q),b)]],[[i,(i+1)%len(q),len(q)+(i+1)%len(q),len(q)+i] for i in range(len(q))],[[(s[i],a),(s[i+1],a),(s[i+1],b),(s[i],b)] for i in range(len(q))],I[mt],.55)
    n=6
    for sy in(-1,1):
        for i in range(n+1): x=-e+.6+(l-1.2)*i/n; box(m,(x,sy*(y+.005),(z1+z2)/2),(.17 if i%3 else .26,.05,z2-z1),0,I[upper],.6)
        fine and [box(m,(x,sy*(y+.01),(z0+z2)/2+.05),(.92,.04,z2-z0-.1),0,I['cleanwhite'],.35) or box(m,(x,sy*(y+.02),(z1+z2)/2),(.66,.05,.9),0,I['smokeglass'],.3) for x in(-l*.27,l*.27)]
    for sx in(-1,1): [box(m,(sx*(e-.02),v,(z1+z2)/2),(.07,.12,z2-z1),0,I[upper],.6) for v in(-.62,.62)]; (sx>0 and cab or sx<0 and cab<0) and ([lathe(m,[(.14,0),(.13,.05),(.02,.06)],8,I['cleanwhite'],c=(0,0,0)) for _ in ()] or [box(m,(sx*(e+.01),v,1.02),(.06,.26,.2),.02,I['cleanwhite'],.95) for v in(-.7,.7)])
    a=np.linspace(0,np.pi,7); X=[-e+.12,-e+.45,e-.45,e-.12]; k=[.84,1.,1.,.84]; grid(m,np.array([[(x,-np.cos(t)*(y+.07)*c,z3+.48*np.sin(t)*c) for t in a] for x,c in zip(X,k)]),I['seamgrey'],smooth=True,rnd=.45)
    for x,c,f in((X[0],k[0],1),(X[-1],k[-1],0)): P=[(x,-np.cos(t)*(y+.07)*c,z3+.48*np.sin(t)*c) for t in a]; m.add(P,[list(range(7))[::-1] if not f else list(range(7))],None,I['slatepaint'],.3)
    fine and [box(m,(x,0,z3+.56),(1.9,1.2,.26),0,I['sheetgrey'],.5) for x in(-l*.22,l*.22)]
    for x in(-l*.30,l*.30):
        for v in((-.55,.55) if fine else ()):
            for sy in(-1,1): t=np.arange(10)*np.pi/5; P=np.c_[x+v*1.3+.36*np.cos(t),np.full(10,sy*.80),.36+.20*0+.36*np.sin(t)]; m.add(P,[list(range(10))[::-1] if sy>0 else list(range(10))],None,I['zincsteel'],.2)
def beachtrams(sets,seed=2):
    """sets of tram cars on the rails: [x, y, z, heading in degrees, number of cars, upper paint, lower paint]"""
    F,N=H.Scene(),H.Scene()
    for fine,S in((0,F),(1,N)):
        g=S.g('b')
        for x,y,z,a,n,u,l in sets:
            for i in range(n): m=M(); tramcar(m,u,l,cab=(i==n-1)-(i==0),fine=fine); g.merge(m,T((x,y,z+.20),rz=np.radians(a))@T(((i-(n-1)/2)*11.1,0,0)))
    return F,N,[]
def stationshed(l=17.,w=8.6,h=3.5,rise=2.0,mat='leadroof'):
    """open waiting shed of the old station: two rows of white posts that branch under a dark hipped roof"""
    S=H.Scene(); g=S.g('b'); a,b=l/2+.9,w/2+.9; k=b*.86; V=[(-a,-b,h),(a,-b,h),(a,b,h),(-a,b,h),(-a+k,0,h+rise),(a-k,0,h+rise)]; g.add(V,[[0,1,5,4],[2,3,4,5],[1,2,5],[3,0,4]],None,I[mat],.45); g.add(A_(V)[:4]-[0,0,.06],[[3,2,1,0]],None,I['cleanwhite'],.5); [rod(g,A_(V[i])-[0,0,.05],A_(V[(i+1)%4])-[0,0,.05],.10,'cleanwhite',4) for i in range(4)]; rod(g,A_(V[4])+[0,0,.05],A_(V[5])+[0,0,.05],.16,mat,6); box(g,(0,0,.06),(l+1.6,w+1.6,.3),0,I['plazastone'],.5)
    for x in np.linspace(-l/2+.6,l/2-.6,5):
        for s in(-1,1):
            y=s*w*.34; lathe(g,[(.17,.1),(.17,.6),(.10,.7),(.09,h-.9)],8,I['cleanwhite'],c=(x,y,0),smooth=False)
            for u,v in((-.9,0),(.9,0),(0,.95),(0,-.95)): P=np.array([(x,y,h-1.1),(x+u*.45,y+v*.45,h-.75),(x+u,y+v,h-.08)]); [rod(g,p,q,.05,'cleanwhite',5) for p,q in zip(P[:-1],P[1:])]
    [box(g,(x,0,.5),(2.,.5,.08),0,I['agedwood'],.5) for x in np.linspace(-l/2+3,l/2-3,4)]; return S,None,[pt('shed',0,-w/2,h)]
def stationhouse(q,h=4.2,rise=3.,wallm='wallpale',roof='leadroof',shop=True):
    """low station building on its mapped outline under a hipped dark roof, glass and doors along its long sides"""
    from seafront import wall as W_
    S=H.Scene(); g=S.g('b'); q=A_(q); q=q if area(q)>0 else q[::-1]; L=[np.linalg.norm(q[(i+1)%4]-q[i]) for i in range(4)]; i0=int(np.argmax(L)); u=(q[(i0+1)%4]-q[i0])/L[i0]; c=q.mean(0); l,w=L[i0],L[(i0+1)%4]; W=T((*c,0),rz=np.arctan2(u[1],u[0])); m=M(); a,b=l/2,w/2; P=[(-a,-b),(a,-b),(a,b),(-a,b)]
    for i in range(4):
        A,B=A_(P[i]),A_(P[(i+1)%4]); quad(m,[(*A,-1.5),(*B,-1.5),(*B,.55),(*A,.55)],'granite'); ln=np.linalg.norm(B-A); W_(m,A,B,.55,1,h-.55,'punch',wallm,'smokeglass',1,.55,rail=0.)
    e=.95; A,B=a+e,b+e; k=B*.95; V=[(-A,-B,h-.1),(A,-B,h-.1),(A,B,h-.1),(-A,B,h-.1),(-A+k,0,h+rise),(A-k,0,h+rise)]; m.add(V,[[0,1,5,4],[2,3,4,5],[1,2,5],[3,0,4]],None,I[roof],.45); m.add(A_(V)[:4]-[0,0,.08],[[3,2,1,0]],None,I['wallwhite'],.5); [rod(m,A_(V[i])-[0,0,.04],A_(V[(i+1)%4])-[0,0,.04],.09,'cleanwhite',4) for i in range(4)]; rod(m,A_(V[4]),A_(V[5]),.16,roof,6)
    box(m,(0,-b-1.1,h*.70),(4.4,2.4,.16),0,I[roof],.5); [rod(m,(x,-b-2.1,-.3),(x,-b-2.1,h*.70),.09,'cleanwhite',6) for x in(-1.9,1.9)]; g.merge(m,W); return S,None,[pt('station',*c,h+rise)]
def meshshelter(line,w=4.,h=3.4):
    """long dark canopy of netting on steel posts beside a track: x, y, z of its middle"""
    S=H.Scene(); g=S.g('b'); s,at=along_(line,1.); n=max(2,int(s[-1]/3.6)+1); C=np.array([at(u) for u in np.linspace(0,s[-1],n)]); d=np.gradient(C,axis=0)[:,:2]; d/=np.linalg.norm(d,axis=1)[:,None]; N_=np.c_[-d[:,1],d[:,0],0*d[:,0]]; a=np.linspace(-1,1,6); P=np.stack([C+N_*w/2*v+[0,0,h-.35*v*v] for v in a],1); grid(g,P,I['leadroof'],smooth=False,rnd=.4,flip=True); grid(g,P-[0,0,.05],I['leadroof'],smooth=False,rnd=.2)
    for i in range(n): [rod(g,C[i]+N_[i]*w/2*e*.94,C[i]+N_[i]*w/2*e*.94+[0,0,h-.32],.06,'zincsteel',4) for e in(-1,1)]; [rod(g,P[i,j]+[0,0,.03],P[i,j+1]+[0,0,.03],.04,'zincsteel',4) for j in range(5)]
    return S,None,[]
# ---------------------------------------------------------------- roads on tall piers
def screenviaduct(line,w=11.,deep=2.6,pier=38.,screen=3.,girder='postgreen',foot=-6.,seed=4,panels=('cleanwhite','skycloth','cleanwhite','paleaqua')):
    """expressway on pairs of round piers: green steel girders, a pale deck and noise screens of white and blue panels. line: x, y, z of the roadway; foot: how far the piers go below the lowest point given for them"""
    F,N=H.Scene(),H.Scene(); s,at=along_(line,1.); r=np.random.default_rng(seed)
    for fine,S in((0,F),(1,N)):
        g=S.g('b'); n=max(2,int(s[-1]/12)+1); U=np.linspace(0,s[-1],n); C=np.array([at(u) for u in U]); d=np.gradient(C,axis=0); d[:,2]=0; d/=np.linalg.norm(d,axis=1)[:,None]; nn=np.c_[-d[:,1],d[:,0],0*U]; g_=lambda P,m,rr,f=True:grid(g,np.stack([C+nn*o+[0,0,z] for o,z in P],1),I[m],smooth=False,rnd=rr,flip=f)
        g_([(w/2,0.),(-w/2,0.)],'tarmac',.5); g_([(-w/2,.9),(-w/2-.35,.9),(-w/2-.35,-.55),(-w*.30,-.65),(w*.30,-.65),(w/2+.35,-.55),(w/2+.35,.9),(w/2,.9)][::-1],'concrete',.55,False) if 0 else [g_(P,'concrete',.55) for P in([(-w/2,0.),(-w/2,.9),(-w/2-.35,.9),(-w/2-.35,-.6)],[(w/2+.35,-.6),(w/2+.35,.9),(w/2,.9),(w/2,0.)],[(-w/2-.35,-.6),(w/2+.35,-.6)])]
        for o in(-w*.27,w*.27): [g_(P,girder,.5) for P in([(o-1.1,-.6),(o-1.1,-deep)],[(o+1.1,-deep),(o+1.1,-.6)],[(o-1.1,-deep),(o+1.1,-deep)])]
        V=np.arange(0,s[-1]-.5,4. if fine else 12.)
        for e in(-1,1):
            for k,u in enumerate(V):
                a,b=at(u),at(min(u+(4. if fine else 12.),s[-1])); i=int(np.clip(np.searchsorted(U,u),0,n-1)); o=nn[i]*e*(w/2+.2); P=[a+o+[0,0,.9],b+o+[0,0,.9],b+o+[0,0,.9+screen],a+o+[0,0,.9+screen]]; c=panels[(k//(3 if fine else 1))%len(panels)]; quad(g,P,c,rnd=float(r.uniform(.3,.7))); quad(g,P[::-1],c,rnd=.3)
        for u in np.arange(pier*.4,s[-1],pier):
            p=at(u); i=int(np.clip(np.searchsorted(U,u),0,n-1)); a=np.arctan2(d[i][1],d[i][0]); box(g,(0,0,-deep-.9),(2.2,w*.86,1.8),0,I['concrete'],.5,T=T(tuple(p),rz=a)); zf=float(line[0][3]) if len(line[0])>3 else 0.
            [lathe(g,[(1.05,foot),(1.05,p[2]-deep-1.5)],8 if not fine else 12,I['concrete'],c=(*(p[:2]+nn[i][:2]*o),0),rnd=.45,cap=False) for o in(-w*.27,w*.27)]
    return F,N,[]
# ---------------------------------------------------------------- pink hotel with arcades
def pyramid(g,a,b,c,d,z,h,mat='red',o=.35):
    """low hipped cap over four corners, its eaves o metres out"""
    Q=A_([a,b,c,d]); m=Q.mean(0); E_=Q+(Q-m)/np.linalg.norm(Q-m,axis=1)[:,None]*o; [g.add([(*E_[i],z),(*E_[(i+1)%4],z),(*m,z+h)],[[0,1,2]],None,I[mat],.45+.1*(i%2)) for i in range(4)]; g.add(np.c_[E_[::-1],np.full(4,z)],[[0,1,2,3]],None,I['cleanwhite'],.5)
def arches(g,a,b,z,h,wide,deep=1.9,fine=1,mat='cleanwhite',back='blushpaint'):
    """storey of balconies behind white arches, from a to b. wide: widths of the bays as shares of the length"""
    a,b=A_(a),A_(b); L=np.linalg.norm(b-a); t=(b-a)/L; n=np.array([t[1],-t[0]]); w=np.cumsum(np.r_[0,wide])/np.sum(wide)*L; A,B=a-n*deep,b-n*deep; quad(g,[(*A,z),(*B,z),(*B,z+h),(*A,z+h)],back,rnd=.4); quad(g,[(*a,z+.02),(*b,z+.02),(*B,z+.02),(*A,z+.02)],'wallpale',rnd=.3); quad(g,[(*A,z+h-.28),(*B,z+h-.28),(*b,z+h-.28),(*a,z+h-.28)],'wallpale',rnd=.3); bar(g,a,b,z-.16,z+.16,.16,mat,1,.6,True,.1)
    for i in range(len(wide)):
        p,q=w[i],w[i+1]; c,r=(p+q)/2,(q-p)/2-.24; x=np.linspace(-1,1,11 if fine else 5); top=z+h-.30-min(r,1.0)*.95; zz=top+min(r,1.0)*.95*np.sqrt(np.clip(1-x*x,0,1)); u=c+x*r
        for o,f in((0.,False),(-.30,True)): grid(g,np.array([[(*(a+t*v+n*o),k),(*(a+t*v+n*o),z+h)] for v,k in zip(np.r_[p,c-r-1e-3,u,c+r+1e-3,q],np.r_[z,z,zz,z,z])]),I[mat],smooth=False,rnd=.65,flip=f)
        grid(g,np.array([[(*(a+t*v-n*.30),k),(*(a+t*v),k)] for v,k in zip(np.r_[c-r,u,c+r],np.r_[z,zz,z])]),I[mat],smooth=False,rnd=.35)
        bar(g,a+t*(c-r),a+t*(c+r),z+.62,z+.95,.02,mat,1,.7,True,.12); fine and [bar(g,a+t*(v-.05),a+t*(v+.05),z+.1,z+.65,.0,mat,0,.6) for v in np.linspace(c-r+.25,c+r-.25,max(2,int(r*3)))]
        pane(g,A+t*(c-r*.55),A+t*(c+r*.45),z+.05,z+2.3,'smokeglass',2,1,.4,.05)
def arcadehotel(w=26.,d=39.,lean=.255):
    """tall pink hotel at a beach: shops, a high glazed storey, four storeys of white arches towards the sea, a band of green glass above them and a taller pink tower behind with small red roofs. lean: how far the side street runs off the square"""
    k=np.sqrt(1-lean*lean); X=lambda u,v:np.array([u-w/2-lean*(v-d/2),k*(v-d/2)+d/2-14.]); F,N=H.Scene(),H.Scene(); Z=[0,5.2,11.7]; fh=3.53; zb=Z[2]+4*fh; zt=zb+3.5; ze=zt+4.7; PK='blushpaint'
    for fine,S in((0,F),(1,N)):
        g=S.g('b'); r=np.random.default_rng(3); a,b=X(0,0),X(w,0); shops(g,a,b,0,5.2,fine,r); wall(g,a,b,5.2,1,6.5,'deep','cleanwhite','greenglass',fine,.6,rail=0.)
        for j in range(4): arches(g,X(0 if j<3 else 2.4,0),b,Z[2]+j*fh,fh,(2.9,5.4,4.8,3.4,3.6) if j<3 else (3.4,4.8,4.6,3.8),fine=fine)
        quad(g,[(*X(0,0),Z[2]+3*fh),(*X(2.4,0),Z[2]+3*fh),(*X(2.4,8),Z[2]+3*fh),(*X(0,8),Z[2]+3*fh)],'wallpale')
        wall(g,X(2.4,0),b,zb,1,3.5,'curtain','cleanwhite','greenglass',fine,.6,rail=.0); bar(g,X(2.4,0),b,zt-.3,zt+.9,.12,'cleanwhite',1,.7,True,.2); cap(g,A_([X(2.4,0),X(w,0),X(w,24),X(2.4,24)]),zt+.02,'roof_grey')
        wall(g,X(8.,1.6),X(w,1.6),zt,1,4.7,'grid',PK,'greenglass',fine,.6,rail=0.); quad(g,[(*X(8,24),zt),(*X(8,1.6),zt),(*X(8,1.6),ze+.9),(*X(8,24),ze+.9)],PK); cap(g,A_([X(8,1.6),X(w,1.6),X(w,24),X(8,24)]),ze+.02,'roof_grey'); bar(g,X(8,1.6),X(w,1.6),ze-.3,ze+.9,.1,'cleanwhite',1,.7,True,.2)
        # the long side: pink wall with two lines of windows, a raised panel near the corner and dark slots
        e0,e1=X(w,0),X(w,24.6); quad(g,[(*e0,-3),(*e1,-3),(*e1,ze+.9),(*e0,ze+.9)],PK,rnd=.5); t=(e1-e0)/np.linalg.norm(e1-e0); P=lambda v,o=0.:e0+t*v+np.array([t[1],-t[0]])*o
        for v0,v1 in((11.,13.),(16.2,18.2)):
            for j in range(5): z=Z[2]-1.+j*fh; pane(g,P(v0),P(v1),z,z+2.1,'greenglass',2,1,.4,.05); bar(g,P(v0-.1),P(v1+.1),z-.35,z-.1,.55,'sheetgrey',fine,.4,True); fine and box(g,(*P(v0+.6,.35),z+.2),(.9,.5,.6),0,I['wallpale'],.5,T=None)
        for v0,v1,z0,z1 in((1.2,9.,zb+.1,zt-.1),(11.,18.4,zb+.1,zt-.6),(1.4,4.4,zt+.7,ze-.7),(6.6,9.4,zt+.7,ze-.7),(11.5,13.6,zt+1.1,ze-1.4),(16.,18.,zt+1.1,ze-1.4),(2.,4.3,Z[2]-1.5,Z[2]+1.),(6.6,8.9,Z[2]-1.5,Z[2]+1.)): pane(g,P(v0),P(v1),z0,z1,'greenglass',3,1,.4,.05); bar(g,P(v0-.15),P(v1+.15),z1,z1+.2,.14,'cleanwhite',fine,.6,True)
        [bar(g,P(v0),P(v1),z0,z1,.12,'cleanwhite',fine,.7,True) for v0,v1,z0,z1 in((1.6,9.,Z[2]+2.2,Z[2]+2.5),(1.6,9.,Z[2]+13.,Z[2]+13.3),(1.6,1.9,Z[2]+2.2,Z[2]+13.3),(8.7,9.,Z[2]+2.2,Z[2]+13.3))]; [pane(g,P(v),P(v+.8),2.,ze-.5,'smokeglass',1,10,.3,.04) for v in(20.6,23.6)]
        for a_,b_ in((X(0,24.6),X(0,0)),): smallholes_(g,a_,b_,fine,PK,Z[2]+3*fh)
        quad(g,[(*X(2.4,24),Z[2]+3*fh),(*X(2.4,0),Z[2]+3*fh),(*X(2.4,0),zt+.9),(*X(2.4,24),zt+.9)],PK)
        bar(g,X(14.,1.5),X(w+.1,1.5),ze-1.1,ze+1.1,.35,'blackmetal',1,.4,True,.1); bar(g,P(1.5),P(17.),ze-1.1,ze+1.1,.35,'blackmetal',1,.4,True,.1); pyramid(g,X(13,3.5),X(w-2,3.5),X(w-2,13),X(13,13),ze+2.,3.4); [quad(g,[(*p,ze),(*q,ze),(*q,ze+2.),(*p,ze+2.)],PK) for p,q in zip([X(13,3.5),X(w-2,3.5),X(w-2,13),X(13,13)],[X(w-2,3.5),X(w-2,13),X(13,13),X(13,3.5)])]
        # the tower behind
        ztw=40.8; T_=[X(11,24),X(w+.7,24),X(w+.7,d),X(11,d)]
        for i in range(4):
            p,q=T_[i],T_[(i+1)%4]; L=np.linalg.norm(q-p); quad(g,[(*p,-3),(*q,-3),(*q,ztw),(*p,ztw)],PK,rnd=.55); bar(g,p,q,ztw-.5,ztw+.1,.15,'cleanwhite',1,.6,True,.2); bar(g,p,q,25.6,26.1,.14,'blushpaint',fine,.8,True); tt=(q-p)/L; c=(p+q)/2; n_=np.array([tt[1],-tt[0]])
            if fine and i<3: [g.add(np.array([(*(c+tt*(j*1.9+.55*np.cos(s))+n_*.06),ztw-4.1+ (1.1 if s<np.pi else -1.1)+.55*np.sin(s)) for s in np.linspace(0,2*np.pi,13)[:-1]]),[list(range(12))],None,I['cleanwhite'],.7) for j in(-1,0,1)]
        cap(g,A_(T_),ztw+.02,'roof_grey'); c=A_(T_).mean(0); pyramid(g,*(c+(p-c)*.62 for p in T_),ztw+.5,3.2)
        for p in T_: q=[p+(c-p)/np.linalg.norm(c-p)*1.2+A_(v)*.95 for v in((-1,-1),(1,-1),(1,1),(-1,1))]; [quad(g,[(*q[i],ztw-.1),(*q[(i+1)%4],ztw-.1),(*q[(i+1)%4],ztw+2.1),(*q[i],ztw+2.1)],PK,rnd=.6) for i in range(4)]; pyramid(g,*q,ztw+2.1,1.2,o=.25)
        quad(g,[(*X(11,24.6),0),(*X(0,24.6),0),(*X(0,24.6),Z[2]+3*fh),(*X(11,24.6),Z[2]+3*fh)],PK); quad(g,[(*X(11,24),Z[2]+3*fh),(*X(2.4,24),Z[2]+3*fh),(*X(2.4,24),zt+.9),(*X(11,24),zt+.9)],PK)
    return F,N,[]
def smallholes_(g,a,b,fine,mat,top):
    """back of the hotel: a pair of windows to each room, pale slabs with railings under every row"""
    from hotelfront import smallholes
    n=int(top/3.5); fh=top/n; a,b=A_(a),A_(b); smallholes(g,a,b,0.,n,fh,mat,'greenglass',bay=3.0,w=1.9,h=1.9,fine=fine,rail=0.); t=(b-a)/np.linalg.norm(b-a); L=np.linalg.norm(b-a)
    for k in range(2,n): bar(g,a+t*.6,a+t*(L-.6),k*fh-.10,k*fh+.10,.95,'cleanwhite',1,.6,True,.1); bar(g,a+t*.6,a+t*(L-.6),k*fh+.85,k*fh+.95,.95,'rosecloth',1,.5,True,.1); fine and [bar(g,a+t*v,a+t*(v+.06),k*fh+.1,k*fh+.85,.95,'rosecloth',0,.5) for v in np.arange(.6,L-.6,.5)]
def nettunnels(runs,seed=3):
    """growing tunnels under black shade net that sags between its hoops, with rolled pipes and boxes left along one side. runs: [[x, y] of one end, [x, y] of the other, width, height, z, net, hoops, 1 where old tyres hold the net down]"""
    out=[]
    for fine in(0,1):
        S=H.Scene(); g=S.g('b'); r=np.random.default_rng(seed)
        for a,b,w,h,z,net,hoop,tyres in runs:
            a,b=A_(a),A_(b); L=np.linalg.norm(b-a); t=(b-a)/L; n=np.array([-t[1],t[0]]); k=max(2,int(round(L/2.2))); m=k*(4 if fine else 1)+1; u=np.linspace(0,1,m); th=np.linspace(0,np.pi,13 if fine else 7); sag=1-.045*np.abs(np.sin(u*k*np.pi))+r.normal(0,.006,m); c=np.cos(th)*w/2; s_=np.sin(th)**.72*h
            P=np.stack([np.c_[a[0]+t[0]*L*v+n[0]*c*q,a[1]+t[1]*L*v+n[1]*c*q,z-.1+s_*q] for v,q in zip(u,sag)]); grid(g,P,I[net],smooth=True,rnd=.16,flip=True)
            for e,f in((0,-1),(-1,1)): poly(g,P[e][::f],net,.1)
            if fine:
                for v in np.linspace(0,1,k+1): q=[(a[0]+t[0]*L*v+n[0]*x*1.01,a[1]+t[1]*L*v+n[1]*x*1.01,z-.1+y*1.01) for x,y in zip(c,s_)]; [rod(g,i,j,.03,hoop,4) for i,j in zip(q[:-1],q[1:])]
                for _ in range(int(L/1.5)): v=r.uniform(.04,.96); p=a+t*L*v-n*(w/2+r.uniform(.4,1.2)); e=r.uniform(.3,.9,3); box(g,(0,0,z+e[2]/2),tuple(e),.0,I[('cleanwhite','wallpale','sheetroof','brownsteel')[int(r.integers(4))]],r.random(),T=T((*p,0),rz=r.uniform(0,3)))
            if fine and tyres:
                for v in np.arange(.8,L-.5,1.25):
                    for f_ in(.24,.36): p=np.interp(np.pi*f_,th,c)*.955; q=np.interp(np.pi*f_,th,s_)*.955-.12; o=np.array([a[0]+t[0]*v+n[0]*p,a[1]+t[1]*v+n[1]*p,z+q]); k_=np.array([n[0]*np.cos(np.pi*f_)*h,n[1]*np.cos(np.pi*f_)*h,np.sin(np.pi*f_)*w/2]); k_/=np.linalg.norm(k_); e1=np.array([*t,0.]); e2=np.cross(k_,e1); an=np.arange(9)/8*2*np.pi; ring=lambda ra,up:[o+(e1*np.cos(x)+e2*np.sin(x))*ra+k_*up for x in an]; grid(g,np.stack([ring(.34,0),ring(.34,.16),ring(.18,.16),ring(.18,.03)]),I['blackmetal'],smooth=False,rnd=.2,flip=True)
        out.append(S)
    return out[0],out[1],[]
def yardsheds(sheds,seed=3):
    """low sheds of a seaside yard: plain walls with a door, sliding windows and an awning, a roof of ribbed sheets in two slopes that stand out past the walls, gas bottles and crates outside. sheds: {q: outline, front side first, z: foot, h: height of the walls, rise: of the ridge, wall, roof, under: band along the foot of the wall, eaves: how far the roof stands out}"""
    out=[]
    for fine in(0,1):
        S=H.Scene(); g=S.g('b'); r=np.random.default_rng(seed)
        for b in sheds:
            q=A_(b['q']); q=q if sum(q[i][0]*q[(i+1)%4][1]-q[(i+1)%4][0]*q[i][1] for i in range(4))>0 else q[::-1]; z,h=b['z'],b['h']; wm=b.get('wall','wallwhite')
            if np.linalg.norm(q[1]-q[0])<np.linalg.norm(q[2]-q[1]): q=np.roll(q,-1,0)   # the ridge runs along the longer side
            for i in range(4):
                A,B=q[i],q[(i+1)%4]; L=np.linalg.norm(B-A); t=(B-A)/L; quad(g,[(*A,z-2),(*B,z-2),(*B,z+h),(*A,z+h)],wm)
                if b.get('under'): bar(g,A,B,z-.2,z+.75,.03,b['under'],0)
                if i%2: M_=(A+B)/2; poly(g,[(*A,z+h),(*B,z+h),(*M_,z+h+b['rise'])],wm)
                m=max(1,int(L/3.1))
                for k in range(m):
                    c=A+t*L*(k+.5)/m
                    if r.random()<.16: continue
                    if r.random()<.25: pane(g,c-t*.48,c+t*.48,z+.05,z+2.05,'smokeglass',1,1,.4,.04)
                    else: pane(g,c-t*.85,c+t*.85,z+.95,z+2.05,'smokeglass',2,1,r.random(),.04); fine and bar(g,c-t*.95,c+t*.95,z+.86,z+.94,.10,'zincsteel',1)
                if i==0 and L>6 and b.get('awning',1): n=np.array([t[1],-t[0]]); c=A+t*L*.35; w=L*.24; quad(g,[(*(c-t*w+n*1.5),z+2.15),(*(c+t*w+n*1.5),z+2.15),(*(c+t*w),z+2.65),(*(c-t*w),z+2.65)],b.get('awning','skycloth')); quad(g,[(*(c-t*w),z+2.63),(*(c+t*w),z+2.63),(*(c+t*w+n*1.5),z+2.13),(*(c-t*w+n*1.5),z+2.13)],b.get('awning','skycloth'))
            e=b.get('eaves',.45); t=(q[1]-q[0])/np.linalg.norm(q[1]-q[0]); m0,m1=(q[0]+q[3])/2-t*e,(q[1]+q[2])/2+t*e; rz=z+h+b['rise']+.06
            for i,(A,B) in enumerate(((q[0]-t*e,q[1]+t*e),(q[2]+t*e,q[3]-t*e))):
                p,s=(m1,m0) if i==0 else (m0,m1); o=(A-s)/np.linalg.norm(A-s)*e; d=b['rise']/np.linalg.norm(A-s)*e; P=[(*(A+o),z+h-d+.06),(*(B+o),z+h-d+.06),(*p,rz),(*s,rz)]; W=np.linalg.norm(A_(P[1])-A_(P[0])); K=np.linalg.norm(A_(P[3])-A_(P[0])); g.add(A_(P),[[0,1,2,3]],[[(0,0),(W,0),(W,K),(0,K)]],I[b.get('roof','sheetroof')],r.uniform(.3,.7)); g.add(A_(P)-[0,0,.07],[[3,2,1,0]],None,I['seamgrey'],.3); bar(g,A+o,B+o,z+h-d-.08,z+h-d+.07,.02,'zincsteel',0)
            if fine:
                rod(g,(*m0,rz+.03),(*m1,rz+.03),.09,b.get('ridge','zincsteel'),5)
                for _ in range(7): i=int(r.integers(4)); A,B=q[i],q[(i+1)%4]; L=np.linalg.norm(B-A); tt=(B-A)/L; n=np.array([tt[1],-tt[0]]); p=A+tt*L*r.uniform(.05,.95)+n*r.uniform(.4,1.1); s=r.uniform(.3,.8,3); box(g,(0,0,z+s[2]/2),tuple(s),0,I[('cleanwhite','postred','skycloth','brownsteel','wallpale')[int(r.integers(5))]],r.random(),T=T((*p,0),rz=np.arctan2(tt[1],tt[0])))
        out.append(S)
    return out[0],out[1],[]
def linkfence(rows,h=1.8,every=2.4,post='blackmetal'):
    """fence of woven wire between steel posts, a rail along its top and another at half height. rows: lines of x, y, z of the ground"""
    out=[]
    for fine in(0,1):
        S=H.Scene(); g=S.g('b')
        for row in rows:
            Q=A_(row); s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(Q[:,:2],axis=0),axis=1))]; n=max(1,int(round(s[-1]/every))); u=np.unique(np.r_[np.linspace(0,s[-1],n+1),s]); P=np.c_[[np.interp(u,s,Q[:,k]) for k in range(3)]].T
            for a,b in zip(P[:-1],P[1:]):
                L=np.linalg.norm(b-a)
                if L<.05: continue
                V=A_([a+[0,0,.06],b+[0,0,.06],b+[0,0,h],a+[0,0,h]])
                for e in(1,-1): g.add(V,[[0,1,2,3][::e]],[[(0,0),(L,0),(L,h),(0,h)][::e]],I['netting'],.5)
                [rod(g,a+[0,0,k],b+[0,0,k],.022 if fine else .035,post,4) for k in((h,h*.5) if fine else (h,))]
            [rod(g,p-[0,0,.2],p+[0,0,h+.08],.03 if fine else .045,post,5 if fine else 4) for p in P]
        out.append(S)
    return out[0],out[1],[]
MAKE=dict(linkfence=linkfence,nettunnels=nettunnels,yardsheds=yardsheds,arcadehotel=arcadehotel,seapavilion=seapavilion,capwall=capwall,slabwalk=slabwalk,globelamps=globelamps,headland=headland,brokenrock=brokenrock,undergrowth=undergrowth,slidetowers=slidetowers,peaktents=peaktents,surfracks=surfracks,parkedcars=parkedcars,pilehouse=pilehouse,pilepier=pilepier,railtrack=railtrack,beachtrams=beachtrams,stationshed=stationshed,stationhouse=stationhouse,meshshelter=meshshelter,screenviaduct=screenviaduct)
