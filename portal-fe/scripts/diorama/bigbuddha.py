"""The great seated bronze Buddha of Sinheungsa with its halo, lotus seat and the plaza in front of it.
Local axes as in landmarks.py: front = -Y, x right, z up from the paving, metres. Sculpted at full size as a distance field."""
import numpy as np, functools
from kit import *
import hanok as H
from parts import I
from masonry import pt
from scipy.ndimage import distance_transform_edt,gaussian_filter,map_coordinates
import cv2
A_=lambda v:np.array(v,float)
def S01(a,lo,hi): t=np.clip((a-lo)/(hi-lo),0,1); return t*t*(3-2*t)
# The heights and widths were read from a photograph taken 35 m in front of the axis, 1.55 m above the paving, as if every point lay in one upright plane (BODY or FACE metres from the axis). `real` puts each point back at its own depth.
BODY,FACE=-2.5,-1.
def real(P,plane): k=(35+np.minimum(P[...,1],.45))/(35+plane); return np.stack([P[...,0]*k,P[...,1],1.55+(P[...,2]-1.55)*k],-1)
def flat(P,plane): k=(35+np.minimum(P[...,1],.45))/(35+plane); return np.stack([P[...,0]/k,P[...,1],1.55+(P[...,2]-1.55)/k],-1)
def pleat(f,sharp=1.5): """profile across one fold, f from 0 to 1: a round back that drops steeply at its lower edge"""; return np.where(f>.24,(1-np.clip((f-.24)/.76,0,1)**1.25),S01(f,-.02,.24))
class Clay:
    """distance field on a grid; every tool touches only the cells near it"""
    def __init__(s,lo,hi,h): s.lo=A_(lo); s.h=h; s.ax=[np.arange(a,b+h,h,dtype=np.float32) for a,b in zip(lo,hi)]; s.d=np.full([len(a) for a in s.ax],9.,np.float32)
    def at(s,lo,hi): w=tuple(slice(max(0,int((a-l)/s.h)),max(1,int((b-l)/s.h)+2)) for a,b,l in zip(lo,hi,s.lo)); return w,[a[i].reshape([-1 if j==k else 1 for j in range(3)]) for k,(a,i) in enumerate(zip(s.ax,w))]
    def add(s,w,d,k):
        o=s.d[w]; a=np.clip(.5+.5*(o-d)/k,0,1); s.d[w]=(o*(1-a)+d*a-k*a*(1-a)).astype(np.float32); return s
    def sub(s,w,d,k): o=s.d[w]; a=np.clip(.5-.5*(o+d)/k,0,1); s.d[w]=(o*(1-a)-d*a+k*a*(1-a)).astype(np.float32); return s
    def _ell(s,c,r,rz=0.,rx=0.,ry=0.,pad=.5):
        c,r=A_(c),A_(r); R=r.max()+pad if rz or rx or ry else r+pad; w,(x,y,z)=s.at(c-R,c+R); x,y,z=x-c[0],y-c[1],z-c[2]
        if ry: x,z=x*np.cos(ry)-z*np.sin(ry),x*np.sin(ry)+z*np.cos(ry)
        if rx: y,z=y*np.cos(rx)+z*np.sin(rx),-y*np.sin(rx)+z*np.cos(rx)
        if rz: x,y=x*np.cos(rz)+y*np.sin(rz),-x*np.sin(rz)+y*np.cos(rz)
        a=np.sqrt((x/r[0])**2+(y/r[1])**2+(z/r[2])**2); b=np.sqrt((x/r[0]**2)**2+(y/r[1]**2)**2+(z/r[2]**2)**2)+1e-6; return w,a*(a-1)/b
    def _cap(s,a,b,r0,r1,pad=.5):
        a,b=A_(a),A_(b); R=max(r0,r1)+pad; w,(x,y,z)=s.at(np.minimum(a,b)-R,np.maximum(a,b)+R); v=b-a; t=np.clip(((x-a[0])*v[0]+(y-a[1])*v[1]+(z-a[2])*v[2])/(v@v),0,1); return w,np.sqrt((x-a[0]-t*v[0])**2+(y-a[1]-t*v[1])**2+(z-a[2]-t*v[2])**2)-(r0+(r1-r0)*t)
    def E(s,c,r,k=.1,**o): return s.add(*s._ell(c,r,**o),k)
    def L(s,a,b,r0,r1=None,k=.1): return s.add(*s._cap(a,b,r0,r0 if r1 is None else r1),k)
    def way(s,P,R,k=.05):
        R=np.broadcast_to(R,len(P)); [s.L(a,b,p,q,k) for a,b,p,q in zip(P[:-1],P[1:],R[:-1],R[1:])]; return s
    def cutE(s,c,r,k=.05,**o): return s.sub(*s._ell(c,r,**o),k)
    def cutway(s,P,R,k=.03): R=np.broadcast_to(R,len(P)); [s.sub(*s._cap(a,b,p,q,.15),k) for a,b,p,q in zip(P[:-1],P[1:],R[:-1],R[1:])]; return s
    def loft(s,Z,A,B,Y=0,X=0,k=.2,p=2.):
        from scipy.interpolate import PchipInterpolator as C; w=(slice(None),)*3; x,y,z=s.at(s.lo,[a[-1] for a in s.ax])[1]; g=lambda v:C(Z,np.broadcast_to(A_(v),len(Z)))(np.clip(z,Z[0],Z[-1])); a,b=g(A),g(B); d=((np.abs((x-g(X))/a)**p+np.abs((y-g(Y))/b)**p)**(1/p)-1)*np.minimum(a,b); d=np.maximum(d,np.maximum(Z[0]-z,z-Z[-1])); ww,_=s.at(s.lo,[a[-1] for a in s.ax]); return s.add(ww,d.astype(np.float32),k)
    def mesh(s,tris):
        import fast_simplification as fs; from skimage.measure import marching_cubes; v,f,_,_=marching_cubes(s.d,0); f=f[:,::-1]
        if len(f)>tris: v,f=fs.simplify(v.astype(np.float32),f.astype(np.int32),1-tris/len(f))
        g=np.stack([map_coordinates(s.d,np.clip(v+e*A_(o),0,A_(s.d.shape)-1).T,order=1)-map_coordinates(s.d,np.clip(v-e*A_(o),0,A_(s.d.shape)-1).T,order=1) for e in(1.2,) for o in np.eye(3)],1); return v*s.h+s.lo,f.astype(int),g
def near(P,x,z):
    """distance in the front plane from every (x, z) to a broken line, and how far along it"""
    P=A_(P); D=np.full(np.broadcast(x,z).shape,99.,np.float32); U=np.zeros_like(D); L=np.r_[0,np.cumsum(np.hypot(*np.diff(P,axis=0).T))]
    for a,b,l in zip(P[:-1],P[1:],L): v=b-a; n=v@v; t=np.clip(((x-a[0])*v[0]+(z-a[1])*v[1])/n,0,1); d=np.hypot(x-a[0]-t*v[0],z-a[1]-t*v[1]); m=d<D; D[m]=d[m]; U[m]=(l+t*np.sqrt(n))[m]
    return D,U
def spline(P,n=40):
    from scipy.interpolate import splprep,splev; P=A_(P); t,_=splprep(P.T,s=0,k=min(3,len(P)-1)); return np.array(splev(np.linspace(0,1,n),t)).T
def inside(P,x,z,res=.02):
    """signed distance in the front plane to a closed outline, above 0 inside"""
    P=A_(P); lo=P.min(0)-.6; n=np.ceil((P.max(0)+.6-lo)/res).astype(int); m=np.zeros(n[::-1],np.uint8); cv2.fillPoly(m,[np.round((P-lo)/res*16).astype(np.int32)],1,cv2.LINE_8,4); d=(distance_transform_edt(m)-distance_transform_edt(1-m))*res; X,Z=np.broadcast_arrays(x,z); return map_coordinates(d,[(Z-lo[1])/res,(X-lo[0])/res],order=1,mode='nearest').astype(np.float32)
