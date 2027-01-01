"""Hotels behind a city beach with the walls each of them really has, the pavilions and gardens in front of them, what stands on the sand in the bathing season, and the tall flats past the end of the bay.
Makers follow landmarks.py: local axes front = -Y, x right, z up, metres, returning (far, near, parts)."""
import numpy as np, hanok as H
from kit import *
from parts import I
from sights import rod, branch
from seafront import KINDS, quad, pane, bar, wall, shops, cap, disc, rooftop
from supertall import off, A_, skin, slabs, prismwall
def ccw(q): q=A_(q); return q if area(q)>0 else q[::-1]
# width of a bay, share of a storey that is sill, width of a pier, how far both stand out, panes in a bay and in a storey
KINDS.update(cell=(4.0,.30,1.05,.95,2,1),cellside=(3.4,.34,1.3,.5,1,1),crowngrid=(3.5,.36,1.05,.75,2,1),thinband=(5.2,.14,0.,.14,4,1),loggia=(4.3,.24,.42,1.35,3,1),bigframe=(6.6,.16,.62,.85,5,1),slot=(2.9,.42,1.55,.35,1,1),longband=(9.,.50,0.,.22,7,1),blackband=(3.2,.30,.12,.12,3,1),finwall=(3.5,0.,.85,.6,2,3))
def chequer(g,a,b,z0,n,fh,fine,r,mats=('aquaglass','iceglass','wallwhite','deepglass'),p=(.28,.40,.18,.14),w=1.3,rows=1):
    """glass wall whose panes change from clear to blue to white without any order"""
    a,b=A_(a),A_(b); L=np.linalg.norm(b-a); k=1; m=max(1,int(round(L/w))); v=n*rows//k; h=n*fh/v; u=np.linspace(0,1,m+1); M_=r.choice(len(mats),(v,m),p=p); pane(g,a,b,z0,z0+n*fh,'smokeglass',m,v,.4)
    for j in range(v):
        for i in range(m): A,B=a+(b-a)*u[i],a+(b-a)*u[i+1]; pane(g,A,B,z0+j*h+.05,z0+(j+1)*h-.05,mats[M_[j,i]],k,k,r.random(),.06)
    if fine: [bar(g,a+(b-a)*(x-.0009),a+(b-a)*(x+.0009),z0,z0+n*fh,.12,'zincsteel',0) for x in u[1:-1]]
    [bar(g,a,b,z,z+.14,.13,'zincsteel',0) for z in np.arange(z0,z0+n*fh,fh*(1 if fine else 2))]; bar(g,a,b,z0+n*fh-.2,z0+n*fh+.9,.16,'wallwhite',1,.6,True,.3)
def lattice(g,a,b,z0,z1,w=4.6,r=.17,mat='cleanwhite',o=.55,glass='smokeglass'):
    """dark glass behind crossed white struts"""
    a,b=A_(a),A_(b); L=np.linalg.norm(b-a); t=(b-a)/L; n=np.array([t[1],-t[0]])*o; m=max(1,int(round(L/w))); pane(g,a,b,z0,z1,glass,m*3,2,.4); P=lambda u,z:(*(a+(b-a)*u+n),z)
    for i in range(m): rod(g,P(i/m,z0),P((i+1)/m,z1),r,mat,4); rod(g,P((i+1)/m,z0),P(i/m,z1),r,mat,4)
    [rod(g,P(0,z),P(1,z),r*1.1,mat,4) for z in(z0+.1,z1)]
def smallholes(g,a,b,z0,n,fh,mat,glass,bay=3.2,w=1.1,h=1.4,fine=1,rail=.9):
    """plain wall with one small window to a bay"""
    a,b=A_(a),A_(b); L=np.linalg.norm(b-a); t=(b-a)/L; quad(g,[(*a,z0),(*b,z0),(*b,z0+n*fh+rail),(*a,z0+n*fh+rail)],mat); m=max(1,int(L/bay)); w=min(w,L*.6)
    for i in range(m):
        c=a+t*(L*(i+.5)/m)
        if fine: [pane(g,c-t*w/2,c+t*w/2,z0+k*fh+fh*.34,z0+k*fh+fh*.34+h,glass,1,1,.5,.04) for k in range(n)]
        else: pane(g,c-t*w/2,c+t*w/2,z0+fh*.34,z0+n*fh-fh*.3,glass,1,n,.5,.04)
def side(g,a,b,z0,n,fh,s,fine,r):
    k=s[0]
    if k=='chequer': chequer(g,a,b,z0,n,fh,fine,r,*s[1:])
    elif k=='lattice': lattice(g,a,b,z0,z0+n*fh)
    elif k=='holes': smallholes(g,a,b,z0,n,fh,s[1],s[2],fine=fine)
    elif k=='blank': quad(g,[(*a,z0),(*b,z0),(*b,z0+n*fh+.9),(*a,z0+n*fh+.9)],s[1])
    else: wall(g,a,b,z0,n,fh,k,s[1],s[2],fine,.5)
