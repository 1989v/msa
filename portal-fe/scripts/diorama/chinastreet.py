"""The sloping main street of a Chinatown: tall restaurants with glass storeys between red posts, tiled canopies and carved railings, and the shop-houses between them.
Makers follow landmarks.py: local axes front = -Y, x right, z up, metres, returning (far, near, parts)."""
import numpy as np
from kit import *
from parts import I
from masonry import pt
from sights import rod
from seafront import quad,cap
from seomun import bx,put_,pane,beam,wall_,twin,parapet,gable
from sayuwon import ccw,side,lid
from hwaseong import board
from chinatown import A_,E4,BACK,both,eaves,painted,plaque,board_ink,curls,vine,diaper,flower,plane
from square import dragon
def ring_(x0,y0,x1,y1): return A_([(x0,y0),(x1,y0),(x1,y1),(x0,y1)])
def sign_up(g,fine,W,x,z,words,e,ground='chinapost',ink='goldpaint',frame_='goldpaint',d=.14,y=0.,pad=.22):
    """upright name board flat on the wall W, its characters one under the other. z: middle"""
    n=len(words); h=n*e*1.12+pad*2; w=e+pad*1.6; bx(g,(x,y-d/2,z),(w,d,h),ground,W)
    for s in(-1,1): bx(g,(x+s*(w/2+.03),y-d/2-.02,z),(.06,d+.05,h+.12),frame_,W); bx(g,(x,y-d/2-.02,z+s*(h/2+.03)),(w,d+.05,.06),frame_,W)
    for i,c in enumerate(words): board_ink(g,W@T((x,y-d-.012,z+((n-1)/2-i)*e*1.12)),c,e,0,ink) if fine else bx(g,(x,y-d-.008,z+((n-1)/2-i)*e*1.12),(e*.62,.012,e*.62),ink,W)
def blade(g,fine,W,x,z,words,e,ground='chinapost',ink='boomyellow',out=.35):
    """upright sign that stands out from the wall W and is read along the street"""
    for s in(1,-1): sign_up(g,fine,W@T((x,-out-e*.68,0),rz=s*np.pi/2),0,z,words,e,ground,ink,d=.07)
def glazed(g,fine,W,x0,x1,z0,z1,n,rows=(),frame_='amberwood',t=.08,glass='deepglass',y=.14,rnd=.5):
    """a wide window: panes set back from the face of W behind uprights and the bars named in rows (0 to 1)"""
    pane(g,W,x0,x1,z0,z1,glass,y=y,rnd=rnd,cell=((x1-x0)/n,z1-z0)); [bx(g,((x0+x1)/2,y-.05,z),(x1-x0,.12,t*1.3),frame_,W) for z in(z0+t*.65,z1-t*.65)]
    for i in range(n+1): (fine or i in(0,n)) and bx(g,(min(max(x0+(x1-x0)*i/n,x0+t/2),x1-t/2),y-.05,(z0+z1)/2),(t,.11,z1-z0),frame_,W)
    fine and [bx(g,((x0+x1)/2,y-.045,z0+(z1-z0)*k),(x1-x0,.09,t*.9),frame_,W) for k in rows]
def carved(g,fine,W,x0,x1,z,h=.92,mat='palestone',y=0.,pitch=1.55,knob=True):
    """white stone railing: posts with a bud on top, a panel in relief and an open strip under the hand rail"""
    n=max(1,int(round((x1-x0)/pitch))); p=(x1-x0)/n
    for i in range(n+1):
        x=x0+p*i; bx(g,(x,y,z+h*.52),(.17,.17,h*1.04),mat,W); knob and fine and lathe(g,[(.06,0),(.085,.05),(.095,.12),(.05,.20),(0,.22)],8,I[mat],c=put_(W,(x,y,z+h*1.04)),cap=False)
    for i in range(n):
        x=x0+p*(i+.5); bx(g,(x,y,z+h*.34),(p-.17,.10,h*.48),mat,W); bx(g,(x,y,z+h*.90),(p-.17,.13,h*.13),mat,W)
        if fine: [bx(g,(x+s*p*.25,y,z+h*.70),(.14,.09,h*.26),mat,W) for s in(-1,1)]; bx(g,(x,y-.06,z+h*.34),(p*.62,.03,h*.28),mat,W,.8); bx(g,(x,y-.075,z+h*.34),(p*.30,.02,h*.16),mat,W,.3)
