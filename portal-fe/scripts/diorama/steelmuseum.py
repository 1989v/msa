"""A museum framed in red painted steel and filled with granite slabs: deep entrance under the upper storey, rows of facing quarter vaults
and small lanterns on the roofs, and the forecourt with its clock pillar, old map set in the paving, hedges and stone beasts.
Makers follow landmarks.py with turn -90: +x east, +y north, z up, metres; the front looks east."""
import numpy as np, hanok as H
from kit import *
from parts import I, RT
from masonry import poly,quad,bump,hip,hole,wall
from prison import letters
from sights import rod
from square import deck,ribbon
from tilemuseum import side,sheet,latin,GLYPH,RING
pt=lambda k,x,y,z,n=(1.,0,0):(k,np.array([x,y,z],float),np.asarray(n,float))
STEEL,SLAB,SASH,GLASS,ZINC,ROOF='oxidesteel','granite','slatepaint','curtainglass','sheetgrey','zincwhite'
TOP,MID=14.5,7.4      # head of the tall walls; head of the lower storey and of the entrance
GLYPH.update({'H':(.78,[[(0,0),(0,1)],[(.62,0),(.62,1)],[(0,.52),(.62,.52)]]),'Y':(.72,[[(0,1),(.30,.48),(.60,1)],[(.30,.48),(.30,0)]])})
# ---------------------------------------------------------------- walls
def slabs(g,W,x0,x1,z0,z1,lite,y=.12,mat=SLAB):
    """panel of square granite slabs with straight joints, set back between the steel"""
    quad(g,W,(x0,y,z0),(x1,y,z0),(x1,y,z1),(x0,y,z1),mat,.45)
    if lite: return
    nx,nz=max(1,int(round((x1-x0)/.95))),max(1,int(round((z1-z0)/.80))); q=lambda a,b,c,d:quad(g,W,(a,y-.012,c),(b,y-.012,c),(b,y-.012,d),(a,y-.012,d),'ledger',.35)
    [q(x-.007,x+.007,z0,z1) for x in np.linspace(x0,x1,nx+1)[1:-1]]; [q(x0,x1,z-.007,z+.007) for z in np.linspace(z0,z1,nz+1)[1:-1]]
def girder(g,W,x0,x1,z0,z1,p,lite,y=0.):
    """steel beam: web between two flanges that stand p out"""
    if lite: bump(g,W,x0,x1,z0,z1,p,STEEL,y); return
    t=min(.09,(z1-z0)*.22); bump(g,W,x0,x1,z0,z0+t,p,STEEL,y); bump(g,W,x0,x1,z1-t,z1,p,STEEL,y); bump(g,W,x0,x1,z0+t,z1-t,p*.45,STEEL,y)
def post(g,W,x,z0,z1,lite,p=.34,w=.40,y=0.):
    """H-shaped steel post: outer flange, web and inner flange"""
    if lite: bump(g,W,x-w/2,x+w/2,z0,z1,p,STEEL,y); return
    bump(g,W,x-w/2,x+w/2,z0,z1,.07,STEEL,y-p+.07); bump(g,W,x-.05,x+.05,z0,z1,p-.14,STEEL,y-.07,cap=False); bump(g,W,x-w/2,x+w/2,z0,z1,.07,STEEL,y)
def sash(g,W,x0,x1,z0,z1,V,Z,lite,y=.16,w=.075,short=()):
    """glazing with blue-grey bars: V, Z where the uprights and rails stand as shares; short: uprights only above the first rail"""
    quad(g,W,(x0,y,z0),(x1,y,z0),(x1,y,z1),(x0,y,z1),GLASS,.4); a=lambda v:x0+(x1-x0)*v; b=lambda v:z0+(z1-z0)*v
    for v in(0,1,*V): c=np.clip(a(v),x0+w/2,x1-w/2); bump(g,W,c-w/2,c+w/2,z0,z1,.07,SASH,y)
    for v in(0,1,*Z): c=np.clip(b(v),z0+w/2,z1-w/2); bump(g,W,x0,x1,c-w/2,c+w/2,.06,SASH,y)
    if not lite:
        for u,v,s,t in short: bump(g,W,a(u),a(v),b(s)-.03,b(s)+.03,.05,SASH,y); bump(g,W,a(u),a(v),b(t)-.03,b(t)+.03,.05,SASH,y)
def storey(S,g,W,x0,x1,z0,z1,kind,lite):
    """one bay of one storey: p slabs, s glazed slot then slabs, t slabs then slot, w window across the bay"""
    e=.18; x0,x1=x0+e,x1-e; r=z0+(z1-z0)*(.45 if z0<1 else .27); rail=lambda a,b:girder(g,W,a,b,r,r+.34,.12,lite,.06); k=1.9
    if kind=='w': rail(x0,x1); sash(g,W,x0,x1,z0,r,(.27,.73),(),lite); sash(g,W,x0,x1,r+.34,z1,(.27,.50,.73),(.36,),lite,short=((.27,.73,.72,.98),)); return
    if kind in 'st':
        a,b=(x0,x0+k) if kind=='s' else (x1-k,x1); sash(g,W,a,b,z0,r,(.5,),(.5,),lite); sash(g,W,a,b,r+.34,z1,(.5,),(.33,.66),lite); rail(a,b); c=b+.06 if kind=='s' else a-.06; bump(g,W,c-.06,c+.06,z0,z1,.14,STEEL,.06); x0,x1=(b+.12,x1) if kind=='s' else (x0,a-.12)
    rail(x0,x1); slabs(g,W,x0,x1,z0,r,lite); slabs(g,W,x0,x1,r+.34,z1,lite)
def facade(S,g,p,q,kinds,lite,lo=-1.2,top=TOP,below=True,step=None):
    """wall of steel bays from p to q. kinds: a letter for each bay, or a pair of letters (lower, upper); below: with the lower storey"""
    W,L=side(p,q); n=len(kinds); b=L/n; two=top>MID+2; X=[b*i for i in range(n+1)]; z0=.18
    if below:
        quad(g,W,(0,.05,lo),(L,.05,lo),(L,.05,z0),(0,.05,z0),'darkgranite')
        for i,k in enumerate(kinds): storey(S,g,W,X[i],X[i+1],z0,(6.85 if two else top-1.2),k[0],lite)
    if two:
        girder(g,W,0,L,6.85 if below else MID,MID+.55,.22,lite)
        for i,k in enumerate(kinds): storey(S,g,W,X[i],X[i+1],MID+.55,13.25,k[-1],lite)
    t=13.25 if two else top-1.2
    for i,x in enumerate(X): post(g,W,np.clip(x,.20,L-.20),-.3 if below else MID,t,lite)
    girder(g,W,-.0,L,t,t+.72,.24,lite); bump(g,W,-.02,L+.02,t+.72,t+.80,.10,STEEL); girder(g,W,-.10,L+.10,t+.80,top,.36,lite); quad(g,W,(-.36,-.36,top),(L+.36,-.36,top),(L+.36,.42,top),(-.36,.42,top),STEEL); quad(g,W,(L,.42,top),(0,.42,top),(0,.42,top-.7),(L,.42,top-.7),STEEL)
# ---------------------------------------------------------------- roofs
def vault(S,g,x0,x1,y,s,z,lite,R=3.15,h=2.75):
    """quarter vault clad in zinc along x: glazed upright face on the line y, the round back falling to the side s"""
    t=np.linspace(np.pi/2,0,5 if lite else 10); c=[(y,z+.45+h)]+[(y+s*(.25+(R-.25)*np.cos(a)),z+.45+h*np.sin(a)) for a in t]+[(y+s*R,z)]
    P=np.stack([np.array([(x,*q) for q in c]) for x in(x0,x1)]); u=np.r_[0,np.cumsum(np.hypot(*np.diff(np.array(c),axis=0).T))]; grid(g,P,I[ZINC],uv=np.stack([np.c_[u*0,u],np.c_[u*0+x1-x0,u]]),smooth=True,flip=s>0)
    for x,o in((x0,(-1.,0)),(x1,(1.,0))):   # closed ends of zinc sheets
        W,_=side((x,y+2.),(x,y-2.)) if o[0]<0 else side((x,y-2.),(x,y+2.)); f=lambda v:(v-(y-2.)) if o[0]>0 else ((y+2.)-v); q=[(f(a),b) for a,b in [*c,(y,z)]]; poly(g,W,q,0.,ZINC)
        if not lite:
            for a in(.33,.62): v=f(y+s*R*a); hh=h*np.sqrt(max(0,1-((a*R-.25)/(R-.25))**2)); quad(g,W,(v-.012,-.006,z),(v+.012,-.006,z),(v+.012,-.006,z+.45+hh),(v-.012,-.006,z+.45+hh),'seamgrey')
            [quad(g,W,(min(f(y),f(y+s*R*k)),-.006,zz-.012),(max(f(y),f(y+s*R*k)),-.006,zz-.012),(max(f(y),f(y+s*R*k)),-.006,zz+.012),(min(f(y),f(y+s*R*k)),-.006,zz+.012),'seamgrey') for zz,k in((z+1.0,.95),(z+1.9,.80),(z+2.6,.55))]
    W,L=side((x0,y),(x1,y)) if s>0 else side((x1,y),(x0,y)); quad(g,W,(0,0,z),(L,0,z),(L,0,z+.55),(0,0,z+.55),ZINC); quad(g,W,(0,.05,z+.55),(L,.05,z+.55),(L,.05,z+h+.30),(0,.05,z+h+.30),'domeglass',.4); bump(g,W,0,L,z+h+.25,z+h+.47,.06,ZINC)
    n=max(2,int(round(L/(3. if lite else 1.25)))); [bump(g,W,np.clip(L*i/n,.03,L-.03)-.03,np.clip(L*i/n,.03,L-.03)+.03,z+.55,z+h+.25,.03,'zincsteel') for i in range(n+1)]; lite or [bump(g,W,0,L,v-.025,v+.025,.02,'zincsteel') for v in(z+1.32,z+2.1)]
    if not lite:    # standing seams
        k=max(2,int((x1-x0)/1.5))
        for i in range(1,k): x=x0+(x1-x0)*i/k; sweep(g,[(-.018,-.01),(.018,-.01),(.018,.05),(-.018,.05)],np.array([(x,*q) for q in c[1:-1]]),I['seamgrey'],cap=False)
