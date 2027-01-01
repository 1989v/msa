import sys; sys.path[:0]=[__file__.rsplit('/',1)[0],'.']
from han import *
def cheongwadae():
    A=dict; L=lambda at,*p:[at(*x) for x in p]; H_,X_={},[]
    def on(C,F,wood=None): h=House(C,F,F,wood); h.H,h.X=H_,X_; return h
    st=A(paint='stone',head='',tile='blue',steps=2,between=True,ridge='plaster',gable='brickred')
    # main building: two storeys under one roof, a porch, two wings with their gables to the front
    m=on([-20.35,130.25],-83); bg=1.3
    m.add('cw-bon','청와대 본관',m.bar(-30.9,29.1,-43.2,-9.6,'S',11,5,'pal',ov=3.7,base=bg,col=9.5,floor=4.9,below='D',front='J'*11,back='J'*11,side='JJJJJ',cr=.46,orn=5,stair=0,**st),
        m.bar(-10.9,9.1,-14.4,1.2,'S',3,2,'pal',ov=2.3,base=bg,col=4.9,front='O',back='O',side='O',cr=.42,orn=5,stair=3,**{**st,'steps':1}),
        m.bar(-31.5,26.5,-57,-42,'N',11,3,'pal',ov=2.,base=bg,col=4.8,front='J'*11,back='W'*11,side='WJW',cr=.36,**{**st,'steps':1}))
    wing=lambda a0,a1,to:m.bar(a0,a1,-16.6,16.6,to,7,5,'pal',ov=3.3,base=bg,col=5.7,front='J'*7,back='J'*7,side='JJJJJ',cr=.42,orn=5,stair=0,**st)
    m.add('cw-se','세종실',wing(-57.2,-32.2,'E'),m.bar(-40,-28,-32,-19,'S',3,3,'mat',ov=1.6,base=bg,col=4.6,front='JJJ',cr=.36,**{**st,'steps':1}))
    m.add('cw-ch','충무실',wing(30.4,55.4,'W'),m.bar(26,38,-32,-19,'S',3,3,'mat',ov=1.6,base=bg,col=4.6,front='JJJ',cr=.36,**{**st,'steps':1}))
    # residence: a long house with a cross wing and a west range, the guest house in the garden, the gate
    bl=A(tile='blue',ridge='plaster'); g=on([153,234.2],-100)
    g.add('cw-gwan','관저',g.bar(-.5,65,0,20.4,'S',19,5,'pal',ov=1.7,base=.75,col=3.5,front='DWDWDWDWDWDWDWDWDWD',back='WNWNWNWNWNWNWNWNWNW',side='WNWNW',stair=0,**bl),
        g.bar(49.2,65.2,3,23.6,'W',5,4,'pal',ov=1.7,base=.75,col=3.5,front='DWDWD',back='WNWNW',side='WDDW',**bl),g.bar(-.3,23.2,12,54.6,'E',12,6,'pal',ov=1.7,base=.75,col=3.5,front='DWDWDWDWDWDW',back='WNWNWNWNWNWN',side='WDDDDW',**bl))
    c=on([203.2,178.4],79.5); c.add('cw-cheongan','청안당',c.bar(-5.5,5.5,-4.4,4.4,'S',3,2,'pal',ov=1.35,base=.6,col=2.9,front='DDD',back='WDW',side='DD',rail=True,**bl))
    i=on([216.8,194.4],-10.4); i.add('cw-insu','인수문',i.bar(-4.9,4.9,-4.9,4.9,'S',3,2,'mat',ov=1.3,base=.2,col=4.1,front='OOO',back='WGW',side='WW',stair=0,**bl),i.bar(-9.6,-3.4,-4.2,4.2,'S',2,2,'mat',ov=1.1,base=.2,col=3.,front='WW',back='WW',**bl),i.bar(3.4,9.6,-4.2,4.2,'S',2,2,'mat',ov=1.1,base=.2,col=3.,front='WW',back='WW',**bl))
    # Sangchunjae and Chimnyugak
    s=on([221.8,69.1],-103); s.add('cw-sang','상춘재',s.bar(-.4,19,-1.4,11.4,'S',7,4,'pal',ov=1.4,base=.8,col=2.95,front='DDDDDDD',back='NWNWNWN',side='WNNW',stair=0),s.bar(12.9,25.7,-3.4,16.9,'E',7,4,'pal',ov=1.4,base=.8,col=2.95,front='DDDDDDD',back='DDNWNWN',side='DDDD'),s.bar(5,10.6,-10.4,3,'W',4,2,'mat',ov=.9,base=.8,col=2.5,front='WNWN',back='WNWN'))
    t=on([305.4,130.7],-77,'aged'); t.add('cw-chim','침류각',t.bar(-.4,13,3.8,12.2,'S',5,2,'pal',ov=1.1,base=.7,col=2.75,front='DDDDD',back='NWNWN',side='DW',stair=0),t.bar(-.4,7.6,-.4,9,'W',4,2,'pal',ov=1.1,base=.7,col=2.75,front='DDNW',back='WNWN',side='NW'),t.bar(7,15.2,6,15.2,'E',4,3,'pal',ov=1.1,base=.7,col=2.75,front='SSNS',back='SNSS',side='SSS'))
    o=on([243,240],-100); X_.append(dict(id=E+'cw-oun',rect=[243,240,6.4,6.4,-10])); H_[E+'cw-oun']=dict(at=[243,240],w=3.1,d=3.1,nx=1,ny=1,roof='moim',steps=1,between=True,paint='dan',col=2.75,base=.5,over=1.75,front='D',back='D',side='D',turn=-100,name='오운정')
    # press centre: one big gable to the front with a porch before it, a drum pavilion and the east gate
    gr=A(paint='stone',head='',steps=0,ridge='plaster',gable='bark'); p=on([318.2,-115.7],-159); f=lambda a,b:p.at(a,b)
    p.add('cw-chun','춘추관',p.bar(-1.2,27.4,-31,1.4,'E',7,5,'mat',ov=2.4,base=.8,col=8.6,floor=4.4,below='N',front='NNNNNNN',back='NNNNNNN',side='WNNNW',cr=.42,stair=0,**{**gr,'steps':1}),p.bar(8,20.4,-.6,9.8,'S',3,2,'pal',ov=1.7,base=.4,col=4.6,front='O',back='O',side='O',cr=.38,stair=1,**{**gr,'steps':1}))
    X_.append(dict(id=E+'cw-drum',rect=[369.4,-130.4,8.4,8.4,25])); H_[E+'cw-drum']=dict(at=[369.4,-130.4],w=4.8,d=4.8,nx=1,ny=1,roof='moim',steps=0,paint='stone',ridge='plaster',col=3.,base=.8,over=1.8,front='O',back='O',side='O',cr=.3,turn=-66)
    q=on([362,-156],-50.6); q.add('cw-cmun','춘추문',q.bar(-2.9,2.9,-2.3,2.3,'S',1,1,'mat',ov=1.1,base=.12,col=3.9,front='G',back='O',side='O',cr=.3,stair=0,**gr),q.bar(-5.4,-1.8,-2.,2.,'S',1,1,'mat',ov=1.,base=.12,col=2.7,front='G',back='O',side='O',cr=.26,**gr),q.bar(1.8,5.4,-2.,2.,'S',1,1,'mat',ov=1.,base=.12,col=2.7,front='G',back='O',side='O',cr=.26,**gr))
    W=[A(id='cw-yeong',name='영빈관',make='guesthall',at=[-104.6,-32.5],turn=-101.5,args={}),
       A(id='cw-jeong',name='정문',make='irongate',at=[10,-68.6],turn=-78,args=dict(w=24.6)),A(id='cw-ymun',name='영빈문',make='irongate',at=[-128,-150],turn=-99,args=dict(w=20,gap=8)),
       A(id='cw-st1',name='',make='stairs',at=m.at(0,24),turn=-83,z=12.35,args=dict(w=9.,h=2.3,run=7.,rail=True)),
       A(id='cw-st2',name='',make='stairs',at=s.at(6.2,20),turn=-103,z=12.3,args=dict(w=2.6,h=3.,run=8.)),A(id='cw-st3',name='',make='stairs',at=t.at(4.7,18),turn=-77,z=26.2,args=dict(w=2.4,h=2.1,run=3.4)),
       A(id='cw-br1',name='',make='bridge',at=[120.6,-14.4],turn=-11,args=dict(l=7.,w=2.4,deep=1.4,arches=1,camber=.35,railing='stone')),A(id='cw-br2',name='',make='bridge',at=[174.8,43.6],turn=-11,args=dict(l=7.,w=2.4,deep=1.4,arches=1,camber=.35,railing='stone')),
       A(id='cw-pod',name='',make='mass',at=[317,-148],turn=0,args=dict(ring=[[x-317,148-y] for x,y in((303.1,144.8),(324.7,135.9),(326.9,140.3),(328.6,140.3),(335.2,156.3),(327.9,158.3),(299.9,151.7))][::-1],h=4.6)),A(id='cw-gh1',name='온실',make='greenhouse',at=[288.5,-50.5],turn=-50,args=dict(w=36,d=12.,h=8.)),A(id='cw-gh2',name='',make='greenhouse',at=[299,-61.5],turn=-50,args=dict(w=36,d=12.,h=8.))]
    P_,B_='needleleaved','broad'; trees=[[*m.at(a,b),P_,z] for a,b,z in((-31,21,.5),(-24,22,.46),(-17,21,.5),(-10.5,22,.44),(10,22,.46),(16.5,21,.5),(23,22,.46),(29,21,.5),(-46,24,.52),(-55,23,.5),(40,24,.5),(52,23,.55),(-62,8,.6),(61,6,.6))]
    trees+=[*[[204+3.2*np.cos(k),13+3.2*np.sin(k),P_,1.05] for k in(.3,1.9,3.4,5.)],[190,30,P_,.8],[214,36,P_,.7],[226,34,P_,.75],[168,-29,P_,.7],[226,-14,P_,.8]]+[[*g.at(a,b),P_,z] for a,b,z in((30,25,.42),(40,26,.42),(27,34,.45),(47,31,.4),(56,30,.42),(28,48,.5))]+[[*f(a,b),P_,z] for a,b,z in((0,12,.6),(27,12,.65),(-6,4,.6),(33,3,.6))]+[[-76,-66,P_,.6],[-129,-74,P_,.6],[-88,-70,P_,.55]]
    rr=np.random.default_rng(5); far=lambda at,a0,a1,b0,b1,n:[[*at(rr.uniform(a0,a1),rr.uniform(b0,b1)),P_ if rr.random()<.65 else B_,round(float(rr.uniform(.8,1.15)),2)] for _ in range(n)]; trees+=far(g.at,-12,70,-46,-9,46)+far(g.at,-26,-8,-8,54,14)+far(m.at,-60,58,-96,-66,34)+far(m.at,-90,-66,-60,10,12); trees=[[round(float(a),1),round(float(b),1),k,z] for a,b,k,z in trees]
    wall=lambda h,*q:dict(line=[list(x) for x in q],h=h)
    D=dict(name='청와대',origin=O_,around=[[37.585653,126.975792,330],[37.584,126.9791,60]],style='gung',soil=False,face=-90,only=['named'],modern=['여민1관','여민2관','여민3관','경호실','강당','체육관','청와대 사랑채','경호처 연무관','제1호관','제2호관','제3호관','경복관'],
        extra=X_,skip=['relation/19338601','way/624285856','way/588133081','way/636449769','way/1164809404','way/588133087','way/1059113280','way/636449770','way/1414006299','way/1414006298','way/1414006300','way/588133183','way/583411467'],
        paved=[[[round(x,2),round(y,2)] for x,y in __import__('shapely.geometry').geometry.LineString([(290,83),(297.3,82.8),(307.2,91.4),(313.5,99.7),t.at(4.7,21)]).buffer(1.25,cap_style=2).exterior.coords[:-1]]],
        level=[[*m.at(0,-24),44,12.6],[*m.at(-44,2),24,12.6],[*m.at(43,2),24,12.6],[-104.6,-33,36,-4.8],[184,212,36,32.],[163,192,20,32.],[193,190,22,32.],[216,194,13,32.],[233,62,18,12.3],[345,-118,36,.4],[362,-150,12,-1.6]],
        decks=[dict(ring=L(t.at,(-2.5,-2),(18,-2),(18,18),(-2.5,18))[::-1],z=26.2,wall='ashlar')],
        channels=[dict(line=[[215,100],[194,79],[188,73],[175,44],[170,33],[139,7],[127,-7],[116,-21],[103,-33]],w=2.6,depth=1.1)],
        lawn=[L(g.at,(24,21),(48,21),(48,24),(60,25),(60,50),(24,52)),L(m.at,(-31,10),(-12,10),(-12,24),(-31,27)),L(m.at,(12,10),(29,10),(29,27),(12,24))],
        walls=[*[wall(2.2,*L(g.at,*q)) for q in([(65.2,12),(69.8,14.5),(69.8,18.8)],[(69.8,37.4),(69.8,58),(24,60)])]],
        works=W,trees=trees,halls=H_)
    for l in WALLS: D['walls'].append(wall(3.,*l))
    from chil import chilgung; c_=chilgung(H_,X_); extra_clear=c_.pop('clear')
    for k,v in c_.items(): D[k]=[*D.get(k,[]),*v]
    save('청와대','cheongwadae',D); s_=json.load(open('sites/tour-126533.json')); [s_.pop(x,None) for x in('extra','note')]; v,w=m.at(10,104),m.at(-1,-8)
    s_.update(main='청와대 본관',view=[*v,25,*w,20],clear=CLEAR+extra_clear); json.dump(s_,open('sites/tour-126533.json','w'),ensure_ascii=False,indent=1)
O_=dict(lat=37.585114,lon=126.975112)
CLEAR=[[175,-15,20],[195,0,24],[212,5,22],[160,-22,14],[215,-15,12],[10,-105,24],[20,-85,14],[8,-55,16],[15,-140,22],[-20,60,50],[-20,95,42],[-110,-85,34],[-120,-135,20],[250,-85,40],[375,-172,26],[355,-150,14],[222,48,12],[296,-130,18],[312,108,12],[190,196,24]]
WALLS=[[(-107.3,-166),(4.3,-140.4),(7.1,-135.6),(9.3,-129.7),(-2.4,-71.2)],[(22,-66.1),(32.9,-123.1),(38.9,-131.7),(45.7,-134),(116.3,-132.3)],[(156.5,-132.9),(158.4,-139.7),(199.1,-146.4),(323.1,-162.4),(341.1,-165),(348.4,-164.8),(357,-158.8)]]
if __name__=='__main__': [globals()[n]() for n in sys.argv[1:]]
