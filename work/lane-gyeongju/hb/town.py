# ---- the front row, wall by wall as the photographs show it
WH,PALE='wallwhite','wallpale'; H_=[]; row=lambda i,**k:H_.append((i,k))
row('780727746',up=8.2,n=13,fh=3.2,low=['lattice'],all=['chequer'],sides={'4':['loggia','concrete','smokeglass'],'5':['holes','wallpale','smokeglass'],'6':['holes','wallpale','smokeglass'],'7':['holes','wallpale','smokeglass']},top='')
row('305381774',up=5.,n=15,fh=3.3,all=['slot','burntbrick','smokeglass'],sides={'0':['blank','burntbrick'],'3':['blank','burntbrick'],'4':['holes','burntbrick','smokeglass']},shop=[0,1,2],top='bare',col='burntbrick')
row('627350916',up=4.4,n=22,fh=3.35,all=['grid','wallwhite','aquaglass'],top='')
row('627150752',up=5.,n=16,fh=3.1,all=['blackband','blackmetal','stormglass'],shop=[0,1],top='',col='slatepaint')
row('305381772',up=5.6,n=15,fh=3.35,all=['loggia','wallwhite','smokeglass'],sides={'1':['holes','slatepaint','smokeglass'],'2':['holes','sheetgrey','smokeglass'],'3':['holes','sheetgrey','smokeglass']},shop=[0],top='',col='sheetgrey',core=(.72,.62,14,13,9,'sheetgrey'))
row('1388254001',up=4.5,n=21,fh=3.35,all=['punch','wallpale','smokeglass'],top='tank')
row('992385523',up=4.6,n=15,fh=3.2,all=['curtain','zincsteel','azureglass'],sides={'1':['grid','wallpale','aquaglass'],'2':['holes','wallwhite','smokeglass'],'3':['holes','wallwhite','smokeglass'],'4':['holes','wallwhite','smokeglass']},shop=[0,1],roof='roof_green',top='',col='wallwhite')
row('457668494',up=4.4,n=6,fh=3.6,all=['longband','wallwhite','smokeglass'],sides={'2':['curtain','zincsteel','azureglass'],'3':['curtain','zincsteel','azureglass'],'4':['curtain','zincsteel','azureglass']},shop=[0,1,2],top='board')
row('992385522',up=4.4,n=12,fh=3.4,all=['ribbon','wallwhite','smokeglass'],shop=[1,2],top='')
row('992385521',up=4.4,n=11,fh=3.4,all=['grid','beigepaint','smokeglass'],top='')
row('992385526',up=5.5,n=31,fh=3.5,all=['crowngrid','wallwhite','smokeglass'],sides={'2':['holes','wallwhite','smokeglass']},crown=(3,3.7,['finwall','wallwhite','azureglass']))
row('843161717',up=0.,n=3,fh=4.2,all=['curtain','zincsteel','aquaglass'],shop=[])
row('305381727',up=12.7,n=12,fh=3.5,all=['bigframe','wallpale','aquaglass'],low=['curtain','zincsteel','aquaglass'],q=[(216.8,89.3),(222.8,83.4),(234.2,83),(253.7,100.8),(285.7,99.4),(288,102),(288.3,147.2),(282.2,153.4),(245.1,116.2),(226.5,99.2)],top='')
row('305381725',up=0.,n=3,fh=3.7,all=['longband','brownbrick','smokeglass'],sides={})
row('842313386',up=11.2,n=15,fh=3.25,low=['blank','brownbrick'],all=['cell','precast','smokeglass'],sides={'3':['cellside','precast','smokeglass'],'4':['cellside','precast','smokeglass'],'9':['cellside','precast','smokeglass']},core=(.45,.55,24,15,5.5,'precast'))
row('842313387',up=0.,n=2,fh=4.4,all=['longband','brownbrick','smokeglass'])
row('305381724',up=8.6,n=12,fh=3.25,low=['blank','brownbrick'],all=['cell','precast','smokeglass'],top='pergola',col='precast')

