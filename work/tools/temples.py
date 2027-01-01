import sys,json,os,numpy as np; sys.path.insert(0,'.'); sys.path.insert(0,__file__.rsplit('/',1)[0])
from regionkit import frame,ring,save,cut
W='way/'; E='extra/'; P=dict(paint='plain'); B=dict(tile='blue')
FOOT=[[265,435,40,138],[321,394,42,163],[367,345,40,164]]
class T:
    def __init__(s): s.H={}; s.X=[]
    def h(s,k,*b,**v): s.H[W+k]=dict(bays=list(b),**{**dict(front='D'*b[0],back='W',side='W'),**v})
    def new(s,k,p,w,d,turn,*b,**v): s.X.append(dict(id=E+k,rect=[*p,w,d,round((turn+90+90)%180-90,2)])); s.H[E+k]=dict(bays=list(b),turn=turn,**{**dict(front='D'*b[0],back='W',side='W'),**v})
    def split(s,site,osm,k,parts,**v):
        for i,(q,b,t) in enumerate(parts): s.X.append(dict(id=f'{E}{k}{i}',rect=cut(site,osm,[q])[0])); s.H[f'{E}{k}{i}']=dict(bays=b,turn=t,**{**dict(front='D'*b[0],back='W',side='W',roof='pal',steps=0,base=.6),**v})
def site(id,**k):
    p=f'sites/{id}.json'; s=json.load(open(p)); s.update(k); json.dump(s,open(p,'w'),ensure_ascii=False,indent=1)
def pag(id,name,at,turn,**k): return dict(id=id,name=name,make='pagoda',at=at,turn=turn,**k)
def sinheung():
    t=T(); F=1; at=frame([-333.2,163.5],F)
    t.h('518257311',3,3,name='극락보전',roof='pal',steps=3,orn=3,turn=F,base=1.4,col=4.3,**B); t.new('myeongbu',[-334.6,142.],11.4,8.8,F,3,2,name='명부전',roof='mat',steps=1,base=1.1,col=3.3,**B); t.new('samseong',[-347.5,146.5],9.,6.8,F,3,1,name='삼성각',roof='mat',steps=1,base=.8)
    t.h('518257312',7,2,name='보제루',roof='mat',steps=0,turn=3,front='G'*7,back='D'*7,side='G',col=4.6,stone_col=1.5,base=.5); t.h('518257313',3,2,roof='mat',steps=1,turn=2,base=.8); t.h('518257314',6,3,roof='pal',steps=1,turn=-87,base=.7)
    t.split('tour-125586',W+'518257309','sh',[((0,1,.54,1),[6,2],95),((0,1,0,.44),[6,2],-85)],**P); t.h('518257310',6,2,roof='mat',steps=0,turn=2,base=.6,**P); t.h('518257306',10,3,roof='pal',steps=0,turn=4,base=.6,**P); t.split('tour-125586',W+'518257308','yo',[((0,1,.52,1),[10,2],4),((0,1,0,.46),[10,2],-176)],**P); t.h('518257315',6,3,roof='pal',steps=0,turn=2,base=.6,**P)
    t.new('sacheon',[-258.6,157.8],9.6,6.4,-3,3,2,name='사천왕문',roof='mat',steps=1,front='WOW',back='WOW',base=.5,col=3.3)
    D=dict(name='신흥사',origin=dict(lat=38.1745,lon=128.488),around=[[38.1756,128.4846,100]],style='sa',soil=False,face=F,extra=t.X,skip=[W+'518257309',W+'518257308'],
     level=[[-316,160,17,5.2],[-335,158,15,5.6],[-346,147,7,7.],[-335,185,8,7.2],[-314,186,11,5.6],[-296,163,8,3.6],[-280,157,9,2.6],[-258,158,9,1.4],[-266,141,10,2.2],[-310,134,13,5.],[-306,93,20,5.6],[-258,96,18,1.6],[-282,199,12,3.4]],
     yard=[[[-328,146],[-302,146],[-302,177],[-326,177]],[[-300,150],[-262,151],[-262,164],[-300,166]]],slab=[[[-287,155.5],[-262,156.5],[-262,159.5],[-287,158.5]]],
     works=[dict(id='shs-lan',name='석등',make='lantern',at=at(1.6,15.5),turn=F,args=dict(h=3.6,base=1.7))],
     trees=[[-342,172,'needleleaved',1.2],[-326,196,'broadleaved',1.2],[-354,160,'needleleaved',1.4],[-352,176,'broadleaved',1.3],[-272,170,'broadleaved',1.1],[-290,146,'broadleaved',.9],[-248,170,'needleleaved',1.4],[-246,146,'needleleaved',1.3],[-280,120,'broadleaved',1.2]],halls=t.H)
    save('신흥사','sinheungsa',D)
