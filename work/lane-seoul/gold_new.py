"""write the new gold() into lottecity.py"""
import re
F='~/IdeaProjects/msa-diorama-seoul/portal-fe/scripts/diorama/lottecity.py'; t=open(F).read(); i=t.index('def gold(g,lite):'); j=t.index('def dark(g,lite):')
new='''def gold(g,lite):
    """two residential towers of bronze and gold glass on a shared base. Each is three squares one inside the other, all with sharp edges: four corner bays below with a dark slot in the middle of every side, four narrower ones above, a flat box on top. The head of every bay is cut off at a slant, lowest at the corner of the tower"""
    G_,B_,DK,WH='goldband','bronzegrid','hotelfin','panelwhite'; PW,ST=1.25,3.5; LO,UP,BX=22.,17.3,12.; a=np.radians(23.); R=np.array([[np.cos(a),-np.sin(a)],[np.sin(a),np.cos(a)]])
    for k,(cx,cy,foot,plain) in enumerate(((-191.,227.,0.,121.),(-104.,190.,0.,76.))):
        at=lambda u,v:R@np.array([u,v])+(cx,cy); cut3=lambda P,uv,mat:g.add(np.array([(*at(x,y),z) for x,y,z in P]),[list(range(len(P)))],[uv],I[mat],.5)
        def wall(p,q,z0,zp,zq,mat):
            """upright sheet from p to q whose head runs from height zp to zq"""
            l=np.hypot(*(np.array(q)-p))/PW; n=max(1,round(l)); cut3([(*p,z0),(*q,z0),(*q,zq),(*p,zp)],[(0,(z0-foot)/ST),(n,(z0-foot)/ST),(n,(zq-foot)/ST),(0,(zp-foot)/ST)],mat)
        def split(p,q,z0,zp,zq,mat):
            """the same, in bands up to the height where the wall turns plain"""
            m=min(plain,zp-1,zq-1); z0<m and wall(p,q,z0,m,m,mat); wall(p,q,max(z0,m),zp,zq,B_)
        for s in range(4):        # quarter turns: in each the corner bay stands at +u,+v
            T_=np.linalg.matrix_power(np.array([[0,-1],[1,0]]),s); f=lambda x,y:tuple(T_@np.array([x,y],float)); top=lambda x,y:103.+.37*((LO-x)+(LO-y)); c,b=f(LO,LO),3.
            split(f(LO,b),c,-1.,top(LO,b),103.,G_); split(c,f(b,LO),-1.,103.,top(b,LO),G_); wall(f(b,LO),f(b,16.),-1.,top(b,LO),top(b,16.),B_); wall(f(16.,b),f(LO,b),-1.,top(16.,b),top(LO,b),B_)
            cut3([(*f(x,y),top(x,y)) for x,y in((LO,LO),(b,LO),(b,b),(LO,b))],[(0,0),(15,0),(15,6),(0,6)],B_)
            n_=5.3; h=lambda d:122.+.35*d; C,D=f(UP,UP),f(BX,BX); z1,z2=h(UP-n_),131.8
            split(f(UP,n_),C,98.,z1,122.,G_); split(C,f(n_,UP),98.,122.,z1,G_); wall(f(n_,UP),f(n_,15.6),98.,z1,z1+1.5,B_); wall(f(15.6,n_),f(UP,n_),98.,z1+1.5,z1,B_)
            A_,E_=(*f(n_,UP),z1),(*f(UP,n_),z1); I1,I2,DD,CC=(*f(n_,BX),z2),(*f(BX,n_),z2),(*D,z2),(*C,122.)
            for q in((CC,A_,DD),(A_,I1,DD),(CC,DD,E_),(E_,DD,I2)): cut3(q,[(0,0),(8,0),(8,3)],G_)
            # core between the bays, its sloping head and the flat box
            wall(f(5.3,15.6),f(-5.3,15.6),-1.,126.,126.,B_); cut3([(*f(5.3,15.6),126.),(*f(-5.3,15.6),126.),(*f(-5.3,BX),z2),(*f(5.3,BX),z2)],[(0,0),(8,0),(8,2),(0,2)],G_); wall(f(BX,BX),f(-BX,BX),z2,134.6,134.6,B_)
            if lite: continue
            for p,q,zp,zq in((f(LO,b),c,top(LO,b),103.),(c,f(b,LO),103.,top(b,LO))):       # slanting edge of the bay, its thin white uprights and the white panels beside the slot
                W,l=face(at(*p),at(*q)); e=np.array([[0,-.12,zp],[l,-.12,zq]])@W[:3,:3].T+W[:3,3]; bar(g,tuple(e[0]),tuple(e[1]),.5,DK); inner=zp>zq; bump(g,W,*((0,1.5) if inner else (l-1.5,l)),22.,plain-4,.14,'whiteladder'); [bump(g,W,x-.07,x+.07,22.,plain-3,.12,WH,cap=False) for x in(l*.36,l*.68)]
            for p,q,zp,zq in((f(UP,n_),C,z1,122.),(C,f(n_,UP),122.,z1)): e=np.array([(*at(*p),zp),(*at(*q),zq)]); bar(g,tuple(e[0]),tuple(e[1]),.45,DK)
        sq=[at(*p) for p in((BX,BX),(-BX,BX),(-BX,-BX),(BX,-BX))]; flat(g,sq,134.6,'sheetgrey'); parapet(g,sq,134.5,DK,1.,.5)
        lite or lathe(g,[(0,135.5),(6.4,135.5),(6.4,135.1)][::-1],20,I['sheetgrey'],c=(cx,cy,0))
    POD=[(-217.5,234.4),(-220.4,240.6),(-190.6,254.4),(-184.7,257.1),(-183.2,254.),(-179.7,255.6),(-170.6,236.2),(-132.4,221.),(-124.8,226.1),(-113.4,230.9),(-88.1,220.1),(-74.9,178.),(-117.3,161.8),(-119.6,166.6),(-129.9,163.2),(-128.6,158.4),(-142.1,157.1),(-159.8,168.9),(-171.4,172.2),(-178.3,177.4),(-183.8,177.1),(-193.2,183.2),(-195.2,182.2),(-222.,210.3),(-218.6,220.6),(-223.7,231.6)]
    own=Polygon(POD).buffer(0); ring=lambda p:np.array(big(p).simplify(.3).exterior.coords)[:-1]; mid=Polygon([(-186.,140.),(-112.,140.),(-112.,250.),(-172.,262.)])
    for p,z0,z1 in((own,-1.,23.4),(own.buffer(-3.,join_style=2),23.4,28.),(own.buffer(-7.,join_style=2).intersection(mid),28.,35.)): block(g,ring(p),z0,z1,'hotelglass',1.6,3.9,'goldspan' if False else 'umberboard',1,None,top='sheetgrey',lite=lite,p=.22); parapet(g,ring(p),z1-.1,WH,.7,.4)
    # low vault between the towers, white walls at the ends of the base and the slot of white frames beside the east tower
    n=7 if lite else 17; t=np.linspace(0,np.pi,n); e=np.array([.93,.37]); m=np.array([-.37,.93]); c=np.array((-147.,197.)); V=np.array([[(*(c+e*np.cos(x)*18.+m*y),34.6+5.6*np.sin(x)) for x in t] for y in(-17.,17.)]); grid(g,V,I[B_],uv=np.array([[(y,x*4.5) for x in t] for y in(0,20)]),smooth=True,rnd=.5); [g.add(np.r_[V[i],[(*(c+m*y),34.6)]],[[*(range(n) if i else range(n)[::-1])]],None,I[WH],.5) for i,y in((0,-17.),(1,17.))]
    for p,q,z,d,mat in(((-203.5,190.9),(-195.2,182.2),30.,1.4,WH),((-193.2,183.2),(-184.6,177.6),30.,1.4,WH),((-142.1,157.1),(-128.6,158.4),33.,1.2,WH),((-128.6,158.4),(-129.9,163.2),33.,.3,WH),((-119.6,166.6),(-117.3,161.8),36.,.3,WH),((-117.3,161.8),(-110.4,164.4),36.,.5,WH)): W,l=face(p,q); bump(g,W,0 if d>1 else -.3,l,-1.,z,d,mat)
    W,l=face((-129.9,163.2),(-119.6,166.6)); [glaze(g,W,0,l,-1.,36.,'whiteladder',1.6,3.6,-.1)]; W,l=face((-195.,182.9),(-193.,183.6)); bump(g,W,0,l,2.,30.,.2,DK)
'''
new=new.replace("'goldspan' if False else 'umberboard'","'umberboard'").replace("[glaze(g,W,0,l,-1.,36.,'whiteladder',1.6,3.6,-.1)]","glaze(g,W,0,l,-1.,36.,'whiteladder',1.6,3.6,-.1)")
open(F,'w').write(t[:i]+new+t[j:])
