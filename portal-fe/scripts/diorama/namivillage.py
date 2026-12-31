"""Buildings and structures of Nami island: the low houses of the village, the general's tomb, the ferries at the wharf and the lotus pond with its arched bridge.
Places come from the map and the aerial view, the tomb, ferry, bridge and open pavilion from photographs. Heights and the walls of most houses are estimates.
Makers return (far, near, parts)."""
import numpy as np, hanok as H
from kit import *
from parts import I
from masonry import poly,quad,bump,wall,hole,frame_y,pt
from prison import windows,tiles
from pithouse import seams,hipped,barrel,eaves
from cheongnam import rod
UP=np.array([0,0,1.])
def cloth(m,p,w,h,mat,ph=0.,fine=True):
    """plain flag flying to +x from the point p, with a slow wave"""
    n=6 if fine else 2; X=np.linspace(0,w,n+1); P=np.array([[(p[0]+x*.97,p[1]+.12*w*np.sin(x/w*4.2+ph)*(x/w)**.7,p[2]+z-.10*w*(x/w)**1.6) for z in(0,h)] for x in X]); grid(m,P,I[mat],smooth=True); grid(m,P,I[mat],smooth=True,flip=True)
def leaf(g,W,x,z0,w,h,lite,mat='timber'):
    """door with a glazed upper half in a timber frame"""
    poly(g,W,[(x-w/2,z0),(x+w/2,z0),(x+w/2,z0+h),(x-w/2,z0+h)],.12,'glass'); f=.09
    for a,b,c,d in((x-w/2,x-w/2+f,z0,z0+h),(x+w/2-f,x+w/2,z0,z0+h),(x-w/2,x+w/2,z0+h-f,z0+h),(x-w/2,x+w/2,z0,z0+.55))+(((x-.05,x+.05,z0,z0+h),) if w>1.2 else ()): bump(g,W,a,b,c,d,.07,mat,.12)
def pitch(m,x0,x1,hy,z,k,over,mat,lite,edge='timber'):
    """two slopes of sheet metal, the ridge along x"""
    e=hy+over; ze=z-k*over; zr=z+k*hy; a,b=x0-over,x1+over
    seams(m,(a,-e,ze),(b,-e,ze),(b,0,zr),(a,0,zr),lite,mat); seams(m,(b,e,ze),(a,e,ze),(a,0,zr),(b,0,zr),lite,mat); t=.13
    m.add([(a,-e,ze-t),(b,-e,ze-t),(b,0,zr-t),(a,0,zr-t)][::-1],[[0,1,2,3]],None,I['timber'],.4); m.add([(b,e,ze-t),(a,e,ze-t),(a,0,zr-t),(b,0,zr-t)][::-1],[[0,1,2,3]],None,I['timber'],.4)
    for p,q in(((a,-e,ze),(b,-e,ze)),((b,e,ze),(a,e,ze)),((b,-e,ze),(b,0,zr)),((b,0,zr),(b,e,ze)),((a,e,ze),(a,0,zr)),((a,0,zr),(a,-e,ze))): p,q=np.array(p),np.array(q); m.add([p-UP*(t+.05),q-UP*(t+.05),q+UP*.03,p+UP*.03],[[0,1,2,3]],None,I[edge],.5)
    box(m,((a+b)/2,0,zr+.03),(b-a,.34,.07),0,I[mat],.5)
