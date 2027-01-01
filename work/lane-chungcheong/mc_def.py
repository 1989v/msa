def manch():
    from scipy.ndimage import gaussian_filter1d
    import land
    S_='tour-2519536'; LA,LO=36.979704,128.33907; d=json.load(open(f'../../public/dioramas/tours/{S_}.json')); way={p['osm'][4:]:np.array(p['line'],float).reshape(-1,2)*[1,-1] for p in d['paths']}; dem=land.Relief(LA,LO,450,hill=True); h0=lambda x,y:float(dem.at(x,y)); rl=lambda q:[[round(float(v),2) for v in p] for p in q]; TW=np.array([44.6,81.7]); ZT=h0(*TW)
    works=[]; W_=lambda id,name,make,at_,z,turn=-90,far={},**a:works.append(dict(far,id='mc-'+id,name=name,make=make,at=[round(float(v),2) for v in at_],turn=turn,z=round(float(z),2),args=a,clear=False))
    def even(q,step): q=np.asarray(q,float); l=np.r_[0,np.cumsum(np.linalg.norm(np.diff(q,axis=0),axis=1))]; u=np.linspace(0,l[-1],max(2,int(round(l[-1]/step))+1)); return np.c_[np.interp(u,l,q[:,0]),np.interp(u,l,q[:,1])]
    near=lambda x,y:ZT if np.hypot(*(np.array([x,y])-TW))<17 else h0(x,y)
    # 데크길: 땅보다 조금 위로, 꺾인 곳도 계단 없이 고르게
    for i,k in enumerate(('1208474993','1208474994','1208475000')):
        q=way[k].copy()
        if i==0: q[np.hypot(*(q-[36,68]).T).argmin()]=[36,66]
        q=even(q,2.); g=np.array([near(*p) for p in q]); z=gaussian_filter1d(g,2.5,mode='nearest'); z=np.maximum(z,g)+.35; z=gaussian_filter1d(z,1.,mode='nearest'); a=q.mean(0); b=near(*a); W_(f'walk{i}','','timberwalk',a,b,far=dict(r=30),path=rl(np.c_[q-a,z-b]),feet=[round(float(v-b),2) for v in g],w=2.2)
    # 잔도: 지도 선을 물가 벼랑 밑까지 내린 뒤 높이를 고르게 한다
    q=even(way['902519789'],3.)[::-1]; q=q[np.abs(q).max(1)<440]; X=np.arange(-450,451,10.); Zs=np.array([[h0(x,y) for y in X] for x in X]); from scipy.ndimage import gaussian_filter,map_coordinates
    Zs=gaussian_filter(Zs,1.0); f=lambda p:float(map_coordinates(Zs,[[(p[0]+450)/10],[(p[1]+450)/10]],order=1)[0]); p_=[]
    for p in q:
        p=p.copy()
        for _ in range(90):
            v=f(p)
            if -129<v<-123: break
            gr=np.array([f(p+[4,0])-f(p-[4,0]),f(p+[0,4])-f(p-[0,4])]); gr/=np.linalg.norm(gr)+1e-6; p+=gr*(-.7 if v>-126 else .7)
        p_.append(p)
    q=np.array(p_); keep=[0]
    for i in range(1,len(q)):
        if np.linalg.norm(q[i]-q[keep[-1]])>1.6: keep.append(i)
    q=q[keep]; q=np.c_[gaussian_filter1d(q[:,0],2.2),gaussian_filter1d(q[:,1],2.2)]; q=even(q,3.); z=-118.5+gaussian_filter1d(np.random.default_rng(4).normal(size=len(q)),9)*6; g=np.array([h0(*p) for p in q]); z=np.maximum(z,gaussian_filter1d(np.maximum(g+1.,z),2.5)); print('jando',len(q)*3,'m',z.min().round(1),z.max().round(1)); n=27; names={}
    for c,k in enumerate(range(0,len(q)-4,n)):
        p=q[k:k+n+1]; zz=z[k:k+n+1]; gg=g[k:k+n+1]; a=p.mean(0); b=h0(*a); L=(len(p)-1)*3.; W_(f'jando{c}','단양강 잔도' if c in(4,9) else '','timberwalk',a,b,far=dict(r=44),path=rl(np.c_[p-a,zz-b]),feet=[round(float(v-b),2) for v in gg],w=2.1,brace=True,roof=[[round(L*.12,1),round(L*.72,1)]] if c%3!=2 else [])
    # 철교 두 줄
    for id,make,a,b,o in(('rail','bowtruss',(338.2,222.),(389.1,-242.6),-3.2),('rail2','greentruss',(342.5,222.5),(395.5,-241.8),4.2)):
        a,b=np.array(a),np.array(b); u=(b-a)/np.linalg.norm(b-a); m=(a+b)/2+np.array([-u[1],u[0]])*o; W_(id,'',make,m,-112.,turn=round(float(np.degrees(np.arctan2(u[1],u[0])))-90,2),far=dict(r=240))
    # 전망대 아래 석회암 벼랑과 물가의 흰 바위
    def contour(ys,lev,x0,x1): return np.array([[next((x for x in np.arange(x0,x1,1.) if h0(x,y)<lev),x1),y] for y in ys],float)
    def rock(id,q,lean,low=-400.,**k):
        from sights import run
        q=np.c_[gaussian_filter1d(q[:,0],1.3),q[:,1]]; a=q.mean(0); b=h0(*a); s,C,_,N=run(np.c_[q,0*q[:,0]],6.); R_=[[round(max(h0(*(C[i,:2]-N[i,:2]*t)),low)-b,2) for t in np.linspace(0,lean,18)] for i in range(len(s))]; W_(id,'','rockface',a,b,far=dict(keep=1),path=rl(q-a),rows=R_,lean=lean,**k)
    rock('face',contour(np.arange(-52,47,6.),6.,60,140),46.,spots=[[.50,.34,.30,.30],[.30,.62,.16,.20],[.72,.66,.10,.16],[.14,.80,.12,.12]],stand=5.5,wide=[3.,8.],drop=[7.,16.],shrubs=.05,seed=9,cell=.8)
    for c,(y0,y1) in enumerate(((-330,-270),(-264,-204),(-198,-138),(-132,-72),(-66,-6),(0,54))): rock(f'shore{c}',contour(np.arange(y0,y1+1,6.),-127.,-20,330),15.,low=-137.,seed=c+21,cell=.95,wide=[2.,6.],drop=[1.6,4.],stand=3.4,shrubs=.03)
    L=json.load(open('landmarks.json')); k=111320*np.cos(np.radians(LA))
    for l in L:
        if l['id']=='mancheonha': l.update(make='skywalk_tower',args={},r=36,flat=17,lat=round(LA+TW[1]/111320,7),lon=round(LO+TW[0]/k,7)); l['from']=[S_,*map(float,TW)]
    L=[l for l in L if l['id']!='danyang-jando']; open('landmarks.json','w').write('[\n'+',\n'.join(json.dumps(l,ensure_ascii=False) for l in L)+'\n]\n')
    D_=dict(name='만천하스카이워크',origin=dict(lat=LA,lon=LO),precinct=[],style='sa',soil=False,face=-90,only=['named'],halls={},extra=[],zones=[],lawn=[],works=works,trees=[]); save('만천하스카이워크','mancheonha',D_)
    site(S_,main='mancheonha',view=[8.,30.,64.,61.,73.,45.],infill=False,hill=True,pine=.28,trees=14000,rim=9000,clear=[[*map(float,TW),20],[10,32,13],[24,52,13],[36,61,9]])
