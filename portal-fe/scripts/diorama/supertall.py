"""Supertall towers of bent slabs with glass crowns, the tiered podium they stand on and what lies on its roofs.
Makers follow landmarks.py: local axes front = -Y, x right, z up, metres, returning (far, near, parts)."""
import numpy as np, hanok as H
from kit import *
from parts import I
from sights import rod
from seafront import pt, quad, cap
A_=lambda q:np.asarray(q,float)
def off(q,d,closed=True):
    """outline moved d metres outwards; the outside is to the right of the line"""
    q=A_(q); p,n=(np.roll(q,1,0),np.roll(q,-1,0)) if closed else (np.r_[[2*q[0]-q[1]],q[:-1]],np.r_[q[1:],[2*q[-1]-q[-2]]]); a,b=q-p,n-q; a/=np.linalg.norm(a,axis=1)[:,None]; b/=np.linalg.norm(b,axis=1)[:,None]
    m=np.c_[a[:,1]+b[:,1],-a[:,0]-b[:,0]]; return q+m*(d/np.maximum((m**2).sum(1)/2,.35))[:,None]
def skin(g,q,z0,z1,mat,fh=3.2,pw=1.5,zd=0.,closed=True,rnd=.5):
    """glass over a line: one cell of the pattern is pw wide and one storey high. z0 and z1 may differ from corner to corner"""
    q=A_(q); q=np.r_[q,q[:1]] if closed else q; n=len(q); a,b=[np.r_[z,z[:1]] if np.ndim(z) and closed and len(z)==n-1 else np.broadcast_to(A_(z),n) for z in(z0,z1)]; s=np.r_[0,np.cumsum(np.hypot(*np.diff(q,axis=0).T))]/pw; e=np.floor(s)   # whole cells taken off each face keep the pattern inside the range that is stored
    V=np.r_[np.c_[q,a],np.c_[q,b]]; F=[[i,i+1,n+i+1,n+i] for i in range(n-1)]; g.add(V,F,[[(s[i]-e[i],(a[i]-zd)/fh),(s[i+1]-e[i],(a[i+1]-zd)/fh),(s[i+1]-e[i],(b[i+1]-zd)/fh),(s[i]-e[i],(b[i]-zd)/fh)] for i in range(n-1)],I[mat],rnd)
def slabs(g,q,Z,h,d,mat,fine,closed=False,back=.1,rnd=.6):
    """the same thin slab along a line at many levels, d metres proud of the wall"""
    q=A_(q); o=off(q,d,closed); i_=off(q,-back,closed); n=len(q); K=range(n if closed else n-1)
    for z in Z:
        V=np.r_[np.c_[o,np.full(n,z)],np.c_[o,np.full(n,z+h)],np.c_[i_,np.full(n,z+h)],np.c_[i_,np.full(n,z)]]; F=[]
        for i in K: j=(i+1)%n; F+=[[i,j,n+j,n+i],[n+i,n+j,2*n+j,2*n+i]]+([[3*n+i,3*n+j,j,i]] if fine else [])
        if not closed: F+=[[3*n,0,n,2*n],[n-1,4*n-1,3*n-1,2*n-1]]
        g.add(V,F,None,I[mat],rnd)