def house(S,g,lite,at,a,w,d,e=3.,k=.42,roof='x',mat='seamgrey',body='cleanwall',n=(5,2,5,2),door=(0,),over=.75,foot=.35,win=(1.25,1.25,.85),rows=1,sash='timber',porch=0.,gable=None,chimney=0,ribs=0.,seed=0):
    """one house in its own frame, turned by a degrees. n: windows on the front, right, back and left; door: the sides with a door in the middle; porch: depth of a lean-to on posts along the front"""
    B=T((at[0],at[1],at[2] if len(at)>2 else 0.),rz=np.radians(a)); hx,hy=w/2,d/2; ww,wh,sill=win; step=(e-foot)/rows
    for i,(p,o,L) in enumerate((((-hx,-hy),(0,-1),w),((hx,-hy),(1,0),d),((hx,hy),(0,1),w),((-hx,hy),(-1,0),d))):
        W=B@frame_y(p,o); bump(g,W,-.05,L+.05,-3.,foot,.05,'granite')
        for r in range(rows):
            z0=foot-.02+step*r; O=[]; D=[]; m_=n[i]
            for j in range(m_):
                x=L*(j+.5)/m_
                if r==0 and i in door and j==m_//2: h=hole(x,z0+.03,min(1.7,L/m_-.3),z0+2.3); D.append(h)
                else: h=hole(x,z0+sill,min(ww,L/m_-.35),min(z0+sill+wh,z0+step-.25))
                O.append(h)
            wall(g,W,0,L,z0,z0+step,O,body,.16)
            q=[o for o in O if o not in D]; q and windows(S,g,W,q,lite,'sash',2,.08,sash,False)
            for o in D: leaf(g,W,o['x'],o['s'],o['w'],o['t']-o['s'],lite,sash)
            if not lite:
                for o in q: bump(g,W,o['x']-o['w']/2-.08,o['x']+o['w']/2+.08,o['s']-.09,o['s'],.09,'timber' if sash=='timber' else 'white')
        if ribs and not lite:   # standing seams of sheet cladding between the windows
            for x in np.arange(ribs/2,L,ribs):
                cut=[foot]+sorted(z for o in O if o['x']-o['w']/2-.05<x<o['x']+o['w']/2+.05 for z in(o['s'],o['t']))+[e]; [bump(g,W,x-.035,x+.035,p_,q_,.06,body) for p_,q_ in zip(cut[::2],cut[1::2]) if q_>p_]
        if roof=='x' and i in(1,3): poly(g,W,[(0,e),(L,e),(L/2,e+k*hy)],.01,gable or body)
        if rows>1: bump(g,W,-.03,L+.03,foot+step-.12,foot+step+.05,.06,'concrete')
    m=M(); rise=k*min(hx,hy)
    if roof=='x':
        if mat in('claytile','darktile'): tiles(m,-hx-over,hx+over,hy,e+.06,k,over,mat,lite)
        else: pitch(m,-hx,hx,hy,e+.10,k,over,mat,lite)
    elif roof=='hip':
        r=(-hx+hy,hx-hy,0) if hx>=hy else None
        if r: hipped(m,-hx,hx,-hy,hy,e-.12,e+rise+.15,lite or mat=='claytile',over,.24,r,mat)
        else: q=M(); hipped(q,-hy,hy,-hx,hx,e-.12,e+rise+.15,lite or mat=='claytile',over,.24,(-hy+hx,hy-hx,0),mat); m.merge(q,T(rz=np.pi/2))
        if mat=='claytile':
            u=max(hx,hy)-min(hx,hy); R=[(-u,0,e+rise+.17),(u,0,e+rise+.17)] if hx>=hy else [(0,-u,e+rise+.17),(0,u,e+rise+.17)]; rod(m,R[0],R[1],.11,'claytile',5)
            for sx in(-1,1):
                for sy in(-1,1): t=R[(sx if hx>=hy else sy)>0]; rod(m,(sx*(hx+over),sy*(hy+over),e+.14),t,.10,'claytile',5)
    elif roof=='barrel': barrel(m,-hx,hx,-hy,hy,e,rise,lite,'x' if hx>=hy else 'y',over,.3,mat)
    else:
        box(m,(0,0,e+.02),(w-.3,d-.3,.2),0,I['roof_grey']); [box(m,c,s,0,I[mat],.5) for c,s in(((0,-hy+.1,e+.2),(w+.1,.24,.62)),((0,hy-.1,e+.2),(w+.1,.24,.62)),((-hx+.1,0,e+.2),(.24,d,.62)),((hx-.1,0,e+.2),(.24,d,.62)))]
    if porch:
        y0,y1=-hy,-hy-porch; h=min(e-.25,2.75); seams(m,(-hx-.2,y1-.3,h-.45),(hx+.2,y1-.3,h-.45),(hx+.2,y0,h),(-hx-.2,y0,h),lite,mat if mat!='claytile' else 'seamgrey'); m.add([(-hx-.2,y1-.3,h-.55),(hx+.2,y1-.3,h-.55),(hx+.2,y0,h-.1),(-hx-.2,y0,h-.1)][::-1],[[0,1,2,3]],None,I['timber'],.4); box(m,(0,y1-.3,h-.49),(w+.4,.05,.14),0,I['timber'])
        k_=max(2,int(w/3.2)); [box(m,(x,y1,(h-.5)/2),(.15,.15,h-.5),0,I['timber'],.4) for x in np.linspace(-hx+.1,hx-.1,k_+1)]; box(m,(0,y1,h-.6),(w,.14,.18),0,I['timber']); box(m,(0,(y0+y1)/2-.1,-.35),(w+.3,porch+.5,1.),0,I['decking'] if porch>2 else I['granite'])
    if chimney: box(m,(hx*.45,hy*.35,e+k*hy*.7+.6),(.6,.6,1.7),0,I['brownbrick'])
    g.merge(m,B)
def village(houses,label=None):
    """a group of houses, each a dict of house() arguments"""
    F,N=H.Scene(),H.Scene()
    for S,lite in((F,True),(N,False)): [house(S,S.g('b'),lite,**h) for h in houses]
    return F,N,[]
