"""Buildings and memorials of the park at Imjingak: the bell pavilion, the altar where people born north of the line bow towards home, and the observation hall with its ramp.
Makers follow landmarks.py: local axes front = -Y, x right, z up, metres, returning (far, near, parts)."""
import numpy as np, hanok as H, folk, clinic
from kit import *
from parts import I
from garden import curve, unit
from masonry import poly, quad
from steam import turned, tube, bar
from imjin import both, lib, boards, isec, pt, E4
from hwaseong import crown, board, ROOF
from cape import write
# ---------------------------------------------------------------- letters
def _arc(c,rx,rz,a0,a1,n=11): a=np.radians(np.linspace(a0,a1,n)); return [(c[0]+rx*np.cos(t),c[1]+rz*np.sin(t)) for t in a]
SANS={'I':(.26,[[(0,0),(.26,0),(.26,1),(0,1)]]),'M':(1.02,[[(0,0),(.24,0),(.24,.62),(.42,0),(.60,0),(.78,.62),(.78,0),(1.02,0),(1.02,1),(.68,1),(.51,.40),(.34,1),(0,1)]]),
 'J':(.70,[[(.70,1),(.45,1),(.45,.31)]+_arc((.35,.31),.10,.10,0,-180,7)+[(0,.31)]+_arc((.35,.31),.35,.32,-180,0)[1:]]),'N':(.80,[[(0,0),(.24,0),(.24,.58),(.55,0),(.80,0),(.80,1),(.56,1),(.56,.42),(.25,1),(0,1)]]),
 'G':(.94,[_arc((.47,.5),.47,.52,40,318,17)+[(.94,.20),(.94,.53),(.50,.53),(.50,.33),(.69,.33),(.69,.27)]+_arc((.47,.5),.22,.29,-48,-320,15)]),
 'A':(.96,[[(0,0),(.26,0),(.34,.20),(.40,.38),(.48,.72),(.48,1),(.34,1)],[(.96,0),(.62,1),(.48,1),(.48,.72),(.56,.38),(.62,.20),(.70,0)],[(.34,.20),(.62,.20),(.56,.38),(.40,.38)]]),
 'K':(.90,[[(0,0),(.25,0),(.25,.30),(.36,.43),(.60,0),(.90,0),(.54,.61),(.88,1),(.58,1),(.25,.60),(.25,1),(0,1)]])}
def sans(g,W,words,h,t,mat,gap=.13,centre=False):
    """capital letters cut from board. W: x along the line, y through the board, z up from its foot. Returns the length of the line"""
    L=(sum(SANS[c][0] for c in words)+gap*(len(words)-1))*h; x=-L/2 if centre else 0.
    for c in words:
        w,P=SANS[c]
        for p in P: p=np.array(p)*h+[x,0]; a=np.sum(p[:,0]*np.roll(p[:,1],-1)-np.roll(p[:,0],-1)*p[:,1]); extrude(g,p if a>0 else p[::-1],t,I[mat],T=W,rnd=.5)
        x+=(w+gap)*h
    return L
# ---------------------------------------------------------------- the bell pavilion
def grandbell(g,h,lite,mat='darkbronze'):
    """bronze bell cast after the bells of Silla, z=0 its lip: waisted foot, bands of scroll at shoulder and lip, four frames of nine studs, lotus discs where the log strikes, flying figures, a dragon for a loop"""
    r=h*.325; P=[(.02,h*.86),(r*.50,h*.862),(r*.74,h*.845),(r*.80,h*.825),(r*.815,h*.80),(r*.83,h*.795),(r*.86,h*.72),(r*.875,h*.715),(r*.915,h*.55),(r*.955,h*.40),(r*.985,h*.25),(r*1.0,h*.13),(r*1.015,h*.125),(r*1.01,h*.02),(r*.985,0),(r*.88,0),(r*.86,h*.12)]
    lathe(g,P if not lite else P[::3]+P[-2:],40 if not lite else 16,I[mat],rnd=.4); R=lambda z:np.interp(z,[0,h*.13,h*.40,h*.72,h*.80],[r*1.01,r,r*.955,r*.86,r*.825])
    m=M(); lathe(m,[(.10,h*.86),(.13,h*1.0),(.115,h*1.03),(.03,h*1.03)],10,I[mat]); g.merge(m,T((0,.16,0)))
    if lite: box(g,(0,-.05,h*.93),(.5,.16,.42),0,I[mat],.4); return
    tube(g,curve([(-.34,-.02,h*.865),(-.36,-.02,h*.93),(-.22,-.02,h*1.01),(0,-.02,h*1.035),(.22,-.02,h*1.01),(.36,-.02,h*.93),(.34,-.02,h*.865)],26),.065,mat,8); [box(g,(e*.40,-.02,h*.89),(.18,.15,.15),0,I[mat],.4) for e in(-1,1)]
    def patch(a,z,w,hh,t,out=0.):   # a slab bent round the bell: angle, height of the middle, width, height, thickness
        A=a+np.linspace(-w/2,w/2,7)/R(z); g_=np.array([[(np.cos(b)*(R(zz)+out+t),np.sin(b)*(R(zz)+out+t),zz) for b in A] for zz in(z-hh/2,z+hh/2)]); grid(g,g_,I[mat],smooth=False,rnd=.55); lo=np.array([[(np.cos(b)*(R(zz)-.01),np.sin(b)*(R(zz)-.01),zz) for b in A] for zz in(z-hh/2,z+hh/2)])
        for k in(0,1): grid(g,np.stack([lo[k],g_[k]]),I[mat],smooth=False,rnd=.45,flip=k==0)
        for k in(0,-1): grid(g,np.stack([lo[:,k],g_[:,k]]),I[mat],smooth=False,rnd=.45,flip=k!=0)
    for k in range(4):
        a=k*np.pi/2+np.pi/4; w=r*.86; z0,z1=h*.555,h*.71; [patch(a,z,w,.05,.022) for z in(z0,z1)]; [patch(a+e*(w/2-.025)/R(h*.63),(z0+z1)/2,.05,z1-z0,.022) for e in(-1,1)]
        for i in(-1,0,1):
            for j in(-1,0,1):
                b=a+i*w*.30/R(h*.63); z=(z0+z1)/2+j*(z1-z0)*.30; q=R(z); m=M(); lathe(m,[(.075,0),(.07,.02),(.035,.03),(.045,.055),(.02,.075),(0,.078)],9,I[mat]); g.merge(m,frame((np.cos(b)*q,np.sin(b)*q,z),(-np.sin(b),np.cos(b),0),(0,0,1),(np.cos(b),np.sin(b),0)))
        c=k*np.pi/2; q=R(h*.30); W=frame((np.cos(c)*q,np.sin(c)*q,h*.30),(-np.sin(c),np.cos(c),0),(0,0,1),(np.cos(c),np.sin(c),0))
        if k%2:
            m=M(); lathe(m,[(.27,0),(.27,.03),(.23,.035),(.22,.02),(.10,.02),(.09,.045),(0,.05)],20,I[mat]); g.merge(m,W); [extrude(g,np.c_[np.cos(u),np.sin(u)*.55]*.075+[.155,0],.03,I[mat],T=W@T(rz=j*np.pi/4)@frame((0,0,.015),(1,0,0),(0,0,-1),(0,1,0))) for j in range(8) for u in(np.linspace(0,2*np.pi,8)[:-1],)]
        else:   # a kneeling figure on a cloud, its scarves blown up behind it
            for p,rr in((((.02,-.24),(-.16,-.20),(-.10,-.02),(.02,.10),(.03,.26)),.07),(((-.02,.10),(.12,.12),(.20,.22)),.035),(((-.16,-.20),(-.42,-.10),(-.36,.18),(-.52,.40)),.026),(((-.02,.18),(-.20,.36),(-.12,.56),(-.30,.74)),.022),(((-.45,-.36),(-.2,-.30),(.1,-.34),(.36,-.28)),.05)):
                c_=curve([(x,y,.0) for x,y in p],14); u=(W[:3,:3]@c_.T).T+W[:3,3]; an=np.arctan2(u[:,1],u[:,0]); u=np.c_[np.cos(an)*[R(z) for z in u[:,2]],np.sin(an)*[R(z) for z in u[:,2]],u[:,2]]; tube(g,u,rr*.62,mat,6)
            q=W@np.array([.04,.33,.0,1]); m=M(); lathe(m,[(.0,-.05),(.06,-.03),(.07,0),(.05,.05),(0,.07)],8,I[mat]); g.merge(m,T(q[:3]))