def levels(z0,z1,fh,gaps=()): return [z for z in np.arange(z0,z1-.2,fh) if not any(a<=z<b for a,b in gaps)]
def bentslab(g,s,fine):
    """a slab that stands above the roof: its line is the outer face, w its depth, top the height at each corner, crown where the pale glass starts"""
    q=A_(s['q']); w=s['w']; n=len(q); t=A_(s['top']); p=off(q,-w,False); zc=s['crown']; fo=s.get('foot',zc); P=np.r_[q,p[::-1]]; T_=np.r_[t,t[::-1]]; rows=int(np.ceil((t.max()-zc)/2.)); m=len(P)
    skin(g,P,zc,T_,'crownglass',2.,1.5,zc,rnd=min(rows,30)/31.+.005)
    if fo<zc: skin(g,P,fo,zc,'deepglass',3.2,1.5)
    zr=T_-(1.1 if fine else .05); F=[[i,i+1,m-2-i,m-1-i] for i in range(n-1)]; g.add(np.c_[P,zr],F,None,I['sheetgrey'],.35)
    if not fine: return
    skin(g,off(P,-.35)[::-1],zr[::-1],T_[::-1],'crownglass',2.,1.5,zc,rnd=.3); r=off(P,-.35); g.add(np.r_[np.c_[P,T_],np.c_[r,T_]],[[i,(i+1)%m,m+(i+1)%m,m+i] for i in range(m)],None,I['zincsteel'],.6)   # rim of the parapet
    for i in range(n-1):   # steel grating over the plant on the roof
        a,b,c,d=q[i],q[i+1],p[i+1],p[i]; L=np.linalg.norm(b-a); k=max(1,int(L/1.6)); W=lambda u,v:np.r_[(a+(b-a)*u)*(1-v)+(d+(c-d)*u)*v,t[i]+(t[i+1]-t[i])*u-.45]
        [rod(g,W((j+.5)/k,.06),W((j+.5)/k,.94),.11,'wallpale',4) for j in range(k)]; [rod(g,W(0,v),W(1,v),.16,'wallpale',4) for v in(.1,.5,.9)]
def helipad(g,c,z,r,deck,fine):
    """round landing deck on a braced steel frame"""
    n=28 if fine else 18; lathe(g,[(r-1.2,-.9),(r,-.35),(r,.12),(0,.12)],n,I['cleanwhite'],c=(*c,z),rnd=.7); lathe(g,[(0,-.9),(r-1.2,-.9)],n,I['sheetgrey'],c=(*c,z),rnd=.4)
    B=[A_(c)+np.array([x,y])*r*.66 for x,y in((-1,-1),(1,-1),(1,1),(-1,1))]
    for k in range(4): p,q=B[k],B[(k+1)%4]; rod(g,(*p,deck),(*p,z-.7),.24,'slatepaint',5); rod(g,(*p,z-1.1),(*q,z-1.1),.26,'slatepaint',5); rod(g,(*p,deck+.4),(*((p+q)/2),z-1.1),.15,'slatepaint',4); rod(g,(*q,deck+.4),(*((p+q)/2),z-1.1),.15,'slatepaint',4)
    if fine:
        ring=lambda a,b,m,h:[quad(g,[(c[0]+x*np.cos(s),c[1]+x*np.sin(s),z+h) for x,s in((a,s0),(b,s0),(b,s1),(a,s1))],m) for s0,s1 in zip(np.linspace(0,2*np.pi,29)[:-1],np.linspace(0,2*np.pi,29)[1:])]; ring(r*.52,r*.58,'yellow',.14); ring(r*.90,r*.94,'sheetgrey',.14)
        [quad(g,[(c[0]+x0,c[1]+y0,z+.14),(c[0]+x1,c[1]+y0,z+.14),(c[0]+x1,c[1]+y1,z+.14),(c[0]+x0,c[1]+y1,z+.14)],'sheetgrey') for x0,x1,y0,y1 in((-1.5,-1.0,-1.9,1.9),(1.0,1.5,-1.9,1.9),(-1.,1.,-.25,.25))]
def louvres(g,a,b,z0,z1,mat='blackmetal',o=.06,fine=1):
    """dark air intakes of a plant floor"""
    a,b=A_(a),A_(b); t=(b-a)/np.linalg.norm(b-a); n=np.array([t[1],-t[0]])*o; quad(g,[(*(a+n),z0),(*(b+n),z0),(*(b+n),z1),(*(a+n),z1)],mat,rnd=.3)
