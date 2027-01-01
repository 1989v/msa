"""Songdo Central Park: the bent glass towers, the towers with rippling fronts and the tower that turns from a square into a triangle, the three-bowled hall, the folded city museum, the museum of ribbon walls, the canal with its banks, bridges and boats.
Same axes as works.py: front = -Y, x right, z up, metres. Makers return (far, near, parts)."""
import numpy as np, hanok as H
from kit import *
from parts import I
from works import pt
from sights import rod
from steam import tube
from seafront import quad,cap
from lightisle import both
from supertall import skin,slabs,off
from yeosuexpo import loft,face_,prism
A_=lambda v:np.asarray(v,float)
# ---------------------------------------------------------------- lettering made of bars
_L=dict(C=[(1,1,0,1),(0,1,0,0),(0,0,1,0)],E=[(0,0,0,1),(0,1,1,1),(0,.5,.8,.5),(0,0,1,0)],N=[(0,0,0,1),(0,1,1,0),(1,0,1,1)],T=[(0,1,1,1),(.5,0,.5,1)],R=[(0,0,0,1),(0,1,1,1),(1,1,1,.5),(0,.5,1,.5),(.4,.5,1,0)],A=[(0,0,.5,1),(.5,1,1,0),(.2,.4,.8,.4)],L=[(0,0,0,1),(0,0,1,0)],P=[(0,0,0,1),(0,1,1,1),(1,1,1,.5),(0,.5,1,.5)],K=[(0,0,0,1),(0,.45,1,1),(.3,.65,1,0)],I=[(.5,0,.5,1)],H=[(0,0,0,1),(1,0,1,1),(0,.5,1,.5)],O=[(0,0,0,1),(1,0,1,1),(0,0,1,0),(0,1,1,1)],S=[(1,1,0,1),(0,1,0,.5),(0,.5,1,.5),(1,.5,1,0),(1,0,0,0)])
def sign(g,W,text,h,mat='cleanwhite',t=.16,pitch=.92):
    """letters h tall in the x-z plane of W, from its origin to the right"""
    x=0.
    for c in text:
        w=.30 if c=='I' else .62
        for x0,y0,x1,y1 in _L.get(c,()): a,b=[A_((x+(.15 if c=='I' else u*w)*h,0,v*h)) for u,v in((x0,y0),(x1,y1))]; d=b-a; box(g,(0,0,0),(np.linalg.norm(d)+t*h,.14,t*h),0,I[mat],.5,T=W@T((a+b)/2,ry=-np.arctan2(d[2],d[0])))
        x+=(w+.24)*h if c!=' ' else .42*h
# ---------------------------------------------------------------- towers with a bent glass slab in front of a white frame
def strips(w,h,seed,fine,d=.34):
    """dark windows between upright strips of white panel, one row of them: x along the wall, front -y"""
    m=M(); r=np.random.default_rng(seed); quad(m,[(0,-.02,0),(w,-.02,0),(w,-.02,h),(0,-.02,h)],'parkdark',[(0,0),(w/1.5,0),(w/1.5,h/3.2),(0,h/3.2)]); x=r.uniform(.2,1.4)
    while x<w-.7: b=r.choice([.55,.75,1.05]); box(m,(x+b/2,-d/2,h/2),(b,d,h),0,I['panelivory'],.5); x+=b+(r.choice([.55,.7]) if r.random()<.42 else r.choice([1.7,2.3,2.9]))
    box(m,(w/2,-.26,h-.24),(w,.52,.48),0,I['panelivory'],.6); return m