def fret(g,fine,W,x0,x1,z0,z1,mat='chinapost',y=0.,t=.045):
    """hanging lattice of short bars under a beam"""
    if not fine: [bx(g,((x0+x1)/2,y,z),(x1-x0,.04,.05),mat,W) for z in(z0+.03,(z0+z1)/2)]; return
    h=z1-z0; n=max(1,int((x1-x0)/(h*1.3))); p=(x1-x0)/n; bx(g,((x0+x1)/2,y,z0+t/2),(x1-x0,.05,t),mat,W)
    for i in range(n): x=x0+p*i; [bx(g,(x+p*a,y,z0+h*b),(w*p if w>.1 else t,.05,t if w>.1 else k*h),mat,W) for a,b,w,k in((.0,.5,0,1.),(.5,.34,.62,0),(.5,.70,.62,0),(.2,.5,0,.5),(.8,.5,0,.5),(.5,.16,0,.34))]
def lantern(g,fine,c,r=.24,mat='chinapost'):
    """round paper lantern with gilt ends and a tassel. c: where it hangs"""
    c=A_(c); k=10 if fine else 6; lathe(g,[(r*.42,-r*1.85),(r*.80,-r*1.70),(r*1.05,-r*1.05),(r*.80,-r*.40),(r*.42,-r*.25)],k,I[mat],c=c,cap=False); lathe(g,[(r*.44,-r*2.05),(r*.44,-r*1.84)],k,I['goldpaint'],c=c)
    if fine: lathe(g,[(r*.44,-r*.26),(r*.44,-r*.05)],k,I['goldpaint'],c=c); bx(g,c+[0,0,-r*2.5],(.05,.05,r*.9),'goldpaint')
def lanterns(g,fine,W,x0,x1,z,n,y=-.5,r=.24): [lantern(g,fine,put_(W,(x0+(x1-x0)*(i+.5)/n,y,z)),r) for i in range(n)]
def clutter(g,fine,q,z,wall,r,hut=True,floor_='greenroof'):
    """what stands on a flat roof: a stair hut, a tank, cooling units"""
    q=ccw(q); lid(g,q,z,floor_); parapet(g,q,z,.75,wall); c=q.mean(0); a=q[1]-q[0]; s=float(np.linalg.norm(a)); d=float(np.linalg.norm(q[2]-q[1])); R=T((*c,z),rz=np.arctan2(a[1],a[0]))
    if hut and s>6 and d>6: w=min(3.6,s*.4); bx(g,(s*.18,d*.22,1.2),(w,w*.85,2.4),wall,R); bx(g,(s*.18,d*.22,2.46),(w+.3,w*.85+.3,.12),'concrete',R); pane(g,R@T((s*.18-.4,d*.22-w*.425,0)),0,.8,.1,2.,'brownsteel',y=-.02)
    for i in range(int(min(5,s*d/38))):
        x,y=r.uniform(-.36,.36)*s,r.uniform(-.38,.05)*d
        if r.random()<.3: lathe(g,[(.55,0),(.6,.4),(.56,1.),(.25,1.15),(0,1.18)],9 if fine else 6,I['yellow' if r.random()<.4 else 'skypaint'],c=put_(R,(x,y,.1)),cap=False)
        else: bx(g,(x,y,.45),(.92,.40,.75),'cleanwhite',R); fine and lathe(g,[(.25,0),(.25,.02),(0,.02)],8,I['blackmetal'],c=put_(R,(x,y,.84)),cap=False)