def daejeon():
    t=T(); F=-146; C=[54.7,-9.7]; at=frame(C,F); g=frame([63.5,9.8],-163)
    t.h('376622631',3,3,name='보광전',roof='mat',steps=2,orn=0,turn=F,base=.9,col=4.2); t.h('376622633',3,2,name='관음전',roof='pal',steps=1,turn=-163,base=.8,col=3.2); t.new('side',g(-11.6,-.6),7.4,6.4,-163,2,2,roof='pal',steps=0,base=.5,**P)
    t.h('376622632',8,3,name='대전사 요사채',roof='pal',steps=0,turn=-77,base=.6,**P); t.h('1227968695',3,2,roof='mat',steps=0,turn=-59,base=.6,**P); t.H['검표소']=dict(bays=[2,2],roof='mat',steps=0,turn=17,front='DD',back='W',side='W',base=.3,**P); t.H['상의매표소']=dict(bays=[3,2],roof='mat',steps=0,turn=17,front='DDD',back='W',side='W',base=.3,**P); t.h('1227947954',6,2,roof='mat',steps=0,turn=33,base=.5,**P)
    D=dict(name='대전사',origin=dict(lat=36.396866,lon=129.145445),around=[[36.396866,129.14578,75]],style='sa',soil=False,face=F,extra=t.X,
     level=FOOT+[[*at(0,20),24,.4],[*C,13,1.],[63,10,12,1.2],[0,0,18,0.]],yard=[ring(at,-34,14,7,52)],slab=[ring(at,-9,9,7,9.5)],
     works=[pag('djs-pagoda','대전사 삼층석탑',at(1.2,15.5),F,args=dict(base=[[2.0,.25],[1.5,.75],[1.7,.14],[1.25,.62],[1.4,.12]],body=[[.86,.78],[.76,.42],[.66,.36]],roof=[1.45,1.26,1.08],t=.12,rise=.22,steps=4,finial=.75))],
     trees=[[*at(9.5,12),'needleleaved',.45],[*at(-8.5,13),'needleleaved',.5],[*at(16,-4),'broadleaved',1.5],[*at(15,-14),'broadleaved',1.6],[*at(2,-15),'broadleaved',1.3],[*at(-34,-8),'broadleaved',1.3],[*at(-40,8),'broadleaved',1.2],[*at(-20,12),'broadleaved',.7],[*at(20,18),'broadleaved',1.2]],halls=t.H)
    save('대전사','daejeonsa',D); v=at(9,58); w=at(-8,-4); s=json.load(open('sites/tour-126020.json')); s['hill']=True; json.dump(s,open('sites/tour-126020.json','w')); site('tour-126020',main='way/376622631',view=[*v,9,*w,10],clear=[[*at(4,34),20],[*at(6,52),12]])
