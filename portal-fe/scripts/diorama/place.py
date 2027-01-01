"""assemble one place: python place.py <site id> -> $DIORAMA_WORK/<id>/site.pkl + ground.png, $DIORAMA_WORK/near/<hall>.pkl"""
import sys, json, os, re, time, zlib, numpy as np, cv2, pickle, copy
import parts as P, hanok as H, gallery, works, land, bake, shot, village, folk, circuit, streambed
from parts import I
from kit import *
ROOT=os.path.dirname(os.path.abspath(__file__)); MAPS=os.path.join(ROOT,'../../public/dioramas/tours'); WORK=os.environ.get('DIORAMA_WORK','work')
def wings(q,cell=.5,minw=2.4,mind=2.2,holes=(),cut=()):
    """split a rectilinear outline into the longest rectangles; returns [(cx,cy,len,depth,angle)]"""
    q=q.astype(np.float32); (c,s,a)=cv2.minAreaRect(q); 
    # dominant edge direction is steadier than the bounding rectangle for L and U plans
    e=np.roll(q,-1,0)-q; L=np.linalg.norm(e,axis=1); an=np.degrees(np.arctan2(e[:,1],e[:,0]))%90; hist=np.zeros(90); 
    for x,l in zip(an,L): hist[int(round(x))%90]+=l
    a0=np.argmax(hist+np.roll(hist,1)*.6+np.roll(hist,-1)*.6); near=np.abs((an-a0+45)%90-45)<3; a=np.radians(a0+np.average((an[near]-a0+45)%90-45,weights=L[near]+1e-6)) if near.any() else np.radians(a)
    R=np.array([[np.cos(a),np.sin(a)],[-np.sin(a),np.cos(a)]]); p=q@R.T; lo=p.min(0); n=np.ceil((p.max(0)-lo)/cell).astype(int)+1; m=np.zeros((n[1],n[0]),np.uint8); cv2.fillPoly(m,[np.round((p-lo)/cell*16).astype(np.int32)]+[np.round((np.asarray(h,np.float32)@R.T-lo)/cell*16).astype(np.int32) for h in holes],1,cv2.LINE_8,4); [cv2.fillPoly(m,[np.round((np.asarray(h,np.float32)@R.T-lo)/cell*16).astype(np.int32)],0,cv2.LINE_8,4) for h in cut]; tot=m.sum(); out=[]; left=m.copy()
    for _ in range(14):
        if left.sum()<.07*tot: break
        best=(0,)
        hgt=np.zeros(m.shape[1],int)
        for y in range(m.shape[0]):
            hgt=np.where(m[y]>0,hgt+1,0); st=[]
            for x in range(m.shape[1]+1):
                hh=hgt[x] if x<m.shape[1] else 0; s0=x
                while st and st[-1][1]>=hh:
                    s0,h1=st.pop(); w=x-s0; 
                    if h1*cell>=mind and w*cell>=mind:
                        gain=left[y-h1+1:y+1,s0:x].sum()
                        if gain*min(1,1.6*gain/(h1*w))>best[0]: best=(gain*min(1,1.6*gain/(h1*w)),s0,x,y-h1+1,y+1)
                st.append((s0,hh))
        if best[0]<minw*mind/cell**2: break
        _,x0,x1,y0,y1=best; left[y0:y1,x0:x1]=0; w,d=(x1-x0)*cell,(y1-y0)*cell; ctr=np.array([(x0+x1)/2*cell,(y0+y1)/2*cell])+lo; ctr=ctr@R; out.append((ctr[0],ctr[1],w,d,a) if w>=d else (ctr[0],ctr[1],d,w,a+np.pi/2))
    return out
def auto(w,d,style,named=False,small=False):
    """hall spec from roof plan size: overhang first, then bays from customary spacing"""
    plain=style=='minga'
    if w<3.4 or d<2.6: ov=.55
    else: ov=1.05 if plain else 1.25 if d<8 else 1.75 if d<13 else 2.3
    cw,cd=max(1.8,w-2*ov),max(1.5,d-2*ov); nx=max(1,int(round(cw/(2.6 if plain else 3.0)))); ny=max(1,int(round(cd/2.5))); 
    if nx%2==0 and named: nx+=1
    steps=0 if d<13 or plain else 2; long_=w>2.6*d and d<11
    h=H.Hall(cw,cd,nx,ny,roof='mat' if long_ or (plain and d<4.2) else 'pal',steps=steps,between=steps>0,over=ov+ (0 if plain else .15),col=float(np.clip(2.1+d*.035,2.1,2.6)) if plain else float(np.clip(2.35+d*.11,2.5,4.2)),base=.35 if plain else .45 if d<8 else .8,paint='plain' if plain else 'dan',ridge='plaster' if steps and style=='gung' else 'tile')
    h.front=''.join('D' if i%4 else 'D' for i in range(nx)) if not long_ else 'DW'*nx; h.back='W'*nx; h.side='W'*ny; return h
def rot(a,x,y,z): return T((x,y,z),rz=a)
class Out:
    """one pack: merged meshes, instances, and halls kept in their own axes with a placement"""
    def __init__(s): s.mesh={}; s.lib={}; s.inst={}; s.batch=[]; s.homes={}
    def add(s,S,W=np.eye(4)):
        for n,m in S.m.items():
            if not m.v: continue
            q=bake.soup(m); assert np.isfinite(q['p']).all(),f'{n}: broken coordinates'; q['p']=q['p']@W[:3,:3].T+W[:3,3]; q['n']=q['n']@W[:3,:3].T; o=s.mesh.get(n); s.mesh[n]={a:np.concatenate([o[a],q[a]]) for a in q} if o else q
        for n in S.lib:
            if n.startswith('tree') and n.endswith('h') and n not in s.lib: s.lib[n]=bake.soup(S.lib[n][1]); s.inst[n]=np.eye(4)[None]
        for n,Ts in S.inst.items():
            assert all(np.isfinite(t).all() for t in Ts),f'{n}: broken placement'
            if n not in s.lib:
                if n in bake.TRI: s.lib[n]=copy.copy(bake.sculpt(n))
                elif n in S.lib: s.lib[n]=bake.soup(S.lib[n][1])
                else: continue
            s.inst[n]=np.concatenate([s.inst[n],W@np.concatenate(Ts)]) if n in s.inst else W@np.concatenate(Ts)
    def put(s,S,x,y,z,a,home=None):
        """a whole building as one batch entry; `home` names the detailed model that replaces it nearby"""
        s.homes.update({len(s.batch):home} if home else {}); q=[bake.soup(m) for m in S.m.values() if m.v]; s.batch.append((  {k:np.concatenate([v[k] for v in q]) for k in q[0]},(x,y,z,a)))
    def world(s): return [dict(L,p=L['p']@rot(a,x,y,z)[:3,:3].T+(x,y,z),n=L['n']@rot(a,x,y,z)[:3,:3].T) for L,(x,y,z,a) in s.batch]
def spec_hall(v):
    v=dict(v); u=v.pop('upper',None); [v.pop(k,None) for k in('also','leaf','wall','wood','foot','gate','extra','note','turn','at','flat','bespoke','square','id','key','tile','wood','modern','name','dae','wings','dapdo','gable','lite','foot','bracket','outlying')]; v['paint']='dan' if v.get('paint') in('red','stone') else v.get('paint','dan'); h=H.Hall(**v)
    if u: h.upper=spec_hall(u)
    return h
def metric(m):
    """wall-aligned uv in metres for masonry made by extrusion"""
    V=np.concatenate(m.v)
    for i,f in enumerate(m.f):
        p=V[list(f)]; n=np.zeros(3)
        for a,b in zip(p,np.roll(p,-1,0)): n+=np.cross(a,b)
        n/=max(np.linalg.norm(n),1e-9); m.uv[i]=[(float(q[0]),float(q[1])) for q in p] if abs(n[2])>.8 else [(float(-n[1]*q[0]+n[0]*q[1])/max(np.hypot(n[0],n[1]),1e-6),float(q[2])) for q in p]
def gate_base(S,g,fine=False):
    """battered stone base with arched passages; the pavilion stands on top"""
    if g.get('rubble'): return works.castle_gate(S,g,fine)
    w,d,h=g['w'],g['d'],g['h']; ar=sorted(g['arches']); pr=[(-w/2,0)]
    for x,aw,ah in ar: t=np.linspace(np.pi,0,11); pr+=[(x-aw/2,0)]+[(x+np.cos(a)*aw/2,ah-aw/2+np.sin(a)*aw/2) for a in t]+[(x+aw/2,0)]
    pr+=[(w/2,0),(w/2,h),(-w/2,h)]; m=S.g('gatebase'); extrude(m,np.array(pr),d,I['ashlar']); metric(m)
    p=S.g('gatetop'); 
    for x0,x1,y0,y1 in((-w/2,w/2,-d/2,-d/2+.5),(-w/2,w/2,d/2-.5,d/2),(-w/2,-w/2+.5,-d/2,d/2),(w/2-.5,w/2,-d/2,d/2)): H.ashlar(p,np.eye(4),x0,x1,y0,y1,h,h+.95,'brickwall','brickwall'); H.ashlar(p,np.eye(4),x0-.06,x1+.06,y0-.06,y1+.06,h+.95,h+1.10,'stone','stone')
    for x,aw,ah in ar:
        for sx in(-1,1): box(m,(x+sx*aw*.27,.6,ah*.42),(aw*.5,.12,ah*.84),0,I['plank'])
NAMED=26  # undocumented named halls that get a detailed version, largest first
MINOR=re.compile(r'(행각|복도|부속채|별채\d*|측간|목욕탕|화장실|매표소|월랑|월량|익각|처소|루상고|통로|안내소|관리소|사무소|사무실|대여소)$')
HAN=re.compile(r'(루|정|각|당|전|문|대|헌|재|암|사|누|원)$')
MODERN=re.compile(r'(빌딩|센터|박물관|미술관|호텔|아파트|학교|교회|은행|파출소|모텔|카페|식당|마트|주차장|Lodging|Hotel)$')
def regions(lat,lon,R,ex):
    """heritage precincts that overlap this place, in its axes. The outline is a hand-drawn ring, a mapped precinct or a circle"""
    out=[]; k=111320*np.cos(np.radians(lat)); own={}; named={}
    for a in ex.get('areas',[]):
        if a['kind']=='precinct': own.setdefault(a['osm'],[]).append(np.array(a['ring'],np.float32))
    for f in sorted(os.listdir(f'{ROOT}/regions')):
        r=json.load(open(f'{ROOT}/regions/{f}'))
        for r in(r if isinstance(r,list) else [r]):
            for w in r.get('works',[]):   # the detailed model is stored under its name alone: a second model of that name would replace it everywhere
                s=(f,w.get('make'),json.dumps(w.get('args',{}),sort_keys=True)); q=named.setdefault(w['id'],s)
                if q[0]!=f and q[1:]!=s[1:]: raise ValueError(f"{w['id']} names two models, in {q[0]} and {f}: rename one")
            o=r.get('origin') or dict(lat=lat,lon=lon); dx,dy=(o['lon']-lon)*k,(o['lat']-lat)*110574; r['o']=(dx,dy)
            if 1<np.hypot(dx,dy)<100: raise ValueError(f"{r['name']}: origin is {dx:.1f},{dy:.1f} m away from this place; copy it from tours/<site id>.json")
            z=[np.array(q,np.float32)+np.float32([dx,dy]) for q in r.get('zones',[])]; z+=[q for i in r.get('precinct',[]) for q in own.get(i,[])]
            for la,lo,rad in r.get('around',[]): t=np.linspace(0,2*np.pi,33)[:-1]; z.append(np.float32(np.c_[(lo-lon)*k+rad*np.cos(t),(la-lat)*110574+rad*np.sin(t)]))
            if any((q.max(0)>-R).all() and (q.min(0)<R).all() for q in z): r['z']=z; out.append(r)
    return out