def body(h=.042):
    c=Clay((-5.9,-5.0,4.15),(5.9,3.3,11.55),h); E,L=c.E,c.L
    # seat: thighs, shins, the cloth under them
    for q in(-1,1): L((q*1.5,.9,5.15),(q*4.0,-.55,5.22),1.18,1.10,.5); L((q*4.05,-.75,5.24),(q*3.0,-2.15,5.22),1.14,1.02,.5); L((q*3.0,-2.15,5.2),(q*.5,-3.0,5.05),1.0,.86,.45); E((q*3.1,-1.35,5.28),(2.05,2.1,.92),.45)
    E((0,-.2,4.9),(3.6,2.9,.95),.5); E((0,.9,4.7),(3.3,1.9,.9),.4)
    # trunk, shoulders, chest
    c.loft([4.6,6.0,7.0,8.0,9.0,9.9,10.5,10.95,11.25],[2.75,2.35,2.16,2.18,2.38,2.52,2.34,1.50,.8],[1.9,1.72,1.55,1.55,1.66,1.60,1.28,1.0,.92],[.25,.2,.12,.08,.02,.0,.02,.0,-.05],0,.25,2.4)
    for q in(-1,1): E((q*1.10,-.92,9.42),(1.22,.80,.98),.30); E((q*2.55,.12,10.15),(1.12,1.10,.78),.35); E((q*1.5,.25,10.72),(1.3,.8,.34),.3)
    E((0,-.9,7.2),(1.7,.78,1.1),.5)
    c.d[:]=np.maximum(c.d,(4.2-c.ax[2]).reshape(1,1,-1))
    # ---- the robe, carved in the front plane
    x,y,z=c.at(c.lo,[a[-1] for a in c.ax])[1]; X,Z=np.broadcast_arrays(x[:,0],z[0]); front=(1-S01(y,-.55,.15)); lift=lambda f,mask=front:np.subtract(c.d,(f[:,None,:]*mask).astype(np.float32),out=c.d)
    hem=spline([(1.02,11.3),(.78,10.55),(.42,9.75),(.02,9.15),(-.62,8.72),(-1.35,8.55),(-2.35,8.62)]); dh,_=near(hem,X,Z); zh=np.interp(X[:,0],hem[::-1,0],hem[::-1,1])[:,None]; under=S01(zh-Z,-.02,.05)*(X>-2.42)*(X<2.30)*S01(Z,6.45,6.7); under=np.where(X>1.0,S01(X,1.0,1.1)*S01(Z,6.45,6.7)*(X<2.30),under); lift(.075*under+.035*np.exp(-(dh/.06)**2)*(X<1.05))
    bowl=np.where(X<-1.25,.34*((X+1.25)/.95)**2,.245*(X+1.25)**2); q=(Z-bowl-8.30)/.30; n=np.floor(q); s_=q-n; fan=S01(8.34-(Z-bowl),0,.05)*(X>-2.42)*S01(Z,6.85,7.05)*(1-S01(X+.55*(Z-7.),.30,.80)); lift(.145*fan*pleat(s_)*(.80+.20*np.sin(n*2.1)))
    top,bot=11.2,8.7; v=np.clip((Z-bot)/(top-bot),0,1.1); xb=.34+.40*v**1.3; wd=.66+.42*v; u=(X-xb)/wd; strap=S01(u,-.02,.06)*(1-S01(u,.98,1.12))*S01(Z,8.85,9.15)*(Z<11.3); f=(u*4.6+.25*np.sin(Z*1.7))%1; lift(strap*(.045+.075*np.abs(2*f-1)**1.6))
    side=S01(X,1.35,1.6)*(1-S01(X,2.15,2.35))*S01(Z,6.8,7.3)*(1-S01(Z,9.6,10.3)); f=((X+.05*np.sin(Z*1.3))/.21)%1; lift(.055*side*np.abs(2*f-1)**1.5)
    A=[(-0.14, 9.06), (0.27, 9.25), (0.59, 9.16), (0.72, 8.77), (0.84, 8.54), (0.94, 8.19), (0.84, 7.95), (0.7, 7.9), (0.56, 8.14), (0.39, 8.22), (0.29, 8.08), (0.44, 7.82), (0.26, 7.63), (0.09, 7.67), (-0.05, 7.84), (-0.24, 7.67)]; B=[(0.84, 8.83), (1.09, 8.56), (1.47, 8.35), (1.41, 8.19), (1.08, 8.03), (1.1, 7.85), (1.4, 7.65), (1.54, 7.51), (1.45, 7.34), (1.22, 7.19), (1.25, 6.95), (1.41, 6.86), (1.66, 6.95), (1.91, 7.14)]
    lift(.16*S01(inside(B+[(2.3,7.4),(2.3,9.9),(.80,9.9)],X,Z),-.05,.05)*(Z>6.5)*(1-S01(Z,8.7,9.5))*(1-S01(X,1.8,2.25))); lift(.09*S01(inside(A+[(-.9,8.1),(-.75,8.5),(.1,9.3)],X,Z),-.05,.05)*(1-S01(Z,8.35,8.95))*S01(X,-.75,-.1))
    for P,r in((A[3:],.055),(B,.060)): P=spline(P,70); d_,_=near(P,X,Z); lift((.075*np.exp(-(d_/r)**2)-.07*np.exp(-((d_-.13)/.07)**2)*(inside(B+[(2.3,7.4),(2.3,9.9),(1.2,9.9)],X,Z)<0))*(1-S01(Z,8.9,9.15)))
    back=S01(y,-.1,.7); f=((X+.16*(Z-7.)*np.sign(X))/.62+.2*np.sin(Z*.8))%1; lift(.07*np.abs(2*f-1)**1.5*(np.abs(X)<2.6)*S01(Z,5.2,5.9)*(1-S01(Z,9.9,10.8)),back); ph=near(spline([(-1.5,11.0),(-.6,9.6),(.5,8.0),(1.7,6.4),(2.4,5.2)]),X,Z)[0]; lift(.10*np.exp(-(ph/.07)**2),back)
    # raised hems of the robe over the legs
    low=1-S01(y,-1.5,-.6)
    for P in([(.72,5.98),(1.5,5.66),(2.6,5.50),(3.6,5.50),(4.45,5.64)],[(.55,5.62),(1.0,5.25),(1.7,4.98),(2.8,4.86),(4.35,4.92)],[(1.0,6.06),(1.9,5.95),(3.0,5.98),(3.95,6.12)],[(.50,5.40),(.75,5.0),(1.25,4.72),(1.9,4.55)],[(-4.5,5.32),(-3.4,5.16),(-2.2,5.12),(-1.45,5.42),(-.95,6.0)],[(-1.38,5.75),(-1.28,5.2),(-1.5,4.75),(-2.1,4.5)],[(-.85,5.85),(-.95,5.2),(-1.2,4.8)]): dd,_=near(spline(P),X,Z); lift(.055*np.exp(-(dd/.04)**2),low)
    # neck
    c.loft([10.4,10.75,10.98],[1.5,1.22,1.02],[1.15,1.05,.95],[-.05,-.16,-.25],0,.25)
    # right arm with the hand over the shin
    L((-3.02,.10,9.95),(-3.06,.0,7.55),.76,.69,.22); L((-3.06,-.05,7.5),(-2.86,-2.15,6.98),.70,.50,.3); E((-3.0,-.2,7.15),(.72,.75,.62),.25); E((-2.62,-2.95,6.72),(.72,.72,.40),.25,rx=.35); E((-2.56,-3.32,6.55),(.74,.46,.36),.2)
    for x0,x1,z1,r in((-3.08,-2.88,5.62,.185),(-2.76,-2.72,5.17,.19),(-2.42,-2.42,5.14,.19),(-2.08,-2.12,5.54,.18)): c.way([(x0,-3.50,6.46),(x0*.5+x1*.5,-3.92,6.05),(x1,-4.02,z1+.10)],(r*1.08,r,r*.86),.055)
    c.way([(-2.15,-3.05,6.72),(-1.74,-3.30,6.34),(-1.60,-3.45,5.93)],(.24,.19,.145),.10)
    # left arm in its sleeve, the open hand in the lap
    L((2.92,.12,9.95),(3.06,.02,7.7),.84,.86,.25); L((3.10,.0,7.6),(3.16,-.35,7.05),.84,.70,.25); L((3.05,-.5,6.92),(1.55,-2.35,6.66),.74,.46,.25); L((1.55,-2.35,6.66),(1.05,-2.62,6.56),.44,.34,.2)
    # sleeve: folds that fan out from the crook of the arm; tight rings round the forearm
    a=np.arctan2(X-2.15,Z-6.75); r=np.hypot(X-2.15,Z-6.75); f=(a/.20+.30*r)%1; m=S01(X,2.28,2.45)*(1-S01(X,2.9,3.6))*S01(r,.55,1.0)*(1-S01(r,2.5,3.5))*S01(Z,7.1,7.45); lift(.085*m*np.abs(2*f-1)**1.5,(1-S01(y,.3,1.1)))
    cuff=spline([(4.1,7.02),(3.7,7.0),(3.25,7.28),(2.7,7.32),(2.2,7.02)]); dc,_=near(cuff,X,Z); zc=np.interp(X[:,0],cuff[::-1,0],cuff[::-1,1])[:,None]; lift((.09*S01(Z-zc,-.03,.04)*S01(X,2.35,2.5)*(1-S01(Z,8.2,9.2))+.05*np.exp(-(dc/.05)**2)*(X>2.3)),(1-S01(y,.6,1.4)))
    ax=(X-1.1)*.80+(Z-6.5)*.35; f=(ax/.27)%1; m=S01(X,1.22,1.34)*(1-S01(X,2.95,3.2))*(Z<zc-.02)*S01(Z,6.28,6.36); lift(.085*m*pleat(f),S01(-y,1.0,1.5))
    E((.55,-2.84,6.42),(.82,.50,.33),.14,ry=.10); E((.72,-2.78,6.62),(.42,.30,.22),.14)
    for i,(y,z0,x1,z1) in enumerate(((-3.20,6.26,-1.00,6.52),(-2.95,6.34,-1.22,6.66),(-2.72,6.42,-1.38,6.80),(-2.50,6.48,-1.40,6.94))): c.way([(.10,y,z0),(-.55,y-.02,z0-.02),(x1,y+.02,z1)],(.205,.185,.135),.05)
    c.way([(.98,-2.78,6.66),(.25,-2.92,6.84),(-.40,-2.95,6.95)],(.27,.20,.165),.08)
    # the right foot, sole up on the left thigh
    L((.5,-2.75,6.05),(2.4,-2.35,6.22),.34,.36,.16); L((2.3,-2.35,6.24),(3.35,-2.15,6.34),.36,.26,.12); [L((3.25+.04*i,-2.45+.16*i,6.34),(3.72-.07*i,-2.42+.16*i,6.33),.125,.105,.04) for i in range(5)]; E((-3.55,-1.7,6.20),(.5,.35,.14),.08)
    # cloth that falls in a fan between the legs and lies on the seat
    w,(x,y,z)=c.at((-3.3,-5.0,4.15),(3.3,-1.6,6.35)); t=np.clip((6.15-z)/1.65,0,1); hw=.60+2.1*t**2.1; u=(x+.03)/hw; an=np.arctan2(x+.03,7.05-z); pl=u*4.6+.35*np.sin(u*7+.8); f=np.where(u<.12,pl-np.floor(pl),1-(pl-np.floor(pl))); fr=-3.38-1.02*t**1.25+.55*np.abs(u)**3; d=np.maximum(np.maximum((fr-y)*.8,(np.abs(u)-1)*hw*.7),np.maximum(y+2.4,z-6.12)); d=d-.13*(.25+t)*pleat(f); c.add(w,d.astype(np.float32),.16)
    w,(x,y,z)=c.at((-5.0,-5.0,4.15),(5.0,0,4.75)); r=np.hypot(x/1.0,(y+.4)/1.0); a=np.arctan2(x,-(y+.4)); rim=4.18+.10*np.sin(a*13)+.06*np.sin(a*29+1); d=np.maximum(np.maximum(r-rim,z-(4.44+.05*np.cos(a*26)*S01(r,3.2,4.1))),y+.6); c.add(w,d.astype(np.float32),.10)
    c.d[:]=np.maximum(c.d,(4.2-c.ax[2]).reshape(1,1,-1))
    return c
