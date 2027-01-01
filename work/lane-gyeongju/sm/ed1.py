import re
def sub(p,pairs):
    s=open(p).read()
    for a,b in pairs:
        n=s.count(a); assert n==1,(n,p,a[:90]); s=s.replace(a,b)
    open(p,'w').write(s)
s=open('seomun.py').read()
# letters
a=s.index("_C=dict(zip("); b=s.index("LATIN=dict("); new='''_C=dict(zip('ㄱㄴㄷㄹㅁㅂㅅㅇㅈㅊㅋㅌㅍㅎ',([[(0,.92),(.95,.92),(.80,0)]],[[(.05,1),(.05,.06),(1,.06)]],[[(1,.94),(.05,.94),(.05,.06),(1,.06)]],[[(.02,.96),(.95,.96),(.95,.53),(.05,.53),(.05,.05),(1,.05)]],[[(.05,.94),(.95,.94),(.95,.06),(.05,.06),(.05,.94)]],[[(.08,1),(.08,.05),(.92,.05),(.92,1)],[(.08,.52),(.92,.52)]],[[(.52,1),(.46,.55),(0,.02)],[(.47,.56),(1,.02)]],[[(.5+.48*np.cos(a),.5+.48*np.sin(a)) for a in np.linspace(0,2*np.pi,11)]],[[(.02,.95),(.98,.95)],[(.5,.95),(.44,.5),(0,.02)],[(.46,.52),(1,.02)]],[[(.34,1.06),(.66,1.06)],[(.02,.80),(.98,.80)],[(.5,.80),(.44,.42),(0,.02)],[(.46,.44),(1,.02)]],[[(0,.92),(.95,.92),(.80,0)],[(.05,.5),(.88,.5)]],[[(1,.95),(.05,.95),(.05,.06),(1,.06)],[(.05,.5),(.95,.5)]],[[(0,.94),(1,.94)],[(0,.06),(1,.06)],[(.28,.94),(.28,.06)],[(.72,.94),(.72,.06)]],[[(.3,1.04),(.7,1.04)],[(0,.80),(1,.80)],[(.5+.38*np.cos(a),.30+.32*np.sin(a)) for a in np.linspace(0,2*np.pi,9)]])))
_V={'ㅏ':(1,[[(.30,1),(.30,0)],[(.30,.52),(1,.52)]]),'ㅑ':(1,[[(.30,1),(.30,0)],[(.30,.66),(1,.66)],[(.30,.38),(1,.38)]]),'ㅓ':(1,[[(.75,1),(.75,0)],[(0,.52),(.75,.52)]]),'ㅕ':(1,[[(.75,1),(.75,0)],[(0,.66),(.75,.66)],[(0,.38),(.75,.38)]]),'ㅣ':(1,[[(.55,1),(.55,0)]]),'ㅐ':(1,[[(.22,1),(.22,0)],[(.85,1),(.85,0)],[(.22,.52),(.85,.52)]]),'ㅔ':(1,[[(.42,1),(.42,0)],[(.95,1),(.95,0)],[(0,.52),(.42,.52)]]),'ㅗ':(0,[[(.5,1),(.5,.06)],[(0,.06),(1,.06)]]),'ㅜ':(0,[[(0,.94),(1,.94)],[(.5,.94),(.5,0)]]),'ㅠ':(0,[[(0,.94),(1,.94)],[(.32,.94),(.32,0)],[(.68,.94),(.68,0)]]),'ㅡ':(0,[[(0,.5),(1,.5)]])}
HANJA={'西':[[(0,.95),(1,.95)],[(.10,.68),(.90,.68),(.90,.05),(.10,.05),(.10,.68)],[(.36,.95),(.36,.50),(.22,.32)],[(.64,.95),(.64,.42),(.85,.40)]],'門':[[(.05,0),(.05,.98),(.42,.98),(.42,.58),(.05,.58)],[(.05,.78),(.42,.78)],[(.95,0),(.95,.98),(.58,.98),(.58,.58),(.95,.58)],[(.58,.78),(.95,.78)]],'市':[[(.5,1.06),(.5,.86)],[(0,.84),(1,.84)],[(.16,.12),(.16,.60),(.84,.60),(.84,.12)],[(.5,.84),(.5,-.04)]],'場':[[(0,.62),(.34,.62)],[(.17,.92),(.17,.20)],[(0,.12),(.36,.24)],[(.48,1),(.90,1),(.90,.70),(.48,.70),(.48,1)],[(.48,.85),(.90,.85)],[(.40,.56),(1,.56)],[(.55,.56),(.40,.30)],[(.50,.42),(.95,.42),(.90,.02),(.78,.02)],[(.66,.42),(.42,.05)],[(.82,.42),(.58,0)]]}
'''
s=s[:a]+new+s[b:]; s=s.replace("    if c in LATIN: return LATIN[c]\n","    if c in LATIN: return LATIN[c]\n    if c in HANJA: return HANJA[c]\n")
a=s.index("def board(g,W,x,z,w,h,r,fine"); b=s.index("# ---------------------------------------------------------------- the white roofs")
s=s[:a]+'''TRADES=(('이불','침구','포목','커튼'),('한복','주단','자수','비단'),('신발','모자','가방','양말'),('내복','아동복','작업복','숙녀복'),('국수','만두','분식','호떡','어묵','김밥'),('건어물','젓갈','약초','미역'),('그릇','주방','유기','소쿠리'),('과일','떡집','반찬','참기름'))
def board(g,W,x,z,w,h,r,fine,y=0.,deep=.16,up=False,trade=None):
    """name board of a shop: a coloured panel that says what is sold there"""
    m,ink=SIGN[int(r.integers(len(SIGN)))]; bx(g,(x,y-deep/2,z),(w,deep,h),m,W,.6)
    if not fine: return
    t=TRADES[int(r.integers(len(TRADES))) if trade is None else trade]; t=t[int(r.integers(len(t)))]; n=len(t); e=min(.60*w,.84*h/n/1.08) if up else min(.60*h,.84*w/n/1.12); q=1.14 if up else min(1.9,max(1.12,.62*w/n/e))
    for i,c in enumerate(t):
        o=(i-(n-1)/2)*e*q; cx,cz=(x,z-o) if up else (x+o,z)
        for s_ in glyph(c):
            P=(A_(s_)-.5)*[e*.92,e]+[cx,cz]
            for p,v in zip(P[:-1],P[1:]): u=(v-p)/max(float(np.linalg.norm(v-p)),1e-6)*.065*e; k=A_([-u[1],u[0]]); quad(g,put_(W,[(a,y-deep-.012,b) for a,b in(p-u-k,v+u-k,v+u+k,p-u+k)]),ink)
'''+s[b:]
# goods by trade
s=s.replace("""GOODS=('postred','yellow','cleanwhite','navy','rosepaint','postgreen','discream','leafred','indigocloth','honeypanel','skypaint','ringorange')""","""STOCK=(('blushpaint','discream','lilacwood','edgewhite','rosecloth','mintpaint','skycloth'),('rosecloth','lilacwood','discream','leafred','indigocloth','blushpaint','paleaqua'),('blackmetal','brownsteel','navy','maroon','wallpale','disc','discream'),('navy','slateviolet','disc','indigocloth','leafred','blackmetal','skycloth'),('ochrepanel','discream','maroon','zincsteel','wallpale','honeypanel','cleanwhite'),('ochrepanel','brownsteel','honeypanel','camopaint','discream','maroon','wallpale'),('zincsteel','cleanwhite','sheetgrey','discream','brownsteel','zincwhite','paleaqua'),('postgreen','ringorange','leafred','honeypanel','ochrepanel','discream','maroon'))""")
s=s.replace("x=w*(i+.5); k=np.random.default_rng(r.integers(1<<30)); q=k.random()","x=w*(i+.5); k=np.random.default_rng(r.integers(1<<30)); q=k.random(); tr=int(k.integers(len(TRADES))); G_=STOCK[tr]")
s=s.replace("for z in(.55,1.15,1.75): [bx(g,(x-w/2+.3+(w-.6)*(j+.5)/7,-.05,z),((w-.6)/7*.86,.10,k.uniform(.28,.5)),GOODS[int(k.integers(len(GOODS)))],W,k.random()) for j in range(7)]","for z in(.34,.86,1.38,1.90): N=int(k.integers(5,10)); [(lambda hh:bx(g,(x-w/2+.3+(w-.6)*(j+.5)/N,-.05-.05*(z<.6),z-.20+hh/2),((w-.6)/N*k.uniform(.74,.96),.10+.10*(z<.6),hh),G_[int(k.integers(7))],W,k.random()))(k.uniform(.20,.42)) for j in range(N)]; bx(g,(x,-.05,z-.22),(w-.4,.16,.03),'wallpale',W)")
s=s.replace("((w-.5)/3.2,.08,1.5),GOODS[int(k.integers(len(GOODS)))],W)","((w-.5)/3.2,.08,1.5),G_[int(k.integers(7))],W)")
s=s.replace("if signs: board(g,W,x,low+.12,w*.93,k.uniform(.72,.95),k,fine,y=-.05)","if signs: board(g,W,x,low+.12,w*.93,k.uniform(.72,.95),k,fine,y=-.05,trade=tr)")
s=s.replace("'boomyellow','blue','postgreen','rosecloth','cleanwhite','skypaint','discream')","'boomyellow','tarpblue','postgreen','rosecloth','cleanwhite','tarpblue','discream')")
# canopy
s=s.replace("-.42*4*t*(1-t)*np.sin(np.pi*min(1,.15+.75*v))) for v","-.20*4*t*(1-t)*np.sin(np.pi*min(1,.15+.75*v))) for v").replace("grid(g,P-[0,0,.03],I['milkroof'],smooth=True,rnd=.6,flip=s<0)","grid(g,P-[0,0,.09],I['milkroof'],smooth=True,rnd=.6,flip=s<0)").replace("rz(.55)-.12)) for t in(0,1)]","rz(.55)-.20)) for t in(0,1)]")
s=s.replace("grid(g,D-[0,0,.04],I['cobaltglass'],smooth=True,rnd=.5,flip=True)","grid(g,D-[0,0,.08],I['milkroof'],smooth=True,rnd=.5,flip=True)")
# clothes closer together
s=s.replace("n=11 if fine else 5; [hung(","n=17 if fine else 6; [hung(")
s=s.replace("m=M(); X=np.linspace(-3,3,7 if fine else 2)","m=M(); X=np.linspace(-3,3,7 if fine else 2)").replace("def awning(fine,mat='blue')","def awning(fine,mat='tarpblue')")
# rebuilt block
s=s.replace("pane(g,W,0,L,-.4,5.6,'precast')","pane(g,W,0,L,-.4,5.6,'rosestone')").replace("bx(g,(L/2,-.03,6.6),(L,.10,2.0),'precast',W)","bx(g,(L/2,-.03,6.6),(L,.10,2.0),'rosestone',W)").replace("(ww,.28,z1-z0),'precast',W)","(ww,.28,z1-z0),'rosestone',W)").replace("-.3,9.8) for k in range(n+1)]","-.3,4.5) for k in range(n+1)]")
s=s.replace("(39.,1.3,.55),'ringorange',V,.2)","(39.,1.3,.55),'orangered',V,.2)").replace("(6.4,.7,1.1),'precast',V)","(6.4,.7,1.1),'rosestone',V)").replace("(1.2,TY,6.2),'precast',V)","(1.2,TY,6.2),'rosestone',V)").replace("(.55,1.5,4.4),'ringorange',V,.2)","(.55,1.5,4.4),'orangered',V,.2)").replace("(6.55,1.6,.6),'ringorange',V,.2)","(6.55,1.6,.6),'orangered',V,.2)").replace("(1.7,.05,.72),'precast',V)","(1.7,.05,.72),'rosestone',V)")
s=s.replace("lid(g,q,z+h,'skypaint',rnd=.3)","lid(g,q,z+h,'sheetroof',rnd=11.5/16)")
# green roofs
s=s.replace("lid(g,green,h+.05,'limepaint',rnd=.2)","lid(g,green,h+.05,'roofpaint',rnd=.2)").replace("(1.9,1.9,.7),'limepaint',rnd=.1)","(1.9,1.9,.7),'roofpaint',rnd=.1)").replace("top-.25,'jadepaint',rnd=.4)","top-.25,'roofpaint',rnd=.4)")
# stage
s=s.replace("U=A_([[(x,-.1-3.6*t,6.9-.9*t*t) for t in np.linspace(0,1,4)] for x in(-4.9,4.9)]); grid(g,U,I['blue']","U=A_([[put_(W,(x,-.1-3.6*t,6.9-.9*t*t)) for t in np.linspace(0,1,4)] for x in(-4.9,4.9)]); grid(g,U,I['tarpblue']").replace("grid(g,U-[0,0,.1],I['blue']","grid(g,U-[0,0,.1],I['tarpblue']")
# gate
a=s.index("        for s in(1,-1): W=T(rz=0 if s>0 else np.pi); sh=.35*s"); b=s.index("        [bx(g,(x*k,0,.25),(1.5,1.5,.6),'darkgranite')")
s=s[:a]+'''        for s in(1,-1): W=T(rz=0 if s>0 else np.pi); [word(g,W,t,x*k*s,z*k,e*k,'cleanwhite',deep=dp,y=-.26,lean=l) for t,x,z,e,dp,l in(('WELCOME TO',-.1,7.78,.28,.05,.2),('SEOMUN MARKET',.75,7.32,.32,.05,.2),(name,.4,6.18,.98,.10,0.),('西門市場',.3,5.58,.46,.06,0.))]
        for Q,w in(([(-4.8,7.3),(-6.2,7.8),(-7.6,7.35),(-8.9,7.8),(-10.3,7.55)],.55),([(-5.6,6.55),(-7.,6.35),(-8.4,6.8),(-9.9,6.35),(-11.3,6.6)],.5),([(-7.3,5.75),(-8.4,5.45),(-9.5,5.75),(-10.6,5.35)],.45),([(5.2,7.5),(6.8,7.05),(8.2,7.65),(9.6,7.75),(10.4,7.15),(9.8,6.62),(9.,6.9)],.5),([(6.,6.6),(7.6,6.15),(9.2,6.4),(10.9,5.95),(11.8,5.3)],.5),([(8.3,5.35),(9.7,5.6),(10.8,5.05),(11.4,4.5)],.42)):   # ribbons of light that curl like cloud
            C=fair(A_(Q)*k,26 if fine else 12); d_=np.gradient(C,axis=0); d_/=np.linalg.norm(d_,axis=1)[:,None]; o=np.c_[-d_[:,1],d_[:,0]]*(w*k/2*np.sin(np.pi*np.linspace(.06,.94,len(C)))**.55)[:,None]; extrude(g,np.r_[C-o,(C+o)[::-1]],.26,I['yellow'],rnd=.7)
'''+s[b:]
# board gate
s=s.replace("word(g,E4,'WELCOME TO SEOMUN MARKET',.1,8.3,.26,'cleanwhite',deep=.05,y=-.29,lean=.15,pitch=.92)","word(g,E4,'WELCOME TO SEOMUN MARKET',0,8.32,.225,'cleanwhite',deep=.05,y=-.29,lean=.15,pitch=1.0); word(g,E4,'西門市場',-1.75,9.15,.34,'cleanwhite',deep=.05,y=-.29)")
a=s.index("        for x in(-.45,.5): lathe(g,[(0,-.5)"); b=s.index("        out.append(S)",a)
s=s[:a]+'''        n=16 if fine else 7
        for x,c,h in((-.42,'cleanwhite','blackmetal'),(.46,'blushpaint','brownsteel')):   # the pair of small figures on the board
            lathe(g,[(0,-.42),(.30,-.34),(.34,-.05),(.20,.20),(0,.24)],n,I[c],c=(x,-.34,9.35),sy=.4,cap=False); lathe(g,[(0,-.30),(.22,-.22),(.31,0),(.24,.22),(0,.31)],n,I['creampaint'],c=(x,-.37,9.82),sy=.5,cap=False); lathe(g,[(.30,.04),(.27,.20),(.16,.31),(0,.35)],n,I[h],c=(x,-.36,9.84),sy=.55,cap=False)
            if fine: [lathe(g,[(0,-.05),(.045,0),(0,.05)],6,I['blackmetal'],c=(x+e,-.525,9.80),sy=.4,cap=False) for e in(-.1,.1)]; [rod(g,(x+e*.28,-.36,9.42),(x+e*.50,-.36,9.64),.055,c,6) for e in(-1,1)]
'''+s[b:]
# railway and station
s=s.replace("extrude(m,Q,1.7,I['pierstone'],rnd=.5); bx(m,(0,0,.5),(2.5,2.1,1.0),'pierstone')","extrude(m,Q,1.7,I['concrete'],rnd=.5); bx(m,(0,0,.5),(2.5,2.1,1.0),'concrete')").replace("extrude(m,Q,1.9,I['pierstone'],rnd=.6)","extrude(m,Q,1.9,I['concrete'],rnd=.6)").replace("(-.42,-1.18)]),Q,I['palestone'],rnd=.45)","(-.42,-1.18)]),Q,I['concrete'],rnd=.45)").replace("(L+8,.84,1.5),'palestone')","(L+8,.84,1.5),'concrete')")
s=s.replace("bx(g,(l*.5,-.12,zt-.55),(6.2,.24,.9),'postgrey',W); word(g,W,'서문시장',l*.5,zt-.85,1.25,'cleanwhite',deep=.10,y=-.26); word(g,W,'서문시장',2.9,zc+.55,.8,'navy',deep=.05,y=-.02)","bx(g,(l-4.,-.12,zt-.62),(6.2,.24,.62),'postgrey',W); word(g,W,'서문시장',l-4.4,zt-.28,1.15,'cleanwhite',deep=.14,y=-.16); word(g,W,'서문시장',2.9,zc+.95,.78,'navy',deep=.05,y=-.02); word(g,W,'SEOMUN MARKET',2.9,zc+.55,.26,'navy',deep=.04,y=-.02,wide=.8,pitch=.95)")
s=s.replace("bw=lambda u:(Y+.9)*(1-abs(u)**2.9)**.48+.55; cr=lambda u:zp+6.5-1.5*u*u; ed=lambda u:zp+1.75+2.7*abs(u)**5","bw=lambda u:(Y+1.3)*(1-.50*abs(u)**3.4); cr=lambda u:zp+6.6-.7*u*u; ed=lambda u:zp+1.75+1.1*abs(u)**4")
# loads on the road
a=s.index("def streetfloor("); s=s[:a]+'''def roadcars(at):
    """cars on a road, each at [x, y, height, heading in degrees, kind]: c car, v van, t small truck with an open bed"""
    from seabridge import CARS,car
    S=H.Scene(); S.g('b'); A={}; lib={k:mt for k,mt in CARS}; names=[k for k,_ in CARS]
    for i,(x,y,z,a,k) in enumerate(at): n=names[(i*7+i//3)%len(names)] if k=='c' else k; A.setdefault(n,[]).append(T((x,y,z),rz=np.radians(a)))
    for n in A:
        m=M()
        if n=='t':
            bx(m,(1.45,0,1.12),(1.35,1.62,1.25),'navy'); bx(m,(1.55,0,1.42),(1.30,1.64,.52),'bayglass'); bx(m,(1.45,0,1.79),(1.20,1.58,.10),'navy'); bx(m,(-.75,0,.78),(3.0,1.66,.12),'sheetgrey'); [bx(m,(-.75,e*.82,1.0),(3.0,.05,.40),'navy') for e in(-1,1)]; bx(m,(-2.25,0,1.0),(.05,1.66,.40),'navy'); bx(m,(-.9,.1,1.12),(2.1,1.2,.56),'ochrepanel')
            for X in(-1.45,1.35): b=M(); lathe(b,[(0,-.84),(.33,-.84),(.33,.84),(0,.84)],9,I['blackmetal']); m.merge(b,T((X,0,.34),rx=np.pi/2))
        else: car('cleanwhite' if n=='v' else lib[n],n=='v')(m)
        S.lib['rc-'+n]=('m',m); S.put('rc-'+n,A[n])
    return S,None,[]
'''+s[a:]; s=s.replace("roadbridge=roadbridge,streetfloor=streetfloor)","roadbridge=roadbridge,roadcars=roadcars,streetfloor=streetfloor)")
open('seomun.py','w').write(s)
# materials
sub('parts.py',[("MATS+=['shadenet','mintglass','terracotta']","MATS+=['shadenet','mintglass','terracotta','rosestone','roofpaint','tarpblue']")])
D='../../src/pages/place/tour3d/diorama/'
sub(D+'palette.ts',[("shadenet: 24, mintglass: 26, terracotta: 24,","shadenet: 24, mintglass: 26, terracotta: 24, rosestone: 24, roofpaint: 24, tarpblue: 24,"),("shadenet: 25, mintglass: 5, terracotta: 6 }","shadenet: 25, mintglass: 5, terracotta: 6, rosestone: 9, roofpaint: 6, tarpblue: 6 }"),("shadenet: [58, 108, 74], mintglass: [134, 188, 176], terracotta: [152, 84, 64],","shadenet: [72, 132, 88], mintglass: [148, 192, 184], terracotta: [138, 90, 76], rosestone: [158, 134, 126], roofpaint: [70, 128, 78], tarpblue: [26, 58, 158],")])
sub(D+'surface.glsl.ts',[("if(kq==24&&vB.y>14.5&&vB.y<15.5&&gN.z<0.) reflectedLight.indirectDiffuse+=uSky*diffuseColor.rgb*1.35;   // daylight through a milky roof","if(kq==24&&vB.y>14.5&&vB.y<15.5&&gN.z<0.) reflectedLight.indirectDiffuse+=uSky*diffuseColor.rgb*1.35;   // daylight through a milky roof\n if(kq==24&&vB.y>24.5) reflectedLight.indirectDiffuse+=uSky*diffuseColor.rgb*.60;   // and through shade cloth")])
# light that falls through cloth and milky sheets
sub('bake.py',[("def realise(meshes,libs,insts,skip=()):\n    V=[m['p'] for m in meshes]","THIN=[]   # materials that throw no shade, set from the site (see place.py)\ndef realise(meshes,libs,insts,skip=()):\n    V=[m['p'][~np.isin(m['m'],THIN)] if len(THIN) else m['p'] for m in meshes]")])
sub('place.py',[("sp['id']=sid;","sp['id']=sid; bake.THIN=[I[k] for k in sp.get('thin',[])];")])
