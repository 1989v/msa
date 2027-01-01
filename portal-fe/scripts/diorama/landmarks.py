"""Single structures that no roof generator covers: towers, pagodas, churches, statues, bridges, glasshouses.
Local axes of every maker: front = -Y, x right, z up, metres. A maker returns (far, near, parts); near is None when one mesh serves both.
landmarks.json holds position, direction and arguments; `place` returns the ones that stand inside a site."""
import numpy as np, cv2, hanok as H
from kit import *
from parts import I
from scipy.ndimage import distance_transform_edt, gaussian_filter, map_coordinates
FR=np.array([0,-1.,0])
full=lambda S:[(a,m) for a,m in S.m.items() if m.v]
def pt(k,x,y,z,n=FR): return (k,np.array([x,y,z],float),np.asarray(n,float))
def prism(g,q,z0,z1,mat,top=None,hole=()):
    """vertical walls with metric uv and a flat top"""
    q=np.asarray(q,float); q=q if area(q)>0 else q[::-1]; n=len(q); s=np.r_[0,np.cumsum(np.linalg.norm(np.roll(q,-1,0)-q,axis=1))]; r=.5
    V=np.r_[np.c_[q,np.full(n,z0)],np.c_[q,np.full(n,z1)]]; g.add(V,[[i,(i+1)%n,n+(i+1)%n,n+i] for i in range(n)],[[(s[i],z0),(s[i+1],z0),(s[i+1],z1),(s[i],z1)] for i in range(n)],I[mat],r)
    t,_=tri(q); g.add(np.c_[q,np.full(n,z1)],[[int(i) for i in (x if np.cross(q[x[1]]-q[x[0]],q[x[2]]-q[x[0]])>0 else x[::-1])] for x in t],None,I[top or mat],r)
def blk(g,x0,x1,y0,y1,z0,z1,mat='granite',top=None,W=np.eye(4)): H.ashlar(g,W,x0,x1,y0,y1,z0,z1,mat,top or mat)
def bar(g,a,b,r,mat='metal',n=5):
    a,b=np.array(a,float),np.array(b,float); d=b-a; L=np.linalg.norm(d); d/=L; u=np.cross(d,[0,0,1.] if abs(d[2])<.9 else [1.,0,0]); u/=np.linalg.norm(u); w=np.cross(d,u); m=M(); lathe(m,[(r,0),(r,L)],n,I[mat],cap=False); g.merge(m,frame(a,u,w,d))