def plainwall(g,fine,W,L,z0,z1,n,wall,r,frame_='cleanwhite',gap=3.,w=1.5):
    """side or back of a building: plaster or brick with a row of windows to a storey"""
    side(g,put_(W,(0,0,0))[:2],put_(W,(L,0,0))[:2],W[2,3]+z0-2.2,W[2,3]+z1,wall,rnd=.35+.4*r.random()); m=int((L-.8)/gap); h=(z1-z0)/n
    for s in range(n):
        for i in range(m):
            if r.random()<.14: continue
            x=L/2+(i-(m-1)/2)*gap; z=z0+h*(s+.55); hh=min(1.35,h*.46); bx(g,(x,-.03,z),(w+.16,.07,hh+.16),frame_,W); pane(g,W,x-w/2,x+w/2,z-hh/2,z+hh/2,'bayglass',y=-.072,rnd=r.random(),cell=(w/2,hh))
            if fine: bx(g,(x,-.08,z),(.05,.03,hh),frame_,W); r.random()<.25 and bx(g,(x+w*.9,-.24,z-.5),(.8,.34,.58),'cleanwhite',W)
# ---------------------------------------------------------------- the big restaurants
def gonghwachun(w=14.2,d=13.6):
    """four storeys behind a front of red posts, painted beams and glass, the name in gold down the left bay"""
    P=(-w/2,-2.25,2.45,w/2); B=((P[0],P[1]),(P[1],P[2]),(P[2],P[3]))
    def make(g,fine):
        r=np.random.default_rng(3); q=ring_(-w/2,0,w/2,d); F=E4
        for i in(1,2,3): a,b=q[i],q[(i+1)%4]; plainwall(g,fine,wall_(a,b),float(np.linalg.norm(b-a)),0,14.6,4,'rosebrick',r)
        pane(g,F,-w/2,w/2,0,3.35,'blackstone',y=2.2); [bx(g,(s*(w/2-.1),1.1,1.7),(.2,2.2,3.4),'boomyellow') for s in(-1,1)]; bx(g,(0,1.1,.05),(w,2.2,.1),'greypaver'); bx(g,(0,1.1,3.45),(w,2.3,.2),'blackmetal')
        for x in P: k=x-np.sign(x)*.2*(abs(x)>5); bx(g,(k,-.05,1.7),(.42,.42,3.4),'chinapost'); bx(g,(k,-.05,3.0),(.46,.46,.5),'jadepaint'); fine and [bx(g,(k,-.05,z),(.50,.50,.07),m) for z,m in((2.72,'goldpaint'),(3.28,'goldpaint'),(3.0,'blue'))]; bx(g,(k,-.05,.16),(.50,.50,.32),'boomyellow')
        glazed(g,fine,F,P[0]+.3,P[1]-.3,.1,2.9,4,(.72,),'plank',y=.5); fine and [sign_up(g,fine,T((x,-.28,0)),0,1.55,t,.34,'edgewhite','chinared',d=.05) for x,t in((P[0]+.2,'特等料理'),(P[1],'中國料理'))]
        board(g,T(((P[0]+P[1])/2-.05,-.30,3.92)),'春和共',P[1]-P[0]+.1,.92,'chinapost','goldpaint','chinared',0.,e=.72); bx(g,((P[1]+P[3])/2+.1,-.28,3.92),(P[3]-P[1]-.1,.14,.98),'discream'); fine and curls(g,F,P[1]+.4,P[3]-2.6,3.86,.30,-.36,'jadepaint',1.1); fine and board_ink(g,T((P[3]-1.3,-.36,3.95)),'共和春',.42,.52,'chinared')
        eaves(g,fine,0,4.50,w+.5,1.3,.42,(.12,.12),'darktile',1.,W=F,under='plank',beasts=False,bare=True)
        for z0,z1 in((4.9,7.45),(8.35,11.0),(11.5,14.0)):
            for j,(a,b) in enumerate(B):
                if z0>8 and j==0: continue
                glazed(g,fine,F,a+.22,b-.22,z0,z1,2 if j else 3,(.16,) if z0<5 else (),'plank',.07,y=.10)
        for x in P: k=x-np.sign(x)*.16*(abs(x)>5); bx(g,(k,-.04,9.5),(.36,.34,9.4),'chinapost'); [(bx(g,(k,-.05,z),(.42,.40,.62),'jadepaint'),fine and [bx(g,(k,-.05,z+s*.2),(.46,.44,.08),m) for s,m in((-1,'yellow'),(0,'blue'),(1,'yellow'))]) for z in(7.15,10.75,13.75)]
        painted(g,fine,-w/2-.1,w/2+.1,7.55,8.35,.46,'blue','jadepaint','curls','yellow',W=F,y=-.10,faces=(0,)); painted(g,fine,P[1],w/2,11.02,11.48,.30,'jadepaint','yellow','diaper',W=F,y=-.02,faces=(0,)); [bx(g,(0,.05,z),(w,.22,.24),'plank') for z in(4.78,)]
        bx(g,((P[0]+P[1])/2,.0,11.2),(P[1]-P[0]-.3,.3,5.6),'chinared'); sign_up(g,fine,F,(P[0]+P[1])/2,11.15,'共和春',1.42,'chinapost','goldpaint','jadepaint',y=-.16,pad=.45); fine and board_ink(g,T(((P[0]+P[1])/2,-.315,13.55)),'中國料理',.40,.50,'edgewhite')
        bx(g,(0,0,14.32),(w+.3,.7,.55),'greendk'); fine and [bx(g,(-w/2+.2+(w-.4)*i/33,-.42,14.34),(.20,.24,.34),'blue' if i%2 else 'edgewhite') for i in range(34)]
        for W,L in((T((0,0,0)),w),(T((-w/2,d/2,0),rz=-np.pi/2),d),(T((w/2,d/2,0),rz=np.pi/2),d)): eaves(g,fine,0,14.62,L+1.3,2.4,.55,(.42,.42),'darktile',.95,W=W,under='plank',beasts=False,bare=True,disc='edgewhite')
        lid(g,q,15.1,'concrete'); bx(g,(-4.3,1.6,16.1),(4.6,1.2,1.9),'chinared'); board_ink(g,T((-4.3,.98,16.2)),'共和春',.95,1.4,'goldpaint') if fine else None; bx(g,(2.6,8.,16.3),(4.,4.,2.4),'rosebrick'); [bx(g,(x,10.5,15.6),(1.6,.7,1.0),'cleanwhite') for x in(-4.,-1.9)]
        for c in((-7.0,-1.1),(-2.2,-1.0)): lathe(g,[(.24,0),(.36,.5),(.32,.55)],10,I['terracotta'],c=(*c,0)); lathe(g,[(.1,.5),(.46,.85),(.42,1.5),(.16,2.1),(0,2.2)],9 if fine else 6,I['boxsprig'],c=(*c,0),cap=False)
    F,N=both(make); return F,N,[pt('ct_gonghwachun',(P[0]+P[1])/2,-.35,11.2),pt('ct_dancheongbeam',2.4,-.4,7.95)]
