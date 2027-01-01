# ---- the towers of the east end and their gardens, taken over from the neighbouring place
LCT=json.load(open('regions/haeundae.json')); lim=451.
for w in LCT['works']:
    if re.match(r'hd-(row|sand|far|palais|surf)',w['id']): continue
    w=copy.deepcopy(w); at=w['at']=[round(w['at'][0]+DX,2),round(w['at'][1]+DY,2)]; w['z']=round(w['z']+ZL-Z0,2); w['id']='e-'+w['id']; w['beyond']=1500; a=w.get('args',{})
    if 'at' in a: a['at']=[p for p in a['at'] if p[0]+at[0]>lim]
    if 'at' in a and not a['at']: continue
    if w['id']=='e-hd-walk-1': pass
    works.append(w)
# ---- the pine garden between the walk and the two glass blocks
rg9=np.random.default_rng(31); GX=[(round(x+rg9.uniform(-1.6,1.6)-560,2),round(y+rg9.uniform(-1.1,1.1)-80.5,2)) for j,y in enumerate((76.5,80.5,84.5)) for x in np.arange(506+2.6*(j%2),646,5.2) if not 574<x<584]
P0('hb-palais-pines','','shorepines',560.,80.5,r=30.,beyond=1500,args=dict(at=[[x,y,3.75,round(rg9.uniform(0,360)),round(rg9.uniform(5.2,7.6),2),0.] for x,y in GX]))
P0('hb-palais-beds','','terrace',560.,80.5,r=30.,beyond=1500,args=dict(paved=[],beds=[[[[-56,-6],[14,-6],[14,6],[-56,6]],3.86,.35,.35],[[[24,-6],[88,-6],[88,6],[24,6]],3.86,.35,.35]]))
# ---- sand past both edges of the square
def sands(id,st,nx):
    # sections join the same share of the way along the water and along the walk, so that they never cross
    f0=F_.project(Point(-523,-364)); f1=F_.project(Point(813.9,-50.5)); b0=B_.project(Point(-528,-280)); b1=B_.length-6; m=max(2,int(B_.length/st)); sec=[]
    for j,u in enumerate(np.linspace(0,1,m)):
        v_=mix(2.2,4.8,float(np.clip((u-.22)/.16,0,1))); v_*=1+.38*math.sin(j*.37)+.2*math.sin(j*.91+1); a=np.array(F_.interpolate(f0+(f1-f0)*u).coords[0]); p=np.array(B_.interpolate(b0+(b1-b0)*u).coords[0]); L=np.linalg.norm(p-a); n=(p-a)/L; r=[]
        for t in sorted((-9.,-.8,v_,7.,15.,24.,36.,52.,.62*L if L>90 else 58.,.8*L if L>90 else 64.,L-15,L-10,L-6,L-3,L-.3)): t=max(min(t,L-.3),-9.); q=a+n*t; g_=G(*q)+.07 if t>8 and max(abs(q))<R_-1 else -9; r.append((*q,-.7 if t<-5 else .03 if t<0 else max(sand(t)+.04,min(g_,DECK-.1))))
        r.append((*(p+n*1.6),r[-1][2])); sec.append(r)
    sec=np.array(sec); m=max(1,round(len(sec)/nx))
    for k in range(m): S_=sec[len(sec)*k//m:min(len(sec),len(sec)*(k+1)//m+1)]; c=S_[:,:,:2].reshape(-1,2).mean(0); P0(f'{id}-{k+1}','','widesand',*c,r=6.,beyond=2600,args=dict(wet=2,rows=[[[round(float(x-c[0]),1),round(float(y-c[1]),1),round(float(z),2)] for x,y,z in r] for r in S_]))
sands('hb-sand',6.,60)
pond=lambda P:r2(np.array(big(P.simplify(3.)).exterior.coords)[:-1])
LAY=[[r2([(438,40),(1000,30),(1010,345),(438,345)]),3.3,25.],[pond(BEACH.buffer(6.).intersection(Box(436,-200,1000,200))),.2,45.],[pond(BEACH.buffer(6.).intersection(Box(-700,-450,-436,-100))),.2,45.],[pond(was.buffer(8.).difference(BEACH.buffer(4.)).intersection(Box(440,-200,1000,200))),-1.2,14.],[r2([(-1860,-900),(-452,-900),(-452,200),(-900,240),(-1860,220)]),99.,1.]]
C3=np.array([675.,190.]); s3=lambda q:r2(np.asarray(q,float)-C3); el=np.array([p for p in back if 444<p[0]<900]); el=el[np.argsort(el[:,0])]
P0('hb-east-ground','','terrace',*C3,r=6.,beyond=2600,args=dict(paved=[[s3(np.r_[[(446,62)],el+[0,1.],[(905,345),(446,345)]]),DECK-.02,'greypaver']],beds=[[s3([(452,70),(596,68),(596,84),(452,88)]),DECK+.05,.40,.35]]))
# ---- lower blocks between the towers of the east end
low_=[]
for i,q in BE.items():
    P=Polygon(ccw(q)).buffer(0); c=np.array(P.centroid.coords[0])
    if i in DONE or i in PALA or 'way/'+i in LCT['skip'] or c[0]<456 or c[1]>345 or P.area<40 or c[0]>1190: continue
    h=EI[i].get('height') or (EI[i].get('levels') or 3)*3.1+2
    if any(Polygon(ccw(BE[k] if k in BE else BL[k])).buffer(14).contains(Point(*c)) for k in PALA): continue
    low_.append((c,dict(q=np.array(big(P.simplify(.6)).exterior.coords)[:-1],z=0.,h=float(h),m='facade_apt' if h>30 else ('facade_house','facade_shop','facade_brick','facade_office')[int(c[0]+c[1])%4])))
def group(id,A,mk='bayblocks',key='blocks',r=200.):
    c=np.mean([a[0] for a in A],0); P0(id,'',mk,*c,r=r,beyond=3200,args={key:[dict(d,q=r2(d['q']-c),z=round(float(d['z']),1)) for _,d in A]})
for a in low_: a[1]['z']=max(3.6,min(float(hz.raw(*[np.array([v]) for v in a[0]])[0]),12.) if a[0][1]>118 else 3.6)
group('hb-east-low',low_); print('low east',len(low_))
# ---- across the bay to the west
import cam; BB=cam.load(); fo=lambda i:np.array(big(Polygon(ccw(BB[i][0])).buffer(0).simplify(.5)).exterior.coords)[:-1]; ce=lambda i:np.array(Polygon(fo(i)).centroid.coords[0]); LK={}
Z_=[('469893059',300,4.2),('469893060',268,3.8),('469893061',284,4.)]; c=np.mean([ce(i) for i,_,_ in Z_],0); P0('hb-zenith','','crosstowers',*c,r=300.,beyond=3200,args=dict(towers=[dict(q=r2(fo(i)-c),h=h,z=z,d=14.,step=22.) for i,h,z in Z_]))
for i in('469949675','469949676','469949674'): LK[i]=dict(m='facade_white',cap='zincsteel')
LK.update({'469949679':dict(m='facade_blue',cap='zincsteel'),'469949685':dict(m='facade_white',cap='wallwhite'),'469949686':dict(m='facade_white',cap='wallwhite'),'469949690':dict(m='facade_tan',bar='honeypanel',cap='honeypanel',hat='honeypanel'),'469945006':dict(m='facade_office',cap='slatepaint',hat='slatepaint'),'469945007':dict(m='facade_office',cap='slatepaint',hat='slatepaint'),
 '780727747':dict(m='facade_blue',cap='zincsteel',hat='slatepaint'),'780727748':dict(m='facade_blue',cap='zincsteel',hat='slatepaint'),'780727749':dict(m='facade_blue',cap='zincsteel',hat='slatepaint'),'469667315':dict(m='facade_blue',fin=26.),'469667321':dict(m='facade_blue',fin=24.),'469667323':dict(m='facade_blue',fin=22.),'469893055':dict(m='facade_blue'),'268545697':dict(m='facade_blue',band='wallwhite',every=1),'471690241':dict(m='facade_white'),'471690242':dict(m='facade_white')})
for i in('471690229','471690230','471690246','471690247','471690248','471690249','627158976','627158975'): LK[i]=dict(m='facade_white',cap='wallwhite')
W_=[]; Zs={i for i,_,_ in Z_}; ISL=Polygon([(-640,-300),(-500,-420),(-560,-560),(-700,-840),(-900,-840),(-960,-640),(-820,-420)])
for i,(q,h) in BB.items():
    P=Polygon(ccw(q)).buffer(0) if len(q)>3 else None
    if P is None or P.is_empty or i in Zs or i in DONE or i in BE and i not in LK or i in PALA or i=='382463595' or P.area<90: continue
    c=np.array(P.centroid.coords[0])
    if max(abs(c))<462 or ISL.contains(Point(*c)) or c[0]>1150 and h<60: continue
    W_.append((c,dict(q=np.array(big(P.simplify(.7)).exterior.coords)[:-1],z=max(cam.ground(c),3.),h=float(h),t=round(float(rg.uniform(.2,.8)),2),**LK.get(i,dict(m='facade_apt' if h>45 else ('facade_shop','facade_office','facade_house')[len(W_)%3])))))
# blocks nobody has mapped with a height between the towers of the west: sizes are made up, places keep clear of everything known
edge=lambda c:float(land.edge_z(hz,R_,np.array([float(c[0])]),np.array([float(c[1])]))[0])+Z0
land_=Polygon([(-1700,-330),(-1240,-330),(-1180,-170),(-1000,-150),(-930,-215),(-700,-200),(-640,-70),(-470,-40),(-470,190),(-900,230),(-1700,210)]); wt=__import__('land'); r5=np.random.default_rng(12); full=unary_union([Polygon(ccw(d['q'])).buffer(9) for _,d in W_]); n5=0
for _ in range(2600):
    c=np.array([r5.uniform(-1700,-470),r5.uniform(-330,230)]); w,d=r5.uniform(16,34),r5.uniform(12,20); a=np.radians(18 if c[0]<-900 else 8)+(np.pi/2 if r5.random()<.4 else 0); u=np.array([np.cos(a),np.sin(a)]); v=np.array([-u[1],u[0]]); q=np.array([c+u*x*w/2+v*y*d/2 for x,y in((-1,-1),(1,-1),(1,1),(-1,1))]); P=Polygon(q)
    if not land_.contains(P) or full.intersects(P) or float(hz.raw(*[np.array([t]) for t in c])[0])<1.5: continue
    full=full.union(P.buffer(9)); W_.append((c,dict(q=q,z=max(cam.ground(c),3.),h=float(r5.choice([9.,12.,16.,20.,26.],p=[.2,.3,.25,.15,.1])),t=round(float(r5.uniform(.2,.8)),2),m=('facade_shop','facade_office','facade_brick','facade_shop')[int(r5.integers(4))]))); n5+=1
print('west infill',n5)
for n,sel in(('w1',lambda c:c[0]<-1150 and c[1]<330),('w2',lambda c:-1150<=c[0]<-440 and c[1]<330),('n1',lambda c:c[1]>=330 and c[0]<-100),('n2',lambda c:c[1]>=330 and -100<=c[0]<560),('e1',lambda c:c[0]>=440 and not(c[1]>=330 and c[0]<560))):
    g=[a for a in W_ if sel(a[0])]; print('far',n,len(g)); g and group('hb-far-'+n,g,r=300.)
q=fo('382463595'); c=q.mean(0); P0('hb-point-hotel','','hotelblocks',*c,z=0.,r=34.,args=dict(blocks=[dict(q=r2(q-c),z=6.,up=8.4,n=7,fh=3.25,all=['grid','wallwhite','smokeglass'],low=['longband','wallwhite','aquaglass'],face=10.,add=[[-1.,6.,31.8,11.,34.,3.2,9.,'wallwhite'],[2.,2.,31.8,1.2,22.,6.4,9.,'winepaint'],[0.,0.,30.7,24.,94.,.7,9.,'winepaint']])],seed=3))
# the wooded point: dark pines down to a rim of rocks
isl=big(ISL.intersection(Polygon([(-1000,-300),(-590,-300),(-575,-420),(-640,-900),(-1000,-900)]))); r6=np.random.default_rng(4); pn=[]
for _ in range(9000):
    c=(r6.uniform(-960,-560),r6.uniform(-840,-300))
    if len(pn)<300 and isl.contains(Point(c)) and float(hz.raw(np.array([c[0]]),np.array([c[1]]))[0])>3. and all((c[0]-a[0])**2+(c[1]-a[1])**2>120 for a in pn): pn.append((*c,edge(c)-.5,r6.uniform(0,360),r6.uniform(11,16),0))
CO=np.array(next(l['line'] for l in ex['lines'] if l['osm']=='way/304788472')).reshape(-1,2); CO=CO[np.argmin(np.hypot(*(CO-[-500,-376]).T)):0:-1] if 0 else CO
i0=int(np.argmin(np.hypot(*(CO-[-508,-379]).T))); i1=int(np.argmin(np.hypot(*(CO-[-800,-815]).T))); cl=LineString(CO[min(i0,i1):max(i0,i1)+1]); rk=[]; print('rocky shore',round(cl.length))
for u in np.arange(0,cl.length,2.6):
    p,_=off_(cl,u,0.); q,_=off_(cl,u,1.); n=q-p; n=n if ISL.buffer(-15).distance(Point(*(p+n*6)))<ISL.buffer(-15).distance(Point(*(p-n*6))) else -n
    for d,lo,hi in((-3.,1.2,2.8),(1.5,2.4,5.2),(6.5,3.,6.5)):
        if r6.random()<(.45,.95,.8)[(-3.,1.5,6.5).index(d)]: v=p+n*(d+r6.uniform(-2,2)); s_=r6.uniform(lo,hi)*(.75 if d<0 else 1); rk.append((*v,(-.1 if d<0 else .5 if d<3 else 2.)*1.,s_,.3))
import rocks156; r9=np.random.default_rng(12); inl_=lambda x,y:F_.distance(Point(x,y))*(1 if BEACH.contains(Point(x,y)) else -1); dry=lambda x,y:float(np.interp(inl_(x,y),[-9,-.8,2.2,7],[-.7,.03,.38,.9])); BO=[(x,y,-.06 if sea else max(dry(x,y)-.06,-.05),w,w*r9.uniform(.66,.92),h,rocks156.yaw-90+r9.uniform(-14,14),t,sea) for x,y,w,h,t,sea,_ in rocks156.ST]   # boulders at the west end of the sand, one by one from photograph 156
for u,d,w,h in((166,1.5,1.1,.5),(160,3.4,1.6,.8),(154,1.2,.8,.3),(149,4.2,2.,.9),(141,2.,1.3,.5),(134,4.,1.7,.7),(170,5.5,1.2,.35),(163,7.5,1.5,.4)): p=F_.interpolate(ULD(u)).coords[0]; q=F_.interpolate(ULD(u)+.5).coords[0]; n=np.array([q[1]-p[1],p[0]-q[0]])/.5; BO.append((p[0]+n[0]*d,p[1]+n[1]*d,-.06,w,w*.8,h,r9.uniform(0,180),.25,1))
c=np.mean([b[:2] for b in BO],0); P0('hb-tide-stones','','tidestones',*c,r=14.,beyond=1500,args=dict(stones=[[round(float(v),2) for v in(b[0]-c[0],b[1]-c[1],*b[2:])] for b in BO],seed=9))
many('hb-reef','rockarmour',rk,cut=3,mats=['reefrock','searock','reefrock']); print('rocks',len(rk))
WP=Polygon(fo('382463595')); c=np.array(WP.centroid.coords[0]); P0('hb-point-ground','','terrace',*c,r=6.,beyond=1500,args=dict(paved=[[r2(np.array(WP.buffer(17,join_style=2).simplify(1.).exterior.coords)[:-1]-c),5.95,'greypaver']],beds=[[r2(np.array(Box(-538,-385,-527,-300).difference(WP.buffer(4)).simplify(.5).exterior.coords)[:-1]-c),6.02,.40,.35]]))
LAY.append([r2(np.array(WP.buffer(30).simplify(3.).exterior.coords)[:-1]),4.6,45.])
# white houses that climb the hill beyond the east end
cv=land.Cover(SID,o['lat'],o['lon']); hill=Polygon([(960,-60),(1010,300),(1120,560),(1500,640),(1900,420),(2000,0),(1700,-260),(1250,-180)]); r7=np.random.default_rng(8); hh=[]; full=unary_union([Polygon(ccw(np.asarray(d['q']))).buffer(8) for c,d in W_+low_ if c[0]>900])
for _ in range(16000):
    c=(r7.uniform(950,2000),r7.uniform(-260,640))
    if len(hh)<900 and hill.contains(Point(c)) and float(cv.at('built',np.array([c[0]]),np.array([c[1]]))[0])>.45 and all((c[0]-a[0])**2+(c[1]-a[1])**2>250 for a in hh) and not full.contains(Point(c)): e_=[edge((c[0]+u,c[1]+v)) for u,v in((0,0),(9,0),(0,9))]; hh.append((*c,min(e_)-.5,math.degrees(math.atan2(e_[2]-e_[0],e_[1]-e_[0]))+90+r7.normal(0,9),int(r7.choice(5,p=[.34,.22,.26,.14,.04])),r7.uniform(.95,1.45))) if e_[0]>2.5 else None
print('hill houses',len(hh)); c=np.mean([a[:2] for a in hh],0); P0('hb-hill','','hillhouses',*c,r=6.,beyond=3200,args=dict(at=[[round(a[0]-c[0],1),round(a[1]-c[1],1),round(a[2],1),round(a[3]),a[4],round(a[5],2)] for a in hh])); LAY.append([pond(hill),99.,1.])
print('point pines',len(pn)); many('hb-point-pine','shorepines',pn,cut=3)
P0('hb-point-light','','harbourlights',-795.,-812.,r=5.,beyond=1500,args=dict(at=[[0,0,3.,9.,'wallwhite']]))
VIEW=[470.,-250.,120.,-130.,-30.,20.]; FL=[[LAY[0][0],3.3-Z0,20.],[pond(BEACH.buffer(6.).intersection(Box(436,-200,930,200))),.2-Z0,20.],[pond(BEACH.buffer(6.).intersection(Box(-700,-450,-436,-100))),.2-Z0,20.]]
FL=[[q,round(z,2),w] for q,z,w in FL]; SITE=dict(floors=FL,dist=1000,tuck=True,pine=.93,lay=LAY,plant=PLANT)