def ropelog(g,W,l,r,lite):
    """painted log that strikes the bell, wound with white rope at both hangers. W: x along the log"""
    m=M(); lathe(m,[(0,-l/2),(r*.9,-l/2),(r,-l/2+.05),(r,l/2-.05),(r*.9,l/2),(0,l/2)],14 if not lite else 8,I['postred'],rnd=.3); q=W@frame((0,0,0),(0,1,0),(0,0,1),(1,0,0)); g.merge(m,q)
    for x in(-l*.30,l*.30):
        m=M(); [lathe(m,[(r,x+k*.036-.018),(r+.022,x+k*.036),(r,x+k*.036+.018)],12,I['canvas'],cap=False,rnd=.5) for k in((-1,0,1) if not lite else (0,))]; g.merge(m,q)
def nakyang(g,W,w,drop=.92,lite=False):
    """carved frame that hangs in an opening w wide under a lintel: a band with a wavy lower edge along the top, longer tails down the two posts, green with a pale rim"""
    n=9 if lite else 41; u=np.linspace(0,1,n); b=.15; k=max(4,int(round(w/.42))); top=np.c_[-w/2+b+(w-2*b)*u,-(.20+.065*np.abs(np.sin(u*k*np.pi))+.05*np.cos(u*2*np.pi)**8)]; m=5 if lite else 22; v=np.linspace(1,0,m)
    tail=np.c_[-w/2+b+.035*np.sin(v*3.5*np.pi)*(1-v*.3)-.10*v**6,-.24-(drop-.24)*v]; Q=np.r_[tail,top[1:-1],tail[::-1]*[-1,1]]; O=np.r_[np.c_[np.full(m,-w/2),tail[:,1]],np.c_[top[1:-1,0],np.zeros(n-2)],np.c_[np.full(m,w/2),tail[::-1,1]]]
    d=np.gradient(Q,axis=0); d/=np.linalg.norm(d,axis=1)[:,None]+1e-9; R=Q+np.c_[-d[:,1],d[:,0]]*.045; at=lambda P,y:np.c_[P[:,0],np.full(len(P),y),P[:,1]]@W[:3,:3].T+W[:3,3]
    for s,y in((1,-.03),(-1,.03)): grid(g,np.stack([at(Q,y),at(R,y)]),I['white'],smooth=False,rnd=.5,flip=s>0); grid(g,np.stack([at(R,y),at(O,y)]),I['jadepaint'],smooth=False,rnd=.45,flip=s>0)
    grid(g,np.stack([at(Q,-.03),at(Q,.03)]),I['white'],smooth=False,rnd=.4)
