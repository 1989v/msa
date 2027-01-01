# ---- the front of the beach, building by building as the two roof photographs and the one from the headland show it
H1=[]; row=lambda q,**k:H1.append((np.array(q,float),k))
def rect(a,b,d):
    """front edge from a to b with the sea on its right, d metres deep"""
    a,b=np.array(a,float),np.array(b,float); t=(b-a)/np.linalg.norm(b-a); n=np.array([-t[1],t[0]])*d; return [a,b,b+n,a+n]
def facing(q,dirs):
    """number of each side whose outward normal points within 50 degrees of a heading"""
    q=ccw(q); out={}
    for i in range(len(q)):
        t=q[(i+1)%len(q)]-q[i]; a=math.degrees(math.atan2(-t[0],t[1]))
        for h,s in dirs.items():
            if abs((a-h+180)%360-180)<50: out[str(i)]=s
    return out
SG='smokeglass'; RING=lambda i:np.array(Polygon(ccw(BL[i])).simplify(.3).exterior.coords)[:-1]
row(rect((-36,317.5),(-20,308),13.5),up=4.4,n=3,fh=3.5,all=['longband','wallpale',SG],d={-60:['longband','wallwhite',SG],30:['blank','burntbrick']},shop=(-60,200),top='bare',col='burntbrick')
row(RING('1390470561'),up=4.6,low=['blank','leadroof'],n=9,fh=3.3,all=['punch','wallpale','stormglass'],shop=(-52,),top='bare',col='wallpale',add=[[-12.1,310.6,0.,1.7,.9,35.6,-20.6,'blackmetal'],[-8.2,309.1,4.6,4.8,1.5,31.2,-20.6,'umber'],*[[-8.2,309.1,z_,4.9,1.7,.8,-20.6,'blackmetal'] for z_ in (8.6,15.4,22.2,29.)]])
row(RING('1390470562'),up=4.4,n=9,fh=3.2,all=['grid','wallwhite',SG],d={120:['holes','wallpale',SG]},shop=(-60,),top='tank')
row(RING('1390470563'),up=4.4,n=15,fh=3.1,all=['holes','mintpaint',SG],d={205:['holes','mintpaint',SG],-65:['grid','wallwhite',SG],115:['blank','wallwhite']},shop=(-65,205),top='bare',col='wallwhite',add=[[65.8,344.,0.,5.8,6.4,58.6,115.,'wallwhite'],*[[62.9,338.9+.0*k_,4.4+3.1*k_,2.2,1.5,.35,115.,'wallwhite'] for k_ in range(1,15)]])
row([(65,310.5),(83,302),(90,318.5),(73,321)],up=4.2,n=6,fh=3.2,all=['holes','wallwhite',SG],d={-65:['grid','wallwhite',SG]},shop=(-65,),top='',col='wallwhite')
row([(85.5,300.5),(91,296.5),(97,305),(91.5,309)],up=3.8,n=2,fh=3.3,all=['punch','wallwhite',SG],shop=(-60,),top='bare')
row([(67,264),(84,271),(94,291),(79,286)],up=4.5,low=['blank','leadroof'],n=8,fh=3.3,all=['blank','charbrick'],d={205:['blank','charbrick'],-60:['holes','charbrick',SG]},shop=(-67,),top='board',col='charbrick',core=(.20,.80,3.,16.,1.2,'wallwhite'))
row([(99,275),(116,280),(109,296),(97,291)],up=0.,n=2,fh=4.2,all=['curtain','zincsteel','aquaglass'],top='bare')
row(rect((37,272.5),(54,264),12),up=4.2,n=3,fh=3.3,all=['longband','sheetgrey',SG],d={-65:['curtain','sheetgrey','azureglass']},shop=(-65,200),top='tank')
row(rect((10,291),(27,281.5),9),up=3.8,n=1,fh=3.2,all=['punch','wallwhite',SG],shop=(-60,),top='bare',roof='roof_green')
row(rect((46,293),(62,302.5),-11) if 0 else [(44,296),(57,288),(64,299),(56,307)],up=4.,n=3,fh=3.1,all=['grid','beigepaint',SG],shop=(-60,),top='tank')
QY=ccw(np.array([(277,302),(286.5,299),(295.5,298),(294.5,309),(291,315),(279,313)],float)); row(QY,up=4.2,n=2,fh=3.4,all=['longband','honeypanel',SG],d={90:['holes','wallwhite',SG],20:['holes','wallwhite',SG]},shop=(-100,0),col='honeypanel')
row(np.array(Polygon(QY).buffer(-.12,join_style=2).exterior.coords)[:-1],lift=11.02,up=0.,n=4,fh=3.5,all=['ribbon','sheetgrey','greenglass'],d={90:['holes','wallwhite',SG],20:['holes','wallwhite',SG]},top='tank',col='sheetgrey')
row([(300,308),(317,309),(317,325),(300,325)],up=4.2,n=6,fh=3.3,all=['grid','rosebrick',SG],shop=(-90,),top='tank')
row([(322,301.5),(338,303.5),(336,314),(320,312.5)],up=5.,low=['blank','honeypanel'],n=1,fh=4.,all=['ribbon','honeypanel',SG],shop=(-85,),top='bare')
row(rect((118,283),(134,287.5),13),up=4.2,n=4,fh=3.2,all=['grid','wallwhite','aquaglass'],shop=(-75,),top='pergola')
row(rect((137,288.5),(153,292),14),up=4.4,n=5,fh=3.2,all=['loggia','wallwhite',SG],shop=(-75,),top='tank')
row(rect((156,293),(172,296),12),up=4.2,n=2,fh=3.3,all=['longband','wallpale',SG],shop=(-80,),top='bare')
# the flat-roofed hotel the photographs were taken from, and its neighbours along the tracks
row(RING('1390458271'),up=5.,n=11,fh=3.85,all=['grid','wallwhite',SG],d={25:['holes','wallwhite',SG]},shop=(-60,),top='bare',col='wallwhite')
row(RING('1390458272'),up=4.6,n=11,fh=3.25,all=['smallholes' if 0 else 'holes','wallwhite',SG],shop=(-60,),top='pergola',col='wallwhite')
blocks=[]; DONE={'1390470561','1390470562','1390470563','1390458271','1390458272'}
for q,k in H1:
    q=ccw(q); k=dict(k); z=round(max(low(q),DECK+.1)+k.pop('lift',0.),2); c=np.array(Polygon(q).centroid.coords[0]); dd=k.pop('d',{}); ad=k.pop('add',[]); sh=k.pop('shop',()); core=k.pop('core',None); sd=facing(q,dd); d=dict(q=q,z=z,face=-65.,sides=sd,shop=[int(i) for i in facing(q,{h:1 for h in sh})],**k); z1=k['up']+k['n']*k['fh']
    if ad: d['add']=ad
    if core: u,v,w,e,h,mt=core; lo,hi=q.min(0),q.max(0); a=q[1]-q[0]; d['add']=ad+[[*(lo+(hi-lo)*[u,v]),z1,w,e,h,round(math.degrees(math.atan2(a[1],a[0])),1),mt]]
    blocks.append((c,d)); EMPTY.append(r2(np.array(Polygon(q).buffer(2.5,join_style=2).exterior.coords)[:-1]))
