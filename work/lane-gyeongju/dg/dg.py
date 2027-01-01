"""region file of the medicine hall precinct: python dg.py (run in scripts/diorama)"""
import sys,os,json,numpy as np; sys.path[:0]=['.',os.environ['T']]
import regionkit as K, land; from shapely.geometry import Polygon,Point,LineString
t=K.T(); F=11.5; C=[-230.9,-149.5]; at=K.frame(C,F); G=[-169.6,-136.5]; gt=K.frame(G,11); Z=59.
N={}
def K_rect(x,y,l,d): u=np.radians(174.5); f=np.array([np.cos(u),np.sin(u)]); n=np.array([-f[1],f[0]]); return Polygon([tuple(np.array([x,y])+n*a*(l/2+2.2)+f*b*(d/2+2.2)) for a,b in((-1,-1),(1,-1),(1,1),(-1,1))])
def new(k_,p_,rw_,rd_,turn,**v): N[k_]=f'extra/dg-{k_}{len(N)+1}'; t.X.append(dict(id=N[k_],rect=[*p_,rw_,rd_,round((turn+180)%180-90,2)])); t.H[N[k_]]=dict(turn=turn,**v)
old=dict(paint='plain',wood='old'); fresh=dict(paint='plain',wood='new')
SS=json.load(open('../../public/dioramas/tours/tour-2620990.json'))
new('hall',C,31.2,23.8,F,name='동의전',flat=False,bracket='green',w=24.1,d=16.7,nx=5,ny=4,roof='pal',steps=3,between=True,col=4.75,base=.46,over=3.5,ridge='plaster',front='DDDDD',back='DDDDD',side='DDDD',along=[3.89,5.44,5.44,5.44,3.89],across=[4.17,4.18,4.18,4.17],podium=False,
    upper=dict(w=20.15,d=12.75,nx=5,ny=4,roof='pal',steps=3,between=True,col=2.05,over=3.3,ridge='plaster',orn=7,crest=False,front='NNNNN',back='NNNNN',side='NNNN',along=[2.32,5.0,5.5,5.0,2.33],across=[2.2,4.17,4.18,2.2]))