def peacebell(h=.80,B=14.9,gate=2.9,name='閣鐘의和平'):
    """square pavilion over a great bell on a railed granite terrace, with stairs between carved cheeks and red gates on three sides"""
    e=B/2; spec=dict(ROOF,w=8.3,d=8.3,nx=3,ny=3,along=(2.2,3.9,2.2),across=(2.2,3.9,2.2),roof='moim',steps=1,col=3.6,over=2.75,front='OOO',back='OOO',side='OOO',orn=0,cr=.27)
    F,N=H.Scene(),H.Scene(); P=crown(F,N,spec,T((0,0,h))); run=1.75; run_=run+.1
    for S,lite in((F,True),(N,False)):
        g=S.g('works'); H.ashlar(g,E4,-e,e,-e,e,-1.2,h-.16,'granite','granite'); box(g,(0,0,h-.08),(B+.20,B+.20,.16),0,I['granite'],.7); quad(g,E4@frame((0,0,h+.004),(1,0,0),(0,0,-1),(0,1,0)),(-e+.4,0,-e+.4),(e-.4,0,-e+.4),(e-.4,0,e-.4),(-e+.4,0,e-.4),'slab')
        c=e-.18; j=gate/2+.17
        for k in range(4):
            W=T(rz=k*np.pi/2); runs=[(-c,-j),(j,c)] if k!=2 else [(-c,c)]
            for a,b in runs:
                p,q=W@[a,-c,h,1],W@[b,-c,h,1]; o=(W[:3,:3]@[0,1,0]); an=k*np.pi/2; L=b-a; n=max(2,int(round(L/.98))); box(g,W[:3,:3]@[(a+b)/2,-c,h+.09]+0,(L-.30,.30,.18),0,I['granite'],.6,T=None) if k%2==0 else box(g,W[:3,:3]@[(a+b)/2,-c,h+.09],(.30,L-.30,.18),0,I['granite'],.6)
                zr=h+.80; (box(g,W[:3,:3]@[(a+b)/2,-c,zr],(L-.30,.25,.20),0,I['granite'],.75) if k%2==0 else box(g,W[:3,:3]@[(a+b)/2,-c,zr],(.25,L-.30,.20),0,I['granite'],.75))
                for i in range(n):
                    x=a+L*(i+.5)/n; w=W@T((x,-c,h+.18))
                    if lite: box(g,w[:3,3]+[0,0,.26],(.34,.34,.5),0,I['granite'],.5)
                    else:
                        lib(S,'lotusstub',lambda m:(lathe(m,[(.13,0),(.20,.05),(.215,.13),(.17,.20),(.075,.235),(.07,.285),(.15,.325),(.215,.39),(.225,.47),(.17,.52)],10,I['granite'],smooth=False,sy=.72,rnd=.6))); S.put('lotusstub',[w])
                for x in(a,b):
                    if k%2 and abs(abs(x)-c)<.01: continue
                    w=(W@[x,-c,h,1])[:3]; box(g,w+[0,0,.52],(.36,.36,1.04),0,I['granite'],.65); lite or lathe(g,[(.20,1.04+h),(.235,1.08+h),(.235,1.14+h),(.13,1.18+h),(.12,1.23+h),(.17,1.28+h),(.205,1.37+h),(.17,1.47+h),(.06,1.54+h),(0,1.55+h)],12,I['granite'],c=(w[0],w[1],0),rnd=.7)
            if k==2: continue
            Q=W@frame((0,-e,0),(0,-1,0),(1,0,0),(0,0,1)); clinic.climb(g,Q,gate,h,run,5); [clinic.cheek(g,Q@T((0,s*(gate/2+.18),0)),h,run_,t=.34,fine=not lite) for s in(-1,1)]
            # red pickets across the head of the stair, a gap where the two leaves meet
            for s in(-1,1):
                x0,x1=.05,gate/2-.02; [box(g,W[:3,:3]@[s*(x0+x1)/2,-c,h+z],((x1-x0,.05,.07) if k%2==0 else (.05,x1-x0,.07)),0,I['orangered'],.5) for z in(.16,.86)]
                for i in range(3 if lite else 8): x=x0+.05+(x1-x0-.1)*i/(2 if lite else 7); w=W[:3,:3]@[s*x,-c-.03,h]; hh=1.05; box(g,w+[0,0,hh/2+.04],(.065,.065,hh),0,I['orangered'],.4)
        for k in range(4):
            for a,b in((-4.15,-1.95),(-1.95,1.95),(1.95,4.15)): nakyang(g,T(rz=k*np.pi/2)@T(((a+b)/2,-4.15,h+3.16)),b-a-.50,.92 if b-a<3 else 1.02,lite)
        # four inner posts on square stones carry the beams the bell hangs from
        for x in(-1.95,1.95):
            for y in(-1.95,1.95): box(g,(x,y,h+.16),(.72,.72,.34),0,I['granite'],.6); box(g,(x,y,h+2.55),(.44,.44,4.5),0,I['red'],.45)
        for s in(-1,1): box(g,(s*1.95,0,h+4.62),(.36,4.7,.44),0,I['green'],.4); box(g,(0,s*1.95,h+4.30),(4.7,.34,.40),0,I['green'],.5)
        box(g,(0,0,h+4.70),(4.3,.46,.46),0,I['greendk'],.5); m=M(); grandbell(m,3.30,lite); g.merge(m,T((0,0,h+.34),rz=np.pi/2)); m=M(); lathe(m,[(1.45,.006),(1.45,.03),(1.38,.05),(1.1,.02)],24 if not lite else 12,I['darkgranite']); g.merge(m,T((0,0,h)))
        L=T((2.55,0,h+1.55)); ropelog(g,L,2.1,.17,lite); [tube(g,[(2.55+x,0,h+1.55),(2.55+x*.6,0,h+4.4)],.022,'canvas',5) for x in(-.63,.63)]; box(g,(2.55,0,h+4.45),(2.4,.16,.16),0,I['green'],.5)
        if not lite:
            for a,b in(((-1.95,-1.95),(1.95,-1.95)),((1.95,1.95),(-1.95,1.95)),((-1.95,1.95),(-1.95,-1.95))): x=np.linspace(0,1,13); tube(g,np.c_[a[0]+(b[0]-a[0])*x,a[1]+(b[1]-a[1])*x,h+.95-.38*np.sin(x*np.pi)],.014,'blackmetal',4)
        board(g,T((0,-4.15-.62,h+4.05)),name,2.55,.66,frame_='maroon',lean=.20)
        box(g,(gate/2+1.1,-e-.9,.85),(.34,.10,1.7),0,I['blackmetal'],.4)
    top=max(float(np.asarray(v).max(0)[2]) for m in N.m.values() for v in m.v if len(v))
    for S,lite in((F,True),(N,False)): lathe(S.g('works'),[(r*.86,top-.55+z*.74) for r,z in((.40,-.25),(.42,.05),(.30,.12),(.36,.30),(.44,.46),(.30,.62),(.20,.68),(.27,.86),(.30,1.02),(.20,1.22),(.10,1.30),(.15,1.42),(.10,1.56),(.02,1.72))],16 if not lite else 8,I['granite'],rnd=.8)
    return F,N,P+[pt('peacebell',0,-1.15,h+1.9),pt('danghong',2.55,-.25,h+1.55),pt('hayeop',-3.9,-e-.02,h+.45),pt('somaetdol',-gate/2-.3,-e-run*.6,.6),pt('hyeonpan',0,-4.95,h+4.05)]
# ---------------------------------------------------------------- the altar towards the north
def carved(g,W,w,h,seed,fine):
    """granite slab with a landscape in low relief inside a plain border: jagged peaks behind one another, clouds, a hall on a rock, terraced fields and water at the foot. W: x across, y into the slab, z up"""
    m='rawgranite'; box(g,(0,.23,h/2),(w,.34,h),0,I[m],.55,T=W); b=.11; [box(g,(s*(w/2-b/2),.01,h/2),(b,.12,h),0,I[m],.6,T=W) for s in(-1,1)]; [box(g,(0,.01,z),(w-2*b,.12,b),0,I[m],.6,T=W) for z in(b/2,h-b/2)]
    if not fine: return
    from scipy.ndimage import gaussian_filter as gf
    r=np.random.default_rng(seed); nx,nz=50,78; X=np.linspace(-w/2+b,w/2-b,nx); Z=np.linspace(b,h-b,nz); D=np.zeros((nz,nx)); dz=Z[1]-Z[0]
    for k,(lo,am) in enumerate(((.82,.10),(.68,.13),(.52,.11),(.37,.08))):   # farthest first; each peak a broken line with folds running down from it
        x=np.linspace(-w/2,w/2,7+k)+r.uniform(-.06,.06,7+k)*w; q=np.interp(X,x,(lo+am*r.uniform(-1,1,7+k))*h)+gf(r.normal(size=nx),1.2)*.035; s=q[None,:]-Z[:,None]; fold=gf(np.abs(np.sin(X*(7+2*k)+r.uniform(0,6)+gf(r.normal(size=(nz,nx)),(7,3))*5.)),(1.2,.7)); f=np.clip(s/.06,0,1); D=np.where(s>0,.010+.008*k+f*(.020*np.exp(-s/.22)+.016*fold*np.exp(-s/.75)),D)
    cx=r.uniform(-.22,.22)*w; z0=h*r.uniform(.30,.46); rock=np.hypot((X[None,:]-cx)/(.24*w),(Z[:,None]-(z0-.14*h))/(.17*h)); D=np.maximum(D,np.where(rock<1,.030+.018*np.sqrt(np.clip(1-rock**2,0,1))+.010*gf(r.normal(size=(nz,nx)),2.)*4,0))
    c2=r.uniform(-.25,.25)*w; z2=h*r.uniform(.72,.84); cl=sum(np.exp(-(((X[None,:]-c2-u*w)/(.10*w))**2+((Z[:,None]-z2)/(.018*h))**2)*1.5) for u in(-.16,-.04,.08,.18)); D+=.012*np.clip(cl,0,1)
    low=Z<.22*h; D[low]=(.018+.010*np.sign(np.sin((Z[low][:,None]+.10*np.sin(X[None,:]*2.4+seed))*42.))+.004*np.sin(X[None,:]*31+seed)*(Z[low][:,None]>.12*h)) if seed%2 else .014+.009*np.sin(Z[low][:,None]*64+np.sin(X[None,:]*8+seed)*1.3)
    D=gf(D,.55); fr=.055   # how far the field lies behind the border
    for x0,x1,za,zb,t in((-.24,.24,.20,.235,.055),(-.20,.20,.235,.27,.050),(-.13,.13,.27,.33,.045),(-.17,-.14,0,.20,.045),(.14,.17,0,.20,.045),(-.06,-.03,0,.20,.045),(.03,.06,0,.20,.045),(-.21,.21,-.04,0,.055)): box(g,(cx+(x0+x1)/2,fr-.035,z0+(za+zb)/2),(x1-x0,t,zb-za),0,I[m],.7,T=W)
    P=np.stack([np.broadcast_to(X,(nz,nx)),fr-D,np.broadcast_to(Z[:,None],(nz,nx))],-1)@W[:3,:3].T+W[:3,3]; grid(g,P,I[m],smooth=False,rnd=.5)
