"""Brick prison of the 1920s and 30s: two-storey cell blocks, the round-the-hub guard house, the office with its stepped gables, workshops,
the fan of exercise yards, the walled execution house, the outer wall with its gate and watchtowers.
Makers follow landmarks.py: local axes front = -Y, x right, z up, metres, returning (far, near, parts). Wall frames follow masonry.py."""
import numpy as np, hanok as H
from kit import *
from parts import I
from masonry import poly,quad,bump,wall,hole,shape,ring,dentil,frame_y,pt
B,G,C,D_='brickred','granite','paint','dark'
E4=np.eye(4)
def blk(g,x0,x1,y0,y1,z0,z1,mat,top=None,W=E4): H.ashlar(g,W,x0,x1,y0,y1,z0,z1,mat,top or mat)
def soldier(g,W,x0,x1,z0,z1,y=-.008):
    """bricks standing on end over or under an opening"""
    quad(g,W,(x1,y,z0),(x1,y,z1),(x0,y,z1),(x0,y,z0),B)
def bar(g,W,a,b,h,p,mat,y=0.,cap=True):
    """moulding that may climb: from a=(x,z) to b=(x,z), h high, standing p out of the wall"""
    (x0,z0),(x1,z1)=a,b; o=y-p; quad(g,W,(x0,o,z0),(x1,o,z1),(x1,o,z1+h),(x0,o,z0+h),mat); quad(g,W,(x0,o,z0+h),(x1,o,z1+h),(x1,y,z1+h),(x0,y,z0+h),mat); quad(g,W,(x0,y,z0),(x1,y,z1),(x1,o,z1),(x0,o,z0),mat)
    if cap: quad(g,W,(x0,y,z0),(x0,o,z0),(x0,o,z0+h),(x0,y,z0+h),mat); quad(g,W,(x1,o,z1),(x1,y,z1),(x1,y,z1+h),(x1,o,z1+h),mat)
def teeth(g,W,a,b,step=.34,h=.17,p=.09,w=.52):
    """toothed course along a level or climbing line"""
    a,b=np.array(a,float),np.array(b,float); n=max(1,int(np.hypot(*(b-a))/step)); s=(b-a)/n; [bar(g,W,a+s*(i+(1-w)/2),a+s*(i+(1+w)/2),h,p,B) for i in range(n)]
def cope(g,W,a,b,t=.14,y0=-.08,y1=.42,mat=G):
    """stone slab on top of a wall between two points of its outline"""
    (x0,z0),(x1,z1)=(a,b) if a[0]<b[0] else (b,a); q=lambda *v:quad(g,W,*v,mat)
    q((x0,y0,z0),(x1,y0,z1),(x1,y0,z1+t),(x0,y0,z0+t)); q((x1,y1,z1),(x0,y1,z0),(x0,y1,z0+t),(x1,y1,z1+t)); q((x0,y0,z0+t),(x1,y0,z1+t),(x1,y1,z1+t),(x0,y1,z0+t)); q((x0,y1,z0),(x1,y1,z1),(x1,y0,z1),(x0,y0,z0)); q((x0,y1,z0),(x0,y0,z0),(x0,y0,z0+t),(x0,y1,z0+t)); q((x1,y0,z1),(x1,y1,z1),(x1,y1,z1+t),(x1,y0,z1+t))
def parapet(g,W,P,z0,y=.34,t=.14,mat=B):
    """free top of a wall: outline P=[(x,z)] from left to right above z0, both faces and the coping"""
    P=[tuple(p) for p in P]; Q=[(P[0][0],z0),(P[-1][0],z0)]+P[::-1]; Q=[q for i,q in enumerate(Q) if np.hypot(*np.subtract(q,Q[i-1]))>1e-4]; poly(g,W,Q,0,mat)
    R=W@T((0,y,0))@frame((0,0,0),(-1,0,0),(0,-1,0),(0,0,1)); poly(g,R,[(-x,z) for x,z in Q],0,mat); [cope(g,W,a,b,t,y1=y+.08) for a,b in zip(P[:-1],P[1:]) if abs(a[0]-b[0])>1e-3]
    for (x0,za),(x1,zb) in zip(P[:-1],P[1:]):
        if abs(x0-x1)<1e-3: lo,hi=sorted((za,zb)); quad(g,W,*(((x0,y,lo),(x0,0,lo),(x0,0,hi),(x0,y,hi)) if zb>za else ((x0,0,lo),(x0,y,lo),(x0,y,hi),(x0,0,hi))),mat)
def pipe(g,W,x,z0,z1,y=-.12,r=.055):
    m=M(); lathe(m,[(r,z0),(r,z1)],8,I['blackmetal'],cap=False); g.merge(m,W@T((x,y,0))); bump(g,W,x-.11,x+.11,z1-.05,z1+.16,.20,'blackmetal')
def barred(S,w,h,k=7,style='bars',mat=C):
    """window as a shared part, its sill line at z=0: iron bars over a dark pane, or a hung sash with glazing bars"""
    mat='steel' if style=='bars' and mat==C else mat; n=f'{style}{w:.2f}x{h:.2f}{mat}'
    if n in S.lib: return n
    m=M(); W=E4; poly(m,W,[(-w/2,0),(w/2,0),(w/2,h),(-w/2,h)],.10,'glass'); f=.07
    for a,b,c,d in((-w/2,w/2,0,f),(-w/2,w/2,h-f,h),(-w/2,-w/2+f,f,h-f),(w/2-f,w/2,f,h-f)): bump(m,W,a,b,c,d,.10,mat,.10)
    st=lambda a,b,c,d,p=.035,y=.10:quad(m,W,(a,y-p,c),(b,y-p,c),(b,y-p,d),(a,y-p,d),mat)
    if style=='bars': [bump(m,W,x-.013,x+.013,f,h-f,.026,mat,.035,cap=False) for x in np.linspace(-w/2,w/2,k+2)[1:-1]]; [st(-w/2,w/2,z-.02,z+.02,0,.03) for z in(h*.36,h*.68)]
    else: r=max(2,int(round((h-2*f)/.36))); st(-w/2,w/2,h*.5-.035,h*.5+.035,.06); [st(x-.016,x+.016,f,h-f) for x in np.linspace(-w/2+f,w/2-f,k+1)[1:-1]]; [st(-w/2+f,w/2-f,z-.016,z+.016) for z in np.linspace(f,h-f,r+1)[1:-1]]
    S.lib[n]=('win',m); return n
def windows(S,g,W,O,lite,style='bars',k=7,y=.10,mat=C,trim=True,arch=False):
    """fill the openings O of wall frame W"""
    for o in O:
        x,s,w,t,r=(o[i] for i in 'xswtr')
        if lite: poly(g,W,shape(o),y+.08,'glass'); bump(g,W,x-w/2,x+w/2,s,s+.07,.05,mat,y+.08); continue
        S.put(barred(S,round(w,2),round(t-r-s,2),k,style,mat),[W@T((x,y-.02,s))])
        if r: poly(g,W,shape(hole(x,t-r,w,t,r)),y+.08,'glass'); ring(g,W,x,t-(w*w/4+r*r)/(2*r),(w*w/4+r*r)/(2*r)-.07,(w*w/4+r*r)/(2*r),*(np.degrees(np.arcsin(min(1.,w/2/((w*w/4+r*r)/(2*r)))))*np.array([-1,1])*(1 if r<=w/2 else 1)),1,[mat],.05,y+.08,False)
        if trim: soldier(g,W,x-w/2-.10,x+w/2+.10,s-.22,s)
        if trim and not r: soldier(g,W,x-w/2-.10,x+w/2+.10,t,t+.23)
        if r: R=(w*w/4+r*r)/(2*r); a=np.degrees(np.arcsin(min(1.,w/2/R))); [ring(g,W,x,t-R,R+q,R+q+.23,-a,a,max(7,int(np.radians(2*a)*R/.075)),[B],p,edge=p>.02) for q,p in(((0,.012),(.24,.012)) if arch else ((0,.012),))]
def vents(g,W,X,z,w=.25,h=.25,y=0.):
    for x in X: poly(g,W,[(x-w/2,z),(x+w/2,z),(x+w/2,z+h),(x-w/2,z+h)],y-.004,D_)
def tiles(g,x0,x1,hy,z,k,over=.42,mat='darktile',lite=False,S=None,ridge=True,y0=0.,step=.28):
    """two slopes, the ridge along x, of small dark tiles in rows, or 'slate' laid flat in courses; z = roof level over the wall line, k = pitch"""
    e=hy+over; ze=z-k*over; zr=z+k*hy; n=max(2,int((x1-x0)/4)); X=np.linspace(x0,x1,n+1); sl=np.hypot(e,zr-ze); pat=mat=='darktile'; mat='darktile' if mat=='slate' else mat; flat_=not pat and mat=='darktile'
    for s in(-1,1):
        V=np.stack([np.c_[X,np.full(n+1,y0+s*e),np.full(n+1,ze)],np.c_[X,np.full(n+1,y0),np.full(n+1,zr)]]); u=np.stack([np.stack([X*0,X/step],1),np.stack([X*0+sl*1.1/.345,X/step],1)]) if pat else np.stack([np.stack([X*0,X*0+.5],1),np.stack([X*0+sl/.30,X*0+.5],1)]) if flat_ else np.stack([np.stack([X,X*0],1),np.stack([X,X*0+sl],1)])
        grid(g,V,I[mat],uv=u,smooth=False,rnd=.5,flip=s>0); lo=V-[0,0,.11]; grid(g,lo,I['timber'],smooth=False,rnd=.5,flip=s<0); W=frame_y((x0,y0-e) if s<0 else (x1,y0+e),(0,s)); quad(g,W,(0,0,ze-.12),(x1-x0,0,ze-.12),(x1-x0,0,ze+.02),(0,0,ze+.02),'blackmetal')
        if not lite and over>.2:
            bump(g,W,0,x1-x0,ze-.20,ze-.05,.13,'blackmetal')
            if pat and S is not None: S.lib.setdefault('eavetile',('roof',_disc())); S.put('eavetile',[W@T((step*(i+.5),-.02,ze+.03)) for i in range(int((x1-x0)/step))])
    for x,s in((x0,-1),(x1,1)): W=frame_y((x,y0+e) if s<0 else (x,y0-e),(s,0)); poly(g,W,[(0,ze-.11),(e,zr-.11),(2*e,ze-.11),(2*e,ze),(e,zr),(0,ze)],0,'blackmetal')
    if ridge: blk(g,x0,x1,y0-.15,y0+.15,zr-.08,zr+.16,'ridgetile')