new('jeongak',[-219.,-117.8],21.9,13.6,-83,name='전각전',bays=[5,3],front='NGGGN',back='NWWWN',side='V',roof='pal',steps=0,base=.65,col=3.5,**old)
new('haeuso',[-195.8,-114.2],13.,9.3,-82,name='해우소',bays=[3,2],front='WGW',back='NNN',side='N',roof='pal',steps=0,base=.35,col=2.9,**old)
new('bokseok',[-180.6,-121.4],12.5,10.,-144,name='복석정',bays=[3,2],front='OOO',back='OOO',side='OO',roof='pal',steps=1,base=.35,col=3.2)
new('yakcho',[-169.3,-157.7],14.,10.,160,name='약초매점',bays=[4,2],front='DDDD',back='NNNN',side='N',roof='pal',steps=0,base=.6,col=3.2,**old)
new('hyemin',[-175.5,-176.],12.6,10.4,151,name='혜민루',bays=[3,2],front='OOO',back='OOO',side='OO',roof='pal',steps=0,base=.6,col=3.2,rail=True,**old)
new('yakseon',[-198.7,-192.3],26.5,12.6,105,name='동의약선관',bays=[7,3],front='DDDDDDD',back='NNNNNNN',side='N',roof='pal',steps=0,base=.7,col=3.5,**fresh)
new('yakseonw',[-204.6,-202.6],14.6,11.2,195.5,bays=[5,2],front='DDDDD',back='NNNNN',side='N',roof='pal',steps=0,base=.7,col=3.1,**fresh)
new('dawon',[-224.6,-204.4],21.5,8.4,195.5,name='다원',bays=[5,2],front='DDDDO',back='NNNNN',side='N',roof='pal',steps=0,base=.45,col=2.9,**fresh)
new('dawonw',[-221.2,-195.9],9.,8.2,105,bays=[2,2],front='DD',back='WW',side='N',roof='pal',steps=0,base=.45,col=2.7,**fresh)
new('mirror',[-281.5,-175.],10.2,9.6,9,name='석경',w=5.2,d=4.6,nx=1,ny=1,roof='pal',steps=0,over=2.2,col=3.15,base=.35,front='O',back='O',side='O',orn=0,flat=False,**old)
new('gold',[-271.,-93.],10.4,10.4,10,w=6.4,d=6.4,nx=1,ny=1,roof='moim',steps=0,over=2.,col=3.1,base=.5,front='O',back='O',side='O',rail=True,tile='gold',square=True)
new('cheong',[-254.,-232.],10.4,10.4,30,w=6.6,d=6.6,nx=1,ny=1,roof='moim',steps=0,over=1.9,col=3.2,base=.9,front='O',back='O',side='O',rail=True,square=True)
SHOP=dict(sa=(72.5,304.5,9.5,8),sb=(93,293.8,13,9),sc=(98,282.3,9,8),sd=(115.3,300.3,15,8.5),se=(134.5,297.7,16.5,9),sf=(157,300,11.5,8),sg=(99.3,208.5,15.5,9),sh=(129,207.5,13.5,9),si=(147,205.3,13,8.5),sj=(172,200.2,18,9),sk=(196,237.6,27,13))
for k,(x,y,l,d_) in SHOP.items(): n_=max(3,round(l/2.7)); new(k,(x,y),l+3,d_+3,174.5,bays=[n_,3 if d_>9 else 2],front=('DWND'*3)[:n_],back=('NWN'*4)[:n_],side='N' if d_<=9 else 'NN',roof='pal',steps=1 if k=='sk' else 0,base=.45,col=3.6 if k=='sk' else 3.0,**(dict(paint='plain',wood='new') if k in('sb','sd','sj') else dict(paint='plain',wood='old')))
BR=[np.array([-81.7,-227.2]),np.array([93.6,-356.6])]; BD=(BR[0]-BR[1])/np.linalg.norm(BR[0]-BR[1]); FLAT=[(*(BR[0]+BD*9.5),21,42.7),(*(BR[1]-BD*4),15,54.3),(-271.,-93.,15,None),(-254.,-232.,15,None),(-.5,224.8,22.5,-3.6),(-7.5,191.5,18.5,-3.0),(-41.,167.5,23,1.4),*[(x,y,l/2+5,None) for x,y,l,_ in SHOP.values()]]
north=[(-213.9,-97.4),(-204,-97),(-200.4,-99.7),(-189.9,-104.1),(-183.2,-107),(-177.2,-115),(-174.5,-118.7),(-172,-123.5),gt(7.45,3.5)]
south=[gt(-7.45,3.5),(-159.5,-146.3),(-156.4,-151.3),(-160.7,-165.9),(-164.5,-169.3),(-168.1,-182.3),(-173.2,-190.3),(-179.3,-198.9),(-187.7,-207.4),(-197.1,-212.8),(-201.8,-214),(-208.3,-210.5)]
tea=[(-230.7,-195.7),(-226.4,-216.2),(-216.6,-213.8),(-215.2,-193.8)]
back=[at(-44.5,-12.2),at(-22,-11.8),at(-20.4,-15.2),at(20.5,-15.2),(-243,-124),(-238.5,-110.5),(-228,-101)]
court=[list(map(float,p)) for p in [*north[::-1],*back[::-1],tea[3],(-213.4,-201.),*south[::-1]]]
strip=lambda b0,b1,j0,j1,e:[at(-44.5,-b0),at(-22-j0*.4,-b0+.4),at(-20.4-j0*.4,-b0-3),at(20.5+e,-b0-3),at(20.5+e,-b1-3),at(-20.4-j1*.4,-b1-3),at(-22-j1*.4,-b1+.4),at(-44.5,-b1)]
T0=strip(12.2,13.8,0,1.6,0); T1=strip(13.8,15.8,1.6,3.6,0); T2=strip(15.8,18.4,3.6,6.2,0)
D=[dict(ring=K.ring(at,-15.4,15.4,-11.,11.3),z=Z+3.33,wall='none'),dict(ring=K.ring(at,-18.6,18.6,-13.2,14.2),z=Z+2.07,wall='none'),dict(ring=tea,z=62.6,wall='field'),dict(ring=[at(-5,-49),at(-23.5,-49),at(-23.5,-61),at(-5,-61)][::-1],z=82.9,wall='field'),dict(ring=T0,z=61.1,wall='field'),dict(ring=T1,z=63.8,wall='field'),dict(ring=T2,z=65.9,wall='field'),dict(ring=court,z=Z,wall='field')]; LOW=D[::-1]   # the last ring that holds a point gives its height
o=json.load(open('../../public/dioramas/tours/tour-2620990.json'))['origin']; raw=land.Relief(o['lat'],o['lon'],500,hill=True); ax=np.linspace(-500,500,int(1000/12.)+1); P_=Polygon(court); assert P_.is_valid; hill=LineString([at(-60,-18.4),at(-22,-18.4),at(-20,-21.4),at(21,-21.4)]); U=[Polygon(x['ring']) for x in D if x['z']!=82.9]; TEA=U[2]; MD=Polygon([at(-5,-49),at(-23.5,-49),at(-23.5,-61),at(-5,-61)]); pins=[]
for x in ax[(ax>-300)&(ax<-140)]:
    for y in ax[(ax>-245)&(ax<-70)]:
        p=Point(x,y); h=float(raw.at(x,y)); a,b=np.linalg.solve(np.array([[-np.sin(np.radians(F)),np.cos(np.radians(F))],[np.cos(np.radians(F)),np.sin(np.radians(F))]]).T,np.array([x,y])-C); g=None
        if U[2].buffer(2).contains(p): g=61.6
        elif any(u.buffer(1.5).contains(p) for u in U[3:6]): g=min(h,65.2 if b<-14 else 60.)
        elif P_.contains(p): g=58.2
        elif b<-13 and -62<a<34: g=min(h,65.9+.62*hill.distance(p))
        elif P_.distance(p)<14 and h>58.6 and b>0: g=min(h,57.+.12*max(0,-a-30))
        if g is None and TEA.distance(p)<48 and a<-22 and not TEA.contains(p) and b<4: g=min(h,60.4+.50*max(0,TEA.distance(p)-2))
        if P_.distance(p)<16 and not P_.contains(p) and b>18 and -38<a<34: g=min(h if g is None else g,56.9 if a>-14 else 57.3)
        if MD.buffer(3).contains(p): g=81.6 if b>-55 else 82.4
        elif MD.distance(p)<14 and b<-20: g=min(h if g is None else g,81.4+.45*MD.distance(p)) if b<-50 else g
        if g is not None: pins.append([round(float(x),2),round(float(y),2),round(g,2)])