def tripod(g,s,lite):
    """bronze incense burner on three legs with beast faces, two square ears on the rim"""
    lathe(g,[(.02,.34*s),(.30*s,.36*s),(.46*s,.50*s),(.50*s,.66*s),(.43*s,.82*s),(.36*s,.87*s),(.38*s,.91*s),(.52*s,.95*s),(.52*s,.99*s),(.44*s,.99*s),(.40*s,.90*s),(.02,.80*s)],20 if not lite else 10,I['darkbronze'],rnd=.4)
    for k in range(3):
        a=k*2*np.pi/3+np.pi/2; d=np.array([np.cos(a),np.sin(a)]); tube(g,curve([(*(d*.38*s),.52*s),(*(d*.50*s),.34*s),(*(d*.44*s),.16*s),(*(d*.52*s),.0)],7),[.115*s,.105*s,.085*s,.07*s,.065*s,.075*s,.095*s],'darkbronze',8 if not lite else 5)
    for e in(-1,1): [box(g,(e*.47*s,y*.11*s,1.06*s),(.06*s,.05*s,.16*s),0,I['darkbronze'],.4) for y in(-1,1)]; box(g,(e*.47*s,0,1.15*s),(.06*s,.27*s,.05*s),0,I['darkbronze'],.4)
def altar(L=24.6,D=10.6,h=.95,R=8.4,words='望拜壇'):
    """raised paved terrace with broad steps along its whole front; on it an arc of carved slabs, two pylons holding a black slab with three characters, a stone table and an incense burner"""
    def make(S,g,lite):
        yb=D-2.1; H.ashlar(g,E4,-L/2,L/2,0,yb,-1.6,h-.01,'granite','darkgranite'); n=6
        for i,x in enumerate(np.arange(-L/2,L/2-.1,1.23)):
            for j,y in enumerate(np.arange(0,yb-.1,.85)): a=.006 if not lite else 0; g.add(np.array([(x+a,y+a,h),(x+1.23-a,y+a,h),(x+1.23-a,y+.85-a,h),(x+a,y+.85-a,h)]),[[0,1,2,3]],None,I['rawgranite'],.35+.3*((i*7+j*3)%11)/11)
        for i in range(n): z=h*(n-i)/(n+0.); y=-2.1*(i+1)/n; box(g,(0,y+.19,z-h/n/2-.5),(L,.38,h/n+1.0),0,I['granite'],.5+.06*(i%3))
        for s in(-1,1): box(g,(s*(L/2+.17),yb/2-1.0,h/2-.3),(.34,yb+2.2,h+.9),0,I['granite'],.6)
        # stone fence round the back and the ends
        def rail(p,q):
            p,q=np.array(p,float),np.array(q,float); l=np.linalg.norm(q-p); d=(q-p)/l; m=max(1,int(round(l/2.35))); an=np.arctan2(d[1],d[0]); W=T((*p,h),rz=an)
            for i in range(m+1): box(g,(l*i/m,0,.56),(.26,.26,1.12),0,I['granite'],.6,T=W); box(g,(l*i/m,0,1.16),(.34,.34,.09),0,I['granite'],.7,T=W)
            for i in range(m):
                a,b=l*i/m+.13,l*(i+1)/m-.13; box(g,((a+b)/2,0,.93),(b-a,.17,.17),0,I['granite'],.65,T=W); box(g,((a+b)/2,0,.12),(b-a,.17,.15),0,I['granite'],.6,T=W)
                if not lite: [box(g,(a+(b-a)*(j+.5)/7,0,.52),(.13,.12,.66),0,I['granite'],.55,T=W) for j in range(7)]
        rail((-L/2+.2,yb-.2),(L/2-.2,yb-.2)); [rail((s*(L/2-.2),yb-.2),(s*(L/2-.2),yb-3.4)) for s in(-1,1)]
        c=np.array([0,yb-1.35-R]);   # middle of the arc's circle, on the side of the people
        for k,a in enumerate(np.radians([-44.5,-29.5,-14.5,14.5,29.5,44.5])):
            o=np.array([np.sin(a),np.cos(a)]); w=frame((*(c+o*R),h),(o[1],-o[0],0),(*o,0),(0,0,1)); carved(g,w,2.0,3.05,k+5,not lite); box(g,(0,.18,.05),(2.16,.60,.10),0,I['oldgranite'],.4,T=w)
        yp=yb-1.85
        for s in(-1,1):   # pylons: tapering shafts of five blocks, their tops cut to a slant
            z=0.; H_=5.25; w0,w1,d0,d1=.62,.48,1.25,.92; box(g,(s*.80,yp,h+.11),(.80,1.55,.22),0,I['granite'],.5)
            for i in range(5):
                a,b=.22+(H_-.72)*i/5+.004,.22+(H_-.72)*(i+1)/5-.006; q=[(1-t)*np.array([w0,d0])+t*np.array([w1,d1]) for t in(a/H_,b/H_)]; x0=s*.49; V=[]
                for (ww,dd),z in zip(q,(a,b)): V+=[(x0,yp-dd/2,h+z),(x0+s*ww,yp-dd/2,h+z),(x0+s*ww,yp+dd/2,h+z),(x0,yp+dd/2,h+z)]
                if i==4: V[4]=(V[4][0],V[4][1],h+H_); V[7]=(V[7][0],V[7][1],h+H_-.10); V[5]=(*V[5][:2],h+b); V[6]=(*V[6][:2],h+b)
                f=[[0,1,5,4],[1,2,6,5],[2,3,7,6],[3,0,4,7],[4,5,6,7],[3,2,1,0]]; g.add(np.array(V),f if s>0 else [x[::-1] for x in f],None,I['rawgranite'],.35+.1*((i+(s>0))%3))
        box(g,(0,yp,h+2.35),(.98,.50,4.3),0,I['blackmetal'],.5); [board(g,T((0,yp-.262,h+z)),ch,.02,.02,ink='white',frame_='blackmetal',lean=0.,e=.60) for ch,z in zip(words,(3.75,2.85,1.95))]
        for x in(-1.5,1.5): box(g,(x,yp-1.75,h+.06),(.45,1.0,.14),0,I['oldgranite'],.3)
        box(g,(0,yp-1.75,h+.50),(4.1,1.45,.74),0,I['rawgranite'],.35); box(g,(0,yp-1.2,h+.90),(.95,.10,.22),0,I['maroon'],.5)
        m=M(); tripod(m,1.15,lite); g.merge(m,T((-2.7,yp-2.0,h)))
    F,N=both(make); y=D-2.1
    return F,N,[pt('mangbaedan',0,y-2.3,.95+3.0),pt('relief',5.4,y-3.4,.95+1.6),pt('hyangno',-2.7,y-4.4,.95+.8)]
