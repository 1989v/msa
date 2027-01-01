s=open('square.py').read(); k=s.index('plain=lambda f:lambda **k:')
s=s[:k]+'''# ---------------------------------------------------------------- towers along the avenue
def bay_(kind,b,n,fh,lite,c):
    """one bay of a tower front, b wide and n storeys high: x along the wall from 0, outward -y, z up from the first typical floor. c: colours"""
    m=M(); wall,glaz=c['wall'],c['glass']; H_=n*fh; q=lambda x0,x1,z0,z1,y,mat,r=.5:quad(m,E4,(x0,y,z0),(x1,y,z0),(x1,y,z1),(x0,y,z1),mat,r)
    if kind=='fins':         # two ribs of ribbed concrete to a bay, dark glass between them, an open slot under the crown
        w=b*.40; q(w,b,0,H_,0,glaz)
        if lite: q(0,w,0,H_+4.6,-.5,wall); q(w,b,H_,H_+4.6,-.05,wall); return m
        for x in(0,w*.56): bump(m,E4,x+.04,x+w*.44,0,H_+5.0,.95,wall)
        bump(m,E4,0,w,0,H_+4.4,.55,wall); [q(w,b,i*fh,i*fh+.55,-.03,'blackmetal') for i in range(1,n)]; [bump(m,E4,w+(b-w)*t-.05,w+(b-w)*t+.05,0,H_,.12,'blackmetal',cap=False) for t in(.33,.66)]; bump(m,E4,w,b,H_+1.5,H_+4.4,.35,wall); bump(m,E4,w,b,H_-.5,H_,.30,wall); q(w,b,H_,H_+1.5,.0,'sheetgrey')
    elif kind=='grid':       # square windows set into a precast wall
        w,h=b*.50,fh*.56; x0=(b-w)/2
        if lite: q(0,b,0,H_,0,wall); [q(x0,x0+w,i*fh+fh*.24,i*fh+fh*.24+h,-.03,glaz) for i in range(n)]; return m
        for i in range(n):
            z=i*fh; a,e=z+fh*.24,z+fh*.24+h; t=.5+.05*(i%3); q(0,x0,z,z+fh,0,wall,t); q(x0+w,b,z,z+fh,0,wall,t); q(x0,x0+w,z,a,0,wall,t); q(x0,x0+w,e,z+fh,0,wall,t); y=.42; q(x0,x0+w,a,e,y,glaz,.3+.1*(i*7%5)); [quad(m,E4,*p,wall,.3) for p in([(x0,0,a),(x0+w,0,a),(x0+w,y,a),(x0,y,a)],[(x0,y,e),(x0+w,y,e),(x0+w,0,e),(x0,0,e)],[(x0,0,a),(x0,y,a),(x0,y,e),(x0,0,e)],[(x0+w,y,a),(x0+w,0,a),(x0+w,0,e),(x0+w,y,e)])]; q(x0,x0+w,a+h*.60,a+h*.68,y-.06,'white'); q(x0+w*.62,x0+w*.70,a,a+h*.62,y-.06,'white'); q(0,b,z-.06,z+.06,-.03,'stone')
        q(-.04,.04,0,H_,-.03,'stone')
    elif kind=='decks':      # floor slabs that jut out, with fins and deep windows between them
        q(0,b,0,H_,.0,glaz)
        for i in range(n):
            z=i*fh
            if lite: q(0,b,z,z+fh*.40,-.4,wall); continue
            bump(m,E4,0,b,z,z+fh*.34,.42,wall,cap=True); bump(m,E4,0,b,z+fh*.93,z+fh,.75,wall)
        if not lite: bump(m,E4,0,b*.10,0,H_,.62,wall); [bump(m,E4,b*t-.04,b*t+.04,0,H_,.10,'white',cap=False) for t in(.32,.55,.78)]
    elif kind=='veil':       # glass wall behind thin upright blades, a pale line at every second floor
        q(0,b,0,H_,0,glaz)
        for i in range(0,n+1):
            z=i*fh; r=.16 if i%2 else .30
            if lite: q(0,b,z-r,z+r,-.05,wall)
            else: bump(m,E4,0,b,z-r,z+r,.22 if i%2 else .40,wall)
        if not lite: [bump(m,E4,b*t-.05,b*t+.05,0,H_,.34,wall,cap=False) for t in(.04,.29,.54,.79)]
    elif kind=='piers':      # pilasters the whole height, paired windows between, spandrels a little behind them
        q(0,b,0,H_,0,glaz)
        if lite: q(0,b*.34,0,H_+1.6,-.3,wall); [q(b*.34,b,i*fh,i*fh+fh*.36,-.1,wall) for i in range(n+1)]; return m
        bump(m,E4,0,b*.34,0,H_+1.8,.50,wall); [bump(m,E4,b*.34,b,i*fh-.02,i*fh+fh*.36,.18,wall) for i in range(n+1)]; bump(m,E4,b*.64,b*.70,0,H_,.12,wall,cap=False)
    return m
def tower(w,d,n,kind='grid',fh=3.7,bay=4.,base=5.,wall='granite',glass='pane',corner=0.,foot='glass',roof=(.5,.4,5.),lite=False,sides=(0,1,2,3),wings=(),lined=.5):
    """city tower of n storeys over a taller ground floor on a w x d rectangle. kind: see bay_; corner: width of a glazed strip at each corner; roof: share of width and depth, height of the plant room; wings: lower blocks (x0,x1,y0,y1,height)"""
    S=H.Scene(); g=S.g('b'); c=dict(wall=wall,glass=glass); H_=base+n*fh; F_=[(-w/2,-d/2,1,0,w),(w/2,-d/2,0,1,d),(w/2,d/2,-1,0,w),(-w/2,d/2,0,-1,d)]; top=H_+(4.6 if kind=='fins' else 0)
    for i,(x,y,dx,dy,L) in enumerate(F_):
        W=frame((x,y,0),(dx,dy,0),(-dy,dx,0),(0,0,1)); u=L-2*corner; k=max(1,round(u/bay)); b=u/k; nm=f'bay{i%2}'
        if lite: m=bay_(kind,b,n,fh,True,c); [g.merge(m,W@T((corner+j*b,0,base))) for j in range(k)]
        else:
            if nm not in S.lib: S.lib[nm]=bay_(kind,b,n,fh,False,c)
            S.put(nm,[W@T((corner+j*b,0,base)) for j in range(k)])
        if corner:
            for a in(0,L-corner): quad(g,W,(a,.05,base),(a+corner,.05,base),(a+corner,.05,H_),(a,.05,H_),'curtainglass'); [] if lite else [bump(g,W,a,a+corner,base+j*fh-.12,base+j*fh+.12,.06,'steel',.05) for j in range(n+1)]
        quad(g,W,(0,.35,-1.5),(L,.35,-1.5),(L,.35,base),(0,.35,base),foot); bump(g,W,0,L,base-.7,base,.30,wall,.35)
        if not lite: [bump(g,W,corner*0+j*L/max(2,round(L/bay/1.5))-.35,corner*0+j*L/max(2,round(L/bay/1.5))+.35,-1.5,base-.7,.10,wall,.35) for j in range(max(2,round(L/bay/1.5))+1)]
        if kind!='fins': bump(g,W,-.0,L,H_,H_+1.3,.12,wall)
    deck(g,[(-w/2+.05,-d/2+.05),(w/2-.05,-d/2+.05),(w/2-.05,d/2-.05),(-w/2+.05,d/2-.05)],top-.6 if kind=='fins' else H_,(top-.6 if kind=='fins' else H_)+.02,'concrete')
    if roof: box(g,(0,0,top+roof[2]/2-.5),(w*roof[0],d*roof[1],roof[2]+1),0,I[wall],lined); [] if lite else [box(g,(w*a,d*b,top+1.2),(2.6,2.,2.4),0,I['zincsteel'],.5) for a,b in((-.36,.3),(-.36,.14),(.36,-.3),(.34,.2))]
    for x0,x1,y0,y1,h in wings: r=(x0,x1,y0,y1); k=max(1,int(h//4)); [skirt4(g,r,[(0,-1.5 if i==0 else i*h/k),(0,i*h/k+h/k*.40)],wall) or skirt4(g,r,[(-.25,i*h/k+h/k*.38),(-.25,(i+1)*h/k)],glass) for i in range(k)]; skirt4(g,r,[(.1,h-.3),(.1,h+.8),(-.3,h+.8)],wall); quad(g,E4,*around(r,0,h),'concrete')
    return S
def tower_(**k): return tower(lite=True,**k),tower(**k),[]
'''+s[k:]
s=s.replace("planterpots=plain(pots)","planterpots=plain(pots),avenuetower=tower_")
# materials
s=s.replace("def surge(","def surge(",1)
for a,b in(("plinth(g,lite=False,top=11.,foot=.45,mat='granite')","plinth(g,lite=False,top=11.,foot=.45,mat='oldgranite')"),("def podium(S,lite=False,mat='granite')","def podium(S,lite=False,mat='oldgranite')"),("for r,z0,z1 in((5.15,-.6,.225),(4.80,0.,foot)): deck(g,sq(r),z0,z1,'granite')","for r,z0,z1 in((5.15,-.6,.225),(4.80,0.,foot)): deck(g,sq(r),z0,z1,'oldgranite')"),("grid(g,P,I['granite'],smooth=True)","grid(g,P,I['oldgranite'],smooth=True)"),("def sejong(lite=False,mat='goldleaf')","def sejong(lite=False,mat='warmbronze')"),("def instruments(mat='goldleaf'","def instruments(mat='warmbronze'"),("S=H.Scene(); g=S.g('b'); base='basalt'","S=H.Scene(); g=S.g('b'); base='bluestone'"),("run=7.,mat='basalt',rise","run=7.,mat='bluestone',rise")):
    assert a in s,a; s=s.replace(a,b)
