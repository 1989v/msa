import json,numpy as np
F='../../src/pages/place/tour3d/diorama/'
def ed(n,R):
    s=open(n).read()
    for a,b in R: assert s.count(a)==1,(n,s.count(a),a[:90]); s=s.replace(a,b)
    open(n,'w').write(s)
s=open(F+'palette.ts').read(); i=s.index('VARIANT'); j=s.index('{',i)+1; k=s.index('}',j); assert 'ocherbrick' not in s[j:k]; s=s[:j]+' ocherbrick: 1, blockpaver: 2,'+s[j:]; open(F+'palette.ts','w').write(s)
ed(F+'palette.ts',[("ocherbrick: 17, lawn: 31","ocherbrick: 17, blockpaver: 17, lawn: 31"),("ocherbrick: [212, 146, 90]","ocherbrick: [206, 136, 78], blockpaver: [168, 156, 142]")])
ed('parts.py',[("'claytile','ocherbrick']","'claytile','ocherbrick','blockpaver']")])
s=open(F+'surface.glsl.ts').read(); a="vec3(204.,104.,64.),vec3(192.,84.,54.),vec3(146.,68.,50.),vec3(216.,134.,88.),vec3(118.,106.,96.),vec3(96.,68.,58.),vec3(120.,172.,154.)"; assert a in s
s=s.replace(a,"vec3(196.,116.,84.),vec3(184.,100.,74.),vec3(146.,80.,64.),vec3(206.,142.,106.),vec3(122.,112.,104.),vec3(98.,74.,66.),vec3(158.,202.,186.)"); open(F+'surface.glsl.ts','w').write(s)
ed(F+'hillside.ts',[("function along(line: number[][]","export function along(line: number[][]")])
ed(F+'drawn.ts',[("MURAL = 10;","MURAL = 10, PICKET = 11;"),("    if (style === FENCE)","    if (style === PICKET) { picketFence(drawing, read); continue; }\n    if (style === FENCE)"),("import { gableHouse } from './gable';","import { gableHouse, picketFence } from './gable';")])
s=open(F+'gable.ts').read(); s=s.replace("import type { Drawing, Paint, P3 } from './drawn';","import type { Drawing, Paint, P3 } from './drawn';\nimport { along } from './hillside';")
s+='''
/** White picket fence of a front garden. */
export function picketFence(draw: Drawing, line: number[][]) {
  const white = draw.paint('white', 0.7);
  along(line, 1.6, (point, length) => {
    const strip = (p: number, q: number, h0: number, h1: number, from: number, to: number, top: number) => {
      const m = (p + q) / 2;
      draw.face([point(p, to, h0), point(q, to, h0), point(q, to, h1), ...(top ? [point(m, to, h1 + top)] : []), point(p, to, h1)], white, [], [0.75]);
      draw.face([point(q, from, h0), point(p, from, h0), point(p, from, h1), ...(top ? [point(m, from, h1 + top)] : []), point(q, from, h1)], white, [], [0.65]);
    };
    strip(0, 0.09 / length, -0.5, 1.02, -0.045, 0.045, 0.05); strip(0, 1, 0.28, 0.36, -0.03, 0.01, 0); strip(0, 1, 0.68, 0.76, -0.03, 0.01, 0);
    const count = Math.max(3, Math.round(length / 0.16));
    for (let k = 1; k < count; k++) strip(k / count - 0.045 / length, k / count + 0.045 / length, 0.1, 0.86, 0.01, 0.03, 0.08);
  });
}
'''; open(F+'gable.ts','w').write(s)
ed('land.py',[("dirt=False,bare=None,slab=(),earth=()):","dirt=False,bare=None,slab=(),earth=(),turf=False):"),("            M['soil']|=(big(up('bare',2))>.6).astype(np.uint8)\n","            M['soil']|=(big(up('bare',2))>.6).astype(np.uint8)\n            if turf: M['green']|=M['soil']; M['meadow']|=M['soil']&(1-M['forest']); M['soil'][:]=0   # open ground among houses in gardens is grass, not sand\n")])
s=open('place.py').read()
def r(a,b):
    global s
    assert s.count(a)==1,(s.count(a),a[:90]); s=s.replace(a,b)