# ---------------------------------------------------------------- the observation hall
RX=(-27.4,-22.6,-17.,-12.8,-6.,21.8); RZ=(12.7,12.05,11.5,10.6,9.15,.45)   # top edge of the ramp's girder, north to south
def slabedge(g,P,z0,z1,side,top,under='wallwhite',rnd=.5):
    """floor plate over the outline P, counter-clockwise, with a sheet-metal edge in lengths of about 2.4 m"""
    P=np.asarray(P,float); n=len(P); t,A=tri(P,[]); up=lambda t:t if np.cross(A[t[1]]-A[t[0]],A[t[2]]-A[t[0]])>0 else t[::-1]; A=np.asarray(A,float); g.add(np.c_[A,np.full(len(A),z1)],[[int(k) for k in up(x)] for x in t],[A[[int(k) for k in up(x)]] for x in t],I[top],rnd); g.add(np.c_[A,np.full(len(A),z0)],[[int(k) for k in up(x)][::-1] for x in t],None,I[under],rnd)
    for i in range(n):
        p,q=P[i],P[(i+1)%n]; L=np.linalg.norm(q-p); m=max(1,int(round(L/2.4)))
        for j in range(m): a,b=p+(q-p)*j/m,p+(q-p)*(j+1)/m; g.add(np.array([(*a,z0),(*b,z0),(*b,z1),(*a,z1)]),[[0,1,2,3]],None,I[side],.42+.05*((i+j)%4))
def screen(g,W,L,z0,z1,U,rows,lite,cut=None,mat='glass',bar_='white',w=.055,d=.09):
    """wall of glass with uprights at U. W: x along the wall, y into the building, z up. cut: function of z, where the leaning end of the wall stands (x), left end; None for an upright one"""
    c=cut or (lambda z:0.); poly(g,W,[(c(z0),z0),(L,z0),(L,z1),(c(z1),z1)],0.,mat); a,b=c(z0),c(z1)
    for x in U:
        if x<min(a,b) or x>L: continue
        zb=z0 if x>=a else z0+(z1-z0)*(x-a)/(b-a); box(g,(x,-d/2,(zb+z1)/2),(w,d,z1-zb),0,I[bar_],.5,T=W)
    for z in rows: box(g,((c(z)+L)/2,-d/2-.005,z),(L-c(z),d+.02,.07 if z not in(z0,z1) else .12),0,I[bar_],.5,T=W)
def handrail(g,p,h=1.08,every=1.5,n=5,lite=False,mat='steel'):
    """railing of thin posts and wires along the points p at floor height"""
    p=np.asarray(p,float)
    for a,b in zip(p[:-1],p[1:]):
        L=np.linalg.norm(b-a); m=max(1,int(round(L/(every*(2 if lite else 1))))); [box(g,a+(b-a)*i/m+[0,0,h/2],(.045,.045,h),0,I[mat],.5) for i in range(m+1)]
        for k in ((1.,) if lite else np.linspace(.2,1.,n)): bar(g,a+[0,0,h*k],b+[0,0,h*k],.045 if k==1 else .018,.045 if k==1 else .018,mat)