def _disc(): m=M(); a=np.arange(8)*np.pi/4; m.add(np.c_[np.cos(a)*.065,np.full(8,-.03),np.sin(a)*.065],[[*range(8)]],None,I['tile'],.6); m.add(np.r_[np.c_[np.cos(a)*.065,np.full(8,-.03),np.sin(a)*.065],np.c_[np.cos(a)*.065,np.full(8,.10),np.sin(a)*.065]],[[i,(i+1)%8,(i+1)%8+8,i+8][::-1] for i in range(4)],None,I['tile'],.4); return m
def lantern(l=4.,hw=1.35,h=.62,k=.5,lite=False):
    """glazed roof light astride a ridge, its foot at z=0 on the slope hw away from the ridge"""
    m=M(); x=l/2; drop=1.0; zr=h+k*hw; o=.24
    for s in(-1,1):
        W=frame_y((-x,-hw) if s<0 else (x,hw),(0,s)); bump(m,W,0,l,-.12,.16,.05,'timber'); poly(m,W,[(0,.1),(l,.1),(l,h),(0,h)],.04,'glass'); bump(m,W,-.04,l+.04,h-.10,h+.02,.07,'timber')
        n=4; [bump(m,W,l*i/n-(.06 if 0<i<n else .0 if i==0 else .12),l*i/n+(.06 if 0<i<n else .12 if i==0 else 0.),.1,h,.05,'timber') for i in range(n+1)]
        if not lite: [bump(m,W,l*(i+.5)/n-.015,l*(i+.5)/n+.015,.16,h-.08,.03,'timber',.03) for i in range(n)]; bump(m,W,0,l,(h+.06)/2,(h+.06)/2+.03,.03,'timber',.03)
        e=hw+o; ze=h-k*o; V=np.array([(-x-o,s*e,ze),(x+o,s*e,ze),(x+o,0,zr),(-x-o,0,zr)])+[0,0,.08]; V=V if s<0 else V[[1,0,3,2]]; L_=np.hypot(e,zr-ze); m.add(V,[[0,1,2,3]],[[(0,0),(l,0),(l,L_),(0,L_)]],I['pane'],.5); m.add((V-[0,0,.10])[::-1],[[0,1,2,3]],None,I['timber'],.5)
        d=np.array([0,-s*e,zr-ze])/L_; nn=np.array([0,s*(zr-ze),e])/L_
        for i in range(0,7,1 if not lite else 3): p=np.array([-x-o+(l+2*o)*i/6,s*e/2,(ze+zr)/2+.09]); box(m,(0,0,0),(.07,L_,.06),0,I['blackmetal'],.5,T=frame(p,(1,0,0),d*(1 if s<0 else 1),np.cross((1,0,0),d)))
        box(m,(0,s*e,ze+.03),(l+2*o,.08,.12),0,I['blackmetal'],.5)
        W=frame_y((s*x,hw) if s<0 else (s*x,-hw),(s,0)); poly(m,W,[(0,-.2),(hw,k*hw-.1),(2*hw,-.2),(2*hw,h),(hw,zr),(0,h)],0,'plank'); [bar(m,W@T((0,0,0)),a,b,.13,.10,'timber') for a,b in(((-o,ze-.05),(hw,zr-.05)),((hw,zr-.05),(2*hw+o,ze-.05)))]
    return m
def flag(g,W,x,z,w=8.4):
    """national flag hung flat on a wall, lower left corner at (x,z)"""
    h=w*2/3; U,V=np.meshgrid(np.linspace(0,w,19),np.linspace(0,h,9)); sag=.16*np.sin(U/w*np.pi*3)**2*(V/h)**4; P=np.stack([x+U,-.16-.035*np.sin(U*2.3+V*.5)-.02*np.sin(V*3.1+U),z+V-sag],2); grid(g,P@W[:3,:3].T+W[:3,3],I['edgewhite'],smooth=True,rnd=.8,flip=True); grid(g,(P+[0,.02,0])@W[:3,:3].T+W[:3,3],I['edgewhite'],smooth=True,rnd=.8)
    c=np.array([x+w/2,z+h/2]); r=h/4; a=np.arctan2(2,3); d=np.array([-np.cos(a),np.sin(a)]); arc=lambda o,q,t0,t1,n:[o+q*np.array([np.cos(t),np.sin(t)]) for t in np.linspace(t0,t1,n)]; A=np.pi-a
    red=arc(c,r,-a,A,25)+arc(c+d*r/2,r/2,A,A+np.pi,13)[1:]+arc(c-d*r/2,r/2,A,A-np.pi,13)[1:-1]; blue=arc(c,r,A,A+np.pi,25)+arc(c-d*r/2,r/2,-a,-a+np.pi,13)[1:]+arc(c+d*r/2,r/2,A+np.pi,A,13)[1:-1]
    poly(g,W,red,-.235,'orangered',.9); poly(g,W,blue,-.235,'navy',.9)
    for sx,sy,code in((-1,1,'111'),(1,-1,'000'),(1,1,'010'),(-1,-1,'101')):
        q=np.array([sx*np.cos(a),sy*np.sin(a)]); n=np.array([-q[1],q[0]])
        for i,k in enumerate(code):
            m=c+q*(r*1.5+h*(i+.5)/12-h/24+h/24*.5*i); t=h/48; L=r/2
            for l0,l1 in(((-L,L),) if k=='1' else ((-L,-h/96*2),(h/96*2,L))): R=[m+n*l0-q*t,m+n*l0+q*t,m+n*l1+q*t,m+n*l1-q*t]; poly(g,W,R,-.235,'blackmetal',.3)
def steps(g,W,x,w,n,top,run=.30,mat=G):
    [blk(g,x-w/2,x+w/2,-run*(n-i),.05,-1.,top*(i+1)/n,mat,'slab',W) for i in range(n)]
def _cells(L=36.4,n=16,D=9.,eave=8.6,lamps=3,banner=None,link=0.,annex=0,lite=False):
    S=H.Scene(); g=S.g('b'); hx,hy=L/2,D/2; p=L/(n+3.35); k=.5; c0=2.22*p; X=c0+np.arange(n)*p; st=np.array([.47,1.30])*p; far=X[-1]+np.array([.88,1.68])*p; z=eave
    for s in(-1,1):
        W=frame_y((-hx,-hy) if s<0 else (hx,hy),(0,s)); f=(lambda u:u) if s<0 else (lambda u:L-np.asarray(u)); U,F,R=np.sort(f(X)),f(st),f(far); w,v=.90,.62
        lo=[hole(x,2.63,w,3.89) for x in U]+[hole(x,2.63,v,3.89) for x in R]+[hole(F[1],1.34,w*.8,2.33)]; mi=[hole(x,4.20,v,5.22) for x in F]; up=[hole(x,6.50,w,7.75) for x in U]+[hole(x,6.50,v,7.75) for x in (*F,*R)]
        wall(g,W,-.10,L+.10,-1.3,.36,(),B,y=-.10); wall(g,W,-.05,L+.05,.36,.9,(),B,y=-.05); wall(g,W,0,L,.9,4.05,lo,B,.2); wall(g,W,0,L,4.05,5.5,mi,B,.2); wall(g,W,0,L,5.5,z,up,B,.2)
        bar(g,W,(-.12,.30),(L+.12,.30),.07,.12,B); bar(g,W,(-.07,.84),(L+.07,.84),.07,.07,B); [windows(S,g,W,O,lite) for O in(lo,mi,up)]
        vents(g,W,U,.94); vents(g,W,U,4.87); lite or vents(g,W,U[::2],.42,.25,.27,-.05)
        bar(g,W,(0,8.10),(L,8.10),z-8.10,.06,B); lite or teeth(g,W,(0,7.92),(L,7.92),.5,.18,.06,.5)
        if not lite: [pipe(g,W,x,.1,z-.12) for x in(.16,L-.16,*f(np.array([X[0]+p*(i+.5) for i in range(4,n-2,6)])))]
        if banner and s<0: flag(g,W,X[0]+banner[0]*p,banner[1],banner[2])
    for s in(-1,1):   # gable ends: stone coping, a brick block at the peak, a tall arched window, the stair door
        W=frame_y((s*hx,hy) if s<0 else (s*hx,-hy),(s,0)); c=hy; zs=z+.28; b=.62; zb=zs+k*(c-b); do=hole(c,1.0,1.9,3.42) if s<0 else None; wi=hole(c,5.42,1.05,8.25,.525)
        wall(g,W,-.10,D+.10,-1.3,.36,(),B,y=-.10); wall(g,W,-.05,D+.05,.36,.9,(),B,y=-.05); wall(g,W,0,D,.9,4.3,[do] if do else (),B,.2); wall(g,W,0,D,4.3,z,[wi],B,.2); bar(g,W,(-.07,.84),(D+.07,.84),.07,.07,B); bar(g,W,(-.12,.30),(D+.12,.30),.07,.12,B)
        parapet(g,W,[(-.36,zs-.1),(0,zs),(c-b,zb),(c-b,zb+.95),(c+b,zb+.95),(c+b,zb),(D,zs),(D+.36,zs-.1)],z); [blk(g,x0,x1,-.10,.44,z-.10,zs+.05,G,None,W) for x0,x1 in((-.40,.12),(D-.12,D+.40))]; [blk(g,x0,x1,-.06,.40,zb+.02,zb+.95,G,None,W) for x0,x1 in((c-b-.04,c-b+.14),(c+b-.14,c+b+.04))]; blk(g,c-b-.12,c+b+.12,-.14,.48,zb+.93,zb+1.10,G,None,W); [poly(g,W,[(c+u-.05,zb+.2),(c+u+.05,zb+.2),(c+u+.05,zb+.75),(c+u-.05,zb+.75)],-.005,D_) for u in(-.2,0,.2)]
        windows(S,g,W,[wi],lite,k=6,arch=True)
        if do:
            soldier(g,W,c-1.25,c+1.25,3.42,3.80); poly(g,W,shape(do),.14,'paint'); bump(g,W,c-.95,c+.95,2.62,2.74,.05,'paint',.14); poly(g,W,[(c-.88,2.76),(c+.88,2.76),(c+.88,3.34),(c-.88,3.34)],.13,D_); steps(g,W,c,2.3,5,.98)
            if not lite: [bump(g,W,x-.015,x+.015,2.76,3.34,.03,C,.12) for x in np.linspace(c-.8,c+.8,13)]; [bump(g,W,x0,x1,1.,3.42,.06,'paint',.14) for x0,x1 in((c-.95,c-.86),(c+.86,c+.95),(c-.03,c+.03))]; [bump(g,W,c+.1,c+.55,zz,zz+.05,.05,'blackmetal',.13) for zz in(1.75,2.1)]
    tiles(g,-hx+.34,hx-.34,hy,z+.10,k,S=S,lite=lite); S.lib['lantern']=('roof',lantern(lite=lite)); mid=-hx+X[0]+(n-1)*p/2; S.put('lantern',[T((mid+(i-(lamps-1)/2)*4.7*p,0,z+.10+k*(hy-1.35))) for i in range(lamps)])
    if link:   # lower passage into the guard house
        a,w,h=hx-.05,3.1,8.0; o=lambda W,l:[wall(g,W,0,l,-1.3,4.3,[hole(min(1.4,l/2),2.63,.75,3.89)],B,.2),wall(g,W,0,l,4.3,h,[hole(min(1.4,l/2),5.9,.75,7.3)],B,.2)]
        for s in(-1,1): W=frame_y((a,-w) if s<0 else (a+link,w),(0,s)); o(W,link); u=min(1.4,link/2); windows(S,g,W,[hole(u,2.63,.75,3.89),hole(u,5.9,.75,7.3)],lite); bar(g,W,(0,h-.2),(link,h-.2),.2,.08,B)
        tiles(g,a+.3,a+link,w,h,.32,.25,lite=True,ridge=False)
    if annex: blk(g,hx-.05,hx+annex,-hy+.9,hy-.9,-1.3,6.,B); W=frame_y((hx,-hy+.9),(0,-1)); O=[hole(x,3.,.45,4.1) for x in np.linspace(annex*.3,annex*.75,2)]; [(poly(g,W,shape(o),-.01,'glass'),soldier(g,W,o['x']-.3,o['x']+.3,4.1,4.32,-.012)) for o in O]; [blk(g,hx+x,hx+x+.32,-hy+.86,-hy+1.2,5.9,6.24,B) for x in np.arange(.1,annex-.2,.55)]; blk(g,hx,hx+annex+.06,-hy+.84,hy-.84,5.82,5.96,B,'slate')
    return S