def lantern(S,x,y,z,lite,l=4.9,w=2.45):
    """roof light: leaning zinc sides under a low glass hip"""
    n='lantern'
    if n not in S.lib:
        m=M(); a,b,c,d=w/2+.18,l/2+.18,w/2-.10,l/2-.10; r=lambda u,v,z:np.array([(-v,-u,z),(v,-u,z),(v,u,z),(-v,u,z)],float); A,B=r(a,b,0),r(c,d,1.25)
        for i in range(4): j=(i+1)%4; V=np.array([A[i],A[j],B[j],B[i]]); e=np.linalg.norm(V[1]-V[0]); m.add(V,[[0,1,2,3]],[[(0,0),(e,0),(e,1.3),(0,1.3)]],I[ZINC],.5)
        C=r(c+.14,d+.14,1.27); D=r(c+.14,d+.14,1.36); [m.add(np.array([C[i],C[(i+1)%4],D[(i+1)%4],D[i]]),[[0,1,2,3]],None,I['zincsteel'],.5) for i in range(4)]; K=np.array([(-d+c,0,1.95),(d-c,0,1.95)]); F=((D[0],D[1],K[1],K[0]),(D[1],D[2],K[1]),(D[2],D[3],K[0],K[1]),(D[3],D[0],K[0]))
        for f in F: m.add(np.array(f),[list(range(len(f)))],None,I['domeglass'],.4)
        for p,q in((D[0],K[0]),(D[1],K[1]),(D[2],K[1]),(D[3],K[0]),(K[0],K[1])): rod(m,p+[0,0,.01],q+[0,0,.01],.045,'zincsteel',4)
        S.lib[n]=('m',m)
    S.put(n,[T((x,y,z))])
def flat(g,x0,x1,y0,y1,z,mat=ROOF): sheet(g,x0,x1,y0,y1,z,mat)
def twin(S,g,cells,y0,y1,lite,z=TOP-.62):
    """two vaults that face each other across the flat roof of one row, for each length of cells"""
    for a,b in cells: vault(S,g,a,b,y0+.55+3.15,-1,z,lite); vault(S,g,a,b,y1-.55-3.15,1,z,lite)
# ---------------------------------------------------------------- entrance
def mark(g,W,x,z,w,mat='orangered',y=0.):
    """the sign of the museum: a line of roofs, peaks and round backs in turn"""
    a=np.linspace(np.pi,0,6); P=[(0,0),(.10,.62),(.20,.62),(.30,0),(.36,0),*[(.47+.11*np.cos(t),.30+.34*np.sin(t)) for t in a],(.58,0),(.64,0),(.72,.62),(.82,.62),(.90,0)]; h=w*.30; Q=np.array([(x+u*w,z+v*h*1.5) for u,v in P]); n=len(Q)
    for p,q in zip(Q[:-1],Q[1:]): d=q-p; d=d/np.linalg.norm(d)*w*.028; e=np.array([-d[1],d[0]]); quad(g,W,*[(v[0],y,v[1]) for v in(p-d-e,q+d-e,q+d+e,p-d+e)],mat,.5)
def banner(g,W,x0,x1,z0,z1,k,lite,y=-.06):
    """printed cloth in the outer bays: 0 the walled city between its hills as an old map, 1 a tram seen from the front"""
    P=lambda q,m,d:poly(g,W,[(x0+(x1-x0)*u,z0+(z1-z0)*v) for u,v in q],y-d,m); P([(0,0),(1,0),(1,1),(0,1)],('limewash','tealglass')[k],0.)
    if k==0:
        t=np.linspace(0,2*np.pi,37); r=np.random.default_rng(4); R=1+.10*np.sin(t*3+.6)+.05*np.sin(t*7); R[-1]=R[0]; c=np.c_[.5+.40*R*np.cos(t),.50+.34*R*np.sin(t)]; P(c[:-1],'plasterd',.004)
        if lite: return
        line=lambda q,w,m,d=.010:ribbon(g,W,np.array([(x0+(x1-x0)*u,z0+(z1-z0)*v) for u,v in q]),(w,w*.7),.004,m,y-d); line(c,.10,'sheetgrey'); line(.5+(c-.5)*[.56,.52],.07,'seamgrey')
        for i in range(34): a=r.uniform(0,6.28); q=r.uniform(.66,.95); u,v=.5+.40*q*np.cos(a),.5+.34*q*np.sin(a); line([(u-.03,v-.012),(u,v+.022),(u+.03,v-.012)],.05,'seamgrey')
        line([(.14,.44),(.3,.49),(.46,.47),(.62,.50),(.86,.46)],.08,'slateblue'); [line(q,.035,'seamgrey') for q in([(.5,.33),(.5,.47),(.47,.63)],[(.33,.5),(.5,.53),(.68,.5)],[(.37,.4),(.5,.42),(.62,.39)])]; bump(g,W,x0+(x1-x0)*.34,x0+(x1-x0)*.66,z0+(z1-z0)*.90,z0+(z1-z0)*.95,.01,'seamgrey',y)
    else:
        P([(0,0),(1,0),(1,.46),(0,.46)],'plasterd',.004); P([(.30,.30),(.70,.30),(.72,.52),(.68,.74),(.60,.80),(.40,.80),(.32,.74),(.28,.52)],'plaster',.008); P([(.29,.30),(.71,.30),(.72,.52),(.28,.52)],'tealglass',.012)
        for u0,u1 in((.335,.43),(.45,.55),(.57,.665)): P([(u0,.55),(u1,.55),(u1,.70),(u0,.70)],'dark',.014)
        P([(.42,.735),(.58,.735),(.58,.775),(.42,.775)],'dark',.014); a=np.linspace(0,2*np.pi,13)[:-1]; P(np.c_[.5+.035*np.cos(a),.41+.033*np.sin(a)],'paletile',.016); P([(.34,.24),(.66,.24),(.69,.30),(.31,.30)],'dark',.012)
        if not lite: [P([(u,v),(1-u,v),(1-u,v+h),(u,v+h)],'cleanwhite',.008) for u,v,h in((.24,.90,.045),(.34,.865,.014))]; [P([(u,v),(1-u,v),(1-u,v+h),(u,v+h)],'tealglass',.016) for u,v,h in((.30,.13,.045),(.40,.085,.014))]
def leaf(S):
    """pair of glass doors in bronze frames, its foot at z=0"""
    if 'doors' not in S.lib:
        m=M(); E=np.eye(4); quad(m,E,(-.95,.05,0),(.95,.05,0),(.95,.05,2.55),(-.95,.05,2.55),GLASS,.4)
        for s in(-1,1): [bump(m,E,*sorted((s*a,s*b)),0,2.55,.06,'warmbronze',.05) for a,b in((.01,.09),(.87,.95))]; [bump(m,E,*sorted((s*.09,s*.87)),a,b,.05,'warmbronze',.05) for a,b in((0,.16),(2.44,2.55))]; rod(m,(s*.17,-.06,.85),(s*.17,-.06,1.55),.022,'goldleaf',5)
        S.lib['doors']=('m',m)
    return 'doors'
