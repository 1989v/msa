"""Office towers along a city stream, drawn on their real outlines: each side of the outline takes its own front, one storey-high or full-height bay repeated along it.
Makers follow landmarks.py: local axes x east, y north when turn is -90, z up, metres, returning (far, near, parts)."""
import numpy as np, hanok as H
from kit import *
from parts import I
from masonry import quad,bump,pt
from seomun import bx,word
from square import bay_
A_=lambda v:np.asarray(v,float)
E4=np.eye(4)
def bay(kind,b,n,fh,lite,c,seed=0):
    """one bay b wide and n storeys high: x along the wall, outward -y. kinds of square.bay_ and the ones below"""
    if kind in('fins','grid','decks','veil','piers'): return bay_(kind,b,n,fh,lite,c)
    m=M(); wall,glaz=c['wall'],c['glass']; H_=n*fh; r=np.random.default_rng(seed*13+5); q=lambda x0,x1,z0,z1,y,mat,k=.5:quad(m,E4,(x0,y,z0),(x1,y,z0),(x1,y,z1),(x0,y,z1),mat,k)
    if kind=='ribbon':       # bands of wall with a soft edge, a continuous strip of glass set back between them
        q(0,b,0,H_,.0,glaz)
        for i in range(n+1):
            z=i*fh; h=fh*.54
            if lite: q(0,b,z-h*.5,z+h*.5,-.30,wall); continue
            P=[(.0,-h*.5),(-.24,-h*.5),(-.34,-h*.42),(-.34,h*.42),(-.24,h*.5),(.0,h*.5)]; grid(m,A_([[(x,y,z+v) for y,v in P] for x in(0,b)]),I[wall],smooth=False,rnd=.45+.02*(i%5)); q(0,b,z-.03,z+.03,-.345,'seamgrey')
        if not lite: [bump(m,E4,x-.03,x+.03,0,H_,.06,'blackmetal',cap=False) for x in np.linspace(0,b,3)[:-1]]
    elif kind=='net':        # thin upright and level bars over dark glass
        q(0,b,0,H_,0,glaz); k=max(1,round(b/1.5)); w=.13
        for i in range(n+1): z=i*fh; [q(0,b,z-.20,z+.20,-.10,wall)] if lite else bump(m,E4,0,b,z-.20,z+.20,.16,wall,cap=True)
        for x in np.linspace(0,b,k+1)[:-1]: q(x,x+w*1.3,0,H_,-.12,wall) if lite else bump(m,E4,x,x+w,0,H_,.22,wall,cap=False)
        if not lite: [q(0,b,i*fh+fh*.30,i*fh+fh*.34,-.05,wall) for i in range(n)]
    elif kind=='louvre':     # glass behind rows of level blades on brackets
        q(0,b,0,H_,0,glaz)
        for i in range(n):
            z=i*fh; q(0,b,z-.25,z+fh*.20,-.05,'sheetgrey')
            for v in((z-.55,z-.2,z+.15,z+.5) if not lite else (z,)):
                if lite: q(0,b,v-.62,v+.58,-.55,wall)
                else: m.add([(0,-.15,v),(b,-.15,v),(b,-.95,v+.05),(0,-.95,v+.05),(0,-.95,v-.13),(b,-.95,v-.13),(b,-.15,v-.08),(0,-.15,v-.08)],[[3,2,1,0],[4,5,2,3],[7,6,5,4]],None,I[wall],.5)
        if not lite: bump(m,E4,-.05,.05,0,H_,.95,'steel',cap=False)
    elif kind=='spots':      # pale panels with upright windows that jump from storey to storey, here and there a coloured fin
        q(0,b,0,H_,0,wall)
        for i in range(n):
            z=i*fh; k=max(1,int(b/2.3)); 
            for j in range(k):
                x=(j+.5)*b/k+r.uniform(-.42,.42); w=r.choice([.50,.75,1.05]); 
                if r.random()<.13: continue
                q(x-w/2,x+w/2,z+fh*.18,z+fh*.84,-.03 if lite else -.02,glaz,r.uniform(.2,.9))
                if not lite: [q(x+s*w/2-.05,x+s*w/2+.05,z+fh*.18,z+fh*.84,-.05,'seamgrey') for s in(-1,1)]; q(x-w/2,x+w/2,z+fh*.50,z+fh*.53,-.05,'seamgrey')
            if not lite: q(0,b,z-.025,z+.025,-.015,'sheetgrey')
        if seed%3==0: x=b*r.uniform(.2,.8); z=H_*r.uniform(.05,.7); bump(m,E4,x-.16,x+.16,z,z+fh*r.integers(3,6),.5,('boomyellow','rosepaint','yellow')[seed%2+(seed%5==0)],cap=True)
    elif kind=='slots':      # blank wall with one column of small windows
        q(0,b,0,H_,0,wall)
        for i in range(n):
            z=i*fh; lite or q(0,b,z-.03,z+.03,-.012,'seamgrey')
            if seed==1: q(b*.40,b*.58,z+fh*.30,z+fh*.72,-.03,glaz,.3)
    elif kind=='strips':     # flat stone piers from foot to head, one dark strip of glass between two of them
        w=b*c.get('open',.42); a,e=(b-w)/2,(b+w)/2; q(0,a,0,H_,0,wall); q(e,b,0,H_,0,wall); q(a,e,0,H_,-.02 if lite else .32,glaz)
        if not lite:
            [m.add([(x,0,0),(x,.32,0),(x,.32,H_),(x,0,H_)],[[0,1,2,3] if x==a else [3,2,1,0]],None,I[wall],.3) for x in(a,e)]
            for i in range(n): z=i*fh; bump(m,E4,a,e,z-.05,z+fh*.24,.02,c.get('sill','blackmetal'),.3); q(a,e,z+fh*.62,z+fh*.64,.29,'blackmetal'); q(0,a,z-.02,z+.02,-.012,'seamgrey'); q(e,b,z-.02,z+.02,-.012,'seamgrey')
            q((a+e)/2-.03,(a+e)/2+.03,0,H_,.28,'blackmetal')
    elif kind=='curtain':    # smooth glass with thin pale floor lines and slim upright fins
        q(0,b,0,H_,0,glaz); k=max(1,round(b/1.5))
        for i in range(n+1): z=i*fh; q(0,b,z-.07,z+.07,-.05,wall); lite or q(0,b,z+fh*.27,z+fh*.285,-.04,'blackmetal')
        for j,x in enumerate(np.linspace(0,b,k+1)[:-1]): (q(x,x+.07,0,H_,-.06,wall) if lite or j else bump(m,E4,x-.04,x+.04,0,H_,.28,wall,cap=False))
    elif kind=='blank': q(0,b,0,H_,0,wall); lite or [q(0,b,i*fh-.02,i*fh+.02,-.012,'seamgrey') for i in range(1,n)]
    return m
