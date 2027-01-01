import os
S=os.environ['S']; p='lotteworld.py'; t=open(p).read()
def r(a,b):
    global t; assert t.count(a)==1,(t.count(a),a[:90]); t=t.replace(a,b)
i=t.index('def _theatre'); h,t=t[:i],t[i:]
r("def mass(P,z1,roof='slatealu',rim=.9,cor=()):","def mass(P,z1,roof='slatealu',rim=.9,cor=(),z0=-.6):")
r("quad(g,W,(0,0,-.6),(l,0,-.6),(l,0,z1),(0,0,z1),STONE)","quad(g,W,(0,0,z0),(l,0,z0),(l,0,z1),(0,0,z1),STONE)")
r("mass(low,27.5,cor=((25.8,.7,.55),(23.9,.25,.2),(16.2,.6,.4),(12.2,.5,.3)))","""mass(low,27.5,cor=((25.8,.7,.55),(24.3,.25,.2),(16.0,.65,.75),(15.2,.8,1.05),(14.4,.8,.8)),z0=14.4)
    inn=ccw(np.array(Polygon(low).buffer(-GAL,join_style=2).exterior.coords)[:-1]); k=int(np.argmin(np.hypot(*(inn-np.array(low[0])).T))); inn=np.roll(inn,-k,0)       # street level: the walls stand back under the storey above, which rests on pairs of piers
    for i in range(4): W,l=face(inn[i],inn[(i+1)%4]); quad(g,W,(0,0,-.6),(l,0,-.6),(l,0,14.4),(0,0,14.4),STONE)
    flat(g,low,14.4,'parksoffit',False)""")
a=t.index("    for a,b,nw,ends in((low[0],low[1],5,True)"); b=t.index("    for a,b,nb in((up[0],up[1],5)")
t=t[:a]+"""    def pier(W,x,w=.72,y=.45): box(g,(x,y,9.3),(w,.78,10.2),0,I[STONE],.5,T=W); box(g,(x,y,5.3),(w+.24,1.0,1.3),0,I[STONE],.5,T=W) if not lite else None; box(g,(x,y,13.9),(w+.24,1.0,.7),0,I[STONE],.5,T=W) if not lite else None
    for a,b,i0,XS,ends in((low[0],low[1],0,[3.45+6.28*i for i in range(5)],True),(low[1],low[2],1,[6.6,12.,17.3,22.6,28.],False)):
        W,l=face(a,b); V,lv_=face(inn[i0],inn[i0+1]); w=3. if ends else 2.5; st=XS[1]-XS[0]
        for x in XS: arch(W,x,17.3,w,23.5,1.5 if ends else 1.15); raised(g,W,x-.3,x+.3,23.45,24.3,.34,STONE); [raised(g,W,x+u-.3,x+u+.3,26.55,27.05,.64,STONE) for u in(-2.1,0,2.1) if not lite]
        for x in [XS[0]-st/2]+[q+st/2 for q in XS]: raised(g,W,x-.45,x+.45,17.,25.,.24,STONE); raised(g,W,x-.6,x+.6,24.5,25.1,.36,STONE); [pier(W,x+e*.52) for e in(-1,1)]
        pier(W,.55,.9); pier(W,l-.55,.9)
        if ends: raised(g,W,l-4.9,l-1.3,17.3,23.5,.16,STONE); quad(g,W,(l-4.6,-.2,17.6),(l-1.6,-.2,17.6),(l-1.6,-.2,23.2),(l-4.6,-.2,23.2),D)
        else: [(raised(g,W,x-.65,x+.65,z-.15,z+1.15,.14,STONE),quad(g,W,(x-.47,-.17,z),(x+.47,-.17,z),(x+.47,-.17,z+1.),(x-.47,-.17,z+1.),D)) for x in(2.,32.6) for z in(17.2,22.5)]
        # in the shade behind the piers: glass all along the gallery by the road, three arched doors towards the square
        for x in XS:
            x-=GAL
            if not ends and x in(XS[1]-GAL,XS[2]-GAL,XS[3]-GAL): arch(V,x,4.9,2.7,11.3,1.3)
            elif ends or x<5: poly(g,V,[(x-1.9,4.9),(x+1.9,4.9),(x+1.9,11.4),(x-1.9,11.4)],-.05,D); [raised(g,V,x+u-.07,x+u+.07,4.9,11.4,.12,'inkmetal') for u in(-1.9,-.65,.65,1.9) if not lite]
            else: poly(g,V,[(x-.6,7.6),(x+.6,7.6),(x+.6,8.9),(x-.6,8.9)],-.05,D)
        if not ends:       # forecourt: pale squares between dark bands, as far as the kerb
            lay=lambda x0,x1,y0,y1,e,m:g.add(np.array([(x0,y1,ZP+e),(x0,y0,ZP+e),(x1,y0,ZP+e),(x1,y1,ZP+e)])@W[:3,:3].T+W[:3,3],[[0,1,2,3]],[[(x0,y1),(x0,y0),(x1,y0),(x1,y1)]],I[m],.5)
            Q=[(-.9,GAL),(-.9,.4),(-.2,-1.9),(1.3,-3.7),(3.4,-4.8),(8.,-5.2),(20.,-5.6),(27.,-5.6),(30.5,-5.),(30.5,GAL)]; flat(g,np.array([(*q,0.) for q in Q])@W[:3,:3].T[:,:2]+W[:2,3],ZP,'blockpaver'); u=np.array([(*q,ZP) for q in Q]); [g.add(np.array([(*p[:2],ZP-1.5),(*q[:2],ZP-1.5),q,p])@W[:3,:3].T+W[:3,3],[[0,1,2,3]],None,I['granite'],.5) for p,q in zip(u,u[1:])]
            [lay(x-.28,x+.28,-4.2 if x<4 else -5.2,GAL,.02,'darkpaver') for x in(2.7,7.45,12.3,17.1,22.,26.2)]; [lay(x0,x1,y-.28,y+.28,.02,'darkpaver') for y,x0,x1 in((.5,-.6,30.),(-3.7,1.6,30.))]
            bed=[(25.4,.3),(25.4,-1.4),(27.,-3.2),(30.3,-3.9),(34.4,-3.9),(34.4,.3)]; fb=np.array([(*q,0.) for q in bed])@W[:3,:3].T[:,:2]+W[:2,3]; flat(g,fb,ZP+.28,'lawn'); u=np.array([(*q,ZP+.3) for q in bed]); [g.add(np.array([(*p[:2],ZP-1.5),(*q[:2],ZP-1.5),q,p])@W[:3,:3].T+W[:3,3],[[0,1,2,3]],None,I['granite'],.5) for p,q in zip(u,u[1:])]
"""+t[b:]
r("def _theatre(lite):","GAL,ZP=1.9,4.95      # how far the street level stands back, height of the forecourt\ndef _theatre(lite):")
open(p,'w').write(h+t)
p=S+'/lo/lw.py'; m=open(p).read(); a="\n# the streets that have heights lie on the ground; the open-air stage sits lower\n"; assert m.count(a)==1
m=m.replace(a,a+"by=1-sm((shapely.distance(shapely.points(E,N),Polygon([(184.,-82.1),(221.5,-70.5),(225.5,-65.5),(218.,-41.),(208.,-37.)]))-2)/12); low=low*(1-by)+np.clip(low,4.6,4.8)*by       # level ground round the theatre and its forecourt\n"); open(p,'w').write(m)