def entrance(S,g,x,x1,lite):
    """deep porch before the wall x: steel frame, name over the open bays, banners in the outer ones, glazed wall with bronze doors behind"""
    W,L=side((x1,-18.),(x1,18.)); u=lambda y:y+18.; zc,zb=6.15,6.85; P=(-18.,-12.,-6.,6.,12.,18.); yb=x1-x-.0
    for y in P: post(g,W,np.clip(u(y),.23,L-.23),-.2,zb,lite,.40,.46,.10)
    girder(g,W,0,L,zb,MID-.12,.34,lite); bump(g,W,-.06,L+.06,MID-.12,MID,.46,STEEL); flat(g,x+.1,x1+.02,-18.,18.,MID-.16,'lawn'); bump(g,W,0,L,MID-.3,MID,.30,STEEL,.30)
    for a,b in((-12.,-6.),(-6.,6.),(6.,12.)): bump(g,W,u(a)+.24,u(b)-.24,5.98,zb,.10,'flagstone',.10)
    s='서울역사박물관'; e=.50; c=u(0)
    if lite: bump(g,W,c-1.9,c+2.6,6.28,6.56,.01,'sheetgrey')
    else: letters(g,W,s,lambda i:(c-.45+i*.49,6.42,0.),.44,-.03,'white',.15); mark(g,W,c-2.75,6.24,1.75,y=-.02); latin(g,W,'SEOUL MUSEUM OF HISTORY',u(-9.3),u(-6.6),6.33,.17,'white',-.02); latin(g,W,'museum seoul',u(8.3),u(9.9),6.33,.17,'white',-.02)
    for k,(a,b) in enumerate(((-18.,-12.),(12.,18.))):
        A,B=u(a)+.24,u(b)-.24; slabs(g,W,A,B,.1,5.95,True,.10); girder(g,W,A,B,5.95,zb,.10,lite,.10); banner(g,W,A+.10,B-.10,.25,5.90,k,lite,.02); lite or [rod(g,W[:3,:3]@np.array([A+.5+i*.95,-.10,6.2])+W[:3,3],W[:3,:3]@np.array([A+1.2+i*.95,-.10,6.2])+W[:3,3],.018,'blackmetal',4) for i in range(5)]
    for y,o in((-18.,-1),(18.,1)):        # outer sides
        V,l=side((x,y),(x1,y)) if o<0 else side((x1,y),(x,y)); quad(g,V,(0,.05,-1.),(l,.05,-1.),(l,.05,.18),(0,.05,.18),'darkgranite'); storey(S,g,V,0,l,.18,zb,'p',lite); girder(g,V,0,l,zb,MID-.12,.22,lite); bump(g,V,0,l,MID-.12,MID,.34,STEEL); post(g,V,l-.20,-.2,zb,lite)
    for y,o in((-12.,1),(12.,-1)):        # inner sides of the recess
        V,l=side((x1-.1,y),(x,y)) if o>0 else side((x,y),(x1-.1,y)); storey(S,g,V,0,l,.06,zc,'p',lite)
    sheet(g,x,x1,-12.,12.,zc,'cleanwhite',False); deck(g,[(x,-18.2),(x1+.9,-18.2),(x1+.9,18.2),(x,18.2)],-1.,.05,'plazastone')
    V,l=side((x,-12.),(x,12.)); Y=(0.,6.,18.,24.); quad(g,V,(0,.10,3.3),(l,.10,3.3),(l,.10,zc),(0,.10,zc),GLASS,.4); quad(g,V,(0,.12,.05),(l,.12,.05),(l,.12,2.95),(0,.12,2.95),GLASS,.4); girder(g,V,0,l,2.95,3.30,.18,lite)
    for v in Y: post(g,V,np.clip(v,.2,l-.2),.05,zc,lite,.24,.34)
    [bump(g,V,v-.035,v+.035,3.3,zc,.07,SASH,.10) for v in(2.,4.,8.4,10.8,13.2,15.6,20.,22.)]; [bump(g,V,v-.03,v+.03,.05,2.95,.06,'warmbronze',.12) for v in(1.,4.95,7.3,8.9,11.,13.,15.1,16.7,19.05,23.)]
    if not lite:
        S.put(leaf(S),[V@T((v,.0,.05)) for v in(3.,10.,14.,21.)]); [quad(g,V,(a,.085,3.55),(b,.085,3.55),(b,.085,5.7),(a,.085,5.7),m,.4) for a,b,m in((8.6,10.6,'ochrepanel'),(13.4,15.4,'jadepaint'))]
        for v in np.arange(x+1.,x1-.3,1.5):
            for w in np.arange(-11.,11.5,2.): box(g,(v,w,zc-.01),(.13,.13,.03),0,I['ledline'],.5)
        [quad(g,np.eye(4),(x,y-.008,zc-.004),(x1,y-.008,zc-.004),(x1,y+.008,zc-.004),(x,y+.008,zc-.004),'seamgrey') for y in np.arange(-10.,10.5,2.)]; box(g,(x1-4.1,11.55,1.0),(2.4,.55,1.9),0,I['limepaint'],.5); [box(g,(x1-5.0+i*.6,11.27,1.0),(.02,.02,1.8),0,I['postgreen'],.5) for i in range(4)]
def bowls(S,at):
    """low round planters of dark metal full of flowers"""
    if 'bowl' not in S.lib:
        m=M(); lathe(m,[(.22,0),(.46,.14),(.58,.38),(.56,.42)],12,I['darkbronze']); R=np.random.default_rng(5)
        for i in range(70): a,q=R.uniform(0,6.28),R.uniform(0,.60); h=.42+.34*(1-q*q)*R.uniform(.5,1.); p=np.array([np.cos(a)*q,np.sin(a)*q,h]); u=np.array([np.cos(a*3),np.sin(a*3),.3])*.13; v=np.array([-np.sin(a*3),np.cos(a*3),.5])*.11; m.add(np.array([p-u-v,p+u-v,p+u+v,p-u+v]),[[0,1,2,3]],[[(0,0),(1,0),(1,1),(0,1)]],I['bloomp' if i%5==0 else 'bloomr' if i%5==2 else 'sprig'],R.random())
        S.lib['bowl']=('m',m)
    S.put('bowl',[T((x,y,z),rz=i*1.3) for i,(x,y,z) in enumerate(at)])
# ---------------------------------------------------------------- the front
X0,X1=-3.2,3.1        # upper front and face of the entrance
def _front(lite):
    S=H.Scene(); g=S.g('b'); zr=TOP-.62
    facade(S,g,(X0,-18.),(X0,18.),'pwwwwp',lite,below=False); facade(S,g,(X0,-30.),(X0,-18.),('p','t'),lite); facade(S,g,(X0,18.),(X0,30.),('s','p'),lite); entrance(S,g,X0,X1,lite)
    facade(S,g,(-11.5,-30.),(X0,-30.),('p','p'),lite); facade(S,g,(X0,30.),(-15.,30.),('p','p'),lite)
    flat(g,-42.,X0,-18.,18.,zr); flat(g,-14.6,X0,-30.,-18.,zr); flat(g,-14.6,X0,18.,30.,zr); flat(g,-41.4,-17.6,-17.,17.,zr+.08,'lawn')
    for y in(-9.4,-5.3,-2.7,1.5,4.1,8.2): [lantern(S,x,y,zr,lite) for x in(-7.2,-14.2)]
    for y in(-11.5,-7.2,-2.9,1.4,5.7,10.): lantern(S,-29.6,y,zr,lite)
    twin(S,g,[(-15.4,-4.6)],-30.,-18.,lite); twin(S,g,[(-15.4,-4.6)],18.,30.,lite)
    facade(S,g,(-42.,18.),(-42.,-18.),('p','w','w','w','w','p'),lite)
    bowls(S,[(X1+.9,y,.05) for y in(-7.0,-5.6,5.1,6.5,11.3,12.5)])
    return S if lite else H.libs(S)
def front(): return _front(True),_front(False),[pt('redsteel',X0+.3,-12.,13.6),pt('quartervault',-4.6,-28.,16.4),pt('rooflantern',-4.8,1.5,15.6)]
# ---------------------------------------------------------------- the rows behind
def tower(S,g,x0,x1,y0,y1,top,lite):
    """blind block at the back of a row, steel all round"""
    for p,q in RING(x0,x1,y0,y1): facade(S,g,p,q,'p'*max(1,int(round(np.hypot(*np.subtract(q,p))/6.))),lite,top=top)
    flat(g,x0,x1,y0,y1,top-.5)
def low(S,g,x0,x1,y0,y1,lite,faces,pitch=5.4,top=6.6):
    """single storey with rows of low zinc ridges over it"""
    R=RING(x0,x1,y0,y1); [facade(S,g,*R[k],'p'*max(1,int(round(np.hypot(*np.subtract(*R[k]))/6.))),lite,top=top) for k in faces]; n=max(1,int((y1-y0)/pitch)); b=(y1-y0)/n; flat(g,x0,x1,y0,y1,top-.5)
    for i in range(n):
        a,c=y0+b*i+.5,y0+b*(i+1)-.5; m=(a+c)/2; z,t=top-.45,top+.85; u,v=x0+1.5,x1-1.5; e=np.hypot((c-a)/2,t-z)
        for q in([(u,a,z),(v,a,z),(v,m,t),(u,m,t)],[(v,c,z),(u,c,z),(u,m,t),(v,m,t)]): g.add(np.array(q),[[0,1,2,3]],[[(0,0),(v-u,0),(v-u,e),(0,e)]],I[ZINC],.5)
        for x,o in((u,-1),(v,1)): W,_=side((x,c),(x,a)) if o<0 else side((x,a),(x,c)); poly(g,W,[(0,z),(c-a,z),((c-a)/2,t)],0.,ZINC)
