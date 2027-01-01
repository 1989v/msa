import sys; sys.path[:0]=[__file__.rsplit('/',1)[0],'.']
from han import *
def namsan():
    F=-86; t=House([0,0],F,F); b=t.bar; A=dict; N_,B_='pine','broad'
    G=lambda id,a0,a1,b0,b1,to,name='',**k:t.add(id,name,b(a0,a1,b0,b1,to,1,1,'mat',**{**dict(ov=.75,w=round(max((a1-a0) if to in 'SN' else (b1-b0),2.6)-1.1,2),d=.9,base=.2,col=2.5,front='G',back='O',side='W',stair=0),**k}))
    # main gate, its side house and the painted information board
    D=dict(paint='dan',head=''); t.wood=None
    t.add('ng-gate','남산골한옥마을 정문',b(-5.7,7.9,-3.4,5.1,'N',3,2,'mat',ov=1.7,base=.35,col=4.3,steps=1,between=True,front='OOO',back='OOO',side='W',stair=0,**D),b(-10.5,-5.3,-2.9,3.4,'S',2,1,'mat',ov=1.,base=.35,col=2.8,front='ND',back='NN',**D))
    t.add('ng-board','',b(-3.4,.2,31.2,33.6,'E',1,1,'mat',ov=.75,w=2.5,d=.7,base=.3,col=3.1,front='W',back='W',side='W',stair=0,**D),b(-3.2,0,28.9,31.6,'E',1,1,'mat',ov=.7,w=2.,d=.6,base=.3,col=2.4,front='W',back='W',side='W',**D),b(-3.2,0,33.2,35.9,'E',1,1,'mat',ov=.7,w=2.,d=.6,base=.3,col=2.4,front='W',back='W',side='W',**D))
    # raised pavilion over the pond, its open stage behind
    t.add('ng-cheonu','천우각',b(37.,59,51,61.6,'N',5,2,'pal',ov=1.9,base=.3,col=5.2,stone_col=1.75,orn=3,front='R',back='R',side='R',stair=0,**D))
    # pavilions of the garden
    P=lambda id,name,c,w,n,turn,**k:(t.X.append(dict(id=E+id,rect=[*t.at(*c),w+2.4,w+2.4,0])),t.H.__setitem__(E+id,{**dict(w=w,d=w,nx=1,ny=1,sides=n,roof='moim',col=3.0,base=.5,over=1.35,front='R',back='R',side='R',stair=0,turn=turn,at=t.at(*c)),**k,**({'name':name} if name else {})}))
    P('ng-cheongnyu','청류정',(-37.2,132.9),5.4,6,-86,front='R'); P('ng-gwaneo','관어정',(-31.2,207.3),4.,4,-45); P('ng-pigeum','피금정',(94.5,161.4),3.2,4,-41); P('ng-mangbuk','망북루',(8.4,326.8),8.6,6,94,stone_col=1.5,col=5.2,over=1.6); P('ng-mo','',(-41.1,284.4),2.6,4,-86,col=2.6,over=.95)
    # the music hall: a gate range, two wings and the hall round a court
    t.add('ng-gugak','서울남산국악당',b(5.6,27.4,123.2,131.6,'N',7,2,'pal',ov=1.3,base=.45,col=3.0,front='WNDGDNW',back='DDDGDDD',side='W'),b(14.1,18.9,122.9,131.9,'N',1,2,'mat',ov=1.25,base=.45,col=4.1,front='G',back='G',side='W'),b(20.2,27.6,130,143,'W',4,2,'pal',ov=1.2,base=.45,col=2.9,front='DDDD',back='NWWN',side='DD'))
    t.add('ng-gugak2','',b(-2.4,4.1,124.6,148.2,'E',9,2,'mat',ov=1.15,base=.45,col=2.9,front='DDNDDDNDD',back='NWNNWNNWN'))
    t.add('ng-gugak3','',b(-3.6,7.4,146.6,162,'E',5,3,'pal',ov=1.4,base=.8,col=3.5,front='DDDDD',back='NWNWN',side='DDD'),b(5.5,20,146.4,156.4,'N',5,3,'mat',ov=1.3,base=.8,col=3.2,front='DDDDD',back='WNNNW'),b(18,30.6,147,160.7,'N',4,3,'pal',ov=1.4,base=.8,col=3.6,front='DDDD',back='NWWN',side='DDD'))
    t.add('ng-gugak4','',b(28.6,36.1,111.3,122.9,'W',4,2,'pal',ov=1.2,base=.45,col=2.9,front='DDDD',back='NWWN',side='NN'))
    K=lambda id,name,c,w,d,turn,nx,ny,roof='pal',**k:(t.X.append(dict(id=E+id,rect=[*c,w,d,round((turn+180)%180-90,2)])),t.H.__setitem__(E+id,{**dict(at=list(c),w=w-3.4,d=d-3.4,nx=nx,ny=ny,roof=roof,over=1.7,steps=0,paint='plain',base=.9,col=3.8,turn=turn,front='D'*nx,back='D'*nx,side='D'*ny),**k,**({'name':name} if name else {})}))
    K('hk-s','',(107.4,33),31,10.3,69,9,2,col=3.3); K('hk-w','한국의집',(111.2,55),20,17,-21,6,4,col=4.4); K('hk-n','',(137,57),36,14,-112,11,3,col=3.9); K('hk-e','',(142.5,39.5),20,12.4,158,6,3,col=3.5)
    t.add('hk-a','',b(109.9,126,1.4,10.6,'S',5,2,'pal',ov=1.4,base=.5,col=3.0,front='DDDDD',back='NDDDN',side='DD')); t.add('hk-b','',b(90.4,107,6.2,13.2,'N',5,2,'pal',ov=1.2,base=.5,col=2.9,front='DDDDD',back='NWNWN',side='NN'),b(90.5,96,-.1,9.,'E',3,1,'mat',ov=1.,base=.5,col=2.7,front='DDD',back='NWN'))
    # offices beside the gate, the thatched shed on the square
    t.wood='aged'
    t.add('ng-off1','',b(-21,-13.6,16.4,28.4,'E',4,2,'pal',front='DDDN',back='NWWN',side='N',base=.4)); t.add('ng-off2','',b(-20.8,-13,32.4,45.3,'E',4,2,'pal',front='DDDN',back='NWWN',side='N',base=.4))
    t.add('ng-shed','',b(14.4,28.4,83.6,89.7,'N',5,2,'mat',ov=.9,base=.35,col=2.6,front='O',back='O',side='O',stair=0))
    t.add('ng-mo2','',dict(b(0,9,0,5,'S',3,1,'mat',ov=.9,front='DDD'),at=t.at(131.9,191),turn=-50))
    # the great court: its gate and the long west range
    t.add('ng-mun','',b(79.1,83.8,76.4,82.4,'W',1,2,'mat',ov=1.,w=4.,base=.3,col=3.5,front='G',back='G',side='W',stair=0))
    t.add('ng-haeng','',b(79.7,87.3,44.6,72,'E',10,2,'pal',ov=1.25,base=.55,col=2.8,front='DDNDDDDNDD',back='SSSSSSSSSS',side='SS',stair=3))
    t.add('ng-samu','남산골한옥마을 운영사무소',b(73.6,85.4,98.7,106,'N',4,2,'pal',front='DDDN',back='NWWN',side='N',base=.5))
    # house of the Yun family: four sides round a court
    t.add('ng-yun','옥인동 윤씨 가옥',b(81.4,104.9,19.9,26.9,'S',8,2,'pal',ov=1.2,head='',base=.95,col=3.0,front='DDDOOODD',core='D',back='SSSSSSSS',side='SS'),b(81.3,87.5,21.2,36.3,'E',5,2,'woo',ov=1.1,base=.95,col=2.75,front='DDDDN',back='SSSSS',side='SS'),b(98.6,104.8,21.2,36.3,'W',5,2,'woo',ov=1.1,base=.95,col=2.75,front='DDDDN',back='SSSSS',side='SS'),b(85.6,100.5,31.9,36.3,'N',5,1,'mat',ov=.95,base=.6,col=2.55,front='DDNGD',back='SSSGS'))
    # memorial house: the long body, two joining corridors, two outer wings and the shrine behind
    t.add('ng-jaesil','제기동 해풍부원군 윤택영 재실',b(125.4,132.1,21.3,46.9,'W',9,2,'pal',ov=1.15,base=1.,col=3.0,front='DDDOOODDD',core='D',back='DNDDDDDND',side='DD',stair=3),b(115.4,127.3,28.35,31.85,'S',5,1,'mat',ov=.7,base=.7,col=2.45,front='DDDDD',back='NDDDN'),b(115.4,127.3,37.15,40.75,'N',5,1,'mat',ov=.7,base=.7,col=2.45,front='DDDDD',back='NDDDN'),b(111.5,116.9,21.4,31.9,'E',4,1,'pal',ov=1.05,base=.7,col=2.65,front='DDDN',back='SSSS',side='S'),b(111.6,117,37.1,47,'E',4,1,'pal',ov=1.05,base=.7,col=2.65,front='NDDD',back='SSSS',side='S'))
    t.add('ng-sadang','사당',b(136.7,141.3,27.9,39.7,'W',3,1,'mat',ov=.95,base=1.2,col=2.8,front='DDD',back='SSS',side='S',stair=1))
    # house of the Min family
    t.add('ng-min','관훈동 민씨 가옥',b(125.3,136.3,62.1,83.6,'W',8,4,'pal',ov=1.35,base=1.,col=3.3,front='ODOOOOOO',core='D',back='DNDDNDDN',side='WDDW',stair=3),b(114.6,128.5,62.2,70.8,'S',5,3,'mat',ov=1.25,base=1.,col=3.1,front='OOOOO',core='D',back='NDDDN'),b(112.6,116.5,56.7,77.7,'E',8,1,'mat',ov=.85,base=.55,col=2.55,front='NDNDDGDN',back='SSSSSGSS',side='S'))
    t.add('ng-byeol','',b(138.3,144.7,63.3,73.2,'E',4,2,'pal',front='DDDN',back='NDDN',side='D',base=.75))
    t.add('ng-sarang','',b(124.3,139.8,91.7,99.5,'S',6,3,'pal',ov=1.25,base=.95,col=3.1,front='DOOODD',core='D',back='NDDDDN',side='NDN',stair=3),b(124.5,131.6,89.9,95.5,'N',2,2,'pal',ov=1.15,base=.5,col=3.5,stone_col=.9,front='DD',back='DD',side='DD'))
    # house of the master carpenter
    t.add('ng-lee','삼각동 도편수 이승업 가옥',b(97,104.4,88.8,100.8,'W',5,2,'pal',ov=1.2,base=.95,col=3.05,front='DDOOD',core='D',back='NDDDN',side='DD',stair=1),b(92.4,106.8,88.7,93.1,'S',6,1,'mat',ov=.85,base=.7,col=2.6,front='DDDDDD',back='NWNNWN'))
    t.add('ng-lee2','',b(94,102,103.3,110.9,'W',3,2,'pal',ov=1.15,base=.9,col=2.9,front='DDD',back='NWN',side='DD',stair=1),b(100,103.9,104.4,108.6,'E',2,1,'mat',ov=.75,base=.6,col=2.4,front='NG',back='W'))
    # house of the guard officer
    t.add('ng-kim','삼청동 오위장 김춘영 가옥',b(122.8,135.1,109.9,115.1,'S',5,2,'pal',ov=1.,base=.9,col=2.95,front='NDOOD',core='D',back='SSNNS',side='DD',stair=1),b(122.8,128.3,111,125.6,'E',6,1,'woo',ov=1.,base=.75,col=2.6,front='DDDDNG',back='SSSSSG',side='S'),b(123.9,132.9,121.1,126.3,'N',4,1,'mat',ov=1.,base=.75,col=2.6,front='DDDN',back='DDSS',side='S'))
    # small gates in the walls
    G('ng-g1',77.2,79.9,34.6,37.5,'W'); G('ng-g2',85.4,88.4,41.2,43.4,'S'); G('ng-g3',105.6,107.9,42.6,46.4,'W'); G('ng-g4',108,110,46.3,48.5,'S'); G('ng-g5',111.2,112.9,54.1,56.3,'N',col=2.2); G('ng-g6',87.6,90.7,85.9,88.1,'N'); G('ng-g7',115.8,117.8,86.3,88.4,'N'); G('ng-g8',137.5,139.6,86.4,88.3,'N'); G('ng-g9',109.7,114.4,112.4,115.6,'S',ov=.85,col=2.9,d=1.4); G('ng-g10',129.2,133.1,12.4,15.1,'N'); G('ng-g11',111.,112.4,33.2,35.1,'W',ov=.55,col=2.2)
    t.line((111.6,31.9),(111.6,37.1)); 
    c=lambda i,a,b_,h=2.6:dict(id=f'ng-ch{i}',name='굴뚝',make='stack',at=t.at(a,b_),turn=F,args=dict(h=h,w=.85))
    circ=lambda a,b_,r,n=20:[t.at(a+r*np.cos(x),b_+r*np.sin(x)) for x in np.linspace(0,2*np.pi,n,endpoint=False)]
    sk=[W+x for x in '369953103 369953104 369953106 369953108 369965841 369965861 369965863 369965865 369965867 369965868 369965869 369965870 369965872 369965873 369965877 369965878 369965879 369965881 369965883 369965884 369965885 369965886 369965887 369965888 369983284 369983285 383600178 383600179 383600180 383600181 383600182 383600183 383600184 383600185 1270254394'.split()]+[f'way/7684357{i}' for i in range(55,78)]+['way/273638931','way/369965880','way/369965866','relation/5497987','relation/15341796','relation/6070716']
    o=json.load(open('../../public/dioramas/tours/tour-126747.json'))['origin']
    R=np.random.default_rng(5); dots=lambda L:[(a,b_,k,z) for a,b_,k,z in L]
    trees=dots([(48.5,30.5,N_,.8),(51.3,29.2,N_,.7),(50.2,32.6,N_,.75),(66.5,20,N_,1.),(68,28,N_,1.1),(70.4,38,B_,1.2),(33.5,30,N_,1.),(28,36,B_,1.2),(31,22,N_,1.1),(24,28,N_,1.),(16,30,B_,1.1),(20,20,N_,1.1),(36,14,N_,1.),(97.5,62,B_,1.05),(64,63,B_,1.3),(33,64,B_,1.2),(74.5,50,N_,.9),(75,58,N_,.8),(75.2,66,N_,.9),(75,88,B_,.9),(133,51.5,B_,.8),(143,44,N_,.9),(144,24,B_,1.),(143,79,B_,1.1),(120,81,B_,.8),(143.5,96,B_,1.),(143,104,N_,.9),(118,97,B_,.8),(120,101,B_,.8),(125,130,B_,1.),(135,118,B_,.8),(90,97,B_,.8),(89,110,B_,.8),(105.6,112,N_,.7),(122,16.5,B_,.8),(140,17,B_,1.)])
    D=dict(name='남산골한옥마을',origin=dict(lat=o['lat'],lon=o['lon']),precinct=['relation/5498014'],around=[[37.560217,126.994620,62]],style='minga',face=F,only=['tagged'],extra=t.X,skip=sk,
        yard=[[t.at(*p) for p in q] for q in(((-17,82),(-3,64),(4,57),(18,56.5),(26,54),(34,51.5),(62,51.5),(63.5,60),(63.5,86),(30,87),(28,98),(-11,98)),((79,43),(106.5,43),(106.5,55),(112,56),(112,88),(108.5,86.5),(82,86.5),(80,82)),((77.5,14),(106,17),(106,42),(77.5,42)),((107,17),(128,13),(135,13),(147,23),(148,55),(107,55)),((112.5,56),(148,56),(148,87),(112.5,87)),((112.5,88),(148,88),(148,108),(125,108),(125,104),(112.5,104)),((86.5,87.5),(108,87.5),(108,114),(90,114),(86.5,110)),((109,88),(112,88),(112,114.5),(109,114.5)),((118.8,109),(147,109),(134,134.6),(118.8,134.6)),((74,87),(86,84),(86,108),(74,108),(66,97)),((4.4,132),(20,132),(20,146),(4.4,146)))],
        paved=[[t.at(*p) for p in((-22,8),(8,8),(12,24),(15,48),(9,51),(2,36),(-10,30),(-13,10))],[t.at(*p) for p in((62.8,14),(78,16),(78,43),(79,84),(64,84),(64,50))],[t.at(*p) for p in((-1,113),(28,113),(28,122.8),(-1,122.8))]],
        lawn=[[t.at(*p) for p in((142,20),(147.5,24),(147.8,54.5),(142.5,54.5))],[t.at(*p) for p in((113,99.6),(123,100.5),(123,103.6),(113,103.6))]],
        slab=[circ(36,278,7.5)],walls=t.walls,bank=1.3,decks=[dict(ring=circ(50,31,4.2,14)[::-1],z=2.55,wall='field'),dict(ring=[t.at(*p) for p in((31,107.5),(61,107.5),(61,97.6),(31,97.6))],z=7.0,wall='field')],
        works=[c(1,109.7,27.5),c(2,123.4,52,2.8),c(3,106.6,97),c(4,104.9,111.8),c(5,142,86,2.4),c(6,121.2,118.5),dict(id='ng-seats',name='',make='stairs',at=t.at(46,97.6),turn=94,z=7.0,args=dict(w=30,h=3.4,run=11.)),dict(id='ng-stage',name='',make='boards',at=t.at(50.1,66.4),turn=94,args=dict(w=13.6,d=8.8,h=1.75))],
        trees=t.tree(*trees),halls=t.H)
    save('남산골한옥마을','namsangol',D); v,w=t.at(90,101),t.at(121,64)
    p='sites/tour-126747.json'; __import__('os').path.exists(p) or open(p,'w').write('{}'); site('tour-126747',main='관훈동 민씨 가옥',view=[*v,27,*w,1])
if __name__=='__main__': [globals()[n]() for n in sys.argv[1:]]