def chunggwan(w=10.4,d=12.):
    """restaurant of four storeys: grey panels, long windows, red posts and a red roof that sweeps up at the corners"""
    def make(g,fine):
        r=np.random.default_rng(5); q=ring_(-w/2,0,w/2,d); X=(-w/2,-.9,w/2)
        for i in(1,2,3): a,b=q[i],q[(i+1)%4]; plainwall(g,fine,wall_(a,b),float(np.linalg.norm(b-a)),0,13.6,4,'beigepaint',r)
        pane(g,E4,-w/2,w/2,0,3.0,'blackstone',y=1.6); bx(g,(0,.8,3.1),(w,1.7,.2),'blackmetal')
        for k in range(4):
            z=3.4*k
            if k: [(glazed(g,fine,E4,a+.3,b-.3,z+.95,z+2.95,3,(.3,),'chinared',.07),[bx(g,((a+b)/2,.08,zz),(b-a-.3,.22,hh),'greypaver') for zz,hh in((z+.47,.96),(z+3.17,.46))]) for a,b in zip(X[:-1],X[1:])]
        for x in X: bx(g,(x-np.sign(x)*.2*(abs(x)>3),-.05,6.8),(.42,.40,13.6),'chinapost')
        bx(g,(0,-.12,3.62),(w,.30,.80),'chinapost'); board_ink(g,T((-2.6,-.28,3.64)),'館',.6,.9,'edgewhite') if fine else None; fine and board_ink(g,T((-3.5,-.28,3.64)),'清',.6,.9,'edgewhite'); bx(g,(0,-.08,7.05),(w,.20,.62),'chinared')
        bx(g,(-.5,-.55,12.1),(6.2,.5,2.7),'chinapost'); [bx(g,(-.5,-.82,12.1+s*1.3),(6.2,.05,.07),'edgewhite') for s in(-1,1)]; board_ink(g,T((-.5,-.82,12.2)),'清館',1.35,1.9,'edgewhite') if fine else [bx(g,(-.5+s*.95,-.82,12.2),(.9,.02,.9),'edgewhite') for s in(-1,1)]
        eaves(g,fine,0,13.7,w+1.8,d+1.8,1.9,(.7,.7),'redtile',.62,y=d/2,W=T((0,0,0)),under='chinapost',beasts=False,disc='chinared'); bx(g,(0,d/2,13.66),(w,d,.2),'chinared')
        eaves(g,fine,0,10.2,w+.9,1.5,.5,(.3,.3),'redtile',.97,W=E4,under='chinapost',beasts=False,bare=True,disc='chinared')
    F,N=both(make); return F,N,[]