def _back(lite):
    S=H.Scene(); g=S.g('b'); zr=TOP-.62; A=((-36.8,-19.),(-58.8,-41.),(-79.5,-63.)); f=lambda p,q,k,**o:facade(S,g,p,q,k,lite,**o)
    # north rows, each shorter than the one before it
    flat(g,-81.8,-14.6,18.,30.,zr); twin(S,g,A,18.,30.,lite); flat(g,-88.5,-15.,30.,40.8,zr); twin(S,g,((-36.,-19.),*A[1:]),30.,40.8,lite); flat(g,-88.5,-26.,40.8,51.6,zr); twin(S,g,((-58.,-31.),A[2]),40.8,51.6,lite)
    f((-15.,30.),(-15.,40.8),('s','p')); f((-15.,40.8),(-26.,40.8),'pp'); f((-26.,40.8),(-26.,51.6),('s','p')); f((-26.,51.6),(-88.5,51.6),'pppwppwppp',below=False); f((-88.5,51.6),(-88.5,30.),'pwwp'); f((-81.8,30.),(-81.8,18.),'pp'); f((-81.8,18.),(-42.,18.),('p','w','w','p','w','w','p'))
    low(S,g,-88.5,-31.,51.6,64.8,lite,(1,2,3)); tower(S,g,-95.,-88.5,31.,40.,16.6,lite)
    # south rows
    flat(g,-75.3,-14.6,-30.,-18.,zr); twin(S,g,(*A[:2],(-73.5,-63.)),-30.,-18.,lite); flat(g,-66.,-11.5,-40.8,-30.,zr); twin(S,g,((-36.,-19.),A[1]),-40.8,-30.,lite)
    f((-11.5,-40.8),(-11.5,-30.),('p','t')); f((-66.,-40.8),(-11.5,-40.8),'ppwppwppp',below=False); f((-66.,-30.),(-66.,-40.8),'pp'); f((-75.3,-18.),(-75.3,-30.),'pp'); f((-42.,-18.),(-71.,-18.),'pwwpp'); f((-71.,-18.),(-75.3,-18.),'p')
    low(S,g,-58.5,-11.5,-51.,-40.8,lite,(0,1,3)); low(S,g,-51.9,-16.,-64.,-51.,lite,(0,1,3)); tower(S,g,-75.3,-66.,-40.,-30.,16.6,lite)
    # covered way that closes the court
    for p,q in(((-76.5,18.),(-76.5,-18.)),((-71.,-18.),(-71.,18.))): f(p,q,'wwwwww',top=5.2)
    flat(g,-76.5,-71.,-18.,18.,4.8); sheet(g,-71.,-42.,-18.,18.,.04,'plazastone')
    # name of the museum standing on the roof
    W,L=side((-12.2,-40.8),(-12.2,-30.)); s='서울역사박물관'
    if lite: quad(g,W,(1.,0,15.6),(9.6,0,15.6),(9.6,0,16.6),(1.,0,16.6),'zincsteel')
    else: letters(g,W,s,lambda i:(1.6+i*1.24,16.25,0.),1.12,0.,'steel',.11); latin(g,W,'SEOUL MUSEUM OF HISTORY',1.1,9.5,15.05,.42,'steel',-.01,.16); [rod(g,(-12.25,-40.8+v,14.2),(-12.25,-40.8+v,16.7),.03,'steel',4) for v in(1.,3.5,6.,8.5,9.7)]; [rod(g,(-12.24,-39.9,z),(-12.24,-31.,z),.025,'steel',4) for z in(15.0,15.62)]
    # glazed hall with a low hipped roof beside the entrance
    a,b,c,d=-9.2,2.8,-40.6,-30.4; f((b,c),(b,d),('p','w','p'),top=6.2); f((a,c),(b,c),'pwp',top=6.2); f((b,d),(a,d),'pp',top=6.2); flat(g,a,b,c,d,5.9); e=1.2
    for p,q in RING(a+e,b-e,c+e,d-e): V,l=side(p,q); sash(g,V,0,l,5.9,7.15,[i/6 for i in range(1,6)],(.5,),lite,0.)
    hip(g,a+e,b-e,c+e,d-e,7.15,1.55,1.0,ROOF,'cleanwhite','zincsteel',.16,0)
    if not lite:
        for q,h in((c+e-1.,1),(d-e+1.,-1)):
            for x in np.arange(a+1.,b-.6,.62): k=min(1.,(x-a-.2)/4.7,(b-.2-x)/4.7); rod(g,(x,q,7.36),(x,q+h*4.75*k,7.36+1.55*k),.022,'zincsteel',4)
    return S if lite else H.libs(S)
def back(): return _back(True),_back(False),[]
# ---------------------------------------------------------------- forecourt
GLYPH.update({'3':(.66,[[(.04,.92),(.28,1),(.48,.86),(.46,.64),(.22,.53),(.48,.42),(.52,.18),(.28,0),(.02,.10)]]),'8':(.66,[[(.27,.53),(.06,.68),(.08,.92),(.27,1),(.46,.92),(.48,.68),(.27,.53),(.03,.36),(.05,.08),(.27,0),(.49,.08),(.51,.36),(.27,.53)]]),'1':(.42,[[(.04,.80),(.22,1),(.22,0)]]),'D':(.80,[[(0,0),(0,1),(.30,1),(.58,.76),(.58,.24),(.30,0),(0,0)]]),'G':(.84,[[(.60,.82),(.42,1),(.18,.96),(.02,.70),(.02,.30),(.18,.04),(.42,0),(.60,.18),(.60,.46),(.36,.46)]]),'V':(.74,[[(0,1),(.31,0),(.62,1)]]),'X':(.72,[[(0,0),(.58,1)],[(0,1),(.58,0)]])})
GROUND=lambda z:frame((0,0,z),(1,0,0),(0,0,-1),(0,1,0))     # drawing plane that lies on its back: x east, z north
def both(make,parts=()): return lambda **k:(make(True,**k),make(False,**k),list(parts))
def once(make,parts=()): return lambda **k:(make(False,**k),None,list(parts))
def pillar(lite):
    """clock on a square shaft of black polished stone with the name of the museum down all four sides"""
    S=H.Scene(); g=S.g('b'); w,h=.62,6.0; deck(g,[(-.95,-.95),(.95,-.95),(.95,.95),(-.95,.95)],-.8,.16,'oldgranite'); q=.72; s='서울역사박물관'
    for p,r in RING(-w,w,-w,w):
        W,L=side(p,r); quad(g,W,(0,0,.16),(L,0,.16),(L,0,h),(0,0,h),'blackmetal'); lite or [quad(g,W,(0,-.004,z),(L,-.004,z),(L,-.004,z+.012),(0,-.004,z+.012),'steel') for z in(1.5,2.9,4.3)]
        if not lite: letters(g,W,s,lambda i:(L/2,4.86-i*.60,0.),.54,-.02,'white',.13); mark(g,W,.17,5.42,1.0,y=-.02)
        else: quad(g,W,(L/2-.2,-.01,1.0),(L/2+.2,-.01,1.0),(L/2+.2,-.01,5.1),(L/2-.2,-.01,5.1),'sheetgrey')
    for p,r in RING(-q,q,-q,q):
        W,L=side(p,r); z0,z1=h,h+1.5; quad(g,W,(0,0,z0),(L,0,z0),(L,0,z1),(0,0,z1),'sheetgrey'); quad(g,W,(.09,-.012,z0+.11),(L-.09,-.012,z0+.11),(L-.09,-.012,z1-.11),(.09,-.012,z1-.11),'cleanwall',.4); c=(L/2,h+.75)
        for a in np.arange(0,360,30 if not lite else 90): u=np.radians(a); d=np.array([np.sin(u),np.cos(u)]); ribbon(g,W,np.array([c+d*.46,c+d*.56]),(.05,.05),.004,'dark',-.016)
        for a,l,v in((305,.34,.07),(20,.50,.045)): u=np.radians(a); d=np.array([np.sin(u),np.cos(u)]); ribbon(g,W,np.array([c-d*.08,c+d*l]),(v,v*.7),.006,'dark',-.02)
    deck(g,[(-q-.05,-q-.05),(q+.05,-q-.05),(q+.05,q+.05),(-q-.05,q+.05)],h+1.5,h+1.58,'cleanwhite'); deck(g,[(-q-.03,-q-.03),(q+.03,-q-.03),(q+.03,q+.03),(-q-.03,q+.03)],h-.06,h,'steel'); return S