def cellblock(**k): L,D=k.get('L',36.4),k.get('D',9.); return _cells(lite=True,**k),_cells(**k),[pt('bars',0,-D/2-.1,7.1),pt('lantern',0,-1.4,10.9)]
def gable(g,W,w,z0,z,zr,mat=B,teeth_=True,lite=False,over=.0):
    """plain triangular gable of a hall w wide, its slopes finished with a raking moulding over teeth"""
    c=w/2; poly(g,W,[(0,z0),(w,z0),(w,z),(c,zr),(0,z)],0,mat); k=(zr-z)/c
    for a,b in(((0,z),(c,zr)),((c,zr),(w,z))): u=lambda d:((a[0],a[1]-d),(b[0],b[1]-d)); bar(g,W,*u(.42),.44,.12,mat); bar(g,W,*u(.10),.14,.22,mat); lite or not teeth_ or teeth(g,W,*u(.66),.46,.24,.09,.5)
def eyebrow(g,x,y,z,s,k,w=1.5,h=.62,lite=False):
    """low arched louvre standing on a roof slope that falls towards s"""
    W=frame_y((x-w/2,y) if s<0 else (x+w/2,y),(0,s)); u=np.linspace(0,1,7); P=[(0,0),(w,0),(w,h*.55)]+[(w*(1-t),h*.55+h*.45*np.sin(np.pi*t)) for t in u[1:-1]]+[(0,h*.55)]; poly(g,W,P,0,'dark'); D=h*1.1/k
    for a,b in zip(P[2:],P[3:]+[P[0]]): quad(g,W,(a[0],-.08,a[1]),(b[0],-.08,b[1]),(b[0],D,b[1]),(a[0],D,a[1]),'timber') if a[0]>b[0] else quad(g,W,(a[0],-.08,a[1]),(a[0],D,a[1]),(b[0],D,b[1]),(b[0],-.08,b[1]),'timber')
    for a,b in zip(P[2:-1],P[3:]): q=lambda p,d:(w/2+(p[0]-w/2)*(1-d),p[1]*(1-d*.9)); quad(g,W,(a[0],-.08,a[1]),(b[0],-.08,b[1]),(*[q(b,.14)[0]],-.08,q(b,.14)[1]),(q(a,.14)[0],-.08,q(a,.14)[1]),'timber')
    if not lite: [bump(g,W,w*.12,w*.88,h*.12+i*h*.15,h*.12+i*h*.15+.03,.05,'timber') for i in range(5)]
def _hub(w=17.,d=24.,eave=10.7,ridge=16.3,lite=False):
    S=H.Scene(); g=S.g('b'); x,y=w/2,d/2; k=(ridge-eave)/x; n=9; p=d/(n+.6)
    for s in(-1,1):
        W=frame_y((-x,y) if s<0 else (x,-y),(s,0)); f=(lambda v:v) if s<0 else (lambda v:d-v); X=[p*(i+.8) for i in range(n)]; lo=[hole(v,2.5,.98,4.55) for v in X]; up=[hole(v,6.05,.98,8.75) for v in X]
        wall(g,W,-.06,d+.06,-1.3,.55,(),B,y=-.06); wall(g,W,0,d,.55,5.3,lo,B,.2); wall(g,W,0,d,5.3,eave,up,B,.2); windows(S,g,W,lo,lite,'sash',4); windows(S,g,W,up,lite,'sash',4); soldier(g,W,0,d,2.2,2.44,-.012)
        bar(g,W,(0,9.62),(d,9.62),.10,.07,B); lite or teeth(g,W,(0,9.44),(d,9.44),.46,.18,.07,.5); bar(g,W,(0,eave-.12),(d,eave-.12),.14,.12,B); lite or vents(g,W,[X[i]+p*.5 for i in range(0,n-1,2)],.8,.3,.22); lite or [pipe(g,W,v,.1,eave-.2) for v in(.3,d*.5,d-.3)]
    for s in(-1,1): W=frame_y((x,y) if s>0 else (-x,-y),(0,s)); wall(g,W,-.06,w+.06,-1.3,.55,(),B,y=-.06); gable(g,W,w,.55,eave,ridge+.05,lite=lite)
    R=T(rz=np.pi/2); m=M(); tiles(m,-y+.35,y-.35,x,eave+.02,k,.12,'slate',lite=True); g.merge(m,R)
    for s in(-1,1):   # eyebrow vents and stacks along both slopes; the roof runs along y here
        m=M(); [eyebrow(m,v,s*(x*.60),eave+k*x*.40,s,k,lite=lite) for v in(-d*.33,-d*.11,d*.11,d*.33)]; g.merge(m,R)
        for v in(-d*.22,d*.02,d*.24): c=s*x*.78; z=eave+k*x*.22; m=M(); blk(m,v-.42,v+.42,c-.42,c+.42,z-.6,z+1.35,B); blk(m,v-.45,v+.45,c-.45,c+.45,z-.5,z+.02,'concrete'); blk(m,v-.44,v+.44,c-.44,c+.44,z+1.05,z+1.55,'concrete'); g.merge(m,R)
    # porch block on the open end: hipped roof, the scar of an older roof, a steel door
    b,q,h=4.5,2.6,eave; y1=-y-q
    for W,L in((frame_y((-b,y1),(0,-1)),2*b),(frame_y((-b,-y),(-1,0)),q),(frame_y((b,y1),(1,0)),q)):
        f=L>4; do=hole(L*.5,.35,1.9,3.35) if f else None; o=[] if f else [hole(L*.5,5.3,.42,7.2)]; wall(g,W,0,L,-1.3,4.2,[do] if f else (),B,.2); wall(g,W,0,L,4.2,h,o,B,.2); [poly(g,W,shape(v),.16,'glass') for v in o]
        bar(g,W,(0,h-1.0),(L,h-1.0),.10,.07,B); lite or teeth(g,W,(0,h-1.2),(L,h-1.2),.46,.2,.07,.5); bar(g,W,(0,h-.14),(L,h-.14),.16,.14,B)
        if f:
            [bar(g,W,a,c,.16,.10,'concrete') for a,c in(((.1,6.35),(L/2,8.75)),((L/2,8.75),(L-.1,6.35)))]; bump(g,W,L/2-.2,L/2+.2,8.7,9.15,.12,'concrete'); [bump(g,W,L*.5+v-.2,L*.5+v+.2,4.75,4.92,.05,'concrete') for v in(-2.2,0,2.2)]
            poly(g,W,shape(do),.13,'paint'); [bump(g,W,u0,u1,v0,v1,.05,'paint',.13) for u0,u1,v0,v1 in((L/2-.95,L/2-.8,.35,3.35),(L/2+.8,L/2+.95,.35,3.35),(L/2-.95,L/2+.95,2.55,2.68),(L/2-.05,L/2+.05,.35,3.35))]; [bump(g,W,L/2+c*.42-.33,L/2+c*.42+.33,v,v+.42,.015,D_,.12) for c in(-1,1) for v in(1.75,2.75)]; blk(g,L/2-1.3,L/2+1.3,-.9,.05,-1.,.32,G,'slab',W)
    e=.42; V=np.array([(-b-e,y1-e,h),(b+e,y1-e,h),(b+e,-y,h),(-b-e,-y,h),(-1.6,-y-1.0,h+2.5),(1.6,-y-1.0,h+2.5),(1.6,-y,h+2.5),(-1.6,-y,h+2.5)]); sl=np.hypot(2.5,q-1+e)
    from hanok import I as _; tilt=lambda f,uv:g.add(V[f],[[*range(len(f))]],[uv],I['darktile'],.5); q_=.28; tilt([0,1,5,4],[(0,-(b+e)/q_),(0,(b+e)/q_),(sl/.31,1.6/q_),(sl/.31,-1.6/q_)]); tilt([1,2,6,5],[(0,0),(0,(q+e)/q_),(3.3/.31,(q+e)/q_),(3.3/.31,1.4/q_)]); tilt([3,0,4,7],[(0,0),(0,(q+e)/q_),(3.3/.31,(q+e-1.4)/q_),(3.3/.31,0)]); g.add(V[[3,2,1,0]]-[0,0,.02],[[0,1,2,3]],None,I['timber'],.5)
    [bar_(g,V[a],V[c],.24) for a,c in((0,4),(1,5),(4,5))]; [quad(g,E4,*[tuple(np.add(V[i],(0,0,o))) for i,o in((a,-.16),(c,-.16),(c,.03),(a,.03))],'blackmetal') for a,c in((0,1),(1,2),(3,0))]
    return S
