"""Jeondong Cathedral and the priests' house beside it: red walls between grey brick buttresses, a bell tower that carries a twelve-sided lantern and dome, and two stair turrets with domes of their own.
Sizes come from three photographs (front, east side, oblique) whose cameras were solved together; the far end, which none of them shows, follows the aerial view.
Same axes as masonry.py: front = -Y, x right, z up, metres, z=0 the ground before the door, x=0 the middle of the nave. Makers return (far, near, parts)."""
import numpy as np, hanok as H
from kit import *
from parts import I
from masonry import poly,quad,bump,hole,shape,wall,ring,dentil,sash,hip,chimney,frame_y,pt
from brickhalls import panel,arcading,seamed,rake
from cathedral import face,band,splay,grown,line,circle,pier
R,K,S_,G,D,V_,B_,Y_='churchbrick','ashbrick','stone','granite','dark','oldcopper','roofbrown','lilacwood'
YG=-17.95; YT=-17.4; CT=2.3; YP=-20.6; XT,YS=6.6,-16.73; HT=1.4; WA=8.06; WN=3.34; YB=-15.33; YA=14.0; BAY=3.72; Y0=-12.1; RIDGE=16.45; SL=.97; ZE=6.5
def rnd(x,s,w,t): return hole(x,s,w,t,w/2)
def rect(x0,x1,z0,z1): return [(x0,z0),(x1,z0),(x1,z1),(x0,z1)]
def teeth(g,W,x0,x1,z,lite,h=.11,p=.09,step=.17,mat=K,over=.07):
    """course of bricks set on end with gaps between them, under a plain projecting course"""
    if lite: bump(g,W,x0,x1,z,z+h+over,p*.7,mat)
    else: dentil(g,W,x0,x1,z,h,p,step,mat,over)
def drops(g,W,xs,z,mat=K,w=.17,h=.28,p=.09): [(bump(g,W,x-w/2,x+w/2,z,z+h,p,mat),bump(g,W,x-w*.3,x+w*.3,z-h*.4,z,p*.55,mat)) for x in xs]
def orders(g,W,x,z,rs,lite,y=0.,n=17):
    """arch of several rings, each standing further out: rs = [(inner, outer, how far out)]"""
    for a,b,p in rs: ring(g,W,x,z,a,b,-90,90,9 if lite else n,[K],p,y)
def reveal(g,W,A,B,y0,y1,mat): splay(g,W,A,y0,B,y1,mat)
def louvred(g,W,o,y,lite):
    """tall opening closed by sloping boards in a dark frame"""
    x,w,s,t=o['x'],o['w'],o['s'],o['t']; q=shape(o); poly(g,W,q,y+.26,D); band(g,W,q,grown(o,-.075),y,B_); n=5 if lite else 13; a=w/2-.07
    for i in range(n): z=s+.10+(t-s-.42)*i/(n-1); b=a if z<t-o['r'] else a*np.sqrt(max(.05,1-((z+.15-t+o['r'])/o['r'])**2)); quad(g,W,(x-b,y+.02,z),(x+b,y+.02,z),(x+b,y+.22,z+.17),(x-b,y+.22,z+.17),B_); lite or quad(g,W,(x-b,y+.02,z-.03),(x+b,y+.02,z-.03),(x+b,y+.02,z),(x-b,y+.02,z),B_)
def glazed(g,W,o,y,lite,cols=2,rows=5,mat='seamgrey',f=.05):
    """leaded glass in a dark frame"""
    q=shape(o); x,w,s,t,r=o['x'],o['w'],o['s'],o['t'],o['r']; poly(g,W,q,y,'glass'); band(g,W@T((0,-.03,0)),q,grown(o,-f),y,B_)
    if lite: return
    for i in range(1,rows): z=s+(t-r-s)*i/(rows-1); line(g,W,(x-w/2+f,z),(x+w/2-f,z),.022,y-.012,mat)
    for i in range(1,cols): xx=x-w/2+w*i/cols; h=np.sqrt(max(0,(r-f)**2-(xx-x)**2)); line(g,W,(xx,s),(xx,t-r+h),.022,y-.012,mat)
def surround(g,W,o,w,lite,y=0.,p=.015):
    """grey bricks round an opening, their long and short ends toothed into the red wall"""
    A=shape(dict(o,w=o['w']+2*w,t=o['t']+w,r=o['r']+w)); band(g,W,A,shape(o),y,K,p)
    if not lite:
        n=int((o['t']-o['r']-o['s'])/.16); [bump(g,W,*sorted((o['x']+e*(o['w']/2+w-.01),o['x']+e*(o['w']/2+w+.055))),o['s']+j*.16,o['s']+j*.16+.08,p,K,y) for e in(-1,1) for j in range(n)]
LILY=np.array([(.035,.40),(.05,.55),(.12,.565),(.20,.545),(.245,.62),(.205,.71),(.135,.70),(.080,.655),(.062,.71),(.110,.81),(.080,.91),(0,1.0)])
def fleur(g,x,y,z,h,lite,turn=0.):
    """iron finial: a turned foot and a lily of three leaves"""
    lathe(g,[(h*.10,z),(h*.09,z+h*.08),(h*.19,z+h*.17),(h*.20,z+h*.24),(h*.09,z+h*.31),(h*.05,z+h*.38),(h*.09,z+h*.41),(h*.04,z+h*.45)],8,I[D],c=(x,y,0)); P=np.r_[LILY,(LILY*[-1,1])[::-1][1:]]*h
    for r in((0.,) if lite else (0.,np.pi/2)): extrude(g,P,h*.075,I[D],T=T((x,y,z),rz=turn+r)@T((0,h*.0375,0)))
def spire(g,x,y,z,h,lite):
    """post with a turned bud on top"""
    box(g,(x,y,z+h*.25),(h*.16,h*.16,h*.5),0,I[B_]); lathe(g,[(h*.11,z+h*.5),(h*.05,z+h*.55),(h*.11,z+h*.66),(h*.11,z+h*.74),(h*.05,z+h*.82),(h*.055,z+h*.88),(0.,z+h)],6 if lite else 8,I[B_],c=(x,y,0))
def dome(g,x,y,n,L,lite,mat=V_):
    """ribbed metal dome over n sides: L = [(distance of the sides from the middle, height)]"""
    k=1/np.cos(np.pi/n); r0=np.pi/n; lathe(g,[(r*k,z) for r,z in L],n,I[mat],c=(x,y,0),rot=r0,smooth=False,cap=False)
    lathe(g,[(L[0][0]*k-.35,L[0][1]-.02),(L[0][0]*k+.04,L[0][1]-.02),(L[0][0]*k+.04,L[0][1]+.10),(L[0][0]*k-.05,L[0][1]+.10)],n,I[D],c=(x,y,0),rot=r0,smooth=False,cap=False)
    if lite: return
    s=.045; sec=[(-s,-s),(s,-s),(s,s),(-s,s)]
    for i in range(n):
        a=r0+i*2*np.pi/n; c=np.array([np.cos(a),np.sin(a),0]); sweep(g,sec,[np.array([x,y,z])+c*(r*k+.01) for r,z in L],I[mat],up=np.array([-c[1],c[0],0.]),cap=False)
def curve(r,z0,h,n=10,tip=.12):
    """outline of a dome drawn up to a point, steep at the foot"""
    u=np.sin(np.linspace(0,np.pi/2,n+1)); return [(max(tip,r*(1-q**2.4)),z0+h*q) for q in u]
def sided(x,y,a,n):
    """frames of the n walls of a regular tower whose walls stand a from the middle, one of them facing the front; and half their width"""
    return [frame_y((x+np.cos(t)*a,y+np.sin(t)*a),(np.cos(t),np.sin(t))) for t in np.arange(n)*2*np.pi/n-np.pi/2],a*np.tan(np.pi/n)
def steps_out(g,x,y,n,L,mat):
    """courses running round a many-sided tower, each block given as (distance of the sides, from height, to height)"""
    k=1/np.cos(np.pi/n); [lathe(g,[(a*k-.25,z0),(a*k,z0),(a*k,z1),(a*k-.25,z1)],n,I[mat],c=(x,y,0),rot=np.pi/n,smooth=False,cap=False) for a,z0,z1 in L]
def lantern(g,lite):
    """twelve-sided stage over the bell tower: narrow round-headed lights between red colonnettes, a flaring brick cornice, the great dome and an iron cross"""
    n=12; F,h=sided(0,YT,2.18,n)
    for W in F: poly(g,W,rect(-h,h,21.6,22.75),0,'rosebrick'); [bump(g,W,*sorted((e*h,e*(h-.14))),21.6,22.6,.02,K) for e in(-1,1)]
    steps_out(g,0,YT,n,[(2.24,22.62,22.74),(2.32,22.86,23.0)],K); lite or [dentil(g,W,-h,h,22.74,.11,.10,.15,K,.02) for W in F]; k=1/np.cos(np.pi/n); lathe(g,[(2.32*k,23.0),(2.02*k,23.26)],n,I[K],c=(0,YT,0),rot=np.pi/n,smooth=False,cap=False)
    a=2.0; F,h=sided(0,YT,a,n); sp=25.42
    for W in F:
        o=rnd(0,23.2,.66,sp+.33); wall(g,W,-h,h,23.2,26.9,[o],R,.16); band(g,W,grown(o,.10),shape(o),0,K,.03); i=rnd(0,23.36,.40,sp+.10); band(g,W,shape(dict(o,w=.66)),shape(i),.16,K); splay(g,W,shape(i),.16,shape(i),.30,K); j=rnd(0,23.36,.27,sp+.04)
        band(g,W,shape(i),shape(j),.28,B_); poly(g,W,shape(j),.30,'glass'); ring(g,W,0,sp,.37,.50,-90,90,7 if lite else 13,[K],.10)
        if not lite: ring(g,W,0,sp,.24,.30,-90,90,9,[K],.05,.16); bump(g,W,-.012,.012,23.36,sp,.02,B_,.29)
    for t in(np.arange(n)*2*np.pi/n+np.pi/n):
        c=np.array([np.cos(t),np.sin(t)])*(a*k+.02); m=M(); lathe(m,[(.15,23.18),(.15,23.34),(.11,23.44),(.11,24.85) if lite else (.11,23.46)]+([] if lite else [(q,z) for u in np.arange(23.5,24.8,.13) for q,z in((.115,u),(.095,u+.11))])+[(.10,24.9)],8,I[R],c=(c[0],c[1]+YT,0),cap=False); g.merge(m)
        lathe(g,[(.12,24.88),(.13,24.96),(.17,25.16),(.18,25.34),(.18,25.46)],8,I[K],c=(c[0],c[1]+YT,0)); lathe(g,[(.17,23.05),(.17,23.30),(.12,23.36)],8,I[K],c=(c[0],c[1]+YT,0))
    lite or [dentil(g,W,-h,h,26.28,.11,.09,.16,K,.05) for W in F]
    steps_out(g,0,YT,n,[(2.12,26.86,27.02),(2.22,27.14,27.32),(2.36,27.32,27.5),(2.50,27.62,27.80),(2.62,27.80,27.98)],K)
    if not lite: [(dentil(g,W@T((0,-.12,0)),-h-.03,h+.03,27.02,.12,.09,.15,K,.0),dentil(g,W@T((0,-.36,0)),-h-.09,h+.09,27.5,.12,.10,.15,K,.0)) for W in F]
    dome(g,0,YT,n,curve(2.72,28.02,3.65,tip=.42),lite); k=I[D]
    lathe(g,[(.56,31.55),(.54,31.72),(.36,31.86),(.33,32.1),(.22,32.3),(.27,32.5),(.24,32.75),(.13,32.95),(.17,33.1),(.10,33.35),(.045,33.7)],10,I[V_],c=(0,YT,0)); box(g,(0,YT,34.75),(.06,.06,2.3),0,k); box(g,(0,YT,34.95),(1.24,.06,.06),0,k); box(g,(0,YT,36.05),(.025,.025,.6),0,k)
    if not lite:
        for q in(-1,1): W=frame_y((0,YT+q*.02),(0,q)); ring(g,W,0,34.95,.15,.19,0,360,16,[D],.03); [bump(g,W,*sorted((x,x+.13)),34.89,35.01,.04,D) for x in(-.66,.53)]; [line(g,W,(np.cos(t)*.17,34.95+np.sin(t)*.17),(np.cos(t)*.30,34.95+np.sin(t)*.30),.03,-.03,D) for t in np.arange(4)*np.pi/2+np.pi/4]