def hotelblocks(blocks,seed=5):
    """hotels, each wall as photographs show it. blocks: {q: outline, z: foot, up: height above it where the storeys start, n: storeys, fh: height of one, all: [kind, wall, glass] for every side, sides: {number of a side: [kind, wall, glass]}, low: what the first floors look like, shop: sides with shop fronts, face: direction of the front in degrees, roof, top, add: [x, y, z, width, depth, height, turn, material] boxes on the roof or beside it}"""
    out=[]
    for fine in(0,1):
        S=H.Scene(); g=S.g('b'); r=np.random.default_rng(seed)
        for b in blocks:
            q=ccw(b['q']); z=b['z']; up=b.get('up',0.); m=len(q); fh=b.get('fh',3.4); z1=z+up+b['n']*fh; sd=b.get('sides',{}); lo=b.get('low',['blank','concrete'])
            for i in range(m):
                A,B=q[i],q[(i+1)%m]; L=np.linalg.norm(B-A)
                if L<.4: continue
                quad(g,[(*A,z-3),(*B,z-3),(*B,z),(*A,z)],'concrete')
                if up>0: shops(g,A,B,z,up,fine,r) if i in b.get('shop',()) and L>3 else side(g,A,B,z,1,up-.9,lo,fine,r) if lo[0]!='blank' else quad(g,[(*A,z),(*B,z),(*B,z+up),(*A,z+up)],lo[1])
                s=sd.get(str(i),b['all']); s=['blank',s[1]] if L<1.6 and s[0]!='chequer' else s; side(g,A,B,z+up,b['n'],fh,s,fine,r)
            cap(g,q,z1+.02,b.get('roof','roof_grey')); f=np.radians(b.get('face',-90.)); 
            if b.get('top') is not None: rooftop(g,q,z1,-np.array([np.cos(f),np.sin(f)]),fine,r,b['top'],b.get('col',b['all'][1] if len(b['all'])>1 and isinstance(b['all'][1],str) else 'wallpale'))
            for x,y,h0,w,d,h,a,mt in b.get('add',()): W=T((x,y,z+h0+h/2),rz=np.radians(a)); box(g,(0,0,0),(w,d,h),0,I[mt],.5,T=W)
        out.append(S)
    return out[0],out[1],[]
def bracedblock(q,z,n=13,fh=3.4,base=10.,pav=(),seed=3,louvres=17.):
    """glass block over a dark foot that is wrapped in crossed white struts. The storeys are of one dark blue glass, every other one a little greyer and standing out a little, with a thin pale edge between them; columns of grey louvres run up the wall. Pergolas and planting on the roof. louvres: metres from one column to the next, pav: [x, y, width, depth, turn] of the pergolas"""
    out=[]; q=ccw(q); m=len(q); z1=z+base+n*fh; qs=(q,off(q,.38))
    for fine in(0,1):
        S=H.Scene(); g=S.g('b'); r=np.random.default_rng(seed)
        for i in range(m):
            a,b=q[i],q[(i+1)%m]; L=np.linalg.norm(b-a); quad(g,[(*a,z-3),(*b,z-3),(*b,z),(*a,z)],'concrete')
            if L<.4: continue
            t=(b-a)/L; pane(g,a,b,z+base,z1,'deepglass',max(1,int(L/1.5)),n,.5)
            if L>5: pane(g,a,b,z,z+2.9,'deepglass',max(1,int(L/2.4)),1,.3); lattice(g,a,b,z+2.9,z+base,max(7.4,L/max(1,round(L/8.6))),.11,'wallpale',.55,'deepglass')
            else: pane(g,a,b,z,z+base,'smokeglass',2,3,.4)
            c=int(round(L/louvres)) if L>9 else 0; w=1.6
            for k in range(n):
                A,B=qs[k%2][i],qs[k%2][(i+1)%m]; zz=z+base+k*fh; pane(g,A,B,zz+.08,zz+fh-.08,'bayglass',max(1,int(round(L/1.15))),1,(.76,.24)[(k+(r.random()<.14))%2]+.2*(r.random()-.5),.05)
                for v in range(c): p=A+(B-A)*(v+.5)/c; bar(g,p-t*w/2,p+t*w/2,zz+.2,zz+fh-.2,.14,'postgrey',0); fine and bar(g,p-t*.05,p+t*.05,zz+.2,zz+fh-.2,.17,'zincsteel',0)
        slabs(g,q,[z+base+k*fh-.09 for k in range(n)],.13,.50,'sheetgrey',fine,True); slabs(g,q,[z1-.2],.9,.4,'zincsteel',1,True); slabs(g,q,[z+base-.5],.7,.9,'cleanwhite',1,True); cap(g,off(q,-.3),z1+.05,'redpaver')
        o=off(q,-2.4); rr=np.random.default_rng(seed+9)
        for i in range(m):
            a,b=o[i],o[(i+1)%m]; L=np.linalg.norm(b-a)
            for u in np.arange(1.5,L-1.,1.9 if fine else 3.8):
                p=a+(b-a)*u/L; h=rr.uniform(.8,1.7); lathe(g,[(.25,0),(h*.62,h*.35),(h*.55,h*.75),(.1,h)],6,I['blackpine' if rr.random()<.5 else 'leaf2'],c=(*p,z1+.1),rnd=rr.random())
        for x,y,w,d,a in pav:
            W=T((x,y,z1),rz=np.radians(a)); box(g,(0,0,2.),(w*.55,d*.5,4.),0,I['smokeglass'],.5,T=W); box(g,(0,0,4.5),(w,d,.3),0,I['sheetgrey'],.5,T=W); [box(g,(sx*w*.42,sy*d*.4,2.2),(.24,.24,4.4),0,I['zincsteel'],.5,T=W) for sx in(-1,0,1) for sy in(-1,1)]
            if fine: [box(g,(0,v,4.72),(w+1.,.16,.2),0,I['wallpale'],.5,T=W) for v in np.linspace(-d/2,d/2,9)]
        out.append(S)
    return out[0],out[1],[]