DONE=set(); blocks=[]
for i,k in H_:
    if i=='305381725' and i not in BL: print('missing',i); continue
    q=ccw(k.pop('q')) if 'q' in k else out_(i); crown=k.pop('crown',None); core=k.pop('core',None); z=round(max(low(q),DECK),2); c=np.array(Polygon(q).centroid.coords[0]); d=dict(q=q,z=z,face=-90.,**k); z1=k['up']+k['n']*k['fh']; blocks.append((c,d)); DONE.add(i)
    if crown: n,fh,s=crown; blocks.append((c,dict(q=np.asarray(off(q,-.5)),z=z+z1,up=0.,n=n,fh=fh,all=s,face=-90.,top='')))
    if core: u,v,w,dd,h,mt=core; lo,hi=q.min(0),q.max(0); a=q[1]-q[0]; d['add']=[[*(lo+(hi-lo)*[u,v]),z1,w,dd,h,round(math.degrees(math.atan2(a[1],a[0])),1) if abs(a[0])>abs(a[1]) else 0.,mt]]; d['top']=None if i=='842313386' else d.get('top')
w_=ccw(np.array(big(Polygon(ccw(BL['992385527'])).intersection(Polygon([(152,120),(176,170),(230,170),(230,110)]))).simplify(.3).exterior.coords)[:-1]); t_=ccw(np.array(big(Polygon(ccw(BL['992385527'])).difference(Polygon(w_).buffer(.01))).simplify(.3).exterior.coords)[:-1])
for q,n,tp in((t_,28,'disc'),(w_,21,'')): blocks.append((np.array(Polygon(q).centroid.coords[0]),dict(q=q,z=5.2,up=5.,n=n,fh=3.42,all=['ribbon','wallpale','greenglass'],face=-60.,top=tp)))
DONE.add('992385527')
left=list(blocks); k=0
while left:
    f=min(left,key=lambda a:a[0][0]); g=[a for a in left if np.linalg.norm(a[0]-f[0])<42][:4]; left=[a for a in left if all(a is not b for b in g)]; c=np.mean([x[0] for x in g],0); k+=1; hs=[]
    for _,d in g: d=dict(d,q=r2(d['q']-c)); d['add']=[[round(float(a[0]-c[0]),2),round(float(a[1]-c[1]),2),*[round(float(v),2) if not isinstance(v,str) else v for v in a[2:]]] for a in d.get('add',[])]; hs.append({a:b for a,b in d.items() if b not in(None,[],{})})
    P0(f'hb-front-{k}','','hotelblocks',*c,r=round(float(min(34,max(np.linalg.norm(x[1]['q']-c,axis=1).max() for x in g))),1),args=dict(blocks=hs,seed=30+k))
# ---- taller blocks behind the front row and east of the square
ST={'992390269':('beigegreen',22,'pergola',3.2,''),'992390270':('beige',21,'',3.2,''),'992390271':('dark',25,'board',3.3,''),'1136394620':('grey',18,'pergola',3.3,''),
 '988011830':('blueband',49,'disc',3.05,''),'988011831':('blueband',49,'disc',3.05,''),'988011827':('white',34,'',2.85,''),'988011828':('white',34,'',2.85,''),'988011829':('blueband',30,'disc',3.1,''),'785583140':('white',32,'board',3.05,''),'785583141':('beige',25,'disc',4.2,'wallpale'),'988011825':('teal',20,'',3.3,''),'988011826':('beige',13,'',3.1,''),
 '1136399839':('beigegreen',23,'',3.1,''),'1136571638':('beige',13,'',3.1,''),'1136571639':('redbrick',15,'tank',3.2,''),'305381859':('white',4,'',4.2,''),'628958144':('grey',3,'',4.4,'wallpale'),'1337677035':('whitegreen',2,'',4.4,'')}