def yanjing(w=13.6,d=29.,fh=3.3,yard=2.8):
    """restaurant on the corner of street and square: three storeys of timber-framed glass under slate eaves, a storey of brick on top behind a white carved railing. Its long side looks to the left over the square, yard metres above the street"""
    T4=4*fh
    def make(g,fine):
        r=np.random.default_rng(7); q=ring_(-w/2,0,w/2,d); WF,WS,WB,WN=[wall_(q[i],q[(i+1)%4]) for i in range(4)]
        plainwall(g,fine,WS,d,0,T4+1.2,4,'ocherbrick',r); plainwall(g,fine,WB,w,0,T4+1.2,4,'ocherbrick',r)
        for W,L,top in((WF,w,0),(WN,d,1)):
            for k in range(1,4):
                z=fh*k; n=int(round(L/(3.4 if k==3 else 4.6))); rod(g,put_(W,(0,-.10,z)),put_(W,(L,-.10,z)),.24,'chinapost',8 if fine else 5)
                if k<3: glazed(g,fine,W,.3,L-.3,z+.25,z+fh-.55,int(L/1.12),(.30,),'amberwood',.10,y=.55); bx(g,(L/2,.5,z+fh-.32),(L,.5,.45),'plank',W); bx(g,(L/2,.55,z+.12),(L,.5,.25),'amberwood',W)
                else:
                    Y=1.15; bx(g,(L/2,Y/2,z+.10),(L,Y+.2,.18),'greypaver',W); p=(L-1.6)/n
                    for i in range(n): x=.8+p*(i+.5); glazed(g,fine,W,x-p*.34,x+p*.34,z+.75,z+2.85,2,(),'brownsteel',.07,y=Y+.16); [bx(g,(x+s*p*.42,Y+.1,z+1.55),(p*.16,.3,2.75),'ocherbrick',W) for s in(-1,1)]; bx(g,(x,Y+.1,z+.46),(p*.70,.3,.62),'ocherbrick',W); bx(g,(x,Y+.1,z+2.95),(p*.70,.3,.25),'ocherbrick',W)
                    fret(g,fine,W,.2,L-.2,T4-.72,T4-.22)
            for i in range(int(round(L/4.6))+1): x=min(max(L*i/int(round(L/4.6)),.2),L-.2); rod(g,put_(W,(x,-.02,(yard if top else 0)-.4)),put_(W,(x,-.02,T4)),.19,'chinapost',10 if fine else 6)
            rod(g,put_(W,(0,-.16,T4-.05)),put_(W,(L,-.16,T4-.05)),.27,'chinapost',8 if fine else 5); bx(g,(L/2,-.02,T4+.85),(L,.25,1.35),'rosecloth',W); fine and [bx(g,(L*(i+.5)/int(L/1.7),-.17,T4+.85),(.07,.06,1.3),'chinared',W) for i in range(int(L/1.7))]
            for k in((2,3) if not top else (3,)): carved(g,fine,W,.2,L-.2,fh*k+.18,y=-.16)
            for k in((2,3) if not top else (3,)): eaves(g,fine,L/2,fh*k-.95,L+1.3,2.3,.72,(.45,.45),'slatetile',.94,W=W,under='chinapost',beasts=False,bare=True,disc='plank')
            c=L/2 if not top else L*.56; m=7.2 if not top else 9.; base=0 if not top else fh
            for a,b in((-.3,c-m/2),(c+m/2,L+.3)): eaves(g,fine,(a+b)/2,base+fh-.95,b-a,2.2,.70,(.4,.4),'slatetile',.94,W=W,under='chinapost',beasts=False,bare=True,disc='plank'); eaves(g,fine,(a+b)/2,T4+.12,b-a,1.9,.62,(.42,.42),'slatetile',.94,W=W,under='chinapost',beasts=False,bare=True,disc='plank')
            for zb in(base+fh-.72,T4+.52): board(g,W@T((c,-1.0,zb)),'店飯大京燕',m-.5,.86,'chinapost','goldpaint','jadepaint',.12,e=.70); bx(g,(c,-.72,zb+.62),(m-.2,.6,.42),'jadepaint',W); fine and [bx(g,(c-m/2+.3+(m-.6)*i/15,-1.02,zb+.62),(.20,.22,.34),'green' if i%2 else 'greendk',W) for i in range(16)]; eaves(g,fine,c,zb+.86,m+1.2,2.9,.95,(.55,.55),'slatetile',.9,W=W,under='chinapost',beasts=True,bare=True,disc='goldpaint')
            if not top: glazed(g,fine,W,.4,L-.4,.1,fh-.6,9,(.72,),'blackmetal',.07,y=1.0,glass='bayglass'); bx(g,(L/2,.5,fh-.25),(L,1.2,.35),'plank',W); bx(g,(L/2,.5,.05),(L,1.1,.1),'greypaver',W)
            else: glazed(g,fine,W,.3,L-.3,yard+.15,fh+.1,10,(),'amberwood',.10,y=.55); bx(g,(L/2,.4,yard-1.2),(L,.5,2.7),'greypaver',W)
        for x,z in((.3,fh),(.3,2*fh)): side(g,(-w/2+.1,d-.1),(-w/2+.1,.1),z-.1,z,'plank')
        Q=ring_(-w/2+.1,.1,w/2-.1,d-.1); lid(g,Q,T4+.2,'concrete'); h=ring_(-1.5,8.,w/2-.6,20.); [side(g,h[i],h[(i+1)%4],T4,T4+3.1,'ocherbrick') for i in range(4)]; lid(g,h,T4+3.1,'concrete'); parapet(g,h,T4+3.0,.35,'boomyellow',.3); glazed(g,fine,wall_(h[3],h[0]),2.,10.,T4+1.,T4+2.4,6,(),'plank',y=-.05)
        [bx(g,(x,y,T4+.8),(1.7,.8,1.1),'cleanwhite') for x,y in((-3.5,23.),(-1.,23.),(2.,24.5))]
    F,N=both(make); return F,N,[pt('ct_yanjing',0,-1.3,fh-.7),pt('ct_carvedrail',-w/2-.3,d*.3,3*fh+.7),pt('ct_slatecanopy',-w/2-1.1,d*.72,fh*2-.7)]
