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
    for P,a in((B+[(1.95,7.4),(1.95,9.0),(1.55,9.9),(.75,9.6)],.16),(A+[(-.9,8.1),(-.75,8.5),(.1,9.3)],.07)): lift(a*S01(inside(P,X,Z),-.05,.05)*(Z>6.5))
    for P,r in((A[3:],.055),(B,.060)): P=spline(P,70); d_,_=near(P,X,Z); lift(.11*np.exp(-(d_/r)**2)-.10*np.exp(-((d_-.15)/.07)**2)*(inside(B+[(1.95,7.4),(1.95,9.0),(1.2,9.9)],X,Z)<0))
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