ST.update({'992136223':('blueband',50,'disc',3.05,'')}); ST.update({'992363538':('white',18,'',3.7,''),'992363537':('beige',21,'tank',3.4,''),'1422558377':('white',29,'board',3.5,''),'1422558204':('blueband',38,'disc',3.65,''),'992363540':('bluegrid',22,'',3.3,''),'780727729':('teal',10,'',3.2,'')}); PALA={'780727744','780727743'}
ST.update({'1388256719':('blueband',48,'',2.95,''),'1388256723':('blueband',48,'',2.95,''),'1388256724':('white',49,'disc',2.92,''),'1388256725':('blueband',41,'',2.92,''),'1388257731':('white',38,'',2.95,'')})
cyc=[('white',''),('beige','tank'),('grey',''),('bluegrid','pergola'),('beigegreen',''),('blueband','disc'),('dark','board'),('white','tank'),('cream','')]; n_=0
for i,b in sorted(BI.items()):
    h=b.get('height') or (b.get('levels') or 0)*3.1+3
    if i in DONE or i in ST or i in PALA or h<38 or Polygon(ccw(BL[i])).area<150: continue
    st,tp=cyc[n_%len(cyc)]; n_+=1; n=int(b.get('levels') or h/3.2); ST[i]=(st,n,tp,round(min(max((h-4.5)/max(n-1,1),2.8),4.),2),'')
rows=[]
for i,(st,n,top,fh,col) in ST.items():
    if i in DONE or (i not in BL and i not in BE): continue
    P=big(Polygon(ccw(BL[i] if i in BL else BE[i])).simplify(.35)); q=np.array(P.exterior.coords)[:-1]; c=np.array(P.centroid.coords[0]); rows.append((c,q,dict(z=round(low(q),2),n=n,fh=fh,s=st,face=-90. if c[1]<330 else -60.,shop=4.4 if n>4 else 4.,**({'top':top} if top else {}),**({'col':col} if col else {})))); DONE.add(i)
left=list(rows); k=0
while left:
    f=min(left,key=lambda a:a[0][0]+a[0][1]); g=sorted(left,key=lambda a:np.linalg.norm(a[0]-f[0]))[:3]; g=[a for a in g if np.linalg.norm(a[0]-f[0])<75]; left=[a for a in left if all(a is not b for b in g)]; c=np.mean([x[0] for x in g],0); k+=1
    P0(f'hb-row-{k}','','seafrontrow',*c,r=round(float(min(34,max(np.linalg.norm(x[1]-c,axis=1).max() for x in g))),1),args=dict(houses=[dict(q=r2(x[1]-c),**x[2]) for x in g],seed=21+k))
print('front',len(blocks),'rows',len(rows)); SKIP+=['way/'+i for i in DONE if i in BL]; [EMPTY.append(r2(ccw(BL[i]))) for i in DONE if i in BL]
for i,(k,pv) in enumerate((('780727744',[(608,132,13,22,0)]),('780727743',[(533,113,13,20,0)]))):
    q=out_(k); c=q.mean(0); P0('hb-palais-'+str(i+1),'','bracedblock',*c,r=34.,args=dict(q=r2(q-c),z=round(DECK,2),n=13,fh=3.4,base=10.2,pav=[[round(p[0]-c[0],1),round(p[1]-c[1],1),*p[2:]] for p in pv],seed=4+i))
# ---- two pavilions on the walk
q=out_('842527189'); c=np.array([-2.,4.]); d0=np.array([-6.6,-.2]); wing=big(Polygon(q).difference(Point(*d0).buffer(7.6))).simplify(.3); wing=np.array(wing.exterior.coords)[:-1]
P0('hb-centre','해운대종합관광봉사센터 안내소','domecentre',*c,z=0.,r=22.,args=dict(q=r2(ccw(wing)-c),drum=[*r2([d0-c])[0],8.2],z=round(G(*c),2),tower=[round(8.6-c[0],2),round(19.4-c[1],2),2.3]))
q=out_('382463596'); c=np.array([66.,22.]); P0('hb-aquarium','','leafpavilion',*c,z=0.,r=24.,args=dict(leaf=r2(q-c),oval=[-.8,10.4,13.6,12.6,0.],tent=[23.5,4.,10.5,9.,14.],z=round(max(G(x,y) for x,y in((50,8),(80,25),(65,32),(65,10))),2)))
for i in('842527189','382463596','842527190'): SKIP.append('way/'+i); EMPTY.append(r2(out_(i)))
