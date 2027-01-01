"""Cable car over a strait: tall tube pylons that carry two standing ropes, cabins in two colours, a station on each shore, the cable-stayed bridge and the red arch beside it, and what stands on the island at its end: aquarium, big wheel, ship-shaped deck, footbridge.
Makers follow landmarks.py: local axes front = -Y, x right, z up, metres, returning (far, near, parts)."""
import numpy as np, hanok as H
from kit import *
from parts import I
from masonry import pt
from sights import rod
from steam import tube, turned, unit
from seafront import quad
from sayuwon import A_, ccw, side, lid, body, railing
from seomun import word, pane, bx, put_, twin, wall_, LATIN, HANJA, _V, _C
E4=np.eye(4); UP=A_([0,0,1])
HANJA.setdefault('관',[[(.04,.95),(.52,.95),(.45,.64)],[(.26,.62),(.26,.42)],[(0,.40),(.60,.40)],[(.74,1.02),(.74,.34)],[(.74,.70),(.98,.70)],[(.16,.26),(.16,0),(.92,0)]])
for k,v in {'ㅛ':(0,[[(0,.06),(1,.06)],[(.32,1),(.32,.06)],[(.68,1),(.68,.06)]]),'ㅖ':(1,[[(.42,1),(.42,0)],[(.95,1),(.95,0)],[(0,.68),(.42,.68)],[(0,.38),(.42,.38)]]),'ㅡ':(0,[[(0,.5),(1,.5)]])}.items(): _V.setdefault(k,v)
for k,v in dict(H=[[(.08,1),(.08,0)],[(.92,1),(.92,0)],[(.08,.5),(.92,.5)]],I=[[(.5,1),(.5,0)]],Q=[[(.5+.47*np.cos(a),.5+.5*np.sin(a)) for a in np.linspace(0,2*np.pi,11)],[(.6,.3),(.95,-.05)]],G=[[(.95,.82),(.65,1),(.3,1),(.05,.72),(.05,.28),(.3,0),(.65,0),(.95,.18),(.95,.48),(.6,.48)]],Y=[[(.02,1),(.5,.5),(.98,1)],[(.5,.5),(.5,0)]]).items(): LATIN.setdefault(k,v)
def lib(S,n,make):
    if n not in S.lib: m=M(); make(m); S.lib[n]=('m',m)
def both(f):
    out=[]
    for lite in(True,False): S=H.Scene(); f(S,S.g('b'),lite); out.append(S)
    return out
def beam(g,p,q,w,h,mat,rnd=.5):
    """bar from p to q, upright ones too"""
    p,q=A_(p),A_(q); d=q-p; L=float(np.linalg.norm(d))
    if L<.02: return
    x=d/L; y=np.cross(UP if abs(x[2])<.98 else A_([0,1.,0]),x); y/=np.linalg.norm(y); bx(g,(0,0,0),(L,w,h),mat,frame((p+q)/2,x,y,np.cross(x,y)),rnd)
