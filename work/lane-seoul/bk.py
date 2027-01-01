import sys; sys.path[:0]=[__file__.rsplit('/',1)[0],'.']
from han import *
import cv2
O=np.array([-100.,60.]); M=json.load(open('../../public/dioramas/tours/tour-126537.json'))
LANES=[np.array(p['line'],float).reshape(-1,2)*[1,-1] for p in M['paths']]
def lane(p):
    """distance from a point to the nearest mapped lane"""
    m=1e9
    for q in LANES:
        a,b=q[:-1],q[1:]; d=b-a; t=np.clip(((p-a)*d).sum(1)/np.maximum((d*d).sum(1),1e-9),0,1); m=min(m,float(np.hypot(*(a+d*t[:,None]-p).T).min()))
    return m
def court(q,F):
    """courtyard of an outline in the frame of the house: x0,x1,y0,y1 with the depth of the wing on every side"""
    lo,hi=q.min(0),q.max(0); W,D=hi-lo; r=.2; n,m=int(W/r)+1,int(D/r)+1; k=np.zeros((m,n),np.uint8); cv2.fillPoly(k,[np.round((q-lo)/r).astype(np.int32)],1); o=1-k; c=cv2.connectedComponentsWithStats(o[1:-1,1:-1],connectivity=4); C=None
    if c[0]>1:
        i=1+int(np.argmax(c[2][1:,4])); x,y,w,h,a=c[2][i]
        if a*r*r>5: C=[x*r,(x+w+2)*r,y*r,(y+h+2)*r]
    return lo,W,D,C