left=list(blocks); k=0
while left:
    f=min(left,key=lambda a:a[0][0]); g=[a for a in left if np.linalg.norm(a[0]-f[0])<46][:4]; left=[a for a in left if all(a is not b for b in g)]; c=np.mean([x[0] for x in g],0); k+=1; hs=[]
    for _,d in g: d=dict(d,q=r2(d['q']-c)); d['add']=[[round(float(a[0]-c[0]),2),round(float(a[1]-c[1]),2),*[round(float(v),2) if not isinstance(v,str) else v for v in a[2:]]] for a in d.get('add',[])]; hs.append({a:b for a,b in d.items() if b not in(None,[],{})})
    P0(f'sj-front-{k}','','hotelblocks',*c,r=round(float(min(24,max(np.linalg.norm(x[1]['q']-c,axis=1).max() for x in g)*.8)),1),args=dict(blocks=hs,seed=30+k))
P0('sj-pinkhotel','','arcadehotel',190.,303.,z=G(190,305),turn=-3.,r=16.)
EMPTY.append(r2([(172,298),(208,297),(212,342),(174,343)]))
# lower shops between them and the taller blocks behind
SH=[((212,302.5),(224,303),9,2,'white'),((226,303),(240,303.5),11,3,'grey'),((242,303.5),(253,303.5),9,2,'whitegreen'),((255,303.5),(273,303),12,4,'grey')]; rows=[]
for a,b,d,n,s in SH: q=np.array(rect(a,b,d)); rows.append((q.mean(0),q,dict(z=round(low(q),2),n=n,fh=3.3,s=s,face=-90.,shop=3.9,top='')))
ST={'1390471336':('blueband',10,'tank',3.2,-60.),'1390471111':('beigegreen',10,'',3.2,-60.),'1299270873':('white',14,'disc',3.05,-60.),'1299270690':('grey',18,'tank',3.05,-60.),'1390456724':('whitegreen',12,'pergola',3.2,-40.)}
for i,(st,n,top,fh,face) in ST.items():
    if i not in BL: print('missing',i); continue
    P=big(Polygon(ccw(BL[i])).simplify(.35)); q=np.array(P.exterior.coords)[:-1]; rows.append((np.array(P.centroid.coords[0]),q,dict(z=round(low(q),2),n=n,fh=fh,s=st,face=face,shop=4.4,top=top))); DONE.add(i)