def face(h=.026):
    """head without the curls of the hair"""
    c=Clay((-1.85,-2.55,10.95),(1.85,1.75,16.35),h); E,L=c.E,c.L; two=lambda f:(f(-1),f(1))
    E((0,-.30,13.95),(1.27,1.46,1.55),.1); E((0,-.50,13.0),(1.27,1.28,1.30),.3); c.loft([11.72,11.95,12.3,12.8,13.4,14.0,14.5],[.62,.92,1.10,1.20,1.25,1.26,1.18],[.70,.98,1.10,1.18,1.20,1.20,1.10],[-.72,-.66,-.62,-.58,-.55,-.52,-.48],0,.25,2.5); two(lambda q:E((q*.66,-1.22,12.85),(.60,.44,.80),.30)); E((0,-1.58,12.12),(.42,.28,.24),.25); E((0,-.98,11.86),(.84,.70,.30),.16); c.loft([10.9,11.2,11.5,11.9],[1.30,1.17,1.09,1.03],[1.15,1.08,1.02,.98],[-.28,-.36,-.42,-.47],0,.08,2.2)
    w,(x,y,z)=c.at((-1.5,-1.9,10.9),(1.5,1.2,11.75)); [c.d.__setitem__(w,c.d[w]+(.034*np.exp(-((z-q+.06*(y+.3))/.026)**2)).astype(np.float32)) for q in(11.16,11.36,11.56)]
    # brow line, nose, eyelids
    w,(x,y,z)=c.at((-1.4,-2.5,13.2),(1.4,-.6,14.9)); X,Z=np.broadcast_arrays(x[:,0],z[0]); br=spline([(.10,13.72),(.20,13.96),(.45,14.20),(.72,14.28),(1.0,14.16),(1.24,13.86)]); d,_=near(br,np.abs(X),Z); zb=np.interp(np.abs(X),br[:,0],br[:,1]); c.d[w]+=((.085*S01(zb-Z,-.01,.06)*S01(np.abs(X),.08,.20)*(1-S01(zb-Z,.30,.72))-.030*np.exp(-(d/.035)**2))[:,None,:]).astype(np.float32)
    c.way([(0,-1.72,13.95),(0,-1.86,13.62),(0,-2.06,13.22)],(.115,.130,.165),.10); E((0,-2.05,13.15),(.21,.17,.145),.09); two(lambda q:E((q*.205,-1.86,13.10),(.165,.20,.115),.11)); two(lambda q:L((0,-1.78,13.75),(q*.20,-1.74,13.12),.10,.14,.12)); two(lambda q:c.cutE((q*.13,-2.02,12.985),(.07,.085,.04),.03))
    two(lambda q:E((q*.66,-1.30,13.88),(.54,.25,.40),.20,rz=q*.30)); lid=spline([(.20,13.70),(.42,13.69),(.68,13.685),(.92,13.73),(1.10,13.82)],24)
    Y=lambda P,o=0.:[(a,_skin(c,a,b)+o,b) for a,b in P]
    for q in(-1,1): c.cutway(Y([(q*a,b) for a,b in lid],.01),.026,.03); c.way(Y([(q*a,b-.065) for a,b in lid[2:-2]],.045),.045,.05);
    # mouth
    two(lambda q:E((q*.17,-1.80,12.785),(.27,.15,.080),.03,ry=-q*.20)); E((0,-1.81,12.585),(.30,.15,.095),.04); E((0,-1.60,12.66),(.46,.20,.26),.25); c.cutway(Y([(a,b) for a,b in spline([(-.50,12.735),(-.25,12.675),(0,12.70),(.25,12.675),(.50,12.735)],24)],-.012),.020,.02); c.cutway(Y([(0,12.98),(0,12.88)]),.03,.04); c.cutway(Y(spline([(-.34,12.36),(0,12.30),(.34,12.36)],10)),.03,.12); c.cutway([(a,_skin(c,a,b),b) for a,b in spline([(-.62,11.98),(-.32,11.90),(0,11.88),(.32,11.90),(.62,11.98)],18)],.016,.05)
    # long ears
    for q in(-1,1):
        E((q*1.36,-.08,13.38),(.20,.46,.62),.08,ry=q*.10); L((q*1.42,-.22,13.0),(q*1.36,-.38,12.1),.24,.20,.12); E((q*1.33,-.42,11.98),(.20,.27,.24),.08)
        c.way([(q*1.44,-.52,13.55),(q*1.54,-.40,13.90),(q*1.60,-.08,13.98),(q*1.60,.22,13.72),(q*1.55,.24,13.25),(q*1.50,.0,12.80)],(.06,.08,.085,.085,.08,.07),.05); c.cutE((q*1.60,-.16,13.42),(.16,.20,.36),.08); c.way([(q*1.52,.08,13.70),(q*1.53,.10,13.35),(q*1.48,-.10,13.05)],.055,.05); c.cutway([(q*1.60,-.28,12.78),(q*1.55,-.40,12.16)],.05,.05)
    # cap of hair, its bun and the two smooth jewels
    hair=Clay((-1.85,-2.55,10.95),(1.85,1.75,16.35),h); hair.E((0,-.24,14.28),(1.44,1.58,1.22),.05); hair.E((0,.05,13.2),(1.34,1.32,1.5),.2); w,(x,y,z)=hair.at(hair.lo,[a[-1] for a in hair.ax]); zl=14.72-1.55*S01(y,-1.30,-.55)-.95*S01(y,-.5,.5); hair.d=np.maximum(hair.d,zl-z).astype(np.float32); c.add(w,hair.d,.03); E((0,-.10,15.28),(.90,.94,.62),.08); E((0,-.12,15.86),(.50,.50,.20),.03); E((0,-1.10,15.20),(.50,.30,.30),.02)
    return c
def _skin(c,x,z):
    """y of the front face at (x, z)"""
    i=int(round((x-c.lo[0])/c.h)); k=int(round((z-c.lo[2])/c.h)); v=c.d[i,:,k]; j=int(np.argmax(v<0)); return float(c.ax[1][j]) if v[j]<0 else -1.5
@functools.lru_cache(None)
def clay(): return body(),face()
# ------------------------------------------------------------------ meshes. uv of 'rainbronze': (green share from -1 brown to 1 green, +4 where no cast joints show; metres round the body)
BR='rainbronze'
def lay(g,V,F,uv,mat,rnd=.5,smooth=True):
    """faces with one uv per point"""
    uv=np.asarray(uv,float); F=[list(map(int,f)) for f in F]; g.add(V,F,[uv[f] for f in F],I[mat],rnd,smooth)
def plain(m,green):
    """one weathering for a whole mesh of bronze"""
    m.uv=[np.tile([green,0.],(len(u),1)) for u in m.uv]; return m
