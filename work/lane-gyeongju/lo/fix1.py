p='magicisland.py'; s=open(p).read()
def r(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:90]); s=s.replace(a,b)
r("from masonry import pt,poly,quad,bump,wall,hole,ogive,head,frame_y\n","from masonry import pt,poly,quad,bump,wall,hole,ogive,head,frame_y\nfrom steam import tube\n")
r("DK,GD,GL,LD='dark','goldpaint','glass','leadroof'","DK,GD,GL,LD='dark','ochrebronze','glass','leadroof'")
# battlements: broader blocks closer together, deeper steps under them
r("out=.32,h=1.1,pitch=1.02,w=.58,drop=1.15","out=.40,h=1.05,pitch=1.10,w=.70,drop=.95")
r("if fine: bump(g,W,x-t*.5,x+t*.5,lo-.26,lo,out*.78,CL); bump(g,W,x-t*.27,x+t*.27,lo-.50,lo-.26,out*.44,CL)","bump(g,W,x-t*.5,x+t*.5,lo-.34,lo,out*.80,CL); fine and bump(g,W,x-t*.30,x+t*.30,lo-.66,lo-.34,out*.48,CL)")
r(",.34,1.05,fine=fine) for i,(W,L,e)" if False else "battle(S,g,W,L,20.75,e,.34,1.05,fine=fine)","battle(S,g,W,L,20.75,e,.40,1.0,fine=fine)")
r(".24,.95,.95,.55,.9,corner",".30,.92,1.0,.66,.8,corner")
r("zf-drop-.42,zf-drop-.06,out*.62,CL); bump(g,W,-e*.2,e*.2,zf-drop-.64,zf-drop-.42,out*.34,CL)","zf-drop-.44,zf-drop-.06,out*.74,CL); bump(g,W,-e*.22,e*.22,zf-drop-.74,zf-drop-.44,out*.44,CL)")
# passage: dark inside
r("(-a,0,4.9),(-b,0,4.9),ST)","(-a,0,4.9),(-b,0,4.9),'umber')"); r("(b,0,4.9),(a,0,4.9),ST),g.add([(x0,a,4.9)","(b,0,4.9),(a,0,4.9),'umber'),g.add([(x0,a,4.9)")
r("fine and grille(g,Fr(-11.0),xc,4.2,3.95,top,fine)","deck(g,R4(x0,x1,-10.9,11.9),lo+1.0+.02,'jetgrey'); fine and grille(g,Fr(-11.0),xc,4.2,3.6,top,fine)")
# hangings, crest and figure over the gate
r("-.14,'azurecloth'); fine and shield(g,F@T((0,-.14,0)),x,9.3,.72,.9,.03,'white',None,GD)","-.14,'skycloth'); fine and (shield(g,F@T((0,-.14,0)),x,9.3,.66,.86,.03,'inkfront' if 'inkfront' in I else DK,None,'white'),[poly(g,F,np.array([(-.10,-.16),(.10,-.16),(.10,.16),(-.10,.16)])@np.array([(.707,.707),(-.707,.707)])+[x+u,v],-.16,'white') for v in(8.25,10.35) for u in(-.34,0.,.34)])")
a=s.index("        shield(g,F,-.5,12.45,1.15,2.15"); b=s.index("        top=lambda v:3.1"); s=s[:a]+"        crest(g,F,-.5,12.35,fine); figure(g,(-.5,-12.42),13.62,fine)\n"+s[b:]
# chimney breast with sloping shoulders, and the two round ornaments beside it
r("ch=[(2.05,6.5),(2.05,9.5),(1.55,10.2),(1.05,10.6),(.95,11.4),(.72,12.2),(.72,13.6),(.50,14.2),(.50,19.3)]","ch=[(2.30,6.5),(2.30,8.6),(2.16,8.75),(2.16,9.9),(1.75,10.5),(1.25,10.9),(1.16,11.5),(.84,12.3),(.84,13.7),(.58,14.3),(.58,19.3)]")
r("for z0,z1,o in((19.2,19.45,.10),(19.45,19.95,.02),(19.95,20.15,.10)): box(g,(c[0],c[1],(z0+z1)/2),(1.0+2*o,.8+2*o,z1-z0),0,I[CL])","for z0,z1,o in((19.2,19.45,.10),(19.45,19.95,.02),(19.95,20.15,.10)): box(g,(c[0],c[1],(z0+z1)/2),(1.16+2*o,.8+2*o,z1-z0),0,I[CL])\n        for s_ in(-1,1): W=Bk(8.2); u=-c[0]+s_*2.0; t=np.arange(13)/13*TAU; rim(g,W,np.c_[np.cos(t)*.34,np.sin(t)*.34]+[u,11.45],np.c_[np.cos(t)*.56,np.sin(t)*.56]+[u,11.45],.34,GD,0.,True); poly(g,W,np.c_[np.cos(t)*.36,np.sin(t)*.36]+[u,11.45],-.10,DK); bump(g,W,u-.20,u+.20,10.55,11.0,.30,CL)")
r("u=-x; poly(g,B,rect(u-.62,u+.62,6.6,9.55)","u=-x*1.14; poly(g,B,rect(u-.50,u+.50,6.6,9.25)"); r("poly(g,B,rect(u+a-.2,u+a+.2,z,z+.48),-.06,GL) for a in(-.28,.28) for z in(7.0,7.58,8.16,8.74)","poly(g,B,rect(u+a-.17,u+a+.17,z,z+.46),-.06,GL) for a in(-.22,.22) for z in(6.9,7.45,8.0,8.55)"); r("rim(g,B,rect(u-.62,u+.62,6.6,9.55),rect(u-.78,u+.78,6.5,9.75)","rim(g,B,rect(u-.50,u+.50,6.6,9.25),rect(u-.66,u+.66,6.5,9.45)")
# the western stair: solid up to the bend, then one sweeping arch to the wall
a=s.index("lambda t:lo if t<.42"); b=s.index(" else 5.7)",a)+len(" else 5.7)"); s=s[:a]+"lambda t:lo if t<.50 else lo+(5.35-lo)*np.sqrt(1-(1-min(1.,(t-.50)/.30))**2.2))"+s[b:]
r("n=26 if fine else 13; u=","n=44 if fine else 22; u=")
r("        if fine:\n            S.put('isle_baluster',np.array(bal))","        for c,z in(((10.75,-1.55),6.62),((10.75,1.35),6.62)): turn(g,c,[(.05,z-1.9),(.20,z-1.7),(.10,z-1.5),(.30,z-1.2),(.42,z-.9),(.42,z+1.2),(.54,z+1.28),(.54,z+1.5),(.30,z+1.62),(.0,z+1.72)],CL,8)   # posts where it meets the wing, with a drop below\n        if fine:\n            S.put('isle_baluster',np.array(bal))")
# ornaments on the keep: knobs along the great niche
r("    W=A[7][0]; L=A[7][1]; patch(g,W,.3,1.0","    if fine:\n        k_=arched(xc,3.95,13.6,15.4,3.0)[1:-1]; l_=np.r_[0,np.cumsum(np.hypot(*np.diff(k_,axis=0).T))]\n        for d in np.arange(.3,l_[-1],.72): x_,z_=np.interp(d,l_,k_[:,0]),np.interp(d,l_,k_[:,1]); tube(g,[(x_,-3.0,z_),(x_,-3.16,z_),(x_,-3.24,z_)],[.15,.13,.03],CL,5,cap=False)\n        bump(g,F,xc-.16,xc+.16,18.15,18.75,.18,CL); bump(g,F,xc-.34,xc+.34,18.34,18.52,.14,CL)\n    W=A[7][0]; L=A[7][1]; patch(g,W,.3,1.0")
# winged horse, crest, figure
a=s.index("def horse(g,c,z):"); b=s.index("def timber("); s=s[:a]+'''def horse(g,c,z):
    """weather vane: a winged horse at the gallop over an arrow"""
    a=np.radians(25); W=frame((*c,z),(np.cos(a),np.sin(a),0),(-np.sin(a),np.cos(a),0),(0,0,1)); m=M(); k=lambda P,r,n=6:tube(m,P,r,GD,n)
    k([(-.80,0,.62),(-.66,0,.66),(-.35,0,.60),(0,0,.56),(.35,0,.62),(.58,0,.66),(.72,0,.62)],[.05,.19,.25,.22,.25,.22,.06],8); k([(-.58,0,.72),(-.82,0,1.02),(-.96,0,1.30)],[.20,.14,.10]); k([(-.92,0,1.34),(-1.10,0,1.24),(-1.30,0,1.08)],[.12,.10,.06]); k([(-.90,0,1.40),(-.88,0,1.54)],[.05,.01],4)
    for y,P in((.13,[(-.60,.48),(-1.00,.42),(-1.06,.12),(-1.22,.10)]),(-.13,[(-.56,.46),(-.90,.22),(-.72,-.06),(-.84,-.10)]),(.13,[(.56,.48),(.86,.24),(1.10,.26),(1.34,.10)]),(-.13,[(.52,.46),(.70,.12),(.98,.02),(1.14,-.14)])): k([(x,y,v) for x,v in P],[.13,.075,.05,.055],5)
    k([(.70,0,.72),(.96,0,.88),(1.20,0,.72),(1.38,0,.48)],[.05,.09,.08,.01],5); k([(-.86,0,1.32),(-.66,0,1.12),(-.50,0,.90)],[.03,.10,.02],4)
    for s in(-1,1):
        root=np.array([-.25,s*.16,.78])
        for i,(x,v,r) in enumerate(((.05,1.0,.06),(.30,.94,.055),(.52,.80,.05),(.68,.60,.045),(.76,.38,.04))): k([root+[i*.06,0,0],root+[x*.55,s*.30,v*.62],root+[x,s*.42,v]],[r,r*1.5,.01],4)
    k([(-1.75,0,-.16),(1.60,0,-.16)],[.028,.028],4); m.add(np.array([(-2.05,0,-.16),(-1.72,0,-.03),(-1.72,0,-.29)]),[[0,1,2],[2,1,0]],None,I[GD],.5); m.add(np.array([(1.50,0,-.16),(1.78,0,.0),(1.78,0,-.32)]),[[0,1,2],[2,1,0]],None,I[GD],.5); g.merge(m,W)
def crest(g,W,x,z,fine):
    """carved coat of arms on the parapet above the gate"""
    bump(g,W,x-.62,x+.62,z-1.0,z+1.15,.50,CL); bump(g,W,x-.74,x+.74,z+1.0,z+1.27,.66,CL)
    if not fine: shield(g,W@T((0,-.5,0)),x,z,1.0,1.4,.12,ST); return
    Q=W@T((0,-.50,0)); shield(g,Q,x,z-.08,1.16,1.62,.10,CL,None,ST); t=np.arange(13)/13*TAU; rim(g,Q,np.c_[np.cos(t)*.27,np.sin(t)*.34]+[x,z-.05],np.c_[np.cos(t)*.37,np.sin(t)*.45]+[x,z-.05],.20,CL,0.,True)
    b=lambda u,v,r,d:tube(g,[(Q@np.array([x+u,y,z+v,1]))[:3] for y in(0.,-d*.7,-d)],[r,r*.8,r*.15],CL,7,cap=False); b(0,-.05,.25,.34); [b(u,v,.13,.24) for u,v in((-.44,.52),(.44,.52),(-.47,-.42),(.47,-.42),(0,-.72),(-.22,.70),(.22,.70),(0,.60))]
def figure(g,c,z,fine):
    """small gilded figure on the crest: a long robe and a crown"""
    h=.74; turn(g,c,[(.27,z),(.25,z+.25*h),(.16,z+1.0*h),(.20,z+1.35*h),(.17,z+1.50*h),(.06,z+1.58*h),(.11,z+1.70*h),(.10,z+1.86*h),(.0,z+2.0*h)],GD,10 if fine else 6,soft=True)
    if fine: [tube(g,[(c[0]+s*.17,c[1],z+1.42*h),(c[0]+s*.26,c[1]-.06,z+1.10*h),(c[0]+s*.08,c[1]-.22,z+1.02*h)],[.06,.05,.04],GD,5) for s in(-1,1)]; turn(g,c,[(.11,z+1.84*h),(.14,z+2.0*h),(.0,z+2.02*h)],GD,6)
'''+s[b:]
open(p,'w').write(s)
p='~/.cache/msa-diorama/lane-gyeongju/lo/mats.py'; s=open(p).read()
for a,b in(("(230,224,210)","(216,208,194)"),("(208,186,172)","(200,180,166)"),("(108,164,206)","(104,136,168)"),("(92,160,216)","(96,144,192)"),("(142,128,120)","(128,115,106)")): assert a in s,a; s=s.replace(a,b)
open(p,'w').write(s)
p='~/.cache/msa-diorama/lane-gyeongju/lo/storybook.glsl'; s=open(p).read(); a="h*(k>.12?.9:0.)*(1.-R01(px,.10,.45))"; assert a in s; s=s.replace(a,"h*(k>.12?.72:0.)*(1.-R01(px,.05,.22)*(hip?.55:.9))"); open(p,'w').write(s)
