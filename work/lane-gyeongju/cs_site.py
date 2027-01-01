import sys,os; sys.path.insert(0,os.path.expanduser('~/.cache/msa-diorama/tools')); sys.path.insert(0,os.path.expanduser('~/.cache/msa-diorama/lane-gyeongju'))
from regionkit import *; O=json.load(open('../../public/dioramas/tours/tour-126207.json'))['origin']
circ=lambda x,y,r,n=40:[[round(x+r*np.cos(a),1),round(y+r*np.sin(a),1)] for a in np.linspace(0,2*np.pi,n+1)]
C=(20.7,41.2); lp=np.array([(-1,16),(-1,26),(-4,34),(-2,46),(2,57),(14,63),(35,63),(45,49),(50,42),(48,35),(41,24),(26,18),(7,13),(-1,16)],float)
from shapely.geometry import LineString,Polygon,Point
yd=Polygon(circ(*C,22)).union(LineString(lp).buffer(3.4)).union(LineString([(-20,-4),(-11,7),(-1,16)]).buffer(3)).simplify(.4); yd=[[round(x,1),round(y,1)] for x,y in yd.exterior.coords]
gap=[p for p in circ(*C,18.5,60)]
B=lambda x,y,w,d,t,*c:[x,y,w,d,t,list(c)]
beds=[B(110,64,18,0,0,'bloomp','bloomr','bloomv'),B(128,62,15,0,0,'bloomy','bloomw','bloomy'),B(120,44,9,0,0,'bloomr','bloomp'),B(148,64,16,0,0,'bloomv','bloomp','bloomw'),B(146,42,12,0,0,'bloomr','bloomy'),B(108,29,10,0,0,'bloomw','bloomp'),B(166,40,11,0,0,'bloomy','bloomr'),B(134,88,13,0,0,'bloomp','bloomv')]
save('첨성대 일원','cheomseongdae',dict(name='첨성대 일원',origin=O,zones=[[[-92,-14],[84,-14],[84,128],[-92,128]]],style='minga',soil=False,face=-90,yard=[yd],
  works=[dict(id='csd-fence',name='첨성대 둘레 울타리',make='paling',at=[0,0],turn=-90,clear=False,args=dict(ring=gap)),*[dict(id=f'csd-bed{i}',name='동부사적지 꽃밭',make='beds',at=b[:2],turn=-90,clear=False,args=dict(at=[[0,0,*b[2:]]],step=.7,seed=6+i)) for i,b in enumerate(beds)]],
  trees=[[-6,72,'needleleaved',1.2],[-14,60,'needleleaved',1.0],[58,72,'needleleaved',1.2],[64,58,'broadleaved',.7],[62,22,'needleleaved',1.1],[54,12,'broadleaved',.7],[-14,30,'broadleaved',.7],[2,82,'broadleaved',.7],[30,84,'needleleaved',1.2],[44,80,'broadleaved',.8],[70,40,'needleleaved',1.2]]))
Z=[[[-222,132],[-160,118],[-140,146],[-50,150],[-35,158],[230,164],[300,150],[450,40],[450,450],[-60,450],[-50,215],[-75,240],[-222,230]]]
save('인왕동·황남동 마을','inwang-dong',dict(name='인왕동·황남동 마을',origin=O,zones=Z,style='minga',soil=False,face=-90,village=dict(max=420,share=.86,thatch=0)))
json.dump(dict(main='cheomseongdae',dist=27,sides=[-24,24,-38],grass=[[20,41,90]],rises=[.10,.16],infill=False,towers=False,low=True,suburbs=3200,skip=['way/854319624','way/372148535']),open('sites/tour-126207.json','w'),indent=1)