def tower(g,lite):
    """square bell tower: a wheel window over twin lights at the front, twin louvred openings under a round window on every side"""
    c=CT; L=[(0,-1),(1,0),(0,1),(-1,0)]
    for i,d in enumerate(L):
        W=frame_y((d[0]*c,YT+d[1]*c),d); front=i==0; z0=6.3 if front else 9.0; bel=[rnd(e*.78,14.34,1.04,18.72) for e in(-1,1)]
        panel(g,W,rect(-c,c,13.2,21.65),[shape(o) for o in bel]+[circle(0,19.32,.48,12 if lite else 24)],0,R,.12)
        for o in bel:
            x=o['x']; b=rnd(x,14.34,.80,18.56); band(g,W,shape(o),shape(b),.12,R); splay(g,W,shape(b),.12,shape(b),.30,R); louvred(g,W,b,.30,lite); quad(g,W,(x-.60,-.12,14.20),(x+.60,-.12,14.20),(x+.52,.30,14.46),(x-.52,.30,14.46),S_); bump(g,W,x-.60,x+.60,14.10,14.20,.12,S_)
            ring(g,W,x,18.2,.52,.765,-90,90,7 if lite else 15,[K],.05); lite or ring(g,W,x,18.2,.68,.765,-90,90,15,[K],.09)
        for x0,x1 in((-1.62,-1.30),(-.26,.26),(1.30,1.62)): bump(g,W,x0,x1,14.0,18.06,.05,K); bump(g,W,x0-.03,x1+.03,18.06,18.2,.10,K); bump(g,W,x0,x1,13.55,14.0,.05,K)
        orders(g,W,0,18.98,[(1.58,1.76,.06),(1.76,1.90,.12)],lite,n=27); lite or orders(g,W,0,18.98,[(1.90,1.99,.16)],lite,n=41)
        for a,b,p in((.48,.64,.03),(.64,.81,.09)): ring(g,W,0,19.32,a,b,0,360,12 if lite else 26,[K],p)
        C=circle(0,19.32,.48,12 if lite else 24); splay(g,W,np.r_[C[-1:],C],0,np.r_[C[-1:],C],.24,K); poly(g,W,C,.24,'glass'); ring(g,W,0,19.32,.08,.13,0,360,8,[B_],.05,.22); [line(g,W,(np.cos(t)*.1,19.32+np.sin(t)*.1),(np.cos(t)*.47,19.32+np.sin(t)*.47),.045,.18,B_) for t in np.arange(6 if lite else 10)*2*np.pi/(6 if lite else 10)]
        front or poly(g,W,rect(-c,c,0,13.2),0,K); teeth(g,W,-1.62,1.62,13.28,lite); drops(g,W,(-1.08,-.54,0,.54,1.08),12.98)
        drops(g,W,(-1.68,-1.12,-.56,0,.56,1.12,1.68),20.86); bump(g,W,-c-.05,c+.05,21.12,21.24,.07,K); lite or dentil(g,W,-c-.05,c+.05,21.24,.13,.14,.17,K,.0); bump(g,W,-c-.12,c+.12,21.37,21.50,.16,K); bump(g,W,-c-.24,c+.24,21.50,21.65,.26,K); bump(g,W,-c-.29,c+.29,21.65,21.71,.31,'seamgrey')
        for e in(-1,1): u=e==(1 if d==(-1,0) else -1 if d==(1,0) else 0); pier(g,W,e*2.0,.66,[(.86,.92),(5.95,.82),(12.95,.67),(18.05,.39)] if u else [(6.4,.80),(12.95,.66),(18.05,.38)] if front else [(9.05,.64),(12.95,.62),(18.05,.38)],0. if u else 6.3 if front else 9.0,lite)
        if front:
            tw=[rnd(e*.50,7.0,.62,9.02) for e in(-1,1)]; panel(g,W,rect(-c,c,z0,13.2),[shape(o) for o in tw]+[circle(0,10.62,.72,16 if lite else 32)],0,R,.12)
            for o in tw: glazed(g,W,o,.14,lite,3,8); surround(g,W,o,.17,lite,p=.03); ring(g,W,o['x'],8.71,.40,.49,-90,90,13,[K],.09)
            [bump(g,W,x-.06,x+.06,7.,8.72,.09,K) for x in(-1.0,0,1.0)]; [bump(g,W,x-.10,x+.10,8.72,8.84,.12,K) for x in(-1.0,0,1.0)]
            C=circle(0,10.62,.72,16 if lite else 32); splay(g,W,np.r_[C[-1:],C],0,np.r_[C[-1:],C],.22,B_); poly(g,W,C,.22,'glass'); ring(g,W,0,10.62,.67,.74,0,360,24,['seamgrey'],.05,.13); ring(g,W,0,10.62,.17,.25,0,360,16,[S_],.07,.16); poly(g,W,circle(0,10.62,.10,8),.12,'glass'); [line(g,W,(np.cos(t)*.22,10.62+np.sin(t)*.22),(np.cos(t)*.71,10.62+np.sin(t)*.71),.075,.11,'seamgrey') for t in np.arange(12)*np.pi/6]
            if not lite: [ring(g,W,0,10.62,r,r+.012,0,360,20,[B_],.0,.205,False) for r in(.40,.55)]
            for a,b,p in((.72,.84,.02),(.84,.98,.05),(.98,1.13,.09)): ring(g,W,0,10.62,a,b,0,360,14 if lite else 34,[K],p)
            orders(g,W,0,10.72,[(1.36,1.50,.06),(1.50,1.63,.12)],lite,n=27); [bump(g,W,*sorted((e*1.38,e*1.63)),6.4,10.6,.06,K) for e in(-1,1)]; [bump(g,W,*sorted((e*1.32,e*1.66)),10.58,10.74,.15,K) for e in(-1,1)]
    g.add(np.array([(-2.6,YT-2.6,21.71),(2.6,YT-2.6,21.71),(2.6,YT+2.6,21.71),(-2.6,YT+2.6,21.71)]),[[0,1,2,3]],None,I['seamgrey'],.5); lantern(g,lite)
def room(g,W,x0,x1,z0,z1,y0,y1,mat,floor=G):
    """inside of a porch: back and side walls, ceiling and floor"""
    poly(g,W,rect(x0,x1,z0,z1),y1,mat); quad(g,W,(x0,y0,z0),(x0,y1,z0),(x0,y1,z1),(x0,y0,z1),mat); quad(g,W,(x1,y1,z0),(x1,y0,z0),(x1,y0,z1),(x1,y1,z1),mat); quad(g,W,(x0,y1,z1),(x1,y1,z1),(x1,y0,z1),(x0,y0,z1),mat); quad(g,W,(x0,y0,z0),(x1,y0,z0),(x1,y1,z0),(x0,y1,z0),floor)
def leaves(g,W,x,w,s,t,y,mat,lite):
    """double door with sunk panels"""
    bump(g,W,x-w/2,x+w/2,s,t,.03,mat,y); lite or [bump(g,W,x+e*w/4-w*.17,x+e*w/4+w*.17,s+(t-s)*a,s+(t-s)*b,.025,mat,y-.03) for e in(-1,1) for a,b in((.05,.24),(.28,.47),(.52,.95))]; lite or bump(g,W,x-.012,x+.012,s,t,.005,D,y-.03)