def bentslabtower(body,slabs_=(),bands=(),columns=(),dark=(),clad=(),fins=(),blocks=(),pad=None,names=(),fh=3.2):
    """supertall of slabs set back to back. body: [{q outline, z0, z1, roof, bare: edges left open}] glass prisms one above another; slabs_: see bentslab; bands: [{q line, z:[from, to], fh, h, d, gaps}] white floor edges; columns: [{a, b, at:[metres from a], w, h, z, fh, gaps, side}] small openings one above another; dark: [a, b, from, to, material] plant floors; clad: [{a, b, z:[from, to], cols, fh, w, h}] panelled walls with small windows; fins: [{at, to, z, w, d}] upright strips; blocks: [{q, z0, z1, mat, roof}]; pad: {c, z, r, deck}"""
    out=[]
    for fine in(0,1):
        S=H.Scene(); g=S.g('b')
        for b in body:
            q=A_(b['q']); f=b.get('fh',fh); bare=set(b.get('bare',())); n=len(q)
            if bare:
                run=[]
                for i in range(n+1):
                    if i<n and i not in bare: run=run or [q[i]]; run.append(q[(i+1)%n]); continue
                    if len(run)>1: skin(g,run,b['z0'],b['z1'],b.get('mat','deepglass'),f,1.5,closed=False)
                    run=[]
            else: skin(g,q,b['z0'],b['z1'],b.get('mat','deepglass'),f,1.5)
            if b.get('roof'): cap(g,q,b['z1'],b['roof']); skin(g,off(q,-.3)[::-1],b['z1'],b['z1']+.02,'deepglass')
        for s in slabs_: bentslab(g,s,fine)
        for b in bands: slabs(g,b['q'],levels(*b['z'],b.get('fh',fh),b.get('gaps',())),b.get('h',1.25),b.get('d',.45),b.get('mat','wallwhite'),fine)
        for c in columns:
            a,b=A_(c['a']),A_(c['b']); t=(b-a)/np.linalg.norm(b-a); nn=np.array([t[1],-t[0]]); w,h=c['w'],c['h']
            for z in levels(*c['z'],c.get('fh',fh),c.get('gaps',())):
                for u in c['at']:
                    p=a+t*u+nn*.07; e=p+t*w; quad(g,[(*p,z),(*e,z),(*e,z+h),(*p,z+h)],'blackmetal',rnd=.3); s=c.get('side',.45)
                    if s: f=e+t*s; quad(g,[(*e,z),(*f,z),(*f,z+h),(*e,z+h)],'wallpale',rnd=.7)
                    if fine and s: P,Q=p+nn*.5,f+nn*.5; [quad(g,v,'wallpale',rnd=.7) for v in([(*P,z-.25),(*Q,z-.25),(*Q,z),(*P,z)],[(*P,z),(*Q,z),(*f,z),(*p,z)])]
        for a,b,z0,z1,*m in dark: louvres(g,a,b,z0,z1,*m)
        for c in clad:
            a,b=A_(c['a']),A_(c['b']); L=np.linalg.norm(b-a); t=(b-a)/L; nn=np.array([t[1],-t[0]]); z0,z1=c['z']; o=nn*.22; quad(g,[(*(a+o),z0),(*(b+o),z0),(*(b+o),z1),(*(a+o),z1)],c.get('mat','stonepanel'),[(0,z0),(L,z0),(L,z1),(0,z1)],.55); quad(g,[(*a,z0),(*(a+o),z0),(*(a+o),z1),(*a,z1)],c.get('mat','stonepanel')); quad(g,[(*(b+o),z0),(*b,z0),(*b,z1),(*(b+o),z1)],c.get('mat','stonepanel')); quad(g,[(*(a+o),z1),(*(b+o),z1),(*b,z1),(*a,z1)],c.get('mat','stonepanel'))
            if fine and c.get('cols'):
                for z in levels(z0+1.4,z1-2,c.get('fh',fh)):
                    for k in range(c['cols']): p=a+o*1.25+t*(L*(k+.5)/c['cols']-c.get('w',1.)/2); e=p+t*c.get('w',1.); quad(g,[(*p,z),(*e,z),(*e,z+c.get('h',1.5)),(*p,z+c.get('h',1.5))],'smokeglass',[(0,0),(1,0),(1,1),(0,1)],.5)
        for f in fins:
            a,b=A_(f['at']),A_(f['to']); L=np.linalg.norm(b-a); t=(b-a)/L; W=T((*((a+b)/2),(f['z'][0]+f['z'][1])/2),rz=np.arctan2(t[1],t[0])); box(g,(0,0,0),(L,f['d'],f['z'][1]-f['z'][0]),0,I[f.get('mat','wallwhite')],.7,T=W)
        for b in blocks:
            q=A_(b['q']); skin(g,q,b['z0'],b['z1'],b.get('mat','stonepanel'),3.5,1.5); cap(g,q,b['z1']-(.9 if fine else .02),b.get('roof','roof_grey'))
            if fine: skin(g,off(q,-.3)[::-1],b['z1']-.9,b['z1'],'wallpale'); r=off(q,-.3); n=len(q); g.add(np.r_[np.c_[q,np.full(n,b['z1'])],np.c_[r,np.full(n,b['z1'])]],[[i,(i+1)%n,n+(i+1)%n,n+i] for i in range(n)],None,I['zincsteel'],.6)
        if pad: helipad(g,pad['c'],pad['z'],pad['r'],pad['deck'],fine)
        out.append(S)
    return out[0],out[1],[pt(n,x,y,z) for n,x,y,z in names]
