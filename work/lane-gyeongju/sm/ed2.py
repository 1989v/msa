import os,json
def sub(p,pairs):
    s=open(p).read()
    for a,b in pairs:
        n=s.count(a); assert n==1,(n,p,a[:100]); s=s.replace(a,b)
    open(p,'w').write(s)
D='../../src/pages/place/tour3d/diorama/'
sub(D+'palette.ts',[("shadenet: [72, 132, 88]","shadenet: [86, 128, 94]"),("terracotta: [138, 90, 76], rosestone: [158, 134, 126], roofpaint: [70, 128, 78], tarpblue: [26, 58, 158]","terracotta: [134, 96, 84], rosestone: [150, 134, 128], roofpaint: [84, 120, 80], tarpblue: [14, 42, 132]")])
sub(D+'surface.glsl.ts',[("uSky*diffuseColor.rgb*.60;   // and through shade cloth","uSky*diffuseColor.rgb*.50;   // and through shade cloth")])
sub('seomun.py',[
 # boards that can be read from both ways along the street
 ("board(g,W,0,0,.72,r.uniform(1.3,2.3),k,True,up=True,deep=.14); k2=np.random.default_rng(3); bx(g,(0,.075,0),(.70,.02,1.2),'cleanwhite',W)","e_=int(k.integers(1<<30)); hh=float(k.uniform(1.3,2.3)); [board(g,W@T(rz=q),0,0,.72,hh,np.random.default_rng(e_),True,up=True,deep=.08) for q in(0,np.pi)]"),
 ("board(g,W@T((x,-.65,0),rz=np.pi/2),0,z*0+low+1.9,.9,2.3,k,fine,up=True,deep=.2); bx(g,(x-.1,-.65,low+1.9),(.02,.9,2.3),'cleanwhite',W)","e_=int(k.integers(1<<30)); [board(g,W@T((x,-.65,0),rz=q),0,low+1.9,.9,2.3,np.random.default_rng(e_),fine,up=True,deep=.1) for q in(np.pi/2,-np.pi/2)]"),
 ("W=T((X-5.,-Y-.3,0)); bx(g,(0,-1.6,.45)","W=T((X-5.,-Y-1.9,0)); bx(g,(0,.85,3.9),(9.2,1.9,6.2),'sheetgrey',W); bx(g,(0,-1.6,.45)"),
 ("word(g,V,'지구',cx-2.55,23.55,1.40","word(g,V,'지구',cx-2.72,23.55,1.34"),("word(g,V,'종합상가',cx+2.25,23.55,1.40","word(g,V,'종합상가',cx+2.42,23.55,1.34"),
 (".26,I['yellow'],rnd=.7)",".26,I['boomyellow'],rnd=.7)"),
 ("lathe(m,[(q,0),(q,.24),(q*.9,.25)],8 if fine else 5","lathe(m,[(q,0),(q,.24),(q*.9,.25)],12 if fine else 5"),("lathe(m,[(q*.88,.215),(0,.225)],8 if fine else 5","lathe(m,[(q*.88,.215),(0,.225)],12 if fine else 5"),
 ("lathe(m,[(.17,0),(.13,.40),(.15,.42),(0,.43)],7 if fine else 4","lathe(m,[(.17,0),(.13,.40),(.15,.42),(0,.43)],10 if fine else 4"),
 ("bx(m,(.5,.45,1.72),(.62,.03,.46),'rosepaint' if v%2 else 'cleanwhite'); bx(m,(.5,.43,1.72),(.44,.01,.24),'cleanwhite' if v%2 else 'navy')","[board(m,T((.5,.45,1.72),rz=q),0,0,.64,.40,np.random.default_rng(v*5+2),True,deep=.02,trade=4) for q in(0,np.pi)]"),
 ("bx(m,(.95,-.45,.62),(.26,.02,.20),'yellow')","bx(m,(.95,-.45,.62),(.26,.02,.20),'yellow')"),
 ('"""surface of the lanes of a market. rings: [outline, [the blocks that stand in it]];','"""surface of the lanes of a market. rings: [outline, [the blocks that stand in it], material];'),("[lid(g,q,z,mat,holes) for q,holes in rings]","[lid(g,q,z,m,holes) for q,holes,m in rings]"),("def streetfloor(rings,z=.05,mat='tarmac',lines=()):","def streetfloor(rings,z=.05,lines=()):")])
p=os.path.expandvars('$S')+'/sm/sm.py'
sub(p,[
 ("fc=A_([-20.,40.]); rings=[[r2(A_(p.exterior.coords)[:-1]-fc),[r2(A_(h.coords)[:-1]-fc) for h in p.interiors if Polygon(h).area>6]] for p in getattr(ST,'geoms',[ST])]","fc=A_([-20.,40.]); RB=RD.buffer(9.6,cap_style=2); rings=[[r2(A_(p.exterior.coords)[:-1]-fc),[r2(A_(h.coords)[:-1]-fc) for h in p.interiors if Polygon(h).area>6],m] for G_,m in((ST.intersection(RB),'tarmac'),(ST.difference(RB),'concrete')) for p in getattr(G_,'geoms',[G_]) if p.area>1]"),
 ("side_(north_,'cccb',.06,1)","side_(north_,'ccccccs',.02,1,.01,.99)"),("side_(south,'cccs',.05,2)","side_(south,'cccccb',.02,2,.01,.99)"),("side_(west,'cbcs',.06,3)","side_(west,'cccccs',.02,3,.01,.99)"),("side_(east,'ccbs',.06,4)","side_(east,'cccccb',.02,4,.01,.99)"),
 ("mat='litter',up=.08,cell=3.)","mat='duff',up=.08,cell=3.),*[dict(ring=ccw(q).tolist(),mat='lawn',up=.13,cell=3.) for q in WEED]"),
 (".coords)[:-1],80,.22,'broadleaved',2.]",".coords)[:-1],240,.13,'broadleaved',2.]"),
 ("rt=np.random.default_rng(12); tree=[]","rt=np.random.default_rng(12); tree=[]; blob=lambda c,a,b,t:r2([c+np.array([a*np.cos(u)*(1+.2*np.sin(3*u+t)),b*np.sin(u)*(1+.16*np.cos(2*u+t))]) for u in np.linspace(0,2*np.pi,22)[:-1]]); WEED=[blob(Z2(x,y),a,b,t) for x,y,a,b,t in((880,700,16,12,0),(460,420,13,15,1),(1150,840,10,9,2),(700,330,15,7,3),(1180,420,9,13,4),(420,860,12,8,5))]")])