def portal(g,lite):
    """great doorway in its own block before the tower: seven rings of brick over ranks of thin shafts, a pierced balustrade and two small shrines above it"""
    W=face(-YP,(0,-1)); X=2.70; sp=3.56; rs=np.linspace(2.06,.98,8); o=[rnd(0,.02,2*r,sp+r) for r in rs]; q=shape(o[0]); n=len(q)
    P=np.r_[[(-X,0),(q[0][0],0)],q[2:][::-1],[(q[1][0],0),(X,0),(X,6.0),(-X,6.0)]]; poly(g,W,P,0,R); [quad(g,W,*v,K) for v in(((-X,1.0,0),(-X,0,0),(-X,0,6.),(-X,1.0,6.)),((X,0,0),(X,1.0,0),(X,1.0,6.),(X,0,6.)))]
    [bump(g,W,*sorted((e*2.05,e*2.22)),.0,3.50,.03,K) for e in(-1,1)]
    for i in range(7):
        a,b=shape(o[i]),shape(o[i+1]); d=.125*i; splay(g,W,a,d,a,d+.125,K); band(g,W,a,b,d+.125,K)
        if not lite:
            r=(rs[i]+rs[i+1])/2+.045; t=np.linspace(0,np.pi,19); m=M(); sweep(m,[(np.cos(u)*.058,np.sin(u)*.058) for u in np.arange(8)*np.pi/4],[(np.cos(u)*r,d+.075,sp+np.sin(u)*r) for u in t],I[K],up=(0,1.,0),cap=False); g.merge(m,W)
            for e in(-1,1): m=M(); lathe(m,[(.085,.88),(.085,.96),(.052,1.04),(.052,3.22),(.075,3.28),(.075,3.34),(.095,3.44),(.10,3.56)],7,I[K],c=(e*r,d+.075,0),cap=False); g.merge(m,W)
        for e in(-1,1): x0,x1=sorted((e*(rs[i+1]-.0),e*(rs[i]+.05))); bump(g,W,x0,x1,0,.88,.10,G,d+.125); lite or bump(g,W,x0,x1,3.36,3.56,.07,K,d+.125)
    ring(g,W,0,sp,2.06,2.16,-90,90,13 if lite else 41,[K],.08); A=shape(o[7]); splay(g,W,A,.875,A,1.5,K); room(g,W,-1.35,1.35,.60,4.9,1.5,3.6,R); j=rnd(0,.60,1.75,4.0); band(g,W,grown(j,.22),shape(j),3.55,K,.05); poly(g,W,shape(j),3.52,Y_); leaves(g,W,0,1.72,.60,3.1,3.50,Y_,lite)
    for i in range(4): H.ashlar(g,np.eye(4),-1.72+.07*i,1.72-.07*i,YP-1.02+.34*i,YP+1.6,0,.15*(i+1),G,'slab')
    for e in(-1,1):
        x=e*2.43; bump(g,W,x-.27,x+.27,0,.86,.17,G); bump(g,W,x-.31,x+.31,.0,.42,.20,G); bump(g,W,x-.24,x+.24,.86,5.5,.12,K); bump(g,W,x-.29,x+.29,5.5,5.62,.17,K); bump(g,W,x-.33,x+.33,5.62,5.84,.22,K); E=face(X,(e,0)); u=sorted((e*YP,e*(YP+.95))); bump(g,E,*u,0,.86,.08,G); bump(g,E,u[0],u[1],5.5,5.84,.08,K)
    teeth(g,W,-X,X,5.72,lite,.10,.07,.16);
    for z0,z1,p,m in((5.89,6.05,.12,K),(6.05,6.17,.17,K),(6.17,6.33,.26,S_)): H.ashlar(g,np.eye(4),-X-p,X+p,YP-p,YT-CT+.1,z0,z1,m,m)
    # balustrade
    F=W@T((0,.12,0)); cs=[(i-2.5)*.475 for i in range(6)]; z=6.86; poly_=rect(-1.44,1.44,6.42,7.16)
    if lite: poly(g,F,poly_,0,K); [poly(g,F,circle(x,z,.15,8),-.012,D) for x in cs]
    else:
        def foil(x):
            from shapely.geometry import Point; from shapely.ops import unary_union
            u=unary_union([Point(x+np.cos(t)*.085,z+np.sin(t)*.085).buffer(.078,3) for t in np.arange(4)*np.pi/2]+[Point(x,z).buffer(.08,2)]); return np.array(u.exterior.coords)[:-1]
        cut=[foil(x) for x in cs]; panel(g,F,poly_,cut,0,K,.18); panel(g,frame_y((0,YP+.30),(0,1)),poly_,cut,0,K,.0); [ring(g,F,x,z,.185,.232,0,360,16,[K],.045) for x in cs]
    H.ashlar(g,np.eye(4),-1.5,1.5,YP+.04,YP+.38,6.33,6.44,K,K); teeth(g,F,-1.44,1.44,7.10,lite,.08,.06,.15); H.ashlar(g,np.eye(4),-1.5,1.5,YP+.03,YP+.40,7.18,7.32,K,S_)
    for e in(-1,1):
        x,y=e*1.93,YP+.42; H.ashlar(g,np.eye(4),x-.52,x+.52,y-.42,y+.5,6.33,6.48,'slate','slate'); H.ashlar(g,np.eye(4),x-.29,x+.29,y-.24,y+.4,6.48,7.62,K,K)
        for f in((0,-1),(e,0)):
            w=face(-(y-.24) if f[0]==0 else (x*e+.29),f); c=x if f[0]==0 else e*(y+.02); ring(g,w,c,7.42,.27,.47,-90,90,11,[K],.18);
            for q in(-1,1): m=M(); lathe(m,[(.125,6.48),(.125,6.58),(.095,6.64),(.095,7.28),(.13,7.34),(.14,7.44)],8,I[K],c=(c+q*.37,-.10,0),cap=False); g.merge(m,w)
            bump(g,w,c-.52,c+.52,7.42,7.66,.20,K); q=[(c-.54,7.66),(c+.54,7.66),(c+.36,8.02),(c-.36,8.02)]; quad(g,w,(q[0][0],-.22,7.66),(q[1][0],-.22,7.66),(q[2][0],.0,8.02),(q[3][0],.0,8.02),S_)
        H.ashlar(g,np.eye(4),x-.46,x+.46,y-.38,y+.42,7.64,7.76,K,S_); H.ashlar(g,np.eye(4),x-.37,x+.37,y-.30,y+.36,7.76,8.12,K,K); H.ashlar(g,np.eye(4),x-.42,x+.42,y-.35,y+.40,8.12,8.24,K,K); q=1/np.cos(np.pi/8)
        lathe(g,[(.33*q,8.24),(.33*q,8.86),(.38*q,8.90)],8,I[K],c=(x,y,0),rot=np.pi/8,smooth=False); lathe(g,[(.42*q,8.90),(.42*q,8.98),(.40*q,9.12),(.31*q,9.30),(.17*q,9.45),(.10*q,9.50)],8,I['limestone'],c=(x,y,0),rot=np.pi/8,smooth=False)
        if lite: lathe(g,[(.10,9.5),(.09,9.8),(.02,10.02)],6,I['limestone'],c=(x,y,0))
        else: [box(g,(x+a*.06,y+b*.06,9.62),(.04,.04,.24),0,I['limestone']) for a in(-1,1) for b in(-1,1)]; lathe(g,[(.12,9.72),(.12,9.77),(.06,9.90),(.015,10.04)],6,I['limestone'],c=(x,y,0))
def turret(g,s,lite):
    """stair turret beside the gable: a square shaft held by stepped buttresses, turning into an eight-sided lantern under a dome"""
    x=s*XT; F,_=sided(x,YS,HT,4); low=-.9
    for i,W in enumerate(F):
        o_=(i==1 and s>0) or (i==3 and s<0); front=i==0; z0=low if front or o_ else 6.0
        hs=[hole(0,2.42,.36,3.25),hole(0,4.86,.36,5.70),hole(0,8.10,.36,8.95)] if front else [rnd(0,8.1,.62,9.75)] if i==2 else []
        if front: panel(g,W,rect(-HT,HT,z0,9.9),[shape(o) for o in hs],0,K,.20)
        else: wall(g,W,-HT,HT,z0,9.9,hs,K,.2)
        for o in hs:
            poly(g,W,shape(o),.20,'glass'); bump(g,W,o['x']-.025,o['x']+.025,o['s'],o['t']-o['r'],.03,B_,.20); bump(g,W,o['x']-o['w']/2,o['x']+o['w']/2,(o['s']+o['t'])/2-.02,(o['s']+o['t'])/2+.02,.03,B_,.20)
            if front: bump(g,W,-.24,.24,o['t'],o['t']+.12,.03,K); bump(g,W,-.24,.24,o['s']-.10,o['s'],.05,K); lite or [bump(g,W,k*.09-.03,k*.09+.03,o['s']-.17,o['s']-.10,.05,K) for k in range(-2,3)]
            else: ring(g,W,0,9.44,.31,.50,-90,90,11,[K],.05)
        if z0<0: bump(g,W,-HT,HT,z0,.84,.09,G); teeth(g,W,-HT,HT,6.45,lite,.12,.09); bump(g,W,-HT,HT,6.64,6.72,.05,K)
        if front or o_: [pier(g,W,e*1.07,.62,[(.84,.70),(3.35,.61),(5.85,.50),(9.55,.30)],low,lite) for e in(-1,1)]
        else: i==2 and [pier(g,W,e*1.07,.60,[(6.4,.5),(9.55,.30)],6.0,lite) for e in(-1,1)]
    a=HT; b=a*np.tan(np.pi/8)
    for i,W in enumerate(F): poly(g,W,[(-a,9.9),(a,9.9),(b,10.62),(-b,10.62)],0,K)
    for ex in(-1,1):
        for ey in(-1,1): P=np.array([(x+ex*a,YS+ey*a,9.9),(x+ex*a,YS+ey*b,10.62),(x+ex*b,YS+ey*a,10.62)]); P=P if np.cross(P[1]-P[0],P[2]-P[0])@[ex,ey,0]>0 else P[::-1]; g.add(P,[[0,1,2]],[[(0,0),(1.1,.7),(0,1.1)]],I[K],.5)
    steps_out(g,x,YS,8,[(a+.05,10.58,10.68),(a+.17,10.80,10.94)],K); k=1/np.cos(np.pi/8); lathe(g,[((a+.17)*k,10.94),((a-.02)*k,11.08)],8,I[K],c=(x,YS,0),rot=np.pi/8,smooth=False,cap=False); O,h=sided(x,YS,a-.03,8); lite or [dentil(g,W@T((0,-.05,0)),-h-.02,h+.02,10.68,.12,.10,.15,K,.0) for W in O]
    for W in O:
        o=rnd(0,11.55,.42,12.90); wall(g,W,-h,h,10.98,13.95,[o],K,.24); poly(g,W,shape(o),.24,'glass'); band(g,W,shape(o),grown(o,-.06),.22,B_); bump(g,W,-.21,.21,12.2,12.24,.03,B_,.24); ring(g,W,0,12.69,.21,.36,-90,90,9,[K],.045); bump(g,W,-.28,.28,11.46,11.55,.05,K)
        for z0,z1,w in((11.06,11.44,h-.15),(13.10,13.30,h-.12),(13.50,13.72,h-.12)): poly(g,W,rect(-w,w,z0,z1),-.008,R)
        lite or dentil(g,W,-h,h,13.34,.09,.07,.15,K,.05)
    steps_out(g,x,YS,8,[(a+.05,13.78,13.92),(a+.15,14.04,14.18),(a+.27,14.18,14.32)],K); lite or [dentil(g,W@T((0,-.10,0)),-h-.04,h+.04,13.92,.12,.09,.15,K,.0) for W in O]
    dome(g,x,YS,8,curve(1.77,14.36,2.52,tip=.18),lite); fleur(g,x,YS,16.80,1.5,lite)
    q=(s*5.94,-18.24); box(g,(*q,5.4),(.13,.13,10.8),0,I[B_]); lite or [box(g,(*q,z),(.19,.19,.07),0,I[B_]) for z in np.arange(.6,10.6,1.9)]