i=s.index('def post_('); j=s.index('# ------',i); s=s[:i]+s[i:j].replace("'granite'","'oldgranite'").replace("'goldleaf'","'warmbronze'")+s[j:]
i=s.index('def ashlarwall('); j=s.index('# ---------------------------------------------------------------- towers',i); t=s[i:j].replace("'granite'","'oldgranite'").replace("'basalt'","'bluestone'").replace("tile='sheetgrey'","tile='seamgrey'"); s=s[:i]+t+s[j:]
i=s.index('def skirt4('); j=s.index('def ashlarwall('); s=s[:i]+s[i:j].replace("tile='sheetgrey'","tile='seamgrey'").replace("(back*0","(back*0").replace("quad(g,E4,*T_,'sheetgrey')","quad(g,E4,*T_,'patina')").replace("mat='granite'","mat='oldgranite'").replace("'concrete'","'seamgrey'")+s[j:]
# softer jets
i=s.index('def jet('); j=s.index('def plinth(',i)
s=s[:i]+"""def jet(h,seed=0):
    \"\"\"one spout of a plaza fountain: an uneven rope of water that swells and breaks into drops, in a thin veil of spray\"\"\"
    R=np.random.default_rng(seed); m=M(); F=I['foam']; z=np.linspace(0,1,9); r=(.012+.030*z**1.5)*R.uniform(.6,1.35,9); r[-1]=.004; o=np.cumsum(R.normal(0,.006,(9,2)),0); a=np.linspace(0,2*np.pi,6); grid(m,np.stack([np.stack([o[i,0]+r[i]*np.cos(a),o[i,1]+r[i]*np.sin(a),0*a+z[i]*h],-1) for i in range(9)]),F,smooth=True,flip=True)
    for k in range(20): a=R.uniform(0,6.3); t_=R.uniform(0,1.); d=.03+.17*t_; s=R.uniform(.007,.017); lathe(m,[(0,-s*1.8),(s,0),(0,s*1.4)],3,F,cap=False,c=(np.cos(a)*d,np.sin(a)*d,h*(1.06-.75*t_**1.6)))
    u,v=np.linspace(-1,1,5),np.linspace(0,1,4)
    for a in(.3,1.9): c,s=np.cos(a),np.sin(a); grid(m,np.stack([np.stack([c*u*.20,s*u*.20,0*u+k*h*1.02],-1) for k in v]),I['spray'],uv=np.stack([np.broadcast_to(u,(4,5)),np.broadcast_to(v[:,None],(4,5))],2),rnd=R.random())
    return m
"""+s[j:]
open('square.py','w').write(s)
# new bronze at the end of the list
p=open('parts.py').read(); assert "'warmbronze'" not in p; p=p.replace("'tanstone','wetpave']\n","'tanstone','wetpave']\nMATS+=['warmbronze']\n"); assert 'warmbronze' in p; open('parts.py','w').write(p)
f='../../src/pages/place/tour3d/diorama/palette.ts'; t=open(f).read(); print([l[:120] for l in t.split('\n') if 'tanstone' in l])