def citymap(lite,l=8.2,w=9.2):
    """old map of the walled city inlaid in black stone: a wide river loop, streams, roads, hill ridges; slotted drains on two sides"""
    S=H.Scene(); g=S.g('b'); a,b=l/2,w/2; deck(g,[(-a-.55,-b),(a+.55,-b),(a+.55,b),(-a-.55,b)],-.5,.035,'darkgranite'); W=GROUND(.045); R=np.random.default_rng(12)
    line=lambda q,m,v,d=.002,t=.9:ribbon(g,W,np.array(q,float),(v,v*t),d,m); t=np.linspace(0,2*np.pi,61)
    rr=1+.07*np.sin(3*t+.5)+.05*np.sin(5*t+1.1); rr[-1]=rr[0]; C=np.c_[np.cos(t)*a*.86*rr,np.sin(t)*b*.84*rr]; line(C[8:],'skypaint',.20); line(C[:9],'skypaint',.11)
    wl=C*[.62,.60]+[.2,.3]; line(wl,'paletile',.07)
    for q,v in(([(-3.0,.5),(-1.9,.8),(-.6,.55),(.7,.75),(1.9,.5),(3.1,.9)],.15),([(-1.6,2.2),(-1.2,1.5),(-.7,.6)],.07),([(.4,2.4),(.5,1.6),(.8,.75)],.07),([(1.5,-1.6),(1.1,-.6),(.9,.7)],.07),([(-2.0,-2.3),(-2.6,-2.9),(-2.9,-3.1)],.09),([(2.0,-2.4),(2.5,-2.9)],.09)): line(q,'skypaint',v)
    if not lite:
        for q in([(-2.6,-.2),(-1.,-.1),(.6,-.15),(2.5,.1)],[(-.2,2.6),(-.1,1.2),(.05,-.1),(-.3,-1.6),(-.6,-2.6)],[(1.3,2.2),(1.2,.9),(1.4,-.2),(1.9,-1.9)],[(-1.5,1.9),(-1.4,.9),(-1.6,-.2),(-1.2,-1.8)],[(-.1,1.5),(1.3,1.6)],[(-1.4,1.3),(-.1,1.35)],[(.0,-1.),(1.5,-1.1)],[(-1.3,-1.1),(-.2,-1.2)],[(2.5,.1),(3.2,-.9),(3.4,-1.8)],[(-.6,-2.6),(-1.0,-3.4)],[(1.9,-1.9),(2.0,-3.2)],[(-2.6,-.2),(-3.3,-.9)]): line(q,'paletile',.035)
        for i in range(70): u=R.uniform(0,2*np.pi); k=R.uniform(.60,.80); p=np.array([np.cos(u)*a*.84*k+.2,np.sin(u)*b*.82*k+.3]); v=R.uniform(.10,.17); line([p+[-v,-v*.6],p+[0,v],p+[v,-v*.6]],'jadepaint',.035)
        for i in range(60): p=np.array([R.uniform(-2.4,2.6),R.uniform(-2.6,2.9)]); line([p,p+R.normal(size=2)*.22],'paletile',.022)
        for x in(-a-.30,a+.30):
            for y in np.arange(-b+.3,b-.2,.14): quad(g,W,(x-.16,-.002,y),(x+.16,-.002,y),(x+.16,-.002,y+.06),(x-.16,-.002,y+.06),'sheetgrey')
    for x in(-a-.30,a+.30): quad(g,W,(x-.2,0,-b+.1),(x+.2,0,-b+.1),(x+.2,0,b-.1),(x-.2,0,b-.1),'zincsteel' if lite else 'steel')
    return S
def lumps(lite,at,seed=6):
    """weathered footing stones of a bell pavilion: blocks that swell into a round seat on top. at: x, y, z, size"""
    S=H.Scene()
    for v in range(3):
        m=M(); R=np.random.default_rng(seed+v); n=10 if lite else 20; t=np.linspace(0,2*np.pi,n+1); J=R.uniform(-.05,.05,n+1); J[-1]=J[0]
        rows=[(1.06,-.5,4.5),(1.08,.28,4.5),(1.02,.52,3.6),(.86,.70,2.4),(.80,.78,2.),(.60,.86,2.),(.0,.88,2.)]; P=np.array([[((1+J[j])*r*np.sign(np.cos(a))*abs(np.cos(a))**(2/k),(1+J[j]*.8)*r*np.sign(np.sin(a))*abs(np.sin(a))**(2/k),z+J[(j*3)%n]*.5*(r>.1)) for j,a in enumerate(t)] for r,z,k in rows]); grid(m,P,I['oldgranite'],smooth=True,flip=False); S.lib[f'seat{v}']=('m',m)
    for i,(x,y,z,k) in enumerate(at): S.put(f'seat{i%3}',[T((x,y,z),rz=i*.9,s=(k,k*.92,k*.9))])
    return S
def beast(lite):
    """small stone sheep from before a tomb: a round body on short legs with the stone left solid between them, the head held low. Head to the south"""
    S=H.Scene(); g=S.g('b'); n=10 if lite else 14; K='oldgranite'; t=np.linspace(0,2*np.pi,n+1); ring=lambda c,u,v,a,b:np.array([np.asarray(c)+np.asarray(u)*np.cos(q)*a+np.asarray(v)*np.sin(q)*b for q in t])
    Y=[(-.66,.02,.02,.80),(-.64,.20,.21,.80),(-.50,.29,.31,.79),(-.15,.33,.33,.76),(.25,.34,.34,.77),(.50,.31,.33,.79),(.66,.21,.23,.78),(.70,.02,.02,.76)]; grid(g,np.array([ring((0,y,z),(1,0,0),(0,0,1),a,b) for y,a,b,z in Y]),I[K],flip=True)
    N=[((0,-.38,.84),.24,.27),((0,-.60,.94),.20,.23),((0,-.76,.98),.19,.21),((0,-.90,.94),.17,.19),((0,-1.03,.82),.13,.15),((0,-1.10,.72),.10,.11),((0,-1.12,.68),.01,.01)]; d=np.array([(0,-.8,.35),(0,-.85,.3),(0,-.95,-.05),(0,-.8,-.5),(0,-.7,-.75),(0,-.7,-.75),(0,-.7,-.75)]); d=d/np.linalg.norm(d,axis=1)[:,None]; grid(g,np.array([ring(c,(1,0,0),np.cross((1,0,0),e),a,b) for (c,a,b),e in zip(N,d)]),I[K],flip=False)
    box(g,(0,.0,.28),(.36,1.06,.66),0,I[K])
    for x in(-.19,.19):
        for y in(-.50,.50): lathe(g,[(.14,-.06),(.115,.05),(.095,.14),(.11,.34),(.15,.62)],8,I[K],c=(x,y,0),cap=False)
        lathe(g,[(.02,0),(.07,.06),(.075,.17),(.03,.27)],6,I[K],c=(x*1.06,-.80,.78),sx=.6)
    lathe(g,[(.05,0),(.055,.22),(.03,.40)],6,I[K],c=(0,.68,.38)); return S
def shrubbed(lite,l=11.,w=5.,h=1.15,foot=.9,ends=1.2):
    """clipped bed that fills a stone kerb: l along x"""
    from cheongnam import tuft
    S=H.Scene(); g=S.g('hedge'); R=np.random.default_rng(9); a,b=l/2,w/2; k=.45; out=lambda e:[(-a+e,-b+e),(a-e,-b+e),(a-e,b-e),(-a+e,b-e)]; deck(S.g('b'),out(0.),-foot,.34,'oldgranite'); deck(S.g('b'),out(.4),.0,.38,'duff')
    if not lite: [quad(S.g('b'),side(p,q)[0],*[(x+o,-.006,z) for o,z in((-.008,-foot),(.008,-foot),(.008,.34),(-.008,.34))],'ledger') for p,q in zip(out(0.),out(0.)[1:]+out(0.)[:1]) for x in np.arange(1.2,side(p,q)[1]-.3,1.25)]
    top=lambda x,y:.34+h*np.clip(1-(np.abs(x)/(a-.5))**4,0,1)**.5*np.clip(1-(np.abs(y)/(b-.5))**3.4,0,1)**.5; U=np.linspace(-a+.5,a-.5,17); V=np.linspace(-b+.5,b-.5,11); X,Y=np.meshgrid(U,V,indexing='ij'); grid(g,np.stack([X,Y,top(X,Y)-.06],-1),I['duff'])
    for _ in range(int(l*w*(20 if lite else 105))): x,y=R.uniform(-a+.48,a-.48),R.uniform(-b+.48,b-.48); tuft(g,(x,y,top(x,y)+R.normal()*.025),.24 if lite else .125,'boxsprig' if R.random()<.7 else 'azaleasprig',R)
    for _ in range(int((l+w)*(14 if lite else 70))):
        e=int(R.integers(4)); x,y=((R.uniform(-a+.5,a-.5),-b+.48),(a-.48,R.uniform(-b+.5,b-.5)),(R.uniform(-a+.5,a-.5),b-.48),(-a+.48,R.uniform(-b+.5,b-.5)))[e]; tuft(g,(x,y,R.uniform(.40,.34+h*.30)),.24 if lite else .125,'boxsprig',R)
    return S