def house(H_,X_,Wl,b,q,seed,aged):
    e=np.roll(q,-1,0)-q; l=np.hypot(*e.T); t=np.degrees(np.arctan2(*e[int(np.argmax(l))][::-1])); F=min((t+k*90 for k in range(-4,5)),key=lambda x:abs((x+90+180)%360-180)); C=q.mean(0); g=House(C,F,F,'old' if aged else 'new'); g.H,g.X=H_,X_
    f=np.radians(F); fv=np.array([np.cos(f),np.sin(f)]); lv=np.array([-np.sin(f),np.cos(f)]); p=np.c_[(q-C)@lv,(q-C)@fv]; lo,W,D,K=court(p,F); T_=6.4
    if min(W,D)<=7.4: S_=[('N' if W>=D else 'W',0,W,0,D)]; op=[]
    else:
        if K is None: w=4.1 if W>=10.6 else 4.4; K=[w,W-w if W>=10.6 else W,4.9,D-(3.5 if D>=11.4 else 0)]
        x0,x1,y0,y1=K; x0=0 if x0<1.7 else min(x0,T_); y0=0 if y0<1.7 else min(y0,T_); x1=W if W-x1<1.7 else max(x1,W-T_); y1=D if D-y1<1.7 else max(y1,D-T_)
        if x0>0 and W-x1>0 and x1-x0<2.: x0,x1=(x0+x1)/2-1.1,(x0+x1)/2+1.1
        S_=[]; op=[]
        if y0>0: S_.append(('N',0,W,0,y0))
        if D-y1>0: S_.append(('S',0,W,y1,D))
        if x0>0: S_.append(('W',0,x0,0,D))
        if W-x1>0: S_.append(('E',x1,W,0,D))
        for s_,c in(('N',y0==0),('S',y1==D),('W',x0==0),('E',x1==W)): c and op.append((s_,x0,x1,y0,y1))
    S_.sort(key=lambda s:-(s[2]-s[1])*(s[4]-s[3])); rs=np.random.default_rng(seed); wl='AK'[int(rs.random()<.45)] if rs.random()<.8 else 'S'; B=[]; at=lambda a,b_:np.array(g.at(a+lo[0],b_+lo[1])); best=None
    for j,(s_,a0,a1,b0,b1) in enumerate(S_):
        for (t_,c0,c1,d0,d1) in S_[:j]:   # the later wing runs under the roof of the earlier one and stands a little inside its walls
            if (t_ in 'NS')==(s_ in 'NS'): continue
            if t_=='N': b0=max(b0,d1*.3)
            if t_=='S': b1=min(b1,D-(D-d0)*.3)
            if t_=='W': a0=max(a0,c1*.3)
            if t_=='E': a1=min(a1,W-(W-c0)*.3)
        if j: a0,a1,b0,b1=a0+.28*(s_=='W'),a1-.28*(s_=='E'),b0+.28*(s_=='N'),b1-.28*(s_=='S')
        to=dict(N='S',S='N',W='E',E='W')[s_]; L_,d_=(a1-a0,b1-b0) if s_ in'NS' else (b1-b0,a1-a0); ov=.85 if d_>2.7 else .7; nx=max(1,int(round((L_-2*ov)/2.35))); ny=2 if d_-2*ov>3.3 else 1; am,bm=(a0+a1)/2,(b0+b1)/2
        outer=dict(N=(am,b0),S=(am,b1),W=(a0,bm),E=(a1,bm))[s_]; ends=[(a0,bm),(a1,bm)] if s_ in'NS' else [(am,b0),(am,b1)]; do=lane(at(*outer)); de=min(lane(at(*x)) for x in ends); B.append(dict(s=s_,to=to,r=(a0+lo[0],a1+lo[0],b0+lo[1],b1+lo[1]),nx=nx,ny=ny,ov=ov,front='D'*nx if nx<4 else 'N'+'D'*(nx-2)+'N',back=(wl if do<5.2 else 'W')*nx,side=(wl if de<5.2 else 'W')*ny,do=do))
    k=min(range(len(B)),key=lambda i:B[i]['do'])
    if B[k]['do']<6.5: z=list(B[k]['back']); z[len(z)//2]='Q'; B[k]['back']=''.join(z)
    mk=lambda u,i:g.bar(*u['r'],u['to'],u['nx'],u['ny'],'pal',ov=u['ov'],front=u['front'],back=u['back'],side=u['side'],base=.7,col=2.55 if i==0 else 2.32,**(dict(stair=1) if i==0 else {}))
    g.add('bk-'+b['osm'].split('/')[1],b.get('name') if b.get('name') in NAMES else '',mk(B[0],0),*[mk(u,i+1) for i,u in enumerate(B[1:])],flat=False,lite=1)
    for s_,x0,x1,y0,y1 in op:
        i_=.85; p0,p1=x0-i_ if x0>0 else i_,x1+i_ if x1<W else W-i_; q0,q1=y0-i_ if y0>0 else i_,y1+i_ if y1<D else D-i_; L=dict(N=((p0,i_),(p1,i_)),S=((p0,D-i_),(p1,D-i_)),W=((i_,q0),(i_,q1)),E=((W-i_,q0),(W-i_,q1)))[s_]; Wl.append(dict(line=[[round(float(v),2) for v in at(*x)] for x in L],h=2.1,t=.45))
def gutters(core,rings):
    """gutter lines down both sides of the lanes in the core, broken at crossings and where a house stands on the edge"""
    from shapely.geometry import LineString,Polygon; from shapely.ops import unary_union
    Z=Polygon(core).buffer(6); L=[(p.get('name') or '',LineString(np.array(p['line'],float).reshape(-1,2)*[1,-1])) for p in M['paths'] if p['kind'] in('service','residential','living_street','pedestrian') and len(p['line'])>3]; H=unary_union([Polygon(q).buffer(-.5) for q in rings]); out=[]
    for i,(n,l) in enumerate(L):
        if not l.intersects(Z) or not n: continue
        cut=unary_union([k.buffer(2.2) for j,(_,k) in enumerate(L) if j!=i and k.distance(l)<.01 and k.length>4]+[H])
        for sd in(1,-1):
            e=l.intersection(Z); 
            for part in getattr(e,'geoms',[e]):
                if part.length<4: continue
                f=part.offset_curve(sd*1.55).difference(cut.buffer(.2))
                for g in getattr(f,'geoms',[f]):
                    if g.length<2.5: continue
                    c=np.array(g.simplify(.05).coords); c=c if (np.dot(c[-1]-c[0],np.array(part.coords[-1])-part.coords[0])>0)==(sd>0) else c[::-1]; out.append(dict(line=np.round(c,2).tolist(),w=.5))
    return out
def unmapped():
    """the block between two lanes east of the core has houses on the ground but none on the map: a plausible row of plots in the grain of its neighbours"""
    p0=np.array([58.,-79.]); e=np.array([.284,.959]); n=np.array([.959,-.284]); o=[]
    for i in range(5):
        for j,(v0,v1) in enumerate(((3.2,12.2),(12.8,21.4))):
            u0=4.+i*9.5; c=[p0+u*e+v*n for u,v in((u0,v0),(u0,v1),(u0+8.9,v1),(u0+8.9,v0))]; o.append((dict(osm=f'way/9{i}{j}',name=None),np.array(c)*[1,-1]+O))
    return o
NAMES=[]
MODERN=['8157','3431','9336']
CORE=[[-8,-88],[62,-90],[92,-30],[92,10],[62,40],[22,48],[8,44],[-8,8]]
def bukchon():
    H_,X_,Wl,skip,rings={},[],[],[],[]; core=np.array(CORE,float)*[1,-1]+O; n=0
    for b in M['buildings']:
        q=np.array(b['ring'],float).reshape(-1,2)*[1,-1]; q=q[:-1] if np.allclose(q[0],q[-1]) else q
        if cv2.pointPolygonTest(core.astype(np.float32),tuple(map(float,q.mean(0))),False)<0: continue
        i=b['osm'].split('/')[1]; a=abs(cv2.contourArea(q.astype(np.float32)))
        if i[-4:] in MODERN or a<28 or a>330: print('left',i,round(a),b.get('name')); continue
        rings.append(q); r=np.random.default_rng(int(i)%2**32); house(H_,X_,Wl,b,q,int(i)%2**32,r.random()<.68); skip.append(b['osm']); n+=1
    for b,q in unmapped(): rings.append(q); two=int(b['osm'][-1]); F_=np.degrees(np.arctan2(*(q[3]-q[0])[::-1])); u=lambda a,d: q[0]+(q[1]-q[0])*a+(q[3]-q[0])*d; w_,d_=np.hypot(*(q[1]-q[0])),np.hypot(*(q[3]-q[0])); X_+=[dict(id=f"extra/est-{b['osm'][4:]}{k}",rect=[*np.round(u(*c),2).tolist(),round(l,2),round(e,2),round(float(F_)-90,2)]) for k,c,l,e in((0,(.5,.26),w_,d_*.5),(1,(.76 if two else .24,.74),w_*.46,d_*.5))]
    for h in H_.values():
        for u in h.get('also',[]): u['turn']=round((u['turn']+180)%360-180,2)
    print(n,'houses',len(Wl),'walls')
    D=dict(name='북촌',origin=dict(lat=M['origin']['lat'],lon=M['origin']['lon']),around=[[37.5826,126.9831,120],[37.5836,126.9844,110],[37.5812,126.9849,150],[37.5822,126.9861,130]],style='minga',soil=False,homes=True,village=dict(max=260,share=1.,thatch=0,lite=1),face=-90,gutters=gutters(core,rings),extra=X_,skip=skip,modern=['way/'+m for m in MOD],walls=Wl,halls=H_)
    save('북촌','bukchon',D)
MOD=[b['osm'].split('/')[1] for b in M['buildings'] if b['osm'][-4:] in('8489','8165','8386','9849','8520','3023','8497','8157','3040','3042','9336','3629','8192') and np.abs(np.array(b['ring'],float).reshape(-1,2).mean(0)*[1,-1]-O).max()<110]
if __name__=='__main__': [globals()[n]() for n in sys.argv[1:]]
