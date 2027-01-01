"""The peace park on the hill beside 임진각: woven giants, pinwheels, the stage under a white membrane, the café on the pond"""
import numpy as np, hanok as H
from kit import *
from parts import I
from masonry import poly, quad
from steam import tube
from sights import rod
from imjin import both, pt
from cape import write
UP=lambda o,x,y:frame(o,x,y,(0,0,1))
def reedman(h=10.,w=3.9,bow=.45,seed=1,cut=0.):
    """armless giant woven of split bamboo, standing in the ground up to its shins: a body like a long jar and an egg of a head that leans forward. h: height above the grass; cut: how much of the body is still under the ground"""
    H0=h+cut; prof=[(0,.74),(.10,.80),(.28,.90),(.46,.985),(.60,1.),(.70,.96),(.765,.80),(.80,.62),(.825,.545),(.85,.56),(.885,.60),(.925,.58),(.96,.47),(.985,.30),(1.,.03)]
    zz,rr=np.array([p[0] for p in prof])*H0,np.array([p[1] for p in prof])*w/2
    def at(a,z):
        """point of the skin and its outward normal, a: angle, z: height above the foot"""
        r=np.interp(z,zz,rr); q=np.clip((z/H0-.66)/.34,0,1); y=-bow*w*q**1.5; d=.86+.10*q; p=np.stack([np.cos(a)*r,np.sin(a)*r*d+y,z-cut],-1); n=np.stack([np.cos(a),np.sin(a)/d,np.interp(z+.05,zz,rr)*0+(np.interp(z-.12,zz,rr)-np.interp(z+.12,zz,rr))/.24],-1); return p,n/np.linalg.norm(n,axis=-1)[...,None]
    def make(S,g,lite):
        na,nz=(14,14) if lite else (30,40); A,Z=np.meshgrid(np.linspace(0,2*np.pi,na+1),np.linspace(max(cut-.5,0),H0*.999,nz+1)); P,N=at(A,Z); m=M(); grid(m,P-N*.03,I['postdark'],smooth=True,rnd=.4,flip=True); g.merge(m)
        r=np.random.default_rng(seed); n=int((170 if lite else 1500)*h/10); area_=np.interp(np.linspace(0,1,200)*H0,zz,rr); cdf=np.r_[0,np.cumsum(area_)]; cdf/=cdf[-1]
        for k in range(n):
            z=np.interp(r.random(),cdf,np.linspace(0,1,201))*H0
            if z<cut-.1: continue
            a=r.uniform(0,2*np.pi); t=np.radians(r.choice([-1,1])*r.normal(48,16)); l=r.uniform(.7,1.5)*(1.5 if lite else 1.); b=(.045 if not lite else .13)*r.uniform(.8,1.5); o=r.uniform(.0,.085)
            u=np.linspace(-.5,.5,2 if lite else 4)*l; R=max(np.interp(z,zz,rr),.25); aa=a+u*np.cos(t)/R; zq=np.clip(z+u*np.sin(t),.02,H0*.995); p,nn=at(aa,zq); p=p+nn*o; d=np.gradient(p,axis=0); d/=np.linalg.norm(d,axis=1)[:,None]+1e-9; s=np.cross(nn,d)*b
            grid(g,np.stack([p-s,p+s]),I[('umber','timber','agedgrey','agedwood','walkwood','agedgrey')[int(r.integers(6))]],smooth=False,rnd=float(r.random()),uv=None)
        if not lite and h>6: [rod(g,tuple(at(np.array(a),np.array(H0*.70))[0]),(np.cos(a)*w*1.6,np.sin(a)*w*1.6,-.1),.012,'steel',3) for a in np.arange(4)*np.pi/2+.6]
    F,N=both(make); return F,N,[pt('reedman',0,-w*.45,h*.55)]
