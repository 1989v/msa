s=open('village.py').read(); a="def lines3(rows):"; i=s.index(a); j=s.index("def edges(rows,rel,",i)
s=s[:i]+'''def lots(ways,taken,open_,built,zones,near,small=.8,up=None,cell=.25,seed=31):
    """houses for a hillside village whose streets are mapped but whose houses are not: rows along both sides of every way, then the ground behind them. They are estimates and carry no name.
    ways: (line, half width, whether a painted wall stands on its upper side). taken: outlines of mapped buildings. open_: ground that stays clear. built(x,y): share of built land. up(x,y): height, to tell the upper side"""
    r=np.random.default_rng(seed); Z=np.array([z[:3] for z in zones],float); lo=(Z[:,:2]-Z[:,2:]).min(0); n=np.ceil(((Z[:,:2]+Z[:,2:]).max(0)-lo)/cell).astype(int); P=lambda q:np.round((np.asarray(q,float)[:,:2]-lo)/cell*16).astype(np.int32); no=np.zeros((n[1],n[0]),np.uint8); X,Y=np.meshgrid(lo[0]+(np.arange(n[0])+.5)*cell,lo[1]+(np.arange(n[1])+.5)*cell)
    in_=lambda c,V:any(np.hypot(c[0]-z[0],c[1]-z[1])<z[2] for z in V); no[~np.any([np.hypot(X-z[0],Y-z[1])<z[2] for z in Z],0)]=1; no[cv2.resize((built(X[::8,::8],Y[::8,::8])<.45).astype(np.uint8),(n[0],n[1]),interpolation=cv2.INTER_NEAREST)>0]=1
    for q in [*taken,*open_]: cv2.fillPoly(no,[P(q)],1,cv2.LINE_8,4); cv2.polylines(no,[P(q)],True,1,int(2/cell),cv2.LINE_8,4)
    for q,w,_ in ways: cv2.polylines(no,[P(q)],False,1,max(1,int(2*(w+.45)/cell)),cv2.LINE_8,4)
    out=[]
    def put(c,t,w,d,gap):
        f=np.array([-t[1],t[0]]); g=np.array([c+t*a*w/2+f*b*d/2 for a,b in((-1,-1),(1,-1),(1,1),(-1,1))]); a,b=np.floor((g.min(0)-lo)/cell).astype(int)-1,np.ceil((g.max(0)-lo)/cell).astype(int)+2
        if a.min()<0 or b[0]>n[0] or b[1]>n[1]: return False
        m=np.zeros((b[1]-a[1],b[0]-a[0]),np.uint8); cv2.fillPoly(m,[P(g)-(a*16).astype(np.int32)],1,cv2.LINE_8,4)
        if (no[a[1]:b[1],a[0]:b[0]]&m).any(): return False
        cv2.fillPoly(no,[P(g)],1,cv2.LINE_8,4); cv2.polylines(no,[P(g)],True,1,max(1,int(2*gap/cell)),cv2.LINE_8,4); out.append(g); return True
    size=lambda c:(small*r.uniform(7,11.5),small*r.uniform(6.6,9.6),r.uniform(.4,1.3)) if in_(c,near) else (r.uniform(8,13),r.uniform(7.5,11),r.uniform(1.,2.4))
    for q,hw,wall in ways:
        l=LineString(q)
        for side in(1,-1):
            s=r.uniform(.5,2.)
            while s<l.length-3:
                w,d,gap=size(l.interpolate(s).coords[0]); a,b=(np.array(l.interpolate(v).coords[0]) for v in(s,min(l.length,s+w))); t=b-a
                if np.linalg.norm(t)<3: break
                t/=np.linalg.norm(t); f=np.array([-t[1],t[0]])*side; m=(a+b)/2; back=hw+r.uniform(.6,1.2)
                if wall and up is not None and float(up(*(m+f*6)))>float(up(*(m-f*6))): back+=2.3
                s+=w+gap if put(m+f*(back+d/2),t,w,d,gap) else 1.2
    L=[LineString(q) for q,_,_ in ways]; T=STRtree(L); K=[]
    for x,y in np.stack(np.meshgrid(np.arange(lo[0],lo[0]+n[0]*cell,1.7),np.arange(lo[1],lo[1]+n[1]*cell,1.7)),-1).reshape(-1,2)+r.uniform(-.5,.5,(1,2)):
        i,j=int((y-lo[1])/cell),int((x-lo[0])/cell)
        if 0<=i<n[1] and 0<=j<n[0] and not no[i,j]: p=Point(x,y); k=T.nearest(p); K.append((L[k].distance(p),x,y,k))
    for u,x,y,k in sorted(K):
        if u>48: break
        v=L[k].project(Point(x,y)); a,b=(np.array(L[k].interpolate(max(0,min(L[k].length,v+e))).coords[0]) for e in(-2,2)); t=(b-a)/(np.linalg.norm(b-a)+1e-9); c=np.array([x,y])
        for shrink in(1.,.78):
            w,d,gap=size(c)
            if put(c,t,w*shrink,d*shrink,gap): break
    return out
'''+s[j:]; open('village.py','w').write(s)
s=open('place.py').read(); a="    low=[(0,0,1e6)] if sp.get('low') is True"; assert s.count(a)==1
s=s.replace(a,"""    if (sp.get('hillside') or {}).get('lots'):   # houses the map lacks, estimated from the lanes
        h_=sp['hillside']; c0,r0=land.Cover(sid,lat,lon),land.Relief(lat,lon,R,hill=True); P_=[(p,np.asarray(p['line'],float).reshape(-1,2)*[1,-1]) for p in d['paths'] if len(p['line'])>2 and p['kind'] not in('stream','river','drain')]
        d['buildings']+=[dict(osm=f'lot/{i}',kind='house',ring=(np.r_[q,q[:1]]*[1,-1]).ravel().tolist()) for i,q in enumerate(village.lots([(q,land.W_.get(p['kind'],2.4)/2,p['osm'] in h_.get('murals',{}).get('ways',[])) for p,q in P_],[land.ring(b['ring']) for b in d['buildings']],[land.ring(a['ring']) for a in d['areas']]+[np.asarray(a['ring'],float) for a in ex['areas'] if a['kind']!='precinct']+[z for r in RG for z in r['z']],lambda x,y:c0.at('built',x,y),h_['lots'],h_['near'],h_.get('small',.8),r0.at))]
"""+a); open('place.py','w').write(s)
F='../../src/pages/place/tour3d/diorama/hillside.ts'; s=open(F).read()
def r(a,b):
    global s
    assert s.count(a)==1,(s.count(a),a[:80]); s=s.replace(a,b)