def gable(g,s,lite):
    """end of the nave beside the tower: an arched door, a row of rings, a round-headed window and a small round window under the sloping cornice"""
    W=face(-YG,(0,-1)); X=lambda x:s*x; top=lambda x:RIDGE-.10-SL*x; cx=X(4.0); door=rnd(cx,.0,2.22,4.66); win=rnd(X(4.02),7.32,.74,8.92); q=shape(door)
    P=[(X(1.9),0),(X(5.62),0),(X(5.62),top(5.62)),(X(1.9),top(1.9))]; dz=q[2:]; lo,hi=sorted((X(1.9),X(5.62))); zl,zh=(top(1.9),top(5.62)) if s>0 else (top(5.62),top(1.9))
    panel(g,W,np.r_[[(lo,0),(q[0][0],0)],dz[::-1],[(q[1][0],0),(hi,0),(hi,zh),(lo,zl)]],[shape(win),circle(X(3.45),10.92,.38,12 if lite else 24)],0,R,.14)
    # door: three rings stepping in, then the vestibule
    o=[dict(door,w=2*r,t=3.55+r,r=r) for r in(1.11,.98,.86,.74)]
    for i in range(3): a,b=shape(o[i]),shape(o[i+1]); splay(g,W,a,.14*i,a,.14*i+.14,K); band(g,W,a,b,.14*i+.14,K); lite or [bump(g,W,*sorted((cx+e*(o[i+1]['w']/2),cx+e*(o[i]['w']/2+.02))),.0,.84,.05,G,.14*i+.14) for e in(-1,1)]
    A=shape(o[3]); splay(g,W,A,.42,A,.8,K); ring(g,W,cx,3.55,1.11,1.21,-90,90,11 if lite else 31,[K],.07); room(g,W,cx-.95,cx+.95,.60,4.7,.8,2.5,R); leaves(g,W,cx+s*.18,1.05,.60,3.0,2.5,Y_,lite)
    for i in range(4): H.ashlar(g,np.eye(4),*sorted((X(2.35),X(5.18))),YG-1.10+.34*i,YG+.9,0,.15*(i+1),G,'slab')
    a,b=sorted((X(2.3),X(5.3))); [bump(g,W,*sorted((X(u),X(v))),0,.84,.08,G) for u,v in((2.3,2.86),(5.14,5.3))]
    teeth(g,W,a,b,5.70,lite); teeth(g,W,a,b,6.50,lite,.12); bump(g,W,a,b,6.42,6.50,.04,K); bump(g,W,a,b,5.88,5.95,.04,K)
    for i in range(6): c=X(2.62+.525*i); ring(g,W,c,6.19,.17,.235,0,360,8 if lite else 18,[K],.05); lite or [ring(g,W,c+np.cos(t)*.085,6.19+np.sin(t)*.085,.065,.095,0,360,8,[K],.025) for t in np.arange(4)*np.pi/2]
    glazed(g,W,win,.16,lite,3,4); surround(g,W,win,.20,lite,p=.02); x,sp=win['x'],8.55; ring(g,W,x,sp,.60,.72,-90,90,7,[R],.03); ring(g,W,x,sp,.72,.86,-90,90,11 if lite else 23,[K],.08); bump(g,W,x-.66,x+.66,7.12,7.32,.04,K)
    for u,v in((a,x-.72),(x+.72,b)): v>u and (bump(g,W,u,v,8.47,8.58,.07,K),lite or dentil(g,W,u,v,8.38,.09,.05,.16,K,.0))
    teeth(g,W,a,b,10.0,lite); C=circle(X(3.45),10.92,.38,12 if lite else 24); poly(g,W,C,.16,'glass'); ring(g,W,X(3.45),10.92,.38,.52,0,360,12 if lite else 24,[K],.03); ring(g,W,X(3.45),10.92,.52,.64,0,360,12 if lite else 30,[K],.08); ring(g,W,X(3.45),10.92,.33,.38,0,360,12,[B_],.04,.14); bump(g,W,X(3.45)-.02,X(3.45)+.02,10.56,11.28,.03,B_,.16); bump(g,W,X(3.45)-.36,X(3.45)+.36,10.90,10.94,.03,B_,.16)
    f=[(X(5.72),top(5.72)),(X(2.2),top(2.2))]; f=f if s<0 else f[::-1]; rake(g,W,f,[(.62,.76,.05,K),(.24,.42,.12,K),(.0,.24,.24,K)],lite)
    if not lite:   # teeth under the sloping cornice
        for i in range(19): x=2.42+i*.17; z=top(x)-.52; quad(g,W,*(lambda p:p if s>0 else [p[1],p[0],p[3],p[2]])([(X(x),-.11,z+.05),(X(x+.09),-.11,z-.04),(X(x+.09),-.11,z+.10),(X(x),-.11,z+.19)]),K)
    bump(g,W,*sorted((X(5.05),X(5.72))),10.42,10.92,.24,K)
    # the part of the nave behind the gable that is as wide as the gable itself
    E=face(5.62,(s,0)); u=sorted((s*YG,s*(YB+.05))); poly(g,E,rect(*u,6.0,top(5.62)),0,R); B=face(YB+.05,(0,1)); poly(g,B,[(-X(WN),9.3),(-X(5.62),8.0),(-X(5.62),top(5.62)-.1),(-X(WN),top(WN)-.1)],0,R)
    e=5.95; slope_=[(s*e,YG-.30,RIDGE-SL*e+.05),(s*e,YB+.35,RIDGE-SL*e+.05),(0,YB+.35,RIDGE+.05),(0,YG-.30,RIDGE+.05)]; seam(g,slope_,lite); gutter(g,s,e,YG-.3,YB+.35,RIDGE-SL*e-.06,lite)
def seam(g,P,lite,step=.72,mat=V_): P=np.array(P,float); P=P if np.cross(P[1]-P[0],P[3]-P[0])[2]>0 else P[[1,0,3,2]]; seamed(g,P,mat,step,lite)
def gutter(g,s,x,y0,y1,z,lite): box(g,(s*(x+.02),(y0+y1)/2,z+.02),(.17,abs(y1-y0),.17),0,I[B_]); lite or box(g,(s*(x+.10),(y0+y1)/2,z+.10),(.04,abs(y1-y0),.03),0,I[B_])
def spout(g,W,u,out,z,low,lite):
    """rainwater pipe: bends back from the gutter to the wall and runs down it, with a small leaf finial on the gutter"""
    bump(g,W@T((0,-out,0)),u-.05,u+.05,z-.05,z+.30,.10,D); lite or bump(g,W@T((0,-out,0)),u-.12,u+.12,z+.14,z+.20,.06,D)
    quad(g,W,(u-.06,-out-.02,z-.02),(u+.06,-out-.02,z-.02),(u+.06,-out+.08,z),(u-.06,-out+.08,z),B_); a,b=np.array([-out+.04,z-.05]),np.array([-.14,z-.62])
    for x,e in((u-.06,-1),(u+.06,1)): P=[(x,a[0]-.06,a[1]),(x,b[0]-.06,b[1]),(x,b[0]+.06,b[1]),(x,a[0]+.06,a[1])]; quad(g,W,*(P if e<0 else P[::-1]),B_)
    quad(g,W,(u-.06,b[0]-.06,b[1]),(u+.06,b[0]-.06,b[1]),(u+.06,a[0]-.06,a[1]),(u-.06,a[0]-.06,a[1]),B_); bump(g,W,u-.06,u+.06,low,z-.60,.12,B_,-.08); lite or [bump(g,W,u-.09,u+.09,q,q+.07,.15,B_,-.07) for q in np.arange(low+.7,z-.8,1.9)]
def aisle_window(g,W,x,lite,w=1.04,s=2.72,t=5.25):
    o=rnd(x,s,w,t); glazed(g,W,o,.20,lite,3,6); surround(g,W,o,.20,lite); sp=t-w/2; orders(g,W,x,sp,[(w/2+.0,w/2+.13,.03),(w/2+.16,w/2+.28,.07),(w/2+.31,w/2+.44,.12)],lite,n=21); bump(g,W,x-.80,x+.80,s-.18,s,.07,K); quad(g,W,(x-w/2,-.05,s),(x+w/2,-.05,s),(x+w/2,.18,s+.10),(x-w/2,.18,s+.10),S_); return o
def aisle_wall(g,W,a,b,xs,low,lite,door=None):
    """one stretch of aisle wall: windows at xs, an impost course between them, the eaves courses and the granite foot"""
    O=[rnd(x,2.72,1.04,5.25) for x in xs]; d=[] if door is None else [rnd(door,.80,1.62,4.40)]; wall(g,W,a,b,.0,ZE,O+d,R,.22); [aisle_window(g,W,x,lite) for x in xs]
    z=4.68; cut=sorted([(x-.96,x+.96) for x in xs]+([] if door is None else [(door-1.86,door+1.86)])); u=a
    for p,q in cut+[(b,b)]:
        if p>u+.05: bump(g,W,u,p,z+.09,z+.19,.08,K); lite or dentil(g,W,u,p,z,.09,.05,.16,K,.0)
        u=q
    bump(g,W,a,b,low,.80,.08,G); bump(g,W,a,b,.80,.86,.05,G); bump(g,W,a,b,5.86,5.98,.05,K); teeth(g,W,a,b,6.0,lite,.11,.12,.16); bump(g,W,a,b,6.22,6.36,.20,K); bump(g,W,a,b,6.36,ZE,.30,K)
    if door is not None:
        x=door; o=d[0]; sp=o['t']-o['r']; [ring(g,W,x,sp,.81+p,.81+q,-90,90,9 if lite else 23,[K],h) for p,q,h in((.0,.17,.03),(.20,.36,.08),(.39,.55,.13))]; poly(g,W,shape(o),.22,R); [bump(g,W,*sorted((x+e*.81,x+e*1.36)),.80,sp-.12,.04,K) for e in(-1,1)]; [bump(g,W,*sorted((x+e*.78,x+e*1.40)),sp-.12,sp,.14,K) for e in(-1,1)]
        bump(g,W,x-.80,x+.80,3.28,3.42,.10,Y_,.20); leaves(g,W,x,1.56,.80,3.28,.19,Y_,lite); lite or arcading(g,W,a+.30,b-.30,5.30,5.86,.52,.07,K)
        for i in range(4): bump(g,W,x-1.0-.0*i,x+1.0,low,.66-.2*i,.50+.32*i,G); [bump(g,W,*sorted((x+e*1.0,x+e*1.42)),low,.92,.62,G) for e in(-1,1)] if i==0 else None