def pinwheels(fields,pitch=1.05,seed=3,skew=18.):
    """hundreds of paper windmills on thin posts. fields: [outline, height of the ground at x0 y0, x1 y0, x0 y1]: plots on which they stand in rows"""
    from shapely.geometry import Polygon, Point
    from shapely.prepared import prep
    cols=('postred','yellow','skypaint','rosepaint','limepaint','navy','white','orangered'); r=np.random.default_rng(seed); X={c:[] for c in cols}; c_,s_=np.cos(np.radians(skew)),np.sin(np.radians(skew)); dom=[('navy','skypaint'),('postred','rosepaint'),('yellow','orangered'),('limepaint','white')]
    for k,(q,zs) in enumerate(fields):
        g=Polygon(q); h=prep(g); x0,y0,x1,y1=g.bounds; o=np.array(g.centroid.coords[0]); R=max(x1-x0,y1-y0)
        for i in np.arange(-R,R,pitch):
            for j in np.arange(-R,R,pitch*.86):
                p=o+np.array([i*c_-j*s_,i*s_+j*c_])+r.normal(0,.10,2)
                if not h.contains(Point(p)) or r.random()<.10: continue
                c=r.choice(dom[int(i//3+j//4)%4]) if r.random()<.6 else r.choice(cols); z=zs[0]+zs[1]*p[0]+zs[2]*p[1]; X[c].append(T((*p,z),rz=np.radians(200)+r.normal()*.5,s=(1,1,r.uniform(.72,1.22))))
    def make(S,g,lite):
        for c in cols:
            m=M(); rod(m,(0,0,-.1),(0,0,1.62),.016,'slateblue',3); hub=np.array([0,-.07,1.60]); n=4 if lite else 6
            for k in range(n):
                a=k*2*np.pi/n+.3; e=lambda b,q,y:hub+np.array([np.cos(b)*q,y,np.sin(b)*q]); A,B,C,D=e(a,.04,0),e(a-.10,.43,.03),e(a+.50,.36,-.02),e(a+.62,.16,-.13); m.add(np.array([A,B,C,D]),[[0,1,2],[0,2,3]],None,I[c],.25+.5*(k%2))
            if not lite: box(m,tuple(hub+[0,-.06,0]),(.06,.10,.06),0,I['yellow' if c!='yellow' else 'postred'],.5)
            if X[c]: S.lib['wheel'+c]=('m',m); S.put('wheel'+c,X[c])
    F,N=both(make); xs=np.array(X['postred'])[:,:3,3]; p=xs[int(np.argmin(np.linalg.norm(xs-xs.mean(0),axis=1)))]; return F,N,[pt('pinwheel',p[0],p[1],p[2]+1.5)]
def tentstage(edge,tips,peaks,house,deck,bridges=(),top=13.,low=4.6):
    """open-air stage: a white membrane hung from two masts and pulled down to its corners, over a round deck in the water. edge: corners in turn [x, y, height]; tips: which of them are held by a stay; peaks: the two masts; house: [x, y, width, length, height, turn] of the backstage block; deck: outline of the floor"""
    E_=np.asarray(edge,float); a,b=(np.asarray(p,float) for p in peaks); c=E_[:,:2].mean(0); L=np.linalg.norm(b-a)
    def rim(n):
        out=[]
        for p,q in zip(E_,np.roll(E_,-1,0)):
            l=np.linalg.norm((q-p)[:2]); nn=c-(p+q)[:2]/2; nn/=np.linalg.norm(nn)
            for u in np.arange(n)/n: s=4*u*(1-u); out.append(np.r_[p[:2]+(q-p)[:2]*u+nn*l*.10*s,p[2]+(q-p)[2]*u+.05*l*s])
        return np.array(out)
    def make(S,g,lite):
        R=rim(3 if lite else 8); n=len(R); v=np.clip(((R[:,:2]-a)@(b-a))/L**2,0,1); v=(v+np.roll(v,1)+np.roll(v,-1))/3; ring=1.15; sp=a+(b-a)*v[:,None]; d=R[:,:2]-sp; d/=np.linalg.norm(d,axis=1)[:,None]; sag=np.sin(np.pi*v)**.9; sp=np.c_[sp+d*ring*(1-.8*sag)[:,None],top-3.9*sag]
        U=np.linspace(0,1,5 if lite else 15); P=np.array([np.c_[R[:,:2]+(sp-R)[:,:2]*u,R[:,2]+(sp-R)[:,2]*(u**2.1)] for u in U]); P=np.concatenate([P,P[:,:1]],1); m=M(); grid(m,P,I['milkroof'],smooth=True,rnd=.5); g.merge(m)
        q=np.r_[R,R[:1]]; tube(g,[tuple(p) for p in q],.06,'zincsteel',4 if lite else 6)
        for p in(a,b): tube(g,[(*p,-.2),(*p,top+1.5)],.20,'zincsteel',6 if lite else 12); m=M(); lathe(m,[(1.17,top-.06),(1.17,top+.12),(1.05,top+.12),(1.05,top-.06)],8 if lite else 22,I['zincsteel'],c=(*p,0)); g.merge(m); [rod(g,(p[0]+np.cos(t)*1.1,p[1]+np.sin(t)*1.1,top),(*p,top+1.3),.03,'steel',4) for t in np.arange(6)*np.pi/3]
        for k in tips:
            p=E_[k]; o=p[:2]-c; o/=np.linalg.norm(o); f=p[:2]-o*.3; tube(g,[(*f,-.4),tuple(p)],.13,'zincsteel',5 if lite else 9); [rod(g,tuple(p),(*(p[:2]+o*2.8+np.array([-o[1],o[0]])*s*1.1),-.5),.022,'steel',3) for s in(-1,1)]
        q=np.asarray(deck,float); q=q if area(q)>0 else q[::-1]; f,v=tri(q); g.add(np.c_[v,np.full(len(v),.10)],f.tolist(),None,I['walkwood'],.5); [quad(g,np.eye(4),(*u,-1.6),(*w,-1.6),(*w,.10),(*u,.10),'concrete') for u,w in zip(q,np.roll(q,-1,0))]
        x,y,w,l,h,t=house; W=T((x,y,0),rz=np.radians(t)); box(g,(0,0,h/2-.3),(w,l,h+.6),0,I['roofbrown'],.5,T=W); box(g,(0,0,h+.1),(w+.9,l+.9,.35),0,I['brownsteel'],.45,T=W); box(g,(w/2+5.,0,.55),(10.,l*.72,1.1),0,I['walkwood'],.35,T=W); box(g,(w/2+.06,0,3.3),(.10,l*.66,4.2),0,I['dark'],.5,T=W)
        Wf=W@UP((w/2+.14,0,0),(0,1,0),(-1,0,0)); Wb=W@UP((-w/2-.04,0,0),(0,-1,0),(1,0,0))
        if not lite:
            [box(g,(w/2+.16,s,3.3),(.12,.10,4.2),0,I['zincsteel'],.5,T=W) for s in np.linspace(-l*.33,l*.33,9)]; [box(g,(w/2+9.95,0,.18+.36*k),(.12,l*.72,.05),0,I['steel'],.5,T=W) for k in range(3)]
            for s in np.linspace(-l*.38,l*.38,6): poly(g,Wb,[(s-.9,.0),(s+.9,.0),(s+.9,2.2),(s-.9,2.2)],0.,'smokeglass'); [box(g,(s+e*.9,-.03,1.1),(.07,.08,2.2),0,I['steel'],.5,T=Wb) for e in(-1,0,1)]
            for s in np.arange(-l/2+.6,l/2-.3,.6): box(g,(-w/2-.03,s,h*.5+1.3),(.06,.05,h-3.),0,I['brownsteel'],.4,T=W)
        for p,q,wd in bridges: footbridge_(g,np.array(p,float),np.array(q,float),wd,lite)
    F,N=both(make); return F,N,[pt('membrane',*((a+b)/2),top-3.2),pt('tentmast',*a,top+.6)]
def footbridge_(g,p,q,w,lite):
    """flat deck on two beams with a pipe rail at each side; p, q: ends x, y, z"""
    d=q-p; L=np.linalg.norm(d[:2]); u=d/L; n=np.array([-u[1],u[0],0]); W=frame(tuple((p+q)/2),tuple(u),tuple(n),(0,0,1)); box(g,(0,0,-.08),(L,w,.14),0,I['bridgeboard'],.5,T=W); [box(g,(0,s*(w/2-.15),-.32),(L,.14,.36),0,I['steel'],.4,T=W) for s in(-1,1)]
    for s in(-1,1):
        e=n*s*(w/2-.06); [rod(g,tuple(p+e+[0,0,z]),tuple(q+e+[0,0,z]),.028,'zincsteel',4) for z in((1.1,) if lite else (1.1,.8,.5,.2))]; k=max(2,int(L/1.8)); [rod(g,tuple(p+d*i/k+e),tuple(p+d*i/k+e+[0,0,1.1]),.03,'zincsteel',4) for i in range(k+1)]
def pondcafe(w=18.,d=9.6,h=7.4,bridges=()):
    """café on posts in the pond: a dark ribbed box of two storeys, all glass below, a strip of skylights along its roof, and a deck with two white awnings. Front (-Y) is the long side with the deck"""
    def make(S,g,lite):
        box(g,(0,-1.6,-.14),(w+1.2,d+5.4,.28),0,I['walkwood'],.5); [rod(g,(x,y,-2.6),(x,y,-.2),.16,'concrete',6) for x in np.linspace(-w/2+.5,w/2-.5,5) for y in(-d/2-3.4,-d/2,d/2-.4)]
        z0=2.9; box(g,(0,0,(z0+h)/2),(w,d,h-z0),0,I['roofbrown'],.35); box(g,(0,0,h+.08),(w+.3,d+.3,.2),0,I['plumpanel'],.5); box(g,(0,0,z0/2),(w-.5,d-.5,z0),0,I['dark'],.4)
        for W,l in((UP((0,-d/2+.2,0),(1,0,0),(0,1,0)),w-.5),(UP((0,d/2-.2,0),(-1,0,0),(0,-1,0)),w-.5),(UP((-w/2+.2,0,0),(0,-1,0),(1,0,0)),d-.5),(UP((w/2-.2,0,0),(0,1,0),(-1,0,0)),d-.5)):
            n=int(l/1.5); poly(g,W,[(-l/2,.05),(l/2,.05),(l/2,z0),(-l/2,z0)],0.,'smokeglass'); [box(g,(-l/2+l*i/n,-.03,z0/2),(.07,.09,z0),0,I['cleanwhite' if 0<i<n and i%4==2 else 'blackmetal'],.5,T=W) for i in range(0,n+1,3 if lite else 1)]; box(g,(0,-.03,2.2),(l,.08,.07),0,I['blackmetal'],.5,T=W)
        if not lite:
            for x in np.arange(-w/2+.2,w/2,.42): [box(g,(x,s*(d/2+.02),(z0+h)/2),(.10,.07,h-z0-.1),0,I['brownsteel'],.35) for s in(-1,1)]
            for y in np.arange(-d/2+.2,d/2,.42): [box(g,(s*(w/2+.02),y,(z0+h)/2),(.07,.10,h-z0-.1),0,I['brownsteel'],.35) for s in(-1,1)]
            for s in(-3.,3.): [box(g,(s+e,-d/2-.04,5.2),(2.,.08,1.3),0,I['smokeglass'],.5) for e in(-1.1,1.1)]
        for x in np.linspace(-w/2+3,w/2-3,4 if lite else 9): box(g,(x,-1.2,h+.26),(1.05 if not lite else 2.6,1.5,.22),0,I['whiteglass'],.5)
        for s in(-1,1):
            x=s*4.4; y=-d/2-2.35; [rod(g,(x+a*3.6,y+b*1.7,0),(x+a*3.6,y+b*1.7,2.6),.045,'cleanwhite',5) for a in(-1,1) for b in(-1,1)]; q=np.array([[x-3.9,y-2.,2.55],[x+3.9,y-2.,2.55],[x+3.9,y+2.,2.55],[x-3.9,y+2.,2.55]]); t=np.array([[x-1.9,y,3.35],[x+1.9,y,3.35]]); g.add(np.r_[q,t],[[0,1,5,4],[2,3,4,5],[1,2,5],[3,0,4]],None,I['milkroof'],.5)
            if not lite: [(box(g,(x+a,y,.74),(.8,.8,.05),0,I['cleanwhite'],.5),rod(g,(x+a,y,0),(x+a,y,.74),.035,'steel',5),[box(g,(x+a+c*.72,y,.44),(.42,.44,.05),0,I['palewood'],.5) for c in(-1,1)]) for a in(-2.1,0.1,2.3)]
        for p,q,wd in bridges: footbridge_(g,np.array(p,float),np.array(q,float),wd,lite)
    F,N=both(make); return F,N,[pt('pondcafe',0,-d/2-.1,h*.7)]
def sunshelters(at,w=6.,h=3.1):
    """resting places on the lawn: a flat roof of timber slats on four steel posts, a bench under it. at: x, y, height of the ground, turn"""
    def make(S,g,lite):
        m=M(); [box(m,(a*(w/2-.3),b*(w/2-.3),h/2-.2),(.16,.16,h+.4),0,I['brownsteel'],.5) for a in(-1,1) for b in(-1,1)]; [box(m,(0,b*(w/2-.3),h),(w,.12,.26),0,I['brownsteel'],.5) for b in(-1,1)]; [box(m,(x,0,h+.18),(.10 if not lite else .5,w+.3,.12),0,I['agedwood'],.3+.4*((i*7)%5)/5) for i,x in enumerate(np.linspace(-w/2,w/2,7 if lite else 30))]
        for s in(-1,1): box(m,(0,s*1.5,.44),(3.6,.5,.08),0,I['deckwood'],.5); [box(m,(e*1.5,s*1.5,.2),(.10,.4,.44),0,I['steel'],.5) for e in(-1,1)]
        S.lib['shelter']=('m',m); S.put('shelter',[T((x,y,z),rz=np.radians(a)) for x,y,z,a in at])
    F,N=both(make); return F,N,[]
def spaced(text,pitch,z):
    """places of the letters of a word, the narrow ones closer together"""
    w=np.array([{'I':.52,'J':.92,'M':1.06}.get(c,1.) for c in text])*pitch; x=np.cumsum(w)-w/2-w.sum()/2; return lambda i:(x[i],z,0)
def bigletters(rows,step=()):
    """free-standing white letters on the grass, one row above another. rows: [text, height of a letter, foot, pitch, line width, thickness]"""
    def make(S,g,lite):
        W=UP((0,0,0),(1,0,0),(0,1,0)); [write(g,W,t,spaced(t,p,z+e/2),e,'cleanwhite',t=b,deep=k) for t,e,z,p,b,k in rows]
    F,N=both(make); return F,N,[pt('imjinletters',0,-.3,rows[-1][2]+rows[-1][1]*.6)]
MAKE=dict(reedman=reedman,pinwheels=pinwheels,tentstage=tentstage,pondcafe=pondcafe,sunshelters=sunshelters,bigletters=bigletters)
