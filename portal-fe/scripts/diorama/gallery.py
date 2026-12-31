"""Galleries (haenggak) and their network.

A wing is a straight roofed range. Its ends say what it meets, so roofs, eaves and walls run on around corners
instead of piercing one another. Local frame of a wing: x along its length, front = -Y, z = 0 at the ground."""
import numpy as np
from kit import *
import parts as P, hanok as H
from parts import I, PITCH, RT

class End:
    """kind: G free gable, M mitred corner, T run into the side of another range, H tucked under a taller roof.
    c: distance from the wing centre to the other centre line (M, T) or to the end of the roof (G, H). way: side of a corner, -1 front, 1 back"""
    def __init__(s,kind,c,way=0,own=True): s.kind,s.c,s.way,s.own=kind,float(c),way,own
    def at(s,side,o):
        o=np.asarray(o,float)
        if s.kind=='T' or s.kind=='M' and side==s.way: return s.c-o
        return s.c+o if s.kind=='M' else np.full_like(o,s.c)

class Wing:
    def __init__(s,x,y,a,d,left,right,z,front='',back='',style='gung',dan=True,tall=0): s.x,s.y,s.a,s.d,s.ends,s.z,s.front,s.back,s.style,s.dan,s.tall=x,y,a,d,(left,right),z,front,back,style,dan,tall
    def lim(s,side,o): return -s.ends[0].at(side,o),s.ends[1].at(side,o)
VERGE=.95
def shape(w):
    ov=min(1.25,w.d*.24); h=H.Hall(10,w.d-2*ov,4,1,roof='mat',over=ov,col=float(np.clip(2.35+w.d*.11,2.5,3.6))+w.tall,base=.45 if w.d<8 else .6,paint='dan' if w.dan else 'plain')
    t=H.tier(h,h.base); t.L=1e-6; t.B=0.; t.up=False; t.lower0=True; t.co=h.d/2; t.Bc=w.d/2; t.cor=ov; return h,t
def roof_z(t,o): o=np.asarray(o,float); return H.surf(t,1e4,t.Bc,o*0,o)
def side_m(k): return T(rz=0 if k<0 else np.pi)
def bays(w,t,k):
    """column positions on one side, in the frame of that side (x runs to the right seen from outside)"""
    a,b=w.lim(k,t.co); a,b=(float(a),float(b)) if k<0 else (-float(b),-float(a)); e=w.ends if k<0 else w.ends[::-1]
    if e[0].kind=='G': a+=VERGE
    if e[1].kind=='G': b-=VERGE
    n=max(1,int(round((b-a)/3.0))); return np.linspace(a,b,n+1),e