def W0(s): return np.array([[0,s,0,0],[s,0,0,0],[0,0,1,0],[0,0,0,1.]])   # (along the wall, away from the axis, up)
def flank(g,s,lite):
    """long side: seven bays of aisle under a lean-to roof, with the clerestory above"""
    W=face(WA,(s,0)); C=face(WN,(s,0)); low=-.9; c=lambda y:s*y; ys=[Y0+BAY*k for k in range(8)]; ed=[YB]+ys[:7]+[YA]
    for k in range(8):
        a,b=sorted((c(ed[k]),c(ed[k+1]))); m=(ys[k]-BAY/2) if k else (YB+ys[0])/2-.05; door=k==3
        aisle_wall(g,W,a,b,[] if door else [c(m)],low,lite,c(m) if door else None)
    for k,y in enumerate(ys): k<7 and pier(g,W,c(y),.50,[(.82,.74),(3.72,.64),(5.45,.40)],low,lite)
    e=WA+.46; zc=9.72; k_=(zc-ZE-.05)/(e-WN); seam(g,[(s*e,YB,ZE+.08),(s*e,YA,ZE+.08),(s*WN,YA,zc),(s*WN,YB,zc)],lite); gutter(g,s,e,YB,YA,ZE+.02,lite); [spout(g,W,c(y),.50,ZE-.05,.0,lite) for y in(ys[1]-.42,ys[3]-.42,ys[5]-.42)]
    for k in range(8):   # clerestory
        a,b=sorted((c(ed[k] if k else YB),c(ed[k+1]))); m=(ys[k]-BAY/2) if k else (YB+ys[0])/2-.02; O=[rnd(c(m+q*.83),10.06,.54,11.32) for q in(-1,1)]; wall(g,C,a,b,9.3,12.35,O,R,.18); light(g,C,O,a,b,lite)
        k<7 and pier(g,C,c(ys[k]),.52,[(9.8,.30),(11.55,.26)],9.4,lite); lite or k<7 and spout(g,C,c(ys[k]),.42,12.42,9.9,lite)
    e=WN+.46; seam(g,[(s*e,YB,RIDGE-SL*e),(s*e,YA,RIDGE-SL*e),(0,YA+.6,RIDGE),(0,YB,RIDGE)],lite); quad(g,W0(s),*[(c(YB),WN+.28,12.36),(c(YA),WN+.28,12.36),(c(YA),e,RIDGE-SL*e-.02),(c(YB),e,RIDGE-SL*e-.02)][::s],B_); gutter(g,s,e,YB,YA,RIDGE-SL*e-.10,lite)
def light(g,W,O,a,b,lite):
    """round-headed clerestory lights with their hoods, sill course and eaves"""
    for o in O: x=o['x']; glazed(g,W,o,.16,lite,2,4); surround(g,W,o,.11,lite); ring(g,W,x,11.05,.40,.54,-90,90,7 if lite else 15,[K],.08)
    u=a
    for p,q in [(o['x']-.54,o['x']+.54) for o in O]+[(b,b)]: p>u+.05 and bump(g,W,u,p,10.97,11.09,.07,K); u=q
    bump(g,W,a,b,9.86,9.98,.09,K); bump(g,W,a,b,11.76,11.86,.05,K); teeth(g,W,a,b,11.88,lite,.11,.12,.16); bump(g,W,a,b,12.08,12.22,.20,K); bump(g,W,a,b,12.22,12.36,.30,K)
def east_end(g,lite):
    """round end: the aisle runs on behind the altar in seven sides, the clerestory follows it, and a low round chapel stands behind"""
    n=7; t=np.linspace(0,np.pi,n+1); at=lambda r,a:np.array([np.cos(a)*r,YA+np.sin(a)*r]); low=-.9; k=WA/np.cos(np.pi/2/n)*0+WA
    for i in range(n):
        for r,kind in((k,'a'),(WN,'c')):
            p,q=at(r,t[i]),at(r,t[i+1]); L=np.hypot(*(q-p)); d=(q-p)/L; W=frame_y(tuple(p),(d[1],-d[0]))
            if kind=='a': aisle_wall(g,W,0,L,[] if i==3 else [L/2],low,lite)
            else: O=[rnd(L/2,10.06,.54,11.32)]; wall(g,W,0,L,9.3,12.35,O,R,.18); light(g,W,O,0,L,lite)
        zc=9.72; ez=RIDGE-SL*(WN+.46); P=[(*at(WA+.47,t[i]),ZE+.08),(*at(WA+.47,t[i+1]),ZE+.08),(*at(WN,t[i+1]),zc),(*at(WN,t[i]),zc)]; seamed(g,np.array(P),V_,.72,lite); seamed(g,np.array([(*at(WN+.47,t[i]),ez),(*at(WN+.47,t[i+1]),ez),(0,YA+.61,RIDGE),(0,YA+.60,RIDGE)]),V_,.72,lite); p,q=at(WN+.28,t[i]),at(WN+.28,t[i+1]); u,v=at(WN+.47,t[i]),at(WN+.47,t[i+1]); g.add(np.array([(*p,12.36),(*q,12.36),(*v,ez-.02),(*u,ez-.02)]),[[0,1,2,3]],None,I[B_],.5)
        for r,z in((WA+.47,ZE+.02),(WN+.47,ez-.10)): a,b=np.array([*at(r,t[i]),z]),np.array([*at(r,t[i+1]),z]); d=b-a; l=np.linalg.norm(d); box(g,(0,0,0),(l+.05,.17,.17),0,I[B_],T=T((a+b)/2,rz=np.arctan2(d[1],d[0])))
    for i,a in enumerate(t): W=frame_y(tuple(at(WA-.05,a)),(np.cos(a),np.sin(a))); pier(g,W,0,.52,[(.82,.78),(3.72,.68),(5.45,.44)],low,lite); pier(g,frame_y(tuple(at(WN-.02,a)),(np.cos(a),np.sin(a))),0,.40,[(9.8,.28),(11.55,.24)],9.4,lite)
    fleur(g,0,YA+.55,RIDGE-.02,1.5,lite,0.)
    r=3.7; y0,y1=20.6,25.0; ez=4.55; ap=6.35; m=5; u=np.linspace(0,np.pi,m+1); A=[(r,y0)]+[(np.cos(a)*r,y1+np.sin(a)*r) for a in u]+[(-r,y0)]; E=[(r+.4,y0)]+[(np.cos(a)*(r+.42),y1+np.sin(a)*(r+.42)) for a in u]+[(-r-.4,y0)]
    for i in range(len(A)-1):
        p,q=np.array(A[i]),np.array(A[i+1]); L=np.hypot(*(q-p)); d=(q-p)/L; W=frame_y(tuple(p),(d[1],-d[0])); xs=[L/2] if i not in(0,m+1) else [L*.62 if i==0 else L*.38]; O=[rnd(x,1.75,.78,3.45) for x in xs]; wall(g,W,0,L,0,ez,O,R,.2)
        for o in O: glazed(g,W,o,.18,lite,2,4); surround(g,W,o,.16,lite); ring(g,W,o['x'],3.06,.56,.70,-90,90,11,[K],.08); bump(g,W,o['x']-.6,o['x']+.6,1.6,1.75,.06,K)
        bump(g,W,0,L,low,.80,.08,G); teeth(g,W,0,L,ez-.45,lite,.10,.10); bump(g,W,0,L,ez-.26,ez,.20,K); i and pier(g,W,0,.46,[(.82,.60),(2.9,.48),(3.9,.30)],low,lite)
        a,b=np.array([*E[i],ez+.05]),np.array([*E[i+1],ez+.05]); c=np.array([0,y1,ap]); f=np.array([0,y0,ap])
        if i in(0,m+1): P=[a,b,c,f] if i==0 else [a,b,f,c]; seamed(g,np.array(P),V_,.72,lite)
        else: seamed(g,np.array([a,b,c+[0,.01,0],c]),V_,.72,lite)
        dd=b-a; l=np.linalg.norm(dd); box(g,(0,0,0),(l+.05,.16,.16),0,I[B_],T=T((a+b)/2-[0,0,.05],rz=np.arctan2(dd[1],dd[0])))
def jeondong(lite=False):
    S=H.Scene(); g=S.g('b'); N=g if lite else S.g('tower'); tower(N,lite); portal(N,lite)
    for s in(-1,1): turret(N,s,lite); gable(g,s,lite); flank(g,s,lite)
    east_end(g,lite); box(g,(0,(YB+YA)/2-.2,RIDGE+.04),(.24,YA-YB+1.6,.12),0,I[V_]); return S
def jeondong_():
    return jeondong(True),jeondong(),[pt('cupola',0,YT-2.75,29.0),pt('lantern12',.55,YT-2.15,24.2),pt('louvre',.78,YT-CT-.1,16.5),pt('rosewindow',0,YT-CT-.1,10.62),pt('balustrade4',0,YP-.05,6.86),pt('archivolt',1.35,YP-.1,5.0),pt('buttress',XT+1.07,YS-HT-.6,4.6),pt('stairturret',XT,YS-HT-.1,12.2),pt('clerestory',WN+.1,-.2,10.8,(1,0,0))]
def lattice(g,W,x0,x1,z0,z1,y,mat,lite,n=5):
    """parapet of bricks set with cross-shaped gaps"""
    if lite: poly(g,W,rect(x0,x1,z0,z1),y,mat); return
    k=max(2,round((x1-x0)/.21)); w=(x1-x0)/k; h=(z1-z0)/n
    for j in range(n): [bump(g,W,x0+w*i,x0+w*(i+1),z0+h*j,z0+h*(j+1),.11,mat,y) for i in range(k) if (i+j)%2==0]
    [bump(g,W,x0,x1,z,z+.03,.10,mat,y) for z in np.linspace(z0,z1,n+1)]
def coarse(g,W,x0,x1,z0,z1,y,k=2.6):
    """rubble masonry; k: how much smaller than life the stones of the picture are laid"""
    P=[(x0,z0),(x1,z0),(x1,z1),(x0,z1)]; g.add(np.array([(x,y,z) for x,z in P])@W[:3,:3].T+W[:3,3],[[0,1,2,3]],[[(x*k,z*k) for x,z in P]],I['fieldstone'],.5)