def raised(RG,lat,lon,R):
    """heights written in a precinct with `datum` count from its own origin: move them to this place, whose centre is the zero of its heights. `datum: "hill"` where the places keep the real slopes (`hill`)"""
    G=[r for r in RG if r.get('datum') and np.hypot(*r['o'])>100]; REL=lambda hill:land.Relief(lat,lon,R,hill=hill)
    for r in G:
        z=float(REL(r['datum']=='hill').at(*r['o'])); r['level']=[[*f[:3],*(h+z for h in f[3:])] for f in r.get('level',[])]; r['pins']=[[a,b,h+z] for a,b,h in r.get('pins',[])]; [w.update({k:w[k]+z}) for q,k in(('works','z'),('channels','top'),('channels','floor')) for w in r.get(q,[]) if k in w]
    return RG
def fit(v,w,d,style):
    """full hall spec from a documented bay count and the mapped roof plan. A spec that already has its column grid is used as it is"""
    v=dict(v); two=v.pop('two',False); nb=v.pop('bays',None); [v.pop(k,None) for k in('name','turn','flat','dae','wings','dapdo')]
    if 'nx' in v: return spec_hall(v)
    n=v.get('steps',2 if d>=13 and style in('gung','sa') else 0); ov=v.pop('over',None) or min((1.25+.68*n) if style!='minga' else .95,d*.21); cw,cd=max(1.8,w-2*ov),max(1.5,d-2*ov); nx,ny=nb or (max(1,int(round(cw/(2.6 if style=='minga' else 3.0)))),max(1,int(round(cd/2.5))))
    if not nb and nx%2==0: nx+=1
    dan=style!='minga'; big=n>0; q=dict(w=cw,d=cd,nx=nx,ny=ny,steps=n,between=big,over=ov+.1,col=float(np.clip(2.3+cd*.15+(.3 if big else 0),2.3,4.4)) if dan else float(np.clip(2.1+d*.04,2.1,2.7)),base=(1.1 if big else .8) if dan else .45,paint='dan' if dan else 'plain',ridge='plaster' if style=='gung' and big else 'tile',front='D'*nx,back='W'*nx,side='W'*ny); q.update(v)
    if two and 'upper' not in q: q['upper']=dict(w=cw-2.,d=max(1.6,cd-2.),nx=nx,ny=ny,roof=q.get('roof','pal'),steps=n,between=big,col=float(np.clip(q['col']*.47,1.6,2.1)),over=q['over']-.1,ridge=q['ridge'],orn=q.get('orn',0),paint=q['paint'],front='N',back='N',side='N')
    if two: q['orn']=q.get('orn',0)
    return spec_hall(q)
def finish(S,v):
    """painted differently from the usual court pattern: plain red-and-green shrines, coloured tiles"""
    m={}
    if v.get('paint')=='red': m.update({k:'green' for k in P.MATS if k.startswith(('chang','dori','pyeong','ikg','pyend'))}); m.update(brband='green',wingband='green',eaveband='eavebandp',gaepan='green',raf='green',buy='green')
    if v.get('jade'): m.update({k:'jadepaint' for k in P.MATS if k.startswith(('chang','dori','wingband'))}); m.update(frame='jadepaint',raf='green',buy='jadepaint',raf_end='pink',buy_end='cap',stone='granite',ashlar='granite')
    if v.get('wall')=='mud': m.update(pinewall='mud',plaster='mud')
    if v.get('wall')=='ochre': m.update(pinewall='ochrepanel',plaster='ochrepanel')
    if v.get('paint')=='stone': m.update({k:'granite' for k in P.MATS if k.startswith(('red','green','blue','chang','dori','pyeong','ikg','pyend','sal','arm','raf','buy','eaveband','pine'))}); m.update({k:'granite' for k in('gaepan','pobyeok','tongue','pink','bongdu','ancho','palm','chak','chunyeo','dorend','armtop','leaf','soro','armund','judu','chunside','brband','wingband','orange','plaster','wood')}); m.update(soffit='concrete',soffitpat='concrete',edgewhite='white',door_leaf='glass',door_leafs='glass',door_trans='glass',door_win='glass',paper='glass',plank='bark',brickwall='granite',brick='granite',wedge='granite',wood=v.get('gable') or 'granite')
    if v.get('wood')=='old': m.update(pine='timber',pinewall='plaster',plank='timber',brickwall=v.get('foot','brickwall'))
    if v.get('leaf')=='han': m.update(door_leaf='door_han',door_trans='door_han')
    if v.get('leaf')=='jade': m.update(door_leaf='jadeleaf',door_leafs='jadeleaf',door_trans='jadetrans')
    if v.get('wood')=='new': m.update(plank='pine',pinewall='plaster')
    if v.get('wood')=='fresh': m.update(pine='freshpine',plank='freshpine',pinewall='limewash')
    if v.get('wood')=='aged': m.update(pine='bark',plank='bark',eavebandp='bark')
    if v.get('tile')=='blue': m.update(tile='tileb',tilec='tilecb',roofpat='roofpatb',ridgetile='tileb')
    if v.get('bracket')=='green': m.update(arm_s='cap',arm_l='cap',armund='green',armtop='cap',pyeong='green',pobyeok='wedge')
    if v.get('tile')=='gold': m.update(tile='yellow',tilec='yellow',roofpat='yellow',ridgetile='goldleaf')
    if m:
        t=np.arange(len(P.MATS)); [t.__setitem__(I[a],I[b]) for a,b in m.items() if a in I and b in I]
        for q in S.m.values(): q.mat=[int(t[i]) for i in q.mat]
        for n in list(S.lib):
            if S.lib[n][0]=='m': q=copy.copy(S.lib[n][1]); q.mat=[int(t[i]) for i in q.mat]; S.lib[n+'~'+v['key']]=('m',q)
        for n in list(S.inst):
            if n+'~'+v['key'] in S.lib: S.inst[n+'~'+v['key']]=S.inst.pop(n)
    return S
def thatch(w,d,r):
    """farmhouse: mud walls between posts under a rounded straw roof"""
    S=H.Scene(); g=S.g('far'); a,b=w/2-.75,d/2-.75; h=2.15; box(g,(0,0,.1),(w-.7,d-.7,.5),0,I['stone']); n=max(2,int(round(2*a/2.4)))
    for sx,sy,L,D in((1,0,2*b,a),(-1,0,2*b,a),(0,1,2*a,b),(0,-1,2*a,b)):
        W=T(rz=np.arctan2(sy,sx)+np.pi/2); k=max(1,int(round(L/2.4))) 
        for i in range(k):
            x0,x1=-L/2+L*i/k,-L/2+L*(i+1)/k; c='door_han' if sy==-1 and i%2==0 else 'mud'; V=np.array([(x0,-D,.35),(x1,-D,.35),(x1,-D,h+.3),(x0,-D,h+.3)])@W[:3,:3].T; g.add(V,[[0,1,2,3]],[[(0,0),(1,0),(1,1),(0,1)]] if c=='door_han' else [[(x0,0),(x1,0),(x1,h),(x0,h)]],I[c],r.random())
        for i in range(k+1): x=-L/2+L*i/k; p=np.array([x,-D-.03,h/2+.3])@W[:3,:3].T; box(g,p,(.15,.15,h),0,I['pine'])
    t=np.linspace(0,1,6); A=np.arange(20)/20*2*np.pi; ry=min(w,d)/2; ex=max(0,(w-d)/2); Pz=[]
    for u in t: q=(1-u)**.5 if u<1 else 0; q=np.cos(u*np.pi/2)**.72; c=np.c_[np.sign(np.cos(A))*np.abs(np.cos(A))**.62*ry*q+np.sign(np.cos(A))*ex*(.55+.45*q),np.sign(np.sin(A))*np.abs(np.sin(A))**.62*ry*q,np.full(20,h-.05+u*ry*.62)]; Pz.append(np.r_[c,c[:1]])
    Z=np.array(Pz); L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(Z[0],axis=0),axis=1))]; grid(g,Z,I['thatch'],uv=np.stack([np.stack([L,np.full(21,u*ry*1.2)],1) for u in t]),flip=True); under=np.stack([Z[0]*[.86,.84,1]+[0,0,.12],Z[0]]); grid(g,under,I['pine'],flip=True); return S
def terrace(S,D,rail=False,carved=True):
    """stone terraces under a throne hall, lowest first: [half width, front, back, height] from the hall centre. Returns the total height"""
    z=0; g=S.g('terrace'); n=len(D)
    for i,(x,f,b,h) in enumerate(D):
        H.ashlar(g,np.eye(4),-x+.12,x-.12,-f+.12,b-.12,z-(2.6 if i==0 else .3),z+h-.24); H.ashlar(g,np.eye(4),-x,x,-f,b,z+h-.24,z+h,'stone','slab'); m=max(2,int(round(h/.18))); up=D[i+1] if i+1<n else None
        for c,wd in((0,5.4),(-x*.62,2.6),(x*.62,2.6)) if x>12 else ((0,3.6),):
            for k in range(m): zz=h*(1-(k+1)/(m+1)); box(g,(c,-f-.17-.33*k,z+zz/2-.1),(wd,.35,zz+.2),0,I['stone'])
            for s in(-1,1): extrude(g,np.array([(0,-.1),(.33*(m+.7),-.1),(.33*(m+.7),.12),(0,h+.05)]),.34,I['stone'],T=T((0,0,z))@frame((c+s*(wd/2+.17),-f,0),(0,-1,0),(1,0,0),(0,0,1)))
            if c==0 and wd>5 and carved: extrude(g,np.array([(0,-.1),(.33*(m+.7),-.1),(.33*(m+.7),.16),(0,h+.08)]),1.5,I['stone'],T=T((0,0,z))@frame((0,-f,0),(0,-1,0),(1,0,0),(0,0,1)))
        z+=h
    return z
def stop_at_gates(q,gates):
    """pieces of a wall line with the stretch that runs across a gate taken out, each piece led to the middle of the gate's side"""
    q=np.asarray(q,float); L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(q,axis=0),axis=1))]
    if not gates or L[-1]<.5: return [q]
    s=np.unique(np.r_[L,np.arange(0,L[-1],.25)]); p=np.c_[np.interp(s,L,q[:,0]),np.interp(s,L,q[:,1])]; hit=np.full(len(p),-1); side=np.zeros(len(p))
    for i,(c,e,a,b) in enumerate(gates): v=p-c; u,w=v@e,v@np.array([-e[1],e[0]]); m=(np.abs(u)<a)&(np.abs(w)<b); hit[m]=i; side[m]=u[m]
    if (hit<0).all(): return [q]
    out=[]; cut=np.nonzero(np.diff((hit>=0).astype(int)))[0]+1
    for r in np.split(np.arange(len(p)),cut):
        if hit[r[0]]>=0: continue
        k=[p[j] for j in r if j in(r[0],r[-1]) or np.isclose(s[j],L).any()]
        for end,j in((0,r[0]-1),(1,r[-1]+1)):
            if 0<=j<len(p) and hit[j]>=0: c,e,a,b=gates[hit[j]]; m=c+e*a*np.sign(side[j] or 1); k=[m]+k if end==0 else k+[m]
        if len(k)>1: out.append(np.array(k))
    return out