def bar_(g,a,b,t,mat='ridgetile'):
    a,b=np.array(a,float),np.array(b,float); L=np.linalg.norm(b-a); x=(b-a)/L; y=np.cross((0,0,1),x) if abs(x[2])<.99 else np.array([0,1.,0]); y=y-x*(x@y); y/=np.linalg.norm(y); box(g,(0,0,.06),(L,t,.24),0,I[mat],.5,T=frame((a+b)/2,x,y,np.cross(x,y)))
def guardhub(**k): return _hub(lite=True,**k),_hub(**k),[pt('chimney',k.get('w',17.)/2*.78,0,13.2)]
# ---------------------------------------------------------------- lettering
JAMO={'ㅅ':((.5,1,.06,0),(.5,.78,.94,0)),'ㄷ':((.08,.95,.92,.95),(.08,.95,.08,.05),(.08,.05,.95,.05)),'ㅁ':((.08,.95,.92,.95),(.92,.95,.92,.05),(.92,.05,.08,.05),(.08,.05,.08,.95)),'ㄴ':((.08,1,.08,.08),(.08,.08,.95,.08)),'ㄱ':((.05,.95,.92,.95),(.92,.95,.80,0)),
 'ㅈ':((.06,.95,.94,.95),(.5,.95,.06,0),(.5,.62,.94,0)),'ㅎ':((.38,1.05,.62,1.05),(.08,.80,.92,.80),(.3,.56,.7,.56),(.7,.56,.86,.28),(.86,.28,.7,0),(.7,0,.3,0),(.3,0,.14,.28),(.14,.28,.3,.56)),'ㅇ':((.3,1,.7,1),(.7,1,.94,.5),(.94,.5,.7,0),(.7,0,.3,0),(.3,0,.06,.5),(.06,.5,.3,1)),
 'ㅓ':((.75,1,.75,0),(.75,.55,.2,.55)),'ㅐ':((.35,.96,.35,.04),(.85,1,.85,0),(.35,.5,.85,.5)),'ㅕ':((.8,1,.8,0),(.8,.68,.25,.68),(.8,.38,.25,.38)),'ㅏ':((.35,1,.35,0),(.35,.52,.9,.52)),'ㅣ':((.6,1,.6,0),),'ㅜ':((0,.75,1,.75),(.5,.75,.5,0)),'ㅗ':((0,.2,1,.2),(.5,.2,.5,1)),'ㅘ':((0,.12,.62,.12),(.3,.12,.3,.5),(.82,1,.82,0),(.82,.5,1.02,.5)),
 'ㄹ':((.06,.95,.94,.95),(.94,.95,.94,.52),(.94,.52,.08,.52),(.08,.52,.08,.05),(.08,.05,.96,.05)),'ㅂ':((.08,1,.08,.05),(.92,1,.92,.05),(.08,.05,.92,.05),(.08,.55,.92,.55)),'ㅌ':((.08,.95,.92,.95),(.08,.95,.08,.05),(.08,.50,.88,.50),(.08,.05,.95,.05)),'ㅊ':((.32,1.08,.68,1.08),(.06,.84,.94,.84),(.5,.84,.06,0),(.5,.54,.94,0)),
 'ㅝ':((0,.38,.62,.38),(.32,.38,.32,.02),(.84,1,.84,0),(.60,.20,.84,.20)),'ㅔ':((.52,.96,.52,.04),(.88,1,.88,0),(.18,.55,.52,.55)),'ㅡ':((0,.4,1,.4),),'ㅍ':((.05,.95,.95,.95),(.30,.95,.30,.06),(.70,.95,.70,.06),(.02,.05,.98,.05)),'ㅠ':((0,.75,1,.75),(.34,.75,.34,0),(.66,.75,.66,0)),
 'ㅛ':((0,.2,1,.2),(.34,.2,.34,1),(.66,.2,.66,1)),'ㅑ':((.35,1,.35,0),(.35,.68,.9,.68),(.35,.38,.9,.38)),'ㅚ':((0,.12,.62,.12),(.3,.12,.3,.5),(.86,1,.86,0)),'ㅢ':((0,.24,.62,.24),(.86,1,.86,0)),'ㄲ':((.02,.95,.42,.95),(.42,.95,.34,0),(.54,.95,.96,.95),(.96,.95,.88,0))}