KIND=dict(dark=('smokeglass',-1.5,3.),glass=('frostglass',0.,2.2),teal=('deepglass',0.,2.4),white=('wallwhite',.7,0),pale=('stonepanel',.25,0),stone=('floodstone',.1,0))
def tierpodium(tiers,columns=()):
    """podium in tiers with flowing edges. tiers: [{q: outline, z: foot, layers: [[height, kind]] from the foot up, roof: material, par: how far the last layer stands above the roof, ribs}]; columns: [x, y, foot, head, radius]"""
    out=[]
    for fine in(0,1):
        S=H.Scene(); g=S.g('b')
        for t in tiers:
            q=A_(t['q']); q=q if area(q)>0 else q[::-1]; z=t['z']; n=len(q); lay=t['layers']; os_=[KIND[k][1]+(t.get('inset',0.) if k=='dark' else 0) for _,k in lay]
            for i,(h,k) in enumerate(lay):
                mat,_,cell=KIND[k]; o=off(q,os_[i]); skin(g,o,z,z+h,mat,h if cell else 1.,cell or 1.,z,rnd=.55)
                for o2,zz,up in((os_[i-1] if i else os_[i],z,0),(os_[i+1] if i<len(lay)-1 else os_[i],z+h,1)):
                    if o2<os_[i]-.05: b=off(q,o2-.05); V=np.r_[np.c_[o,np.full(n,zz)],np.c_[b,np.full(n,zz)]]; g.add(V,[[j,(j+1)%n,n+(j+1)%n,n+j] if up else [n+j,n+(j+1)%n,(j+1)%n,j] for j in range(n)],None,I[mat if up else 'wallpale'],.5)
                if fine and k in('glass','teal'):   # frames between the panes
                    e=np.r_[o,o[:1]]; s=np.r_[0,np.cumsum(np.hypot(*np.diff(e,axis=0).T))]
                    for u in np.arange(0,s[-1],2.2*2): j=min(np.searchsorted(s,u,'right')-1,n-1); d=(e[j+1]-e[j])/max(s[j+1]-s[j],1e-6); p=e[j]+d*(u-s[j]); box(g,(0,0,h/2),(.10,.22,h),0,I['zincsteel'],.5,T=T((*p,z),rz=np.arctan2(d[1],d[0])))
                z+=h
            par=t.get('par',0.); o=off(q,os_[-1]-.35)
            if t.get('roof'): cap(g,o,z-par,t['roof'])
            if par: skin(g,o[::-1],z-par,z,KIND[lay[-1][1]][0],1.); O=off(q,os_[-1]); g.add(np.r_[np.c_[O,np.full(n,z)],np.c_[o,np.full(n,z)]],[[j,(j+1)%n,n+(j+1)%n,n+j] for j in range(n)],None,I['wallpale'],.6)
        for x,y,a,b,r in columns: lathe(g,[(r,0),(r,b-a)],8 if fine else 6,I['wallwhite'],c=(x,y,a),rnd=.6)
        out.append(S)
    return out[0],out[1],[]
