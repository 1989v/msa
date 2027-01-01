p='jeondong.py'; t=open(p).read()
a=t.index("def saint(open_=True):"); b=t.index("def yard(lite,W1,W2):")
t=t[:a]+'''def saint(open_=True):
    """robed standing figure, arms stretched out to both sides or hands joined"""
    from sdf import S as D_; from dongnim import person; from landmarks import folds,loft
    s=D_((-1.02,-.32,-.02),(1.02,.32,1.86),.0125) if open_ else D_((-.42,-.32,-.02),(.42,.32,1.86),.0115)
    if open_:
        person(s,right=((.50,.0,1.37),(.86,-.03,1.43)),left=((-.50,.0,1.37),(-.86,-.03,1.43)),coat='jacket')
        x,y,z=s.P[...,0],s.P[...,1],s.P[...,2]; ax=np.abs(x); u=np.clip((ax-.17)/.60,0,1); top=1.425-.005*u+.03*u*u; low=1.18-.02*np.sin(u*np.pi)-.03*u; th=.075-.035*u   # wide sleeves that hang from the arms
        d=np.maximum(np.maximum(z-top,low-z),np.maximum(np.abs(y-.005)-th*(1-.45*np.clip((top-z)/.25,0,1)),np.maximum(ax-.78,.10-ax))); d=d-.012*np.cos((z-1.1)*0+ax*42+(top-z)*9)*np.clip((top-z)/.12,0,1)*np.clip((.76-ax)/.05,0,1); s.u(d.astype(np.float32),.03)
    else: person(s,right=((.25,-.03,1.12),(.05,-.20,1.20)),left=((-.25,-.03,1.12),(-.05,-.20,1.20)),coat='robe'); s.E((0,.03,1.60),(.125,.13,.18),.03); s.E((0,.06,1.30),(.20,.12,.26),.05)
    loft(s,[.02,.10,.30,.60,.90,1.15,1.36],[.265,.255,.23,.205,.18,.185,.19],[.215,.205,.185,.165,.14,.14,.11],k=.03); s.two(lambda q:s.E((q*.078,.03,1.59),(.040,.070,.150),.03)); s.E((0,.075,1.60),(.095,.055,.17),.03); x,y,z=s.P[...,0],s.P[...,1],s.P[...,2]
    s.L((0,-.095,1.565),(0,-.10,1.50),.040,.022,.02); w=np.clip((1.08-z)/.30,0,1)*(np.abs(x)<.33); s.d-=(.013*w*np.cos(np.arctan2(x,-y)*13+np.sin(z*4)*.5)).astype(np.float32)   # the skirt hangs in upright pleats
    q=np.clip((.30-np.abs(z-1.02-.75*x))/.05,0,1)*np.clip((.21-np.abs(x))/.04,0,1)*(y<0); s.d-=(.016*q+.006*q*np.cos((z-.75*x)*62)).astype(np.float32)   # cloak drawn across the chest
    s.u(s.box((0,0,.0),(.29,.25,.035),.01),.004); return s
'''+t[b:]
t=t.replace("M_='seamgrey'; o=.32;","M_='leadroof'; o=.32;",1).replace("(.075,.045,l),0,I['seamgrey']","(.075,.045,l),0,I['leadroof']")
open(p,'w').write(t)
P='../../src/pages/place/tour3d/diorama/'
q=open('parts.py').read(); q=q.replace("'churchbrick','lilacwood']","'churchbrick','lilacwood','leadroof']"); open('parts.py','w').write(q)
q=open(P+'palette.ts').read(); q=q.replace("lilacwood: [138, 144, 158],","lilacwood: [138, 144, 158], leadroof: [70, 74, 80],",1); open(P+'palette.ts','w').write(q)