for x,y,r_,z_ in FLAT:
    z_=float(raw.at(x,y)) if z_ is None else z_; pins+=[[round(float(u),2),round(float(v),2),round(z_,2)] for u in ax for v in ax if np.hypot(u-x,v-y)<r_]
e_=np.array([np.cos(np.radians(-5.5)),np.sin(np.radians(-5.5))]); w_=np.array([-e_[1],e_[0]])
for u in ax:
    for v in ax:
        y,x=float(-(np.array([u,v])-[75.2,241.5])@e_),float((np.array([u,v])-[75.2,241.5])@w_)
        if -46<x<54 and -9<y<49: pins.append([round(float(u),2),round(float(v),2),-14.35 if y<20 else -15. if y<33 else -7.95])
pins=[[*k,v] for k,v in {(p[0],p[1]):p[2] for p in pins}.items()]   # the last height given to a corner counts
off=lambda q,k:[[round(float(a),2),round(float(b),2)] for a,b in LineString(q).parallel_offset(abs(k),'left' if k>0 else 'right').coords]
def inset(q,k=.45): l=LineString([tuple(p) for p in q]); s=l.parallel_offset(k,'right'); r=l.parallel_offset(k,'left'); s=s if P_.contains(s.interpolate(.5,normalized=True)) else r; return [[round(float(a),2),round(float(b),2)] for a,b in s.coords]
W=lambda id,name,make,p,turn,z=None,**k:dict(id=id,name=name,make=make,at=[round(float(v),2) for v in p],turn=turn,clear=False,**({'z':z} if z is not None else {}),**k)
works=[W('dg-dae','동의전 월대','white_terrace',C,F,Z),W('dg-bird','동의전 삼족오','sunbirds',C,F,Z+3.35+18.9,args=dict(x=8.75)),W('dg-name','동의전 현판','nameplate',at(0,8.0),F,Z+3.35+12.15),
 W('dg-gate','기천문','raised_gate',G,11,Z+.02),W('dg-gst','기천문 계단','gate_stairs',gt(0,3.9),11,Z),W('dg-hae1','','haetae',gt(8.4,9.6),11,56.9) if 0 else None,
 W('dg-mirror','석경','stone_mirror',[-281.5,-175.],9,82.9+.35,args={}),W('dg-bowl','복석','stone_bowl',[-180.6,-121.4],-144,Z+.35),W('dg-gwigam','귀감석','shell_rock',[-262.,-150.],11.5,float(raw.at(-262,-150))-.0),W('dg-tower','연탑','brick_stack',[-226.9,-108.4],-83,Z),
 W('dg-board','','board_gate',gt(-13.4,7.4),11),*[W(f'dg-hae{i}','','haetae',gt(s*8.7,8.9),11,args=dict(h=1.2,base=.42)) for i,s in enumerate((-1,1))]]
