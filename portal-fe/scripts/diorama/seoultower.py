"""N Seoul Tower on Namsan: round glass base, straight concrete shaft, two drums of observation floors and the red and white aerial mast above them.
Makers follow landmarks.py: local axes front = -Y, x right, z up, metres. The origin is the axis of the tower and z is the height above the zero of the site, so the models of namsantop.py share one frame with it.
Heights and radii were read from an aerial view and a view from the foot, each solved on its own."""
import numpy as np, hanok as H
from kit import *
from parts import I
from masonry import quad,bump
from steam import tube
from museumgrounds import turn
pt=lambda k,x,y,z,n=(0,-1.,0):(k,np.array([x,y,z],float),np.asarray(n,float))
E4=np.eye(4); CLAD,FIN,WHITE,RED,GREEN,STEEL='stonepanel','stonepanel','cleanwhite','postred','frame','tubegrey'
BAYS=48; LOW,UP=11.95,9.27           # radius of the two drums of floors
at=lambda r,a,z:np.array([r*np.cos(np.radians(a)),r*np.sin(np.radians(a)),z]); spin=lambda a:np.radians(a)+np.pi/2     # azimuth a: degrees from x towards y; spin turns a part whose front is -Y to look outward
def bar(g,a,b,w,mat,n=4):
    """straight bar of width w"""
    a,b=np.asarray(a,float),np.asarray(b,float); d=b-a; d=d/np.linalg.norm(d); u=np.cross(d,(0,0,1.) if abs(d[2])<.9 else (1.,0,0)); u/=np.linalg.norm(u); v=np.cross(d,u); t=np.arange(n+1)/n*2*np.pi+np.pi/4; o=(np.cos(t)[:,None]*u+np.sin(t)[:,None]*v)*w*(.7071 if n==4 else .55)
    grid(g,np.stack([a+o,b+o],1),I[mat],smooth=n>5,rnd=.5,flip=True)
def bay(R,bands,wins,fin,lite,pipe=()):
    """one bay of a round curtain wall: clad bands between windows, a flat post and a deep fin at its left edge. wins: (z0,z1,glass)"""
    m=M(); h=R*np.tan(np.pi/BAYS); y=-R
    for z0,z1 in bands:
        n=1 if lite else max(1,round((z1-z0)/.62)); Z=np.linspace(z0,z1,n+1)
        for k,(a,b) in enumerate(zip(Z[:-1],Z[1:])): quad(m,E4,(-h,y,a+(.018 if k else 0)),(h,y,a+(.018 if k else 0)),(h,y,b),(-h,y,b),CLAD,.35+.3*(k%2)); k and not lite and quad(m,E4,(-h,y+.03,a-.01),(h,y+.03,a-.01),(h,y+.03,a+.03),(-h,y+.03,a+.03),'postdark')
    for z0,z1,gl in wins:
        d=.0 if lite else .17; quad(m,E4,(-h,y+d,z0),(h,y+d,z0),(h,y+d,z1),(-h,y+d,z1),gl,.5)
        if lite: continue
        quad(m,E4,(-h,y,z0),(h,y,z0),(h,y+d,z0),(-h,y+d,z0),FIN); quad(m,E4,(-h,y+d,z1),(h,y+d,z1),(h,y,z1),(-h,y,z1),'postdark')
        for s in(-1,1): bump(m,E4,s*(h-.24)-.035,s*(h-.24)+.035,z0,z1,.05,'postdark',y+d,cap=False)
        bump(m,E4,-h,h,z0,z0+.06,.05,'postdark',y+d); bump(m,E4,-h,h,z1-.06,z1,.05,'postdark',y+d)
    a,b=fin; w=.17; bump(m,E4,-h-w,-h+w,a,b,.07,CLAD,y)
    if lite: bump(m,E4,-h-.05,-h+.09,a,b,.17,FIN,y)
    else: bump(m,E4,-h-.045,-h+.085,a-.15,b+.1,.19,FIN,y); bump(m,E4,-h-.10,-h-.05,a,b,.09,'postdark',y,cap=False); [tube(m,[(-h*1.04,y-.27,z),(h*1.04,y-.27,z)],.032,STEEL,5,cap=False) for z in pipe]
    return m