def letters(w,k,n): s=(w.front if k<0 else w.back) or 'S'; return (s*(n//len(s)+1))[:n]
def quad(g,R,x0,x1,o,z0,z1,m,u0=0,u1=1,v0=0,v1=1): g.add(np.array([(x0,-o,z0),(x1,-o,z0),(x1,-o,z1),(x0,-o,z1)])@R,[[0,1,2,3]],[[(u0,v0),(u1,v0),(u1,v1),(u0,v1)]],I[m])
def lay(w,k,t,o):
    """x limits of one slope at distance o from the ridge, in the frame of that side"""
    a,b=w.lim(k,o); return (a,b) if k<0 else (-b,-a)
STONE=.60  # share of the wall height taken by the masonry of an outer wall
def base(w,h,t,g):
    ex=min(.75,t.cor-.35); o=t.co+ex
    for k in(-1,1):
        W=side_m(k); R=W[:3,:3].T; a,b=(float(v) for v in lay(w,k,t,o)); ia,ib=(float(v) for v in lay(w,k,t,0.)); 
        quad(g,R,a,b,o,-2.4,h.base-.15,'ashlar',a,b,-2.4,h.base-.15); quad(g,R,a-.0,b+.0,o+.04,h.base-.15,h.base,'stone',a,b,0,.15); g.add(np.array([(a,-o-.04,h.base),(b,-o-.04,h.base),(ib,0,h.base),(ia,0,h.base)])@R,[[0,1,2,3]],None,I['slab'],.5)
    for i,e in enumerate(w.ends):
        if e.kind in'GH': s=-1 if i==0 else 1; W=T((s*e.c,0,0),rz=s*np.pi/2); V=np.array([(-o,-.0,-2.4),(o,0,-2.4),(o,0,h.base),(-o,0,h.base)])@W[:3,:3].T+W[:3,3]; g.add(V,[[0,1,2,3]],[[(-o,-2.4),(o,-2.4),(o,h.base),(-o,h.base)]],I['ashlar'],.5)
def far(w):
    S=H.Scene(); g=S.g('far'); h,t=shape(w); dan=w.dan; base(w,h,t,g); ye=lambda o:roof_z(t,o); n=lambda a,b:max(2,int((b-a)/5)+1)
    for k in(-1,1):
        W=side_m(k); R=W[:3,:3].T; O=np.linspace(t.Bc,0,4); A,B=lay(w,k,t,O); ns=n(A.min(),B.max()); f=np.linspace(0,1,ns); X=A[None]+(B-A)[None]*f[:,None]; Z=np.broadcast_to(ye(O)+.07,X.shape); grid(g,np.stack([X,np.broadcast_to(-O,X.shape),Z],2)@R,I['roofpat'],uv=np.stack([np.broadcast_to((t.Bc-O)*1.1/.345,X.shape),X/PITCH],2),flip=False)
        a,b=(float(v) for v in lay(w,k,t,t.Bc)); a2,b2=(float(v) for v in lay(w,k,t,t.Bc-.28)); U=np.linspace(0,1,ns); x1=a+(b-a)*U; x0=a2+(b2-a2)*U; ze=float(ye(t.Bc)); e1=np.c_[x1,np.full(ns,-t.Bc+.02),np.full(ns,ze+.10)]; e0=np.c_[x0,np.full(ns,-t.Bc+.30),np.full(ns,ze-.36)]; grid(g,np.stack([e0,e1],1)@R,I['eaveband' if dan else 'eavebandp'],uv=np.stack([np.stack([x1/2.88,x1*0],1),np.stack([x1/2.88,x1*0+1],1)],1),flip=True)
        a3,b3=(float(v) for v in lay(w,k,t,t.co)); x2=a3+(b3-a3)*U; e2=np.c_[x2,np.full(ns,-t.co-.02),np.full(ns,t.pur+.1)]; grid(g,np.stack([e2,e0],1)@R,I['soffitpat' if dan else 'pine'],uv=np.stack([np.stack([x1/PITCH,x1*0],1),np.stack([x1/PITCH,x1*0+1],1)],1),flip=True)
        cu,e=bays(w,t,k); L=letters(w,k,len(cu)-1); q=lambda *v,**kw:quad(g,R,*v,**kw); H_=t.zc0-t.z0; zs=t.z0+H_*STONE; red='red' if dan else 'pine'
        for x in cu: q(x-t.cr,x+t.cr,t.co+.09,t.z0,t.zc1,red)
        for i,c in enumerate(L):
            x0,x1=cu[i],cu[i+1]; q(x0,x1,t.co+.06,t.zc0,t.zc1,'chang0' if dan else 'pine')
            if c=='O': continue
            if c in'DHN':
                s=t.z0+(.35 if c!='N' else H_*.36); q(x0,x1,t.co,t.z0,s,red if c!='N' else 'pinkwall' if dan else 'pinewall',0,x1-x0,0,s-t.z0); m=3 if x1-x0>2.6 else 2; f0,f1=x0+.16,x1-.16; q(x0,x1,t.co-.005,s,t.zc0,red); [q(f0+(f1-f0)*j/m,f0+(f1-f0)*(j+1)/m,t.co+.02,s,t.zc0-.05,'door_han' if c=='H' or not dan else 'door_leaf') for j in range(m)]
            elif c=='G': q(x0,x1,t.co-.02,t.z0,t.zc0,'plank',0,x1-x0)
            elif c=='V': s=t.z0+H_*.30; q(x0,x1,t.co,t.z0,s,'pinkwall' if dan else 'pinewall',0,x1-x0,0,s-t.z0); q(x0,x1,t.co-.02,s,t.zc0,'dark'); [q(x0+(x1-x0)*j/7-.04,x0+(x1-x0)*j/7+.04,t.co+.03,s,t.zc0,red) for j in range(1,7)]
            elif c=='P': q(x0,x1,t.co,t.z0,t.zc0,'pinkwall' if dan else 'pinewall',0,x1-x0,0,H_); xm=(x0+x1)/2; q(xm-.45,xm+.45,t.co+.03,t.z0+H_*.42,t.z0+H_*.86,'door_han')
            else: q(x0,x1,t.co,zs,t.zc0,'pinkwall' if dan else 'pinewall',0,x1-x0,0,t.zc0-zs)
        # masonry covers the posts of an outer wall
        i=0
        while i<len(L):
            j=i
            while j<len(L) and L[j]=='S': j+=1
            if j>i: x0,x1=cu[i]-t.cr*(i==0),cu[j]+t.cr*(j==len(L)); q(x0,x1,t.co+.24,t.z0-.02,zs,'sagoe',x0,x1,0,zs-t.z0); g.add(np.array([(x0,-t.co-.24,zs),(x1,-t.co-.24,zs),(x1,-t.co+.05,zs+.10),(x0,-t.co+.05,zs+.10)])@R,[[0,1,2,3]],None,I['stone'],.5)
            i=max(j,i+1)
        q(cu[0],cu[-1],t.co+.1,t.zc1,t.pur+.05,'wingband' if dan else 'pine',0,round((cu[-1]-cu[0])/1.6) or 1)
    tops(S,w,t,lambda p,ww,hh,m:sweep(S.g('far'),[(-ww/2,0),(ww/2,0),(ww/2,hh),(-ww/2,hh)],p,I[m]),False); return S
def tops(S,w,t,rg,near):
    """ridge, corner ridges and gable ends"""
    z0=float(roof_z(t,0.))-.10; xl,xr=-w.ends[0].c,w.ends[1].c; a=xl+(.12 if w.ends[0].kind=='G' else 0); b=xr-(.12 if w.ends[1].kind=='G' else 0); rise=lambda x:x*0+sum(.22*np.clip(1-abs(x-e)/2.5,0,1)**2 for e,q in((xl,w.ends[0]),(xr,w.ends[1])) if q.kind=='G'); xs=np.unique(np.r_[a,np.clip([a+2.5,b-2.5],a,b),b]); rg(np.c_[xs,xs*0,z0+rise(xs)],.30,.46,'ridgetile'); dan=w.dan; g=S.g('gable')
    if near:
        for e,s in zip(w.ends,(-1,1)):
            if e.kind=='G': S.put('mangwa',[frame((s*(e.c-.10),0,z0+.22+.30),(0,s,0),(-s,0,0),(0,0,1))@T(s=.9)])
    for e,s in zip(w.ends,(-1,1)):
        if e.kind=='M' and e.own: o=np.linspace(.15,t.Bc-.12,4); rg(np.c_[s*(e.c+o),-e.way*o,roof_z(t,o)+.02],.24,.26,'ridgetile')
        if e.kind!='G': continue
        x=e.c; oe=t.Bc-.45
        for sy in(-1,1): o=np.linspace(.1,oe,3); rg(np.c_[np.full(3,s*(x-.28)),-sy*o,roof_z(t,o)+.03],.26,.28,'ridgetile')
        oo=np.linspace(-oe-.2,oe+.2,7); zb=t.zc0; extrude(g,np.r_[np.c_[oo,roof_z(t,np.abs(oo))-.02],[(oe*.9,zb+.1),(-oe*.9,zb+.1)]],.05,I['wood' if dan else 'pine'],T=frame((s*(x-.50),0,0),(0,1,0),(-1,0,0),(0,0,1)))
        for sy in(-1,1): o=np.linspace(0,oe+.15,5); z=roof_z(t,o); extrude(g,np.r_[np.c_[sy*o,z-.03],np.c_[sy*o,z-.34][::-1]],.05,I['red' if dan else 'pine'],T=frame((s*(x-.05),0,0),(0,1,0),(-1,0,0),(0,0,1)))
        W=T((s*(x-VERGE),0,0),rz=s*np.pi/2); c=t.co; q=lambda x0,x1,o,z0,z1,m,*u:g.add(np.array([(x0,-o,z0),(x1,-o,z0),(x1,-o,z1),(x0,-o,z1)])@W[:3,:3].T+W[:3,3],[[0,1,2,3]],[[(0,0),(x1-x0,0),(x1-x0,z1-z0),(0,z1-z0)]],I[m]); zs=t.z0+(t.zc0-t.z0)*STONE; q(-c-.1,c+.1,.22,t.z0,zs,'sagoe'); q(-c,c,0,zs,t.pur+.1,'pinkwall' if dan else 'pinewall'); [q(v-.13,v+.13,.05,zs,t.pur,'red' if dan else 'pine') for v in(-c,0,c)]; q(-c,c,.06,t.zc0,t.zc1,'red' if dan else 'pine')
def near(w):
    """every member modelled; identical members are instances, so a long range costs little"""
    S=H.Scene(); h,t=shape(w); dan=w.dan; g=S.g('frame'); base(w,h,t,S.g('podium')); red='red' if dan else 'pine'
    tops(S,w,t,lambda p,ww,hh,m:H.ridge_cap(S.g('ridge'),p if len(p)>1 else np.r_[p,p],ww,hh,m),True); O=np.linspace(t.Bc,.04,6); Z=roof_z(t,O); tg=np.gradient(np.c_[-O,Z],axis=0); key=f'{w.d:.2f}{dan}'
    def strips(m,x,o0,o1):
        """one cover row or channel row from o0 (eave) up to o1"""
        o=np.linspace(o0,o1,max(3,int((o0-o1)/.9)+2)); z=roof_z(t,o); return o,z
    def cover(m,x,o0,o1): o,z=strips(m,x,o0,o1); H.strip(m,np.c_[np.full(len(o),x),-o,z+.040],np.tile((1.,0,0),(len(o),1)),RT,I['tile'],.345)
    def channel(m,x,o0,o1):
        o,z=strips(m,x,o0,o1); c=np.array([-1,-.4,.4,1.]); Q=np.stack([x+np.broadcast_to(c*.155,(len(o),4)),np.broadcast_to(-o[:,None],(len(o),4)),z[:,None]+.055*c*c],2); l=(o0-o)/.125; grid(m,Q,I['tilec'],uv=np.stack([np.broadcast_to(l[:,None],Q.shape[:2]),np.broadcast_to(c*.5+.5,Q.shape[:2])],2))
    m=M(); cover(m,0,t.Bc,.04); S.lib['row1~'+key]=('m',m); m=M(); channel(m,0,t.Bc,.04); S.lib['row0~'+key]=('m',m); sl=np.arctan2(float(roof_z(t,t.Bc-.4)-roof_z(t,t.Bc)),.4); ty=np.array([0,np.cos(sl),np.sin(sl)]); tz=np.array([0,-np.sin(sl),np.cos(sl)])
    for k in(-1,1):
        W=side_m(k); R=W[:3,:3].T; e=w.ends if k<0 else w.ends[::-1]; a,b=(float(v) for v in lay(w,k,t,t.Bc)); a0,b0=(float(v) for v in lay(w,k,t,0.)); lo,hi=min(a,a0),max(b,b0); rows=S.g('roof'); full={0:[],1:[]}; ce=[]; ke=[]
        for i in range(int(np.floor(lo/PITCH))*2,int(np.ceil(hi/PITCH))*2+1):
            x=i*PITCH/2; cv=i%2==0; pad=.10 if e[0].kind=='G' and x<0 or e[1].kind=='G' and x>0 else .0
            if x<lo+pad or x>hi-pad: continue
            o1=max(0.,(a0-x) if a<a0 else 0.,(x-b0) if b>b0 else 0.); o0=min(t.Bc,(x-a0) if a>a0 else 1e9,(b0-x) if b<b0 else 1e9)   # outer corner starts below the ridge, inner corner ends at the valley
            if o0-o1<.25: continue
            if o0>t.Bc-.01 and o1<.01: full[int(cv)].append(W@T((x,0,0)))
            else: q=M(); (cover if cv else channel)(q,x,o0,max(o1,.04)); rows.merge(q,W)
            if o0>t.Bc-.01: (ce if cv else ke).append(W@frame((x,-t.Bc,float(roof_z(t,t.Bc))+(.04 if cv else 0)),(1,0,0),ty,tz))
        for v,L in full.items():
            if L: S.put(f'row{v}~'+key,L)
        S.put('cend',ce); S.put('kend',ke)
        # rafters, flying rafters and the boards of the eave
        us=np.arange(int(np.ceil((a+.15)/PITCH)),int(np.floor((b-.15)/PITCH))+1)*PITCH; E=t.E; ze=float(roof_z(t,t.Bc)); oin=t.co-t.oin; zin=t.ye-t.rd[0]+.19*(t.Bc-E-oin); e0=np.array([0,-(t.Bc-E),ze-t.rd[0]]); q0=np.array([0,-oin,zin]); y=(q0-e0)/np.linalg.norm(q0-e0); x_=np.array([1.,0,0]); z_=np.cross(x_,y); ln=min(1.,np.linalg.norm(q0-e0)/3.3); S.put('rafter',[W@frame(e0+[u,0,0],x_,y,z_)@T(s=(1,ln,1)) for u in us]); zf=ze-.31; c=e0+[0,-(E-.17),0]; yb=np.array([0,1,(e0[2]+.130-zf)/(E-.17)]); yb/=np.linalg.norm(yb); S.put('buyeon',[W@frame(np.array([u,c[1],zf]),x_,yb,np.cross(x_,yb)) for u in us]); ge=S.g('eave')
        def strip2(o0,z0,o1,z1,m,v=(0,1),flip=True): p,q=[lay(w,k,t,o) for o in(o0,o1)]; X0=np.linspace(float(p[0]),float(p[1]),3); X1=np.linspace(float(q[0]),float(q[1]),3); grid(ge,np.stack([np.c_[X0,np.full(3,-o0),np.full(3,z0)],np.c_[X1,np.full(3,-o1),np.full(3,z1)]],1)@R,I[m],uv=np.stack([np.stack([X0/PITCH+.5,X0*0+v[0]],1),np.stack([X0/PITCH+.5,X0*0+v[1]],1)],1),flip=flip)
        strip2(t.Bc-E,e0[2]+.116,oin,zin+.116,'soffit'); strip2(t.Bc-.13,ze-.165,t.Bc-E,e0[2]+.25,'gaepan',(0,.92)); strip2(t.Bc-E+.03,e0[2]+.125,t.Bc-E+.03,e0[2]+.285,'chak'); strip2(t.Bc-.11,ze-.17,t.Bc-.11,ze-.02,'reddk' if dan else 'pine')
        cu,_=bays(w,t,k); L=letters(w,k,len(cu)-1); r=t.cr; bx=lambda x0,x1,o,z0,z1,d,m:x1-x0>.02 and z1-z0>.01 and box(g,((x0+x1)/2,-o,(z0+z1)/2),(x1-x0,d,z1-z0),0,I[m],T=W); H_=t.zc0-t.z0; zs=t.z0+H_*STONE
        for u in cu: p=np.array([u,-t.co,t.z0])@R; lathe(g,[(r*1.7,-.02),(r*1.35,.12)],8,I['stone'],c=p); lathe(g,[(r*1.02,.1),(r*.95,t.zc1-t.z0)],10,I[red],c=p,cap=False)
        for i,c in enumerate(L):
            x0,x1=cu[i],cu[i+1]; H.tbox(g,W,x0+r-.02,x1-r+.02,t.co+.02,t.zc0,t.zc1,.2,next(n for m,n in H.CHB if x1-x0-2*r<=m+1 or n=='chang2') if dan else 'pine'); H.tbox(g,W,x0,x1,t.co,t.zb,t.pur,.22,'doriS' if dan else 'pine')
            if c in'DHN':
                t.h.paint='dan' if dan and c!='H' else 'plain'; H.bay(S,t,W,g,bx,x0+r,x1-r,t.co,'D' if c!='N' else 'N',dan) if c!='H' else H.bay(S,t,W,g,lambda a_,b_,o,z0,z1,d,m:bx(a_,b_,o,z0,z1,d,{'pine':red,'pinewall':'pinkwall' if dan else 'pinewall'}.get(m,m)),x0+r,x1-r,t.co,'D',False)
            elif c=='G': H.bay(S,t,W,g,bx,x0+r,x1-r,t.co,'G',dan)
            elif c=='V': s=t.z0+H_*.30; m=max(5,int((x1-x0-2*r)/.19)); bx(x0+r,x1-r,t.co-.03,t.z0,s,.10,'pinkwall' if dan else 'pinewall'); [bx(x0+r,x1-r,t.co,zz,zz+.12,.16,red) for zz in(t.z0,s,t.zc0-.12)]; 'O' in w.front+w.back or bx(x0+r,x1-r,t.co-.10,s,t.zc0,.02,'dark'); [bx(x0+r+(x1-x0-2*r)*j/m-.03,x0+r+(x1-x0-2*r)*j/m+.03,t.co,s+.1,t.zc0-.1,.06,red) for j in range(1,m)]
            elif c=='P': bx(x0+r,x1-r,t.co-.03,t.z0,t.zc0,.10,'pinkwall' if dan else 'pinewall'); xm=(x0+x1)/2; S.put('leafh',[W@frame((xm,-t.co-.03,t.z0+H_*.42),(.9,0,0),(0,1,0),(0,0,H_*.44))]); [bx(xm-.52,xm+.52,t.co+.03,z,z+.09,.12,red) for z in(t.z0+H_*.40,t.z0+H_*.86)]
            elif c=='S': bx(x0+r,x1-r,t.co-.03,zs,t.zc0,.10,'pinkwall' if dan else 'pinewall'); bx(x0+r,x1-r,t.co,zs+.08,zs+.20,.16,red); bx((x0+x1)/2-.06,(x0+x1)/2+.06,t.co,zs+.2,t.zc0,.14,red)
        i=0
        while i<len(L):
            j=i
            while j<len(L) and L[j]=='S': j+=1
            if j>i: x0,x1=cu[i]-r*(i==0),cu[j]+r*(j==len(L)); gs=S.g('podium'); quad(gs,R,x0,x1,t.co+.24,t.z0-.02,zs,'sagoe',x0,x1,0,zs-t.z0); gs.add(np.array([(x0,-t.co-.24,zs),(x1,-t.co-.24,zs),(x1,-t.co+.05,zs+.10),(x0,-t.co+.05,zs+.10)])@R,[[0,1,2,3]],None,I['stone'],.5)
            i=max(j,i+1)
        ik=[W@frame((u,-t.co,t.zp),(1,0,0),(0,1,0),(0,0,t.kz)) for u in cu]; S.put('ik',ik); [quad(g,R,cu[i],cu[i+1],t.co-.05,t.zp,t.zb+.02,'plaster' if dan else 'pinewall') for i in range(len(L))]
        if 'O' not in L and not ('V' in L and 'O' in w.front+w.back): a_,b_=float(cu[0]),float(cu[-1]); quad(S.g('inner'),R,a_,b_,t.co-.5,t.z0,t.zc1,'dark')
    H.libs(S)
    if not dan:
        for n in('rafter','buyeon','ik'):
            if n in S.inst: S.inst[n+'_p']=S.inst.pop(n); S.lib[n+'_p']=('m',H.plain(S.lib.pop(n)[1]))
        keep={I[x] for x in('tile','tilec','stone','ashlar','slab','ridgetile','plaster','pine','pinewall','dark','sagoe','plank')}
        for m in S.m.values(): m.mat=[a if a in keep else I['pine'] for a in m.mat]
    return S
def tilt(S,w,z0,z1):
    """lets the floor follow the ground from one end to the other; uprights stay upright"""
    a,b=-w.ends[0].c,w.ends[1].c; k=(z1-z0)/max(b-a,1e-6)
    if abs(k)<1e-4: return S
    for m in S.m.values(): m.v=[np.c_[v[:,0],v[:,1],v[:,2]+(v[:,0]-(a+b)/2)*k] for v in m.v]
    for Ts in S.inst.values():
        for q in Ts: q[:,2,3]+=(q[:,0,3]-(a+b)/2)*k
    return S
def network(R,z,taller=()):
    """R: [(x,y,w,d,a)] roof plans -> [Wing or None]. Ends that touch another range are joined to it"""
    R=[list(r) for r in R]; n=len(R); ax=[np.array([np.cos(r[4]),np.sin(r[4])]) for r in R]; no=[np.array([-v[1],v[0]]) for v in ax]; C=[np.array(r[:2]) for r in R]; par=list(range(n))
    def root(i):
        while par[i]!=i: i=par[i]
        return i
    ends={}; own={}
    for i,r in enumerate(R):
        for s in(-1,1):
            if (i,s) in ends: continue
            E=C[i]+ax[i]*s*r[2]/2; best=None
            for j,q in enumerate(R):
                if j==i: continue
                c=abs(ax[i]@ax[j]); v=E-C[j]; x,y=v@ax[j],v@no[j]
                if c<.26 and abs(y)<q[3]/2+1.6 and abs(x)<q[2]/2+1.4: best=('L' if q[2]/2-abs(x)<r[3]*.5+min(2.2,q[3]*.35) else 'T',j,x,y); break
                if c>.97 and abs(y)<1.2 and abs(x)<q[2]/2+1.4 and abs(q[3]-r[3])<2.2: best=('C',j,x,y)
            if best is None: 
                near=min((float(np.hypot(*(E-np.array(t[:2])))-t[2]) for t in taller),default=9); ends[i,s]=End('H',r[2]/2+(1.1 if near<2.5 else 0)) if near<2.5 else End('G',r[2]/2); continue
            k,j,x,y=best; q=R[j]; par[root(i)]=root(j); d=(C[j]-C[i])@ax[i]*s
            if k=='C': ends[i,s]=End('H',abs((E-C[i])@ax[i])+max(0.,(abs(x)-q[2]/2)/2)); continue
            # the centre line of j crosses that of i at this distance
            den=ax[i]@no[j]; cross=((C[j]-C[i])@no[j])/den*s if abs(den)>1e-6 else d
            if k=='T': ends[i,s]=End('T',cross); continue
            t=1 if x>0 else -1; X=C[i]+ax[i]*s*cross; other=abs((X-C[j])@ax[j]); wi=1 if (C[j]-X)@no[i]>0 else -1; wj=1 if (C[i]-X)@no[j]>0 else -1
            if isinstance(ends.get((j,t)),End) and ends[j,t].kind!='G': ends[i,s]=End('T',cross); continue
            ends[i,s]=End('M',cross,wi,True); ends[j,t]=End('M',other,wj,False)
    G={}
    for i in range(n): G.setdefault(root(i),[]).append(i)
    out=[None]*n
    for g in G.values():
        m=float(np.median([R[i][3] for i in g]))
        for i in g:
            d=m if abs(R[i][3]-m)<.16*m else R[i][3]; a,b=ends[i,-1],ends[i,1]; w=Wing(C[i][0],C[i][1],R[i][4],d,a,b,0); p=[C[i]+ax[i]*(-a.c),C[i]+ax[i]*b.c]; w.zz=[float(z(*q)) for q in p]; w.joined=a.kind in'MT' or b.kind in'MT'; w.vote=(a.way if a.kind=='M' else 0)+(b.way if b.kind=='M' else 0); w.size=len(g); w.i=i; out[i]=w
    return out
