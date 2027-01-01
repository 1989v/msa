import re
F='../../src/pages/place/tour3d/diorama/'
def ed(n,R):
    s=open(n).read()
    for a,b in R: assert s.count(a)==1,(n,s.count(a),a[:90]); s=s.replace(a,b)
    open(n,'w').write(s)
ed(F+'drawn.ts',[("const HILL_HOUSE = 8;","const HILL_HOUSE = 8, GABLE_HOUSE = 10;"),("{ hillHouse(drawing, rows.subarray(at, at + 6 + n * 4)); at += 6 + n * 4; continue; }","{ (facade >= GABLE_HOUSE ? gableHouse : hillHouse)(drawing, rows.subarray(at, at + 6 + n * 4)); at += 6 + n * 4; continue; }"),("import { hillFence,","import { gableHouse } from './gable';\nimport { hillFence,")])
ed(F+'palette.ts',[("sheetroof: 39, lawn: 31","sheetroof: 39, claytile: 40, lawn: 31"),("sheetroof: [62, 128, 196],","sheetroof: [62, 128, 196], claytile: [198, 98, 62],")])
s=open(F+'surface.glsl.ts').read(); i=s.index("vec3 dColor(vec3 N){"); s=s[:i]+"const vec3 CLAY[8]=vec3[8](vec3(204.,104.,64.),vec3(192.,84.,54.),vec3(146.,68.,50.),vec3(216.,134.,88.),vec3(118.,106.,96.),vec3(96.,68.,58.),vec3(120.,172.,154.),vec3(104.,106.,112.));\n"+s[i:]
i=s.index("  if(kd==39){"); j=s.index("\n",i)+1
s=s[:j]+"  if(kd==40){ int i=int(r*8.); float s=fract(r*8.); vec2 g=vec2(vQ.x/.30,vQ.y/.36), e=fract(g); float f=(1.-R01(max(fwidth(g.x),fwidth(g.y)),.3,1.1))*step(.001,abs(vQ.x)+abs(vQ.y)), w=.5+.5*cos((e.x-.5)*6.2832); c=L(CLAY[i])*mix(.84,1.12,s)*mix(1.,mix(.80,1.16,h1(floor(g))),f); c*=mix(.86,mix(.70,1.08,w)*mix(.42,1.,smoothstep(0.,.16,e.y)),f); c=mix(c,L(vec3(96.,86.,76.)),R01(n1.x,.62,.90)*.30); c=mix(c,c*.74,R01(n0.y,.5,.8)*.35); gH=(w*.020+(1.-e.y)*.022)*f; gHs=1.; gRough=.78; return c*.74*(.88+.24*n2.z); }\n"+s[j:]
open(F+'surface.glsl.ts','w').write(s)
s=open('parts.py').read(); a="MATS+=['housepaint','sheetroof']"; assert s.count(a)==1; open('parts.py','w').write(s.replace(a,"MATS+=['housepaint','sheetroof','claytile']"))
s=open('village.py').read(); a="def hillsteps(rows,rel,paths"; assert s.count(a)==1
R=open(__import__('os').environ['S']+'/gvs/rects.py').read(); R=R[R.index('def rects'):]
s=s.replace(a,R+'''GABLE_WALLS=((4,.74),(3,.15),(5,.05),(7,.06)); GABLE_TILES=((0,.5),(1,.3),(3,.1),(2,.07),(4,.03))
def gablehouse(rows,rel,q,seed,ways,full=True,timber=False,most=2,tower=None,walls=GABLE_WALLS,tiles=GABLE_TILES,look=None):
    """a house under a steep tiled gable, drawn by gable.ts: the outline is cut into rectangles, the largest is the house and the others are wings with a gable of their own. tower: [x, y, radius, storeys]. look: (wall, tile) colours that are known.
    Appends the records and returns the prisms for the light bake"""
    r=np.random.default_rng(seed); pick=lambda t:int(t[int(np.searchsorted(np.cumsum([w for _,w in t])/sum(w for _,w in t),r.random()))][0]); a0,M,B=rects(q); G=[]
    if not B: return G
    wall,tile=look or (pick(walls),pick(tiles)); shutters,balcony,dormers,chimney=int(r.random()<.6),int(r.random()<.5),int(r.choice([0,1,2],p=[.45,.3,.25])),int(r.random()<.55); x0,x1,y0,y1=B[0]; at=lambda x,y:np.array([x,y])@M; g_=lambda c:float(rel.at(*c))
    def emit(box,along,inside,big,n_,floor,low,door):
        X0,X1,Y0,Y1=box; c=[(X0,Y0),(X1,Y0),(X1,Y1),(X0,Y1)]; c=c if along else c[1:]+c[:1]; c=np.array([at(*p) for p in c]); d=np.round(c*10).astype(int); m=(c+np.roll(c,-1,0))/2; gr=np.array([g_(p) for p in c]); gm=np.array([g_(p) for p in m])
        first=[min(n_-1,sum(max(gm[i],gr[i],gr[(i+1)%4])>floor+s*2.75+.8 for s in range(n_))) for i in range(4)]
        side=[3 if i==inside else 1 for i in range(4)]
        if door is not None:
            k=min((i for i in range(4) if i!=inside),key=lambda i:(ways.distance(Point(m[i])) if ways is not None else 30.)+3.*(gm[i]-gm.min())-min(np.linalg.norm(c[(i+1)%4]-c[i]),8.)*.4); side[k]=2; first[k]=min(low,n_-1)
        L_=np.linalg.norm(c[1]-c[0]); code=tile|wall<<3|shutters<<8|(balcony if big else 0)<<9|(dormers if big and L_>7 else 0)<<10|int(timber)<<12|(chimney if big else 0)<<13
        rows.extend([10 if full else 11,n_,int(round(floor*10)),int(r.integers(1,30000)),code,4,*d[0],*np.diff(d,axis=0).ravel(),*[side[i] if side[i]==3 else side[i]|first[i]<<2 for i in range(4)],*np.round(gr*10).astype(int)]); G.append((c,float(gr.min())-.6,float(floor+n_*2.75+.35*np.linalg.norm(c[2]-c[1]))))
    w,d=x1-x0,y1-y0; along=w>d if abs(w-d)>2.2 else abs(g_(at(x0,(y0+y1)/2))-g_(at(x1,(y0+y1)/2)))>abs(g_(at((x0+x1)/2,y0))-g_(at((x0+x1)/2,y1)))   # a square house turns its gable down the slope
    C=[at(x,y) for x,y in((x0,y0),(x1,y0),(x1,y1),(x0,y1))]; m=[(C[i]+C[(i+1)%4])/2 for i in range(4)]; k=min(range(4),key=lambda i:(ways.distance(Point(m[i])) if ways is not None else 30.)); g0=min(map(g_,C)); floor=g_(m[k])+.25; low=0; n_=min(most,1+int(w*d>58 and r.random()<.62))
    while floor-g0>2.2 and low<2: floor-=2.75; low+=1
    n_+=low; emit(B[0],along,None,True,n_,floor,low,True)
    for X0,X1,Y0,Y1 in B[1:]:
        gaps=[abs(X0-x1),abs(X1-x0),abs(Y0-y1),abs(Y1-y0)]; j=int(np.argmin(gaps))
        if gaps[j]>.8 or min(X1-X0,Y1-Y0)<1.2: continue
        reach=min(((Y1-Y0) if j<2 else (X1-X0))/2+.3,((x1-x0) if j<2 else (y1-y0))/2); box=[(X0-reach,X1,Y0,Y1),(X0,X1+reach,Y0,Y1),(X0,X1,Y0-reach,Y1),(X0,X1,Y0,Y1+reach)][j]
        # sides of a rectangle run south, east, north, west; with the ridge across they start from the east
        emit(box,j<2,[3,1,3,1][j],False,max(1,n_-int(n_-low>1 and r.random()<.5)),floor,low,None)
    if tower:
        x,y,t,s=tower; c=np.array([[x+t*np.cos(v),y+t*np.sin(v)] for v in np.arange(8)*np.pi/4+np.pi/8]); e=np.round(c*10).astype(int); gr=np.array([g_(p) for p in c]); rows.extend([10 if full else 11,s+low,int(round(floor*10)),int(r.integers(1,30000)),tile|wall<<3,8,*e[0],*np.diff(e,axis=0).ravel(),*[1]*8,*np.round(gr*10).astype(int)]); G.append((c,float(gr.min())-.6,float(floor+(s+low)*2.75+t)))
    return G
'''+a); open('village.py','w').write(s)
s=open('place.py').read()
def r(a,b):
    global s
    assert s.count(a)==1,(s.count(a),a[:90]); s=s.replace(a,b)
r("            g=village.hillhouse(city,","""            if any(np.hypot(c[0]-z[0],c[1]-z[1])<z[2] for z in hill.get('gable',[])):
                [land.prism(occ,*g) for g in village.gablehouse(city,rel,q,zlib.crc32(b['osm'].encode()),hw_,near_(c),b['osm'] in hill.get('timber',[]),tower=hill.get('tower',{}).get(b['osm']),look=hill.get('look',{}).get(b['osm']))]; cnt['hill']=cnt.get('hill',0)+1; continue
            g=village.hillhouse(city,""")
open('place.py','w').write(s)
