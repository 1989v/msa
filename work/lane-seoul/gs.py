import sys; sys.path[:0]=[__file__.rsplit('/',1)[0],'.']
from han import *
def gilsang():
    A=dict; N_,B_='pine','broad'; V=A(leaf='han')
    t=House([40.3,34.2],-129,-129); k=House([56.3,-14.2],170,170,wood=None); j=House([-38.8,9.9],-43,-43); H_,X_,W_=t.H,t.X,[]
    def on(C,F,face=None,wood='aged'): h=House(C,F,F if face is None else face,wood); h.H,h.X=H_,X_; return h
    k.H=j.H=H_; k.X=j.X=X_
    # main hall: the old restaurant, a body with two long wings, no paintwork
    c=t.bar(-6.2,6.2,-6.3,5.6,'S',5,3,'mat',ov=1.35,base=1.0,col=3.35,front='DDDDD',back='WNWNW',stair=3,orn=0)
    wing=lambda a0,a1,to:t.bar(a0,a1,-10,10,to,6,3,'pal',ov=1.35,base=1.0,col=3.4,front='DDNDDN',back='DDNDDN',side='DDD',stair=0)
    t.add('gs-geuk','극락전',c,wing(-12.9,-3.4,'W'),wing(3.4,12.9,'E'))
    # preaching hall on its high terrace
    k.add('gs-seol','설법전',k.bar(-20.6,20.6,-5.9,5.9,'S',10,3,'mat',ov=1.6,base=.45,col=3.9,front='DDDDDDDDDD',back='NWNWNWNWNW',side='WNW',head='',stair=0))
    # hall of Jijang on two concrete storeys
    j.add('gs-jijang','지장전',j.bar(-9.8,9.8,-8.4,4.4,'S',5,3,'mat',ov=1.7,base=.35,col=3.5,front='DDDDD',back='NWNWN',side='WNW',head='',steps=1,stair=0))
    # gate with three roofs
    F=-149; g=on([1.6,-7.4],F,wood=None); P=A(paint='dan',head='',steps=2,between=True,stair=0)
    g.add('gs-ilju','일주문',g.bar(-3.9,3.9,-3.1,3.1,'S',1,1,'pal',ov=1.95,base=.18,col=5.3,front='O',back='O',side='O',**P),g.bar(-7.,-1.2,-2.9,2.9,'S',1,1,'pal',ov=1.75,base=.18,col=2.95,front='W',back='W',side='W',**P),g.bar(1.2,7.,-2.9,2.9,'S',1,1,'pal',ov=1.75,base=.18,col=2.95,front='W',back='W',side='W',**P))
    g.wood='aged'; g.add('gs-annae','',g.bar(7.4,12.6,-7.4,-2.6,'N',2,1,'mat',ov=.8,base=.2,col=2.4,front='DD',back='WW',stair=0))
    # bell pavilion
    F=-100; b=on([16.5,1.5],F,wood=None); X_.append(dict(id=E+'gs-jong',rect=[16.5,1.5,7.8,7.8,-10])); H_[E+'gs-jong']=dict(at=[16.5,1.5],w=3.7,d=3.7,nx=1,ny=1,roof='moim',steps=2,between=True,paint='dan',col=3.7,base=.6,over=2.2,front='O',back='O',side='O',turn=F,stair=0,name='범종각')
    # shrine of the donor on the slope across the brook, and the house she lived in
    s=on([-7,45],-15,wood='old'); s.add('gs-sadang','',s.bar(-3.6,3.6,-2.5,2.5,'S',3,1,'mat',ov=.85,base=.6,col=2.5,front='DDD',back='WWW'))
    h=on([-3.5,17.5],-10,wood='old'); h.add('gs-heon','길상헌',h.bar(-3.6,3.6,-5.2,4.4,'E',4,3,'pal',ov=1.1,base=.8,col=2.9,front='DDDD',back='NWDN',side='DDD',stair=0),h.bar(-9.5,0,-5.4,.8,'S',4,2,'mat',ov=1.,base=.8,col=2.7,front='DDDN',back='NWWN'))
    # portrait hall of the monk Beopjeong, at the head of the valley
    y=on([19,134],-100,wood='old'); y.add('gs-jinyeong','진영각',y.bar(-6.6,6.6,-3.9,3.9,'S',4,2,'mat',ov=1.15,base=.45,col=2.9,front='NDDN',back='NWWN',side='WN',stair=0))
    # houses behind the main hall
    r=on([46.5,56],-129); r.add('gs-back1','',r.bar(-6.5,6.5,-5.5,5.5,'S',5,3,'pal',ov=1.1,base=.6,col=2.8,front='DDDDD',back='NWNWN',side='DDD')); q=on([28.5,55],-62); q.add('gs-back2','',q.bar(-7,7,-3.6,3.6,'S',5,2,'mat',ov=1.05,base=.5,col=2.7,front='DDDDD',back='NWWWN'))
    fr=lambda C,F:frame(C,F); gj=t.at; ks=k.at; jj=j.at; gg=g.at; L=lambda at,*p:[at(*x) for x in p]
    cab=[([-14,62],-20,6.5,5),([-20,72],-15,5.5,5),([-9,76],-25,7,5),([-18,86],-20,6,5),([-6,92],-30,6.5,5),([-15,101],-25,6,5)]
    W=[dict(id='gs-storeys',name='',make='storeys',at=jj(0,9.8),turn=-43,z=.55,clear=False,args=dict(w=20.5,d=18.6,floors=[[3.6,0],[3.5,2.7]],bays=5,stair=1)),
       dict(id='gs-bell',name='범종',make='temple_bell',at=[16.5,1.5],turn=F,on='범종각',up=.75,args=dict(h=2.1)),
       dict(id='gs-tower',name='길상보탑',make='pagoda',at=[73.5,55.5],turn=-129,args=dict(base=[[3.0,.35],[2.1,1.5],[2.5,.22]],body=[[1.5,1.25],[1.35,.5],[1.22,.46],[1.1,.42],[1.,.38],[.9,.34],[.8,.3]],roof=[2.5,2.15,1.95,1.75,1.58,1.42,1.28],t=.14,rise=.2,steps=3,finial=.8)),
       dict(id='gs-gwan',name='관음상',make='figure',at=[42.5,-19],turn=165,args=dict(kind='gwaneum',h=2.3,mat='granite',pedestal=[[2.2,1.8,.25,'granite','box'],[1.1,1.,1.35,'granite','box']])),
       dict(id='gs-lan1',name='',make='lantern',at=gj(-10.5,13.4),turn=-129,args=dict(h=2.5,base=1.2)),dict(id='gs-lan2',name='',make='lantern',at=gj(10.5,13.4),turn=-129,args=dict(h=2.5,base=1.2)),
       dict(id='gs-st1',name='',make='stairs',at=gj(9.6,16.4),turn=-129,z=4.7,args=dict(w=2.8,h=2.5,run=3.9)),dict(id='gs-st2',name='',make='stairs',at=ks(9.5,7.6),turn=170,z=2.5,args=dict(w=4.2,h=3.4,run=7.2)),
       dict(id='gs-br',name='',make='rubble_bridge',at=[8.6,16.5],turn=0,args=dict(l=12.5,w=2.6,deep=2.4)),dict(id='gs-fb',name='',make='footbridge',at=[6.5,43.5],turn=0,args=dict(l=11,w=1.8,rise=.35,deep=1.5,mat='reddk')),
       dict(id='gs-stele',name='',make='stupa',at=[-1.2,43.4],turn=-15,args=dict(h=1.9,kind='eight',r=.5)),dict(id='gs-sw',name='',make='cabin',at=[25,101],turn=-146,args=dict(w=21,d=6.4,h=2.7,foot=.75,wall='white',windows=7,over=.9))]
    W+=[dict(id=f'gs-cab{i}',name='',make='cabin',at=c_,turn=f_,args=dict(w=w_,d=d_,h=2.5,foot=.9,wall='timber')) for i,(c_,f_,w_,d_) in enumerate(cab)]
    ring=lambda c,r,n=12:[[c[0]+r*np.cos(x),c[1]+r*np.sin(x)] for x in np.linspace(0,2*np.pi,n,endpoint=False)]
    trees=[[*gj(20,10.5),'zelkova',1.5],[*gj(-17.5,6),B_,1.2],[22,-4,N_,1.],[12,8,B_,.9],[30,-9,B_,1.25],[41,-4,N_,1.1],[41,-34,B_,1.],[28,-28,B_,1.2],[-13,-1,N_,.9],[-24,-12,B_,1.],[-9,-16,N_,.8],[-21,14,B_,1.2],[-12,30,B_,1.4],[-14,46,B_,1.3],[1,33,B_,1.2],[2,55,B_,1.3],[14,57,B_,1.2],[62,30,B_,1.2],[64,44,N_,1.1],[80,66,N_,1.],[68,66,N_,1.1],[82,54,N_,.9],[67,52,N_,.9],[30,123,B_,1.2],[8,126,B_,1.2],[30,140,N_,1.1],[-28,30,B_,1.3],[-46,30,B_,1.2],[-55,24,N_,1.]]
    from shapely.geometry import Polygon,Point,LineString; from shapely.ops import unary_union; from shapely.affinity import rotate
    rg=np.random.default_rng(11)
    box_=lambda c,f,w,d,mx,my:[frame(c,f)(a,b) for a,b in((-w/2-mx,-d/2-my),(w/2+mx,-d/2-my),(w/2+mx,d/2+my),(-w/2-mx,d/2+my))]
    keep=unary_union([Polygon(box_(*c,2.2,2.4)) for c in cab]+[LineString([[16,84],[11.5,66],[8,52],[6.8,43.5],[7.4,34],[8.8,24],[8.6,16.5],[8,9]]).buffer(3.4)]+[Point(x,y).buffer(b) for x,y,b in((-7,45,6),(-3.5,17.5,11),(6.5,43.5,6.5),(8.6,16.5,7),(25,101,13),(19,134,11),(28.5,55,10),(46.5,56,10))]+[Polygon([[14,8],[24,2],[36,6],[42,14],[33,24],[24,36],[13,26]]).buffer(2),Polygon([[9,122],[28,122],[30,131],[11,131]]).buffer(2)])
    slope=Polygon([[-34,28],[-8,26],[18,30],[24,46],[20,62],[24,82],[34,92],[40,112],[34,124],[-26,124]]); got=[]
    for n,gap,kind,lo,hi in((62,5.6,B_,.85,1.35),(150,2.3,B_,.22,.42)):
        k=0
        for _ in range(9000):
            q=[rg.uniform(-34,40),rg.uniform(26,124)]
            if k>=n: break
            if slope.contains(Point(q)) and not keep.contains(Point(q)) and all(np.hypot(q[0]-a,q[1]-b)>(gap if h==kind and (z>.7)==(lo>.7) else 1.9) for a,b,h,z in got): got.append((*q,kind,rg.uniform(lo,hi))); k+=1
    trees+=[[round(a,1),round(b,1),h,round(z,2)] for a,b,h,z in got]
    D=dict(name='길상사',origin=dict(lat=37.5985980194,lon=126.9939575925),precinct=['way/779522133'],style='sa',soil=False,face=-90,extra=X_,skip=['way/779522130','way/779522131','way/779522132'],
        level=[[20,27,11,3.1],[29,14,13,3.1],[37,13,8,3.1],[1.6,-7.4,9,-1.0],[16.5,1.5,6,-.1],[34,-17,12,-1.2],[-20,-3,9,.55],[-3.5,17.5,7,3.5],[19,130,12,23.],[74,56,9,10.4],[46,57,8,8.8],[29,55,7,8.6]],
        decks=[dict(ring=(lambda q:q if Polygon(q).exterior.is_ccw else q[::-1])([[round(float(v),2) for v in e] for e in box_(*c,1.5,1.7)]),z=z_,wall='field') for c,z_ in zip(cab,(12.2,14.0,14.6,16.3,17.1,18.7))]+[dict(ring=L(gj,(-17,-12.6),(17,-12.6),(17,16.4),(-17,16.4))[::-1],z=4.7,wall='field'),dict(ring=L(ks,(-21.6,-7.2),(21.6,-7.2),(21.6,7.6),(-21.6,7.6))[::-1],z=2.5,wall='field'),dict(ring=L(jj,(-10,-8.6),(10,-8.6),(10,6.6),(-10,6.6))[::-1],z=7.65,wall='none')],
        yard=[[[14,8],[24,2],[36,6],[42,14],[33,24],[24,36],[13,26]],L(gj,(-16.8,-12.4),(16.8,-12.4),(16.8,16.2),(-16.8,16.2)),ring([74,56],8.2),[[9,122],[28,122],[30,131],[11,131]]],
        paved=[[[4,-13],[22,-22],[34,-31],[46,-24],[44,-8],[36,2],[26,2],[16,-6],[8,-3]],L(ks,(-21.4,-7),(21.4,-7),(21.4,7.4),(-21.4,7.4)),[[-16,-14],[-3,-6],[2,-14],[-8,-20]]],
        channels=[dict(line=[[16,84],[11.5,66],[8,52],[6.8,43.5],[7.4,34],[8.8,24],[8.6,16.5],[8,9]],w=2.6,depth=1.3)],
        woods=True,rubble=[[[-30,-10],[40,-10],[40,110],[-30,110]]],
        lawn=[[[-28,-10],[-14,-3],[-14,8],[-22,9],[-32,-3]]],
        rails=[dict(line=[[74+q*np.cos(a)-.5,56+q*np.sin(a)-.5] for q,a in((4.6,.1),(4.6,1.67),(4.6,3.24),(4.6,4.81),(4.6,.1))],mat='stone')],
        walls=[dict(line=[[-3.6,-1.4],[-19.3,-10.2]],h=2.4),dict(line=[[4.6,-14.4],[-7.6,-21.2],[-6.4,-24.4],[19,-59.6]],h=2.4),dict(line=[[-19.3,-11.1],[-31.7,-5.9],[-62.8,.7],[-74.9,7.3]],h=2.),dict(line=[[8,121],[31,121],[33,130]],h=1.5)],
        works=W,trees=trees,halls=H_)
    save('길상사','gilsangsa',D); s=json.load(open('sites/tour-128866.json')); [s.pop(x,None) for x in('extra','note')]; v,w=gj(-2,44),gj(0,1)
    s.update(low=True,main='극락전',view=[*v,14.5,*w,6.5]); json.dump(s,open('sites/tour-128866.json','w'),ensure_ascii=False,indent=1)
if __name__=='__main__': [globals()[n]() for n in sys.argv[1:]]