def domecentre(q,drum=(-3.,-5.5,8.2),z=0.,tower=(10.6,14.,2.6)):
    """visitor centre on a beach walk: a round front of three storeys in white and pale blue, a square wing in steps behind it, a green dome on the roof and a stair tower with a round window. q: outline of the wing, drum: x, y, radius"""
    out=[]; q=ccw(q); x,y,R=drum
    for fine in(0,1):
        S=H.Scene(); g=S.g('b'); n=14 if fine else 12
        for k in range(3):
            r=R-k*.55; h=3.5*k; ring=lambda a,b,ro,mt,rn=.5:lathe(g,[(ro,z+a),(ro,z+b)],n,I[mt],c=(x,y,0),smooth=False,cap=False,rnd=rn)
            ring(h-(1. if k==0 else 0),h+1.05,r,'paleaqua'); ring(h+1.05,h+3.0,r-.16,'aquaglass'); lathe(g,[(r-.2,z+h+3.),(r+.14,z+h+3.),(r+.14,z+h+3.5),(r-.7,z+h+3.52)],n,I['wallwhite'],c=(x,y,0),smooth=False,cap=False,rnd=.6)
            for t in np.arange(n)*2*np.pi/n+np.pi/n: c=np.array([x+(r-.12)*np.cos(t)*np.cos(np.pi/n),y+(r-.12)*np.sin(t)*np.cos(np.pi/n)]); box(g,(0,0,z+h+2.),(.34,.5,2.),0,I['wallwhite'],.6,T=T((*c,0),rz=t+np.pi/2))
        a=np.linspace(0,2*np.pi,n+1)[:-1]; cap(g,np.c_[x+(R-1.1)*np.cos(a),y+(R-1.1)*np.sin(a)],z+10.45,'roof_grey'); lathe(g,[(4.4,z+10.4),(4.4,z+11.3),(4.1,z+12.6),(3.0,z+14.),(1.5,z+14.9),(0,z+15.2)],12,I['copper'],c=(x,y,0),smooth=True,rnd=.5); [rod(g,(x+4.42*np.cos(t),y+4.42*np.sin(t),z+11.3),(x+3.05*np.cos(t),y+3.05*np.sin(t),z+14.05),.09,'wallpale',3) for t in np.arange(12)*np.pi/6]
        m=len(q)
        for i in range(m):
            A,B=q[i],q[(i+1)%m]
            if np.linalg.norm(B-A)<.3: continue
            quad(g,[(*A,z-2),(*B,z-2),(*B,z),(*A,z)],'concrete'); wall(g,A,B,z,3,3.6,'thinband' if np.linalg.norm(B-A)<4 else 'grid','paleaqua','aquaglass',fine,.5)
        cap(g,q,z+10.85,'roof_grey'); tx,ty,tr=tower; lathe(g,[(tr,z-1),(tr,z+14.2),(tr*.8,z+15.4),(0,z+15.9)],12,I['wallpale'],c=(tx,ty,0),smooth=True,rnd=.5)
        for t in(-1.57,.2,2.4): c=np.array([np.cos(t),np.sin(t)]); W=frame((tx+c[0]*tr*.98,ty+c[1]*tr*.98,z+12.6),(-c[1],c[0],0),(0,0,1),(c[0],c[1],0)); d=M(); lathe(d,[(1.,0),(1.,.12),(.72,.16),(.72,.1),(0,.1)],10,I['wallwhite']); lathe(d,[(0,.13),(.7,.13)][::-1],10,I['smokeglass']); g.merge(d,W)
        box(g,(x+7.5,y+9.5,z+12.),(6.,3.4,2.2),0,I['paleaqua'],.5); box(g,(x+7.5,y+7.2,z+12.9),(6.,1.6,.16),0,I['skypaint'],.6,T=T(rx=0)); out.append(S)
    return out[0],out[1],[]