def gangcheon():
    t=T(); F=-16; at=frame([116,104.1],F); L=dict(roof='pal',steps=1,base=.8)
    t.h('1577405709',3,3,name='대웅전',roof='pal',steps=2,orn=3,turn=F,base=1.1,col=3.9,flat=False); t.h('1577405710',3,3,turn=-17,flat=False,**L); t.h('1577405711',3,2,turn=-25,**L); t.h('1577405712',3,2,turn=-112,**L); t.h('1577405713',3,2,turn=164,**L); t.h('1577405714',3,2,turn=-19,roof='mat',steps=0,base=.6,**P); t.h('1577405708',4,3,turn=1,roof='pal',steps=0,base=.6,**P)
    t.new('samin',[186.5,46.9],4.4,4.4,-60,1,1,name='삼인대 비각',roof='mat',steps=0,front='V',back='V',side='V',base=.5,col=2.6,square=True)
    D=dict(name='강천사',origin=dict(lat=35.397482,lon=127.05427),around=[[35.398246,127.055703,85],[35.3979,127.05632,14]],style='sa',soil=True,face=F,extra=t.X,
     level=[[136,114,32,-40.8],[112,104,17,-38.6],[114,129,17,-38.6],[127,146,15,-40.8],[150,149,15,-41.],[152,116,14,-41.],[137,72,14,-40.8],[105,63,14,-39.4],[186.5,47,6,-41.]],
     decks=[dict(ring=[[121.4,82],[160,84],[163,141],[141,142.5],[131,136],[124,130]],z=-39.8,wall='field'),dict(ring=ring(at,-10,31,-9,8),z=-37.4,wall='field')],
     yard=[[[118,82],[160,84],[166,140],[156,160],[122,156],[106,136],[106,96]]],
     works=[pag('gcs-pagoda','강천사 오층석탑',[127.6,101.4],F,args=dict(base=[[1.5,.2],[1.1,.55],[1.25,.12]],body=[[.62,.52],[.56,.27],[.50,.25],[.44,.23],[.38,.21]],roof=[1.05,.96,.87,.78,.69],t=.09,rise=.13,steps=3,finial=.35)),
      dict(id='gcs-st',name='대웅전 앞 계단',make='stairs',at=at(-4,8),turn=F,args=dict(w=2.8,h=2.4),z=-37.4),dict(id='gcs-st2',name='강천사 계단',make='stairs',at=at(23,8),turn=F,args=dict(w=2.6,h=2.4),z=-37.4)],
     trees=[[104,112,'broadleaved',1.5],[106,132,'broadleaved',1.5],[118,160,'broadleaved',1.4],[140,164,'broadleaved',1.4],[166,122,'broadleaved',1.1],[164,104,'broadleaved',1.2]],halls=t.H)
    save('강천사','gangcheonsa',D)
