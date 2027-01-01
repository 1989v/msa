"""region file of the medicine hall precinct: python dg.py (run in scripts/diorama)"""
import sys,os,json,numpy as np; sys.path[:0]=['.',os.environ['T']]
import regionkit as K, land; from shapely.geometry import Polygon,Point,LineString
t=K.T(); F=11.5; C=[-230.9,-149.5]; at=K.frame(C,F); G=[-169.6,-136.5]; gt=K.frame(G,11); Z=59.
N={}
def new(k_,p_,rw_,rd_,turn,**v): N[k_]=f'extra/dg-{k_}{len(N)+1}'; t.X.append(dict(id=N[k_],rect=[*p_,rw_,rd_,round((turn+180)%180-90,2)])); t.H[N[k_]]=dict(turn=turn,**v)
old=dict(paint='plain',wood='old'); fresh=dict(paint='plain',wood='new')
new('hall',C,31.2,23.8,F,name='동의전',flat=False,w=24.1,d=16.7,nx=5,ny=4,roof='pal',steps=3,between=True,col=4.75,base=.46,over=3.5,ridge='plaster',front='DDDDD',back='DDDDD',side='DDDD',along=[3.89,5.44,5.44,5.44,3.89],across=[4.17,4.18,4.18,4.17],podium=False,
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
new('mirror',[-281.5,-175.],10.6,9.6,9,name='석경',w=5.6,d=4.8,nx=1,ny=1,roof='pal',steps=1,between=True,over=2.1,col=3.6,base=.35,front='O',back='O',side='O',orn=0)
new('gold',[-271.,-93.],10.4,10.4,10,w=6.4,d=6.4,nx=1,ny=1,roof='moim',steps=0,over=2.,col=3.1,base=.5,front='O',back='O',side='O',rail=True,tile='gold',square=True)
new('cheong',[-254.,-232.],10.4,10.4,30,w=6.6,d=6.6,nx=1,ny=1,roof='moim',steps=0,over=1.9,col=3.2,base=.9,front='O',back='O',side='O',rail=True,square=True)
north=[(-213.9,-97.4),(-204,-97),(-200.4,-99.7),(-189.9,-104.1),(-183.2,-107),(-177.2,-115),(-174.5,-118.7),(-172,-123.5),gt(7.45,3.5)]
south=[gt(-7.45,3.5),(-159.5,-146.3),(-156.4,-151.3),(-160.7,-165.9),(-164.5,-169.3),(-168.1,-182.3),(-173.2,-190.3),(-179.3,-198.9),(-187.7,-207.4),(-197.1,-212.8),(-201.8,-214),(-208.3,-210.5)]
tea=[(-230.7,-195.7),(-226.4,-216.2),(-216.6,-213.8),(-215.2,-193.8)]
back=[at(-44.5,-12.2),at(-22,-11.8),at(-20.4,-15.2),at(20.5,-15.2),(-243,-124),(-238.5,-110.5),(-228,-101)]
court=[list(map(float,p)) for p in [*north[::-1],*back[::-1],tea[3],(-213.4,-201.),*south[::-1]]]
strip=lambda b0,b1,j0,j1,e:[at(-44.5,-b0),at(-22-j0*.4,-b0+.4),at(-20.4-j0*.4,-b0-3),at(20.5+e,-b0-3),at(20.5+e,-b1-3),at(-20.4-j1*.4,-b1-3),at(-22-j1*.4,-b1+.4),at(-44.5,-b1)]
T0=strip(12.2,13.8,0,1.6,0); T1=strip(13.8,15.8,1.6,3.6,0); T2=strip(15.8,18.4,3.6,6.2,0)
D=[dict(ring=K.ring(at,-15.4,15.4,-11.,11.3),z=Z+3.33,wall='none'),dict(ring=K.ring(at,-18.6,18.6,-13.2,14.2),z=Z+2.07,wall='none'),dict(ring=tea,z=62.6,wall='field'),dict(ring=T0,z=61.1,wall='field'),dict(ring=T1,z=63.8,wall='field'),dict(ring=T2,z=65.9,wall='field'),dict(ring=court,z=Z,wall='field')]; LOW=D[::-1]   # the last ring that holds a point gives its height
o=json.load(open('../../public/dioramas/tours/tour-2620990.json'))['origin']; raw=land.Relief(o['lat'],o['lon'],500); ax=np.linspace(-500,500,int(1000/12.)+1); P_=Polygon(court); assert P_.is_valid; hill=LineString([at(-60,-18.4),at(-22,-18.4),at(-20,-21.4),at(21,-21.4)]); U=[Polygon(x['ring']) for x in D]; pins=[]
for x in ax[(ax>-300)&(ax<-140)]:
    for y in ax[(ax>-245)&(ax<-70)]:
        p=Point(x,y); h=float(raw.at(x,y)); a,b=np.linalg.solve(np.array([[-np.sin(np.radians(F)),np.cos(np.radians(F))],[np.cos(np.radians(F)),np.sin(np.radians(F))]]).T,np.array([x,y])-C); g=None
        if U[2].buffer(2).contains(p): g=61.6
        elif any(u.buffer(1.5).contains(p) for u in U[3:6]): g=min(h,65.2 if b<-14 else 60.)
        elif P_.contains(p): g=58.2
        elif b<-13 and -62<a<34: g=min(h,65.9+.62*hill.distance(p))
        elif P_.distance(p)<14 and h>58.6 and b>0: g=min(h,57.+.12*max(0,-a-30))
        if g is not None: pins.append([round(float(x),2),round(float(y),2),round(g,2)])
off=lambda q,k:[[round(float(a),2),round(float(b),2)] for a,b in LineString(q).parallel_offset(abs(k),'left' if k>0 else 'right').coords]
def inset(q,k=.45): l=LineString([tuple(p) for p in q]); s=l.parallel_offset(k,'right'); r=l.parallel_offset(k,'left'); s=s if P_.contains(s.interpolate(.5,normalized=True)) else r; return [[round(float(a),2),round(float(b),2)] for a,b in s.coords]
W=lambda id,name,make,p,turn,z=None,**k:dict(id=id,name=name,make=make,at=[round(float(v),2) for v in p],turn=turn,clear=False,**({'z':z} if z is not None else {}),**k)
works=[W('dg-dae','동의전 월대','white_terrace',C,F,Z),W('dg-bird','동의전 삼족오','sunbirds',C,F,Z+3.35+18.9,args=dict(x=8.75)),W('dg-name','동의전 현판','nameplate',at(0,8.0),F,Z+3.35+12.15),
 W('dg-gate','기천문','raised_gate',G,11,Z+.02),W('dg-gst','기천문 계단','gate_stairs',gt(0,3.9),11,Z),W('dg-hae1','','haetae',gt(8.4,9.6),11,56.9) if 0 else None,
 W('dg-mirror','석경','stone_mirror',[-281.5,-175.],9,args={}),W('dg-bowl','복석','stone_bowl',[-180.6,-121.4],-144,Z+.35),W('dg-gwigam','귀감석','shell_rock',[-262.,-150.],11.5),W('dg-tower','연탑','brick_stack',[-226.9,-108.4],-83,Z),
 W('dg-board','','board_gate',gt(-13.4,7.4),11),*[W(f'dg-hae{i}','','haetae',gt(s*8.7,8.9),11,args=dict(h=1.35,base=.75)) for i,s in enumerate((-1,1))]]
works=[w for w in works if w]
pine=lambda x,y,s:[x,y,'needleleaved',s]; leafy=lambda x,y,s:[x,y,'broadleaved',s]
isl=[(-180.2,-130.4,.62),(-176.6,-147.6,.62),(-182,-164.2,.5),(-194.8,-178.1,.72),(-226.7,-178.7,.85),(-204.7,-182.9,.6)]
trees=[pine(*i) for i in isl]+[leafy(-191,-124.9,.42),leafy(-205.6,-123.3,.5),leafy(-241.3,-124.2,.7),leafy(-233,-106,.8),leafy(-214.5,-103.5,.6)]
trees+=[pine(*gt(12.2,5.6),.55),pine(*gt(-12.2,5.6),.55)]
R=dict(name='동의보감촌 한방기체험장',origin=dict(lat=o['lat'],lon=o['lon']),zones=[[list(p) for p in Polygon(court).buffer(1.).simplify(.5).exterior.coords[:-1]]],style='sa',soil=False,face=F,extra=t.X,decks=LOW,pins=pins,yard=[court],
 walls=[dict(line=inset(north),h=1.25,t=.5,style='earth'),dict(line=inset(south),h=1.25,t=.5,style='earth')],
 hedges=[dict(line=[[*at(-44,-14.6),63.8],[*at(-23,-14.3),63.8]],w=1.4,h=.95),dict(line=[[*at(-21.2,-17.7),63.8],[*at(20,-17.7),63.8]],w=1.4,h=.95),dict(line=[[*at(-44,-13.1),61.1],[*at(-23,-12.7),61.1]],w=.9,h=.55),dict(line=[[*at(-20.6,-16.1),61.1],[*at(20,-16.1),61.1]],w=.9,h=.55)],
 works=works,trees=trees,halls=t.H)
json.dump(R,open('regions/donguibogam.json','w'),ensure_ascii=False,indent=None); print(len(pins),'pins')
s=json.load(open('sites/tour-2620990.json')); v=at(-26,58); s.update(main=N['hall'],view=[*v,Z+13,*at(0,2),Z+8.5],hill=True,stones=[[[i[0],i[1],2.1],9,.35,.9,'cliff'] for i in isl]+[[[at(-60,-24),at(30,-24),at(26,-60),at(-66,-60)],70,.5,1.9,'cliff']],clear=[[*at(0,34),30],[*at(-20,48),26]]); json.dump(s,open('sites/tour-2620990.json','w'),ensure_ascii=False,indent=1)