def parktower(w=39.5,d=32.,h=175.,rear=17.,top=11.,left=((0,0),(.37,.5),(.72,-3.),(1,1.5)),right=((0,0),(.37,-.5),(.72,-4.5),(1,-4.)),back=((0,-4.5),(.30,-3.),(.52,0),(.68,2.6),(1,0)),lean=((0,0),(.42,-.4),(.68,1.6),(1,0)),name=None,side=-1):
    """left, right: how far the glass slab leaves the plain box at the two ends of its front, by height; back: how far its rear edge moves over the white frame; lean: the same for its face"""
    zt=h-top; y1=d/2; ym=y1-rear; y0=-d/2; P=lambda K,z:np.interp(z/zt,*zip(*K))
    def make(S,g,fine):
        # the white frame behind: rows of three storeys
        n=max(1,round(zt/9.6)); e=zt/n; L=[(w,np.eye(4),(w/2,y1),np.pi),(rear,None,(-w/2,y1),-np.pi/2),(rear,None,(w/2,ym),np.pi/2)]
        prism(g,[(-w/2+.1,ym-1),(w/2-.1,ym-1),(w/2-.1,y1-.1),(-w/2+.1,y1-.1)],0,h-1.2,'parkdark',top='roof_grey')
        for k,(l,_,at,a) in enumerate(L):
            for v in(0,1):
                key=f'parkstrip{l:.0f}{v}{int(fine)}'
                if key not in S.lib: S.lib[key]=('m',strips(l,e,5+v+int(l),fine))
                S.put(key,[T((*at,i*e),rz=a) for i in range(v,n,2)])
        # its crown of alternating strips
        for l,_,at,a in L+[(w,None,(-w/2,ym),0.)]:
            W=T((*at,zt),rz=a); m=max(3,round(l/2.5)); [box(g,((j+.5)*l/m,-.16,top/2),(l/m*.52,.32,top),0,I['panelivory'],.5,T=W) for j in range(m)]
        box(g,(0,(y1+ym)/2,h-1.2),(w-1,rear-1,.3),0,I['roof_grey'],.4); [box(g,(x,(y1+ym)/2,h-.2),(7,8,2.2),0,I['sheetgrey'],.5) for x in(-9,8)]
        # bare white end wall between the frame and the glass, and the glass slab
        Z=np.linspace(0,zt,23 if fine else 12); X0=-w/2+P(left,Z); X1=w/2+P(right,Z); Y0=y0+P(lean,Z); Y1=ym+P(back,Z)
        for s,x in((-1,-w/2),(1,w/2)): box(g,(x-s*.3,ym-2.4,zt*.27),(.5,5.0,zt*.54),0,I['panelivory'],.5)
        nz=np.stack([Z,Z],1)/3.2
        def face(A,B,l,flip,mat): U=np.stack([np.zeros(len(Z)),np.full(len(Z),l/1.5)],1); grid(g,np.stack([A,B],1),I[mat],uv=np.stack([U,nz],-1),smooth=False,rnd=.5,flip=flip)
        fl,fr,bl,br=[np.c_[x,y,Z] for x,y in((X0,Y0),(X1,Y0),(X0,Y1),(X1,Y1))]; face(fl,fr,w,False,'parkglass'); face(bl,fl,d-rear,False,'parkdeep'); face(fr,br,d-rear,False,'parkdeep')
        quad(g,[(X0[-1],Y0[-1],zt),(X1[-1],Y0[-1],zt),(X1[-1],ym,zt),(X0[-1],ym,zt)],'roof_grey'); r=.09 if fine else .16
        for a,b,c in((fl,fr,13 if not fine else 27),(bl,fl,9),(br,fr,9)):
            end=c==9
            if not fine and not end: continue
            for t in np.linspace(0,1,c): q=a*(1-t)+b*t; o=(0,-.10,0) if not end else ((-.10 if a is bl else .10),0,0); tube(g,(q+A_(o))[::1 if fine else 2],r,'panelivory' if end else 'satinsteel',3,cap=False)
        for q in(fl,fr): tube(g,q,.16,'satinsteel',4,cap=False)
        loop=[(X0[-1],Y0[-1]),(X1[-1],Y0[-1])]; tube(g,[(*p,zt) for p in loop],.2,'satinsteel',4)
        if name:
            x=X1[-1]-1.2-len(name)*1.62 if side>0 else X0[-1]+1.2; sign(g,T((x,Y0[-1]-.25,zt-3.4)),name,2.1)
    F,N=both(make); return F,N,[pt('bentglass',0,y0-1,zt*.62),pt('whiteframe',-w/2-.5,y1-rear/2,zt*.4,(-1,0,0)),pt('bentglass',w/2+.5,-d/4,zt*.66,(1,0,0))]