def terrace(beds=(),pools=(),panels=(),tubes=(),drums=(),boxes=(),paved=(),seed=3):
    """what lies on a flat roof or a square. beds: [outline, z, height of the rim, plants per square metre]; pools: [outline, z, material]; panels: [x, y, z, turn, rows, length] solar panels; tubes: [points, radius, material] slides and frames; drums: [x, y, z, radius, height, material]; boxes: [x, y, z, width, depth, height, turn, material]; paved: [outline, z, material]"""
    out=[]; k_=np.random.default_rng(seed)
    from shapely.geometry import Polygon,Point
    spots=[]
    for q,z,h,n in beds:
        P=Polygon(q); x0,y0,x1,y1=P.bounds
        for _ in range(int(P.area*n)):
            p=(k_.uniform(x0,x1),k_.uniform(y0,y1))
            if P.buffer(-.7).contains(Point(p)): spots.append((*p,z+h-.1,k_.uniform(.7,1.5),k_.uniform(0,6.28)))
    for fine in(0,1):
        S=H.Scene(); g=S.g('b')
        for q,z,mat in paved: q=A_(q); cap(g,q if area(q)>0 else q[::-1],z,mat)
        for q,z,h,_ in beds:
            q=A_(q); q=q if area(q)>0 else q[::-1]; n=len(q); r=off(q,-.28); prismwall(g,q,z,z+h,'wallpale'); g.add(np.r_[np.c_[q,np.full(n,z+h)],np.c_[r,np.full(n,z+h)]],[[i,(i+1)%n,n+(i+1)%n,n+i] for i in range(n)],None,I['wallpale'],.6); cap(g,r,z+h-.06,'lawn')
        for q,z,*mat in pools:
            q=A_(q); q=q if area(q)>0 else q[::-1]; n=len(q); o=off(q,.55); g.add(np.r_[np.c_[o,np.full(n,z+.16)],np.c_[q,np.full(n,z+.16)]],[[i,(i+1)%n,n+(i+1)%n,n+i] for i in range(n)],None,I['cleanwhite'],.7); prismwall(g,o,z-.1,z+.16,'cleanwhite'); cap(g,q,z+.10,mat[0] if mat else 'resortpool')
        for x,y,z,t,rows,L in panels:
            for i in range(rows): W=T((x,y,z),rz=np.radians(t))@T((0,(i-(rows-1)/2)*2.1,.75),rx=.32); box(g,(0,0,0),(L,1.7,.07),0,I['navy'],.3,T=W); [box(g,(u,0,-.4),(.08,1.3,.7),0,I['zincsteel'],.5,T=W) for u in((-L*.42,0,L*.42) if fine else ())]
        for P,r,mat in tubes: P=A_(P); a=np.linspace(0,2*np.pi,9 if fine else 6)[:-1]; sweep(g,np.c_[np.cos(a)*r,np.sin(a)*r],P,I[mat],rnd=.6)
        for x,y,z,r,h,mat in drums: lathe(g,[(r,0),(r,h-.25),(r+.25,h-.25),(r+.25,h),(0,h)],20 if fine else 12,I[mat],c=(x,y,z),rnd=.6)
        for x,y,z,w,d,h,t,mat in boxes: box(g,(0,0,h/2),(w,d,h),0,I[mat],.5,T=T((x,y,z),rz=np.radians(t)))
        m=M(); w=np.random.default_rng(5)
        for t in np.linspace(0,2*np.pi,15 if fine else 8)[:-1]: a=w.uniform(.2,1.1); c=np.array([np.cos(t)*np.cos(a)*.42,np.sin(t)*np.cos(a)*.42,.34+np.sin(a)*.30]); u=np.array([-np.sin(t),np.cos(t),0])*.34; v=np.array([-np.cos(t)*np.sin(a),-np.sin(t)*np.sin(a),np.cos(a)])*.34; m.add([c-u-v,c+u-v,c+u+v,c-u+v],[[0,1,2,3]],[[(0,0),(1,0),(1,1),(0,1)]],I['leaf'],w.random())
        S.lib['roofshrub']=('m',m)
        for x,y,z,s,a in spots: S.put('roofshrub',[T((x,y,z),rz=a,s=(s,s,s))])
        out.append(S)
    return out[0],out[1],[]