def syllable(c):
    """strokes (x0,z0,x1,z1) of one Hangul syllable in a unit square"""
    n=ord(c)-0xAC00; a='ㄱㄲㄴㄷㄸㄹㅁㅂㅃㅅㅆㅇㅈㅉㅊㅋㅌㅍㅎ'[n//588]; v='ㅏㅐㅑㅒㅓㅔㅕㅖㅗㅘㅙㅚㅛㅜㅝㅞㅟㅠㅡㅢㅣ'[n//28%21]; f={1:'ㄱ',4:'ㄴ',8:'ㄹ',16:'ㅁ',17:'ㅂ',21:'ㅇ'}.get(n%28); lo=.40 if f else 0.
    P=[(a,(.12,lo+(1-lo)*.52,.88,1)),(v,(0,lo,1,lo+(1-lo)*.44))] if v in 'ㅗㅛㅜㅡㅠ' else [(a,(.06,lo+(1-lo)*.45,.56,1)),(v,(0,lo,1,1))] if v in 'ㅘㅚㅝㅢ' else [(a,(.02,lo+.04,.55,.96)),(v,(.56,lo-.02,1,1))]
    if f: P.append((f,(.18,0,.86,.32)))
    return [(x0+(x1-x0)*p,z0+(z1-z0)*q,x0+(x1-x0)*r,z0+(z1-z0)*t) for k,(x0,z0,x1,z1) in P for p,q,r,t in JAMO[k]]
def letters(g,W,text,at,e,y,mat='yellow',t=.10):
    """raised letters e high; at(i) -> (x, z, lean) of the middle of letter i"""
    for i,c in enumerate(text):
        x,z,a=at(i); R=np.array([[np.cos(a),-np.sin(a)],[np.sin(a),np.cos(a)]])
        for s in syllable(c):
            p,q=((np.array(s).reshape(2,2)-.5)*e)@R+[x,z]; L=np.linalg.norm(q-p); u=(q-p)/L; box(g,(0,0,0),(L+t*e*.8,.05,t*e),0,I[mat],.5,T=W@frame(((p+q)[0]/2,y,(p+q)[1]/2),(u[0],0,u[1]),(0,1,0),(-u[1],0,u[0])))
# ---------------------------------------------------------------- office
def capped(g,W,x,w,p,z0,z1,h=.75,mat='edgewhite',brick=B):
    """buttress standing p out, its head a sloping white stone"""
    bump(g,W,x-w/2,x+w/2,z0,z1,p,brick,cap=False); a,b,q=x-w/2-.05,x+w/2+.05,p+.06; f=lambda *v:quad(g,W,*v,mat); f((a,-q,z1),(b,-q,z1),(b,-q,z1+.16),(a,-q,z1+.16)); f((a,-q,z1+.16),(b,-q,z1+.16),(b,0,z1+h),(a,0,z1+h)); f((a,0,z1),(a,-q,z1),(a,-q,z1+.16),(a,0,z1+h)); f((b,-q,z1),(b,0,z1),(b,0,z1+h),(b,-q,z1+.16)); f((a,0,z1),(b,0,z1),(b,-q,z1),(a,-q,z1))
def _office(w=29.3,d=20.1,wing=9.0,back=3.8,lite=False,sign=''):
    S=H.Scene(); g=S.g('b'); x,y=w/2,d/2; c=w/2-wing; yc=-y+back; z=9.2; e=1.15
    lowz=lambda v:10.55+(11.75-10.55)*(1-abs(v-wing/2)/(wing/2-1.1)) if abs(v-wing/2)<wing/2-1.1 else 10.55
    def front(W,sign_=0):   # one wing: four narrow windows a floor between pilasters that end in raking corbels
        X=[1.55+(wing-3.1)*i/3 for i in range(4)]; lo=[hole(v,1.45,.92,3.6) for v in X]; up=[hole(v,6.0,.92,8.25) for v in X]
        wall(g,W,0,wing,-1.3,4.8,lo,B,.24); wall(g,W,0,wing,4.8,z,up,B,.24); windows(S,g,W,lo,lite,'sash',3,.14); windows(S,g,W,up,lite,'sash',3,.14); parapet(g,W,[(0,10.55),(1.1,10.55),(wing/2,11.75),(wing-1.1,10.55),(wing,10.55)],z,.36)
        M_=[(X[i]+X[i+1])/2 for i in range(3)]; bump(g,W,0,wing,-1.3,.75,.10,B)
        for v in M_: bump(g,W,v-.17,v+.17,.75,lowz(v)-.35,.13,B)
        for a,b in zip([.45,*[m+.17 for m in M_]],[*[m-.17 for m in M_],wing-.45]):
            for i in range(3 if not lite else 1): bar(g,W,(a,lowz(a)-.98+i*.2),(b,lowz(b)-.98+i*.2),.2 if i<2 else .32,.05+.04*i,B)
        for v in(.36,wing-.36): bump(g,W,v-.36,v+.36,.75,lowz(v)-.2,.13,B); capped(g,W,v,.8,.42,-1.3,8.2,.85)
    front(frame_y((-x,-y),(0,-1))); front(frame_y((c,-y),(0,-1))); front(frame_y((x,y),(0,1))); front(frame_y((-c,y),(0,1)))
    # long sides: nine bays between slim capped piers, black gutter
    for s in(-1,1):
        W=frame_y((-x,y) if s<0 else (x,-y),(s,0)); n=9; p=d/(n+.35); X=[p*(i+.675) for i in range(n)]; lo=[hole(v,1.45,.92,3.6) for v in X]; up=[hole(v,6.0,.92,8.25) for v in X]; wall(g,W,0,d,-1.3,4.8,lo,B,.24); wall(g,W,0,d,4.8,z,up,B,.24); windows(S,g,W,lo,lite,'sash',3,.14); windows(S,g,W,up,lite,'sash',3,.14); bump(g,W,0,d,-1.3,.75,.10,B)
        [capped(g,W,p*(i+.175),.46,.20,.75,8.5,.32) for i in range(n+1)]; bar(g,W,(0,z-.3),(d,z-.3),.3,.16,B); lite or [pipe(g,W,p*(i+.175)+.42,.1,z-.2,-.1) for i in(0,4,8)]; [parapet(g,W@T((v,0,0)),[(0,10.55),(1.0,10.55)] if v<1 else [(0,10.55),(1.0,10.55)],z,.36) for v in(0,d-1.0)]
    # middle of the south-west side, set back between the wings
    W=frame_y((-c,yc),(0,-1)); L=2*c; m=L/2; pr=[1.35,2.45,L-2.45,L-1.35]; lo=[hole(v,1.45,.74,3.9) for v in pr]; up=[hole(v,6.0,.74,8.45,.2) for v in pr]; mid=[hole(m-.36,4.95,.5,5.75),hole(m+.36,4.95,.5,5.75)]; do=hole(m,.75,1.15,3.05); ar=hole(m,6.35,1.25,8.9,.5)
    wall(g,W,0,L,-1.3,4.8,[*lo,do],B,.24); wall(g,W,0,L,4.8,5.9,mid,B,.24); wall(g,W,0,L,5.9,9.4,[*up,ar],B,.24); [windows(S,g,W,O,lite,'sash',2,.14) for O in(lo,up)]; windows(S,g,W,[ar],lite,'sash',4,.14,arch=True); windows(S,g,W,mid,lite,'sash',2,.14)
    [capped(g,W,v,.85,.75,-1.3,7.6,.95) for v in(3.75,L-3.75)]; [capped(g,W,v,.5,.3,-1.3,7.7,.8) for v in(.3,L-.3)]; [bar(g,W,a,b,.20,.22,B) for a,b in(((m-1.15,3.75),(m,4.45)),((m,4.45),(m+1.15,3.75)))]; poly(g,W,shape(do),.16,'paint'); [poly(g,W,[(m+a,1.9),(m+a+.4,1.9),(m+a+.4,2.8),(m+a,2.8)],.15,'glass') for a in(-.46,.06)]; [blk(g,m-2.2,m+2.2,-.34*(4-i)-.75,.02,-1.,.72*(i+1)/4,G,'slab',W) for i in range(4)]
    P=[(-.04,10.9),(1.0,10.9),(m,15.4),(L-1.0,10.9),(L+.04,10.9)]; parapet(g,W,P,9.4,.40)
    def crown(W,q=0):
        [poly(g,W,shape(hole(v,12.35-.0*abs(v-m),.26,13.75+(.25 if v==m else 0),.13)),-.006,D_) for v in(m-.62,m,m+.62)]
        for s in(-1,1): [bar(g,W,(m+s*1.35,13.05-i*.17),(m+s*3.6,11.05-i*.17),.17,.10-.03*i,B) if s>0 else bar(g,W,(m-3.6,11.05-i*.17),(m-1.35,13.05-i*.17),.17,.10-.03*i,B) for i in range(3)]; bump(g,W,m+s*3.75-.15,m+s*3.75+.15,9.2,11.2,.10,B)
    crown(W)
    for s in(-1,1):   # the two short returns beside the recess
        R=frame_y((-c,-y),(1,0)) if s<0 else frame_y((c,yc),(-1,0)); wall(g,R,0,back,-1.3,4.8,(),B); wall(g,R,0,back,4.8,z,(),B); parapet(g,R,[(0,10.55),(.9,10.55)] if s<0 else [(back-.9,10.55),(back,10.55)],z,.3)
    # entrance side: three tall arches in a raised brick frame, granite canopy on two piers, broad steps
    W=frame_y((c,y),(0,1)); ar=[hole(m+v,6.15,1.65,9.0,.80) for v in(-2.6,0,2.6)]; lo=[hole(m+s*v,2.45,.52,4.1) for s in(-1,1) for v in(2.35,3.25,4.15)]; do=hole(m,1.1,1.75,4.0,.55); vz=[hole(m+s*v,.15,1.5,.6) for s in(-1,1) for v in(3.2,)]
    wall(g,W,0,L,-1.3,1.05,vz,B,.3); wall(g,W,0,L,1.05,4.8,[*lo,do],B,.24); wall(g,W,0,L,4.8,9.75,ar,B,.34); [poly(g,W,shape(v),.28,D_) for v in vz]; windows(S,g,W,lo,lite,'sash',2,.14,'blackmetal'); parapet(g,W,P,9.75,.40); crown(W)
    for o in ar:
        poly(g,W,shape(o),.22,'glass'); xx,s0,ww,tt,r=(o[i] for i in 'xswtr'); st=lambda a,b,z0,z1,p=.05:bump(g,W,a,b,z0,z1,p,C,.22); zs=tt-r; [st(xx-ww/2,xx+ww/2,z0,z0+.09) for z0 in(s0,zs-.05)]; [st(v-.05,v+.05,s0,zs) for v in(xx-ww/2+.05,xx,xx+ww/2-.05)]
        if not lite: [st(xx+q*ww/4+j*.13-.012,xx+q*ww/4+j*.13+.012,s0,zs,.03) for q in(-1,1) for j in(-1,0,1)]; [st(xx-ww/2,xx+ww/2,zz,zz+.025,.03) for zz in np.linspace(s0,zs,7)[1:-1]]; [bar_(g,(W@[xx,.19,zs,1])[:3],(W@[xx+np.cos(a)*r*1.0,.19,zs+np.sin(a)*r,1])[:3],.035,C) for a in np.radians([35,65,90,115,145])]
        R=(ww*ww/4+r*r)/(2*r); a=np.degrees(np.arcsin(min(1,ww/2/R))); [ring(g,W,xx,tt-R,R+q,R+q+.24,-a,a,24,[B],p) for q,p in((0,.04),(.24,.08),(.48,.14))]; ring(g,W,xx,tt-R,R-.09,R,-a,a,12,[C],-.17,edge=False)
    bump(g,W,m-4.3,m+4.3,5.72,6.02,.18,B); lite or teeth(g,W,(m-4.2,5.55),(m+4.2,5.55),.3,.17,.12,.5); [bump(g,W,m+v-.16,m+v+.16,6.02,8.2,.10,B) for v in(-4.0,-1.3,1.3,4.0)]; [capped(g,W,m+s*5.1,.9,.6,-1.3,8.6,.7) for s in(-1,1)]; [bump(g,W,m+s*5.1-.5,m+s*5.1+.5,5.6,5.78,.66,'edgewhite') for s in(-1,1)]
    poly(g,W,shape(do),.2,'paint'); [poly(g,W,[(m+a,2.4),(m+a+.27,2.4),(m+a+.27,3.2),(m+a,3.2)],.19,'glass') for a in(-.72,-.38,.11,.45)]; ring(g,W,m,3.45,0,.72,-88,88,12,['glass'],-.18,edge=False); bump(g,W,m-.88,m+.88,3.32,3.44,.06,C,.2); bump(g,W,m-.03,m+.03,1.1,3.32,.05,C,.2); [bump(g,W,m+s*1.45-.55,m+s*1.45+.55,1.05,4.75,.06,G) for s in(-1,1)]
    q=2.7; blk(g,m-3.9,m+3.9,-q,.0,4.86,5.42,G,'slab',W); blk(g,m-2.9,m+2.9,-q+.5,.0,4.66,4.86,G,None,W); [blk(g,m+s*1.85-.26,m+s*1.85+.26,-q+.45,-q+.97,1.05,4.7,G,None,W) for s in(-1,1)]; [blk(g,m-2.6-.32*(5-i),m+2.6+.32*(5-i),-q-.35*(5-i)+.1,.02,-1.2,1.05*(i+1)/6,G,'slab',W) for i in range(6)]
    sign and not lite and letters(g,W,sign,lambda i:(m+(i-(len(sign)-1)/2)*.40,5.14,0.),.32,-q-.03)
    if not lite:
        for s in(-1,1):   # rails beside the steps and in front of the basement
            for zz in(.95,): [bar_(g,(W@[m+s*2.75,-.15,1.05+zz,1])[:3],(W@[m+s*2.75,-q-.2,1.05+zz,1])[:3],.06,'maroon'),bar_(g,(W@[m+s*2.75,-q-.2,1.05+zz,1])[:3],(W@[m+s*3.9,-q-1.6,zz,1])[:3],.06,'maroon')]
            [blk(g,m+s*2.75-.02,m+s*2.75+.02,-v-.02,-v+.02,1.05,2.0,'maroon',None,W) for v in np.arange(.3,q+.3,.32)]
    # three roofs side by side, the middle one steep
    Q=T(rz=np.pi/2); k=(11.55-z)/(wing/2); m_=M(); [tiles(m_,-y+.36,y-.36,wing/2,z,k,.40,'slate',lite=lite,y0=s*(c+wing/2)) for s in(-1,1)]; g.merge(m_,Q); m_=M(); tiles(m_,yc+.4,y-.4,c,10.65,(15.1-10.65)/c,.05,'slate',lite=True); g.merge(m_,Q)
    for s in(-1,1): wall(g,frame_y((-c,y),(-1,0)) if s<0 else frame_y((c,yc),(1,0)),0,y-yc,8.8,10.62,(),B)
    return S
def office(**k): return _office(lite=True,**k),_office(**k),[pt('stair',0,k.get('d',20.1)/2+3.2,1.3),pt('dentil',9.8,-10.2,10.6)]
# ---------------------------------------------------------------- single-storey and plain gabled buildings
def _shed(w=20.,d=10.,eave=4.2,rise=2.4,sides=(),ends=((),()),cope=None,block=False,lamps=0,lantern_=(3.,1.2),vents_=True,brick=B,roof='darktile',piers=0,eaves=.42,teeth_=False,lite=False,monitor=None,style='bars',door=None):
    """gabled brick building. sides: [front, back] rows of [sill, top, width, count]; ends: [left, right] lists of [x, sill, width, top]; cope: material of the slab on raised gables, None for a roof that runs over them; piers: number of buttresses on the front"""
    S=H.Scene(); g=S.g('b'); hx,hy=w/2,d/2; k=rise/hy
    for i,s in enumerate((-1,1)):
        W=frame_y((-hx,-hy) if s<0 else (hx,hy),(0,s)); R=[r for r in (sides[i] if i<len(sides) else ())]; Z=[-1.3]+[(a[1]+b[0])/2 for a,b in zip(R[:-1],R[1:])]+[eave]; wall(g,W,-.05,w+.05,-1.3,.45,(),brick,y=-.05)
        for r,z0,z1 in zip(R,Z[:-1],Z[1:]): O=[hole(w*(j+.5)/r[3],r[0],r[2],r[1]) for j in range(r[3])]; wall(g,W,0,w,z0,z1,O,brick,.2); windows(S,g,W,O,lite,style,5); vents_ and vents(g,W,[o['x'] for o in O],.62 if z0<0 else z0+.1)
        if not R: wall(g,W,0,w,-1.3,eave,(),brick)
        bar(g,W,(0,eave-.26),(w,eave-.26),.26,.06,brick); teeth_ and not lite and teeth(g,W,(0,eave-.5),(w,eave-.5),.42,.2,.06,.5)
        if piers and s<0: [capped(g,W,w*(j+.5)/piers,.55,.5,-1.3,eave*.72,.5,G,brick) for j in range(piers)]
        lite or [pipe(g,W,v,.1,eave-.15) for v in(w*.5,)]
    for i,s in enumerate((-1,1)):
        W=frame_y((s*hx,hy) if s<0 else (s*hx,-hy),(s,0)); O=sorted([hole(d/2+v[0],*v[1:4],*v[4:5]) for v in ends[i]],key=lambda o:o['s']); wall(g,W,-.05,d+.05,-1.3,.45,(),brick,y=-.05); rows=sorted({o['s'] for o in O}); Z=[-1.3]+[(max(o['t'] for o in O if o['s']==a)+b)/2 for a,b in zip(rows[:-1],rows[1:])]
        for j,a in enumerate(rows): wall(g,W,0,d,Z[j],Z[j+1] if j+1<len(Z) else max(eave,max(o['t'] for o in O if o['s']==a)+.1) if a<eave-.5 else eave,[o for o in O if o['s']==a],brick,.2)
        big=[o for o in O if o['t']>eave]; top=eave if not big else eave
        if not O: wall(g,W,0,d,-1.3,eave,(),brick)
        wn=[o for o in O if o['w']<1.9 and o['s']>.4]; windows(S,g,W,wn,lite,style,6)
        for o in O:
            if o in wn: continue
            poly(g,W,shape(o),.13,'paint' if not door else door); [bump(g,W,a,b,o['s'],o['t'],.05,'paint' if not door else door,.13) for a,b in((o['x']-o['w']/2,o['x']-o['w']/2+.09),(o['x']-.04,o['x']+.04),(o['x']+o['w']/2-.09,o['x']+o['w']/2))]; soldier(g,W,o['x']-o['w']/2-.15,o['x']+o['w']/2+.15,o['t'],o['t']+.23)
        if cope: zs=eave+.24; b=.45; zb=zs+k*(hy-b); parapet(g,W,[(-.25,zs-.08),(0,zs),*([(hy-b,zb),(hy-b,zb+.55),(hy+b,zb+.55),(hy+b,zb)] if block else [(hy,eave+rise+.3)]),(d,zs),(d+.25,zs-.08)],eave,.3,.13,brick) if cope==G else parapet_(g,W,d,eave,rise,brick,cope)
        else: poly(g,W,[(0,eave),(d,eave),(hy,eave+rise)],0,brick)
        [poly(g,W,[(hy+v-.13,eave+rise*.52),(hy+v+.13,eave+rise*.52),(hy+v+.13,eave+rise*.52+.42),(hy+v-.13,eave+rise*.52+.42)],-.01,D_) for v in((-.3,.3) if not block else (0,))]
    x=hx-.3 if cope else hx+.35; tiles(g,-x,x,hy,eave+.06,k,eaves,roof,S=S,lite=lite)
    if lamps: S.lib['lantern']=('roof',lantern(lantern_[0],lantern_[1],k=max(.3,k),lite=lite)); S.put('lantern',[T((w*((i+.5)/lamps-.5)*.86,0,eave+.06+k*(hy-lantern_[1]))) for i in range(lamps)])
    if monitor: a,b=monitor[0]*hx,monitor[1]; z=eave+k*(hy-b); blk(g,-a,a,-b,b,z-.2,z+k*b+.75,'timber'); kk=.36; tiles(g,-a-.4,a+.4,b,z+.62+k*b-kk*b*.2,kk,.45,'metal',lite=True,ridge=False); [bump(g,frame_y((-a,-b) if s<0 else (a,b),(0,s)),.2+i*(2*a-.4)/8+.06,.2+(i+1)*(2*a-.4)/8-.06,z+.02,z+k*b+.42,.02,D_) for s in(-1,1) for i in range(8)]
    return S
def parapet_(g,W,d,eave,rise,brick,mat):
    """gable raised over the roof and finished with a thick pale band whose foot kicks out over the eaves"""
    c=d/2; P=[(-.5,eave-.35),(-.5,eave+.35),(-.05,eave+.45),(c-.55,eave+rise+.25),(c-.35,eave+rise+1.05),(c+.35,eave+rise+1.05),(c+.55,eave+rise+.25),(d+.05,eave+.45),(d+.5,eave+.35),(d+.5,eave-.35)]; parapet(g,W,P[1:-1],eave,.3,.10,brick)
    for a,b in zip(P[1:-2],P[2:-1]):
        if abs(a[0]-b[0])>1e-3: bar(g,W,(a[0],a[1]-.30),(b[0],b[1]-.30),.34,.05,mat)
    [blk(g,min(a,b),max(a,b),-.06,.36,eave-.35,eave+.3,mat,None,W) for a,b in((-.5,0),(d,d+.5))]
def shed(**k): return _shed(lite=True,**k),_shed(**k),[]
# ---------------------------------------------------------------- gate, towers, walls
def both(g,o,x,w,t,f):
    """call f(frame, front) for the outer face of a wall t thick centred on the local x axis, then for its inner face"""
    f(frame_y((x,-t/2),(0,-1)),True); f(frame_y((x+w,t/2),(0,1)),False)
def _gate(w=10.6,t=2.4,wall_h=5.2,sign='',tower=(7.3,1.62),lite=False):
    S=H.Scene(); g=S.g('b'); m=w/2; P=[(0,wall_h+.2),(1.25,7.55),(m,9.1),(w-1.25,7.55),(w,wall_h+.2)]
    def side(W,out):
        do=hole(m,0.,3.2,3.75,.62); sm=[hole(m+s*3.35,.0,.85,2.05) for s in(-1,1)]; wall(g,W,0,w,-1.3,4.6,[do,*sm] if out else [do,*sm],B,.45 if out else .30); wall(g,W,0,w,4.6,wall_h,(),B); poly(g,W,[(0,wall_h),(w,wall_h),*P[::-1]],0,B); poly(g,W,shape(do),.42 if out else .28,'paint'); [poly(g,W,shape(o),.40 if out else .26,'paint') for o in sm]
        yy=.42 if out else .28; R=(1.6**2+.62**2)/(2*.62); a=np.degrees(np.arcsin(1.6/R)); bump(g,W,m-.03,m+.03,0,3.75,.04,'blackmetal',yy)
        if not out and not lite: [bump(g,W,m-1.58,m+1.58,z,z+.10,.08,'paint',yy) for z in(.25,.95,1.65,2.35,3.0)]; [bump(g,W,m+v-.05,m+v+.05,0,3.3,.09,'paint',yy) for v in(-1.5,-.12,.12,1.5)]
        ring(g,W,m,3.75-R,R,R+(.72 if out else .55),-a-3,a+3,15,[G],.10); [blk(g,m+s*1.92-.34,m+s*1.92+.34,-.10,.05,2.75,3.55,G,None,W) for s in(-1,1)]; blk(g,m-.36,m+.36,-.14,.05,3.75,4.62,G,None,W)
        for o in sm: blk(g,o['x']-.75,o['x']+.75,-.06,.05,2.05,2.42,G,None,W); not lite and blk(g,o['x']-.36,o['x']+.36,-.09,-.05,2.12,2.34,'navy' if out else 'edgewhite',None,W)
        if out:
            [bump(g,W,m+s*2.45-.40,m+s*2.45+.40,-1.3,5.05,.42,B) for s in(-1,1)]; [blk(g,m+s*2.45-.45,m+s*2.45+.45,-.50,.02,5.05,5.6,G,None,W) for s in(-1,1)]; [blk(g,m+s*2.45-.42,m+s*2.45+.42,-.45,.02,-1.,.65,G,None,W) for s in(-1,1)]; blk(g,m-1.05,m+1.05,-.05,.02,5.55,6.35,'concrete',None,W); [bump(g,W,u-.38,u+.38,-1.3,4.4,.40,B) for u in(.38,w-.38)]; [blk(g,u-.42,u+.42,-.46,.02,4.4,5.0,G,None,W) for u in(.38,w-.38)]
            if sign and not lite: r=R+.36; n=len(sign); letters(g,W,sign,lambda i:(lambda b:(m+np.sin(b)*r,3.75-R+np.cos(b)*r,b))(np.radians(a*.86)*(2*(i+.5)/n-1)),.34,-.13)
        else: [poly(g,W,shape(hole(m+v,5.05,.30,6.75+(.2 if v==0 else 0),.15)),.0-.006,'dark' if lite else D_) for v in(-.85,0,.85)]
    both(g,None,-m,w,t,side)
    for a,b in zip(P[:-1],P[1:]):   # thick slab following the broken gable, front to back
        up=(-1 if a[0]<m else 1); W=frame_y((-m,-t/2),(0,-1)); cope(g,W,a,b,.22,-.16,t+.16,'concrete')
    for s in(-1,1): W=frame_y((-m,t/2),(-1,0)) if s<0 else frame_y((m,-t/2),(1,0)); poly(g,W,[(0,-1.3),(t,-1.3),(t,wall_h+.2),(0,wall_h+.2)],0,B)
    if tower: g.merge(_tower(tower[1],lite=lite),T((tower[0],.2,0)))
    return S
def _tower(r=1.62,foot=5.6,top=12.9,base=True,lite=False,sill=9.6,shaft='sagoe'):
    """octagonal lookout of weathered brick on a square foot, a sash window on every side"""
    m=M(); H_=M(); S=H.Scene(); a=np.pi/8; s=2*r*np.tan(a); R=r/np.cos(a)
    if base:
        for i in range(4):
            t=i*np.pi/2; n=np.array([np.sin(t),-np.cos(t)]); d=np.array([np.cos(t),np.sin(t)]); W=frame_y(n*r*1.04-d*r*1.04,n); L=2.08*r; wall(m,W,0,L,-1.3,foot-.5,(),B); bar(m,W,(0,foot-1.25),(L,foot-1.25),.12,.06,B); lite or teeth(m,W,(0,foot-1.05),(L,foot-1.05),.3,.3,.10,.45); bar(m,W,(0,foot-.72),(L,foot-.72),.24,.12,B)
            quad(m,W,(0,0,foot-.5),(L,0,foot-.5),(L,L/2,foot-.45),(0,L/2,foot-.45),'concrete')
            c=(n+np.array([-n[1],n[0]]))*r*1.04; q=[c,(n*r+d*s/2),(d*r+n*s/2)]   # pyramid over each corner of the foot
            V=np.array([(*q[0],foot-.5),(*q[1],foot-.5),(*q[2],foot-.5),(*((q[1]+q[2])/2),foot+1.0)]); m.add(V,[[0,3,1],[0,2,3]],None,I[B],.4); m.add(V,[[0,1,3],[0,3,2]],None,I[B],.4)
    z0=foot-.5 if base else -1.3
    for i in range(8):
        t=i*np.pi/4; n=np.array([np.sin(t),-np.cos(t)]); d=np.array([np.cos(t),np.sin(t)]); W=frame_y(n*r-d*s/2,n); o=hole(s/2,sill,s*.62,sill+1.55); wall(m,W,0,s,z0,sill-.5,(),shaft); wall(m,W,0,s,sill-.5,top-.95,[o],shaft,.22); soldier(m,W,s*.15,s*.85,sill+1.55,sill+1.78); soldier(m,W,s*.15,s*.85,sill-.2,sill)
        T_=H.Scene(); k=barred(T_,round(s*.62,2),1.55,2,'sash','edgewhite'); m.merge(T_.lib[k][1],W@T((s/2,.10,sill))) if not lite else poly(m,W,shape(o),.14,'glass')
        for j,(zz,h) in enumerate(((top-.95,.20),(top-.75,.20),(top-.55,.38))): e=.05*(j+1); f=1+e/r; q=[n*r*f-d*s/2*f,n*r*f+d*s/2*f]; Wj=frame_y(q[0],n); quad(m,Wj,(0,0,zz),(s*f,0,zz),(s*f,0,zz+h),(0,0,zz+h),shaft); quad(m,Wj,(0,.05,zz),(s*f,.05,zz),(s*f,0,zz),(0,0,zz),shaft)
    f=1+.15/r; V=[(np.sin(t)*R*f,-np.cos(t)*R*f,top-.17) for t in np.arange(8)*np.pi/4+a]; m.add(np.array(V),[[*range(8)]],None,I['concrete'],.5); m.add(np.array([(x*1.03,y*1.03,z) for x,y,z in V]+[(x*1.03,y*1.03,z+.10) for x,y,z in V]),[[i,(i+1)%8,(i+1)%8+8,i+8] for i in range(8)]+[[8+i for i in range(8)]],None,I['concrete'],.5)
    return m
def maingate(**k): return _gate(lite=True,**k),_gate(**k),[pt('masonry',2.45,-1.75,4.2)]
def lookout(**k):
    F,N=H.Scene(),H.Scene(); F.g('b').merge(_tower(lite=True,**k)); N.g('b').merge(_tower(**k)); return F,N,[]
def _yardwall(line,h=5.0,t=.5,piers=3.0,humps=(),out=1,ph=.72,cap='concrete',lite=False,brick=B,foot=1.4):
    """brick wall along [x, y, z of the ground]; piers: spacing of the sloping-headed buttresses on the outside (right of the line when out is 1); humps: [distance along the wall, half width, rise]"""
    S=H.Scene(); g=S.g('b'); P=np.array(line,float); L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P[:,:2],axis=0),axis=1))]; top=lambda s:np.interp(s,L,P[:,2])+h+sum(r*np.clip(1.7-1.7*abs(s-c)/w,0,1) for c,w,r in humps); gz=lambda s:np.interp(s,L,P[:,2])
    for i,(a,b) in enumerate(zip(P[:-1],P[1:])):
        l=L[i+1]-L[i]; d=(b-a)[:2]/l; n=np.array([d[1],-d[0]]); X=np.unique(np.r_[0,l,np.arange(8.,l-3,8.),[q for c,w,r in humps for q in(c-w-L[i],c-w*.41-L[i],c+w*.41-L[i],c+w-L[i]) if 0<q<l]])
        for s in(-1,1):
            W=frame_y(a[:2]+n*t/2,n) if s>0 else frame_y(b[:2]-n*t/2,-n); f=(lambda v:v) if s>0 else (lambda v:l-v)
            for u,v in zip(X[:-1],X[1:]):
                p,q=(u,v) if s>0 else (l-v,l-u); zp,zq=(gz(L[i]+f(p))-foot,gz(L[i]+f(q))-foot); tp,tq=top(L[i]+f(p)),top(L[i]+f(q)); quad(g,W,(p,0,zp),(q,0,zq),(q,0,tq),(p,0,tp),brick)
                if s>0: cope(g,W,(p,tp),(q,tq),.14,-.09,t+.09,cap)
            if piers and s==out:
                k=max(1,int(l/piers))
                for j in range(k): v=l*(j+.5)/k; z=gz(L[i]+f(v)); capped(g,W,v,.55,.42,z-foot,z+h*ph,.5,cap,brick)
    for e,j in((0,1),(-1,-2)): d=P[e,:2]-P[j,:2]; d/=np.linalg.norm(d); n=np.array([-d[1],d[0]]); W=frame_y(P[e,:2]-n*t/2,d); poly(g,W,[(0,P[e,2]-foot),(t,P[e,2]-foot),(t,top(L[e])),(0,top(L[e]))],0,brick)
    return S