def ramparts(lines,B,rel,R,where,skip,RG=(),seg=36.,step=3.):
    """fortress walls of a region whose `rampart` asks for `stones`: lengths of rubble wall with a walk and an earth bank, cut at the gates and bastions. Returns their placements and the map lines they replace"""
    from scipy.ndimage import gaussian_filter1d; out=[]; built=set(); gates=[(x['c'],np.array([np.cos(t),np.sin(t)]),g['w']/2,g['d']/2+3) for x in B if x['v'] is not None and x['v'].get('gate') for g,t in[(x['v']['gate'],np.radians(x['v'].get('turn',(x['r'] or {}).get('face',-90))+90))]]
    def even(q): q=q[np.r_[True,np.linalg.norm(np.diff(q,axis=0),axis=1)>.05]]; L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(q,axis=0),axis=1))]; s=np.linspace(0,L[-1],max(2,int(round(L[-1]/step))+1)); return np.c_[np.interp(s,L,q[:,0]),np.interp(s,L,q[:,1])]
    for r_ in RG:   # walls the map lacks or draws beside the gates, and openings without a gate hall
        rp=r_.get('rampart',{}); lines=lines+[dict(kind='city_wall',osm=f"drawn/{r_['name']}{i}",line=np.array(q,float)+r_['o'],own=r_) for i,q in enumerate(rp.get('lines',[]))]; gates+=[(np.array([x,y])+r_['o'],np.array([-np.sin(np.radians(a)),np.cos(np.radians(a))]),w/2,d/2+3) for x,y,a,w,d in rp.get('gaps',[])]
    for l in lines:
        if l['kind']!='city_wall' or l['osm'] in skip: continue
        q=np.asarray(l['line'],float); r=l.get('own') or where(q.mean(0)) or next((r for r in map(where,q) if r),None); rp=(r or {}).get('rampart',{})
        if not rp.get('stones'): continue
        built.add(l['osm']); o=np.array(r['o']); h,t,walk,bank=rp.get('h',4.),rp.get('t',1.1),rp.get('walk',2.2),rp.get('bank',6.); closed=np.allclose(q[0],q[-1]); P_=stop_at_gates(q,gates)
        if closed and len(P_)>1 and np.allclose(P_[0][0],P_[-1][-1]): P_=[np.r_[P_[-1],P_[0][1:]]]+P_[1:-1]
        for w in P_:
            p=even(np.asarray(w,float)); loop=np.allclose(p[0],p[-1]); inside_=lambda Q:np.mean([any(cv2.pointPolygonTest(z.reshape(-1,1,2),(float(a),float(b)),False)>=0 for z in([q.astype(np.float32)] if closed else r['z'])) for a,b in Q])
            for turn in(0,1):   # the path runs with the outside on its right
                d=gaussian_filter1d(np.gradient(p,axis=0),1.,axis=0,mode='wrap' if loop else 'nearest')
                if loop: d[0]=d[-1]=d[0]+d[-1]
                d/=np.linalg.norm(d,axis=1)[:,None]; n=np.c_[d[:,1],-d[:,0]]
                if turn or inside_(p-n*9)>=inside_(p+n*9): break
                p=p[::-1]
            at=lambda k:rel.at(*(p+n*k).T,False); H_=h+sum((dh*np.exp(-(np.hypot(*(p-o-[x_,y_]).T)/r_)**2) for x_,y_,r_,dh in rp.get('tall',[])),np.zeros(len(p))); G=at(t/2+h*.07+.5); top=gaussian_filter1d(np.maximum(G,at(0)-.6),rp.get('smooth',2.5),mode='wrap' if loop else 'nearest')+H_; Q=at(-t/2-walk-bank); k=max(1,int(round((len(p)-1)/(seg/step)))); cut=np.round(np.linspace(0,len(p)-1,k+1)).astype(int)
            for a,b in zip(cut[:-1],cut[1:]):
                i=np.arange(a,b+1); c=(p[a]+p[b])/2
                if len(i)<2 or np.abs(p[i]).max()>R-6: continue
                an=float(np.arctan2(*(p[b]-p[a])[::-1])); M_=np.array([[np.cos(an),np.sin(an)],[-np.sin(an),np.cos(an)]]); z=round(float(G[i].mean()),2); e=(p[i]-c)@M_.T; m=n[i]@M_.T; rows=np.c_[e,G[i]-z,top[i]-z,Q[i]-z,m].round(3); L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p[i],axis=0),axis=1))]; fl=[]
                for f in rp.get('flags',[]):
                    for s in np.arange(f.get('step',3.)/2,L[-1],f.get('step',3.)):
                        x=np.array([np.interp(s,L,p[i,0]),np.interp(s,L,p[i,1])])-o
                        if np.hypot(*(x-f['at']))<f['r'] and all(np.hypot(*(x-v['at']))>=v['r'] for v in rp['flags'][:rp['flags'].index(f)]): fl.append((float(s),f['colors'][len(fl)%len(f['colors'])]))
                near=any(np.hypot(*(c-o-v[:2]))<v[2] for v in rp.get('fine',[[0,0,1e9]])); a_=dict(path=rows.tolist(),t=t,walk=walk,bank=bank,crest=rp.get('crest',.8),ends=(a==0 and not loop,b==len(p)-1 and not loop),flags=fl,size=rp.get('size',(.5,.95)),floor=rp.get('floor','soil'),seed=int(abs(c[0])*7+abs(c[1])*3)); F,N,_=works.rampart(**a_); key=zlib.crc32(repr(a_).encode())&0xffffff; strip=np.r_[p[i]+n[i]*(t/2+h*.07),(p[i]-n[i]*(t/2+walk+bank))[::-1]]
                out.append(dict(id=f"{'drawn' if 'own' in l else l['osm'].replace('/','-')}-{key:06x}",make='rampart',name='',foot=None,c=(float(c[0]),float(c[1])),a=an,r=float(np.linalg.norm(p[b]-p[a])/2+3),far=F,near=N if near else None,parts=[],up=0,z=z,on=None,skip=[],flat=None,rings=[strip],keep=1.,cliff=None,shelf=None,plain=[round(float(np.linalg.norm(p[b]-p[a])/2),1),round((t+walk+bank)/2,1),0.]))
    return out,built
def dae_parts(D,carved=True): x,f,b,h=D[-1]; z=sum(d[3] for d in D[:-1]); return [('woldae',np.array([x*.45,-f,z+h*.55]),np.array([0,-1.,.3]))]+([('dapdo',np.array([0,-f-.7,z+h*.6]),np.array([0,-.8,.6]))] if carved else [])
def gate_parts(g):
    """markers of a stone gate base"""
    o=[('yukchuk',np.array([g['w']*.40,-g['d']/2,g['h']*.45]),np.array([0,-1.,0])),('yeojang',np.array([-g['w']*.40,-g['d']/2,g['h']+.6]),np.array([0,-1.,0]))]
    if g['arches']: x,w,h=g['arches'][0]; o.append(('hongye',np.array([x,-g['d']/2,h+.25]),np.array([0,-1.,0])))
    return o
def land_marks(sid,lat,lon,R,d,RG=()):
    if not os.path.exists(f'{ROOT}/landmarks.json'): return []
    import landmarks; L=[l for l in json.load(open(f'{ROOT}/landmarks.json')) if sid in l.get('for',[sid])]; k=111320*np.cos(np.radians(lat))
    for r in RG: L+=[dict(w,lat=lat+(w['at'][1]+r['o'][1])/110574,lon=lon+(w['at'][0]+r['o'][0])/k) for w in r.get('works',[])]
    return landmarks.place(L,lat,lon,R,d)
SIDES=(26,-26,14,-14,38,-38,0,52,-52,68,-68)
def subject(sp,nodes,B,LM,R,rel):
    """what the place is about: named in the site file, else the largest documented building near the middle. -> (node or None, x, y, z, radius, height, front)"""
    size=lambda n:max((float(m['p'][:,2].max()) for m in n['far'].mesh.values()),default=0); key=sp.get('main')
    of=lambda n:(n,*n['c'],n['r'],size(n),n['a']-np.pi/2)
    if isinstance(key,dict): x,y=key['at']; return None,x,y,float(rel.at(x,y))+key.get('z',0),key.get('r',40),key.get('h',12),np.radians(key.get('front',-90))
    if key:
        n=next((n for n in nodes if key in(n['id'],n['name'],n['id'].replace('-','/',1))),None)
        if n: return of(n)
        x=next((x for x in B if key in(x['b']['osm'],x['b'].get('name'))),None); assert x is not None,f'main subject not on the map: {key}'
        q=x['q']; c=q.mean(0); w,h_=x['rect'][1]; a=np.radians(x['rect'][2])+(0 if w<h_ else np.pi/2); a=min([a,a+np.pi],key=lambda a:abs((a+np.pi/2+np.pi)%(2*np.pi)-np.pi)); return None,c[0],c[1],float(rel.at(*c)),float(np.linalg.norm(q-c,axis=1).max()),land.height_of(x['b'],q)[0],a
    near=[n for n in nodes if max(map(abs,n['c'][:2]))<R*.8 and not n['plain']]
    if near: lm={l['id'] for l in LM}; return of(max(near,key=lambda n:n['r']*size(n)**.5*(2.2 if n['id'] in lm else 1)*(1-.45*np.hypot(*n['c'][:2])/R)))
def views(S,sp,sub,nodes,rel,R,X,gone):
    """opening view, and for every building the side and rise from which it is seen best"""
    def clear(v,at,r,h):
        if v is None or not len(X): return
        w=S.inway(v[1],S.points(v[1],at,r,h))&(X[:,5]==0); w[np.nonzero(w)[0][24:]]=False
        if w.any(): gone[w]=True; S.c[w]=(0,0,-1e5)
    for n in nodes:
        if n['plain']: n['v']=[-.42,.6]; n['see']=1.; continue
        h=max((float(m['p'][:,2].max()) for m in n['far'].mesh.values()),default=0); z=max(n['r'],h*.75); v=S.stand(n['c'],n['r'],h,n['a']-np.pi/2,z*2.704,SIDES,(.24,.36,.52,.72),(1.,),want=24.); v=v if v and v[5]>.75 else max((q for q in(v,S.stand(n['c'],n['r'],h,n['a']-np.pi/2,z*2.704,range(-180,180,20),(.30,.52,.72),(1.,),want=24.)) if q),key=lambda q:q[5],default=None); clear(v,n['c'],n['r'],h); n['v']=[round((v[3]-n['a']+np.pi/2+np.pi)%(2*np.pi)-np.pi,3),round(v[4],3)] if v else [-.42,.6]; n['see']=float((S.blocked(v[1],S.points(v[1],n['c'],n['r'],h))>=1).mean()) if v else 0.
    if sp.get('view'): return sp['view'],1.
    if sub is None:
        z=float(rel.at(0,0)); v=S.stand((0,0,z),70,14,np.radians(-90),min(300,R*.62),range(-180,180,20),(.42,.56,.72),(1.,),want=0,lift=.2); return [*v[1],*v[2]],v[5]
    _,x,y,z,r,h,front=sub; front=np.radians(sp['front']) if 'front' in sp else front; d=float(sp.get('dist') or np.clip(max(r*4.2,h*2.6),70,330 if h<120 else 900)); v=S.stand((x,y,z),r,h,front,d,sp.get('sides') or (SIDES if not sp.get('round') else range(-180,180,20)),sp.get('rises') or (.30,.40,.52,.66,.82),(1.,1.25,.8),lift=.38); clear(v,(x,y,z),r,h); return [*v[1],*v[2]],float((S.blocked(v[1],S.points(v[1],(x,y,z),r,h))>=1).mean())
