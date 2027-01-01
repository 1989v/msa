import os
p=os.environ['LANE_ROOT']+'/portal-fe/scripts/diorama/gwangjang.py'; t=open(p).read()
def sub(a,b,n=1):
    global t; assert t.count(a)==n,(t.count(a),a[:90]); t=t.replace(a,b)
SHOP='''FRONTS=('f_steel','f_print','f_menu','f_sheet','f_cloth','f_open')
ONTOP=('k_cond','k_cups','k_sign','k_sauce','k_tissue','k_bowls','k_plates','k_foil')
BEHIND=('c_pots','c_oil','c_boxes','c_basins','c_cooker','c_bundle','k_bowls','k_plates')
def laneshop(g,W,L,low,fine,r,K,deep=1.05,unit=3.5):
    """shops of a food street seen from the lane: each a dark room with a wall of goods at its back, a steel counter in front whose face is sheet metal, printed vinyl or a curtain, price sheets hung over it. deep: how far back the room goes"""
    n=max(1,int(round(L/unit))); w=L/n; pane(g,W,0,L,0,low,'laneshade',y=deep); quad(g,put_(W,[(0,deep,low-.02),(L,deep,low-.02),(L,0,low-.02),(0,0,low-.02)]),'laneshade'); quad(g,put_(W,[(0,0,.05),(L,0,.05),(L,deep,.05),(0,deep,.05)]),'laneshade')
    for i in range(n+1): x=min(max(w*i,.10),L-.10); bx(g,(x,deep/2,low/2),(.07,deep,low),'laneshade',W); bx(g,(x,-.05,low/2),(.13,.16,low),'postgrey',W)
    for i in range(n):
        x=w*(i+.5); k=np.random.default_rng(r.integers(1<<30)); q=k.random(); h=w-.42; c=lambda s:s[int(k.integers(len(s)))]; x0=x-h/2
        if q<.07: [bx(g,(x,-.02,low*.9*(j+.5)/(8 if fine else 1)),(h+.2,.05,low*.9/(8 if fine else 1)*.93),'sheetgrey',W) for j in range(8 if fine else 1)]; continue
        if not fine:
            bx(g,(x,-.36,.42),(h,.60,.80),'lanesteel',W); [pane(g,W,x0+h*(e+.1)/3,x0+h*(e+.9)/3,.90,1.06,c(HEAPS),y=-.60) for e in range(3)]; [pane(g,W,x0,x0+h,z,z+.2,'lanepack',y=deep-.1,rnd=float(k.random())) for z in(.95,1.4,1.85)]; [card(g,W,x0+h*(e+.5)/3,low-.45,h*.28,.5,float(k.random()),-.30) for e in range(3)]; continue
        m=max(1,int(round(h/1.05)))
        for z in(.92,1.24,1.56,1.88,2.20):   # goods up the back wall
            bx(g,(x,deep-.15,z-.015),(h+.3,.28,.022),'lanewood',W); [K.put(f'sp_{int(k.integers(4))}',W@T((x0+h*(e+.5)/m,deep-.17,z),s=(h/m,1.,1.))) for e in range(m) if k.random()<.95]
        if q<.72:   # counter of sheet steel
            f=max(1,int(round(h/.92))); s=h/f/.90; steeltop(g,W,x0,x0+h,-.74,-.06,.875); quad(g,put_(W,[(x0,-.06,0),(x0+h,-.06,0),(x0+h,-.06,.81),(x0,-.06,.81)][::-1]),'laneshade'); [quad(g,put_(W,[(v,-.70,.12),(v,-.06,.12),(v,-.06,.82),(v,-.70,.82)][::o]),'lanesteel') for v,o in((x0,-1),(x0+h,1))]
            [K.put(FRONTS[int(k.choice(6,p=(.24,.22,.22,.10,.08,.14)))],W@T((x0+h*(e+.5)/f,-.70,0),s=(s,1.,1.))) for e in range(f)]; u=x0+.02; goods=[c(WARE[:6]) for _ in range(3)]; e=0
            while u<x0+h-.40:
                if k.random()<.62: K.put('w_'+goods[min(2,int((u-x0)/h*3))],W@T((u+.24,-.44,.875+.035*(e%2)))); u+=.49
                else: K.put(c(ONTOP),W@T((u+.20,-.58+k.uniform(-.02,.03),.875),rz=k.uniform(-.2,.2))); K.put(c(BEHIND),W@T((u+.20,-.24,.875),s=.82)); u+=.43
                e+=1
        elif q<.86:   # drinks behind glass beside a stack of cartons
            m2=2; bw=h*.62/m2
            for e in range(m2):
                u=x0+bw*(e+.5); bx(g,(u,-.24,.98),(bw*.96,.44,1.96),'packcream',W); pane(g,W,u-bw*.42,u+bw*.42,.24,1.72,'laneshade',y=-.465); card(g,W,u,1.84,bw*.9,.20,float(k.random()),-.467)
                for z in(.26,.62,.98,1.34): bx(g,(u,-.475,z-.01),(bw*.82,.07,.015),'lanepot',W); K.put(f'sh{int(k.integers(5,8))}',W@T((u,-.505,z),s=(bw*.82,.62,1.)))
            z=0.
            while z<1.5: d=float(k.uniform(.22,.33)); bx(g,(x+h*.33+k.uniform(-.05,.05),-.34+k.uniform(-.04,.04),z+d/2),(h*.30,.46,d-.006),'lanecard',W@T((0,0,0)),float(k.random())); z+=d
        else:   # crates in two steps
            for y,z in((-.20,.74),(-.60,.38)):
                bx(g,(x,y,z/2),(h,.38,z),'lanewood',W); m2=int(h/.46); [K.put('w_'+c(('basins','packs','packs','packs','salad')),W@T((x0+h*(e+.5)/m2,y,z+.004),rx=.0,s=(h/m2/.47,.78,1.))) for e in range(m2)]
        u=x0+.04   # price sheets under the name board, a second row hung lower here and there
        while u<x0+h-.30: b_=min(float(k.uniform(.34,.86)),x0+h-u); d=float(k.uniform(.34,.56)); k.random()<.86 and card(g,W,u+b_/2,low-.14-d/2,b_*.95,d,float(k.random()),-.30-.02*(len(g.f)%2)); u+=b_
        for _ in range(2):
            v=x0+h*k.uniform(.1,.9); K.put(c(('h_bags','h_strip','h_bags','h_menu')),W@T((v,-.42,low-.12)))
        K.put('h_wires',W@T((x,-.50,low+.02)))
'''
sub("# ---------------------------------------------------------------- the streets\n",SHOP+"# ---------------------------------------------------------------- the streets\n")
sub("stallfront(g,W,l,low,fine,np.random.default_rng(r.integers(1<<30)),wd is CLOTH,K=K); signs(g,W,l,low+.58,1.12","laneshop(g,W,l,low,fine,np.random.default_rng(r.integers(1<<30)),K,min(D-.12,1.05)); signs(g,W,l,low+.58,1.12")
# lengths of cord from one side of the street to the other
sub("    if fine and flags:   # strings of small flags from eave to eave","""    if fine:   # slack cords from one side to the other
        k=np.random.default_rng(seed+90)
        for s in np.arange(2.3,L-1.,2.7):
            X=np.linspace(-w/2+.05,w/2-.05,9); d=k.uniform(.25,.75); z=low+1.9+k.uniform(-.3,.5); pts=[a+u*(s+k.uniform(-.02,.02)+x*.10)+n*x+UP*(z-d*(1-(2*x/w)**2)) for x in X]; [rod(g,p,q,.0085,'blackmetal',3) for p,q in zip(pts[:-1],pts[1:])]
    if fine and flags:   # strings of small flags from eave to eave""")