def prismwall(g,q,z0,z1,mat):
    q=A_(q); n=len(q); g.add(np.r_[np.c_[q,np.full(n,z0)],np.c_[q,np.full(n,z1)]],[[i,(i+1)%n,n+(i+1)%n,n+i] for i in range(n)],None,I[mat],.5)
MAKE=dict(bentslabtower=bentslabtower,tierpodium=tierpodium,terrace=terrace)
def glassblock(q,z,n,fh=3.5,low=1.2,pav=None,boxes=0,seed=2,piers=(),glass='deepglass'):
    """block of glass storeys between thin pale floor edges with white piers at its corners, white framed bays here and there and a garden with a covered lookout on the roof. q: outline, n: storeys, glass: material of the storeys, pav: [x, y, width, depth, turn] of the roof house, piers: corners that carry a pier"""
    out=[]; q=A_(q); q=q if area(q)>0 else q[::-1]; h=n*fh+low; m=len(q)
    for fine in(0,1):
        S=H.Scene(); g=S.g('b'); r=np.random.default_rng(seed); skin(g,q,z-3,z+h,glass,fh,1.6,z+low); slabs(g,q,[z+low+k*fh-.2 for k in range(n)],.30,.34,'wallpale',fine,True); slabs(g,q,[z+h-.35],1.0,.5,'wallwhite',1,True)
        for i in(piers or range(m)): p=q[i]; u=p-q[i-1]; u=u/np.linalg.norm(u); box(g,(0,0,h/2),(1.3,1.3,h),0,I['wallwhite'],.6,T=T((*p,z),rz=np.arctan2(u[1],u[0])))
        for i in range(m):
            a,b=q[i],q[(i+1)%m]; L=np.linalg.norm(b-a); t=(b-a)/max(L,1e-6)
            if L<9: continue
            for k in range(1,n):
                for u in np.arange(2.5,L-4.5,4.8):
                    if r.random()>boxes: continue
                    W=T((*(a+t*(u+1.9)),z+low+k*fh+fh/2),rz=np.arctan2(t[1],t[0])); [box(g,(x,-.45,y),(w,.9,d),0,I['wallwhite'],.6,T=W) for x,y,w,d in((0,fh*.42,3.8,.28),(0,-fh*.42,3.8,.28),(-1.8,0,.28,fh*.84),(1.8,0,.28,fh*.84))]
        cap(g,off(q,-.4),z+h+.1,'redpaver'); o=off(q,-2.2)
        for i in range(m):   # planted strip behind the edge
            a,b=o[i],o[(i+1)%m]; t=(b-a)/max(np.linalg.norm(b-a),1e-6); nn=np.array([-t[1],t[0]])
            if np.linalg.norm(b-a)>7: a,b=a+t*2.4,b-t*2.4; P=[(*a,z+h+.55),(*b,z+h+.55),(*(b+nn*2.6),z+h+.55),(*(a+nn*2.6),z+h+.55)]; quad(g,P,'lawn'); prismwall(g,[p[:2] for p in P],z+h+.1,z+h+.55,'wallpale')
        if pav: x,y,w,d,a=pav; W=T((x,y,z+h),rz=np.radians(a)); box(g,(0,0,1.7),(w*.72,d*.72,3.4),0,I['smokeglass'],.5,T=W); box(g,(0,0,4.6),(w,d,.45),0,I['cleanwhite'],.7,T=W); box(g,(0,0,3.5),(w*.8,d*.8,.35),0,I['sheetgrey'],.5,T=W); [box(g,(sx*w*.44,sy*d*.44,2.2),(.3,.3,4.4),0,I['wallpale'],.5,T=W) for sx in(-1,1) for sy in(-1,1)]
        out.append(S)
    return out[0],out[1],[]