def priests_house(lite=False):
    """two-storey brick house on a stone basement: arched verandas at both ends, a porch with a balcony over it, a sheet roof with dormers"""
    S=H.Scene(); g=S.g('b'); a,b=9.45,6.7; B=R; low=-.6; z1,z2,ze=2.65,6.56,9.95; vd=1.9
    F=[(frame_y((0,-b),(0,-1)),a),(frame_y((a,0),(1,0)),b),(frame_y((0,b),(0,1)),a),(frame_y((-a,0),(-1,0)),b)]; LO=((z1,z2,3.70,5.59),(z2,ze,7.56,9.23))
    def arch(W,o): sp=o['t']-o['r']; ring(g,W,o['x'],sp,o['w']/2,o['w']/2+.17,-90,90,9 if lite else 17,[B],.05); ring(g,W,o['x'],sp,o['w']/2+.19,o['w']/2+.33,-90,90,9 if lite else 21,[B],.09); [bump(g,W,*sorted((o['x']+e*(o['w']/2-.06),o['x']+e*(o['w']/2+.36))),sp-.18+.09*k,sp-.09+.09*k,.09+.05*k,B) for e in(-1,1) for k in(0,1)]
    def head_(o,k): return shape(dict(o,w=o['w']+2*k*.9,t=o['t']+k))[2:]
    def flat_(W,x,s,w,h):
        o=hole(x,s,w,s+h,.17); (poly(g,W,shape(o),.16,'glass') if lite else sash(g,W,o,.16,2,(2,2),Y_,False)); A=head_(o,.02); C=head_(o,.26); [quad(g,W,(A[i][0],-.05,A[i][1]),(C[i][0],-.05,C[i][1]),(C[i+1][0],-.05,C[i+1][1]),(A[i+1][0],-.05,A[i+1][1]),B,.35+.3*(i%2)) for i in range(len(A)-1)]; bump(g,W,x-w/2-.34,x-w/2-.02,s+h-.36,s+h-.26,.05,B); bump(g,W,x+w/2+.02,x+w/2+.34,s+h-.36,s+h-.26,.05,B); return o
    def rail(W,o,z):   # pierced parapet between two granite blocks, on a granite shelf
        x,w=o['x'],o['w']/2; poly(g,W,rect(x-w,x+w,z,o['s']-.1),-.006,D); lattice(g,W,x-w-.02,x+w+.02,z,o['s']-.12,-.006,B,lite); bump(g,W,x-w-.04,x+w+.04,o['s']-.12,o['s']-.01,.12,B); bump(g,W,x-w-.24,x+w+.24,z-.16,z,.13,G); [bump(g,W,x+e*(w+.08)-.15,x+e*(w+.08)+.15,z,z+.42,.12,G) for e in(-1,1)]
    for i,(W,h) in enumerate(F):
        coarse(g,W,-h,h,low,z1-.14,0.); bump(g,W,-h-.05,h+.05,z1-.14,z1,.09,G) if i%2 else [bump(g,W,*sorted((e*1.8,e*7.2)),z1-.14,z1,.09,G) for e in(-1,1)]
        if i in(0,2):
            for k,(z0,zt,s,top) in enumerate(LO):
                loggia=[rnd(e*7.92,s,1.20,top) for e in(-1,1)]; ws=[flat_(W,x,(3.55,7.27)[k],.98,(1.82,2.02)[k]) for x in(-4.77,-3.24,3.27,4.83)]; mid=[flat_(W,0,(3.55,7.27)[k],.98,(1.82,2.02)[k])] if i else [hole(0,z1+.02,1.34,5.30,.20)] if k==0 else [hole(0,z2+.06,1.32,9.35,.20)]
                wall(g,W,-h,h,z0,zt,loggia+ws+mid,B,.30); [(arch(W,o),rail(W,o,z0)) for o in loggia]; [bump(g,W,e*4.02-1.52,e*4.02+1.52,(3.41,7.13)[k],(3.55,7.27)[k],.12,G) for e in(-1,1)]
            [bump(g,W,*sorted((e*2.0,e*6.40)),z2-.15,z2,.07,G) for e in(-1,1)]
            for u,v in((8.80,9.50),(6.92,7.12),(6.40,6.62),(1.34,1.80)): [bump(g,W,*sorted((e*u,e*v)),(low if v>9 else z1) if u>2 else z2,ze-.10,.11,B) for e in(-1,1)]
            for u,v in((7.12,8.80),(1.80,6.40)): [teeth(g,W,*sorted((e*u,e*v)),ze-.40,lite,.10,.09,.17,B) for e in(-1,1)]
            [bump(g,W,*sorted((e*u,e*v)),ze-.22,ze-.10,.11,B) for e in(-1,1) for u,v in((7.12,8.80),(1.80,6.40))]
            for x in(-6.77,-2.13,2.13,6.77): bump(g,W,x-.06,x+.06,low,ze-.35,.16,B_); bump(g,W,x-.11,x+.11,ze-.35,ze+.02,.22,B_); lite or fleur(g,*(W@np.array([x,-.14,0,1]))[:2],ze+.0,.42,True)
            for x in(-5.0,-3.4,3.4,5.0) if i==0 else(): o=hole(x,.55,.95,1.50,.2); poly(g,W@T((0,-.03,0)),shape(o),-.0,'glass'); q=head_(o,.0); u=head_(o,.24); [quad(g,W,(q[j][0],-.06,q[j][1]),(u[j][0],-.06,u[j][1]),(u[j+1][0],-.06,u[j+1][1]),(q[j+1][0],-.06,q[j+1][1]),B,.35+.3*(j%2)) for j in range(len(q)-1)]; bump(g,W,x-.03,x+.03,.55,1.5,.06,Y_)
        else:
            for k,(z0,zt,s,top) in enumerate(LO):
                O=[rnd(x,s,1.7,top) for x in(-4.75,-1.58,1.58,4.75)]; wall(g,W,-h,h,z0,zt,O,B,.30); [(arch(W,o),rail(W,o,z0)) for o in O]
            [bump(g,W,x-.30,x+.30,low,ze-.10,.11,B) for x in(-6.42,-3.17,0,3.17,6.42)]; teeth(g,W,-h,h,ze-.40,lite,.10,.09,.17,B); bump(g,W,-h,h,ze-.22,ze-.10,.11,B)
    for e in(-1,1):   # inner walls, floors and ceilings of the verandas
        W=face(a-vd,(e,0)); poly(g,W,rect(-b+.3,b-.3,z1,ze),0,B); [poly(g,W,rect(x-.5,x+.5,s,s+2.2),-.02,Y_) for x in(-3.1,0,3.1) for s in(z1,z2)]
        for z,m,up in((z1,'concrete',1),(z2,'concrete',1),(z2-.18,'limewash',0),(ze-.1,'limewash',0)): V=np.array([(e*(a-vd),-b+.3,z),(e*(a-.3),-b+.3,z),(e*(a-.3),b-.3,z),(e*(a-vd),b-.3,z)]); g.add(V[::1 if (e>0)==bool(up) else -1],[[0,1,2,3]],None,I[m],.5)
    # porch with the balcony over it
    W=F[0][0]; p=1.70; P=W@T((0,-p,0)); w=1.80; o=rnd(0,z1+.02,1.76,5.58); q=shape(o); poly(g,P,np.r_[[(-w,z1),(q[0][0],z1)],q[2:][::-1],[(q[1][0],z1),(w,z1),(w,z2),(-w,z2)]],0,B); poly(g,P,rect(-w,w,low,z1),0,B); splay(g,P,q,0,q,.4,B); arch(P,o); [bump(g,P,*sorted((e*1.42,e*1.86)),low,z2-.14,.10,B) for e in(-1,1)]
    for e in(-1,1): E=frame_y((e*w,-b-p/2),(e,0)); k=rnd(0,z1+.9,.72,5.0); wall(g,E,-p/2,p/2,low,z2,[k],B,.3); arch(E,k); bump(g,E,-p/2,p/2,z2-.15,z2,.08,G)
    j=hole(0,z1+.02,1.34,5.30,.20); poly(g,W,shape(j),.12,'glass'); leaves(g,W,0,1.30,z1,4.75,.12,Y_,lite); bump(g,P,-w-.06,w+.06,z2-.15,z2,.10,G); V=[(-w,-b-p,z2),(w,-b-p,z2),(w,-b,z2),(-w,-b,z2)]; g.add(np.array(V),[[0,1,2,3]],None,I['concrete'],.5); g.add(np.array(V)[::-1]-[0,0,.2],[[0,1,2,3]],None,I['limewash'],.5)
    X=1.16; poly(g,P@T((0,.10,0)),rect(-X,X,z2,7.66),.0,B); lattice(g,P,-X,X,z2,7.66,.06,'limewash',lite,6); bump(g,P,-X-.05,X+.05,7.66,7.80,.06,G,.10)
    for e in(-1,1): x=e*1.50; H.ashlar(g,np.eye(4),x-.35,x+.35,-b-p-.08,-b-p+.60,z2,7.78,B,B); H.ashlar(g,np.eye(4),x-.42,x+.42,-b-p-.15,-b-p+.67,7.78,7.92,G,G); E=frame_y((e*w,-b-p/2),(e,0)); u=sorted((-e*p/2*-1,e*(-p/2+.6))); poly(g,E,rect(-p/2,p/2,z2,7.66),.12,B); lattice(g,E,-p/2,p/2,z2,7.66,.08,'limewash',lite,6); bump(g,E,-p/2,p/2,7.66,7.80,.05,G)
    m=hole(0,z2+.06,1.32,9.35,.20); (poly(g,W,shape(m),.16,'glass') if lite else sash(g,W,m,.16,4,(3,1),Y_,False)); A,C=head_(m,.02),head_(m,.27); [quad(g,W,(A[i][0],-.05,A[i][1]),(C[i][0],-.05,C[i][1]),(C[i+1][0],-.05,C[i+1][1]),(A[i+1][0],-.05,A[i+1][1]),B,.35+.3*(i%2)) for i in range(len(A)-1)]
    n=14
    for i in range(n): H.ashlar(g,np.eye(4),-1.0,1.0,-b-p-.33-.29*i,-b-p-.04-.29*i+(.29 if i else 0),low,z1*(1-i/n),G,'slab')
    for e in(-1,1):   # sloping cheek walls of the steps
        x0,x1=sorted((e*1.0,e*1.38)); y0,y1=-b-p,-b-p-.33-.29*(n-1); V=np.array([(x,y,z) for x in(x0,x1) for y,z in((y0,low),(y1,low),(y1,.55),(y0,z1+.80))]); g.add(V,[[0,3,2,1],[4,5,6,7],[1,2,6,5]],[[(0,0),(0,2.8),(3.3,1),(3.3,0)]]*2+[[(0,0),(0,1),(.36,1),(.36,0)]],I[B],.5); c=np.array([(x0-.05,y1-.10,.50),(x1+.05,y1-.10,.50),(x1+.05,y0,z1+.80),(x0-.05,y0,z1+.80)]); g.add(np.r_[c,c+[0,0,.17]],[[4,5,6,7],[0,1,5,4],[1,2,6,5],[3,0,4,7]],None,I['limewash'],.5)
    # hipped roof whose ridge is longer than its corners at 45 degrees would leave
    M_='leadroof'; o=.32; A,C,r,zr,zt=a+o,b+o,4.17,13.58,ze+.10; Q=[(-A,-C),(A,-C),(A,C),(-A,C)]; Z=[(-r,0),(r,0),(r,0),(-r,0)]; g.add(np.array([(*v,ze-.08) for v in Q[::-1]]),[[0,1,2,3]],None,I[B_],.5)
    for i in range(4):
        u,v,k,l=Q[i],Q[(i+1)%4],Z[(i+1)%4],Z[i]; V=[(*u,zt),(*v,zt),(*k,zr)]+([(*l,zr)] if k!=l else []); L=np.hypot(*np.subtract(v,u)); g.add(np.array(V),[list(range(len(V)))],None,I[M_],.5); d=np.subtract(v,u)/L; W=frame_y(u,(d[1],-d[0])); bump(g,W,-.05,L+.05,ze-.10,zt+.03,.07,B_)
        e0=np.array([*u,zt]); e1=np.array([*l,zr]); tube(g,e0,e1,.08)
        if not lite:
            for x in np.arange(.15,L-.1,.235):   # corrugations
                s0=np.array([*u,zt])+np.array([*d,0])*x; hi=np.array([-d[1],d[0]]); run=C if i%2==0 else A-r; f=min(1,x/((A-r) if i%2==0 else C),(L-x)/((A-r) if i%2==0 else C)); s1=s0+np.array([*(hi*run*f),(zr-zt)*f]); bar(g,s0+[0,0,.004],s1+[0,0,.004])
    box(g,(0,0,zr+.03),(2*r+.2,.22,.13),0,I[B_])
    for W,d,s in((F[0][0],1.7,(zr-zt)/C),(F[2][0],1.7,(zr-zt)/C),(F[1][0],1.55,(zr-zt)/(A-r)),(F[3][0],1.55,(zr-zt)/(A-r))): dormer_(g,W@T((0,d,0)),zt+(d+o)*s,s,lite)
    for e in(-1,1): chimney(g,e*6.65,-3.0,11.0,13.5,.62,.72,B); chimney(g,e*6.90,2.7,11.0,13.4,.62,.72,B)
    for x in(-r,r): spire(g,x,0,zr+.05,.75,lite)
    if not lite: [fleur(g,sx*(A-.1),sy*(C-.1),zt,.36,True) for sx in(-1,1) for sy in(-1,1)]
    return S