# ---------------------------------------------------------------- shop-houses
INK=dict(chinapost='goldpaint',chinared='goldpaint',postred='goldpaint',gatered='goldpaint',blackmetal='goldpaint',boomyellow='chinared',plank='goldpaint',edgewhite='chinared',jadepaint='goldpaint')
def ground(g,fine,W,L,low,kind,name,r):
    """ground storey open to the street: red posts, dark inside, a name board and a tiled canopy or an awning with lanterns"""
    n=max(1,int(round(L/3.7))); w=L/n; post,cut={'yellow':('chinapost','plank'),'slate':('chinared','plank'),'stone':('greypaver','blackmetal'),'paint':('chinapost','chinapost')}[kind]
    pane(g,W,0,L,0,low,'blackstone',y=.75); bx(g,(L/2,.38,low-.08),(L,.85,.16),'blackmetal',W); bx(g,(L/2,.38,.04),(L,.85,.08),'greypaver',W)
    for i in range(n+1): x=min(max(w*i,.17),L-.17); bx(g,(x,0,low/2),(.32,.32,low),post,W); fine and [bx(g,(x,0,z),(.37,.37,.06),'goldpaint',W) for z in(.34,low-.72)]; kind=='stone' and bx(g,(x,-.02,low-.35),(.5,.42,.3),post,W)
    for i in range(n):
        x=w*(i+.5); k=r.random()
        if k<.62: glazed(g,fine,W,x-w/2+.2,x+w/2-.2,.1,low-.75,4,(.34,.78),cut if cut!='chinapost' else 'plank',.07,glass='bayglass',y=.34,rnd=r.random())
        else:
            bx(g,(x,-.25,.45),(w-.7,.7,.9),('chinapost','amberwood','edgewhite')[int(r.integers(3))],W); fine and [bx(g,(x-w/2+.55+(w-1.1)*j/5,-.25,1.02),(.30,.5,.22),('yellow','leafred','discream','orange')[int(r.integers(4))],W,r.random()) for j in range(6)]; fine and bx(g,(x,.3,low-.95),(w-.6,.05,.08),'ledline',W)
    bn={'yellow':'chinapost','slate':'blackmetal','stone':'chinared','paint':('boomyellow','chinapost','chinared')[int(r.integers(3))]}[kind]; s=min(L*.72,len(name)*1.05+.6); z=low+.42
    bx(g,(L/2,-.08,z),(L,.18,.90),{'yellow':'plank','slate':'plank','stone':'greypaver','paint':'chinapost'}[kind],W); board(g,W@T((L/2,-.24,z)),name[::-1],s,.66,bn,INK[bn],'goldpaint',0.,e=min(.56,s/len(name)*.8))
    if kind in('yellow','slate'): eaves(g,fine,L/2,low+.72,L+.5,2.7,.62,(.28,.28),'glazegold' if kind=='yellow' else 'slatetile',.96,W=W,under='plank',beasts=False,bare=True,disc='goldpaint'); lanterns(g,fine,W,.2,L-.2,low+.62,max(2,int(L/1.9)),-.95)
    elif kind=='paint':
        a=('chinapost','chinared','postgreen')[int(r.integers(3))]; twin(g,put_(W,[(.15,-.16,low-.02),(L-.15,-.16,low-.02),(L-.15,-1.55,low-.58),(.15,-1.55,low-.58)]),a); twin(g,put_(W,[(.15,-1.55,low-.58),(L-.15,-1.55,low-.58),(L-.15,-1.57,low-.84),(.15,-1.57,low-.84)]),a,.3); lanterns(g,fine,W,.3,L-.3,low-.70,max(2,int(L/2.4)),-1.35,.20)
    else: [lathe(g,[(0,-.17),(.12,-.12),(.17,0),(.12,.12),(0,.17)],10 if fine else 6,I['innerglass'],c=put_(W,(w*i+.17*(i==0)-.17*(i==n),-.42,low-.3)),cap=False) for i in range(n+1)]