def sheet(g,P,mat,uv,smooth=True,rnd=.5):
    """grid of points P[i,j], seen from the side where i runs to the right and j runs up"""
    a,b=P.shape[:2]; k=np.arange(a*b).reshape(a,b); F=np.stack([k[:-1,:-1],k[1:,:-1],k[1:,1:],k[:-1,1:]],-1).reshape(-1,4); lay(g,P.reshape(-1,3),F.tolist(),np.asarray(uv,float).reshape(-1,2),mat,rnd,smooth)
def clad(g,V,F,green):
    """a sculpted mesh with its weathering"""
    gr=green(V); s=np.arctan2(V[:,0],-V[:,1]-.3)*np.maximum(1.2,np.hypot(V[:,0],V[:,1])*.6+1.); lay(g,V,F.tolist(),np.c_[gr,s],BR)
def octo(g,prof,mat,green=None,n=8,ph=.5,top=None,flip=False):
    """eight flat sides under one profile of (distance of the side, height)"""
    c=np.cos(np.pi/n); A=(np.arange(n+1)+ph)/n*2*np.pi-np.pi/2-np.pi/n*0; d=np.c_[np.cos(A),np.sin(A)]/c; L=np.r_[0,np.cumsum([np.hypot(a[0]-b[0],a[1]-b[1]) for a,b in zip(prof[:-1],prof[1:])])]
    for i in range(n):
        for (a,z),(b,w),l,m in zip(prof[:-1],prof[1:],L,L[1:]):
            V=[(*d[i]*a,z),(*d[i+1]*a,z),(*d[i+1]*b,w),(*d[i]*b,w)]; e=a*np.tan(np.pi/n); f=b*np.tan(np.pi/n); uv=[(-e+i*9.7,l),(e+i*9.7,l),(f+i*9.7,m),(-f+i*9.7,m)] if green is None else [(green,-e+i*9.7),(green,e+i*9.7),(green,f+i*9.7),(green,-f+i*9.7)]; lay(g,V,[[0,1,2,3]],uv,mat,.5,False)
    if top: a,z=prof[-1]; q=d[:n]*a; lay(g,np.c_[q,np.full(n,z)],[list(range(n))],q if top!=BR else [(green,0.)]*n,top,.5,False)
def side8(k,a,z,x=0.,s=1.,n=8): t=k/n*2*np.pi; return T((a*np.sin(t)+x*np.cos(t),-a*np.cos(t)+x*np.sin(t),z),t,s=s)
def petal_up(n,m):
    u,v=np.meshgrid(np.linspace(-1,1,n),np.linspace(0,1,m),indexing='ij'); w=.505*(.55+.47*np.sin(np.pi*np.clip(v*.62+.12,0,1))); lobe=np.sqrt(np.clip(1-(np.abs(u)*2-1)**2,0,1)); o=.84*np.sin(np.pi/2*np.clip(v/.8,0,1))-.12*np.clip((v-.8)/.2,0,1)**2+.17*lobe*np.sin(np.pi*np.clip(v*.9+.05,0,1))**.6-.10*np.abs(u)**4*v+.012*np.cos(u*22)*lobe*v
    z=.88*v*(1-.20*np.abs(u)**2.6)-.055*np.exp(-(u/.10)**2)*v**4; P=np.stack([u*w,-o,z],-1); P=np.concatenate([P,P[:,-1:]+[[[0,.10,.015]]],P[:,-1:]+[[[0,.16,-.10]]]],1); m=M(); sheet(m,P,BR,np.stack([np.full(P.shape[:2],4.05)+.25*(np.arange(P.shape[1])/P.shape[1]),P[...,0]+P[...,2]*.2],-1)); return m
def petal_dn(n,m,scroll):
    u,v=np.meshgrid(np.linspace(-1,1,n),np.linspace(1,0,m),indexing='ij'); f=v*np.pi/2; lobe=np.sqrt(np.clip(1-(np.abs(u)*2-1)**2,0,1)); w=.53*(.86+.14*np.sin(f)); o=.74*np.sin(f)**.9+.07*lobe*np.sin(np.pi*np.clip(v,0,1))-.05*np.abs(u)**4; z=.68*np.cos(f)+.05*np.abs(u)**3*v; P=np.stack([u*w,-o,z],-1); g=M(); sheet(g,P,BR,np.stack([np.full(P.shape[:2],4.),P[...,0]],-1))
    at=lambda a,b:np.array([a*.53,-(.74*np.sin(b*np.pi/2)**.9+.07*np.sqrt(max(0,1-(abs(a)*2-1)**2))*np.sin(np.pi*b))-.015,.68*np.cos(b*np.pi/2)+.02])
    if scroll:
        for q in(-1,1): r=np.linspace(0,1,12); C=np.array([at(q*(.05+.22*(1-k)*np.sin(k*7.5)+.16*k),.42+.16*(1-k)*np.cos(k*7.5)+.34*k) for k in r]); tb(g,C,.034*(1-.55*(1-r)),4,4.)
    return g
def tb(g,C,r,n=6,green=4.,mat=BR,flat=1.,cap=True):
    """tube through the points C; flat < 1 squeezes it to a band"""
    C=np.asarray(C,float); r=np.broadcast_to(np.asarray(r,float),len(C)); d=np.gradient(C,axis=0); d/=np.linalg.norm(d,axis=1)[:,None]+1e-9; up=np.array([0,0,1.]) if np.abs(d[:,2]).mean()<.8 else np.array([0,1.,0]); x=np.cross(d,up); x/=np.linalg.norm(x,axis=1)[:,None]+1e-9; y=np.cross(x,d); a=np.arange(n)/n*2*np.pi; V=C[:,None]+r[:,None,None]*(np.cos(a)[None,:,None]*x[:,None]+flat*np.sin(a)[None,:,None]*y[:,None]); k=np.arange(len(C)*n).reshape(len(C),n); F=[[k[i,j],k[i,(j+1)%n],k[i+1,(j+1)%n],k[i+1,j]] for i in range(len(C)-1) for j in range(n)]; V=V.reshape(-1,3)
    e=V[F[0][1]]-V[F[0][0]]; h=V[F[0][3]]-V[F[0][0]]; o=np.cross(e,h)@(V[F[0][0]]-C[0]); F=[f[::-1] for f in F] if o<0 else F
    if cap: F+=[list(map(int,k[0])) if (np.cross(V[1]-V[0],V[2]-V[0])@d[0])<0 else list(map(int,k[0][::-1])),list(map(int,k[-1])) if (np.cross(V[k[-1,1]]-V[k[-1,0]],V[k[-1,2]]-V[k[-1,0]])@d[-1])>0 else list(map(int,k[-1][::-1]))]
    L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(C,axis=0),axis=1))]; (lay(g,V,F,[(green,l+j*.03) for l in L for j in range(n)],mat) if mat==BR else g.add(V,[list(map(int,f)) for f in F],None,I[mat],.5,True))
def sheer(f): return np.sqrt(np.clip(f,0,None))
def carving(w,h,kind,nx,nz,seed=0,mat=BR,green=3.6,deep=.11):
    """a relief panel w by h: heavenly figures on clouds. Returns a mesh that stands on the plane y=0 and looks to -y"""
    q=np.random.default_rng(seed); x,z=np.meshgrid(np.linspace(-w/2,w/2,nx),np.linspace(0,h,nz),indexing='ij'); H_=np.zeros_like(x); s=h
    def E(cx,cz,rx,rz,d,rot=0.): X,Z=x-cx,z-cz; X,Z=X*np.cos(rot)+Z*np.sin(rot),-X*np.sin(rot)+Z*np.cos(rot); np.maximum(H_,d*sheer(1-(X/rx)**2-(Z/rz)**2),out=H_)
    def cloud(cx,cz,r,n=5): [E(cx+q.uniform(-1,1)*r,cz+q.uniform(-.35,.35)*r,r*q.uniform(.30,.55),r*q.uniform(.22,.40),deep*q.uniform(.35,.7)) for _ in range(n)]
    def sitter(cx,b): E(cx,b+.72*s*.72,.20*s,.20*s,deep*.30); E(cx,b+.70*s*.72,.095*s,.115*s,deep*1.1); E(cx,b+.40*s*.72,.15*s,.24*s,deep*.95); E(cx,b+.17*s*.72,.29*s,.10*s,deep*1.05); E(cx-.15*s,b+.36*s*.72,.05*s,.15*s,deep*.9,.35); E(cx+.15*s,b+.36*s*.72,.05*s,.15*s,deep*.9,-.35); E(cx,b+.02*s,.32*s,.07*s,deep*.9)
    def stander(cx,b,l): E(cx+l*.02*s,b+.60*s,.065*s,.08*s,deep); E(cx,b+.33*s,.10*s,.25*s,deep*.9,.08*l); E(cx+l*.10*s,b+.40*s,.12*s,.045*s,deep*.9,.5*l); E(cx-l*.10*s,b+.2*s,.05*s,.2*s,deep*.5,-.3*l)
    if kind=='heaven': c=q.uniform(-.12,.12)*w; sitter(c,.16*h); stander(c-.27*w,.10*h,1); stander(c+.26*w,.12*h,-1); cloud(c,.10*h,.30*w,9); cloud(-.40*w,.5*h,.10*w,4); cloud(.40*w,.55*h,.09*w,4)
    if kind=='flying':
        l=1 if seed%2 else -1; E(l*.27*w,.66*h,.14*h,.17*h,deep); E(l*.14*w,.52*h,.12*w,.19*h,deep,.25*l); E(-l*.06*w,.42*h,.15*w,.17*h,deep*.95,-.15*l); E(-l*.25*w,.50*h,.14*w,.11*h,deep*.8,.3*l); E(l*.34*w,.46*h,.07*w,.07*h,deep*.8,-.5*l)
        for k in range(4): t=np.linspace(-.46,.46,60)*w; zz=(.5+.28*np.sin(t/w*(7+k)+k*1.7+seed))*h; d=np.min(np.hypot(x[...,None]-t,z[...,None]-zz),-1); np.maximum(H_,deep*.5*sheer(1-(d/(.05*h))**2),out=H_)
        cloud(-l*.40*w,.25*h,.07*w,4); cloud(l*.42*w,.2*h,.07*w,4)
    if kind=='dragon':
        t=np.linspace(-.42,.42,90); zz=(.48+.24*np.sin(t*15+seed))*h; r=.13*h*(1-.5*np.abs(t/.42)**3); d2=np.hypot(x[...,None]-t*w,z[...,None]-zz)/r; np.maximum(H_,(deep*sheer(1-d2**2)).max(-1),out=H_); E(.42*w,.60*h,.07*w,.17*h,deep*1.1); cloud(0,.2*h,.4*w,9); cloud(0,.8*h,.4*w,6)
    if kind=='lotus': k=max(2,round(w/(h*1.1))); [E((i+.5-k/2)*w/k,.42*h,w/k*.46,.55*h,deep*(1. if i%2 else .85)) for i in range(k)]
    H_*=np.clip(np.minimum(np.minimum(x+w/2,w/2-x),np.minimum(z,h-z))/(.04*h),0,1); m=M(); P=np.stack([x,-H_,z],-1); sheet(m,P,mat,np.stack([np.full(x.shape,green),x],-1) if mat==BR else np.stack([x,z],-1)); return m