def leafpavilion(leaf,oval=(0.,9.,12.2,10.8,0.),tent=(26.,6.,10.5,9.,0.),z=0.):
    """entrance to an aquarium under the ground: a red roof bent like a leaf over glass, a broad cream disc with a dark ring on a round hall, and a square white sheet over the way down. leaf: outline of the glass below the red roof; oval: x, y, half length, half width, turn"""
    from shapely.geometry import Polygon; out=[]; q=ccw(leaf); L_=np.array(Polygon(q).buffer(1.5,join_style=1).simplify(.25).exterior.coords)[:-1]; L_=ccw(L_); c=q.mean(0)
    top=lambda p:z+5.6+2.7*np.clip((p[...,0]-q[:,0].min())/np.ptp(q[:,0]),0,1)**1.3
    for fine in(0,1):
        S=H.Scene(); g=S.g('b'); m=len(q); n=len(L_)
        for i in range(m):
            A,B=q[i],q[(i+1)%m]; quad(g,[(*A,z-1),(*B,z-1),(*B,z+.5),(*A,z+.5)],'concrete'); e=np.linalg.norm(B-A); quad(g,[(*A,z+.5),(*B,z+.5),(*B,top(B)),(*A,top(A))],'smokeglass',[(0,0),(max(1,round(e/1.6)),0),(max(1,round(e/1.6)),2),(0,2)]); rod(g,(*A,z),(*A,top(A)),.13,'wallpale',5)
        f,_=tri(L_); f=[list(t) if area(L_[list(t)])>0 else list(t)[::-1] for t in f]; V=np.c_[L_,top(L_)]; k=1.+.0*V[:,2]; g.add(V+[0,0,.42],f,None,I['leafred'],.5); g.add(V,[t[::-1] for t in f],None,I['wallpale'],.4); g.add(np.r_[V,V+[0,0,.42]],[[i,(i+1)%n,n+(i+1)%n,n+i] for i in range(n)],None,I['cleanwhite'],.6)
        x,y,a,b,t=oval; w=28 if fine else 18; u=np.linspace(0,2*np.pi,w+1)[:-1]; E=lambda s,h:np.c_[x+a*s*np.cos(u),y+b*s*np.sin(u),np.full(w,z+h)]; ring=lambda P,Q,mt,rn=.5:g.add(np.r_[P,Q],[[i,(i+1)%w,w+(i+1)%w,w+i] for i in range(w)],None,I[mt],rn)
        ring(E(.70,-1.),E(.70,5.),'smokeglass'); ring(E(.62,5.),E(1.,5.3),'wallpale',.4) if 0 else ring(E(1.,5.3),E(.62,5.),'wallpale',.4); ring(E(1.,5.3),E(1.01,5.75),'cleanwhite',.7); ring(E(1.01,5.75),E(.95,5.95),'cleanwhite',.7); ring(E(.95,5.95),E(.50,6.75),'discream'); ring(E(.50,6.77),E(.23,7.1),'slateviolet'); ring(E(.23,7.1),E(.2,7.9),'discream'); g.add(np.r_[E(.2,7.9),[(x,y,z+8.1)]],[[i,(i+1)%w,w] for i in range(w)],None,I['discream'],.6)
        for s in u[::2 if fine else 3]: rod(g,(x+a*.74*np.cos(s),y+b*.74*np.sin(s),z-.5),(x+a*.93*np.cos(s),y+b*.93*np.sin(s),z+5.4),.16,'wallpale',5)
        if fine: [rod(g,(x+a*.95*np.cos(s),y+b*.95*np.sin(s),z+5.98),(x+a*.5*np.cos(s),y+b*.5*np.sin(s),z+6.79),.05,'cleanwhite',3) for s in u]
        x,y,a,b,t=tent; W=T((x,y,z),rz=np.radians(t)); P=[(-a/2,-b/2,4.6),(a/2,-b/2,4.6),(a/2,b/2,4.6),(-a/2,b/2,4.6),(0,0,6.6)]; g.add((np.c_[np.array(P),np.ones(5)]@W.T)[:,:3],[[0,1,4],[1,2,4],[2,3,4],[3,0,4]],None,I['cleanwhite'],.8); box(g,(0,0,4.45),(a,b,.35),0,I['cleanwhite'],.7,T=W); [box(g,(sx*a*.46,sy*b*.46,2.2),(.3,.3,4.4),0,I['cleanwhite'],.6,T=W) for sx in(-1,1) for sy in(-1,1)]; box(g,(0,0,1.6),(a*.7,b*.7,3.2),0,I['smokeglass'],.5,T=W)
        out.append(S)
    return out[0],out[1],[]
def bathingsand(fields=(),shades=(),booths=(),huts=(),seed=4):
    """what stands on a beach only while bathing is open: fields of parasols in close rows, loose ones, canopied counters with piles of rubber rings, and lookouts of the lifeguards. Every name starts with `summer`, which the viewer shows in that season alone. fields: {o: corner, u, v: steps between parasols along and across, n: [along, across], k: colour, z: [height at the four corners]}; shades: x, y, z, colour; booths and huts: x, y, z, heading in degrees"""
    S=H.Scene(); r=np.random.default_rng(seed); TONE=dict(navy=('cleanwhite','navy'),sky=('cleanwhite','skycloth'),rose=('cleanwhite','rosecloth'),violet=('indigocloth','indigocloth'),white=('cleanwhite','paleaqua'))
    MORE=dict(red=('postred','postred'),candy=('cleanwhite','postred'),sand=('ringorange','beigepaint'),green=('postgreen','jadepaint'),mint=('paleaqua','mintpaint'),deep=('navy','indigocloth')); TONE.update({k:MORE[k] for k in sorted({f['k'] for f in fields}|{a[3] for a in shades}) if k in MORE})
    for k,(a,b) in TONE.items():
        m=M(); t=np.arange(8)*np.pi/4; R=np.c_[1.12*np.cos(t),1.12*np.sin(t),np.full(8,1.72)]
        for i in range(8): m.add([R[i],R[(i+1)%8],(0,0,2.18)],[[0,1,2]],None,I[a if i%2 else b],.6)
        rod(m,(0,0,-.2),(0,0,2.15),.035,'cleanwhite',3); m.add([(-.1,-.85,.06),(1.75,-.85,.06),(1.75,.85,.06),(-.1,.85,.06)],[[0,1,2,3]],None,I['skycloth' if k=='white' else 'slatepaint' if k=='deep' else 'cleanwhite'],.5); S.lib['summer'+k]=('m',m)
    put={k:[] for k in TONE}
    for f in fields:
        o,u,v=[A_(f[k]) for k in('o','u','v')]; nu,nv=f['n']; z=f['z']; h=np.arctan2(u[1],u[0])
        for i in range(nu):
            for j in range(nv):
                if r.random()<.02: continue
                a,b=i/max(nu-1,1),j/max(nv-1,1); p=o+u*i+v*j+r.normal(0,.05,2); put[f['k']].append(T((*p,(z[0]*(1-a)+z[1]*a)*(1-b)+(z[2]*(1-a)+z[3]*a)*b),rz=h+r.normal(0,.05)))
    for x,y,z,k in shades: put[k].append(T((x,y,z),rz=r.random()*6.3))
    [S.put('summer'+k,v) for k,v in put.items() if v]
    m=M(); [box(m,(sx*1.9,sy*1.4,1.2),(.08,.08,2.4),0,I['zincsteel']) for sx in(-1,1) for sy in(-1,1)]; P=[(-2.1,-1.6,2.4),(2.1,-1.6,2.4),(2.1,1.6,2.4),(-2.1,1.6,2.4),(0,0,3.5)]
    for i in range(4): m.add([P[i],P[(i+1)%4],P[4]],[[0,1,2]],None,I['skycloth' if i%2 else 'cleanwhite'],.6)
    box(m,(0,-.9,.5),(3.2,.7,1.),0,I['cleanwhite']); S.lib['summerbooth']=('m',m)
    m=M(); tube=M(); s=np.arange(8)*np.pi/4; lathe(tube,[(.34,0),(.52,.10),(.60,.0+.02),(.52,-.10),(.34,0)][::-1],8,I['ringorange'],cap=False)
    for i in range(7):
        for j in range(4 if i%2 else 5): m.merge(tube,T((i*.98,0,.12+j*.21)))
        for j in range(3): m.merge(tube,T((i*.98+.4,1.0,.12+j*.21)))
    S.lib['summerrings']=('m',m)
    m=M(); [rod(m,(sx*1.1,sy*1.1,0),(sx*.8,sy*.8,2.2),.09,'palewood',4) for sx in(-1,1) for sy in(-1,1)]; box(m,(0,0,2.25),(2.2,2.2,.14),0,I['palewood']); [box(m,(sx*.9,sy*.9,3.1),(.1,.1,1.7),0,I['palewood']) for sx in(-1,1) for sy in(-1,1)]; box(m,(0,.9,2.8),(1.9,.06,1.),0,I['palewood']); lathe(m,[(1.75,3.9),(.1,5.0)],4,I['oldstraw'],smooth=False,rot=np.pi/4); S.lib['summerhut']=('m',m)
    S.put('summerbooth',[T((x,y,z),rz=np.radians(a)) for x,y,z,a in booths]); S.put('summerrings',[T((x+3.6*np.cos(np.radians(a)),y+3.6*np.sin(np.radians(a)),z),rz=np.radians(a)) for x,y,z,a in booths]); S.put('summerhut',[T((x,y,z),rz=np.radians(a)) for x,y,z,a in huts]); return S,None,[]