works=[w for w in works if w]
pine=lambda x,y,s:[x,y,'needleleaved',s]; leafy=lambda x,y,s:[x,y,'broadleaved',s]
isl=[(-180.2,-130.4,.62),(-176.6,-147.6,.62),(-182,-164.2,.5),(-194.8,-178.1,.72),(-226.7,-178.7,.85),(-204.7,-182.9,.6)]
trees=[pine(*i) for i in isl]+[leafy(-191,-124.9,.42),leafy(-205.6,-123.3,.5),leafy(-241.3,-124.2,.7),leafy(-233,-106,.8),leafy(-214.5,-103.5,.6)]
trees+=[pine(*gt(12.2,5.6),.55),pine(*gt(-12.2,5.6),.55)]
raw.settle(pins=pins); gz=lambda x,y:float(raw.at(x,y)); poly=lambda q,k=0.:Polygon(q).buffer(k)
way=next(np.array(p['line'],float).reshape(-1,2)*[1,-1] for p in SS['paths'] if p['osm']=='way/1077418014'); road=LineString(way)
# the straw-roofed walk keeps to the outer side of the road from the north end of the court towards the south
i0=road.project(Point(-272.5,3)); i1=road.project(Point(-141.9,-119.5)); from shapely.ops import substring
def beside(k,step=2.2): l=substring(road,i0,i1).simplify(.3).parallel_offset(abs(k),'left' if k>0 else 'right',join_style=1); c=np.array([l.interpolate(v).coords[0] for v in np.arange(0,l.length,step)]); c=c if Point(c[0]).distance(Point(-272.5,3))<30 else c[::-1]; q=np.pad(c,((2,2),(0,0)),'edge'); return (q[:-4]+q[1:-3]+q[2:-2]+q[3:-1]+q[4:])/5
walk=beside(6.5); wz=np.array([gz(*p) for p in walk]); wz=np.convolve(np.pad(wz,3,'edge'),np.ones(7)/7,'valid')+.10; mw=walk.mean(0); walkline=[[round(float(x-mw[0]),2),round(float(y-mw[1]),2),round(float(z-wz.min()),2)] for (x,y),z in zip(walk,wz)]
works+=[W('dg-walk','지붕을 이은 보행로','thatched_walk',mw,-90,float(wz.min()),args=dict(line=walkline))]
wall=lambda q:(lambda m:(m,[[round(a-m[0],2),round(b-m[1],2),0.] for a,b in q]))(np.array(q).mean(0))
for k,q in(('n',inset(north)),('s',inset(south))): m,l=wall(q); works.append(W(f'dg-wall{k}','','layered_wall',m,-90,Z,args=dict(line=l,h=1.30)))
works+=[W('dg-emb','','emblems',C,F,Z+3.35),W('dg-vent','','vent_gable',(-218.7,-115.3),-83,Z+7.1)]
front_=lambda T:[at(-44.5,-T[0]),at(-22,-T[0]+.4),at(-20.4,-T[0]-3),at(20.5,-T[0]-3)]
for k,b0,z1,z0 in((0,12.2,61.1,59.),(1,13.8,63.8,61.1),(2,15.8,65.9,63.8)):
    j=dict([(0,0),(1,1.6),(2,3.6)])[k]; L_=[at(-44.5,-b0),at(-22-j*.4,-b0+.4),at(-20.4-j*.4,-b0-3),at(20.5,-b0-3)]; m=np.array(L_).mean(0); works.append(W(f'dg-face{k}','','rubble_faces',m,-90,0. ,args=dict(rows=[[[[round(a-m[0],2),round(b-m[1],2)] for a,b in L_],z1,z0]],seed=4+k)))