def yardwall(**k): return _yardwall(lite=True,**k),None,[]
def _fan(r=22.,a0=170.7,a1=284.7,n=10,h=2.3,r0=3.4,t=.34,lite=False):
    """exercise yards: walls spreading from a look-out point, closed by a curved wall. angles in degrees from the local x axis"""
    S=H.Scene(); g=S.g('b'); A=np.radians(np.linspace(a0,a1,n+1)); at=lambda q,a:np.array([np.cos(a),np.sin(a)])*q
    def strip(p,q,z1,t=t): _run(g,p,q,-1.0,z1,t)
    B_=np.radians(np.linspace(a0,a1,2*n+1)); [strip(at(r,p),at(r,q),h) for p,q in zip(B_[:-1],B_[1:])]
    for i,a in enumerate(A): strip(at(r0,a),at(r,a),h if i in(0,n) else h-.25)
    for i,a in enumerate(A): p=at(r,a); blk(g,p[0]-.36,p[0]+.36,p[1]-.36,p[1]+.36,-1.,h+.22,B); blk(g,p[0]-.44,p[0]+.44,p[1]-.44,p[1]+.44,h+.22,h+.40,'concrete')
    q=[at(r0-1.,a) for a in np.linspace(A[0],A[-1],9)]; V=np.array([(*p,.35) for p in q]+[(*at(.8,A[0]+np.pi*.9),.35)]); c=M(); lathe(c,[(r0-1.1,-1.),(r0-1.1,.35)],12,I[B]); g.merge(c); m=M(); lathe(m,[(r0-1.0,.35),(r0-1.0,.47)],12,I['concrete']); g.merge(m)
    return S