def riverhall():
    """observation hall of steel and glass: two glazed storeys whose north end leans out, a set-back storey behind a deep white parapet, and a broad stair that climbs along the whole west side to a platform thrust out over slanting forked columns. x runs from north to south"""
    top=lambda x:np.interp(x,RX,RZ); Y0,Y1=-12.2,-9.7; W0,W1=-9.3,8.8; Z2,ZS=6.72,7.42; lean=lambda z:-3.2-.88*z; XS=25.5
    def make(S,g,lite):
        r=np.random.default_rng(4); glass='smokeglass'
        # plinth, floors behind the glass, the two glazed storeys
        q=[(-3.2,W0-.05),(XS+.1,W0-.05),(XS+.1,W1+.05),(-3.2,W1+.05)]; slabedge(g,q,-1.5,.55,'concrete','slab'); f=frame
        def ups(a,b): 
            x=a; o=[a]
            while x<b-.4: x+=r.choice([.55,1.1,1.1,1.1]); o.append(min(x,b))
            return o
        WW=f((0,W0,0),(1,0,0),(0,1,0),(0,0,1)); WE=f((0,W1,0),(-1,0,0),(0,-1,0),(0,0,1)); U=ups(-9.2,XS)
        screen(g,WW,XS,.55,Z2,U if not lite else U[::3],(.55,2.95,3.62,3.95,Z2),lite,cut=lambda z:lean(z)*1.,mat=glass)
        A=[(lean(.55),.55),(lean(Z2),Z2)]; poly(g,WE,[(-XS,.55),(3.2+.88*.55,.55),(3.2+.88*Z2,Z2),(-XS,Z2)],0.,glass); E=ups(-XS,9.)
        for x in(E if not lite else E[::3]): zb=.55 if x<=3.2+.88*.55 else (x-3.2)/.88; zb<Z2-.1 and box(g,(x,-.045,(zb+Z2)/2),(.055,.09,Z2-zb),0,I['white'],.5,T=WE)
        for z in(.62,3.62,3.95,Z2-.05): box(g,((-XS+3.2+.88*z)/2,-.05,z),(XS+3.2+.88*z,.11,.09),0,I['white'],.5,T=WE)
        for a,b in zip(E[::4],E[1::4]):   # small vents low in the band above the floor
            if not lite and b<6: box(g,((a+b)/2,-.05,4.25),(b-a,.12,.40),0,I['white'],.4,T=WE); box(g,((a+b)/2,-.115,4.25),(b-a-.12,.01,.27),0,I['glass'],.3,T=WE)
        for yy,e in((W0,1),(W1,-1)): bar(g,(lean(.5),yy-e*.06,.5),(lean(Z2),yy-e*.06,Z2),.10,.14,'white')   # the slanting last upright
        LN=np.hypot(Z2-.55,.88*(Z2-.55)); u=np.array([-.88,0,1.]); u/=np.linalg.norm(u); N_=f((lean(.55),0,.55),(0,-1,0),np.cross(u,(0,-1,0))*1.,u)
        poly(g,N_,[(-W1,0),(-W0,0),(-W0,LN),(-W1,LN)],0.,glass); [box(g,(y,0,LN/2),(.055,.14,LN),0,I['white'],.5,T=N_) for y in np.linspace(-W1,-W0,17 if not lite else 6)]; [box(g,(-(W0+W1)/2,0,z),(W1-W0,.14,.07),0,I['white'],.5,T=N_) for z in(0,LN*.36,LN*.5,LN)]
        for y in(-6.5,-1.2,4.2): box(g,(-3.9,y,1.55),(.75,.75,4.6),0,I['concrete'],.4+.05*y%1); box(g,(-5.0,y,3.55),(3.6,.6,.55),0,I['concrete'],.5)   # concrete frame of the porch under it
        box(g,(-4.6,-3.9,1.6),(1.2,2.4,3.5),0,I['concrete'],.6); box(g,(-5.22,-3.9,1.55),(.03,1.5,2.4),0,I['steel'],.5)
        # south wall
        SW=f((XS,0,0),(0,1,0),(-1,0,0),(0,0,1)); poly(g,SW,[(W0,.55),(W1,.55),(W1,Z2),(W0,Z2)],0,'wallwhite'); [screen(g,SW@T((a,-.02,0)),2.4,z,z+1.7,np.linspace(0,2.4,3),(z,z+1.7),lite,mat=glass) for a in(-7.6,-3.0,1.6,5.4) for z in(1.3,4.5)]
        # entrance: broad steps, a dark portal, the restaurant's sign over it
        for i in range(4): box(g,(7.9,W0-.35*(i+.5),(.55-.13*(i+1))/2-.3),(8.4,.36,.55-.13*(i+1)+.6),0,I['darkgranite'],.45+.05*(i%2))
        box(g,(7.7,W0-.05,2.0),(3.9,.30,2.9),0,I['dark'],.3); [box(g,(7.7+e*2.05,W0-.2,2.05),(.28,.5,3.0),0,I['concrete'],.5) for e in(-1,1)]; box(g,(7.7,W0-.35,3.60),(4.6,.75,.42),0,I['plumpanel'],.5); box(g,(7.7,W0-.74,3.60),(2.2,.02,.20),0,I['ledline'],.5)
        for x in(6.6,7.7,8.8): lite or box(g,(x,W0-.22,1.72),(.06,.06,2.35),0,I['steel'],.5)
        box(g,(11.6,W0-.16,5.2),(5.0,.26,3.0),0,I['plumpanel'],.35); box(g,(11.6,W0-.30,5.95),(4.4,.05,1.1),0,I['blackmetal'],.5); lite or write(g,WW@T((11.6,-.33,0)),'임진각',lambda i:((i-1)*.80,5.95,0),.58,'white',t=.13,deep=.02); box(g,(16.2,W0-1.55,.95),(8.6,.10,1.5),0,I['timber'],.4); box(g,(16.2,W0-.8,.18),(8.6,1.5,.75),0,I['timber'],.5)
        for i in range(0 if lite else 3): x=13.4+2.7*i; m=M(); lathe(m,[(1.25,2.45),(.05,3.0)],8,I['roofbrown'],smooth=False,cap=False); lathe(m,[(.03,.5),(.03,2.9)],6,I['steel']); g.merge(m,T((x,W0-.85,0)))
        # plate over the second storey, its edge folded from grey sheet; on it the terrace
        q=[(-9.7,W0-1.0),(XS+1.1,W0-1.0),(XS+1.1,W1+1.1),(-9.7,W1+1.1)]; slabedge(g,q,Z2,ZS,'slatepanel','beigepaint','zincwhite'); handrail(g,[(3.2,W0-.85,ZS),(XS+.95,W0-.85,ZS),(XS+.95,W1+.95,ZS),(-9.,W1+.95,ZS)],lite=lite)
        # third storey: dark wall set back under a deep white parapet, posts and a sheet awning on the garden side
        a,b,c,d=-1.5,24.,-4.2,4.9; F3=f((0,c,0),(1,0,0),(0,1,0),(0,0,1)); G3=f((0,d,0),(-1,0,0),(0,-1,0),(0,0,1));
        box(g,((a+20.6)/2,(c+d)/2,(ZS+10.1)/2),(20.6-a,d-c,10.1-ZS),0,I['plumpanel'],.3); box(g,(22.6,(1.+d)/2,(ZS+10.1)/2),(2.6,d-1.,10.1-ZS),0,I['wallpale'],.4); [box(g,(23.6,y,(ZS+10.1)/2),(.40,.40,10.1-ZS),0,I['wallpale'],.5) for y in(c+.25,)]
        screen(g,F3@T((3.0,-.02,0)),10.2,ZS+.1,9.75,np.linspace(0,10.2,9),(ZS+.1,8.35,9.75),lite,mat=glass); box(g,(1.1,c-.03,8.5),(1.1,.08,2.1),0,I['timber'],.4)
        lite or [extrude(g,np.array([(0,9.95),(-1.05,9.50),(-1.05,9.36),(-1.0,9.36),(-1.0,9.46),(0,9.90)]),w,I['canvas'],T=f((x,c,0),(0,1,0),(-1,0,0),(0,0,1)),rnd=.4+.1*k) for k,(x,w) in enumerate(((4.7,2.9),(7.8,2.9),(10.9,2.9)))]
        q=[(a,c-1.0),(b+.2,c-1.0),(b+.2,d+.15),(a,d+.15)]; slabedge(g,q,10.1,10.6,'wallpale','beigepaint','wallpale')
        for p0,p1 in zip(q,q[1:]+q[:1]): p0,p1=np.array(p0),np.array(p1); m_=(p0+p1)/2; l=np.linalg.norm(p1-p0); an=np.arctan2(*(p1-p0)[::-1]); box(g,(0,.10,.45),(l,.20,.92),0,I['wallpale'],.55,T=T((*m_,10.6),rz=an)); box(g,(0,.10,.93),(l+.06,.28,.06),0,I['steel'],.5,T=T((*m_,10.6),rz=an)); [box(g,(-l/2+(j+.5)*l/max(1,round(l/1.7)),-.03,.18),(.13,.08,.13),0,I['steel'],.5,T=T((*m_,10.6),rz=an)) for j in range(0 if lite else round(l/1.7))]
        handrail(g,[(a+.1,c-.85,11.55),(b,c-.85,11.55),(b,d,11.55),(a+.1,d,11.55),(a+.1,c-.85,11.55)],h=.55,n=3,lite=lite)
        write(g,f((11.2,c-1.0,0),(1,0,0),(0,1,0),(0,0,1)),'임진각',lambda i:((i-1)*2.9,10.92,0),.95,'navy',t=.15,deep=.10)
        for x in np.linspace(a+.2,b-.4,6): box(g,(x,d+3.2,(ZS+10.35)/2),(.20,.20,10.35-ZS),0,I['white'],.5); box(g,(x,d+1.6,10.36),(.14,3.4,.16),0,I['white'],.5)
        box(g,((a+b)/2-.1,d+3.2,10.40),(b-a+.4,.18,.22),0,I['white'],.5); n=2 if lite else 2*int((b-a+.5)/.24); X=np.linspace(a-.3,b+.2,n); X=X if lite else a-.3+np.repeat(np.arange(n//2),2)*.24+np.tile([0,.12],n//2); cz=np.zeros(n) if lite else .022*np.tile([1,1,-1,-1],n//4+1)[:n]; P=np.array([[(x,y,z+k) for x,k in zip(X,cz)] for y,z in((d+.1,10.78),(d+3.55,10.52))]); grid(g,P,I['wallpale'],smooth=False,rnd=.5); grid(g,P-[0,0,.03],I['wallpale'],smooth=False,rnd=.3,flip=True)
        screen(g,G3@T((-11.6,-.02,0)),12.4,ZS+.1,9.75,np.linspace(0,12.4,10),(ZS+.1,9.75),lite,mat='pane'); lathe(g,[(1.7,ZS),(1.7,9.1),(1.55,9.2),(0,9.2)],20 if not lite else 10,I['wallwhite'],c=(20.6,d+1.7,0)); box(g,(17.2,d+.9,ZS+.65),(2.6,1.0,1.3),0,I['sheetgrey'],.5); [box(g,(17.2+e*.62,d+1.41,ZS+.70),(1.1,.02,.95),0,I['dark'],.5) for e in(-1,1)]
        # lift tower of glass and the open lookout room on the roof
        E0,E1,y0,y1=-5.7,-2.3,-4.3,-1.2; [box(g,(x,y,(ZS+12.7)/2),(.12,.12,12.7-ZS),0,I['steel'],.5) for x in(E0,E1) for y in(y0,y1)]; box(g,((E0+E1)/2,(y0+y1)/2,12.7),(E1-E0+.35,y1-y0+.35,.14),0,I['steel'],.6)
        for W_,l in((f((E0,y0,0),(1,0,0),(0,1,0),(0,0,1)),E1-E0),(f((E1,y0,0),(0,1,0),(-1,0,0),(0,0,1)),y1-y0),(f((E1,y1,0),(-1,0,0),(0,-1,0),(0,0,1)),E1-E0),(f((E0,y1,0),(0,-1,0),(1,0,0),(0,0,1)),y1-y0)): screen(g,W_,l,ZS,12.6,np.linspace(0,l,3),(ZS,9.6,11.9,12.6),lite,mat='curtainglass',bar_='steel')
        box(g,(-1.9,0.6,10.5),(.8,9.2,.16),0,I['steel'],.5)
        P0,P1,q0,q1=15.,24.4,-1.6,4.9; box(g,((P0+P1)/2,(q0+q1)/2,14.15),(P1-P0,q1-q0,1.0),0,I['wallpale'],.5); box(g,((P0+P1)/2,(q0+q1)/2,14.70),(P1-P0+.1,q1-q0+.1,.10),0,I['steel'],.5); [box(g,(x,y,12.1),(.45,.45,3.1),0,I['wallpale'],.45) for x in(P0+.4,P1-.4) for y in(q0+.4,q1-.4)]; box(g,(18.0,2.6,12.1),(4.6,4.0,3.1),0,I['roofbrown'],.4); screen(g,f((15.8,.58,0),(1,0,0),(0,1,0),(0,0,1)),4.4,10.7,13.3,np.linspace(0,4.4,5),(10.7,13.3),lite,mat='glass')
        G=f((P1-.3,q1+.06,13.85),(-1,0,0),(0,-1,0),(0,0,1)); sans(g,G@T((2.1,0,0)),'IMJINGAK',.78,.12,'steel'); [tube(g,[(x,y,14.7),(x,y,z)],.03,'steel',5) for x,y,z in((17,1,17.4),(21.4,3,16.2))]
        # the stair: a girder along the outside, treads, the platform at the head of it
        X=np.unique(np.r_[np.array(RX),np.arange(-27,21.8,2.4)]); X=np.sort(X[X>=-27.4]); D=np.interp(X,[-27.4,-25.4,18.5,21.8],[.25,1.5,1.5,.40]); dk=1.5
        for x0,x1,d0,d1 in zip(X[:-1],X[1:],D[:-1],D[1:]):
            A_=[(x0,Y0,top(x0)-d0),(x1,Y0,top(x1)-d1),(x1,Y0,top(x1)),(x0,Y0,top(x0))]; u_=.42+.08*r.random(); g.add(np.array(A_),[[0,1,2,3]],None,I['slatepanel'],u_); g.add(np.array(A_)+[0,.22,0],[[3,2,1,0]],None,I['slatepanel'],u_); g.add(np.array([A_[3],A_[2],(x1,Y0+.22,top(x1)),(x0,Y0+.22,top(x0))]),[[0,1,2,3]],None,I['slatepanel'],.6)
            if x0>=-9.7:
                B_=np.array([(x0,Y0+.2,top(x0)-d0+.05),(x1,Y0+.2,top(x1)-d1+.05),(x1,Y1,top(x1)-d1+.05),(x0,Y1,top(x0)-d0+.05)]); g.add(B_,[[3,2,1,0]],None,I['zincwhite'],.35); C_=[(x0,Y1,top(x0)-d0+.05),(x1,Y1,top(x1)-d1+.05),(x1,Y1,top(x1)-.30),(x0,Y1,top(x0)-.30)]; g.add(np.array(C_),[[3,2,1,0]],None,I['slatepanel'],.45)
        xs=[21.6]; 
        while xs[-1]>-16.2: xs.append(xs[-1]-(.52 if xs[-1]>-6 else .74))
        xs=np.array(xs)[::3 if lite else 1]
        for x0,x1 in zip(xs[1:],xs[:-1]): z=min(top(x0)-.12,12.3); zz=min(top(x1)-.12,12.3); box(g,((x0+x1)/2,(Y0+.2+Y1)/2,z-.12),(x1-x0+.01,Y1-Y0-.2,.24),0,I['stepgrate'],.4+.2*((int(x0*2))%2)); lite or box(g,(x1-.03,(Y0+.2+Y1)/2,z+.004),(.06,Y1-Y0-.3,.012),0,I['yellow'] if int(x0*9)%9==0 else I['steel'],.5)
        rx=np.r_[21.4,8.,-6.,-12.8,-16.2]; handrail(g,[(x,Y0+.12,top(x)) for x in rx],lite=lite); handrail(g,[(x,Y1-.05,top(x)-.12) for x in(21.4,3.4)],lite=lite); handrail(g,[(x,Y1-.05,top(x)-.12) for x in(-1.6,-6.,-12.8,-16.2)],lite=lite)
        # canopy: a plate folded from the girder down to the terrace on the garden side, the level lookout on top
        NE=[(-27.4,Y0),(-28.7,-5.),(-28.3,5.),(-25.2,12.4)]; et=lambda x:np.interp(x,[-25.2,-9.7],[11.9,ZS]); nn=2 if lite else 8; rows=[]
        for t_ in np.linspace(0,1,nn):
            row=[]
            for xn,yn in [(np.interp(v,[p[1] for p in NE],[p[0] for p in NE]),v) for v in np.linspace(Y0,12.4,9)]:
                x=xn+(-9.7-xn)*t_; v=(yn-Y0)/(12.4-Y0); zt=top(max(x,-27.4))*(1-v)+et(x)*v; row.append((x,yn,zt))
            rows.append(row)
        R_=np.array(rows); th=np.interp(np.linspace(0,1,nn),[0,.12,1],[.30,1.15,.75])[:,None]; U_=R_.copy(); U_[...,2]-=th; grid(g,U_,I['sheetgrey'],smooth=False,rnd=.45,flip=False); grid(g,R_-[0,0,.02],I['beigepaint'],smooth=False,rnd=.5,flip=True); grid(g,np.stack([U_[0],R_[0]]),I['slatepanel'],smooth=False,rnd=.5,flip=False); grid(g,np.stack([U_[:,-1],R_[:,-1]]),I['slatepanel'],smooth=False,rnd=.45,flip=False); grid(g,np.stack([U_[-1],R_[-1]]),I['wallwhite'],smooth=False,rnd=.5,flip=True)
        q=[(-26.0,Y0+1.1),(-16.2,Y0+.25),(-16.2,9.2),(-24.6,9.8),(-27.,4.5),(-27.2,-5.)]; slabedge(g,q,10.4,12.32,'slatepanel','beigepaint','zincwhite'); handrail(g,[(*p,12.32) for p in(q[1],q[0],q[5],q[4],q[3],q[2],(-16.2,Y1+.1))],h=1.2,lite=lite)
        for x,y,an in((-25.2,-7.,.2),(-26.4,-2.,0),(-26.2,3.,0),(-24.6,-10.2,.6),(-20.,-11.2,1.5)): m=M(); lathe(m,[(.16,0),(.10,.06),(.06,.12),(.055,1.15)],8,I['blackmetal']); box(m,(0,0,1.32),(.52,.22,.26),0,I['blackmetal'],.5); [lathe(m,[(.05,0),(.05,.02)],6,I['glass'],c=(0,0,1.2)) for _ in(0,)]; g.merge(m,T((x,y,12.32),rz=an))
        quad(g,f((-9.72,0,0),(0,-1,0),(1,0,0),(0,0,1)),(-9.9,0,ZS),(9.7,0,ZS),(9.7,0,9.9),(-9.9,0,7.6),'wallwhite')   # white wall that closes the wedge above the terrace
        # forked columns
        under=lambda x,y:(lambda v:(top(max(x,-27.4))*(1-v)+et(x)*v)-1.0)((y-Y0)/(12.4-Y0)) if x<-9.7 else top(x)-1.35
        for (x,y),tops in (((-20.6,-9.6),((-25.4,-11.3),(-22.6,-10.6))),((-19.4,-8.6),((-19.6,-11.4),(-17.6,-10.4),(-21.2,-10.2))),((-11.6,-9.7),((-16.4,-11.4),(-14.2,-11.))),((-10.4,-10.6),((-11.0,-11.6),(-9.2,-11.2),(-12.8,-11.3))),((-8.6,-11.3),((-7.0,-11.4),(-9.8,-11.6))),((-1.9,-11.3),((-3.5,-11.4),)),((-.7,-11.5),((-.3,-11.5),(-2.4,-11.5),(1.0,-11.4))),((.5,-10.6),((.9,-10.4),)),((4.8,-11.3),((5.8,-11.4),(3.6,-11.4))),((13.4,-11.4),((12.6,-11.5),(14.2,-11.4))),((-20.8,5.6),((-24.2,7.4),(-20.4,9.4))),((-20.,2.4),((-24.6,0.),(-19.,1.5))),((-14.,6.4),((-16.8,8.8),(-12.4,9.6)))):
            for k,(tx,ty) in enumerate(tops):
                b_=np.array([x,y,-.3]); e_=np.array([tx,ty,under(tx,ty)+.12])
                if k: s_=np.array([tops[0][0],tops[0][1],under(*tops[0])]); b_=b_+(s_-b_)*(.42+.07*k)
                tube(g,[b_,(b_+e_)/2,e_],.20 if not k else .13,'tubegrey',12 if not lite else 6)
        # dark box under the platform, signs of pierced sheet, letters on the forecourt
        box(g,(-15.6,0.,2.9),(7.4,7.6,6.4),0,I['slatepanel'],.35); lite or [box(g,(-15.6+x,-3.805,2.9),(.02,.012,6.3),0,I['blackmetal'],.5) for x in(-2.4,0,2.4)]; box(g,(-14.9,-3.83,4.1),(3.0,.05,1.2),0,I['greenglass'],.5); box(g,(-17.9,-3.83,4.3),(.5,.05,1.1),0,I['glass'],.5)
        for x,w,z1 in((-4.2,1.05,8.3),(2.6,1.15,6.1),(4.45,.68,5.5)): box(g,(x,Y0-.28,z1/2+.05),(w,.10,z1-.1),0,I['plumpanel'],.55); [box(g,(x+e*w/2,Y0-.28,z1/2+.05),(.07,.16,z1),0,I['plumpanel'],.2) for e in(-1,1)]
        if not lite:
            for x,w,rows_ in((-4.2,1.05,(4.6,)),(2.6,1.15,(3.4,)),(4.45,.68,(2.9,))): 
                for z in rows_: write(g,f((x,Y0-.335,0),(1,0,0),(0,1,0),(0,0,1)),'임진각',lambda i:((i-1)*.24,z,0),.19,'white',t=.15,deep=.012)
        sans(g,f((-6.2,-15.4,.02),(1,0,0),(0,1,0),(0,0,1)),'IMJINGAK',1.78,.42,'beigepaint',gap=.10); box(g,(0,-15.4,-.02),(12.8,.9,.10),0,I['blackmetal'],.5); [box(g,(12.4+1.25*i,-13.2,.2),(.55,.45,.62),0,I['concrete'],.5) for i in range(9)]
    F,N=both(make); return F,N,[pt('imjingakhall',9.,-10.4,7.1),pt('roofsteps',-24.,-12.3,12.0),pt('forkcolumn',-16.,-11.2,7.2),pt('imjinletters',0,-15.7,1.)]
MAKE={'peacebell':peacebell,'altar':altar,'riverhall':riverhall}