def upper(g,fine,W,L,z0,z1,n,kind,wall,r):
    """storeys above the shops"""
    h=(z1-z0)/n; a,b=put_(W,(0,0,0))[:2],put_(W,(L,0,0))[:2]; side(g,a,b,W[2,3]+z0,W[2,3]+z1,wall,rnd=r.random())
    if kind=='boards':
        fine and [bx(g,(L*(i+.5)/int(L/.85),-.015,(z0+z1)/2),(.045,.03,z1-z0),'timber',W) for i in range(int(L/.85))]; bx(g,(L/2,-.05,z1-.12),(L+.1,.16,.24),'timber',W)
    if kind=='lattice': [bx(g,(L/2,-.05,z0+h*(s+1)-.12),(L,.16,.26),'chinared',W) for s in range(n)]; [bx(g,(min(max(L*i/max(1,round(L/3.4)),.12),L-.12),-.05,(z0+z1)/2),(.24,.16,z1-z0),'chinared',W) for i in range(max(1,round(L/3.4))+1)]
    m=max(1,int(round(L/3.4))); p=L/m
    for s in range(n):
        for i in range(m):
            x=p*(i+.5); zc=z0+h*(s+.5)
            if kind=='lattice': w,hh=p-.5,h*.62; glazed(g,fine,W,x-w/2,x+w/2,zc-hh/2,zc+hh/2,4,(.5,),'plank',.06,y=-.04); fine and fret(g,fine,W,x-w/2,x+w/2,zc+hh/2-.42,zc+hh/2,'plank',-.13)
            else:
                w,hh={'boards':(1.35,1.25),'stone':(1.15,1.9),'paint':(1.7,1.35),'brick':(1.1,1.7)}[kind]; f={'boards':'timber','stone':'jadepaint','paint':'cleanwhite','brick':'jadepaint'}[kind]; hh=min(hh,h*.62); bx(g,(x,-.03,zc),(w+.22,.08,hh+.22),f,W); glazed(g,fine,W,x-w/2,x+w/2,zc-hh/2,zc+hh/2,2,(.5,) if kind!='paint' else (),f,.055,glass='bayglass',y=-.07,rnd=r.random())
                if kind=='brick': bx(g,(x,-.05,zc+hh/2+.26),(w+.5,.14,.16),'brickred',W)
                if kind=='stone': bx(g,(x,-.07,zc+hh/2+.24),(w+.5,.20,.16),wall,W); bx(g,(x,-.07,zc-hh/2-.18),(w+.4,.18,.12),wall,W)
                if kind=='paint' and fine and r.random()<.3: bx(g,(x+w*.85,-.24,zc-.55),(.8,.34,.58),'cleanwhite',W)