def _run(g,p,q,z0,z1,t,mat=B,cap=B):
    d=q-p; l=np.linalg.norm(d); d=d/l; n=np.array([d[1],-d[0]]); f=t/2
    for s in(-1,1): W=frame_y(p+n*f,n) if s>0 else frame_y(q-n*f,-n); quad(g,W,(0,0,z0),(l,0,z0),(l,0,z1),(0,0,z1),mat)
    cope(g,frame_y(p+n*f,n),(0,z1),(l,z1),.10,-.05,t+.05,cap)
def fanyard(**k): return _fan(lite=True,**k),None,[]
def _gallows(ring,h=5.0,house=(9.6,5.4),at=(0.,0.),turn=0.,door=(0,.8),lite=False):
    """timber house with a tiled gable roof standing inside a high brick wall. ring: corners of the wall, counter-clockwise; door: [side, share along it]"""
    S=H.Scene(); g=S.g('b'); Q=np.array(ring,float); n=len(Q); t=.5
    for i in range(n):
        a,b=Q[i],Q[(i+1)%n]; l=np.linalg.norm(b-a); d=(b-a)/l; o=np.array([d[1],-d[0]]); W=frame_y(a,o); ho=[hole(l*door[1],0.05,1.35,2.15)] if i==door[0] else []; wall(g,W,0,l,-1.5,2.6,ho,B,.35); wall(g,W,0,l,2.6,h,(),B); V=frame_y(b-o*t,-o); wall(g,V,t,l-t,-1.5,h,(),B); cope(g,W,(0,h-.14),(l,h-.14),.16,-.07,t+.07,B)
        for p in ho: poly(g,W,shape(p),.33,'blackmetal'); bump(g,W,p['x']-.85,p['x']+.85,2.15,2.4,.05,G)
        k=max(2,int(l/5.2)); [capped(g,W,l*(j+.5)/k if not ho or abs(l*(j+.5)/k-ho[0]['x'])>1.3 else ho[0]['x']-1.7,.6,.45,-1.5,3.7,.35,'concrete') for j in range(k)]
    m=M(); w,d=house; hx,hy=w/2,d/2; e=3.3; k=.52
    for i,(p,nn,L) in enumerate((((-hx,-hy),(0,-1),w),((hx,-hy),(1,0),d),((hx,hy),(0,1),w),((-hx,hy),(-1,0),d))):
        W=frame_y(p,nn); poly(m,W,[(0,-1.),(L,-1.),(L,e),(0,e)],0,'timber'); bump(m,W,0,L,-1.,.35,.05,G); b=max(3,int(L/1.6)); [bump(m,W,L*j/b-.06*(j>0),L*j/b+.06*(j<b),.35,e,.05,'timber') for j in range(b+1)]; bump(m,W,0,L,2.35,2.45,.05,'timber'); [bump(m,W,L*(j+.5)/b-.42,L*(j+.5)/b+.42,1.3,2.25,.02,'glass') for j in range(b) if L==w and j%2]
        if L==d: poly(m,W,[(0,e),(d,e),(hy,e+k*hy)],0,'timber'); lite or [bump(m,W,v,v+.05,e,e+k*(hy-abs(v-hy))-.05,.03,'timber') for v in np.arange(.4,d-.2,.42)]
    tiles(m,-hx-.55,hx+.55,hy,e+.02,k,.6,S=None,lite=lite); g.merge(m,T((*at,0),rz=np.radians(turn))); return S
