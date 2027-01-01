"""Lotte World Tower: two shells of glass behind white fins that close round a seam on two opposite corners and part at the top, where the skin ends and only the fins and their frame go on.
Local frame of the makers here: origin on the axis of the tower, z from the pavement, y along the seam and x towards the rounded corner of a shell, in metres.
Half widths, the gap of the seam and the heights of the plant floors were read from a view square to the seam and a view across it, each solved on its own."""
import numpy as np, hanok as H, functools
from scipy.interpolate import PchipInterpolator as PC
from scipy.ndimage import gaussian_filter1d
from kit import *
from parts import I
from masonry import quad,bump
from steam import tube
from seoultower import bar
pt=lambda k,x,y,z,n=(0,-1.,0):(k,np.array([x,y,z],float),np.asarray(n,float))
E4=np.eye(4); GLASS,SLOT,FIN,PIER,FRAME='towerglass','finslot','towerwhite','stonewhite','towerwhite'
HALF=PC([0,135,165,203,241,279,317,355,394,432,471,505,541,555],[34.4,34.8,34.3,32.9,31.3,29.4,27.0,24.3,21.2,18.6,15.9,13.1,10.5,9.5])     # centre to the plane of a face
BOW=PC([0,200,350,450,555],[1.45,1.6,1.3,.7,.15]); ROUND=PC([0,150,240,330,400,470,555],[17.,16.5,13.,9.5,7.6,6.4,3.8]); GAP=lambda z:1.6+3.2*np.asarray(z)/555.
STEP=PC([0,150,313,467,510,541,555],[2.9,2.9,2.45,1.63,1.36,1.12,1.06])          # from one fin to the next
FLOOR=PC([0,38,192,310,420,510,560],[0,7,41,71,101,121,133])                     # storeys below a height
TOP,CROWN=555.,510.
PLANT=[57.]+[101.5,105.5,109.5]+[180.5,184.7,189.]+[260.,263.6]+[309.,312.7,316.4,320.1]+[331.]+[349.,352.7]+[418.5,422.1,425.7,429.3]+[464.,467.7]
@functools.lru_cache(None)
def line(z,n=420):
    """half outline of a shell at a height, from the glass beside the seam to the middle of the rounded corner: points, outward normals, lengths, and the length of the flat part"""
    h,b,r,g=float(HALF(z)),float(BOW(z)),float(ROUND(z)),float(GAP(z))+1.05; s0,s1=h-2**.5*g,-(h-r); s=np.linspace(s0,s1,n//3*2); m,l=(s0+s1)/2,(s0-s1)/2; d=h+b*(1-((s-m)/l)**2); q=2**-.5; A=np.c_[(d-s)*q,(d+s)*q]
    a=np.linspace(np.pi/4,0,n//3)[1:]; B=np.c_[2**.5*(h-r)+r*np.cos(a),r*np.sin(a)]; P=np.r_[A,B]; L=np.r_[0,np.cumsum(np.hypot(*np.diff(P,axis=0).T))]; flat=L[len(A)-1]; u=np.linspace(0,L[-1],n); P=np.c_[np.interp(u,L,P[:,0]),np.interp(u,L,P[:,1])]
    M_=np.r_[2*P[0]-P[80:0:-1],P,(P[-2:-82:-1]*[1,-1])]; k=1.6/(u[1]-u[0])*h/34; M_=np.c_[gaussian_filter1d(M_[:,0],k),gaussian_filter1d(M_[:,1],k)]; t=np.gradient(M_,axis=0)[80:80+n]; P=M_[80:80+n]; t/=np.hypot(*t.T)[:,None]; return P,np.c_[-t[:,1],t[:,0]],u,flat
def at(z,S,out=0.):
    """points on the outline at lengths S from the seam, moved outwards"""
    P,N,u,_=line(z); S=np.atleast_1d(S); f=lambda a:np.interp(S,u,a); n=np.c_[f(N[:,0]),f(N[:,1])]; p=np.c_[f(P[:,0]),f(P[:,1])]+n*out; return p,n
def levels(a,b,step,stops=()): return sorted({round(float(z),2) for z in [*np.linspace(a,b,max(1,round((b-a)/step))+1),*[s for s in stops if a<s<b]]})
M2=np.diag([1.,-1.,1.])
def both(g,add,*a,other=None,**k):
    """run a builder for the half at positive y and mirror it across the x axis; other: builder of the mirrored half where it differs"""
    m=M(); add(m,*a,**k); g.merge(m);
    if other: m=M(); other(m,*a,**k)
    W=np.eye(4); W[1,1]=-1; g.merge(m,W)
def glass(m,lite,far=False):
    Z=levels(0,CROWN,42 if lite else 17); nf,nc=(3,3) if lite else (6,7); P=[];U=[]
    for z in Z:
        L,F_=line(z)[2][-1],line(z)[3]; S=np.r_[np.linspace(0,F_,nf+1),np.linspace(F_,L,nc+1)[1:]]; p,_=at(z,S); P.append(np.c_[p,np.full(len(p),z)]); U.append(np.c_[S/(float(STEP(z))/2),np.full(len(p),float(FLOOR(z)))])
    P,U=np.array(P),np.array(U); k=nf+1; grid(m,P[:,:k],I[GLASS],uv=U[:,:k]*([-1,1] if far else 1),smooth=True,rnd=.5); V=U[:,k-1:].copy(); V[:,:,0]+=-V[:,-1:,0]+.5+60; V[:,:,0]=121-V[:,:,0] if far else V[:,:,0]; grid(m,P[:,k-1:],I[GLASS],uv=V,smooth=True,rnd=.5)
def mullions(m):
    """thin white bars on the rounded corner, one to a pane, counted from its middle"""
    Z=levels(0,CROWN-.6,17)
    for j in range(12):
        S=lambda z:line(z)[2][-1]-(j+.5)*float(STEP(z))/2; ok=[i for i,z in enumerate(Z) if S(z)>line(z)[3]+.35]
        for run in np.split(np.array(ok,int),np.where(np.diff(ok)>1)[0]+1):
            if len(run)<2: continue
            def c(z,s,o): p,n=at(z,S(z),o); return [*(p[0]+np.array([-n[0,1],n[0,0]])*s),z]
            for a,b in(((-.04,.24),(.04,.24)),((.04,.24),(.04,0)),((-.04,0),(-.04,.24))): strip(m,[Z[i] for i in run],lambda z:[c(z,*a),c(z,*b)],FIN,flip=True)
def strip(m,Z,f,mat,uv=None,flip=False,rnd=.5,smooth=False): grid(m,np.array([f(z) for z in Z]),I[mat],uv=None if uv is None else np.array([uv(z) for z in Z]),smooth=smooth,rnd=rnd,flip=flip)
def fins(m,lite):
    """white blades held off the glass by brackets; each ends where the flat of the face has become too narrow for it"""
    Z=np.array(levels(0,CROWN,42 if lite else 17)); flat=np.array([line(z)[3] for z in Z])
    for k in range(1,19):
        S=lambda z:k*float(STEP(z)); ok=[z for z,f in zip(Z,flat) if S(z)<=f+.2]
        if not ok: continue
        zt=max(ok); nx=[z for z in Z if z>zt]
        if nx: a=np.linspace(zt,nx[0],12); zt=max(z for z in a if S(z)<=line(round(float(z),2))[3]+.25); ok=[*ok,round(float(zt),2)] if zt-ok[-1]>.5 else ok
        w=.15 if lite else .105; A,B=.20,1.05
        def c(z,s,o): p,n=at(z,S(z),o); t=np.array([-n[0,1],n[0,0]]); return [*(p[0]+t*s),z]
        strip(m,ok,lambda z:[c(z,-w,B),c(z,w,B)],FIN,flip=True); strip(m,ok,lambda z:[c(z,w,B),c(z,w,A if not lite else 0)],FIN,flip=True); strip(m,ok,lambda z:[c(z,-w,A if not lite else 0),c(z,-w,B)],FIN,flip=True)
        if lite: continue
        for sg in(-1,1): strip(m,ok,lambda z:[c(z,sg*w*.8,A),c(z,sg*w*.8,.0)][::sg],SLOT,uv=lambda z:[(0,z/4.4-63),(1,z/4.4-63)],flip=True)
        z=ok[-1]
        if z<CROWN-1: V=[c(z,-w,B),c(z,w,B),c(z,w,A),c(z,-w,A)]; m.add(np.array(V),[[0,1,2,3]],None,I[FIN],.5)
def plant(m,lite):
    """louvres of the plant floors, over the middle of each face between its fins"""
    for z in PLANT:
        h,g,p=float(HALF(z)),float(GAP(z))+1.05,float(STEP(z)); s0=h-2**.5*g; k0=int(np.ceil((s0-.5*h)/p)); k1=int((s0+.22*h)/p); t=2.5 if z<250 else 2.2
        if lite: a,_=at(z,np.linspace(k0*p,k1*p,4),.05); grid(m,np.stack([np.c_[a,np.full(4,z-t/2)],np.c_[a,np.full(4,z+t/2)]]),I['postdark'],smooth=False,rnd=.5); continue
        for k in range(k0,k1):
            for j in range(2):
                a,_=at(z,[(k+j*.5)*p+.05,(k+j*.5+.5)*p-.05],.06); lo,hi=np.c_[a,[z-t/2]*2],np.c_[a,[z+t/2]*2]; m.add(np.array([lo[1],lo[0],hi[0],hi[1]]),[[0,1,2,3]],None,I['postdark'],.35+.3*((k*7+j*3)%5)/5)
                for f in(.34,.67): q=lo[0]+(lo[1]-lo[0])*f; n=np.array([-(lo[0]-lo[1])[1],(lo[0]-lo[1])[0],0]); n/=np.linalg.norm(n); e=(lo[1]-lo[0])/np.linalg.norm(lo[1]-lo[0])*.05; u=np.array([0,0,t]); v=q+n*.05; m.add(np.array([v+e,v-e,v-e+u,v+e+u]),[[0,1,2,3]],None,I['sheetgrey'],.5)
    for z in(206.,) if lite else (206.,209.9):      # a row across the rounded corner
        L=line(z)[2][-1]; F_=line(z)[3]; S=np.linspace(F_+(1. if z<208 else .7*(L-F_)),L,3 if lite else 7 if z<208 else 3); a,_=at(z,S,.05); grid(m,np.stack([np.c_[a,np.full(len(S),z-1.1)],np.c_[a,np.full(len(S),z+1.1)]]),I['postdark'],smooth=False,rnd=.5)
def jamb(z):
    """corners of the white pier beside the seam, from the glass round to the inside of the recess"""
    p,n=at(z,[0.]); p,n=p[0],n[0]; g=float(GAP(z)); t=np.array([-n[1],n[0]]); return p,p+n*.55,np.array([g+.42,p[1]+.62+.25]),np.array([g,p[1]+.05]),np.array([g,p[1]-depth(z)])
depth=lambda z:np.interp(z,(0,38,300,490,510,555),(2.2,2.6,3.0,3.4,2.2,1.9))
def pier(m,lite):
    Z=levels(0,TOP-.3,42 if lite else 17,(CROWN,)); J={z:jamb(z) for z in Z}; d=lambda z,i:[*J[z][i],z]
    for a,b in((0,1),(1,2),(2,3),(3,4)): w=np.linalg.norm(J[0.][a]-J[0.][b]); strip(m,Z,lambda z:[d(z,b),d(z,a)],PIER,uv=lambda z:[(w,z),(0,z)],rnd=.45+.05*a)
    if lite: return
    for z in np.arange(4.5,TOP-2,4.1):      # open joints between the panels
        q=[np.array([*p,z]) for p in jamb(round(float(z),2))]; c=np.mean(q[1:4],0)
        for a,b in((1,2),(2,3)): o=np.cross(q[a]-q[b],(0,0,1.)); o*=.012/np.linalg.norm(o); e=np.array([0,0,.03]); m.add(np.array([q[b]+o-e,q[a]+o-e,q[a]+o+e,q[b]+o+e]),[[0,1,2,3]],None,I['seamgrey'],.5)
def recess(g,lite):
    """glass wall at the back of the seam with the floors, the loggias of the homes and the open deck under the roof; one end of the building, at positive y"""
    Z=levels(0,CROWN,42 if lite else 17,(476.,491.)); y=lambda z:float(at(z,[0.])[0][0,1]-depth(z)); w=lambda z:float(GAP(z))
    for a,b in((0,476.),(491.,CROWN+.1)):
        z_=[z for z in Z if a<=z<=b]; strip(g,z_,lambda z:[(-w(z),y(z),z),(w(z),y(z),z)],GLASS,uv=lambda z:[(-w(z)/1.05-20,float(FLOOR(z))),(w(z)/1.05-20,float(FLOOR(z)))],smooth=True)
    V=[(-w(476),y(476)-3.,476.),(w(476),y(476)-3.,476.),(w(491),y(491)-3.,491.),(-w(491),y(491)-3.,491.)]; g.add(np.array(V)[::-1],[[0,1,2,3]],None,I['inkmetal'],.5)
    if lite: return
    inv=PC(np.arange(0,122.),np.interp(np.arange(0,122.),FLOOR(np.arange(0,560,.5)),np.arange(0,560,.5)))
    for k in range(7,121):
        z=float(inv(k)); W=w(z); Y=y(z)
        if 474<z<492: continue
        if 41<=k<71:
            Yf=Y+1.5; box(g,(0,(Y+Yf)/2,z),(2*W,Yf-Y,.26),0,I['sheetgrey'],rnd=.5); k%3 and g.add(np.array([(W,Yf,z+.1),(-W,Yf,z+.1),(-W,Yf,z+1.2),(W,Yf,z+1.2)]),[[0,1,2,3],[3,2,1,0]],None,I['clearpane'],.5); tube(g,[(-W,Yf,z+1.2),(W,Yf,z+1.2)],.035,'tubegrey',4,cap=False)
        else: bump(g,frame((0,Y,0),(-1,0,0),(0,-1,0),(0,0,1)),-W,W,z-.16,z+.16,.10,'sheetgrey')
def skydeck(g,lite):
    """glazed bay that stands out of the seam below the roof, with the deck of glass floors in it"""
    n=5 if lite else 13; z0,z1=477.6,490.2; w0,w1=float(GAP(z0))-.15,float(GAP(z1))-.15; Y=float(at(484.,[0.])[0][0,1]); a=np.linspace(0,np.pi,n); ex=lambda w:np.c_[w*np.sign(np.cos(a))*np.abs(np.cos(a))**.55,Y-3.+4.9*np.abs(np.sin(a))**.55]; A,B=ex(w0),ex(w1)
    P=lambda z:A+(B-A)*(z-z0)/(z1-z0)
    for za,zb,mt in((z0-.5,z0+.7,FIN),(z0+.7,z0+4.2,GLASS),(z0+4.2,z0+4.5,FIN),(z0+4.5,z0+8.2,GLASS),(z0+8.2,z0+8.5,FIN),(z0+8.5,z1-.8,'clearpane'),(z1-.8,z1,FIN)): L=np.r_[0,np.cumsum(np.hypot(*np.diff(A,axis=0).T))]; grid(g,np.stack([np.c_[P(z),np.full(n,z)] for z in(za,zb)]),I[mt],uv=np.stack([np.c_[L/1.2-20,np.full(n,v)] for v in(104.,105.)]) if mt==GLASS else None,smooth=mt!=FIN,rnd=.5,flip=True)
    for z,up in((z0-.5,0),(z1,1)): q=np.c_[P(z),np.full(n,z)]; g.add(q if up else q[::-1],[list(range(n))],None,I['sheetgrey'],.5)
    if not lite:
        for p in P(z0)[1:-1:2]: bar(g,(*p,z0+.7),(*(P(z1)[[np.argmin(np.hypot(*(P(z0)-p).T))]][0]),z1-.8),.12,FIN)
def lattice(m,lite):
    """white lines of the frame that shows behind the upper glass: crosses of one corner to the other on every face"""
    for z0 in(440.,462.,484.):
        for a,b in((0,1),(1,0)):
            n=4 if lite else 9; T_=np.linspace(0,1,n); Q=[]
            for t in T_: z=min(CROWN-1,z0+22*t); p,nn=at(round(z,2),(a+(b-a)*t)*line(round(z,2))[2][-1],.07); Q.append(([*p[0],z],[-nn[0,1],nn[0,0],0]))
            e=np.array([0,0,.34]); G=np.array([[np.array(p)-e,np.array(p)+e] for p,_ in Q]); grid(m,G,I[FIN],smooth=False,rnd=.5,flip=a==0)
def crownfins(S,m,lite):
    """tubes of the open crown with slanted ends, the band of plates below them, rings and braces of the frame behind"""
    Z=levels(CROWN,TOP,15 if lite else 5.6); n=int(line(CROWN)[2][-1]/float(STEP(CROWN)))+1
    for k in range(0,n+1):
        S_=lambda z:(k+.35)*float(STEP(z)); ok=[z for z in Z if S_(z)<=line(z)[2][-1]-.1]
        if len(ok)<2: continue
        r=.19; c=lambda z,s,o:[*(lambda p,nn:p[0]+np.array([-nn[0,1],nn[0,0]])*s)(*at(z,S_(z),o)),z]; top=ok[-1]>TOP-1; f=lambda z,o:z+(0 if not top or z<TOP-.1 else -.55*o)
        sec=[(-r*.7,.42),(r*.7,.42),(r,.10),(r*.6,-.16),(-r*.6,-.16),(-r,.10)] if not lite else [(-r,.42),(r,.42),(0,-.1)]
        P=np.array([[(*c(z,s,o)[:2],f(z,o)) for s,o in sec+sec[:1]] for z in ok]); grid(m,P,I[FIN],smooth=not lite,rnd=.5,flip=True); m.add(P[-1][:-1],[list(range(len(sec)))],None,I[FIN],.5)
    for za,zb,o in((CROWN-.6,CROWN+2.1,.34),(CROWN+2.5,CROWN+5.8,.30)):
        A=[]
        for z in(za,zb): L=line(round(z,2))[2][-1]; p,_=at(round(z,2),np.linspace(0,L,5 if lite else 14),o); A.append(np.c_[p,np.full(len(p),z)])
        grid(m,np.array(A),I[FIN],smooth=True,rnd=.5); grid(m,np.array([A[1],np.c_[A[1][:,:2]*.96,A[1][:,2]]]),I[FIN],smooth=False,rnd=.5)
    R=[CROWN+6.5+5.55*i for i in range(8)]; R[-1]=TOP-1.2; ring=lambda z,k,o:np.c_[at(round(z,2),np.linspace(.2,line(round(z,2))[2][-1],k),-o)[0],np.full(k,z)]
    for z in R[::3] if lite else R:
        q=ring(z,4 if lite else 7,1.0); tube(m,q,.24,FRAME,4 if lite else 7,cap=False); 
        if not lite: tube(m,ring(z+1.1,5,.72),.05,FRAME,4,cap=False)
    if lite: return
    for i,(a,b) in enumerate(zip(R[:-1],R[1:])):
        A,B=ring(a,5,1.0),ring(b,5,1.0)
        for j in range(0,4): tube(m,[A[j],B[j+1]] if (i+j)%2 else [A[j+1],B[j]],.17,FRAME,6,cap=False)
def ear(S,g,lite):
    """inside of one half of the crown: roof, floors, stair tower, ladder mast and the balconies over the gap"""
    def plate(z,t,mat,inn=.9,under=None,x0=None):
        k=4 if lite else 8; L=line(round(z,2))[2][-1]; p=at(round(z,2),np.linspace(0,L,k),-inn)[0]; q=np.r_[p,(p*[1,-1])[::-1][1:]]; x0_=float(GAP(z))+.7 if x0 is None else x0; q[0,0]=q[-1,0]=x0_; q=q if area(q)>0 else q[::-1]; n=len(q); V=np.r_[np.c_[q,np.full(n,z)],np.c_[q,np.full(n,z+t)]]; t_,_=tri(q); t_=[list(map(int,f)) if area(q[f])>0 else list(map(int,f[::-1])) for f in t_]
        g.add(V,[[a+n for a in f] for f in t_]+[f[::-1] for f in t_]+[[i,(i+1)%n,(i+1)%n+n,i+n] for i in range(n)],None,I[mat],.5)
    plate(TOP-1.6,.5,'sheetgrey'); plate(CROWN+.1,.3,'tubegrey',.3)
    if lite: return
    for z in(CROWN+12.,CROWN+21.7,541.,546.6): plate(z,.14,'stepgrate',1.5,x0=float(HALF(z))*2**.5-4.9)
    for a in np.linspace(-1,1,7): bar(g,(5.6,a*7.4,TOP-1.8),(10.9-abs(a)*3.6,a*3.2,TOP-1.8),.22,FRAME)
    for sy,w,d in((1,2.7,1.7),):       # stair tower at one end
        z0,z1=CROWN+1,TOP-2.6; x=float(GAP(535.))+.95; y=6.1*sy; C=[(x-d/2,y-w/2),(x+d/2,y-w/2),(x+d/2,y+w/2),(x-d/2,y+w/2)]
        for c in C: bar(g,(*c,z0),(*c,z1),.20,FRAME)
        n=13; h=(z1-z0)/n
        for i in range(n+1):
            z=z0+h*i; [bar(g,(*C[j],z),(*C[(j+1)%4],z),.16,FRAME) for j in range(4)]
            if i==n: break
            s=1 if i%2 else -1; a,b=np.array([x+s*.42,y-s*w*.38,z]),np.array([x+s*.42,y+s*w*.38,z+h]); 
            for o in(-.38,.38): bar(g,a+[o,0,0],b+[o,0,0],.13,FRAME); tube(g,[a+[o,0,1.],b+[o,0,1.]],.03,FRAME,4,cap=False)
            g.add(np.array([a+[-.38,0,.02],a+[.38,0,.02],b+[.38,0,.02],b+[-.38,0,.02]]),[[0,1,2,3],[3,2,1,0]],None,I['stepgrate'],.5); box(g,(x,y+s*w*.44,z+h),(d,w*.18,.07),0,I['stepgrate'],rnd=.5)
            for e in(0,3): j=(e+1)%4; [tube(g,[(*C[e],z+q),(*C[j],z+q)],.028,FRAME,4,cap=False) for q in(.55,1.05)]
        box(g,(x,y,z1+.15),(d+.5,w+.5,.24),0,I[FRAME],rnd=.5)
    x,y=float(GAP(535.))+.35,-6.9; Q=[(x-.38,y-.38),(x+.38,y-.38),(x+.38,y+.38),(x-.38,y+.38)]; Z=np.arange(CROWN+1,TOP-2,1.32)     # black ladder mast at the other
    for c in Q: bar(g,(*c,Z[0]),(*c,Z[-1]),.085,'blackmetal')
    for i,z in enumerate(Z[:-1]):
        for j in range(4): bar(g,(*Q[j],z),(*Q[(j+1)%4],z),.06,'blackmetal',3); bar(g,(*Q[j],z),(*Q[(j+1)%4],z+1.32),.05,'blackmetal',3)
    for s in(-1,1):
        for z in(526.6,537.6,548.2): basket(g,float(GAP(z)),s*(float(at(round(z,2),[0.])[0][0,1])-1.6),z,s)
        z=TOP-1.1; Y=s*(float(at(TOP-1.,[0.])[0][0,1])-1.0); g_=float(GAP(z)); box(g,(g_-.6,Y,z),(1.6,1.5,.55),0,I[FRAME],rnd=.5); box(g,(g_-.6,Y,z-.34),(1.3,1.2,.2),0,I['seamgrey'],rnd=.5)
    for y,h in((-4.2,2.6),(-1.5,3.6),(2.2,3.1),(5.,2.4)): x=9.2-abs(y)*.35; tube(g,[(x,y,TOP-1.1),(x,y,TOP+h)],.05,FRAME,4); box(g,(x,y,TOP+h),(.22,.22,.18),0,I['blackmetal'],rnd=.5); tube(g,[(x,y,TOP+h*.6),(x-.9,y+.5,TOP-1.)],.012,'blackmetal',3,cap=False)
    for y in(-.4,3.4): box(g,(8.4,y,TOP+.3),(.7,.6,1.5),0,I['cleanwhite'],rnd=.5); [box(g,(8.02,y,TOP-.1+.42*i),(.1,.66,.26),0,I['seamgrey'],rnd=.5) for i in range(3)]
    for s in(-1,1):     # camera boxes outside the fins
        p,n=at(548.,[5.2],1.1); p=p[0]*[1,s]; n=n[0]*[1,s]; a=np.arctan2(n[1],n[0]); W=T((*p,548.),rz=a+np.pi/2); box(g,(0,0,0),(1.3,.9,.8),0,I['sheetgrey'],rnd=.5,T=W); box(g,(0,.7,-.7),(.5,1.9,.35),0,I[FRAME],rnd=.5,T=W)
def basket(g,x,y,z,s):
    """balcony that hangs over the gap beside a pier"""
    w,d=1.7,1.55; c=x-d/2+.1; box(g,(c,y,z),(d,w,.28),0,I[FRAME],rnd=.5); R=[(x+.1,y-w/2),(x-d+.1,y-w/2),(x-d+.1,y+w/2),(x+.1,y+w/2)]
    for a,b in zip(R[:-1],R[1:]):
        a,b=np.array(a),np.array(b); k=max(2,round(np.hypot(*(b-a))/.42)); [tube(g,[(*a,z+q),(*b,z+q)],.03,FRAME,4,cap=False) for q in(.5,1.15)]; [tube(g,[(*(a+(b-a)*t),z+.1),(*(a+(b-a)*t),z+1.15)],.022,FRAME,3,cap=False) for t in np.linspace(0,1,k+1)]
def bridge(g,lite):
    """walkway across the gap between the two halves, hung over a pair of thin cables"""
    L,z=5.6,541.; sag=lambda x:z-.38*(1-(x/L)**2); X=np.linspace(-L,L,5 if lite else 15); P=np.array([[(x,-.5,sag(x)),(x,.5,sag(x))] for x in X]); grid(g,P,I['stepgrate'],smooth=False,rnd=.5,flip=False); grid(g,P-[0,0,.12],I['tubegrey'],smooth=False,rnd=.5,flip=True)
    for s in(-1,1):
        Q=[(x,s*.5,sag(x)) for x in X]; [bar(g,np.array(a)-[0,0,.08],np.array(b)-[0,0,.08],.16,'tubegrey') for a,b in zip(Q[:-1],Q[1:])]
        if lite: continue
        for q in np.linspace(.18,1.15,6): tube(g,[np.array(a)+[0,0,q] for a in Q],.016,'tubegrey',3,cap=False)
        for a in Q: bar(g,a,np.array(a)+[0,0,1.2],.075,'tubegrey')
        C=[(x,s*.62,z-3.4+1.5*(1-(x/L)**2)) for x in X]; tube(g,C,.03,'tubegrey',4,cap=False); [tube(g,[np.array(Q[i])-[0,0,.1],C[i]],.03,'tubegrey',4,cap=False) for i in range(2,len(X)-1,2)]
def gaproof(g,lite):
    """top of the middle part between the two halves: roof, its white screens and the plant on it"""
    z=CROWN; y=float(at(z,[0.])[0][0,1])-.4; w=float(GAP(z)); g.add(np.array([(-w-1,-y,z),(w+1,-y,z),(w+1,y,z),(-w-1,y,z)]),[[0,1,2,3]],None,I['sheetgrey'],.5)
    for s in(-1,1):
        n=3 if lite else 9
        for i in range(n+1): x=-w+2*w*i/n; h=4.6+(.9*np.cos(x/w*1.4) if not lite else 0); bar(g,(x,s*y,z-5.2),(x,s*y,z+h),.34 if lite else .30,FIN)
        for q in(.3,3.2): bar(g,(-w,s*(y-.2),z+q),(w,s*(y-.2),z+q),.24,FIN)
    if lite: return
    for x,y_,a,b,h in((-1.9,-3.,2.4,3.2,1.9),(1.7,2.4,2.2,4.,2.3),(-1.2,5.2,1.8,1.9,1.3),(1.6,-5.8,2.,1.6,1.4)): box(g,(x,y_,z+h/2),(a,b,h),0,I['cleanwhite'],rnd=.5); box(g,(x,y_,z+h+.05),(a*.7,b*.7,.12),0,I['seamgrey'],rnd=.5)
def foot(g,lite):
    """plinth and the entrance canopies on the plaza side are in the models of the ground; here only the line where the glass meets the paving"""
    for s in(1,-1):
        L=line(0.)[2][-1]; n=5 if lite else 16; S=np.linspace(0,L,n); a=at(0.,S,.28)[0]*[1,s]; W=np.stack([np.c_[a,np.full(n,-1.5)],np.c_[a,np.full(n,.42)]]); grid(g,W,I['slatestone'],smooth=False,rnd=.5,flip=s<0); b=at(0.,S,-.1)[0]*[1,s]; grid(g,np.stack([np.c_[a,np.full(n,.42)],np.c_[b,np.full(n,.42)]]),I['slatestone'],smooth=False,rnd=.5,flip=s<0)
def _tower(lite):
    S=H.Scene(); s=M(); both(s,glass,lite,other=lambda m,l:glass(m,l,True)); both(s,fins,lite); lite or both(s,mullions); both(s,plant,lite); both(s,pier,lite); both(s,lattice,lite); both(s,lambda m,l:crownfins(S,m,l),lite); foot(s,lite); S.lib['lotteshell']=('m',s)
    e=M(); ear(S,e,lite); S.lib['lotteear']=('m',e); r=M(); recess(r,lite); skydeck(r,lite); S.lib['lotteseam']=('m',r)
    for k in(0,1): S.put('lotteshell',T(rz=np.pi*k)); S.put('lotteseam',T(rz=np.pi*k))
    S.put('lotteear',np.eye(4)); S.put('lotteear',T(rz=np.pi)); g=S.g('g'); bridge(g,lite); gaproof(g,lite); return S
def lottetower():
    c=at(300.,[float(line(300.)[3])*.5],.9); p,n=c[0][0],c[1][0]; y=float(at(200.,[0.])[0][0,1]); d=float(at(484.,[0.])[0][0,1])
    return _tower(True),_tower(False),[pt('lottefin',*p,300.,(*n,0)),pt('lotteseam',0,y+.5,200.,(0,1.,0)),pt('lottesky',0,d+2.2,484.,(0,1.,0)),pt('lottebridge',0,0,541.6,(0,-1.,0)),pt('lottecrown',float(at(536.,[line(536.)[2][-1]],.6)[0][0,0]),0,536.,(1.,0,0))]
MAKE=dict(lottetower=lottetower)
