import os,re
p=os.environ['LANE_ROOT']+'/portal-fe/scripts/diorama/gwangjang.py'; t=open(p).read()
def sub(a,b,n=1):
    global t; assert t.count(a)==n,(t.count(a),a[:90]); t=t.replace(a,b)
# ---- things that stand on, under and over the counters
KIT='''# ---------------------------------------------------------------- what stands on, under and over the counters of a lane
def card(m,W,x,z,w,h,rnd,y=0.,mat='laneprint'):
    """printed sheet on the plane y of W, its middle at x, z. Its texture coordinates carry how wide it is for its height, in quarters, so that the letters keep their shape; rnd picks colours and layout"""
    a=max(1,round(4*w/h)); u=w/h; quad(m,put_(W,[(x-w/2,y,z-h/2),(x+w/2,y,z-h/2),(x+w/2,y,z+h/2),(x-w/2,y,z+h/2)]),mat,[(0,a+.01),(u,a+.01),(u,a+.99),(0,a+.99)],rnd)
def steeltop(m,W,x0,x1,y0,y1,z,lip=.065):
    """counter top of sheet steel: flat, the edge towards y0 rolled over and turned down"""
    P=[(y1,z),(y0+.022,z),(y0+.006,z-.008),(y0,z-.024),(y0,z-lip),(y0+.030,z-lip)]; l=np.r_[0,np.cumsum(np.hypot(*np.diff(A_(P),axis=0).T))]
    for (ya,za),(yb,zb),la,lb in zip(P[:-1],P[1:],l[:-1],l[1:]): quad(m,put_(W,[(x0,yb,zb),(x1,yb,zb),(x1,ya,za),(x0,ya,za)]),'lanesteel',[(x0,lb),(x1,lb),(x1,la),(x0,la)],.5)
    for x,f in((x0,1),(x1,-1)): V=[(x,y1,z),(x,y0+.01,z),(x,y0,z-lip),(x,y1,z-lip)]; quad(m,put_(W,V if f>0 else V[::-1]),'lanesteel')
def nest(m,x,y,z,r,n,mat='lanepot',step=.030,k=14,tilt=None):
    """bowls set into one another, the rim of each showing above the next"""
    for j in range(n): q=z+step*j; turned(m,[(.50*r,q),(.80*r,q+.34*r),(r,q+.66*r),(1.03*r,q+.68*r),(.97*r,q+.66*r)]+([(.74*r,q+.30*r),(.42*r,q+.08*r),(0,q+.06*r)] if j==n-1 else []),k,mat,c=(x,y,0),rnd=.3+.4*(j%2),T_=None)
def plates(m,x,y,z,r,n,mat='ricewhite',k=14): [turned(m,[(.55*r,z+.011*j),(r,z+.011*j+.010),(r,z+.011*j+.014)]+([(.62*r,z+.011*j+.007),(0,z+.011*j+.007)] if j==n-1 else []),k,mat if j%5 else 'packcream',c=(x,y,0)) for j in range(n)]
def cups(m,x,y,z,r,n,mat,k=10): [turned(m,[(.80*r,z+.016*j),(r,z+.016*j+.05),(1.05*r,z+.016*j+.052),(.96*r,z+.016*j+.052)],k,mat,c=(x,y,0),rnd=.3+.4*(j%2)) for j in range(n)]; turned(m,[(.96*r,z+.016*n+.036),(.7*r,z+.016*n-.01),(0,z+.016*n-.01)],k,'laneshade',c=(x,y,0))
def sack(m,x,y,z,a,b,h,mat,k,n=11):
    """tied bag or bundle in a soft heap"""
    dome(m,(x,y,z),a,b,h*.86,mat,k,n,4,.26); turned(m,[(.16*a,z+h*.80),(.10*a,z+h*.90),(.24*a,z+h*1.08),(0,z+h*1.0)],7,mat,c=(x,y,0))
def carton(m,x,y,z,w,d,h,rnd=.5,mat='lanecard'): bx(m,(x,y,z+h/2),(w,d,h),mat,None,rnd)
def tongs(m,p,q): p,q=A_(p),A_(q); v=np.cross(q-p,UP); v/=np.linalg.norm(v); [rod(m,p,q+v*e*.026,.0045,'lanepot',4) for e in(-1,1)]
def kit(n,k):
    """one small group of things, front towards -y. k_: on a counter, c_: on the cook's table, f_: .9 m of the front of a counter, h_: hanging, u_: below a counter"""
    m=M(); O=np.eye(4)
    if n=='k_cond':   # sauces, salt and sticks in a tray
        dish(m,0,0,0,.34,.17,.022,'lanepot'); bottle(m,-.13,.19,.027,'gatebrown','packred',10,.02); bottle(m,-.07,.17,.024,'packred','ricewhite',10,-.03); turned(m,[(.034,.006),(.036,.075),(.038,.078),(.020,.092),(.009,.096),(.011,.108),(0,.112)],12,'lanepot',c=(.005,.01,0)); turned(m,[(.034,.006),(.036,.12),(.031,.12),(.030,.06),(0,.06)],12,'lanewood',c=(.10,.0,0))
        for _ in range(11): u,v=k.uniform(-.018,.018,2); rod(m,(.10+u,v,.05),(.10+u*2.0,v*2.0,.215+k.uniform(-.02,.02)),.0032,'lanepot' if k.random()<.7 else 'kraftboard',3)
    elif n=='k_bowls': nest(m,-.10,.02,0,.088,6); nest(m,.10,-.01,0,.080,3); turned(m,[(.3*.09,.168),(.06,.185),(.088,.222),(.083,.222),(.052,.188),(0,.186)],14,'lanepot',c=(-.10,.02,.0))
    elif n=='k_plates': plates(m,-.09,0,0,.085,15); plates(m,.09,.01,0,.075,9,'packcream'); bowl(m,.09,.01,.108,.06,True,'sauceglow',12)
    elif n=='k_cups': cups(m,-.09,.02,0,.036,9,'lanepot'); cups(m,0,.0,0,.036,12,'lanepot'); cups(m,.09,.02,0,.036,7,'ricewhite'); cups(m,.05,-.055,0,.030,5,'packcream')
    elif n=='k_tissue':
        bx(m,(-.05,0,.045),(.23,.12,.09),'lanepack',None,.42); [quad(m,A_([(-.10,-.03+.05*e,.09),(.0,-.03+.05*e,.09),(.01,.0+.03*e,.15),(-.09,.01,.145)])[::f],'ricewhite') for e in(0,1) for f in(1,-1)]; turned(m,[(.052,0),(.052,.11),(.052,.11),(.019,.11),(.019,.09),(0,.09)],14,'ricewhite',c=(.13,.0,0))
    elif n=='k_sign':   # price card standing in its holder, a dish of pepper paste beside it
        W=T((0,.01,0),rx=-.16); card(m,W,-.02,.135,.25,.21,.1,-.006); card(m,W@T(rz=np.pi),.02,.135,.25,.21,.1,-.006); bx(m,(-.02,0,.135),(.26,.008,.22),'ricewhite',W); bx(m,(-.02,.02,.012),(.20,.09,.024),'lanepot'); bowl(m,.165,-.01,0,.045,True,'sauceglow',12)
    elif n=='k_board':   # chopping board, knife and what is being cut
        bx(m,(0,0,.014),(.42,.24,.028),'packcream'); [turned(m,[(0,0),(.026,0),(.026,0),(.026,.012),(.026,.012),(0,.012)],9,['liverbrown']*2+['bloodsausage']*3,T_=T((-.15+.026*i,-.02+.02*(i%2),.045),ry=.9)) for i in range(8)]; bx(m,(.13,.0,.031),(.045,.17,.004),'lanepot',T(rz=.4)); bx(m,(.10,.13,.036),(.026,.10,.018),'blackmetal',T(rz=.4)); dome(m,(-.12,.08,.028),.07,.035,.035,'herbgreen',k,10,3,.3)
    elif n=='k_foil':   # tray lined with foil, fried pieces, tongs across it
        dish(m,0,0,0,.40,.25,.035,'lanefoil'); [cake(m,-.12+.11*(i%3),-.045+.09*(i//3),.020+.004*i,.058,.018,'friedgold' if i%3 else 'friedbrown',11) for i in range(6)]; tongs(m,(.20,-.10,.075),(-.03,.02,.05))
    elif n=='k_sauce': [turned(m,[(.030,0),(.032,.11),(.014,.135),(.010,.165),(.004,.18),(0,.18)],11,c,c=(x,y,0)) for x,y,c in((-.12,0,'packred'),(-.05,.02,'packyellow'),(.02,-.01,'packcream'))]; bowl(m,.12,0,0,.058,True,'soupcream',13)
    elif n=='k_pans': [turned(m,[(.11,.0),(.135,.05),(.142,.052),(.128,.045),(.105,.012),(0,.012)],16,'lanepot',c=(-.06,0,.052*j)) for j in range(2)]; stick(m,(.06,-.01,.085),(.25,-.05,.10),.010,'blackmetal',6); turned(m,[(.02,.062),(.07,.074),(0,.10)],12,'friedgold',c=(-.06,0,0))
    elif n=='c_pots': pot(m,-.10,0,0,.17,.25,True); nest(m,-.10,0,.33,.10,2); pot(m,.20,.03,0,.11,.20,True,False)
    elif n=='c_oil': bx(m,(-.12,0,.17),(.22,.22,.34),'lanepack',None,.50); turned(m,[(.03,.34),(.03,.36),(0,.36)],8,'packred',c=(-.06,-.05,0)); bottle(m,.07,.30,.045,'mutewhite','packblue',10,.03); bottle(m,.16,.27,.040,'packyellow','packred',10,-.04); sack(m,.13,.10,0,.09,.07,.20,'mutewhite',k)
    elif n=='c_boxes': carton(m,-.07,0,0,.38,.30,.24,.2); carton(m,-.04,.01,.24,.34,.27,.19,.7); bx(m,(-.05,.0,.455),(.28,.20,.05),'lanepack',None,.8); sack(m,.19,-.02,0,.09,.11,.19,'mutewhite',k)
    elif n=='c_basins': [basin(m,-.08,0,.045*j,.17,.11,('packred','lanepot','packblue')[j%3],16) for j in range(4)]; dome(m,(-.08,0,.19),.14,.14,.08,'herbgreen',k,12,3,.25); bx(m,(.17,.02,.10),(.16,.24,.20),'lanepot'); [stick(m,(.14+.03*i,.02,.18),(.12+.05*i,.05,.40),.008,'lanewood' if i%2 else 'lanepot',5) for i in range(3)]
    elif n=='c_cooker': turned(m,[(.15,0),(.165,.03),(.165,.22),(.165,.22),(.17,.225),(.17,.25),(.13,.30),(.04,.315),(0,.315)],16,['gatebrown','packred','packred','lanepot','lanepot','packred','packred','gatebrown'],c=(-.08,0,0)); plates(m,.18,0,0,.085,18); nest(m,.18,0,.21,.075,2)
    elif n=='c_bundle': sack(m,-.12,0,0,.16,.14,.26,'lanetarp',k,13); sack(m,.13,.02,0,.13,.13,.20,'packgreen',k,12); bx(m,(.05,-.10,.05),(.30,.12,.10),'packblue')
    elif n[:2]=='f_':
        quad(m,[(-.45,.13,0),(.45,.13,0),(.45,.13,.16),(-.45,.13,.16)],'laneshade'); [rod(m,(x,.03,0),(x,.03,.14),.018,'lanepot',5) for x in(-.41,.41)]
        if n=='f_open':
            quad(m,[(-.45,.34,.13),(.45,.34,.13),(.45,.34,.84),(-.45,.34,.84)],'laneshade'); [bx(m,(x,.17,.48),(.02,.34,.70),'lanesteel') for x in(-.44,.44)]; [bx(m,(0,.17,z),(.88,.34,.02),'lanesteel') for z in(.14,.47)]
            basin(m,-.24,.14,.15,.15,.13,'packblue',13); carton(m,.17,.16,.15,.34,.26,.22,.4); sack(m,-.22,.16,.48,.17,.13,.22,'mutewhite',k); basin(m,.12,.13,.48,.13,.09,'packred',12); bottle(m,.31,.24,.035,'packgreen','ricewhite',9,.12); m.v[-1][:,2]+=.48
        else:
            quad(m,[(-.45,0,.13),(.45,0,.13),(.45,0,.84),(-.45,0,.84)],'lanesteel',[(0,0),(.9,0),(.9,.71),(0,.71)],.5); quad(m,[(-.45,.13,.13),(.45,.13,.13),(.45,0,.13),(-.45,0,.13)],'laneshade'); bx(m,(0,-.006,.145),(.9,.014,.03),'lanesteel')
            if n=='f_print': card(m,O,.0,.50,.80,.56,.3,-.010); [bx(m,(x,-.013,z),(.07,.004,.030),'packcream',T(ry=0)) for x in(-.38,.38) for z in(.76,.24)]
            elif n=='f_menu': card(m,O,-.23,.49,.38,.54,.6,-.010); card(m,O,.21,.56,.40,.30,.9,-.010)
            elif n in('f_cloth','f_sheet'):
                x=np.linspace(-.45,.45,25); f=lambda q:.016*np.sin(x*31+q)+.010*np.sin(x*57+2*q); G=np.stack([np.c_[x,-.030+f(0)*e-(.02 if e>.5 else 0),np.full(25,z)+.012*np.sin(x*9)*(e>.9)] for z,e in((.82,.25),(.55,.8),(.22,1.))],1); grid(m,G[:,::-1],I['lanetarp' if n=='f_sheet' else 'mutenavy'],smooth=True,rnd=.5); rod(m,(-.45,-.03,.815),(.45,-.03,.815),.008,'lanepot',4)
    elif n=='h_fan':   # fan in a wire cage on an arm, looking towards -y and a little down
        W=T((0,-.16,-.10),rx=.28); R=.20
        for y,rr in((-.05,R),(.03,R),(-.075,R*.55)): a=np.linspace(0,2*np.pi,15); Q=put_(W,np.c_[rr*np.cos(a),np.full(15,y),rr*np.sin(a)]); [rod(m,p,q,.0055,'mutewhite',3) for p,q in zip(Q[:-1],Q[1:])]
        for a in np.linspace(0,2*np.pi,17)[:-1]: Q=put_(W,[(.03*np.cos(a),-.085,.03*np.sin(a)),(R*.55*np.cos(a),-.075,R*.55*np.sin(a)),(R*np.cos(a),-.05,R*np.sin(a)),(R*np.cos(a),.03,R*np.sin(a))]); [rod(m,p,q,.0028,'mutewhite',3) for p,q in zip(Q[:-1],Q[1:])]
        for a in(0,2.09,4.19): P=[(.02,-.01,-.02),(.15,-.045,-.055),(.165,.01,.06),(.02,.005,.03)]; c,s=np.cos(a),np.sin(a); twin(m,put_(W,[(x*c-z*s,y,x*s+z*c) for x,y,z in P]),'muteblue')
        turned(m,[(0,0),(.055,.01),(.06,.11),(.04,.15),(0,.155)],11,'mutewhite',T_=W@T((0,.0,0),rx=-np.pi/2)); rod(m,put_(W,(0,.13,0)),(0,0,0),.016,'postgrey',5)
    elif n=='h_hood':   # hood of sheet wrapped in foil over a griddle, its pipe goes up through the cloth
        turned(m,[(.36,0),(.37,.05),(.10,.34),(.085,.36),(.085,.95)],18,'lanefoil'); turned(m,[(.085,.36),(.10,.34),(.345,.05),(.36,0)],18,'laneshade')
    elif n=='h_wires':   # cords tied along a pole, a box with a plug
        for j in range(4):
            x=np.linspace(-1.35,1.35,10); z=-.03-.045*j*np.abs(np.sin(x*(2.1+.5*j)+j)); Q=np.c_[x,.02*j+.012*np.sin(x*7+j),z]; [rod(m,p,q,.0062,'blackmetal' if j%3 else 'mutewhite',3) for p,q in zip(Q[:-1],Q[1:])]
        bx(m,(.55,-.01,-.20),(.11,.05,.18),'mutewhite'); rod(m,(.55,0,-.11),(.50,0,-.02),.006,'blackmetal',3); bx(m,(-.62,-.01,-.13),(.24,.035,.05),'mutewhite'); [bx(m,(-.70+.07*i,-.032,-.13),(.04,.03,.035),'blackmetal') for i in range(3)]
    elif n=='h_bags':   # clear bags and a roll of paper on hooks
        [sack(m,x,0,-.34-.03*i,.065,.045,.26,c,k,9) for i,(x,c) in enumerate(((-.17,'mutewhite'),(-.02,'lanetarp'),(.13,'packblue')))]; turned(m,[(0,0),(.055,0),(.055,0),(.055,.11),(.055,.11),(0,.11)],12,'ricewhite',T_=T((.24,.0,-.16),ry=np.pi/2)); rod(m,(-.26,0,-.01),(.38,0,-.01),.007,'lanepot',4)
    elif n=='h_menu': card(m,O,0,-.30,.62,.46,.2,-.012); card(m,T(rz=np.pi),0,-.30,.62,.46,.2,-.012); bx(m,(0,0,-.30),(.64,.018,.48),'mutewhite'); [rod(m,(x,0,-.07),(x,0,.02),.004,'blackmetal',3) for x in(-.25,.25)]
    elif n=='h_strip': card(m,O,0,-.42,.24,.78,.5,-.008); card(m,T(rz=np.pi),0,-.42,.24,.78,.5,-.008); rod(m,(-.13,0,-.03),(.13,0,-.03),.007,'lanewood',4)
    elif n=='u_gas': turned(m,[(.14,.02),(.155,.05),(.155,.50),(.11,.60),(.05,.63),(.05,.70),(0,.70)],13,'muteblue'); rod(m,(0,0,.66),(.10,.0,.50),.010,'packred',4)
    elif n[:3]=='sp_':   # a metre of shelf packed with goods in printed wrappers, two deep in places
        x=-.5
        while x<.46:
            j=int(k.integers(5)); c=float(k.random()); w=(.125,.075,.085,.16,.10)[j]; q=min(int(k.integers(2,5)),max(1,int((.5-x)/w)))
            for i in range(q):
                u=x+w*(i+.5); rr=(c+.004*i)%1.
                if u+w/2>.52: break
                if j==0: bag(m,u,w*.97,.21,'lanepack',.055,'lanepack',rr)
                elif j==1: turned(m,[(.032,0),(.034,.14),(.013,.19),(.013,.20),(.016,.20),(.016,.225),(0,.225)],9,['lanepack','lanepack','lanepack','packred','packred','packred'],c=(u,0,0),rnd=rr)
                elif j==2: [turned(m,[(.039,.105*s),(.039,.105*s+.10),(0,.105*s+.10)],10,['lanepack','lanepot'],c=(u,0,0),rnd=(rr+.3*s)%1) for s in(0,1)]
                elif j==3: [bx(m,(u+k.uniform(-.006,.006),0,.035+.07*s),(w*.96,.13,.066),'lanepack',None,(rr+.23*(s%2))%1) for s in range(3)]
                else: bx(m,(u,0,.115),(w*.95,.12,.23),'lanepack',None,rr)
            x+=w*q+.006
    elif n=='w_packs':   # open carton of sweets
        dish(m,0,0,0,.45,.48,.10,'lanecard'); [bx(m,(-.165+.066*i+k.uniform(-.006,.006),-.15+.15*j,.10+.02*k.random()),(.060,.135,.055),'lanepack',T((0,0,0),rz=k.uniform(-.06,.06)),float(k.random())) for i in range(6) for j in range(3)]
    return m
'''
sub("class Shop:\n",KIT+"class Shop:\n")
sub("for n,v in s.at.items(): s.S.lib[n]=('m',lampkind() if n=='lamp' else shelfrow(int(n[2:])) if n[:2]=='sh' else ware(n[2:])); s.S.put(n,v)","for n,v in s.at.items(): s.S.lib[n]=('m',lampkind() if n=='lamp' else shelfrow(int(n[2:])) if n[:2]=='sh' else ware(n[2:]) if n[:2]=='w_' and n!='w_packs' else kit(n,np.random.default_rng(sum(map(ord,n))))); s.S.put(n,v)")
# the court keeps its own crates of sweets
sub("K.put('w_'+c(('basins','packs','packs','salad')),W@T((u,y,z+.004),s=(h/m/.47,.76,1.)))","K.put('w_'+c(('basins','sweets','sweets','salad')),W@T((u,y,z+.004),s=(h/m/.47,.76,1.)))")
sub("WARE=('jeon','gimbap','tteok','sundae','banchan','salad','basins','packs')","WARE=('jeon','gimbap','tteok','sundae','banchan','salad','basins','sweets')")
open(p,'w').write(t)