def gallows(**k): return _gallows(lite=True,**k),_gallows(**k),[]
# ---------------------------------------------------------------- around the yard
def revet(line,lean=.16,mat='fieldstone',foot=1.2,top='lawn',back=(),stair=None):
    """battered wall of rough stones round the free sides of a terrace. line: [x, y, z of the ground, z of the top], the open side on the right; the terrace is closed with a level cover that runs back to the points of back; stair: [x, y, z, x, y, z, width] of a flight up to it"""
    S=H.Scene(); g=S.g('b'); P=np.array(line,float); d=np.gradient(P[:,:2],axis=0); d/=np.linalg.norm(d,axis=1)[:,None]; n=np.c_[d[:,1],-d[:,0]]; V=[np.c_[P[:,:2]+n*(((P[:,3]-P[:,2]+foot)*lean)[:,None]),P[:,2]-foot],np.c_[P[:,:2],P[:,3]],np.c_[P[:,:2]-n*.5,P[:,3]+.02]]; L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P[:,:2],axis=0),axis=1))]
    grid(g,np.stack(V[:2]),I[mat],uv=np.stack([np.c_[L,V[0][:,2]],np.c_[L,V[1][:,2]]]),smooth=False,rnd=.5); grid(g,np.stack(V[1:]),I['stone'],smooth=False,rnd=.5); q=np.r_[V[2][:,:2],np.array(back,float).reshape(-1,2)]; zt=np.r_[V[2][:,2],np.full(len(q)-len(P),P[:,3].mean()+.02)]-.03; k,_=tri(q); g.add(np.c_[q,zt],[[int(x) for x in (f if np.cross(q[f[1]]-q[f[0]],q[f[2]]-q[f[0]])>0 else f[::-1])] for f in k],None,I[top],.5)
    if stair:
        a,b,w=np.array(stair[:3],float),np.array(stair[3:6],float),stair[6]; n_=max(2,int(round((b[2]-a[2])/.165))); u=(b-a)[:2]; l=np.linalg.norm(u); u/=l; W=frame((*a[:2],0),(u[1],-u[0],0),(*u,0),(0,0,1)); [blk(g,-w/2,w/2,l*i/n_,l*(i+1)/n_+.05,a[2]-1.,a[2]+(b[2]-a[2])*(i+1)/n_,G,'slab',W) for i in range(n_)]
        for s in(-1,1): blk(g,s*(w/2+.14)-.14,s*(w/2+.14)+.14,0,l+.3,a[2]-1.,a[2]+.1,G,None,W); quad(g,W,(s*(w/2+.02),0,a[2]),(s*(w/2+.02),l,b[2]),(s*(w/2+.26),l,b[2]),(s*(w/2+.26),0,a[2]),G)
    return S,None,[]
def poplar(h=17.,r=1.9,seed=5,bare=.16):
    """tall columnar poplar: limbs that leave the trunk low and climb almost straight up"""
    from sights import spray
    def make(lite):
        R=np.random.default_rng(seed); S=H.Scene(); m=M(); lf=M(); Z=np.linspace(0,1,8); C=np.c_[.18*np.sin(Z*5),.14*np.cos(Z*4)-.14,Z*h*.97]; lathe_(m,C,.30*(1-Z)**.8+.03,8 if not lite else 5); n=30 if not lite else 16
        for i in range(n):
            t=bare+(.93-bare)*(i+.5)/n; a=i*2.4+R.uniform(-.3,.3); p=np.array([np.interp(t,Z,C[:,j]) for j in range(3)]); w=r*np.sin(np.pi*min(1,.18+t*.86))**.7; l=h*(.30-.14*t)*R.uniform(.85,1.15); u=np.array([np.cos(a),np.sin(a),0]); q=np.linspace(0,1,5)[:,None]; K=p+u*w*(1-(1-q)**2.2)+np.array([0,0,l])*q**.92; lathe_(m,K,np.interp(q[:,0],[0,1],[.085*(1-t)+.03,.012]),5 if not lite else 3)
            for j in range(22 if not lite else 7):
                f=R.uniform(.12,1.); c=np.array([np.interp(f,q[:,0],K[:,k]) for k in range(3)]); d=np.array([*(u[:2]*.5+R.normal(size=2)*.5),R.uniform(.5,1.2)]); d/=np.linalg.norm(d); e=R.uniform(.30,.46)*(1.7 if lite else 1.); spray(lf,c+d*e*.8,d,e,R,'sprig',.8)
        g=S.g('b'); g.merge(m); g.merge(lf); return S
    return make(True),make(False),[]
def lathe_(m,C,r,k):
    """tube of changing width along the points C"""
    C=np.asarray(C,float); r=np.broadcast_to(r,len(C)); d=np.gradient(C,axis=0); d/=np.linalg.norm(d,axis=1)[:,None]; x=np.cross(d,[.3,1,.1]); x/=np.linalg.norm(x,axis=1)[:,None]; y=np.cross(d,x); a=np.arange(k+1)/k*2*np.pi; P=C[:,None]+(x[:,None]*np.cos(a)[None,:,None]+y[:,None]*np.sin(a)[None,:,None])*r[:,None,None]; grid(m,P,I['oldbark'],smooth=True,rnd=.5)
def flagpole(h=8.,cloth='white'):
    """pole with a flag hanging in light air"""
    S=H.Scene(); g=S.g('b'); m=M(); lathe(m,[(.16,0),(.16,.5),(.05,.55),(.035,h)],8,I['white']); lathe(m,[(.0,h-.02),(.07,h+.05),(.0,h+.14)],8,I['yellow']); g.merge(m); u,v=np.meshgrid(np.linspace(0,1,7),np.linspace(0,1,6)); fold=np.stack([.05+u*.62,.13*np.sin(u*7+v*2)*u,h-.15-v*1.15-u*.75-.1*u*v],2); [grid(g,fold+[0,e,0],I[cloth],smooth=True,rnd=.6,flip=f) for e,f in((0,False),(.05,True))]
    return S,None,[]
def furnish(lamps=(),benches=()):
    """yard furniture placed one by one. lamps: [x, y, z, turn] of dark poles with a pair of arms; benches: [x, y, z, turn] of timber benches on iron feet"""
    S=H.Scene(); a=M(); lathe(a,[(.11,-.3),(.11,.7),(.06,.75),(.05,4.6)],8,I['blackmetal'])
    for s in(-1,1): lathe_k(a,[(0,0,4.25),(s*.35,0,4.55),(s*.8,0,4.6)],.03); box(a,(s*.85,0,4.55),(.42,.18,.09),0,I['blackmetal'],.5); box(a,(s*.85,0,4.495),(.34,.13,.03),0,I['edgewhite'],.9)
    b=M(); [box(b,(0,-.18+.12*i,.44),(1.7,.09,.04),0,I['timber'],.6) for i in range(4)]; [box(b,(0,.27+.03*i,.60+.14*i),(1.7,.035,.10),0,I['timber'],.6) for i in range(3)]; [box(b,(x,.03,.21),(.06,.46,.42),0,I['blackmetal'],.4) for x in(-.7,.7)]; [box(b,(x,.29,.66),(.05,.05,.5),0,I['blackmetal'],.4) for x in(-.7,.7)]
    S.lib.update(lamppost=('works',a),bench=('works',b))
    for k,P in(('lamppost',lamps),('bench',benches)): P and S.put(k,[T((x,y,z),rz=np.radians(t)) for x,y,z,t in P])
    x,y,z=np.mean([p[:3] for p in(*lamps,*benches)],0); box(S.g('b'),(*(lamps or benches)[0][:2],(lamps or benches)[0][2]-.2),(.05,.05,.05),0,I['granite']); return S,None,[]
def lathe_k(m,C,r):
    for p,q in zip(C[:-1],C[1:]): p,q=np.array(p,float),np.array(q,float); L=np.linalg.norm(q-p); x=(q-p)/L; y=np.array([0,1.,0]); box(m,(0,0,0),(L+r,2*r,2*r),0,I['blackmetal'],.5,T=frame((p+q)/2,x,y,np.cross(x,y)))
MAKE=dict(furnish=furnish,cellblock=cellblock,guardhub=guardhub,office=office,shed=shed,maingate=maingate,brick_lookout=lookout,yardwall=yardwall,fanyard=fanyard,gallows=gallows,revet=revet,poplar=poplar,flagpole=flagpole)