i=s.index("  along(line, 5, (point, length) => {"); j=s.index("    const shape = (points",i)
s=s[:i]+"""  along(line, 7, (point, length) => {
    const base = pick(ground), plain = next() < 0.3, three = Array.from({ length: 3 }, () => pick(tints.filter((t) => t !== base))), kind = plain ? 6 : Math.floor(next() * 6), wall = paint(base), at = (u: number, h: number, layer: number) => point(u / length, half + 0.006 * layer, h);
"""+s[j:]
s=s.replace("pick(others)","pick(three)")
r("for (let b = 0; b < 11; b++) disc(0.3 + next() * (length - 0.6), 0.35 + next() * (high - 0.7), 0.12 + next() * 0.24,","for (let b = 0; b < 6; b++) disc(0.5 + next() * (length - 1), 0.5 + next() * (high - 1), 0.2 + next() * 0.38,")
r("for (let b = 0; b < 6; b++) { const u = (length * (b + 0.5)) / 6, w = length / 8;","for (let b = 0; b < 3; b++) { const u = (length * (b + 0.5)) / 3, w = length / 4.4;")
r("for (let b = 0; b < 9; b++) shape([[(length * b) / 9, 0.05], [(length * (b + 1)) / 9, 0.05], [(length * (b + 1)) / 9, high * (0.35 + next() * 0.55)], [(length * b) / 9, high * 0.3]], paint(pick(three)), 1);","for (let b = 0; b < 3; b++) shape([[(length * b) / 3, 0.05], [(length * (b + 1)) / 3, 0.05], [(length * (b + 1)) / 3, high * (0.4 + next() * 0.5)], [(length * b) / 3, high * 0.25]], paint(three[b]), 1);")
r("    else for (let b = 0; b < 4; b++) disc(","    else if (kind === 5) for (let b = 0; b < 4; b++) disc(")
open(F,'w').write(s)
import json
json.dump({"name":"동포루","origin":{"lat":34.8453461228,"lon":128.4276467571},"zones":[[[-24,55],[-10,49],[8,44],[14,44],[19,47.5],[23.5,54],[22,62],[16,68],[0,69],[-14,66],[-24,62]]],"soil":False,"walling":"field","rise":[[1,57,24,4]],
 "yard":[[[-24,55],[-10,49],[8,44],[14,44],[19,47.5],[23.5,54],[22,62],[16,68],[0,69],[-14,66],[-24,62]]],"slab":[[[-24,57.5],[-12,57],[-2,57],[5,56.2],[8.5,55],[9.8,57],[5,58.6],[-2,59.4],[-12,59.5],[-24,60]]],
 "walls":[{"line":[[-24,54.5],[-16,51.5],[-8,48.6],[1,46.2],[9,44.6],[14,44.6],[18.5,47.8],[22.5,54],[21.5,60],[18,65]],"h":1.1}]},open('regions/dongporu.json','w'),ensure_ascii=False,indent=1)
s={"main":"dongporu","round":True,"hill":True,"dist":60,
 "hillside":{"z":[[7,35,330]],"lots":[[7,35,330]],"near":[[7,35,150]],"small":.8,"gallery":True,"flat":.42,"murals":{"ways":["way/568719661","way/568719662","way/568719663","way/516551217"],"h":1.9}},
 "low":[[7,35,330,9]]}
json.dump(s,open('sites/tour-753306.json','w'),ensure_ascii=False,indent=1)
L=open('landmarks.json').read().split('\n'); i=[k for k,l in enumerate(L) if '"id": "dongporu"' in l][0]; l=L[i]; o=json.loads(l.rstrip(','))
o['from']=["tour-753306",10.97,52.85]; o['args']['spec'].update(w=5.9,d=3.9,col=2.5,base=.35,over=1.3); o['face']=145; o['flat']=7; o['lat']=round(34.8453461228+52.85/110574,7); o['lon']=round(128.4276467571+10.97/91350,7); o['note']="자리와 방향은 OSM way/1424942504, 부재 크기는 사진에서 추정"
L[i]=json.dumps(o,ensure_ascii=False)+(',' if l.endswith(',') else ''); open('landmarks.json','w').write('\n'.join(L))