def tidy(q,tol=1.6):
    """the outline without tiny sides and straight corners, counter-clockwise"""
    q=[A_(p) for p in q]; q=q[:-1] if np.allclose(q[0],q[-1]) else q; i=0
    while i<len(q) and len(q)>3:
        u,v=q[i]-q[i-1],q[(i+1)%len(q)]-q[i]; L,K=np.hypot(*u),np.hypot(*v)
        if L<tol or abs(u[0]*v[1]-u[1]*v[0])<.06*L*K: q.pop(i); i=0
        else: i+=1
    q=A_(q); return q if area(q)>0 else q[::-1]
def tower(ring,n,kind='ribbon',fh=3.8,base=6.,bay_w=4.5,wall='limewash',glass='deepglass',sides=None,foot='deepglass',pier='granite',roof='sheetgrey',crown=1.4,round_=(),plant=(.5,4.5),lite=False,screen=None,z0=-.6,open_=.42,sign=None):
    """ring: outline; sides: {side number: {kind, wall, glass, bay_w}} where a side differs; round_: {corner number: radius}; plant: share of the roof and height of the machine room; screen: [side, from, to, z0, z1]"""
    S=H.Scene(); g=S.g('b'); q=A_(ring); m_=len(q); sides={int(k):v for k,v in (sides or {}).items()}; round_={int(k):v for k,v in dict(round_ or {}).items()}; P=[]; tag=[]
    for i in range(m_):       # corners rounded by short sides
        if i in round_:
            a,b,c=q[i-1],q[i],q[(i+1)%m_]; u,v=(a-b)/np.hypot(*(a-b)),(c-b)/np.hypot(*(c-b)); R=round_[i]; k=7 if not lite else 4; t=np.linspace(0,1,k); arc=[b+u*R*(1-s)**2+v*R*s**2 for s in t]; P+=arc; tag+=[('r',i)]*(k-1)+[i]
        else: P.append(q[i]); tag.append(i)
    P=A_(P); top=base+n*fh
    for i,(a,b) in enumerate(zip(P,np.roll(P,-1,0))):
        L=float(np.hypot(*(b-a))); 
        if L<.3: continue
        d=(b-a)/L; W=frame((*a,0),(*d,0),(-d[1],d[0],0),(0,0,1)); t=tag[i]; o=sides.get(t[1] if isinstance(t,tuple) else t,{}); kd=o.get('kind',kind); c=dict(wall=o.get('wall',wall),glass=o.get('glass',glass),open=o.get('open',open_)); k=max(1,int(round(L/o.get('bay_w',bay_w)))); w=L/k
        for j in range(k):
            sd=j%6 if kd=='spots' else int(j==o.get('slot',0)) if kd=='slots' else 0; nm=f"{kd}{c['wall']}{c['glass']}{round(w,1)}_{sd}"
            if nm not in S.lib: S.lib[nm]=('works',bay(kd,w,n,fh,lite,c,sd))
            S.put(nm,[W@T((j*w,0,base))])
        quad(g,W,(0,.35,z0),(L,.35,z0),(L,.35,base),(0,.35,base),foot); bump(g,W,0,L,base-.8,base+.05,.30,c['wall'],.35)
        if L>3: [bump(g,W,x-.35,x+.35,z0,base-.8,.16,pier,.35) for x in np.linspace(.35,L-.35,max(2,int(round(L/(6 if lite else 5)))+1))]
        bump(g,W,0,L,top-.05,top+crown,.34 if kd=='ribbon' else .12,c['wall'],.02)
    from shapely.geometry import Polygon; f,v=tri(P); g.add(np.c_[v,np.full(len(v),top+.05)],[[int(i) for i in (x if np.cross(v[x[1]]-v[x[0]],v[x[2]]-v[x[0]])>0 else x[::-1])] for x in f],None,I[roof],.5)
    if plant:
        R=np.array(Polygon(P).minimum_rotated_rectangle.exterior.coords)[:4]; c=A_(Polygon(P).representative_point().coords[0])*.4+R.mean(0)*.6; u,v_=R[1]-R[0],R[2]-R[1]; a=np.arctan2(u[1],u[0]); w,d=np.hypot(*u)*plant[0],np.hypot(*v_)*plant[0]; W=T((*c,0),rz=a); bx(g,(0,0,top+plant[1]/2),(w,d,plant[1]),'sheetgrey',W); r=np.random.default_rng(len(q)+n); [bx(g,(x,y,top+1.1),(r.uniform(1.6,3.4),r.uniform(1.4,2.6),2.1),'zincsteel',W) for x,y in((-w*.72,d*.3),(w*.70,-d*.3),(w*.1,d*.72),(-w*.3,-d*.72)) if not lite and Polygon(P).buffer(-2.).contains(__import__('shapely.geometry',fromlist=['Point']).Point(*(W@A_([x,y,0,1]))[:2]))]
    side=lambda i:(lambda a,b:(frame((*a,0),(*((b-a)/np.hypot(*(b-a))),0),(-(b-a)[1]/np.hypot(*(b-a)),(b-a)[0]/np.hypot(*(b-a)),0),(0,0,1)),float(np.hypot(*(b-a)))))(q[i],q[(i+1)%m_])
    if screen: i,x0,x1,a,b=screen; W,L=side(int(i)); bump(g,W,x0-.5,x1+.5,a-.5,b+.5,1.2,'bluepaint'); quad(g,W,(x0,-1.22,a),(x1,-1.22,a),(x1,-1.22,b),(x0,-1.22,b),'blackstone')
    if sign and not lite:     # letters one above the other on a side: [side, along, height of the lowest, letter size, text, colour]
        i,x,z,e,text,mat=sign; W,L=side(int(i)); [word(g,W,t,x,z+(len(text)-1-j)*e*1.15,e,mat,.17,.12,y=-.05) for j,t in enumerate(text)]
    return S
