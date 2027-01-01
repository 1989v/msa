# ---- the old railway beside the yard: tracks, platform, trams, the shed and the house of the former station
OS=json.load(open(H_+'/osm.json')); TR={'main':[p for p in OS['l']['129778664']['q'] if p[1]>-446],'siding':OS['l']['154253041']['q'],'yard':OS['l']['1302627165']['q'],'pass':OS['l']['1442940389']['q']}
def dens(q,st=6.): l=LineString(q); return np.array([l.interpolate(u).coords[0] for u in np.linspace(0,l.length,max(3,int(l.length/st)+1))])
RZ={}
for n,q in TR.items():
    Q=dens(q); z=np.array([max(G(x,y),G(x+1.7,y-1),G(x-1.7,y+1)) for x,y in Q]); k=5; z=np.convolve(np.pad(z,k,mode='edge'),np.ones(2*k+1)/(2*k+1),'valid')+.28; RZ[n]=(Q,z); parts=max(1,round(len(Q)/36))
    for i in range(parts): a,b=(len(Q)-1)*i//parts,(len(Q)-1)*(i+1)//parts+1; c=Q[a:b].mean(0); P0(f'sj-track-{n}-{i+1}','','railtrack',*c,r=5.,args=dict(line=[[round(float(x-c[0]),2),round(float(y-c[1]),2),round(float(w),2)] for (x,y),w in zip(Q[a:b],z[a:b])]))
zr=lambda n,p:float(RZ[n][1][np.argmin(np.hypot(*(RZ[n][0]-p).T))]); hd=lambda n,p:(lambda l:off_(l,min(l.project(Point(*p)),l.length-2),0)[1])(LineString(RZ[n][0]))
sets=[((-111.6,259.),'pass',2,'skycloth','yellow'),((-252.,33.),'main',2,'cleanwhite','postgreen')]; c=np.array([-111.6,259.])
for i,(p,n,k,u,l) in enumerate(sets): p=np.array(LineString(RZ[n][0]).interpolate(LineString(RZ[n][0]).project(Point(*p))).coords[0]); P0(f'sj-tram-{i+1}','해변열차' if i==0 else '','beachtrams',*p,r=8.,args=dict(sets=[[0,0,round(zr(n,p),2),round(hd(n,p),1),k,u,l]]))
PF=ccw(OS['l']['1442940388']['q'] if '1442940388' in OS['l'] else [(-185,152),(-179,148),(-77,335),(-82,338)]); c=PF.mean(0); zp=max(G(*p) for p in PF)
u=(np.array([-77,335.])-[-179,148]); u/=np.linalg.norm(u); nn=np.array([-u[1],u[0]]); A=np.array([-182.,150.]); ln=213.; secs=8
for k in range(4):
    a,b=A+u*ln*k/4,A+u*ln*(k+1)/4; q=[a-nn*3.3,b-nn*3.3,b+nn*3.3,a+nn*3.3]; z=max(G(*p) for p in q)+.55; s=[a-nn*.5,b-nn*.5,b+nn*.3,a+nn*.3]; c=np.mean(q,0); P0(f'sj-platform-{k+1}','','harbourquay',*c,r=5.,args=dict(rings=[[r2(ccw(q)-c),round(z,2),[0]*4],[r2(ccw(s)-c),round(z+.02,2),[0]*4]],top='concrete' if k%2 else 'concrete'))
f0=np.array([-117.,246.]); f1=np.array([-88.,300.]); c=(f0+f1)/2; P0('sj-shelter','','meshshelter',*c,r=5.,args=dict(line=[[round(float(p[0]-c[0]),2),round(float(p[1]-c[1]),2),round(G(*p)+.1,2)] for p in (np.array([-113.5,240.]),np.array([-104.,257.5]),np.array([-94.,275.5]))],w=5.))
P0('sj-shed','옛 송정역 대합실','stationshed',-77.,294.,z=G(-77,294)+.05,turn=61.,r=8.)
q=ccw(BL['154253036']) if '154253036' in BL else ccw([(-49,360),(-41,356),(-61,317),(-69,321)]); c=q.mean(0); P0('sj-station','옛 송정역','stationhouse',*c,z=min(G(*p) for p in q),r=14.,args=dict(q=r2(np.array(Polygon(q).minimum_rotated_rectangle.exterior.coords)[:-1]-c))); SKIP.append('way/154253036')
for l in RZ.values(): EMPTY.append(r2(np.array(LineString(l[0]).buffer(4.,cap_style=2).simplify(.6).exterior.coords)[:-1]))
EMPTY.append(r2([(-190,150),(-172,140),(-95,262),(-60,300),(-66,312),(-80,345),(-95,330)]))
# green belt between the tracks and the street behind them
HG=[]
def belt(l,lo,hi,d0,d1,gap,w,seed):
    r=np.random.default_rng(seed)
    for u in np.arange(lo,hi,gap):
        p,_=off_(l,u,r.uniform(d0,d1)); k=r.uniform(*w)
        if max(abs(p))<446 and r.random()<.93: HG.append((*p,G(*p)-.1,r.uniform(0,360),k,k*r.uniform(1.05,1.5)))
ML=LineString(RZ['main'][0]); belt(ML,10,ML.length-20,-9.8,-7.2,2.9,(2.9,4.6),5); belt(ML,ML.project(Point(-225,79)),ML.length-10,6.6,8.6,3.4,(2.4,3.8),6)
PFB=Polygon(PF).buffer(13); HG=[a for a in HG if not PFB.contains(Point(a[0],a[1]))]
many('sj-hedge','undergrowth',HG,cut=9); print('hedge',len(HG))