def samhwa():
    t=T(); F=-84; at=frame([14.7,35.2],F)
    t.h('479403899',5,3,name='적광전',roof='pal',steps=2,orn=3,turn=F,base=1.2,col=4.2,flat=False,**B); t.h('1474023068',3,2,name='천왕문',roof='mat',steps=1,turn=-81,front='WOW',back='WOW',base=.5,col=3.4)
    t.split('tour-125677',W+'1474023073','yk',[((.53,1,0,1),[5,2],7),((0,.47,0,1),[5,2],7)],steps=1); t.h('1474023074',4,3,roof='pal',steps=1,turn=-172,base=.7); t.h('1474023075',4,2,roof='pal',steps=0,turn=8,base=.6,**P); t.h('1474023077',3,3,roof='mat',steps=1,turn=-174,base=.9)
    t.h('1474023071',3,2,roof='mat',steps=1,turn=-85,base=.8); t.h('1474023072',3,1,roof='mat',steps=0,turn=4,base=.7); t.h('1474023070',4,1,roof='mat',steps=0,turn=9,base=.5,**P); t.h('1474023069',4,2,roof='pal',steps=0,turn=100,base=.6,**P); t.h('1474023067',3,2,roof='pal',steps=0,turn=98,base=.7); t.h('1474023066',2,1,roof='mat',steps=0,turn=101,base=.5,**P)
    t.h('1474023076',5,3,roof='pal',steps=0,turn=-80,base=.7,**P); t.h('1474023065',8,3,roof='pal',steps=0,turn=-79,base=.7,**P); t.h('1474023064',5,3,roof='pal',steps=0,turn=-72,base=.6,**P); t.h('1474023062',4,2,roof='mat',steps=0,turn=-76,base=.6,**P); t.H[W+'1474023063']=dict(wings=[dict(bays=[6,2],roof='pal',steps=0,front='DDDDDD',back='W',side='W',turn=106,**P),dict(bays=[3,2],roof='pal',steps=0,front='DDD',back='W',side='W',turn=16,**P)])
    D=dict(name='삼화사',origin=dict(lat=37.463542,lon=129.014294),around=[[37.463542,129.014249,125]],style='sa',soil=False,face=F,extra=t.X,skip=[W+'1474023073'],
     level=[[18,0,24,-.6],[-6,-6,18,-.4],[45,2,16,-.8],[18,-21,16,-1.4],[-14,-24,9,-1.],[38,-11,10,-1.5],[86,34,20,.4],[5,33,13.1,-.6],[28,36,13.1,-.6],[47,36,13.1,-.6],[-19,19,6,1.2],[-14,54,12,6.5],[8,56,12,6.],[30,56,12,5.5],[52,52,12,4.5],[-32,38,10,6.],[-82,-28,18,18.],[-102,-51,9,20.]],
     decks=[dict(ring=ring(at,-40,46,-10,11.5),z=2.2,wall='field')],walls=[dict(line=q,h=2.2) for q in([[27.2,-18.6],[29.8,-16.8]],[[41.4,-12.4],[43,-9.4]],[[49.4,-5.2],[62,-1.6],[63.6,14],[60,21]],[[14.4,-20.6],[9.4,-21.8]],[[-5.8,-24.4],[-10.8,-23.6]])],
     yard=[[[-14,-21],[14,-20],[30,-15],[50,-3],[60,0],[60,22],[-14,20]],[[66,14],[98,18],[104,50],[70,52]],[[-94,-52],[-66,-50],[-64,-10],[-92,-8]]],slab=[ring(at,-1.6,1.6,14,49)],
     works=[pag('shs-pagoda','삼화사 삼층석탑',[18.5,3.6],F,args=dict(base=[[2.2,.2],[1.8,.55],[1.95,.12],[1.4,.8],[1.55,.12]],body=[[.86,.86],[.74,.33],[.62,.28]],roof=[1.45,1.26,1.06],t=.11,rise=.2,steps=4,finial=.45)),
      dict(id='sw-st',name='적광전 앞 계단',make='stairs',at=at(0,11.5),turn=F,args=dict(w=4.6,h=2.8),z=2.2),dict(id='sw-lan1',name='석등',make='lantern',at=at(-6,20),turn=F,args=dict(h=2.8,base=1.3)),dict(id='sw-lan2',name='석등',make='lantern',at=at(6,20),turn=F,args=dict(h=2.8,base=1.3))],
     trees=[[*at(-8,15),'broadleaved',.4],[*at(8,15),'broadleaved',.4],[-12,50,'needleleaved',1.5],[8,54,'needleleaved',1.6],[30,54,'needleleaved',1.5],[52,50,'needleleaved',1.5],[70,60,'needleleaved',1.4],[6,-34,'broadleaved',1.3],[34,-28,'broadleaved',1.1],[66,-10,'broadleaved',1.2],[-36,36,'broadleaved',1.4]],halls=t.H)
    save('삼화사','samhwasa',D); site('tour-125677',main='way/479403899',view=[54,-62,30,14,14,2],clear=[[34,-36,14],[46,-50,12]])
