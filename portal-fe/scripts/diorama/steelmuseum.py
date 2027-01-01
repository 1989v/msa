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
STEEL,SLAB,SASH,GLASS,ZINC,ROOF='oxidesteel','palestone','slatepaint','curtainglass','sheetgrey','zincwhite'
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
    a=lambda v:x0+(x1-x0)*v; b=lambda v:z0+(z1-z0)*v; X,Y=(0,*V,1),(0,*Z,1)
    for i,(u,v) in enumerate(zip(X,X[1:])):   # a number for each sheet, so that it leans its own way
        for j,(s,t) in enumerate(zip(Y,Y[1:])): q=np.array([(a(u),y,b(s)),(a(v),y,b(s)),(a(v),y,b(t)),(a(u),y,b(t))]); k=int(round(x0*3+z0*7))%60; g.add(q@W[:3,:3].T+W[:3,3],[[0,1,2,3]],[[(k+i,j),(k+i+1,j),(k+i+1,j+1),(k+i,j+1)]],I['coatedglass'],.35)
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
        [quad(g,np.eye(4),(x,y-.008,zc-.004),(x1,y-.008,zc-.004),(x1,y+.008,zc-.004),(x,y+.008,zc-.004),'seamgrey') for y in np.arange(-10.,10.5,2.)]; box(g,(x1-3.6,11.62,.95),(3.3,.50,1.8),0,I['limepaint'],.5); box(g,(x1-3.6,11.58,2.02),(3.5,.62,.34),0,I['blackmetal'],.5); [box(g,(x1-5.2+i*.47,11.365,.95),(.025,.02,1.8),0,I['blackmetal'],.5) for i in range(8)]; [box(g,(x1-3.6,11.365,.05+i*.36),(3.3,.02,.02),0,I['blackmetal'],.5) for i in range(1,6)]
def bowls(S,at):
    """low round planters of dark metal full of flowers"""
    if 'flowerbowl' not in S.lib:
        m=M(); lathe(m,[(.22,0),(.46,.14),(.58,.38),(.56,.42)],12,I['darkbronze']); R=np.random.default_rng(5)
        for i in range(70): a,q=R.uniform(0,6.28),R.uniform(0,.60); h=.42+.34*(1-q*q)*R.uniform(.5,1.); p=np.array([np.cos(a)*q,np.sin(a)*q,h]); u=np.array([np.cos(a*3),np.sin(a*3),.3])*.13; v=np.array([-np.sin(a*3),np.cos(a*3),.5])*.11; m.add(np.array([p-u-v,p+u-v,p+u+v,p-u+v]),[[0,1,2,3]],[[(0,0),(1,0),(1,1),(0,1)]],I['bloomp' if i%5==0 else 'bloomr' if i%5==2 else 'sprig'],R.random())
        S.lib['flowerbowl']=('m',m)
    S.put('flowerbowl',[T((x,y,z),rz=i*1.3) for i,(x,y,z) in enumerate(at)])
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
def pillar(lite,w=.42,h=4.50,q=.49):
    """clock on a square shaft of black polished stone with the name of the museum down all four sides"""
    S=H.Scene(); g=S.g('b'); k_=q/.72; h1=h+1.5*k_; deck(g,[(-.7,-.7),(.7,-.7),(.7,.7),(-.7,.7)],-.8,.16,'palestone'); s='서울역사박물관'
    for p,r in RING(-w,w,-w,w):
        W,L=side(p,r); quad(g,W,(0,0,.16),(L,0,.16),(L,0,h),(0,0,h),'blackmetal'); lite or [quad(g,W,(0,-.004,z),(L,-.004,z),(L,-.004,z+.012),(0,-.004,z+.012),'steel') for z in(h*.25,h*.48,h*.72)]
        letters(g,W,s,lambda i:(L/2,h*.815-i*h*.1,0.),h*.09,-.02,'white',.10); lite or mark(g,W,.14,h*.905,.72,y=-.02)
    for p,r in RING(-q,q,-q,q):
        W,L=side(p,r); z0,z1=h,h1; quad(g,W,(0,0,z0),(L,0,z0),(L,0,z1),(0,0,z1),'sheetgrey'); quad(g,W,(.07,-.012,z0+.08),(L-.07,-.012,z0+.08),(L-.07,-.012,z1-.08),(.07,-.012,z1-.08),'cleanwall',.4); c=(L/2,(h+h1)/2)
        for a in np.arange(0,360,30 if not lite else 90): u=np.radians(a); d=np.array([np.sin(u),np.cos(u)]); ribbon(g,W,np.array([c+d*.46*k_,c+d*.56*k_]),(.04,.04),.004,'dark',-.016)
        for a,l,v in((305,.34,.07),(20,.50,.045)): u=np.radians(a); d=np.array([np.sin(u),np.cos(u)]); ribbon(g,W,np.array([c-d*.08*k_,c+d*l*k_]),(v*k_,v*.7*k_),.006,'dark',-.02)
    deck(g,[(-q-.05,-q-.05),(q+.05,-q-.05),(q+.05,q+.05),(-q-.05,q+.05)],h1,h1+.07,'cleanwhite'); deck(g,[(-q-.03,-q-.03),(q+.03,-q-.03),(q+.03,q+.03),(-q-.03,q+.03)],h-.06,h,'steel'); return S
def citymap(lite,l=8.2,w=9.2,size=(7.6,6.6),fall=-.027):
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
    for m in S.m.values(): m.v=[v*[size[0]/(l+1.1),size[1]/w,1.]+np.c_[np.zeros((len(v),2)),fall*v[:,0]*size[0]/(l+1.1)] for v in m.v]
    return S
def lumps(lite,at,seed=6):
    """weathered footing stones of a bell pavilion: blocks that swell into a round seat on top. at: x, y, z, size"""
    S=H.Scene()
    for v in range(3):
        m=M(); R=np.random.default_rng(seed+v); n=10 if lite else 20; t=np.linspace(0,2*np.pi,n+1); J=R.uniform(-.05,.05,n+1); J[-1]=J[0]
        rows=[(1.02,-.5,4.5),(1.08,.22,4.2),(1.03,.44,3.4),(.90,.62,2.7),(.68,.77,2.3),(.38,.86,2.),(.0,.89,2.)]; P=np.array([[((1+J[j])*r*np.sign(np.cos(a))*abs(np.cos(a))**(2/k),(1+J[j]*.8)*r*np.sign(np.sin(a))*abs(np.sin(a))**(2/k),z+J[(j*3)%n]*.5*(r>.1)) for j,a in enumerate(t)] for r,z,k in rows]); grid(m,P,I['rawgranite'],smooth=True,flip=False); S.lib[f'bellstone{v}']=('m',m)
    for i,(x,y,z,k) in enumerate(at): S.put(f'bellstone{i%3}',[T((x,y,z),rz=i*.9,s=(k,k*.92,k*1.3))])
    return S
def beast(lite,k=1.):
    """small stone sheep from before a tomb: shoulders and rump rising from a dipped back, curled horns laid against a lowered head, legs in relief on the block left between them. Head to the south"""
    from sdf import S as D
    from landmarks import solid
    S=H.Scene(); s=D((-.36,-.92,-.05),(.36,.66,1.12),.0175)
    s.E((0,.28,.755),(.265,.30,.270),.05); s.E((0,-.20,.765),(.255,.28,.262),.10); s.E((0,.04,.68),(.268,.44,.215),.05); s.u(s.box((0,.04,.28),(.180,.43,.34),.04),.05)
    s.L((0,-.34,.83),(0,-.52,.865),.175,.140,.06); s.E((0,-.565,.870),(.128,.135,.128),.03); s.L((0,-.60,.825),(0,-.725,.720),.118,.092,.03); s.E((0,-.765,.715),(.076,.052,.056),.02)
    for q in(-1,1):
        for y,a in((-.34,.125),(.40,.130)): s.L((q*.165,y,.70),(q*.180,y-.01,.30),a,.088,.04); s.L((q*.180,y-.01,.30),(q*.185,y,.02),.082,.076,.02); s.E((q*.187,y-.01,.095),(.096,.100,.030),.012); s.E((q*.187,y-.03,.02),(.092,.115,.060),.015)
        u=np.linspace(0,1,13); r=.105*(1-.60*u); C=[(q*(.130+.030*np.sin(v*3.1)),-.515+k*np.cos(6.6*v+2.0),.868+k*np.sin(6.6*v+2.0)) for v,k in zip(u,r)]; [s.L(x,y,.034*(1-.35*v),.034*(1-.35*v),.006) for x,y,v in zip(C[:-1],C[1:],u)]
        s.E((q*.088,-.660,.862),(.026,.028,.018),.008); s.E((q*.030,-.812,.712),(.012,.010,.009),.004)
    s.cut(s.cap((-.075,-.785,.655),(.075,-.785,.655),.007),.008); s.L((0,.565,.80),(0,.590,.55),.036,.042,.03)
    S.g('b').merge(solid(s,1.,'palestone',480 if lite else 3600))
    for m in S.m.values(): m.v=[v*k for v in m.v]
    return S