dv=np.array([-81.7,-227.2])-[93.6,-356.6]; dv/=np.linalg.norm(dv); bg=np.array([-81.7,-227.2])+dv*8.2; works.append(W('dg-bgate','무릉교','span_gate',bg,float(np.degrees(np.arctan2(dv[1],dv[0]))),args={}))
# exhibition hall, white houses by the road and the round places of the theme park
V_=lambda q:[[round(float(a),2),round(float(b),2)] for a,b in q]
works+=[W('dg-expo','엑스포주제관','expo_hall',(75.2,241.5),-5.5,-14.2,args=dict(k=6.6)),W('dg-wh1','','white_house',(-.7,368.3),174,gz(-.7,368.3),args=dict(w=35.,d=9.9,h=7.0,rise=2.9,aisle=3.4)),W('dg-wh2','','white_house',(10.7,335.7),171,gz(10.7,335.7),args=dict(w=9.4,d=9.2,h=4.4,rise=2.2,rows=1)),
 W('dg-wh3','','white_house',(9.2,359.),174,gz(9.2,359.),args=dict(w=15.,d=9.6,h=5.6,rise=2.6)),W('dg-wh4','','white_house',(11.2,378.),174,gz(11.2,378.),args=dict(w=15.,d=9.6,h=5.6,rise=2.6)),
 W('dg-star','오행상생상극원','star_plaza',(-41.,167.5),-75,gz(-41,167.5)+.22),W('dg-pool','','round_pool',(-.5,224.8),0,gz(-.5,224.8)+.22),W('dg-twelve','','round_pool',(-7.5,191.5),0,gz(-7.5,191.5)+.22,args=dict(r=4.6,stones=12,core='basalt'))]
SL=LineString([(27.5,253.5),(16,254.6),(4,254.5),(-10.7,254.),(-24,255.),(-34.6,259.3)]); sl=np.array([SL.interpolate(v).coords[0] for v in np.arange(0,SL.length,4)]); sz=np.array([gz(*p) for p in sl]); sz=np.convolve(np.pad(sz,1,'edge'),np.ones(3)/3,'valid'); sm=sl.mean(0); works.append(W('dg-arbour','','slat_walk',sm,-90,float(sz.min()),args=dict(line=[[round(float(x-sm[0]),2),round(float(y-sm[1]),2),round(float(z-sz.min()),2)] for (x,y),z in zip(sl,sz)],w=7.0)))
works.append(W('dg-lift','','lift_bridge',(-28.5,272.),-90,gz(-42,277),args=dict(a=[-13.5,5.2,.9],b=[8.6,-3.2,.9],h=round(float(gz(-42,277)+.9+5.6-(gz(-18,268)-.0)),2))))
m_=np.array([(-88.6,285.2),(-62.1,283.6),(-66.4,232.9),(-76.2,233.3),(-76.8,223.6),(-92.3,224.5)]); works.append(W('dg-museum','산청한의학박물관','flat_museum',m_.mean(0),-90,gz(-64,258)+.2,args=dict(ring=V_(m_-m_.mean(0)),h=8.4)))
PARK=poly([(24,300),(-4,302),(-30,296),(-52,284),(-58,262),(-62,232),(-70,206),(-64,176),(-62,150),(-34,143),(-8,152),(14,176),(24,200),(30,250)])
# pines on the slope behind the hall, on bright grass
hill_=poly([at(34,-20),at(-20,-20),at(-24,-17),at(-52,-16),(-226,-222),(-214,-224),(-236,-250),(-262,-240),(-296,-236),(-312,-190),(-306,-120),(-286,-96),(-262,-104),(-243,-116)]); assert hill_.is_valid
MI=at(-14.9,-54.7); keepout=[poly([[-81.7,-227.2],[93.6,-356.6]],9) if 0 else Point(bg).buffer(12),Point(MI).buffer(7.5),poly([at(-8,-50),at(-21,-50),at(-24,-30),at(-6,-30)]),LineString([(-60,292),(-54,276),(-57,258)]).buffer(6.5),Point(-271,-93).buffer(7.5),Point(-254,-232).buffer(7),poly([at(-4,-37),at(-18,-37),at(-18,-45),at(-4,-45)]),poly([at(-1,-46),at(-27,-46),at(-27,-60),at(-1,-60)]),Point(-262,-150).buffer(5.5),poly(court,3.5),poly(tea,4),road.buffer(5.5),poly([(-262,-150),at(-2,-22),at(12,-22)],2)]
rg=np.random.default_rng(12); G_=[]
for x,y in rg.uniform([-315,-255],[-205,-90],(9000,2)):
    p=Point(x,y); a=-(x-C[0])*np.sin(np.radians(F))+(y-C[1])*np.cos(np.radians(F)); gap=5.6 if -28<a<44 else 9.5
    if hill_.contains(p) and not any(k.contains(p) for k in keepout) and all((x-u)**2+(y-v)**2>gap**2 for u,v in G_): G_.append((x,y))