def roundhall(r=11.4,e=3.2,top=6.4,n=24,mat='slateblue',body='cleanwall'):
    """round building under a low cone"""
    F,N=H.Scene(),H.Scene()
    for S,lite in((F,True),(N,False)):
        g=S.g('b'); k=n//2 if lite else n; a=np.arange(k+1)/k*2*np.pi; q=np.c_[np.cos(a),np.sin(a)]
        for i in range(k):
            p,s=q[i]*(r-1.),q[i+1]*(r-1.); L=np.linalg.norm(s-p); W=frame_y(p,((p+s)/2)/np.linalg.norm((p+s)/2)); wn=i%2==0 and not lite; O=[hole(L/2,.9,L*.62,2.45)] if wn else []; bump(g,W,-.02,L+.02,-1.2,.3,.05,'granite'); wall(g,W,0,L,.28,e,O,body,.14); O and windows(S,g,W,O,lite,'sash',2,.08,'timber',False)
            A,B=np.r_[q[i]*(r+.3),e-.05],np.r_[q[i+1]*(r+.3),e-.05]; seams(g,A,B,(0,0,top),(0,0,top),True,mat); g.add([A-UP*.22,B-UP*.22,B,A],[[0,1,2,3]],None,I['timber'],.5)
        g.add([(*(p*(r+.3)),e-.27) for p in q[:-1]][::-1],[list(range(k))],None,I['timber'],.4); lathe(g,[(.9,top-.35),(.9,top+.35),(.0,top+.8)],10,I['steel'])
    return F,N,[]
def shingled(w=4.6,h=2.55,top=6.1,sign=True,turn=0):
    """open pavilion by the water: four round posts of peeled log under a tall swept roof of split shingles, benches round a stone floor"""
    F,N=H.Scene(),H.Scene(); R=np.random.default_rng(8)
    for S,lite in((F,True),(N,False)):
        g=S.g('b'); box(g,(0,0,.02),(w+1.6,w+1.6,.44),0,I['granite']); b=w/2-.35
        for x in(-b,b):
            for y in(-b,b): lathe(g,[(.17,.2),(.15,h)],8,I['pine'],c=(x,y,0))
        for s in(-1,1): rod(g,(-b-.6,s*b,h-.12),(b+.6,s*b,h-.12),.13,'pine',7); rod(g,(s*b,-b-.6,h+.08),(s*b,b+.6,h+.08),.13,'pine',7)
        t=np.linspace(0,1,5 if lite else 15); rr=(w/2+1.0)*(1-t)**.92*(1-.22*np.sin(t*np.pi))+.10; zz=h+.05+(top-h)*(t*.72+.28*t**2.4)
        for f in range(4):
            c,s=np.cos(f*np.pi/2),np.sin(f*np.pi/2); M_=np.array([[c,-s,0],[s,c,0],[0,0,1]])
            for i in range(len(t)-1):
                m_=1 if lite else 9
                for j in range(m_):
                    u0,u1=j/m_*2-1,(j+1)/m_*2-1; o=0 if lite else R.uniform(.015,.06); lift=lambda u:.16*(1-t[i])*abs(u)**3
                    P=np.array([(u0*rr[i],-rr[i]-o,zz[i]+lift(u0)),(u1*rr[i],-rr[i]-o,zz[i]+lift(u1)),(u1*rr[i+1],-rr[i+1],zz[i+1]+.05),(u0*rr[i+1],-rr[i+1],zz[i+1]+.05)])@M_.T; g.add(P,[[0,1,2,3]],None,I['slate' if (i+j+f)%3 else 'timber'],float(R.random()))
                    if not lite: g.add(np.array([P[0]-UP*.07,P[1]-UP*.07,P[1],P[0]]),[[0,1,2,3]],None,I['slate'],.2)
        g.add([(x*(w/2+.95),y*(w/2+.95),h+.02) for x,y in((-1,-1),(-1,1),(1,1),(1,-1))],[[0,1,2,3]],None,I['timber'],.4); lathe(g,[(.16,top-.05),(.10,top+.3),(.0,top+.5)],7,I['timber'])
        if sign: box(g,(0,-w/2-.62,h-.05),(1.5,.08,.52),0,I['timber']); box(g,(0,-w/2-.67,h-.05),(1.3,.02,.38),0,I['pine'])
        for s in(-1,1): box(g,(s*(b-.25),0,.62),(.42,w-1.5,.09),0,I['dark']); [box(g,(s*(b-.25),y,.41),(.36,.16,.36),0,I['dark']) for y in(-w/2+1.1,w/2-1.1)]
    return F,N,[pt('shingleroof',0,-w/2-.2,h+1.1)]