# ---------------------------------------------------------------- towers whose floors swell and draw back in turn
def wavetower(ring,h,low=None,group=6.8,bulge=1.35,wave=15.5,cut=None,name=None):
    """low: {ring, h}: a part of the plan that ends lower"""
    def curve(q,ph,fine):
        q=A_(q); q=q if area(q)>0 else q[::-1]; O=[]; s=0
        for a,b in zip(q,np.roll(q,-1,0)):
            L=np.linalg.norm(b-a); t=(b-a)/L; n=np.array([t[1],-t[0]]); k=max(1,round(L/wave*2))/2; m=max(4,int(round(k*(14 if fine else 8)))); u=np.linspace(0,1,m+1)[:-1]; f=.5+.5*np.cos(2*np.pi*k*u+(np.pi if ph else 0)); e=np.minimum(1,np.minimum(u,1-u)*L/1.1); O+=[(*(a+t*L*x+n*(.12+bulge*y*v)),s+L*x) for x,y,v in zip(u,f,e)]; s+=L
        return A_(O)
    def module(q,ph,fine):
        m=M(); a,b=curve(q,ph,fine),curve(q,1-ph,fine); n=len(a); J=[(i,(i+1)%n) for i in range(n)]; tot=a[-1,2]+np.linalg.norm(a[0,:2]-a[-1,:2]); S_=np.r_[a[:,2],tot]; fh=group/2
        for z0 in((0,fh) if fine else (0,)):
            z1=z0+fh if fine else group; V=np.r_[np.c_[a[:,:2],np.full(n,z0)],np.c_[a[:,:2],np.full(n,z1)]]; m.add(V,[[i,j,n+j,n+i] for i,j in J],[[((S_[i]%90)/1.15,z0/fh),((S_[i]%90+S_[i+1]-S_[i])/1.15,z0/fh),((S_[i]%90+S_[i+1]-S_[i])/1.15,z1/fh),((S_[i]%90)/1.15,z1/fh)] for i,_ in J],I['waveglass'],.5,True)
        c=q_=A_(q).mean(0); d=lambda p:np.linalg.norm(p[:2]-c)   # the sheet between this group and the one below it: a dark soffit where this one stands out, a pale ledge where the other does
        V=np.r_[np.c_[a[:,:2],np.zeros(n)],np.c_[b[:,:2],np.zeros(n)]]; F=[]; Mt=[]
        for i,j in J: out=d(a[i])+d(a[j])>d(b[i])+d(b[j]); F.append([i,n+i,n+j,j] if out else [i,j,n+j,n+i]); Mt.append(I['parksoffit'] if out else I['zincsteel'])
        m.add(V,F,None,Mt,.5)
        for z,hh,mat in(((fh-.16,.32,'waveband'),(group-.22,.22,'zincsteel'),(0,.24,'waveband')) if fine else ((fh-.25,.5,'waveband'),)):
            o=A_(a); nn=o[:,:2]-c; nn/=np.linalg.norm(nn,axis=1)[:,None]; p=o[:,:2]+nn*.07; V=np.r_[np.c_[p,np.full(n,z)],np.c_[p,np.full(n,z+hh)]]; m.add(V,[[i,j,n+j,n+i] for i,j in J],None,I[mat],.5,True)
        if fine:   # sashes pushed open
            r=np.random.default_rng(3+ph)
            for i in r.choice(n,max(3,n//11),replace=False): j=(i+1)%n; t=a[j,:2]-a[i,:2]; L=np.linalg.norm(t); t/=L; nv=np.array([t[1],-t[0]]); z=r.choice([1.0,1.0+fh]); p=a[i,:2]+t*min(L,.9)*.1; w_=min(L*.9,.95); quad(m,[(*(p+nv*.42),z),(*(p+t*w_+nv*.42),z),(*(p+t*w_+nv*.05),z+.62),(*(p+nv*.05),z+.62)],'frostglass')
        return m
    def make(S,g,fine):
        for k,(q,hh) in enumerate([(ring,h)]+([(low['ring'],low['h'])] if low else [])):
            q=A_(q); q=q if area(q)>0 else q[::-1]; n=int((hh-4.)//group); z0=hh-4.-n*group
            for ph in(0,1):
                key=f'wavegroup{k}{ph}{int(fine)}{int(abs(area(q)))}'; S.lib[key]=('m',module(q,ph,fine)); S.put(key,[T((0,0,z0+i*group)) for i in range(ph,n,2)])
            prism(g,q,0,z0,'deepglass'); a=curve(q,n%2,fine); m=len(a); V=np.r_[np.c_[a[:,:2],np.full(m,hh-4.)],np.c_[a[:,:2],np.full(m,hh)]]; g.add(V,[[i,(i+1)%m,m+(i+1)%m,m+i] for i in range(m)],[[(x/1.15,0),(y/1.15,0),(y/1.15,1.2),(x/1.15,1.2)] for x,y in((a[i,2]%90,a[i,2]%90+1.2) for i in range(m))],I['waveglass'],.5,True); g.add(V[:,:],[[m+i,m+(i+1)%m,(i+1)%m,i] for i in range(m)],None,I['sheetgrey'],.4,True)
            cap(g,q,hh-2.2,'roof_grey'); c=q.mean(0); box(g,(*c,hh-.6),(12,9,3.4),0,I['sheetgrey'],.5); tube(g,[(*p[:2],hh) for p in np.r_[a,a[:1]]],.16,'zincsteel',4)
    F,N=both(make); q=A_(ring); q=q if area(q)>0 else q[::-1]; i=int(np.argmin((q+np.roll(q,-1,0))[:,1])); c=(q[i]+q[(i+1)%len(q)])/2; return F,N,[pt('waveglass',c[0],c[1]-2,h*.55)]
# ---------------------------------------------------------------- the tower that is square at its foot and three-cornered at its head
def tritower(h=305.,base=((-26,25),(26,25),(33,12.5),(16,-32.5),(-18,-32.5),(-33,13)),top=((-2.2,22),(2.2,22),(19.5,-10.5),(16.5,-13),(-16.5,-13),(-19.5,-10.5)),ztop=(305,305,286,284,284,286),fh=4.5,plant=(131,151,246)):
    B=A_(base)*[1,-1]; U=A_(top)*[1,-1]; zt=A_(ztop)   # written with the front at +y, turned over here
    at=lambda z:B+(U-B)*min(1,z/286.)
    def make(S,g,fine):
        Z=np.linspace(6.,284.,22 if fine else 12); n=6; R=np.array([np.c_[at(z),np.full(n,z)] for z in Z]); R=np.concatenate([R,np.c_[U,zt][None]])
        for j in range(n):
            k=(j+1)%n; P=np.stack([R[:,j],R[:,k]],1); L=np.linalg.norm(P[:,1,:2]-P[:,0,:2],axis=1); uv=np.stack([np.stack([-L/2,L/2],1)/1.5+30,P[...,2]/fh],-1); front=j==0; grid(g,P,I['parktall' if not front else 'parkglass'],uv=uv,smooth=False,rnd=.5,flip=True)
        out=lambda p,z,d:p+(p-A_((0,0)))/np.linalg.norm(p,axis=1)[:,None]*d
        for i,z in enumerate(np.arange(6.+fh,283.,fh if fine else fh)):
            q=at(z); a=out(q,z,.30)
            for j in range(n):
                k=(j+1)%n
                if np.linalg.norm(q[k]-q[j])<2.: continue
                hh=(1.15 if z<150 else .55) if j==0 else .55
                if j not in(0,1,5) and not fine and i%2: continue
                V=np.r_[np.c_[a[[j,k]],[z,z]],np.c_[a[[j,k]],[z+hh]*2]]; g.add(V,[[0,1,3,2]],None,I['zincsteel' if j==0 else 'slatepanel'],.5)
                if fine: V=np.r_[np.c_[a[[j,k]],[z+hh]*2],np.c_[q[[j,k]],[z+hh]*2]]; g.add(V,[[0,1,3,2]],None,I['zincsteel'],.5)
        for p in plant:   # plant floors behind louvres
            for zz in np.arange(p,p+fh*(2 if p<200 else 1),fh): q=out(at(zz+fh*.3),zz,.16); q2=out(at(zz+fh*.9),zz,.16); [g.add(np.r_[np.c_[q[[j,(j+1)%n]],[zz+fh*.3]*2],np.c_[q2[[j,(j+1)%n]],[zz+fh*.95]*2]],[[0,1,3,2]],None,I['blackmetal'],.3) for j in range(n)]
        for j in range(n): tube(g,np.c_[out(R[:,j,:2],0,.18),R[:,j,2]],.42 if j<2 else .30,'satinsteel',5 if fine else 4,cap=False)
        cap(g,U[::-1],282.,'roof_grey'); tube(g,np.c_[out(U,0,.18),zt][[0,1,2,3,4,5,0]],.34,'satinsteel',4); box(g,(0,6,286),(10,9,7),0,I['cleanwhite'],.5)
        for s in(-1,1):   # dark bare heads of the two side faces
            a,b=(A_((*U[1],0)),A_((*U[2],0))) if s>0 else (A_((*U[5],0)),A_((*U[0],0))); o=.34; d=(b-a)/np.linalg.norm(b-a); nn=A_((d[1],-d[0],0)); za,zb=(305,286) if s>0 else (286,305); g.add([a+nn*o+[0,0,277],b+nn*o+[0,0,277],b+nn*o+[0,0,zb-.6],a+nn*o+[0,0,za-.6]],[[0,1,2,3]],None,I['slatepaint'],.3)
        # the open foot: columns and a glass hall set back
        q=at(0.); i=q*.90; prism(g,i[::-1],0,6.2,'deepglass'); ql=out(q,0,1.6); prism(g,ql[::-1],5.4,6.6,'zincsteel',top='zincsteel',under='sheetgrey')
        for j in range(n):
            a,b=q[j],q[(j+1)%n]; L=np.linalg.norm(b-a); m=max(1,round(L/8.5)); [lathe(g,[(.55,0),(.55,5.6)],10 if fine else 6,I['cleanwhite'],c=(*(a+(b-a)*t/m),0),cap=False) for t in range(m)]
    F,N=both(make); return F,N,[pt('tritwist',0,-25,120),pt('tritwist',-16,-4,238,(-1,0,0))]
MAKE=dict(parktower=parktower,wavetower=wavetower,tritower=tritower)