def naejang():
    t=T(); F=-14; at=frame([-73.1,40.],F); L=dict(steps=0,base=.6,roof='pal',**P)
    t.h('376265858',5,3,name='대웅전',roof='pal',steps=3,orn=3,turn=F,base=.5,col=4.6,flat=False); t.h('787318152',4,2,turn=-104,roof='pal',steps=1,base=.8); t.h('787318150',3,2,turn=-104,roof='pal',steps=1,base=.8); t.h('787318151',5,3,turn=-12,roof='pal',steps=1,base=.8); t.h('787318147',4,2,turn=168,roof='pal',steps=1,base=.8)
    t.h('787318148',3,2,turn=-11,**L); t.h('787318153',5,2,turn=170,**L); t.h('787318154',5,2,turn=-105,roof='pal',steps=1,base=.8); t.h('787318155',6,2,turn=7,**L); t.h('787318156',2,2,turn=-145,**L); t.h('787318157',4,2,turn=70,**L); t.h('787318146',3,2,turn=-11,**{**L,'roof':'mat'}); t.H[W+'787318149']=dict(wings=[dict(bays=[8,2],roof='pal',steps=0,front='D'*8,back='W',side='W',turn=166,**P),dict(bays=[3,2],roof='pal',steps=0,front='DDD',back='W',side='W',turn=-104,**P)])
    D=dict(name='내장사',origin=dict(lat=35.489592,lon=126.90253),around=[[35.4897,126.901923,105]],style='sa',soil=False,face=F,extra=t.X,modern=['다원'],
     level=[[-54,34,20,2.4],[-73,40,17,2.4],[-72,40,16,2.6],[-60,13,14,1.6],[-50,58,12,4.],[-88,82,13,10.],[-55,-16,22,.2],[-82,-19,12,2.],[-33,6,17,.4],[-34,-30,12,-1.],[-43,-49,9,-1.2],[-79,-55,10,4.]],decks=[dict(ring=ring(at,-14.5,14.5,-9.6,10.6),z=4.2,wall='ashlar')],rails=[],
     yard=[ring(at,-13,20,10.6,30),[[-78,-32],[-44,-40],[-28,-12],[-50,4],[-76,6]],[[-40,-36],[-18,-34],[-18,-18],[-40,-14]]],
     works=[dict(id='njs-st',name='대웅전 앞 계단',make='stairs',at=at(0,10.6),turn=F,args=dict(w=6.4,h=1.8),z=4.2),pag('njs-pagoda','내장사 삼층석탑',[-54,45],-105,args=dict(base=[[2.2,.25],[1.7,.6],[1.85,.14],[1.35,.6],[1.5,.12]],body=[[.86,.8],[.74,.36],[.62,.3]],roof=[1.45,1.25,1.05],t=.11,rise=.2,steps=4,finial=.6))],
     trees=[[-94,30,'broadleaved',1.4],[-94,50,'broadleaved',1.5],[-84,62,'broadleaved',1.3],[-34,54,'broadleaved',1.2],[-24,40,'broadleaved',1.3],[-16,8,'broadleaved',1.2],[-60,-34,'broadleaved',1.3],[-96,-8,'broadleaved',1.4],[-22,-44,'broadleaved',1.2],[-60,66,'broadleaved',1.3]],halls=t.H)
    save('내장사','naejangsa',D); site('tour-126237',main='way/376265858',view=[-25,13,22,-71,37,6],clear=[[-42,-8,14],[-34,-24,14]])