def _officer(tris):
    """civil officer of a tomb: a tall squared hat, big ears, the hands in long sleeves round a tablet"""
    from sdf import S as D; from landmarks import solid,loft,folds
    s=D((-.46,-.40,0),(.46,.40,2.0),.0135); E,L,B=s.E,s.L,s.box
    loft(s,[0,.10,.45,.85,1.12,1.28,1.36],[.36,.345,.30,.285,.30,.235,.10],[.27,.255,.215,.20,.205,.165,.09],[0,0,0,0,0,.01,.02],k=.04); folds(s,.10,.014,.12,.98,.75,-.19,.17); folds(s,.10,.014,.12,.98,.75,.19,.17)
    s.two(lambda q:L((q*.27,-.02,1.14),(q*.26,-.16,.88),.10,.095,.05)); s.two(lambda q:L((q*.26,-.16,.88),(q*.07,-.245,.96),.10,.080,.05)); s.two(lambda q:L((q*.15,-.20,.86),(q*.13,-.21,.50),.075,.045,.04)); s.u(B((0,-.265,1.05),(.055,.022,.19),.01),.01)
    E((0,-.02,1.46),(.145,.150,.165),.03); E((0,-.03,1.38),(.115,.125,.09),.03); L((0,-.165,1.50),(0,-.19,1.42),.018,.026,.012); s.two(lambda q:E((q*.056,-.145,1.495),(.028,.020,.012),.008)); E((0,-.155,1.372),(.042,.020,.012),.008); s.two(lambda q:E((q*.155,.005,1.45),(.026,.042,.085),.012)); s.two(lambda q:E((q*.05,-.12,1.53),(.045,.03,.012),.012))
    s.u(B((0,.0,1.66),(.150,.145,.085),.02),.015); s.u(B((0,.03,1.79),(.135,.115,.085),.02),.012); s.two(lambda q:L((q*.15,.07,1.62),(q*.17,.09,1.50),.02,.016,.012))
    return solid(s,None,'oldgranite',tris)
def _post(m,lite,h=2.35):
    """octagonal pillar of a tomb on a lotus base, its top a bud on a beaded neck"""
    n=8; r=lambda P,rot=np.pi/8:lathe(m,P,n,I['oldgranite'],smooth=False,rot=rot); r([(.36,-.3),(.36,.18),(.33,.20)]); r([(.30,.20),(.31,.27)])
    if not lite:
        for i in range(12): a=i/12*2*np.pi; lathe(m,[(.0,.27),(.085,.30),(.095,.38),(.06,.46),(.0,.48)],5,I['oldgranite'],c=(np.cos(a)*.29,np.sin(a)*.29,0),smooth=True)
    lathe(m,[(.30,.27),(.35,.36),(.30,.47),(.24,.49)],12,I['oldgranite']); r([(.17,.49),(.17,h*.42),(.15,h*.44),(.20,h*.56),(.165,h*.575),(.165,h*.76)]); lathe(m,[(.21,h*.76),(.235,h*.785),(.20,h*.81),(.17,h*.82),(.175,h*.85),(.205,h*.88),(.17,h*.93),(.07,h*.965),(.0,h)],12,I['oldgranite'],smooth=True)