def house(g,fine,q,z,h,n,kind,up,wall,top,fronts,name,r):
    """shop-house on its outline. kind: how the ground storey is dressed, up: how the storeys above are, fronts: sides of the outline that face a street"""
    q=ccw(q); low=3.1; N=len(q)
    for i in range(N):
        a,b=q[i],q[(i+1)%N]; L=float(np.linalg.norm(b-a)); W=wall_(a,b,z)
        if L<.4: continue
        if i in fronts:
            k=np.random.default_rng(r.integers(1<<30)); side(g,a,b,z-2.,z+.02,'greypaver'); ground(g,fine,W,L,low,kind,name,k)
            if n>1: upper(g,fine,W,L,low+.86,h,n-1,up,wall,k)
            if n>1 and L>4: blade(g,fine,W,(L-.5) if k.random()<.5 else .5,low+.9+(h-low)*.5,name,min(.62,(h-low-.9)/len(name)*.72),('chinapost','boomyellow','chinared')[int(k.integers(3))],'goldpaint' if k.random()<.6 else 'edgewhite')
            if top[0]=='slate': eaves(g,fine,L/2,z*0+h-.1,L+1.,2.0,.72,(.5,.5),'slatetile',.94,W=W,under='plank',beasts=True,bare=True)
        else: plainwall(g,fine,W,L,0,h,n,wall if wall!='agedwood' else 'greypaver',np.random.default_rng(r.integers(1<<30)))
    if top[0]=='gable': gable(g,q,z+h,top[2],top[1],.5)
    else: clutter(g,fine,q,z+h,wall if wall not in('agedwood',) else 'timber',np.random.default_rng(r.integers(1<<30)),True,top[1])
def houses(rows=(),seed=3):
    """a run of shop-houses. rows: [outline, ground, height, storeys, ground storey, upper storeys, wall, roof, sides that face a street, name]"""
    def make(g,fine):
        r=np.random.default_rng(seed)
        for q,z,h,n,kind,up,wall,top,fr,name in rows: house(g,fine,A_(q),z,h,n,kind,up,wall,top,fr,name,np.random.default_rng(r.integers(1<<30)))
    F,N=both(make); return F,N,[]
MAKE=dict(gonghwachun=gonghwachun,chunggwan=chunggwan,yanjing=yanjing,chinahouses=houses)