r("g_=[] if sp['hillside'].get('gable') else g_;","g_=village.turf([x['q'] for x in B]) if sp['hillside'].get('gable') else g_;")
r("and g_ and gr.soften(g_,.45)","and not sp['hillside'].get('gable') and gr.soften(g_,.45)")
r("bare=None if sp.get('infill',True) else [x['q'] for x in B])","bare=None if sp.get('infill',True) else [x['q'] for x in B],turf=bool((sp.get('hillside') or {}).get('gable')))")
r("        village.hillsteps(walls,rel,[q for k,q in hl_ if k in('footway'","        if hill.get('gable'): print('garden walls and fences',village.fronts(walls,rel,[(np.asarray(p['line'],float).reshape(-1,2)*[1,-1],village.ROADS[p['kind']]/2) for p in d_['paths'] if p['kind'] in village.ROADS and len(p['line'])>3],hp_,near_))\n        village.hillsteps(walls,rel,[q for k,q in hl_ if k in('footway'")
r("n=sp.get('suburbs',4200),towers=sp.get('towers',True))","n=sp.get('suburbs',4200),towers=sp.get('towers',True),low=sp.get('low_suburbs',False))")
open('place.py','w').write(s)
ed('land.py',[("out=4200,towers=True):","out=4200,towers=True,low=False):"),
('''    """simplified buildings on built-up land outside the detailed square. Without towers for old towns with a height limit"""''','''    """simplified buildings on built-up land outside the detailed square. Without towers for old towns with a height limit; low: houses of a farming or fishing village under coloured pitched roofs"""'''),
("m.add(np.c_[q,np.full(4,h)],[[0,1,2,3]],None,I['roof_green' if i in(1,2) else 'roof_grey'],.4); S.lib[f'far{i}']=('m',m)","m.add(np.c_[q,np.full(4,h)],[[0,1,2,3]],None,I['roof_green' if i in(1,2) else 'roof_grey'],.4); S.lib[f'far{i}']=('m',far_house(i) if low else m)"),
("def suburbs(S,rel,R,cover","def far_house(i,w=11.,d=7.5,h=3.4,rise=1.9,o=.5):\n    \"\"\"plain low house with a pitched roof, one colour a kind\"\"\"\n    m=M(); a,b=w/2,d/2; q=np.array([(-a,-b),(a,-b),(a,b),(-a,b)]); m.add(np.r_[np.c_[q,np.full(4,-3.)],np.c_[q,np.full(4,h)]],[[j,(j+1)%4,4+(j+1)%4,4+j] for j in range(4)],None,I['white'],.4); m.add([(-a,-b,h),(-a,b,h),(-a,0,h+rise),(a,-b,h),(a,b,h),(a,0,h+rise)],[[0,2,1],[3,4,5]],None,I['white'],.4)\n    mt,r=(('sheetroof',.5/16),('claytile',.06),('sheetroof',4.5/16),('sheetroof',1.5/16),('claytile',.18))[i]; z=h-rise*o/b; V=[(-a-o,-b-o,z),(a+o,-b-o,z),(a+o,0,h+rise+.1),(-a-o,0,h+rise+.1),(a+o,b+o,z),(-a-o,b+o,z)]; m.add(V,[[0,1,2,3],[4,5,3,2]],None,I[mt],r); return m\ndef suburbs(S,rel,R,cover")])
s=open('village.py').read(); a="def hillsteps(rows,rel,paths"; assert s.count(a)==1
s=s.replace(a,'''def turf(houses,out=13.):
    """grass round the houses of a village in woodland, one ring for every cluster"""
    g=unary_union([Polygon(q).buffer(out,quad_segs=3) for q in houses]).simplify(.6); return [np.array(p.exterior.coords)[:-1].tolist() for p in getattr(g,'geoms',[g])]
def fronts(rows,rel,ways,houses,near,reach=17.,high=1.25,seed=5):
    """front gardens along the lanes of a village on a slope: a wall of rough stones where the ground rises from the lane, a white picket fence on part of the other side. ways: (line, half width). Returns their numbers"""
    T=STRtree(houses); by=lambda c:near(c) and any(houses[i].distance(Point(c))<reach for i in T.query(Point(c).buffer(reach))); L=[q for q,_ in ways]; W_=[(q,w+1.15) for q,w in ways]; t=[]; n=edges(t,rel,W_,houses,L,by,5,0,.10,4.2,3,True,high); i=0
    while i<len(t): t[i+2]=55; t[i+3]=0; i+=5+3*t[i+4]
    rows+=t; t=[]; r=np.random.default_rng(seed); m=edges(t,rel,[(np.array([LineString(q).interpolate(v).coords[0] for v in np.linspace(a,a+14,8)]),w) for q,w in W_ for a in np.arange(3,LineString(q).length-16,18) if r.random()<.55],houses,L,by,11,0,-.05,4.2,3); rows+=t; return n,m
'''+a)
a="    wall,tile=look or (pick(walls),pick(tiles)); shutters,balcony,dormers,chimney="; assert s.count(a)==1; i=s.index(a); j=s.index("; x0,x1,y0,y1=B[0]",i); s=s[:j]+"\n    if timber: wall,tile,balcony,dormers,most=4,0,0,0,1   # a half-timbered hall of one storey under a high roof\n    "+s[j+2:]
open('village.py','w').write(s)
# the square: paving, bands and planters inside the model of the gate
c=np.array([-109.9,52.7]); th=np.radians(-111+90); R_=np.array([[np.cos(th),-np.sin(th)],[np.sin(th),np.cos(th)]]); q=json.load(open('sites/tour-129489.json')); P=np.array(q['paved'][0]); loc=((P-c)@R_).round(2).tolist()
ed('sights.py',[("brick='ocherbrick',seed=2):","brick='ocherbrick',court=None,seed=2):"),("    a0,a1=x+W_/2-.1,-w/2+.1; box(g,((a0+a1)/2,y,2.0)","""    if court:
        from shapely.geometry import Polygon,box as rect,Point; Q=Polygon(court).buffer(0); z=.07
        def lay(p,z,m):
            for v in getattr(p,'geoms',[p]):
                if v.geom_type!='Polygon' or v.area<.05: continue
                E=np.array(v.exterior.coords)[:-1]; E=E if area(E)>0 else E[::-1]; f,_=tri(E); g.add(np.c_[E,np.full(len(E),z)],[[int(i) for i in t] for t in f],[[tuple(E[i]*.6) for i in t] for t in f],I[m],.5)
        lay(Q.buffer(-.18),z,'blockpaver'); E=np.array(Q.exterior.coords)[:-1]; E=E if area(E)>0 else E[::-1]
        [lay(rect(-60,u,60,u+.7).intersection(Q.buffer(-.18)),z+.012,'brickred') for u in np.arange(-60,30,5.2)]
        for a_,b_ in zip(E,np.roll(E,-1,0)): l_=np.linalg.norm(b_-a_); box(g,(0,0,-.2),(l_+.1,.22,.62),0,I['granite'],T=T((*(a_+b_)/2,0),rz=np.arctan2(*(b_-a_)[::-1])))
        for u,v in((-10.8,-7.),(-7.2,-7.8),(-15.6,-10.),(-14.2,-18.),(-1.,-23.),(-12.,-26.)):
            if not Q.buffer(-1.6).contains(Point(u,v)): continue
            W=T((u,v,0),rz=float(r.uniform(-.2,.2))); box(g,(0,0,.42),(2.3,.95,.62),0,I['redroof'],T=W); [box(g,(0,0,h_),(2.42,1.07,.09),0,I['timber'],T=W) for h_ in(.14,.7)]; box(g,(0,0,.80),(2.1,.76,.22),0,I['lawn'],T=W)
            for _ in range(46): a_,b_=r.uniform(-1.02,1.02),r.uniform(-.36,.36); s_=float(r.uniform(.10,.2)); box(g,(a_,b_,.92+s_*.6),(s_,s_,s_*1.3),0,I['housepaint' if r.random()<.55 else 'lawn'],T=W@T(rz=float(r.uniform(0,3))),rnd=float((r.choice([2,5,11,15])+.5)/16))
    a0,a1=x+W_/2-.1,-w/2+.1; box(g,((a0+a1)/2,y,2.0)""")])
L=open('landmarks.json').read().split('\n'); k=[i for i,l in enumerate(L) if '"id": "dogil-gate"' in l][0]; e=json.loads(L[k].rstrip(',')); e['args']={'court':loc}; L[k]=json.dumps(e,ensure_ascii=False)+(',' if L[k].endswith(',') else ''); open('landmarks.json','w').write('\n'.join(L)); json.loads('\n'.join(L))
q.pop('grass'); q['flat']=[[-116,38,27]]; q['low_suburbs']=True; q['suburbs']=700; json.dump(q,open('sites/tour-129489.json','w'),ensure_ascii=False,indent=1)