def wheel(S,at,r,w,mat='blackmetal'):
    n=f'wheel{r}'
    if n not in S.lib: m=M(); lathe(m,[(r*.5,-w/2),(r,-w/2),(r,w/2),(r*.5,w/2)],14,I[mat]); lathe(m,[(0,-w/2-.01),(r*.55,-w/2-.01)],10,I['steel'],cap=False); lathe(m,[(r*.55,w/2+.01),(0,w/2+.01)],10,I['steel'],cap=False); S.lib[n]=('m',m)
    S.put(n,[T(tuple(p),rx=np.pi/2) for p in at])
def _tram(lite,l=13.7,w=2.4,no='381'):
    """electric tram of the 1930s: pale blue below, cream above, faceted ends with three windows, a clerestory-less round roof, pole on top, on a length of track"""
    S=H.Scene(); g=S.g('b'); a=l/2; b=w/2; Z0,Z1,Z2=.82,1.86,3.06; LO,UP='slateblue','stucco'; P=np.array([(a-1.05,-b),(a-.12,-.56),(a-.12,.56),(a-1.05,b),(-a+1.05,b),(-a+.12,.56),(-a+.12,-.56),(-a+1.05,-b)]); o=2.02; t=2.84
    for i,(p,q) in enumerate(zip(P,np.roll(P,-1,0))):
        W,L=side(p,q); quad(g,W,(0,0,Z0),(L,0,Z0),(L,0,Z1),(0,0,Z1),LO); bump(g,W,0,L,Z1-.02,Z1+.05,.035,UP)
        if L<2: O=[hole(L/2,o,L-.30,t,.10)]
        else:
            n=11; c=L/n; O=[hole(c*(k+.5),o if k not in(3,8) else Z0+.10,c-.24,t,.16 if k in(0,1,9,10) else .05) for k in range(n)]
        wall(g,W,0,L,Z1,Z2,[v if v['s']>Z1 else dict(v,s=Z1+.01) for v in O],UP,deep=.05); quad(g,W,(.05,.06,Z1),(L-.05,.06,Z1),(L-.05,.06,Z2),(.05,.06,Z2),'glass',.4)
        for v in O:
            x0,x1=v['x']-v['w']/2,v['x']+v['w']/2
            if not lite and v['s']>Z1: bump(g,W,x0,x1,2.44,2.48,.03,UP,.05); L>2 and bump(g,W,v['x']-.02,v['x']+.02,o,t,.03,UP,.05)
            if v['s']<Z1: bump(g,W,x0,x1,Z0+.05,Z1+.30,.012,LO); lite or [bump(g,W,x-.02,x+.02,Z0+.05,t,.025,UP,.03) for x in(x0+.02,v['x'],x1-.02)]; box(g,(v['x'],-.16,Z0-.18),(c*.8,.30,.05),0,I['blackmetal'],T=W)
        if not lite and L<2 and abs(p[0]-q[0])<.1: latin(g,W,no,L/2-.50,L/2-.12,1.48,.20,'white',-.02); m=M(); lathe(m,[(.13,0),(.15,.05),(.15,.12),(.11,.13)],12,I['blackmetal']); lathe(m,[(.10,.135),(.0,.14)],12,I['cleanwall'],cap=False); g.merge(m,W@frame((L/2,0,1.26),(1,0,0),(0,0,1),(0,-1,0))); bump(g,W,L/2-.34,L/2+.34,2.88,3.02,.05,'cleanwhite')
        elif not lite and L>2: latin(g,W,no,L/2+1.0,L/2+1.5,1.25,.22,'white',-.012)
        bump(g,W,0,L,Z0-.10,Z0,.02,LO)
    c=np.array([(x,y) for x,y in P]); R_=[(1.,Z2-.01),(1.035,Z2),(1.035,Z2+.05),(.95,Z2+.17),(.72,Z2+.30),(.36,Z2+.38),(.0,Z2+.40)]; K=[np.c_[np.sign(c[:,0])*(np.abs(c[:,0])-b*(1-k)*1.),c[:,1]*k,np.full(8,z)] for k,z in R_]; grid(g,np.array([np.r_[q,q[:1]] for q in K]),I['seamgrey'],smooth=True)
    deck(g,c*[.99,.97],Z0-.12,Z0-.02,'blackmetal')
    for s_ in(-1,1):
        x=s_*2.9; [box(g,(x,v*.98,.52),(2.1,.07,.16),0,I['bogwood']) for v in(-1,1)]; [box(g,(x+u,v*.98,.48),(.24,.14,.24),0,I['bogwood']) for u in(-.72,.72) for v in(-1,1)]; wheel(S,[(x+u,v*.72,.44) for u in(-.72,.72) for v in(-1,1)],.40,.12); [rod(g,(x+u,-.72,.44),(x+u,.72,.44),.06,'blackmetal') for u in(-.72,.72)]
        box(g,(s_*(a-.02),0,.62),(.16,1.3,.14),0,I['blackmetal']); [rod(g,(s_*(a-.3),v,.62),(s_*(a+.30),v,.30),.025,'blackmetal') for v in(-.6,.6)]; rod(g,(s_*(a+.30),-.6,.30),(s_*(a+.30),.6,.30),.03,'blackmetal')
    rod(g,(.3,0,Z2+.38),(.3,0,Z2+.62),.10,'blackmetal',8); rod(g,(.3,0,Z2+.60),(-5.4,0,Z2+1.35),.03,'blackmetal'); box(g,(0,0,Z2+.42),(1.2,.9,.06),0,I['steel'])
    deck(g,[(-a-2.2,-2.4),(a+2.2,-2.4),(a+2.2,2.4),(-a-2.2,2.4)],-.7,.0,'asphalt'); [box(g,(0,v*.72,.02),(l+4.2,.07,.06),0,I['oldcopper']) for v in(-1,1)]; return S
def _bus(lite):
    """small bus of the 1988 games under a mirror-bright canopy on slim posts"""
    S=H.Scene(); g=S.g('b'); G='warmbronze'; l,w=6.25,2.02; a,b=l/2,w/2; sec=[(-b,.48),(-b,1.35),(-b+.05,2.05),(-b+.18,2.42),(-b+.45,2.56),(b-.45,2.56),(b-.18,2.42),(b-.05,2.05),(b,1.35),(b,.48)]
    X=[(-a,.96,0),(-a+.08,1.,0),(a-1.05,1.,0),(a-.62,1.,.18),(a-.12,.98,1.15),(a,.95,1.35)]; cap=lambda z,c:min(z,2.56-c) if c else z
    grid(g,np.array([[(x-(0 if z<1.35 else 0),y*k,cap(z,c)) for y,z in sec] for x,k,c in X]),I[G],smooth=False,flip=False)
    for x,k,c,o in((*X[0],-1),(*X[-1],1)): q=np.array([(y*k,cap(z,c)) for y,z in sec]); W,_=side((x,1.),(x,-1.)) if o<0 else side((x,-1.),(x,1.)); q=q if o>0 else q*[-1,1]; poly(g,W,[(1+u,z) for u,z in(q if o>0 else q[::-1])][::-1],0.,G)
    W,L=side((a-.60,-b*.9),(a-.60,b*.9)); g.add(np.array([(a-.585,-b*.84,2.28),(a-.585,b*.84,2.28),(a-.115,b*.84,1.44),(a-.115,-b*.84,1.44)])+[.02,0,.02],[[3,2,1,0]],None,I['glass'],.4)
    for s_ in(-1,1):
        W,L=side((-a,-b),(a,-b)) if s_<0 else side((a,b),(-a,b)); f=(lambda x:x) if s_<0 else (lambda x:L-x); R_=lambda u,v,z0,z1,m,y:quad(g,W,(min(f(u),f(v)),-y+.0,z0),(max(f(u),f(v)),-y,z0),(max(f(u),f(v)),-y+(.05*(z1-1.35)/.7 if z1>1.4 else 0),z1),(min(f(u),f(v)),-y+(.05*(z1-1.35)/.7 if z1>1.4 else 0),z1),m,.4)
        for u,v in((.25,1.40),(1.50,2.25),(3.15,4.25),(4.35,5.35)): R_(u,v,1.38,2.02,'glass',.012)
        R_(2.32,2.67,1.0,2.04,'glass',.014); R_(2.72,3.07,1.0,2.04,'glass',.014); lite or [bump(g,W,min(f(x),f(x+.03)),max(f(x),f(x+.03)),.55,2.08,.02,'timber') for x in(2.28,2.68,3.09)]
        for z,m in((1.22,'postred'),(1.17,'yellow'),(1.12,'navy'),(1.07,'postred')): R_(.04,5.5,z,z+.05,m,.016)
        if not lite: latin(g,W@T((0,.10,0)),'GAMES OF THE XXIVTH OLYMPIAD SEOUL',.9,5.2,2.16,.15,'dark',-.03)
        box(g,(f(5.75),-.10,1.55),(.10,.16,.26),0,I['blackmetal'],T=W)
    wheel(S,[(x,y,.38) for x in(-a+1.35,a-1.25) for y in(-b+.08,b-.08)],.38,.24); box(g,(0,0,.52),(l-.2,w-.3,.22),0,I['blackmetal']); box(g,(a+.03,0,.55),(.14,w*.96,.20),0,I['zincsteel']); box(g,(-a-.03,0,.55),(.12,w*.96,.20),0,I['zincsteel']); box(g,(a+.01,0,1.02),(.04,w*.66,.24),0,I['blackmetal']); [box(g,(a+.02,v,1.02),(.05,.26,.20),0,I['cleanwall']) for v in(-.78,.78)]
    # canopy
    Q=np.array([(-4.6,-3.1,3.05),(4.9,-2.6,3.55),(5.2,2.8,4.15),(-4.3,2.4,3.65)]); up=lambda d:Q+[0,0,d]
    g.add(up(.22),[[0,1,2,3]],None,I['zincsteel'],.5); g.add(up(0),[[3,2,1,0]],None,I['leadroof'],.5); [g.add(np.array([up(0)[i],up(0)[(i+1)%4],up(.22)[(i+1)%4],up(.22)[i]]),[[0,1,2,3]],None,I['domeglass'],.5) for i in range(4)]
    for x,y in((-3.9,-2.3),(.9,-2.1),(4.2,-1.9),(-3.6,1.8),(4.4,2.0)): rod(g,(x,y,-.3),(x,y,3.05+(x+4.6)*.052+(y+3.1)*.11),.085,'zincsteel',10)
    deck(g,[(-5.4,-3.6),(5.4,-3.6),(5.4,3.4),(-5.4,3.4)],-.6,.02,'greypaver'); return S