trees+=[pine(round(float(x),1),round(float(y),1),round(float(rg.uniform(.44,.68)),2)) for x,y in G_]; print(len(G_),'pines on the slope')
next(w for w in works if w['id']=='dg-gwigam')['z']=round(gz(-262,-150)-.55,2)
trees+=[pine(-198.2,-97.5+4,.5),pine(-192.6,-99.5,.55),pine(-224.5,-95.8,.6),pine(-232.9,-98.5,.62),pine(-229,-100.5,.55),leafy(-212,-92.6,.62)]
rowAB=[(-153.6,-216.4),(-145.8,-229.9),(-131.8,-250.8),(-120.2,-271.8),(-107.1,-294.7)]; rowBC=[(-197.8,-241.9),(-189.2,-259.1),(-173.4,-274),(-160.9,-290.7),(-150.3,-307.2)]; inner=[(-148.2,-181.2),(-159.6,-196.9),(-167,-207.9)]
for q in(rowAB,rowBC): l=LineString(q); trees+=[pine(*[round(v,1) for v in l.interpolate(d).coords[0]],round(float(rg.uniform(.46,.62)),2)) for d in np.arange(2,l.length,6.5)]
trees+=[leafy(x,y,.42) for x,y in((-139.2,-189.9),(-146.3,-196.9),(-151.8,-205.4),(-170,-224.1),(-174.9,-230.5),(-182.6,-239.1),(-198.8,-260.3),(-203.5,-265))]+[pine(x,y,.42) for x,y in((-194.2,-204.5),(-200.6,-216.3),(-204,-223.8),(-171.4,-184.7))]
A_=[(-151.5,-164.5),(-130.5,-181.2),(-109.4,-215.6),(-96.6,-239.5),(-85.8,-263.6),(-93,-277.4),(-106.3,-287.6),(-134,-250.2),(-158.3,-215.7),(-165.7,-207.3),(-151.5,-183.1)]; B_=[(-153.8,-227.4),(-137.5,-249.2),(-105.3,-298.3),(-123.4,-314.6),(-149.5,-291.9),(-166.8,-264.4),(-188.6,-246.5),(-193.1,-239),(-184.6,-231.6),(-172.8,-221.9)]; C_=[(-197.6,-255.5),(-172.2,-281.1),(-159.6,-302.8),(-207.6,-276),(-207.2,-267),(-203.8,-260.8),(-202.1,-253.5)]
no_=[LineString([(-60,292),(-54,276),(-57,258)]).buffer(6.5),Point(-.5,224.8).buffer(17),Point(-7.5,191.5).buffer(15),Point(-41,167.5).buffer(17),SL.buffer(6.5),LineString([(-42,277),(-16,267)]).buffer(5),LineString([(20,300),(26,205),(24,190)]).buffer(5),LineString([(-12,267),(21,262)]).buffer(3.5)]; G2=[]
for x,y in rg.uniform([-72,142],[32,304],(4000,2)):
    p=Point(x,y)
    if PARK.contains(p) and not any(k.contains(p) for k in no_) and all((x-u)**2+(y-v)**2>7.6**2 for u,v in G2): G2.append((x,y))