def halo(g,rows,n,lod):
    """openwork disc of flame leaves with two hoops, spokes and a rod that ends in a spike"""
    C=np.array([0,1.75,14.9]); R=lambda a:3.1+.30*np.clip(1-np.abs((a-np.pi/2+np.pi)%(2*np.pi)-np.pi)/.62,0,1)**1.5; at=lambda r,a:C+np.stack([r*np.cos(a),-.035*r*r,r*np.sin(a)],-1)
    def band(Q,W,gr): # flat ribbon seen from both sides
        d=np.gradient(Q,axis=0); d/=np.linalg.norm(d,axis=1)[:,None]; x=np.cross(d,(0,1.,0)); x/=np.linalg.norm(x,axis=1)[:,None]; W=np.broadcast_to(W,len(Q))[:,None]; A,B=Q+x*W,Q-x*W; k=len(Q); V=np.r_[A-[0,.02,0],B-[0,.02,0],A+[0,.02,0],B+[0,.02,0]]; F=[]
        for i in range(k-1): F+=[[i,i+1,k+i+1,k+i],[2*k+i,3*k+i,3*k+i+1,2*k+i+1]]
        f=F[0]; s=np.cross(V[f[1]]-V[f[0]],V[f[3]]-V[f[0]])[1]; F=F if s<0 else [f[::-1] for f in F]; lay(g,V,F,[(gr,float(p[0]+p[2])) for p in V],BR,.5,False)
    for i in range(n):
        t=np.linspace(0,1,rows*4+1) if lod else np.linspace(0,1,rows*2+1); a=(i+.5)/n*2*np.pi; r=2.12+t*(R(a)-2.12); sw=.10*np.sin(t*np.pi*1.3+i*.4); b=a+(np.pi/n)*.95*np.sin(np.pi*t*rows+np.pi*(i%2))+sw*.5; band(at(r,b),.030+.026*np.abs(np.cos(np.pi*t*rows))**2+.012*(1-t),4.9)
    hoop=lambda r,w: band(at(np.full(49,r),np.linspace(0,2*np.pi,49)),w,4.5); hoop(1.15,.05); hoop(2.10,.055); hoop(1.6,.022)
    a=np.linspace(0,2*np.pi,97); band(at(R(a),a),.030,4.8)
    for i in range(24): a=i/24*2*np.pi; band(at(np.linspace(1.15 if i%3 else .25,2.1,4),np.full(4,a)),.028 if i%3 else .045,4.3)
    if lod:
        for i in range(24): # scrolls with a bud between the hoops
            a0=(i+.5)/24*2*np.pi; k=np.linspace(0,1,9); band(at(1.22+.8*k,a0+.10*np.sin(k*6.3)*(1 if i%2 else -1)),.022+.02*np.sin(k*np.pi),4.9); band(at(1.62+.13*np.cos(k*6.3),a0+.07*np.sin(k*6.3)),.020,4.9)
        for i in range(8): a0=(i+.0)/8*2*np.pi; p=at(1.86,a0); m=M(); lathe(m,[(.02,-.16),(.17,-.10),(.19,-.02),(.10,.05),(.12,.10),(.02,.20)],8,I[BR]); plain(m,4.9); g.merge(m,T(p-np.array([0,.06,0])))
    tb(g,[(0,1.62,11.0),(0,1.72,13.5),(0,1.72,16.5),(0,1.72,18.2)],[.11,.09,.07,.05],6,4.1); tb(g,[(0,1.72,18.2),(0,1.72,18.9)],[.03,.006],4,4.1); [tb(g,[(q*.5,1.0,z),(q*.75,1.62,z+.5)],.045,4,4.1) for q in(-1,1) for z in(13.,14.6)]
GREEN=lambda V,hd:np.where(hd,np.clip(.25+.62*S01(-V[:,1],.6,1.5)*(1-S01(V[:,2],14.9,15.1)),0,1),np.clip(.05+.50*S01(V[:,2],8.6,11.3)*S01(-V[:,1],.3,1.2)*(1-S01(np.abs(V[:,0]),1.0,2.2)),0,1))
def curls(c,step,lo=12.1):
    """where the snail curls sit: rows one above the other round the head, as frames on the surface"""
    hi=np.array(c.d.shape)-1; f=lambda p:map_coordinates(c.d,np.clip((p-c.lo)/c.h,0,hi).T,order=1); rr=np.linspace(2.1,.05,160); out=[]
    def hit(z,a): d=np.stack([np.sin(a),-np.cos(a)],-1); p=np.concatenate([d[:,None]*rr[None,:,None]+[0,-.15],np.broadcast_to(z,(len(a),len(rr),1))],-1); v=f(p.reshape(-1,3)).reshape(len(a),-1)<0; i=v.argmax(1); return p[np.arange(len(a)),i],v.any(1)
    zs=[lo]; 
    while zs[-1]<16.05:   # equal steps along the back of the head
        z=np.arange(zs[-1],16.3,.01); p,ok=hit(zs[-1],np.array([np.pi])); q=p[0]; nz=None
        for w in z[1:]:
            e,k=hit(w,np.array([np.pi])); 
            if not k[0]: break
            if np.linalg.norm(e[0]-q)>=step*.90: nz=w; break
        if nz is None: break
        zs.append(nz)
    hl=14.80; zs=[z+(hl-min(zs,key=lambda t:abs(t-hl))) for z in zs]
    for j,z in enumerate(zs):
        a=np.linspace(-np.pi,np.pi,240,endpoint=False); p,ok=hit(z,a); L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(np.r_[p,p[:1]],axis=0),axis=1))]; n=max(1,int(round(L[-1]/step))); s=((np.arange(n)+.5*(j%2))/n)*L[-1]; aa=np.interp(s,L[:-1],a); p,ok=hit(z,aa)
        for q,k in zip(p,ok):
            zl=14.72-1.55*S01(q[1],-1.30,-.55)-.95*S01(q[1],-.5,.5)
            if not k or q[2]<zl+.03 or (abs(q[0])>1.18 and q[2]<14.05 and q[1]<.38): continue
            if ((q-[0,-.12,15.86])/[.55,.55,.26]@((q-[0,-.12,15.86])/[.55,.55,.26]))<1 or (q[1]<-.3 and ((q-[0,-1.10,15.20])/[.56,.9,.34]@((q-[0,-1.10,15.20])/[.56,.9,.34]))<1): continue
            e=.03; N=np.array([f((q+d)[None])[0]-f((q-d)[None])[0] for d in np.eye(3)*e]); N/=np.linalg.norm(N)+1e-9; N=N+[0,0,.35]; N/=np.linalg.norm(N); out.append((real(q,FACE),N))
    def fr(p,N): x=np.cross((0,0,1.),N); x=x/np.linalg.norm(x) if np.linalg.norm(x)>.05 else np.array([1.,0,0]); return frame(p,x,np.cross(N,x),N)
    return [fr(p,N) for p,N in out]