def _parts(lite):
    """two pieces of a painted concrete palace gate kept on steel stands: a stub of red column, green beams, bracket tiers and a broken slab of roof on top"""
    S=H.Scene(); g=S.g('b')
    for x0,w,arm in((0.,2.7,1),(4.6,1.5,0)):
        box(g,(x0,0,.42),(.62,.62,.84),0,I['red'],T=T((0,0,-.1))) if arm else lathe(g,[(.30,-.2),(.30,.95)],12,I['red'],c=(x0,0,0))
        for z,h,d in((.86,.34,.52),(1.24,.40,.44)): box(g,(x0,0,z+h/2),(w,d,h),0,I['green'],T=T((0,0,0)))
        [box(g,(x0+s_*w*.30,0,1.94),(.14,.34,.60),0,I['greendk']) for s_ in(-1,0,1)]; box(g,(x0,.05,1.94),(w*.98,.14,.60),0,I['pinkwall'])
        for k in range(3): z=2.22+k*.20; [box(g,(x0+s_*w*(.18+.07*k),-.20-.18*k,z),(w*(.20+.05*k),.16,.14),0,I[('green','greendk')[k%2]]) for s_ in((-1,1) if arm else (0,))]; box(g,(x0,-.30-.16*k,z+.06),(w*.96,.10,.10),0,I['reddk'])
        for z in(2.44,2.70): box(g,(x0,-.10,z+.12),(w*1.04,.40,.22),0,I['doriS'] if 'doriS' in I else I['green'])
        if arm: [sweep(g,[(-.07,-.07),(.07,-.07),(.07,.07),(-.07,.07)],np.array([(x0-w/2+.1-.9*u,-.1,1.15+.34*k+.42*u*u) for u in np.linspace(0,1,6)]),I[('green','orangered','greendk','pink')[k%4]]) for k in range(4)]
        R=np.random.default_rng(3+arm); n=9; U=np.linspace(-w*.62,w*.62,n); lo=np.array([(x0+u,v,2.94) for v in(-.75,.60) for u in U]).reshape(2,n,3); hi=lo+[0,0,.34]; hi[:,:,2]+=R.uniform(-.06,.10,(2,n))+.12*np.abs(np.linspace(-1,1,n))**2; deck(g,[(x0+U[0],-.75),(x0+U[-1],-.75),(x0+U[-1],.60),(x0+U[0],.60)],2.94,3.24,'aggregate'); grid(g,hi,I['aggregate'],flip=False)
        for v,f in((0,False),(1,True)): grid(g,np.stack([lo[v],hi[v]]),I['aggregate'],flip=f)
        [rod(g,(x0+u,v,-.2),(x0+u,v,2.3),.045,'blackmetal',6) for u in(-w*.42,w*.42) for v in(-.42,.42)]; [rod(g,(x0-w*.42,v,.8),(x0+w*.42,v,.8),.04,'blackmetal',6) for v in(-.42,.42)]
    box(g,(2.3,-1.5,.95),(1.35,.16,1.9),0,I['zincwhite']); lite or [box(g,(2.3-.1,-1.585,1.55-i*.09),(.85-.1*(i%3),.01,.025),0,I['seamgrey']) for i in range(9)]; return S
# ---------------------------------------------------------------- stone bridge
def pierced(m,x0,x1,z0,z1,y,t,mat):
    """stone panel with a lobed opening, seen from both sides"""
    c=np.array([(x0+x1)/2,(z0+z1)/2]); rx,rz=(x1-x0)*.30,(z1-z0)*.30; q=np.array([(np.cos(a)*rx*(1+.16*np.cos(4*a)),np.sin(a)*rz*(1+.16*np.cos(4*a))) for a in np.linspace(0,2*np.pi,17)[:-1]])+c
    def edge(a): u=np.array([np.cos(a)*(x1-x0)/2,np.sin(a)*(z1-z0)/2]); d=max(abs(np.cos(a)),abs(np.sin(a))); return c+u/d
    e=np.array([edge(a) for a in np.linspace(0,2*np.pi,17)[:-1]]); E=np.eye(4)
    for i in range(16):
        j=(i+1)%16; f=lambda p,v:(p[0],v,p[1]); quad(m,E,f(e[i],y-t/2),f(e[j],y-t/2),f(q[j],y-t/2),f(q[i],y-t/2),mat); quad(m,E,f(e[j],y+t/2),f(e[i],y+t/2),f(q[i],y+t/2),f(q[j],y+t/2),mat); quad(m,E,f(q[i],y-t/2),f(q[j],y-t/2),f(q[j],y+t/2),f(q[i],y+t/2),mat)
def _stream(lite,l=13.,w=17.6,deep=2.9,n=6):
    """palace bridge over two arches: broad stone deck in three lanes, pierced panels between round-headed posts, taller end posts with a beast sitting on a lotus"""
    import works
    F,N,_=works.bridge(l,w,deep,2,.28,railing=None,arch=3.5); S=F if lite else N; g=S.g('rail'); K='oldgranite'; zz=lambda y:.06+.28*(1-(2*y/l)**2)
    for s_ in(-1,1):
        x=s_*(w/2-.22); Y=np.linspace(-l/2+.25,l/2-.25,n+2)
        grid(g,np.array([[(x+o,y,zz(y)+h) for o,h in((-.25,-.1),(-.25,.14),(.25,.14),(.25,-.1))] for y in np.linspace(-l/2,l/2,7)]),I[K],smooth=False,flip=True)
        for i,y in enumerate(Y):
            end=i in(0,n+1); r=.19 if not end else .25; h=zz(y)+.14; lathe(g,[(r*1.05,-.3),(r,.0),(r,.72),(r*.72,.78),(r*.72,.84),(r*1.0,.90),(r*1.02,1.02),(r*.66,1.16),(.02,1.20)] if not end else [(r*1.1,-.5),(r,0),(r,.90),(r*1.35,1.06),(r*1.35,1.14)],8,I[K],c=(x,y,h))
            if end:     # beast on the lotus: round back, head raised toward the way in
                d=-1 if i==0 else 1; t=np.linspace(0,2*np.pi,9); R_=[((0,-.30,1.16),.10,.06),((0,-.24,1.30),.17,.14),((0,-.05,1.36),.18,.17),((0,.14,1.44),.16,.17),((0,.26,1.56),.13,.13),((0,.36,1.55),.09,.09),((0,.40,1.53),.01,.01)]; grid(g,np.array([[(x+np.cos(a)*u,y+d*c[1],h+c[2]+np.sin(a)*v) for a in t] for c,u,v in R_]),I[K],flip=d>0); [box(g,(x+u,y+d*.20,h+1.22),(.09,.12,.20),0,I[K]) for u in(-.10,.10)]
            if i==n+1: continue
            y1=Y[i+1]; a,b=y+.17,y1-.17; m=M(); z0=.10; zt=.80; L=b-a
            if lite: box(m,(L/2,0,(z0+zt)/2),(L,.13,zt-z0),0,I[K])
            else:
                k=2; [pierced(m,L*j/k+.07,L*(j+1)/k-.07,z0,zt-.08,0.,.13,K) for j in range(k)]; lathe(m,[(.10,.05),(.13,.25),(.07,.40),(.13,.58),(.12,.72)],8,I[K],c=(L/2,0,0)); [box(m,(u,0,(z0+zt)/2-.04),(.14,.13,zt-z0-.06),0,I[K]) for u in(.07,L-.07)]
            box(m,(L/2,0,zt),(L,.20,.14),0,I[K]); h0,h1=zz(a)+.10,zz(b)+.10; c=np.array([0,1.,(h1-h0)/L]); c/=np.linalg.norm(c); g.merge(m,frame((x,a,h0),c,(-1.,0,0),np.cross(c,(-1.,0,0))))
        lite or [lathe(g,[(.02,0),(.17,.08),(.20,.35),(.12,.62),(.03,.72)],8,I[K],c=(s_*(w/2+.16),v,-.62)) for v in(-l/4*1.0,0,l/4*1.0)]
    return S