def tomb(wall_=(),r=3.9,rise=1.75,ring=.62):
    """grass mound within a ring of panelled stones, a table and an incense stone before it, a pair of pillars and a pair of officers; behind it a low wall of white plaster and grey brick under tiles. y- is the front"""
    F,N=H.Scene(),H.Scene(); R=np.random.default_rng(5)
    for S,lite in((F,True),(N,False)):
        g=S.g('b'); n=24 if lite else 72; a=np.arange(n+1)/n*2*np.pi; c=np.c_[np.cos(a),np.sin(a)]; Z=np.linspace(0,1,5 if lite else 11)
        P=np.array([[(x*(r+.02)*np.cos(t*np.pi/2)**.86,y*(r+.02)*np.cos(t*np.pi/2)**.86,ring+rise*np.sin(t*np.pi/2)+(0 if lite or t in(0,1) else R.normal()*.012)) for x,y in c] for t in Z]); P[:,-1]=P[:,0]; grid(g,P,I['lawn'],smooth=True,flip=True)
        k=12; b=np.arange(k+1)/k*2*np.pi+np.pi/12-np.pi/2; q=np.c_[np.cos(b),np.sin(b)]*(r+.06)
        for i in range(k):
            p,s=q[i],q[i+1]; L=np.linalg.norm(s-p); W=frame_y(p,((p+s)/2)/np.linalg.norm((p+s)/2)); quad(g,W,(0,0,-.5),(L,0,-.5),(L,0,ring-.12),(0,0,ring-.12),'oldgranite'); bump(g,W,-.06,L+.06,ring-.13,ring+.03,.16,'oldgranite',.03); bump(g,W,-.04,L+.04,-.4,.10,.10,'oldgranite')
            if not lite: bump(g,W,-.11,.11,.10,ring-.13,.05,'oldgranite'); [bump(g,W,u,v,.17,ring-.19,.03,'oldgranite') for u,v in((.17,L/2-.05),(L/2+.05,L-.17))]
        y=-r-1.15; box(g,(0,y,.70),(2.65,1.30,.60),0,I['granite'],.8); [lathe(g,[(.17,-.2),(.24,.14),(.20,.40)],8,I['oldgranite'],c=(u*.98,y+v*.38,0)) for u in(-1,1) for v in(-1,1)]
        y-=1.15; box(g,(0,y,.16),(.60,.46,.40),0,I['granite']); box(g,(0,y,.52),(.72,.56,.14),0,I['granite']); [box(g,(u*.27,y+v*.2,.36),(.12,.12,.30),0,I['granite']) for u in(-1,1) for v in(-1,1)]
        m=M(); _post(m,lite); S.lib['tombpost']=('works',m); S.put('tombpost',[T((u*4.6,-r-3.2,0)) for u in(-1,1)])
        S.lib['officer']=('works',_officer(700 if lite else 9000)); S.put('officer',[T((u*4.3,-r-1.7,0),rz=u*np.pi/2*-1.) for u in(-1,1)])
        for p,s in zip(wall_[:-1],wall_[1:]):
            p,s=np.array(p,float),np.array(s,float); L=np.linalg.norm(s-p); u=(s-p)/L; h=1.45; o=np.array([u[1],-u[0]]); t=.24
            for sg in(1,-1):
                W=frame_y(p+o*t if sg>0 else s-o*t,o*sg); quad(g,W,(0,0,-.8),(L,0,-.8),(L,0,.36),(0,0,.36),'granite'); quad(g,W,(0,0,.36),(L,0,.36),(L,0,.86),(0,0,.86),'greybrick'); quad(g,W,(0,0,.86),(L,0,.86),(L,0,h-.36),(0,0,h-.36),'limewash')
            W=frame_y(p,o); m=M(); tiles(m,0,L,t,h-.34,.52,.24,'darktile',lite); g.merge(m,T((*p,0),rz=np.arctan2(u[1],u[0])))
    return F,N,[pt('tombmound',0,-.4,ring+rise),pt('tombtable',-.9,-r-1.15,1.05),pt('mangjuseok',4.6,-r-3.2,2.45),pt('muninseok',-4.3,-r-1.7,1.95)]