def towers(at,lv,dk):
    """stone towers stand on the terraces and on the slope under the cliff; the cliff foot follows the levelled ground"""
    import land; from shapely.geometry import Polygon,Point; Path=lambda r:type("P",(),dict(contains_point=lambda s,p:Polygon(r).contains(Point(p))))(); rs=np.random.default_rng(5); z=land.Relief(35.76028,127.413446,450,lv); z.settle(); foot=lambda p:next((h for r,h in dk if Path(r).contains_point(p)),None)
    P=[(-2.6,-20,9.),(3.4,-19,8.4)]+[(-6+3*k,-14.4,2.8) for k in range(5)]+[(l,f,h) for l,f,h in((-12.5,-24,3.),(-12.8,-19.5,2.6),(-12.4,-15,2.3),(8.2,-24,2.6),(8.4,-15,2.4),(-7.6,-25,2.4),(-.2,-25.2,2.2))]
    P+=[(-9.6,6.3,4.4),(-13,6,3.6),(-15,1.5,3.9),(-11.8,1,4.5),(-15,-3.5,3.2),(-11.6,-4,3.9),(-14.6,-8.5,3.),(-10.8,-8.8,3.4),(9.8,5.6,3.6),(10.2,1.,4.1),(9.9,-4,3.3),(10,-9,3.),(6.2,6.7,2.4),(-6.2,6.8,2.6)]
    P+=[(-13.4+3.2*k,15.4,2.6+1.9*rs.random()) for k in range(6)]+[(-11.8+3.2*k,11.6,2.4+1.6*rs.random()) for k in range(3)]+[(9.6,14.6,3.9),(12.4,11.2,3.4),(12,15.6,2.6),(8.8,10.6,3.)]
    P+=[(-18,-24,2.4),(-19.5,-18,2.)]
    P+=[(-13,43,5.2),(-7,37,5.6),(-2,41,3.),(4,24,3.4),(8,27,2.8),(9,33,3.5),(-1,22,2.6),(-7,24,3.),(-12,22,2.4),(8.5,39,2.7),(-14,49,3.),(5,46,2.3),(-3,50,2.),(3,55,2.6)]
    c=np.array([-155.,-186.]); z0=next(h for r,h in dk if Path(r).contains_point(c)); A=[]
    for l,f,h in P: p=at(l,f); g=foot(p); g=float(z.at(*p,False))-(1.3 if l<-17.5 else .4) if g is None else g; A.append([round(p[0]-c[0],2),round(p[1]-c[1],2),round(g-z0,2),round(float(h),2)])
    rows=open('landmarks.json').read().split('\n')
    for i,l in enumerate(rows):
        if '"tapsa-towers"' in l or '"ammaisan"' in l or '"sunmaisan"' in l:
            e=json.loads(l.rstrip().rstrip(','))
            if e['id']=='tapsa-towers': e['args']['at']=A
            else: o=np.array(e['from'][1:],float); b=e['args']['base']; x0,y0,n=b[0],b[1],(int(b[3])-1)*int(b[2]//15)+1; m=(int(b[4])-1)*int(b[2]//15)+1; near=(-160,-190,62,3) if e['id']=='ammaisan' else (118,-70,75,4); g0=float(z.at(*o,False)); e['args']['base']=[x0,y0,15,n,m,[int(round(float(z.at(o[0]+x0+15*i_,o[1]+y0+15*j_,False))-g0-(near[3] if np.hypot(o[0]+x0+15*i_-near[0],o[1]+y0+15*j_-near[1])<near[2] else 0))) for i_ in range(n) for j_ in range(m)]]
            rows[i]=json.dumps(e,ensure_ascii=False)+','
    open('landmarks.json','w').write('\n'.join(rows)); print('towers',len(A))
def mai():
    t=T(); L=dict(roof='pal',steps=1,base=.9)
    F=-133; at=frame([-149.8,-183.6],F); Z=dict(top=-95.,hall=-100.5,mid=-104.6)
    t.h('158176940',3,3,name='탑사 대웅전',roof='pal',steps=3,orn=3,turn=F,base=1.,col=3.6,flat=False); t.h('1525217588',3,1,turn=127,roof='mat',steps=0,base=.6); t.h('1525217589',1,1,turn=135,roof='mo',square=True,steps=1,front='R',back='R',side='R',base=.6,col=3.2)
    lv=[[*at(l,f),r,z] for l,f,r,z in((-10,-19,13,-97.),(6,-19,12,-97.),(-12,-2,14,-102.5),(4,0,12,-103.),(-10,13,12,-107.5),(8,13,12,-108.),(-8,28,14,-110.5),(6,30,11,-111.5),(-8,45,14,-113.5),(-10,61,13,-116.5))]
    dk=[(ring(at,-15,10,-27,-12.5),Z['top']),(ring(at,-17,12,-12.5,8),Z['hall']),(ring(at,-15,14,8,17),Z['mid'])]
    D=dict(name='마이산 탑사',origin=dict(lat=35.76028,lon=127.413446),around=[[35.758573,127.411619,52],[35.75835,127.4113,24]],style='sa',soil=True,face=F,level=lv,decks=[dict(ring=r,z=z,wall='field') for r,z in dk],
     yard=[[at(-19,-26),at(13,-26),at(14,18),at(12,40),at(4,70),at(-17,72),at(-20,40)]],
     works=[dict(id='mts-st1',name='대웅전 앞 계단',make='stairs',at=at(1.5,8),turn=F,args=dict(w=3.,h=4.1),z=Z['hall']),dict(id='mts-st2',name='탑사 계단',make='stairs',at=at(6,17),turn=F,args=dict(w=3.,h=5.),z=Z['mid'])],halls=t.H); save('마이산 탑사','tapsa',D); towers(at,lv,dk)
    t=T(); t.h('158176942',5,3,name='은수사',steps=2,orn=0,turn=-130,**{k:v for k,v in L.items() if k!='steps'}); t.h('158176937',3,2,turn=-131,**L); t.h('1525217593',3,3,turn=-135,**L); t.h('158176941',3,2,turn=-113,**{**L,'roof':'mat'}); t.h('1525217590',3,2,turn=-121,**{**L,'roof':'mat'}); t.h('1525217591',3,3,turn=-63,**{**L,'roof':'mo'},square=True); t.h('158176938',6,3,turn=-80,roof='pal',steps=0,base=.6,**P)
    save('은수사','eunsusa',dict(name='은수사',origin=dict(lat=35.76028,lon=127.413446),around=[[35.7594,127.414608,62]],style='sa',soil=True,face=-130,halls=t.H))
def giam():
    import land; z=land.Relief(36.396866,129.145445,450,FOOT,hill=True); v=np.array([.59,.81]); r=np.array([.81,-.59]); peak=np.array([395.,495.]); c=peak-v*60; q=lambda l,f:(r*l-v*(f-60)).round(1).tolist()   # l to the right and f towards the temple from the summit, as seen from its court
    ax=np.arange(-180,211,30.); zc=float(z.at(*c)); b=[int(round(float(z.at(c[0]+x,c[1]+y))-zc)) for x in ax for y in ax]; g=lambda p:float(z.at(*(c+p)))-zc
    ringp=[q(*p) for p in((-108,40),(-104,78),(-84,94),(-62,98),(-46,90),(-34,102),(0,108),(24,104),(36,92),(62,100),(70,120),(82,140),(100,146),(118,160),(140,162),(152,140),(140,110),(112,84),(90,40),(64,6),(20,-16),(-40,-12),(-92,8))]
    T_=[[*(p:=np.array(q(l,f))).tolist(),round(ab-zc-g(p),1),s] for l,f,ab,s in((-88,62,212,18),(-72,68,226,20),(-52,62,232,20),(-38,40,236,24),(-14,80,256,21),(8,82,268,22),(0,50,268,30),(26,72,260,19),(46,66,246,22),(56,40,240,26),(70,112,216,15),(84,118,212,14),(104,134,192,12),(126,144,180,11),(140,146,172,8))]
    e=dict(id='juwang-giam',name='기암',make='horn',**{'from':['tour-126020',*c.round(1).tolist()]},face=-90,beyond=20,args=dict(ring=ringp,tops=T_,base=[-180,-180,30,len(ax),len(ax),b],cell=4.,seed=11,rough=1.7,power=6.),r=50,turn=-90,lat=round(36.396866+c[1]/110574,7),lon=round(129.145445+c[0]/(111320*np.cos(np.radians(36.396866))),7)); print('tops',[t[2] for t in T_])
    s=open('landmarks.json').read(); rows=[l for l in s.split('\n') if '"juwang-giam"' not in l]; i=next(i for i,l in enumerate(rows) if '"sunmaisan"' in l); rows.insert(i+1,json.dumps(e,ensure_ascii=False)+','); open('landmarks.json','w').write('\n'.join(rows)); json.load(open('landmarks.json'))
if __name__=='__main__': [globals()[n]() for n in(sys.argv[1:] or ['sinheung','daejeon','gangcheon','samhwa','naejang','mai','giam'])]