def lamp():
    m=M(); box(m,(0,-.28,0),(.42,.46,.20),0,I['postdark'],rnd=.5); box(m,(0,-.28,.12),(.46,.50,.05),0,I['cleanwhite'],rnd=.5); box(m,(0,-.02,-.05),(.16,.16,.2),0,I['postdark'],rnd=.5); return m
def dish(r=.62,mat='cleanwhite'):
    """drum-shaped relay aerial that looks along -Y, on its bracket"""
    m=M(); a=np.linspace(0,2*np.pi,15); P=[(0,-.52*r),(r*.94,-.46*r),(r,-.40*r),(r,.28*r),(r*.55,.62*r),(.10,.74*r)]; grid(m,np.array([[(q*np.cos(t),y,q*np.sin(t)) for q,y in P] for t in a]),I[mat],smooth=True,rnd=.5,flip=False)
    tube(m,[(0,r*.7,-r*1.5),(0,r*.7,r*.5)],.06,STEEL,6); tube(m,[(0,.2*r,0),(0,r*.75,0)],.07,STEEL,6); return m
def cage(h,w=1.75,d=.95,step=1.05):
    """climbing frame that hangs on the wall for the window cleaners: four posts, cross bars and a zigzag; its back at y=0"""
    m=M()
    for x in(-w/2,w/2):
        for y in(0,-d): tube(m,[(x,y,0),(x,y,h)],.045,STEEL,5)
    n=int(h/step)
    for i in range(n+1):
        z=h*i/n; [tube(m,[(-w/2,y,z),(w/2,y,z)],.03,STEEL,4,cap=False) for y in(0,-d)]; [tube(m,[(x,0,z),(x,-d,z)],.03,STEEL,4,cap=False) for x in(-w/2,w/2)]
        if i==n: break
        u=h*(i+1)/n; s=1 if i%2 else -1; tube(m,[(-s*w/2,-d,z),(s*w/2,-d,u)],.026,STEEL,4,cap=False)
        for x in(-w/2,w/2): tube(m,[(x,0 if i%2 else -d,z),(x,-d if i%2 else 0,u)],.026,STEEL,4,cap=False)
        i%3==1 and box(m,(0,-d/2,z),(w,d,.04),0,I['stepgrate'],rnd=.5)
    return m
def baluster(R,h,n,lite):
    """one bay of a round hand rail"""
    m=M(); w=R*np.tan(np.pi/n); tube(m,[(-w,-R,0),(-w,-R,h)],.045,'cleanwhite',5)
    for z in((h,) if lite else (h,h*.66,h*.33)): tube(m,[(-w*1.01,-R,z),(w*1.01,-R,z)],.045 if z==h else .028,'cleanwhite',5,cap=False)
    return m
def fan(S,name,n,a0=0.,a1=360.,skip=None,z=0.):
    for i in range(n):
        a=a0+(a1-a0)*(i+.5)/n
        if skip is None or not skip(a%360): S.put(name,T((0,0,z),rz=spin(a)))
# ---------------------------------------------------------------- shaft and floors
def _shaft(g,lite):
    R=np.random.default_rng(5); r=lambda z:np.interp(z,(20,55,92,99),(4.32,4.20,4.10,4.10)); Z=np.linspace(21.,98.3,9 if lite else 65); n=24 if lite else 44
    turn(g,[(r(z),z) for z in Z[::1 if lite else 8]],n,WHITE,rnd=.5)
    for z in(() if lite else Z[1:-1]): turn(g,[(r(z)+.008,z-.022),(r(z)+.008,z+.022)],n,'sheetgrey',rnd=float(R.uniform(.35,.65)))      # joints between the lifts of concrete
    turn(g,[(4.1,98.3),(4.14,99.),(4.84,100.45),(4.88,100.85),(4.6,100.9)],n,WHITE)
