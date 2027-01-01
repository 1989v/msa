"""Chilgung beside the Blue House, read off the site plan of its repair works: positions in plan pixels, laid on the mapped outlines"""
from han import *
S0,S1=7.82415091e-02-2.44948700e-02j,-2.01539570e+02+1.06006263e+02j; K=12.2; R=-107.4
def m(x,y): c=S0*complex(x,-y)+S1; return [round(c.real,2),round(c.imag,2)]
def chilgung(H_,X_):
    A=dict
    def hall(id,name,cx,cy,w,d,F,nx,ny,roof='mat',*also,wood=None,ov=1.15,**v):
        """centre and wall-to-wall size in plan pixels; F: the side it faces"""
        h=House(m(cx,cy),F,F,wood); h.H,h.X=H_,X_; x=1.25 if roof=='mat' else ov; bar=lambda cx_,cy_,w,d,to,nx,ny,roof,**k:(lambda e,o:h.bar(cx_-w/2-(e if to in'SN' else o),cx_+w/2+(e if to in'SN' else o),cy_-d/2-(o if to in'SN' else e),cy_+d/2+(o if to in'SN' else e),to,nx,ny,roof,ov=ov,**k))(1.25 if roof=='mat' else ov,ov)
        h.add(id,name,bar(0,0,w/K,d/K,'S',nx,ny,roof,**v),*[bar(*[q/K for q in a[:4]],*a[4:8],**{**dict(base=v.get('base',.5),col=v.get('col',2.6)),**(a[8] if len(a)>8 else {})}) for a in also],flat=False)
    dan=A(paint='dan',head='',wood=None); W=R-7.3; Z=R+3.5
    shrine=A(front='OOO',core='D',side='WSS',back='SSS',steps=0,base=1.05,col=3.15,orn=3,**dan)
    hall('ch-yuk','육상궁·연호궁',1361,416.5,116,77,R,3,3,stair=3,**shrine); hall('ch-jeo','저경궁',409.5,193.5,103,87,W,3,3,stair=1,**shrine); hall('ch-dae','대빈궁',551.5,212,114,88,W,3,3,stair=1,**shrine); hall('ch-seon','선희궁·경우궁',695.5,234.5,107,86,W,3,3,stair=1,**shrine); hall('ch-deok','덕안궁',658,424,109,87,W,3,3,stair=3,**shrine)
    hall('ch-bae','배각',1358.5,629.5,95,33,R,3,1,front='OOO',back='OOO',side='O',base=.35,col=2.75,stair=0,**dan)
    ian=A(back='SSSSS',side='S',base=.5,col=2.55,stair=0,**dan); hall('ch-ian1','이안청',1251,582,128,38,R+90,5,1,front='NNNNN',**ian); hall('ch-ian2','이안청',1463.5,582,128,35,R-90,5,1,front='NNNNN',**ian); hall('ch-ian3','이안청',545.5,539,90,33,W+90,3,1,front='NNN',**{**ian,'back':'SSS'})
    def gate(id,name,cx,cy,w,d,F,l,h,ends='GG',back='O',mid='G'):
        """three-bay gate with a taller middle"""
        c=w*.36; s=(w-c)/2; q=A(paint='dan',head='',base=.25,back=back,side='W'); hall(id,name,cx,cy,c,d,F,1,1,'mat',*[(e*(c+s)/2,0,s,d,'S',1,1,'mat',{**q,'front':f,'col':l,'stair':0}) for e,f in((-1,ends[0]),(1,ends[1]))],front=mid,col=h,stair=0,ov=.95,**q)
    gate('ch-jung','',1354.5,723,82,26,R,2.7,3.25,'OO',mid='O'); gate('ch-seo','',632.5,627,80,24,W,2.7,3.25,'OO',mid='O'); gate('ch-nae','',653.5,961,87,33,R,2.8,3.4); gate('ch-dong','',1191,922,84,32,R,2.7,3.3); gate('ch-oe','외삼문',651,1661.5,135,44,R-1,3.1,3.9,'WG')
    hall('ch-su','수복방',789,895.5,216,33,R,8,1,paint='red',head='',front='DNDNNDND',back='WNWNNWNW',side='W',base=.5,col=2.6,stair=0)
    old=A(wood='aged'); hall('ch-naeng','냉천정',1007,670,126,54,R,5,2,'pal',front='DDDDD',side='ND',back='NWNWN',base=.95,col=2.65,stair=1,**old)
    hall('ch-sam','삼락당',870.5,1137.5,214,63,Z,7,2,'pal',front='DDNDDDN',back='NWNNWNN',side='DN',base=.8,col=2.75,stair=1,**old)
    hall('ch-song','송죽재·풍월헌',1060,1338,263,84,Z,10,3,'pal',(-105,-98,64,118,'W',3,2,'mat',A(front='NDN',back='NWN',side='W')),front='O'*10,core='D',side='WDN',back='NDNWDNNDWN',base=.85,col=2.8,stair=3,**old)
    hall('ch-haeng','',973,1645,236,28,Z+180,9,1,'mat',(114,76,28,158,'W',5,1,'mat',A(front='DNDDN',back='SSSSS',side='S')),front='NDNDNNDND',back='S'*9,side='S',base=.4,col=2.4,stair=0,**old)
    hall('ch-saju','',774.5,1315,35,30,R,1,1,front='G',back='O',side='W',base=.15,col=2.5,stair=0,ov=.8,**old); hall('ch-hyeop','',1185,686,27,14,R-90,1,1,front='G',back='O',side='W',base=.1,col=2.2,stair=0,ov=.6,**old)
    wall=lambda h,*q:A(line=[m(*p) for p in q],h=h); ring=lambda *q:[m(*p) for p in q][::-1]
    walls=[wall(2.4,(1313,728),(1188,728),(1187,700)),wall(2.4,(1187,672),(1187,266),(1528,266),(1532,728),(1396,728)),wall(2.6,(1187,266),(1187,160)),wall(2.6,(500,609),(400,390),(256,68),(806,147),(1672,162),(1625,430),(1545,884),(1350,884),(1310,905),(1294,932),(1340,1450),(1364,1636),(1094,1642)),
        wall(2.4,(806,147),(772,400),(738,640),(674,634)),wall(2.4,(591,622),(500,611),(548,700),(590,820),(606,925),(608,958)),wall(2.4,(699,937),(940,935)),wall(2.4,(972,935),(1147,930)),wall(2.4,(1235,926),(1294,932)),wall(2.4,(701,965),(701,1312),(755,1314)),wall(2.4,(794,1316),(866,1317)),wall(2.4,(895,1318),(925,1319)),wall(2.4,(843,1318),(849,1515)),wall(2.6,(606,965),(596,1240),(578,1630)),wall(2.6,(722,1662),(850,1662))]
    decks=[A(ring=ring((1187,264),(1530,264),(1530,737),(1187,737)),z=-1.2,wall='ashlar'),A(ring=ring((345,279),(776,338),(803,176),(284,102)),z=-1.0,wall='ashlar'),A(ring=ring((505,606),(738,638),(776,338),(345,279)),z=-2.0,wall='ashlar'),A(ring=ring((705,1656),(1350,1656),(1296,958),(705,958)),z=-6.6,wall='ashlar'),
        A(ring=ring((936,712),(1073,712),(1073,628),(936,628)),z=-2.4,wall='ashlar')]
    st=lambda id,x,y,F,z,w,h,run:A(id=id,name='',make='stairs',at=m(x,y),turn=round(F,1),z=z,clear=False,args=A(w=w,h=h,run=run))
    works=[st('ch-s1',1354.5,738,R,-1.2,6.4,1.9,2.2),st('ch-s2',540,309,W,-1.0,4.2,1.0,1.7),st('ch-s3',954,957,R+180,-4.7,2.7,1.9,2.4)]
    works=works[:2]
    P_,B_='needleleaved','broadleaved'; pine=((905,205,.9),(795,495,1.),(617,1300,.7),(617,1353,.75),(610,1440,.75),(632,1535,.7),(787,1507,.85),(787,1558,.8),(774,1607,.8),(1235,308,.6),(1110,738,.8),(1140,771,.8),(1264,792,.75)); wide=((858,168,.8),(952,190,.8),(1110,218,.9),(1070,229,.8),(1166,273,.7),(862,276,.9),(944,339,.9),(1122,350,.8),(1066,376,.8),(1122,413,.8),(910,472,.8),(980,497,.8),(1046,506,.7),(1115,590,.7),(1137,640,.7),(882,673,.7),(790,752,.6),(826,752,.6),(926,754,.6),(1172,847,.6),(1317,872,.6),(955,1012,.7))
    path=lambda w,*q:A(line=[m(*p) for p in q],w=w)
    return A(walls=walls,decks=decks,works=works,trees=[[*m(x,y),k,z] for L,k in((pine,P_),(wide,B_)) for x,y,z in L],
        gutters=[path(1.35,(x,612),(x,476)) for x in(1328,1361,1393)]+[path(1.35,(x,712),(x,650)) for x in(1328,1356,1385)]+[path(1.5,(631,640),(620,760)),path(1.5,(650,488),(640,614)),path(1.6,(665,1612),(660,985))],
        channels=[A(ring=ring((988,810),(1093,810),(1092,892),(986,889)),depth=.9)],
        yard=[[m(*p) for p in q] for q in(((1190,268),(1528,268),(1528,726),(1190,726)),((300,120),(800,190),(738,636),(505,604)),((703,965),(1296,965),(1340,1650),(703,1650)),((608,975),(698,975),(698,1640),(590,1640)),((560,690),(740,660),(930,715),(1180,745),(1420,760),(1420,800),(1150,850),(1143,930),(700,933),(610,930)))],
        skip=['way/%d'%i for i in(1059113281,1059113282,1059113283,1059113284,1164809405,1164809406,1164809421,1164809422,1164809423,1164809424,1164809425,1164809426,1216941225,1216941226,1216941227,1216941228)],clear=[[*m(700,1300),16],[*m(1000,1480),20],[*m(1360,500),16],[*m(560,350),18],[*m(1040,850),10],[*m(1130,1150),18]])
