rg=np.random.default_rng(7)
def off_(l,u,d): a=np.array(l.interpolate(u).coords[0]); b=np.array(l.interpolate(min(u+1.,l.length)).coords[0]) if u<l.length-1 else a+(a-np.array(l.interpolate(u-1.).coords[0])); t=(b-a)/np.linalg.norm(b-a); return a+np.array([-t[1],t[0]])*d,float(np.degrees(np.arctan2(t[1],t[0])))
def many(id,mk,A,key='at',cut=4,r=None,**kw):
    A=sorted(A,key=lambda a:a[0]+a[1]); m=max(1,min(cut,len(A)//3))
    for k in range(m): g=A[len(A)*k//m:len(A)*(k+1)//m]; c=np.mean([a[:2] for a in g],0); P0(f'{id}-{k+1}','',mk,*c,r=r or 6.,args={key:[[round(float(a[0]-c[0]),2),round(float(a[1]-c[1]),2),*[v if isinstance(v,str) else round(float(v),2) for v in a[2:]]] for a in g],**kw})
# ---- the walk
u0=PL.project(Point(-448,-201)); u1=PL.project(Point(464,60)); n=5; bulge=(PL.project(Point(167.4,21)),PL.project(Point(219.2,34.2)))
cuts=[u0,(u0+bulge[0])*.34+u0*.0,(u0+bulge[0])*.67,bulge[0],bulge[1],u1]
for k,(a,b) in enumerate(zip(cuts[:-1],cuts[1:])):
    l=substring(PL,a,b); q=np.array([l.interpolate(u).coords[0] for u in np.linspace(0,l.length,max(3,int(l.length/9)))]); c=q.mean(0); st=k==3; P0(f'hb-walk-{k+1}','','shoresteps',*c,r=6.,args=dict(line=r2(q-c),top=DECK,n=4 if st else 2,rise=.17 if st else .2,deck=6. if st else 9.))
SP=np.array([190.,37.6]); ci=lambda r,n=40,c=SP:np.array([(c[0]+r*np.cos(a),c[1]+r*np.sin(a)) for a in np.linspace(0,2*np.pi,n+1)[:-1]]); s1=lambda q,c=SP:r2(np.asarray(q,float)-c)
apron=Polygon([(140,24),(166,30),(178,18),(202,19),(218,36),(212,52),(196,64),(186,84),(166,88),(152,76),(139,58)]).difference(BEACH.buffer(6.))
balls=[[*(ci(13.6,16)[i]-SP),DECK+.12,.42,.7,'granite'] for i in range(16)]
P0('hb-square','','terrace',*SP,r=6.,args=dict(paved=[[s1(np.array(big(apron).simplify(.3).exterior.coords)[:-1]),DECK+.06,'whitesett'],[s1(ci(18.6)),DECK+.09,'greypaver'],[s1(ci(16.2)),DECK+.11,'redpave'],[s1(ci(12.4)),DECK+.13,'greypaver'],[s1(ci(6.4,28)),DECK+.15,'darkgranite'],[s1(ci(4.6,24)),DECK+.17,'whitesett']],beds=[],drums=balls))
lamps,seats=[],[]
for u in np.arange(u0+8,u1-8,30.):
    if bulge[0]-4<u<bulge[1]+4: continue
    p,a=off_(PL,u,7.9); lamps.append((*p,DECK,a)); p,a=off_(PL,u+12,7.4); seats.append((*p,DECK,a))
many('hb-lamp','winglamps',lamps,cut=4,h=8.6); many('hb-seat','benches',seats,cut=4)
# ---- the coast road
WY={l['osm'][4:]:np.array(l['line']).reshape(-1,2)*[1,-1] for l in SS['paths']}
def road(id,l,half,lanes,cars,zeb,seed,walks=(2.4,2.4)):
    n=max(1,round(l.length/150))
    for i in range(n):
        a,b=l.length*i/n,l.length*(i+1)/n; us=np.linspace(a,b,int((b-a)/6)+1); Q_=np.array([l.interpolate(u).coords[0] for u in us]); t=np.gradient(Q_,axis=0); t/=np.linalg.norm(t,axis=1)[:,None]; nn=np.c_[-t[:,1],t[:,0]]; z=np.max([[G(*(p+m*o)) for p,m in zip(Q_,nn)] for o in(-half-2,-half/2,0,half/2,half+2)],0)+.06; c=Q_.mean(0)
        P0(f'{id}-{i+1}','','coastroad',*c,r=8.,args=dict(line=[[round(float(x-c[0]),2),round(float(y-c[1]),2),round(float(w),2)] for (x,y),w in zip(Q_,z)],half=half,lanes=lanes,kerbs=[[k,0.,round(b-a,1)] for k in(-1,1)],walks=walks,zebra=[round(u-a,1) for u in zeb if a+6<u<b-6],cars=cars,seed=seed+i))
main=[p for i in('627350922',) for p in WY[i]]; main=main if main[0][0]<main[-1][0] else main[::-1]; main=[p for p in main if p[0]>-449]
RW=LineString([(-449.,-60.3)]+[p for p in main if p[0]>-440]).simplify(.3); RM=LineString([RW.coords[-1],(23,55),(86,64),(143,73),(160,77)]).simplify(.2); RE=LineString([(168,82),(179,90),(240,151),(301,212)]) if '1495778540' not in WY else LineString([(170,83.5)]+[p for p in (WY['1495778540'] if WY['1495778540'][0][0]<WY['1495778540'][-1][0] else WY['1495778540'][::-1]) if np.abs(p).max()<446])
print('road',round(RW.length),RW.coords[0],RW.coords[-1],round(RM.length),round(RE.length),RE.coords[-1])
road('hb-road',RW,8.6,[[-5.3,'dash'],[-2.1,'dash'],[1.1,'yellow'],[1.34,'yellow'],[4.8,'dash']],15,[92.,212.,330.],5); road('hb-main',RM,11.6,[[-8.3,'dash'],[-5.0,'dash'],[-1.7,'yellow'],[-1.45,'yellow'],[1.8,'dash'],[5.1,'dash'],[8.4,'dash']],22,[14.,176.],15); road('hb-hill',RE,8.6,[[-4.9,'dash'],[-1.6,'yellow'],[-1.35,'yellow'],[1.8,'dash'],[5.1,'dash']],8,[10.],25)
# ---- pine belt, gardens
AR={a['osm']:Polygon(np.array(a['ring']).reshape(-1,2)*[1,-1]).buffer(0) for a in SS['areas']}; ways=unary_union([LineString(WY[k]).buffer(2.) for k in WY if len(WY[k])>1 and k not in('474963879',)]); PLANT=[]; taken=[]
def fill(P,gap,n,leaf,lo,hi,seed):
    r=np.random.default_rng(seed); x0,y0,x1,y1=P.bounds; got=0
    for _ in range(n*30):
        if got>=n: break
        p=(r.uniform(x0,x1),r.uniform(y0,y1))
        if P.contains(Point(p)) and all((p[0]-a[0])**2+(p[1]-a[1])**2>gap*gap for a in taken): taken.append(p); PLANT.append([round(p[0],1),round(p[1],1),leaf,round(r.uniform(lo,hi),2)]); got+=1
    return got
PINE=[]
def wood(P,gap,n,lo,hi,seed):
    r=np.random.default_rng(seed); x0,y0,x1,y1=P.bounds; got=0
    for _ in range(n*40):
        if got>=n: break
        p=(r.uniform(x0,x1),r.uniform(y0,y1))
        if P.contains(Point(p)) and all((p[0]-a[0])**2+(p[1]-a[1])**2>gap*gap for a in taken): taken.append(p); PINE.append((*p,G(*p)-.1,r.uniform(0,360),r.uniform(lo,hi))); got+=1
    return got
belt=unary_union([AR['way/471691015'].buffer(1),*[AR[f'way/15654201{k}'].buffer(1.5) for k in(27,28,29,30)]]).difference(ways); print('belt',round(belt.area),wood(belt.intersection(Box(-446,-446,446,446)),4.9,330,9.5,13.5,3)); [EMPTY.append(r2(np.array(q.buffer(3).simplify(1.).exterior.coords)[:-1])) for q in getattr(belt,'geoms',[belt]) if q.area>60]
strip=Polygon([(-120,-20),(-60,-4),(-12,8),(20,18),(20,30),(-36,16),(-120,-7)]).difference(ways); print('strip',wood(strip,5.,26,7.5,10.5,4))
aq=AR['way/593443367']; keep=unary_union([Polygon(out_('382463596')).buffer(5),Point(65,32).buffer(16),Polygon([(82,16),(98,20),(96,34),(80,32)])]); lawnA=aq.difference(keep)
C2=np.array([72.,26.]); s2=lambda q:r2(np.asarray(q,float)-C2); ln=lambda pts:np.array(Polygon(pts).buffer(-1.5).buffer(1.5).simplify(.2).exterior.coords)[:-1]; zA=round(G(*C2)+.02,2)
def bedz(q): return round(max(G(*p) for p in q)+.02,2)
GAR=[ln([(23,38),(26,16),(31,1.5),(45,3.5),(44,14),(47,22),(45,34),(48,44)]),ln([(52,46),(80,46),(84,38),(98,38),(120,42),(122,53),(90,48)]),ln([(100,36),(99,22),(112,18),(130,23),(127,36)]),ln([(56,1.8),(80,8),(92,9),(94,15),(82,14),(68,3.8)])]
pav=big(aq.difference(unary_union([Polygon(g).buffer(.4) for g in GAR])).buffer(0)); P0('hb-garden','','terrace',*C2,r=8.,args=dict(paved=[[s2(np.array(Polygon(big(aq.buffer(1.5)).exterior).simplify(.3).exterior.coords)[:-1]),round(max(G(*p) for p in aq.exterior.coords)+.03,2),'tanstone']],beds=[[s2(g),round(max(bedz(g),max(G(*p) for p in aq.exterior.coords))+.05,2),.40,.35] for g in GAR]))
for k,g in enumerate(GAR): wood(Polygon(g).buffer(-1.2),4.6,(12,14,12,5)[k],6.,8.5,40+k)
lawn=AR['way/1466475742']; print('lawn trees',fill(unary_union([AR['way/1466475743'],AR['way/1466475745']]).difference(ways),4.4,8,'broadleaved',.5,.7,11),wood(unary_union([AR['way/1466475743'],AR['way/1466475745']]).difference(ways),4.6,26,8.,11.,14),fill(lawn.buffer(-2).difference(Polygon([(222,56),(262,58),(270,74),(230,74)])),5.5,10,'broadleaved',.5,.7,12))
hedge=unary_union([AR[f'way/146647574{k}'] for k in(6,7,9)]+[AR['way/1466475750'],AR['way/1466475751'],AR['way/1466475753']]).buffer(1.); print('hotel garden',fill(hedge,4.2,54,'broadleaved',.5,.72,13))
u_=[off_(PL,u,11.8)[0] for u in np.arange(PL.project(Point(224,36)),PL.length-4,6.2)]; [PLANT.append([round(float(p[0]),1),round(float(p[1]),1),'broadleaved',round(float(rg.uniform(.42,.6)),2)]) for p in u_]
PG=sorted(PINE,key=lambda a:a[0]); m=max(1,round(len(PG)/42))
for k in range(m):
    g=PG[len(PG)*k//m:len(PG)*(k+1)//m]; c=np.mean([a[:2] for a in g],0); P0(f'hb-pines-{k+1}','','pinegrove',*c,r=round(float(np.clip(max(np.hypot(a[0]-c[0],a[1]-c[1]) for a in g)*.5,8,18)),1),args=dict(at=[[round(a[0]-c[0],2),round(a[1]-c[1],2),*[round(float(v),2) for v in a[2:]]] for a in g],seed=3))
print('pines',len(PINE),m)
for l,h_ in((RW,8.6),(RM,11.6),(RE,8.6)):   # trees along both kerbs, none where a side street or a crossing comes in
    for u in np.arange(9,l.length-6,10.5):
        for sd in(-1,1):
            p,_=off_(l,u,sd*(h_+1.25))
            if any(LineString(WY[k]).distance(Point(*p))<5.5 for k in WY if len(WY[k])>1 and 'way/'+k not in SKIP) or max(abs(p))>445: continue
            PLANT.append([round(float(p[0]),1),round(float(p[1]),1),'broadleaved',round(float(rg.uniform(.5,.68)),2)])
PK=[]   # cars that stand on the mapped car park beside the square
EMPTY+=[r2(np.array(big(PL.buffer(11.5,cap_style=2)).simplify(.5).exterior.coords)[:-1]),r2(np.array(big(apron.buffer(2)).simplify(.5).exterior.coords)[:-1]),*[r2(np.array(l.buffer(h+3.,cap_style=2).simplify(.5).exterior.coords)[:-1]) for l,h in((RW,8.6),(RM,11.6),(RE,8.6))]]
strip_=[off_(PL,u,4.)[0] for u in np.linspace(0,PL.project(Point(166,21)),30)]; road_=[(-449,-72),(-318,-74),(-250,-34),(-170,-8),(-100,10),(-29,31),(22,42),(130,57)]; EMPTY.append(r2(strip_+road_[::-1])); EMPTY.append(r2([(206,40),(446,63),(446,86),(392,84),(300,66),(290,84),(228,80),(204,66)]))
# ---- white water, and what stands on the sand while bathing is open
u0,u1=ULD(112),F_.project(Point(813.9,-50.5)); cq=np.array([F_.interpolate(u).coords[0] for u in np.arange(u0,u1,6.)]); nq=np.gradient(cq,axis=0); nq/=np.linalg.norm(nq,axis=1)[:,None]; nq=np.c_[nq[:,1],-nq[:,0]]; L_=lambda u:round(float(ULD(u)-u0),1)
c=cq.mean(0); P0('hb-surf-belt','','surfbelt',*c,r=6.,beyond=2600,args=dict(line=r2(cq-nq*1.2-c),far=30.,ends=[14.,30.],step=4.,seed=5,beds=[[L_(168),L_(262),.95]],lobes=[[L_(u),l,a,w,k] for u,l,a,w,k in((1225,142,13,36,1.),(1122,136,16,38,.95),(1318,66,24,16,.8),(1392,130,12,36,1.),(982,156,17,27,.95),(803,92,26,20,.85),(880,70,30,26,.55),(690,90,22,17,.7),(600,74,26,13,.6),(470,110,20,11,.5),(352,90,17,8,.34))]))
for k,(a,b) in enumerate(((0,len(cq)//2+1),(len(cq)//2,len(cq)))): q,m=cq[a:b],nq[a:b]; c=q.mean(0); P0(f'hb-surf-{k+1}','','swash',*c,r=6.,beyond=2600,args=dict(lines=[dict(p=r2(q+m*.5-c),w=1.6,z=.16,bow=1.1)] if k else [dict(p=r2(q[:len(q)//2]+m[:len(q)//2]*.4-c),w=.6,z=.15,bow=1.,len=34.,gap=13.),dict(p=r2(q[len(q)//2:]+m[len(q)//2:]*.5-c),w=1.3,z=.16,bow=1.1)],seed=3+k))
fields=[]; tone=['violet','sky','navy','navy','rose','sky','navy','violet','rose','rose','sky','rose']; zz=lambda p:round(sand(SEA.distance(Point(*p)))+.03,2); shades,booths,huts=[],[],[]; k=0
for u in np.arange(PL.project(Point(-418,-186)),PL.length-46,62.):
    p,a=off_(PL,u,-31.); p2,_=off_(PL,u+46.,-31.); t=(p2-p)/np.linalg.norm(p2-p); nn=np.array([t[1],-t[0]]); nu=int(46/2.55); nv=9; a_,b_=t*2.55,nn*3.05
    while nv>4 and (SEA.distance(Point(*(p+b_*nv)))<17 or SEA.distance(Point(*(p2+b_*nv)))<17): nv-=1
    q=[p,p+a_*(nu-1),p+b_*(nv-1),p+a_*(nu-1)+b_*(nv-1)]; fields.append((p,dict(o=p,u=r2([a_])[0],v=r2([b_])[0],n=[nu,nv],k=tone[k%12],z=[zz(v) for v in q]))); k+=1
    for i in range(10): v=p+t*(i%5)*7.+t*rg.uniform(4,8)-nn*(7.+(i//5)*5.+rg.uniform(-1,1)); shades.append((*v,zz(v),tone[(k-1)%12]))
    v=p-nn*17.+t*6; booths.append((*v,zz(v),math.degrees(math.atan2(t[1],t[0]))))
    if k%2: v=p+t*54.+nn*(3.05*nv+1.); huts.append((*v,zz(v),math.degrees(math.atan2(t[1],t[0]))))
for j in range(3):
    g=fields[len(fields)*j//3:len(fields)*(j+1)//3]; c=np.mean([f[0] for f in g],0); lo,hi=g[0][0][0]-6,g[-1][0][0]+58; m_=lambda A:[[round(float(a[0]-c[0]),2),round(float(a[1]-c[1]),2),*[v if isinstance(v,str) else round(float(v),2) for v in a[2:]]] for a in A if lo<=a[0]<hi]
    P0(f'hb-summer-{j+1}','','bathingsand',*c,r=6.,args=dict(fields=[dict(f,o=r2([f['o']-c])[0]) for _,f in g],shades=m_(shades),booths=m_(booths),huts=m_(huts),seed=4+j))
print('parasols',sum(f['n'][0]*f['n'][1] for _,f in fields),len(shades),'booths',len(booths))