def ring_(n,r,ph=0): t=np.arange(n)/n*2*np.pi+ph; return np.c_[np.cos(t)*r,np.sin(t)*r]
def arch(w,h,pointed=False,n=9):
    """outline of an arched opening, its base at z=0"""
    if pointed: r=w; t=np.linspace(0,np.pi/3,n//2+1); a=np.c_[-w/2+w-r*0+0*t,0*t]; L=np.c_[w/2-r*np.cos(t),h-w*.866+r*np.sin(t)]; return np.r_[[(-w/2,0),(w/2,0)],(L*[-1,1]),L[::-1][1:]]
    t=np.linspace(0,np.pi,n); return np.r_[[(-w/2,0),(w/2,0)],np.c_[np.cos(t)*w/2,h-w/2+np.sin(t)*w/2]]
def window(g,W,x,y,z,w,h,mat='glass',rim='stone',kind='rect',t=.16,bars=0):
    """opening seen from the front of wall frame W: dark pane set in a raised surround"""
    f=np.array([(-w/2,0),(w/2,0),(w/2,h),(-w/2,h)]) if kind=='rect' else arch(w,h,kind=='pointed'); P=W@T((x,y,z)); 
    if rim: extrude(g,(f-[0,h/2])*[1+2*t/w,1+2*t/h]+[0,h/2],.10,I[rim],T=P)
    extrude(g,f,.16,I[mat],T=P)
    for i in range(bars): box(g,(-w/2+w*(i+1)/(bars+1),-.09,h*.46),(.05,.05,h*.9),0,I['white'],T=P)
def pitched(g,w,d,z,rise,mat='tile',over=.4,W=np.eye(4),wall=None):
    """ridge along x"""
    a,b=w/2+over*.6,d/2+over; k=rise/(d/2); zz=z-over*k; sl=np.hypot(b,rise+over*k); pat=mat=='tile'
    for s in(-1,1):
        n=max(2,int(a/3)); X=np.linspace(-a,a,n+1); V=np.stack([np.c_[X,np.full(n+1,s*b),np.full(n+1,zz)],np.c_[X,0*X,np.full(n+1,z+rise)]]); u=np.stack([np.stack([X*0,X/.36],1),np.stack([X*0+sl*1.1/.345,X/.36],1)]) if pat else np.stack([np.stack([X,X*0],1),np.stack([X,X*0+sl],1)])
        grid(g,V@W[:3,:3].T+W[:3,3],I['roofpat' if pat else mat],uv=u,smooth=False,rnd=.5,flip=s>0); lo=V-[0,0,.18]; grid(g,lo@W[:3,:3].T+W[:3,3],I['concrete'],smooth=False,rnd=.5,flip=s<0); grid(g,np.stack([lo[0],V[0]])@W[:3,:3].T+W[:3,3],I['concrete'],smooth=False,rnd=.5,flip=s>0)
        for e in(0,-1): grid(g,np.stack([lo[:,e],V[:,e]])@W[:3,:3].T+W[:3,3],I['concrete'],smooth=False,rnd=.5)
    if pat: box(g,(0,0,z+rise+.06),(2*a,.34,.30),0,I['ridgetile'],T=W)
    if wall:
        for s in(-1,1): m=M(); extrude(m,np.array([(-d/2,z),(d/2,z),(0,z+rise)]),.3,I[wall],T=W@frame((s*(w/2-.15),0,0),(0,s,0),(-s,0,0),(0,0,1))); import place as PL; PL.metric(m); g.merge(m)
def solid(sd,h,mat,tris):
    """distance field -> simplified mesh"""
    import fast_simplification as fs; from skimage.measure import marching_cubes
    v,f,_,_=marching_cubes(sd.d,0); v=(v*sd.h+sd.lo).astype(np.float32); f=f[:,::-1].astype(np.int32)
    if len(f)>tris: v,f=fs.simplify(v,f,1-tris/len(f))
    m=M(); m.add(v,[list(map(int,x)) for x in f],None,I[mat],.5,True); return m
# ------------------------------------------------------------------ stone pagodas
def roofstone(g,z,w,wi,t,rise,steps=4,wt=None,lift=.06,mat='granite'):
    """square roof stone: stepped underside, thick eave, sloping top with slightly raised corners"""
    st=(w-wi)*.5*.62/steps
    for i in range(steps): b=wi/2+st*(i+.6); box(g,(0,0,z+.06*(i+.5)),(2*b,2*b,.062),0,I[mat])
    z+=.06*steps; n=7; u=np.linspace(-1,1,n); wt=wt or wi*.9
    for k in range(4):
        W=T(rz=k*np.pi/2); L=lift*w*np.abs(u)**3; e0=np.c_[u*w/2,np.full(n,-w/2),z+L*.55]; e1=np.c_[u*w/2,np.full(n,-w/2),z+t+L]; m=np.c_[u*(w*.6+wt*.4)/2,np.full(n,-(w*.6+wt*.4)/2),z+t+rise*.33+L*.35]; tp=np.c_[u*wt/2,np.full(n,-wt/2),np.full(n,z+t+rise)]; inn=np.c_[u*wi/2,np.full(n,-wi/2),np.full(n,z)]
        grid(g,np.stack([inn,e0,e1,m,tp],1)@W[:3,:3].T,I[mat],smooth=False,rnd=.5)
    box(g,(0,0,z+t+rise+.02),(wt,wt,.05),0,I[mat]); return z+t+rise+.045
def pagoda(base=((3.6,.3),(3.2,.9),(3.4,.18)),body=((1.95,1.75),(1.7,.55),(1.5,.45),(1.3,.4),(1.1,.36)),roof=(3.3,2.9,2.5,2.1,1.75),t=.18,rise=.34,steps=4,finial=1.,mat='granite',foot=()):
    S=H.Scene(); g=S.g('pagoda'); z=0; P=[]
    for r_,h,k in foot: lathe(g,[(r_,z),(r_,z+h)],k,I[mat],rot=np.pi/k,smooth=k>8); z+=h; P=P or [pt('gidan',r_*.3,-r_*.95,z+.5)]   # round and eight-sided courses under the body
    for w,h in base:
        box(g,(0,0,z+h/2),(w,w,h),0,I[mat])
        if h>.5: [box(g,(sx*(w/2-.02) if ax else x,sx*(w/2-.02) if not ax else x,z+h/2),(.06,.24,h) if ax else (.24,.06,h),0,I['stone']) for ax in(0,1) for sx in(-1,1) for x in(-w/2+.13,-w/6,w/6,w/2-.13)]
        z+=h
    if len(base)>1: P.append(pt('gidan',base[1][0]*.2,-base[1][0]/2,base[0][1]+base[1][1]*.5))
    for i,((w,h),r) in enumerate(zip(body,roof)):
        for sx in(-1,1):
            for sy in(-1,1): box(g,(sx*(w/2-w*.07),sy*(w/2-w*.07),z+h/2),(w*.16,w*.16,h),0,I['stone'])
        box(g,(0,0,z+h/2),(w*.94,w*.94,h),0,I[mat]); 
        if i==0: P.append(pt('tapsin',0,-w/2,z+h*.55))
        z0=z+h; z=roofstone(g,z0,r,w*1.05,t,rise,steps,body[i+1][0]*1.12 if i+1<len(body) else w*.62,mat=mat)
        if i==0: P.append(pt('okgaeseok',r*.3,-r/2,z0+.06*steps+t*.6))
    f=finial; box(g,(0,0,z+.12*f),(.62*f,.62*f,.26*f),0,I[mat]); lathe(g,[(.16*f,z+.25*f),(.36*f,z+.42*f),(.16*f,z+.55*f),(.42*f,z+.72*f),(.10*f,z+.80*f),(.28*f,z+.95*f),(.07*f,z+1.05*f),(.2*f,z+1.2*f),(.05*f,z+1.32*f),(.12*f,z+1.45*f),(.01,z+1.62*f)],10,I[mat]); P.append(pt('sangnyun',0,-.4*f,z+.72*f)); return S,None,P
def dabotap():
    S=H.Scene(); g=S.g('pagoda'); m='granite'; P=[]; box(g,(0,0,.1),(6.6,6.6,.2),0,I['stone']); box(g,(0,0,.75),(4.3,4.3,1.1),0,I[m]); box(g,(0,0,1.38),(4.7,4.7,.18),0,I[m])
    for k in range(4):
        W=T(rz=k*np.pi/2)
        for i in range(9): box(g,(0,-2.2-1.45*(1-(i+.5)/9),1.47*(i+1)/18),(1.5,1.45/9+.02,1.47*(i+1)/9),0,I['stone'],T=W)
        for s in(-1,1): extrude(g,np.array([(0,0),(1.6,0),(1.6,.25),(0,1.62)]),.2,I[m],T=W@frame((s*.88,-2.2,0),(0,-1,0),(1,0,0),(0,0,1))); box(g,(s*.88,-3.75,.55),(.24,.24,1.1),0,I[m],T=W)
        for s in(-1,1): box(g,(s*1.45,-1.45,2.35),(.42,.42,1.75),0,I[m],T=W)
        for s in(-1,1): extrude(g,np.array([(0,0),(.55,0),(.62,.34),(0,.34)]),.3,I[m],T=W@frame((s*1.45-s*.1,-1.45,2.95),(-s,0,0),(0,1,0),(0,0,1)))
    box(g,(0,0,2.35),(.72,.72,1.75),0,I[m]); P+=[pt('gidan',1.6,-2.15,.8),pt('seokju',-1.45,-1.68,2.4)]; z=3.3; box(g,(0,0,z),(3.9,3.9,.12),0,I[m]); z=roofstone(g,z,4.35,3.4,.16,.18,1,3.2,.05); P.append(pt('okgaeseok',1.4,-2.17,3.5))
    for r_,h,k in((1.32,.62,4),(1.12,.60,8)):
        n=k; q=ring_(n,r_/np.cos(np.pi/n),np.pi/n); 
        for a,b in zip(q,np.roll(q,-1,0)):
            for t in(0,.5): c=a+(b-a)*t; box(g,(*c,z+h/2),(.13,.13,h),0,I[m])
            for zz in(.3,.62): bar(g,(*a,z+h*zz),(*b,z+h*zz),.045,m,4)
        lathe(g,[(.62,z),(.62,z+h)],8,I[m],rot=np.pi/8,smooth=False); lathe(g,[(r_*1.06,z+h),(r_*1.1,z+h+.1)],n,I[m],rot=np.pi/n,smooth=False); z+=h+.1
    for i in range(8): a=i*np.pi/4; bar(g,(np.cos(a)*.62,np.sin(a)*.62,z),(np.cos(a)*.85,np.sin(a)*.85,z+.85),.09,m,6)
    lathe(g,[(.42,z),(.42,z+.85)],8,I[m]); z+=.85; lathe(g,[(.9,z),(1.0,z+.1),(1.55,z+.16),(1.62,z+.3),(1.05,z+.5),(.45,z+.72)],8,I[m],rot=np.pi/8,smooth=False); P.append(pt('tapsin',0,-.7,z-1.3)); z+=.72; lathe(g,[(.3,z),(.42,z+.14),(.2,z+.3),(.44,z+.46),(.12,z+.56),(.32,z+.74),(.08,z+.86),(.24,z+1.0),(.05,z+1.15),(.14,z+1.3),(.01,z+1.5)],10,I[m]); P.append(pt('sangnyun',0,-.42,z+.46)); return S,None,P
def palsangjeon():
    """five-storey timber pagoda: every storey is a full hall spec of its own bay count"""
    F=H.Scene(); N=H.Scene(); P=[]; z=0.; W0=((11.2,5,3.5),(9.2,5,1.45),(7.2,3,1.35),(5.2,3,1.3),(3.3,2,1.25))
    for i,(w,n,c) in enumerate(W0):
        h=H.Hall(w,w,n,n,roof='moim',steps=1 if i<3 else 2,col=c,base=1.1 if i==0 else 0,over=1.75-.08*i,ridge='tile',front=('W'*(n//2)+'D'+'W'*(n//2)) if i==0 else 'N'*n,back='W'*n if i==0 else 'N'*n,side='W'*n if i==0 else 'N'*n,podium=i==0); t=H.tiers(h)[0]
        for S,k in((F,H.far(h)),(N,H.make(h))):
            for nm,m in full(k): S.g(nm).merge(m,T((0,0,z)))
            for nm,q in k.inst.items(): S.put(nm,T((0,0,z))@np.concatenate(q))
            S.lib.update(k.lib)
        if i in(0,4): P+=[(a,np.array(p)+[0,0,z],m) for a,p,m in H.parts(h) if a in(('gongpo','gidung','changbang','gidan') if i==0 else ('sumaksae',))]
        nxt=W0[i+1][0] if i<4 else None; A,B=H.dims(t,0)[2:]; z+=(float(H.surf(t,A,B,0,nxt/2+.3))-.12) if nxt else t.zc1+1.0
    for S in(F,N): g=S.g('finial'); lathe(g,[(.62,z+1.1),(.7,z+1.5),(.3,z+1.8)]+[(r,z+1.9+.34*k+e) for k in range(7) for r,e in((.13,0),(.5-.045*k,.08),(.5-.045*k,.16),(.13,.24))]+[(.06,z+4.4),(.16,z+4.9),(.01,z+5.6)],10,I['iron'])
    P.append(pt('sangnyun',0,-.5,z+3)); return F,N,P
# ------------------------------------------------------------------ figures
def loft(s,Z,A,B,Y=0,X=0,k=.03):
    """body of elliptical sections: half widths A and depths B at heights Z, section centre X,Y"""
    z=s.P[...,2]; f=lambda v:np.interp(z,Z,np.broadcast_to(v,len(Z))) ; from scipy.interpolate import PchipInterpolator as C
    g=lambda v:C(Z,np.broadcast_to(np.asarray(v,float),len(Z)))(np.clip(z,Z[0],Z[-1])).astype(np.float32); a,b_=g(A),g(B); d=(np.sqrt(((s.P[...,0]-g(X))/a)**2+((s.P[...,1]-g(Y))/b_)**2)-1)*np.minimum(a,b_); d=np.maximum(d,np.maximum(Z[0]-z,z-Z[-1])); return s.u(d,k)
def folds(s,pitch,amp,z0,z1,bow=1.,x0=0.,wide=.2,sharp=1.6,vertical=0.):
    """cloth: ridges that hang in curves between x0-wide and x0+wide"""
    x,z=s.P[...,0]-x0,s.P[...,2]; q=(z-bow*np.minimum(np.abs(x),wide)**2/wide+vertical*x)/pitch; w=np.clip((z-z0)/.05,0,1)*np.clip((z1-z)/.05,0,1)*np.clip((wide*1.25-np.abs(x))/(wide*.25),0,1); s.d-=(amp*w*(np.abs(np.cos(np.pi*q))**sharp-.5)).astype(np.float32)
def visage(s,z,r=.098,y=-.02,ear=1.):
    """head: skull, jaw, brow, nose, lips, long ears"""
    E,L=s.E,s.L; E((0,y+.012,z+.02),(r*.95,r*1.05,r*1.12),.02); E((0,y-.006,z-r*.55),(r*.72,r*.82,r*.72),.03); L((0,y-r*.98,z+.012),(0,y-r*1.12,z-r*.30),.009,.017,.012); s.two(lambda q:L((q*r*.18,y-r*.96,z+.022),(q*r*.70,y-r*.72,z+.020),.010,.006,.012)); s.two(lambda q:E((q*r*.40,y-r*.88,z-.004),(.022,.014,.010),.008)); E((0,y-r*.92,z-r*.62),(.026,.016,.008),.008); E((0,y-r*.86,z-r*.74),(.020,.014,.008),.008); E((0,y-r*.72,z-r*1.02),(.030,.026,.022),.02); s.two(lambda q:E((q*r*.98,y+.018,z-r*.15*ear),(.013,.026,.036*ear+.012),.008)); L((0,y+.02,z-r*2.0),(0,y+.005,z-r*.8),.062,.052,.025)
def figure(kind,h,mat,pedestal,tris=16000):
    from sdf import S as D
    s=D((-.62,-.62,0),(.62,.62,1.78),.0115); E,L,B=s.E,s.L,s.box; bx=lambda c,q,r=.02,k=.02:s.u(B(c,q,r),k); x,y,z=s.P[...,0],s.P[...,1],s.P[...,2]
    hand=lambda c,up,q=1:([E(c,(.030,.016,.036),.012)]+[L((c[0]+(i-1.5)*.013,c[1],c[2]+.025*up),(c[0]+(i-1.5)*.015,c[1]-.004,c[2]+(.074-.006*abs(i-1.6))*up),.0085,.0065,.006) for i in range(4)]+[L((c[0]-q*.026,c[1],c[2]),(c[0]-q*.040,c[1]-.008,c[2]+.035*up),.009,.007,.006)])
    if kind=='king':
        bx((0,.16,.29),(.36,.30,.29)); bx((0,.40,.70),(.34,.06,.56)); [bx((q*.37,.10,.50),(.045,.30,.045)) for q in(-1,1)]; [bx((q*.37,-.17,.27),(.045,.045,.26)) for q in(-1,1)]; bx((0,-.36,.035),(.34,.16,.035))
        loft(s,[.52,.62,.80,1.0,1.14,1.22],[.25,.24,.215,.235,.215,.08],[.20,.18,.155,.150,.125,.07],[.10,.10,.09,.07,.06,.04],k=.05); folds(s,.075,.012,.62,1.12,.5,0,.2)
        s.two(lambda q:L((q*.13,.06,.60),(q*.18,-.30,.585),.135,.125,.06)); s.two(lambda q:L((q*.185,-.31,.57),(q*.195,-.35,.12),.128,.165,.06)); E((0,-.24,.34),(.24,.12,.27),.09); m=(y<-.2)&(z<.6); s.d-=np.where(m,.010*np.abs(np.cos(x*46)),0).astype(np.float32); s.two(lambda q:E((q*.155,-.47,.085),(.062,.10,.040),.02))
        s.two(lambda q:L((q*.20,.06,1.10),(q*.33,-.02,.86),.088,.105,.05)); L((-.33,-.02,.86),(-.20,-.30,.80),.105,.080,.05); L((-.30,-.10,.78),(-.24,-.27,.62),.075,.10,.05); L((.33,-.02,.86),(.33,-.34,.95),.105,.075,.05); L((.35,-.10,.84),(.36,-.27,.70),.07,.10,.05); hand((.33,-.42,.99),1,1); bx((-.13,-.37,.84),(.105,.075,.016),.006,.006); [bx((-.13+q*.054,-.372,.858),(.048,.068,.006),.003,.004) for q in(-1,1)]
        E((0,-.06,1.06),(.075,.03,.075),.01); visage(s,1.345,.100,-.03); E((0,-.115,1.225),(.045,.03,.075),.02); L((0,-.02,1.40),(0,-.015,1.44),.112,.110,.015); E((0,.035,1.50),(.092,.078,.085),.02); s.two(lambda q:L((q*.04,.10,1.52),(q*.055,.115,1.63),.020,.012,.015)); s.u(np.maximum(np.abs(np.hypot(x,y+.02)-.70*0-.0)-.118,np.abs(z-1.40)-.018),.008)
    elif kind=='seated':
        # crossed legs, the right hand on the knee with its fingers down, the left hand open in the lap
        E((0,-.06,.10),(.40,.29,.115),.05); s.two(lambda q:L((q*.16,-.02,.15),(q*.375,-.17,.115),.135,.112,.04)); L((.385,-.19,.105),(-.12,-.335,.085),.100,.066,.04); L((-.385,-.19,.105),(.10,-.30,.125),.100,.070,.035); E((-.02,-.365,.075),(.13,.042,.045),.02)
        loft(s,[.06,.20,.34,.50,.66,.76,.84,.89],[.27,.235,.205,.215,.245,.250,.150,.070],[.21,.185,.155,.158,.170,.140,.095,.062],[.03,.02,.02,.012,.0,.0,.005,.0],0,.04); s.two(lambda q:E((q*.105,-.092,.635),(.115,.060,.075),.05)); s.two(lambda q:E((q*.245,.0,.745),(.092,.092,.082),.05))
        L((-.27,0,.73),(-.345,-.03,.46),.074,.062,.03); L((-.345,-.03,.46),(-.300,-.285,.275),.060,.042,.03); E((-.300,-.318,.232),(.046,.024,.050),.015); [L((-.300+(i-1.5)*.021,-.334,.205),(-.300+(i-1.5)*.022,-.352,.112+.006*abs(i-1.4)),.0125,.0095,.006) for i in range(4)]; L((-.258,-.322,.225),(-.246,-.345,.165),.0125,.0095,.008)
        L((.27,0,.73),(.350,-.02,.45),.082,.078,.03); L((.350,-.02,.45),(.105,-.265,.255),.068,.046,.03); E((.040,-.287,.234),(.090,.050,.026),.012); [L((-.02,-.258-.021*i,.243),(-.105+.008*abs(i-1.4),-.262-.020*i,.241),.0125,.0095,.006) for i in range(4)]; L((.02,-.245,.250),(-.045,-.250,.262),.012,.009,.008)
        # the robe leaves the right shoulder bare: a band from the left shoulder across the chest, cloth over the left arm, a fan of folds between the legs
        q=(z-.50)-(x+.215)*.62; w=np.clip((.86-z)/.05,0,1)*np.clip((z-.27)/.04,0,1)*np.clip((x+.235)/.02,0,1)*(y<.06); s.d-=(.011*w*np.clip(1-np.abs(q)/.022,0,1)).astype(np.float32); low=np.clip(-q/.02,0,1)*w; s.d-=(.0060*low*np.abs(np.cos(np.pi*(z-.62*x+.35*np.abs(x))/.046))**1.8).astype(np.float32)
        m=np.clip((x-.23)/.03,0,1)*np.clip((.74-z)/.05,0,1)*np.clip((z-.24)/.04,0,1); s.d-=(.0075*m*np.abs(np.cos(np.pi*(z*.8+.55*y)/.050))**1.8).astype(np.float32); m=np.clip((np.abs(x)-.10)/.06,0,1)*np.clip((.235-z)/.03,0,1)*np.clip((z-.02)/.03,0,1)*(y<.05); s.d-=(.0070*m*np.abs(np.cos(np.pi*(z*.55+.30*np.abs(x)+.12*y)/.036))**1.8).astype(np.float32)
        a=np.arctan2(x,-(y+.24)); r_=np.hypot(x,y+.24); E((0,-.365,.018),(.20,.115,.020),.012); m=(z<.06)*np.clip((.26-r_)/.03,0,1)*np.clip((r_-.05)/.03,0,1)*(y<-.30); s.d-=(.0080*m*np.abs(np.cos(a*7))**1.4).astype(np.float32); s.d=np.maximum(s.d,.002-z)
        L((0,.0,.82),(0,-.006,.935),.076,.070,.025); [s.cut(np.maximum(np.abs(np.hypot(x,y+.004)-.076)-.006,np.abs(z-c+.10*y)-.003),.006) for c in(.868,.888,.908)]; visage(s,1.040,.121,-.022,1.4); s.two(lambda q:E((q*.048,-.112,1.040),(.030,.020,.013),.010)); E((0,-.092,.985),(.066,.040,.045),.03)
        E((0,.006,1.108),(.127,.132,.088),.012); E((0,.016,1.203),(.064,.064,.050),.018); m=np.clip((z-1.080)/.012,0,1)+np.clip((y-.02)/.02,0,1)*np.clip((z-1.0)/.03,0,1); s.d-=(.0060*np.clip(m,0,1)*np.cos(x*170)*np.cos(y*170)*np.cos(z*170)).astype(np.float32)
    elif kind=='admiral':
        s.two(lambda q:loft(s,[.02,.14,.40,.66],[.085,.080,.105,.125],[.105,.085,.115,.135],[-.01,0,0,0],[q*.125,q*.12,q*.105,q*.085],.03)); s.two(lambda q:E((q*.13,-.085,.035),(.066,.125,.038),.02)); loft(s,[.30,.46,.66,.80,1.0,1.14,1.20],[.265,.245,.215,.195,.225,.205,.08],[.20,.185,.17,.155,.155,.13,.07],0,0,.04)
        w=np.clip((z-.32)/.03,0,1)*np.clip((1.10-z)/.03,0,1); s.d-=(.0065*w*np.clip(np.cos(z*150)*np.cos(np.arctan2(y,x)*22+np.floor(z*150/np.pi)*np.pi),0,1)).astype(np.float32); s.u(np.maximum(np.abs(np.hypot(x/.205,y/.165)-1)*.17-.014,np.abs(z-.80)-.026),.01); s.cut(np.maximum(np.maximum(np.abs(x)-.008,y),np.abs(z-.45)-.2),.01)
        s.two(lambda q:E((q*.225,0,1.10),(.098,.105,.075),.03)); L((-.24,0,1.06),(-.315,-.01,.82),.070,.060,.03); L((-.315,-.01,.82),(-.29,-.17,.69),.060,.046,.03); L((.24,0,1.06),(.315,.0,.83),.070,.060,.03); L((.315,0,.83),(.25,-.17,.74),.060,.046,.03); E((-.285,-.195,.675),(.038,.036,.042),.01); E((.235,-.19,.735),(.036,.034,.038),.01); L((-.285,-.205,.64),(-.30,-.215,.02),.0165,.012,.006); L((-.285,-.205,.66),(-.28,-.20,.83),.018,.018,.006); s.u(B((-.285,-.205,.645),(.042,.042,.008),.004),.006)
        visage(s,1.30,.098,-.02); E((0,-.10,1.185),(.05,.03,.065),.02); E((0,.0,1.375),(.112,.120,.088),.012); s.u(np.maximum(np.hypot(x,(y+.012)*.93)-.140,np.abs(z-1.362)-.009),.008); L((0,0,1.45),(0,0,1.49),.024,.014,.01); L((0,0,1.49),(0,0,1.61),.008,.006,.01); E((0,0,1.545),(.018,.018,.022),.01); loft(s,[1.16,1.24,1.34],[.135,.125,.115],[.10,.105,.105],.035,0,.02)
    else:
        g=kind=='gwaneum'; loft(s,[.035,.08,.30,.52,.74,.92,1.08,1.16,1.21],[.200,.190,.168,.186,.190,.188,.205,.170,.075],[.125,.120,.118,.135,.132,.130,.128,.105,.065],[-.005,-.005,0,0,0,0,.0,.0,0],0,.03); s.two(lambda q:E((q*.07,-.055,.40),(.068,.085,.26),.05)); folds(s,.062,.014,.12,1.02,.95,0,.17); s.two(lambda q:E((q*.075,-.125,.03),(.048,.085,.028),.012)); s.d=np.maximum(s.d,.002-z)
        s.two(lambda q:E((q*.185,0,1.105),(.082,.088,.080),.05)); s.two(lambda q:L((q*.205,0,1.08),(q*.265,.0,.82),.068,.066,.04)); s.two(lambda q:loft(s,[.20,.34,.60,.82],[.030,.050,.058,.060],[.060,.085,.090,.080],[.0,-.01,-.015,0],[q*.255,q*.268,q*.272,q*.262],.05)); m=np.clip((np.abs(x)-.215)/.02,0,1)*np.clip((.84-z)/.05,0,1); s.d-=(.008*m*np.cos((y+.12*z)*150)).astype(np.float32)
        if g: L((.265,0,.82),(.12,-.19,.80),.060,.040,.03); L((-.265,0,.82),(-.11,-.185,.93),.060,.040,.03); hand((-.10,-.205,.985),1,-1); hand((.10,-.215,.80),-1,1); L((.10,-.235,.70),(.10,-.235,.80),.040,.034,.01); L((.10,-.235,.80),(.10,-.235,.87),.014,.020,.008)
        else: L((.265,0,.82),(.25,-.15,.66),.060,.042,.03); hand((.25,-.17,.60),-1,1); L((-.265,0,.82),(-.225,-.17,1.0),.060,.042,.03); hand((-.222,-.185,1.055),1,-1)
        s.cut(np.maximum(np.abs(np.hypot(x,(z-1.18)*.8)-.125)-.005,y),.008); visage(s,1.345,.103,-.02,1.5)
        if g: s.u(np.maximum(np.maximum(np.abs(np.hypot(x,y-.0)-.098)-.014,z-(1.475+.085*np.cos(np.arctan2(x,-y))+.012*np.cos(np.arctan2(x,-y)*9))),1.40-z),.012); E((0,.0,1.50),(.055,.055,.075),.02); loft(s,[.62,1.0,1.36,1.50],[.13,.135,.118,.09],[.05,.05,.055,.05],[.10,.095,.065,.05],0,.03)
        else: E((0,.005,1.405),(.106,.112,.075),.012); E((0,.012,1.490),(.054,.054,.046),.018); m=np.clip((z-1.385)/.015,0,1); s.d-=(.0065*m*np.cos(x*165)*np.cos(y*165)*np.cos(z*165)).astype(np.float32)
    top=float(z[s.d<0].max()); k=h/top; m=solid(s,h,mat,tris); fr=solid(s,h,mat,2600); out=[]
    for body in(fr,m):
        S=H.Scene(); g=S.g('figure'); zz=0
        for w,d,hh,mt,sh in pedestal:
            if sh=='box': blk(g,-w/2,w/2,-d/2,d/2,zz-(2.5 if zz==0 else 0),zz+hh,mt,'slab' if mt=='granite' else mt)
            elif sh=='octa': prism(g,ring_(8,w/2,np.pi/8),zz,zz+hh,mt,mt); [prism(g,ring_(6,.13)+c,zz,zz+hh,mt,mt) for c in ring_(8,w*.56,np.pi/8)]
            else: # lotus seat: two rows of petals
                n=16; lathe(g,[(w*.36,zz),(w*.42,zz+hh*.5),(w*.42,zz+hh)],24,I['stone'])
                for r0,r1,z0,z1,up in((.40,.50,.0,.46,-1),(.41,.52,.98,.50,1)):
                    for i in range(n):
                        a=(i+(.5 if up>0 else 0))*2*np.pi/n; c=np.array([np.cos(a),np.sin(a),0]); t=np.array([-c[1],c[0],0]); q=np.linspace(-1,1,5); P_=[]
                        for v in(0,.35,.7,1.): wd=w*np.pi*.50/n*(1.02 if v<.5 else .86 if v<.9 else .10); r=w*(r1-(r1-r0)*(v if up<0 else v*.4)**2)+(0 if up>0 else 0); zq=zz+hh*(z1+(z0-z1)*v); P_.append(np.array([c*(r-.04*w*u*u)+t*wd*u+np.array([0,0,zq]) for u in q]))
                        grid(g,np.array(P_),I['stone'],flip=up<0)
            zz+=hh
        g.merge(body,T((0,0,zz),s=k)); out.append(S)
    P=[pt('daejwa',pedestal[-1][0]*.2,-pedestal[-1][1]/2,zz-pedestal[-1][2]*.4)] if kind in('buddha','gwaneum','seated') else [pt('jwadae',pedestal[-1][0]*.2,-pedestal[-1][1]/2,zz-pedestal[-1][2]*.4)]
    return out[0],out[1],P
# ------------------------------------------------------------------ towers
def lattice(g,r,z0,z1,n,step,mats,b=.2,c=.12):
    zs=np.arange(z0,z1+1e-6,step)
    for i,(a,e) in enumerate(zip(zs[:-1],zs[1:])):
        m=mats[int(i//2)%len(mats)]; A=ring_(n,r(a)); B=ring_(n,r(e))
        for j in range(n): k=(j+1)%n; bar(g,(*A[j],a),(*B[j],e),b,m,4); bar(g,(*A[j],a),(*B[k],e),c,m,3); bar(g,(*B[j],e),(*B[k],e),c,m,3)
def namsan():
    """236.7 m to the tip: concrete shaft, flared observation block, red and white broadcast mast"""
    S=H.Scene(); g=S.g('tower'); P=[]; lathe(g,[(9.4,-1),(9.4,6.5),(8.8,7)],30,I['facade_office'],smooth=False); lathe(g,[(8.8,7),(8.8,7.6)],30,I['white']); lathe(g,[(5.1,0),(4.9,40),(4.5,90),(4.35,118)],30,I['tower'])
    for i in range(6): a=i*np.pi/3; box(g,(np.cos(a)*4.72,np.sin(a)*4.72,62),(.5,.5,112),0,I['concrete'],T=np.eye(4))
    lathe(g,[(4.4,117),(6,119.5),(11.8,125.5),(14.4,128.5)],30,I['tower'])
    for z0,z1,r0,r1 in((128.5,132.4,14.4,14.8),(133.2,137,14.8,14.8),(137.8,141.5,14.7,14.4),(143,147.4,12.4,12.7),(148.2,152,12.7,12.4)): lathe(g,[(r0-.25,z0),(r1-.25,z1)],30,I['facade_glass'],smooth=False)
    for z,r,h in((128.3,14.7,.5),(132.4,15.1,.8),(137,15.1,.8),(141.5,14.9,1.5),(147.4,12.95,.8),(152,12.8,1.4)): lathe(g,[(r-1.2,z),(r,z+.1),(r,z+h-.1),(r-1.2,z+h)],30,I['white'])
    for i in range(24): a=i*np.pi/12; c,s=np.cos(a),np.sin(a); bar(g,(c*14.62,s*14.62,128.6),(c*14.62,s*14.62,141.6),.13,'white',4); bar(g,(c*12.6,s*12.6,143),(c*12.6,s*12.6,152),.12,'white',4)
    lathe(g,[(12.2,153.4),(8.2,155.6),(5.2,157.5),(5.2,160),(3.2,160.6)],30,I['tower']); lathe(g,[(3.3,160),(3.3,161)],14,I['metal']); r=lambda z:2.55-(z-161)*.034; lattice(g,r,161,213,4,3.25,('orangered','white'),.17,.09)
    for i,z in enumerate(np.arange(161,213,6.5)): lathe(g,[(.62,z),(.6,z+6.5)],8,I['orangered' if i%2==0 else 'white'])
    for z in(172,184,196): [box(g,(np.cos(a)*(r(z)+.5),np.sin(a)*(r(z)+.5),z),(1.1,1.1,2.2),0,I['white'],T=np.eye(4)) for a in np.arange(4)*np.pi/2+.78]
    for i,z in enumerate(np.arange(213,236,3.9)): q=.55-(z-213)*.017; lathe(g,[(q,z),(q-.05,z+3.9)],6,I['orangered' if i%2 else 'white'])
    return S,None,[pt('jeonmang',0,-14.8,135),pt('jeonpatap',0,-2.4,180)]
def lotte(w=68):
    """555 m: rounded square plan that narrows in a soft curve, one seam that opens at the crown"""
    S=H.Scene(); g=S.g('tower'); n=48; t=np.arange(n+1)/n*2*np.pi; e=2/5.2; ux=np.sign(np.cos(t))*np.abs(np.cos(t))**e; uy=np.sign(np.sin(t))*np.abs(np.sin(t))**e; Z=np.r_[np.linspace(0,494,40),np.linspace(500,555,10)]; half=lambda z:w/2*(1.0-.02*(z/555)-.42*(z/555)**2.1); P=np.stack([np.c_[ux*half(z),uy*half(z),np.full(n+1,z)] for z in Z]); s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P[0],axis=0),axis=1))]; UV=np.stack([np.c_[s,np.full(n+1,z)] for z in Z]); a=np.degrees(t)%90
    body=Z<=495; grid(g,P[body],I['facade_glass'],uv=UV[body],smooth=False,rnd=.12,flip=True); q=P[body][-1][:-1,:2]; prism(g,q*.97,470,496,'concrete')
    crown=np.nonzero(~body)[0]; crown=np.r_[crown[0]-1,crown]
    for lo,hi in((3,21),(27,45)): # two shells either side of the seam
        C=P[crown][:,lo:hi+1].copy(); C[:,:,2]=C[:,:,2]; edge=1-np.abs(np.linspace(-1,1,hi-lo+1))**3*.22; C[:,:,2]=495+(C[:,:,2]-495)*edge; grid(g,C,I['facade_glass'],uv=UV[crown][:,lo:hi+1],smooth=False,rnd=.12,flip=True); grid(g,C*[.965,.965,1],I['white'],smooth=False)
        for j in range(lo,hi+1,2): [bar(g,C[k,j-lo],C[k+1,j-lo],.28,'white',4) for k in range(len(C)-1)]
    for j in range(0,n,2): [bar(g,P[k,j]*[1.003,1.003,1],P[min(k+6,39),j]*[1.003,1.003,1],.22,'white',4) for k in range(0,39,6)]
    for z in(98,212,330,428,480): k=half(z); q=np.c_[ux,uy][:-1]*k*1.006; prism(g,q,z,z+3.4,'metal','metal')
    blk(g,-w*.62,w*.62,-w*.62,w*.62,-1,9,'facade_glass','roof_grey'); return S,None,[pt('jeonmang',0,-half(488),488)]
def lighthouse(h=17.,r=2.3,base=1.2):
    S=H.Scene(); g=S.g('tower'); lathe(g,[(r*2.2,0),(r*2.2,base)],8,I['stone'],smooth=False,rot=np.pi/8); z=h*.78; lathe(g,[(r,base),(r*.82,base+(z-base)*.5),(r*.72,z-.5),(r*1.12,z),(r*1.12,z+.3)],14,I['white']); lathe(g,[(r*.55,z+.3),(r*.55,z+.3+h*.11)],8,I['glass'],smooth=False); lathe(g,[(r*.7,z+.3+h*.11),(r*.62,z+.5+h*.13),(r*.12,z+h*.20),(.05,h+.6)],14,I['white'])
    for i in range(12): a=i*np.pi/6; c,s=np.cos(a)*r*1.08,np.sin(a)*r*1.08; bar(g,(c,s,z+.3),(c,s,z+1.35),.035,'white',4)
    for zz in(.85,1.35): lathe(g,[(r*1.1,z+zz-.04),(r*1.1,z+zz+.04)],14,I['white'],cap=False)
    window(g,np.eye(4),0,-r*.98,base,1.1,2.2,'dark','stone','arch'); [window(g,np.eye(4),0,-r*(.93-.05*k),base+3.6+3.4*k,.6,1.1,'glass','white','arch') for k in range(3)]; return S,None,[pt('deungnong',0,-r*.6,z+h*.09)]
# ------------------------------------------------------------------ gates and stone buildings
def dongnimmun():
    """granite arch, 14.28 m high, 11.48 m wide, 6.25 m deep"""
    S=H.Scene(); g=S.g('gate'); P=[]; w,h,d=11.48,14.28,6.25; o=arch(4.3,8.6,n=15); q=np.r_[[(-w/2+.5,0)],o[:1],o[2:][::-1],o[1:2],[(w/2-.5,0),(w/2-.5,h-2.4),(-w/2+.5,h-2.4)]]; extrude(g,q,d-.7,I['granite']); import place as PL; PL.metric(g)
    for s in(-1,1):
        blk(g,*(sorted((s*w/2,s*(w/2-2.9)))),-d/2,d/2,0,1.25,'granite','stone')
        for y in(-1,1): blk(g,*(sorted((s*w/2,s*(w/2-1.25)))),*(sorted((y*d/2,y*(d/2-.9)))),1.25,h-2.6,'granite')
    for z,e,t in((8.95,.22,.34),(h-2.6,.42,.42),(h-2.18,.25,.3),(h-.42,.18,.42)): blk(g,-w/2-e+.1,w/2+e-.1,-d/2-e+.1,d/2+e-.1,z,z+t,'stone','stone')
    blk(g,-w/2+.25,w/2-.25,-d/2+.25,d/2-.25,h-1.9,h-.4,'granite','stone')
    for y in(-1,1):
        t=np.linspace(0,np.pi,16); I0,O=2.15,2.75
        for a,b in zip(t[:-1],t[1:]): m=np.array([(np.cos(a)*I0,6.45+np.sin(a)*I0),(np.cos(a)*O,6.45+np.sin(a)*O),(np.cos(b)*O,6.45+np.sin(b)*O),(np.cos(b)*I0,6.45+np.sin(b)*I0)]); extrude(g,m,.2,I['stone'],T=T((0,y*(d/2-.36),0)))
        box(g,(0,y*(d/2-.3),9.25),(.85,.36,1.1),0,I['stone']); box(g,(0,y*(d/2-.05),10.55),(4.4,.14,1.25),0,I['stone']); [box(g,(x,y*(d/2+.03),10.55),(.62,.05,.82),0,I['signbg']) for x in(-1.35,0,1.35)]
        for i in range(9): box(g,(-w/2+.9+i*(w-1.8)/8,y*(d/2-.2),h-1.15),(.5,.2,.8),0,I['stone'])
    return S,None,[pt('hongye',1.7,-d/2,8.2),pt('pyeonaek',0,-d/2-.1,10.55),pt('yeojang',-w*.3,-d/2,h-1.1)]
def yeongeunmun():
    S=H.Scene(); g=S.g('gate')
    for s in(-1,1): box(g,(s*2.4,0,.2),(1.7,1.7,.4),0,I['stone']); box(g,(s*2.4,0,.75),(1.35,1.35,.75),0,I['granite']); lathe(g,[(.58,1.1),(.44,2.0),(.42,3.8),(.46,4.0)],8,I['granite'],c=(s*2.4,0,0),rot=np.pi/8,smooth=False)
    return S,None,[pt('juchu',2.4,-.7,.8)]
def order(g,x,y,z,h,r,mat='granite',W=np.eye(4),flute=True):
    """classical column with an Ionic capital"""
    m=M(); box(m,(0,0,.12),(r*2.9,r*2.9,.24),0,I[mat]); lathe(m,[(r*1.35,.24),(r*1.35,.4),(r*1.1,.46),(r,.6),(r*.96,h*.4),(r*.84,h-.75),(r*.95,h-.68)],14,I[mat]); box(m,(0,0,h-.14),(r*2.5,r*2.3,.28),0,I[mat])
    for s in(-1,1): lathe(m,[(r*.42,-r*1.1),(r*.42,r*1.1)],8,I[mat]); k=m.v[-1]; m.v[-1]=np.c_[k[:,0]+s*r*1.0,k[:,2],k[:,1]+h-.5]; m.f[-10:]=[f[::-1] for f in m.f[-10:]]; m.uv[-10:]=[u[::-1] for u in m.uv[-10:]]
    g.merge(m,W@T((x,y,z)))
def classical(w,d,h,nx,base=3.2,portico=0,ped=True,mat='granite',ny=5,porch=3.2,balus=True,recess=3.2,sides=True):
    """neoclassical block: rusticated basement, colonnade in front of a recessed wall, entablature, balustrade, pediment"""
    S=H.Scene(); g=S.g('hall'); P=[]; H1=h-base-2.2; blk(g,-w/2,w/2,-d/2,d/2,-.5,base,mat,'slab'); blk(g,-w/2-.2,w/2+.2,-d/2-.2,d/2+.2,base-.3,base,'stone','slab'); fy=-d/2+recess; sx=recess if sides else .3; blk(g,-w/2+sx,w/2-sx,fy,d/2-.3,base,base+H1,mat); r=min(.52,H1/18)
    X=np.linspace(-w/2+r*1.6,w/2-r*1.6,nx+1)
    for x in X: order(g,x,-d/2+r*1.6,base,H1,r,mat)
    if sides:
        for s in(-1,1): [order(g,s*(w/2-r*1.6),y,base,H1,r,mat) for y in np.linspace(-d/2+r*1.6,d/2-r*1.6,ny+1)[1:]]
    for z,e,t in((base+H1,0,.75),(base+H1+.75,.12,.55),(base+H1+1.3,.55,.35)): blk(g,-w/2-e,w/2+e,-d/2-e,d/2+e,z,z+t,'stone' if e else mat,'roof_grey' if t==.35 else 'stone')
    fl=max(1,int(round(H1/4.6)))
    for k in range(fl):
        zz=base+.5+k*H1/fl; hh=H1/fl-1.5
        for x in (X[:-1]+X[1:])/2: window(g,np.eye(4),x,fy-.02,zz,min(1.5,(X[1]-X[0])*.42),hh,'glass','white','rect',.2,1)
        for s in(-1,1):
            for y in np.linspace(fy,d/2-.3,ny+1)[:-1]+(d/2-fy)/ny/2: window(g,frame((s*(w/2-sx+.02),y,0),(0,s,0),(-s,0,0),(0,0,1)),0,0,zz,1.2,hh,'glass','white','rect',.2,1)
    for x in (X[:-1]+X[1:])/2: window(g,np.eye(4),x,-d/2-.02,.8,1.2,base-1.6,'glass','stone','rect',.16,1)
    zt=base+H1+1.65
    if balus:
        for y0 in(-d/2,d/2): blk(g,-w/2,w/2,y0-.15,y0+.15,zt,zt+.2,'stone'); blk(g,-w/2,w/2,y0-.17,y0+.17,zt+.85,zt+1.05,'stone'); [box(g,(x,y0,zt+.52),(.16,.16,.7),0,I['stone']) for x in np.arange(-w/2+.3,w/2,.55)]
        for x0 in(-w/2,w/2): blk(g,x0-.15,x0+.15,-d/2,d/2,zt,zt+.2,'stone'); blk(g,x0-.17,x0+.17,-d/2,d/2,zt+.85,zt+1.05,'stone'); [box(g,(x0,y,zt+.52),(.16,.16,.7),0,I['stone']) for y in np.arange(-d/2+.3,d/2,.55)]
    if portico:
        pw=portico; pd=porch; blk(g,-pw/2,pw/2,-d/2-pd,-d/2,-.5,base,mat,'slab'); n=6 if pw>13 else 4
        for x in np.linspace(-pw/2+r*1.7,pw/2-r*1.7,n): order(g,x,-d/2-pd+r*1.8,base,H1,r*1.06,mat)
        for z,e,t in((base+H1,0,.75),(base+H1+.75,.12,.55),(base+H1+1.3,.45,.35)): blk(g,-pw/2-e,pw/2+e,-d/2-pd-e,-d/2+.5,z,z+t,'stone' if e else mat)
        if ped:
            q=np.array([(-pw/2-.6,zt),(pw/2+.6,zt),(0,zt+pw*.17)]); extrude(g,q*[1,1],pd*.9+recess,I[mat],T=T((0,-d/2-pd/2+recess/2,0))); q2=np.array([(-pw/2-1.0,zt),(-pw/2-1.,zt+.35),(0,zt+pw*.17+.75),(pw/2+1.,zt+.35),(pw/2+1.,zt),(0,zt+pw*.17+.2)]); extrude(g,q2,pd+recess+.8,I['stone'],T=T((0,-d/2-pd/2+recess/2-.2,0))); P.append(pt('pediment',0,-d/2-pd-.5,zt+pw*.08))
        m=max(4,int(base/.17))
        for i in range(m): z=base*(1-(i+1)/(m+1)); box(g,(0,-d/2-pd-.18-.34*i,z/2-.2),(pw*.86,.36,z+.4),0,I['stone'])
        for s in(-1,1): blk(g,*sorted((s*pw*.43,s*pw*.5)),-d/2-pd-.34*m-.3,-d/2-pd,-.5,base*.55,mat,'stone')
        P.append(pt('ionic',pw/2-r*1.7-.4*0,-d/2-pd+.4,base+H1-.5)); 
    P.append(pt('yeolju',X[1],-d/2,base+H1*.5)); return S,None,P
def church(w,l,h,tower,spire,wall='brickred',trim='brickwall',roof='copper',pointed=True,aisle=None,transept=0,turrets=0,dome=False,tw=8.):
    """nave along y with the tower in front, aisles, buttresses, polygonal apse"""
    S=H.Scene(); g=S.g('church'); P=[]; y0,y1=-l/2,l/2; aw=aisle if aisle is not None else w*.24; nw=w-2*aw; k='pointed' if pointed else 'arch'; ha=h*.52; R90=frame((0,0,0),(0,1,0),(-1,0,0),(0,0,1)); rise=nw*(.62 if pointed else .42)
    blk(g,-w/2-.25,w/2+.25,y0-.2,y1,-.5,.7,'stone','stone'); blk(g,-nw/2,nw/2,y0+tw*.5,y1-nw*.35,0,h,wall); pitched(g,l-tw*.5-nw*.35,nw,h,rise,roof,.5,W=frame((0,(y0+tw*.5+y1-nw*.35)/2,0),(0,1,0),(-1,0,0),(0,0,1)),wall=wall); nb=max(4,int(round((l-tw)/4.4))); Y=np.linspace(y0+tw*.55,y1-nw*.4,nb+1)
    for s in(-1,1):
        blk(g,*sorted((s*nw/2,s*w/2)),y0+tw*.55,y1-nw*.4,0,ha,wall); a,b=s*nw/2,s*(w/2+.4); V=np.array([(b,Y[0]-.2,ha-.15),(b,Y[-1]+.2,ha-.15),(a,Y[-1]+.2,ha+aw*.42),(a,Y[0]-.2,ha+aw*.42)]); g.add(V if s>0 else V[::-1],[[0,1,2,3]],None,I[roof],.5)
        for i,y in enumerate(Y):
            blk(g,*sorted((s*w/2,s*(w/2+.75))),y-.36,y+.36,0,ha*.86,wall,'stone')
            if i<nb: W=frame((s*(w/2+.02),(Y[i]+Y[i+1])/2,0),(0,s,0),(-s,0,0),(0,0,1)); window(g,W,0,0,ha*.26,1.25,ha*.56,'glass',trim,k,.24,1); W=frame((s*(nw/2+.02),(Y[i]+Y[i+1])/2,0),(0,s,0),(-s,0,0),(0,0,1)); window(g,W,0,0,ha+aw*.42+.35,1.1,max(1.2,h-ha-aw*.42-.9),'glass',trim,k,.2,1)
        blk(g,*sorted((s*(nw/2-.1),s*(nw/2+.25))),Y[0],Y[-1],h-.55,h,trim,'stone')
    if transept:
        blk(g,-transept/2,transept/2,y1-nw*1.5,y1-nw*.6,0,h*.96,wall); pitched(g,transept,nw*.9,h*.96,rise*.9,roof,.4,W=T((0,y1-nw*1.05,0)),wall=wall); [window(g,frame((s*(transept/2+.02),y1-nw*1.05,0),(0,s,0),(-s,0,0),(0,0,1)),0,0,h*.28,2.6,h*.62,'glass',trim,k,.3,2) for s in(-1,1)]
    q=ring_(8,nw/2/np.cos(np.pi/8),np.pi/8)+[0,y1-nw*.42]; prism(g,q[q[:,1]>y1-nw*.6] if 0 else q,0,h*.94,wall); lathe(g,[(nw*.56,h*.94),(.1,h*.94+rise*.9)],8,I[roof],c=(0,y1-nw*.42,0),rot=np.pi/8,smooth=False); [window(g,frame((np.cos(a)*(nw/2+.02),y1-nw*.42+np.sin(a)*(nw/2+.02),0),(-np.sin(a),np.cos(a),0),(-np.cos(a),-np.sin(a),0),(0,0,1)),0,0,h*.3,1.3,h*.5,'glass',trim,k,.22,1) for a in(0,np.pi/4,np.pi/2,3*np.pi/4,np.pi)]
    # tower
    t2=tw/2; cy=y0+t2; blk(g,-t2,t2,y0,y0+tw,0,tower,wall,'stone')
    for sx in(-1,1):
        for sy in(-1,1): blk(g,*sorted((sx*(t2-.5),sx*(t2+.45))),*sorted((cy+sy*(t2-.5),cy+sy*(t2+.45))),0,tower*.93,wall,'stone')
    lv=(0,tower*.36,tower*.62,tower*.97)
    for z in lv[1:]: blk(g,-t2-.55,t2+.55,cy-t2-.55,cy+t2+.55,z-.35,z,trim,'stone')
    window(g,np.eye(4),0,y0-.1,.2,tw*.34,tower*.22,'plank','stone',k,.5); window(g,np.eye(4),0,y0-.06,tower*.40,tw*.36,tower*.17,'glass','stone',k,.35,2)
    for a in range(4): W=T((0,cy,0),rz=a*np.pi/2); [window(g,W,x*tw*.2,-t2-.05,tower*.66,tw*.22,tower*.24,'dark',trim,k,.22) for x in(-1,1)]
    P+=[pt('jongtap',0,y0-.3,tower*.8),pt('beopbyeok',w/2+.8,Y[2],ha*.5,(1,0,0)),pt('arch',0,y0-.3,tower*.2)]
    if dome:
        lathe(g,[(tw*.47,tower),(tw*.47,tower+2.6)],12,I[wall],c=(0,cy,0),smooth=False); [window(g,T((0,cy,0),rz=a*np.pi/6)@T((0,-tw*.47,0)),0,0,tower+.5,.8,1.7,'dark',trim,'arch',.15) for a in range(12)]; t=np.linspace(0,np.pi/2,8); lathe(g,[(tw*.52*np.cos(a)**.9,tower+2.6+np.sin(a)*spire*.62) for a in t[:-1]]+[(.35,tower+2.6+spire*.62),(.3,tower+spire*.8),(.55,tower+spire*.84),(.05,tower+spire)],12,I[roof],c=(0,cy,0))
    else:
        lathe(g,[(tw*.50,tower),(tw*.30,tower+spire*.22),(.05,tower+spire)],8,I[roof],c=(0,cy,0),rot=np.pi/8,smooth=False)
        for sx in(-1,1):
            for sy in(-1,1): lathe(g,[(.62,tower),(.62,tower+1.6),(.75,tower+1.7),(.02,tower+5.4)],8,I[trim],c=(sx*t2,cy+sy*t2,0),rot=np.pi/8,smooth=False)
        P.append(pt('cheomtap',0,cy-tw*.24,tower+spire*.45))
    bar(g,(0,cy,tower+spire-.2),(0,cy,tower+spire+2.),.09,'blackmetal',4); bar(g,(-.6,cy,tower+spire+1.3),(.6,cy,tower+spire+1.3),.09,'blackmetal',4)
    for s in((-1,1) if turrets else ()):
        x=s*(tw/2+turrets/2+.3); lathe(g,[(turrets/2,0),(turrets/2,tower*.74)],8,I[wall],c=(x,cy+.6,0),rot=np.pi/8,smooth=False); t=np.linspace(0,np.pi/2,6); lathe(g,[(turrets*.56*np.cos(a),tower*.74+np.sin(a)*turrets*.75) for a in t[:-1]]+[(.05,tower*.74+turrets*1.25)],10,I[roof],c=(x,cy+.6,0)); [window(g,T((x,cy+.6,0),rz=a*np.pi/4)@T((0,-turrets/2,0)),0,0,tower*.52,.7,2.6,'dark',trim,'arch',.14) for a in range(8)]
    return S,None,P
def brickhall(w,d,h,rise=None,wall='brickred',roof='tile',bay=3.4,kind='arch',ww=1.1,wh=1.5,rows=1):
    """long gabled brick block with buttresses"""
    S=H.Scene(); g=S.g('hall'); blk(g,-w/2,w/2,-d/2,d/2,-.6,h,wall); blk(g,-w/2-.12,w/2+.12,-d/2-.12,d/2+.12,-.6,.5,'granite','stone'); pitched(g,w,d,h,rise or d*.26,roof,.45,wall=wall); n=max(1,int(round(w/bay))); X=np.linspace(-w/2,w/2,n+1)
    for s in(-1,1):
        W=T(rz=0 if s<0 else np.pi)
        for x in X[1:-1]: box(g,(x,-d/2-.12,h*.46),(.42,.26,h*.92),0,I[wall],T=W)
        for r in range(rows): [window(g,W,x,-d/2-.02,h*(r+.42)/rows if rows>1 else h*.45,ww,wh,'glass','granite',kind,.12,2) for x in (X[:-1]+X[1:])/2]
        W=frame((s*w/2,0,0),(0,s,0),(-s,0,0),(0,0,1)); window(g,W,0,-.02,.1,1.9,2.7,'plank','granite','arch',.24); window(g,W,0,-.02,h+.3,1.1,1.5,'glass','granite','arch',.18)
    return S,None,[]
def watch(h=10.,r=1.9):
    S=H.Scene(); g=S.g('hall'); lathe(g,[(r,0),(r,h*.68)],8,I['brickred'],smooth=False,rot=np.pi/8); lathe(g,[(r*1.25,h*.68),(r*1.25,h*.72)],8,I['stone'],smooth=False,rot=np.pi/8); lathe(g,[(r*1.05,h*.72),(r*1.05,h*.9)],8,I['facade_glass'],smooth=False,rot=np.pi/8); lathe(g,[(r*1.5,h*.9),(.05,h*1.08)],8,I['tile'],smooth=False,rot=np.pi/8); return S,None,[]
# ------------------------------------------------------------------ contemporary buildings
def grotto(r=3.55,h=7.9,buddha=3.35,rx=9.4,ry=8.8,top=9.6,reach=7.2,gate=1.72):
    """domed stone chamber under a grass mound, entered through a short passage (toward -y): the main image on its lotus seat, slabs round the wall, niches above them, a dome tied with projecting stones, a lotus halo behind the head"""
    fr,ne,_=figure('seated',buddha,'stone',[[3.5,3.5,.42,'granite','lotus'],[2.3,2.3,.50,'granite','octa'],[2.9,2.9,.62,'granite','lotus']],16000); out=[]; seat=1.54
    for S in(fr,ne):
        g=S.g('cave'); a0=np.arcsin(gate/r); A=np.linspace(-np.pi/2+a0,1.5*np.pi-a0,31); arc=lambda R,z:np.c_[np.cos(A)*R,np.sin(A)*R,np.full(len(A),z)]; st=I['granite']
        for z0,z1,R in((0,.95,r-.10),(.95,3.55,r),(3.55,3.8,r-.14),(3.8,5.3,r+.05)):
            for i in range(0,30,2): grid(g,np.stack([arc(R,z0)[i:i+3],arc(R,z1)[i:i+3]]),st,smooth=False,rnd=rng.random(),flip=False)
        for z,R0,R1 in((.95,r-.10,r),(3.55,r-.14,r),(3.8,r+.05,r-.14)): grid(g,np.stack([arc(R0,z),arc(R1,z)]),st,smooth=False,flip=z<1)
        full_=np.linspace(-np.pi/2,1.5*np.pi,33); D=np.linspace(0,1,7); dome=[np.c_[np.cos(full_)*(r+.05)*np.cos(t*np.pi/2*.93),np.sin(full_)*(r+.05)*np.cos(t*np.pi/2*.93),np.full(33,5.3+(h-5.3)*np.sin(t*np.pi/2*.93)/np.sin(np.pi/2*.93))] for t in D]
        for k in range(6):
            for i in range(0,32,2): grid(g,np.stack([dome[k][i:i+3],dome[k+1][i:i+3]]),st,smooth=False,rnd=rng.random())
            if k in(1,2,3):
                for i in range(0,32,3): c=dome[k+1][i]; w=M(); plain_box(w,(0,0,0),(.34,.62,.30),st,rng.random(),0,frame(c*[.965,.965,1],(-np.sin(full_[i]),np.cos(full_[i]),0),(np.cos(full_[i]),np.sin(full_[i]),0),(0,0,1))); g.merge(w)
        m=M(); lathe(m,[(1.12,0),(1.12,.10),(.80,.13),(.76,.08),(.0,.09)],24,st); q=T((0,r-.12,seat+buddha*.86),rx=np.pi/2); g.merge(m,q)
        for i in range(16): t=i*np.pi/8; n=M(); lathe(n,[(.17,0),(.13,.05),(.0,.07)],7,st); g.merge(n,q@T((np.cos(t)*.97,np.sin(t)*.97,.10),rz=t,s=(1,.8,1)))
        m=M(); lathe(m,[(.0,-.10),(.75,-.06),(.95,.06),(.95,.3)],16,st); g.merge(m,T((0,0,h-.02)))
        for q_ in(-1,1): blk(g,min(q_*gate,q_*(gate+.5)),max(q_*gate,q_*(gate+.5)),-reach,-np.sqrt(r*r-gate*gate)+.12,-.6,4.35,'granite','slab'); octagon_(g,q_*(gate-.32),-r+.35,3.85,st)
        blk(g,-gate-.5,gate+.5,-reach,-np.sqrt(r*r-gate*gate)+.3,4.35,4.8,'granite','slab'); blk(g,-gate,gate,-r+.02,-r+.68,3.85,4.35,'granite','slab'); prism(g,np.r_[ring_(24,r+.2)],-.6,.0,'granite','slab'); blk(g,-gate,gate,-reach,-r+.3,-.6,.0,'granite','slab')
        a=np.linspace(0,2*np.pi,49); Pz=[np.c_[np.cos(a)*rx*u,np.sin(a)*ry*u,np.full(49,-.8+(top+.8)*max(0.,1-min(u,1)**2.05)**.92-(3.4 if u>1.1 else 0))] for u in np.r_[1.3,np.linspace(1.04,0,15)]]; V=np.array(Pz); n=49; F=[]
        for i in range(len(V)-1):
            for j in range(n-1):
                c=(V[i,j]+V[i+1,j]+V[i,j+1]+V[i+1,j+1])/4
                if not(c[1]<-r*.7 and abs(c[0])<gate+.45 and c[2]<4.6): F.append([i*n+j,i*n+j+1,(i+1)*n+j+1,(i+1)*n+j])
        S.g('mound').add(V.reshape(-1,3),F,None,I['lawn'],.5,True); out.append(S)
    P=[pt('bonjonbul',.25,-.75,seat+buddha*.52),pt('daejwa',.4,-1.35,seat-.3),pt('gwangbae',.9,r-.3,seat+buddha*.86+.6),pt('bongto',2.6,-ry*.62,5.6)]
    return out[0],out[1],P
def octagon_(g,x,y,h,mat):
    """eight-sided stone pillar with a lotus band at mid height"""
    m=M(); lathe(m,[(.44,0),(.44,.22),(.27,.30),(.27,h*.44),(.36,h*.47),(.36,h*.53),(.27,h*.56),(.27,h-.22),(.42,h-.08),(.42,h)],8,mat,rot=np.pi/8,smooth=False); g.merge(m,T((x,y,0)))
def field(ring,cell,f,mat,bottom=0.,rnd=.3,under=None):
    """height field over an outline: f(distance to the edge / largest distance, x, y) -> z"""
    q=np.asarray(ring,np.float32); lo=q.min(0)-cell*2; n=np.ceil((q.max(0)-lo)/cell).astype(int)+3; m=np.zeros((n[1],n[0]),np.uint8); cv2.fillPoly(m,[np.round((q-lo)/cell*16).astype(np.int32)],1,cv2.LINE_8,4); D=distance_transform_edt(m)*cell; t=D/D.max(); X,Y=np.meshgrid(lo[0]+np.arange(n[0])*cell,lo[1]+np.arange(n[1])*cell); Z=f(t,X,Y,D); g=M(); ix=np.full(m.shape,-1); k=D>0; e=cv2.dilate(k.astype(np.uint8),np.ones((3,3),np.uint8))>0; ix[e]=np.arange(e.sum()); V=np.c_[X[e],Y[e],np.where(k,Z,bottom)[e]]; F=[]; o=~k[e]; A_=q.astype(float); B_=np.roll(A_,-1,0); d=B_-A_; pp=V[o][:,None,:2]; t_=np.clip(((pp-A_)*d).sum(2)/np.maximum((d*d).sum(1),1e-9),0,1); c_=A_+d*t_[...,None]; j_=np.argmin(((pp-c_)**2).sum(2),1); V[o,:2]=c_[np.arange(len(j_)),j_]
    for j,i in zip(*np.nonzero(k[:-1,:-1]|k[1:,1:]|k[:-1,1:]|k[1:,:-1])):
        a=[ix[j,i],ix[j,i+1],ix[j+1,i+1],ix[j+1,i]]
        if min(a)>=0: F.append(a)
    g.add(V,F,None,I[mat],rnd,True); return g
def ddp(ring,h=29.):
    """one continuous aluminium skin: rounded edges, a slow swell along the length"""
    S=H.Scene(); q=np.asarray(ring); L=np.abs(q).max(); f=lambda t,X,Y,D:h*(.46+.30*np.sin(X/L*2.3+.6)*np.cos(Y/L*1.7-.3)+.30*np.clip(t*1.3,0,1))*(1-(1-np.clip(D/15,0,1))**2.4)**.5+.4; S.m['skin']=field(q,2.4,f,'panel',rnd=.62); return S,None,[pt('alu',*(q[np.argmin(q[:,1])]*[.92,.9]),6)]
def lens(ring,h,mat='facade_glass',ribs=True):
    S=H.Scene(); q=np.asarray(ring); g=S.g('b'); prism(g,q*1.06,-1.5,1.2,'concrete','slab'); f=lambda t,X,Y,D:1.2+h*(1-(1-np.clip(t*1.15,0,1))**2.2)**.5; b=field(q,1.6,f,'pane',1.2); S.m['skin']=b
    if ribs:
        c=q.mean(0)
        for i in range(0,len(q),max(1,len(q)//26)): a=q[i]; t=np.linspace(0,.8,7); p=np.c_[a+(c-a)*t[:,None],1.25+h*(1-(1-np.clip(t*1.15,0,1))**2.2)**.5+.12]; sweep(g,np.array([(-.14,-.1),(.14,-.1),(.14,.1),(-.14,.1)]),p,I['white'])
    return S,None,[]
def tribowl():
    """three inverted cones standing in a pool"""
    S=H.Scene(); g=S.g('b')
    for i,(x,y) in enumerate(ring_(3,10.2,np.pi/2)): lathe(g,[(3.0,0),(3.6,2.2),(6.2,7),(9.6,13),(11.6,18.4),(11.8,20.2),(11.2,20.2),(10.6,18.8)],30,I['facade_office' if 0 else 'metal'],c=(x,y,0),smooth=False)
    prism(g,ring_(3,13,np.pi/2),17.6,18.9,'metal'); [bar(g,(np.cos(a)*24,np.sin(a)*24,.2),(np.cos(a)*11,np.sin(a)*11,5.),.35,'metal',6) for a in(-.6,)]; return S,None,[]
def glasshouse(r=48.,h=28.):
    """round glasshouse whose roof dips in the middle, on a fan of white steel"""
    S=H.Scene(); g=S.g('b'); lathe(g,[(r,-.5),(r,2.2)],36,I['granite'],smooth=False); n=14; th=np.arange(n*4+1)/(n*4)*2*np.pi; rim=h*(1+.10*np.cos(th*3+.4)); A=np.stack([np.c_[np.cos(th)*r*k,np.sin(th)*r*k,z*rim/h] for k,z in((.965,2.2),(1.0,h*.6),(1.06,h))]); grid(g,A,I['pane'],smooth=False,flip=True); R=[1.06,.86,.66,.46,.26,.06]; B=np.stack([np.c_[np.cos(th)*r*k,np.sin(th)*r*k,rim*(1-.36*(1-(k/1.06)**1.6))] for k in R]); grid(g,B,I['white'],smooth=True); grid(g,B-[0,0,1.2],I['pane'],smooth=True,flip=True)
    for j in range(0,n*4,2): sweep(g,np.array([(-.16,-.3),(.16,-.3),(.16,.3),(-.16,.3)]),A[:,j],I['white']); sweep(g,np.array([(-.14,-.18),(.14,-.18),(.14,.18),(-.14,.18)]),B[:,j]+[0,0,.2],I['metal'])
    for k in range(1,6): b=B[k]+[0,0,.2]; sweep(g,np.array([(-.12,-.14),(.12,-.14),(.12,.14),(-.12,.14)]),b,I['metal'],cap=False)
    for zz in(.35,.7): p=A[0]*(1-zz)+A[2]*zz; sweep(g,np.array([(-.1,-.12),(.1,-.12),(.1,.12),(-.1,.12)]),p*[1.012,1.012,1],I['white'],cap=False)
    return S,None,[]
def vault(w,l,h,n=3):
    """row of glass barrel vaults"""
    S=H.Scene(); g=S.g('b'); t=np.linspace(0,np.pi,11); 
    for i in range(n):
        x=(i-(n-1)/2)*w; k=h*(1.25 if i==(n-1)//2 else 1); P_=np.stack([np.c_[np.full(11,0)+x-np.cos(t)*w*.49,np.full(11,y),1.2+np.sin(t)**.8*k] for y in np.linspace(-l/2,l/2,int(l/4)+1)]); grid(g,P_,I['glass'],smooth=False,flip=True); [sweep(g,np.array([(-.09,-.12),(.09,-.12),(.09,.12),(-.09,.12)]),q,I['white'],up=(0,1,0)) for q in P_]; blk(g,x-w*.49,x+w*.49,-l/2,l/2,-.5,1.2,'granite','lawn' if 'lawn' in I else 'soil')
        for s in(-1,1): q=P_[0 if s<0 else -1]; m=[(p[0],p[2]) for p in q]; extrude(g,np.array(m),.1,I['glass'],T=T((0,s*l/2,0)))
    return S,None,[]
def greenhouse(w=36.,d=14.,h=10.):
    """white timber and iron glasshouse with a raised middle"""
    S=H.Scene(); g=S.g('b')
    for x0,x1,dd,hh in((-w/2,w/2,d*.78,h*.55),(-w*.17,w*.17,d,h*.72)):
        blk(g,x0,x1,-dd/2,dd/2,-.4,.7,'brickred','stone'); blk(g,x0+.1,x1-.1,-dd/2+.1,dd/2-.1,.7,hh,'pane'); n=int((x1-x0)/1.25); X=np.linspace(x0,x1,n+1); m=int(dd/1.25); Y=np.linspace(-dd/2,dd/2,m+1); rise=dd*.30; z=hh
        for s in(-1,1):
            [box(g,(x,s*dd/2,(.7+hh)/2),(.13,.13,hh-.7),0,I['white']) for x in X]; [box(g,((x0+x1)/2,s*dd/2,zz),(x1-x0,.15,.13),0,I['white']) for zz in(.75,1.7,hh*.72,hh)]; xx=x0 if s<0 else x1; [box(g,(xx,y,(.7+hh)/2),(.13,.13,hh-.7),0,I['white']) for y in Y]; [box(g,(xx,0,zz),(.15,dd,.13),0,I['white']) for zz in(.75,1.7,hh*.72,hh)]; [bar(g,(x,s*(dd/2+.2),z-.05),(x,0,z+rise),.06,'white',4) for x in X]; extrude(g,np.array([(-dd/2,z),(dd/2,z),(0,z+rise)]),.08,I['pane'],T=frame((xx,0,0),(0,1,0),(-1,0,0),(0,0,1))); [bar(g,(xx,s*(dd/2+.2),z),(xx,0,z+rise),.10,'white',4)]
        pitched(g,x1-x0,dd,z,rise,'pane',.2)
        blk(g,x0,x1,-.5,.5,z+rise-.2,z+rise+.7,'white')
    window(g,np.eye(4),0,-d/2-.1,.1,2.2,3.2,'dark','white','arch',.2); return S,None,[]
def museum(w,d,h,gap=.12,drum=0,mat='granite'):
    """long stone museum with an open passage in the middle"""
    S=H.Scene(); g=S.g('b'); a=w*gap/2; blk(g,-w/2-6,w/2+6,-d/2-10,d/2+4,-1.5,1.6,'granite','slab')
    for s in(-1,1):
        x0,x1=sorted((s*a,s*w/2)); blk(g,x0,x1,-d/2,d/2,1.6,h,mat,'roof_grey'); n=int((x1-x0)/9)
        for i in range(n): x=x0+(x1-x0)*(i+.5)/n; box(g,(x,-d/2-.02,h*.5),(.5,.1,h*.78),0,I['dark'])
        for z in(h*.30,h*.62): blk(g,x0-.1,x1+.1,-d/2-.18,d/2+.18,z,z+.28,'stone')
        blk(g,x0+2,x1-2,-d/2-.12,-d/2+.3,2.2,h*.2,'facade_glass')
    blk(g,-a-2,a+2,-d/2-1,d/2+1,h*.84,h,mat,'roof_grey')
    for i in range(18): z=1.6+.34*i; box(g,(0,-d/2+2+i*.9,z/2+.2),(2*a*.94,.95,z),0,I['stone'])
    if drum: lathe(g,[(drum,1.6),(drum,h+3)],30,I[mat],c=(w*.27,-d/2,0),smooth=False); lathe(g,[(drum*.98,h+3),(drum*.7,h+7),(.2,h+9)],30,I['glass'],c=(w*.27,-d/2,0))
    return S,None,[]
def memorial(w,d,h,col=9,dome=True):
    """stone hall with a deep portico, colonnaded wings that embrace the forecourt and a shallow dome"""
    S=H.Scene(); g=S.g('b'); blk(g,-w/2-3,w/2+3,-d/2-6,d/2+3,-1,2.4,'granite','slab'); blk(g,-w/2,w/2,-d/2,d/2,2.4,h,'granite','roof_grey'); blk(g,-w*.24,w*.24,-d/2-9,d/2,h*.93,h*1.12,'granite','roof_grey'); [box(g,(x,-d/2-7.6,h*.47+1),(2.3,2.3,h*.93-2.4),0,I['granite']) for x in np.linspace(-w*.22,w*.22,8)]; blk(g,-w*.22,w*.22,-d/2-.2,-d/2,2.4,h*.86,'facade_glass')
    for s in(-1,1): [box(g,(s*x,-d/2-.6,h*.45+1.2),(1.3,1.2,h*.9-2.4),0,I['granite']) for x in np.arange(w*.27,w/2,5.2)]; [blk(g,*sorted((s*x,s*(x+3.4))),-d/2-.05,-d/2+.1,5,h*.8,'facade_glass') for x in np.arange(w*.28,w/2-3,5.2)]
    if dome: lathe(g,[(d*.28,h*1.12),(d*.28,h*1.24)],30,I['granite'],smooth=False); t=np.linspace(0,np.pi/2,7); lathe(g,[(d*.27*np.cos(a),h*1.24+np.sin(a)*d*.10) for a in t],30,I['copper'])
    for i in range(12): z=2.4*(1-(i+1)/13); box(g,(0,-d/2-9.2-.36*i,z/2-.3),(w*.46,.37,z+.6),0,I['stone'])
    return S,None,[pt('yeolju',w*.03,-d/2-8.8,h*.5)]
def peacegate():
    """62 x 37 m, 24 m high: four thin piers carry two wings; painted guardians under the eaves"""
    S=H.Scene(); g=S.g('gate'); n=17; u=np.linspace(-1,1,n); y=u*18.5; zt=14+9.3*u**2
    for s in(-1,1):
        q=np.r_[[(-18.5,0),(18.5,0)],np.c_[y,zt][::-1]]; extrude(g,q,3.2,I['granite'],T=frame((s*6.5,0,0),(0,1,0),(-1,0,0),(0,0,1))); a,b=np.full(n,4.9),19+12*u**2; lo=np.stack([np.c_[s*a,y,zt],np.c_[s*b,y,zt]]); hi=lo+[0,0,.9]; grid(g,hi,I['granite'],smooth=False,flip=s<0); grid(g,lo,I['white'],smooth=False,flip=s>0); grid(g,np.stack([lo[1],hi[1]]),I['granite'],flip=s<0)
        for x0,x1,m in((8.6,11.6,'orangered'),(11.8,14.,'blue'),(14.2,16.4,'capt' if 'capt' in I else 'green')): f=np.stack([np.c_[np.full(n,s*x0),y,zt-.05],np.c_[np.full(n,s*x1),y,zt-.05]]); grid(g,f,I[m],smooth=False,flip=s>0)
        for e in(0,-1): grid(g,np.stack([lo[:,e],hi[:,e]],1),I['granite'],flip=(s>0)==(e==0))
    blk(g,-5,5,-4.2,4.2,14.6,17,'granite'); return S,None,[]
def castle():
    """fairy-tale castle on an island: round towers with blue cones"""
    S=H.Scene(); g=S.g('b'); blk(g,-11,11,-6,6,0,9,'plaster','roof_grey'); blk(g,-6,6,-5,5,9,16,'plaster','roof_grey'); window(g,np.eye(4),0,-6.05,0,4,6,'dark','stone','pointed',.4)
    for x,y,r,h,c in((-11,-6,2.4,14,6.5),(11,-6,2.4,14,6.5),(-11,6,2.2,16,7),(11,6,2.2,16,7),(-6,-4,1.7,21,7),(6,-4,1.7,21,7),(0,1,2.7,30,11),(-3.4,3,1.3,25,6),(3.4,3,1.3,25,6)): lathe(g,[(r,0),(r,h),(r*1.22,h+.5),(r*1.22,h+1.5)],14,I['plaster'],c=(x,y,0)); lathe(g,[(r*1.42,h+1.5),(r*.6,h+1.5+c*.5),(.05,h+1.5+c)],14,I['navy'],c=(x,y,0)); [window(g,T((x,y,0),rz=a)@T((0,-r,0)),0,0,h-2.6,.6,1.5,'dark','stone','pointed',.1) for a in(-.7,0,.7,3.1)]
    [box(g,(x,-6,9.5),(.9,.5,1),0,I['plaster']) for x in np.arange(-10,10.5,1.8)]; return S,None,[]
def wheel(r=48,n=30):
    S=H.Scene(); g=S.g('b'); c=r+6
    for y in(-1.4,1.4):
        q=ring_(n,r)
        for a,b in zip(q,np.roll(q,-1,0)): bar(g,(a[0],y,c+a[1]),(b[0],y,c+b[1]),.3,'white',4); bar(g,(a[0]*.9,y,c+a[1]*.9),(b[0]*.9,y,c+b[1]*.9),.2,'white',4); bar(g,(0,y,c),(a[0],y,c+a[1]),.1,'white',3)
        for s in(-1,1): bar(g,(0,y*2.4,c),(s*r*.42,y*4.5,0),.7,'white',6)
    [box(g,(a[0]*1.03,0,c+a[1]*1.03-1.4),(2.2,2.2,2.4),0,I['orangered' if i%3==0 else 'navy' if i%3==1 else 'goldleaf']) for i,a in enumerate(ring_(n,r))]; return S,None,[]
# ------------------------------------------------------------------ smaller pieces
def beacon():
    S=H.Scene(); g=S.g('b'); blk(g,-13,13,-3.4,3.4,-.6,1.5,'granite','slab')
    for i in range(5): lathe(g,[(1.9,1.5),(1.75,3.0),(1.2,4.6),(.85,5.4),(.95,5.5),(.62,5.5),(.6,5.0)],14,I['stone'],c=((i-2)*5.1,0,0)); window(g,np.eye(4),(i-2)*5.1,-1.86,1.5,.8,1.0,'dark','stone','arch',.12)
    return S,None,[pt('yeondu',5.1,-1.6,3.4)]
def paifang(w=17.,h=11.):
    S=H.Scene(); g=S.g('gate'); X=(-w/2,-w*.22,w*.22,w/2)
    for x in X: blk(g,x-.7,x+.7,-1,1,0,1.3,'granite','stone'); lathe(g,[(.42,1.3),(.4,h*.72)],14,I['orangered'],c=(x,0,0))
    for a,b,z in((X[0],X[1],h*.52),(X[1],X[2],h*.64),(X[2],X[3],h*.52)):
        c=(a+b)/2; l=b-a; box(g,(c,0,z),(l,.5,.6),0,I['greendk']); box(g,(c,0,z+.75),(l*.96,.3,.9),0,I['navy']); box(g,(c,-.2,z+.75),(l*.5,.1,.62),0,I['goldleaf']); box(g,(c,0,z+1.45),(l,.5,.45),0,I['orangered']); [box(g,(c-l/2+l*(i+.5)/7,0,z+1.85),(.4,1.3,.35),0,I['green' if i%2 else 'goldleaf']) for i in range(7)]; pitched(g,l+1.1,2.6,z+2.1,.9,'tilecb',.5,W=T((c,0,0))); n=9; u=np.linspace(-1,1,n); sweep(g,np.array([(-.16,-.1),(.16,-.1),(.12,.24),(-.12,.24)]),np.c_[c+u*(l+1.5)/2,0*u,z+3.0+.7*np.abs(u)**3],I['goldleaf'])
    return S,None,[]
def umjip(r=2.9,h=3.1,seed=0):
    S=H.Scene(); g=S.g('b'); lathe(g,[(r*1.05,-.1),(r,.12),(r*.72,h*.36),(r*.4,h*.7),(.18,h),(.05,h+.12)],14,I['thatch']); q=np.array([(-.75,0),(.75,0),(0,1.75)]); extrude(g,q,1.7,I['thatch'],T=T((0,-r*.92,0))); extrude(g,q*[.62,.72],1.74,I['dark'],T=T((0,-r*.93,0))); [bar(g,(np.cos(a)*.5,np.sin(a)*.5,h-.5),(-np.cos(a)*.35,-np.sin(a)*.35,h+.5),.05,'pine',4) for a in(.3,1.4,2.5)]; return S,None,[pt('umjip',.2,-r*.6,h*.55)]
def pine_clump(g,p,s,turn,seed=0):
    """a small wind-bent pine that holds on to rock"""
    from land import trees_lib
    if not hasattr(pine_clump,'m'): q=H.Scene(); trees_lib(q); pine_clump.m=q.lib['tree3'][1]
    g.merge(pine_clump.m,T(p,rz=turn,s=(s*1.25,s*1.25,s)))
def rocks(peaks,mat='cliff',seed=1,green=True):
    """sea or river stacks: broken cones with vertical joints, ledges and a ragged top. peaks=[(x,y,radius,height,stretch,turn)]"""
    S=H.Scene(); g=S.g('b'); r=np.random.default_rng(seed)
    for x,y,rad,h,st,tu in peaks:
        n=int(np.clip(rad*9,60,130)); k=int(np.clip(h*2.2,18,40)); a=np.arange(n+1)/n*2*np.pi; W=lambda q:gaussian_filter(r.normal(size=(k,n)),q,mode=('nearest','wrap')); f=lambda q:(lambda v:v/v.std())(W(q)); big=f((k*.22,n*.045)); mid=f((k*.09,n*.018)); fine=f((1.1,.9)); joint=np.round(f((k*.5,1.6))*1.4)/1.4; u=np.linspace(0,1,k)[:,None]; ledge=(np.floor(u*7+big*.35)/7+.08-u)
        q=(1-u**2.1)**.55; R=rad*np.maximum(.03,q*(1+.15*big+.07*mid-.05*np.abs(joint)+.02*fine)+.30*ledge*q); top=1+(.16*np.sin(a[:-1]*2+seed)+.12*big[-1])*np.sin(np.pi*u)**.7; Z=-3+(h*top+3)*u**.80+mid*rad*.05*u; R=np.c_[R,R[:,:1]]; Z=np.c_[Z,Z[:,:1]]; c,s=np.cos(tu),np.sin(tu); X=R*np.cos(a)*st; Y=R*np.sin(a)/st; P_=np.stack([x+X*c-Y*s,y+X*s+Y*c,Z],2); grid(g,P_,I[mat],smooth=False,flip=True)
        if green:
            for _ in range(int(9*min(3.,rad/6))): i=r.integers(int(k*.55),k-1); j=r.integers(0,n); pine_clump(g,P_[i,j]-[0,0,.25],r.uniform(.14,.30),r.random()*6)
    return S,None,[]
def fall(w=12.,h=22.,cliff=70.,pool=16.,seed=2,twin=False):
    """waterfall over a columnar basalt cliff. The ground around it is raised to the top of the rock by Relief.cliff"""
    S=H.Scene(); g=S.g('b'); r=np.random.default_rng(seed); n,k=int(cliff*2.6),26; u=np.linspace(-1,1,n); X=u*cliff/2; v=np.linspace(0,1,k)[:,None]; col=np.repeat(r.normal(size=n//3+1),3)[:n]; cut=np.clip(np.floor(gaussian_filter(r.normal(size=(k,n)),(5,2.2))*24)/2.2,-1.4,1.4); cut=np.take(cut,np.minimum(np.arange(n)//3*3,n-1),1); lay=gaussian_filter(r.normal(size=n),7); lay=lay/lay.std()*1.5; end=1-.42*np.clip((np.abs(u)-.72)/.28,0,1)**1.6; Hh=h*(1.06+.05*np.sin(u*5)+.03*gaussian_filter(r.normal(size=n),4)*3)*end; Yb=-np.abs(u)**2*cliff*.22; open_=np.exp(-(X/(w*(1.7 if twin else 1.05)))**2)
    Y=Yb+lay+col*.42*(1-.5*open_)+cut*.75+2.2*open_-3.0*(1-v)**1.7-.5*np.sin(v*11+lay)*(v>.1); P_=np.stack([np.broadcast_to(X,(k,n)),Y,-3+(Hh+3)*v],2); grid(g,P_,I['cliff'],smooth=False,flip=True); top=P_[-1]; cap=np.stack([top,top+[0,2.5,.5],top+[0,9,.2],top+[0,22,-1.2]]); grid(g,cap,I['meadow' if 'meadow' in I else 'rock'],smooth=False,flip=True)
    for i in range(int(cliff*.55)): j=r.integers(3,n-3); pine_clump(g,top[j]+[0,r.uniform(.3,5),-.2],r.uniform(.22,.5),r.random()*6)
    foot=float(np.interp(0,X,Y[0])); lip=float(np.interp(0,X,Y[-1]))
    for cx,ww in(((-w*.9,w*.62),(w*.8,w*.5)) if twin else ((0,w),)):
        m=int(ww*5); q=np.linspace(-.5,.5,m); zz=np.linspace(h*1.05,-.4,22); st=gaussian_filter(r.normal(size=(22,m)),(6,.8)); st/=st.std(); yl=lambda z:np.interp(cx,X,Y[-1])+(-.7-1.9*max(0,1-z/h)**.5)
        F=np.stack([np.c_[cx+q*ww*(1+.16*(1-z/h))+st[i]*.10,np.full(m,min(yl(z),float(np.interp(cx,X,P_[int(np.clip(z/h,0,1)*(k-1)),:,1]))-.35))-np.abs(st[i])*.22,np.full(m,z)] for i,z in enumerate(zz)]); grid(g,F,I['foam'],flip=False,rnd=.9); grid(g,F+[0,.15,0],I['foam'],flip=True,rnd=.9)
    c=np.array([0,foot-pool*.80]); a=ring_(40,1)*(1+.10*gaussian_filter(r.normal(size=40),2,mode='wrap')[:,None]*3); prism(g,a*[pool*1.35,pool]+c,-.8,.10,'water','water')
    for i in range(34): t=r.uniform(0,2*np.pi); b=r.uniform(.5,2.1); p=c+np.array([np.cos(t)*pool*1.35,np.sin(t)*pool])*r.uniform(.94,1.18); m=M(); lathe(m,[(b,-.6),(b*1.05,b*.25),(b*.7,b*.62),(b*.12,b*.78)],8,I['cliff'],smooth=False); g.merge(m,T((*p,0),rz=r.random()*6,s=(1,r.uniform(.6,1),1)))
    return S,None,[]
def villa(ring,h=8.,floors=2,wall='granite',bay=3.6,rise=3.2,roof='tile',over=1.3):
    """house of a few storeys under hipped tile roofs, one for each wing of the plan"""
    from place import wings
    q=np.asarray(ring,float); S,_,_=gallery(ring,h,floors,bay,wall,.36,5.); g=S.g('roof'); K=wings(q,mind=4.5,minw=4.5) or [(*cv2.minAreaRect(q.astype(np.float32))[0],*sorted(cv2.minAreaRect(q.astype(np.float32))[1])[::-1],0)]; dm=max(k[3] for k in K)
    for i,(cx,cy,w,d,an) in enumerate(K):
        up=rise*(d/dm)**.8; W=T((cx,cy,h+.95-.03*i),rz=an); a,b=w/2+over,d/2+over; e=max(.1,a-b); f=lambda P,m:g.add(np.array(P)@W[:3,:3].T+W[:3,3],[list(range(len(P)))],[[(p[0],np.hypot(p[1],p[2]*1.2)) if abs(P[0][1]-P[1][1])<1e-6 else (p[1],np.hypot(p[0]-a,p[2]*1.2)) for p in P]],I[m],.4)
        f([(-a,-b,0),(a,-b,0),(e,0,up),(-e,0,up)],roof); f([(a,b,0),(-a,b,0),(-e,0,up),(e,0,up)],roof); f([(a,-b,0),(a,b,0),(e,0,up)],roof); f([(-a,b,0),(-a,-b,0),(-e,0,up)],roof); f([(-a,b,-.02),(a,b,-.02),(a,-b,-.02),(-a,-b,-.02)],'white'); box(g,(0,0,-.16),(2*a,2*b,.26),0,I['white'],T=W); box(g,(0,0,up+.05),(2*e+.4,.45,.35),0,I[roof],T=W)
    return S,None,[]
def mansion(ring,h=9.6,floors=2,wall='brickred',trim='stone',roof='roof_grey',rise=3.4,bay=2.9,kind='arch',over=.7,towers=(),arcade=(),porch=3.6,pane='glass'):
    """brick house of the 1900s: arched windows in stone surrounds, string courses, corner stones, hipped roofs. arcade: directions (degrees) whose sides are open arches; towers: [x, y, radius, wall height, spire height]; porch: width of the entrance porch on the longest front side"""
    from place import wings
    S=H.Scene(); g=S.g('b'); q=np.asarray(ring,float); q=q if area(q)>0 else q[::-1]; n=len(q); fh=(h-.7)/floors; prism(g,q,-1.6,h,wall,'roof_grey'); d_=np.roll(q,-1,0)-q; best=int(np.argmax(np.maximum(d_[:,0],0)**2/(np.linalg.norm(d_,axis=1)+1e-9)))
    for i in range(n):
        a,b=q[i],q[(i+1)%n]; L=np.linalg.norm(b-a); 
        if L<.4: continue
        e=(b-a)/L; o=np.array([e[1],-e[0]]); W=frame((*a,0),(*e,0),(*-o,0),(0,0,1)); box(g,(L/2,-.06,.15),(L+.2,.22,1.1),0,I['granite'],T=W); [box(g,(L/2,-.07,.5+k*fh),(L+.22,.24,.26),0,I[trim],T=W) for k in range(1,floors)]; box(g,(L/2,-.16,h-.12),(L+.5,.42,.34),0,I[trim],T=W); box(g,(L/2,-.08,h-.5),(L+.3,.24,.16),0,I[trim],T=W)
        if L<1.7: continue
        [box(g,(x,-.03,h/2),(.42,.14,h-.4),0,I[trim],T=W) for x in(.2,L-.2)]; m=max(1,int(round((L-.8)/bay))); w=(L-.8)/m; op=any(abs((np.degrees(np.arctan2(o[1],o[0]))-t+180)%360-180)<35 for t in arcade) and L>4
        for k in range(floors):
            for j in range(m):
                x=.4+w*(j+.5); z=.5+k*fh
                if i==best and porch and k==0 and abs(x-L/2)<w*.51: continue
                if op: window(g,W,x,-.02,z+(.75 if k else .1),w*.70,fh*(.70 if k else .78),pane,trim,'arch',.2,3); box(g,(x,-.13,z+(.75 if k else .1)+fh*.44),(w*.70,.06,.09),0,I['white'],T=W); box(g,(x,-.12,z+.42),(w*.8,.10,.10),0,I['white'],T=W); [box(g,(x+u*w*.8,-.12,z+.05),(.07,.07,.74),0,I['white'],T=W) for u in np.linspace(-.5,.5,6)]
                else: window(g,W,x,-.02,z+.75,min(1.25,w*.46),fh*.60,pane,trim,kind if k==floors-1 or kind=='rect' else 'arch',.15,1); box(g,(x,-.12,z+.66),(min(1.6,w*.6),.24,.14),0,I[trim],T=W); box(g,(x,-.17,z+.75+fh*.36),(min(1.25,w*.46),.05,.07),0,I['white'],T=W)
        if i==best and porch:
            pd=2.6; P_=W@T((L/2,0,0)); box(g,(0,-pd/2,-.1),(porch+.8,pd+.6,1.2),0,I['granite'],T=P_); box(g,(0,-pd/2,fh+.42),(porch+.5,pd+.3,.42),0,I[trim],T=P_); [lathe(g,[(.24,.5),(.24,.62),(.17,.72),(.15,fh-.05),(.24,fh+.08),(.24,fh+.22)],10,I[trim],c=tuple((P_@np.array([s*porch/2,-pd+.3,0,1]))[:3])) for s in(-1,1)]; window(g,P_,0,-.03,.5,1.7,fh*.78,'plank',trim,'arch',.24)
            for s in(-1,1): box(g,(s*porch/2,-pd/2,fh+1.45),(.10,pd,.10),0,I['white'],T=P_); [box(g,(s*porch/2,y,fh+1.05),(.07,.07,.86),0,I['white'],T=P_) for y in np.linspace(-pd+.1,-.2,7)]
            box(g,(0,-pd+.05,fh+1.45),(porch+.1,.10,.10),0,I['white'],T=P_); [box(g,(x,-pd+.05,fh+1.05),(.07,.07,.86),0,I['white'],T=P_) for x in np.linspace(-porch/2,porch/2,11)]; [box(g,(0,-pd-.42-.32*k,.30-.16*k-.4),(porch*.8,.36,.8),0,I['stone'],T=P_) for k in range(3)]
    K=wings(q,mind=3.6,minw=3.6) or [(*cv2.minAreaRect(q.astype(np.float32))[0],*sorted(cv2.minAreaRect(q.astype(np.float32))[1])[::-1],0)]; dm=max(k[3] for k in K)
    for i,(cx,cy,w,d,an) in enumerate(K):
        up=rise*(d/dm)**.8; W=T((cx,cy,h+.06-.02*i),rz=an); a,b=w/2+over,d/2+over; e=max(.1,a-b); f=lambda P,m:g.add(np.array(P)@W[:3,:3].T+W[:3,3],[list(range(len(P)))],[[(p[0]+p[1],p[2]) for p in P]],I[m],.45)
        f([(-a,-b,0),(a,-b,0),(e,0,up),(-e,0,up)],roof); f([(a,b,0),(-a,b,0),(-e,0,up),(e,0,up)],roof); f([(a,-b,0),(a,b,0),(e,0,up)],roof); f([(-a,b,0),(-a,-b,0),(-e,0,up)],roof); f([(-a,b,-.02),(a,b,-.02),(a,-b,-.02),(-a,-b,-.02)],'white'); box(g,(0,0,up+.03),(2*e+.3,.26,.2),0,I[trim],T=W)
    for x,y,r,ht,sp in towers:
        W=T((x,y,0)); lathe(g,[(r,-1.),(r,ht)],20,I[wall],c=(x,y,0),smooth=False); [lathe(g,[(r+.02,z-.2),(r+.16,z-.1),(r+.16,z+.1),(r+.02,z+.2)],20,I[trim],c=(x,y,0),cap=False) for z in(.5,.5+fh,ht-.2)]; lathe(g,[(r+.45,ht-.02),(r+.40,ht+.12),(r*.62,ht+sp*.42),(r*.16,ht+sp*.9),(.04,ht+sp)],20,I[roof],c=(x,y,0)); bar(g,(x,y,ht+sp-.1),(x,y,ht+sp+1.1),.05,'goldleaf')
        for k in range(floors): [window(g,W@T(rz=t),0,-r-.01,1.25+k*fh,.95,fh*.58,pane,trim,'arch',.13,1) for t in np.arange(8)*np.pi/4]
    return S,None,[]
def jeonggwanheon(w=21.,d=14.6,h=4.2,rise=3.3):
    """royal garden pavilion of 1900: stone columns round a brick room, and a wide veranda on slender timber posts with carved valances and iron railings under a copper roof"""
    S=H.Scene(); g=S.g('hall'); a,b=w/2,d/2; z=.95; blk(g,-a-.35,a+.35,-b-.35,b+.35,-.8,z-.16,'ashlar','slab'); blk(g,-a-.45,a+.45,-b-.45,b+.45,z-.16,z,'stone','slab'); v=2.5; ia,ib=a-v,b-v
    blk(g,-ia,ia,b-v-.35,b-.2,z,z+h,'brickred'); [blk(g,*sorted((s*ia,s*(ia-.35))),0.,b-v,z,z+h,'brickred') for s in(-1,1)]; g.add(np.array([(-ia,b-v-.4,z),(ia,b-v-.4,z),(ia,b-v-.4,z+h),(-ia,b-v-.4,z+h)]),[[0,1,2,3]],None,I['brickred'],.4); [window(g,np.eye(4),x,b-v-.44,z+.1 if x==0 else z+.9,1.5,2.6 if x==0 else 1.7,'plank' if x==0 else 'glass','stone','arch',.16,1) for x in(-5.2,0,5.2)]
    for s in(-1,1): W=frame((s*ia,0,0),(0,s,0),(-s,0,0),(0,0,1)); window(g,W,s*(b-v)*.5,-.03,z+.7,1.3,2.0,'glass','stone','arch',.16,1)
    def post(x,y): lathe(g,[(.42,z),(.42,z+.22),(.29,z+.34),(.27,z+h-.72),(.30,z+h-.66),(.46,z+h-.28),(.50,z+h-.10),(.50,z+h)],14,I['marble'],c=(x,y,0))
    [post(x,-ib) for x in np.linspace(-ia+.3,ia-.3,6)]; [post(s*(ia-.3),y) for s in(-1,1) for y in np.linspace(-ib,0,3)[1:]]
    box(g,(0,-ib,z+h+.2),(2*ia,.6,.5),0,I['stone']); [box(g,(s*(ia-.3),0,z+h+.2),(.6,2*ib,.5),0,I['stone']) for s in(-1,1)]; box(g,(0,0,z+h+.12),(w-.4,d-.4,.12),0,I['white'])
    P0=[(-a,b),(-a,-b),(a,-b),(a,b)]
    for (x0,y0),(x1,y1),m in((P0[0],P0[1],5),(P0[1],P0[2],7),(P0[2],P0[3],5)):
        A,B=np.array([x0,y0]),np.array([x1,y1]); L=np.linalg.norm(B-A); e=(B-A)/L; W=frame((*A,z),(*e,0),(-e[1],e[0],0),(0,0,1)); s=L/m
        for j in range(m+1): box(g,(j*s,0,h/2),(.17,.17,h),0,I['green'],T=W); box(g,(j*s,0,.32),(.24,.24,.64),0,I['greendk'],T=W); box(g,(j*s,0,h-1.02),(.30,.30,.16),0,I['gold'],T=W); box(g,(j*s,0,h-.86),(.24,.24,.14),0,I['orange'],T=W)
        for j in range(m):
            c=(j+.5)*s; t=np.linspace(np.pi,0,11); r=s/2-.09; arc=[(np.cos(u)*r,h-1.0+np.sin(u)*.52) for u in t]; extrude(g,np.array([(-r,h-.18)]+arc[:1]+arc[1:-1]+arc[-1:]+[(r,h-.18)])[::-1],.07,I['green'],T=W@T((c,0,0)))
            [box(g,(c+x,-.05,h-.36+y),(.20,.04,.13),0,I[k],T=W) for x,y,k in((0,0,'gold'),(-r*.62,-.10,'gold'),(r*.62,-.10,'gold'),(-r*.86,-.34,'orange'),(r*.86,-.34,'orange'))]
            gate=m==7 and j==3
            if not gate: [box(g,(c,0,y),(s-.17,.06,.06),0,I['green'],T=W) for y in(.14,.92)]; [box(g,(c+x,0,.53),(.03,.03,.76),0,I['green'],T=W) for x in np.linspace(-s/2+.25,s/2-.25,9)]; [box(g,(c+x,-.03,.55),(.30,.03,.22),0,I['gold'],T=W) for x in(-s*.22,s*.22)]
        box(g,(L/2,0,h+.02),(L+.3,.26,.36),0,I['green'],T=W); box(g,(L/2,-.14,h+.02),(L+.3,.04,.10),0,I['gold'],T=W)
    zt=z+h+.18; ev=1.25; R=[(a+ev,b+ev,0),(a+ev,b+ev,.16),(a-1.5,b-1.5,.16+rise*.30),(a-b+.6,.3,.16+rise)]
    for i in range(3):
        (x0,y0,z0),(x1,y1,z1)=R[i],R[i+1]; p=[(-x0,-y0),(x0,-y0),(x0,y0),(-x0,y0)]; t=[(-x1,-y1),(x1,-y1),(x1,y1),(-x1,y1)]
        for k in range(4): k2=(k+1)%4; V=np.array([(*p[k],zt+z0),(*p[k2],zt+z0),(*t[k2],zt+z1),(*t[k],zt+z1)]); m_=I['copper'] if i else I['white']; L=np.linalg.norm(V[1]-V[0]); g.add(V,[[0,1,2,3]],None,m_,.4)
        if i:   # standing seams of the sheet copper, running straight up the slope and ending on the hip
            for s in(-1,1):
                for X0,Y0,X1,Y1,sw in((x0,y0,x1,y1,0),(y0,x0,y1,x1,1)):
                    for x in np.arange(-X0+.45,X0,.9): f=min(1.,(X0-abs(x))/max(1e-6,X0-X1)) if abs(x)>X1 else 1.; p0,p1=(x,s*Y0),(x,s*(Y0+(Y1-Y0)*f)); bar(g,((p0[1],p0[0]) if sw else p0)+(zt+z0+.02,),((p1[1],p1[0]) if sw else p1)+(zt+z0+(z1-z0)*f+.02,),.025,'copper',4)
    V=np.array([(-a-ev,b+ev,zt-.02),(a+ev,b+ev,zt-.02),(a+ev,-b-ev,zt-.02),(-a-ev,-b-ev,zt-.02)]); g.add(V,[[0,1,2,3]],None,I['white'],.4); box(g,(0,0,zt+.2+rise),(2*(a-b)+1.6,.5,.24),0,I['copper'])
    for k in range(5): box(g,(0,-b-.5-.32*k,(z*(1-(k+1)/6))/2-.2),(3.0,.36,z*(1-(k+1)/6)+.4),0,I['stone'])
    return S,None,[]
def moongate(w=11.,h=3.1,t=.75,gate=2.1):
    """patterned brick wall with a tile coping and an arched gateway under its own small roof"""
    S=H.Scene(); g=S.g('wall'); u=np.linspace(np.pi,0,15); r=gate/2; m=M(); extrude(m,np.array([(-w/2,-.5),(-r,-.5),(-r,1.5)]+[(np.cos(a)*r,1.5+np.sin(a)*r) for a in u[1:-1]]+[(r,1.5),(r,-.5),(w/2,-.5),(w/2,h-.5),(gate*.95,h-.5),(gate*.95,h+.35),(-gate*.95,h+.35),(-gate*.95,h-.5),(-w/2,h-.5)]),t,I['sagoe']); import place as PL; PL.metric(m); g.merge(m)
    for s in(-1,1): extrude(g,np.array([(np.cos(a)*(r+.30),1.5+np.sin(a)*(r+.30)) for a in u]+[(np.cos(a)*r,1.5+np.sin(a)*r) for a in u[::-1]]),.08,I['brickred'],T=T((0,s*(t/2+.03),0))); [box(g,(x*s2,s*(t/2+.02),1.55),(1.7,.05,1.1),0,I['pinkwall']) for x in(w*.32,) for s2 in(-1,1)]; [box(g,(x*s2,s*(t/2+.05),1.55),(1.2,.05,.62),0,I['plaster']) for x in(w*.32,) for s2 in(-1,1)]
    for x0,x1,z in((-w/2,-gate*.95,h-.5),(gate*.95,w/2,h-.5),(-gate*.95-.1,gate*.95+.1,h+.35)): pitched(g,x1-x0,t,z,.36,'tile',.28,T(((x0+x1)/2,0,0)))
    return S,None,[]
def fountain(r=3.2,jet=True):
    """round stone basin with a raised bowl, and spouting seals of bronze round it"""
    S=H.Scene(); g=S.g('b'); lathe(g,[(r,-.4),(r,.42),(r+.14,.46),(r+.14,.62),(r-.22,.62),(r-.22,.30),(0,.30)],28,I['granite'],smooth=False); lathe(g,[(0,.5),(r-.24,.5)][::-1],28,I['water'],cap=False); lathe(g,[(.5,.3),(.34,.6),(.26,1.3),(.40,1.5),(1.2,1.72),(1.25,1.84),(1.05,1.80),(0,1.74)],20,I['granite'])
    for k in range(4): a=np.pi/4+k*np.pi/2; c=(np.cos(a)*(r-.7),np.sin(a)*(r-.7),0); lathe(g,[(.30,.42),(.34,.62),(.24,1.0),(.16,1.3),(.17,1.42),(.06,1.56)],10,I['bronze'],c=c)
    if jet: [lathe(g,[(.05,1.7),(.09,2.5),(.14,2.9),(.05,3.1)],8,I['foam'])]
    return S,None,[]
def lookout(r=5.6,h=28.,deck=2):
    """round viewing tower: plain shaft with slit windows, glazed decks under a flat cap"""
    S=H.Scene(); g=S.g('b'); hd=deck*4.2; z=h-hd-1.2; lathe(g,[(r*1.5,-2),(r*1.5,.5)],36,I['granite'],smooth=False); lathe(g,[(r*.72,0),(r*.72,z-2.4)],32,I['white'],cap=False); lathe(g,[(r*.72,z-2.5),(r*1.02,z)],32,I['white'],cap=False); lathe(g,[(r,z),(r,z+hd)],32,I['glass'],cap=False,smooth=False); lathe(g,[(r*1.12,z+hd),(r*1.12,z+hd+.9),(r*.9,z+hd+1.2)],32,I['white'],smooth=False)
    for k in range(deck+1): lathe(g,[(r*1.05,z+k*4.2-.22),(r*1.05,z+k*4.2+.22)],32,I['white'],smooth=False)
    for i in range(16): a=i*np.pi/8; c,s=np.cos(a),np.sin(a); bar(g,(c*r*1.02,s*r*1.02,z),(c*r*1.02,s*r*1.02,z+hd),.08,'steel',4)
    for i in range(4):
        for q in np.arange(3,z-4,4.2): window(g,T(rz=i*np.pi/2),0,-r*.72,q,.9,2.4,'glass','metal','rect',.12)
    return S,None,[]
def tube(ring,z=8.,h=9.):
    """raised tubular building over its mapped outline: rounded metal skin, a band of windows, columns below"""
    S=H.Scene(); q=np.asarray(ring,float); q=q if area(q)>0 else q[::-1]; f=lambda t,X,Y,D:z+h*(.34+.66*(1-(1-np.clip(D/6.,0,1))**2)**.5); S.m['skin']=field(q,.9,f,'panel',z,rnd=.62); g=S.g('b'); prism(g,q,z-.9,z+.02,'metal','metal'); c=q.mean(0); m=np.zeros((400,400),np.uint8); lo=q.min(0); k=380/np.ptp(q,0).max(); cv2.fillPoly(m,[((q-lo)*k+10).astype(np.int32)],1); D=distance_transform_edt(m); pts=[]
    for i in np.argsort(-D.ravel()):
        y,x=divmod(int(i),400)
        if D[y,x]<2.: break
        p=(np.array([x,y])-10)/k+lo
        if all(np.hypot(*(p-o))>17 for o in pts): pts.append(p)
    [lathe(g,[(.75,-1.5),(.75,z-.8)],12,I['concrete'],c=(*p,0)) for p in pts]; n=len(q)
    for i in range(n):
        a,b=q[i],q[(i+1)%n]; L=np.linalg.norm(b-a)
        if L<.4: continue
        e=(b-a)/L; o=np.array([e[1],-e[0]])*.12; g.add(np.array([(*(a+o),z+.9),(*(b+o),z+.9),(*(b+o),z+2.7),(*(a+o),z+2.7)]),[[0,1,2,3]],None,I['glass'],.5)
    return S,None,[]
def arcade(path,w=7.,h=8.):
    """market street roof: steel arches carrying a translucent vault"""
    S=H.Scene(); g=S.g('b'); q=np.asarray(path,float); L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(q,axis=0),axis=1))]; s=np.arange(0,L[-1]+.1,3.); C=np.c_[np.interp(s,L,q[:,0]),np.interp(s,L,q[:,1])]; d=np.gradient(C,axis=0); d/=np.linalg.norm(d,axis=1)[:,None]; N_=np.c_[-d[:,1],d[:,0]]; t=np.linspace(0,np.pi,9); P_=np.stack([np.c_[c+n*(-np.cos(t))[:,None]*w/2,h-w*.24+np.sin(t)*w*.24] for c,n in zip(C,N_)]); grid(g,P_,I['canvas'],smooth=False,flip=False); grid(g,P_-[0,0,.05],I['canvas'],smooth=False,flip=True)
    for i,(c,n) in enumerate(zip(C,N_)):
        for a,b in zip(P_[i][:-1],P_[i][1:]): bar(g,a,b,.07,'steel',4)
        if i%2==0: [bar(g,(*(c+n*k*w/2),0),(*(c+n*k*w/2),h-w*.24),.11,'steel',5) for k in(-1,1)]; bar(g,P_[i][0],P_[i][-1],.05,'steel',4)
    return S,None,[]
def boardwalk(path,w=2.2,h=.9):
    S=H.Scene(); g=S.g('b'); q=np.asarray(path,float); L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(q,axis=0),axis=1))]; s=np.arange(0,L[-1]+.1,2.5); C=np.c_[np.interp(s,L,q[:,0]),np.interp(s,L,q[:,1])]; d=np.gradient(C,axis=0); d/=np.linalg.norm(d,axis=1)[:,None]+1e-9; N_=np.c_[-d[:,1],d[:,0]]; a,b=np.c_[C-N_*w/2,np.full(len(C),h)],np.c_[C+N_*w/2,np.full(len(C),h)]; grid(g,np.stack([a,b],1),I['pine'],smooth=False,flip=True); grid(g,np.stack([a-[0,0,.2],a],1),I['pine'],smooth=False,flip=True); grid(g,np.stack([b-[0,0,.2],b],1),I['pine'],smooth=False)
    for p in(a,b):
        [bar(g,x-[0,0,h+.5],x+[0,0,1.0],.055,'pine',4) for x in p]; [bar(g,x+[0,0,z],y+[0,0,z],.04,'pine',4) for x,y in zip(p[:-1],p[1:]) for z in(.5,1.)]
    return S,None,[]
def suspension(path,w=3.,tower=24.,h=8.):
    """footbridge hung from two pylons"""
    S=H.Scene(); g=S.g('b'); a,b=np.asarray(path[0],float),np.asarray(path[-1],float); L=np.linalg.norm(b-a); W=frame((*((a+b)/2),0),(*((b-a)/L),0),(-(b-a)[1]/L,(b-a)[0]/L,0),(0,0,1)); u=np.linspace(-1,1,41); x=u*L/2; dk=h+1.6*(1-u**2)
    for i in range(40): box(g,((x[i]+x[i+1])/2,0,(dk[i]+dk[i+1])/2),(L/40+.05,w,.35),0,I['pine'],T=W)
    k=.78; cb=np.where(np.abs(u)<k,h+4+(tower-h-4)*(u/k)**2,tower-(tower-h)*(np.abs(u)-k)/(1-k)); p=lambda i,s,z:(W@np.array([x[i],s*w*.55,z[i],1]))[:3]
    for s in(-1,1):
        for i in range(40): bar(g,p(i,s,cb),p(i+1,s,cb),.10,'white',4); bar(g,p(i,s,dk+1.1),p(i+1,s,dk+1.1),.05,'white',4)
        for i in range(0,41,1): bar(g,p(i,s,dk),p(i,s,np.maximum(cb,dk+1.1)),.035,'white',3)
        for e in(-k,k): box(g,(e*L/2,s*w*.62,tower/2),(.8,.7,tower+1),0,I['orangered'],T=W)
    for e in(-k,k): box(g,(e*L/2,0,tower-1.2),(.7,w*1.3,.8),0,I['orangered'],T=W); box(g,(e*L/2,0,h-.8),(.7,w*1.3,.7),0,I['orangered'],T=W)
    return S,None,[]
def stair_bridge(h=6.4,w=5.2,run=13.,wall=(-24,24)):
    """stone stairs in two flights over arches, set against the retaining wall of the court"""
    S=H.Scene(); g=S.g('b'); import place as PL; g0=S.g('terrace'); wall and [blk(g0,wall[0],-w/2-.3,0,2.,-3,h,'ashlar','slab'),blk(g0,w/2+.3,wall[1],0,2.,-3,h,'ashlar','slab'),blk(g0,wall[0]-.15,wall[1]+.15,-.2,2.2,h,h+.35,'stone','slab')]; m=int(round(h/.19)); half=m//2; y=0; step=run/(m+6)
    for i in range(m+6): k=min(i,half) if i<=half+6 else i-6; zz=h*(1-k/m); box(g,(0,-(i+.5)*step,zz/2-1.2 if zz<1.2 else zz-.6),(w,step+.02,zz+2.4 if zz<1.2 else 1.2),0,I['stone'])
    for s in(-1,1): q=np.array([(0,h-1.2),(-run*.42,h*.5-1.2),(-run*.58,h*.5-1.2),(-run,-.6),(-run,.5),(-run*.58,h*.5+.5),(-run*.42,h*.5+.5),(0,h+.5)]); W=frame((s*(w/2+.18),0,0),(0,1,0),(-1,0,0),(0,0,1)); extrude(g,q,.36,I['granite'],T=W); o=np.array([(0,-3),(0,h-1.2),(-run*.42,h*.5-1.2),(-run*.42,-3)]); e=arch(3.0,min(h*.52,3.6)); extrude(g,np.r_[[(-run*.42,-1),(-run*.42,h*.5-1.2),(0,h-1.2),(0,-1)]],.3,I['ashlar'],T=W); extrude(g,e-[run*.2,0],.44,I['dark'],T=W)
    for s in(-1,1): [box(g,(s*(w/2+.18),-run*t,h*(1-t)+.9 if t not in(.42,.58) else h*.5+.9),(.3,.3,1.1),0,I['granite']) for t in(.02,.42,.58,.98)]
    return S,None,[pt('hongye',w/2+.4,-run*.2,h*.3,(1,0,0)),pt('gyedan',0,-run*.8,h*.25)]+([] if wall else [pt('seokchuk',w/2+3.3,-1.7,h*.3)])
def ring_wall(ring,h,t=1.2,mat='ashlar',cap='brickwall'):
    """curved barbican wall that follows its mapped strip"""
    S=H.Scene(); g=S.g('b'); prism(g,ring,-1.,h,mat,'slab'); q=np.asarray(ring); 
    for a,b in zip(q,np.roll(q,-1,0)):
        L=np.linalg.norm(b-a)
        if L<.6 or L>40: continue
        n=max(1,int(L/3)); d=(b-a)/L
        for i in range(n): c=a+(b-a)*(i+.5)/n; W=frame((*c,0),(*d,0),(-d[1],d[0],0),(0,0,1)); box(g,(0,.3,h+.55),(L/n*.86,.5,1.1),0,I[cap],T=W)
    return S,None,[pt('ongseong',*q[len(q)//2],h*.6)]
def fort(w,d,h,kind='brick',pav=None):
    """bastion: battered masonry block with gun slits and a pavilion on top"""
    S=H.Scene(); N=H.Scene(); P=[]; g=S.g('b')
    if kind=='round': lathe(g,[(w/2,-1),(w/2*.96,h*.45)],30,I['ashlar'],smooth=False); lathe(g,[(w/2*.95,h*.45),(w/2*.92,h)],30,I['brickwall'],smooth=False); lathe(g,[(w/2*.96,h),(w/2*.96,h+1),(w/2*.86,h+1),(w/2*.86,h)],30,I['brickwall'],smooth=False); [box(g,(np.cos(a)*w/2*.94,np.sin(a)*w/2*.94,h*z),(.5,.5,.34),0,I['dark'],T=np.eye(4)) for a in np.arange(12)*np.pi/6 for z in(.55,.72,.88)]
    else: blk(g,-w/2,w/2,-d/2,d/2,-1,h*.5,'ashlar','ashlar'); blk(g,-w/2+.12,w/2-.12,-d/2+.12,d/2-.12,h*.5,h,'brickwall' if kind=='brick' else 'ashlar','slab'); [blk(g,*a,h,h+.95,'brickwall') for a in((-w/2,w/2,-d/2,-d/2+.4),(-w/2,w/2,d/2-.4,d/2),(-w/2,-w/2+.4,-d/2,d/2),(w/2-.4,w/2,-d/2,d/2))]; [box(g,(x,-d/2+.1,h*z),(.32,.2,.42),0,I['dark']) for x in np.linspace(-w/2+1,w/2-1,max(2,int(w/2))) for z in(.58,.78)]
    if pav:
        hh=H.Hall(**pav); N.g('b').merge(g)
        for Q,k in((S,H.far(hh)),(N,H.make(hh))):
            for nm,m in full(k): Q.g(nm+'_p').merge(m,T((0,0,h)))
            for nm,q in k.inst.items(): Q.put(nm,T((0,0,h))@np.concatenate(q))
            Q.lib.update(k.lib)
        P+=[(a,np.array(p)+[0,0,h],m) for a,p,m in H.parts(hh) if a in('gidung','sumaksae','chunyeo')]
    return S,N if pav else None,P+[pt('chongan',w*.2,-d/2,h*.6)]
def hall(spec,style='gung'):
    """an ordinary hall given by its own columns, with an optional gate base; used where no precinct table covers it"""
    import place as PL; v=dict(spec); F,N=H.Scene(),H.Scene(); P=[]; z=0
    if v.get('gate'): 
        z=v['gate']['h']
        for S in(F,N): PL.gate_base(S,v['gate'])
        P+=PL.gate_parts(v['gate'])
    v['key']='lm'; hh=PL.spec_hall(v)
    for S,k in((F,PL.finish(H.far(hh),v)),(N,PL.finish(H.make(hh),v))):
        for nm,m in full(k): S.g(nm).merge(m,T((0,0,z)))
        for nm,q in k.inst.items(): S.put(nm,T((0,0,z))@np.concatenate(q))
        S.lib.update(k.lib)
    return F,N,P+[(a,np.array(p)+[0,0,z],m) for a,p,m in H.parts(hh)]
def folkmuseum():
    """museum of 1972: granite base with a grand stair and halls copied from famous temples, a five-storey pagoda in the middle"""
    F,N,P=palsangjeon(); 
    for S in(F,N):
        for m in S.m.values(): m.v=[v*[1.25,1.25,1.25]+[0,0,14.5] for v in m.v]
        for k in S.inst: S.inst[k]=[T((0,0,14.5),s=1.25)@q for q in S.inst[k]]
        g=S.g('base'); blk(g,-32,32,-14,16,-1,9,'granite','slab'); blk(g,-13,13,-13,13,9,14.5,'granite','slab')
        for i in range(48): z=9*(1-(i+1)/49); box(g,(0,-14.2-.36*i,z/2-.4),(15,.37,z+.8),0,I['stone'])
        for s in(-1,1): blk(g,*sorted((s*7.5,s*8.4)),-31.6,-14,-1,2.2,'granite'); extrude(g,np.array([(0,0),(17.4,0),(17.4,1.2),(0,10)]),.9,I['granite'],T=frame((s*7.95,-14,0),(0,-1,0),(1,0,0),(0,0,1)))
        for z in(9,14.5): e=32 if z==9 else 13; y0=-14 if z==9 else -13; [box(g,(x,y0+.2,z+.5),(.2,.2,1.),0,I['stone']) for x in np.arange(-e,e+.1,2.)]; box(g,(0,y0+.2,z+1.),(2*e,.18,.16),0,I['stone'])
    return F,N,[(a,np.array(p)*1.25+[0,0,14.5],m) for a,p,m in P]
def mass(ring,h,mat='granite',top='roof_grey',band=4.2,fins=0.):
    """building with a mapped outline: stone or glass wall, floor bands, parapet"""
    S=H.Scene(); g=S.g('b'); q=np.asarray(ring,float); prism(g,q,-1,h,mat,top); c=q.mean(0)
    for z in np.arange(band,h,band): prism(g,c+(q-c)*1.003,z-.25,z,'stone','stone')
    prism(g,c+(q-c)*1.006,h,h+.9,mat,top); return S,None,[]
def gallery(ring,h,floors=3,bay=5.4,wall='granite',glass=.34,door=9.,top='roof_grey',piers=0.,eave=0.,portal=0,steps=0):
    """public building with a mapped outline: stone cladding in panels, recessed windows by bay and floor, glazed entrance with a canopy on the side that faces the front. piers: depth of full-height piers between the bays; eave: reach of a flat roof slab; portal: number of tall arches in a projecting centre bay; steps: height of a broad stair"""
    S=H.Scene(); g=S.g('b'); q=np.asarray(ring,float); q=q if area(q)>0 else q[::-1]; n=len(q); fh=h/floors; prism(g,q,-2.5,.02,'granite','granite'); prism(g,q,h-.02,h,wall,top); d_=np.roll(q,-1,0)-q; best=int(np.argmax(np.maximum(d_[:,0],0)**2/(np.linalg.norm(d_,axis=1)+1e-9)))  # the longest side whose outward normal is the front
    for i in range(n):
        a,b=q[i],q[(i+1)%n]; L=np.linalg.norm(b-a); e=(b-a)/(L+1e-9); o=np.array([e[1],-e[0]]); W=frame((*a,0),(*e,0),(*-o,0),(0,0,1)); m=max(1,int(round(L/bay))); w=L/m
        if L<3: g.add(np.array([(*a,0),(*b,0),(*b,h),(*a,h)]),[[0,1,2,3]],[[(0,0),(L,0),(L,h),(0,h)]],I[wall],.4); continue
        for j in range(m):
            for k in range(floors):
                x0,z0=j*w,k*fh; into=i==best and k==0 and abs(x0+w/2-L/2)<door/2+w*.3; ww=w*.86 if into else w*glass**.5; hh=fh*.82 if into else fh*glass**.5; c=x0+w/2; u0,u1=c-ww/2,c+ww/2; v0=z0+(.02 if into else (fh-hh)*.45); v1=v0+hh; d=.55 if into else .28
                for p0,p1,s0,s1 in((x0,x0+w,z0,v0),(x0,x0+w,v1,z0+fh),(x0,u0,v0,v1),(u1,x0+w,v0,v1)):
                    if p1-p0>.01 and s1-s0>.01: g.add(np.array([(p0,0,s0),(p1,0,s0),(p1,0,s1),(p0,0,s1)])@W[:3,:3].T+W[:3,3],[[0,1,2,3]],[[(p0,s0),(p1,s0),(p1,s1),(p0,s1)]],I[wall],.4)
                Q=lambda P,mt:g.add(np.array(P)@W[:3,:3].T+W[:3,3],[[0,1,2,3]],None,I[mt],.5); Q([(u0,0,v0),(u1,0,v0),(u1,d,v0),(u0,d,v0)],'stone'); Q([(u0,d,v1),(u1,d,v1),(u1,0,v1),(u0,0,v1)],'stone'); Q([(u0,0,v0),(u0,d,v0),(u0,d,v1),(u0,0,v1)],'stone'); Q([(u1,d,v0),(u1,0,v0),(u1,0,v1),(u1,d,v1)],'stone'); Q([(u0,d,v0),(u1,d,v0),(u1,d,v1),(u0,d,v1)],'glass')
                for y in((v0+hh*.66,) if not into else (v0+2.5,)): box(g,(c,d-.05,y),(ww,.08,.09),0,I['metal'],T=W)
                for x in((c,) if ww<2.6 else (u0+ww/3,u0+2*ww/3)): box(g,(x,d-.05,(v0+v1)/2),(.08,.08,hh),0,I['metal'],T=W)
        if piers and L>bay*.8: [box(g,(j*w,-piers/2+.05,h/2),(min(1.1,w*.2),piers+.1,h),0,I[wall],T=W) for j in range(m+1)]
        if eave: out=eave+piers; box(g,(L/2,-out/2+.2,h+.42+.012*(i%5)),(L+2*out,out+.6,.95),0,I['white' if wall=='white' else 'stone'],T=W)
        if i==best and steps:
            for k in range(int(steps/.17)): box(g,(L/2,-piers-.5-.36*k,steps-.17*k-.9),(door+7+.5*k,1.2,1.8),0,I['granite'],T=W)
        if i==best and portal:
            pw=door+4; pd=2.6; ph=h+1.4; box(g,(L/2,-pd/2,ph/2-.6),(pw,pd,ph+1.2),0,I[wall],T=W); box(g,(L/2,-pd/2,ph+.2),(pw+.9,pd+.9,.55),0,I['stone'],T=W); aw=pw/portal*.62; P_=W@T((0,-pd,0))
            [window(g,P_,L/2+pw*((k+.5)/portal-.5),-.03,.1,aw,h*.56,'dark','stone','arch',.3) for k in range(portal)]; [window(g,P_,L/2+pw*((k+.5)/portal-.5),-.03,h*.70,aw*.7,h*.18,'glass','stone','rect',.2,1) for k in range(portal)]
        elif i==best: box(g,(L/2,-1.7,fh*.88),(min(L*.8,door+3),3.6,.34),0,I['metal'],T=W); [box(g,(L/2+s*min(L*.36,door/2+.9),-3.2,fh*.44),(.32,.32,fh*.88),0,I['metal'],T=W) for s in(-1,1)]; box(g,(L/2,-2.4,.08),(door+6,5.2,.36),0,I['granite'],T=W)
    [box(g,(0,0,0),(np.linalg.norm(b-a),.36,.95),0,I[wall],T=T((*((a+b)/2+np.array([(b-a)[1],-(b-a)[0]])/np.linalg.norm(b-a)*-.18),h+.45),rz=np.arctan2((b-a)[1],(b-a)[0]))) for a,b in zip(q,np.roll(q,-1,0)) if np.linalg.norm(b-a)>.5]; c,(w,d),an=cv2.minAreaRect(q.astype(np.float32)); r=np.random.default_rng(int(abs(q).sum())); an=np.radians(an)
    for _ in range(int(min(9,2+area(q)/600))):
        p=np.array(c)+np.array([np.cos(an),np.sin(an)])*w*r.uniform(-.32,.32)+np.array([-np.sin(an),np.cos(an)])*d*r.uniform(-.3,.3)
        if cv2.pointPolygonTest(q.astype(np.float32).reshape(-1,1,2),(float(p[0]),float(p[1])),True)>3.2: s=r.uniform(1.8,4.2,2); box(g,(0,0,0),(s[0],s[1],r.uniform(1.4,2.6)),0,I['metal' if r.random()<.6 else 'concrete'],T=T((p[0],p[1],h+.8),rz=an))
    return S,None,[]
def hanbit():
    """Expo tower: battered stone foot, slim shaft with the ring-shaped observation deck at 38 m, silver cone to 93 m"""
    S=H.Scene(); g=S.g('b'); lathe(g,[(10.5,-1),(10.5,.7)],40,I['granite'],smooth=False); lathe(g,[(8.2,.6),(6.6,5.2),(5.1,11.),(4.2,18),(3.7,26),(3.6,33.5)],28,I['ashlar'],cap=False); lathe(g,[(3.6,33.2),(6.4,35.6),(9.0,36.8)],36,I['white'],cap=False); lathe(g,[(9.0,36.8),(9.5,38.),(9.5,40.6)],36,I['glass'],cap=False,smooth=False); lathe(g,[(9.8,40.5),(9.9,41.2),(8.2,42.6),(5.2,43.8),(3.5,44.6)],36,I['white'],cap=False); lathe(g,[(3.4,44.4),(2.9,56),(2.0,70),(1.0,83),(.18,93)],24,I['metal'],cap=False)
    for i in range(12): a=i*np.pi/6; c,s=np.cos(a),np.sin(a); bar(g,(c*9.55,s*9.55,36.9),(c*9.55,s*9.55,40.6),.09,'white',4); bar(g,(c*3.45,s*3.45,45),(c*2.05,s*2.05,69.5),.10,'white',4)
    [lathe(g,[(r+.12,z-.25),(r+.12,z+.25)],24,I['white'],smooth=False) for r,z in((2.94,55),(2.45,63),(1.9,71),(1.4,78))]; [window(g,T(rz=a),0,-7.2,.7,2.2,3.4,'glass','granite','arch',.5) for a in(0,np.pi/2,np.pi,-np.pi/2)]; return S,None,[]
RINGS=('ddp','lens','ring_wall','mass','gallery','villa','mansion','tube','rotunda')
def waysign(boards=((1.75,.16),(1.35,-.5)),h=2.2,seed=1):
    """post with blank fish-shaped wooden boards that point the way, as in the painted villages on the hills. boards: (height, turn)"""
    S=H.Scene(); g=S.g('sign'); r=np.random.default_rng(seed); box(g,(0,0,h/2-.2),(.11,.11,h+.4),0,I['timber']); box(g,(0,0,h+.03),(.17,.17,.06),0,I['timber'])
    q=np.array([(-.62,.0),(-.46,.17),(-.10,.21),(.26,.12),(.42,.05),(.62,.19),(.56,0),(.62,-.19),(.42,-.05),(.26,-.12),(-.10,-.21),(-.46,-.17)])
    for z,a in boards:
        m=T((0,-.09,z),rz=a); k=len(q); tint=float((r.choice([0,2,5,8,12])+.5)/16)
        for y,o in((-.025,1),(.025,-1)): V=np.c_[q[:,0],np.full(k,y),q[:,1]]; t,_=tri(q); g.add(V@m[:3,:3].T+m[:3,3],[[int(i) for i in f][::o] for f in t],None,I['housepaint'],tint)
        V=np.r_[np.c_[q[:,0],np.full(k,-.025),q[:,1]],np.c_[q[:,0],np.full(k,.025),q[:,1]]]; g.add(V@m[:3,:3].T+m[:3,3],[[i,k+i,k+(i+1)%k,(i+1)%k] for i in range(k)],None,I['timber'],.5)
    return S,None,[]
import works,sights,masonry,brickhalls
MAKE={}
for made in({k:v for k,v in globals().items() if callable(v) and getattr(v,'__module__','')==__name__},works.MAKE,sights.MAKE,masonry.MAKE,brickhalls.MAKE):
    twice=MAKE.keys()&made.keys()
    if twice: raise SystemExit(f'two makers share a name, so one would build the other\'s places: {sorted(twice)}')
    MAKE.update(made)
def resolve(path,sites,maps):
    """fill position, direction, size and outline of entries that name their source: from=[site, osm id] or [site, east, north]; face = rough direction of the front in degrees"""
    import json; from_=json.load; L=from_(open(path)); C={s['id']:s for s in from_(open(sites))}; D={}
    for l in L:
        f=l.get('from'); 
        if not f: continue
        d=D.setdefault(f[0],from_(open(f'{maps}/{f[0]}.json'))); o=d['origin']; k=111320*np.cos(np.radians(o['lat']))
        if isinstance(f[1],str):
            b=[b for b in d['buildings'] if b['osm']==f[1]]; Q=[np.array(x['ring'],float).reshape(-1,2)*[1,-1] for x in b]
            if len(Q)<=(f[2] if len(f)>2 else 0): print('not on the map',l['id'],f,len(Q)); continue
            q=max(Q,key=lambda q:cv2.contourArea(q.astype(np.float32))) if len(f)<3 else Q[f[2]]; q=q[:-1] if np.allclose(q[0],q[-1]) else q; c,(w,h),a=cv2.minAreaRect(q.astype(np.float32)); 
            if w<h: w,h=h,w; a+=90
            t=min([a+90*i for i in range(4)] if l.get('square') else [a+90,a-90] if not l.get('long') else [a,a+180],key=lambda t:abs((t-l.get('face',-90)+180)%360-180)); t=(t+180)%360-180; l.update(turn=round(t,1),size=[round(w,1),round(h,1)])
            x,y=c; l.setdefault('skip',[]); f[1] in l['skip'] or l['skip'].append(f[1])
            if l['make'] in RINGS: r=np.radians(t)+np.pi/2; R_=np.array([[np.cos(r),np.sin(r)],[-np.sin(r),np.cos(r)]]); p=(q-c)@R_.T; l['ring']=[[round(float(v),1) for v in e] for e in p]
        else: x,y=f[1:3]; l['turn']=l.get('face',-90)
        l['lat'],l['lon']=round(o['lat']+y/110574,7),round(o['lon']+x/k,7)
    open(path,'w').write('[\n'+',\n'.join(json.dumps(l,ensure_ascii=False) for l in L)+'\n]\n'); return L
def place(L,lat,lon,R,d):
    k=111320*np.cos(np.radians(lat)); out=[]
    for l in L:
        if 'lat' not in l: continue
        x,y=(l['lon']-lon)*k,(l['lat']-lat)*110574
        if max(abs(x),abs(y))>R+l.get('beyond',-4 if l['make'] in('namsan','lotte') else -40): continue   # beyond: metres past the detailed square, for a peak that belongs to the view
        a=dict(l.get('args',{})); w=l.get('ring'); 
        if w and l['make'] in RINGS: a['ring']=np.array(w,float)
        F,N,P=MAKE[l['make']](**a); t=np.radians(l.get('turn',-90))+np.pi/2; r=l.get('r') or max(float(np.abs(np.concatenate(m.v)[:,:2]).max()) for m in F.m.values() if m.v)
        foot=None
        if l['make'] not in('arcade','boardwalk','suspension','ring_wall','fall','rocks','stair_bridge','bridge','footbridge','ranks','court') and l.get('clear',True): v=np.concatenate([np.concatenate(m.v)[:,:2] for m in F.m.values() if m.v]); c_,s_=np.cos(t),np.sin(t); foot=cv2.convexHull((v@np.array([[c_,s_],[-s_,c_]])+[x,y]).astype(np.float32))
        hull=lambda:cv2.convexHull((np.concatenate([np.concatenate(m.v)[:,:2] for m in F.m.values() if m.v])@np.array([[np.cos(t),np.sin(t)],[-np.sin(t),np.cos(t)]])+[x,y]).astype(np.float32))[:,0].astype(float)
        out.append(dict(id=l['id'],make=l['make'],name=l['name'],foot=foot,c=(x,y),a=t,r=min(r,60) if not l.get('r') else r,far=F,near=N,parts=P,up=l.get('up',0),z=l.get('z'),on=l.get('on'),skip=l.get('skip',[]),flat=(x,y,l['flat']) if l.get('flat') else None,rings=([hull()] if l['make']=='arcade' else [ring_(16,min(r,50) if l['make']!='fall' else a['pool'])+[x,y]]) if l.get('clear',True) else [],keep=l.get('keep') or (a['pool']*1.5 if l['make']=='fall' else None),cliff=(a['cliff']/2,a['h']) if l['make']=='fall' else None,shelf=(np.array(a.get('cut') or a['path'],float)[:,:2]+[x,y],*l['shelf']) if l.get('shelf') else None))
    return out
def loggia(g,W,w,z0,z1,n,mat='granite',trim='stone',t=.7,rail=True):
    """wall of a storey opened by a row of round arches, with a balustrade between the piers; W: x along the wall, y inwards"""
    s=w/n; aw=s*.66; H_=(z1-z0)*.80; pr=[(-w/2,z0)]
    for i in range(n): c=-w/2+s*(i+.5); u=np.linspace(np.pi,0,9); pr+=[(c-aw/2,z0)]+[(c+np.cos(a)*aw/2,z0+H_-aw/2+np.sin(a)*aw/2) for a in u]+[(c+aw/2,z0)]
    m=M(); extrude(m,np.array(pr+[(w/2,z0),(w/2,z1),(-w/2,z1)]),t,I[mat],T=T((0,t/2,0))); import place as PL; PL.metric(m); g.merge(m,W)
    for i in range(n):
        c=-w/2+s*(i+.5); box(g,(c,-.05,z0+H_+.10),(.34,.20,.55),0,I[trim],T=W)
        if rail: box(g,(c,t*.4,z0+.92),(aw,.26,.16),0,I[trim],T=W); box(g,(c,t*.4,z0+.10),(aw,.26,.20),0,I[trim],T=W); [box(g,(c+x,t*.4,z0+.5),(.15,.15,.7),0,I[trim],T=W) for x in np.linspace(-aw/2+.16,aw/2-.16,max(3,int(aw/.36)))]
    for i in range(n+1): x=-w/2+s*i; x=np.clip(x,-w/2+.25,w/2-.25); box(g,(x,-.05,z0+H_-aw/2),(s-aw+.12 if 0<i<n else (s-aw)/2+.1,.16,.22),0,I[trim],T=W)
def mansard(g,x0,x1,y0,y1,z,h,inset,mat='steel',trim='blackmetal',cap=.9,dormers=()):
    """steep slate roof with a flat curb and a low hipped top; dormers: sides (0 front, 1 right, 2 back, 3 left) that carry a round window"""
    a,b,c=(x1-x0)/2,(y1-y0)/2,((x0+x1)/2,(y0+y1)/2); o=.55; box(g,(*c,z+.12),(2*a+2*o,2*b+2*o,.34),0,I[trim]); k=np.linspace(0,1,5); lv=[(o*.6-(inset+o*.6)*(1-(1-t)**1.5),z+.28+h*t) for t in k]
    for (e0,z0),(e1,z2) in zip(lv[:-1],lv[1:]):
        p=[(-a-e0,-b-e0),(a+e0,-b-e0),(a+e0,b+e0),(-a-e0,b+e0)]; q=[(-a-e1,-b-e1),(a+e1,-b-e1),(a+e1,b+e1),(-a-e1,b+e1)]
        for i in range(4): j=(i+1)%4; V=np.array([(*p[i],z0),(*p[j],z0),(*q[j],z2),(*q[i],z2)])+(*c,0); L=np.linalg.norm(V[1]-V[0]); g.add(V,[[0,1,2,3]],[[(0,z0),(L,z0),(L,z2),(0,z2)]],I[mat],.5)
    ta,tb,tz=a-inset,b-inset,z+.28+h; [bar(g,(c[0]+sx*(a+.2),c[1]+sy*(b+.2),z+.4),(c[0]+sx*(ta+.02),c[1]+sy*(tb+.02),tz),.13,trim,5) for sx in(-1,1) for sy in(-1,1)]; box(g,(*c,tz+.06),(2*ta+.7,2*tb+.7,.36),0,I[trim]); e=max(ta,tb)-min(ta,tb)
    P=[(-ta-.2,-tb-.2),(ta+.2,-tb-.2),(ta+.2,tb+.2),(-ta-.2,tb+.2)]; r=[(-e,0),(e,0)] if ta>=tb else [(0,-e),(0,e)]; V=np.r_[np.c_[P,np.full(4,tz+.24)],np.c_[r,np.full(2,tz+.24+cap)]]+(*c,0); g.add(V,[[0,1,5,4],[2,3,4,5],[1,2,5],[3,0,4]] if ta>=tb else [[0,1,4],[2,3,5],[1,2,5,4],[3,0,4,5]],None,I[mat],.5); bar(g,V[4]+[0,0,.05],V[5]+[1e-3,1e-3,.05],.12,trim,5)
    for k in dormers:
        W=T((*c,0),rz=k*np.pi/2); d=b if k%2==0 else a; box(g,(0,-d+.35,z+h*.42),(1.7,1.5,h*.55),0,I[trim],T=W); m=M(); lathe(m,[(.85,0),(.85,1.5)],14,I[trim]); g.merge(m,W@frame((0,-d-.40,z+h*.66),(1,0,0),(0,0,-1),(0,1,0))); m=M(); lathe(m,[(.55,0),(.55,.1)],14,I['glass']); g.merge(m,W@frame((0,-d-.45,z+h*.66),(1,0,0),(0,0,-1),(0,1,0)))
def chateau(w=24.,d=22.,h=11.6,wing=8.2,out=1.3,depth=8.5,porch=(6.6,5.6),px=0.,mat='granite',roof='steel'):
    """two-storey stone house in the French Renaissance manner: corner pavilions with arcaded loggias under mansard roofs, a middle bay with paired columns and a carved gable, and a carriage porch with a balustrade"""
    S=H.Scene(); g=S.g('hall'); P=[]; b0=1.; f=(h-b0-1.5)/2; y0=-d/2+out; E_=np.eye(4); blk(g,-w/2,w/2,y0,d/2,-.8,h,mat,'roof_grey'); win=lambda W,x,z,ww,wh,k='rect':window(g,W,x,-.02,z,ww,wh,'glass','stone',k,.2,1)
    ms=lambda x0,x1,ya,yb:[blk(g,x0-e,x1+e,ya-e,yb+e,z,z+t,'stone','stone') for z,e,t in((b0-.25,.14,.25),(b0+f-.14,.16,.30),(b0+f+.55,.08,.12),(h-1.25,.10,.16),(h-.42,.30,.24),(h-.18,.52,.24))]; ms(-w/2,w/2,y0,d/2)
    for s in(-1,1):
        a,b=sorted((s*w/2,s*(w/2-wing))); c=(a+b)/2; yb=y0+depth; blk(g,a-.12,b+.12,-d/2+2.4,yb,-.8,h+.5,mat,'roof_grey'); blk(g,a-.12,b+.12,-d/2,-d/2+2.5,-.8,b0,mat,'slab'); blk(g,a-.12,b+.12,-d/2,-d/2+2.5,b0+f-.25,b0+f,mat,'slab'); blk(g,a-.12,b+.12,-d/2,-d/2+2.5,h-1.4,h+.5,mat,'roof_grey')
        W=T((c,-d/2,0))
        for k in range(2):
            z=b0+k*f; loggia(g,W,wing+.24,z,z+f-.2,2,mat); [win(T((c,-d/2+2.4,0)),x,z+.15,1.25,f*.66,'arch') for x in(-wing/4,wing/4)]
            for q in(-1,1): blk(g,*sorted((c+q*(wing/2+.12),c+q*(wing/2-.55))),-d/2+.4,-d/2+2.5,z,z+f-.2,mat)
        for z,e,t in((b0-.25,.26,.25),(b0+f-.14,.28,.30),(h-1.1,.22,.16),(h-.62,.24,.12),(h+.1,.42,.2),(h+.3,.66,.24)): blk(g,a-e,b+e,-d/2-e+.1,yb+e*.6,z,z+t,'stone','stone')
        [box(g,(x,-d/2-.02,h-.18),(.5,.12,.34),0,I['stone']) for x in np.linspace(a+.4,b-.4,7)]; mansard(g,a,b,-d/2,yb,h+.5,3.5,1.7,roof,dormers=(0,1 if s>0 else 3))
        Ws=frame((s*w/2,0,0),(0,s,0),(-s,0,0),(0,0,1)); ys=-d/2+depth*.55
        for k in range(2): [win(frame((s*(w/2+.13),ys,0),(0,s,0),(-s,0,0),(0,0,1)),x,b0+.95+k*f,1.0 if x==0 else .55,f*.52) for x in(-1.05,0,1.05)]; [win(Ws,s*y,b0+.95+k*f,1.05,f*.52) for y in np.linspace(y0+depth+1.6,d/2-1.6,4)]
    m0=w-2*wing; W=T((0,y0,0)); [win(W,x,b0+f+.95,1.05,f*.50) for x in(-m0*.38,m0*.38)]; window(g,W,0,-.03,b0+f+.35,1.9,f*.68,'glass','stone','arch',.3,2); r=.24
    [extrude(g,np.array([(x-.95,b0+f+.95+f*.56),(x+.95,b0+f+.95+f*.56),(x,b0+f+.95+f*.56+.62)]),.34,I['stone'],T=T((0,y0-.08,0))) for x in(-m0*.38,m0*.38)]; [order(g,x,y0-.42,b0+f+.35,f-.55,r,'stone') for x in(-2.25,-1.6,1.6,2.25)]; blk(g,-2.8,2.8,y0-.85,y0,h-1.15,h-.1,mat,'stone'); [window(g,W,x,-.03,b0+.15,1.1,f*.6,'glass','stone','arch',.2,1) for x in(-m0*.38,m0*.38)]; window(g,W,0,-.03,b0+.05,1.9,f*.72,'plank','stone','arch',.3)
    u=np.linspace(np.pi,0,13); extrude(g,np.array([(np.cos(a)*2.9,h+.1+np.sin(a)*1.7) for a in u]),.7,I['blackmetal'],T=T((0,y0-.4,0))); box(g,(0,y0-.5,h+1.3),(2.0,.9,2.5),0,I['blackmetal']); [box(g,(x,y0-.98,h+1.3),(.72,.06,1.6),0,I['glass']) for x in(-.42,.42)]; extrude(g,np.array([(np.cos(a)*1.25,h+2.5+np.sin(a)*.8) for a in u]),1.,I['blackmetal'],T=T((0,y0-.5,0)))
    mansard(g,-w/2+.2,w/2-.2,y0+2.2,d/2,h,4.2,3.2,roof,cap=1.3)
    pw,pd=porch; ya=-d/2-pd+out; z=b0+f-.1
    for s in(-1,1):
        for y in(ya+.55,y0-.55): blk(g,px+s*(pw/2-.55)-.55,px+s*(pw/2-.55)+.55,y-.55,y+.55,-.5,z,mat,'stone'); blk(g,px+s*(pw/2-.55)-.68,px+s*(pw/2-.55)+.68,y-.68,y+.68,-.5,.9,mat,'stone')
        loggia(g,frame((px+s*pw/2,(ya+y0)/2,0),(0,s,0),(-s,0,0),(0,0,1)),y0-ya,0.,z,1,mat,rail=False)
    loggia(g,T((px,ya,0)),pw,0.,z,1,mat,rail=False)
    for zz,e,t in((z-.75,.06,.14),(z-.1,.16,.22),(z+.12,.34,.22)): blk(g,px-pw/2-e,px+pw/2+e,ya-e,y0,zz,zz+t,'stone','slab')
    zt=z+.34
    for (xa,yb_),(xb,yc) in(((-pw/2,ya),(pw/2,ya)),((-pw/2,ya),(-pw/2,y0)),((pw/2,ya),(pw/2,y0))):
        A,B=np.array([px+xa,yb_+.15]),np.array([px+xb,yc]); L=np.linalg.norm(B-A); c=(A+B)/2; al=np.arctan2(*(B-A)[::-1]); [box(g,(0,0,zt+q),(L,.26,.16),0,I['stone'],T=T((*c,0),rz=al)) for q in(.08,.92)]; [lathe(g,[(.07,.16),(.12,.36),(.06,.62),(.09,.86)],6,I['stone'],c=(*(A+(B-A)*k),zt)) for k in np.linspace(.12,.88,max(3,int(L/.42)))]; [box(g,(*(A+(B-A)*k),zt+.55),(.62,.62,1.15),0,I['stone']) for k in(0,1)]
    for k in range(3): box(g,(px,ya-.25-.36*k,.25-.17*k-.3),(pw*.8,.4,.6),0,I['stone'])
    return S,None,[pt('arch',px,ya,z*.6),pt('ionic',2.25,y0-.6,h-1.6),pt('yeolju',-w/2+wing/2,-d/2,b0+f*1.4)]
MAKE['chateau']=chateau
def balcony(g,x0,x1,y,z,W=np.eye(4),mat='granite'):
    """edge of a stone gallery: panelled face below, balusters and a rail above; x0..x1 along the edge at y"""
    n=max(1,int(round((x1-x0)/1.15))); X=np.linspace(x0,x1,n+1); blk(g,x0,x1,y,y+.32,z-.95,z+.12,mat,'stone',W=W); [box(g,((a+b)/2,y-.03,z-.42),(b-a-.22,.10,.62),0,I['stone'],T=W) for a,b in zip(X[:-1],X[1:])]; box(g,((x0+x1)/2,y+.14,z+.98),(x1-x0,.34,.16),0,I['stone'],T=W)
    k=max(2,int((x1-x0)/.42)); [box(g,(x,y+.14,z+.5),(.16,.16,.8),0,I['stone'],T=W) for x in np.linspace(x0+.2,x1-.2,k)]; [box(g,(x,y+.14,z+.55),(.42,.42,.98),0,I[mat],T=W) for x in np.linspace(x0+.2,x1-.2,max(2,int((x1-x0)/5.6)+1))]
def slab_roof(g,x0,x1,y0,y1,z,deep,rise,lean=.55,tile='roofpatb',mat='concrete'):
    """broad flat eaves with a face that leans outwards and a low hipped tile roof above it; the rectangle is the outer edge at the bottom"""
    q=np.array([(x0,y0),(x1,y0),(x1,y1),(x0,y1)],float); c=q.mean(0); s=np.sign(q-c); o=q+s*lean; zt=z+deep; g.add(np.c_[q,np.full(4,z)],[[3,2,1,0]],None,I[mat],.5)
    for i in range(4):
        j=(i+1)%4; L=np.linalg.norm(q[j]-q[i]); g.add(np.array([(*q[i],z),(*q[j],z),(*o[j],zt),(*o[i],zt)]),[[0,1,2,3]],[[(0,0),(L,0),(L,deep),(0,deep)]],I[mat],.4)
    a,b=(o[1,0]-o[0,0])/2,(o[2,1]-o[1,1])/2; e=abs(a-b); r=np.array([(-e,0),(e,0)] if a>=b else [(0,-e),(0,e)])+c; R=np.c_[r,np.full(2,zt+rise)]; O=np.c_[o,np.full(4,zt)]; m=min(a,b); sl=np.hypot(m,rise)
    for i,f in enumerate(([0,1,'b','a'],[1,2,'b'],[2,3,'a','b'],[3,0,'a']) if a>=b else ([0,1,'a'],[1,2,'b','a'],[2,3,'b'],[3,0,'a','b'])):
        V=np.array([O[k] if isinstance(k,int) else R['ab'.index(k)] for k in f]); d=(V[1]-V[0])/np.linalg.norm(V[1]-V[0]); g.add(V,[list(range(len(V)))],[[(0 if k<2 else sl/.345,float((p-V[0])@d)/.36) for k,p in enumerate(V)]],I[tile],.5)
    for k,p in enumerate(O): t=R[0] if (p[0]<c[0] if a>=b else p[1]<c[1]) else R[1]; bar(g,p+[0,0,.1],t+[0,0,.12],.2,'ridgetile',6)
    if e>.3: bar(g,R[0]+[0,0,.14],R[1]+[0,0,.14],.24,'ridgetile',6)
    return R
def guesthall(w=36.5,d=33.,mid=20.,out=5.2,h=(6.2,6.4),base=.95,over=4.4,mat='granite'):
    """state guest house: two storeys of smooth stone behind round columns, a stone gallery all round, broad flat eaves and low hipped tile roofs; the middle steps forward"""
    S=H.Scene(); g=S.g('hall'); P=[]; z1=base+h[0]; z2=z1+h[1]; G=3.1; r=.52; a,b=w/2,d/2; yf=-b-out
    blk(g,-a-G-.8,a+G+.8,-b-G-.8,b+1.2,-.9,base,mat,'slab'); blk(g,-mid/2-1.6,mid/2+1.6,yf-G-1.,-b,-.9,base,mat,'slab'); n=5
    for k in range(n): z=base*(1-(k+1)/(n+.6)); box(g,(0,yf-G-1.18-.36*k,z/2-.45),(mid+3.,.38,z+.9),0,I['stone'])
    blk(g,-a,a,-b,b,base,z2,mat); W0=np.eye(4)
    for zz in np.arange(base+.9,z2-.4,.95): blk(g,-a-.03,a+.03,-b-.03,b+.03,zz,zz+.05,'stone','stone')
    blk(g,-a-G,a+G,-b-G,b,z1-.85,z1,mat,'slab'); blk(g,-mid/2-1.2,mid/2+1.2,yf-G+.2,-b-G+.1,z1-.85,z1,mat,'slab')
    balcony(g,-mid/2-1.2,mid/2+1.2,yf-G+.1,z1); [balcony(g,*sorted((s*(mid/2+1.2),s*(a+G))),-b-G-.05,z1) for s in(-1,1)]
    for s in(-1,1):
        Ws=frame((s*(a+G),0,0),(0,s,0),(-s,0,0),(0,0,1)); balcony(g,*sorted((s*-b-s*G,s*b)),-.05,z1,W=Ws); Wm=frame((s*(mid/2+1.2),0,0),(0,s,0),(-s,0,0),(0,0,1)); balcony(g,*sorted((s*(yf-G+.1),s*(-b-G))),-.05,z1,W=Wm)
    def post(x,y,z,hh,q): box(g,(x,y,z+.12),(q*2.7,q*2.7,.24),0,I['stone']); lathe(g,[(q*1.18,.24),(q*1.18,.36),(q,.5),(q*.97,hh*.5),(q*.88,hh-.62),(q*1.12,hh-.5),(q*1.12,hh-.34)],16,I[mat],c=(x,y,z)); box(g,(x,y,z+hh-.17),(q*2.7,q*2.7,.34),0,I['stone'])
    zf=z2+.9; Xc=np.linspace(-mid/2,mid/2,4); Xs=[mid/2+(a+G-.9-mid/2)*k for k in(.5,1.)]
    for x in Xc: post(x,yf-G+.95,base,h[0]-.85,r); post(x,yf-G+.95,z1,zf-z1,r)
    for s in(-1,1):
        for x in Xs: post(s*x,-b-G+.9,base,h[0]-.85,r*.92); post(s*x,-b-G+.9,z1,h[1],r*.92)
        for y in np.linspace(-b-G+.9,b-1.,5)[1:]: post(s*(a+G-.9),y,base,h[0]-.85,r*.92); post(s*(a+G-.9),y,z1,h[1],r*.92)
    for k in range(3):
        x=(Xc[k]+Xc[k+1])/2; ww=mid/3-1.4; y=-b-.02; box(g,(x,y,base+(h[0]-1.1)/2),(ww+.5,.24,h[0]-1.1),0,I['stone']); box(g,(x,y-.08,base+(h[0]-1.4)/2),(ww,.24,h[0]-1.4),0,I['blackmetal']); [box(g,(x+q*ww/2.9,y-.18,base+(h[0]-1.8)/2),(ww/3.3,.12,h[0]-2.),0,I['glass']) for q in(-1,0,1)]
        window(g,W0,x,-b-.02,z1+.7,ww,h[1]*.52,'glass','stone','rect',.24,3)
    [box(g,(x,yf-G+.95,zf-.02),(mid*0+1.5,1.5,.12),0,I['stone']) for x in Xc]
    o=over; blk(g,-a-G-.2,a+G+.2,-b-G-.2,b,z2-.02,z2+.35,mat); R=slab_roof(g,-a-o-1.,a+o+1.,-b-o-1.,b+o*.6,z2+.32,1.25,6.2); slab_roof(g,-mid/2-o,mid/2+o,yf-G-1.7,2.,zf,1.35,5.4)
    [box(g,(x,yf-G-.1,zf-.16),(.3,2.,.3),0,I['stone']) for x in np.linspace(-mid/2-2.4,mid/2+2.4,17)]; [box(g,(s*x,-b-G-.9,z2+.18),(.3,1.6,.3),0,I['stone']) for s in(-1,1) for x in np.linspace(mid/2+o+.6,a+G+.4,7)]
    lathe(g,[(.85,0),(.7,.35),(.35,.5),(.62,1.),(.62,1.3),(.25,1.7),(.12,2.3),(.0,2.6)],10,I['ridgetile'],c=(0,float(R[:,1].mean()),float(R[0,2]))); return S,None,[pt('yeolju',Xc[0],yf-G+.4,base+h[0]*.5),pt('giwa',a*.6,-b-o,z2+1.8)]
MAKE['guesthall']=guesthall
def irongate(w=24.,gap=8.6,h=3.4,post=1.5,mat='granite'):
    """main gate of a government compound: four stone posts with stone roofs, white iron leaves with gilded tips"""
    S=H.Scene(); g=S.g('gate'); X=[-w/2+post/2,-gap/2-post/2,gap/2+post/2,w/2-post/2]
    for i,x in enumerate(X):
        k=1. if i in(1,2) else .86; q=post*k; hh=h*(1.12 if k==1. else 1.); blk(g,x-q/2-.12,x+q/2+.12,-q/2-.12,q/2+.12,-.5,.55,mat,'stone'); blk(g,x-q/2,x+q/2,-q/2,q/2,.55,hh,mat,'stone')
        for z,e,t in((hh,.10,.16),(hh+.16,.24,.16)): blk(g,x-q/2-e,x+q/2+e,-q/2-e,q/2+e,z,z+t,'stone','stone')
        V=np.array([(sx*(q/2+.4),sy*(q/2+.4),hh+.32) for sx,sy in((-1,-1),(1,-1),(1,1),(-1,1))]+[(0,0,hh+.95)])+[x,0,0]; g.add(V,[[0,1,4],[1,2,4],[2,3,4],[3,0,4],[3,2,1,0]],None,I['stone'],.5); box(g,(x,0,hh+.98),(.3,.3,.24),0,I['stone'])
    for a,b,k in((X[0]+post*.43,X[1]-post/2,1),(X[1]+post/2,X[2]-post/2,2),(X[2]+post/2,X[3]-post*.43,1)):
        L=(b-a)/k
        for j in range(k):
            x0,x1=a+L*j+.05,a+L*(j+1)-.05; top=h*.74; [box(g,((x0+x1)/2,0,z),(x1-x0,.10,.14),0,I['white']) for z in(.25,.95,top-.35,top)]; [box(g,(x,0,top/2+.1),(.12,.12,top),0,I['white']) for x in(x0,x1)]
            for x in np.linspace(x0,x1,max(4,int((x1-x0)/.21)))[1:-1]: box(g,(x,0,top/2+.12),(.045,.045,top),0,I['white']); lathe(g,[(.05,top+.14),(.03,top+.26),(0,top+.36)],5,I['gold'],c=(float(x),0,0))
    return S,None,[]
MAKE['irongate']=irongate
def more(name,over=()):
    """take in the makers of another module; a name that is already taken stops the run, unless it is meant to be replaced (over)"""
    import importlib; made=importlib.import_module(name).MAKE; twice=(MAKE.keys()&made.keys())-set(over)
    if twice: raise SystemExit(f'two makers share a name, so one would build the other\'s places: {sorted(twice)} in {name}.py')
    MAKE.update(made)
more('rampart',('rampart',))
more('hwaseong')
more('prison')
more('cathedral')
more('playhouse')
more('dongnim')
more('jeondong')
more('folk')
more('oldstreet')
more('pithouse')
more('memorial')
more('market')
more('clinic')
more('square')
more('cheongnam')
more('drive')
more('presidents')
more('fishpond')
more('garden')
more('cape')
more('moor')
more('seabridge')
more('seafront')
more('supertall')
more('hotelfront')
more('surfbeach')
more('mounds')
more('expo')
more('namisum')
more('namivillage')
more('steam')
more('imjin')
more('peacepark')
more('peaceyard')
more('wargarden')
more('peacefield')
more('skyforest')
more('aerie')
more('tilemuseum')
more('steelmuseum')
more('coast')
more('lakegarden')
more('bamboogrove')
more('lightisle')
more('warmemorial')
more('warfield')
more('lakepark')
more('sayuwon')
more('seomun')
more('reedbay')
more('lakeside')
more('nationalmuseum')
more('museumgrounds')
more('yeosuexpo')
more('bamboohill')
more('twinriver')
if __name__=='__main__':
    import os; r=os.path.dirname(os.path.abspath(__file__))
    for l in resolve(f'{r}/landmarks.json',f'{r}/../../src/pages/place/tour3d/sites.json',f'{r}/../../public/dioramas/tours'): print(l['id'],l['name'],l.get('turn'),l.get('size',''))
more('glasshouse')