def shrubbed(lite,l=11.,w=5.,h=1.15,foot=.9,ends=1.2):
    """clipped bed that fills a stone kerb: l along x"""
    from cheongnam import tuft
    S=H.Scene(); g=S.g('hedge'); R=np.random.default_rng(9); a,b=l/2,w/2; k=.45; out=lambda e:[(-a+e,-b+e),(a-e,-b+e),(a-e,b-e),(-a+e,b-e)]; deck(S.g('b'),out(0.),-foot,.34,'oldgranite'); deck(S.g('b'),out(.4),.0,.38,'duff')
    if not lite: [quad(S.g('b'),side(p,q)[0],*[(x+o,-.006,z) for o,z in((-.008,-foot),(.008,-foot),(.008,.34),(-.008,.34))],'ledger') for p,q in zip(out(0.),out(0.)[1:]+out(0.)[:1]) for x in np.arange(1.2,side(p,q)[1]-.3,1.25)]
    top=lambda x,y:.34+h*np.clip(1-(np.abs(x)/(a-.42))**9,0,1)**.5*np.clip(1-(np.abs(y)/(b-.42))**7,0,1)**.5; U=np.linspace(-a+.5,a-.5,17); V=np.linspace(-b+.5,b-.5,11); X,Y=np.meshgrid(U,V,indexing='ij'); grid(g,np.stack([X,Y,top(X,Y)-.06],-1),I['duff'])
    for _ in range(int(l*w*(24 if lite else 190))): x,y=R.uniform(-a+.48,a-.48),R.uniform(-b+.48,b-.48); tuft(g,(x,y,top(x,y)+R.normal()*.02),.20 if lite else .075,'boxsprig' if R.random()<.8 else 'azaleasprig',R)
    for _ in range(int((l+w)*(18 if lite else 150))):
        e=int(R.integers(4)); x,y=((R.uniform(-a+.5,a-.5),-b+.48),(a-.48,R.uniform(-b+.5,b-.5)),(R.uniform(-a+.5,a-.5),b-.48),(-a+.48,R.uniform(-b+.5,b-.5)))[e]; tuft(g,(x,y,R.uniform(.38,.34+h*.72)),.20 if lite else .075,'boxsprig',R)
    return S
def wheel(S,at,r,w,mat='blackmetal'):
    n=f'wheel{r}'
    if n not in S.lib: m=M(); lathe(m,[(r*.5,-w/2),(r,-w/2),(r,w/2),(r*.5,w/2)],14,I[mat]); lathe(m,[(0,-w/2-.01),(r*.55,-w/2-.01)],10,I['steel'],cap=False); lathe(m,[(r*.55,w/2+.01),(0,w/2+.01)],10,I['steel'],cap=False); S.lib[n]=('m',m)
    S.put(n,[T(tuple(p),rx=np.pi/2) for p in at])
def _tram(lite,l=13.7,w=2.4,no='381'):
    """electric tram of the 1930s on a length of track: a pale blue skirt cut away over the trucks, cream window storey with round-headed panes at the ends, ends bent in facets, round dark roof with a bow collector, lifeguard trays"""
    from dongnim import letters as _l
    S=H.Scene(); g=S.g('b'); a=l/2; b=w/2; Z1,Z2=1.86,3.08; LO,UP,RUST='trampaint','creampaint','corten'
    E=[(a-.62,-b),(a-.10,-.80),(a,-.43),(a,.43),(a-.10,.80),(a-.62,b)]; P=np.array(E+[(-x,-y) for x,y in E]); n=len(P); o,t=2.02,2.84; ang=np.linspace(0,np.pi/2,3 if lite else 6)
    bend=[(a-.62+.62*np.sin(q)**1.25,-b+.72*(1-np.cos(q))) for q in ang]; nose=np.array(bend+[(x,-y) for x,y in bend[::-1]])
    for s_ in(1,-1):       # apron under the end windows, with a ledge that stands out above the buffer beam
        out=nose-[a-1.3,0]; out/=np.linalg.norm(out,axis=1)[:,None]; R_=[(.46,.05),(.84,.07),(.90,.07),(.96,.0),(Z1,0.)]; grid(g,np.array([np.c_[(nose+out*d)*s_,np.full(len(nose),z)] for z,d in R_]),I[LO],smooth=not lite,flip=True)
    for i,(p,q) in enumerate(zip(P,np.roll(P,-1,0))):
        W,L=side(p,q); long=L>3
        if long:
            C=[(.84,1.06,.34)]+[(c+d*.27,.44,.05) for c in(2.06,3.26) for d in(-1,1)]+[(4.36+d*.19,.30,.04) for d in(-1,1)]+[(c+d*.27,.44,.05) for c in(5.46,6.68,7.90,9.12,10.34) for d in(-1,1)]+[(L-.84,1.06,.34)]
            K=[(0,.46),(1.45,.46),(1.95,.93),(3.78,.93),(3.84,.46),(4.88,.46),(4.94,.80),(L-4.3,.80),(L-4.0,.93),(L-1.95,.93),(L-1.45,.46),(L,.46),(L,Z1),(0,Z1)]; poly(g,W,K,0.,LO); poly(g,W,[(1.95,.5),(3.78,.5),(3.78,.95),(1.95,.95)],.34,'blackmetal')
        else: C=[(L/2,L-.13 if L>.8 else L-.17,.05 if L>.8 or i%6 in(1,3) else (L-.17)/2)]
        bump(g,W,-.01,L+.01,Z1-.03,Z1+.04,.045,UP); bump(g,W,-.01,L+.01,Z1+.10,Z1+.13,.02,UP); O=[hole(c,o,v,t,r) for c,v,r in C]; wall(g,W,0,L,Z1,Z2,O,UP,deep=.07)
        quad(g,W,(.02,.075,Z1),(L-.02,.075,Z1),(L-.02,.075,Z2),(.02,.075,Z2),'smokeglass',.4)
        for c,v,r in C:
            x0,x1=c-v/2,c+v/2; bump(g,W,x0,x1,2.50,2.56,.035,UP,.075)
            if not lite: [bump(g,W,x-.018,x+.018,o,t-r*.6,.025,UP,.075) for x in(x0+.018,x1-.018)]; bump(g,W,x0,x1,o,o+.035,.03,UP,.075)
        if long:
            if not lite:
                bump(g,W,3.86,4.86,.50,Z1-.04,.018,LO); [bump(g,W,x-.015,x+.015,.50,t,.03,LO if x in(3.88,4.84) else UP) for x in(3.88,4.84)]; [bump(g,W,x-.19,x+.19,z0,z1,.032,LO) for x in(4.13,4.59) for z0,z1 in((.66,1.10),(1.20,1.70))]
                for u,v in((.25,3.66),(5.06,L-.25)): rod(g,W[:3,:3]@np.array([u,-.05,2.27])+W[:3,3],W[:3,:3]@np.array([v,-.05,2.27])+W[:3,3],.011,'cleanwall',4)
                latin(g,W,no,5.55,6.02,1.34,.21,'white',-.006,.16); bump(g,W,2.80,3.34,1.42,1.66,.02,'cleanwhite'); letters(g,W,'출구',lambda i:(2.96+.22*i,1.54,0.),.15,-.026,'postred',.15)
            box(g,(4.36,-.16,.40),(.92,.34,.05),0,I['blackmetal'],T=W)
        elif L>.8 and not lite:
            latin(g,W,no,L/2-.27,L/2+.25,1.50,.20,'white',-.012,.17); m=M(); lathe(m,[(.17,0),(.175,.05),(.16,.13),(.12,.14)],12,I['blackmetal']); lathe(m,[(.12,.145),(.07,.165),(.0,.17)],12,I['cleanwall'],cap=False); g.merge(m,W@frame((L/2,0,1.20),(1,0,0),(0,0,1),(0,-1,0)))
            bump(g,W,L/2-.37,L/2+.37,2.86,3.07,.05,UP); bump(g,W,L/2-.32,L/2+.32,2.885,3.045,.056,'cleanwhite'); letters(g,W,'서대문',lambda i:(L/2-.19+.19*i,2.965,0.),.145,-.06,'navy',.15)
            m=M(); lathe(m,[(.07,0),(.075,.012),(.0,.014)],8,I['cleanwhite']); g.merge(m,W@frame((L/2-.62,.03,1.34),(1,0,0),(0,0,1),(0,-1,0)))
        bump(g,W,-.01,L+.01,Z2-.05,Z2+.03,.05,UP)
    ring=np.r_[P,P[:1]]; R_=[(1.,Z2+.02),(1.05,Z2+.03),(1.05,Z2+.07),(.98,Z2+.15),(.82,Z2+.26),(.55,Z2+.36),(.25,Z2+.41),(.0,Z2+.42)]; grid(g,np.array([np.c_[np.sign(ring[:,0])*(np.abs(ring[:,0])-b*(1-k)*1.15),ring[:,1]*k,np.full(len(ring),z)] for k,z in R_]),I['leadroof'],smooth=True)
    deck(g,P*[.985,.94],.90,.96,'blackmetal')
    for s_ in(-1,1):       # trucks: side frames bent down over the axle boxes, springs, rusted all over
        x=s_*(a-.62-2.86); F=[(-1.05,.50),(-.95,.62),(-.30,.62),(-.22,.52),(.22,.52),(.30,.62),(.95,.62),(1.05,.50)]
        for v in(-1,1):
            y=v*.90; [rod(g,(x+p[0],y,p[1]),(x+q[0],y,q[1]),.045,RUST,4 if lite else 6) for p,q in zip(F[:-1],F[1:])]; rod(g,(x-.95,y,.30),(x+.95,y,.30),.032,RUST,4)
            for u in(-.66,.66): box(g,(x+u,y+v*.03,.43),(.24,.16,.27),0,I[RUST]); lite or [lathe(g,[(.05,.62),(.055,.66),(.04,.70),(.055,.74),(.04,.78),(.05,.84)],7,I[RUST],c=(x+u+d,y,0)) for d in(-.20,.20)]
            lite or box(g,(x,y+v*.05,.40),(.30,.06,.20),0,I[RUST])
            for u in(-.66,.66): m=M(); lathe(m,[(0,-.05),(.33,-.05),(.33,.05),(.0,.05)],14,I['blackmetal']); lathe(m,[(.09,.052),(.10,.09),(0,.10)],8,I[RUST]); g.merge(m,frame((x+u,v*.70,.36),(1,0,0),(0,0,1),(0,-1,0)) if v<0 else frame((x+u,v*.70,.36),(-1,0,0),(0,0,1),(0,1,0)))
        [rod(g,(x+u,-.72,.36),(x+u,.72,.36),.05,RUST,5) for u in(-.66,.66)]; box(g,(x,0,.60),(.5,1.7,.14),0,I['blackmetal'])
        e=lambda k:s_*(a+k); box(g,(e(-.35),0,.42),(.5,1.5,.10),0,I['blackmetal']); Q=[(-.35,-.72,.45),(.12,-.70,.20),(.26,-.50,.15),(.26,.50,.15),(.12,.70,.20),(-.35,.72,.45)]; [rod(g,(e(p[0]),p[1],p[2]),(e(q[0]),q[1],q[2]),.022,'blackmetal',5) for p,q in zip(Q[:-1],Q[1:])]; lite or [rod(g,(e(.26),v,.15),(e(-.35),v,.40),.012,'blackmetal',3) for v in np.linspace(-.42,.42,7)]
    zr=Z2+.42; [box(g,(-.2,v,zr+.06),(4.6,.16,.035),0,I['agedwood']) for v in(-.22,0,.22)]; [box(g,(x,0,zr+.02),(.08,.62,.06),0,I['blackmetal']) for x in np.linspace(-2.3,1.9,6)]
    c0=np.array([-1.3,0,zr+.16]); box(g,(-1.3,0,zr+.10),(.7,.8,.07),0,I['blackmetal']); J=[(-1.3,.36,zr+.16),(-2.05,.52,zr+.80),(-2.75,.86,zr+1.34)]
    for v in(-1,1): Q=[np.array(p)*[1,v,1] for p in J]; [rod(g,p,q,.022,'blackmetal',5) for p,q in zip(Q[:-1],Q[1:])]; rod(g,Q[2],Q[2]+[-.16,-v*.14,.06],.024,'blackmetal',5); rod(g,(-1.05,v*.30,zr+.14),(-1.72,v*.42,zr+.52),.014,'blackmetal',4)
    rod(g,(-2.05,-.52,zr+.80),(-2.05,.52,zr+.80),.018,'blackmetal',4); rod(g,(-2.91,-.72,zr+1.40),(-2.91,.72,zr+1.40),.045,'blackmetal',6); rod(g,(-2.75,-.86,zr+1.34),(-2.75,.86,zr+1.34),.018,'blackmetal',4)
    deck(g,[(-a-2.4,-4.3),(a+2.4,-4.3),(a+2.4,2.0),(-a-2.4,2.0)],-.7,.0,'asphalt'); [deck(g,[(-a-2.4,v-.11),(a+2.4,v-.11),(a+2.4,v+.11),(-a-2.4,v+.11)],-.6,.14,'granite') for v in(-4.41,2.11)]
    for v in(-.70,.70): box(g,(0,v,.02),(l+4.4,.065,.05),0,I['rustiron']); box(g,(0,v*.90,.004),(l+4.4,.05,.01),0,I['dark'])
    return S