def ringwalk(c=(0,0),r0=6.4,r1=10.,h=2.6,z=0.,legs=16):
    """round concrete walk on a wall with a garden in the middle"""
    out=[]
    for fine in(0,1):
        S=H.Scene(); g=S.g('b'); n=48 if fine else 24; lathe(g,[(r0+.5,-.3),(r0+.5,h-.5),(r0,h-.5),(r0,h+.5),(r0+.25,h+.5),(r0+.25,h),(r1-.25,h),(r1-.25,h+.5),(r1,h+.5),(r1,h-.5),(r1-.7,h-.5),(r1-.7,-.3)][::-1],n,I['concrete'],c=(*c,z),rnd=.6,smooth=False,cap=False); a=np.linspace(0,2*np.pi,n+1)[:-1]; cap(g,np.c_[c[0]+(r0+.5)*np.cos(a),c[1]+(r0+.5)*np.sin(a)],z+.12,'lawn'); out.append(S)
    return out[0],out[1],[]
MAKE.update(glassblock=glassblock,ringwalk=ringwalk)
def fishingboats(at,seed=3):
    """small working boats at a quay: x, y, z of the water, heading in degrees, length, paint of the hull"""
    S=H.Scene(); used={}
    for x,y,z,a,l,c in at:
        k='boat_'+c
        if k not in used:
            m=M(); used[k]=1; X=np.linspace(-1,1,9); W=.17*np.clip(1.25-np.clip(X+.1,0,2)**2.2,.06,1)*np.where(X<-.9,.86,1); Hh=.10+.055*np.clip(X,0,1)**2+.012*np.clip(-X,0,1)
            for s in(-1,1): grid(m,np.stack([np.c_[X*.5*.94,s*W*.62,0*X-.05],np.c_[X*.5,s*W,Hh]],1),I[c],smooth=False,rnd=.6,flip=s>0); grid(m,np.stack([np.c_[X*.5,s*W,Hh],np.c_[X*.5,s*W*.88,Hh+.004]],1),I['cleanwhite'],smooth=False,rnd=.7,flip=s>0); grid(m,np.stack([np.c_[X*.5,s*W*.88,Hh],np.c_[X*.5,s*W*.84,Hh-.035]],1),I['cleanwhite'],smooth=False,rnd=.5,flip=s>0)
            grid(m,np.stack([np.c_[X*.5,-W*.86,Hh-.035],np.c_[X*.5,W*.86,Hh-.035]],1),I['mintpaint'],smooth=False,rnd=.5,flip=True); quad(m,[(-.47,-.09,-.05),(-.47,.09,-.05),(-.5,W[0],Hh[0]),(-.5,-W[0],Hh[0])][::-1],c)
            box(m,(-.20,0,.17),(.24,.19,.15),0,I['wallwhite'],.7); box(m,(-.20,0,.255),(.29,.23,.018),0,I['skypaint'],.6); box(m,(-.078,0,.195),(.006,.16,.055),0,I['smokeglass'],.4); box(m,(-.20,0,.195),(.16,.194,.05),0,I['smokeglass'],.4); rod(m,(-.26,0,.26),(-.26,0,.50),.007,'wallpale',4); rod(m,(.22,0,.09),(.22,0,.34),.007,'wallpale',4); rod(m,(-.26,0,.46),(.22,0,.33),.003,'wallpale',3); S.lib[k]=('m',m)
        S.put(k,[T((x,y,z),rz=np.radians(a),s=(l,l,l))])
    return S,None,[]