LEAFY=[I[k] for k in('leaf','leaf2','willow','bloomr','bloomp','bloomv','bloomy','bloomw','blossom','frond','redwoodtwig','azaleasprig','boxsprig','pinetuft','blackpine','fern','sprig','palmblade','redblade','pineneedle','bambooleaf','bamboosun','bambooshade','zelkleaf','seapine','pineshade','coastleaf','youngpine')]
def standing(l):
    """trees set by hand: [x, y, leaf type, scale], or an avenue {line, off, step, leaf, scale} with a row on each side"""
    if not isinstance(l,dict): return [l]
    q=np.array(l['line'],float); L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(q,axis=0),axis=1))]; a=np.arange(0,L[-1]+.1,l.get('step',5.)); c=np.c_[np.interp(a,L,q[:,0]),np.interp(a,L,q[:,1])]; d=np.gradient(c,axis=0); d/=np.linalg.norm(d,axis=1)[:,None]; n=np.c_[-d[:,1],d[:,0]]*l.get('off',3.5)
    return [[float(x),float(y),l.get('leaf','needleleaved'),l.get('scale',1.4)] for e in(-1,1) for x,y in c+n*e]
def main(sid):
    t0=time.time(); f=f'{ROOT}/sites/{sid}.json'; sp=json.load(open(f)) if os.path.exists(f) else {}; sp['id']=sid; bake.THIN=[I[k] for k in sp.get('thin',[])]; d=json.load(open(f'{MAPS}/{sid}.json')); R=float(sp.get('radius',d['radius'])); d={**d,**{k:d[k]+v for k,v in sp.get('more',{}).items()}}; lat,lon=d['origin']['lat'],d['origin']['lon']; out=f'{WORK}/{sid}'; os.makedirs(out,exist_ok=True); [os.remove(f'{out}/{f}') for f in os.listdir(out)]
    xf=f"{os.environ.get('DIORAMA_OSMX','osmx')}/{sid}.json"; ex=json.load(open(xf)) if os.path.exists(xf) else dict(lines=[],trees=[],areas=[],parts=[],tags={},points=[]); ex['lines']+=sp.get('lines',[]); ex.update(sea=([] if sp.get('ebb') else land.sea_side(ex['lines'],R))+(sp['coast'] if isinstance(sp['coast'],list) else [])) if sp.get('coast') else None; P.bracket_textures(); RG=raised(regions(lat,lon,R,ex),lat,lon,R); ex['lines']+=[dict(kind=w.get('kind','wall'),osm=f"{r['name']}-wall-{i}",line=np.array(w['line'],float)+r['o'],h=w.get('h'),style=w.get('style'),t=w.get('t')) for r in RG for i,w in enumerate(r.get('walls',[]))]+[dict(kind='wall',osm=f'field-{i}',line=np.array(q,float),h=None) for i,q in enumerate(sp.get('walls',[]))]
    inside=lambda q,c:cv2.pointPolygonTest(np.asarray(q,np.float32).reshape(-1,1,2),(float(c[0]),float(c[1])),False)>=0
    def where(c):
        return next((r for r in RG if any(inside(z,c) for z in r['z'])),None)
    for r in RG: r['paved']=r.get('paved',[])+[(q-r['o']).tolist() for q in village.walks(r['walks'],d['paths'])] if r.get('walks') else r.get('paved',[])
    own=[r for r in RG if any(inside(z,(130*np.cos(a),130*np.sin(a))) or inside(z,(0,0)) for z in r['z'] for a in np.arange(8)*np.pi/4)]; B=[]; used=set(); skip=set(sp.get('skip',[])); rs=np.random.default_rng(11); auto_=[]; LM=[l for l in land_marks(sid,lat,lon,R,d,RG) if l['id'] not in sp.get('without',[])]   # models of the place next door that this one draws in its own way
    skip|={i for l in LM for i in l['skip']}; covered=lambda q,F:cv2.intersectConvexConvex(cv2.convexHull(q.astype(np.float32)),F.astype(np.float32))[0]>.35*cv2.contourArea(cv2.convexHull(q.astype(np.float32)))
    for i,e in enumerate(sp.get('extra',[])+[dict(e,rect=[e['rect'][0]+r['o'][0],e['rect'][1]+r['o'][1],*e['rect'][2:]]) for r in RG for e in r.get('extra',[])]): # buildings the map lacks: position from a plan or an aerial view, or estimated
        x,y,w,h_,a=e['rect']; a=np.radians(a); c_,s_=np.cos(a),np.sin(a); d['buildings'].append(dict(osm=e.get('id',f'extra/{i}'),kind=e.get('kind','yes'),ring=[v for u,o in((-1,-1),(1,-1),(1,1),(-1,1),(-1,-1)) for v in(x+u*w/2*c_-o*h_/2*s_,-(y+u*w/2*s_+o*h_/2*c_))],**{k:e[k] for k in('name','height','levels') if k in e}))
    if (sp.get('hillside') or {}).get('lots'):   # houses the map lacks, estimated from the lanes
        h_=sp['hillside']; c0,r0=land.Cover(sid,lat,lon),land.Relief(lat,lon,R,hill=True); P_=[(p,np.asarray(p['line'],float).reshape(-1,2)*[1,-1]) for p in d['paths'] if len(p['line'])>2 and p['kind'] not in('stream','river','drain')]
        d['buildings']+=[dict(osm=f'lot/{i}',kind='house',ring=(np.r_[q,q[:1]]*[1,-1]).ravel().tolist()) for i,q in enumerate(village.lots([(q,land.W_.get(p['kind'],2.4)/2,p['osm'] in h_.get('murals',{}).get('ways',[])) for p,q in P_],[land.ring(b['ring']) for b in d['buildings']],[land.ring(a['ring']) for a in d['areas']]+[np.asarray(a['ring'],float) for a in ex['areas'] if a['kind']!='precinct']+[z for r in RG for z in r['z']]+[land.circle(*z) if np.isscalar(z[0]) else np.asarray(z,float) for z in h_.get('open',[])],lambda x,y:c0.at('built',x,y),h_['lots'],h_['near'],h_.get('small',.8),r0.at))]
    low=[(0,0,1e6)] if sp.get('low') is True else sp.get('low',[]); big=lambda a:cv2.contourArea(land.ring(a['ring']).astype(np.float32)); parks=[land.ring(a['ring']) for a in d['areas'] if a['kind'] in('grass','park','garden','forest','wood') and big(a)>4000]; ponds=[land.ring(a['ring']) for a in d['areas'] if a['kind']=='water']
    seen_=[]; cut_={c['osm'] for r in RG for c in r.get('channels',[]) if 'osm' in c}; skip|={i for r in RG for i in r.get('skip',[])}; d['paths'],d['areas']=([p for p in d[k] if p['osm'] not in skip] for k in('paths','areas')); sp.get('streambed') and d.update(paths=[p for p in d['paths'] if p['kind'] not in('stream','river')]); d['areas']=[a for a in d['areas'] if a['kind']!='water' or a['osm'] not in skip]; tall={k:v for r in RG for k,v in r.get('height',{}).items()}; clad={k:v for r in RG for k,v in r.get('facade',{}).items()}
    for b in sorted(d['buildings'],key=lambda b:not b.get('name')):
        q=land.ring(b['ring']); q=q[:-1] if np.allclose(q[0],q[-1]) else q
        if len(q)<3 or b['osm'] in skip or b.get('name') in skip: continue
        if any(len(p)==len(q) and np.abs(p-q).max()<.2 for p in seen_): continue   # a building and its part drawn over it
        seen_.append(q)
        if any(covered(q,l['foot']) for l in LM if l['foot'] is not None): continue
        c=cv2.minAreaRect(q.astype(np.float32)); m_=q.mean(0)
        if b['osm'] in sp.get('height',{}): b['height']=sp['height'][b['osm']]
        if b['osm'] in clad: b['facade']=clad[b['osm']]
        if b['osm'] in tall or b.get('name') in tall: b['height']=tall.get(b['osm'],tall.get(b.get('name')))
        if not b.get('height') and not b.get('levels') and b['kind'] not in('apartments','roof'):
            wet=any(inside(g,m_) for g in ponds); top=next((z[3] if len(z)>3 else 7.2 for z in low if np.hypot(m_[0]-z[0],m_[1]-z[1])<z[2]),None)
            if wet or top or any(inside(g,m_) for g in parks): b['height']=land.low_rise(b,q,wet,top)
        B.append(dict(b=b,q=q,c=np.array(c[0]),rect=c,r=where(c[0]),v=None,t=ex['tags'].get(b['osm'],{})))
    for p in ex.get('points',[]):  # a named point standing on an unnamed traditional building gives it the name
        if not HAN.search(p['name']) or where(p['p']) is None: continue
        near=[x for x in B if x['r'] and not x['b'].get('name') and cv2.contourArea(x['q'].astype(np.float32))<900 and (inside(x['q'],p['p']) or np.hypot(*(x['c']-p['p']))<11)]
        if near: min(near,key=lambda x:np.hypot(*(x['c']-p['p'])))['b']['name']=p['name']
    for x in B:
        b,q,r,t=x['b'],x['q'],x['r'],x['t']; nm=b.get('name'); hs=(r or {}).get('halls',{}); key=next((k for k in(b['osm'],nm) if k in hs and k not in used),None); whole=np.abs(q).max()<R-.5; tag=t.get('building:architecture')=='joseon' or t.get('roof:shape')=='hipped-and-gabled' or (b['kind'] in('temple','shrine','palace') and cv2.contourArea(q.astype(np.float32))<700); a_=cv2.contourArea(q.astype(np.float32)); lv=float(b.get('levels') or 0)
        st=(r or {}).get('style','minga' if a_<140 else 'gung'); old=False
        if r and nm not in r.get('modern',[]) and b['osm'] not in r.get('modern',[]) and not (nm and nm not in hs and MODERN.search(nm)):
            vl=r.get('village'); on=r.get('only')
            if key: old=True
            elif on: old=bool(nm and 'named' in on or tag or 'historic' in t and 'historic' in on or 'kind:'+b['kind'] in on or nm in on)
            elif vl: old=tag or bool(nm and HAN.search(nm) and a_<700)
            else: old=True
            if not old and vl and a_<vl['max'] and lv<=1 and rs.random()<vl['share']: old=True; x['thatch']=(rs.random()<vl['thatch'] or b['osm'] in vl.get('straw',[])) and b['osm'] not in vl.get('tiled',[])
            if hs.get(key,{}).get('modern'): old=False
        elif not r and tag and a_<900: old=True
        if r is None and b['kind']=='roof': old=False
        x['old']=old; x['st']=st
        if r and nm in r.get('asrange',[]): continue
        if key and not whole and key.startswith('extra/'): x['gone']=True; continue   # a hall drawn for the place next door, cut by the edge of this one
        if key and old and whole: x['v']=dict(hs[key]); used.add(key)
        elif old and whole and nm and any(r is o for o in own) and not x.get('thatch') and b['kind']!='roof' and a_>60 and not b.get('holes') and not MINOR.search(nm) and (HAN.search(nm) or not r.get('village')): x['v']={}; auto_.append((a_,x))
    B=[x for x in B if not x.get('gone')]
    for a_,x in sorted(auto_,key=lambda t:-t[0])[NAMED:]: x['v']=None
    if sp.get('hillside'):
        [p.update(kind='service') for p in d['paths'] if p['kind']=='living_street']   # the lane that goes round the hill, not the outline of a square
        g_,t_=village.gardens([village.Polygon(x['q']).buffer(0) for x in B]+[village.Polygon(z) for r in RG if not r.get('village') for z in r['z']],[(np.asarray(p['line'],float).reshape(-1,2)*[1,-1],village.ROADS.get(p['kind'],2.4)/2+1.) for p in d['paths'] if len(p['line'])>2]); g_=village.turf([x['q'] for x in B]) if sp['hillside'].get('gable') else g_; sp['grass']=(sp.get('grass') or [])+g_; sp['plant']=sp.get('plant',[])+[t for t in t_ if not any(np.hypot(t[0]-a,t[1]-b)<r_ for a,b,r_ in sp.get('clear',[]))]
    flat=[(x['c'][0]+f[0],x['c'][1]+f[1],f[2]) for x in B if x['v'] is not None and x['v'].get('flat') is not False for f in [x['v'].pop('flat',None) or (0,0,max([max(x['rect'][1])*.75+4]+[max(d[0],d[1])*1.35 for d in x['v'].get('dae',[])]))]]+[tuple(f) for f in sp.get('flat',[])]+[(f[0]+r['o'][0],f[1]+r['o'][1],*f[2:]) for r in RG for f in r.get('level',[])]+[l['flat'] for l in LM if l.get('flat')]; flat.sort(key=lambda f:-f[2]); rel=land.Relief(lat,lon,R,flat,[z for r in RG if r.get('soil',not r.get('village')) for z in r['z'] if np.ptp(z,0).max()<700],[(x+r['o'][0],y+r['o'][1],w,h) for r in RG for x,y,w,h in r.get('rise',[])]+sp.get('rise',[]),sp.get('hill',False)); 'zero' in sp and rel.rest(sp['zero']); dk_=[dict(v,ring=(lambda q:q if land.area(q)>0 else q[::-1])(np.array(v['ring'],float)+r['o'])) for r in RG for v in r.get('decks',[])]; rel.decks=[(v['ring'],float(v['z'])) for v in dk_]; cover=land.Cover(sid,lat,lon); sp.get('bridged') and land.under_bridges(cover,sp['bridged']); sp.get('openwater') and cover.flood(sp['openwater']); soil=[z for r in RG if r.get('soil',not r.get('village')) for z in r['z']]; d_=dict(d,paths=[p for p in d['paths'] if p.get('osm') not in skip|cut_],areas=[a for a in d['areas'] if a.get('osm') not in skip]+[dict(kind='forest',ring=(np.array(q,float)*[1,-1]+(0 if r['woods'] is True else np.multiply(r['o'],[1,-1]))).ravel().tolist()) for r in RG if r.get('woods') for q in(r['z'] if r['woods'] is True else r['woods'])]); gr=land.Ground(d_,R,dry=sp.get('dry',()),soil=soil,paved=[np.array(z,float)+(0,0) for z in sp.get('paved',[])]+[np.array(z,float)+r['o'] for r in RG for z in r.get('paved',[])],slab=[np.array(z,float)+r['o'] for r in RG for z in r.get('slab',[])],earth=streambed.rings(sp.get('streambed',[]),1.)+[np.array(z,float)+r['o'] for r in RG for z in r.get('yard',[])]+[z for r in RG if r.get('lanes') for z in village.earth([np.array(q,float)+r['o'] for q in r['lanes']],[x['q'] for x in B],r['z'])]+[z for r in RG if r.get('swept') for z in village.swept([x['q'] for x in B],r['z'],float(r['swept']))],x=ex,cover=cover,forest=sp.get('forest',True),heritage=[z for r in RG if r.get('soil',True) for z in r['z']],grass=sp.get('grass') if sp.get('grass') is True else (sp.get('grass') or [])+[(np.array(z,float)+r['o']).tolist() for r in RG for z in r.get('lawn',[])],dirt=sp.get('dirt',False),bare=None if sp.get('infill',True) else [x['q'] for x in B],turf=bool(sp.get('turf') or (sp.get('hillside') or {}).get('gable'))); [rel.crag(*z) for z in sp.get('crag',[])]; dry_=[np.array(q,float)+r['o'] for r in RG for q in r.get('land',[])]; dry_ and gr.dry(dry_); rel.water(gr,cover,[f[:3] for f in flat if len(f)>3] if 'sea' in ex else None,sp.get('shoreline',False)); [rel.bench(x+r['o'][0],y+r['o'][1],w,h) for r in RG for x,y,w,h in r.get('bench',[])]; sp.get('still') and rel.still(gr,cover); cuts=works.basins(d,RG,R,rel,inside); gr.basins([(q,h,dry) for q,h,_,_,dry in cuts]); [rel.cliff(*l['c'],l['a'],*l['cliff']) for l in LM if l.get('cliff')]; [rel.shelf(*l['shelf'][:3],gr,*l['shelf'][3:]) for l in LM if l.get('shelf')]; sp.get('relay') and gr.relay(); (lambda Z:Z and gr.soften(Z))([z for r in RG if r.get('swept') for z in r['z']]); sp.get('hillside') and not sp['hillside'].get('gable') and gr.soften(g_,.45); [rel.shore(l) for l in LM if getattr(l['far'],'over',None) and 'sea' in ex]; more,built=ramparts(ex['lines'],B,rel,R,where,skip,RG); LM+=more; more,ways=circuit.build(rel,ex['lines'],RG,R); LM+=more; built|=ways
    ring_=lambda q:next(a['ring'] for a in ex['areas'] if a['osm']==q) if isinstance(q,str) else np.array(q,float); [rel.strand(ring_(t['ring']),*([] if t['low'] is True else [t['low']])) for t in sp.get('beds',[]) if t.get('low')]; [rel.strand(ring_(q),z=z,reach=(*w,7.)[0],fill=len(w)>1) for q,z,*w in sp.get('floors',[])]; sp.get('streambed') and streambed.carve(rel,sp['streambed']); rel.low=[(np.array(q,float),z,w) for q,z,w in sp.get('lay',[])]; rel.settle(pins=[(x+r['o'][0],y+r['o'][1],h) for r in RG for x,y,h in r.get('pins',[])]); [rel.hold(l) for l in LM if getattr(l['far'],'over',{}).get('hold')]; [rel.adopt(l) for l in LM if getattr(l['far'],'over',None)]; sea=cover.sea(rel) and not sp.get('fresh'); print('sea' if sea else 'inland','relief',rel.Z.min().round(1),rel.Z.max().round(1),round(time.time()-t0,1))
    quads=[x['rect'] for x in B if x['v'] is not None]; Q4=[cv2.boxPoints(r) for r in quads]; B=[x for x in B if x['v'] is not None or x['old'] or not any(covered(x['q'],q) for q in Q4)]; base=H.Scene(); occ=H.Scene(); city=[]; walls=[]; nodes=[]; o=Out(); cnt=dict(hall=0,wing=0,city=0); allr=[]; HM={}
    def home(k,hh,x,y,a,lite=0):
        """a house of a village: drawn in one piece with the others, and by the model its size shares when the viewer comes near"""
        f=f'{WORK}/near/{k}.pkl'; old=dict(wood='old',key='old',foot=('fieldstone','brickwall','plaster')[zlib.crc32(k.encode())%3])
        hh.sink=1.2   # the base goes on down where a lane is steep
        if k not in HM: HM[k]=None if os.path.exists(f) and not os.environ.get('DIORAMA_FORCE') else Out(); HM[k] and HM[k].add(finish(H.make(hh),old))
        m=sp.get('main'); cx,cy=m['at'] if isinstance(m,dict) and 'at' in m else (0,0)
        if lite and np.hypot(x-cx,y-cy)>160: lite=2   # houses far from the subject, or from the middle of the scene when it is given by name
        o.put(finish(H.far(hh,lite),old),x,y,float(rel.at(x,y)),a,k); cnt['home']=cnt.get('home',0)+1
    lanes=lambda r:d_['paths']+[dict(osm=f"lane-{i}",kind='lane',line=(np.array(q,float)+r['o'])*[1,-1]) for i,q in enumerate(r.get('lanes',[]))]   # footways the map leaves out
    for r in [r for r in RG if r.get('homes')]:
        l_,g_,t_=village.plots([x['q'] for x in B if x['r'] is r and x['old']],lanes(r),r['z'],r.get('walks',{}),[np.array(w['line'],float)+r['o'] for w in r.get('walls',[])],open_=[np.array(z,float)+r['o'] for z in r.get('open',[])],drawn=[np.asarray(l['line'],float) for l in ex['lines'] if l['kind']=='wall' and len(l['line'])>1 and l['osm'] not in skip and where(np.asarray(l['line'],float).mean(0)) is r] if r.get('tie') else None,reach=11. if r.get('tie') in(None,True,False) else float(r['tie'])); hay=[x['q'].mean(0) for x in B if x['r'] is r and (x.get('thatch') or (x['v'] or {}).get('roof')=='cho')]; tl_=[x['q'].mean(0) for x in B if x['r'] is r and x['old'] and not x.get('thatch') and (x['v'] or {}).get('roof')!='cho']; far_=lambda g,P_:min([np.hypot(*(p-g[:2])) for p in P_],default=1e9); g_=[g for g in g_ if r.get('walling') not in('field','straw') or far_(g,tl_)<far_(g,hay)];   # a farmyard is entered through a gap in its wall
        ex['lines']+=[dict(kind='wall',osm=f"{r['name']}-plot-{i}",line=q,h=dict(field=1.25,straw=1.55).get(r.get('walling'),1.75)) for i,q in enumerate(l_)]; ex['trees']+=t_; r['doors']=g_; r.get('shut') or [home(*village.gate(),*g,r.get('village',{}).get('lite',0)) for g in g_]; r['ways']=village.unary_union([l for _,l in village.streets(lanes(r))])
    if any(r.get('shut') for r in RG):   # no wall of these villages stops in the open
        mine=[l for l in ex['lines'] if l['kind']=='wall' and len(l['line'])>1 and l['osm'] not in skip and (where(np.asarray(l['line'],float).mean(0)) or {}).get('shut')]; l_,n_,g_=village.closed([np.asarray(l['line'],float) for l in mine],[x['q'] for x in B],d_['paths'],[g for r in RG if r.get('shut') for g in r['doors']]); gone={id(l) for l,k in zip(mine,l_) if k is None}; [l.update(line=np.array(k.coords)) for l,k in zip(mine,l_) if k is not None]; ex['lines']=[l for l in ex['lines'] if id(l) not in gone]+[dict(kind='wall',osm=f'shut-{i}',line=np.array(k.coords),h=1.75) for i,k in enumerate(n_)]; [home(*village.gate(),*g) for g in g_]; print('walls',len(mine),'removed',len(gone),'gates',len(g_))
    rp_=np.random.default_rng(5); painted=lambda c:any(np.hypot(c[0]-x,c[1]-y)<r for x,y,r in sp.get('paint',[])) and rp_.random()<.62
    ranges=[]; hill=sp.get('hillside')
    if hill:   # a village on a slope: every small building is a house with doors, windows and its own roof
        spot=lambda c,Z:any(np.hypot(c[0]-z[0],c[1]-z[1])<z[2] if len(z)==3 and np.ndim(z)==1 else inside(z,c) for z in Z); hp_=[village.Polygon(x['q']).buffer(0) for x in B]; ht_=village.STRtree(hp_); hl_=[(p['kind'],q) for p in d_['paths'] for q in[np.asarray(p['line'],float).reshape(-1,2)*[1,-1]] if len(q)>1 and p['kind'] not in('stream','river','drain')]; hw_=village.unary_union([village.LineString(q) for _,q in hl_]); village.prepare(hw_)
        [x.update(hill=i) for i,x in enumerate(B)]; near_=lambda c:spot(c,hill['near'])
    def node(id_,name,cx,cy,an,r_,fo,near,pts,z=None,keep=None,plain=None): nodes.append(dict(plain=plain,keep=keep,id=id_.replace('/','-'),name=name,c=[float(cx),float(cy),float(rel.at(cx,cy)) if z is None else z],a=float(an),r=float(r_),far=fo,near=near,parts=pts))
    for x in B:
        b,q,c,v,r=x['b'],x['q'],x['c'],x['v'],x['r']; allr.append(q); face=(r or {}).get('face',-90)
        if v is not None:
            (cx,cy),(w,h_),an=x['rect']; an=np.radians(an)
            if w<h_: w,h_=h_,w; an+=np.pi/2
            solid=cv2.contourArea(q.astype(np.float32))/(w*h_+1e-6)>.8 or 'nx' in v or 'bays' in v or v.get('sides'); solid=solid and 'wings' not in v; v['key']=b['osm'].replace('/','-'); nm=v.get('name') or b.get('name') or ''; id_=v.get('id',b['osm']); ws=[(cx,cy,w,h_,an)] if solid else wings(q,holes=[land.ring(h) for h in b.get('holes',[])]); ws=[k for k in ws if k[2]>=1.8 and k[3]>=1.8]
            if (r or {}).get('homes') and len(ws)>1: J=village.joined(ws); ws=[tuple(k[:5]) for k in J]; v['wings']=[dict({'roof':'mat'} if k[5] else {},**e) for k,e in zip(J,(v.get('wings') or [])+[{}]*len(J))]
            if ws and max(k[3] for k in ws)<40:
                fr=np.radians(v.get('turn',face))+np.pi/2; turn_=lambda a,sq,to=None:min([a+k*(np.pi/2 if sq else np.pi) for k in range(4 if sq else 2)],key=lambda a:abs((a-(fr if to is None else np.radians(to)+np.pi/2)+np.pi)%(2*np.pi)-np.pi)); specs=[]
                for i,k in enumerate(ws): e=(v.get('wings') or [])[i:i+1]; e=e[0] if e else {}; sq=v.get('sides',4)!=4 or v.get('square') or 'turn' in v or 'turn' in e or k[2]<1.12*k[3]; a_=turn_(k[4],sq,e.get('turn')); sw=abs(np.cos(a_-k[4]))<.7; w_,deep_=(k[3],k[2]) if sw else (k[2],k[3]); specs.append((k[0],k[1],a_,fit(v,w_,deep_,x['st']) if solid else fit(dict({p:v[p] for p in('paint','tile','bare') if p in v},**e),w_,deep_,x['st'])))
                if 'at' in v or 'also' in v:   # a main hall and its wings, each placed by its own centre
                    o_=r['o']; w0=specs[0][2]; put_=lambda u,a0:(u['at'][0]+o_[0],u['at'][1]+o_[1],a0+np.radians(u.get('turn',face)-face) if u is not v else a0,fit(u,1,1,x['st'])); specs=[put_(v,w0)]+[put_(dict(u,paint=u.get('paint',v.get('paint','dan'))),w0) for u in v.get('also',[])]
                if v.get('outlying'): [o.put(finish(H.far(hh,0),v),x_,y_,float(rel.at(x_,y_)),a_) for x_,y_,a_,hh in specs]; cnt['hall']+=1; continue   # shops and offices round the subject: no close model of their own
                cx,cy,an=specs[0][:3]; fo,no=Out(),(None if os.path.exists(f"{WORK}/near/{id_.replace('/','-')}.pkl") and not os.environ.get('DIORAMA_FORCE') else Out()); up=T((0,0,v['gate']['h'])) if v.get('gate') else T((0,0,sum(d[3] for d in v['dae']))) if v.get('dae') else np.eye(4); pts=[]
                if (r or {}).get('village'): [setattr(k[3],'sink',1.2) for k in specs]   # town houses step down a steep lane
                away=bool(own) and r is not None and not any(r is o_ for o_ in own) and np.hypot(cx,cy)>320   # a neighbouring precinct seen across the scene; its close model stays whole
                if not v.get('dae') and not v.get('gate') and not v.get('bespoke'):   # on a slope the steps go on down to the ground
                    for x_,y_,a_,hh in specs:
                        r_=hh.d/2+2.2+hh.base*1.7; hh.down=round(float(np.clip(rel.at(cx,cy)-rel.at(x_+np.sin(a_)*r_,y_-np.cos(a_)*r_)-.12,0,2.4)),2)
                if v.get('dae'):
                    gb=H.Scene(); terrace(gb,v['dae'],carved=v.get('dapdo',True)); fo.add(gb); no and no.add(gb); pts+=dae_parts(v['dae'],v.get('dapdo',True))
                if v.get('gate'):
                    gb=H.Scene(); gate_base(gb,v['gate']); fo.add(gb); gc=H.Scene(); gate_base(gc,v['gate'],True); no and no.add(gc); pts+=gate_parts(v['gate'])
                if v.get('bespoke'): mod=__import__(v['bespoke']); S3,(lo3,la3,a3)=mod.scene(); fo.add(finish(H.far(specs[0][3]),v)); cx,cy=(lo3-lon)*111320*np.cos(np.radians(lat)),(la3-lat)*110574; an=np.radians(a3); no and no.add(S3); pts=mod.parts()
                else:
                    for i,(x_,y_,a_,hh) in enumerate(specs):
                        W=rot(-an,0,0,0)@T((x_-cx,y_-cy,0))@rot(a_,0,0,0)@up; fo.add(finish(H.far(hh,v.get('lite',0) if not away else 2),v),W); no and no.add(finish(H.make(hh),v),W)
                        if i==0 and hh.fore:
                            for Q,fine in((fo,False),(no,True)):
                                if Q: gb=H.Scene(); more=works.fore(gb.g('fore'),hh,hh.fore,fine); Q.add(gb,W)
                            pts+=[(n,(W@np.r_[p,1])[:3],W[:3,:3]@m) for n,p,m in works.fore(H.Scene().g('fore'),hh,hh.fore)]
                        if i==0: pts+=[(n,(W@np.r_[p,1])[:3],W[:3,:3]@m) for n,p,m in H.parts(hh)]
                node(id_,nm,cx,cy,an,max([max(w,h_)/2+4 if len(specs)==1 else max(np.hypot(s_[0]-cx,s_[1]-cy)+s_[3].w/2+3 for s_ in specs)]+[d[1] for d in v.get('dae',[])]),fo,no,pts); cnt['hall']+=1; continue
        if b['kind']=='roof' and any(np.hypot(r_[0][0]-c[0],r_[0][1]-c[1])<max(r_[1])*.75+3 for r_ in quads): continue
        ws=[] if not x['old'] else wings(q,holes=[land.ring(h) for h in b.get('holes',[])],cut=[cv2.boxPoints((r_[0],(r_[1][0]+.6,r_[1][1]+.6),r_[2])) for r_ in quads if abs(r_[0][0]-c[0])<120 and abs(r_[0][1]-c[1])<120])
        if ws and max(v[3] for v in ws)<(r or {}).get('deepest',22 if r and not r.get('village') else 14.5):
            if r and r.get('homes'):
                for cx,cy,w,dp,an,end in village.joined(ws): home(*village.house(w,dp,bool(x.get('thatch')),end),cx,cy,an if end else village.look((cx,cy),w,dp,an,r['ways'],face),r.get('village',{}).get('lite',0))
                continue
            for (cx,cy,w,dp,an) in ws:
                if dp<1.6 or w<1.6: continue
                if r and not r.get('village') and dp<(12.5 if w>3*dp else 9.4) and not x.get('thatch') and x['st']!='minga': ranges.append((x,(cx,cy,w,dp,an))); continue
                fr=np.radians(face)+np.pi/2; an=min([an,an+np.pi],key=lambda a:abs((a-fr+np.pi)%(2*np.pi)-np.pi)); hh=None if x.get('thatch') else auto(w,dp,x['st'] if x['st']!='sadang' else 'gung',bool(b.get('name'))); hh is None or setattr(hh,'sink',1.2 if (r or {}).get('village') else .3); sc=thatch(w,dp,rs) if hh is None else finish(H.far(hh,lite=0 if any(r is o for o in own) and not (r or {}).get('village') else 1 if any(r is o for o in own) else 2),dict(paint='red' if x['st']=='sadang' else None,wood=((r or {}).get('village') or {}).get('wood'),key='s')); o.put(sc,cx,cy,float(rel.at(cx,cy)),an); cnt['wing']+=1
            continue
        if x['old'] and not ws: continue
        if hill and not r and b['kind'] not in('apartments','roof','commercial') and (cv2.contourArea(q.astype(np.float32))<hill.get('max',420) or b['osm'] in hill.get('as',{})) and b['osm'] not in hill.get('not',[]) and spot(c,hill['z']):
            if any(np.hypot(c[0]-z[0],c[1]-z[1])<z[2] for z in hill.get('gable',[])):
                [land.prism(occ,*g) for g in village.gablehouse(city,rel,q,zlib.crc32(b['osm'].encode()),hw_,near_(c),b['osm'] in hill.get('timber',[]),tower=hill.get('tower',{}).get(b['osm']),look=hill.get('look',{}).get(b['osm']))]; cnt['hill']=cnt.get('hill',0)+1; continue
            g=village.hillhouse(city,rel,q,zlib.crc32(b['osm'].encode()),ht_,hp_,x['hill'],hw_,near_(c),**{k:hill[k] for k in('walls','sheets','flat','gallery') if k in hill},as_=hill.get('as',{}).get(b['osm']),most=next((z[3] for z in hill.get('cap',[]) if np.hypot(c[0]-z[0],c[1]-z[1])<z[2]),9))
            if g: land.prism(occ,*g); cnt['hill']=cnt.get('hill',0)+1
            continue
        land.block(occ,city,rel,b,q,painted(c)); cnt['city']+=1
    # ranges around the courts: those that meet others, or are long, become one continuous network
    def single(x,q):
        r=x['r']; (cx,cy,w,dp,an)=q; fr=np.radians((r or {}).get('face',-90))+np.pi/2; an=min([an,an+np.pi],key=lambda a:abs((a-fr+np.pi)%(2*np.pi)-np.pi)); hh=auto(w,dp,x['st'] if x['st']!='sadang' else 'gung',bool(x['b'].get('name'))); o.put(finish(H.far(hh,lite=0 if any(r is o_ for o_ in own) else 2),dict(paint='red' if x['st']=='sadang' else None,key='s')),cx,cy,float(rel.at(cx,cy)),an); cnt['wing']+=1
    halls_=[(n['c'][0],n['c'][1],n['r']) for n in nodes if n['r']>9]; NW=gallery.network([q for _,q in ranges],rel.at,[(q_[0][0],q_[0][1],min(q_[1])/2) for q_ in quads]) if ranges else []
    for (x,q),g in zip(ranges,NW):
        r=x['r']; long_=q[2]>2.3*q[3]
        if not ((g.joined or r.get('corridor')) and q[3]<9.2 or long_): single(x,q); continue
        no_=np.array([-np.sin(g.a),np.cos(g.a)]); c=np.array([g.x,g.y]); hall=min(halls_,key=lambda h:np.hypot(h[0]-g.x,h[1]-g.y)-h[2],default=None); way=np.sign(g.vote) or (np.sign((np.array(hall[:2])-c)@no_) if hall else 0) or (1 if no_@np.array([np.cos(np.radians(r.get('face',-90))),np.sin(np.radians(r.get('face',-90)))])>0 else -1); rule=next((u for u in r.get('ranges',[]) if inside(np.array(u['in'],float)+r['o'],c)),{}); way=float(np.sign((np.array(rule['to'],float)+r['o']-c)@no_)) or way if 'to' in rule else way; yard,rear=rule.get('inner',r.get('inner','DDDP')),rule.get('outer',r.get('outer','S')); g.front,g.back=(yard,rear) if way<0 else (rear,yard); g.dan=rule.get('paint','dan')=='dan' and x['st']!='minga'; g.tall=rule.get('tall',0)
        if min(-g.ends[0].c,g.ends[1].c)>0 or g.ends[0].c+g.ends[1].c<1.2: continue
        z0,z1=next(((z,z) for q_,z in rel.decks if inside(q_,c)),g.zz); mine=any(r is o_ for o_ in own); F=gallery.tilt(finish(gallery.far(g),dict(paint='red' if x['st']=='sadang' else None,key='s')),g,z0,z1); cnt['range']=cnt.get('range',0)+1
        if not mine: o.put(F,g.x,g.y,(z0+z1)/2,g.a); continue
        id_=f"{x['b']['osm'].replace('/','-')}-{zlib.crc32(repr([round(v,1) for v in(g.x,g.y,g.d,g.a,z1-z0)]+[(e.kind,round(e.c,1),e.way,e.own) for e in g.ends]+[g.front,g.back,g.dan]).encode())&0xffffff:06x}"; fo=Out(); fo.add(F); no=None if os.path.exists(f'{WORK}/near/{id_}.pkl') and not os.environ.get('DIORAMA_FORCE') else Out(); no and no.add(gallery.tilt(finish(gallery.near(g),dict(paint='red' if x['st']=='sadang' else None,key='s')),g,z0,z1)); L_=(g.ends[0].c+g.ends[1].c)/2; node(id_,(x['b'].get('name') or '') if q[2]==max(k[2] for y,k in ranges if y is x) and x['b'].get('holes') else '',g.x,g.y,g.a,L_+2,fo,no,[],(z0+z1)/2,plain=[round(L_,1),round(g.d/2,1),round((g.ends[1].c-g.ends[0].c)/2,1)])
    for l in LM:
        fo=Out(); fo.add(l['far']); no=None if os.path.exists(f"{WORK}/near/{l['id']}.pkl") and not os.environ.get('DIORAMA_FORCE') else Out(); no and no.add(l['near'] or l['far']); node(l['id'],l['name'],*l['c'],l['a'],l['r'],fo,no if l['near'] is not None else False,l['parts'],l.get('z') if not l.get('up') else next((n['c'][2] for n in nodes if n['name']==l['on']),float(rel.at(*l['c'])))+l['up'],l.get('keep'),l.get('plain')); cnt['landmark']=cnt.get('landmark',0)+1; allr+=l['rings']
    gates=[(np.array(r[0]),np.array([np.cos(t),np.sin(t)]),max(r[1])/2-1.3,min(r[1])/2+.5) for x in B if x['v'] is not None and 'G' in str(x['v'].get('front','')) for r in[x['rect']] for t in[np.radians(r[2]+(90 if r[1][0]<r[1][1] else 0))]]
    for l,q in((l,q) for l in ex['lines'] if l['kind'] in('wall','city_wall') and l['osm'] not in skip|built for q in stop_at_gates(l['line'],gates if l['kind']=='wall' else [])):
        k=l['kind']
        r=where(q.mean(0)) or where(q[0]) or where(q[-1]); rp=(r or {}).get('rampart',{})
        try: h=float(l['h'])
        except(TypeError,ValueError): h=None
        if k=='city_wall': land.wall(occ,walls,rel,q,h or rp.get('h',4.),rp.get('t',1.2),rp.get('style','heritage'),rp.get('parapet',0),R)
        elif r: ws_=l.get('style') or r.get('walling') or ('earth' if r.get('mud') else 'heritage'); land.wall(occ,walls,rel,q,h or r.get('wall',2.3),l.get('t') or dict(earth=.5,field=.7,straw=.6,rubble=.5,brick=.4).get(ws_,.75),ws_,0,R)
        elif sp.get('walling') and k=='wall': land.wall(occ,walls,rel,q,h or 1.2,.6,sp['walling'],0,R)
        else: land.wall(occ,walls,rel,q,h or 1.7,.25,'plain',0,R)
    if hill:
        murals=village.edges(walls,rel,[(np.asarray(p['line'],float).reshape(-1,2)*[1,-1],village.ROADS[p['kind']]/2+.5) for p in d_['paths'] if p['osm'] in hill.get('murals',{}).get('ways',[])],hp_,[],lambda c:near_(c) and not spot(c,hill['murals'].get('not',[])),10,1,hill.get('murals',{}).get('fall',.1),1.3,3,True,hill.get('murals',{}).get('h',1.9)); print('murals',murals)
        all_=[q for k,q in hl_ if near_(q[0]) or near_(q[-1])]; print('fences',village.edges(walls,rel,[(q,1.15) for k,q in hl_ if k in('footway','path') and near_(q.mean(0)) and not village.steep(rel,q)],hp_,all_,near_,9),'handrails',village.edges(walls,rel,[(q,.9) for k,q in hl_ if k in('footway','path','steps') and near_(q.mean(0)) and village.steep(rel,q)],hp_,all_,near_,9,1,-9.),'parapets',village.edges(walls,rel,[(np.asarray(p['line'],float).reshape(-1,2)*[1,-1],village.ROADS[p['kind']]/2+.35) for p in d_['paths'] if p['osm'] in hill.get('parapet',[])],hp_,[],near_,8,5,.06))
        if hill.get('gable'): print('garden walls and fences',village.fronts(walls,rel,[(np.asarray(p['line'],float).reshape(-1,2)*[1,-1],village.ROADS[p['kind']]/2) for p in d_['paths'] if p['kind'] in village.ROADS and len(p['line'])>3],hp_,near_))
        village.hillsteps(walls,rel,[q for k,q in hl_ if k in('footway','path','steps') and spot(q.mean(0),hill['z']) and not(hill.get('gable') and not village.steep(rel,q))],R,near_); hk_=lambda c:any(hp_[k].distance(village.Point(c))<.35 for k in ht_.query(village.Point(c).buffer(.4))); print('poles',village.poles(base.g('poles'),land.I,rel,[q for k,q in hl_ if k in village.ROADS and spot(q.mean(0),hill['near'])],hk_))
    along={l['id'] for l in LM if l.get('make')=='arcade'}   # a roofed market street stands among its shops
    works.ground(base,rel,R,cuts); works.banks(base,rel,cuts,any(r.get('edge')=='earth' for r in RG) or next((r['edge'] for r in RG if r.get('edge')),False),[np.array(z,float)+r['o'] for r in RG for z in r.get('rubble',[])]); rough=[np.asarray(z,float)+r['o'] for r in RG for z in r.get('rocks',[])]; rough and works.shore(base,rel,cuts,rough); [land.willows(base,rel,[(x+r['o'][0],y+r['o'][1],k) for x,y,k in r['willows']]) for r in RG if r.get('willows')]; [print('lotus',land.lotus(base,cuts,[(x+r['o'][0],y+r['o'][1],*k) for x,y,*k in r['lotus']])) for r in RG if r.get('lotus')]; works.decks(base,rel,dk_); [works.rail(base.g('rails'),np.array([(x+r['o'][0],y+r['o'][1],float(rel.at(x+r['o'][0],y+r['o'][1]))+.12) for x,y in l['line']]),l.get('h',1.),l.get('step',1.9),l.get('mat','stone')) for r in RG for l in r.get('rails',[])]; [works.gutter(base.g('rails'),np.array([(x+r['o'][0],y+r['o'][1]) for x,y in l['line']]),rel,l.get('w',.55)) for r in RG for l in r.get('gutters',[])]; local=lambda k:[{**l,'line':[[x+r['o'][0],y+r['o'][1],*z] for x,y,*z in l['line']]} for r in RG for l in r.get(k,[])]; H_=local('hedges'); H_ and works.hedges(base,rel,H_); works.ribs(base,rel,local('ribs')); [works.merlons(base,walls,r['z'],**{**r['merlons'],'gaps':[(x+r['o'][0],y+r['o'][1],q) for x,y,q in r['merlons'].get('gaps',[])]}) for r in RG if r.get('merlons')]; land.horizon(base,rel,R,sea=land.offshore([l for l in LM if (getattr(l['far'],'over',None) or {}).get('hold')]),river=(lambda x,y:(cover.at('water',x,y)>.5)&(np.maximum(np.abs(x),np.abs(y))<sp.get('river_to',1e9)),sp['river']) if 'river' in sp else None,tuck=bool(sp.get('tuck')),level=bool(sp.get('level')),fine=sp.get('far_grid',(241,46))); sp.get('peaks') and print('peaks',__import__('seorak').peaks(base,rel,sp['peaks'])); land.dress(base,sp.get('ridges')); out_=lambda Z:[land.circle(*z) if np.ndim(z)==1 and len(z)==3 else np.array(z,float) for z in Z]; fresh=land.infill(gr,cover,R,allr,[z for r in RG if not(r.get('village') or r.get('circuit')) for z in r['z']]+[np.array(n['c'][:2])+land.circle(0,0,n['r']+10) for n in nodes if n['id'] not in along]+out_(sp.get('empty',[])),large=[x['q'] for x in B if abs(land.area(x['q']))>700 or float(x['b'].get('height') or 0)>22],town=sp.get('town',0)) if sp.get('infill',True) else []; [x['b'].update(height=min(x['b']['height'],float(z[3]))) for x in fresh for z in low if len(z)>3 and np.hypot(*(x['q'].mean(0)-z[:2]))<z[2]]; [(land.block(occ,city,rel,x['b'],x['q'],painted(x['q'].mean(0))),allr.append(x['q'])) for x in fresh]; cnt['fill']=len(fresh); n_s=land.suburbs(base,rel,R,cover,n=sp.get('suburbs',4200),towers=sp.get('towers',True),low=sp.get('low_suburbs',False)); boxes=[(n['c'],n['keep'] or n['r']*(1.6 if n['name']=='근정전' else 1.)+3) for n in nodes]
    land.outcrops(base,rel,gr,R,sp['rock']) if sp.get('rock') else None
    way_={p['osm']:land.ring(p['line']) for p in d['paths']}
    if sp.get('streambed'): streambed.lay(base,rel,sp['streambed'])
    for t in sp.get('beds',[]): t=dict(t); t.pop('low',0); (works.strewn if t.pop('strewn',0) else folk.drape if t.pop('sharp',0) else works.bed)(base,rel,ring_(t.pop('ring')),**t)
    land.stones(base,rel,sp.get('stones',[]))
    for t in sp.get('trails',[]): t=dict(t); q=t.pop('line'); works.trail(base,rel,way_[q] if isinstance(q,str) else np.array(q,float),**t)
    for t in sp.get('dykes',[]): t=dict(t); q=t.pop('line'); land.dyke(base,rel,way_[q] if isinstance(q,str) else np.array(q,float),**t)
    land.elders(base,rel,sp['elders']) if sp.get('elders') else None
    land.elders(base,rel,sp['grove'],True) if sp.get('grove') else None
    land.ferns(base,rel,sp['ferns']) if sp.get('ferns') else None
    if sp.get('moor'): import moor; moor.field(base,rel,gr,R,**sp['moor'])
    sea_rock=[np.asarray(q,float)+r['o'] for r in RG for q in r.get('reef',[])]+[np.array(next(a['ring'] for a in ex['areas'] if a['osm']==q) if isinstance(q,str) else q,float) for q in sp.get('reef',[])]; land.reef(base,rel,gr,R,sea_rock,**sp.get('reefs',{})) if sea_rock else None
    n_t=land.tufts(base,rel,gr,R,[(way_[t['line']] if isinstance(t['line'],str) else np.array(t['line'],float),{k:v for k,v in t.items() if k!='line'}) for t in sp.get('tufts',[])]) if sp.get('tufts') else 0; n_r=land.reeds(base,rel,gr,R,out_(sp['reeds']),size=sp.get('reed',1.35),fresh=sp.get('fresh',False)) if sp.get('reeds') else 0; X_=land.plant(base,rel,gr,R,allr,cap=sp.get('trees',6500),pine=sp.get('pine',.35),keep=lambda x,y:all(np.hypot(x-c[0],y-c[1])>r for c,r in boxes) and not any(np.hypot(x-a,y-b)<r for a,b,r in sp.get('clear',[])),singles=ex['trees']+[t for l in sp.get('plant',[]) for t in standing(l)]+land.scrub(rel,gr,sp.get('scrub',[]))+[[t[0]+r['o'][0],t[1]+r['o'][1],*t[2:]] for r in RG for t in r.get('trees',[])],cover=cover if sp.get('forest',True) else None,quiet=[z for r in RG if not r.get('village') for z in r['z']],bamboo=out_(sp.get('bamboo',[])),rim=sp.get('rim'),near=sp.get('thick',[]),evergreen=sp.get('evergreen',0.),even=bool(sp.get('even'))); far_=[[t[0]+r['o'][0],t[1]+r['o'][1],*t[2:]] for r in RG for t in r.get('outer',[])]; X_=__import__('juwang').outer(base,X_,far_) if far_ else X_; o.add(base); print('built',cnt,'trees',len(X_),'reeds',n_r,'suburbs',n_s,round(time.time()-t0,1))
    # light: everything standing in the place occludes, the ground plane included
    lift=lambda n:[dict(m,p=m['p']@rot(n['a'],0,0,0)[:3,:3].T+n['c'],n=m['n']@rot(n['a'],0,0,0)[:3,:3].T) for m in n['far'].mesh.values()]; wb=o.world(); oc=[bake.soup(m) for m in occ.m.values() if m.v]; tri=bake.realise([m for k,m in o.mesh.items() if k!='mount']+wb+oc+[m for n in nodes for k,m in zip(n['far'].mesh,lift(n)) if k not in('falls','clearglass')],{},{}); W=bake.World(tri)
    def lit(m,to=None,k=28): p,n,iv=bake.uniq(m); a,b_=W.light(p,n,k,.03); to=m if to is None else to; to['vs'],to['vg']=a[iv],b_[iv]
    for k,m in o.mesh.items():
        if k in('mount','ground'): m['vs']=np.ones(len(m['p'])); m['vg']=np.zeros(len(m['p']))
        else: lit(m)
    for (L,_),w in zip(o.batch,wb): lit(w,L)
    for n in nodes:
        for w,L in zip(lift(n),n['far'].mesh.values()): lit(w,L)
    for n_,L in [*o.lib.items(),*[(k,n['far'].lib[k]) for n in nodes for k in n['far'].inst]]:
        if n_.startswith('tree') or np.isin(L['m'],LEAFY).mean()>.4: land.leaf_light(L); continue
        t=bake.World(L['p']); a,b_=t.light(L['p'],L['n'],20,.2); L['vs'],L['vg']=.35+.65*a,.3+.5*b_
    for l in LM:   # the top of a sea cliff overhangs the shoreline of the map: it is land, and the water comes right up to its foot
        o_=getattr(l['far'],'over',None) or {}
        if o_.get('hold'):
            f_=lambda q:[np.round(np.c_[q[:,0]+l['c'][0]+R,R-q[:,1]-l['c'][1]]*gr.f*16).astype(np.int32)]; m_=np.zeros_like(gr.M['green']); cv2.polylines(m_,f_(o_['foot'][o_.get('wet',slice(None)),:2]),False,1,int(9*gr.f),cv2.LINE_8,4); d_=o_.get('deep',np.zeros(len(o_['foot']))); [cv2.fillPoly(m_,f_(np.array([o_['foot'][i,:2],o_['foot'][i+1,:2],o_['foot'][i+1,:2]+o_['out'][i+1]*(d_[i+1]+4),o_['foot'][i,:2]+o_['out'][i]*(d_[i]+4)])),1,cv2.LINE_8,4) for i in np.nonzero((d_[:-1]>.5)&(d_[1:]>.5))[0]]; n_=np.zeros_like(m_); [cv2.fillPoly(n_,f_(q),k==0,cv2.LINE_8,4) for k,q in enumerate(o_['rings'])]; n_=n_>0; m_=(m_>0)&~n_
            for k,v in(('water',0),('soil',0),('green',1)): gr.M[k][n_&(gr.M['road']==0)&(gr.M['lane']==0)&(gr.M['forest']==0)&(gr.M['paved']==0)]=v
            for k,v in(('water',1),('green',0),('forest',0),('meadow',0),('soil',0)): gr.M[k][m_]=v
            gr.planes()
    if sp.get('wild'): gr.M['green']|=gr.M['water']; gr.M['water'][:]=0; gr.planes()   # water in a wild bed is a surface of its own (see beds), without the pale edging of a dressed bank
    ax=(np.arange(512)+.5)/512*2*R-R; X,Y=np.meshgrid(ax,ax[::-1]); gz=rel.at(X.ravel(),Y.ravel())+.25; gz=np.max([gz]+[rel.at(X.ravel()+a,Y.ravel()+b)+.5 for a,b in((2,0),(-2,0),(0,2),(0,-2))],0) if rel.over else gz; gp=np.c_[X.ravel(),Y.ravel(),gz]; vis,_=W.light(gp,np.broadcast_to((0,0,1.),gp.shape),24,.05); gr.save(vis.reshape(512,512),f'{out}/ground.png',cover); print('base lit',round(time.time()-t0,1),'tris',len(tri)//3)
    # a detailed hall is lit by itself on open ground, so every place that shows it shares one file
    for n in nodes:
        f=f"{WORK}/near/{n['id']}.pkl"; os.makedirs(f'{WORK}/near',exist_ok=True)
        if n['near']:
            q=n['near']; bake.light_all(q.mesh,q.lib,q.inst,extra=bake.openground(q,n['r']*3)); pickle.dump(dict(mesh=q.mesh,lib={k:q.lib[k] for k in q.inst},inst=q.inst,mats=P.MATS),open(f+f'.{os.getpid()}','wb')); os.replace(f+f'.{os.getpid()}',f)
    for k,q in HM.items():
        if q: g=np.array([(-60,-60,-.02),(60,-60,-.02),(60,60,-.02),(-60,-60,-.02),(60,60,-.02),(-60,60,-.02)],np.float32); bake.light_all(q.mesh,q.lib,q.inst,extra=g); pickle.dump(dict(mesh=q.mesh,lib={i:q.lib[i] for i in q.inst},inst=q.inst,mats=P.MATS),open(f'{WORK}/near/{k}.pkl.{os.getpid()}','wb')); os.replace(f'{WORK}/near/{k}.pkl.{os.getpid()}',f'{WORK}/near/{k}.pkl')
    print('near lit',round(time.time()-t0,1)); sub=subject(sp,nodes,B,LM,R,rel); gone=np.zeros(len(X_),bool); view,see=views(shot.Sight(W,X_,rel),sp,sub,nodes,rel,R,X_,gone); land.thin(o,X_,gone); print('view',sub and (sub[0]['name'] if sub[0] else sp.get('main')),'seen',round(see,2),'worst',sorted((round(n['see'],2),n['name']) for n in nodes)[:4],round(time.time()-t0,1))
    dump=lambda Q:dict(mesh=Q.mesh,lib={k:Q.lib[k] for k in Q.inst},inst=Q.inst,batch=Q.batch,homes=Q.homes); ax=np.linspace(-R,R,73); gx,gy=np.meshgrid(ax,ax,indexing='ij')
    pickle.dump(dict(sea=sea,sunk=[[round(float(c['floor']),2),*(round(float(v),1) for q in c['ring'] for v in np.add(q,r['o']))] for r in RG for c in r.get('channels',[]) if 'floor' in c],spec=sp,view=view,seen=see,R=R,city=city,walls=walls,relief=dict(n=73,z=[int(v) for v in np.round(rel.at(gx,gy)*10).ravel()]),o=dump(o),nodes=[dict(id=n['id'],name=n['name'],c=n['c'],a=n['a'],r=n['r'],v=n['v'],plain=n['plain'],parts=n['parts'],near=n['near'] is not False,far=dump(n['far'])) for n in nodes],mats=P.MATS),open(f'{out}/site.pkl','wb')); print(sid,'done',cnt,round(time.time()-t0,1))
if __name__=='__main__': main(sys.argv[1])