def seat(S,lod):
    """stone plinth, lotus that hangs, mouldings, carved band, lotus that opens"""
    g=S.g('seat'); octo(g,[(6.95,.45),(6.95,1.00),(6.90,1.08),(6.78,1.13),(6.2,1.14)],'longgranite'); B=lambda p,c=3.9:octo(g,p,BR,c)
    B([(6.1,1.14),(5.70,1.45),(5.70,1.83)]); B([(5.84,1.80),(5.84,1.93),(5.70,1.95),(5.70,2.05),(5.58,2.08),(5.58,2.13),(5.36,2.13),(5.36,3.09)],3.5); B([(5.62,3.05),(5.62,3.13),(5.74,3.17),(5.74,3.24),(5.5,3.30)]); octo(g,[(5.5,3.30),(6.10,3.72),(6.12,4.06)],BR,3.9,top=BR)
    S.lib['lotus_up']=('m',petal_up(13,9) if lod else petal_up(5,3)); S.lib['lotus_dn']=('m',petal_dn(11,6,True) if lod else petal_dn(5,3,False))
    w=2*6.12*np.tan(np.pi/8); S.put('lotus_up',[side8(k,5.60,3.17,(i-2)*w/5*.985) for k in range(8) for i in range(5)]+[side8(k,5.38,3.27,(i-1.5)*w/5*.985) for k in range(8) for i in range(4)]+[side8(k+.5,5.72,3.24) for k in range(8)])
    w=2*6.05*np.tan(np.pi/8); S.put('lotus_dn',[side8(k,5.64,1.14,(i-2)*w/5) for k in range(8) for i in range(5)]+[side8(k+.5,5.98,1.10) for k in range(8)])
    a=5.36; L=2*a*np.tan(np.pi/8); m=M(); lathe(m,[(.19,0),(.19,.09),(.13,.14),(.125,.76),(.18,.84),(.20,.96)],10 if lod else 6,I[BR]); plain(m,3.7); S.lib['lotus_post']=('m',m); S.put('lotus_post',[side8(k+.5,a/np.cos(np.pi/8)-.02,2.13) for k in range(8)]+[side8(k,a-.02,2.13) for k in range(8)])
    for v in range(4): S.lib[f'scene{v}']=('m',carving(L/2-.42,.80,'heaven',58 if lod else 15,26 if lod else 7,v+3,green=3.3,deep=.17))
    S.put_=[S.put(f'scene{(k*2+i)%4}',[side8(k,a+.005,2.21,(i-.5)*L/2)]) for k in range(8) for i in range(2)]
def unibuddha():
    b,h=clay(); out=[]
    for lod in(0,1):
        S=H.Scene(); g=S.g('figure')
        for c,t,pl in((b,(5200,38000)[lod],BODY),(h,(2600,20000)[lod],FACE)): V,F,_=c.mesh(t); V=real(V,pl); clad(g,V,F,lambda v:GREEN(v,pl==FACE))
        seat(S,lod); halo(S.g('halo'),7 if lod else 4,76 if lod else 38,lod)
        m=M(); lathe(m,[(.112,-.03),(.118,.03),(.078,.085),(.045,.10),(.0,.155)] if lod else [(.13,-.02),(.10,.07),(.0,.13)],7 if lod else 4,I[BR],smooth=True); plain(m,4.12); S.lib['curl']=('m',m); S.put('curl',CURL(lod)); m=M(); lathe(m,[(.105,0),(.10,.04),(.05,.07),(0,.08)],10,I['white']); g.merge(m,frame(real(np.array([0,_skin(h,0.,14.37)-.0,14.37]),FACE),(1,0,0),(0,0,1.),(0,-1.,0)))
        out.append(S)
    return out[0],out[1],[pt('bighand',-2.5,-4.2,6.9),pt('bigface',0,-2.2,13.3),pt('snailhair',.9,-1.4,15.3),pt('backlight',2.6,1.5,16.6),pt('robehem',1.2,-2.0,8.2),pt('lotusseat',2.3,-6.5,3.8),pt('reliefband',-2.3,-5.7,2.7)]
@functools.lru_cache(None)
def CURL(lod): return tuple(curls(clay()[1],.205 if lod else .29))
# ------------------------------------------------------------------ the plaza: ring wall with flying maidens, altar, candle cabinets, burner, alms box, two lanterns, two flights of steps
DROP,LOW=.80,1.48   # the landing and the foot of the lower flight lie this far under the plaza
def eight(g,prof,green=4.,mat=BR,top=None,c=(0,0,0)): m=M(); octo(m,prof,mat,None if mat!=BR else green,top=top); g.merge(m,T(c))
def box_(g,x0,x1,y0,y1,z0,z1,mat,green=4.):
    """plain block; bronze ones carry their weathering"""
    c=[(x0,y0),(x1,y0),(x1,y1),(x0,y1)]; s=0.
    for i in range(4): a,b=c[i],c[(i+1)%4]; L=np.hypot(b[0]-a[0],b[1]-a[1]); lay(g,[(*a,z0),(*b,z0),(*b,z1),(*a,z1)],[[0,1,2,3]],[(green,s),(green,s+L),(green,s+L),(green,s)] if mat==BR else [(s,z0),(s+L,z0),(s+L,z1),(s,z1)],mat,.5,False); s+=L+.37
    for z,o in((z1,1),(z0,-1)): lay(g,[(*q,z) for q in c],[[0,1,2,3][::o]],[(green,0.)]*4 if mat==BR else c,mat,.5,False)
def lanternmesh(lod):
    """bronze lantern 7.2 m high on a pale carved base"""
    g=M(); n=12 if lod else 6; B=lambda p,c=4.:octo(g,p,BR,c)
    octo(g,[(1.72,0),(1.72,.16),(1.60,.18),(1.60,.78),(1.74,.82),(1.74,.98),(1.50,1.02)],'palestone'); B([(1.50,1.02),(1.50,1.10),(1.42,1.12),(1.42,1.34),(1.52,1.38),(1.52,1.46),(1.36,1.48),(1.28,1.62),(.95,1.86),(.72,1.92)],3.9); B([(.72,1.92),(.72,2.10),(.64,2.14),(.64,2.30),(.55,2.36)])
    if lod:
        for k in range(8): g.merge(petal_dn(7,4,True),side8(k,.78,1.44,s=.98)@np.diag([1.08,.72,.62,1.])); q=carving(1.05,.52,'flying' if k%2 else 'dragon',20,10,k,mat='palestone',deep=.06); g.merge(q,side8(k,1.60,.22)); g.merge(carving(1.05,.16,'lotus',16,5,0,deep=.03),side8(k,1.42,1.15))
    lathe(g,[(.48,2.34),(.56,2.50),(.60,2.72),(.50,2.98),(.46,3.10)],n,I[BR]); g.uv[-5*n:]=[np.tile([4.1,0.],(len(u),1)) for u in g.uv[-5*n:]]
    if lod:
        for q in range(3): t=np.linspace(0,1,26); a=q*2.094+t*5.2; r=.60+.07*np.sin(t*12); tb(g,np.stack([r*np.cos(a),r*np.sin(a),2.46+.52*t+.05*np.sin(t*20)],-1),.085*(1-.55*t),6,4.2); e=.60; tb(g,[(.68*np.cos(a[0]),.68*np.sin(a[0]),2.45),(.86*np.cos(a[0]-.25),.86*np.sin(a[0]-.25),2.56)],[.12,.07],6,4.2)
    B([(.50,3.10),(.62,3.14),(.94,3.34),(1.06,3.38),(1.06,3.46),(.98,3.48)])
    if lod: [g.merge(petal_up(7,4),side8(k,.52,3.10,s=.42)@np.diag([1.9,1.,.62,1.])) for k in range(8)]
    a=.80; c=np.tan(np.pi/8)*a; B([(.90,3.46),(.90,3.60),(a,3.62)],3.6)
    for k in range(8):   # every other side is pierced by a window; a seated figure on the rest
        W=side8(k,a,3.62); m=M()
        if k%2: [box_(m,x0,x1,0,.07,0,1.02,BR,3.6) for x0,x1 in((-c,-.13),(.13,c))]; box_(m,-.13,.13,0,.07,0,.10,BR,3.6); box_(m,-.13,.13,0,.07,.90,1.02,BR,3.6)
        else: box_(m,-c,c,0,.07,0,1.02,BR,3.5); lod and m.merge(carving(.5,.78,'heaven',18,16,k,deep=.05,green=3.5),T((0,0,.12)))
        g.merge(m,W)
    lay(g,np.c_[ring8(a-.07),np.full(8,3.63)],[list(range(8))],[(3.4,0.)]*8,BR,.5,False)
    # roof with lifted corners, the tiers and the ball on top
    R=lambda k,t,f:(lambda A0,A1:(A0*(1-t)+A1*t)*f)(ring8(1.)[k],ring8(1.)[(k+1)%8]); nt,nf=(9,7) if lod else (3,3)
    for k in range(8):
        t,f=np.meshgrid(np.linspace(0,1,nt),np.linspace(0,1,nf),indexing='ij'); A0,A1=ring8(1.)[k],ring8(1.)[(k+1)%8]; e=1.60-1.08*f; lift=.16*(np.abs(t*2-1)**3)*(1-f)**2; P=np.concatenate([((A0*(1-t[...,None])+A1*t[...,None])*e[...,None]*(1+.03*np.abs(t*2-1)**3*(1-f))[...,None]),(4.80+.92*f**1.45+lift+.018*np.cos(t*np.pi*18)*lod)[...,None]],-1); sheet(g,P,BR,np.stack([np.full(t.shape,4.1),t],-1)); Q=P[:,0]; o=np.stack([np.concatenate([(Q*[.62,.62,1])[:,:2],np.full((nt,1),4.64)],1),Q-[0,0,.13]],1); sheet(g,o,BR,np.zeros((nt,2,2))+[3.6,0.]); sheet(g,np.stack([Q-[0,0,.13],Q],1),BR,np.zeros((nt,2,2))+[4.1,0.])
        if lod: w=P[0]; tb(g,np.r_[w[:1]*[1.03,1.03,1]+[0,0,.10],w+[0,0,.03]],[.05]+[.055]*nf,5,4.1)
    octo(g,[(.60,5.70),(.52,5.80),(.52,5.90),(.38,5.94),(.38,6.10),(.60,6.18),(.66,6.30),(.40,6.38),(.20,6.44)],BR,4.1); lathe(g,[(.20,6.42),(.26,6.48),(.14,6.58),(.18,6.66),(.13,6.74),(.20,6.84),(.21,6.94),(.14,7.04),(.03,7.10),(.01,7.34)],n,I[BR]); k=9*n; g.uv[-k:]=[np.tile([4.1,0.],(len(u),1)) for u in g.uv[-k:]]; return g