# hand-set blocks of the street behind, where the panorama shows five- to ten-storey houses nobody has mapped
BK=[((-98,352),(-82,344),12,9,'white','tank'),((-126,376),(-112,369),12,4,'beige',''),((118,318),(134,325),13,7,'beige','tank'),((140,328),(156,335),14,9,'brick','pergola'),((104,345),(118,351),13,6,'white',''),((212,320),(230,326),15,4,'grey','tank'),((238,322),(256,326),14,3,'grey','pergola'),((262,328),(278,330),13,4,'white',''),((160,372),(178,380),14,8,'white','tank'),((196,352),(214,356),13,7,'beige',''),((-232,222),(-220,229),12,6,'brick',''),((-262,166),(-250,173),13,7,'beige','tank'),((-246,196),(-234,203),12,4,'whitegreen',''),((-296,120),(-284,127),12,5,'cream',''),((-312,78),(-300,85),12,6,'white','tank'),((-338,24),(-326,31),12,8,'grey',''),((-300,300),(-284,306),15,6,'beige','tank'),((-262,300),(-248,309),12,5,'grey',''),((-236,330),(-222,338),12,5,'redbrick',''),((-206,318),(-190,326),13,4,'whitegreen',''),((-202,366),(-188,374),12,7,'cream','tank')]
ways=unary_union([LineString(WY[k]).buffer(5.) for k in WY if len(WY[k])>1]); taken_=unary_union([Polygon(ccw(d['q'])).buffer(3) for _,d in blocks]+[Polygon(ccw(r[1])).buffer(3) for r in rows])
for a,b,d,n,s,t in BK:
    q=np.array(rect(a,b,d)); P=Polygon(ccw(q))
    if P.intersects(taken_) or P.intersection(ways).area>.12*P.area: print('no room',a); continue
    rows.append((q.mean(0),q,dict(z=round(low(q),2),n=n,fh=3.15,s=s,face=-62.,shop=4.,**({'top':t} if t else {})))); taken_=taken_.union(P.buffer(3)); EMPTY.append(r2(np.array(P.buffer(2.5,join_style=2).exterior.coords)[:-1]))
exec(open(H_+'/north.py').read())
left=list(rows); k=0
while left:
    f=min(left,key=lambda a:a[0][0]+a[0][1]); g=sorted(left,key=lambda a:np.linalg.norm(a[0]-f[0]))[:3]; g=[a for a in g if np.linalg.norm(a[0]-f[0])<60]; left=[a for a in left if all(a is not b for b in g)]; c=np.mean([x[0] for x in g],0); k+=1
    P0(f'sj-row-{k}','','seafrontrow',*c,r=round(float(min(22,max(np.linalg.norm(x[1]-c,axis=1).max() for x in g)*.8)),1),args=dict(houses=[dict(q=r2(x[1]-c),**x[2]) for x in g],seed=21+k))