# ---------------------------------------------------------------- far across the bay
def swash(lines,seed=3):
    """white water on a gentle beach: the lace left by the last wave lies in shallow bows, breakers farther out come in lengths with gaps between them. lines: {p: points along the shore, w: width, z: height, bow: depth of the bows, len: longest unbroken piece, gap: longest gap}"""
    S=H.Scene(); g=S.g('b'); r=np.random.default_rng(seed)
    for l in lines:
        P=np.array(l['p'],float); s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]; u=np.arange(0,s[-1],2.); C=np.c_[np.interp(u,s,P[:,0]),np.interp(u,s,P[:,1])]; C=np.c_[[np.convolve(np.pad(c,6,mode='edge'),np.ones(13)/13,'valid') for c in C.T]].T; t=np.gradient(C,axis=0); t/=np.linalg.norm(t,axis=1)[:,None]; N=np.c_[t[:,1],-t[:,0]]; o=np.zeros(len(u)); k=0.
        while k<s[-1]: L=r.uniform(16,38); m=(u>=k)&(u<k+L); o[m]=l.get('bow',2.)*r.uniform(.5,1.2)*np.sin(np.pi*(u[m]-k)/L)**.8; k+=L
        C=C+N*(o+np.interp(u,np.arange(0,s[-1]+60,60),r.normal(0,l.get('bow',2.)*.6,int(s[-1]/60)+2)[:len(np.arange(0,s[-1]+60,60))]))[:,None]; k=r.uniform(0,10) if l.get('gap') else 0.
        while k<s[-1]-6:
            L=r.uniform(.45,1.)*l.get('len',1e4); m=np.nonzero((u>=k)&(u<k+L))[0]; k+=L+r.uniform(.3,1.)*l.get('gap',1e4)
            if len(m)<4: continue
            f=(u[m]-u[m[0]])/(u[m[-1]]-u[m[0]]+1e-6); w=l['w']*(.35+.65*np.sin(np.pi*f)**.5 if l.get('gap') else 1.)*np.interp(u[m],np.arange(0,s[-1]+12,12),r.uniform(.55,1.25,len(np.arange(0,s[-1]+12,12)))); c=C[m]; n=N[m]; z=np.full(len(m),l['z']); q=u[m]%90; grid(g,np.stack([np.c_[c-n*w[:,None]/2,z],np.c_[c+n*w[:,None]/2,z]],1),I['surffroth'],uv=np.stack([np.c_[u[m]-u[m[0]],0*u[m]-1],np.c_[u[m]-u[m[0]],0*u[m]+1]],1),smooth=False,rnd=.8,flip=True)
    return S,None,[]