# ---- the islands
a=t.index('def counter(v,fine):'); b=t.index("def foodrow(rows,mark=False):"); t=t[:a]+'''def counter(v,fine):
    """2.7 m of an island of food counters: the cook stands in the middle between two steel counters, wooden benches run along the lanes, sheets of clear plastic patched with cardboard hang over it on a frame of thin pipe. v says what is cooked; what changes from stall to stall is set down by foodrow"""
    m=M(); r=np.random.default_rng(v*17+3); L=2.7; kinds=('jeon','gimbap','sundae','noodle','bibim','raw')
    for s in(-1,1):
        W=T(rz=0 if s<0 else np.pi); x0,x1=-L/2+.01,L/2-.01
        if fine:
            steeltop(m,W,x0,x1,-1.45,-.67,.89); quad(m,put_(W,[(x1,-.70,.10),(x0,-.70,.10),(x0,-.70,.84),(x1,-.70,.84)]),'laneshade'); [quad(m,put_(W,[(x,-1.24,.12),(x,-.70,.12),(x,-.70,.84),(x,-1.24,.84)][::o]),'lanesteel') for x,o in((x0,-1),(x1,1))]; quad(m,put_(W,[(x0,-1.45,.83),(x0,-.67,.83),(x1,-.67,.83),(x1,-1.45,.83)]),'laneshade')
            bx(m,(0,-1.64,.452),(L*.97,.29,.042),'lanewood',W); [bx(m,(x,-1.64,.21),(.05,.24,.42),'lanewood',W) for x in(-1.2,0,1.2)]; bx(m,(0,-1.64,.16),(L*.9,.05,.05),'lanewood',W)
        else: bx(m,(0,-.98,.42),(L*.985,.56,.80),'lanesteel',W); bx(m,(0,-1.06,.865),(L*.985,.78,.05),'lanesteel',W); bx(m,(0,-1.64,.45),(L*.96,.30,.05),'lanewood',W)
        k=kinds[(v+(3 if s>0 else 0))%6]; z=.89
        if k=='jeon':
            if fine: bx(m,(-.62,s*.95,z+.008),(1.24,.50,.014),'lanefoil')
            bx(m,(-.62,s*.94,z+.03),(1.12,.44,.06),'blackmetal'); [cake(m,-.98+.35*(i%3),s*(.84+.21*(i//3)),z+.058,.112,.024,'friedgold' if i%3 else 'friedbrown',20 if fine else 5) for i in range(6 if fine else 2)]
            for i,(x,n) in enumerate(((.25,7),(.60,5),(.96,8))): [cake(m,x+r.uniform(-.02,.02),s*.92+r.uniform(-.02,.02),z+.030*j,.135,.030,'friedbrown' if (i+j)%3==0 else 'friedgold',18) for j in range(n)] if fine else heap(m,x,s*.92,z,'friedgold',.135,.24,5)
        elif k=='gimbap':
            if fine: bx(m,(-.66,s*.92,z+.006),(1.04,.44,.010),'lanefoil'); [rollpile(m,x,s*.92-.15,z+.01,.30,.030,(5,4,3),r) for x in(-1.0,-.66,-.32)]; redpan(m,.42,s*.92,z,.56,.42,r,26); pan(m,1.02,s*.92,z,.20,'friedgold',fine)
            else: [rod(m,(x-.14,s*.95+(j-.5)*.055,z+.03),(x+.14,s*.95+(j-.5)*.055,z+.03),.027,'laverblack',6) for x in(-1.0,-.62,-.24) for j in range(2)]; pan(m,.42,s*.95,z,.27,'sauceglow',fine); pan(m,.98,s*.95,z,.20,'friedgold',fine)
        elif k=='sundae':
            if fine: dish(m,-.66,s*.92,z,.95,.44,.05,'lanefoil'); [coil(m,(x,s*.92,z+zz),R,.034,'bloodsausage',20,8) for x in(-.90,-.46) for R,zz in((.155,.05),(.084,.05),(.120,.108),(.050,.108))]
            else: [rod(m,(-.95+.3*i,s*.95-.17,z+.05),(-.92+.3*i,s*.95+.17,z+.06),.042,'bloodsausage',4) for i in range(3)]
            pan(m,.10,s*.92,z,.19,'liverbrown',fine); pan(m,.54,s*.92,z,.20,'sauceglow',fine); pot(m,.98,s*.90,z,.19,.26,fine,False)
        elif k=='noodle': pot(m,-.92,s*.90,z,.21,.32,fine); pot(m,-.45,s*.90,z,.20,.28,fine,False); pan(m,.0,s*.93,z,.18,'ricewhite',fine,.07); pan(m,.42,s*.93,z,.17,'packcream',fine,.07); [nest(m,x,s*y,z,.10,c_) for x,y,c_ in((.78,.84,7),(1.02,.86,5),(.90,1.06,4))] if fine else turned(m,[(.14,0),(.14,.26),(0,.26)],5,'lanepot',c=(.9,s*.92,z))
        elif k=='bibim': [pan(m,x,s*(.80+.25*(i%2)),z,.155,c,fine,.08) for i,(x,c) in enumerate(zip(np.linspace(-1.12,1.12,9),('herbgreen','ricewhite','friedgold','liverbrown','herbgreen','sauceglow','packyellow','herbgreen','ricewhite')))]
        else: bx(m,(-.3,s*.93,z+.05),(1.7,.46,.10),'mutewhite'); [dome(m,(x,s*.93,z+.10),.15,.15,.085,c,r,16,4,.14) if fine else heap(m,x,s*.93,z+.10,c,.14,.09) for x,c in((-.95,'packred'),(-.6,'packcream'),(-.2,'ricewhite'),(.2,'liverbrown'))]; pan(m,.9,s*.93,z,.19,'herbgreen',fine)
    if fine:   # the cook's table: a cabinet with a shelf of darkness under it
        steeltop(m,np.eye(4),-1.22,1.22,-.28,.28,.66,.05); [bx(m,(x,0,.33),(.045,.50,.62),'lanesteel') for x in(-1.2,-.4,.4,1.2)]; bx(m,(0,0,.12),(2.4,.5,.03),'lanesteel'); bx(m,(0,.0,.40),(2.38,.02,.50),'laneshade'); [carton(m,x,y,.135,.55,.20,.30,q) for x,y,q in((-.8,-.14,.2),(.05,-.14,.6),(.8,.14,.4),(-.05,.14,.8))]; basin(m,.82,-.14,.135,.16,.20,'packblue',14); basin(m,-.8,.14,.135,.16,.20,'packred',14)
    else: bx(m,(0,0,.40),(2.4,.5,.80),'lanecard')
    for x in(-L/2+.05,L/2-.05):
        for y in(-1.18,1.18): rod(m,(x,y,0),(x,y,2.42),.022,'lanepot',5 if fine else 3)
        rod(m,(x,-1.48,2.42),(x,1.48,2.42),.018,'lanepot',4 if fine else 3)
    [rod(m,(-L/2,y,2.42),(L/2,y,2.42),.016,'lanepot',4 if fine else 3) for y in((-1.48,-1.18,-.4,.4,1.18,1.48) if fine else (-1.18,1.18))]
    nx,ny=(12,13) if fine else (2,3); X=np.linspace(-L/2,L/2,nx); Y=np.linspace(-1.60,1.60,ny); hang=lambda x,y:2.445+.14*(1-(y/1.6)**2)+((-.050*abs(np.sin((x+L/2)*np.pi/.675))*abs(np.cos(y*np.pi/.8))+.016*np.sin(x*9+y*5+v)) if fine else 0); P=A_([[(x,y,hang(x,y)) for y in Y] for x in X]); grid(m,P,I['lanetarp'],smooth=True,rnd=.5); grid(m,P-[0,0,.012],I['lanetarp'],smooth=True,rnd=.5,flip=True)
    if fine:
        for s in(-1,1):   # its edge hangs over the pipe in an uneven fringe
            x=np.linspace(-L/2,L/2,19); d=.13+.05*np.sin(x*5+v)+.05*r.random(19); G=np.stack([np.c_[x,np.full(19,s*1.60),[hang(a_,s*1.6) for a_ in x]],np.c_[x,s*(1.60+.03*np.sin(x*11)),2.445-d]],1); grid(m,G,I['lanetarp'],smooth=True,rnd=.5); grid(m,G,I['lanetarp'],smooth=True,rnd=.5,flip=True)
        for i in range(2+v%2):   # cardboard pushed up under the cloth
            x,y=(-.72,.55,.0)[i]+r.uniform(-.1,.1),(.85,-.80,.1)[i]+r.uniform(-.15,.15); w,d=r.uniform(.75,1.05),r.uniform(.55,.75); z=2.405; e=.03*r.uniform(-1,1); quad(m,[(x-w/2,y+d/2,z+e),(x+w/2,y+d/2,z),(x+w/2,y-d/2,z-e),(x-w/2,y-d/2,z)],'lanecard',[(0,0),(w,0),(w,d),(0,d)],r.random())
    for x in((-.9,0,.9) if fine else (0,)):
        for s in(-1,1): zb=1.92+.06*((int(x*10)+v)%3); lamp(m,(x,s*1.02,zb),16,2.24-zb) if fine else turned(m,[(0,-.11),(.095,0),(.035,.13)],5,'hotbulb',c=(x,s*1.02,zb))
    if fine:
        for s,t in((-1,FOOD[(v*3)%16]),(1,FOOD[(v*3+5)%16])): W=T((.1,s*1.24,2.20),rz=0 if s<0 else np.pi); mt,ink=(('signgreen','signwhite'),('signwhite','signred'),('signwhite','signblack'))[(v+(s>0))%3]; bx(m,(0,0,0),(1.25,.03,.42),mt,W); [flat(m,X,t,0,0,min(.30,1.1/len(t)),ink,y=-.02,t=.14) for X in(W,W@T(rz=np.pi))]
        s=1 if v%2 else -1; W=T((-.98,s*1.25,2.02),rz=0 if s<0 else np.pi); bx(m,(0,0,0),(.26,.02,.80),'signyellow',W); [flat(m,X,('칼국수','수제비','비빔밥','빈대떡','떡볶이','모듬전')[v%6],0,0,.20,'signblack',y=-.014,t=.15,up=True,pitch=1.15) for X in(W,W@T(rz=np.pi))]
        if 'jeon' in(kinds[v%6],kinds[(v+3)%6]): h_=M(); h_.merge(kit('h_hood',r)); s=-1 if kinds[v%6]=='jeon' else 1; m.merge(h_,T((-.62,s*.90,1.72)))
    k=I['stallsteel']; m.mat=[I['lanepot'] if x==k else x for x in m.mat]; return m
def setout(K,X,k):
    """what stands about one counter: the fronts, small things along the lane side, pots and boxes behind, a fan and price sheets overhead"""
    for s in(0,np.pi):
        W=X@T(rz=s); [K.put(FRONTS[int(k.choice(6,p=(.26,.24,.20,.12,.10,.08)))],W@T((x,-1.24,0))) for x in(-.895,0,.895)]
        for x in(-1.10,-.66,-.22,.22,.66,1.10):
            if k.random()<.90: K.put(ONTOP[int(k.integers(len(ONTOP)))],W@T((x+k.uniform(-.03,.03),-1.32+k.uniform(-.015,.02),.89),rz=k.uniform(-.25,.25)))
        for x in(-.92,-.30,.32,.94): k.random()<.92 and K.put(BEHIND[int(k.integers(len(BEHIND)))],W@T((x+k.uniform(-.04,.04),-.13,.66),rz=k.uniform(-.2,.2),s=.92))
        K.put('h_wires',W@T((0,-1.20,2.40))); k.random()<.55 and K.put('h_fan',W@T((k.choice((-.55,.62)),-1.16,2.30),rz=k.uniform(-.5,.5))); k.random()<.6 and K.put(('h_menu','h_strip','h_bags')[int(k.integers(3))],W@T((k.uniform(.85,1.05),-1.22,2.40),rz=k.uniform(-.15,.15)))
'''+t[b:]
sub("        S=H.Scene(); S.g('b'); got={}\n","        S=H.Scene(); S.g('b'); got={}; K=Shop(S)\n")
sub("got.setdefault(f'fc{v}',[]).append(T(a+d*(i+.5)/m,rz=rz+(np.pi if r.random()<.5 else 0)))","X=T(a+d*(i+.5)/m,rz=rz+(np.pi if r.random()<.5 else 0)); got.setdefault(f'fc{v}',[]).append(X); fine and setout(K,X,np.random.default_rng(seed*100+i))")
sub("        [S.put(n,v) for n,v in got.items()]; out.append(S)\n    return out[0],out[1],[pt('gwangjang_food'","        [S.put(n,v) for n,v in got.items()]; K.done(); out.append(S)\n    return out[0],out[1],[pt('gwangjang_food'")
# ---- shop fronts of the houses at the gates: the other market's maker, its paints exchanged for faded ones
sub("def officeblock(rows,seed=3):","""FADED=dict(yellow='muteyellow',boomyellow='muteyellow',postred='mutered',rosepaint='mutered',navy='mutenavy',awnnavy='mutenavy',postgreen='mutegreen',skypaint='muteblue',cleanwhite='mutewhite',rosecloth='mutered',leafred='mutered',ringorange='muteyellow')
def faded(g,make,*a,**k):
    \"\"\"draws with make and exchanges the strong paints for ones that have hung in the sun\"\"\"
    m=M(); make(m,*a,**k); S={I[x]:I[y] for x,y in FADED.items()}; m.mat=[S.get(x,x) for x in m.mat]; m.v and g.merge(m)
def officeblock(rows,seed=3):""")
sub("if i in b_.get('shop',()): front(g,W,L,low,fine,np.random.default_rng(r.integers(1<<30)))","if i in b_.get('shop',()): faded(g,front,W,L,low,fine,np.random.default_rng(r.integers(1<<30)))")
sub("W=wall_(a,b); bx(g,(L*f,-.14,z),(w,.26,d),mat,W,.6)","W=wall_(a,b); mat,ink=FADED.get(mat,mat),FADED.get(ink,ink); bx(g,(L*f,-.14,z),(w,.26,d),mat,W,.6)")
open(p,'w').write(t)
p=os.environ['LANE_ROOT']+'/portal-fe/scripts/diorama/parts.py'; t=open(p).read().rstrip('\n')+"\nMATS+=['laneshade','lanesteel','lanepot','laneprint','lanetarp','lanepack','lanecard','lanefoil','lanewood','muteyellow','mutered','mutenavy','mutegreen','muteblue','mutewhite']   # food street of an old market: unlit room, sheet steel, pots, printed vinyl, patched plastic cloth, wrapped goods, cartons, foil, benches; faded paint of name boards\n"; open(p,'w').write(t)
p=os.environ['LANE_ROOT']+'/portal-fe/scripts/diorama/pack.py'; t=open(p).read(); a="METRIC|={'bankgranite'}\n"; assert t.count(a)==1; open(p,'w').write(t.replace(a,a+"METRIC|={'lanesteel','lanepot','laneprint','lanetarp','lanepack','lanecard','lanefoil','lanewood'}\n"))