def ferry(l=26.,b=8.4,flags=14,seed=2,ramp=1):
    """white ferry with a wide timber ramp at the bow, a glazed saloon with turquoise doors, an open deck above and a wheelhouse under a mast of flags. x runs to the bow, z = 0 is the water"""
    F,N=H.Scene(),H.Scene()
    for S,lite in((F,True),(N,False)):
        g=S.g('b'); R=np.random.default_rng(seed); n=8 if lite else 20; X=np.linspace(-l/2,l/2-1.5,n); hw=lambda x:b/2*np.interp(x,[-l/2,-l/2+2,l/2-8,l/2-3.5,l/2-1.5],[.86,1.,1.,.86,.66]); D=1.35; sh=lambda x:D+.35*np.clip((x-l/2+9)/8,0,1)**1.6
        for s in(-1,1):
            P=np.array([[(x,s*hw(x)*.80,-.7),(x,s*hw(x)*.95,.15),(x,s*hw(x),.55),(x,s*(hw(x)+.12),sh(x))] for x in X])
            for j,mat in enumerate(('navy','navy','cleanwhite')): grid(g,P[:,j:j+2],I[mat],smooth=True,flip=s<0)
            Q=np.array([[(x,s*(hw(x)+.12),sh(x)),(x,s*(hw(x)-.05),sh(x)+.02)] for x in X]); grid(g,Q,I['cleanwhite'],flip=s<0); lite or [rod(g,(p,s*(hw(p)+.13),sh(p)-.12),(q,s*(hw(q)+.13),sh(q)-.12),.09,'dark',4) for p,q in zip(X[:-1],X[1:])]
        V=[(x,-hw(x),sh(x)-.03) for x in X]+[(x,hw(x),sh(x)-.03) for x in X[::-1]]; g.add(V,[[i,i+1,2*n-2-i,2*n-1-i] for i in range(n-1)],None,I['decking'],.5)
        for x,s in((-l/2,-1),(l/2-1.5,1)): g.add([(x,-hw(x)*.8,-.7),(x,hw(x)*.8,-.7),(x,hw(x)+.1,sh(x)),(x,-hw(x)-.1,sh(x))][::s],[[0,1,2,3]],None,I['cleanwhite'],.5)
        # bow ramp, half lowered on two chains
        a=np.radians(-9 if ramp else 62); p=np.array([l/2-1.5,0,D+.30]); u=np.array([np.cos(a),0,np.sin(a)]); L=5.2; w=2.5; q=p+u*L; g.add([p+[0,-w,0],q+[0,-w,0],q+[0,w,0],p+[0,w,0]],[[0,1,2,3]],[[(0,0),(L,0),(L,2*w),(0,2*w)]],I['palewood'],.7); g.add([p+[0,-w,-.16],q+[0,-w,-.16],q+[0,w,-.16],p+[0,w,-.16]][::-1],[[0,1,2,3]],None,I['steel'],.5)
        for s in(-1,1): rod(g,p+[0,s*w,0],q+[0,s*w,0],.09,'steel',4); box(g,(l/2-1.9,s*(w+.35),D+1.75),(.42,.36,3.2),0,I['cleanwhite']); rod(g,(l/2-1.9,s*(w+.35),D+3.2),p+u*L*.8+[0,s*w,.05],.03,'dark',3); lite or ([rod(g,p+u*t+[0,s*w,0],p+u*t+[0,s*w,1.],.03,'cleanwhite',4) for t in np.linspace(.2,L-.3,5)],[rod(g,p+u*.2+[0,s*w,h],p+u*(L-.3)+[0,s*w,h],.025,'cleanwhite',4) for h in(.5,1.)])
        # saloon
        x0,x1,z0,z1,hy=-l/2+1.6,l/2-7.4,D-.05,D+2.55,b/2-.55; box(g,((x0+x1)/2,0,z1+.08),(x1-x0+1.3,2*hy+.9,.18),0,I['cleanwhite'])
        for i,(c,o,LL) in enumerate((((x0,-hy),(0,-1),x1-x0),((x1,-hy),(1,0),2*hy),((x1,hy),(0,1),x1-x0),((x0,hy),(-1,0),2*hy))):
            W=frame_y(c,o); poly(g,W,[(0,z0),(LL,z0),(LL,z1),(0,z1)],0,'cleanwhite' if i!=1 else 'glass')
            if i==1:
                for j in range(7): bump(g,W,LL*j/6-.07,LL*j/6+.07,z0,z1,.06,'cleanwhite')
                bump(g,W,0,LL,z1-.35,z1,.07,'cleanwhite'); [bump(g,W,LL/2+s*1.6-.55,LL/2+s*1.6+.55,z0,z0+2.05,.05,'skypaint') for s in(-1,1)]
            else:
                k=max(1,int(LL/1.7))
                for j in range(k): c_=LL*(j+.5)/k; bump(g,W,c_-.58,c_+.58,z0+.95,z0+1.95,.03,'glass'); lite or [bump(g,W,c_+s*.60-.03,c_+s*.60+.03,z0+.9,z0+2.,.05,'steel') for s in(-1,1)]
        # upper deck
        zd=z1+.17; hy2=hy+.4; xa,xb=x0-.5,x1+.5; Rr=[(xa,-hy2),(xb,-hy2),(xb,hy2),(xa,hy2)]
        for p0,p1 in zip(Rr,Rr[1:]+Rr[:1]):
            p0,p1=np.array(p0),np.array(p1); k=max(2,int(np.linalg.norm(p1-p0)/(3. if lite else 1.1)))
            [rod(g,(*(p0+(p1-p0)*t),zd),(*(p0+(p1-p0)*t),zd+1.1),.028,'cleanwhite',4) for t in np.arange(k)/k]; [rod(g,(*p0,zd+h),(*p1,zd+h),.024,'cleanwhite',4) for h in((1.1,) if lite else (.4,.75,1.1))]
        xc=x1-1.6; box(g,(xc,0,zd+1.25),(2.9,3.9,2.5),0,I['cleanwhite']); W=frame_y((xc+1.45,-1.95),(1,0)); [bump(g,W,.16+j*1.22,.16+j*1.22+1.1,zd+1.35,zd+2.2,.04,'glass') for j in range(3)]; bump(g,W,-.9,4.8,zd+.10,zd+.95,.10,'skypaint'); [bump(g,frame_y((xc-s*1.45,s*1.95),(0,s)),.35,2.5,zd+1.35,zd+2.2,.04,'glass') for s in(-1,1)]; box(g,(xc,0,zd+2.58),(3.6,4.5,.14),0,I['cleanwhite'])
        lite or [[box(g,(x,s*(hy-1.2),zd+.42),(.45,1.5,.06),0,I['pine']),box(g,(x,s*(hy-1.2),zd+.2),(.4,1.3,.05),0,I['cleanwhite'])] for x in np.arange(xa+1.5,xc-2.2,1.3) for s in(-1,1)]
        zm=zd+2.6; lathe(g,[(.09,zm),(.06,zm+3.6)],6,I['cleanwhite'],c=(xc-.3,0,0)); rod(g,(xc-.3,-1.1,zm+2.4),(xc-.3,1.1,zm+2.4),.035,'cleanwhite',4); box(g,(xc-.3,0,zm+1.3),(.16,1.3,.16),0,I['cleanwhite'])
        import memorial; m=memorial._flag(1.5,not lite,.7); g.merge(m,T((xc-.3,0,zm+3.0),rz=2.9))
        cols=['red','navy','yellow','white','green','orange','blue']
        for i in range(6 if lite else flags): t=(i+.5)/(6 if lite else flags); s=(-1)**i; q=np.array([xc+1.5-2.9*(i//2)/(flags/2),s*2.0,zd+2.6]) if i<flags*.6 else np.array([xb-.1,s*hy2*(.35+.6*t),zd+1.1]); rod(g,q,q+[0,s*.35,1.9],.018,'steel',3); m=M(); cloth(m,(0,0,0),.95,.6,cols[int(R.integers(7))],i*.9,not lite); g.merge(m,T(tuple(q+[0,s*.24,1.25]),rz=2.6+R.normal()*.25))
        lite or [rod(g,(x,s*(hy+.06),D+1.1),(x,s*(hy+.14),D+1.1),.33,'orange',10) for x in(x0+1.2,x0+6.) for s in(-1,1)]
    return F,N,[pt('ferryramp',l/2+1.4,0,1.35),pt('wheelhouse',l/2-7.4-1.6+1.5,0,D+4.4)]
def lotusbridge(l=17.,w=2.1,rise=1.45,bottles=1,seed=4):
    """arched footbridge of pale timber between two rows of posts that hold sheets of glass with green bottles in them. x runs along the bridge, z = 0 is the bank"""
    F,N=H.Scene(),H.Scene(); f=lambda x:.12+rise*np.clip(1-(2*x/l)**2,0,1)
    for S,lite in((F,True),(N,False)):
        g=S.g('b'); R=np.random.default_rng(seed); n=10 if lite else int(l/.17); X=np.linspace(-l/2,l/2,n+1)
        if lite: grid(g,np.array([[(x,-w/2,f(x)),(x,w/2,f(x))] for x in X]),I['palewood'],smooth=True)
        else: [box(g,(0,0,0),(np.hypot(b-a,f(b)-f(a))-.012,w,.05),0,I['palewood'],float(R.random()),T=T(((a+b)/2,0,(f(a)+f(b))/2),ry=-np.arctan2(f(b)-f(a),b-a))) for a,b in zip(X[:-1],X[1:])]
        U=np.linspace(-l/2,l/2,9 if lite else 27)
        for s in(-1,1):
            C=np.array([(x,s*(w/2+.04),f(x)) for x in U]); sweep(g,[(-.06,-.42),(.06,-.42),(.06,.02),(-.06,.02)],C,I['palewood'],rnd=.4); sweep(g,[(-.05,.93),(.05,.93),(.05,1.08),(-.05,1.08)],C,I['palewood'],rnd=.6); lite or sweep(g,[(-.03,.12),(.03,.12),(.03,.20),(-.03,.20)],C,I['palewood'],rnd=.5)
            for i,p in enumerate(C if not lite else C[::2]): box(g,(p[0],p[1],p[2]+.5),(.09,.08,1.),0,I['palewood'],.5); 
            if not lite: [rod(g,p+[0,0,.16],q+[0,0,.94],.022,'palewood',4) for p,q in zip(C[:-1],C[1:])]
            for e in(-1,1): box(g,(e*(l/2+.1),s*(w/2+.10),.62),(.26,.26,1.55),0,I['palewood']); box(g,(e*(l/2+.1),s*(w/2+.10),1.43),(.34,.34,.08),0,I['palewood']); [box(g,(e*(l/2+2.6),s*(w/2+.7+.0),h),(4.9,.07,.12),0,I['palewood']) for h in(.35,.68,1.02)]; [box(g,(e*(l/2+x),s*(w/2+.7),.55),(.16,.16,1.35),0,I['palewood']) for x in(.3,2.6,5.)]
            Y=s*(w/2+1.75); k=6 if lite else 9; xs=np.linspace(-l/2+.6,l/2-.6,k)
            for i,x in enumerate(xs): box(g,(x,Y,.0),(.30,.22,3.0),0,I['palewood'],.9)
            for a,b in zip(xs[:-1],xs[1:]):
                for h in(.62,2.85): rod(g,(a+.16,Y,h),(b-.16,Y,h),.008,'whiteglass',4)
                for x in(a+.16,b-.16): rod(g,(x,Y,.62),(x,Y,2.85),.008,'whiteglass',4)
                if bottles:
                    for _ in range(2 if lite else 7): c=np.array([R.uniform(a+.15,b-.15),Y+R.normal()*.02,R.uniform(.7,2.75)]); S.put('bottle',[T(tuple(c),rx=R.uniform(-.2,.2),ry=R.uniform(-.9,.9),rz=R.uniform(0,6.3))])
        m=M(); lathe(m,[(.035,-.16),(.045,-.13),(.045,.03),(.018,.10),(.016,.17)],5 if lite else 8,I['bottleglass'],smooth=True); S.lib['bottle']=('works',m)
    return F,N,[pt('archbridge',0,w/2+.05,1.45+rise),pt('bottleglass',-2.,-w/2-1.75,2.2)]
def pondrail(line,h=1.05,log=True):
    """dark rail along the water on a row of short logs"""
    S=H.Scene(); g=S.g('b'); L=[np.asarray(p,float) for p in line]
    for a,b in zip(L[:-1],L[1:]):
        d=np.linalg.norm(b-a); k=max(1,int(round(d/2.1))); [rod(g,a+[0,0,z],b+[0,0,z],.045,'dark',4) for z in(.35,.68,h)]; [box(g,tuple(a+(b-a)*i/k+[0,0,.45]),(.13,.13,1.5),0,I['dark']) for i in range(k+1)]
        if log: m=int(d/.24); [lathe(g,[(.12,-1.3),(.12,.02)],5,I['bogwood'],c=tuple(a+(b-a)*(i+.5)/m+[0,0,0])) for i in range(m)]
    return S,None,[]
def pontoon(l=14.,w=10.,ramp=8.,mat='green'):
    """floating landing stage with a gangway to the shore. y- points to the shore"""
    S=H.Scene(); g=S.g('b'); box(g,(0,0,.15),(l,w,.9),0,I['steel']); box(g,(0,0,.62),(l-.2,w-.2,.06),0,I[mat])
    for x in(-l/2+.1,l/2-.1): [rod(g,(x,y,.6),(x,y,1.7),.035,'white',4) for y in np.linspace(-w/2+.1,w/2-.1,6)]; [rod(g,(x,-w/2+.1,z),(x,w/2-.1,z),.03,'white',4) for z in(1.15,1.7)]
    g.add([(-1.7,-w/2-ramp,1.9),(1.7,-w/2-ramp,1.9),(1.7,-w/2,.66),(-1.7,-w/2,.66)],[[0,1,2,3]],[[(0,0),(3.4,0),(3.4,ramp),(0,ramp)]],I['decking'],.5)
    for s in(-1,1): rod(g,(s*1.7,-w/2-ramp,2.9),(s*1.7,-w/2,1.7),.035,'white',4); rod(g,(s*1.7,-w/2-ramp,1.85),(s*1.7,-w/2,.62),.08,'steel',4); [rod(g,(s*1.7,-w/2-ramp*t,.66+1.24*t),(s*1.7,-w/2-ramp*t,1.68+1.24*t),.03,'white',4) for t in np.linspace(0,1,6)]
    return S,None,[]
MAKE=dict(nami_village=village,roundhall=roundhall,shingled=shingled,generaltomb=tomb,namiferry=ferry,lotusbridge=lotusbridge,pondrail=pondrail,pontoonstage=pontoon)
def bottletree(h=4.2,r=1.35):
    """cone of green soju bottles on hoops, a landmark of the wharf plaza"""
    F,N=H.Scene(),H.Scene()
    for S,lite in((F,True),(N,False)):
        g=S.g('b'); m=M(); lathe(m,[(.036,-.11),(.036,.05),(.015,.12),(.013,.18)],4 if lite else 7,I['bottleglass'],smooth=True); S.lib['sojubottle']=('works',m); k=11 if lite else 19; P=[]
        if lite: lathe(g,[(r*.95,.3),(.12,h-.05)],10,I['bottleglass'],smooth=True)
        for i in range(k):
            z=.35+(h-.5)*i/(k-1); q=r*(1-i/(k-1))+.10; n=max(5,int(2*np.pi*q/(.30 if lite else .115))); a=np.arange(n)/n*2*np.pi+i*.7; P+=[T((np.cos(b)*q,np.sin(b)*q,z),rz=b,ry=.35) for b in a]; lite or [rod(g,(np.cos(b)*(q-.04),np.sin(b)*(q-.04),z-.10),(np.cos(c)*(q-.04),np.sin(c)*(q-.04),z-.10),.012,'steel',3) for b,c in zip(np.arange(16)/16*2*np.pi,np.arange(1,17)/16*2*np.pi)]
        S.put('sojubottle',P); [rod(g,(np.cos(b)*(r+.12),np.sin(b)*(r+.12),0),(0,0,h),.022,'steel',4) for b in np.arange(6)/6*2*np.pi]; lathe(g,[(r+.14,.0),(r+.14,.05)],16,I['steel'])
    return F,N,[pt('bottletree',0,-r-.1,1.5)]
def benches(at):
    """log benches [x, y, degrees, length]"""
    S=H.Scene(); g=S.g('b')
    for x,y,a,l in at: m=M(); box(m,(0,0,.43),(l,.42,.10),0,I['pine']); [box(m,(s*(l/2-.35),0,.18),(.30,.36,.42),0,I['timber']) for s in(-1,1)]; g.merge(m,T((x,y,0),rz=np.radians(a)))
    return S,None,[]
MAKE.update(bottletree=bottletree,logbenches=benches)