def _farewell(lite):
    """painted figures on the platform: a mother with her baby tied on her back holds a school bag up to the tram window, a girl waves beside her"""
    from sdf import S as D
    from landmarks import solid
    S=H.Scene(); g=S.g('b'); h=.016
    def part(lo,hi,f,mat,tris,W): s=D(lo,hi,h); f(s); g.merge(solid(s,1.,mat,tris//7 if lite else tris),W)
    def skirt(s,z0,z1,r0,r1,flat,cy=0.): z=s.P[...,2]; a=np.arctan2(s.P[...,0],s.P[...,1]-cy); k=np.clip((z-z0)/(z1-z0),0,1); r=r0+(r1-r0)*k**.7; d=(np.hypot(s.P[...,0]/1.,(s.P[...,1]-cy)/flat)-r)*flat-.010*np.cos(a*10)*(1-k); s.u(np.maximum(d,np.maximum(z0-z,z-z1)).astype(np.float32),.02)
    F=lambda x,y,t,k=1.:T((x,y,.03),rz=np.radians(t),s=k); A=F(-1.15,-2.15,163); B=F(.55,-2.35,172); box_=((-.62,-.55,-.02),(.62,.55,2.2))
    # mother, front to -y: right arm straight up with the bag, left arm behind under the baby
    part(*box_,lambda s:(skirt(s,.46,1.06,.30,.165,.86,.03)),'darkgranite',1300,A)
    part(*box_,lambda s:(s.E((0,.0,1.20),(.185,.130,.21),.03),s.L((-.16,0,1.34),(-.30,-.16,1.52),.082,.072),s.L((-.30,-.16,1.52),(-.38,-.34,1.78),.074,.066),s.L((.17,.02,1.32),(.27,.10,1.10),.080,.070),s.L((.27,.10,1.10),(.12,.24,.98),.066,.055),s.L((-.05,-.11,1.38),(.06,-.13,1.12),.022,.018)),'cleanwhite',1700,A)
    part(*box_,lambda s:(s.E((0,.175,1.10),(.190,.135,.215),.04),s.E((0,.04,1.06),(.196,.150,.085),.04),s.L((.17,-.02,1.30),(-.12,-.13,1.12),.030,.030)),'seamgrey',700,A)
    part(*box_,lambda s:(s.L((0,0,1.40),(0,-.02,1.50),.055,.050),s.E((0,-.03,1.605),(.082,.095,.112),.02),s.E((0,-.125,1.595),(.016,.020,.022),.01),s.L((-.38,-.34,1.78),(-.40,-.39,1.86),.036,.040),s.E((.02,.26,1.415),(.078,.082,.088),.01),s.two(lambda q:s.L((q*.09,.0,.50),(q*.10,.0,.20),.056,.046))),'creampaint',1900,A)
    part(*box_,lambda s:(s.E((0,.018,1.640),(.090,.090,.098),.01),s.E((0,.105,1.555),(.048,.045,.050),.02),s.E((.02,.290,1.440),(.084,.078,.080),.01)),'blackstone',500,A)
    part(*box_,lambda s:s.two(lambda q:(s.L((q*.10,.0,.20),(q*.10,.0,.10),.056,.058),s.L((q*.10,.05,.045),(q*.11,-.14,.04),.056,.046))),'cleanwhite',500,A)
    box(g,(-.43,-.43,1.98),(.13,.34,.23),0,I['orangered'],T=A@T((0,0,0))); box(g,(-.43,-.43,2.03),(.145,.35,.05),0,I['brickred'],T=A)
    b2=((-.55,-.45,-.02),(.55,.45,1.75)); k=.86
    part(*b2,lambda s:(skirt(s,.44,.92,.235,.135,.80),s.E((0,0,1.02),(.150,.105,.19),.03),s.L((-.13,0,1.14),(-.29,-.08,1.26),.064,.056),s.L((-.29,-.08,1.26),(-.33,-.14,1.38),.054,.050),s.L((.13,0,1.13),(.20,-.02,.94),.062,.054)),'boomyellow',1400,B)
    part(*b2,lambda s:(s.L((0,0,1.18),(0,-.01,1.28),.046,.044),s.E((0,-.02,1.385),(.076,.088,.100),.02),s.E((0,-.108,1.375),(.013,.016,.018),.01),s.L((-.33,-.14,1.38),(-.35,-.17,1.52),.036,.030),s.E((-.355,-.18,1.58),(.040,.022,.060),.01),s.L((.20,-.02,.94),(.16,-.16,.84),.040,.034),s.two(lambda q:s.L((q*.075,0,.48),(q*.08,.0,.08),.050,.036))),'creampaint',1700,B)
    part(*b2,lambda s:(s.E((0,.014,1.420),(.085,.086,.090),.01),s.E((0,.06,1.345),(.080,.050,.070),.01),s.E((.14,-.20,.80),(.085,.085,.085),.005),s.two(lambda q:s.L((q*.08,.035,.035),(q*.09,-.12,.032),.046,.040))),'blackstone',700,B)
    for W in(A,B): box(g,(0,0,-.02),(.62,.50,.05),0,I['darkgranite'],T=W)
    return S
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
    """stone panel with a wide lobed opening, its edge splayed, seen from both sides"""
    c=np.array([(x0+x1)/2,(z0+z1)/2]); A=np.linspace(0,2*np.pi,21)[:-1]; f=lambda a:1+.13*np.cos(4*a)+.05*np.cos(8*a); q=np.array([(np.cos(a)*(x1-x0)*.335*f(a),np.sin(a)*(z1-z0)*.335*f(a)) for a in A])
    def edge(a): u=np.array([np.cos(a)*(x1-x0)/2,np.sin(a)*(z1-z0)/2]); return c+u/max(abs(np.cos(a)),abs(np.sin(a)))
    e=np.array([edge(a) for a in A]); j=lambda Q,v:np.c_[Q[:,0],np.full(len(Q),v),Q[:,1]]; w=lambda R:np.concatenate([R,R[:,:1]],1)
    grid(m,w(np.stack([j(e,y-t/2),j(q*1.17+c,y-t/2),j(q+c,y-t*.22),j(q+c,y+t*.22),j(q*1.17+c,y+t/2),j(e,y+t/2)])),I[mat],smooth=False,flip=True)
def _stream(lite,l=13.,w=17.6,deep=2.9,n=5):
    """palace bridge over two arches: a broad deck of long stones in three lanes between raised kerbs; round arches of wedge stones with a carved face between them, weathered boulders left sticking out under the edge; pierced panels with lotus balusters between ball-headed posts, and a beast on each end post"""
    from sdf import S as D
    from landmarks import solid
    S=H.Scene(); g=S.g('bridge'); r_=S.g('rail'); K='palestone'; zz=lambda y:.06+.30*(1-(2*y/l)**2); R=np.random.default_rng(31); hw=w/2; ac,ar=2.55,1.80; zs=-deep+.55      # arch centres, radius, springing
    Y=np.linspace(-l/2,l/2,11); arc=lambda c,r=ar,k=9:[(c+np.cos(q)*r,zs+np.sin(q)*r) for q in np.linspace(np.pi,0,k if not lite else 7)]
    for s_ in(-1,1):
        W=frame((s_*hw,0,0),(0,s_*1.,0),(-s_*1.,0,0),(0,0,1)); O=[]; zk=lambda u:zz(u)-.30
        out=[(-l/2,-deep)]; [out.extend([(c-ar,-deep),*arc(c),(c+ar,-deep)]) for c in(-ac,ac)]; out+=[(l/2,-deep)]+[(u,zk(u)) for u in Y[::-1]]; poly(g,W,out,0.,K)
        for c in(-ac,ac):
            N=5 if lite else 13; A=np.linspace(np.pi,0,N+1)
            for i,(a,b) in enumerate(zip(A[:-1],A[1:])): d=.055+.012*(i%2); f=lambda q,r,y:(c+np.cos(q)*r,y,zs+np.sin(q)*r); e=.010 if not lite else 0; a_,b_=a-e,b+e; quad(g,W,f(b_,ar,-d),f(b_,ar+.44,-d),f(a_,ar+.44,-d),f(a_,ar,-d),K); quad(g,W,f(a_,ar+.44,-d),f(b_,ar+.44,-d),f(b_,ar+.44,0),f(a_,ar+.44,0),K); quad(g,W,f(b_,ar,-d),f(a_,ar,-d),f(a_,ar,.1),f(b_,ar,.1),K)
            [bump(g,W,c+q*(ar+.22)-.22,c+q*(ar+.22)+.22,-deep,zs,.06,K) for q in(-1,1)]
        if not lite:          # joints of the courses, left out where the arches stand
            zc=np.arange(-deep+.46,-.30,.46)
            for k,z in enumerate([-deep,*zc]):
                free=lambda u,z_:all(np.hypot(u-c,max(z_-zs,0))>ar+.47 for c in(-ac,ac))
                U=np.arange(-l/2,l/2,.2); k and [quad(g,W,(u,-.004,z-.008),(u+.2,-.004,z-.008),(u+.2,-.004,z+.008),(u,-.004,z+.008),'ledger') for u in U if free(u,z) and free(u+.2,z) and z<zk(u)-.05]
                [quad(g,W,(u-.007,-.004,z),(u+.007,-.004,z),(u+.007,-.004,z+.46),(u-.007,-.004,z+.46),'ledger') for u in np.arange(-l/2+.7+.55*(k%2),l/2-.2,1.15) if free(u,z) and free(u,z+.46) and z+.46<zk(u)]
        grid(r_,np.array([[(s_*(hw+o),u,zz(u)+h) for o,h in((-.62,-.30),(.16,-.30),(.16,-.10),(.10,-.06),(.10,.12),(-.50,.12),(-.50,-.1))] for u in Y]),I[K],smooth=False,flip=s_<0)
        for u in(-l*.355,-l*.12,l*.12,l*.355):       # old stones, darker than the rest
            m=D((-.36,-.66,-.30),(.36,.30,.30),.035); m.E((0,-.12,0),(.25,.46,.20),.05); m.E((.03,-.44,.05),(.19,.17,.15),.06); m.E((-.05,-.30,-.05),(.22,.20,.17),.06); from_=R.normal(size=m.d.shape); from scipy.ndimage import gaussian_filter as gf; m.d+=(gf(from_,2.2)*.28).astype(np.float32); b_=solid(m,1.,'lavastone',60 if lite else 420); g.merge(b_,W@T((u,-.10,zk(u)-.10),rz=R.uniform(-.1,.1)))
        m=D((-.40,-.16,-.46),(.40,.16,.46),.024); m.E((0,.05,0),(.30,.09,.36),.02); m.two(lambda q:m.E((q*.12,-.04,.10),(.075,.05,.060),.015)); m.E((0,-.06,-.02),(.075,.06,.075),.02); m.two(lambda q:m.E((q*.13,-.02,.21),(.11,.04,.04),.02)); m.cut(m.cap((-.15,-.06,-.17),(.15,-.06,-.17),.030),.01); m.two(lambda q:m.E((q*.24,.0,.26),(.07,.04,.09),.02)); g.merge(solid(m,1.,K,80 if lite else 900),W@T((0,-.02,-.95)))
        # the railing
        x=s_*(hw-.20); P=np.linspace(-l/2+.28,l/2-.28,n+2)
        for i,y in enumerate(P):
            end=i in(0,n+1); h=zz(y)+.12; q=.25 if end else .18; top=1.18 if end else .86; E=frame((x,y,h),(1,0,0),(0,1,0),(0,0,1)); c_=.05
            lathe(r_,[(q*1.30,-.35),(q*1.30,top-.03),(q*1.14,top)],4,I[K],c=(x,y,h),smooth=False,rot=np.pi/4)
            if end: lathe(r_,[(q*1.02,top-.05),(q*1.05,top+.0),(q*1.34,top+.18),(q*1.50,top+.24),(q*1.50,top+.30)],12 if not lite else 8,I[K],c=(x,y,h)); lite or [sweep(r_,[(-.058,-.03),(.058,-.03),(.034,.030),(-.034,.030)],np.array([(x+np.cos(a)*q*b_,y+np.sin(a)*q*b_,h+top+z_) for b_,z_ in((1.02,-.02),(1.12,.06),(1.30,.16),(1.50,.215))]),I[K],up=(np.cos(a),np.sin(a),.2)) for a in np.arange(16)*np.pi/8]
            else: lathe(r_,[(q*.92,top),(q*.86,top+.05),(q*1.16,top+.11),(q*1.18,top+.15),(q*.72,top+.18),(q*.70,top+.21),(q*1.0,top+.28),(q*1.04,top+.36),(q*.86,top+.45),(q*.45,top+.51),(.01,top+.53)],8 if lite else 12,I[K],c=(x,y,h))
            if i==n+1: continue
            y1=P[i+1]; A0,A1=y+(.24 if end else .17),y1-(.24 if i==n else .17); L=A1-A0; h0,h1=zz(A0)+.12,zz(A1)+.12; c=np.array([0,1.,(h1-h0)/L]); c/=np.linalg.norm(c); G=frame((x,A0,h0),c,(-1.,0,0),np.cross(c,(-1.,0,0))); m=M(); zt=.66
            if lite: box(m,(L/2,0,zt/2),(L,.13,zt),0,I[K])
            else:
                for k in(0,1): u0,u1=L*k/2+.10,L*(k+1)/2-.10; pierced(m,u0,u1,.06,zt,0.,.13,K)
                for u,k in((L/2,1.),(.03,.8),(L-.03,.8)): lathe(m,[(.13*k,.0),(.15*k,.05),(.09*k,.10),(.155*k,.24),(.13*k,.36),(.075*k,.43),(.10*k,.46),(.17*k,.58),(.15*k,zt)],9,I[K],c=(u,0,0),cap=False); box(m,(u,0,zt/2),(.20,.10,zt),0,I[K])
            sweep(m,[(-.13,-.07),(.13,-.07),(.15,.0),(.10,.09),(-.10,.09),(-.15,.0)],np.array([(0,0,zt+.07),(L,0,zt+.07)]),I[K]); r_.merge(m,G)
        for y,d in((P[0],1),(P[-1],-1)):       # crouching beast, chest to the way in
            m=D((-.30,-.40,-.02),(.30,.42,.52),.018); m.E((0,.10,.19),(.185,.26,.185),.05); m.E((0,-.08,.20),(.165,.19,.17),.05); m.E((.03,-.21,.33),(.125,.125,.118),.03); m.E((.04,-.315,.30),(.085,.065,.060),.02); m.two(lambda q:(m.E((q*.14,.17,.09),(.075,.15,.095),.02),m.L((q*.10,-.12,.14),(q*.115,-.27,.04),.060,.050,.02),m.E((.03+q*.105,-.16,.42),(.030,.040,.045),.01),m.E((.035+q*.045,-.325,.345),(.022,.018,.018),.006))); m.L((.0,.30,.12),(.12,.33,.10),.045,.035,.03); m.u(m.box((0,0,.015),(.24,.34,.03),.01),.01)
            r_.merge(solid(m,1.,K,180 if lite else 1700),T((x,y,zz(y)+.12+1.46),rz=0 if d>0 else np.pi))
    for s_ in(-1,1): deck(g,[(-hw+.4,s_*l/2-.16),(hw-.4,s_*l/2-.16),(hw-.4,s_*l/2+.16),(-hw+.4,s_*l/2+.16)],-1.1,zz(l/2)+.05,K)
    for c in(-ac,ac): Q=arc(c,ar,9); grid(g,np.array([[(x,u,z) for u,z in [(c-ar,-deep),*Q,(c+ar,-deep)]] for x in(-hw,hw)]),I['ledger'],smooth=False,flip=False)
    m_=.1675*w; X=(-hw+.50,-m_-.18,-m_+.18,m_-.18,m_+.18,hw-.50); up=(0,.06,.03,.06,0)
    grid(g,np.array([[(x,u,zz(u)-.03) for u in Y] for x in(-hw+.45,hw-.45)]),I['moss' if 'moss' in I else 'duff'],smooth=False)
    for k,(a,b) in enumerate(zip(X[:-1],X[1:])):
        narrow=b-a<.5; V=np.linspace(-l/2,l/2,(7 if lite else 9) if narrow else (11 if lite else 22))
        for i,(u,v) in enumerate(zip(V[:-1],V[1:])):
            U=[a,b] if narrow or lite else [a,*np.clip(np.arange(a+(.55 if i%2 else 1.15)+R.uniform(-.12,.12),b-.45,1.45),a,b),b]
            for p,q in zip(U[:-1],U[1:]): e=.016 if not lite else 0; d=up[k]+R.uniform(-.006,.006); g.add(np.array([(p+e,u+e,zz(u)+d),(q-e,u+e,zz(u)+d),(q-e,v-e,zz(v)+d),(p+e,v-e,zz(v)+d)]),[[0,1,2,3]],[[(p,u),(q,u),(q,v),(p,v)]],I['rawgranite' if not narrow else K],R.random())
    return S
def redpines(at,seed=0):
    """old red pines of the yard. at: [x, y, z of the foot, turn in degrees, size]"""
    from drive import redpine
    def make(lite):
        S=H.Scene()
        for k in range(3): S.lib[f'yardpine{k}']=('m',redpine(lite,seed+k))
        for k in range(3): m=S.lib[f'yardpine{k}'][1]; m.mat=[I['bark'] if q==I['pine'] else q for q in m.mat]
        [S.put(f'yardpine{i%3}',[T((x,y,z),rz=np.radians(a),s=(k,k,k))]) for i,(x,y,z,a,k) in enumerate(at)]; return S
    return make(True),make(False),[]
def _tall(lite,seed,h=11.):
    """pine of a close stand: a long bare trunk with one slow bend, short limbs in the upper third and flat clouds of needles"""
    from drive import fan,rod,branch
    m=M(); R=np.random.default_rng(seed+70); lean=(.9,1.5,.5,2.1)[seed%4]; t=np.linspace(0,1,11); P=np.c_[lean*(1.5*t-.6*t*t)+.16*np.sin(t*5+seed),.26*np.sin(t*4.2+seed*2),-.2+h*.93*t]; q=.19*(1-.66*t); q[0]*=1.4
    if lite: [rod(m,a,b,k,'bogwood' if i<4 else 'flakebark',5) for i,(a,b,k) in enumerate(zip(P[:-1],P[1:],q))]
    else: branch(m,P[:6],q[:6],10,'bogwood',.12,seed); branch(m,P[5:],q[5:],8,'flakebark',.06,seed+1)
    for i in range(17):
        k=.38+.61*(i+.5)/17; p=np.array([np.interp(k,t,P[:,j]) for j in range(3)]); a=i*2.399+seed+R.normal()*.35; l=h*(.33*(1-k)+.095)*R.uniform(.75,1.25); o=np.array([np.cos(a),np.sin(a),0]); n=np.array([-o[1],o[0],0]); u=np.linspace(0,1,3 if lite else 5)[:,None]; B=p+o*l*u+[0,0,l*.22]*u-[0,0,l*.12]*np.sin(np.pi*u)+n*np.sin(u*5+i)*l*.07; w=np.interp(u[:,0],[0,1],[.065,.018])*(1.5-k)
        [rod(m,x,y,v,'flakebark',3) for x,y,v in zip(B[:-1],B[1:],w)] if lite else branch(m,B,w,5,'flakebark',0.,seed+i)
        for c,d in((B[-1],1.),(B[-1]*.5+p*.5+n*l*.26+[0,0,.2],.8),(B[-1]*.6+p*.4-n*l*.28+[0,0,.14],.8)):
            rr=(.40+.15*l)*d
            for _ in range(9 if lite else 62): b=R.uniform(0,6.283); s=np.sqrt(R.random()); fan(m,c+[np.cos(b)*s*rr,np.sin(b)*s*rr,.34*(1-s*s)*R.uniform(.2,1.)],(np.cos(b)*s*.9,np.sin(b)*s*.9,.75),(.44 if lite else .165)*R.uniform(.8,1.2),R)
    return m
def tallpines(at,seed=0):
    """close stand of tall pines. at: [x, y, z of the foot, turn in degrees, size]"""
    def make(lite):
        S=H.Scene()
        for k in range(4): S.lib[f'tallpine{k}']=('m',_tall(lite,seed+k))
        [S.put(f'tallpine{i%4}',[T((x,y,z),rz=np.radians(a),s=(k,k,k))]) for i,(x,y,z,a,k) in enumerate(at)]; return S
    return make(True),make(False),[]
def officers(at):
    """stone officers from before a tomb. at: [x, y, z, turn in degrees]"""
    from namivillage import _officer
    def make(lite): S=H.Scene(); S.lib['officer']=('works',_officer(700 if lite else 9000)); S.put('officer',[T((x,y,z),rz=np.radians(a)) for x,y,z,a in at]); return S
    return make(True),make(False),[]
# ---------------------------------------------------------------- way in
WAY=lambda x:np.interp(x,[4,49.4,75,90],[0,-1.23,-1.75,-2.3])            # height of the yard and of the lawn beside the way in, x metres east of the front
RAMP=lambda x:np.interp(x,[49.4,62.6,76,90],[-1.23,-2.31,-2.75,-2.9])    # height of the way in itself
def slabs_(g,R,x0,x1,y0,y1,a,b,z,mats,lite,e=.012,rough=.004,chip=0.,wild=0.,tone=.5):
    """paving of slabs laid in rows across the way: a along y, b along x; every slab a little higher or lower than the next"""
    n=max(1,int(round((x1-x0)/b))); b=(x1-x0)/n
    for i in range(n):
        u,v=x0+b*i,x0+b*(i+1); m=max(1,int(round((y1-y0)/a))); w=(y1-y0)/m; o=(.5 if i%2 else 0.)+(R.uniform(-.06,.06) if i%2 else 0.)+wild*R.uniform(-.3,.3); Y=np.r_[y0,[y0+w*(j+o) for j in range(m)],y1]; Y=Y[np.r_[True,np.diff(Y)>.12]]; Y[-1]=y1
        for p,q in zip(Y[:-1],Y[1:]):
            d=float(np.clip(R.normal()*rough,-.012,.014)); c=[R.uniform(0,chip) for _ in range(4)]; t=np.array([(u+e+c[0],p+e+c[1],z(u)+d),(v-e-c[2],p+e+c[3],z(v)+d),(v-e-c[1],q-e-c[0],z(v)+d),(u+e+c[3],q-e-c[2],z(u)+d)]); k=I[mats[0] if R.random()<.78 else mats[1]]; r=.5+(R.random()-.5)*tone
            g.add(t,[[0,1,2,3]],[t[:,:2]],k,r)
            if not lite: f=t-[0,0,.05]; g.add(np.r_[t,f],[[1,0,4,5],[2,1,5,6],[3,2,6,7],[0,3,7,4]],None,k,r)
def walled(g,P,top,foot,lite,mat='palestone',t=.34):
    """wall of dressed stone with a broad cap along P; top and foot: heights at both ends of each length"""
    for (p,q),(a,b),(c,d) in zip(zip(P[:-1],P[1:]),top,foot):
        W,L=side(p,q); poly(g,W,[(0,c),(L,d),(L,b),(0,a)],0.,mat)
        if not lite:
            for z in np.arange(max(a,b)-.42,min(c,d),-.38): u0=0 if z>c else L*(c-z)/max(c-d,1e-3); quad(g,W,(u0,-.004,z-.007),(L,-.004,z-.007),(L,-.004,z+.007),(u0,-.004,z+.007),'ledger')
            for k,z in enumerate(np.arange(max(a,b)-.42,min(c,d)-.3,-.38)):
                for u in np.arange(.5+.55*(k%2),L-.1,1.2):
                    if z-.05>c+(d-c)*u/L: quad(g,W,(u-.006,-.004,max(z-.38,c+(d-c)*u/L)),(u+.006,-.004,max(z-.38,c+(d-c)*u/L)),(u+.006,-.004,z),(u-.006,-.004,z),'ledger')
        n=1 if lite else max(1,int(round(L/1.3)))
        for i in range(n): u,v=L*i/n+(.005 if i else 0),L*(i+1)/n-.005; h=a+(b-a)*(i+.5)/n; box(g,((u+v)/2,t/2-.05,h+.02),(v-u,t+.10,.20),0,I[mat],.3+.4*((i*7)%5)/5,T=W)
def _court(lite):
    """the way in: a ramp of dressed slabs that comes down from the yard, a lower court of rough slabs with grass in the joints, parted by two bands of long stones, stepped walls with turf between clipped hedges on the south side, and the sloping lawn of the stone sheep"""
    S=H.Scene(); g=S.g('court'); R=np.random.default_rng(17); y0,y1=46.55,58.7; xa,xb,xc=49.6,62.6,72.7; z=lambda x:float(RAMP(x))
    V=np.array([(42.,42.4,float(WAY(42.))+.012),(xa,42.4,float(WAY(xa))+.012),(xa,62.,float(WAY(xa))+.012),(42.,62.,float(WAY(42.))+.012)]); g.add(V,[[0,1,2,3]],[V[:,:2]],I['plazastone'],.5)
    V=np.array([(41.,62.,float(WAY(41.))+.02),(53.,62.,float(WAY(53.))+.02),(53.,73.,float(WAY(53.))+.02),(41.,73.,float(WAY(41.))+.02)]); g.add(V,[[0,1,2,3]],[V[:,:2]],I['lawn'],.5)
    [grid(g,np.array([[(x,y,z(x)-.022) for y in(y0,y1)] for x in np.linspace(a,b,5)]),I[m],smooth=False) for a,b,m in((xa,xb-.06,'ledger'),(xb-.06,xc,'lawn'))]
    slabs_(g,R,xa+.36,xb-.34,y0,y1,1.8 if lite else .92,.84 if lite else .42,z,('rawgranite','rawgranite'),lite)
    for x in(xa+.17,xb-.17): [g.add(t,[[0,1,2,3]],[t[:,:2]],I['palestone'],R.random()) for p,q in zip(np.linspace(y0,y1,10)[:-1],np.linspace(y0,y1,10)[1:]) for t in [np.array([(x-.16,p+.006,z(x-.16)+.012),(x+.16,p+.006,z(x+.16)+.012),(x+.16,q-.006,z(x+.16)+.012),(x-.16,q-.006,z(x-.16)+.012)])]]
    B=(51.15,55.4)
    for p,q in((y0,B[0]-.19),(B[0]+.19,B[1]-.19),(B[1]+.19,y1)): slabs_(g,R,xb,xc,p,q,1.15,.84,z,('palestone','rawgranite'),lite,.030 if not lite else .02,.010,.035 if not lite else 0.,.5)
    for y in B:
        X=np.linspace(xb,xc,4 if lite else 9); [g.add(t,[[0,1,2,3]],[t[:,:2]],I['palestone'],R.random()) for a,b in zip(X[:-1],X[1:]) for t in [np.array([(a+.008,y-.18,z(a)+.014),(b-.008,y-.18,z(b)+.014),(b-.008,y+.18,z(b)+.014),(a+.008,y+.18,z(a)+.014)])]]
    for y,q in((46.2,49.6),(50.0,54.6),(55.0,59.4)): slabs_(g,R,86.3,91.6,y,q,1.15,.84,z,('palestone','rawgranite'),lite,.030 if not lite else .02,.010,.035 if not lite else 0.,.5)
    grid(g,np.array([[(x,y,z(x)-.020) for y in(46.,59.6)] for x in np.linspace(85.9,91.9,3)]),I['lawn'],smooth=False)
    for p,q,a,b in((85.9,86.3,46.,59.6),(91.6,92.0,46.,59.6)): [g.add(t,[[0,1,2,3]],[t[:,:2]],I['palestone'],R.random()) for c,d in zip(np.linspace(a,b,12)[:-1],np.linspace(a,b,12)[1:]) for t in [np.array([(p,c+.006,z(p)+.016),(q,c+.006,z(q)+.016),(q,d-.006,z(q)+.016),(p,d-.006,z(p)+.016)])]]
    for y in(49.8,54.8): t=np.array([(86.3,y-.18,z(86.3)+.014),(91.6,y-.18,z(91.6)+.014),(91.6,y+.18,z(91.6)+.014),(86.3,y+.18,z(86.3)+.014)]); g.add(t,[[0,1,2,3]],[t[:,:2]],I['palestone'],.5)
    # stepped wall on the south side, turf on each step
    T_=[(48.6,58.5,-1.22),(58.5,63.4,-1.58),(63.4,69.3,-1.80),(69.3,72.7,-2.16)]
    walled(g,[(T_[-1][1],y0)]+[(a,y0) for a,_,_ in T_[::-1]],[(t,t) for *_,t in T_[::-1]],[(z(b)-.06,z(max(a,xa))-.06) for a,b,_ in T_[::-1]],lite)
    for i,(a,b,t) in enumerate(T_):
        V=np.array([(a,43.4,t-.03),(b,43.4,t-.03),(b,y0+.0,t-.03),(a,y0+.0,t-.03)]); g.add(V,[[0,1,2,3]],[V[:,:2]],I['lawn'],.5)
        if i: walled(g,[(a+.02,43.4),(a+.02,y0)],[(T_[i-1][2],)*2],[(t-.1,t-.1)],lite)
    walled(g,[(72.7,43.4),(72.7,y0)],[(-2.16,-2.16)],[(-3.4,-3.4)],lite)
    # dressed walls and grassy floor of the channel on both sides of the bridge
    for y,q in((41.55,47.1),(59.65,64.55)):
        for P_ in([(75.0,y),(75.0,q)],[(83.3,q),(83.3,y)]): walled(g,P_,[(-2.82,-2.82)],[(-5.64,-5.64)],lite)
        V=np.array([(75.,y,-5.58),(83.3,y,-5.58),(83.3,q,-5.58),(75.,q,-5.58)]); g.add(V,[[0,1,2,3]],[V[:,:2]],I['lawn'],.5)
    walled(g,[(83.3,41.55),(75.,41.55)],[(-2.82,-2.82)],[(-5.64,-5.64)],lite); walled(g,[(75.,64.55),(83.3,64.55)],[(-2.82,-2.82)],[(-5.64,-5.64)],lite)
    # the painted guide line and the two red bands across the yard
    for Q_,w,m in(([(6,68),(13,68),(23.9,57.4),(33.5,48.4),(41.4,40.9),(49.5,32.5),(58.8,25.8),(64,21)],.30,'yellow'),([(27.7,58.),(44.7,40.8),(60.9,27.)],.75,'redpaver'),([(48.1,42.1),(56.6,35.5),(64.3,29.1)],.75,'redpaver')):
        Q_=np.array(Q_,float); s_=np.r_[0,np.cumsum(np.linalg.norm(np.diff(Q_,axis=0),axis=1))]; u=np.linspace(0,s_[-1],max(2,int(s_[-1]/(6. if lite else 3.)))+1); C=np.c_[np.interp(u,s_,Q_[:,0]),np.interp(u,s_,Q_[:,1])]; D=np.gradient(C,axis=0); D/=np.linalg.norm(D,axis=1)[:,None]; n=np.c_[-D[:,1],D[:,0]]*w/2
        for a,b,c,d in zip(C[:-1]-n[:-1],C[1:]-n[1:],C[1:]+n[1:],C[:-1]+n[:-1]): v=np.array([(*q,float(WAY(q[0]))+.175+(.01 if m=='yellow' else 0)) for q in(a,b,c,d)]); g.add(v,[[0,1,2,3]],[v[:,:2]],I[m],.5)
    # lawn of the sheep: a skin over the ground with a low kerb toward the walk
    Q=[(56.3,42.8),(68.3,31.3),(78.,35.8),(77.,43.0),(72.7,43.6),(58.4,43.6)]; f=lambda x:float(WAY(x))+.03
    from shapely.geometry import Polygon,box as rect
    A=Polygon(Q); s=2.2
    for x in np.arange(56.,79.,s):
        for y in np.arange(31.,44.,s):
            c=A.intersection(rect(x,y,x+s,y+s))
            if c.is_empty or c.geom_type!='Polygon' or c.area<.02: continue
            v=np.array(c.exterior.coords[:-1]); v=v if c.exterior.is_ccw else v[::-1]; v=np.array([(a,b,f(a)+.03*np.sin(a*.7+b*.5)) for a,b in v]); g.add(v,[list(range(len(v)))],[v[:,:2]],I['lawn'],.5)
    for p,q in zip(Q[:3],Q[1:4]): W,L=side(p,q); poly(g,W,[(0,f(p[0])-1.7),(L,f(q[0])-1.7),(L,f(q[0])+.02),(0,f(p[0])+.02)],0.,'palestone')
    return S
# ---------------------------------------------------------------- neighbour
def panes(g,W,x0,x1,z0,z1,nx,nz,lite,y=0.,o=0):
    """glass wall of nx by nz sheets, each with a number of its own so that it leans and mirrors its own way; slim caps over the joints"""
    V=np.array([(x0,y,z0),(x1,y,z0),(x1,y,z1),(x0,y,z1)],float); g.add(V@W[:3,:3].T+W[:3,3],[[0,1,2,3]],[[(o,0),(o+nx,0),(o+nx,nz),(o,nz)]],I['coatedglass'],.35)
    if not lite: [bump(g,W,x-.022,x+.022,z0,z1,.035,'darkbronze',y) for x in np.linspace(x0+.022,x1-.022,nx+1)]; [bump(g,W,x0,x1,z-.018,z+.018,.025,'darkbronze',y) for z in np.linspace(z0+.018,z1-.018,nz+1)]
def _cafe(lite,h=15.2,lo=2.4):
    """office block beside the way in: a folded wall of coated glass ten sheets high over a recessed ground floor, and walls of long thin bricks with two large windows. Corners in metres from the west one"""
    S=H.Scene(); g=S.g('b'); P=np.array([(0,0),(8.8,-8.3),(13.9,-2.0),(27.5,-1.3),(34.7,-7.9),(47.4,4.1),(22.6,25.6)]); E=[(p,q) for p,q in zip(P,np.roll(P,-1,0))]; B='umberbrick'
    def brick(W,x0,x1,z0,z1,O=()): wall(g,W,x0,x1,z0,z1,list(O),B,.16)
    def base(W,x0,x1):   # open front of the cafe under the glass, set back behind a dark canopy of hanging tiles
        quad(g,W,(x0,1.3,-1.2),(x1,1.3,-1.2),(x1,1.3,lo),(x0,1.3,lo),'glass',.4); n=max(1,round((x1-x0)/2.9)); [bump(g,W,x-.05,x+.05,-.6,lo-1.,.06,'darkbronze',1.3) for x in np.linspace(x0+.05,x1-.05,2*n+1)]; [bump(g,W,x-.28,x+.28,-1.2,lo,.5,B,1.4) for x in np.linspace(x0+.3,x1-.3,n+1)]; bump(g,W,x0,x1,lo-.75,lo-.60,.08,'darkbronze',1.3)
        V=np.array([(x0,1.3,lo-.02),(x1,1.3,lo-.02),(x1,0,lo-.02),(x0,0,lo-.02)],float); g.add(V@W[:3,:3].T+W[:3,3],[[0,1,2,3],[3,2,1,0]],None,I['blackmetal'],.4)
        if lite: V=np.array([(x0,-1.25,lo-1.),(x1,-1.25,lo-1.),(x1,.05,lo-.08),(x0,.05,lo-.08)],float); g.add(V@W[:3,:3].T+W[:3,3],[[0,1,2,3]],None,I['blackmetal'],.4); return
        R=np.random.default_rng(3)
        for k in range(4):
            for x in np.arange(x0+.24+.24*(k%2),x1-.1,.48): box(g,(x,-1.22+.40*k,lo-.92+.235*k),(.43,.035,.40),0,I['blackmetal' if R.random()<.7 else 'postdark'],T=W@T((0,0,0)),jit=.02)
        [rod(g,(W@[x,0,lo-.1,1])[:3],(W@[x,-1.25,lo-.9,1])[:3],.022,'blackmetal',4) for x in np.linspace(x0+.2,x1-.2,n+2)]
    def sill(W,x0,x1): bump(g,W,x0,x1,lo-.05,lo+.30,.10,'sheetgrey')
    for i,nx,o in((0,8,0),(1,5,20),(2,9,40)):
        W,L=side(*E[i]); panes(g,W,0,L,lo+.3,h,nx,10,lite,o=o); sill(W,-.03,L+.03); base(W,0,L) if i else brick(W,0,L,-1.2,lo)
    W,L=side(*E[3]); panes(g,W,0,2.45,lo+.3,h,2,10,lite,o=60); sill(W,0,2.5); brick(W,0,2.45,-1.2,lo); bump(g,W,2.45,3.05,lo,h,.04,'darkgranite'); brick(W,2.45,L,-1.2,lo); brick(W,3.05,L,lo,h)   # the glass turns the corner, then brick
    for x0,x1,z0,z1,m_ in((3.8,4.5,3.3,3.7,'blackmetal'),(4.8,5.3,3.6,4.05,'plumpanel'),(5.6,6.0,2.65,3.6,'postred'),(4.8,5.4,2.85,3.15,'cleanwhite'),(3.8,4.2,2.4,3.0,'sheetgrey'),(4.3,5.0,2.2,2.8,'creampaint')): bump(g,W,x0,x1,z0+.35,z1+.35,.14,m_)
    bump(g,W,4.1,7.9,2.05,2.40,.9,'blackmetal'); [bump(g,W,x-.14,x+.14,-1.2,2.05,.9,'blackmetal') for x in(4.24,7.76)]; quad(g,W,(4.38,-.05,-.45),(7.62,-.05,-.45),(7.62,-.05,2.05),(4.38,-.05,2.05),'glass',.4); bump(g,W,5.97,6.03,-.45,2.05,.05,'darkbronze',-.05)
    W,L=side(*E[4]); w=7.6; c=2.6+w/2   # the street side: five sheets across, two rows above, seven below
    O=[hole(c,h-13.1-1.3,w,h-5.7),hole(c,h-3.9,w,h-1.3)]; brick(W,0,L,-1.2,h-4.8,O[:1]); brick(W,0,L,h-4.8,h,O[1:])
    for o,k,nz in((O[0],80,6),(O[1],90,2)): a,b=o['x']-w/2,o['x']+w/2; panes(g,W,a,b,o['s'],o['t'],5,nz,lite,.14,o=k); [bump(g,W,x-.05,x+.05,o['s'],o['t'],.10,'darkbronze',.14) for x in(a+.05,b-.05)]; [bump(g,W,a,b,z-.05,z+.05,.10,'darkbronze',.14) for z in(o['s']+.05,o['t']-.05)]
    for i,at in((5,(.22,.52,.82)),(6,(.15,.38,.62,.85))):
        W,L=side(*E[i])
        for z0,z1 in((-1.2,lo),(lo,h-6.5),(h-6.5,h)): X=[hole(L*v,z0+1.6,3.,z1-1.3) for v in at] if z0>0 else []; brick(W,0,L,z0,z1,X); [panes(g,W,o_['x']-1.5,o_['x']+1.5,o_['s'],o_['t'],2,2,True,.14,o=100+10*i+j) for j,o_ in enumerate(X)]
    # lower stair wing along the back wall, with a glazed landing on top of its street end
    d=(P[6]-P[5])/np.linalg.norm(P[6]-P[5]); n_=np.array([-d[1],d[0]])*-1; t_=h-1.7; Q=np.array([P[5],P[5]+n_*3.1,P[6]+n_*3.1,P[6]])
    for p,q in zip(Q[:-1],Q[1:]): W,L=side(p,q); brick(W,0,L,-1.2,t_); bump(g,W,-.05,L+.05,t_,t_+.14,.08,'redpaver'); quad(g,W,(0,0,t_+.14),(L,0,t_+.14),(L,.35,t_+.14),(0,.35,t_+.14),'redpaver')
    deck(g,Q,t_-.3,t_-.25,'zincwhite'); C=np.array([P[5]-d*-.2,P[5]+n_*2.9+d*.2,P[5]+n_*2.9+d*4.6,P[5]+d*4.6])
    for p,q in zip(C,np.roll(C,-1,0)): W,L=side(p,q); panes(g,W,0,L,t_+.1,t_+3.3,max(1,round(L/1.5)),2,lite,o=130); [bump(g,W,np.clip(x,.06,L-.06)-.06,np.clip(x,.06,L-.06)+.06,t_,t_+3.4,.05,'sheetgrey') for x in(0,L)]; bump(g,W,-.1,L+.1,t_+3.3,t_+3.55,.10,'sheetgrey'); bump(g,W,0,L,t_+1.6,t_+1.72,.05,'sheetgrey')
    deck(g,C,t_+3.5,t_+3.55,'creamstone')
    # roof: a rosy coping, a grey upstand, troughs of low shrubs, pale floor
    for i,(p,q) in enumerate(E):
        W,L=side(p,q); bump(g,W,-.03,L+.03,h,h+.14,.06,'redpaver'); quad(g,W,(0,0,h+.14),(L,0,h+.14),(L,.38,h+.14),(0,.38,h+.14),'redpaver'); quad(g,W,(L,.38,h+.14),(0,.38,h+.14),(0,.38,h-.9),(L,.38,h-.9),'sheetgrey')
        if i in(0,6,5,3): a,b=(1.,L-1.) if i!=3 else (3.4,L-.6); box(g,((a+b)/2,1.25,h-.62),(b-a,.10,.72),0,I['sheetgrey'],T=W); box(g,((a+b)/2,.80,h-.45),(b-a,.80,.10),0,I['duff'],T=W); _hedge(g,W,a,b,.80,h-.42,lite,i)
    deck(g,P,h-.95,h-.9,'zincwhite'); box(g,(24.,14.,h-.35),(6.4,2.8,1.1),0,I['sheetgrey']); [box(g,(x,2.4,h-.45),(1.0,.45,.9),0,I['cleanwhite']) for x in(35.2,36.6)]; box(g,(33.2,1.2,h-.15),(2.2,1.,.07),0,I['agedwood']); [box(g,(33.2+a_,1.2+b_,h-.5),(.07,.07,.7),0,I['agedwood']) for a_ in(-1.,1.) for b_ in(-.42,.42)]; return S
def _hedge(g,W,a,b,y,z,lite,seed):
    """low loose shrubs in a trough"""
    from cheongnam import tuft
    R=np.random.default_rng(seed)
    for _ in range(int((b-a)*(14 if lite else 70))): x=R.uniform(a+.1,b-.1); tuft(g,W[:3,:3]@np.array([x,y+R.uniform(-.34,.34),z+R.uniform(.0,.42)*(1+.5*np.sin(x*2.1))])+W[:3,3],.20 if lite else .10,'sprig' if R.random()<.6 else 'boxsprig',R)
def clump(S,name,n,size,r,mats,R):
    """handful of leaves as a library piece, laid out in an ellipsoid of half axes r; set many times over"""
    from cheongnam import tuft
    m=M()
    for _ in range(n): q=R.normal(size=3); q*=R.random()**.33/np.linalg.norm(q); tuft(m,q*np.array(r),size*R.uniform(.8,1.2),mats[0] if R.random()<mats[2] else mats[1],R)
    S.lib[name]=('m',m); return name
def _terrace(lite):
    """stone-walled bank beside the approach, grown over with creeper, with its slatted fence; behind it the terrace of six-sided stones, heaped stools, a clipped hedge and red maples"""
    S=H.Scene(); g=S.g('b'); R=np.random.default_rng(21); W,L=side((-11.6,0.),(11.2,0.)); zt=.55; O_=[(-11.6,0),(11.2,0),(23.6,2.2),(23.2,13.),(21.,14.8),(14.6,21.5),(1.,20.5),(-4.1,14.8),(-9.,8.)]; D=np.array([(-4.,3.2),(11.2,3.2),(22.9,4.2),(22.6,12.8),(20.6,14.6),(14.4,21.),(1.4,20.),(-3.4,14.)])
    deck(g,O_,-2.6,zt-.06,'duff','rawgranite'); deck(g,D,zt-.08,zt,'tanstone' if lite else 'duff')
    bump(g,W,0,L,zt-.06,zt+.06,.06,'oldgranite'); bump(g,W,0,L,zt-.06,zt+.06,.35,'oldgranite',.35); k_=1 if lite else 3; kind=lambda s,i:f'{s}{i%k_}'; F={s:[] for s in('ivy','bush','maple','pale')}; mix=('boxsprig','sprig',.88)
    for i in range(k_): clump(S,f'ivy{i}',16 if lite else 64,.13 if lite else .066,(.30,.07,.30),mix,R); clump(S,f'bush{i}',20 if lite else 95,.20 if lite else .092,(.50,.42,.42),mix,R); clump(S,f'maple{i}',20 if lite else 150,.19 if lite else .080,(.72,.72,.25),('redsprig','redsprig',1.),R); clump(S,f'pale{i}',20 if lite else 130,.17 if lite else .075,(.52,.52,.30),('sprig','boxsprig',.85),R)
    # slatted fence on top and creeper down the face, on the sides that show
    from scipy.ndimage import gaussian_filter as gf
    for k,(p_,q_,y0,u0,low) in enumerate((((-11.6,0.),(11.2,0.),2.9,.38,-2.1),((11.2,0.),(23.6,2.2),.14,0.,-2.5),((23.6,2.2),(23.2,13.),.14,0.,-2.5))):
        V,l=side(p_,q_); box(g,(l*(1+u0)/2,y0,zt+.62),(l*(1-u0),.05,1.24),0,I['timber'],T=V) if lite else [box(g,(x,y0,zt+.62),(.085,.035,1.24),0,I['timber'],T=V) for x in np.arange(l*u0+.06,l,.125)]
        lite or [box(g,(l*(1+u0)/2,y0+.05,zt+z),(l*(1-u0),.05,.08),0,I['timber'],T=V) for z in(.25,1.0)]
        nu,nz=max(3,int(l/(.9 if lite else .30))),5 if lite else 12; n_=gf(R.normal(size=(nu+1,nz+1)),(2.2,1.2) if not lite else .8); n_/=n_.std(); X=np.linspace(0,l,nu+1); Z=np.linspace(low,zt+.10,nz+1); cover=(1.45*np.clip(X/l*6-.3,0,1)[:,None] if k==0 else 1.3)+.45*((Z-low)/(zt-low))[None]-.40+.42*n_; d=np.clip(cover,-.5,1)*.16
        grid(g,np.array([[V[:3,:3]@np.array([x,-d[a_,b_],z])+V[:3,3] for b_,z in enumerate(Z)] for a_,x in enumerate(X)]),I['hedgegreen'],smooth=not lite)
        place=lambda s,x,y,z,sc: F[s].append(V@T((x,y,z))@frame((0,0,0),*(lambda a:((np.cos(a),0,np.sin(a)),(0,1,0),(-np.sin(a),0,np.cos(a))))(R.uniform(0,6.28)))@T((0,0,0),s=(sc,1.,sc)))
        for x in np.arange(.1,l,.34):
            for z in np.arange(low,zt+.12,.33):
                u,v=x+R.uniform(-.14,.14),z+R.uniform(-.13,.13); i,j=min(nu,int(u/l*nu+.5)),int(np.clip((v-low)/(zt+.1-low)*nz+.5,0,nz))
                if 0<u<l and cover[i,j]>-.02: place('ivy',u,-max(d[i,j],0)-.03,v,R.uniform(.85,1.25))
        for c_ in np.arange(l*u0+.8,l,2.5): [place('ivy',c_+R.normal()*.32,y0-.08,zt+R.uniform(-.1,1.28),R.uniform(.7,1.15)) for _ in range(int(R.uniform(4,11)))]     # clumps that have climbed the fence
    for x in np.arange(2.8,L,.55): [F['bush'].append(W@T((x+R.uniform(-.2,.2),y+R.uniform(-.15,.15),zt+.34),rz=R.uniform(0,6.3),s=(1,1,R.uniform(.8,1.5)))) for y in(.75,1.5,2.25)]
    # paving of six-sided stones with a few cells left open for plants, and stools of the same shape heaped in steps
    inside=lambda c,D:bool(np.sum(((D[:,1]>c[1])!=(np.roll(D[:,1],-1)>c[1]))&(c[0]<(np.roll(D[:,0],-1)-D[:,0])*(c[1]-D[:,1])/(np.roll(D[:,1],-1)-D[:,1]+1e-9)+D[:,0]))%2); r0=.40
    def hexa(c,r,z,mat,rn,foot=None):
        V=np.array([(c[0]+r*np.cos(q),c[1]+r*np.sin(q),z) for q in np.arange(6)*np.pi/3]); f=[[0,1,2,3],[0,3,4,5]]; g.add(V,f,[[tuple(V[i][:2]) for i in q] for q in f],I[mat],rn)
        if foot is not None: B=V*[1,1,0]+[0,0,foot]; [g.add(np.array([B[i],B[(i+1)%6],V[(i+1)%6],V[i]]),[[0,1,2,3]],[[(0,0),(r,0),(r,z-foot),(0,z-foot)]],I[mat],rn) for i in range(6)]
    heaps=((10.5,6.5,2.6),(7.,11.5,2.0),(15.5,9.,2.2),(1.5,8.5,1.6),(19.,6.8,1.8))
    for i in range(-8,40):
        for j in range(4,32):
            c=(1.5*r0*i,np.sqrt(3)*r0*(j+.5*(i%2)))
            if not inside(c,D): continue
            e=min(np.hypot(c[0]-x,c[1]-y)/w for x,y,w in heaps); q=R.random()
            if e<1 and q<.72: hexa(c,r0*.97,zt+.14+.15*int(3.9*(1-e)*R.uniform(.6,1.1)+.3),'tanstone',R.random(),zt); continue
            if q>.90 or (e<1.35 and q>.72): hexa(c,r0*.92,zt+.012,'hedgegreen',R.random()); F['ivy'].append(T((*c,zt+.07))@frame((0,0,0),(1,0,0),(0,0,1),(0,-1,0))); continue
            if not lite: hexa(c,r0*.955,zt+.02+R.uniform(0,.012),'tanstone',R.random())
    # clipped hedge up the west side, maples and pale shrubs behind it
    A=np.array([(-10.9,1.),(-8.3,7.6),(-4.6,13.6)]); L_=np.r_[0,np.cumsum(np.linalg.norm(np.diff(A,axis=0),axis=1))]
    for u in np.arange(0,L_[-1],.42): p=np.array([np.interp(u,L_,A[:,k]) for k in(0,1)]); [F['bush'].append(T((p[0]+x+R.uniform(-.1,.1),p[1]-x*.4+R.uniform(-.1,.1),zt+z),rz=R.uniform(0,6.3),s=(.8,.8,.8))) for x,z in((-.55,.35),(-.5,1.0),(-.28,1.6),(.28,1.6),(.5,1.0),(.55,.35))]
    for x,y,w,h_,mt,sd in((-4.,10.6,1.9,3.1,'maple',1),(-6.1,7.4,1.5,2.5,'maple',2),(-2.6,13.4,1.5,2.9,'maple',3),(-6.3,3.9,1.1,2.3,'pale',4),(13.6,16.5,1.4,2.6,'pale',5),(21.6,10.6,1.2,2.7,'pale',6)):
        Q=np.random.default_rng(sd); top=np.array([x+.2,y,zt+h_*.45]); rod(g,(x,y,zt-.1),top,.07,'bogwood',5)
        for i in range(11): a_=i*2.4; r_=w*Q.uniform(.30,.85); c=np.array([x+r_*np.cos(a_),y+r_*np.sin(a_),zt+h_*Q.uniform(.55,.98)]); rod(g,top,c,.025,'bogwood',4); F[mt].append(T(c,rz=Q.uniform(0,6.3),s=(w*.62,w*.62,1.)))
    for s,Q in F.items(): [S.put(f'{s}{i}',Q[i::k_]) for i in range(k_) if Q[i::k_]]
    m=M(); lathe(m,[(1.75,2.25),(1.2,2.52),(.55,2.76),(.50,2.78)],8,I['cleanwhite'],cap=False,smooth=False); lathe(m,[(.50,2.78),(1.75,2.23)],8,I['plasterd'],cap=False,smooth=False); lathe(m,[(.62,2.86),(.0,3.05)],8,I['cleanwhite'],cap=False,smooth=False); lathe(m,[(.03,0),(.03,2.95)],6,I['steel'],cap=False); lathe(m,[(.30,0),(.30,.10)],8,I['steel']); lathe(m,[(.55,.70),(.55,.74)],10,I['pine']); S.lib['terraceshade']=('m',m); S.put('terraceshade',[T((x,y,zt),rz=x) for x,y in((7.5,4.9),(6.,8.4),(1.,11.),(5.2,13.),(9.2,10.4),(12.4,8.4),(2.6,6.4),(15.6,12.6),(17.6,7.6),(10.6,15.4))]); return S
MAKE=dict(tallpines=tallpines,steelfront=front,steelrows=back,clockpillar=both(pillar,[pt('clockpillar',.62,0,4.2)]),citymap=both(citymap,[pt('citymap',0,0,.1,(0,0,1))]),bellstones=both(lumps),stonebeast=both(beast),clipbed=both(shrubbed),
    streetcar=both(_tram,[pt('streetcar',0,-1.3,2.2,(0,-1,0))]),gamesbus=both(_bus,[pt('gamesbus',0,-1.1,1.6,(0,-1,0))]),gateparts=both(_parts,[pt('gateparts',0,-.6,2.2,(0,-1,0))]),streambridge=both(_stream,[pt('streambridge',8.6,0,.9,(1,0,0))]),
    farewell=both(_farewell),redpines=redpines,officers=officers,cafeblock=both(_cafe),cafebank=both(_terrace),wayin=both(_court,[pt('wayin',56.,52.8,-1.7,(0,0,1))]))