def flat(g,q,z,mat,rnd=.5): g.add(A_([[*p[:2],z if len(p)<3 else p[2]] for p in q]),[list(range(len(q)))],None,I[mat],rnd)
def slabz(g,q,z0,z1,mat,top=None,under=None,rnd=.5): body(g,q,z0,z1,mat,top or mat,under=under or mat,rnd=rnd)
def rect(x0,y0,x1,y1): return [(x0,y0),(x1,y0),(x1,y1),(x0,y1)]
def disc(g,c,ax,r,w,mat,n=12,hub=None):
    """wheel on an axis, w wide"""
    a=A_(ax)*w/2; turned(g,A_(c)-a,[(r*.2,0),(r,0),(r,w),(r*.2,w)],mat,n,ax,smooth=False)
    if hub: turned(g,A_(c)-a*1.3,[(r*.3,0),(r*.3,w*1.3),(.001,w*1.3)],hub,max(6,n//2),ax,smooth=False)
# ---------------------------------------------------------------- pylon
def saddle(ya,yb,sa,sb,h,n=24):
    """line of the rope over the head of a pylon: level somewhere between its two ends, where it leaves with the falls sa and sb"""
    y=np.linspace(-ya,yb,n+1); s=sa-(sa+sb)*(y+ya)/(ya+yb); z=np.r_[0,np.cumsum((s[1:]+s[:-1])/2*np.diff(y))]; return np.c_[y,h+z-z.max()]
def liftpylon(h=43.,base=(5.4,5.4),rings=(.25,.51),collar=.78,saddles=(13.,11.,.22,.085),off=5.3,leg=(.62,.50),decks=((.78,1),(.64,0)),stair=True,ladder=False,foot=0.):
    """pylon on four splayed tubes tied by rings and inverted V braces. h: rope over the foot, base: half the spacing of the legs across and along, rings: places of the ties, collar: where the legs meet the head, saddles: how far the rope rests run out on the front and the back and how steeply the rope leaves there, off: from the middle to a rope, decks: galleries (place, 1 on both sides or 0 behind only). foot: how far the legs go on below"""
    def make(S,g,lite):
        zc=h*collar; neck=A_([1.45,1.75]); B=A_(base); st='postgrey'; lv=[0,*[r*h for r in rings],zc]; n_=7 if lite else 14; c4=[(-1,-1),(1,-1),(1,1),(-1,1)]
        at=lambda k,z:A_([*(A_(k)*(B+(neck-B)*z/zc)),z]); R=lambda z:leg[0]+(leg[1]-leg[0])*max(z,0)/zc
        for k in c4:
            tube(g,[at(k,-foot),at(k,zc)],[R(-foot),R(zc)],st,n_); lathe(g,[(R(0)+.35,-foot-.3),(R(0)+.35,.28),(R(0),.28)],n_,I['concrete'],c=(*at(k,0)[:2],0),smooth=False)
            if not lite: [lathe(g,[(R(z)+.05,z-.10),(R(z)+.10,z-.06),(R(z)+.10,z+.06),(R(z)+.05,z+.10)],12,I[st],c=(*at(k,z)[:2],0),smooth=False,rnd=.35) for z in np.arange(5.5,zc-1,5.5)]
        for i,z in enumerate(lv[1:],1):
            r=.30 if i<len(lv)-1 else .36
            for j in range(4): a,b=at(c4[j],z),at(c4[(j+1)%4],z); tube(g,[a,b],[r,r],st,6 if lite else 10); m=(a+b)/2; z0=lv[i-1]; lo=[at(c4[j],z0+(.5 if z0 else .9)),at(c4[(j+1)%4],z0+(.5 if z0 else .9))]; [tube(g,[m,q],[r*.72,r*.72],st,5 if lite else 8) for q in lo]
        # head: struts that open along the rope to a stout ring, then out to the two rope rests
        zr=zc+(h-zc)*.50; Y=A_([-4.6,-1.5,1.5,4.6])*(saddles[0]+saddles[1])/24; xr=1.75
        for s in(-1,1):
            tube(g,[(s*xr,Y[0]-.6,zr),(s*xr,Y[3]+.6,zr)],[.46]*2,st,7 if lite else 12)
            for a,b in((-1,0),(-1,2),(1,1),(1,3)): tube(g,[at((s,a),zc),(s*xr,Y[b],zr)],[R(zc)*.92,.44],st,7 if lite else 12)
        for y in Y: tube(g,[(-xr,y,zr),(xr,y,zr)],[.34]*2,st,6 if lite else 10)
        q=saddle(*saddles,h,10 if lite else 26); zy=lambda y:float(np.interp(y,q[:,0],q[:,1]))
        for s in(-1,1):
            x=s*off; Yo=A_([-.80,-.34,.02,.40,.84])*A_([saddles[0]]*2+[1]+[saddles[1]]*2)
            for k,y in enumerate(Yo): i=min(3,max(0,int(round(k*.75)))); tube(g,[(s*xr,Y[i],zr),(x-s*.15,y,zy(y)-.75)],[.34,.24],st,6 if lite else 10)
            [tube(g,[(x-s*.1,y,zy(y)-.7),(-x+s*.1,y,zy(y)-.7)],[.22]*2,st,5 if lite else 8) for y in(Yo[0],Yo[4]) if s>0]
            for d,w,dz,hh in((0.,.34,-.45,.62),(-s*.55,.16,-.95,.34)): P=A_([[x+d,y,z+dz] for y,z in q]); [beam(g,a,b,w,hh,st,.45) for a,b in zip(P[:-1],P[1:])]
            P=A_([[x+s*.95,y,z-.95] for y,z in q]); [beam(g,a,b,.85,.07,'steel',.4) for a,b in zip(P[:-1],P[1:])]; railing(g,P[::1 if lite else 2],1.15,st,2.,(.55,),.028,0 if lite else 1)
            if not lite:
                for y in np.arange(-saddles[0]+.4,saddles[1]-.3,.72): z=zy(y); disc(g,(x-s*.05,y,z-.98),(1.,0,0),.27,.16,'blackmetal',10); rod(g,(x,y,z-.98),(x,y,z-.5),.05,'steel',4)
                for y in np.arange(-saddles[0]+1,saddles[1],2.9): rod(g,(x,y,zy(y)-.6),(x+s*1.3,y,zy(y)-.95),.05,st,4); rod(g,(x+s*.1,y,zy(y)-1.9),(x+s*1.3,y,zy(y)-.98),.05,st,4)
            P=A_([[x,y,z-.02] for y,z in q]); [rod(g,a,b,.05,'blackmetal',4) for a,b in zip(P[:-1],P[1:])]
        # frame over the top
        zt=h+2.7; yt=(saddles[1]-saddles[0])*.25
        for y in(yt-2.2,yt+2.2): beam(g,(-off-.9,y,zt),(off+.9,y,zt),.34,.42,st); [tube(g,[(a*off,y,zy(y)-.1),(b*off,y,zt-.2)],[.14]*2,st,5 if lite else 8) for a,b in((-1,-.62),(-.34,-.62),(-.34,0),(.34,0),(.34,.62),(1,.62))]
        for s in(-1,1): beam(g,(s*(off+.5),yt-2.4,zt+.05),(s*(off+.5),yt+2.4,zt+.05),.22,.3,st); rod(g,(s*(off+.5),yt-2.3,zt),(s*(off+.5),yt-2.3,zt+1.3),.06,st,4)
        # galleries
        for f,two in decks:
            z=f*h+.25; e=B+(neck-B)*min(1,z/zc)+.55; w=off+3.4; X=rect(-w,-e[1]-1.25,w,-e[1]+.1); X2=rect(-w,e[1]-.1,w,e[1]+1.25)
            if not two: z-=.25; X2=rect(-w*.72,e[1]-.1,w*.72,e[1]+2.6)
            for s,q_ in(((-1,X),(1,X2)) if two else ((1,X2),)):
                slabz(g,q_,z-.22,z,st,'stepgrate'); ya=q_[0][1] if s<0 else q_[2][1]; wx=q_[1][0]; yb=s*(e[1]-.3)
                railing(g,[(-wx,yb,z),(-wx,ya,z),(wx,ya,z),(wx,yb,z)],1.15,st,1.4,(.4,.78),.026,0 if lite else 1)
                for a in(-1,1): tube(g,[(a*(wx-.3),ya*.97,z+.05),(a*neck[0]*1.1,s*neck[1],z+(3.6 if two else 4.6))],[.11]*2,st,5); tube(g,[(a*(wx-.3),ya*.97,z-.2),(a*at((1,1),z-4.5)[0],s*at((1,1),z-4.5)[1],z-4.5)],[.13]*2,st,5); tube(g,[(a*wx*.5,ya*.97,z-.2),(a*at((1,1),z-4.5)[0],s*at((1,1),z-4.5)[1],z-4.5)],[.09]*2,st,5)
                if not two:
                    for a in(-1,1): bx(g,(a*wx*.62,s*(abs(ya)-.4),z+.62),(2.2,1.0,1.15),'whitenet',None,.4); [rod(g,(a*wx*.62+b,s*(abs(ya)-.2),z+1.1),(a*wx*.45+b*.3,s*(abs(ya)+.35),z+6.2),.07,st,4) for b in(-.8,.8)]; beam(g,(a*wx*.45,s*(abs(ya)+.5),z+6.3),(a*wx*.45,s*(e[1]-.5),z+5.2),.26,.34,st); [disc(g,(a*wx*.45,s*(abs(ya)+.35-b),z+6.6),(1.,0,0),.34,.2,'steel',10) for b in(0,.8)] if not lite else None
        if stair:   # flights that climb round inside
            n=max(4,int(round((zc-1.)/3.1))); d=(zc-1.)/n; A0=min(B)*.52
            for i in range(n):
                z0=.3+i*d; z1=z0+d; k=(1-(z0/zc)*.55); a=A0*k; s=1 if i%2 else -1; y0,y1=-s*a,s*a; x=.55 if i%2 else -.55; beam(g,(x,y0,z0),(x,y1,z1),.8,.10 if lite else .16,'stepgrate',.4); slabz(g,rect(-1.05,min(y1,y1+s*.9),1.05,max(y1,y1+s*.9)),z1-.06,z1,st,'stepgrate')
                if not lite:
                    for e_ in(-.42,.42): rod(g,(x+e_,y0,z0+1.05),(x+e_,y1,z1+1.05),.028,st,4); rod(g,(x+e_,y0,z0+.55),(x+e_,y1,z1+.55),.02,st,4); [rod(g,(x+e_,y0+(y1-y0)*t,z0+d*t),(x+e_,y0+(y1-y0)*t,z0+d*t+1.05),.022,st,4) for t in(.02,.33,.66,.98)]
                    railing(g,[(-1.05,y1,z1),(-1.05,y1+s*.9,z1),(1.05,y1+s*.9,z1),(1.05,y1,z1)],1.05,st,1.1,(.55,),.022,1)
        if ladder:   # caged ladder up one corner
            p,q_=at((-1,-1),1.),at((-1,-1),zc); o=A_([-.95,-.35,0]); L=np.linalg.norm(q_-p); u=(q_-p)/L
            for e_ in(-.25,.25): rod(g,p+o+[0,e_,0],q_+o+[0,e_,0],.04,st,4)
            for t in np.arange(.5,L,3. if lite else .9): c=p+u*t+o; rod(g,c+[0,-.25,0],c+[0,.25,0],.02,st,3); a=np.linspace(-np.pi*.5,-np.pi*1.5,6); Q=c+np.c_[np.cos(a)*.7,np.sin(a)*.42,a*0]; [rod(g,i,j,.02,st,3) for i,j in zip(Q[:-1],Q[1:])]
            for y_,x_ in((0,-.7),(.3,-.5),(-.3,-.5)): rod(g,p+o+[x_,y_,1.5],q_+o+[x_,y_,0],.022,st,3)
            for t in np.linspace(.12,.95,7): c=p+(q_-p)*t; bx(g,c+o+[-.2,0,0],(1.5,1.3,.08),'stepgrate')
    F,N=both(make); return F,N,[pt('liftpylon',0,-base[1],h*.5)]
# ---------------------------------------------------------------- ropes and cabins
def seacabin(m,colour,lite):
    """ten-seat cabin under its bent arm: z=0 the rope, travelling along y. Six-sided seen from the front, its corner posts run up past the roof"""
    zb,zm,zt=-5.72,-4.72,-3.42; L0,L1,L2=.96,1.10,1.02; W0,W1,W2=.80,1.10,.86; sec=lambda l,w,z:A_([(-w,-l,z),(w,-l,z),(w,l,z),(-w,l,z)]); q0,q1,q2=sec(L0,W0,zb),sec(L1,W1,zm),sec(L2,W2,zt); qs=q0+(q1-q0)*.74
    def skin(a,b,mat,rnd=.5,e=0.):
        for i in range(4): j=(i+1)%4; quad(m,[a[i],a[j],b[j],b[i]],mat,rnd=rnd)
    skin(q0,qs,colour); skin(qs,q1,'smokeglass'); skin(q1,q2,'smokeglass'); m.add(q0,[[3,2,1,0]],None,I['blackmetal'],.4); m.add(q2,[[0,1,2,3]],None,I[colour],.5); roof=sec(L2*.8,W2*.8,zt+.16); skin(q2,roof,colour,.6); m.add(roof,[[0,1,2,3]],None,I['zincsteel'],.5)
    r=.085
    for i in range(4): t=q2[i]+(q2[i]-q1[i])*.34; P=[q0[i],q1[i],q2[i],t]; [beam(m,a,b,r*1.7,r*1.7,colour,.45) for a,b in zip(P[:-1],P[1:])]
    for i in range(4): j=(i+1)%4; beam(m,q0[i],q0[j],.14,.12,colour,.4); beam(m,q2[i],q2[j],.12,.16,colour,.6)
    if not lite:
        for i in(0,2): j=(i+1)%4; k=.86; beam(m,q1[i]+(q2[i]-q1[i])*.72,q1[j]+(q2[j]-q1[j])*.72,.05,.09,'blackmetal'); [beam(m,(q0[i]+(qs[i]-q0[i])*t),(q0[j]+(qs[j]-q0[j])*t),.045,.045,colour,.9) for t in(.35,.55,.75)]; [bx(m,q1[e]*[1.02,1.03,1]-[0,0,.06],(.16,.34,.42),'blackmetal') for e in(i,j)]
        for s in(-1,1): bx(m,(s*1.09,0,zm-.02),(.06,1.5,.07),'blackmetal'); [beam(m,(s*.82,y,zb+.1),(s*1.11,y,zm),.05,.05,colour) for y in(-.55,0,.55)]; [beam(m,(s*1.11,y,zm),(s*.88,y,zt),.05,.05,colour) for y in(-.55,0,.55)]; bx(m,(s*.98,0,zb+.04),(.34,1.7,.06),'zincsteel')
        for s in(-1,1): bx(m,(0,s*.62,zb+.55),(1.3,.42,.42),'maroon'); bx(m,(0,s*.86,zb+1.0),(1.3,.10,.62),'maroon')
    a='tubegrey'; tube(m,[(0,-.45,zt+.2),(0,-.2,zt+.42),(0,0,zt+.55)],.07,a,5); tube(m,[(0,.45,zt+.2),(0,.2,zt+.42),(0,0,zt+.55)],.07,a,5); tube(m,[(0,0,zt+.5),(-.10,0,zt+.95),(-.62,0,zt+1.35),(-.66,0,zt+1.7),(-.50,0,-.65),(-.42,0,-.30)],[.09,.12,.13,.13,.12,.11],a,5 if lite else 8); bx(m,(-.18,0,-.12),(.55,1.5,.24),a); bx(m,(-.3,0,.12),(.16,2.0,.18),'zincsteel')
    for y in(-.85,-.5,.5,.85): disc(m,(0,y,.14),(1.,0,0),.17,.12,'zincsteel',6 if lite else 10)
    bx(m,(-.1,0,-.62),(.3,.5,.3),'blackmetal')
SPOT=(0,0,1,0,1,0,0,0,1,0,0,1)
def sealine(spans,gap=112.,off=5.3,first=(.30,.72),breaks=()):
    """the two standing ropes with the pulling rope under each and the cabins that ride on them. spans: [x0,y0,z0,x1,y1,z1,sag] from rest to rest. first: where the first cabin stands on each side, as a part of the spacing. breaks: lengths along the line kept free of cabins"""
    def make(S,g,lite):
        for k,c in enumerate(('postred','tubeblue')): lib(S,f'seacab{k}',lambda m,c=c:seacabin(m,c,lite))
        X=[[],[]]
        for side_ in(-1,1):
            run=0.; i=0; nxt=gap*first[0 if side_<0 else 1]
            for x0,y0,z0,x1,y1,z1,sag in spans:
                a,b=A_([x0,y0,z0]),A_([x1,y1,z1]); d=b-a; L=float(np.hypot(*d[:2])); u=d/L; n=A_([u[1],-u[0],0])/np.hypot(u[0],u[1]); N=max(2,int(L/(34 if lite else 11))); t=np.linspace(0,1,N+1); at=lambda t,k=0.:a+d*np.reshape(t,(-1,1))+n*side_*off-UP*np.reshape(4*sag*A_(t)*(1-A_(t)),(-1,1)); P=at(t); [rod(g,p,q,.06 if lite else .045,'blackmetal',3 if lite else 5) for p,q in zip(P[:-1],P[1:])]
                Q=P-[0,0,.62]-UP*np.reshape(np.sin(np.pi*t)*.5,(-1,1)); [rod(g,p,q,.045 if lite else .03,'steel',3 if lite else 4) for p,q in zip(Q[:-1],Q[1:])]
                while nxt<run+L:
                    s=nxt-run
                    if 9<s<L-9 and not any(p<nxt<q for p,q in breaks): X[SPOT[(i+(4 if side_>0 else 0))%12]].append(T(at([s/L])[0],rz=float(np.arctan2(u[1],u[0]))-np.pi/2+(0 if side_>0 else np.pi)))
                    nxt+=gap; i+=1
                run+=L
        [S.put(f'seacab{k}',v) for k,v in enumerate(X) if v]
    F,N=both(make); a=A_(spans[len(spans)//2]); return F,N,[pt('gondolacab',*((a[:3]+a[3:6])/2-[0,0,a[6]+3]))]
# ---------------------------------------------------------------- stations
def liftworks(g,lite,y0,y1,z,off=5.3,frame_=True,wheel=None):
    """machinery that takes the cabins off the rope: two girders along the track with a row of tyres, guide arms in red, a portal over the front. z: the rope at the mouth, y0 the mouth"""
    st='zincsteel'
    for s in(-1,1):
        x=s*off; beam(g,(x-s*1.0,y0,z-.35),(x-s*1.0,y1,z-.35),.30,.62,st,.5); beam(g,(x-s*.35,y0-1.2,z-.9),(x-s*.35,y1,z-.9),.22,.34,'steel',.5); beam(g,(x+s*.75,y0+1.5,z-1.1),(x+s*.75,y1,z-1.1),.7,.06,'stepgrate',.5)
        for a,b in(((x-s*.9,y0+2.,z-1.35),(x-s*.9,y0-3.4,z-.95)),((x+s*.9,y0+2.,z-1.35),(x+s*1.5,y0-3.4,z-.6))): beam(g,a,b,.16,.34,'postred',.6); [beam(g,(A_(a)+(A_(b)-a)*t),(A_(a)+(A_(b)-a)*t+[-s*.5*(1 if a[0]*s<off else -1),0,.75]),.1,.1,'postred',.6) for t in(.55,.95)]
        for y in np.arange(y0+.6,y1,1.1 if lite else .55): disc(g,(x-s*.35,y,z-.42),(1.,0,0),.24,.16,'blackmetal',6 if lite else 9)
        if not lite:
            railing(g,[(x+s*1.1,y0+1.5,z-1.08),(x+s*1.1,y1,z-1.08)],1.05,st,1.8,(.5,),.024,1)
            for y in np.arange(y0+2.,y1,3.2): tube(g,[(x-s*1.0,y,z-.1),(x-s*1.0,y,z+.75),(x-s*.5,y,z+1.05),(x+s*.25,y,z+.95),(x+s*.4,y,z+.3)],.09,st,7); rod(g,(x+s*.3,y-.4,z-.1),(x+s*.3,y+.4,z-.1),.06,'steel',5)
    for y in np.arange(y0+1.,y1,6.): beam(g,(-off+1,y,z-.55),(off-1,y,z-.55),.26,.42,st)
    if frame_:
        zt=z+2.1
        for y in(y0-.1,y0+2.9):
            beam(g,(-off+.7,y,zt),(off-.7,y,zt),.28,.34,st); beam(g,(-off+.7,y,z),(off-.7,y,z),.24,.34,st); [beam(g,(s*(off-1),y,z-.3),(s*(off-1),y,zt),.24,.26,st) for s in(-1,1)]; [beam(g,(a,y,z+.1),(b,y,zt-.1),.12,.12,st) for a,b in((-off+1,-off+2.6),(off-1,off-2.6),(-1.3,0),(1.3,0))]
            for s in(-1,1): beam(g,(s*(off-1),y,zt-.3),(s*(off+1.6),y,zt-.3),.22,.26,st); beam(g,(s*(off+1.6),y,zt-.3),(s*(off+1.6),y,z-1.0),.22,.24,st)
        [beam(g,(s*(off-.7),y0-.1,zt),(s*(off-.7),y0+2.9,zt),.22,.3,st) for s in(-1,1)]
    if wheel is not None:
        y,r=wheel; c=(0,y,z-.45); turned(g,c,[(r-.28,-.11),(r,-.11),(r,.11),(r-.28,.11),(r-.28,-.11)],'yellow',16 if lite else 36,(0,0,1.),smooth=False); turned(g,c,[(.0,.16),(.6,.16),(.6,-.16),(.0,-.16)],'yellow',12,(0,0,1.),smooth=False); [beam(g,A_(c)+[np.cos(a)*.5,np.sin(a)*.5,0],A_(c)+[np.cos(a)*(r-.2),np.sin(a)*(r-.2),0],.42,.12,'yellow',.5) for a in np.arange(9)/9*2*np.pi]
def roofslab(g,q,z0,z1,lite,fascia='slatepanel',top='slatepaint',under='darktile',seam=.55,ribs=1.2):
    """flat metal roof with a deep folded edge: standing seams over it, purlins under it. q: outline"""
    q=ccw(q); n=len(q); body(g,q,z0,z1,fascia,top,under=under); c=q.mean(0)
    u=(q[1]-q[0])/np.linalg.norm(q[1]-q[0]); v=A_([-u[1],u[0]]); a=(q-c)@u; b=(q-c)@v
    if not lite:
        for t in np.arange(a.min()+.3,a.max(),seam*2): bx(g,(*(c+u*t+v*(b.min()+b.max())/2),z1+.03),(.05,np.ptp(b)-.1,.07),fascia,None,.5) if 0 else beam(g,(*(c+u*t+v*(b.min()+.05)),z1+.03),(*(c+u*t+v*(b.max()-.05)),z1+.03),.05,.07,fascia,.5)
        for i in range(n):
            p,e=q[i],q[(i+1)%n]; L=np.linalg.norm(e-p); w=(e-p)/L; o=A_([w[1],-w[0]]); [beam(g,(*(p+w*t+o*.02),z0+.04),(*(p+w*t+o*.02),z1-.04),.05,.05,fascia,.35) for t in np.arange(.4,L,.6)] if 0 else None
        for t in np.arange(b.min()+.8,b.max(),ribs*2): beam(g,(*(c+v*t+u*(a.min()+.2)),z0-.12),(*(c+v*t+u*(a.max()-.2)),z0-.12),.14,.24,'postgrey',.4)
    return c,u,v,a,b
def panelwall(g,W,x0,x1,z0,z1,mat,lite,dx=2.4,dz=.9,y=0.,line='seamgrey'):
    """wall of wide metal panels with their joints"""
    pane(g,W,x0,x1,z0,z1,mat,y)
    if not lite: [pane(g,W,x0,x1,z-.014,z+.014,line,y-.012) for z in np.arange(z0+dz,z1-.2,dz)]; [pane(g,W,x-.012,x+.012,z0,z1,line,y-.012) for x in np.arange(x0+dx,x1-.3,dx)]
def glassband(g,W,x0,x1,z0,z1,lite,nx,rows=(),mat='azureglass',lead='postgrey',y=-.03):
    pane(g,W,x0,x1,z0,z1,mat,y); d=.07
    for x in np.linspace(x0,x1,2 if lite else nx+1): bx(g,(x,y-.03,(z0+z1)/2),(d,.10,z1-z0),lead,W)
    for z in(z0,*(() if lite else rows),z1): bx(g,((x0+x1)/2,y-.03,z),(x1-x0,.10,d),lead,W)
def cabs(S,lite,at):
    for k,c in enumerate(('postred','tubeblue')): lib(S,f'seacab{k}',lambda m,c=c:seacabin(m,c,lite)); q=[T(p[:3],rz=p[3]) for p in at if p[4]==k]; q and S.put(f'seacab{k}',q)
def shorestation():
    """main station on the slope: a high white front with a banner on each side of a pillar that carries the first rope rest, the track hall open above it under a flat slate roof, glazed wings, and the second mouth turned toward the mountain. z=0 the forecourt"""
    def make(S,g,lite):
        P=20.; w=11.9; wp='wallwhite'; F=E4; bl='tarpblue'
        # front block
        body(g,rect(-w,.02,w,30.),5.4,P,wp,'plazastone',rnd=.55); panelwall(g,F,-w,w,5.4,P,wp,lite,3.0,1.05)
        for s in(-1,1): panelwall(g,wall_((s*w,0) if s>0 else (-w,30),(s*w,30) if s>0 else (-w,0)),0,30,0,P,wp,lite,3.,1.05,y=-.01)
        pane(g,F,-w,.6,0,5.4,wp,0.); body(g,rect(-w,.0,.5,6.),0,5.4,wp,None); body(g,rect(11.2,0,w,6.),0,5.4,wp,None); lid(g,rect(.5,0,11.2,6.),3.9,'wallpale',down=True); pane(g,F,.5,11.2,3.9,5.4,wp); W=T((0,5.2,0)); glassband(g,W,.5,11.2,.1,3.7,lite,7,(2.5,),'smokeglass','zincsteel')
        word(g,F,'매표소',3.3,4.1,1.0,'blackmetal',.15,.06); bx(g,(7.6,-.03,4.6),(2.6,.06,.95),'blackmetal'); word(g,F,'TICKET',7.6,4.62,.36,'cleanwhite',.14,.05,y=-.05); bx(g,(-5.4,-.06,4.5),(2.9,.12,.95),'blackmetal'); word(g,F,'매표소',-5.6,4.2,.55,'yellow',.15,.05,y=-.12)
        for x in(-10.6,-8.7,-6.1,-4.2,2.2,3.5,6.6,7.9,10.2): pane(g,F,x-.28,x+.28,5.75,6.35,'bayglass',-.02)
        # banners
        for x0,x1,z0,z1,m in((.5,11.0,6.7,19.2,bl),(-11.6,-3.3,6.7,14.0,'rosestone')): bx(g,((x0+x1)/2,-.05,(z0+z1)/2),(x1-x0,.08,z1-z0),m,None,.5)
        pane(g,F,-11.6,-3.3,6.7,10.4,'cleanwhite',-.10,.5); pane(g,F,-11.0,-3.9,7.0,8.2,'ivorypaint',-.11)
        word(g,F,'사천바다',-8.4,12.5,.72,'cleanwhite',.14,.03,y=-.10); word(g,F,'케이블카',-7.2,11.4,.84,'cleanwhite',.14,.03,y=-.10)
        word(g,F,'사천바다',4.0,16.6,1.25,'cleanwhite',.14,.03,y=-.10); word(g,F,'케이블카',4.7,14.9,1.25,'cleanwhite',.14,.03,y=-.10)
        t=np.linspace(.5,11.,15); hi=11.6+.55*np.sin((t-1)*.75); g.add(np.r_[np.c_[t,np.full(15,-.105),np.full(15,6.75)],np.c_[t,np.full(15,-.105),hi-.0]],[[i,i+1,16+i,15+i] for i in range(14)],None,I['tilesky'],.7); g.add(np.r_[np.c_[t,np.full(15,-.11),hi-.28],np.c_[t,np.full(15,-.11),hi]],[[i,i+1,16+i,15+i] for i in range(14)],None,I['cleanwhite'],.8); g.add(np.r_[np.c_[t,np.full(15,-.11),np.full(15,6.75)],np.c_[t,np.full(15,-.11),8.5+.2*np.sin(t*1.3)]],[[i,i+1,16+i,15+i] for i in range(14)],None,I['tileaqua'],.5); [pane(g,F,x-.06,x+.06,8.6,11.0,'cleanwhite',-.115) for x in(3.0,3.35,6.4,6.75)]; pane(g,F,2.0,8.0,9.2,9.32,'orangered',-.12); bx(g,(9.1,-.13,10.3),(.8,.05,.8),'postred'); word(g,F,'SACHEON',8.6,7.3,.62,'cobaltglass',.16,.03,.95,.85,y=-.12)
        # balcony behind the red side
        g.add(A_([(-11.2,-.02,14.4),(-3.4,-.02,14.4),(-3.4,-.02,17.2),(-11.2,-.02,17.2)]),[[0,1,2,3]],None,I['millsteel'],.2); bx(g,(-7.3,-.25,14.35),(7.9,.5,.16),wp); railing(g,[(-11.2,-.4,14.43),(-3.4,-.4,14.43)],1.1,'zincsteel',1.5,(.3,.55,.8),.022,0 if lite else 1); [bx(g,(x,-.05,15.8),(.12,.06,2.8),'postgrey') for x in(-8.6,-6.0)]
        # pillar with the rope rest
        bx(g,(-1.4,-.95,9.6),(3.2,1.9,19.2),wp,None,.62); bx(g,(-1.4,-.95,22.2),(1.9,1.7,6.0),'cleanwall',None,.6); q=[(-2.15,24.7),(2.15,24.7),(2.15,25.6),(-2.15,25.6)]; bx(g,(-1.4,-.95,25.15),(4.3,2.0,.95),'cleanwall',None,.6); pane(g,F,-2.9,.1,1.,3.0,'cobaltglass',-1.96); bx(g,(-1.4,-1.93,2.),(3.3,.08,2.3),'blackmetal'); [pane(g,F,-2.7,-.1,z,z+.24,'tilesky',-1.99) for z in(1.3,1.75,2.2)]
        for i,c in enumerate('사천바다케이블카'): word(g,F,c,-1.4,14.9-i*1.32,1.0,'tubeblue',.16,.05,y=-1.90)
        for k,(m,a) in enumerate((('postred',.9),('tileblue',.2),('tealpaint',-.5))): bx(g,(-1.9+k*.45,-1.93,17.2+.25*k),(.42,.05,1.1),m,T((0,0,0)),.6)
        # track hall
        zc=30.8; xs=w+.5; C=rect(-xs,-1.0,xs,41.); roofslab(g,C,zc,zc+1.35,lite)
        for s in(-1,1): [bx(g,(s*(w-.15),y,(P+zc)/2),(.48,.48,zc-P),'postgrey') for y in(.4,10.5,20.6,30.7,40.2)]; beam(g,(s*(w-.15),-.8,zc-.3),(s*(w-.15),40.6,zc-.3),.3,.5,'postgrey')
        [beam(g,(-w,y,zc-.35),(w,y,zc-.35),.28,.55,'postgrey') for y in(.4,10.5,20.6,30.7,40.2)]; railing(g,[(-w,.15,P),(-3.2,.15,P)],1.1,'zincsteel',1.4,(.4,.75),.022,0 if lite else 1); railing(g,[(.4,.15,P),(w,.15,P)],1.1,'zincsteel',1.4,(.4,.75),.022,0 if lite else 1); g.add(A_([(x-1.4,y,P+.05+z) for x,y,z in((-3.9,.1,0),(9.5,.1,0),(9.,-1.9,-.25),(-3.4,-1.9,-.25))]),[[0,3,2,1],[0,1,2,3]],None,I['netting'],.6)
        L0=T((-1.4,0,0)); m=M(); liftworks(m,lite,-1.2,34.,P+5.6); g.merge(m,L0); body(g,rect(-10.6,19.,-7.6,36.),P,P+4.2,wp,'wallpale'); body(g,rect(-4.2,30.,1.4,36.),P,P+4.,'concrete','concrete'); [bx(g,(-1.4,y,P+2.5),(1.7,1.4,5.0),'concrete') for y in(9.5,19.5,29.)]
        for s in(-1,1): flat(g,rect(-1.4+s*6.6-.14,1.5,-1.4+s*6.6+.14,29.),P+.02,'yellow')
        cabs(S,lite,[(-1.4-5.1,12.,P+5.9,0,0),(-1.4+5.1,19.,P+5.9,np.pi,0),(-1.4+5.1,7.2,P+5.9,np.pi,1)])
        # stairs up to the terrace on the right of the track
        y0,y1,zz=9.,24.,P+7.; n=1 if lite else 26; x0,x1=6.6,11.0
        if lite: g.add(A_([(x0,y0,P),(x1,y0,P),(x1,y1,zz),(x0,y1,zz)]),[[0,1,2,3],[3,2,1,0]],None,I['sheetgrey'],.5)
        else: [bx(g,((x0+x1)/2,y0+(i+.5)*(y1-y0)/n,P+(i+.5)*7./n),(x1-x0,(y1-y0)/n+.02,.27),'sheetgrey',None,.45+.1*(i%2)) for i in range(n)]
        g.add(A_([(x0,y0,P),(x0,y1,P),(x0,y1,zz+1.1),(x0,y0,P+1.1)]),[[0,1,2,3],[3,2,1,0]],None,I['wallpale'],.5); body(g,rect(x0,y1,w,34.),P,zz,wp,'sheetgrey')
        # wing on the left: two bands of blue glass on posts over the stair from the yard
        A=(-25.4,15.); B=(-w,42.); q=rect(*A,*B); zt=27.2; body(g,q,11.5,zt,wp,'whitewalk',under='wallpale'); body(g,[(p[0],p[1]) for p in rect(A[0]+.3,A[1]+.3,B[0],B[1]-.3)],zt-.02,zt+.5,wp,'whitewalk')
        for a,b in(((A[0],A[1]),(B[0],A[1])),((A[0],B[1]),(A[0],A[1]))): W=wall_(a,b); L=np.hypot(b[0]-a[0],b[1]-a[1]); n=int(L/1.25); glassband(g,W,.25,L-.2,20.4,26.4,lite,n,(21.6,22.0)); glassband(g,W,.25,L-.2,14.9,17.9,lite,n,(15.9,)); lite or [pane(g,W,0,L,z-.014,z+.014,'seamgrey',-.012) for z in(12.6,13.7,19.)]
        [bx(g,(x,y,5.7),(.7,.7,11.6),'concrete') for x in(A[0]+1.,B[0]-5.) for y in(A[1]+1.,A[1]+13.)]; body(g,rect(-19.,20.,-w,42.),0.,11.5,wp,None); [pane(g,T((0,20.,0)),x,x+.9,5.6,8.8,'bayglass',-.03) for x in(-17.6,-16.3,-15.0)]; glassband(g,T((0,20.,0)),-18.6,-13.4,.1,3.4,lite,4,(2.4,),'smokeglass','zincsteel')
        # covered stair
        a,b=A_([-15.6,13.5,10.9]),A_([-22.6,2.0,.2]); d=(b-a)[:2]/np.linalg.norm((b-a)[:2]); o=A_([d[1],-d[0]])*1.75
        for k,mt,dz in((1.,'sheetgrey',0.),(1.,'whiteglass',3.0)): q4=A_([[*(a[:2]-o),a[2]+dz],[*(a[:2]+o),a[2]+dz],[*(b[:2]+o),b[2]+dz],[*(b[:2]-o),b[2]+dz]]); g.add(q4,[[0,1,2,3],[3,2,1,0]],None,I[mt],.7)
        for s in(-1,1):
            p,e=a+[*(o*s),0],b+[*(o*s),0]; railing(g,[p,e],1.0,'zincsteel',1.6,(.5,),.022,0 if lite else 1); beam(g,p+[0,0,3.],e+[0,0,3.],.12,.2,'cleanwhite')
            for t in np.linspace(.03,.97,4 if lite else 8): c=p+(e-p)*t; rod(g,c,c+[0,0,3.],.045,'cleanwhite',5)
        # covered way along the front
        bx(g,(-12.,-3.0,3.05),(24.,3.4,.16),'whiteglass',None,.8); [beam(g,(-24.,-3.+s*1.7,3.0),(0.,-3.+s*1.7,3.0),.10,.2,'cleanwhite') for s in(-1,1)]; [rod(g,(x,-4.5,0),(x,-4.5,3.0),.05,'cleanwhite',6) for x in np.arange(-23.5,0,2.9)]; lite or [beam(g,(x,-4.7,3.1),(x,-1.3,3.1),.05,.08,'cleanwhite') for x in np.arange(-24,0.1,1.45)]
        # wing on the right
        A=(w,28.6); B=(25.4,42.); zt=29.2; body(g,rect(*A,*B),0.,zt,'wallwhite','whitewalk'); W=T((0,A[1],0)); panelwall(g,W,A[0],B[0],0.,zt,'wallwhite',lite,1.6,2.4,y=-.01); panelwall(g,wall_((B[0],A[1]),B),0,B[1]-A[1],0.,zt,'wallwhite',lite,1.6,2.4,y=-.01); glassband(g,W,13.2,17.6,15.4,27.,lite,4,(17.,18.6,20.6,23.,25.)); pane(g,W,14.,18.2,6.1,9.9,'sheetgrey',-.03); lite or [pane(g,W,14.,18.2,z,z+.04,'seamgrey',-.04) for z in np.arange(6.5,9.9,.42)]
        bx(g,(20.,35.,zt+.6),(3.2,2.2,1.2),'sheetgrey'); bx(g,(-18.,24.,zt-.9),(3.4,1.6,1.6),'sheetgrey')
        # rear hall and the mouth toward the mountain
        a=np.radians(21.); R=T((-9.5,42.,0),rz=a); m=M(); body(m,rect(-10.5,-3.,10.5,15.5),0.,P+.02,'sheetgrey','concrete',rnd=.4); roofslab(m,rect(-10.5,-4.,10.5,16.5),27.4,28.6,lite); [bx(m,(s*9.9,y,(P+27.4)/2),(.42,.42,7.4),'postgrey') for s in(-1,1) for y in(5.,16.)]; [beam(m,(s*9.9,-3.,27.1),(s*9.9,16.2,27.1),.26,.45,'postgrey') for s in(-1,1)]; g.merge(m,R)
        K=T((-9.5,42.,0),rz=a)@T((0,0,0),rz=np.pi); m=M(); liftworks(m,lite,-26.,4.,P+5.9); bx(m,(0,-25.4,P+4.6),(4.4,2.1,1.0),'concrete'); bx(m,(0,-25.4,P-1.),(1.9,1.8,11.),'concrete',None,.45); [bx(m,(s*6.9,-22.,P-1.),(.55,.55,12.),'zincsteel') for s in(-1,1)]; body(m,rect(-3.6,-19.5,3.6,-15.),P-7.,P+.5,'concrete','concrete'); g.merge(m,K)
    F,N=both(make); return F,N,[pt('gatehall',0,-2.,12.),pt('liftroof',0,-1.,31.)]
def islestation():
    """station on the island: a metal roof that arches over the open track hall and runs down to the ground on the right, a glazed entrance set back beside the hall, a band of glass along the low side and a tall glazed gable at the back on a concrete base. z=0 the forecourt, x=0 the middle of the track"""
    def make(S,g,lite):
        R_=A_([(-7.2,8.9),(-6.9,9.5),(-4.,10.5),(0.,11.1),(4.5,10.9),(8.5,9.9),(11.6,8.3),(14.,6.3),(15.7,4.4),(16.6,2.9)]); r1='slatepaint'; f0=-22.9; f1=-9.; back=31.
        ys=lambda x:f0 if x<7.6 else f0+(f1-f0)*min(1.,(x-7.6)/5.2)**.85; nx=10 if lite else 26; s=np.linspace(0,1,nx); d=np.r_[0,np.cumsum(np.hypot(*np.diff(R_,axis=0).T))]; X=np.interp(s*d[-1],d,R_[:,0]); Zr=np.interp(s*d[-1],d,R_[:,1]); ny=3 if lite else 6
        for off,m,fl in((0.,r1,False),(-.55,'sheetgrey',True)): P=np.stack([np.c_[X,ys_:=A_([ys(x)*(1-k)+back*k for x in X]),Zr+off] for k in np.linspace(0,1,ny)]); grid(g,P,I[m],smooth=False,rnd=.5,flip=not fl)
        for k,sg in((0,1),(1,-1)):
            E_=np.c_[X,[ys(x) if k==0 else back for x in X],Zr]; n=len(X); g.add(np.r_[E_-[0,0,.62],E_+[0,0,.06]],[[i,i+1,n+i+1,n+i][::sg] for i in range(n-1)],None,I['slatepanel'],.5)
        g.add(A_([(-7.2,f0,8.3),(-7.2,back,8.3),(-7.2,back,8.95),(-7.2,f0,8.95)]),[[0,1,2,3][::-1]],None,I['slatepanel'],.5)
        if not lite:
            for y in np.arange(f0+.4,back,1.05): x=X[[ys(a)<y for a in X]]; Q=np.c_[x,np.full(len(x),y),np.interp(x,X,Zr)+.05]; [beam(g,a,b,.05,.08,'slatepanel',.45) for a,b in zip(Q[:-1],Q[1:])]
            for y in np.arange(f0+1.5,back,4.1): x=X[X<9.8]; Q=np.c_[x,np.full(len(x),y),np.interp(x,X,Zr)-.75]; [beam(g,a,b,.22,.34,'sheetgrey',.5) for a,b in zip(Q[:-1],Q[1:])]
        # columns on the open side
        for y in(f0+2.2,-12.,-1.5,9.,19.5,29.5): bx(g,(-6.5,y,4.2),(.9,.9,9.),'zincsteel',None,.6); y<-10 and bx(g,(6.8,y,5.),(.9,.9,10.4),'zincsteel',None,.6)
        # wall between the hall and the entrance
        W=wall_((9.9,f1+1.2),(9.9,back)); pane(g,W,0,back-f1-1.2,-.6,8.7,'wallpale',0.); g.add(A_([(9.9,f1+1.2,-.6),(9.9,f1+1.2,8.7),(9.9,back,8.7),(9.9,back,-.6)]),[[0,1,2,3]],None,I['wallpale'],.5); lite or [pane(g,wall_((9.9,back),(9.9,f1+1.2)),0,38.7,z-.014,z+.014,'seamgrey',-.012) for z in np.arange(.9,8.6,1.1)]
        # entrance front
        y=f1+1.2; F=T((0,y,0)); g.add(A_([(9.9,y,2.9),(15.4,y,2.9),(15.4,y,4.9),(14.,y,6.),(11.6,y,7.9),(9.9,y,8.8)]),[[0,1,2,3,4,5]],None,I['wallwhite'],.6); pane(g,F,9.9,10.5,-.5,2.9,'wallwhite'); glassband(g,F,10.5,15.4,0.,2.75,lite,4,(2.1,),'smokeglass','zincsteel'); bx(g,(12.6,y-1.0,2.95),(6.6,2.3,.5),'wallpale'); word(g,F,'CHOYANG STATION',12.9,2.85,.24,'cleanwhite',.16,.04,1.1,.8,y=-2.17); word(g,F,'사천바다케이블카',12.2,4.9,.46,'blackmetal',.16,.06,1.05); word(g,F,'초양정류장',12.3,4.05,.36,'blackmetal',.16,.06,1.05)
        for x0,x1,tx in((10.6,11.9,'나오는곳'),(12.5,14.3,'타는곳')): pane(g,F,x0,x1,1.95,2.7,'blackmetal',-.09); word(g,F,tx,(x0+x1)/2,2.2,.24,'yellow',.16,.03,1.05,y=-.10)
        # cladding that wraps the low side down to the ground at the front
        P=A_([[(15.4,y+.02,4.9),(15.4,y+.02,-.5)],[(16.9,f1+.6,3.2),(17.0,f1+.6,-.5)],[(17.2,f1+4.4,2.9),(16.6,f1+4.4,-.5)]]); grid(g,P,I[r1],smooth=False,rnd=.5)
        # band of glass on the low side, over a concrete base that shows where the ground falls
        y0=f1+4.4; W=wall_((16.4,y0),(16.4,back)); L=back-y0; pane(g,W,0,L,-7.,.3,'fairface',0.); glassband(g,W,.1,L-.1,.3,3.1,lite,int(L/1.35),(1.1,),'bayglass','postgrey'); lite or [pane(g,W,x,x+.5,.32,3.1,'tilesky',-.05) for x in(6.2,16.5,26.)]; bx(g,(16.75,(y0+back)/2,.2),(.9,L,.18),'sheetgrey')
        # back: glazed gable on concrete
        W=wall_((16.4,back-.1),(-7.,back-.1)); x=np.linspace(-6.9,16.3,12); z=np.interp(x,R_[:,0],R_[:,1])-.5; g.add(np.r_[np.c_[x,np.full(12,back-.1),np.full(12,1.2)],np.c_[x,np.full(12,back-.1),z]],[[i,i+1,13+i,12+i][::-1] for i in range(11)],None,I['coatedglass'],.5); pane(g,W,0,23.4,-7.,1.2,'fairface',-.02); [beam(g,(a,back-.02,1.2),(a,back-.02,b),.10,.10,'zincsteel') for a,b in zip(*((x,z) if lite else (np.linspace(-6.9,16.3,18),np.interp(np.linspace(-6.9,16.3,18),R_[:,0],R_[:,1])-.5)))]; [beam(g,(-6.9,back-.02,h),(float(np.interp(-h-.5,-R_[3:,1],R_[3:,0])),back-.02,h),.10,.10,'zincsteel') for h in((4.4,) if lite else (1.2,2.8,4.4,6.,7.6,9.2))]
        slabz(g,rect(-6.9,6.,9.9,back),-7.,.02,'fairface','plazastone'); body(g,rect(-3.2,-9.,3.2,-4.),0,3.4,'wallpale','concrete'); body(g,rect(9.95,y+.1,16.35,back-.15),-.5,.03,'concrete','plazastone',under='concrete')
        # rope rest and machinery
        bx(g,(0,-27.6,3.4),(2.3,2.0,8.2),'concrete',None,.5); q=[(-1.15,5.6),(1.15,5.6),(2.2,7.),(2.2,7.6),(-2.2,7.6),(-2.2,7.)]; extrude(g,A_(q),2.2,I['concrete'],rnd=.55,T=T((0,-26.5,0))) if 0 else [bx(g,(0,-27.6,7.2),(4.4,2.2,.8),'concrete',None,.55),bx(g,(0,-27.6,6.5),(3.3,2.1,.7),'concrete',None,.45)]
        liftworks(g,lite,-27.8,12.,8.4,wheel=(12.,5.2)); [bx(g,(0,y,3.2),(1.8,1.5,7.2),'concrete',None,.5) for y in(-16.,-3.5,8.)]
        cabs(S,lite,[(-5.3,-10.,8.7,0,0),(5.3,-14.,8.7,np.pi,1),(5.3,2.,8.7,np.pi,0)])
    F,N=both(make); return F,N,[pt('liftroof',0,-23.,10.5),pt('gatehall',12.6,-9.,4.)]
# ---------------------------------------------------------------- aquarium
def whale(g,lite,L=21.):
    """skeleton of a whale on a slab of rock held by rough pillars, its head at +x"""
    r=np.random.default_rng(4); k,n=(7,18) if lite else (13,40); P=[]
    for i,t in enumerate(np.linspace(0,1,n)):
        x=-L*.50+t*L*1.02; w=1.9*(1-abs(2*t-1)**4*.5)*(1+.16*np.sin(t*23)+.08*np.sin(t*51)); z=2.3+t*1.5; h=.75+.25*np.sin(t*17)+.5*(1-t); a=np.linspace(0,2*np.pi,k); P.append(np.c_[np.full(k,x),np.cos(a)*w*(1+.10*np.sin(a*5+t*30)),z+np.where(np.sin(a)>0,np.sin(a)*.42,np.sin(a)*h*(1+.25*np.sin(a*7+t*40)))])
    P=A_(P); grid(g,P,I['karst' if 0 else 'slabrock'],smooth=True,rnd=.5); [g.add(np.r_[P[j],[P[j].mean(0)]],[[i,i+1,k][::s] for i in range(k-1)],None,I['slabrock'],.4) for j,s in((0,-1),(-1,1))]
    for x in(-L*.44,-L*.12,L*.14,L*.34): lathe(g,[(.95,-.2),(.62,.8),(.55,1.6),(.95,2.9)],6 if lite else 9,I['slabrock'],c=(x,.1,0),smooth=False,rnd=.45)
    bone='creamstone'; sp=lambda t:A_([-L*.46+t*L*.74,0,2.9+t*1.55+1.9*np.sin(np.clip(t,0,1)*np.pi*.5)**1.6]); N=16 if lite else 46
    for i in range(N):
        t=i/(N-1); p=sp(t); w=.12+.24*np.sin(np.pi*min(1,t*.62+.1)); bx(g,p,(L*.74/N*.62,w*1.5,w*1.5),bone); bx(g,p+[0,0,w*1.5],(L*.74/N*.35,w*.4,w*2.2),bone); lite or t<.25 or bx(g,p,(L*.74/N*.35,w*4.2,w*.35),bone)
    for i in range(6 if lite else 15):
        t=.50+.46*i/(5 if lite else 14); p=sp(t); R=1.5*np.sin(np.pi*np.clip((t-.38)/.72,0,1))**.5
        for s in(-1,1): a=np.linspace(.1,2.5,5 if lite else 8); Q=p+np.c_[-.25*a,s*np.sin(a)*R*.86,-(1-np.cos(a))*R*.72]; tube(g,Q,np.linspace(.09,.05,len(a)),bone,4 if lite else 5)
    h=sp(1.)+[.2,0,-.1]; turned(g,h-[.3,0,0],[(.3,0),(.75,.5),(.8,1.2),(.45,1.9),(.2,2.2)],bone,8 if lite else 12,(1.,0,.0))
    for s in(-1,1): tube(g,[h+[1.,s*.5,.25],h+[2.8,s*.42,.25],h+[5.0,s*.10,-.05]],[.26,.18,.06],bone,5 if lite else 7); tube(g,[h+[.5,s*.75,-.55],h+[2.4,s*.85,-.95],h+[5.1,s*.15,-.95]],[.20,.17,.07],bone,5 if lite else 7); q=sp(.90); tube(g,[q+[0,s*1.0,-1.1],q+[-.5,s*1.6,-1.9],q+[-1.2,s*1.9,-2.7]],[.34,.20,.08],bone,5); [tube(g,[q+[-.5,s*1.6,-1.9],q+[-1.5-.25*j,s*(1.7+.2*j),-2.6-.12*j]],[.07,.04],bone,4) for j in range(0 if lite else 4)]
def glasshouse(g,q,z0,zl,zh,low,lite,cell=1.15,kerb=.55,frame='blackmetal'):
    """roof light: one sloping sheet of blue glass over a low kerb with upright panes between. q: four corners, low: index of the side (i, i+1) where the sheet lies lowest"""
    q=ccw(q); i=low; a,b,c,d=(q[(i+k)%4] for k in range(4)); Z=A_([zl,zl,zh,zh]); T_=np.c_[A_([a,b,c,d]),Z]; B_=np.c_[A_([a,b,c,d]),np.full(4,z0+kerb)]; body(g,[a,b,c,d],z0,z0+kerb,'wallwhite',None)
    for j in range(4): e=(j+1)%4; quad(g,[B_[j],B_[e],T_[e],T_[j]],'smokeglass')
    o=T_.mean(0); T2=T_+(T_-o)*[.02,.02,0]+[0,0,.10]; g.add(T2,[[0,1,2,3]],[[(0,0),(1,0),(1,1),(0,1)]],I['solarblue'],.5); g.add(T2-[0,0,.16],[[3,2,1,0]],None,I[frame],.5); [quad(g,[T2[j]-[0,0,.16],T2[(j+1)%4]-[0,0,.16],T2[(j+1)%4],T2[j]],frame) for j in range(4)]
    L1,L2=np.linalg.norm(b-a),np.linalg.norm(c-b); n1,n2=max(2,int(L1/cell)),max(2,int(L2/cell*.8))
    if lite: n1,n2=max(2,n1//4),max(2,n2//4)
    P=lambda u,v:T2[0]*(1-u)*(1-v)+T2[1]*u*(1-v)+T2[2]*u*v+T2[3]*(1-u)*v+[0,0,.03]
    [beam(g,P(k/n1,0),P(k/n1,1),.05 if not lite else .09,.05,'postgrey',.5) for k in range(n1+1)]; [beam(g,P(0,k/n2),P(1,k/n2),.04 if not lite else .08,.04,'postgrey',.5) for k in range(n2+1)]
    for j in range(4):
        e=(j+1)%4; n=max(1,int(np.linalg.norm(B_[e]-B_[j])/(3.4 if lite else 1.7))); [beam(g,B_[j]+(B_[e]-B_[j])*k/n,T_[j]+(T_[e]-T_[j])*k/n,.07,.07,frame) for k in range(n+1)]
def ribwall(g,W,x0,x1,z0,z1,lite,mat='jetblack_',y=0.,every=.42):
    """dark ribbed metal cladding"""
    pane(g,W,x0,x1,z0,z1,'millsteel',y,rnd=.2); lite or [bx(g,(x,y-.025,(z0+z1)/2),(.07,.05,z1-z0),'millsteel',W,.05) for x in np.arange(x0+every/2,x1,every)]
def oceanhall(rear=True):
    """aquarium cut into the slope: a long wall of board-marked concrete with the name on it and a whale skeleton before it, a dark glazed middle, an orange frame thrust out over the entrance, and a garden on the roof with sloping sheets of blue glass. x runs along the front from its left corner, z=0 the yard"""
    def make(S,g,lite):
        F=E4; H1=13.9; rf=11.7; W0=31.5; W1=40.5; E1=66.; fc='fairface'
        # concrete wall with its openings: outline in x, z
        holes=[[(1.1,.02),(5.2,.02),(5.2,8.6),(1.1,8.6)],[(7.2,5.5),(10.4,5.5),(10.4,8.2),(7.2,8.2)],[(18.1,10.4),(18.9,10.4),(18.9,12.6),(18.1,12.6)],[(18.1,5.0),(18.9,5.0),(18.9,7.2),(18.1,7.2)],[(22.6,2.2),(30.3,2.2),(30.3,7.6),(22.6,7.6)]]
        facet_(g,(0,0,0),[(0,0),(W0,0),(W0,H1),(0,H1)],holes,fc); g.add(A_([(0,.55,0),(0,.55,H1),(W0,.55,H1),(W0,.55,0)]),[[0,1,2,3]],None,I[fc],.45); quad(g,[(0,0,H1),(W0,0,H1),(W0,.55,H1),(0,.55,H1)],'concrete'); side(g,(W0,0),(W0,.55),0,H1,fc); side(g,(0,15.),(0,0),0,(8.,H1),fc)
        for h in holes: (x0,z0),_,(x1,z1),_=h; d=.5 if x0>6 else 4.; [quad(g,q,fc if d<1 else 'fairface') for q in([(x0,0,z0),(x0,d,z0),(x0,d,z1),(x0,0,z1)],[(x1,d,z0),(x1,0,z0),(x1,0,z1),(x1,d,z1)],[(x0,d,z1),(x1,d,z1),(x1,0,z1),(x0,0,z1)],[(x0,0,z0),(x1,0,z0),(x1,d,z0),(x0,d,z0)])]
        pane(g,T((0,4.,0)),1.1,5.2,0,8.6,'millsteel',0.,.1); glassband(g,T((0,.4,0)),7.2,10.4,5.5,8.2,lite,3,(6.9,),'bayglass','blackmetal'); [glassband(g,T((0,.4,0)),18.1,18.9,a,b,True,1,(),'bayglass','blackmetal') for a,b in((10.4,12.6),(5.,7.2))]; W=T((0,.45,0)); ribwall(g,W,22.6,28.6,2.2,7.6,lite); glassband(g,W,24.6,25.9,5.6,7.2,True,1,(),'bayglass','blackmetal'); glassband(g,W,28.6,30.3,2.2,7.6,lite,2,(4.,5.8),'bayglass','blackmetal'); body(g,rect(6.95,-.45,10.65,0),8.15,8.4,'tilesky','tilesky',under='tilesky'); body(g,rect(6.95,-.45,7.2,0),5.3,8.2,'tilesky','tilesky',under='tilesky')
        # name and badge
        word(g,F,'아라마루 아쿠아리움',11.2,10.2,1.45,'postgrey',.15,.22,1.02,.92,y=-.16); word(g,F,'ARAMARU AQUARIUM IN SACHEON',12.7,8.9,.74,'postgrey',.16,.18,.98,.80,y=-.14); turned(g,(2.1,-.02,10.1),[(.001,.18),(1.45,.18),(1.45,0)],'sheetgrey',14 if lite else 30,(0,-1.,0),smooth=False); turned(g,(2.1,-.2,10.1),[(1.0,.02),(1.28,.02)],'postgrey',14 if lite else 30,(0,-1.,0),smooth=False); turned(g,(2.1,-.2,10.1),[(.001,.02),(.9,.02)],'oldcopper',10 if lite else 24,(0,-1.,0),smooth=False)
        # roof body behind: walls and the garden on top
        body(g,rect(0.,15.,2.4,29.5),0,rf+2.,'millsteel','blackmetal',rnd=.15); q=ccw([(.0,.55),(W0,.55),(W0,1.),(W1,1.),(W1,3.),(E1,3.),(E1,40.),(0.,40.)]); body(g,q,0.,rf,'millsteel','lawn',rnd=.2); lid(g,ccw([(1.5,1.2),(6.,1.2),(12.5,8.),(10.,12.),(1.5,12.)]),rf+.02,'fairface')
        strip_=lambda a,b,w:(lambda a,b:(lambda u:flat(g,ccw([a+A_([u[1],-u[0]])*w/2,b+A_([u[1],-u[0]])*w/2,b-A_([u[1],-u[0]])*w/2,a-A_([u[1],-u[0]])*w/2]),rf+.05,'rosestone'))((b-a)/np.linalg.norm(b-a)))(A_(a),A_(b)); [strip_(*q) for q in(((13.,12.),(20.,24.5),2.6),((20.,24.5),(6.,38.5),2.6),((20.,24.5),(23.,22.),2.4),((23.,23.6),(62.,23.6),2.4),((22.5,2.5),(22.5,23.),2.4),((22.5,2.5),(61.,2.6),2.6),((60.,3.),(60.,38.),2.6))]
        side(g,(13.,12.),(0.55,.55),rf,(H1-.2,H1-.2),fc); side(g,(.55,.9),(12.6,12.3),rf,(H1-.2,H1-.2),'fairface'); beam(g,(.4,.6,H1-.1),(12.9,12.1,H1-.1),.45,.25,'concrete'); body(g,rect(10.5,.6,19.5,4.6),rf,H1-.1,fc,'green' if 0 else 'roofpaint')
        glasshouse(g,rect(25.,5.,51.5,22.),rf,rf+1.5,rf+4.7,0,lite); glasshouse(g,rect(2.4,13.,13.,30.),rf,rf+1.3,rf+3.9,0,lite); glasshouse(g,rect(20.,25.6,31.,29.),rf,rf+1.,rf+2.1,0,lite); glasshouse(g,rect(20.,29.,24.,33.),rf,rf+1.,rf+2.1,0,lite)
        for x in(5.4,8.2): bx(g,(x,10.6,rf+1.),(2.0,1.1,1.9),'wallpale'); lite or [disc(g,(x+a,10.0,rf+1.),(0,1.,0),.42,.06,'sheetgrey',10) for a in(-.5,.5)]
        # dark middle and the orange frame
        glassband(g,F,W0+.1,W1,0.,8.6,lite,7,(1.2,2.4,3.6,4.8,6.,7.2),'bayglass','blackmetal',y=.95); ribwall(g,T((0,1.,0)),W0,W1,8.6,rf,lite); quad(g,[(W0,1.,rf),(W1,1.,rf),(W1,3.,rf),(W0,3.,rf)],'millsteel'); bx(g,(W1+.3,.6,2.4),(.7,.9,4.9),'fairface')
        x0,x1,z0,z1,o=40.8,65.,4.7,11.25,3.; og='orange'; rim=[(x0,z0),(x1,z0),(x1,z1),(x0,z1)]; hole=[[(41.9,6.45),(61.6,6.45),(61.6,9.1),(41.9,9.1)],[(63.0,7.0),(63.5,7.0),(63.5,9.3),(63.0,9.3)]]; facet_(g,(0,-o,0),rim,hole,'skysteel'); side(g,(x0,2.),(x0,-o),z0,z1,'skysteel'); side(g,(x1,-o),(x1,6.),z0,z1,'skysteel'); quad(g,[(x0,-o,z1),(x1,-o,z1),(x1,3.,z1),(x0,3.,z1)],'skysteel',rnd=.7); quad(g,[(x0,3.,z0),(x1,3.,z0),(x1,-o,z0),(x0,-o,z0)],'millsteel',rnd=.3)
        for (a,z),_,(b,c),_ in hole: d=3.4 if b-a>2 else .6; [quad(g,q,m_,rnd=.45) for q,m_ in(([(a,-o,z),(a,-o+d,z),(a,-o+d,c),(a,-o,c)],'skysteel'),([(b,-o+d,z),(b,-o,z),(b,-o,c),(b,-o+d,c)],'skysteel'),([(a,-o+d,c),(b,-o+d,c),(b,-o,c),(a,-o,c)],'blackmetal'),([(a,-o,z),(b,-o,z),(b,-o+d,z),(a,-o+d,z)],'decking'))]; d>1 and glassband(g,T((0,.38,0)),a,b,z,c,lite,14,(7.8,),'bayglass','blackmetal')
        railing(g,[(41.9,-2.8,6.47),(61.6,-2.8,6.47)],1.05,'blackmetal',1.9,(.25,.45,.65,.85),.02,0 if lite else 1)
        if not lite: [pane(g,T((0,-o,0)),x-.01,x+.01,a,b,'rosestone',-.008) for x in np.arange(x0+2.2,x1,2.2) for a,b in((z0,6.45),(9.1,z1))]; [pane(g,T((0,-o,0)),x0,x1,z-.01,z+.01,'rosestone',-.008) for z in(5.6,10.2)]
        for x in(52.6,58.6,64.4): bx(g,(x,-1.6,z0/2),(.7,.7,z0),'postdark'); pane(g,T((0,2.9,0)),W1,E1,0.,z0,'millsteel',0.,.1)
        # slanted white portal, steps and the boulder before it
        for a,b in(((42.9,0),(44.5,3.05)),((53.9,0),(52.3,3.05))): s=1 if a[0]<b[0] else -1; q=A_([a,(a[0]+s*.95,0),(b[0]+s*.35,b[1]),b]); q=ccw(q); facet_(g,(0,-3.9,0),q,[],'cleanwall'); [side(g,(q[j][0],-3.9),(q[j][0],0.),0,3.,'cleanwall') for j in()]; n=4; A=np.c_[q[:,0],np.full(n,-3.9),q[:,1]]; B=A+[0,4.,0]; g.add(np.r_[A,B],[[j,n+j,n+(j+1)%n,(j+1)%n] for j in range(n)],None,I['cleanwall'],.5)
        bx(g,(48.4,-1.9,3.35),(8.6,4.05,.62),'cleanwall'); glassband(g,T((0,-1.6,0)),44.3,52.5,.05,3.05,lite,6,(2.3,),'bayglass','blackmetal'); pane(g,T((0,-3.95,0)),46.3,48.,3.15,3.5,'postgrey'); word(g,T((0,-3.95,0)),'ENTRANCE',49.8,3.2,.3,'postgrey',.15,.03,1.,.8)
        for k,(e,z) in enumerate(((7.2,.16),(6.6,.32),(6.0,.48))): slabz(g,rect(36.-k*.0,-e,57.-k*.5,0.),z-.17,z,'decking',rnd=.45)
        lathe(g,[(.9,0),(.95,.3),(.5,.5)],9,I['wallpale'],c=(36.9,-5.2,.45),smooth=False); r=np.random.default_rng(3); m=M(); lathe(m,[(.55,0),(.95,.5),(1.05,1.5),(.75,2.3),(.2,2.8)],9,I['stone'],smooth=False); g.merge(m,T((36.9,-5.2,.85),rz=.5,ry=.12,s=(1.15,.55,1.)))
        m=M(); whale(m,lite); g.merge(m,T((20.6,-5.3,0),rz=-.02)); slabz(g,rect(11.,-8.6,21.,-7.9),0,.9,'concrete'); slabz(g,rect(2.,-7.5,10.4,-6.9),0,.7,'concrete')
        # blue canopy on the roof edge
        q=[(24.,-.7),(61.5,-.7),(61.5,11.),(59.,11.),(59.,2.),(24.,2.)]; body(g,q,rf+2.9,rf+3.35,'tilesky','tilesky',under='ivorypaint',rnd=.6); [beam(g,(x,y,rf),(x,y,rf+3.),.20,.20,'blackmetal') for x,y in((29.,.6),(35.5,.6),(42.,.6),(48.5,.6),(54.5,.6),(60.3,.8),(60.3,9.8))]
        railing(g,[(31.7,1.15,rf),(40.6,1.15,rf),(40.6,-2.8,rf-.4),(64.8,-2.8,rf-.4),(64.8,5.,rf)][:2],1.15,'blackmetal',1.8,(.2,.4,.6,.8),.02,0 if lite else 1); railing(g,[(41.,3.1,rf),(E1-.2,3.1,rf),(E1-.2,39.8,rf)],1.15,'blackmetal',1.8,(.2,.4,.6,.8),.02,0 if lite else 1); railing(g,[(.3,30.,rf),(.3,39.8,rf)],1.15,'blackmetal',1.8,(.2,.4,.6,.8),.02,0 if lite else 1)
    F,N=both(make); return F,N,[pt('aquariumwall',16.,0.,10.),pt('whalebones',20.,-6.,5.),pt('orangebox',53.,-3.,10.)]
def facet_(g,O,out,holes,mat,rnd=.5):
    """upright face in the plane y of O with openings, seen from the front; outlines in x and z"""
    from sayuwon import facet
    facet(g,O,(1.,0,0),(0,0,1.),out,mat,holes,rnd=rnd)
def darkhall():
    """low hall clad in black ribs on the terrace behind the aquarium, with a green roof and one long sheet of blue glass over it. Placed as the aquarium is, z=0 the terrace"""
    def make(S,g,lite):
        h=5.9; q=ccw([(13.8,0.),(37.,0.),(37.,1.9),(63.,1.9),(63.,13.),(58.,22.),(44.,29.),(26.,30.),(17.,24.),(13.8,14.)]); body(g,q,-1.5,h,'millsteel','roofpaint',rnd=.15); n=len(q)
        for a,b in zip(q,np.roll(q,-1,0)): W=wall_(a,b); L=float(np.hypot(*(b-a))); ribwall(g,W,0,L,-1.,h,lite); bx(g,(L/2,-.05,h+.25),(L+.1,.18,.6),'blackmetal',W); railing(g,[(*(a+(b-a)*.01),h+.5),(*b,h+.5)],.75,'zincsteel',2.4,(.4,),.022,0 if lite else 1)
        body(g,rect(4.8,-.6,13.8,6.),-1.5,3.9,'millsteel','blackmetal',rnd=.15); W=T((0,-.6,0)); ribwall(g,W,4.8,13.8,-1.,3.9,lite); [glassband(g,W,a,b,1.7,2.9,lite,2,(),'bayglass','blackmetal',-.06) for a,b in((6.,8.8),(10.,12.8))]
        glassband(g,E4,21.5,24.,.1,2.7,lite,2,(),'sheetgrey','blackmetal',-.06); glassband(g,E4,28.6,31.2,.3,3.,lite,2,(1.6,),'bayglass','blackmetal',-.06); W=T((0,1.9,0)); glassband(g,W,37.2,57.,.1,3.9,lite,16,(2.,),'bayglass','blackmetal',-.06); glassband(g,W,58.4,62.4,.3,3.4,lite,3,(1.8,),'bayglass','blackmetal',-.06); slabz(g,rect(50.,-.8,54.5,1.9),3.2,3.5,'blackmetal'); [bx(g,(x,-.6,1.6),(.16,.16,3.2),'blackmetal') for x in(50.3,54.2)]
        glasshouse(g,rect(33.,4.5,58.,20.),h,h+1.2,h+4.2,0,lite,kerb=.4); glasshouse(g,rect(24.,9.,30.,12.5),h,h+.9,h+1.7,0,lite,kerb=.3)
        for x in(17.6,19.6,21.6): bx(g,(x,10.,h+1.),(1.7,1.,1.8),'wallpale'); lite or [disc(g,(x+a,9.45,h+1.),(0,1.,0),.36,.06,'sheetgrey',9) for a in(-.42,.42)]
        railing(g,[(18.,3.,h),(26.,3.,h),(26.,6.,h)],1.5,'zincsteel',2.6,(.7,),.03,0 if lite else 1)
    F,N=both(make); return F,N,[]
# ---------------------------------------------------------------- bridges
def sides_(P):
    """directions to the left along a line of points, level"""
    d=np.gradient(A_(P)[:,:2],axis=0); d/=np.maximum(np.hypot(*d.T),1e-9)[:,None]; return np.c_[-d[:,1],d[:,0],np.zeros(len(d))]
def sweep(g,P,prof,mat,rnd=.5):
    """strip drawn along a line: prof = points (to the left, up). A profile that runs to the left faces up"""
    P=A_(P); N=sides_(P); grid(g,np.stack([P+N*a+UP*z for a,z in prof],1),I[mat],smooth=False,rnd=rnd)
def sweepbox(g,P,a0,a1,z0,z1,mat,rnd=.5,top=None,under=None):
    for q,m in(([(a0,z1),(a1,z1)],top or mat),([(a1,z1),(a1,z0)],mat),([(a1,z0),(a0,z0)],under or mat),([(a0,z0),(a0,z1)],mat)): sweep(g,P,q,m,rnd)
def offs(P,a,z=0.): return A_(P)+sides_(P)*a+UP*z
def resample(P,step):
    P=A_(P); d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P[:,:2],axis=0),axis=1))]; s=np.linspace(0,d[-1],max(2,int(np.ceil(d[-1]/step))+1)); return np.c_[[np.interp(s,d,P[:,k]) for k in range(3)]].T,s
def dashes(g,P,a,mat,on=3.,gap=5.,w=.13,z=.03):
    Q,s=resample(P,1.); N=sides_(Q); k=0; st=int(on+gap)
    while k+int(on)<len(Q): i,j=k,k+int(on); quad(g,[Q[i]+N[i]*(a-w/2)+UP*z,Q[j]+N[j]*(a-w/2)+UP*z,Q[j]+N[j]*(a+w/2)+UP*z,Q[i]+N[i]*(a+w/2)+UP*z],mat); k+=st
def deckroad(S,g,P,lite,half=7.2,walk=(1.5,1.5),lanes=('yellow','white'),girder=None,slab=.45,rail='cleanwhite',step=6.,rails=True):
    """carriageway on a bridge: asphalt with painted lanes, raised walks with a rail on each edge. P: line of the road surface"""
    Q,_=resample(P,step*(4 if lite else 1)); wl,wr=walk; a0,a1=-half+wr,half-wl; sweep(g,Q,[(a0,0),(a1,0)],'asphalt'); sweep(g,Q,[(a1-.01,0),(a1,.18),(half,.18),(half,-slab),(-half,-slab),(-half,.18),(a0,.18),(a0+.01,0)],'concrete')
    for a in(a0+.35,a1-.35): sweep(g,Q,[(a-.06,.02),(a+.06,.02)],'white')
    for c in(-.14,.14): sweep(g,Q,[(c-.05,.02),(c+.05,.02)],'yellow')
    if not lite: n=1 if a1-a0<10.5 else 2; [dashes(g,Q,a,'white') for a in((a1/2,a0/2) if n==2 else ())]
    if girder: [sweepbox(g,Q,a-w/2,a+w/2,-slab-d,-slab+.02,m) for a,w,d,m in girder]
    if rails:
        for e in(-half+.1,half-.1): R,_=resample(offs(Q,e,.18),30. if lite else 6.); [sweepbox(g,R,-.05,.05,z-.05,z+.05,rail) for z in((1.0,) if lite else (.32,.64,1.0))]; [beam(g,p,p+UP*1.0,.10,.10,rail) for p in resample(R,12. if lite else 3.)[0]]
        for e in(a0-.12,a1+.12): R,_=resample(offs(Q,e,.18),30. if lite else 6.); [sweepbox(g,R,-.06,.06,z-.09,z+.09,'zincsteel') for z in((.55,) if lite else (.34,.66))]; lite or [beam(g,p,p+UP*.75,.12,.12,'zincsteel') for p in resample(R,4.)[0]]
def roadlamp(m):
    tube(m,[(0,0,0),(0,0,8.4),(.25,0,9.0),(1.9,0,9.35)],[.10,.075,.065,.05],'zincsteel',6); bx(m,(2.2,0,9.36),(.9,.28,.12),'zincsteel'); bx(m,(0,0,.25),(.34,.34,.5),'zincsteel')
def gantry(g,c,a,half,lite,text=''):
    """frame over the road with a board and lamps that open and close the lanes"""
    W=T(c,rz=a); [tube(g,[(W@[0,s*half,0,1])[:3],(W@[0,s*half,7.6,1])[:3]],.16,'zincsteel',6 if lite else 9) for s in(-1,1)]
    for z in(6.4,7.5): tube(g,[(W@[0,-half,z,1])[:3],(W@[0,half,z,1])[:3]],.11,'zincsteel',5 if lite else 7)
    lite or [tube(g,[(W@[0,y,6.4,1])[:3],(W@[0,y+1.1,7.5,1])[:3]],.05,'zincsteel',5) for y in np.arange(-half,half-1,1.1)]
    for s in(-1,1): V=W@T((0,0,0),rz=np.pi/2*s); bx(g,(0,-.30,7.0),(half*.95,.10,1.15),'tubeblue',V); text and word(g,V,text,0,6.72,.55,'cleanwhite',.13,.03,1.05,y=-.37)
def traffic_(S,at):
    """cars at [x, y, z, heading]"""
    from seabridge import CARS,car
    K=[*CARS,('van','cleanwhite')]; A={}
    for i,(x,y,z,a) in enumerate(at): A.setdefault(K[(i*3+i//4)%5],[]).append(T((x,y,z+.02),rz=a))
    for (k,mt),v in A.items(): lib(S,k,car(mt,k=='van')); S.put(k,v)
def roundpier(g,c,a,top,foot,lite,gap=4.6,r=1.25,cap=(13.,2.6,1.7),mat='concrete'):
    """pair of round columns under one beam with tapering ends. c: middle, a: direction of the road, top: underside of the girders"""
    W=T((c[0],c[1],0),rz=a); w,d,h=cap; q=[(-w/2,top),(-w/2,top-h*.5),(-w/2+1.6,top-h),(w/2-1.6,top-h),(w/2,top-h*.5),(w/2,top)]; m=M(); extrude(m,A_(q[::-1]),d,I[mat],rnd=.55); g.merge(m,W@T((0,0,0),rz=np.pi/2)); [lathe(g,[(r,foot),(r,top-h+.05)],10 if lite else 18,I[mat],c=(*(W@[0,s*gap,0,1])[:2],0),cap=False) for s in(-1,1)]
def raisedroad(path,piers=(),half=7.2,walk=(1.5,1.5),girder=((-4.4,1.6,1.5,'concrete'),(0.,1.6,1.5,'concrete'),(4.4,1.6,1.5,'concrete')),lamps=(),cars=(),pier=(4.6,1.25),signs=(),pipe=0,seed=3):
    """road carried on piers. path: [x, y, z of the road], piers: [x, y, heading, foot], lamps: [x, y, z, heading], cars: [x, y, z, heading], signs: [x, y, z, heading]"""
    def make(S,g,lite):
        deckroad(S,g,path,lite,half,walk,girder=[tuple(q) for q in girder]); P=A_(path); d=max(q[2] for q in girder)
        for x,y,a,f in piers: i=np.argmin(np.hypot(P[:,0]-x,P[:,1]-y)); z=P[i,2]; Q,_=resample(P,2.); z=Q[np.argmin(np.hypot(Q[:,0]-x,Q[:,1]-y)),2]; z-.45-d-1.8>f and roundpier(g,(x,y),np.radians(a),z-.45-d,f,lite,pier[0],pier[1],cap=(half*2-1.4,2.4,1.6))
        lamps and (lib(S,'roadlamp',roadlamp),S.put('roadlamp',[T((x,y,z+.18),rz=np.radians(a)) for x,y,z,a in lamps])); cars and traffic_(S,[(x,y,z,np.radians(a)) for x,y,z,a in cars]); [gantry(g,(x,y,z),np.radians(a),half-.2,lite,'가변차로') for x,y,z,a in signs]
        if pipe: R=offs(resample(P,8. if lite else 4.)[0],pipe*(half+.9),-.35); tube(g,R,.42,'cleanwhite',7 if lite else 12); lite or [beam(g,p,p-A_([0,0,.55])-sides_(R)[i]*pipe*.9,.16,.3,'orangered') for i,p in enumerate(R)]
    F,N=both(make); return F,N,[]
def rise(s,top=35.,end=24.5,L=218.): return top-(top-end)*(A_(s)/L)**2
def straitbridge(h=88.,tower=115.,end=218.,top=35.,low=24.5,cables=11,sea=0.):
    """cable-stayed road bridge: two white portals whose legs lean in up to a cross-beam and then stand upright, fans of thin white stays, a red steel deck on two girders with an anchor fin under every stay. x runs along the bridge from the middle of the main span, z=0 the water"""
    R_=lambda s:float(rise(s,top,low,end)); wh='wallwhite'; rd='orangered'
    def make(S,g,lite):
        s=np.linspace(-end,end,2*int(end/(24 if lite else 7))+1); P=np.c_[s,0*s,rise(s,top,low,end)]; deckroad(S,g,P,lite,6.9,(1.35,1.35),step=7.,slab=.35); [sweepbox(g,resample(P,28 if lite else 7)[0],a-.28,a+.28,-2.35,-.1,rd) for a in(-7.3,7.3)]; [sweep(g,resample(P,28 if lite else 7)[0],[(a+.55,z),(a-.55,z)],rd) for a in(-7.3,7.3) for z in(-2.36,)]
        for x in np.arange(-end+2,end,14. if lite else 4.7): z=R_(x); bx(g,(x,0,z-1.05),(.30,14.,1.35),rd)
        sweep(g,resample(P,40)[0],[(7.,-.36),(-7.,-.36)],rd,rnd=.3)
        # portals
        half=lambda z:float(np.interp(z,[-3,59,h],[11.6,8.5,8.6])); sec=lambda z:(float(np.interp(z,[0,59,h],[1.85,1.35,1.25])),float(np.interp(z,[0,59,h],[2.75,2.05,1.9])))
        for t in(-tower,tower):
            for e in(-1,1):
                lv=[2.6,20.,40.,57.,61.,76.,h-3.2] if not lite else [2.6,58.,h-3.2]; Q=[]
                for z in lv: a,b=sec(z); c=.45; y=e*half(z); Q.append(np.c_[A_([(t-b,y-a+c),(t-b+c,y-a),(t+b-c,y-a),(t+b,y-a+c),(t+b,y+a-c),(t+b-c,y+a),(t-b+c,y+a),(t-b,y+a-c),(t-b,y-a+c)]),np.full(9,z)])
                [grid(g,np.stack(Q[i:i+2]),I[wh],smooth=False,rnd=.5+.05*(i%2),flip=True) for i in range(len(Q)-1)]; a,b=sec(h); body(g,[(t+u*(b-.5),e*half(h)+v*(a-.15)) for u,v in((-1,-1),(1,-1),(1,1),(-1,1))],h-3.25,h,wh,'concrete'); lid(g,Q[-1][:-1,:2],h-3.2,'concrete')
                if not lite:
                    for z in(12.,22.,32.,42.,52.,66.,72.,78.): a,b=sec(z); y=e*half(z); bx(g,(t,y,z),(2*b+.03,2*a-.8,.05),'seamgrey'); bx(g,(t,y,z),(2*b-.8,2*a+.03,.05),'seamgrey')
                    for z in np.linspace(63.5,84.,cables): bx(g,(t,e*(half(z)-sec(z)[0]-.05),z),(1.9,.16,.55),'sheetgrey')
                    rod(g,(t,e*half(h),h),(t,e*half(h),h+2.6),.05,'sheetgrey',5); bx(g,(t-1.2,e*half(h),h+.45),(.5,.5,.9),'postred')
            for z,d,w in((59.,3.3,2.9),(R_(t)-4.3,3.0,3.2)): bx(g,(t,0,z),(w,2*half(z)-1.6,d),wh,None,.55)
            rr=[(np.cos(a)*6.2+np.sign(np.cos(a))*0.,np.sin(a)*6.2+np.sign(np.sin(a))*10.4) for a in np.linspace(.01,2*np.pi+.01,9 if lite else 21)[:-1]]; q=[(t+a,b) for a,b in rr]; body(g,q,sea-1.5,1.1,'tidestone','concrete'); body(g,q,1.1,2.7,'concrete','concrete')
            for e in(-1,1):
                for side_ in(-1,1):
                    for k in range(cables):
                        x=t+side_*(13.5+k*(end-tower-17.)/(cables-1)); z=84.-(cables-1-k)*2.05; a=A_([t+side_*.6,e*(half(z)-.9),z]); b=A_([x,e*7.55,R_(x)+.3]); tube(g,[a,b],.085 if not lite else .11,'cleanwhite',3 if lite else 5,cap=False)
                        if not lite: u=unit(a-b); tube(g,[b-u*1.6,b+u*2.3],.17,'cleanwhite',6); m=M(); extrude(m,A_([(-1.5*side_,-2.2),(1.1*side_,-2.2),(1.5*side_,-.1),(-.9*side_,.0)][::side_]),.35,I[rd],rnd=.6); g.merge(m,T((x,e*7.62,R_(x))))
        # piers at both ends, lamps, cars, boards over the lanes
        for t in(-end,end): [bx(g,(t,y,low-1.95),(1.6,1.6,1.1),'concrete') for y in(-2.6,2.6)]; roundpier(g,(t,0),0.,low-2.4,-4.,lite,5.4,1.75,cap=(16.4,4.2,2.6)); body(g,rect(t-4.,-9.6,t+4.,9.6),-4.,1.9,'concrete','concrete')
        lib(S,'roadlamp',roadlamp); S.put('roadlamp',[T((x,e*6.75,R_(x)+.18),rz=-e*np.pi/2) for x in np.arange(-end+14,end,38.) for e in(-1,1)]); r=np.random.default_rng(8); traffic_(S,[(x,y,R_(x),0 if y<0 else np.pi) for x,y in zip(np.sort(r.uniform(-end,end,16)),np.tile([-3.9,3.9,-1.5,3.9],4))]); [gantry(g,(x,0,R_(x)),0.,6.6,lite,'가변차로') for x in(-end+8,end-8)]
    F,N=both(make); return F,N,[pt('staytower',-tower,-9.,70.),pt('stayfan',-tower-40,-7.5,52.),pt('reddeck',0,-7.6,34.)]
def redarch(half=101.,spring=(6.,6.),crown=50.,ends=(-106.,135.),z=(24.,25.),low=0.):
    """steel arch road bridge: two parallel box ribs in red that start below the road on concrete blocks, rise through it and carry it on thin hangers, tied by cross-beams and bracing overhead and below. x runs along the road from the crown, z=0 the water"""
    rd='orangered'; a_=8.9; Z=lambda x:float(np.interp(x,ends,z)); s_=np.mean(spring); arc=lambda x:crown-(crown-np.interp(x,[-half,half],spring))*(A_(x)/half)**2
    def make(S,g,lite):
        X=np.linspace(-half,half,15 if lite else 45); rib=np.c_[X,0*X,arc(X)]; d=np.gradient(rib,axis=0); d/=np.linalg.norm(d,axis=1)[:,None]; nr=np.c_[-d[:,2],0*X,d[:,0]]
        for e in(-1,1):
            dp=1.25; w=.80; C=[rib+[0,e*a_+u,0]+nr*v for u,v in((-w,dp),(w,dp),(w,-dp),(-w,-dp),(-w,dp))]; grid(g,np.stack(C,1),I[rd],smooth=False,rnd=.55)
            if not lite:
                for i in range(1,len(X)-1): bx(g,(0,0,0),(.07,1.72,2.62),'tileorange',frame(rib[i]+[0,e*a_,0],d[i],(0,1,0),np.cross(d[i],(0,1,0))),.45)
                for v in(-.55,.55): R=rib+[0,e*a_+v,0]+nr*(dp+.55); [beam(g,a,b,.05,.05,'yellow') for a,b in zip(R[:-1],R[1:])]; [beam(g,p-q*.55,p,.05,.05,'yellow') for p,q in zip(R,nr)]
        # bracing between the ribs, kept clear of the traffic
        hi=[x for x in np.linspace(-half*.78,half*.78,13) if arc(x)-Z(x)>6.6]; p=lambda x,e:A_([x,e*(a_-.7),float(arc(x))])
        for x in hi: beam(g,p(x,-1),p(x,1),.75,1.15 if abs(x)<abs(hi[0])-1 else 2.0,rd)
        for x0,x1 in zip(hi[:-1],hi[1:]): m=(p(x0,-1)+p(x1,1))/2; [beam(g,p(x,e),m,.45,.5,rd) for x in((x0,x1) if not lite else (x0,)) for e in(-1,1)]
        Hx=[x for x in np.arange(-half*.9,half*.9+.1,7.6) if arc(x)-Z(x)>2.6]
        for x in Hx: [tube(g,[(x,e*a_,Z(x)-.6),(x,e*a_,float(arc(x))-1.1)],.075 if not lite else .1,'cleanwhite',4,cap=False) for e in(-1,1)]; bx(g,(x,0,Z(x)-1.25),(.5,2*a_+.8,1.2),rd); [bx(g,(x,e*a_,Z(x)-1.0),(.7,1.3,1.1),rd) for e in(-1,1)]
        lo=[x for x in(-half*.955,-half*.86,-half*.77,half*.77,half*.86,half*.955)]
        for x in lo:
            z0=float(arc(x)); [beam(g,(x,e*(a_-1.9),z0+.9 if 0 else z0),(x,e*(a_-1.9),Z(x)-1.9),.7,.7,rd) for e in(-1,1) if z0<Z(x)-4]; beam(g,(x,-a_+.6,z0),(x,a_-.6,z0),.7,1.,rd); z0<Z(x)-4 and [beam(g,(x,-e*(a_-1.9),z0),(x,e*(a_-1.9),Z(x)-2.),.35,.35,rd) for e in(-1,1)]
        for s in(-1,1): q=[half*s*k for k in(.955,.86,.77)]; [[beam(g,(a,e*(a_-.7),float(arc(a))),(b,-e*(a_-.7),float(arc(b))),.45,.45,rd) for e in(-1,1)] for a,b in zip(q[:-1],q[1:])]
        # road
        P=A_([[x,0,Z(x)] for x in np.linspace(ends[0],ends[1],5)]); deckroad(S,g,P,lite,7.9,(1.6,1.6),girder=[(-5.2,.5,1.6,rd),(5.2,.5,1.6,rd)],slab=.35); R=offs(resample(P,24 if lite else 4.)[0],-8.75,-.45); tube(g,R,.40,'cleanwhite',7 if lite else 12); lite or [(beam(g,q_,q_+[0,1.3,-.55],.18,.35,rd),beam(g,q_+[0,16.2,-.2],q_+[0,17.4,.05],.3,.45,'concrete')) for q_ in R]
        # blocks at the feet
        for s in(-1,1): z0=spring[0 if s<0 else 1]; m=M(); q=[(half-5.,low-3.),(half+6.5,low-3.),(half+6.5,z0+2.6),(half+2.2,z0+2.6),(half-5.,z0-3.2)]; extrude(m,A_(q if s>0 else [(-x,zz) for x,zz in q][::-1]),2*a_+4.2,I['concrete'],rnd=.55); g.merge(m,E4); body(g,rect(*sorted((s*(half-7.),s*(half+8.)))[:1],-a_-3.4,sorted((s*(half-7.),s*(half+8.)))[1],a_+3.4),low-3.,low+1.3,'concrete','concrete')
        for x in(-half*.955,half*.955): W=Z(x)-1.9; [bx(g,(x+np.sign(x)*5.2,e*4.6,(W+low)/2),(1.9,2.6,W-low),'concrete',None,.6) for e in(-1,1)]; bx(g,(x+np.sign(x)*5.2,0,W-.8),(2.3,14.,1.6),'concrete',None,.6)
        lib(S,'roadlamp',roadlamp); S.put('roadlamp',[T((x,e*7.6,Z(x)+.18),rz=-e*np.pi/2) for x in(-94,94,124) for e in(-1,1)]); traffic_(S,[(x,y,Z(x),0 if y<0 else np.pi) for x,y in((-88,-2.),(-60,3.9),(-22,-4.2),(6,2.),(38,-2.),(71,4.2),(104,-4.1))])
    F,N=both(make); return F,N,[pt('redrib',0,-9.,50.),pt('reddeck',40.,-8.,25.)]
def archwalk(L=42.4,w=3.2,rise=7.6,z=(0.,0.)):
    """footbridge over the road: a timber deck hung from two white steel arches that lean together at the crown. x runs along it from one end, z the deck at both ends"""
    def make(S,g,lite):
        Zd=lambda x:float(np.interp(x,[0,L],z)); n=9 if lite else 25; X=np.linspace(-1.5,L+1.5,n); A=lambda x:-1.6+(rise+1.6)*(1-((x-L/2)/(L/2+1.5))**2)
        for e in(-1,1): tube(g,[(x,e*(w/2+.75-.95*max(0.,A(x))/rise),Zd(x)+A(x)) for x in X],.30,'cleanwhite',7 if lite else 12)
        for x in np.linspace(L*.16,L*.84,6 if lite else 13): h=A(x); y=w/2+.75-.95*max(0,h)/rise; beam(g,(x,-y,Zd(x)+h),(x,y,Zd(x)+h),.16,.16,'cleanwhite')
        for x in np.linspace(3.2,L-3.2,7 if lite else 17): h=A(x); y=w/2+.75-.95*max(0,h)/rise; h>.6 and [tube(g,[(x,e*(w/2+.25),Zd(x)-.1),(x,e*y,Zd(x)+h-.2)],.035,'cleanwhite',4,cap=False) for e in(-1,1)]
        P=A_([[x,0,Zd(x)] for x in np.linspace(0,L,5)]); sweepbox(g,P,-w/2,w/2,-.12,0,'decking'); [sweepbox(g,P,e*(w/2+.1)-.12,e*(w/2+.1)+.12,-.62,-.02,'timber') for e in(-1,1)]; lite or [beam(g,(x,-w/2-.3,Zd(x)-.4),(x,w/2+.3,Zd(x)-.4),.18,.3,'sheetgrey') for x in np.arange(1.5,L,3.)]
        for e in(-1,1):
            R=resample(offs(P,e*(w/2)),20 if lite else 2.)[0]; [beam(g,p,p+UP*1.2,.13,.13,'decking') for p in R]; [sweepbox(g,R,-.05,.05,zz-.05,zz+.05,'decking') for zz in((1.1,) if lite else (.3,.6,.9,1.16))]
        for x in(-.9,L+.9): bx(g,(x,0,Zd(x)-2.1),(2.0,w+2.6,3.6),'concrete')
    F,N=both(make); return F,N,[pt('whitearch',L/2,-1.5,rise)]
# ---------------------------------------------------------------- on the island
def giantwheel(R=31.5,hub=40.,n=24):
    """big wheel: two white rims tied by a lattice and thin spokes, glazed red cabins that hang level, two sky-blue stands of one thick column and sloping legs, a boarding stage painted with waves, and its name in letters on the paving. The wheel turns about y, z=0 the paving"""
    bl='skypaint'; wh='cleanwhite'
    def cabin(lite):
        def f(m):
            rd='postred'; q=A_([(-.95,-2.55),(.95,-2.55),(1.12,-2.1),(1.12,-1.45),(.80,-.35),(-.80,-.35),(-1.12,-1.45),(-1.12,-2.1)]); extrude(m,q,1.9,I[rd],rnd=.55); q2=A_([(-1.0,-1.62),(1.0,-1.62),(.74,-.52),(-.74,-.52)])
            for s in(-1,1): m.add(A_([(x,s*.965,z) for x,z in q2]),[[0,1,2,3][::-s]],None,I['smokeglass'],.35); m.add(A_([(s*(1.125 if z<-1.4 else .80+(.32*(-.35-z)/1.1)+.012),y,z) for y,z in((-.78,-1.62),(.78,-1.62),(.78,-.52),(-.78,-.52))]),[[0,1,2,3][::s]],None,I['smokeglass'],.35); lite or [bx(m,(x,s*.98,-1.07),(.05,.03,1.1),rd) for x in(-.34,.34)]
            bx(m,(0,0,-.28),(1.9,2.05,.14),wh); bx(m,(.1,0,-.10),(.9,.9,.26),'sheetgrey'); [beam(m,(0,s*1.05,0),(0,s*.85,-.3),.14,.14,wh) for s in(-1,1)]; tube(m,[(0,-1.15,0),(0,1.15,0)],.09,wh,6)
        return f
    def make(S,g,lite):
        P=lambda a,r,y:A_([np.cos(a)*r,y,hub+np.sin(a)*r]); A=np.linspace(0,2*np.pi,(n if lite else n*3)+1); t_=5 if lite else 7; yw=1.15
        for y in(-yw,yw): [tube(g,[P(a,r,y) for a in A],w,wh,t_ if not lite else 4,cap=False) for r,w in((R,.17),(R-3.6,.13))]
        for k in range(n):
            a=2*np.pi*k/n; b=a+np.pi/n; c=a+2*np.pi/n
            for y in(-yw,yw):
                tube(g,[P(a,1.6,y*2.1),P(a,R-3.6,y)],.10,wh,4 if lite else 5,cap=False); tube(g,[P(a,R-3.6,y),P(a,R,y)],.09,wh,4,cap=False); [tube(g,[P(u,R-3.6,y),P(b,R,y)],.07,wh,3 if lite else 4,cap=False) for u in(a,c)]
                lite or [tube(g,[P(a,R*.56,y*1.45),P(a+s*np.pi/n,R-3.6,y)],.05,wh,4,cap=False) for s in(-1,1)]; lite or tube(g,[P(b,1.6,y*2.1),P(b,R-3.6,y)],.03,'zincsteel',3,cap=False)
            tube(g,[P(a,R,-yw),P(a,R,yw)],.12,wh,4,cap=False); lite or tube(g,[P(a,R-3.6,-yw),P(a,R-3.6,yw)],.09,wh,4,cap=False); lite or tube(g,[P(a,R-3.6,-yw),P(b,R,yw)],.05,wh,3,cap=False)
        lib(S,'wheelcab',cabin(lite)); S.put('wheelcab',[T(P(2*np.pi*(k+.35)/n,R+.35,0)) for k in range(n)])
        [tube(g,[P(2*np.pi*(k+.35)/n,R,-yw),P(2*np.pi*(k+.35)/n,R+.35,-yw)],.08,wh,4) for k in range(0 if lite else n)]
        turned(g,(0,-4.6,hub),[(.001,0),(1.0,0),(1.0,1.6),(1.7,1.6),(1.7,2.1),(.85,2.1),(.85,7.1),(1.7,7.1),(1.7,7.6),(1.0,7.6),(1.0,9.2),(.001,9.2)],bl,10 if lite else 20,(0,1.,0),smooth=False)
        for s in(-1,1):
            y=s*4.0; top=A_([0,y,hub]); tube(g,[(0,s*6.2,0),(0,s*4.5,hub)],[1.15,.80],bl,9 if lite else 16); feet=[(-14.,s*7.5,0),(14.,s*7.5,0),(-9.2,s*16.5,0),(9.2,s*16.5,0)]
            for f in feet:
                f=A_(f); tube(g,[f,top+[np.sign(f[0])*.5,s*.4,-.6]],[.52,.44],bl,7 if lite else 12); bx(g,f+[0,0,.3],(2.2,2.2,.6),bl); bx(g,f+[0,0,.05],(3.,3.,.3),'concrete')
            at=lambda f,t:A_(f)+(top-A_(f))*t
            for t in(.20,.42,.64): z=hub*t; c=A_([0,s*(6.2-1.7*t),z]); [tube(g,[c,at(f,t)],.22,bl,5 if lite else 8) for f in feet]; t>.3 or tube(g,[at(feet[0],t),at(feet[2],t)],.2,bl,5 if lite else 8); t>.3 or tube(g,[at(feet[1],t),at(feet[3],t)],.2,bl,5 if lite else 8)
            # ladder in a cage and the small galleries
            if not lite:
                f=feet[0 if s<0 else 1]; d=unit(at(f,1)-A_(f)); u=unit(np.cross(d,(0,1.,0))); nn=np.cross(u,d); L=hub*1.02
                for e in(-.28,.28): rod(g,A_(f)+d*1.2+nn*e-u*.75,A_(f)+d*L+nn*e-u*.75,.045,wh,5)
                [rod(g,A_(f)+d*v-nn*.28-u*.75,A_(f)+d*v+nn*.28-u*.75,.025,wh,3) for v in np.arange(1.6,L,.55)]
            for z in((8.5,hub-2.6) if s<0 else (hub-2.6,)): bx(g,(0,s*(5.6 if z<20 else 5.4),z),(4.2,3.,.12),'stepgrate'); railing(g,[(-2.1,s*4.3,z),(-2.1,s*7.1,z),(2.1,s*7.1,z),(2.1,s*4.3,z)],1.1,wh,1.4,(.55,),.03,0 if lite else 1)
        # boarding stage with steps, painted with waves
        body(g,rect(-6.4,-5.2,6.4,5.2),0,3.9,'paleaqua','sheetgrey'); t=np.linspace(-6.35,6.35,17); hi=1.7+.9*np.sin(t*1.05)+.5*np.sin(t*2.7+1); lo=np.zeros(17)+.1
        for y,s in((-5.22,1),(5.22,-1)):
            for m,a,b in(('millblue',lo,hi),('cleanwhite',hi-.05,hi+.38),('tilesky',hi+.3,hi+.9)): g.add(np.r_[np.c_[t,np.full(17,y-s*.012*(1+(m!='millblue'))),a],np.c_[t,np.full(17,y-s*.012*(1+(m!='millblue'))),b]],[[i,i+1,18+i,17+i][::s] for i in range(16)],None,I[m],.5)
        for s in(-1,1): N=1 if lite else 13; [bx(g,(s*(6.4+(i+.5)*5.2/N),0,3.9*(1-(i+.5)/N)/2+.0),(5.2/N,3.0,max(.15,3.9*(1-(i+.5)/N))),'sheetgrey') for i in range(N)]; [railing(g,[(s*6.4,e*1.5,3.9),(s*11.6,e*1.5,.2)],1.05,'zincsteel',1.3,(.5,),.03,0 if lite else 1) for e in(-1,1)]
        railing(g,[(-6.3,1.6,3.9),(-6.3,5.1,3.9),(6.3,5.1,3.9),(6.3,1.6,3.9)],1.1,'zincsteel',1.3,(.3,.55,.8),.025,0 if lite else 1); railing(g,[(-6.3,-1.6,3.9),(-6.3,-5.1,3.9),(6.3,-5.1,3.9),(6.3,-1.6,3.9)],1.1,'zincsteel',1.3,(.3,.55,.8),.025,0 if lite else 1)
        # ticket hut, railing round it, the name
        body(g,rect(11.5,-9.6,14.3,-7.2),0,2.5,'postred','cleanwhite'); [pane(g,wall_(a,b),.25,np.hypot(b[0]-a[0],b[1]-a[1])-.25,.95,2.1,'smokeglass',-.03) for a,b in(((11.5,-9.6),(14.3,-9.6)),((14.3,-9.6),(14.3,-7.2)),((11.5,-7.2),(11.5,-9.6)))]; bx(g,(12.9,-8.4,2.62),(3.3,2.9,.24),'cleanwhite'); railing(g,[(8,-10.,0),(11.2,-10.,0),(11.2,-7.,0),(8,-7.,0)],1.05,'zincsteel',1.2,(.5,),.025,0 if lite else 1)
        V=T((-7.,-20.,0)); bx(g,(0,0,.22),(8.4,1.1,.44),bl,V); turned(g,(-10.,-20.18,1.55),[(.001,0),(1.06,0),(1.06,.26),(.001,.26)],bl,14 if lite else 28,(0,1.,0),smooth=False); turned(g,(-10.,-20.2,1.55),[(1.0,.0),(1.12,.0)],wh,14 if lite else 28,(0,-1.,0),smooth=False)
        for k,c in enumerate('사천아이'): x=-1.55+k*1.55; word(g,V@T((x,.05,0)),c,0,.52,1.75,'postred',.25,.30,1.1,.9); word(g,V@T((x,-.02,0)),c,0,.58,1.64,wh,.16,.30,1.1,.9)
    F,N=both(make); return F,N,[pt('wheelrim',0,-1.5,hub+R),pt('wheelcabin',-R*.72,-1.3,hub+R*.68),pt('wheellegs',-6.,-6.5,18.)]
def shipdeck(L=35.,w=9.6,h=6.2):
    """lookout in the shape of a ship: a brown hull set on the slope, a deck of boards with rails, and sails of white cloth drawn up to a leaning white lattice mast. The bow points to +x, z=0 the deck"""
    def make(S,g,lite):
        n=11 if lite else 27; X=np.linspace(-L/2,L/2,n); u=(X+L/2)/L; W=w/2*np.minimum(1.,np.minimum((1.03-u)/.42,1.))**.62*np.where(u<.18,.82+u,1.); sh=.9*np.clip((u-.55)/.45,0,1)**2; lows=[(1.,0.),(.97,-.9),(.80,-.50*h),(.45,-.86*h),(.10,-h)]; rake=lambda k:np.where(u>.5,(u-.5)*2,0)*A_([0,.15,1.6,3.4,5.0])[k]
        Pg=[np.c_[X-rake(k),W*a,sh+b] for k,(a,b) in enumerate(lows)]; G=np.stack(Pg,1); grid(g,G,I['brownsteel'],smooth=True,rnd=.5,flip=True); G2=G*[1,-1,1]; grid(g,G2,I['brownsteel'],smooth=True,rnd=.5); q=np.r_[G[0,:,:],G2[0,::-1,:]]; g.add(q,[list(range(len(q)))[::-1]],None,I['brownsteel'],.45)
        for s in(-1,1): R=np.c_[X,s*W,sh]; [beam(g,a+[0,0,-.35],b+[0,0,-.35],.14,.5,'brownrail') for a,b in zip(R[:-1],R[1:])]
        o=ccw(np.r_[np.c_[X,W],np.c_[X,-W][::-1][1:]]); z_=lambda x,y:float(np.interp(x,X,sh))+.02; lid(g,o,z_,'decking'); lite or [beam(g,(x,-float(np.interp(x,X,W))+.15,z_(x,0)+.005),(x,float(np.interp(x,X,W))-.15,z_(x,0)+.005),.03,.02,'umberbrick') for x in np.arange(-L/2+1,L/2-.6,.9)]
        for s in(-1,1): R=np.c_[X,s*(W-.10),sh+.02]; q,_=resample(R,3. if lite else 1.5); [beam(g,p,p+UP*1.15,.10,.10,'brownrail') for p in q]; [[beam(g,a+UP*zz,b+UP*zz,.06,.08,'brownrail') for a,b in zip(q[:-1],q[1:])] for zz in((1.15,) if lite else (.35,.62,.88,1.15))]
        railing(g,[(-L/2+.1,-3.8,0),(-L/2+.1,-1.2,0)],1.15,'brownrail',1.3,(.35,.62,.88),.045,0 if lite else 1); railing(g,[(-L/2+.1,1.2,0),(-L/2+.1,3.8,0)],1.15,'brownrail',1.3,(.35,.62,.88),.045,0 if lite else 1)
        # mast and sails
        M0=A_([-3.2,0,0]); M1=A_([-4.6,0,15.2]); wh='cleanwhite'; c4=[(-.62,-.45),(.62,-.45),(.62,.45),(-.62,.45)]; at=lambda k,t:M0+(M1-M0)*t+A_([c4[k][0],c4[k][1],0])*(1-.55*t)
        [tube(g,[at(k,0),at(k,1.03)],.09,wh,5 if lite else 8) for k in range(4)]; N=7 if lite else 15
        for i in range(N): t0,t1=i/N,(i+1)/N; [tube(g,[at(k,t0),at((k+1)%4,t0)],.05,wh,4,cap=False) for k in range(4)]; lite or [tube(g,[at(k,t0),at((k+1)%4,t1)],.035,wh,3,cap=False) for k in range(4)]
        def sail(a,b,c,bow,k=5 if lite else 11):
            """cloth between a high corner a and two low ones, drawn in along its free edges"""
            a,b,c=A_(a),A_(b),A_(c); P=[]
            for i in range(k+1):
                t=i/k; l=a+(b-a)*t; r=a+(c-a)*t; row=[]
                for j in range(k+1): v=j/k; p=l+(r-l)*v; p=p+A_(bow)*np.sin(np.pi*t)*(1-.55*np.sin(np.pi*v)); p[2]-=1.25*np.sin(np.pi*min(1,t*1.02))*(.45+.55*np.sin(np.pi*v)); p[2]+=.55*np.sin(np.pi*v)*t; row.append(p)
                P.append(row)
            P=A_(P); grid(g,P,I['cleanwhite'],smooth=True,rnd=.8)
        hi=at(1,.97); hl=at(0,.97); E1=[(4.6,-3.6,2.9),(4.6,3.6,2.9)]; E2=[(-9.4,3.3,2.7),(-9.4,-3.3,2.7)]; Ew=[(-2.4,-4.2,2.5),(-2.4,4.2,2.5)]
        sail(hi,E1[0],E1[1],(-.9,0,0)); sail(hl,E2[0],E2[1],(.7,0,0)); sail(at(1,.9),Ew[0],E1[0],(0,.5,0)); sail(at(2,.9),E1[1],Ew[1],(0,-.5,0)); sail(at(0,.9),E2[1],Ew[0],(0,.5,0)); sail(at(3,.9),Ew[1],E2[0],(0,-.5,0))
        for p in(*E1,*E2,*Ew): tube(g,[(p[0]*1.0,p[1],0),(p[0],p[1],p[2]+.35)],.10,wh,6 if lite else 9); d=unit(A_([p[0]+3.2,p[1],0])); rod(g,(p[0],p[1],p[2]+.3),(p[0]+d[0]*1.4,np.clip(p[1]+d[1]*1.4,-4.5,4.5),.05),.02,'zincsteel',3)
        for x,a in((1.5,0),(-7.,0)): bx(g,(x,0,.45),(2.6,.5,.10),'agedwood'); [bx(g,(x+e*.9,0,.2),(.12,.44,.42),'postdark') for e in(-1,1)]
        for x in(-L*.34,-L*.1,L*.12): [beam(g,(x,s*2.2,-h-2.5),(x,s*2.6,-h*.72),.4,.4,'brownsteel') for s in(-1,1)]
    F,N=both(make); return F,N,[pt('sailmast',-4.,-1.,13.),pt('shiphull',8.,-4.2,-1.5)]
def signtower(text='초양도휴게소',h=17.5):
    """pale stone tower with a dark strip of letters down its front"""
    def make(S,g,lite):
        body(g,rect(-2.4,-1.9,2.4,1.9),-.5,1.0,'granite','granite'); body(g,rect(-1.55,-1.15,1.55,1.15),1.0,h,'palegranite','palegranite'); body(g,rect(-1.9,-1.45,1.9,1.45),h-2.9,h-2.3,'palegranite','palegranite',under='palegranite'); body(g,rect(-1.75,-1.3,1.75,1.3),h,h+.8,'palegranite','slate',under='palegranite')
        for V in(E4,T((0,0,0),rz=np.pi)):
            pane(g,V,-.72,.72,2.2,h-3.6,'plazastone',-1.17); [word(g,V,c,0,h-5.0-i*1.85,1.15,'tubeblue',.15,.05,y=-1.19) for i,c in enumerate(text)]; turned(g,(V@[0,-1.16,h-1.2,1])[:3],[(.001,.06),(.75,.06),(.75,0)],'tubeblue',16,V[:3,:3]@[0,-1.,0],smooth=False)
            lite or [pane(g,V,-1.55,1.55,z-.02,z+.02,'seamgrey',-1.158) for z in np.arange(2.2,h-3,1.25)]
    F,N=both(make); return F,N,[pt('signtower',0,-1.3,9.)]
def lacefence(lines,ground=None,h=1.5,every=2.5):
    """fence of pierced metal sheets in bright green between white posts, following the ground"""
    from cape import write
    def make(S,g,lite):
        gz=(lambda p:0.) if ground is None else look_(ground); r=np.random.default_rng(2)
        def panel(m):
            w=every-.2; bx(m,(0,0,.72),(w,.05,1.0),'limepaint'); [bx(m,(0,0,z),(w+.1,.07,.06),'cleanwhite') for z in(.18,1.28)]
            if lite: return
            for s in(-1,1):   # cut-out shapes: waves below, a bridge and birds above
                V=T((0,0,0),rz=0 if s<0 else np.pi); t=np.linspace(-w/2+.08,w/2-.08,13); z=.42+.07*np.sin(t*7); m.add((np.r_[np.c_[t,np.full(13,-.028),z-.07],np.c_[t,np.full(13,-.028),z+.05]])@V[:3,:3].T,[[i,i+1,14+i,13+i] for i in range(12)],None,I['postgreen'],.35); a=np.linspace(0,np.pi,9); m.add(np.r_[np.c_[np.cos(a)*.52,np.full(9,-.028),.60+np.sin(a)*.42],np.c_[np.cos(a)*.44,np.full(9,-.028),.60+np.sin(a)*.34]]@V[:3,:3].T,[[9+i,10+i,1+i,i][::-1] for i in range(8)],None,I['postgreen'],.35); [pane(m,V,x-.02,x+.02,.60,.60+.38*max(.05,1-(x/.5)**2)**.5,'postgreen',-.027,.35) for x in(-.3,-.15,0,.15,.3)]; [pane(m,V,x-.10,x+.10,z_,z_+.035,'postgreen',-.027,.35) for x,z_ in((.8,1.05),(.62,.92),(-.8,1.0))]
        lib(S,'lacepanel',panel); K=[]
        for q in lines:
            p,_=resample(np.c_[A_(q)[:,:2],np.zeros(len(q))],every); z=[gz(v[:2]) for v in p]
            for i in range(len(p)): bx(g,(p[i][0],p[i][1],z[i]+.72),(.10,.10,h+.1),'cleanwhite')
            for i in range(len(p)-1): a=np.arctan2(*(p[i+1]-p[i])[:2][::-1]); K.append(T(((p[i][0]+p[i+1][0])/2,(p[i][1]+p[i+1][1])/2,(z[i]+z[i+1])/2),rz=a))
        S.put('lacepanel',K)
    F,N=both(make); return F,N,[]
def look_(ground):
    """height of a piece of drawn ground: x0, y0, step, rows"""
    x0,y0,st,Z=ground; Z=A_(Z)
    def f(p):
        u,v=np.clip((p[0]-x0)/st,0,Z.shape[0]-1.001),np.clip((p[1]-y0)/st,0,Z.shape[1]-1.001); i,j=int(u),int(v); a,b=u-i,v-j; return float(Z[i,j]*(1-a)*(1-b)+Z[i+1,j]*a*(1-b)+Z[i,j+1]*(1-a)*b+Z[i+1,j+1]*a*b)
    return f
def rockery(at,mat='stone',seed=3):
    """blocks of quarried stone stacked as a bank. at: [x, y, z, size, flatness]"""
    from seafront import rockarmour
    return rockarmour(at,(mat,),seed)
def yardwall(line,top,foot,t=.6,rail=True):
    """plain cast wall along a line with a rail on it. foot: one depth for each point"""
    def make(S,g,lite):
        P=A_(line); f=A_(foot); N=sides_(np.c_[P,0*f])[:,:2]; n=len(P); s=np.r_[0,np.cumsum(np.hypot(*np.diff(P,axis=0).T))]
        for i in range(n-1): a,b=P[i],P[i+1]; side(g,a,b,(f[i],f[i+1]),top,'fairface',s[i]); side(g,b+N[i+1]*t,a+N[i]*t,(f[i+1],f[i]),top,'concrete'); quad(g,[(*a,top),(*b,top),(*(b+N[i+1]*t),top),(*(a+N[i]*t),top)],'concrete'); u=(b-a)/np.linalg.norm(b-a); lite or [quad(g,[(*(a+u*v-N[i]*.01-u*.02),np.interp(s[i]+v,s,f)),(*(a+u*v-N[i]*.01+u*.02),np.interp(s[i]+v,s,f)),(*(a+u*v-N[i]*.01+u*.02),top),(*(a+u*v-N[i]*.01-u*.02),top)],'seamgrey') for v in np.arange(3.,np.linalg.norm(b-a),6.)]
        rail and railing(g,[(*(p+m*t*.5),top) for p,m in zip(P,N)],1.1,'zincsteel',2.,(.3,.55,.8),.024,0 if lite else 1)
    F,N=both(make); return F,N,[]
# ---------------------------------------------------------------- the shore
def pylonpad(w=11.,l=13.5,top=4.,wall=1.5,low=-3.):
    """footing of a pylon in the sea: a hollow square of cast concrete with a bed of sand inside"""
    def make(S,g,lite):
        o=rect(-w,-l,w,l); i=rect(-w+2.7,-l+2.9,w-2.7,l-2.9); q=ccw(o); h=ccw(i)[::-1]; [side(g,q[k],q[(k+1)%4],low,top,'fairface') for k in range(4)]; [side(g,h[k],h[(k+1)%4],top-wall,top,'concrete') for k in range(4)]; lid(g,o,top,'concrete',[i]); lid(g,i,top-wall,'farsand')
        r=np.random.default_rng(5); [bx(g,(r.uniform(-w+3.2,w-3.2),r.uniform(-l+3.4,l-3.4),top-wall+.05),(.5,.4,.2),'sprig') for _ in range(0 if lite else 26)]
        for x,y in((-9.6,-9.),(9.6,-9.),(9.6,9.),(-9.6,9.)): lathe(g,[(1.25,top-.05),(1.25,top+.35)],10 if lite else 20,I['concrete'],c=(x,y,0),smooth=False)
    F,N=both(make); return F,N,[]
def seastage(ring,stage,top=3.25,low=-3.):
    """paved deck on piles over the water with a low brown stage in the middle and white rails on its sea sides. ring: outline, stage: outline of the stage, both level"""
    def make(S,g,lite):
        from shapely.geometry import Polygon,Point
        q=ccw(ring); body(g,q,top-.75,top-.05,'concrete',None,under='concrete'); lid(g,q,top,'whitewalk'); n=len(q); A=Polygon(q); x0,y0,x1,y1=A.bounds; c=A_(stage).mean(0); u=A_(stage)[1]-A_(stage)[0]; a=float(np.arctan2(u[1],u[0])); R=T((c[0],c[1],0),rz=a)
        for k in range(n): a_,b_=q[k],q[(k+1)%n]; side(g,a_,b_,top-.06,top,'cleanwhite'); 
        r=np.random.default_rng(3); L=40
        if not lite:
            for i in np.arange(-L,L,2.1):
                for j in np.arange(-L,L,2.1):
                    p=(R@[i+(.5 if int(round(j/2.1))%2 else -.5)*1.0,j,0,1])[:2]
                    if A.buffer(-.6).contains(Point(p)) and not Polygon(stage).buffer(.5).contains(Point(p)): bx(g,(0,0,0),(.42,.42,.02),'palegranite' if r.random()<.35 else 'rosestone' if r.random()<.5 else 'darkgranite',T((p[0],p[1],top+.008),rz=a))
        for x in np.arange(x0+2,x1,7. if lite else 4.6):
            for y in np.arange(y0+2,y1,7. if lite else 4.6):
                if A.buffer(-1.).contains(Point(x,y)): lathe(g,[(.28,low),(.28,top-.7)],5 if lite else 9,I['concrete'],c=(x,y,0),cap=False)
        body(g,stage,top,top+.55,'brownsteel','decking')
    F,N=both(make); return F,N,[pt('seastage',*A_(stage).mean(0),top+.6)]
def railrun(lines,h=1.1,mat='cleanwhite',every=1.9,bars=(.3,.55,.8)):
    """rails along lines of x, y, z"""
    def make(S,g,lite): [railing(g,q,h,mat,every*(2 if lite else 1),bars,.028,0 if lite else 1) for q in lines]
    F,N=both(make); return F,N,[]
def floatdock(L=26.,w=5.,walk=12.):
    """landing stage that floats: a low deck with a small green-roofed shelter and a sloping gangway to the quay. z=0 the water, x along the stage, the quay behind"""
    def make(S,g,lite):
        body(g,rect(-L/2,-w/2,L/2,w/2),-.4,.75,'sheetgrey','greydeck'); [beam(g,(-L/2,s*w/2,.55),(L/2,s*w/2,.55),.22,.35,'blackmetal') for s in(-1,1)]; [lathe(g,[(.22,-2.),(.22,3.2)],8,I['rustiron'],c=(s*(L/2-1.),w/2+.1,0)) for s in(-1,1)]
        for x in(-3.4,3.4): [rod(g,(x,y,.75),(x,y,3.2),.06,'cleanwhite',6) for y in(-1.4,1.4)]
        m=M(); extrude(m,A_([(-2.0,3.1),(2.0,3.1),(0,4.1)]),8.2,I['postgreen'],rnd=.6); g.merge(m,T((0,0,0),rz=np.pi/2)); railing(g,[(-L/2+.3,w/2-.2,.75),(-3.,w/2-.2,.75)],1.05,'cleanwhite',1.6,(.5,),.03,0 if lite else 1); railing(g,[(3.,w/2-.2,.75),(L/2-.3,w/2-.2,.75)],1.05,'cleanwhite',1.6,(.5,),.03,0 if lite else 1)
        a,b=(0,w/2,.8),(0,w/2+walk,3.); beam(g,a,b,1.9,.18,'greydeck'); [railing(g,[(s*.9,*a[1:]),(s*.9,*b[1:])],1.05,'cleanwhite',1.4,(.5,),.03,0 if lite else 1) for s in(-1,1)]
        m=M(); q=A_([(-4.2,-.2),(4.4,-.2),(5.6,1.5),(-4.4,1.3)]); extrude(m,q,2.5,I['cleanwhite'],rnd=.7); bx(m,(-.6,0,1.9),(3.6,1.8,1.3),'cleanwhite'); [pane(m,V,-2.2,1.0,1.75,2.3,'smokeglass',-.92) for V in(E4,)]; bx(m,(-.6,0,2.6),(4.,2.1,.12),'tubeblue'); g.merge(m,T((3.,-w/2-1.7,0)))
    F,N=both(make); return F,N,[]
for k,v in dict(a=[[(.12,.62),(.35,.72),(.68,.70),(.84,.52),(.84,0)],[(.84,.34),(.45,.40),(.14,.28),(.16,.06),(.42,0),(.84,.16)]],c=[[(.90,.58),(.62,.72),(.30,.68),(.08,.44),(.10,.20),(.34,.0),(.64,.0),(.90,.14)]],h=[[(.12,1),(.12,0)],[(.12,.48),(.38,.70),(.68,.68),(.84,.48),(.84,0)]],e=[[(.10,.38),(.88,.38),(.84,.58),(.62,.72),(.34,.70),(.10,.46),(.12,.18),(.36,.0),(.66,.0),(.88,.12)]],n=[[(.14,.70),(.14,0)],[(.14,.46),(.40,.70),(.68,.68),(.84,.48),(.84,0)]],o=[[(.5+.42*np.cos(a),.36+.36*np.sin(a)) for a in np.linspace(0,2*np.pi,13)]],V=[[(.04,1),(.5,0),(.96,1)]],D=[[(.10,1),(.10,0),(.55,0),(.92,.28),(.92,.72),(.55,1),(.10,1)]],B=[[(.10,0),(.10,1),(.60,1),(.84,.78),(.60,.53),(.10,.53)],[(.60,.53),(.92,.28),(.66,0),(.10,0)]]).items(): LATIN.setdefault(k,v)
def hip(g,q,z,rise_,over,mat,lite,every=.9,fascia='ivorypaint',t=.22):
    """hipped roof over four corners: the ridge runs along the longer way"""
    q=ccw(q); c=q.mean(0); a=np.linalg.norm(q[1]-q[0]); b=np.linalg.norm(q[2]-q[1]); q=q if a>=b else np.roll(q,-1,0); a,b=max(a,b),min(a,b); u=(q[1]-q[0])/a; v=A_([-u[1],u[0]]); A,B=a/2+over,b/2+over; W=frame((*c,0),(*u,0),(*v,0),(0,0,1)); m=M(); e=[(-A,-B,z),(A,-B,z),(A,B,z),(-A,B,z)]; r0,r1=(-(A-B),0,z+rise_),(A-B,0,z+rise_)
    for f in([e[0],e[1],r1,r0],[e[2],e[3],r0,r1]): m.add(A_(f),[[0,1,2,3]],None,I[mat],.5)
    for f in([e[1],e[2],r1],[e[3],e[0],r0]): m.add(A_(f),[[0,1,2]],None,I[mat],.45)
    for i in range(4): p,n_=e[i],e[(i+1)%4]; m.add(A_([(p[0],p[1],z-t),(n_[0],n_[1],z-t),n_,p]),[[0,1,2,3]],None,I[fascia],.5)
    m.add(A_([(x,y,z-t) for x,y,_ in e]),[[3,2,1,0]],None,I[fascia],.4); [beam(m,a_,b_,.26,.16,mat,.35) for a_,b_ in((e[0],r0),(e[3],r0),(e[1],r1),(e[2],r1),(r0,r1))]
    g.merge(m,W); return W,A,B
def artmuseum(w=34.8,d=21.4):
    """gallery of three floors by the harbour: red hipped roofs on two wings with bands of pale green windows, and a stone middle bay with an arched window under its own gable, dark strips with tall banners on both sides of it"""
    def make(S,g,lite):
        h=11.4; wl='ivorypaint'; gl='mintglass'; x0,x1=-w/2,w/2; c0,c1=-3.9,3.5
        for a,b in((x0,c0-2.9),(c1+3.1,x1)):
            body(g,rect(a,-d/2,b,d/2),0,h,wl,None)
            for V,l in((T((0,-d/2,0)),(a,b)),(wall_((b,d/2),(a,d/2)),(0,b-a)),(wall_((a,d/2),(a,-d/2)),(0,d)),(wall_((b,-d/2),(b,d/2)),(0,d))):
                n=max(2,int((l[1]-l[0])/1.15)); [glassband(g,V,l[0]+.25,l[1]-.25,z0,z1,lite,n,((z0+z1)/2,),gl,'cleanwhite') for z0,z1 in((4.9,7.0),(8.3,10.5))]; glassband(g,V,l[0]+.3,l[1]-.3,.2,3.0,lite,max(2,n//2),(),'smokeglass','zincsteel'); pane(g,V,l[0],l[1],3.2,4.3,'tubeblue' if a<0 else 'deepglass',-.05)
        for a,b in((x0-.3,c0-1.0),(c1+1.0,x1+.3)): hip(g,rect(a,-d/2,b,d/2),h+.15,3.9,.7,'redroof',lite)
        for a,b,s in((c0-2.9,c0,-1),(c1,c1+3.1,1)): body(g,rect(a,-d/2+.5,b,d/2),0,h,'slatepanel','concrete'); m=(a+b)/2; bx(g,(m,-d/2+.30,6.9),(1.5 if s<0 else 2.7,.08,8.2),'cleanwhite' if s<0 else 'unitpurple'); s<0 and [word(g,E4,k,m,9.9-i*1.06,.86,'tubeblue',.15,.03,y=-d/2+.24) for i,k in enumerate('사천시립미술관')]; s>0 and [pane(g,E4,m-1.3,m+1.3,a_,b_,k,-d/2+.24) for a_,b_,k in((9.3,10.9,'cleanwhite'),(6.2,8.6,'resortpool'),(3.0,4.4,'rosepaint'))]
        F=-d/2-1.6; body(g,rect(c0,F,c1,d/2),0,12.9,'stonepanel',None); V=T((0,F,0)); [glassband(g,V,c0+1.3,c1-1.3,a,b,lite,5,((a+b)/2,),'greenglass','ivorypaint') for a,b in((4.9,7.2),(8.0,10.6))]; glassband(g,V,c0+.8,c1-.8,.1,3.0,lite,4,(2.3,),'smokeglass','blackmetal'); bx(g,((c0+c1)/2,F-.1,3.7),(c1-c0,.22,.9),'darkgranite'); word(g,V,'사천시립미술관',(c0+c1)/2,3.45,.42,'cleanwhite',.15,.04,y=-.24)
        xm=(c0+c1)/2; a=np.linspace(0,np.pi,7 if lite else 15); P=np.c_[xm+np.cos(a)*1.55,np.full(len(a),F-.04),11.35+np.sin(a)*1.5]; g.add(np.r_[P,[(xm,F-.04,11.35)]],[[i,i+1,len(a)] for i in range(len(a)-1)],None,I['greenglass'],.5); lite or [beam(g,p,q,.14,.12,'ivorypaint') for p,q in zip(P[:-1],P[1:])]; lite or [beam(g,(xm,F-.06,11.35),P[i],.05,.05,'ivorypaint') for i in(3,7,11)]
        zr=15.9; e=.75; ov=(c0-e,c1+e); 
        for s in(-1,1): xe=ov[0] if s<0 else ov[1]; quad(g,[(xe,F-e,12.6),(xe,d/2,12.6),(xm,d/2,zr),(xm,F-e,zr)],'redroof'); beam(g,(xe,F-e,12.55),(xm,F-e,zr-.05),.12,.34,'ivorypaint'); beam(g,(xe,F-e,12.5),(xe,d/2,12.5),.14,.22,'ivorypaint')
        g.add(A_([(c0,F,12.9),(c1,F,12.9),(xm,F,zr-.25)]),[[0,1,2]],None,I['stonepanel'],.5); g.add(A_([(c1,d/2,12.9),(c0,d/2,12.9),(xm,d/2,zr-.25)]),[[0,1,2]],None,I['stonepanel'],.5)
    F,N=both(make); return F,N,[]
def orangeroof():
    """low pavilion by the car park under a wide orange roof with two dark skylights, a second small roof over its porch"""
    def make(S,g,lite):
        q=[(-10.,-5.5),(-6.5,-7.6),(6.5,-7.6),(10.,-5.5),(10.,7.),(-10.,7.)]; body(g,q,0,3.4,'beigepaint',None); V=T((0,-7.6,0)); [glassband(g,V,x,x+1.9,.9,2.6,lite,2,(),'smokeglass','ivorypaint') for x in(-5.9,-2.6,.8,4.)]
        W,A,B=hip(g,rect(-10.,-6.,10.,7.),3.6,3.1,1.5,'ringorange',lite,fascia='cleanwhite'); m=M()
        for s in(-1,1): z=lambda y:3.6+3.1*(B-abs(y))/B+.08; m.add(A_([(s*2.0-1.,-B*.62,z(B*.62)),(s*2.0+1.,-B*.62,z(B*.62)),(s*2.0+1.,-B*.22,z(B*.22)),(s*2.0-1.,-B*.22,z(B*.22))]),[[0,1,2,3]],None,I['bayglass'],.5)
        g.merge(m,W); quad(g,[(-6.5,-10.4,2.6),(6.5,-10.4,2.6),(5.6,-7.4,3.5),(-5.6,-7.4,3.5)],'ringorange'); beam(g,(-6.5,-10.4,2.55),(6.5,-10.4,2.55),.1,.25,'cleanwhite'); [rod(g,(x,-10.1,0),(x,-10.1,2.5),.09,'cleanwhite',6) for x in(-6.,-2.,2.,6.)]
    F,N=both(make); return F,N,[]
def cafeblock(w=30.,d=11.4):
    """three floors of dark glass in a white frame: the parapet climbs at the left corner and a white box stands on the roof at the right"""
    def make(S,g,lite):
        h=10.4; wh='cleanwall'; body(g,rect(-w/2,-d/2,w/2,d/2),0,h,'millsteel','ivorypaint',rnd=.2)
        for V,l in((T((0,-d/2,0)),(-w/2,w/2)),(wall_((-w/2,d/2),(-w/2,-d/2)),(0,d)),(wall_((w/2,d/2),(-w/2,d/2)),(0,w))): n=int((l[1]-l[0])/1.5); [glassband(g,V,l[0],l[1],a,b,lite,n,((a+b)/2,),'smokeglass','blackmetal') for a,b in((.1,3.2),(3.9,6.5),(7.0,9.2))]
        body(g,rect(w/2-.05,-d/2-.1,w/2+.5,d/2),0,h,'fairface','concrete'); [pane(g,wall_((w/2+.5,-d/2),(w/2+.5,d/2)),x,x+1.3,z,z+1.7,'smokeglass',-.03) for x in(2.,5.,8.) for z in(4.4,7.4)]
        quad(g,[(-w/2-.3,-d/2-.35,9.2),(w/2+.5,-d/2-.35,9.2),(w/2+.5,-d/2-.35,h+.9),(-w/2-.3,-d/2-.35,h+1.1)],wh); bx(g,(0,-d/2-.30,6.75),(w+.8,.5,.5),wh); bx(g,(w/2+.2,-d/2-.1,3.3),(.7,.7,6.9),wh); g.add(A_([(-w/2-.3,-d/2-.35,h+1.),(-w/2+7.5,-d/2-.35,h+1.),(-w/2+7.5,-d/2-.35,h+2.1),(-w/2-.3,-d/2-.35,h+3.9)]),[[0,1,2,3]],None,I[wh],.6)
        g.add(A_([(-w/2-.3,d/2,9.2),(-w/2-.3,-d/2-.35,9.2),(-w/2-.3,-d/2-.35,h+3.9),(-w/2-.3,d/2,h+2.)]),[[0,1,2,3]],None,I[wh],.55); body(g,rect(w/2-10.,-d/2+.6,w/2+.3,d/2),h,h+4.4,wh,'ivorypaint'); pane(g,T((0,-d/2+.6,0)),w/2-5.4,w/2-2.2,h+.3,h+2.,'smokeglass',-.03); body(g,rect(w/2-13.,-d/2+4.,w/2-10.,d/2),h,h+3.2,'fairface','concrete'); railing(g,[(-w/2+7.5,-d/2+.1,h+.3),(w/2-10.,-d/2+.1,h+.3)],1.,'zincsteel',1.6,(.5,),.025,0 if lite else 1)
        if not lite: r=np.random.default_rng(3); [(lathe(g,[(.03,h),(.03,h+2.2)],5,I['zincsteel'],c=(x,y,0)),lathe(g,[(1.3,h+1.9),(.03,h+2.35)],8,I['cleanwhite'],c=(x,y,0),smooth=False)) for x,y in((-4.,-1.),(-8.5,1.5),(-1.,2.))]
    F,N=both(make); return F,N,[]
def glasshouses(items,seed=3):
    """plain blocks with bands of glass. items: [outline, foot, floors, height of a floor, wall, glass, roof, height of the parapet, share of glass, blue ends]"""
    def make(S,g,lite):
        r=np.random.default_rng(seed)
        for q,z0,nf,fh,wall,glass,roof,par,share,ends in items:
            q=ccw(q); n=len(q); h=z0+nf*fh; body(g,q,z0-1.5,h+par,wall,None); lid(g,q,h+.05,roof)
            i=ccw(np.array(__import__('shapely.geometry',fromlist=['Polygon']).Polygon(q).buffer(-.28,join_style=2).exterior.coords)[:-1]); lid(g,q,h+par,wall,[i]); [side(g,a,b,h,h+par,wall) for a,b in zip(i[::-1],np.roll(i[::-1],-1,0))]
            for a,b in zip(q,np.roll(q,-1,0)):
                L=float(np.linalg.norm(b-a)); W=wall_(a,b)
                if L<2.5: continue
                for k in range(nf): za=z0+k*fh+(.15 if k==0 else fh*(1-share)*.6); zb=z0+(k+1)*fh-fh*(1-share)*.4; glassband(g,W,.35,L-.35,za,zb,lite,max(1,int(L/1.6)),((za+zb)/2,) if fh>3.2 else (),glass,'cleanwhite' if r.random()<.5 else 'zincsteel')
            if ends: c=q.mean(0); k=int(np.argmax([np.linalg.norm(b-a) for a,b in zip(q,np.roll(q,-1,0))])); a,b=q[k],q[(k+1)%n]; u=(b-a)/np.linalg.norm(b-a); v=A_([-u[1],u[0]]); s=(q-a)@u; t=(q-a)@v; [body(g,[tuple(a+u*x+v*y) for x,y in rect(x0,t.min()-.4,x1,t.max()+.4)],h+par,h+par+.35,'skypaint','skypaint',under='cleanwhite') for x0,x1 in((-.4,np.linalg.norm(b-a)*.17),(np.linalg.norm(b-a)*.78,np.linalg.norm(b-a)+.4))]
            A=__import__('shapely.geometry',fromlist=['Polygon']).Polygon(q); c=A.representative_point().coords[0]; A.area>90 and (bx(g,(c[0],c[1],h+1.3),(3.6,3.0,2.5),wall),[bx(g,(c[0]+3.4+j*1.2,c[1],h+.7),(1.,.9,1.3),'sheetgrey') for j in range(2) if not lite])
    F,N=both(make); return F,N,[]
def terraceshop(w=24.,d=12.):
    """restaurant on the slope: a plain ground floor, a tall glazed hall on top of it with thin white mullions, a terrace with orange parasols on its roof and a set-back floor with a green roof. A low brick wing runs off to the right"""
    def make(S,g,lite):
        a,b,c=4.,10.8,15.2; x0,x1=-w/2,w/2; body(g,rect(x0+2.4,-d/2+1.5,x1,d/2),-.5,a,'precast',None); [glassband(g,T((0,-d/2+1.5,0)),x,x+2.6,1.0,2.8,lite,2,(),'azureglass','cleanwhite') for x in(x0+4.,x0+8.6,x0+13.2)]; [bx(g,(x,-d/2+.3,a/2),(.45,.45,a),'cleanwhite') for x in(x0+.6,x1-.4)]
        q=rect(x0,-d/2,x1,d/2); body(g,q,a,b,'brickred','concrete',under='ivorypaint'); V=T((0,-d/2,0)); glassband(g,V,x0+1.,x1,a+.35,b-.5,lite,19,(a+1.3,),'azureglass','cleanwhite'); [glassband(g,wall_(p,r_),.2,4.2,a+.35,b-.5,lite,4,(a+1.3,),'azureglass','cleanwhite') for p,r_ in(((x1,-d/2),(x1,d/2)),)]; [bx(g,((x0+x1)/2,-d/2-.15,z),(w+.5,.5,.4),'cleanwhite') for z in(a+.1,b-.2)]
        bx(g,(x1-3.2,-d/2-.3,b-1.1),(5.6,.12,1.9),'yellow'); [bx(g,(x1-3.2+k*1.3,-d/2-.38,b-1.1),(.9,.05,1.1),'creampaint') for k in(-1.5,-.5,.5,1.5)]; railing(g,[(x0+.2,-d/2+.2,b),(x1-.2,-d/2+.2,b)],1.1,'zincsteel',1.5,(.5,),.025,0 if lite else 1)
        y=-d/2+5.; body(g,rect(x0+.6,y,x1-.6,d/2),b,c,'wallpale','mintpaint'); V=T((0,y,0)); [glassband(g,V,x,x+5.,b+.3,c-1.3,lite,4,(),'smokeglass','cleanwhite') for x in np.arange(x0+2.,x1-5.5,5.8)]; bx(g,(1.6,y-.08,c-.5),(6.,.14,.9),'skypaint'); bx(g,(1.6,y-.17,c-.5),(4.6,.04,.34),'cleanwhite'); [bx(g,(x0+5.+k*1.3,d/2-3.,c+.7),(1.1,1.,1.4),'sheetgrey') for k in range(4)]
        for k,x in enumerate(np.linspace(x0+2.,x1-2.,7)): ky='ringorange' if k<3 else 'tanstone'; lathe(g,[(.04,b),(.04,b+2.5)],5,I['zincsteel'],c=(x,-d/2+2.3,0)); lathe(g,[(1.65,b+2.1),(.04,b+2.75)],6 if lite else 8,I[ky],c=(x,-d/2+2.3,0),smooth=False); lite or lathe(g,[(.5,b+.72),(.5,b+.78)],9,I['cleanwhite'],c=(x,-d/2+2.3,0),smooth=False)
        # brick wing with its own terrace
        W=T((x1-.2,d/2-7.,0),rz=.42); m=M(); body(m,rect(0,0,17.,6.5),a-.3,a+6.,'brickred','concrete'); [glassband(m,E4,x,x+2.2,a+1.4,a+3.4,lite,2,(),'smokeglass','cleanwhite') for x in(1.2,4.6,9.6)]; pane(m,E4,3.,7.6,a+4.1,a+5.6,'skypaint',-.06); [lathe(m,[(.02,z),(.62,z)],8,I['cleanwhite'],c=(0,0,0),smooth=False) for z in()]; body(m,rect(1.,-6.,16.,0.),a-4.,a+.1,'fairface','ivorypaint'); railing(m,[(1.,0,a+.1),(1.,-5.9,a+.1),(16.,-5.9,a+.1),(16.,0,a+.1)],1.05,'cleanwhite',1.5,(.35,.7),.025,0 if lite else 1); [(lathe(m,[(.04,a),(.04,a+2.5)],5,I['zincsteel'],c=(x,-3.,0)),lathe(m,[(1.5,a+2.1),(.04,a+2.7)],8,I['postred'],c=(x,-3.,0),smooth=False)) for x in(4.,7.6,11.)]; g.merge(m,W)
        for x in(x0+4.,): bx(g,(x,-d/2-6.,1.1),(3.6,2.4,.1),'agedwood'); [bx(g,(x+e*1.6,-d/2-6.+f*1.,.55),(.14,.14,1.1),'agedwood') for e in(-1,1) for f in(-1,1)]; bx(g,(x,-d/2-6.,2.5),(4.,2.8,.12),'ivorypaint'); [bx(g,(x+e*1.7,-d/2-6.,1.8),(.12,.12,1.4),'agedwood') for e in(-1,1)]
    F,N=both(make); return F,N,[]
def citysign(k=1.):
    """blue letters of the town's name on a frame, with a looping orange line in place of one of them"""
    def make(S,g,lite):
        m=M()
        for c,x in zip('Sach',(-5.6,-3.9,-2.3,-.6)): word(m,E4,c,x,.5,2.0 if c!='S' else 2.0,'tubeblue',.20,.28,1.,.82)
        word(m,E4,'e',1.05,.5,2.0,'tubeblue',.20,.28,1.,.82); word(m,E4,'n',5.0,.5,2.0,'tubeblue',.20,.28,1.,.82); t=np.linspace(0,1,9 if lite else 26); P=np.c_[3.0+1.35*np.sin(t*2*np.pi)*(1-.25*t),np.full(len(t),-.05),1.5-1.15*np.cos(t*2*np.pi)+.5*t]; tube(m,P,.16,'ringorange',6); tube(m,[(3.0,-.05,2.9),(1.6,-.05,4.0),(.4,-.05,3.3),(-.6,-.05,3.9),(1.1,-.05,4.5),(2.6,-.05,4.3)],.13,'ringorange',6)
        for x in(-5.8,-3.,-.2,2.6,5.6): beam(m,(x,.35,-.6),(x,.35,2.6),.10,.10,'zincsteel'); beam(m,(x,.35,2.4),(x,1.8,-.4),.08,.08,'zincsteel')
        [beam(m,(-6.5,.35,z),(6.3,.35,z),.08,.08,'zincsteel') for z in(.6,1.9)]; g.merge(m,T((0,0,0),s=(k,k,k)))
    F,N=both(make); return F,N,[]
def brickbank(line,top,foot,gems=9,seed=4):
    """curved retaining wall of grey block with diamonds of red brick set in it and a red brick coping. top, foot: one height for each point"""
    def make(S,g,lite):
        P=A_(line); tp,f=A_(top),A_(foot); s=np.r_[0,np.cumsum(np.hypot(*np.diff(P,axis=0).T))]; n=len(P); N=sides_(np.c_[P,tp])[:,:2]; at=lambda v:(A_([np.interp(v,s,P[:,0]),np.interp(v,s,P[:,1])]),A_([np.interp(v,s,N[:,0]),np.interp(v,s,N[:,1])]),float(np.interp(v,s,f)),float(np.interp(v,s,tp)))
        for i in range(n-1): side(g,P[i],P[i+1],(f[i]-1.5,f[i+1]-1.5),(tp[i],tp[i+1]),'greybrick',s[i]); beam(g,(*(P[i]+N[i]*.2),tp[i]+.12),(*(P[i+1]+N[i+1]*.2),tp[i+1]+.12),.55,.28,'brickred')
        for k in range(gems):
            v=s[-1]*(k+.6)/gems; c,m_,lo,hi=at(v); h=hi-lo
            if h<2.2: continue
            z=lo+h*(.36 if k%2 else .66); u=A_([m_[1],-m_[0]]); r=.62 if h>3 else .45
            for r_,mt,o in((r,'brickred',.03),(r*.52,'greybrick',.05)): g.add(A_([(*(c-m_*o+u*a*r_),z+b*r_) for a,b in((-1,0),(0,-1),(1,0),(0,1))]),[[0,1,2,3]],None,I[mt],.5)
    F,N=both(make); return F,N,[]
def bluewalk(path,w=3.,piers=(),foot=0.,text=''):
    """footbridge with a blue floor between tall thin rails on a plain steel beam. path: [x, y, z], piers: [x, y]"""
    def make(S,g,lite):
        P,_=resample(path,12. if lite else 3.); sweepbox(g,P,-w/2,w/2,-.14,0,'skypaint',top='skypaint'); sweepbox(g,P,-w/2+.5,w/2-.5,-.75,-.13,'cleanwhite'); Q=A_(path)
        for e in(-1,1): R=offs(P,e*(w/2-.05)); [sweepbox(g,R,-.03,.03,z-.03,z+.03,'skypaint') for z in((1.4,) if lite else (.15,.5,.85,1.4))]; [beam(g,p,p+UP*1.4,.06,.06,'cleanwhite') for p in resample(R,6. if lite else 1.5)[0]]
        for x,y in piers: z=float(Q[np.argmin(np.hypot(Q[:,0]-x,Q[:,1]-y)),2]); R,_=resample(Q,1.); z=float(R[np.argmin(np.hypot(R[:,0]-x,R[:,1]-y)),2]); lathe(g,[(.35,foot),(.35,z-.7)],7 if lite else 12,I['cleanwhite'],c=(x,y,0),cap=False)
    F,N=both(make); return F,N,[]
def whitestone(h=9.):
    """white memorial stone with slanting top on a round paved place"""
    def make(S,g,lite):
        lathe(g,[(9.,-.3),(9.,.12)],16 if lite else 40,I['whitewalk'],smooth=False); body(g,rect(-1.8,-1.4,1.8,1.4),.1,.9,'palegranite','palegranite'); q=[(-1.05,-.5),(1.05,-.5),(1.05,.5),(-1.05,.5)]; body(g,q,.9,lambda x,y:h+.55*x,'palegranite','palegranite'); pane(g,E4,-.45,.45,2.4,h-1.6,'plazastone',-.52); lite or [pane(g,E4,-.28,.28,z,z+.34,'darkgranite',-.53) for z in np.arange(2.8,h-2.2,.52)]
        for x in(-3.2,0.,3.2): [rod(g,(4.5+x*.9,y,0),(4.5+x*.9,y,2.7),.08,'agedwood',6) for y in(3.4,6.4)]
        bx(g,(4.5,4.9,2.8),(7.4,4.2,.16),'agedwood'); lite or [bx(g,(4.5+x,4.9,3.0),(.08,4.4,.14),'agedwood') for x in np.arange(-3.5,3.6,.6)]; [bx(g,(4.5+x,4.9,.45),(2.,.5,.1),'agedwood') for x in(-2.,2.)]
    F,N=both(make); return F,N,[]
def yards(items):
    """level ground made by hand: paved tops with upright sides. items: [outline, top, foot, paving, side]"""
    def make(S,g,lite):
        for q,top,low,m,s in items: q=ccw(q); lid(g,q,top,m); n=len(q); [side(g,q[k],q[(k+1)%n],low,top,s) for k in range(n)]
    F,N=both(make); return F,N,[]
def slopewalk(path,w=2.2,foot=(),mat='brownsteel',steep=.24):
    """timber walk on posts with rails on both sides: boards where it is level, steps where it climbs. path: [x, y, z], foot: height of the ground under each point"""
    def make(S,g,lite):
        P=A_(path); f=A_(foot) if len(foot) else P[:,2]-1.
        for i in range(len(P)-1):
            a,b=P[i],P[i+1]; L=float(np.hypot(*(b-a)[:2])); u=(b-a)/L; n=A_([-u[1],u[0],0]); k=abs(u[2]); N=max(1,int(round(abs(b[2]-a[2])/.17)))
            if k>steep and not lite:
                up_,d=(a,(b-a)/N) if b[2]>a[2] else (b,(a-b)/N); dd=A_([*d[:2],0]); h=abs(d[2])
                for j in range(N): p=up_+d*j+UP*h; quad(g,[p-n*w/2,p+dd-n*w/2,p+dd+n*w/2,p+n*w/2],mat,rnd=.45+.12*(j%2)); q=p-UP*h; quad(g,[q-n*w/2,q+n*w/2,p+n*w/2,p-n*w/2],mat,rnd=.3)
                [beam(g,a+n*e*(w/2+.06),b+n*e*(w/2+.06),.12,.36,mat,.35) for e in(-1,1)]
            else: quad(g,[a-n*w/2,b-n*w/2,b+n*w/2,a+n*w/2],mat); [beam(g,a+n*e*(w/2)-UP*.15,b+n*e*(w/2)-UP*.15,.12,.28,mat,.35) for e in(-1,1)]
            for e in(-1,1):
                p,q=a+n*e*(w/2),b+n*e*(w/2); m=max(1,int(np.ceil(L/(5. if lite else 1.5)))); T_=[p+(q-p)*t for t in np.linspace(0,1,m+1)]; [beam(g,v,v+UP*1.12,.09,.09,mat) for v in T_]; [beam(g,p+UP*z,q+UP*z,.05,.07,mat) for z in((1.1,) if lite else (.35,.62,.88,1.12))]
                for t in np.linspace(0,1,max(2,int(L/3.2)+1)): v=p+(q-p)*t; lo=f[i]+(f[i+1]-f[i])*t-.4; v[2]-lo>.7 and beam(g,(v[0],v[1],lo),(v[0],v[1],v[2]-.1),.13,.13,mat,.4)
    F,N=both(make); return F,N,[]
def armour(at,under=(),mats=('slabrock','oldgranite','buffcrag','slabrock','crag','oldgranite'),seed=3):
    """quarried blocks laid tight on a slope, with the darker bed that shows between them. at: [x, y, z, size, flatness]; under: pairs of lines of equal length, upper and lower edge of the bed"""
    from seafront import rockarmour
    F,N,P=rockarmour(at,mats,seed)
    for S in(F,N):
        g=S.g('bed')
        for a,b in under: a,b=A_(a),A_(b); [quad(g,[a[k],a[k+1],b[k+1],b[k]],'greygravel') for k in range(len(a)-1)]
    return F,N,P
def roadpaint(rows):
    """paint on a road that lies on the ground. rows: [kind, points, width]: solid, twin, dash follow the line; zebra lays bars along it, width = length of a bar; ring is a circle round the first point, width = its radius. points: [x, y, z]"""
    def make(S,g,lite):
        for kind,path,w,*m in rows:
            P=A_(path); m=m[0] if m else 'cleanwhite'
            if kind=='ring':
                n=9 if lite else 25; a=np.linspace(0,2*np.pi,n); d=np.c_[np.cos(a),np.sin(a),0*a]; [quad(g,[P[0]+d[k]*(w-.16),P[0]+d[k]*w,P[0]+d[k+1]*w,P[0]+d[k+1]*(w-.16)],m) for k in range(n-1)]; continue
            s=np.r_[0,np.cumsum(np.hypot(*np.diff(P[:,:2],axis=0).T))]; at=lambda v:A_([np.interp(v,s,P[:,k]) for k in range(3)])
            def strip(a,b,o,h):
                c=np.r_[a,s[(s>a+.01)&(s<b-.01)],b]; q=[at(v) for v in c]; n=[]
                for k in range(len(c)): u=(q[min(k+1,len(q)-1)]-q[max(k-1,0)])[:2]; u/=max(np.hypot(*u),1e-6); n.append(A_([-u[1],u[0],0]))
                [quad(g,[q[k]+n[k]*(o-h),q[k+1]+n[k+1]*(o-h),q[k+1]+n[k+1]*(o+h),q[k]+n[k]*(o+h)],m) for k in range(len(c)-1)]
            if kind=='solid': strip(0,s[-1],0,w/2)
            elif kind=='twin': [strip(0,s[-1],o,w/2) for o in(-.16,.16)]
            elif kind=='dash': [strip(v,min(v+3.,s[-1]),0,w/2) for v in np.arange(0,s[-1]-1,8.)]
            elif kind=='zebra': [strip(v,min(v+.45,s[-1]),0,w/2) for v in np.arange(0,s[-1]-.2,.95)]
    F,N=both(make); return F,N,[]
MAKE=dict(liftpylon=liftpylon,sealine=sealine,shorestation=shorestation,islestation=islestation,oceanhall=oceanhall,darkhall=darkhall,raisedroad=raisedroad,straitbridge=straitbridge,archroad=redarch,archwalk=archwalk,giantwheel=giantwheel,shipdeck=shipdeck,signtower=signtower,lacefence=lacefence,rockery=rockery,castwall=yardwall,pylonpad=pylonpad,seastage=seastage,railrun=railrun,floatdock=floatdock,artmuseum=artmuseum,orangeroof=orangeroof,harbourcafe=cafeblock,glasshouses=glasshouses,terraceshop=terraceshop,citysign=citysign,brickbank=brickbank,bluewalk=bluewalk,whitestone=whitestone,yards=yards,slopewalk=slopewalk,armour=armour,roadpaint=roadpaint)