trees+=[(pine if i%4 else leafy)(round(float(x),1),round(float(y),1),round(float(rg.uniform(.36,.60)),2)) for i,(x,y) in enumerate(G2)]; print(len(G2),'trees in the park')
P1=[(24,322),(86,326),(84,362),(74,384),(46,402),(20,408),(17,392),(18,350)]; P2=[(93,324),(186,319),(178,345),(166,366),(140,385),(95,385),(92,360)]
trees+=[leafy(x,y,.42) for x in range(102,180,11) for y in(336,351,366) if poly(P2,-4).contains(Point(x,y))]+[pine(x,y,.62) for x,y in((40,340),(58,352),(36,362))]
WOOD=[[(-240,-72),(-196,-70),(-160,-84),(-128,-104),(-112,-92),(-126,-60),(-160,-32),(-205,-26),(-262,-20),(-268,-58)],[(-104,-78),(-60,-96),(-10,-60),(18,-32),(18,30),(-16,42),(-40,88),(-62,112),(-66,140),(-90,116),(-104,88),(-150,58),(-178,18),(-164,-16),(-125,-44)],[(-345,-74),(-290,-44),(-284,18),(-238,66),(-232,180),(-250,300),(-345,300)],[(-22,139),(10,146),(36,170),(60,184),(84,186),(78,150),(74,92),(50,78),(28,64),(20,48),(-10,46),(-34,92),(-50,132)],[(-72,214),(-96,214),(-116,240),(-140,240),(-176,262),(-186,296),(-216,300),(-226,230),(-214,120),(-168,90),(-122,108),(-100,160),(-82,205)],[(-70,-212),(-74,-190),(-45,-196),(-12,-206),(36,-184),(60,-172),(88,-190),(112,-240),(96,-272),(52,-290),(4,-308),(-34,-322),(-66,-350),(-84,-320),(-72,-290),(-78,-255)],[(70,-300),(112,-272),(150,-236),(196,-262),(210,-330),(170,-400),(90,-420),(0,-400),(-60,-385),(-28,-334),(20,-316)]]
z_=[poly(court).union(TEA).buffer(1.),*[Point(p).buffer(8) for p in(MI,(-271,-93),(-254,-232))],*[K_rect(*v) for v in SHOP.values()]]
def GR(*Q):
    from shapely.ops import unary_union
    w=unary_union([poly(q) for q in WOOD]); o=[]
    for k,q in enumerate(Q):
        q=q.difference(w) if k==4 else q
        for p in getattr(q,'geoms',[q]):
            if p.area>150: o.append(Polygon(p.exterior))
    return o
R=dict(name='동의보감촌 한방기체험장',origin=dict(lat=o['lat'],lon=o['lon']),zones=[[[round(a,2),round(b,2)] for a,b in p.simplify(.5).exterior.coords[:-1]] for p in z_],style='sa',soil=False,face=F,extra=t.X,decks=LOW,pins=pins,yard=[[list(p) for p in P_.buffer(-.8).exterior.coords[:-1]]],
 paved=[[[round(a,2),round(b,2)] for a,b in LineString(walk).buffer(1.6,cap_style=2).exterior.coords[:-1]]],slab=[[(-15,391),(-15,350),(-4,344),(1,328),(17,326),(21,350),(20,388)],[(-258.6,-146.6),(-257.2,-153.2),(-254.2,-152.6),(-255.6,-146)],[gt(-8.6,3.6),gt(-9.6,17.5),gt(-22,23.5),gt(-24,30),gt(24,30),gt(20,23.5),gt(9.6,17.5),gt(8.6,3.6)],[[round(float(v),2) for v in bg+dv*u+np.array([-dv[1],dv[0]])*w_] for u,w_ in((-4,-3.5),(-4,3.5),(4,8),(9,5),(9,-5),(4,-8))],[at(-7,-38.6),at(-16.5,-38.6),at(-17.5,-43.4),at(-8,-43.6)],[at(-4.5,-49.4),at(-22.5,-49.4),at(-23,-60.4),at(-5,-60.4)]],
 hedges=[dict(line=[[*at(-44,-14.6),63.8],[*at(-23,-14.3),63.8]],w=1.4,h=.95),dict(line=[[*at(-21.2,-17.7),63.8],[*at(20,-17.7),63.8]],w=1.4,h=.95),dict(line=[[*at(-44,-13.1),61.1],[*at(-23,-12.7),61.1]],w=.9,h=.55),dict(line=[[*at(-20.6,-16.1),61.1],[*at(20,-16.1),61.1]],w=.9,h=.55),
  dict(line=[at(-7.4,-47.2),at(-21.5,-46.2)],w=1.6,h=1.1),*[dict(line=[list(p) for p in q],w=.7,h=.75) for q in(rowAB,rowBC,inner)]],
 works=works,trees=trees,halls=t.H)