def _under(g,lite):
    """open steel cone below the lowest floor: dark inside, with its ribs and rings showing"""
    f=lambda r:np.interp(r,(4.8,12.1),(100.85,102.95)); n=24 if lite else BAYS
    a=np.linspace(0,2*np.pi,n+1); rr=[4.7,8.4,12.1]; grid(g,np.array([[(r*np.cos(t),r*np.sin(t),f(r)+.30) for r in rr] for t in a]),I['blackmetal'],smooth=False,rnd=.5,flip=False)
    if lite: return
    for i in range(BAYS):
        t=2*np.pi*(i+.5)/BAYS; c,s=np.cos(t),np.sin(t); A=np.array([c*(4.9 if i%2==0 else 6.6),s*(4.9 if i%2==0 else 6.6),0]); B=np.array([c*12.0,s*12.0,0]); A[2]=f(np.hypot(*A[:2])); B[2]=f(12.); bar(g,A,B,.10 if i%2 else .13,'brownsteel',4)
    for r in(5.8,7.0,8.2,9.4,10.6,11.8):
        P=[(r*np.cos(t),r*np.sin(t),f(r)+.02) for t in np.linspace(0,2*np.pi,BAYS//(2 if r<7.5 else 1)+1)]; [bar(g,p,q,.08,'brownsteel',4) for p,q in zip(P[:-1],P[1:])]
def _floors(S,g,lite):
    LB=[(102.9,104.4),(106.2,107.4),(109.2,111.2),(113.2,114.55)]; UB=[(113.5,119.0),(120.7,122.2)]; W=[(104.4,106.2),(107.4,109.2),(111.2,113.2)]; U=[(119.0,120.7),(122.2,124.0)]
    for nm,gl in(('a',('smokeglass','coatedglass','coatedglass')),('b',('mintpaint','duskglass','coatedglass')),('c',('coatedglass','coatedglass','duskglass'))): S.lib['towerbay'+nm]=('m',bay(LOW,LB,[(*w,q) for w,q in zip(W,gl)],(102.9,114.55),lite,(103.45,103.95)))
    for nm,gl in(('a',('smokeglass','coatedglass')),('b',('coatedglass','mintpaint'))): S.lib['towertop'+nm]=('m',bay(UP,UB,[(*w,q) for w,q in zip(U,gl)],(113.5,123.9),lite))
    for i in range(BAYS):
        a=360*(i+.5)/BAYS; S.put('towerbay'+('b' if 150<a<296 else 'ac'[i%5==2]),T(rz=spin(a))); S.put('towertop'+('b' if 20<a<58 and i%8!=5 or 205<a<250 else 'a'),T(rz=spin(a)))
    k=32 if lite else 96
    turn(g,[(12.02,102.85),(12.14,102.9),(12.14,103.08),(11.9,103.1)],k,FIN); turn(g,[(11.98,114.5),(12.06,114.55),(12.06,114.78),(11.55,114.78),(11.55,114.2)],k,WHITE); turn(g,[(11.6,114.22),(9.2,114.22)],k//2,'seamgrey')
    for i in range(24):       # beams across the open roof of the lower drum
        a=15*i+4; d=at(1,a,0); p,q=d*9.3+[0,0,114.5],d*11.6+[0,0,114.5]; bar(g,p,q,.17,WHITE,4)
    # roof of the upper drum: dark eave, pale rim in two steps, green floor behind a glass rail
    turn(g,[(9.1,123.98),(9.9,123.5),(10.12,123.36)],k,'brownsteel'); turn(g,[(10.1,123.34),(10.34,123.42),(10.36,123.78),(10.22,123.82),(10.22,123.92),(10.35,123.96),(10.35,124.25),(9.95,124.27),(9.95,124.08)],k,WHITE); turn(g,[(9.97,124.1),(6.2,124.1)],k//2,GREEN)
    turn(g,[(6.9,124.1),(6.9,124.62),(6.6,124.66)],k//2,'cleanwhite'); turn(g,[(6.6,124.6),(6.25,124.6)],k//2,'postdark'); turn(g,[(6.25,124.1),(6.25,127.2),(7.5,127.45),(7.8,127.62),(7.8,128.02),(7.62,128.04)],k//2,'cleanwhite'); turn(g,[(7.64,128.0),(5.4,128.0)],k//2,GREEN)
    turn(g,[(5.5,128.0),(5.5,133.2),(5.72,133.3),(5.72,133.62),(5.5,133.64),(5.5,133.0)],k//2,'cleanwhite'); turn(g,[(5.52,133.04),(.1,133.04)],k//2,GREEN)
    S.lib['towerrail']=('m',baluster(7.7,1.15,48,lite)); fan(S,'towerrail',48,z=128.02); S.lib['crownrail']=('m',baluster(5.6,1.05,24,lite)); fan(S,'crownrail',24,z=133.62)
    if lite: return
    for a in np.arange(BAYS)*7.5: p=at(9.62,a,0); q=at(9.62,a+7.5,0); g.add(np.array([(*p[:2],124.1),(*q[:2],124.1),(*q[:2],124.95),(*p[:2],124.95)]),[[0,1,2,3],[3,2,1,0]],None,I['clearpane'],.5); tube(g,[p+[0,0,124.1],p+[0,0,125.05]],.03,STEEL,4); tube(g,[p+[0,0,125.05],q+[0,0,125.05]],.035,STEEL,4,cap=False)
    S.lib['towerlamp']=('m',lamp())
    for a in range(0,360,60):
        for d in(-3.75,3.75):
            for z in(106.55,109.6,113.6): S.put('towerlamp',T((*at(LOW+.02,a+22+d,0)[:2],z),rz=spin(a+22+d)))
            for z in(121.05,): S.put('towerlamp',T((*at(UP+.02,a+30+d,0)[:2],z),rz=spin(a+30+d)))
    for a in range(0,360,45):       # round lights and a door in the white drum
        W=T(rz=spin(a+12)); m=M(); A=np.linspace(0,2*np.pi,13)[:-1]; P=np.array([(.34*np.cos(t),-5.53,.34*np.sin(t)+130.4) for t in A]); g.add(P@W[:3,:3].T,[list(range(12))],None,I['postdark'],.5)
    bump(g,T(rz=spin(40)),-.45,.45,128.05,130.2,.06,'metal',-5.5)
    R=np.random.default_rng(11); S.lib['relaydish']=('m',dish()); S.lib['relaydishs']=('m',dish(.42))
    for a,r,z,k_ in((84,7.9,130.1,'s'),(97,7.9,129.5,''),(108,7.8,131.0,''),(-14,8.0,129.6,''),(-24,7.9,130.4,'s'),(-36,7.9,129.4,''),(30,9.0,125.3,''),(62,9.0,125.2,''),(128,8.9,125.3,''),(-48,9.,125.3,''),(-95,9.,125.3,''),(200,7.9,129.6,''),(215,7.9,130.5,''),(240,9.,125.3,''),(275,7.9,129.8,'s'),(165,9.,125.3,''),(-70,12.0,115.9,''),(104,12.1,116.,''),(112,12.0,115.5,'s'),(180,12.,115.8,''),(245,12.,115.8,''),(300,12.,115.6,'s')): S.put('relaydish'+k_,T((*at(r,a,0)[:2],z),rz=spin(a+R.uniform(-14,14))))
    for i in range(34):       # cabinets and air units between the beams
        a=R.uniform(0,360); r=R.uniform(10.,11.0); w,d,h=R.uniform(.7,1.25),R.uniform(.55,.8),R.uniform(.7,1.3); box(g,(0,-r,114.22+h/2),(w,d,h),0,I[('cleanwhite','sheetgrey','beigepaint')[i%3]],T=T(rz=spin(a)),rnd=.5); i%2 and box(g,(0,-r-d/2-.02,114.22+h*.55),(w*.7,.04,h*.6),0,I['seamgrey'],T=T(rz=spin(a)),rnd=.5)
    for i in range(10): a=36*i+12; box(g,(0,-R.uniform(7.9,8.7),124.1+.4),(R.uniform(.5,1.1),.6,.8),0,I[('tubegrey','cleanwhite','blackmetal')[i%3]],T=T(rz=spin(a)),rnd=.5)
    S.lib['climbframe']=('m',cage(12.6)); S.lib['climbframes']=('m',cage(9.9)); S.put('climbframe',T((*at(LOW+.38,72,0)[:2],102.6),rz=spin(72))); S.put('climbframes',T((*at(UP+.38,-11,0)[:2],114.),rz=spin(-11)))
# ---------------------------------------------------------------- aerial mast
def section(g,z0,z1,h0,h1,leg,mat,lite,step=1.5,ties=True,n=6):
    """square lattice that narrows from half width h0 to h1"""
    k=max(1,round((z1-z0)/step)); Z=np.linspace(z0,z1,k+1); h=np.linspace(h0,h1,k+1); Q=[(-1,-1),(1,-1),(1,1),(-1,1)]; P=lambda i,j:np.array([Q[j%4][0]*h[i],Q[j%4][1]*h[i],Z[i]])
    for j in range(4):
        tube(g,[P(0,j),P(k,j)],leg,mat,5 if lite else n)
        for i in range(k+1):
            if i%(3 if lite else 1)==0: bar(g,P(i,j),P(i,j+1),leg*.95,mat,3)
        for i in range(k if ties else 0):
            if lite and i%2: continue
            bar(g,P(i,j+i%2),P(i+1,j+1-i%2),leg*.8,mat,3)
def stage(g,z,r,mat,lite,rail=True,r0=.5):
    """round platform with a kerb and a rail"""
    n=12 if lite else 24; turn(g,[(r0,z-.34),(r*.92,z-.16),(r,z-.05),(r,z+.12),(r0,z+.12)],n,mat)
    if lite or not rail: return
    A=np.linspace(0,2*np.pi,13); P=[np.array([r*.96*np.cos(t),r*.96*np.sin(t),z]) for t in A]
    for p,q in zip(P[:-1],P[1:]): bar(g,p,p+[0,0,.95],.06,mat,4); [bar(g,p+[0,0,h],q+[0,0,h],.055,mat,4) for h in(.5,.95)]
def ladder(h,w,step=.62):
    """pair of posts with rungs that stand out from a face of the mast: a stack of broadcasting dipoles"""
    m=M(); [tube(m,[(s*w/2,-.42,0),(s*w/2,-.42,h)],.065,'cleanwhite',5) for s in(-1,1)]; n=int(h/step)
    for i in range(n+1):
        z=h*i/n; tube(m,[(-w/2-.34,-.44,z),(w/2+.34,-.44,z)],.05,'cleanwhite',4); i%3==0 and [tube(m,[(s*w/2,-.42,z),(s*w/2*.8,.1,z)],.04,'cleanwhite',4,cap=False) for s in(-1,1)]
    return m
def patch(w=.62,h=.92):
    """flat panel aerial with its crossed rods"""
    m=M(); box(m,(0,-.20,0),(w,.10,h),0,I['sheetgrey'],rnd=.5); box(m,(0,-.06,0),(.12,.24,.12),0,I['seamgrey'],rnd=.5); [tube(m,[(-w*.42,-.42,z),(w*.42,-.42,z)],.028,'cleanwhite',4) for z in(-h*.25,h*.25)]; return m
def yagi(l=4.4):
    """twin boom that reaches out from the mast along -Y"""
    m=M(); [tube(m,[(x,0,0),(x,-l,.0)],.07,RED,5) for x in(-.26,.26)]; [tube(m,[(-.30,-y,0),(.30,-y,0)],.045,RED,4) for y in np.arange(.5,l,.75)]; tube(m,[(0,-l,-.9),(0,-l,.9)],.05,RED,4); tube(m,[(0,0,1.7),(0,-l*.7,0)],.04,RED,4); return m
def _mast(S,g,lite):
    L=lite; S.lib.setdefault('mastladder',('m',ladder(12.4,1.7,.62 if not L else 1.55))); S.lib.setdefault('mastpatch',('m',patch()))
    section(g,133.0,145.5,3.45,2.35,.27,RED,L,1.56); stage(g,139.2,3.9,RED,L); bar(g,(0,0,133),(0,0,145.5),.9,RED,6)
    section(g,145.5,158.9,2.2,2.05,.17,'cleanwhite',L,1.34); bar(g,(0,0,145.5),(0,0,159),1.1,'cleanwhite',6)
    for k in range(4): S.put('mastladder',T((*at(2.1,90*k,0)[:2],145.9),rz=spin(90*k)))
    turn(g,[(.6,158.55),(3.1,158.8),(3.4,159.05),(3.4,159.35),(.6,159.35)],14 if L else 28,RED); L or stage(g,159.3,3.38,RED,L)
    section(g,159.3,167.1,1.5,1.42,.16,RED,L,1.3); bar(g,(0,0,159),(0,0,167),.8,RED,6)
    section(g,167.1,177.0,1.42,1.36,.13,'cleanwhite',L,1.24); bar(g,(0,0,167),(0,0,177),.8,'cleanwhite',6)
    for k in range(4): S.put('mastladder',T((*at(1.4,90*k,0)[:2],167.4),rz=spin(90*k),s=(.68,.8,.74)))
    turn(g,[(.5,176.6),(2.5,176.9),(2.75,177.2),(2.75,177.5),(.5,177.5)],14 if L else 28,RED); L or stage(g,177.45,2.74,RED,L)
    section(g,177.4,183.6,.84,.80,.12,RED,L,1.03); section(g,183.6,190.7,.80,.78,.11,'cleanwhite',L,1.01); stage(g,191.,1.78,RED,L); section(g,191.,199.5,.84,.80,.12,RED,L,1.06); section(g,199.5,206.8,.80,.80,.10,'sheetgrey',L,1.04); bar(g,(0,0,177.4),(0,0,207),.5,'cleanwhite',6)
    turn(g,[(1.0,206.5),(1.3,206.7),(1.36,207.0),(1.36,208.2),(1.1,208.3),(.2,208.35)],10 if L else 18,'cleanwhite')
    section(g,208.3,219.,.44,.36,.075,RED,L,.9); bar(g,(0,0,208),(0,0,219.3),.16,RED,5); bar(g,(0,0,219.),(0,0,220.3),.06,RED,4)
    if L: return
    for z0,z1,r,st,mat_ in((178.2,183.,.95,1.02,0),(184.1,190.2,.92,1.02,0),(192.4,199.,.95,1.02,0),(199.9,206.3,.94,.98,0)):
        for z in np.arange(z0,z1,st):
            for k in range(4): S.put('mastpatch',T((*at(r,90*k,0)[:2],z+.4),rz=spin(90*k)))
    for z in np.arange(134.5,145,1.9):
        for k in range(4): S.put('mastpatch',T((*at(3.1-(z-134)*.07,90*k,0)[:2],z+.4),rz=spin(90*k),s=1.2))
    S.lib['mastyagi']=('m',yagi())
    for a,z in((18,143.),(52,140.6),(95,142.4),(140,143.6),(176,141.),(222,142.8),(262,140.4),(305,143.4),(338,137.6),(118,137.4),(205,137.2),(70,136.6)): S.put('mastyagi',T((*at(2.6,a,0)[:2],z),rz=spin(a)))
    for i,z in enumerate(np.arange(209.,218.6,.62)):
        for k in range(4): t=90*k+45*(i%2); bar(g,at(.35,t,z),at(.98,t,z),.05,RED,3)
    P=[at(1.95,a,207.6) for a in range(0,361,60)]; [bar(g,p,q,.07,'tealpaint',4) for p,q in zip(P[:-1],P[1:])]; [bar(g,p+[0,0,2.0],q+[0,0,2.0],.07,'tealpaint',4) for p,q in zip(P[:-1],P[1:])]; [(bar(g,p,p+[0,0,2.0],.07,'tealpaint',4),bar(g,p,at(.5,60*i,208.4),.05,'tealpaint',3)) for i,p in enumerate(P[:-1])]
# ---------------------------------------------------------------- round base of glass
FLOOR,TOP,RIM=14.2,21.35,12.62
def basebay(lite,hatch=False):
    """one bay of the glass drum at the foot: tall panes, a slim transom, small panes under the roof"""
    n=52; m=M(); h=RIM*np.tan(np.pi/n); y=-RIM; Z=(14.55,17.1,19.55,20.35,21.35)
    for k,(a,b) in enumerate(zip(Z[:-1],Z[1:])): quad(m,E4,(-h,y,a),(h,y,a),(h,y,b),(-h,y,b),'coatedglass' if hatch and k==0 else 'crownglass' if k!=2 else 'paleaqua',.5)
    if not lite:
        bump(m,E4,-h-.045,-h+.045,14.5,21.35,.14,STEEL,y,cap=False); [bump(m,E4,-h,h,z-.035,z+.035,.09,STEEL,y) for z in Z[1:-1]]; bump(m,E4,-.02,.02,14.55,19.55,.05,STEEL,y,cap=False)
        if hatch: quad(m,E4,(-h,y-.02,15.5),(h,y-.02,15.5),(h,y-.02,16.35),(-h,y-.02,16.35),'blackmetal')
    return m
def _base(S,g,lite):
    k=32 if lite else 104; n=52
    for nm,f in(('a',False),('b',True)): S.lib['drumbay'+nm]=('m',basebay(lite,f))
    for i in range(n): a=360*(i+.5)/n; S.put('drumbay'+('b' if 12<a<72 else 'a'),T(rz=spin(a)))
    turn(g,[(12.9,13.9),(12.95,14.45),(12.7,14.6),(12.5,14.6)],k,WHITE); turn(g,[(12.62,21.3),(12.82,21.42),(12.86,22.3),(12.46,22.34),(12.46,21.55)],k,WHITE); turn(g,[(12.5,21.6),(4.1,21.6)],k//2,GREEN)
    turn(g,[(4.9,21.6),(4.9,22.1),(4.25,22.15)],32,WHITE)
    R=np.random.default_rng(3)
    for p,w,d,h,a,mat in(((9.6,3.2),3.9,1.5,1.7,64,'cleanwhite'),((9.2,-5.2),2.3,1.2,1.1,70,'cleanwhite'),((-4.9,6.6),2.4,1.5,1.5,-35,'cleanwhite'),((7.6,8.),1.5,1.,1.,-30,'sheetgrey'),((3.4,10.2),1.9,1.1,1.1,-15,'cleanwhite'),((1.,-9.2),3.2,1.6,1.9,5,'cleanwhite'),((-8.,-4.),2.6,1.7,1.5,60,'cleanwhite'),((-7.,-8.4),1.6,1.,1.2,40,'sheetgrey'),((-10.2,1.6),1.5,1.2,1.1,85,'cleanwhite')):
        W=T((*p,21.6),rz=np.radians(a)); box(g,(0,0,h/2),(w,d,h),0,I[mat],T=W,rnd=.5)
        if not lite: box(g,(0,0,h+.06),(w*.5,d*.6,.12),0,I['seamgrey'],T=W,rnd=.5); [box(g,(x*w*.25,-d/2-.02,h*.5),(w*.4,.04,h*.7),0,I['seamgrey'],T=W,rnd=.5) for x in(-1,1)]
    Q=[(2.6,6.0),(.2,6.8),(-2.6,6.6),(-5.2,4.6),(-6.2,1.5),(-6.2,-1.6),(-5.,-4.2)]         # low white screen round the plant behind the shaft
    for p,q in zip(Q[:-1],Q[1:]): d=np.subtract(q,p); L=np.hypot(*d); box(g,(L/2,0,.75),(L+.1,.16,1.5),0,I['cleanwhite'],T=T((*p,21.6),rz=np.arctan2(d[1],d[0])),rnd=.5)
    if not lite:
        for i in range(13): a=R.uniform(0,360); r=R.uniform(7.4,11.4); box(g,(r*np.cos(a),r*np.sin(a),21.6+.3),(.6,.6,.6),0,I[('sheetgrey','postgreen','cleanwhite')[i%3]],rnd=.5)
        for a in(30,38,46): p=at(5.2,a,21.68); q=at(12.3,a+6,21.68); bar(g,p,q,.13,'cleanwhite',4)
def _tower(lite):
    S=H.Scene(); g=S.g('t'); _shaft(g,lite); _under(g,lite); _floors(S,g,lite); _mast(S,S.g('m'),lite); _base(S,S.g('b'),lite); return S
def tower(): return _tower(True),_tower(False),[pt('towerdeck',*at(12.3,-62,108.3),at(1,-62,0)),pt('towermast',*at(3.6,-62,152.),at(1,-62,0)),pt('towershaft',*at(4.4,-62,62.),at(1,-62,0)),pt('towerfoot',*at(12.9,-62,18.6),at(1,-62,0))]
MAKE={'seoultower':tower}