MAKE.update(fishingboats=fishingboats)
def coveredwalk(line,w=3.2,h=3.9):
    """long flat roof on slim posts over a footpath: x, y, z of the ground"""
    out=[]; C=A_(line); s=np.r_[0,np.cumsum(np.hypot(*np.diff(C[:,:2],axis=0).T))]; d=np.gradient(C[:,:2],axis=0); d/=np.linalg.norm(d,axis=1)[:,None]; N=np.c_[-d[:,1],d[:,0]]; top=C[:,2]+h
    for fine in(0,1):
        S=H.Scene(); g=S.g('b'); sec=[(-w/2,0),(w/2,0),(w/2,.32),(-w/2,.32),(-w/2,0)]; grid(g,np.stack([np.c_[C[:,:2]+N*o,top+z] for o,z in sec],1),I['wallwhite'],smooth=False,rnd=.6,flip=True)
        for i in(0,-1): p=C[i,:2]; quad(g,[(*(p+N[i]*o),top[i]+z) for o,z in sec[:4]][::1 if i else -1],'wallwhite')
        for u in np.arange(1.,s[-1],6.):
            for o in(-w/2+.35,w/2-.35): p=np.array([np.interp(u,s,C[:,k]+(N[:,k]*o if k<2 else 0)) for k in range(3)]); rod(g,p-[0,0,.3],p+[0,0,h],.09,'wallpale',5 if fine else 4)
        out.append(S)
    return out[0],out[1],[]
def ovalroof(at):
    """thin oval roofs on a ring of slanting posts: x, y, z of the ground, half length, half width, heading, height"""
    out=[]
    for fine in(0,1):
        S=H.Scene(); g=S.g('b')
        for x,y,z,a,b,t,h in at:
            n=32 if fine else 18; u=np.linspace(0,2*np.pi,n+1)[:-1]; c,s=np.cos(np.radians(t)),np.sin(np.radians(t)); P=lambda k,zz:np.c_[x+k*(a*np.cos(u)*c-b*np.sin(u)*s),y+k*(a*np.cos(u)*s+b*np.sin(u)*c),np.full(n,z+zz)]; R=np.stack([P(0.,h-.1),P(.9,h-.1),P(1.,h+.15),P(1.,h+.4),P(.93,h+.5),P(0.,h+.62)],1); R=np.r_[R,R[:1]]; grid(g,R,I['cleanwhite'],smooth=False,rnd=.7,flip=True)
            for k in range(0,n,n//6): p,q=P(.42,-.2)[k],P(.66,h)[k]; rod(g,p,q,.13,'wallpale',5)
        out.append(S)
    return out[0],out[1],[]
MAKE.update(coveredwalk=coveredwalk,ovalroof=ovalroof)
def sandstrip(rows,walk=0):
    """beach past the detailed square: cross sections from the water up to the walk behind it, each a list of x, y, z. walk: how many points at the end of a section belong to the paved walk"""
    S=H.Scene(); g=S.g('b'); P=np.array(rows,float); n=P.shape[1]-walk; grid(g,P[:,:n],I['farsand'],smooth=True,rnd=.15,flip=True)
    if walk: grid(g,P[:,n-1:],I['concrete'],smooth=False,rnd=.7,flip=True)
    return S,None,[]
MAKE.update(sandstrip=sandstrip)