def surfbelt(line,lobes=(),beds=(),far=30.,ends=(20.,20.),z=.11,step=3.,seed=3,out=None,clear=()):
    """white water off a gentle beach and the clear shallows behind it. line: edge of the sand with the sea on its right hand. lobes: [middle along the line, length, distance of its front from the sand, width, how much foam from 0 to 1]: each comes in round towards the sand and meets the next in a cusp, `far` is how far out the cusps lie. beds: [from, to, how much] where dark rock shows through calm water. clear: [metres along the line, how much] where the sand and the stones on it are seen through the water, instead of breakers. ends: metres over which the belt closes at either end. out: a second line, where the front lies, for a corner in which square distances would cross"""
    from scipy.ndimage import gaussian_filter1d as soft
    S=H.Scene(); g=S.g('b'); r=np.random.default_rng(seed); P=np.asarray(line,float); L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]; s=np.linspace(0,L[-1],max(4,int(L[-1]/step)+1)); d=L[-1]/(len(s)-1)
    C=np.c_[np.interp(s,L,P[:,0]),np.interp(s,L,P[:,1])]; C=soft(C,9./d,axis=0,mode='nearest'); t=soft(np.gradient(C,axis=0),15./d,axis=0,mode='nearest'); t/=np.linalg.norm(t,axis=1)[:,None]; N=np.c_[t[:,1],-t[:,0]]
    F=np.full(len(s),far)+soft(r.normal(size=len(s)),12./d)*9.; B=np.zeros(len(s)); w=np.full(len(s),9.)
    for m,l,near,wide,k in lobes: q=np.clip(1-((s-m)/(l/2))**2,0,1); f=near+(far-near)*(1-q**.55); on=(f<F)&(q>0); F[on]=f[on]; w=np.where(on,9.+(wide-9.)*q**.6,w); B=np.where(on,np.maximum(B,k*np.clip(q*3.,0,1)**.7),B)
    for a,b,k in beds: q=np.clip(np.minimum(s-a,b-s)/14.,0,1); B=np.where(q>0,-k*q,B)
    if len(clear): B=2.+np.interp(s,*np.asarray(clear,float).T)
    if out is not None: O=np.asarray(out,float); l=np.r_[0,np.cumsum(np.linalg.norm(np.diff(O,axis=0),axis=1))]; N=np.c_[np.interp(s/L[-1]*l[-1],l,O[:,0]),np.interp(s/L[-1]*l[-1],l,O[:,1])]-C; F=np.linalg.norm(N,axis=1); N=N/F[:,None]
    c=np.clip(np.minimum(s/ends[0] if ends[0] else 0*s+1,(L[-1]-s)/ends[1] if ends[1] else 0*s+1),.08,1); F=F*c; w=w*c; Y=np.array([0,.25,.5,.75,1.,1.2,1.45,1.7,2.]); D=np.where(Y<=1,F[:,None]*Y,F[:,None]+w[:,None]*(Y-1)); V=C[:,None]+N[:,None]*D[...,None]; grid(g,np.concatenate([V,np.full((*V.shape[:2],1),z)],2),I['breaker'],uv=np.stack([np.repeat(B[:,None],len(Y),1),np.broadcast_to(Y,D.shape)],2),smooth=False,rnd=.5,flip=True); return S,None,[]
def tidestones(stones,seed=3,lace=.13,high=0.):
    """worn boulders at the edge of a beach, rounded and split by a crack or two, sunk in the sand or standing in the water. stones: x, y, z of the foot, width, depth, height, turn in degrees, how much of the face is bare pale stone, 1 when the water stands round it. z counts from the still water, which is what darkens them; high: how much further up they are dark"""
    out=[]
    for m,k in((14,8),(30,17)):
        S=H.Scene(); g=S.g('b'); r=np.random.default_rng(seed)
        for x,y,z,w,d,h,a,bare,sea in stones:
            n=r.normal(size=(14,3)); n[:,2]=np.abs(n[:,2])*.8; n/=np.linalg.norm(n,axis=1)[:,None]; q=np.r_[n,[[1,.1,.2],[-1,.06,.16],[.08,1,.22],[-.1,-1,.16],[.2,-.1,1],[0,0,-1]]]; e=np.r_[r.uniform(.80,1.14,14),r.uniform(.82,.98,4),.90,1.4]; t=np.linspace(0,2*np.pi,m+1); f=np.linspace(-.5,np.pi/2,k)[:,None]; U=np.stack([np.cos(f)*np.cos(t),np.cos(f)*np.sin(t),np.broadcast_to(np.sin(f),(k,m+1))],2)
            R=(np.maximum(np.einsum('ijk,lk->ijl',U,q)/e,0)**24).sum(2)**(-1/24); wob=sum(np.sin(U@r.normal(0,c,3)+r.uniform(0,6))*b for c,b in((3.,.045),(7.,.026),(13.,.018))); split=sum(b*np.exp(-((U@(lambda v:v/np.linalg.norm(v))(r.normal(size=3)*[1,1,.3])-r.uniform(-.45,.45))/.045)**2) for b in(.085,.06,.05)); R=R*(1+wob-split); R[:,-1]=R[:,0]; b=np.radians(a); l=U*R[...,None]*[w/2,d/2,h]; V=np.stack([x+l[...,0]*np.cos(b)-l[...,1]*np.sin(b),y+l[...,0]*np.sin(b)+l[...,1]*np.cos(b),z+l[...,2]],2)
            grid(g,V,I['tidestone'],uv=np.stack([np.clip(bare*(.75+.5*np.sin(t+r.uniform(0,6)))[None]+0*f,0,1),V[...,2]-high],2),smooth=True,rnd=float(r.uniform(.1,.9)),flip=True)
            if sea:
                t0=r.uniform(0,6.3); t=np.linspace(t0,t0+r.uniform(1.3,2.9),12); i=int(np.argmin(np.abs(V[...,2]-lace).mean(1))); i=min(i,k-2); o=np.array([np.interp(t%(2*np.pi),np.linspace(0,2*np.pi,m+1),V[i,:,j]) for j in(0,1)]).T; c=o.mean(0); u=o-c; u/=np.linalg.norm(u,axis=1)[:,None]+1e-9; v=((.03+.11*np.clip(np.sin(t*2+r.uniform(0,6))+.4,0,1.4))*np.sin(np.linspace(0,np.pi,12))**.5)[:,None]; grid(g,np.stack([np.c_[o-u*.10,0*t+lace],np.c_[o+u*v,0*t+lace]],1),I['surffroth'],uv=np.stack([np.c_[0*t-1,0*t-.3],np.c_[0*t-1,0*t+1]],1),smooth=False,rnd=.8,flip=True)
        out.append(S)
    return out[0],out[1],[]