def tower_(**k): k['ring']=tidy(k['ring']); return tower(lite=True,**k),tower(**k),[]
# ------------------------------------------------------------------ two fronts that repeat nothing
def steppedfront(w=36.,d=52.,n=18,fh=4.1,base=8.,seed=3,lite=False):
    """block of pale bands that reach different distances into a wall of green and gold glass, a tall plain band at the head"""
    S=H.Scene(); g=S.g('b'); r=np.random.default_rng(seed); top=base+n*fh
    for i,(x,y,dx,dy,L) in enumerate([(-w/2,-d/2,1,0,w),(w/2,-d/2,0,1,d),(w/2,d/2,-1,0,w),(-w/2,d/2,0,-1,d)]):
        W=frame((x,y,0),(dx,dy,0),(-dy,dx,0),(0,0,1)); quad(g,W,(0,0,base),(L,0,base),(L,0,top),(0,0,top),'aquaglass'); quad(g,W,(0,.4,-.6),(L,.4,-.6),(L,.4,base),(0,.4,base),'deepglass'); bump(g,W,0,L,base-1.,base,.4,'precast',.4); bump(g,W,0,L,top,top+6.2,.25,'precast')
        [bump(g,W,a-.5,a+.5,-.6,base-1.,.1,'precast',.4) for a in np.linspace(.5,L-.5,7)]
        if not lite: [quad(g,W,(0,-.03,base+k*fh/3-.04),(L,-.03,base+k*fh/3-.04),(L,-.03,base+k*fh/3+.04),(0,-.03,base+k*fh/3+.04),'seamgrey') for k in range(1,3*n)]; [quad(g,W,(a-.04,-.03,base),(a+.04,-.03,base),(a+.04,-.03,top),(a-.04,-.03,top),'seamgrey') for a in np.linspace(0,L,int(L/1.6)+1)]
        for k in range(n):
            for h,t in((0,.0),(.5,.5)):
                e=L*(.26+.06*np.sin(k*.8)+r.uniform(-.05,.05)) if i%2 else L*(.5+r.uniform(-.04,.04)); z=base+(k+h)*fh; lo,hi=z+fh*.10,z+fh*.36; (quad(g,W,(0,-.35,lo),(e,-.35,lo),(e,-.35,hi),(0,-.35,hi),'precast') if lite else bump(g,W,0,e,lo,hi,.38,'precast')); 
                if i==0: e=L*.3; bump(g,W,L-e,L,lo,hi,.38,'precast')
    quad(g,E4,(-w/2,-d/2,top+5.6),(w/2,-d/2,top+5.6),(w/2,d/2,top+5.6),(-w/2,d/2,top+5.6),'sheetgrey'); bx(g,(0,0,top+7.5),(w*.45,d*.4,4.),'sheetgrey')
    return S
MAKE=dict(outlinetower=tower_,steppedfront=lambda **k:(steppedfront(lite=True,**k),steppedfront(**k),[]))