json.dump(R,open('regions/donguibogam.json','w'),ensure_ascii=False,indent=None); print(len(pins),'pins')
s=json.load(open('sites/tour-2620990.json')); v=at(-26,58); s.update(skip=[f'way/1217000{i}' for i in(597,598,555,556,557,558)],main=N['hall'],view=[*v,Z+13,*at(0,2),Z+8.5],hill=True,stones=[[[i[0],i[1],2.1],9,.35,.9,'stone'] for i in isl]+[[[at(-40,-24),at(30,-24),at(26,-60),at(-46,-60)],46,.4,1.5,'crag'],[[-262.6,-150.2,3.6],14,.35,.8,'crag']],pine=.62,grass=[[[round(a,1),round(b,1)] for a,b in q.simplify(.4).exterior.coords[:-1]] for q in GR(P_.buffer(9),poly([(-151,-160),(-128,-178),(-105,-214),(-80,-262),(-88,-284),(-118,-322),(-152,-312),(-212,-284),(-214,-262),(-196,-236),(-172,-212),(-150,-182)],3),hill_,PARK,poly([(-232,334),(-232,60),(-150,40),(-60,60),(-66,150),(-72,206),(-64,232),(-52,300),(-40,344),(-96,330),(-150,300)]),poly([(94,268),(166,263),(168,228),(90,232)]))],trails=[dict(line=[[round(float(a),2),round(float(b),2)] for a,b in beside(3.7)],w=1.5,mat='redpaver',up=.10),dict(line=[(12,297),(20,275),(25.5,250),(24.5,225),(21,203),(12,183)],w=4.6,mat='asphalt',up=.05),*[dict(line=[(x0,y0),(x1,y1)],w=2.0,mat='redpaver',up=.10) for x0,y0,x1,y1 in((-22,262.5,-6,261.5),(-24,259.6,-8,258.6),(-20,247.5,6,248.5),(-22,243.8,4,244.9))],dict(line=[(-60,292),(-54,276),(-57,258)],w=9.,mat='greypaver',up=.06),*[dict(line=l,w=3.2,mat='greypaver',up=.08) for l in([(22,226),(13.5,225)],[(-2,211),(-4,203)],[(-17,184),(-28,174)],[(22,262),(5,264.5),(-12,267)],[(-13,234),(-20,247),(-22,250)])]],more=dict(areas=[dict(osm=f'dg-park-{k}',kind='parking',ring=[v for a,b in q for v in(a,-b)]) for k,q in dict(a=A_,b=B_,c=C_,d=P1,e=P2).items()]+[dict(osm=f'dg-wood-{i}',kind='forest',ring=[v for a,b in q for v in(a,-b)]) for i,q in enumerate(WOOD)]),clear=[[*at(0,34),30],[*at(-20,48),26],*[[round(float(v),1) for v in BR[0]+BD*8-BD*t_]+[r_] for t_,r_ in((0,13),(12,8),(24,7),(36,6),(192,6),(204,7),(216,8),(228,10))]]); json.dump(s,open('sites/tour-2620990.json','w'),ensure_ascii=False,indent=1)