SKIP+=['way/'+i for i in DONE]; [EMPTY.append(r2(ccw(BL[i]))) for i in DONE if i in BL]; print('blocks',len(blocks),'rows',len(rows))
# ---- the big car park, the shacks and the climbing tower beside it
c=np.array([-40.,240.]); w_=lambda q:r2(np.asarray(q,float)-c); zk=round(max(G(x,y) for x,y in np.array(PARK.exterior.coords))+.03,2); ZP=zk
P0('sj-park-floor','','terrace',*c,r=6.,args=dict(paved=[[w_(np.array(big(PARK.simplify(.4)).exterior.coords)[:-1]),zk,'tarmac'],[w_(ccw(np.array(LOT.exterior.coords)[:-1])),zk-.02,'tarmac']]))
RWS=[((-34.2,254.8),(-64.4,232.4),.95),((-29.,250.8),(-62.,226.5),.95),((-22.4,242.6),(-57.1,218.3),.97),((-17.9,237.9),(-52.8,212.8),.92),((-15.5,231),(-26,222.5),.9),((-42.5,262.),(-82.5,231.5),.95),((-77.,226.5),(-64.,209.),.92),((-25.,260.),(.0,223.),.95),((-14.5,262.),(-4.4,244.),.7),((1.,262.),(8.,247.),.6)]
cars=[]; lines=[]
for a,b,f in RWS: h=math.degrees(math.atan2(b[1]-a[1],b[0]-a[0]))+90; A=[*(np.array(a)-c),*(np.array(b)-c),zk+.02]; cars.append([*[round(float(v),2) for v in A],round(h,1),f]); lines.append([*[round(float(v),2) for v in A],round(h,1),2.45,5.])
P0('sj-park-cars','','parkedcars',*c,r=6.,args=dict(rows=cars,lines=lines))
SB=[dict(q=rect((-36,195.5),(-12,211),8.5),up=0.,n=1,fh=4.6,all=['longband','wallwhite',SG],roof='skycloth'),dict(q=rect((-69.5,173.5),(-53,184.2),8.5),up=0.,n=1,fh=3.2,all=['longband','brownbrick',SG],roof='deckwood',add=[[-64.,182.3,3.2,6.6,5.4,2.7,33.,'brownsteel'],[-64.,182.3,5.9,7.4,6.2,.16,33.,'rustiron'],[-58.2,184.9,3.2,4.2,4.4,2.5,33.,'postred'],[-58.2,184.9,5.7,4.8,5.,.14,33.,'rustiron'],[-65.9,175.7,.4,4.6,.12,2.5,33.,'postred'],[-61.,178.9,.4,5.2,.12,2.2,33.,'yellow'],[-56.2,182.,.4,3.6,.12,2.6,33.,'skycloth'],*[[x,y,3.2,.1,.1,1.1,33.,'pine'] for x,y in((-69.,174.2),(-66.3,175.9),(-63.5,177.7),(-60.8,179.5),(-58.,181.3),(-55.3,183.))],[-62.2,178.6,4.25,16.2,.08,.1,33.,'pine']]),dict(q=[(-91,176),(-84.5,173.5),(-82.5,182),(-89,184.5)],up=0.,n=1,fh=3.,all=['holes','wallwhite',SG],roof='paleaqua'),dict(q=[(-92,227.5),(-81.5,222),(-79,227),(-89,232.5)],up=0.,n=1,fh=3.,all=['holes','wallwhite',SG],roof='skycloth'),
 dict(q=[(-6,208.5),(2,203.5),(6,210),(-2,215)],up=0.,n=1,fh=14.,all=['blank','concrete'],roof='roof_grey',add=[[0,209,14.,5.,3.,3.,-32.,'zincsteel']]),dict(q=[(-54,281),(-45,274),(-38.5,281),(-47,288.5)],up=0.,n=2,fh=3.1,all=['punch','mintpaint',SG],roof='roof_green'),dict(q=[(12,272.5),(31,261.5),(32.6,264),(13.6,275)],up=0.,n=1,fh=2.7,all=['holes','wallwhite',SG],roof='wallpale'),
 dict(q=[(-9.5,283.5),(-4.5,280.5),(-3.9,281.5),(-8.9,284.5)],up=0.,n=1,fh=13.5,all=['blank','concrete']),dict(q=[(-19.5,289.5),(-14.5,286.5),(-13.9,287.5),(-18.9,290.5)],up=0.,n=1,fh=13.5,all=['blank','concrete']),dict(q=[(-127.2,233.4),(-123.7,231.3),(-121.2,235.4),(-124.7,237.5)],up=0.,n=1,fh=3.1,all=['holes','rosebrick',SG],roof='wallpale',add=[*[[x,y,3.1,.12,.12,1.7,-31.,'cleanwhite'] for x,y in((-127.,233.4),(-123.8,231.5),(-121.4,235.4),(-124.6,237.3),(-125.8,235.4),(-122.6,233.4))],*[[(a+c)/2,(b+d)/2,h,((a-c)**2+(b-d)**2)**.5,.10,.10,math.degrees(math.atan2(d-b,c-a)),'cleanwhite'] for h in(4.,4.75) for a,b,c,d in((-127.,233.4,-123.8,231.5),(-123.8,231.5,-121.4,235.4),(-121.4,235.4,-124.6,237.3),(-124.6,237.3,-127.,233.4),(-125.8,235.4,-122.6,233.4))]]),dict(q=[(-130.3,229.4),(-127.9,228.),(-126.7,230.),(-129.1,231.4)],up=0.,n=1,fh=2.5,all=['blank','stonepanel'],roof='stonepanel',add=[[-131.2,229.9,0.,.1,4.4,1.3,-31.,'postdark'],[-127.1,227.4,0.,.1,4.4,1.3,-31.,'postdark'],[-130.2,227.,0.,4.2,.1,1.3,-31.,'postdark']])]