def tube(g,a,b,r): d=b-a; L=np.linalg.norm(d); z=d/L; x=np.cross(z,(0,0,1.)); x/=np.linalg.norm(x); m=M(); lathe(m,[(r,0),(r,L)],6,I[B_],cap=False); g.merge(m,frame(a,x,np.cross(z,x),z))
def annex(w=18.5,d=15.,ze=7.4,rise=3.3,dormers=(0.,),lite=False):
    """two-storey brick hall behind the priests' house: windows with pale toothed surrounds, a stone eaves course and a hipped dark roof"""
    S=H.Scene(); g=S.g('b'); a,b=w/2,d/2; Q='edgewhite'; F=[(frame_y((0,-b),(0,-1)),a),(frame_y((a,0),(1,0)),b),(frame_y((0,b),(0,1)),a),(frame_y((-a,0),(-1,0)),b)]
    for i,(W,h) in enumerate(F):
        n=max(3,round(2*h/2.9)); xs=[-h+2*h*(j+.5)/n for j in range(n)]; coarse(g,W,-h,h,-.6,.7,0.); bump(g,W,-h-.04,h+.04,.7,.84,.08,G)
        for k,(z0,z1,s,t) in enumerate(((.7,4.05,1.55,3.45),(4.05,ze,4.75,6.55))):
            O=[hole(x,s,1.0,t,.16) if (k or i or abs(x)>.6 or n%2==0) else hole(x,.86,1.4,3.45,.3) for x in xs]; wall(g,W,-h,h,z0,z1,O,R,.24)
            for o in O:
                poly(g,W,shape(o),.16,'glass') if lite else sash(g,W,o,.16,2,(2,2),'white',False); bump(g,W,o['x']-o['w']/2-.18,o['x']+o['w']/2+.18,o['s']-.14,o['s'],.08,Q)
                m=int((o['t']-o['s'])/.30); [bump(g,W,*sorted((o['x']+e*o['w']/2,o['x']+e*(o['w']/2+(.30 if j%2 else .18)))),o['s']+j*.30,o['s']+j*.30+.28,.04,Q) for e in(-1,1) for j in range(1 if lite else m)]
        bump(g,W,-h-.03,h+.03,3.98,4.12,.06,Q); bump(g,W,-h-.06,h+.06,ze-.42,ze-.28,.08,Q); teeth(g,W,-h,h,ze-.24,lite,.10,.10,.2,Q); [bump(g,W,*sorted((e*h,e*(h-(.55 if j%2 else .38)))),.84+j*.32,.84+j*.32+.30,.05,Q) for e in(-1,1) for j in range(int((ze-1.3)/.32))]
    hip(g,-a,a,-b,b,ze-.1,rise,.45,'darktile','white',B_,.18); s=rise/(b+.45)
    for x in dormers: dormer_(g,F[0][0]@T((x,1.5,0)),ze+.08+1.95*s,s,lite)
    for e in(-1,1): chimney(g,e*(a-2.6),1.0,ze+1.2,ze+rise+.5,.62,.72,R)
    return S
def bar(g,a,b):
    d=b-a; l=np.linalg.norm(d)
    if l<.2: return
    d=d/l; x=np.cross(d,(0,0,1.)); x/=np.linalg.norm(x); box(g,(0,0,l/2),(.075,.045,l),0,I['leadroof'],T=frame((a+b)/2-d*l/2,x,np.cross(d,x),d))
def dormer_(g,W,z,s,lite):
    """small gabled attic window in dark boards"""
    w,h=.62,1.10; o=hole(0,z+.18,.78,z+1.12); wall(g,W,-w,w,z-.1,z+h,[o],B_,.1); poly(g,W,[(-w-.1,z+h),(w+.1,z+h),(0,z+h+.62)],0,B_); poly(g,W,shape(o),.1,'glass'); lite or (bump(g,W,-.02,.02,z+.18,z+1.12,.03,B_,.1),bump(g,W,-.39,.39,z+.62,z+.66,.03,B_,.1)); rake(g,W@T((0,-.22,0)),[(-w-.36,z+h-.12),(0,z+h+.78),(w+.36,z+h-.12)],[(0,.14,.05,B_)],lite)
    for e in(-1,1):
        P=[(e*w,0,z),(e*w,(h)/s,z+h),(e*w,0,z+h)]; g_=np.array([(*p,1) for p in P])@W.T; f=[0,1,2]; n=np.cross(g_[1,:3]-g_[0,:3],g_[2,:3]-g_[0,:3]); f=f if n@(W[:3,0]*e)>0 else f[::-1]; g.add(g_[:,:3],[f],None,I[B_],.5)
        Q=np.array([(e*(w+.36),-.27,z+h-.10,1),(0,-.27,z+h+.80,1),(0,(h+.80)/s,z+h+.80,1),(e*(w+.36),(h-.10)/s,z+h-.10,1)])@W.T; Q=Q[:,:3]; Q=Q if np.cross(Q[1]-Q[0],Q[2]-Q[0])[2]>0 else Q[::-1]; g.add(Q,[[0,1,2,3]],None,I['seamgrey'],.5)
    spire(g,*(W@np.array([0,-.2,0,1]))[:2],z+h+.74,.62,lite)
YARD=[(-17.,-30.5),(15.5,-30.5),(18.6,-23.2),(14.4,-20.4),(10.7,-13.5),(10.6,-6.),(12.4,8.),(13.6,23.),(9.5,31.5),(-4.,33.),(-17.,33.)]
FALL=((33.,0.),(-21.5,0.),(-30.5,-.40)); LANE=-1.0
def lie(y): return float(np.interp(y,(-30.5,-21.5),(-.40,0.)))
def hoops(g,P,lite,h=.52):
    """low white fence of overlapping hoops between square posts, along [x, y] points"""
    P=np.array(P,float); m='white'
    for a,b in zip(P[:-1],P[1:]):
        L=np.linalg.norm(b-a); d=(b-a)/L; n=max(1,round(L/1.9)); A=np.array([*a,lie(a[1])]); B=np.array([*b,lie(b[1])]); X=(B-A)/np.linalg.norm(B-A); Y=np.array([-d[1],d[0],0]); F=frame(A,X,Y,(0,0,1.)); l=np.linalg.norm(B-A)
        for i in range(n+1): box(g,(l*i/n,0,h*.5),(.09,.09,h+.08),0,I[m],T=F); lite or lathe(g,[(.075,h+.04),(.03,h+.12),(0,h+.17)],4,I[m],c=tuple((F@np.array([l*i/n,0,0,1]))[:3]),rot=np.pi/4)
        for z in((.10,h*.62) if not lite else (.10,h*.45,h*.8)): box(g,(l/2,0,z),(l,.035,.045),0,I[m],T=F)
        if lite: continue
        k=max(2,round(l/.17)); s=l/k; u=np.linspace(0,np.pi,6)
        for i in range(k-1): q=[(s*i+s-np.cos(t)*s,z) for t,z in zip(u,h*.60+np.sin(u)*h*.36)]; q=[(q[0][0],.10)]+q+[(q[-1][0],.10)]; o=[(s*i+s-np.cos(t)*(s-.028),z) for t,z in zip(u,h*.60+np.sin(u)*(h*.36-.028))]; o=[(o[0][0],.10)]+o+[(o[-1][0],.10)]; y=.012*(-1)**i; [quad(g,F,(q[j][0],y,q[j][1]),(o[j][0],y,o[j][1]),(o[j+1][0],y,o[j+1][1]),(q[j+1][0],y,q[j+1][1]),m) for j in range(len(q)-1)]; [quad(g,F,(q[j+1][0],y,q[j+1][1]),(o[j+1][0],y,o[j+1][1]),(o[j][0],y,o[j][1]),(q[j][0],y,q[j][1]),m) for j in range(len(q)-1)]
