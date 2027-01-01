import sys; sys.path[:0]=[__file__.rsplit('/',1)[0],'.']
from han import *
N_,B_='needleleaved','broadleaved'
def unhyeon():
    F=-74.3; t=House([0,0],F,F); b=t.bar; O=dict(floor=0)
    t.add('uh-iro','이로당',b(-13.1,10.5,3.4,14,'S',8,3,'pal',front='O'*8,core='D',base=.95,col=3.0,stair=3,side='DDW'),
        b(-12.95,-4.2,-10.4,8,'W',6,3,'woo',base=.95,col=3.0,front='DDNDDN',back='DDDDDD',side='N'),b(2.4,10.35,-10.4,8,'E',6,3,'woo',base=.95,col=3.0,front='NDNDND',back='DDDDDD',side='N'),b(-9.5,6.4,-10.25,-2.8,'N',6,2,'mat',base=.95,col=3.0,front='NDNNDN',back='DDDDDD'))
    t.add('uh-bridge','',b(3.9,8.1,12.6,21,'W',3,1,'mat',ov=.75,base=.6,col=2.15,front='DDD',back='NDN',stair=0))
    t.add('uh-buk','',b(-11.4,10,19.9,27.9,'S',8,2,'pal',base=.7,col=2.6,front='DDNDDNDD',back='NDDNDDND',side='N'),b(8.6,21.6,22.9,28,'S',5,1,'mat',ov=.85,base=.6,col=2.3,front='NDNDN'))
    t.add('uh-norak','노락당',b(-8.6,21.9,32.7,43.4,'S',10,3,'pal',front='O'*10,core='D',base=1.05,col=3.3,stair=3,side='WWW',back='NDNNDDNNDN'),
        b(-8.45,-2.0,35,47.2,'W',4,2,'pal',base=1.05,col=3.0,front='WDWW',back='DDDD',side='DD'),b(15.6,21.75,39,54.6,'W',5,2,'mat',base=1.05,col=2.9,front='DDDDD',back='NWNNW'),b(15.6,21.75,23.1,36,'W',4,2,'mat',base=1.05,col=2.9,front='NDDN',back='NWNN'))
    t.add('uh-jung','',b(-8.4,-2.9,46.6,54.2,'W',3,1,'mat',ov=.9,base=.45,col=2.3,front='WWG',back='WWG',stair=0))
    t.add('uh-haeng','',b(-14,22,53.5,60.7,'S',13,2,'mat',base=.6,col=2.7,front='WDWNWDWWDWNWD',back='DNDDNDDNDDNDD',stair=0),
        b(-20,-15.2,53.6,60.6,'S',1,2,'woo',base=.45,col=2.3,front='N',back='W',side='NW'),b(-17.6,-12.6,53.9,60.3,'S',1,1,'mat',base=.4,col=3.5,front='G',back='O',side='W'))
    t.add('uh-noan','노안당',b(0.2,21.9,64.6,76.2,'S',6,3,'pal',front='O'*6,core='D',base=1.0,col=3.2,stair=3,side='NDO',back='NDNNDN'),
        b(15.4,21.75,60.2,68,'W',3,2,'mat',base=1.0,col=2.9,front='DDN',back='NWN'),b(15.4,21.75,72,81.6,'W',3,2,'pal',base=1.0,col=3.0,front='DDD',back='DDN',side='DD'))
    t.add('uh-mun','',b(-8.4,-4.1,61.2,83.4,'W',8,1,'mat',ov=.8,base=.4,col=2.45,front='WNGWNWGW',back='NWGNDNGN',stair=0))
    t.add('uh-sujik','수직사',b(-53,-19.8,71.4,77.8,'N',12,2,'pal',base=.45,col=2.6,front='DNDDNDDNDDND',back='WNWWNWWNWWNW',stair=0),b(-26.2,-20,74.5,81.6,'E',2,2,'mat',base=.45,col=2.6,front='NN'),b(-52.9,-46.6,74.5,81.6,'W',2,2,'mat',base=.45,col=2.6,front='WW'))
    J=dict(base=.4,col=2.55,stair=0,back='W')
    t.add('uh-gate','정문',b(-54.4,-46.8,41.6,47.6,'W',1,2,'mat',base=.35,col=3.9,front='G',back='G',side='W',stair=0),b(-53.9,-47.2,38.6,42.6,'W',1,2,'mat',front='G',**{**J,'col':2.9}),b(-53.9,-47.2,46.6,50.6,'W',1,2,'mat',front='G',**{**J,'col':2.9}))
    t.add('uh-w1','',b(-53.8,-47.2,5.8,38.9,'E',11,2,'mat',front='DNDWDNDWDND',**J)); t.add('uh-w2','',b(-53.8,-47.2,50.3,72.4,'E',7,2,'mat',front='DNDWDND',**J))
    t.add('uh-yumul','유물전시관',b(-40.9,-21.4,-6.4,2.1,'S',6,2,'mat',base=.6,col=2.9,front='VVVDVV',back='W',stair=0),b(-40.75,-32.3,-3,7,'S',2,3,'mat',base=.6,col=2.9,front='VV') if 0 else b(-40.75,-32.3,-4,7,'W',3,2,'pal',base=.6,col=2.9,front='WWW',back='VVV',side='VV'))
    t.add('uh-yeongno','영로당',b(-14.4,8.2,-27.3,-21.8,'S',8,1,'pal',ov=.95,base=.7,col=2.6,front='DDDDDDDN',back='NWDDNWDN'),b(-14.25,-8.5,-26,-16.2,'E',3,2,'pal',ov=.95,base=.7,col=2.6,front='DDD',back='NWN',side='DN'),b(.8,8.05,-26,-16.2,'W',3,2,'pal',ov=.95,base=.7,col=2.6,front='DDD',back='DDD',side='DD'))
    t.add('uh-yeong2','',b(-12.3,8.3,-38.1,-32,'S',10,1,'mat',ov=.9,base=.45,col=2.4,front='DNDDGDNDDN',back='W',stair=0))
    t.add('uh-ilgak','',b(-20.9,-18.7,10.6,13.8,'W',1,1,'mat',ov=.75,base=.15,col=2.3,front='G',back='O',side='W',stair=0)); t.add('uh-ilgak2','',b(-11.6,-9.6,28.7,31.9,'W',1,1,'mat',ov=.7,base=.15,col=2.1,front='G',back='O',side='W',stair=0))
    t.add('uh-booth','',b(-45.4,-42.6,47.9,51.3,'E',1,1,'mat',ov=.6,base=.2,col=2.2,front='N',stair=0))
    t.line((29.1,84.3),(-54.3,84.9),(-54.2,72.6)); t.line((-54.4,5.6),(-54.9,-11.4),(-18.1,-12.4),(-18.4,-42),(17.8,-41.8),(19.2,-9.4),(34.3,-2.9),(32.3,15.4),(30.9,42.7),(29.9,59.7),(29.1,84.3)); t.line((-18.1,-12.6),(19.1,-12.6))
    t.line((-19.8,53.6),(-19.8,1.)); t.line((-10.6,27.),(-10.6,33.4)); t.line((-6.2,83.2),(-6.2,84.4)); t.line((21.6,30),(31.6,30)); 
    c=lambda i,a,b_,h=3.1:dict(id=f'uh-ch{i}',name='굴뚝',make='stack',at=t.at(a,b_),turn=F,args=dict(h=h,w=.95))
    D=dict(name='운현궁',origin=dict(lat=37.5764588036,lon=126.9871421746),precinct=['way/771236312'],around=[[37.57618,126.98714,75]],style='minga',soil=False,face=F,only=['tagged'],extra=t.X,skip=['relation/8815075','way/414771660','way/414771658','way/634120499','way/709490447','way/709490449','way/414771659','way/634120501','way/634120502','way/768422581'],
        yard=[[t.at(*p) for p in((-54,-11),(-18,-12),(-18.2,-41.8),(17.6,-41.6),(19,-9),(24,-6),(25,84),(-54,84.6))]],lawn=[[t.at(*p) for p in((24.6,-6),(34,-2.6),(32,15.4),(30.6,42.7),(29.6,59.7),(28.9,84),(25.4,84),(25,30))]],
        walls=t.walls,works=[dict(id='uh-yanggwan',name='운현궁 양관',make='chateau',at=t.at(42.9,45.2),turn=-77.6,args=dict(w=24.4,d=23.2,px=.9)),c(1,-3.2,-1.6,5.2),c(2,-16.2,11.5),c(3,13.2,62.4,3.6),c(4,-10.2,72),c(5,-.6,34,0) if 0 else c(5,23.6,40,3.4)],
        trees=t.tree((-14.6,66.5,B_,1.5),(-23.5,9.5,B_,1.35),*[(-17.2+.8*(i%2),18.5+5.2*i,N_,.55) for i in range(7)],(-36,32,B_,.8),(-35,40,B_,.75),(-33,52,B_,.8),(-15,75,N_,.6),(-12.5,79,N_,.65),(-17,80.5,N_,.6),(-2,79.5,B_,.8),(-1.5,82,N_,.6),
            *[(27.4+1.4*(i%3-1),-2+7.4*i,(B_,N_,B_)[i%3],(1.2,1.1,1.35)[i%3]) for i in range(12)],(-24,-9,N_,1.),(-44,-8.6,B_,1.1),(-15.5,-20,B_,1.),(13.5,-24,B_,1.2),(14,-36,N_,1.2),(-15.5,-36,B_,1.1),(13.6,-15.5,N_,1.)),halls=t.H)
    save('운현궁','unhyeongung',D); v,w=t.at(-88,78),t.at(-6,36); site('tour-127454',main='노락당',skip=['way/184444070'],view=[*v,52,*w,0],clear=[[*t.at(-60,60),26]])
if __name__=='__main__': [globals()[n]() for n in sys.argv[1:]]