YS=[b for b in SB if b.get('roof') in('skycloth','paleaqua')]; SB=[b for b in SB if b.get('roof') not in('skycloth','paleaqua')]; c=np.mean([np.mean(b['q'],0) for b in YS],0)
P0('sj-sheds','','yardsheds',*c,r=8.,args=dict(sheds=[dict(q=r2(ccw(b['q'])-c),z=round(low(b['q']),2),h=3.6 if b['fh']>4 else 2.7,rise=1.5 if b['fh']>4 else .9,roof='sheetroof' if b['roof']=='skycloth' else 'paleaqua',**({'under':'skycloth'} if b['fh']>4 else {})) for b in YS],seed=7)); [EMPTY.append(r2(np.array(Polygon(ccw(b['q'])).buffer(2).exterior.coords)[:-1])) for b in YS]
for i,sel in enumerate((SB[:4],SB[4:],NB)):
    c=np.mean([np.mean(b['q'],0) for b in sel],0); P0(f'sj-shack-{i+1}','','hotelblocks',*c,r=8.,args=dict(blocks=[dict(b,q=r2(ccw(b['q'])-c),z=round(low(b['q']),2),**({'add':[[round(a[0]-c[0],2),round(a[1]-c[1],2),*a[2:]] for a in b['add']]} if 'add' in b else {})) for b in sel],seed=61+i)); [EMPTY.append(r2(np.array(Polygon(ccw(b['q'])).buffer(2).exterior.coords)[:-1])) for b in sel]
EMPTY.append(r2(np.array(big(PARK.buffer(2).simplify(.6)).exterior.coords)[:-1])); EMPTY.append(r2([(-195,82),(-95,152),(-60,172),(-60,190),(-92,222),(-118,212),(-150,186),(-196,112)]))

P0('sj-booth','','yardsheds',276.,268.,r=6.,args=dict(sheds=[dict(q=[[-5,-1.4],[4,-1.4],[4,1.4],[-5,1.4]],z=round(zs((276,268))-.05,2),h=2.8,rise=.10,eaves=.06,wall='sheetroof',roof='sheetroof',awning='cleanwhite')],seed=3))