# ---------------------------------------------------------------- neighbour
def _cafe(lite,h=17.6):
    """office block beside the way in: long dark bricks with large windows on one half, a folded glass wall on the other, a white roof with planted edges. Corners in metres from the west one"""
    S=H.Scene(); g=S.g('b'); P=np.array([(0,0),(8.8,-8.3),(13.9,-2.0),(27.5,-1.3),(34.7,-7.9),(47.4,4.1),(22.6,25.6)]); kind='ggbbbbb'
    for i,(p,q) in enumerate(zip(P,np.roll(P,-1,0))):
        W,L=side(p,q)
        if kind[i]=='g':
            quad(g,W,(0,.5,-1.2),(L,.5,-1.2),(L,.5,3.9),(0,.5,3.9),'glass',.4); bump(g,W,0,L,3.9,4.7,.10,'darkbronze'); quad(g,W,(0,0,4.7),(L,0,4.7),(L,0,h),(0,0,h),'curtainglass',.4); n=max(2,round(L/1.5)); [bump(g,W,np.clip(L*k/n,.04,L-.04)-.035,np.clip(L*k/n,.04,L-.04)+.035,4.7,h,.05,'darkbronze') for k in range(0,n+1,3 if lite else 1)]; [bump(g,W,0,L,z-.03,z+.03,.045,'darkbronze') for z in np.arange(4.7,h,2.15 if not lite else 4.3)]
            [bump(g,W,x-.12,x+.12,-1.2,3.9,.05,'darkbronze',.45) for x in(.12,L/2,L-.12)]
        else:
            O=[] if i in(5,6) and lite else [hole(c,z,w,z+t) for c,w in(((L*.5,min(7.2,L*.66)),) if L<18 else ((L*.22,6.),(L*.55,6.),(L*.84,5.))) for z,t in((1.2,6.3),)]
            wall(g,W,0,L,-1.2,8.7,O,'umberbrick',.22); U=[hole(o['x'],10.9,o['w'],13.9) for o in O]; wall(g,W,0,L,8.7,h,U,'umberbrick',.22)
            for o in(*O,*U): quad(g,W,(o['x']-o['w']/2,.20,o['s']),(o['x']+o['w']/2,.20,o['s']),(o['x']+o['w']/2,.20,o['t']),(o['x']-o['w']/2,.20,o['t']),'curtainglass',.4); [bump(g,W,x-.035,x+.035,o['s'],o['t'],.08,'darkbronze',.20) for x in np.linspace(o['x']-o['w']/2+.035,o['x']+o['w']/2-.035,6)]; [bump(g,W,o['x']-o['w']/2,o['x']+o['w']/2,z-.03,z+.03,.07,'darkbronze',.20) for z in np.arange(o['s']+.03,o['t']+.1,1.5)]
        bump(g,W,0,L,h,h+.14,.08,'redpaver'); quad(g,W,(L,.35,h+.14),(0,.35,h+.14),(0,.35,h-.7),(L,.35,h-.7),'sheetgrey'); quad(g,W,(0,0,h+.14),(L,0,h+.14),(L,.35,h+.14),(0,.35,h+.14),'redpaver')
        if i in(0,6,5): box(g,(L/2,.85,h-.25),(L-2.,.7,.7),0,I['boxsprig'],T=W)
    deck(g,P,h-.75,h-.7,'zincwhite'); box(g,(25.,12.,h),(5.2,2.6,1.6),0,I['sheetgrey']); box(g,(18.,7.,h-.2),(3.,1.8,1.1),0,I['steel']); return S
def _terrace(lite):
    """stone-walled bank beside the approach with its fence and creeper, and behind it the paved terrace of hexagonal stools"""
    from cheongnam import tuft
    S=H.Scene(); g=S.g('b'); R=np.random.default_rng(21); W,L=side((-18.,0.),(18.,0.)); zt=.55; f=lambda x:-.40-(x/36)*1.05
    deck(g,[(-18,0),(18,0),(19.4,6),(17.,11.5),(7.,16.5),(-3.,16.),(-9,9.)],-2.6,zt-.06,'duff','oldgranite'); deck(g,[(1.,3.2),(17.,3.2),(19.,6.),(16.,11.),(6.8,15.4),(-2.,14.8)],zt-.08,zt,'tanstone')
    if not lite:
        for z in np.arange(-2.2,zt-.1,.42): quad(g,W,(0,-.005,z),(L,-.005,z),(L,-.005,z+.014),(0,-.005,z+.014),'ledger')
        for k,z in enumerate(np.arange(-2.2,zt-.1,.42)):
            for x in np.arange(.5+.45*(k%2),L,.95): quad(g,W,(x,-.005,z),(x+.014,-.005,z),(x+.014,-.005,min(z+.42,zt-.06)),(x,-.005,min(z+.42,zt-.06)),'ledger')
    bump(g,W,0,L,zt-.06,zt+.06,.06,'oldgranite'); bump(g,W,0,L,zt-.06,zt+.06,.35,'oldgranite',.35)
    for x in np.arange(.2,L+.01,.16 if not lite else L+1): box(g,(x,2.9,zt+.55),(.11,.03,1.15),0,I['timber'],T=W)
    [box(g,(L/2,2.95,zt+z),(L,.05,.08),0,I['timber'],T=W) for z in(.25,.95)]; lite and box(g,(L/2,2.9,zt+.55),(L,.04,1.1),0,I['timber'],T=W)
    for _ in range(900 if lite else 5200):
        x=R.uniform(0,L); d=.5+.5*np.sin(x*.9)*np.sin(x*.37+1); z=zt+.1-abs(R.normal())*(.25+1.0*d); tuft(g,W[:3,:3]@np.array([x,-.05,max(z,-2.)])+W[:3,3],.24 if lite else .12,'sprig' if R.random()<.35 else 'boxsprig',R) if R.random()<.35+.65*d else None
    for _ in range(1300 if lite else 6500): x=R.uniform(0,L); y=R.uniform(.5,2.6); tuft(g,W[:3,:3]@np.array([x,y,zt+.1+R.uniform(0,.75)*(1+.3*np.sin(x*1.3))])+W[:3,3],.28 if lite else .14,'boxsprig' if R.random()<.8 else 'sprig',R)
    for i in range(46):
        x,y=R.uniform(2.,17.),R.uniform(5.,13.)
        if y>15.5-(x-4)*.42 or R.random()<.1: continue
        lathe(g,[(.36,zt),(.36,zt+R.choice([.30,.42,.56]))],6,I['tanstone'],c=(x,y,0),smooth=False)
    m=M(); lathe(m,[(1.75,2.25),(1.2,2.52),(.55,2.76),(.50,2.78)],8,I['cleanwhite'],cap=False,smooth=False); lathe(m,[(.50,2.78),(1.75,2.23)],8,I['plasterd'],cap=False,smooth=False); lathe(m,[(.62,2.86),(.0,3.05)],8,I['cleanwhite'],cap=False,smooth=False); lathe(m,[(.03,0),(.03,2.95)],6,I['steel'],cap=False); lathe(m,[(.30,0),(.30,.10)],8,I['steel']); lathe(m,[(.55,.70),(.55,.74)],10,I['pine']); S.lib['shade']=('m',m); S.put('shade',[T((x,y,zt),rz=x) for x,y in((3.,5.),(6.6,8.2),(3.4,10.4),(7.6,12.2),(10.4,5.2),(11.,9.6),(14.4,7.2),(-.2,12.4))]); return S
MAKE=dict(steelfront=front,steelrows=back,clockpillar=both(pillar,[pt('clockpillar',.62,0,4.2)]),citymap=both(citymap,[pt('citymap',0,0,.1,(0,0,1))]),bellstones=both(lumps),stonebeast=both(beast),clipbed=both(shrubbed),
    streetcar=both(_tram,[pt('streetcar',0,-1.3,2.2,(0,-1,0))]),gamesbus=both(_bus,[pt('gamesbus',0,-1.1,1.6,(0,-1,0))]),gateparts=both(_parts,[pt('gateparts',0,-.6,2.2,(0,-1,0))]),streambridge=both(_stream,[pt('streambridge',8.6,0,.9,(1,0,0))]),
    cafeblock=both(_cafe),cafebank=both(_terrace))