def crosstowers(towers,mat='facade_blue'):
    """tall flats on a plan of four arms, whose arms rise outwards at the head around a round top. towers: {q: outline, h: height of the round top, d: how much lower the arms end, z: foot}"""
    S=H.Scene(); g=S.g('b')
    for t in towers:
        q=ccw(t['q']); c=q.mean(0); d=np.linalg.norm(q-c,axis=1); z=t.get('z',0.); H1=t['h']-t.get('d',15.); w=(d-d.min())/np.ptp(d); e=t.get('step',9.); an=np.arctan2(*(q-c).T[::-1]); arm=((an-t.get('a',0.))//(np.pi/2)).astype(int)%4; Z=z+H1-6.+8.*w**1.5-e*np.array([0.,.35,.1,.6])[arm]*w; m=len(q); s=np.r_[0,np.cumsum(np.linalg.norm(np.roll(q,-1,0)-q,axis=1))]
        for i in range(m): j=(i+1)%m; quad(g,[(*q[i],z-4),(*q[j],z-4),(*q[j],Z[j]),(*q[i],Z[i])],mat,[(s[i],0),(s[i+1],0),(s[i+1],Z[j]-z),(s[i],Z[i]-z)],.3+.4*(i%2)); n=(q[i]-c)/d[i]; w[i]>.55 and box(g,(0,0,(z+Z[i])/2),(.7,.7,Z[i]-z),0,I['curtainglass'],.6,T=T((*(q[i]+n*.2),0),rz=np.arctan2(n[1],n[0])))
        g.add(np.r_[np.c_[q,Z-1.2],[(*c,z+H1-5)]],[[i,(i+1)%m,m] for i in range(m)],None,I['zincsteel'],.4); lathe(g,[(9.5,z+H1-14),(9.5,z+t['h']-3.),(8.6,z+t['h']-3.),(8.6,z+t['h']),(0,z+t['h'])],12,I['deepglass'],c=(*c,0),smooth=False)
    return S,None,[]
def bayblocks(blocks):
    """tall flats far away, with floor edges and piers on a few of them drawn in. blocks: {q: outline, z: foot, h: height, m: glass or wall, cap: material of a flat hat that stands out over the roof, band: material of floor edges, bar: material of upright strips on every corner, fin: height of a sail over one end}"""
    S=H.Scene(); g=S.g('b')
    for b in blocks:
        q=ccw(b['q']); m=len(q); z,h=b['z'],b['h']; s=np.r_[0,np.cumsum(np.linalg.norm(np.roll(q,-1,0)-q,axis=1))]; c=q.mean(0)
        for i in range(m): j=(i+1)%m; quad(g,[(*q[i],z-5),(*q[j],z-5),(*q[j],z+h),(*q[i],z+h)],b['m'],[(s[i],0),(s[i+1],0),(s[i+1],h),(s[i],h)],b.get('t',.5))
        cap(g,q,z+h,'roof_grey')
        if b.get('band'): slabs(g,q,np.arange(z+6,z+h-1,3.3*b.get('every',2)),1.2,.5,b['band'],0,True)
        if b.get('bar'): [box(g,(*p,z+h/2),(1.3,1.3,h+1.),0,I[b['bar']],.6) for p in q]
        if b.get('cap'): o=c+(q-c)*.52; prismwall(g,o,z+h,z+h+6.,b.get('hat','wallpale')); e=c+(q-c)*.80; cap(g,e,z+h+7.,b['cap']); prismwall(g,e,z+h+6.2,z+h+7.,b['cap'])
        if b.get('fin'):
            i=int(np.argmax([np.linalg.norm(q[(i+1)%m]-q[i]) for i in range(m)])); A,B=q[i],q[(i+1)%m]; u=np.linspace(0,1,9); T_=z+h+b['fin']*(1-u)**1.7; n=(c-(A+B)/2); n/=np.linalg.norm(n); P=np.r_[np.c_[A+(B-A)*u[:,None],np.full(9,z+h)],np.c_[A+(B-A)*u[:,None],T_]]; F=[[k,k+1,10+k,9+k] for k in range(8)]; g.add(P,F,None,I[b['m']],.5); g.add(P+[*(n*5),0],[f[::-1] for f in F],None,I[b['m']],.5); g.add(np.r_[P[9:],P[9:]+[*(n*5),0]],[[k,k+1,10+k,9+k] for k in range(8)],None,I['zincsteel'],.5)
    return S,None,[]
def pinegrove(at,seed=3,low=.46,wide=1.,full=1.):
    """a wood of tall black pines on the shore: bare crooked trunks under level pads of dark needles. Drawn with few large tufts from afar and with fine ones when the viewer walks among them. at: [x, y, z of the foot, turn in degrees, height]; low: share of the height that is bare trunk, wide: how far the crown spreads, full: how thick the needles are"""
    out=[]; P=np.array
    for fine in(0,1):
        S=H.Scene()
        def tuft(m,c,o_,k,r,sp):
            d=r.normal(size=3); d/=np.linalg.norm(d); d[2]=abs(d[2]); o=c+d*sp*r.uniform(.45,1.); u=d*.8+o_; u/=np.linalg.norm(u); v=np.cross(u,r.normal(size=3)); v/=np.linalg.norm(v); k=k*r.uniform(.75,1.25)
            for w in(v,np.cross(u,v)): w=w*k*.62; e=u*k; m.add([o-e*.5-w,o+e*1.5-w,o+e*1.5+w,o-e*.5+w],[[0,1,2,3]],[[(0,0),(1,0),(1,1),(0,1)]],I['blackpine'],.25+.75*float(r.random()))
        for v in range(4):
            r=np.random.default_rng(seed+v); m=M(); t=np.linspace(0,1,9 if fine else 4); lean=r.uniform(-.10,.10,2); C=np.c_[lean[0]*t+.03*np.sin(t*6.5+v*2),lean[1]*t+.026*np.sin(t*5.2+v),t*.95-.02]; C[0,:2]=0; branch(m,C,.021*(1-t*.75)+.0015,7 if fine else 4,'bark'); n=13 if fine else 9; cnt,size=(17,.038) if fine else (4,.078)
            for i in range(n):
                f=(i+r.uniform(-.2,.2))/(n-1); z=low+(.94-low)*np.clip(f,0,1); a=i*2.4+v+r.uniform(-.35,.35); l=(.27-.13*f)*r.uniform(.72,1.18); o=P([np.interp(z,C[:,2],C[:,k]) for k in range(3)]); d=P([np.cos(a),np.sin(a),0]); e=o+d*l+[0,0,.02]; fine and branch(m,[o,o+d*l*.45+[0,0,.028],e],[.0075,.006,.0035],4,'bark')
                for c,w in((e,.080*(1.15-.35*f)),(o+d*l*.55+P([-d[1],d[0],0])*.05*r.choice([-1,1])+[0,0,.018],.062)):
                    for _ in range(int((cnt if w>.065 else cnt*3//4)*full)): b=r.uniform(0,6.283); k=np.sqrt(r.random()); tuft(m,c+[np.cos(b)*k*w,np.sin(b)*k*w,.006+.030*(1-k*k)*r.random()],P([np.cos(b)*.45,np.sin(b)*.45,.7]),size,r,P([.010,.010,.006]))
            for _ in range(26 if fine else 6): b=r.uniform(0,6.283); k=np.sqrt(r.random()); tuft(m,C[-1]+[np.cos(b)*k*.07,np.sin(b)*k*.07,.004+.035*(1-k*k)*r.random()],P([np.cos(b)*.4,np.sin(b)*.4,.7]),size,r,P([.010,.010,.006]))
            S.lib[f'grovepine{v}']=('m',m); w=[a for i,a in enumerate(at) if i%4==v]
            if w: S.put(f'grovepine{v}',[T((x,y,z),rz=np.radians(a),s=(h*wide*(1.02+.16*np.sin(a)),h*wide*(1.02+.16*np.sin(a)),h)) for x,y,z,a,h in w])
        out.append(S)
    return out[0],out[1],[]
def widesand(rows,wet=2):
    """sand of a wide beach laid over the ground: cross sections from the water to the walk, each a list of x, y, z; the first ones stay dark where the waves reach"""
    S=H.Scene(); g=S.g('b'); P=np.array(rows,float); grid(g,P[:,:wet+1],I['wetsand'],smooth=True,rnd=.15); grid(g,P[:,wet:],I['goldsand'],smooth=True,rnd=.15); return S,None,[]
def hillhouses(at):
    """white houses that climb a hill above a beach: low blocks with flat, hipped and gabled roofs, some of them orange. at: [x, y, z, turn in degrees, kind 0 to 4, size]"""
    S=H.Scene(); K=[((11,10,9.5),'facade_white','flat','roof_grey'),((13,10,8.),'facade_white','hip','redroof'),((17,12,13.),'facade_white','flat','roof_green'),((10,9,7.),'facade_house','hip','roof_grey'),((34,11,14.),'facade_white','hip','redroof')]
    for i,((w,d,h),mt,rf,rm) in enumerate(K):
        m=M(); q=np.array([(-w/2,-d/2),(w/2,-d/2),(w/2,d/2),(-w/2,d/2)]); s=np.r_[0,np.cumsum([w,d,w,d])]; m.add(np.r_[np.c_[q,np.full(4,-6.)],np.c_[q,np.full(4,h)]],[[j,(j+1)%4,4+(j+1)%4,4+j] for j in range(4)],[[(s[j],-6),(s[j+1],-6),(s[j+1],h),(s[j],h)] for j in range(4)],I[mt],.2+.15*i)
        if rf=='flat': m.add(np.c_[q,np.full(4,h)],[[0,1,2,3]],None,I[rm],.4); box(m,(w*.2,d*.15,h+1.3),(3.4,3.,2.6),0,I['wallpale'])
        else: e=q*1.08; k=d*.42; V=np.r_[np.c_[e,np.full(4,h-.1)],[(-w/2+k,0,h+d*.26),(w/2-k,0,h+d*.26)]]; m.add(V,[[0,1,5,4],[1,2,5],[2,3,4,5],[3,0,4]],None,I[rm],.5)
        S.lib[f'hillhouse{i}']=('m',m); p=[a for a in at if a[4]==i]
        if p: S.put(f'hillhouse{i}',[T((x,y,z),rz=np.radians(a),s=(k,k,.8+.2*k)) for x,y,z,a,_,k in p])
    return S,None,[]
MAKE=dict(surfbelt=surfbelt,tidestones=tidestones,pinegrove=pinegrove,widesand=widesand,hillhouses=hillhouses,swash=swash,hotelblocks=hotelblocks,bracedblock=bracedblock,domecentre=domecentre,leafpavilion=leafpavilion,bathingsand=bathingsand,crosstowers=crosstowers,bayblocks=bayblocks)