def ring8(a): t=(np.arange(8)+.5)/8*2*np.pi-np.pi/2; return np.c_[np.cos(t),np.sin(t)]*a/np.cos(np.pi/8)
def burnermesh(lod):
    """incense burner 2.45 m high: lotus bowl, lid of flames with round holes, phoenix"""
    g=M(); n=20 if lod else 8; octo(g,[(.52,0),(.52,.09),(.47,.11),(.44,.15),(.40,.19),(.22,.27),(.20,.33)],BR,4.1); k=len(g.uv); lathe(g,[(.20,.32),(.17,.38),(.24,.48),(.25,.58),(.17,.70),(.19,.74),(.30,.80),(.44,.92),(.50,1.08),(.50,1.16)],n,I[BR]); g.uv[k:]=[np.tile([4.15,0.],(len(u),1)) for u in g.uv[k:]]
    if lod:
        for r,z,c,s in((.20,.78,10,.34),(.33,.86,12,.36)): [g.merge(petal_up(5,4),T((r*np.sin(t),-r*np.cos(t),z),t,s=s)) for t in np.arange(c)/c*2*np.pi+(r>.3)*.26]
        t=np.linspace(0,1,24); [tb(g,np.stack([(.235+.02*np.sin(t*9))*np.cos(t*5+o),(.235+.02*np.sin(t*9))*np.sin(t*5+o),.40+.26*t],-1),.045*(1-.5*t),5,4.2) for o in(0,2.1,4.2)]
    na,nz=(96,16) if lod else (16,5); a=np.linspace(0,2*np.pi,na+1); z=np.linspace(0,1,nz); A,Z=np.meshgrid(a,z,indexing='ij'); tip=1.62+.26*np.abs(np.sin(A*4))**.7*1.; r=.50*np.sqrt(np.clip(1-(Z*.80)**2.4,0,1)); zz=1.16+Z*(tip-1.16); r=r+.022*np.sin(A*24+np.sin(Z*9)*2)*np.sin(Z*np.pi)*lod; P=np.stack([r*np.sin(A),-r*np.cos(A),zz],-1); m=M(); K=np.arange(P.shape[0]*nz).reshape(-1,nz); F=[]
    for i in range(na):
        for j in range(nz-1):
            b=(a[i]+np.pi/na)%(np.pi/2)-np.pi/4; h=zz[i,j:j+2].mean()-1.36
            if lod and np.hypot(b*.50,h)<.105: continue
            F+=[[K[i,j],K[i+1,j],K[i+1,j+1],K[i,j+1]]]+([[K[i,j],K[i,j+1],K[i+1,j+1],K[i+1,j]]] if lod else [])
    lay(g,P.reshape(-1,3),F,[(4.2,0.)]*(len(P)*nz),BR)
    if lod: [tb(g,[(.50*np.sin(b+x),-.50*np.cos(b+x),1.36+y) for t in np.linspace(0,2*np.pi,15) for x,y in[(.23*np.cos(t),.115*np.sin(t))]],.018,4,4.2,cap=False) for b in np.arange(4)*np.pi/2+np.pi/4]; [tb(g,[(.44*np.sin(b)*(1-.35*t),-.44*np.cos(b)*(1-.35*t),1.50+.38*t+.03*np.sin(t*7)) for t in np.linspace(0,1,6)],[.05,.06,.05,.04,.025,.006],4,4.2) for b in np.arange(8)*np.pi/4+np.pi/8]
    k=len(g.uv); lathe(g,[(.34,1.60),(.20,1.84),(.10,1.90),(.06,1.96),(.05,2.06)],max(6,n//2),I[BR]); g.uv[k:]=[np.tile([4.2,0.],(len(u),1)) for u in g.uv[k:]]
    tb(g,[(0,.10,2.06),(0,.02,2.16),(0,-.06,2.22),(0,-.09,2.32),(0,-.12,2.37),(0,-.20,2.35)],[.03,.085,.07,.032,.035,.008],6,4.0); [tb(g,[(q*.03,.02,2.19),(q*.14,.06,2.28),(q*.20,.12,2.42)],[.06,.05,.01],5,4.0,flat=.35) for q in(-1,1)]; [tb(g,[(q*.02,.10,2.10),(q*.05,.24,2.20),(q*.09,.28,2.36)],[.04,.035,.008],5,4.0,flat=.4) for q in(-1,0,1)]; return g
def toad(g,c,s):
    """the toad whose open mouth takes the coins"""
    m=M(); tb(m,[(0,.42,.04),(0,.25,.12),(0,.0,.17),(0,-.20,.19),(0,-.32,.15)],[.10,.22,.25,.20,.13],8,3.8); tb(m,[(-.16,-.36,.12),(0,-.42,.10),(.16,-.36,.12)],.035,5,3.5); [tb(m,[(q*.13,-.18,.34),(q*.13,-.20,.36)],.06,6,3.8) for q in(-1,1)]; [tb(m,[(q*.20,.20,.12),(q*.34,.05,.08),(q*.30,-.14,.02)],[.10,.07,.05],6,3.8) for q in(-1,1)]; g.merge(m,T(c,s=s))
def buddhaplaza():
    out=[]; from chinatown import board_ink; ink=lambda g,W,t,e,pitch,mat:board_ink(g,W,t,e,pitch,mat)
    for lod in(0,1):
        S=H.Scene(); g=S.g('floor'); nlay=lambda V,mat:lay(g,V,[list(range(len(V)))],[(p[0],p[1]) for p in V],mat,.5,False)
        # the raised octagon, its wall, the paving outside it
        a=14.6; octo(g,[(a+.34,.0),(a+.34,.10),(a+.22,.22)],'palestone'); octo(g,[(a,.0),(a,.76),(a+.10,.78),(a+.10,.86),(a+.22,.88),(a+.22,1.02),(a+.14,1.06),(a-.24,1.06),(a-.30,1.02),(a-.30,.56)],'palegranite'); nlay(np.c_[ring8(a-.28),np.full(8,.56)],'longgranite')
        w=2*a*np.tan(np.pi/8); n=5
        for v in range(3): S.lib[f'nymph{v}']=('m',carving(1.86,.44,'flying',40 if lod else 10,14 if lod else 5,v+1,mat='palestone',deep=.07))
        S.lib['fascia']=('m',carving(w/n,.16,'lotus',50 if lod else 10,6 if lod else 3,0,mat='palestone',deep=.05))
        for k in range(8):
            if k==0 : sl=[i for i in range(n) if i in(0,4)]
            else: sl=range(n)
            [S.put(f'nymph{(k+i)%3}',[side8(k,a+.01,.27,(i-(n-1)/2)*w/n)]) for i in sl]; S.put('fascia',[side8(k,a+.30,.08,(i-(n-1)/2)*w/n) for i in range(n)])
            if lod: m=M(); [box_(m,(i-n/2)*w/n-.10,(i-n/2)*w/n+.10,-.06,0,.22,.76,'palegranite') for i in range(n+1)]; g.merge(m,side8(k,a,0))
        # paving round the octagon and the plaza in front of it
        O=[(-16.3,-12.4),(-9.7,-20.),(-9.7,-39.),(9.7,-39.),(9.7,-20.),(16.3,-12.4),(16.3,8.),(9.,15.4),(-9.,15.4),(-16.3,8.)]; [nlay([(*q,.02) for q in K],'longgranite') for K in([O[0],O[1],*O[4:]],O[1:5])]   # two convex pieces
        z=0.; y=-39.
        def flight(y,z,nr,rise,tread,ramps,x1,mat):
            for i in range(nr):
                x0=-x1; spans=[]; 
                for c_,w_ in sorted(ramps): spans.append((x0,c_-w_/2)); x0=c_+w_/2
                spans.append((x0,x1))
                for p,q in spans: nlay([(p,y-tread*(i+1),z-rise*(i+1)),(q,y-tread*(i+1),z-rise*(i+1)),(q,y-tread*i,z-rise*(i+1)),(p,y-tread*i,z-rise*(i+1))],mat); lay(g,[(p,y-tread*i,z-rise*(i+1)),(q,y-tread*i,z-rise*(i+1)),(q,y-tread*i,z-rise*i),(p,y-tread*i,z-rise*i)],[[0,1,2,3]],[(p,0),(q,0),(q,rise),(p,rise)],mat,.5,False)
            return y-tread*nr,z-rise*nr
        z=.02; y1,z1=flight(-39.,z,5,DROP/5,.36,[(-3.6,1.42),(3.6,1.42)],9.7,'longgranite')
        for c_ in(-3.6,3.6): p=.71; nlay([(c_-p,y1-.28,z1+.02),(c_+p,y1-.28,z1+.02),(c_+p,-38.9,z+.03),(c_-p,-38.9,z+.03)],'palegranite'); [lay(g,[(c_+q*p,y1-.28,z1-.1),(c_+q*p,-38.9,z1-.1),(c_+q*p,-38.9,z+.03),(c_+q*p,y1-.28,z1+.02)][::q],[[0,1,2,3]],[(0,0),(2,0),(2,.8),(0,.1)][::q],'palegranite',.5,False) for q in(-1,1)]
        nlay([(-9.7,-52.,z1),(9.7,-52.,z1),(9.7,y1,z1),(-9.7,y1,z1)],'streampaver'); y2,z2=flight(-52.,z1,4,(LOW-DROP)/4,.38,[(0,4.3)],9.7,'streampaver')
        p=1.55; nlay([(-p,y2-.35,z2+.03),(p,y2-.35,z2+.03),(p,-51.8,z1+.12),(-p,-51.8,z1+.12)],'streampaver'); nlay([(-p,-51.8,z1+.12),(p,-51.8,z1+.12),(p,-47.6,z1+.01),(-p,-47.6,z1+.01)],'streampaver')
        for q in(-1,1): C=[(q*1.85,-47.2,z1-.1),(q*1.85,-49.,z1+.06),(q*1.85,-51.8,z1+.10),(q*1.85,y2-.5,z2+.02)]; tb(g,C,.30,8 if lod else 5,mat='granite')
        for x0,x1 in((-10.05,-9.7),(9.7,10.05)): box_(g,x0,x1,y1,-39.,-1.0,.10,'palegranite'); box_(g,x0,x1,-52.,y1,-1.6,z1+.10,'palegranite'); box_(g,x0,x1,-39.,-20.3,-.4,.10,'palegranite')
        nlay([(-9.9,y2-2.4,z2),(9.9,y2-2.4,z2),(9.9,y2,z2),(-9.9,y2,z2)],'streampaver')
        # altar with the two alms boxes
        d=S.g('altar'); y=-17.1; box_(d,-3.05,3.05,y,y+1.5,0,.10,BR,3.9); box_(d,-2.9,2.9,y+.10,y+1.4,.10,.68,BR,3.8); box_(d,-3.02,3.02,y+.02,y+1.48,.68,.74,BR,3.9); box_(d,-3.18,3.18,y-.10,y+1.55,.74,.92,BR,3.9)
        for i in range(5):
            m=carving(1.0,.44,'dragon',30 if lod else 8,14 if lod else 5,i+20,deep=.07); d.merge(m,T(((i-2)*1.14,y+.10,.17)))
        if lod: d.merge(carving(6.2,.15,'lotus',150,5,0,deep=.04,green=4.1),T((0,y-.10,.755))); [d.merge(carving(.11,.52,'lotus',5,5,0,deep=.02),T(((i-2.5)*1.14,y+.10,.13))) for i in range(6)]
        for q in(-1.35,1.35): box_(d,q-.27,q+.27,y-.06,y+.50,.92,1.10,BR,3.7); tb(d,[(q,y-.08,1.10),(q,y+.05,1.19),(q,y+.45,1.19),(q,y+.55,1.08)],[.20,.27,.27,.18],8 if lod else 5,3.7,flat=.55)
        if lod:
            for q in(-1.35,1.35): [ink(d,T((q,y-.325,1.19-.13*i)),c_,.12,1.,'goldleaf') for i,c_ in enumerate('福田')]
            for i,c_ in enumerate(('bloomr','bloomy','bloomw','leaf')): box_(d,.1+.1*i,.28+.1*i,y+.5,y+.66,.92,1.06+.1*(i%3),c_)
        # cabinets for candles
        for q in(-1,1):
            x=q*4.35; y=-17.3; box_(d,x-.98,x+.98,y,y+.84,0,.10,BR,3.9); box_(d,x-.93,x+.93,y+.05,y+.79,.10,.60,BR,3.8); box_(d,x-1.0,x+1.0,y-.02,y+.86,.60,.68,BR,3.9); [d.merge(carving(.84,.38,'dragon',26 if lod else 6,12 if lod else 4,i+30,deep=.05),T((x+(i-.5)*.92,y+.05,.16))) for i in range(2)]
            [box_(d,x+a_-.045,x+a_+.045,y+b_-.045,y+b_+.045,.68,1.66,BR,3.9) for a_ in(-.92,0,.92) for b_ in(.04,.80)]; box_(d,x-.98,x+.98,y,y+.84,1.60,1.68,BR,4.2); box_(d,x-1.05,x+1.05,y-.07,y+.91,1.68,1.72,BR,4.5); box_(d,x-1.01,x+1.01,y-.03,y+.87,1.72,1.86,BR,4.6); box_(d,x-1.07,x+1.07,y-.09,y+.93,1.86,1.91,BR,4.5); box_(d,x-.9,x+.9,y+.84-.05,y+.80,.68,1.6,BR,3.3)
            for a0,a1,b0,b1 in((x-.88,x-.04,y+.02,y+.03),(x+.04,x+.88,y+.02,y+.03)): box_(S.g('pane'),a0,a1,b0,b1,.70,1.60,'clearpane')
            if lod: r=np.random.default_rng(4+q); [lathe(d,[(.022,.68),(.022,.80+r.uniform(0,.16)),(.003,.99)],6,I['white' if r.random()<.8 else 'bloomy'],c=(x+r.uniform(-.84,.84),y+r.uniform(.16,.68),0)) for _ in range(34)]
        # burner, alms box with the toad, lanterns
        S.lib['burner']=('m',burnermesh(lod)); S.put('burner',[T((0,-37.9,.02))]); S.lib['lantern8']=('m',lanternmesh(lod)); S.put('lantern8',[T((q*12.9,-29.5,0)) for q in(-1,1)]); [box(S.g('floor'),(q*12.9,-29.5,-1.12),(5.19,5.19,2.1),0,I['palestone'],.5) for q in(-1,1)]
        for q in(-1,1): nlay([(q*12.9+x,-29.5+y_,.04) for x,y_ in((-2.6-.6*(q>0),-2.6),(2.6+.6*(q<0),-2.6),(2.6+.6*(q<0),2.6),(-2.6-.6*(q>0),2.6))],'longgranite')
        x,y,z=0.,-42.2,z1; box_(d,x-.62,x+.62,y-.38,y+.38,z,z+.14,BR,3.8); box_(d,x-.52,x+.52,y-.28,y+.28,z+.14,z+.72,BR,3.5); box_(d,x-.57,x+.57,y-.33,y+.33,z+.72,z+.78,BR,3.9); box_(d,x-.66,x+.66,y-.42,y+.42,z+.78,z+.86,BR,3.9); toad(d,(x,y-.05,z+.84),.62)
        for i in(0,1): d.merge(carving(.38,.50,'dragon',26 if lod else 6,18 if lod else 5,40+i,deep=.07,green=3.4),T((x+(i-.5)*.64,y-.28,z+.18)))
        for q in(-1,1): d.merge(carving(.48,.50,'dragon',22 if lod else 6,16 if lod else 5,44+q,deep=.06,green=3.4),T((x+q*.52,y,z+.18),q*np.pi/2))
        if lod:
            box_(d,x-.10,x+.10,y-.33,y-.27,z+.16,z+.72,BR,3.6); [ink(d,T((x,y-.334,z+.62-.17*i)),c_,.15,1.,'goldleaf') for i,c_ in enumerate('福田函')]
            for q in(-2.1,2.1): lathe(d,[(.11,.02),(.14,.24)],10,I['yellow'],c=(q,-38.2+0*q,0)); [lathe(d,[(.02,.24),(.20,.34),(.17,.46),(.03,.52)],9,I['bloomy'],c=(q,-38.2,0))]
        out.append(S)
    return out[0],out[1],[pt('cranecenser',0,-38.5,1.6),pt('flyingnymph',-14.9*.7071-.2,-14.9*.7071-.2,.55),pt('lanternroom',-12.9,-30.5,4.1)]
MAKE=dict(unibuddha=unibuddha,buddhaplaza=buddhaplaza)