def lamppost(g,x,y,z,lite,turn=0.):
    """dark iron lamp with two glass balls hung from a scrolled arm"""
    lathe(g,[(.15,z-.3),(.15,z+.25),(.10,z+.35),(.10,z+.9),(.06,z+1.0),(.05,z+3.7),(.09,z+3.75),(.04,z+3.85),(.04,z+4.15),(.07,z+4.22),(0,z+4.36)],8,I[B_],c=(x,y,0)); F=T((x,y,z),rz=turn); box(g,(0,0,3.80),(1.62,.045,.045),0,I[B_],T=F)
    for e in(-1,1):
        c=F@np.array([e*.76,0,0,1]); lathe(g,[(.02,z+3.80),(.03,z+3.66),(.10,z+3.60),(.11,z+3.56)],8,I[B_],c=(c[0],c[1],0)); lathe(g,[(.10,z+3.56),(.17,z+3.47),(.19,z+3.36),(.16,z+3.25),(.08,z+3.18),(0,z+3.17)],8 if lite else 12,I['white'],c=(c[0],c[1],0))
        if not lite: W=F@T((e*.36,0,0)); [ring(g,w,s*e*.0,4.0-.0,.15,.18,-150 if e>0 else -30,100 if e>0 else 220,10,[B_],.02) for w,s in((W,1),(W@T(rz=np.pi),-1))]
def saint(open_=True):
    """robed standing figure, arms stretched out to both sides or hands joined"""
    from sdf import S as D_; from dongnim import person; from landmarks import folds,loft
    s=D_((-1.02,-.32,-.02),(1.02,.32,1.86),.0125) if open_ else D_((-.42,-.32,-.02),(.42,.32,1.86),.0115)
    if open_:
        person(s,right=((.50,.0,1.37),(.86,-.03,1.43)),left=((-.50,.0,1.37),(-.86,-.03,1.43)),coat='jacket')
        x,y,z=s.P[...,0],s.P[...,1],s.P[...,2]; ax=np.abs(x); u=np.clip((ax-.17)/.60,0,1); top=1.425-.005*u+.03*u*u; low=1.18-.02*np.sin(u*np.pi)-.03*u; th=.075-.035*u   # wide sleeves that hang from the arms
        d=np.maximum(np.maximum(z-top,low-z),np.maximum(np.abs(y-.005)-th*(1-.45*np.clip((top-z)/.25,0,1)),np.maximum(ax-.78,.10-ax))); d=d-.012*np.cos((z-1.1)*0+ax*42+(top-z)*9)*np.clip((top-z)/.12,0,1)*np.clip((.76-ax)/.05,0,1); s.u(d.astype(np.float32),.03)
    else: person(s,right=((.25,-.03,1.12),(.05,-.20,1.20)),left=((-.25,-.03,1.12),(-.05,-.20,1.20)),coat='robe'); s.E((0,.03,1.60),(.125,.13,.18),.03); s.E((0,.06,1.30),(.20,.12,.26),.05)
    loft(s,[.02,.10,.30,.60,.90,1.15,1.36],[.265,.255,.23,.205,.18,.185,.19],[.215,.205,.185,.165,.14,.14,.11],k=.03); s.two(lambda q:s.E((q*.078,.03,1.59),(.040,.070,.150),.03)); s.E((0,.075,1.60),(.095,.055,.17),.03); x,y,z=s.P[...,0],s.P[...,1],s.P[...,2]
    s.L((0,-.095,1.565),(0,-.10,1.50),.040,.022,.02); w=np.clip((1.08-z)/.30,0,1)*(np.abs(x)<.33); s.d-=(.013*w*np.cos(np.arctan2(x,-y)*13+np.sin(z*4)*.5)).astype(np.float32)   # the skirt hangs in upright pleats
    q=np.clip((.30-np.abs(z-1.02-.75*x))/.05,0,1)*np.clip((.21-np.abs(x))/.04,0,1)*(y<0); s.d-=(.016*q+.006*q*np.cos((z-.75*x)*62)).astype(np.float32)   # cloak drawn across the chest
    s.u(s.box((0,0,.0),(.29,.25,.035),.01),.004); return s
def yard(lite,W1,W2):
    """paved terrace the church stands on: three steps along the front, a planted bank with a statue on the side of the priests' house, a low white fence under the old zelkova"""
    from masonry import forecourt
    from landmarks import solid
    lay=[(rect_(-5.6,5.6,-30.4,-20.5),'greypaver'),(rect_(6.5,19.,-30.4,-20.5),'greypaver')]+[(rect_(-17,-8.8,y,y+.35),'slate') for y in(-20.6,-4.9,10.9,26.4)]
    S=forecourt(YARD,FALL,lay,'granite',3.1)[0]; g=S.g('b'); x0,x1,y0=-17.,15.5,-30.5
    for i in range(3): H.ashlar(g,np.eye(4),x0,x1,y0-.37*(i+1),y0-.37*i,LANE-.3,-.40-.185*i,G,G)
    H.ashlar(g,np.eye(4),x0,x1,y0,y0+.42,-.9,-.385,G,G)
    q=np.array([(-10.,-31.7),(15.,-31.7),(13.5,-43.5),(-5.5,-43.5)]); g.add(np.array([(*v,LANE+.045) for v in q[::-1]]),[[0,1,2,3]],[[tuple(v) for v in q[::-1]]],I['gravel'],.5)
    # bank beside the lane: a trough with an open book of black stone, rocks along the foot
    H.ashlar(g,np.eye(4),-18.8,-17.,-31.95,-31.5,LANE-.3,-.10,G,G); H.ashlar(g,np.eye(4),-18.35,-17.35,-31.4,-30.95,-.4,.08,G,G); [H.ashlar(g,np.eye(4),*v,LANE-.3,z,G,G) for v,z in(((-18.95,-18.75,-31.95,33.),LANE+.28),)]
    c=(-17.85,-31.2); F=T((c[0],c[1],.08))@T(rx=np.radians(-14))
    for e in(-1,1):
        u=np.linspace(0,.56,5); y=.05*np.sin(u/.56*np.pi)-.0; z=.72+.05*np.sin(u/.56*np.pi*.9)
        for i in range(4): a=[(e*u[i],-y[i]-.05,0),(e*u[i+1],-y[i+1]-.05,0),(e*u[i+1],-y[i+1]-.05,z[i+1]),(e*u[i],-y[i]-.05,z[i])]; a=a if e>0 else [a[1],a[0],a[3],a[2]]; quad(g,F,*a,'blackmetal'); quad(g,F,*[(p[0],.09,p[2]) for p in (a[1],a[0],a[3],a[2])],'blackmetal'); quad(g,F,a[3],a[2],(a[2][0],.09,a[2][2]),(a[3][0],.09,a[3][2]),'blackmetal')
        if not lite: [box(g,(e*.29,-.112,.62-.085*k),(.34-.05*(k%3),.004,.022),0,I['edgewhite'],T=F) for k in range(6)]
    # statues on their pedestals
    n=1800 if lite else 15000
    for s,x,y,z,w,h,k,m,rz in((W1,-17.7,-27.6,-.15,1.10,2.15,2.05/1.75,'white',-.10),(W2,24.,-15.5,-.15,.95,1.9,1.55/1.75,'white',-.5)):
        a,b=w/2,w/2-.05; V=[(x+i*a,y+j*a*.9,z-.6) for i,j in((-1,-1),(1,-1),(1,1),(-1,1))]+[(x+i*b,y+j*b*.9,z+h) for i,j in((-1,-1),(1,-1),(1,1),(-1,1))]; g.add(np.array(V),[[0,1,5,4],[1,2,6,5],[2,3,7,6],[3,0,4,7],[4,5,6,7]],None,I[G],.5); H.ashlar(g,np.eye(4),x-b*.82,x+b*.82,y-b*.74,y+b*.74,z+h,z+h+.17,G,G)
        g.merge(solid(s,1.,m,n),T((x,y,z+h+.17),s=k,rz=rz))
    hoops(g,[(10.6,-13.4),(14.3,-20.3),(18.5,-23.1)],lite); hoops(g,[(-16.8,-14.),(-16.8,-6.2)],lite); hoops(g,[(-16.8,-.6),(-16.8,30.)],lite)
    for i in range(6): x,y=-16.0,-22.6+1.45*i; z=lie(y); lathe(g,[(.26,z),(.30,z+.06),(.28,z+.12),(.50,z+.52),(.55,z+.56),(.55,z+.66),(.47,z+.66),(.47,z+.58)],8 if lite else 14,I['limestone'],c=(x,y,0),cap=False); lathe(g,[(.47,z+.58),(.40,z+.80),(.22,z+.92),(0,z+.95)],8,I['lawn'],c=(x,y,0))
    for x,y,z in((-18.,-23.5,-.6),(-18.,-9.,-.6),(-18.,8.,-.6),(-18.,24.,-.6),(16.8,-11.5,-.15)): lamppost(g,x,y,z,lite,np.pi/2 if x<0 else .5)
    for x,y in((-5.4,-46.5),(-7.4,-46.2),(4.7,-47.8),(6.7,-47.5)): H.ashlar(g,np.eye(4),x-.28,x+.28,y-.28,y+.28,LANE-.4,LANE+2.1,G,G); H.ashlar(g,np.eye(4),x-.36,x+.36,y-.36,y+.36,LANE+2.1,LANE+2.28,G,G)
    return S
def rect_(a,b,c,d): return [(a,c),(b,c),(b,d),(a,d)]
def yard_(): a,b=saint(),saint(False); return yard(True,a,b),yard(False,a,b),[]
MAKE={'jeondong':jeondong_,'priests_house':lambda:(priests_house(True),priests_house(),[pt('veranda',-7.92,-6.8,8.2),pt('balcony',0,-8.6,7.3),pt('dormer',0,-5.2,12.2)]),'jeondong_yard':yard_,'priests_annex':lambda **k:(annex(lite=True,**k),annex(**k),[])}
