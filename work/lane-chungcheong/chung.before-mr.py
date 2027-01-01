import os
import sys,json,numpy as np; sys.path.insert(0,'.')
from regionkit import *
P=dict(P,wood='old')
L_=dict(roof='pal',steps=0,base=.5,bare=True,**P); C_=dict(roof='cho',col=2.1,base=.35,steps=0,bare=True,**P)
FLAG=['orangered','yellow','navy','white','blackmetal']
def haemi():
    t=T(); G=-137; at=frame([-109.5,-67.2],G)
    pav=dict(nx=3,ny=2,roof='pal',steps=0,base=.25,podium=False,front='R',back='R',side='R',stair=0)
    t.H[W+'1143840685']=dict(name='진남문',w=9.8,d=5.8,mid=1.35,col=3.0,over=1.9,orn=0,turn=G,gate=dict(rubble=True,w=12.4,d=7.4,h=4.3,crest=.7,panel=4.9,arches=[[0,3.2,3.7]]),**pav)
    t.H['잠양루']=dict(w=8.6,d=4.0,col=2.7,over=1.6,turn=-59,gate=dict(rubble=True,flat=True,w=10.4,d=6.4,h=4.2,crest=.7,panel=4.4,arches=[[0,2.9,3.4]]),**pav); t.H['지성루']=dict(w=8.2,d=4.0,col=2.7,over=1.6,turn=126,gate=dict(rubble=True,flat=True,w=10.4,d=6.4,h=4.2,crest=.7,panel=4.4,arches=[[0,2.9,3.4]]),**pav)
    b=[-169.4,-4.6]; t.X.append(dict(id=E+'hm-chi',rect=[*b,8.4,8.0,round((-150+90+90)%180-90,2)])); t.H[E+'hm-chi']=dict(w=5.4,d=4.0,col=2.6,over=1.35,turn=-150,gate=dict(rubble=True,w=8.4,d=8.0,h=5.0,crest=.35,arches=[]),**{**pav,'front':'O','back':'O','side':'O'})
    t.h('1143840674',3,2,name='호서좌영',roof='pal',steps=0,turn=-132,front='RRR',back='RRR',side='R',stone_col=2.9,col=5.7,base=.4,stair=0)
    D=-130; dh=frame([50.5,119.7],D); t.H['동헌']=dict(bays=[5,3],roof='pal',steps=0,turn=D,front='DDDDD',back='WDDDW',side='DWD',base=.5,col=3.3)
    t.new('hm-chaek',dh(-17.,3.4),12.4,5.0,-40,5,2,name='책실',roof='pal',steps=0,front='WDDDW',base=.4,col=2.7); t.new('hm-chaek2',dh(-12.,-4.6),7.4,4.8,D,3,2,roof='mat',steps=0,front='DDD',base=.4,col=2.7)
    t.H['객사']=dict(bays=[7,3],roof='pal',steps=0,turn=-108,front='RDDDDDR',back='RWWWWWR',side='R',base=.5,col=3.2); t.H['내아']=dict(bays=[5,2],turn=-109,front='DDOOD',back='W',side='W',**L_); t.h('1143911962',3,1,turn=-109,roof='mat',steps=0,front='DGD',base=.4,**P)
    t.H['청허정']=dict(w=5.2,d=3.6,nx=3,ny=2,roof='moim',steps=0,turn=-50,front='R',back='R',side='R',base=.4,col=4.0,stone_col=1.1,over=1.5)
    t.h('1079782632',3,2,name='옥사',turn=-46,front='VDV',back='W',side='W',**L_); t.h('1079782633',3,2,turn=-131,front='VVV',back='W',side='W',**L_); t.new('hm-okmun',[-3.6,7.9],3.4,2.2,-90,1,1,roof='mat',steps=0,front='O',back='O',base=.2,col=2.4,over=.8,**P)
    for k,n,m,a,f in (('1143911953',4,2,-145,'DDOD'),('1143911956',5,2,-145,'WDDOD'),('1143911957',5,2,-143,'DDODW'),('1143911955',3,2,-108,'WDW'),('1143911958',2,1,-81,'DW'),('1143911959',3,1,-163,'WGW'),('1143911960',2,2,-176,'WD'),('1143911939',5,2,-145,'DDODW'),('1143911940',4,2,-145,'WDDW'),('1143911941',5,2,-141,'DDOOD'),('1143911942',5,2,19,'DDODD'),('1143911943',5,1,-35,'DDODD'),('1143911944',2,1,-40,'WD'),('1143911945',3,2,-25,'DOD'),('1143911946',2,1,-176,'DW'),('1143911947',3,1,-144,'DOD'),('1143911948',4,1,-144,'DDOD'),('1143911949',4,2,-55,'DDOD'),('1143911950',3,2,-54,'DOD'),('1143911951',2,1,-34,'DW'),('1143911952',5,2,-115,'DDOOD')): t.h(k,n,m,turn=a,front=f,back='W',side='W',**C_)
    t.h('1143840683',4,3,turn=128,**L_); t.H[W+'1143840684']=dict(wings=[dict(bays=[4,2],front='DDDD',back='W',side='W',turn=127,**L_),dict(bays=[2,2],front='DD',back='W',side='W',turn=127,**L_)]); t.h('1143840667',4,2,turn=-152,**L_); t.h('1143840668',4,2,turn=-151,**L_)
    c=lambda x,y,r,n=20:[[round(x+r*np.cos(a),1),round(y+r*np.sin(a),1)] for a in np.linspace(0,2*np.pi,n+1)[:-1]]
    fence=lambda i,at_,*p:dict(id=f'hm-fence{i}',name='',make='brushwood',at=at_,turn=-90,clear=False,args=dict(paths=[[[round(x-at_[0],1),round(y-at_[1],1)] for x,y in q] for q in p],h=1.3))
    ring_=through(osm_line('tour-125990','way/1079782631')[:-1],[(166.4,-23.4,-59,10.4,26)]); ring_.append(ring_[0])
    D_=dict(name='해미읍성',origin=dict(lat=36.7121,lon=126.5486),precinct=[W+'99653099'],zones=[c(*b,13),c(-109.5,-67.2,15),c(165.6,-24.7,14),c(-119.2,239.2,14)],style='sa',soil=False,face=-135,extra=t.X,wall=2.1,
     skip=[W+'1079782631'],rampart=dict(lines=[ring_],stones=True,h=5.0,t=1.15,walk=2.4,bank=9.5,crest=.75,fine=[[-109,-67,64],[-169,-5,44],[165,-25,40],[-119,239,40],[-20,-120,30]],flags=[dict(at=[-109.5,-67.2],r=46,step=3.1,colors=FLAG),dict(at=[0,0],r=600,step=22,colors=['navy','orangered'])]),
     level=[[48,110,30,2.6],[2,156,22,1.2],[-18,131,14,.8],[155,159,9,14.2],[-4.7,21.4,16,.1]],
     yard=[c(-4.7,21.4,12.6),[[-170,18],[-146,14],[-112,28],[-112,42],[-126,56],[-142,74],[-166,74]],[[-142,-14],[-122,-40],[-102,-28],[-112,2],[-132,0]],[[42,6],[62,22],[78,8],[104,2],[112,-14],[92,-30],[80,-26],[62,-14],[52,-10]]],
     works=[fence(0,[72,0],[[43,8],[52,24],[63,18]],[[60,6],[70,10],[82,4]],[[84,-14],[84,4],[98,2]],[[80,-27],[96,-29],[111,-14],[108,-4]]),fence(1,[-122,-18],[[-138,-22],[-122,-40],[-104,-30]],[[-104,-22],[-112,-4]])],
     trees=[[-29.8,6.4,'broadleaved',2.1],[18,106,'needleleaved',1.3],[19,117,'needleleaved',1.35],[30,99,'needleleaved',1.2],[38,90,'broadleaved',.8],[62,90,'broadleaved',1.2],[71,99,'broadleaved',1.1],[-36,128,'needleleaved',1.1],[-52,60,'needleleaved',1.15],[-62,30,'broadleaved',.9],[-78,-10,'needleleaved',1.3],[-40,-44,'broadleaved',.9],[20,-20,'broadleaved',1.],[-96,14,'broadleaved',1.],[80,40,'broadleaved',1.1],[-128,-26,'broadleaved',.9],[66,10,'broadleaved',1.],[96,8,'broadleaved',.9],[-140,26,'broadleaved',.9],[120,40,'needleleaved',1.1],[10,60,'broadleaved',.9],[-90,90,'broadleaved',1.1],[-70,-84,'needleleaved',1.]],halls=t.H)
    save('해미읍성','haemi',D_); v=at(-26,78); w=at(4,-70); site('tour-125990',main='진남문',view=[-138.5,-77.5,7.6,-108.5,-66,2.6],pine=.7,clear=[[*at(0,34),30],[*at(-16,56),22],[*at(16,20),18]],dirt=True,low=True,empty=[[*at(0,34),36],[*at(-40,40),30],[*at(36,36),28]])
def through(q,gates,near=13.):
    """a wall line led through the middle of its gates: gates [[x, y, outward degrees, width, radius of the points dropped]]"""
    q=[list(map(float,p)) for p in q]
    for x,y,F,w,*k in gates:
        k=k[0] if k else near; at=frame([x,y],F); a,b=at(-w/2,0),at(w/2,0); d=[np.hypot(p[0]-x,p[1]-y) for p in q]; i=int(np.argmin(d)); lo=i
        while d[lo-1]<k: lo-=1
        hi=i
        while d[(hi+1)%len(q)]<k: hi+=1
        p0=q[lo-1]; a,b=(a,b) if np.hypot(p0[0]-a[0],p0[1]-a[1])<np.hypot(p0[0]-b[0],p0[1]-b[1]) else (b,a); q=q[:lo]+[a,b]+q[hi+1:]
    return [[round(u,1),round(v,1)] for u,v in q]
def osm_line(site,osm):
    import os; return next(l['line'] for l in json.load(open(f"{os.environ['DIORAMA_OSMX']}/{site}.json"))['lines'] if l['osm']==osm)
def gongsan():
    t=T(); S_='tour-125949'; pav=dict(nx=3,ny=2,roof='pal',steps=0,base=.2,podium=False,front='O',back='O',side='O',stair=0,orn=0)
    gs,js,es=(-234.8,167.0),(10.4,-164.3),(176.4,-306.8)
    t.H[W+'157482717']=dict(name='금서루',w=6.6,d=4.0,col=2.7,over=1.35,turn=154,gate=dict(rubble=True,flat=True,w=9.6,d=6.6,h=4.2,crest=1.0,panel=3.4,arches=[[0,2.2,2.9]],foot=2.4),**pav)
    t.H[W+'558784315']=dict(name='진남루',w=9.2,d=3.9,col=2.7,over=1.5,turn=-99,gate=dict(rubble=True,flat=True,w=12.0,d=6.8,h=3.7,crest=.15,panel=3.6,recess=.9,arches=[[0,3.4,3.25]],size=[.62,1.3],foot=2.),**{**pav,'front':'R','back':'R'})
    t.H[W+'1216415047']=dict(name='영동루',w=9.0,d=4.3,col=2.7,over=1.5,turn=-67,gate=dict(rubble=True,flat=True,w=12.4,d=7.6,h=3.6,crest=1.0,panel=3.2,arches=[[0,2.2,2.6]],foot=3.4),**pav)
    up=dict(roof='pal',steps=0,front='O',back='O',side='O',below='O',base=.35,stair=0,orn=0)
    t.H['공북루']=dict(bays=[5,2],turn=55,floor=2.2,col=5.2,over=1.5,**up); t.H['공산정']=dict(bays=[3,2],turn=-18,floor=1.5,col=4.4,over=1.6,**{**up,'base':.7})
    t.H['임류각']=dict(bays=[5,6],turn=128,floor=2.9,col=6.1,over=1.9,**{**up,'base':.7}); t.H['만하루']=dict(bays=[3,2],turn=-120,flat=False,floor=.75,col=3.5,over=1.35,**{**up,'base':.25})
    t.new('gs-ssangsu1',[-101.5,-71.5],12.0,8.6,-93,3,2,name='쌍수정',roof='pal',steps=0,front='R',back='R',side='R',base=.45,col=3.3,floor=0); t.new('gs-gwangbok1',[242.5,-286.],10.2,7.4,-90,3,2,name='광복루',floor=2.4,col=5.2,over=1.45,**up)
    t.h('919624581',3,3,name='영은사 대웅전',turn=54,roof='mat',steps=0,front='DDD',back='W',side='W',base=.7,col=3.2); t.h('919624580',3,2,turn=-33,roof='pal',steps=0,front='DDD',back='W',side='W',base=.7,col=3.1)
    t.H[W+'919624579']=dict(wings=[dict(bays=[7,3],roof='pal',steps=0,front='DDOOODD',back='WDDDDDW',side='W',base=.6,paint='plain',turn=-122),dict(bays=[5,2],roof='pal',steps=0,front='DDODD',back='W',side='W',base=.6,paint='plain',turn=148)]); t.h('1030739899',3,2,turn=170,**L_); t.h('558784318',2,2,turn=-97,roof='mat',steps=0,front='DD',base=.3,**P)
    pas=(-231.6,180.2,152); ring_=through(osm_line(S_,'way/157482752')[:-1],[(*gs,154,9.6,7.5),(*js,-99,12.0,19),(*es,-67,12.4,11)]); ring_.append(ring_[0]); F=-120; pd=frame([148.3,100.6],F); outer=[[113,126],[124,127],[138,125],[150,121.5],[163,114.5],[174,104],[182,92],[187,79]]
    wg=frame([-8.4,193.4],55); c=lambda x,y,r,n=20:[[round(x+r*np.cos(a),1),round(y+r*np.sin(a),1)] for a in np.linspace(0,2*np.pi,n+1)[:-1]]
    D_=dict(name='공산성',origin=dict(lat=36.4629499677,lon=127.1267906104),precinct=[W+'157482752'],zones=[c(*gs,12),c(*js,14),c(*es,14),c(-9,190,15),[[108,126],[124,130],[140,128],[166,117],[180,102],[190,82],[186,74],[158,74],[131,86]]],style='sa',soil=False,only=['named','historic'],face=-90,skip=[W+'157482752'],halls=t.H,extra=t.X,
     rampart=dict(stones=True,h=3.3,t=1.0,walk=1.9,bank=3.2,crest=.7,floor='soil',tall=[[-231.6,180.2,11,1.7]],lines=[ring_,outer],gaps=[[*pas,8.0,6.4],[*wg(0,0),55,6.4,2.4]],fine=[[-236,172,62],[10,-164,42],[-9,192,44],[176,-307,40],[150,106,52]],flags=[dict(at=[-235,172],r=95,step=6.,colors=['plain']),dict(at=[0,0],r=600,step=17,colors=['plain'])]),
     level=[[*gs,9,-22.8],[-232,182,8,-30.2],[*js,9],[*es,9],[-11,189,14,-37.6],[-171.9,263.9,9],[242.5,-286,8],[-101.5,-71.,10,31],[201,-200.7,24]],rise=[[-263,121,34,11],[-222,150,22,3],[-101.5,-68,17,8.5]],
     bench=[[150.5,105.5,32,-31.5],[-11,189,14,-37.6]],land=[[[60,166],[110,150],[150,134],[176,118],[205,92],[205,60],[150,70],[100,120],[60,150]]],
     channels=[dict(ring=[pd(*p) for p in((-10.5,6),(10.5,6),(10.5,-6),(-10.5,-6))],depth=6.3)],
     yard=[[pd(*p) for p in((-13.5,8),(13.5,8),(13.5,-19),(-13.5,-19))],[frame(gs,154)(*p) for p in((-1.4,5.5),(1.4,5.5),(1.4,-6),(-1.4,-6))],[[90,34],[106,40],[122,46],[142,34],[150,20],[140,2],[126,-4],[112,4],[100,14]],c(-101.5,-71.5,7)],
     walls=[dict(line=[pd(*p) for p in((-8.6,-7.6),(-8.6,-17.),(8.6,-17.),(8.6,-7.6))],h=1.2),dict(line=[pd(*p) for p in((-8.6,-7.6),(-4.8,-7.6))],h=1.2),dict(line=[pd(*p) for p in((8.6,-7.6),(4.8,-7.6))],h=1.2)],
     works=[dict(id='gs-pond',name='연지',make='stepped_pond',at=[148.3,100.6],turn=F,clear=False,args={}),dict(id='gs-pass',name='',make='wall_gate',at=list(pas[:2]),turn=pas[2],clear=False,args=dict(w=8.0,d=5.6,h=4.35,crest=.8,panel=5.4,flat=True,recess=.12,floor='soil',leaves=False,arches=[[0,4.2,3.7]])),
      dict(id='gs-north',name='',make='wall_gate',at=wg(0,0),turn=55,clear=False,args=dict(w=6.4,d=2.4,h=3.0,floor='soil',crest=.35,panel=3.0,flat=True,recess=.1,arches=[[0,2.2,2.4]])),
      dict(id='gs-tablets',name='',make='tablets',at=[-262,163],turn=-90,clear=False,args=dict(path=[[-17,-3.2],[-8,-2.8],[0,-1.4],[6,2.4],[11,7.5],[14.5,14],[16.6,21]],step=1.12,caps=4)),
      dict(id='gs-stair',name='',make='stairs',at=[-102.3,-80.2],turn=-95,clear=False,up=.12,args=dict(w=3.4,h=4.4,run=17)),
      dict(id='gs-pool',name='',make='footing',at=[-84,-118],turn=-90,clear=False,args=dict(w=19,d=10.5,nx=6,ny=4,h=.3)),dict(id='gs-foot2',name='',make='footing',at=[-108,-136],turn=-90,clear=False,args=dict(w=14,d=8,nx=5,ny=3,h=.3)),dict(id='gs-foot3',name='',make='footing',at=[-76,-138],turn=-90,clear=False,args=dict(w=12,d=8,nx=4,ny=3,h=.3))])
    D_['channels'].append(dict(ring=c(-110,-112,3.65,16),depth=2.2))
    save('공산성','gongsan',D_); site(S_,main='금서루',view=[-257,181,-23,-237,165.5,-21],pine=.45,infill=False,clear=[[-268,152,34],[-247,172,24],[-240,205,20],[-100,-105,34],[-85,-130,34],[-101.5,-71.5,13],[148,102,30],[201,-200.7,24],[242.5,-286,14],[122,20,26],[-20,170,34],[-50,150,24]],low=True,shoreline=True)
def plots(site,R,keep,shrink=3.2,least=260,inside=lambda x,y:True):
    """the open plots between the park's walks, pulled in from the walks and out of the drawn woods and ponds"""
    import land; from shapely.geometry import LineString,Polygon; from shapely.ops import unary_union,polygonize
    d=json.load(open(f'../../public/dioramas/tours/{site}.json')); P=lambda q:np.array(q,float).reshape(-1,2)*[1,-1]; L=unary_union([LineString(P(p['line'])) for p in d['paths'] if len(p['line'])>=4]); A=lambda *k:unary_union([Polygon(P(a['ring'])).buffer(0) for a in d['areas'] if a['kind'] in k and len(a['ring'])>7]); no=unary_union([A('forest').buffer(1.),A('water').buffer(6),A('plaza','parking').buffer(3),unary_union([Polygon(P(b['ring'])).buffer(5) for b in d['buildings']])]); cov=land.Cover(site,*keep[0]); out=[]
    for f in polygonize(L):
        if not 200<f.area<30000: continue
        g=f.buffer(-shrink).difference(no); g=max(getattr(g,'geoms',[g]),key=lambda q:q.area)
        if g.is_empty or g.area<least: continue
        g=g.buffer(-1.6).buffer(1.6).simplify(.5); g=max(getattr(g,'geoms',[g]),key=lambda q:q.area); q=np.array(g.exterior.coords)[:-1] if not g.is_empty else np.zeros((0,2))
        if len(q)<4 or g.area<least or not inside(*np.array(f.centroid.coords[0])): continue
        x0,y0,x1,y1=f.bounds; X,Y=np.meshgrid(np.arange(x0+2,x1,5),np.arange(y0+2,y1,5)); from shapely import contains_xy; m=contains_xy(f,X.ravel(),Y.ravel()); v=float(np.mean(cov.at('crop',X.ravel()[m],Y.ravel()[m])+cov.at('water',X.ravel()[m],Y.ravel()[m])))
        if v>=keep[1]: p=g.representative_point(); out.append((q.round(1).tolist(),[round(p.x,1),round(p.y,1)],g.area))
    return out
def gungnam():
    t=T(); S_='tour-125984'; c=lambda x,y,r,n=24:[[round(x+r*np.cos(a),1),round(y+r*np.sin(a),1)] for a in np.linspace(0,2*np.pi,n+1)[:-1]]
    t.H['포룡정']=dict(w=8.6,d=5.8,nx=3,ny=2,roof='pal',steps=0,front='ROR',back='RRR',side='R',below='O',floor=.55,base=.3,col=3.5,over=1.5,stair=0,orn=0,turn=-88)
    d=json.load(open(f'../../public/dioramas/tours/{S_}.json')); P=lambda q:np.array(q,float).reshape(-1,2)*[1,-1]; isle=next(P(a['ring'])[:-1] for a in d['areas'] if a['osm']=='way/1389425552'); isle=isle[0:]+(isle-isle.mean(0))/np.linalg.norm(isle-isle.mean(0),axis=1)[:,None]*1.6
    pl=plots(S_,430,((36.269685,126.912222),.70),inside=lambda x,y:np.hypot(x,y-20)<330); print('plots',len(pl),round(sum(a for *_,a in pl)))
    # willows stand on both sides of the walk round the pond and here and there between the lotus ponds
    line=lambda o:P(next(p['line'] for p in d['paths'] if p.get('osm')==o)); r=np.random.default_rng(4); W_=[]; from shapely.geometry import Polygon,Point,LineString; from shapely.ops import unary_union
    walks=unary_union([LineString(P(p['line'])) for p in d['paths'] if len(p['line'])>=4]); ponds=unary_union([Polygon(q) for q,*_ in pl]+[Polygon(P(a['ring'])) for a in d['areas'] if a['kind']=='water']); busy=unary_union([Polygon(P(b['ring'])) for b in d['buildings']]).buffer(6)
    def row(o,off,step,j=.9,k=(.95,1.5),keep=lambda x,y:True):
        q=line(o); L=LineString(q); u=np.arange(step*.4,L.length,step)
        for a in u:
            a+=r.uniform(-j,j); p=np.array(L.interpolate(a).coords[0]); e=np.array(L.interpolate(a+.5).coords[0])-np.array(L.interpolate(max(a-.5,0)).coords[0]); e/=np.linalg.norm(e)+1e-9; x,y=p+np.array([-e[1],e[0]])*off
            z=Point(x,y)
            if walks.distance(z)<1.5 or ponds.contains(z) or busy.contains(z) or np.hypot(x+3,y+76)<9 or np.hypot(x-26,y+72)<13 or not keep(x,y) or any(np.hypot(x-a_,y-b_)<5.5 for a_,b_,_ in W_): continue
            W_.append([round(x,1),round(y,1),round(r.uniform(*k),2)])
    row('way/366966596',2.3,8.5); row('way/366966596',-2.4,9.5); row('way/1338632950',2.3,9.); row('way/1338632950',-2.3,10.); row('way/367065974',2.3,13); row('way/367065974',-2.3,15)
    for p in d['paths']:
        if p['kind']=='footway' and p.get('osm') not in('way/366966596','way/1338632950','way/367065974','way/366966595') and len(p['line'])>=4 and np.hypot(*P(p['line']).mean(0)-[0,20])<260: row(p['osm'],float(r.choice([-2.2,2.2])),46.,6.)
    print('willows',len(W_))
    a,b=np.array([-4.6,-13.2]),np.array([-3.0,-74.6]); m=(a+b)/2; F=float(np.degrees(np.arctan2(*(b-a)[::-1])))
    D_=dict(name='궁남지',origin=dict(lat=36.269685,lon=126.912222),precinct=[],zones=[c(0,20,335)],style='sa',soil=False,only=['named'],face=-90,halls=t.H,edge='earth',bank=.75,isles={'way/860910100':[isle.round(1).tolist()]},
     channels=[dict(ring=q,depth=.5) for q,*_ in pl],lotus=[[*p,'lotus'] for _,p,_ in pl]+[[-11,-139.5,'lily'],[-150,270,'lily'],[-108,276,'lily'],[10,288,'lily'],[-160,300,'lily']],willows=W_,lawn=[isle.round(1).tolist()],skip=['way/1389425552'],slab=[[[-7.2,-13.2],[-2.6,-13.2],[-2.6,-5],[1.4,-5],[1.4,-3.4],[-11.6,-3.4],[-11.6,-5],[-7.2,-5]]],level=[[-6,-1,14,.0]],
     works=[dict(id='gn-bridge',name='',make='park_bridge',at=[round(float(v),2) for v in m],turn=round(F,1),clear=False,args=dict(l=round(float(np.linalg.norm(b-a)),1),w=2.7,rise=.95,deep=1.2))])
    save('궁남지','gungnam',D_); site(S_,main='way/860910101',view=[9,-27.5,3.2,-4.5,0,1.6],pine=.12,infill=False,plant=[],clear=[[0,0,62]],low=True)
def belt(site,R,old,file):
    """what the map holds between the tour's own square and a wider one, in the tour file's form (y down)"""
    from shapely.geometry import LineString,box as rect; import os
    a=json.load(open(os.path.expanduser('~/.cache/msa-diorama/lane-chungcheong/')+file)); B=rect(-R,-R,R,R).difference(rect(-old,-old,old,old)); out=dict(buildings=[],paths=[])
    for i,t,q,have in a:
        p=[(x,y) for x,y in zip(q[::2],q[1::2])]
        if 'highway' in t:
            g=LineString(p).intersection(B); k={'path':'footway','cycleway':'footway'}.get(t['highway'],t['highway'])
            for l in getattr(g,'geoms',[g]):
                if l.geom_type=='LineString' and l.length>3: out['paths'].append(dict(line=[round(float(v),1) for c in l.simplify(.3).coords for v in c],kind=k,osm=i,**({'name':t['name']} if t.get('name') else {})))
        elif 'building' in t and not have and i not in('way/471108578',) and all(abs(v)<R for c in p for v in c): out['buildings'].append(dict(ring=q,osm=i,kind=t['building']))
    return out
def knob():
    sys.path.insert(0,os.environ['S']); from drawn import Ground; g=Ground('tour-125988'); C0=(-79.,311.6); z0=float(g(*C0)); r=np.random.default_rng(12); o=[]
    for a,q,w,d,h in((-54,4.5,3.0,2.5,2.7),(-22,4.7,3.2,2.8,2.3),(12,4.6,3.4,3.0,2.9),(46,4.8,3.8,3.2,3.4),(82,4.8,4.0,3.2,3.8),(118,4.9,3.8,3.4,3.7),(152,4.8,3.8,3.2,3.3),(186,4.7,3.4,2.9,3.0),(216,4.6,3.2,2.7,3.1),(242,4.2,2.4,2.0,2.4),(-70,5.9,1.7,1.4,1.1),(250,6.2,2.0,1.6,1.3),(202,7.2,3.0,2.6,2.2),(168,7.6,3.4,3.0,2.8),(130,8.0,4.4,3.6,4.2),(96,8.4,5.0,3.8,4.8),(62,8.2,4.6,3.8,4.6),(28,7.8,3.8,3.0,2.9),(-6,7.4,2.6,2.2,1.6),(-36,7.6,2.0,1.6,1.0),(226,8.6,1.8,1.5,.9),(-78,9.6,1.2,1.0,.55),(262,9.4,1.0,.9,.5),(-62,10.5,3.4,2.4,.62),(-108,12.5,2.6,2.0,.55),(-40,11.5,2.4,2.0,.6)):
        b=np.radians(a+r.uniform(-4,4)); n=max(0.,np.sin(b)); top=h-.45-(.16*q*n if q<7 else .34*q*n); foot=min(float(g(C0[0]+(q+t)*np.cos(b),C0[1]+(q+t)*np.sin(b)))-z0 for t in(-d/2,0,d/2+.3))-.2; foot=min(foot,top-.4)
        o.append([round(float(v),2) for v in(q*np.cos(b),q*np.sin(b),foot,w*r.uniform(.92,1.12)*(1+.75*n),d*r.uniform(.92,1.12)*(1+.45*n),top-foot-r.uniform(0,1.5)*n,a+90+r.uniform(-22,22))])
    return o
ROCK=knob()
def slope():
    """the side of Busosanseong towards the river, on the ground as it is baked: the face of Nakhwaam, the rock along the water, a rail and the wood"""
    sys.path.insert(0,os.environ['S']); from drawn import Ground; from sights import run; g=Ground('tour-125988'); C0=np.array([-79.,311.6]); z0=float(g(*C0))
    rail=[[[x,y,round(float(g(C0[0]+x,C0[1]+y))-z0,2)] for x,y in q] for q in([(9.5,-12),(11.8,-8.5),(13,-4.5),(13.2,-.5)],[(-10.5,-9.5),(-12.6,-6),(-13.6,-2)])]
    def rows(p,c,z,lean,n=12,low=-78.4): s,C,_,N=run(np.array(p,float)+c,6.); return [[round(max(float(g(*(C[i,:2]-N[i,:2]*k))),low)-z,2) for k in np.linspace(0,lean,n)] for i in range(len(s))]
    face=dict(path=CR,rows=rows(CR,C0,z0,36.,18),lean=36.,spots=SPOT,shrubs=.15); shore=[]
    X=np.arange(196.,-176.,-6.); Y=[]
    for x in X: y=np.arange(280,420,.5); k=np.nonzero(g(np.full(len(y),x),y)<-72.8)[0]; Y.append(y[k[0]])
    from scipy.ndimage import gaussian_filter1d; Y=gaussian_filter1d(np.array(Y),1.2); q=np.c_[X,Y]
    for k in range(0,len(q)-1,21):
        p=q[k:k+22]; c=np.round(p.mean(0),1); z=round(float(g(*c)),2); p=(p-c).round(1).tolist(); shore.append(dict(id=f'bs-shore{k}',name='',keep=1,make='bluff',at=c.tolist(),turn=-90,z=z,clear=False,args=dict(path=p,rows=rows(p,c,z,16.,17,-79.),lean=16.,seed=k+3,cell=.8,wide=[1.8,5.],drop=[1.4,3.4],stand=4.6,shrubs=.04)))
    r=np.random.default_rng(8); P_=[]; path=np.array(CR,float)+C0; sp=lambda u,v:any(np.hypot((u-a)/c,(v-b)/d)<1.05 for a,b,c,d in SPOT)
    for _ in range(40000):
        x,y=r.uniform(-285,285),r.uniform(235,405); z=float(g(x,y)); steep=np.hypot(g(x+6,y)-g(x-6,y),g(x,y+6)-g(x,y-6))/12
        if not -74<z<-26 or steep<.22 or np.hypot(x-6,y-360)<33 or np.hypot(x+79,y-309)<(15 if y<316 else 12.5) or (abs(x+79)<17 and 290<y<309) or (abs(x-58)<14 and y>385): continue
        u=(path[0,0]-x)/(path[0,0]-path[-1,0]); v=(y-np.interp(x,path[::-1,0],path[::-1,1]))/36.; bare=0<u<1 and 0<v<1 and sp(u,v)
        if bare and r.random()<.86: continue
        gap=4.6 if 0<u<1 and 0<v<1 else 5.4
        if all((x-a)**2+(y-b)**2>gap**2 for a,b,*_ in P_): P_.append((x,y,r.random()<.6,r.uniform(.38,.62) if bare else r.uniform(.6,.95) if gap<5 else r.uniform(.85,1.25)))
    return face,z0,shore,rail,[[round(x,1),round(y,1),'needleleaved' if n else 'broadleaved',round(k,2)] for x,y,n,k in P_]
CR=[[37,12.4],[19,9.4],[-5,7.4],[-25,2.4]]
SPOT=[[.50,.36,.40,.34],[.40,.60,.38,.34],[.30,.84,.24,.20],[.70,.62,.22,.26],[.16,.46,.13,.20]]
def buso():
    face,z0,shore,rail,wood=slope(); print('wood',len(wood))
    t=T(); S_='tour-125988'; W_=lambda k:W+k; c=lambda x,y,r,n=20:[[round(x+r*np.cos(a),1),round(y+r*np.sin(a),1)] for a in np.linspace(0,2*np.pi,n+1)[:-1]]
    up=dict(roof='pal',steps=0,front='O',back='O',side='O',below='O',stair=0)
    t.h('471108580',3,2,name='사자루',turn=-61,w=8.6,d=4.9,floor=2.5,col=5.2,over=1.35,base=.35,orn=0,**up)
    t.new('bs-yeongil1',[558.2,-141.8],11.8,9.4,15,3,2,name='영일루',floor=2.9,col=5.5,over=2.15,base=.3,orn=3,stone_col=.55,**up)
    t.new('bs-banwol1',[-22.8,-182.8],11.8,9.2,-151,3,2,name='반월루',floor=2.5,col=5.0,over=1.8,base=.45,orn=0,**up)
    t.h('1443220872',3,2,name='부소산문',turn=-86,w=10.8,d=4.9,floor=2.9,col=5.5,over=1.6,base=.25,orn=0,**{**up,'below':'OGG','back':'O','side':'O'})
    t.new('bs-baekhwa1',[-79.,311.6],6.6,6.6,-60,1,1,name='백화정',sides=6,roof='moim',steps=0,front='R',back='R',side='R',base=2.3,col=3.0,over=1.35)
    g=frame([3.1,358.4],42); t.H[W_('471108576')]=dict(at=g(2.6,-.4),w=16.2,d=8.6,nx=7,ny=4,roof='pal',steps=0,front='DDDDDDD',back='W',side='W',base=2.1,col=3.0,over=1.35,orn=0,turn=42,also=[dict(at=g(-9.2,1.4),w=8.8,d=4.6,nx=3,ny=2,turn=-48,roof='pal',steps=0,front='W',back='D',side='DD',base=2.1,col=2.6,over=1.0,stair=0)])
    t.new('bs-goran-bell1',g(15.6,2.4),4.9,4.9,42,1,1,roof='moim',steps=0,front='V',back='V',side='V',base=1.2,col=2.6,over=1.1)
    t.H[W_('471108981')]=dict(name='삼충사',at=[193.4,-258.0],w=13.2,d=8.2,nx=3,ny=3,roof='pal',steps=1,front='DDD',back='W',side='W',base=.95,col=3.9,over=1.7,orn=2,turn=-84); t.h('471108980',3,2,name='의열문',turn=-83,roof='mat',steps=0,front='GGG',back='O',side='W',base=.4,col=3.2)
    q=frame([148.8,113.6],-122); t.new('bs-gungnyeo1',q(0,-4.2),9.8,7.0,-122,3,2,name='궁녀사',roof='mat',steps=1,front='DDD',base=.7,col=3.0); t.new('bs-gungnyeo2',q(0,9.9),4.2,3.2,-122,1,1,roof='mat',steps=0,front='G',back='O',base=.2,col=2.4)
    k=frame([-83.3,-482.4],-87); t.H[W_('1187606875')]=dict(name='부여객사',at=k(0,0),w=10.2,d=7.0,nx=3,ny=2,roof='mat',steps=0,front='DDD',back='W',side='W',base=.7,col=4.0,orn=0,turn=-87,also=[dict(at=k(s*11.2,.2),w=10.0,d=6.2,nx=3,ny=2,turn=-87,roof='pal',steps=0,front='DDD',back='W',side='W',base=.55,col=3.0) for s in(-1,1)])
    t.h('1187606877',5,2,name='부여동헌',turn=-85,front='GGGDD',**{**L_,'roof':'pal'}); t.h('1187606876',5,2,name='내동헌',turn=-83,front='DOOOD',**L_); t.h('1187606882',3,2,name='도강영당',turn=-84,roof='mat',steps=0,front='DOD',base=.5,col=2.9); t.h('1187606878',4,2,turn=-85,front='DDDD',**{**L_,'roof':'mat'}); t.h('1187606879',3,2,turn=-84,front='GGG',**L_)
    t.h('1388960095',1,1,name='하동정씨정려각',turn=-100,roof='mat',steps=0,front='V',back='W',side='V',base=.4,col=2.6); t.new('bs-mok1',[-137.9,-541.2],6.8,4.6,-90,2,1,roof='mat',steps=0,front='O',back='O',side='O',base=.15,col=2.7,over=1.0,podium=False,**P)
    sh=frame([193.4,-258.0],-84); wall=[sh(*p) for p in((-3.4,63.),(-24,63.),(-26,-13),(26,-13),(24,63.),(9.,63.))]
    pond=[[-40.1,-527.8],[-29.6,-527.8],[-29.6,-535.9],[-40.1,-535.9]]; o=np.array([-34.8,-531.8]); ring_=lambda f:[[round(float(v),1) for v in (np.array(p)-o)*f] for p in pond+pond[:1]]; L=lambda *q:[list(map(float,p)) for p in q]
    walk=lambda *q:dict(line=[v for x,y in q for v in(x,-y)],kind='footway',osm='')
    D_=dict(name='부소산성',origin=dict(lat=36.289373,lon=126.913126),precinct=[],zones=[c(4,211,18),c(558,-142,18),c(-23,-183,16),c(-79,311.6,14),c(6,360,30),c(149,113,22),[[162,-326],[228,-326],[226,-238],[162,-238]],[[-225,-440],[-120,-425],[-82,-392],[-40,-385],[45,-425],[45,-440],[190,-440],[190,-560],[80,-574],[-150,-574],[-150,-520],[-225,-530]]],style='sa',soil=False,only=['named','historic'],face=-90,rise=[[-80,326,24,13]],decks=[dict(ring=[list(map(float,g(-15,-6.2))),list(map(float,g(20,-6.2))),list(map(float,g(20,13.5))),list(map(float,g(-15,13.5)))],z=-69.6,wall='field')],skip=[W_('471108577'),W_('471108579'),W_('586485390'),W_('1187606880'),W_('1187606866')],halls=t.H,extra=t.X
     ,channels=[dict(ring=pond,depth=.45)],lotus=[[*o.tolist(),'lotus']],walls=[dict(line=wall[:3]+[wall[3]]+wall[4:],h=1.7),dict(line=[q(*p) for p in((-1.6,9.9),(-14,9.9),(-14,-9.5),(14,-9.5),(14,9.9),(1.6,9.9))],h=1.7)],
     level=[[4,211,11],[558,-142,11],[-23,-183,11],[3,360,32,-70.4],[-79,307,17,-30.4],[149,113,17],[193,-262,24],[200,-321,12],[-83,-486,34],[-35,-532,30],[-194,-503,26],[52,-531,30],[10,-480,26],[140,-478,24],[4,-550,22],[-138,-541,10]],
     yard=[c(-79,306,10.5),[[-.2,-524.6],[8.7,-524.5],[8.9,-573],[0,-573]],[[-106,-466],[-28,-463],[-28,-487],[-33,-508],[-89,-508],[-106,-499]],[[122,-481],[176,-478],[180,-508],[121,-509]],[[118,-447],[128,-442],[176,-448],[183,-475],[120,-476]]],lawn=[[[-150,-512],[-60,-512],[-20,-545],[-8,-545],[-8,-572],[-140,-572]],[[12,-490],[30,-490],[66,-488],[120,-486],[118,-512],[80,-516],[80,-572],[12,-572]],[[-222,-440],[-160,-440],[-150,-560],[-222,-524]]],
     works=[dict(id='bs-big',name='대형건물지',make='trace',at=[-194.2,-503.2],turn=-88,clear=False,args=dict(w=35,d=18.4,h=.3,nx=8,ny=5,size=2.4,edge=2.4,skip=[[2,2],[3,2],[4,2],[5,2]])),
      dict(id='bs-site2',name='',make='trace',at=[51.6,-530.6],turn=-89,clear=False,args=dict(w=38,d=14,h=.35,nx=0,ny=0)),dict(id='bs-site3',name='',make='trace',at=[-62.4,-531.4],turn=-90,clear=False,args=dict(w=8,d=11,h=.6,nx=2,ny=3,kind='post',size=.5,edge=1.6)),dict(id='bs-site4',name='',make='trace',at=[-10.6,-551],turn=-90,clear=False,args=dict(w=5.4,d=5.4,h=.5,nx=2,ny=2,kind='stone',size=1.1,edge=1.0)),
      dict(id='bs-kerb1',name='',make='stones',at=[-34.8,-531.8],turn=-90,clear=False,args=dict(paths=[ring_(1.08),ring_(1.5)],size=.45)),dict(id='bs-kerb2',name='',make='stones',at=[4.4,-549],turn=-90,clear=False,args=dict(paths=[L((x,24.),(x,-24.)) for x in(-4.7,-5.5,4.7,5.5)],size=.5)),
      dict(id='bs-museum',name='사비도성가상체험관',make='ribbed_hall',at=[-78.1,-436.1],turn=-84,clear=False,args=dict(w=41,d=18)),
      dict(id='bs-gold',name='',make='trace',at=[-199.7,-192],turn=-90,clear=False,args=dict(w=16,d=12,h=.45,nx=6,ny=5,kind='stone',size=.8,edge=1.2)),dict(id='bs-pagoda',name='',make='trace',at=[-199.7,-214],turn=-90,clear=False,args=dict(w=8,d=8,h=.45,nx=4,ny=4,kind='stone',size=.8,edge=1.)),
      *[dict(id=f'bs-store{i}',name='',make='trace',at=p,turn=a,clear=False,args=dict(w=w,d=7,h=.3,nx=n,ny=3,kind='stone',size=.8,edge=1.2)) for i,(p,a,w,n) in enumerate((([452,-68],-90,46,12),([452,-118],-90,46,12),([424,-93],0,34,9),([480,-93],0,34,9)))],
      dict(id='bs-dock',name='고란사선착장',make='pontoon',at=[58.6,408],turn=-78,clear=False,args=dict(l=62,w=7)),dict(id='bs-boat1',name='황포돛배',make='sailboat',at=[-60,418],turn=100,clear=False,args={}),dict(id='bs-boat2',name='',make='sailboat',at=[22,414],turn=-80,clear=False,args=dict(sail=False)),
      dict(id='bs-fence',name='',keep=1,make='fences',at=g(0,12.6),turn=42,clear=False,args=dict(paths=[[[-14.5,0,0],[19.5,0,0]]],h=1.0)),
      dict(id='nakhwaam',name='낙화암',make='bluff',keep=1,at=[-79,311.6],turn=-90,z=round(z0,2),clear=False,args=face),*shore,
      dict(id='bs-rock1',name='',make='boulders',at=[-79,311.6],turn=-90,clear=False,args=dict(stones=ROCK)),dict(id='bs-rock2',name='',make='stairs',at=[-79.,308.6],turn=-90,up=2.2,clear=False,args=dict(w=1.6,h=2.25,run=3.3)),dict(id='bs-rail',name='',make='fences',at=[-79,311.6],turn=-90,clear=False,args=dict(paths=rail,h=1.05))],
     trees=wood+[[-88.5,303.5,'needleleaved',1.0],[-68,304.5,'needleleaved',1.15],[*g(13.5,10.5),'broadleaved',.85],[*g(18,8),'broadleaved',.9]])
    save('부소산성','buso',D_); m=belt(S_,600,500,'belt.json'); m['paths']=[l for l in m['paths'] if not all(-2<x<13 and 518<y<601 for x,y in zip(l['line'][::2],l['line'][1::2]))]; m['areas']=[dict(ring=[v for x,y in [(-260,250),(-166,320),(-64,360),(19,377),(120,398),(180,396),(240,376),(240,240),(-260,170),(-260,250)] for v in(x,-y)],kind='forest',osm='')]; m['paths']+=[walk(*q) for q in ([(-213,-487),(-198,-485),(-176,-489),(-169,-486)],[(-218,-501),(-213,-487)],[(-169,-486),(-167,-504),(-175,-523),(-200,-521),(-217,-514),(-218,-501)],[(-169,-486),(-150,-462),(-146,-452)],[(74,-520),(12,-519),(-18,-519)],[(75,-541),(30,-540)])]
    site(S_,radius=600,more=m,main=dict(at=[-79,311],r=40,h=20),view=[-84,289,-22,-79,311,-26.6],pine=.75,infill=True,plant=[],front=115,dist=190,trees=7500,clear=[[-79,311,8],[-104,298,17],[-118,280,16],[-94,284,12],[-74,328,8],[-80,340,10],[558,-142,15],[-23,-183,13],[4,211,13]],low=True,shoreline=True,still=True)
def jeongnim():
    t=T(); S_='tour-126650'; F=-89; j=frame([3.5,-37.8],F); G=-.8; mv=lambda q:[j(*p) for p in q]; rc=lambda a,b,c,d:mv([(a,c),(b,c),(b,d),(a,d)]); C=dict(clear=False)
    rel=lambda o,q:[[round(x-o[0],2),round(y-o[1],2)] for x,y in q]; lo=lambda a,b,c,d:[[a,-d],[b,-d],[b,-c],[a,-c]]   # the maker's y runs against the front
    t.H[W+'860922352']=dict(name='부여 정림사지 석조여래좌상',w=26.4,d=8.4,nx=7,ny=3,mid=1.12,roof='mat',steps=0,turn=F,front='SESESES',back='SSSESSS',side='SSS',base=.45,col=3.5,over=1.75,orn=0)
    t.H[W+'1187606887']=dict(w=4.6,d=3.2,nx=1,ny=2,roof='pal',steps=0,turn=-95,front='G',back='O',side='O',base=.12,col=2.7,over=1.25,stair=0,orn=0)
    mus=dict(steps=0,arms=False,bare=True,stair=0,base=.45,col=4.0,over=1.5,**P); N_='정림사지박물관'
    t.new('jr-mus1',[173.6,-35.6],32.,13.4,0,8,3,name=N_,roof='mat',front='WNWDDWNW',back='WNWWWWNW',side='WDW',**mus); t.new('jr-mus2',[194.6,-49.6],27.,15.0,90,7,3,roof='mat',front='WNWWWNW',back='WNWWWNW',side='WNW',**mus)
    t.new('jr-mus3',[184.6,-76.6],45.,15.0,-90,11,3,roof='mat',front='WNWNWNWNWNW',back='W',side='WNW',**mus); t.new('jr-mus4',[150.2,-59.6],37.,14.4,180,9,3,roof='mat',front='WNWDDDWNW',back='W',side='WNW',**mus)
    R_=[lo(-25.5,-7.2,16.5,22.0),lo(7.2,25.5,16.5,22.0),lo(-7.,7.,15.3,23.2),lo(-25.5,-20.,-25.0,15.6),lo(20.,25.5,-25.0,15.6),lo(-33.1,-21.,-64.5,-25.4),lo(21.,33.1,-64.5,-25.4)]
    pads=[[x,-y,.62,.52,.32] for s in(-1,1) for x,y in [(s*a,b) for a in(20.9,24.6) for b in np.arange(-22.,14.,3.9)]+[(s*a,b) for a in np.arange(9.3,25,3.9) for b in(17.4,21.1)]+[(s*a,b) for a in(22.4,27.,31.6) for b in np.arange(-62.,-26.,4.4)]]+[[x,-y,.7,.6,.45] for x in(-5.4,-1.9,1.9,5.4) for y in(16.8,21.6)]
    o=np.array([-9.9,-86.5]); e=np.array([19.,-88.1])-o; n_=np.array([-10.5,-97.])-o; q=lambda a,b:[[round(float(v),1) for v in o+e*x+n_*y] for x,y in((a,0),(a,1),(b,1),(b,0))]; pw,pe=q(0,.392),q(.465,1); grow=lambda r,k:[[round(float(v),1) for v in p] for p in (lambda m:[np.array(p)+np.sign(np.array(p)-m)*k for p in r])(np.mean(r,0))]
    rng=np.random.default_rng(11); tr=[]
    def grove(kind,n,x0,x1,y0,y1,k0,k1,gap=4.2):
        for _ in range(n*30):
            if n<=0: break
            x,y=rng.uniform(x0,x1),rng.uniform(y0,y1)
            if all(np.hypot(x-a,y-b)>gap for a,b,*_ in tr): tr.append([round(x,1),round(y,1),kind,round(rng.uniform(k0,k1),2)]); n-=1
    grove('needleleaved',13,-39,-33,-84,-14,1.1,1.5); grove('needleleaved',6,-26,-6,-142,-112,1.1,1.45,6); grove('needleleaved',6,18,58,-140,-108,1.1,1.4,6); grove('broadleaved',15,50,72,-70,8,.9,1.35,5.5); grove('broadleaved',10,-34,60,46,66,.7,1.15,6.5); grove('broadleaved',6,78,112,-96,-40,.8,1.2,8)
    lane=lambda w,*p:(lambda u:[[round(float(a),1) for a in v] for v in u])(list(__import__('shapely.geometry').geometry.LineString(p).buffer(w/2,cap_style=2).exterior.coords)[:-1])
    D_=dict(name='정림사지',walling='rubble',wall=1.6,origin=dict(lat=36.2796849209123,lon=126.913246608324),precinct=[],style='sa',soil=False,face=-90,only=['named'],skip=[W+'860922355',W+'860922356',W+'860922354'],halls=t.H,extra=t.X,
     zones=[[[-41,-156],[84,-149],[84,-104],[212,-93],[212,-12],[78,8],[74,42],[-38,90],[-43,86]]],
     level=[[3.5,-30,40,G],[3.5,18,34,G+.1],[-26,-40,20,G],[34,-40,18,G],[-20,-62,14,G],[27,-62,14,G],[4,-94,22,-1.95],[7,-138,26,-2.0],[174,-54,44,3.4]],
     yard=[rc(-20,20,-50.4,15.4),rc(-38,38,22,36),rc(-38,-25.4,-25,24),rc(25.4,38,-25,24),lane(3.4,j(0,35),j(0,50)),lane(3.2,j(0,59),[5,-120],[7.9,-150]),lane(7.5,[7.9,-151],[8.4,-159],[9,-166]),lane(3.2,j(36,28),[70,-62],[110,-58],[142,-58])],lawn=[],
     channels=[dict(ring=pw,depth=1.,),dict(ring=pe,depth=1.)],bank=.95,lotus=[[round(float(np.mean(r_,0)[0]+a),1),round(float(np.mean(r_,0)[1]+b),1),'pads'] for r_ in(pw,pe) for a,b in((0,0),(3,2),(-3,-2),(2,-3))],trees=tr,
     works=[dict(id='jr-fence',name='',make='iron_lattice',at=j(0,0),turn=F,z=G,args=dict(paths=[[[-5.2,-5.2],[5.2,-5.2],[5.2,5.2],[-5.2,5.2],[-5.2,-5.2]]]),**C),
      dict(id='jr-plinth',name='회랑 터',make='tile_plinth',at=j(0,0),turn=F,z=G,args=dict(rings=R_,flat=[[2,.45]],pads=[[round(float(v),2) for v in p] for p in pads],skirt=.8),**C),
      dict(id='jr-mound',name='금당 터',make='turf_mound',at=j(0,-26.25),turn=F,z=G,args={},**C),
      dict(id='jr-deck',name='',make='plank_steps',at=j(0,19.25),turn=F,z=G,args=dict(w=5.4),**C),
      dict(id='jr-chimi',name='',make='owl_tails',at=[3.66,17.06],turn=F,on='부여 정림사지 석조여래좌상',up=8.62,args=dict(x=13.75),**C),
      dict(id='jr-pond',name='',make='pond_wall',at=[4.4,-92.4],turn=-90,z=-1.65,args=dict(rings=[rel([4.4,-92.4],r_) for r_ in(pw,pe)]),**C),
      dict(id='jr-buddha',name='',make='worn_buddha',at=[3.66,17.6],turn=F,on='부여 정림사지 석조여래좌상',up=.42,args={},**C),
      *[dict(id=f'jr-rail{i}',name='',make='iron_lattice',at=[round(float(v),1) for v in np.mean(r_,0)],turn=-90,z=-1.57,args=dict(paths=[(lambda c_,g_:[[round(float(x-c_[0]),1),round(float(y-c_[1]),1)] for x,y in g_+g_[:1]])(np.mean(r_,0).round(1),grow(r_,.42))],sill=.05),**C) for i,r_ in enumerate((pw,pe))]])
    save('정림사지','jeongnim',D_); v=j(-8.2,16.); w=j(0,0); site(S_,main='jeongnimsa',view=[*v,1.35,*w,3.5],pine=.4,infill=True,clear=[[*j(0,-20),50],[*j(0,30),22],[4,-92,20],[174,-54,46]],low=True)
def cheong():
    from scipy.ndimage import gaussian_filter1d as G1
    import land,cv2
    t=T(); S_='tour-126004'; O_=(37.00436,128.171944); r_=land.Relief(*O_,450); h_=lambda x,y:float(r_.at(x,y)); rd=lambda q:[[round(float(a),1) for a in p] for p in q]
    up=dict(roof='pal',steps=0,front='O',back='O',side='O',below='O',stair=0); W_=lambda k:W+'10842302'+k; mv=lambda f,q:rd([f(*p) for p in q])
    hb=frame([-33.8,62.9],-94)
    t.H[W_('91')]=dict(name='한벽루',at=[-33.8,62.9],w=9.6,d=7.0,nx=4,ny=3,floor=2.15,col=5.1,over=1.9,base=.3,orn=3,turn=-94,**{**up,'steps':1},also=[dict(at=rd([hb(-7.9,-.5)])[0],w=6.2,d=2.9,nx=3,ny=1,turn=-94,floor=1.15,col=3.55,over=1.15,base=.3,orn=0,stone_col=.6,**{**up,'roof':'mat'})])
    t.H[W_('92')]=dict(name='응청각',w=7.2,d=3.7,nx=3,ny=2,turn=-96,floor=2.3,col=4.9,over=1.3,base=.35,orn=0,**{**up,'front':'NDN','back':'NDN','side':'WN','below':'W'})
    t.H[W_('93')]=dict(name='금병헌',w=12.8,d=5.6,nx=6,ny=3,turn=-80,roof='pal',steps=0,front='NDDOOO',back='WWWDDD',side='WOW',base=.6,col=3.2,over=1.4,**P)
    t.H[W_('94')]=dict(name='금남루',w=9.9,d=5.4,nx=3,ny=2,turn=-77,floor=2.7,col=5.4,over=1.75,base=.3,orn=0,stone_col=.95,**up)
    t.H[W_('95')]=dict(name='팔영루',w=9.8,d=4.6,mid=1.1,col=2.9,over=1.65,orn=0,turn=-66,gate=dict(rubble=True,flat=True,w=13.4,d=8.0,h=4.0,crest=.75,panel=6.4,arches=[[0,3.0,2.9]]),nx=3,ny=2,roof='pal',steps=0,base=.25,podium=False,front='R',back='R',side='R',stair=0)
    t.new('cp-yumul1',[114.6,-37.7],25.6,16.2,-117,7,4,name='제천유물전시관',roof='pal',steps=0,front='WDDDDDW',back='WWWWWWW',side='WWWW',base=.9,col=4.2,over=1.9,**P)
    F=-55; d_=frame([78,-53],F); wg=dict(arms=False,bare=True,nx=3,ny=1,w=7.2,d=2.5,roof='woo',steps=0,base=.5,col=2.6,over=1.0,stair=0,**P)
    t.new('cp-dohwa1',rd([d_(0,0)])[0],15.1,5.2,F,5,1); t.H[E+'cp-dohwa1']=dict(name='도화리 고가',at=rd([d_(0,0)])[0],turn=F,**{**wg,'nx':5,'w':12.9,'d':3.0},front='DDODD',back='W',side='W',also=[dict(at=rd([d_(s*5.2,5.2)])[0],turn=F-s*90,front='DDO' if s<0 else 'ODD',back='W',side='D',**wg) for s in(-1,1)])
    K=-50; k_=frame([51,-41],K); hu=dict(arms=False,bare=True,steps=0,base=.55,col=2.7,over=1.1,**P)
    t.new('cp-husan1',rd([k_(0,-1)])[0],17.6,6.6,K,7,2); t.H[E+'cp-husan1']=dict(name='후산리 고가',at=rd([k_(0,-1)])[0],w=15.4,d=4.4,nx=7,ny=2,turn=K,roof='pal',front='WDDOODD',back='W',side='W',**hu,also=[dict(at=rd([k_(-5.6,4.6)])[0],w=6.6,d=4.2,nx=3,ny=2,turn=K+90,roof='mat',front='DDG',back='WNW',side='W',stair=0,**hu)])
    J=-90; j_=frame([12,-57],J)
    t.new('cp-jigok1',rd([j_(2.6,-4.8)])[0],11.4,6.4,J,4,2); t.H[E+'cp-jigok1']=dict(name='지곡리 고가',at=rd([j_(2.6,-4.8)])[0],w=9.2,d=4.3,nx=4,ny=2,turn=J,roof='pal',front='DODD',back='W',side='W',**hu,also=[dict(at=rd([j_(5.05,-.4)])[0],w=4.5,d=4.3,nx=2,ny=2,turn=J-90,roof='pal',front='DD',back='W',side='W',stair=0,**hu)])
    t.new('cp-jigok2',rd([j_(-7.6,-.8)])[0],9.0,4.6,J+90,3,1,roof='mat',front='GGW',back='W',side='W',**{**hu,'base':.3,'col':2.4,'over':.9}); t.new('cp-jigok3',rd([j_(-1.6,7.8)])[0],9.2,4.4,J,3,1,roof='mat',front='WGD',back='WOD',side='W',**{**hu,'base':.25,'col':2.5,'over':.9})
    H_=-135; q_=frame([101,-60],H_)
    t.new('cp-hwang1',rd([q_(0,-1)])[0],11.6,6.6,H_,4,2,name='황석리 고가',roof='pal',front='GDOD',back='W',side='W',**hu); t.new('cp-hwang2',rd([q_(5.4,6.0)])[0],8.2,4.4,H_-90,3,1,front='GWD',arms=False,**C_)
    t.new('cp-cho1',[37.5,-64.4],9.8,6.0,-80,3,2,front='DDG',arms=False,**C_); t.new('cp-cho2',[47.4,-65.6],7.0,4.4,-170,3,1,front='GOG',back='W',side='W',arms=False,**{**C_,'col':1.9}); t.new('cp-cho3',rd([d_(-12.6,7.5)])[0],6.0,4.0,F+90,2,1,front='GG',arms=False,**{**C_,'col':1.9})
    Y=-88; y_=frame([-166.4,45],Y)
    t.H['청풍향교']=dict(at=rd([y_(0,-17)])[0]); t.H.pop('청풍향교')
    t.new('cp-hyang1',rd([y_(0,-16.4)])[0],12.4,8.6,Y,3,3,name='청풍향교 대성전',roof='mat',steps=0,front='R',back='W',side='W',core='DDD',base=1.0,col=3.4,over=1.5,orn=0)
    t.new('cp-hyang2',rd([y_(0,-8.2)])[0],7.2,4.0,Y,3,1,roof='mat',steps=0,front='GGG',back='O',side='W',base=.4,col=2.6,over=.9)
    t.new('cp-hyang3',rd([y_(0,14)])[0],11.6,7.2,Y,3,2,name='명륜당',roof='pal',steps=0,front='DDD',back='DDD',side='W',base=.7,col=3.0,over=1.3)
    for i,s in enumerate((-1,1)): t.new(f'cp-hyang{4+i}',rd([y_(s*10.6,3.6)])[0],9.6,4.6,Y-s*90,4,1,name='동재' if s>0 else '서재',roof='mat',steps=0,front='DDDD',back='W',side='W',base=.5,col=2.6,over=.8)
    b_=frame([-12.9,-34.6],-100); t.new('cp-budd1',[-12.9,-34.6],7.8,6.6,-100,3,2,name='물태리 석조여래입상 보호각',roof='mat',steps=0,front='ROR',back='W',side='R',base=.4,col=3.6,over=1.35,orn=0,stair=0)
    hexa=dict(roof='moim',steps=0,front='O',back='O',side='O',below='O',stair=0,base=.2,orn=0)
    t.new('cp-mangwol1',[-213,239],9.4,9.4,-60,1,1,name='망월루',sides=8,floor=1.9,col=4.5,stone_col=1.4,over=1.5,**hexa); t.new('cp-gwansu1',[-135,82],7.6,7.6,-30,1,1,name='관수정',sides=6,floor=2.2,col=4.7,stone_col=1.5,over=1.5,**hexa)
    # the fortress follows a level line round the summit that hangs a little lower on the west
    g=np.arange(-420,-60,2.); X,Y_=np.meshgrid(g,np.arange(60,420,2.)); Z=np.array([[h_(x,y) for x in g] for y in Y_[:,0]])-.04*(X+215)
    v,_=cv2.findContours((Z>22.4).astype(np.uint8),cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE); v=max(v,key=len)[:,0]; q=G1(np.c_[g[v[:,0]],60+2.*v[:,1]],4,axis=0,mode='wrap')[::4]; print('fortress',round(np.linalg.norm(np.diff(np.r_[q,q[:1]],axis=0),axis=1).sum()))
    u=np.concatenate([q+(np.roll(q,-1,0)-q)*k for k in np.linspace(0,1,12)[:-1]]); gp=u[int(np.argmin(np.hypot(u[:,0]+169.6,u[:,1]-151)))]; print('gate',gp,h_(*gp)); ring=rd(np.r_[q,q[:1]])
    a_=np.degrees(np.arctan2(*(np.array([-169.2,140])-gp)[::-1])); gate=[round(float(gp[0]),1),round(float(gp[1]),1),round(float(a_),1),3.4,7.0]
    c=lambda x,y,r,n=20:[[round(x+r*np.cos(a),1),round(y+r*np.sin(a),1)] for a in np.linspace(0,2*np.pi,n+1)[:-1]]
    from shapely.geometry import Polygon as Pg,LineString as Ls,Point as Pt; from shapely.ops import unary_union as Uu,nearest_points as Np
    cot=[(40,-71.4),(51.4,-70),(50.4,-59),(30.6,-59.5),(31.6,-72.4),(36.6,-71.8)]
    plots=[('dohwa',d_,F,[(-1.6,12),(-16.4,12),(-16.4,-3.4),(8.8,-3.4),(8.8,12),(1.6,12)],1.55,'thatch'),('husan',k_,K,[(-1.6,12),(9.6,12),(9.6,-4.6),(-10.2,-4.6),(-10.2,12),(-4.8,12)],1.5,'tile'),('jigok',j_,J,[(-6.2,7.8),(-10.4,7.8),(-10.4,-8.6),(9.4,-8.6),(9.4,7.8),(3.0,7.8)],1.5,'tile'),('hwang',q_,H_,[(2.8,9.4),(8.8,9.4),(8.8,-5.2),(-7.2,-5.2),(-7.2,9.4),(-.6,9.4)],1.5,'tile'),('cot',lambda x,y:np.array([x,y]),-90,cot,1.45,'tile')]
    ways=[Ls(p) for p in ([[60,-96],[29,-90],[-16,-70]],[[40,-119],[29,-90],[18,-72]],[[-17,-69],[18,-72],[23,-73],[96,-83],[105,-67],[127,-62]],[[23,-73],[26,-48],[-1,-3]],[[100,-17],[87,-16],[82,-23],[62,-21],[32,-12]])]
    soil=[Pt(33,-55.4).buffer(5.6),Ls([(33,-55.4),(25.6,-51)]).buffer(1.7),Ls([(33,-55.4),(40,-52)]).buffer(1.7),Ls([(59.6,-2.6),(66,-8.6),(76,-9.4)]).buffer(1.9)]
    for _,f_,_,p,_,_ in plots:
        q=[f_(*v) for v in p]; m=(np.array(q[0])+q[-1])/2; w=min(ways,key=lambda l:l.distance(Pt(*m))); soil+=[Pg(q).buffer(2.3),Ls([m,Np(w,Pt(*m))[0].coords[0]]).buffer(2.1)]
    soil=Uu(soil).buffer(2.2).buffer(-2.2).buffer(-1.).buffer(1.); soil=[rd(g_.exterior.simplify(.35).coords) for g_ in getattr(soil,'geoms',[soil])]; print('earth',[len(q) for q in soil])
    o=frame([67.8,-104.7],-66); D_=dict(name='청풍문화유산단지',origin=dict(lat=O_[0],lon=O_[1]),precinct=[],style='sa',soil=False,face=-90,only=['named','historic'],skip=[W_('89'),W_('88')],halls=t.H,extra=t.X,
     zones=[[[-100,45],[-95,90],[-14,82],[-14,40],[-48,0],[-24,-20],[0,-20],[30,-28],[62,-26],[92,-30],[99,-20],[127,-22],[137,-44],[118,-60],[104,-80],[88,-122],[52,-118],[30,-86],[-20,-70],[-50,-40],[-84,0]],[[-190,18],[-144,18],[-144,74],[-190,74]],c(-226,222,105),c(-135,82,9)],
     level=[[-34,63,12],[-56,68,9],[-76,65,11],[-63,12,10],[66,-101,17,-.8],[78,-136,15,-5.0],[104,-141,30,-5.4],[52,-158,24,-5.4],[78,-54,14],[51,-41,13],[12,-57,13],[101,-61,10],[41,-65,9],[-13,-35,7],[-167,34,18,-7.0],[-167,63,16.5,-2.6],[-213,239,8],[-135,82,6],[44.6,10.4,21],[33,-57,5],[114.6,-37.7,17]],
     decks=[dict(ring=mv(y_,[(-15,20.5),(15,20.5),(15,-7),(-15,-7)]),z=-7.0,wall='field'),dict(ring=mv(y_,[(-12,-5.4),(12,-5.4),(12,-23),(-12,-23)]),z=-2.6,wall='field'),dict(ring=mv(o,[(-24,11),(24,11),(24,3.0),(-24,3.0)]),z=-.85,wall='field')],
     walls=[dict(line=mv(y_,p),h=1.5) for p in ([(-3.4,-8.2),(-11.6,-8.2),(-11.6,-22.6),(11.6,-22.6),(11.6,-8.2),(3.4,-8.2)],[(-2,20),(-14.6,20),(-14.6,-4)],[(2,20),(14.6,20),(14.6,-4)])]+[dict(line=mv(o,p),h=1.7) for p in ([(-7,-.5),(-22,-1.5),(-34,-6)],[(7,-.5),(22,-1.5),(34,-6)])],
     yard=[[[-98,56],[-94,58],[-46,58],[-46,57],[-20,55],[-20,46],[-60,40],[-84,42],[-96,48]],*soil],lawn=[],
     rampart=dict(stones=True,h=3.4,t=1.1,walk=1.8,bank=3.0,crest=.35,floor='soil',lines=[ring],gaps=[gate],fine=[[gate[0],gate[1],40]],flags=[dict(at=gate[:2],r=60,step=7.,colors=['orangered','yellow','navy','white'])]),
     works=[dict(id='cp-stair1',name='',make='stairs',at=rd([o(0,11.2)])[0],turn=-66,z=-.8,clear=False,args=dict(w=13.,h=4.3,run=9.6,down=.8)),
      dict(id='cp-stairhb',name='',make='stairs',at=rd([hb(-11.2,-.5)])[0],turn=176,on='한벽루',up=1.35,clear=False,args=dict(w=1.7,h=1.3)),
      dict(id='cp-stairh1',name='',make='stairs',at=rd([y_(0,-5.4)])[0],turn=Y,z=-2.6,clear=False,args=dict(w=3.0,h=4.4,run=7.0)),dict(id='cp-stairh2',name='',make='stairs',at=rd([y_(0,20.5)])[0],turn=Y,z=-7.0,clear=False,args=dict(w=3.0,h=3.4,run=5.6)),
      dict(id='cp-stairf',name='',make='stairs',at=rd([gp+np.array([np.cos(np.radians(a_)),np.sin(np.radians(a_))])*2.2])[0],turn=gate[2],clear=False,z=round(h_(*gp)+.1,1),args=dict(w=2.6,h=5.0,run=17.,down=1.2)),
      *[dict(id=f'cp-wall-{n}',name='',make='mudwall',at=rd([f_(0,0) if n!='cot' else (40,-65)])[0],turn=u,clear=False,args=dict(h=h1,top=tp,paths=[[[round(x-(40 if n=='cot' else 0),1),round(y+65 if n=='cot' else -y,1)] for x,y in p]])) for n,f_,u,p,h1,tp in plots],
      dict(id='cp-mill',name='연자방아',make='straw_shed',at=[33,-55.4],turn=0,args={}),dict(id='cp-chojeong',name='',make='straw_shed',at=[36,-88],turn=20,args=dict(r=2.7,n=6,mill=False,base=.35)),dict(id='cp-lake',name='',make='straw_shed',at=[30,96],turn=20,args=dict(r=2.7,n=6,mill=False,base=.35)),
      dict(id='cp-museum',name='수몰역사관',make='gable_hall',at=[44.6,10.4],turn=-41,clear=False,args={}),
      dict(id='cp-buddha',name='',make='figure',at=[-12.9,-34.4],turn=-100,on='물태리 석조여래입상 보호각',up=.4,clear=False,args=dict(kind='buddha',h=3.1,mat='granite',pedestal=[[1.9,1.5,.3,'granite','box']])),
      *[dict(id=f'cp-stele{i}',name='',make='stele',at=rd([o(x,y)])[0],turn=-66,clear=False,args=dict(h=2.0,w=.85,cap=.6)) for i,(x,y) in enumerate(((-9.6,6.4),(-12.6,6.8)))]])
    save('청풍문화유산단지','cheongpung',D_)
    site(S_,main=W_('91'),view=[-52,40,5.8,-36,63,6.3],infill=False,pine=.55,trees=6500,low=True,shoreline=True,clear=[[-60,45,14],[-34,52,12],[-213,239,21],[-188,226,14],[-172,168,12],[-34,92,15],[-60,98,12],[-26,44,13],[-46,44,12],[-63,8,17],[-58,-10,10],[108,-52,11],[114.6,-37.7,16],[-135,82,11],[-131,72,8]])
def muryeong():
    from scipy.interpolate import RBFInterpolator
    from shapely.geometry import Polygon,Point,LineString
    from shapely.ops import unary_union
    import land
    t=T(); S_='tour-126681'; C=dict(clear=False); C0=88.6   # 배치도의 높이에서 뺄 값
    # 1994년 정비공사 배치도(공공누리 제1유형)의 등고선에서 읽은 높이
    G=np.array([(45,158,99),(40,142,95.5),(33,117,92),(21,96,90),(0,85,87),(-15,72,85),(-45,22,85),(-32,-6,84.6),(20,165,105),(0,157,101.5),(-20,140,99.5),(-8,121,95.5),(-14,98,92),(10,130,95.5),(30,200,109),(58,212,110),(10,200,106),(34,182,106.5),(2,147,99.5),
     (70,215,111.5),(77,231,114.5),(72,200,109),(70,180,107),(71,165,105.6),(56,150,102),(52,130,98),(50,112,95),(48,100,94.4),(60,95,94.3),(56,87,93.9),(65,86,93.9),(75,85,93.7),(88,87,93.6),(54,76,91.8),(62,53,89.4),(61,43,88),(59,10,84),(55,-7,82.4),(43,-17,82),(32,-26,82.3),(21,-29,82.8),(8,-33,83.6),(-6,-30,84.2),(-14,-30,84.4),(-31,-37,84.7),
     (75,74,91.5),(82,70,91.5),(90,60,90),(86,46,88.6),(98,40,89.3),(110,20,85),(85,10,83.5),(100,-10,79.5),(90,-30,76.5),(80,-38,77.5),(63,-39,79.4),(37,-36,81.6),(95,-45,74.8),(112,-39,73.6),(130,-45,72.8),(150,-21,73),(166,-38,72.6),(120,-60,73),(143,-52,72.6),
     (88.6,92,93.7),(90,100,94),(92,118,95),(94,140,97.3),(95,161,100.2),(97,165,101.4),(110,165,103),(124,163,103.3),(145,165,103.6),(155,174,104.2),(159,183,105),(157,200,107),(150,218,110),(140,235,114.5),(138,244,117),(122,246,121),(100,230,117),(160,230,109),(176,200,98),(176,170,93.5),
     (100,150,95.5),(106,140,90),(116,117,85.5),(135,101,80),(150,150,98.5),(150,135,94),(150,112,85),(150,96,80),(120,140,91.5),(106,100,85.5),(104,75,85.6),(126,152,97.5),(118,85,81),(135,60,79.5),(140,20,79),
     (-43,7,85.2),(-28,11,87),(-13,25,89.3),(6,48,91),(20,65,92),(36,78,93),(47,85,93.7),(-20,40,87.4),(-30,60,85.4),(-37,-20,84.8),(-50,-30,85.6),(-60,-45,85.6),(-65,-5,95.5),(-78,-8,95.5),(-52,-14,91),(-80,-30,90),(-100,0,89),(-82,18,89),(-61,29,85.4),(-81,35,84.6),(-102,36,83.7),(-128,39,82.2),(-150,42,80.6),
     *[(x,y,83.2) for x in(-131,-118,-104,-90) for y in(46,60,74)],(-145,50,81.2),(-147,66,81.2),(-80,50,85),(-76,63,87),(-72,73,90),(-60,75,91.5),(-40,76,90.5),(-26,86,91),
     (-29,-48,84.6),(-24,-73,84.3),(-20,-95,83.9),(-17,-112,83),(-16,-135,81.5),(10,-108,82.5),(30,-88,80.5),(62,-73,78.4),(90,-73,75.4),(103,-69,74)],float)
    f=RBFInterpolator(G[:,:2],G[:,2]-C0,kernel='thin_plate_spline',smoothing=1.); dem=land.Relief(36.462111,127.11364,450,hill=True); hull=Polygon(G[:,:2]).buffer(0) if 0 else __import__('shapely.geometry').geometry.MultiPoint(G[:,:2]).convex_hull.buffer(4)
    def nat(q):
        q=np.atleast_2d(np.array(q,float)); d=np.array([hull.exterior.distance(Point(p))*(-1 if hull.contains(Point(p)) else 1) for p in q]); w=np.clip(1-d/38,0,1); w=w*w*(3-2*w); z=np.array([float(dem.at(*p)) for p in q]); return z*(1-w)+f(q)*w
    ax=np.arange(-450,451,12.); pins=[]; N={}
    for i,x in enumerate(ax):
        for j,y in enumerate(ax):
            p=Point(x,y); d=0 if hull.contains(p) else hull.exterior.distance(p); z=float(nat([[x,y]])[0]) if d<38 else float(dem.at(x,y)); N[i,j]=z
            if d<38: pins.append([float(x),float(y),round(z,2)])
    # 웅진백제역사관: 앞 광장은 낮고, 옥상 마당은 뒤쪽 땅과 이어진다
    bow=[(-103,-150.5),(-102.8,-162),(-101.3,-174),(-98.2,-181.5),(-92.4,-188),(-82.6,-194.6),(-75.7,-198),(-68.7,-199.8),(-62.8,-199),(-54.8,-195),(-46.4,-189.4)]; bk=[(-46,-181),(-56,-172),(-64,-158),(-78,-150),(-96,-147)]; hb=Polygon(bow+bk); up_=Polygon([(-101,-148),(-78,-150),(-64,-158),(-56,-172),(-45,-182),(-22,-176),(-20,-146),(-40,-126),(-98,-130)]); lo_=Polygon([(-124,-146),(-104,-146),(-103,-176),(-92,-189),(-68,-201),(-45,-191),(-34,-198),(-40,-222),(-90,-222),(-124,-196)])
    PN={(p[0],p[1]):p for p in pins}
    for i,x in enumerate(ax):
        for j,y in enumerate(ax):
            p=Point(x,y); v=-10. if hb.buffer(-.5).contains(p) else -5.75 if up_.buffer(3).contains(p) else -10. if lo_.buffer(3).contains(p) else None
            if v is not None: N[i,j]=v; PN[float(x),float(y)]=[float(x),float(y),v]
    for (x,y),v in {(-102,-150):-10.,(-114,-150):-10.,(-114,-138):-5.75,(-126,-138):-6.6}.items(): N[int((x+450)//12),int((y+450)//12)]=v; PN[float(x),float(y)]=[float(x),float(y),v]
    # 무덤 앞마당은 평평하다
    for (x,y),v in {(42,90):5.0,(54,90):5.2,(66,90):5.2,(78,90):5.15,(90,90):4.9,(42,78):4.6,(54,78):4.9,(66,78):4.9,(78,78):4.85,(90,78):4.5}.items(): N[int((x+450)//12),int((y+450)//12)]=v; PN[float(x),float(y)]=[float(x),float(y),v]
    pins=list(PN.values())
    def drawn(x,y): i,j=int((x+450)//12),int((y+450)//12); u,v=(x-ax[i])/12,(y-ax[j])/12; return N[i,j]*(1-u)*(1-v)+N[i+1,j]*u*(1-v)+N[i,j+1]*(1-u)*v+N[i+1,j+1]*u*v
    def smooth(q,step=2.4):   # 모서리를 둥글린 닫힌 외곽선
        L=Polygon(q).buffer(3.2).buffer(-6.4).buffer(3.2).exterior; n=int(L.length/step); r=np.array([L.interpolate(L.length*i/n).coords[0] for i in range(n)]); r=r if np.sum(r[:,0]*np.roll(r[:,1],-1)-np.roll(r[:,0],-1)*r[:,1])>0 else r[::-1]; return np.c_[r,[drawn(*p) for p in r]]
    near=lambda R,p:int(np.hypot(*(R[:,:2]-p).T).argmin())
    # 무령왕릉, 5·6호분과 1~4호분이 한 잔디 언덕에 이어진다
    A=smooth([(57.5,96.6),(62,93.6),(68,91.2),(76,90.4),(82,91.4),(87,94.2),(88.8,101),(89.6,116),(91.2,131),(91.8,146),(92.2,160),(95.4,167),(104,168.4),(114,168.6),(124,167),(136,167.4),(146,168.6),(152.6,175),(155,184),(153.4,200),(147,212),(136,219),(118,217),(100,206),(84,203),(68,203),(54,195),(43,183),(34,169),(27,152),(17,134),(7,114),(-1,96),(-3,78),(0,66),(5,57),(11,57.4),(23,69.4),(37.4,81.6),(48,88.6),(53,92.6)])
    d6,d5=(61.4,97.4,-104),(82.6,95.,-81); z=lambda x,y:round(float(drawn(x,y)),2)
    H_=lambda *q:[[x,y,round(h-C0,2)] for x,y,h in q]
    top=H_((71,131,102.6),(67,116,100.2),(79,114,99.4),(72,146,103.9),(71,158,104.8),(70,172,106.2),(70,184,107.2),(62,140,101.8),(60,126,99.8),(59,114,98.3),(58,106,96.8),(74,105,98.9),(70,99,97.1),(78,98,97.1),(84,104,96.9),(84,120,98.4),(84,134,100),(85,150,102),(86,164,103.6),(88,178,105.4),(90,190,107.4),(56,160,103),(60,174,105.6),
      (104,176,105.6),(115.6,176,106),(125,177,106),(134,177.4,106),(148,175,105.6),(110,171.4,105),(120,171.4,105.3),(130,171.2,105.3),(142,172,105.2),(118,185,106.6),(132,186,106.8),(146,186,106.8),(126,192,108),(140,192,108.2),(139,206,108.9),(126,206,109.2),(112,196,107.6),(100,190,107))
    top+=[[x,y,round(float(nat([[x,y]])[0]),2)] for x in range(2,48,8) for y in range(62,198,8) if Polygon(A[:,:2]).buffer(-3).contains(Point(x,y))]
    hump=[[71,131,12.4,3.3,1.5],[66.4,116,8.,2.9,1.35],[79.6,113.6,7.2,2.6,1.3],[115.6,176,6.4,2.7,1.25],[125,177.2,5.6,2.5,1.25],[134.2,177.6,5.2,2.3,1.25],[148,174.8,5.,2.1,1.25],[139,206,9.,1.5,1.5]]
    md=lambda d,r:z(d[0]+np.cos(np.radians(d[2]))*r,d[1]+np.sin(np.radians(d[2]))*r); ka=[[near(A,(57,95.6)),near(A,(92,160))],[near(A,(96,167.6)),near(A,(153,176))]]
    # 전시관을 덮은 잔디 언덕
    B=smooth([(-8.4,-25.4),(-4,-27.4),(2,-28.6),(10,-30),(19,-26.6),(30,-23.4),(41,-14.6),(52.4,-5.2),(57.2,9),(60.2,19),(60.8,26.4),(59.6,28.2),(55.9,32.9),(56.6,37),(58.4,43),(57.6,53),(50,62),(38,62),(24,52),(10,38),(-6,22),(-20,8.6),(-30,6.8),(-35.6,2),(-32,-18),(-27.4,-31.6),(-20.4,-28.6),(-17,-24.6),(-12.5,-20.8)])
    e1,e2=(-3.2,-17.4,-141.4),(51.5,25.6,38.6); hall=H_((3,-12.6,90),(-1,-8,89.7),(8,-17.4,89.3),(14,-4,91),(24,4,91.7),(34,12,91.6),(44,19.6,91.2),(48,16,90.6),(40,26,91.4),(20,14,91.6),(4,4,90.4),(30,34,91.8),(20,-14,87.6),(34,-8,87),(48,4,87.4),(-10,-4,88.4),(-18,-10,87),(-24,-20,85.8),(-10,10,89),(44,44,91.2))
    w1,w2=5.0,4.6
    rel=lambda o,q:[[round(float(p[0]-o[0]),2),round(float(p[1]-o[1]),2),*[round(float(v),2) for v in p[2:]]] for p in q]; oa,ob=[88.,140.],[14.,10.]
    sod=lambda id,name,o,R,sp,hu,ke,do,**k:dict(id=id,name=name,make='sod',at=o,turn=-90,z=0,args=dict(ring=rel(o,R),spots=rel(o,sp),humps=[[round(h[0]-o[0],2),round(h[1]-o[1],2),*h[2:]] for h in hu],kerb=ke,doors=[[round(d[0]-o[0],2),round(d[1]-o[1],2),*d[2:]] for d in do],**k),**C)
    # 고리 바깥 땅의 높이: 잔디 언덕의 가장자리가 둘레 땅과 같은 기울기로 이어지게 한다
    def lip(R,ka):
        n=len(R); K={i%n for a,b in ka for i in range(a-1,(b if b>=a else b+n)+2)}; return [[*q,round(float(drawn(*q)),2)] for i in range(0,n,2) if i not in K for t in[R[(i+1)%n,:2]-R[i-1,:2]] for o in[np.array([t[1],-t[0]])/np.hypot(*t)] for d in(2.5,5.,9.) for q in[[float(v) for v in R[i,:2]+o*d]]]
    kb=[[near(B,(4,-28.8)),near(B,(60.6,25))],[near(B,(57.4,39)),near(B,(57,55))],[near(B,(-35.6,2)),near(B,(-17.6,-26))]]
    lane=lambda w,*p:(lambda u:[[round(float(a),1) for a in v] for v in u])(list(LineString(p).buffer(w/2,cap_style=2,join_style=1,quad_segs=3).exterior.coords)[:-1])
    rng=np.random.default_rng(21); tr=[]
    def grove(kind,n,poly,k0,k1,gap=5.):
        P_=Polygon(poly); x0,y0,x1,y1=P_.bounds
        for _ in range(n*40):
            if n<=0: break
            x,y=rng.uniform(x0,x1),rng.uniform(y0,y1)
            if P_.contains(Point(x,y)) and all(np.hypot(x-a,y-b)>gap for a,b,*_ in tr): tr.append([round(x,1),round(y,1),kind,round(rng.uniform(k0,k1),2)]); n-=1
    grove('needleleaved',9,[(-29,-25),(-22,-24),(-10,-17),(-5,-4),(-12,6),(-24,4),(-33,-2)],.75,1.05,5.); grove('needleleaved',7,[(-8,8),(4,6),(14,22),(22,40),(8,30)],.9,1.2,6)
    F=162; sg=frame([-138.6,62.3],F); sa=dict(steps=0,back='W',side='W',orn=0)
    t.H[W+'1162849668']=dict(name='숭덕전',at=[-95.4,51.2],w=10.8,d=6.2,nx=3,ny=3,roof='mat',front='OOO',core='D',base=.95,col=3.7,stone_col=.8,over=1.7,stair=3,turn=168,**sa)
    gt=dict(d=2.7,nx=1,ny=1,roof='mat',steps=0,orn=0,base=.35,front='O',back='G',side='W')
    t.new('mr-sammun',sg(0,0),8.4,5.6,F,3,2); t.H[E+'mr-sammun']=dict(at=sg(0,0),w=2.8,col=4.0,over=1.35,stair=1,turn=F,**gt,also=[dict(at=sg(k*2.62,0),w=2.44,col=2.95,over=1.2,stair=0,keep=[-1.3,9] if k>0 else [-9,1.3],**gt) for k in(-1,1)])
    t.new('mr-annex',[-124.8,77.2],9.0,5.2,-108,3,2,roof='pal',front='DGD',base=.4,col=2.6,**{k:v for k,v in sa.items()})
    t.new('mr-office',[-45.2,-32.6],8.4,21.4,8,7,3); t.H[E+'mr-office']=dict(at=[-46.2,-29.2],w=14.6,d=5.4,nx=6,ny=2,roof='pal',front='WDWDWD',back='W',side='W',steps=0,base=.35,col=2.7,over=1.3,turn=12,**P,also=[dict(at=[-40.6,-39.6],w=9.6,d=5.0,nx=4,ny=2,roof='pal',front='WDDW',back='W',side='D',steps=0,base=.35,col=2.7,over=1.2,turn=180,**P)])
    t.H[W+'558646582']=dict(name='공주관광안내소',at=[-160.6,-66.6],w=10.2,d=5.0,nx=4,ny=2,roof='pal',front='DDDD',back='W',side='W',steps=0,base=.35,col=2.9,over=1.3,turn=-106)
    wl=[[-141.2,66.1],[-133.6,83.2],[-117.6,78.6],[-118.4,72.4],[-84.2,60.4],[-89.2,33.6],[-144.4,43.6],[-138.6,57.6]]
    tr+=[[x,y,'needleleaved',k] for x,y,k in((-146.6,68.6,.42),(-144.2,74.4,.38),(-141.4,80.6,.42),(-145.8,54.2,.46),(-147.4,49.6,.4),(-149.2,45.4,.36))]
    tr+=[[66,85.6,'needleleaved',.62],[73.4,82.4,'needleleaved',.7],[85.6,79.4,'needleleaved',.6]]
    ways={p['osm'][4:]:np.array(p['line'],float).reshape(-1,2)*[1,-1] for p in json.load(open(f'../../public/dioramas/tours/{S_}.json'))['paths']}; PW=['74344371','1162849656','1162849657','1162849658','1162849659','1162849660','1162849674','1162849675']
    u_=unary_union([Polygon(q) for q in(lane(5.4,(2,-32.4),(8,-33.4),(21,-30),(32,-27),(43,-18),(55.8,-8),(60.6,9),(63.6,20),(64,28),(62.4,43),(62.6,53),(55,73),(56,84)),[[48,83],[54,82],[60,81],[72,80],[84,80],[92,84],[93.4,92],[86,96],[80,93],[70,92],[62,95],[58,98],[54,92],[48,88]],lane(4.6,(90.2,90),(92.6,115),(94.4,131),(95,150),(95.4,161),(99,165),(110,165.4),(124,163.4),(145,165),(155,174),(158.6,182),(156.8,200),(149.6,219),(141,234)),lane(3.6,(-43,7),(-28,11),(-13,25),(6,48),(20,65),(36,78),(47,85),(52,87)),lane(2.6,*ways['1162849674']),lane(2.6,*ways['1162849675']),lane(3.,*ways['1162849657']),lane(3.6,(57.2,30.1),(62.6,34.4)))]).difference(Polygon(A[:,:2])).difference(Polygon(B[:,:2])).buffer(-.05).buffer(.05).simplify(.15)
    YA=[[[round(float(a),1) for a in v] for v in p.exterior.coords[:-1]] for p in getattr(u_,'geoms',[u_]) if p.area>8]; print('path pieces',len(YA),[len(p.interiors) for p in getattr(u_,'geoms',[u_])])
    WD=[[[-10,104],[14,132],[28,150],[34,170],[46,186],[60,200],[84,210],[104,217],[122,226],[136,226],[130,250],[60,250],[0,220],[-30,150],[-40,100]],[[97,160],[96,120],[93,96],[100,70],[116,56],[180,110],[180,220],[160,212],[162,184],[158,172],[148,161],[124,159]],[[56,72],[90,76],[100,66],[96,58],[74,62],[60,60]]]
    D_=dict(name='무령왕릉과 왕릉원',walling='heritage',wall=1.9,origin=dict(lat=36.462111,lon=127.11364),precinct=[],style='sa',soil=False,face=-90,only=['named'],skip=[W+n for n in PW]+[W+'558646581'],halls=t.H,extra=t.X,
     zones=[[[-104,-52],[-54,-96],[-40,-140],[20,-140],[40,-92],[104,-78],[172,-40],[166,-10],[120,-10],[104,60],[170,160],[164,236],[100,250],[20,230],[-40,150],[-150,95],[-154,30],[-104,20]],[[-178,-52],[-146,-52],[-140,-84],[-174,-84]],[[-126,-144],[-34,-130],[-20,-190],[-40,-224],[-92,-224],[-126,-198]]],pins=pins,walls=[dict(line=wl,h=2.0)],
     yard=YA,woods=WD,
     lawn=[[[-141,65],[-133.6,82],[-118.4,77.6],[-119,71.6],[-99,64.6],[-105.6,42],[-144,43.6]],[[round(float(v),1) for v in p[:2]] for p in A],[[round(float(v),1) for v in p[:2]] for p in B],[[20,96],[33,117],[44,142],[48,160],[60,190],[60,96],[56,90],[46,88],[34,81],[18,68],[4,51],[-14,29],[-28,14],[-41,11],[-36,24],[-20,40],[-8,66],[8,84]],[[64,84],[90,84],[100,60],[112,36],[118,10],[112,-14],[96,-40],[70,-36],[46,-22],[60,-8],[64,10],[66,43],[67,54],[60,72]]],
     slab=[[[-120,-150],[-103.4,-150],[-103,-176],[-93,-189],[-69,-200.4],[-46,-190],[-40,-206],[-70,-214],[-100,-206],[-118,-184]],lane(7.2,(-17,-128),(-18,-112),(-20,-95),(-24,-73),(-29,-48),(-31,-37),(-37,-20),(-43,7)),lane(6.4,(-31,-37),(-22,-33),(-14,-31),(-6,-30),(4,-32.6)),lane(4.4,(-10,-23),(-15.4,-30))],
     trees=tr,works=[dict(id='mr-hist',name='웅진백제역사관',make='brick_bow',at=[-80,-175],turn=-90,z=-10.,args=dict(line=[[x+80,y+175] for x,y in bow],back=[[x+80,y+175] for x,y in bk],h=4.6,door=[1.2,4.4],dome=[-1.,3.,10.2,4.4]),**C),dict(id='mr-stair',name='',make='stairs',at=[-106.4,-138.2],turn=-90,z=-5.4,args=dict(w=4.6,h=4.55,run=11.8),**C),dict(id='mr-doors',name='',make='taegeuk',at=sg(0,-1.24),turn=F,z=round(z(*sg(0,0))+.35,2),args=dict(at=[[-2.62,0,1.75],[0,0,1.95],[2.62,0,1.75]]),**C),dict(id='mr-in',name='송산리 고분군 전시관',make='cut_entry',at=list(e1[:2]),turn=e1[2],z=md(e1,8.6),args=dict(w=4.2,h=3.5,l=9.8),**C),dict(id='mr-out',name='',make='cut_entry',at=list(e2[:2]),turn=e2[2],z=md(e2,7.6),args=dict(w=3.4,h=3.2,l=8.1,arch=False),**C),
      dict(id='mr-signs',name='',make='rust_boards',at=[88,80],turn=180,z=z(88,80),args={},**C),
      sod('mr-tombs','무령왕릉과 왕릉원',oa,A,top+lip(A,ka),hump,ka,[[*d6[:2],md(d6,3.6),d6[2],1.36,5,.47,.52],[*d5[:2],md(d5,2.4),d5[2],1.36,4,.5,.5]]),
      sod('mr-hall','',ob,B,hall+lip(B,kb),[],kb,[[*e1[:2],md(e1,8.6),e1[2],4.2,8,.575,.95,1],[*e2[:2],md(e2,7.6),e2[2],3.4,8,.5375,.95,1]])])
    save('무령왕릉과 왕릉원','muryeong',D_); site(S_,main='mr-tombs',view=[30,58,27.5,92,140,12.8],pine=.8,hill=True,infill=True,clear=[[70,122,26],[72,158,16],[74,184,14],[132,186,24],[104,190,16],[14,10,34],[70,88,16]],low=True)
    json.dump(dict(A=A.tolist(),B=B.tolist()),open(os.path.expandvars("$S/mr-rings.json"),"w"))
def indep():
    from shapely.geometry import Polygon,Point,LineString
    from shapely.ops import unary_union
    import land
    S_='tour-129790'; C=dict(clear=False); O=np.array([-91.7,33.3]); n_=np.array([.7716,-.6361]); h_=np.array([.6361,.7716]); LV=-.5; TH=-39.5
    A=lambda x,f:[round(float(v),2) for v in O+h_*x+n_*f]; Q=lambda x0,x1,f0,f1:[A(x0,f0),A(x1,f0),A(x1,f1),A(x0,f1)]
    d=json.load(open(f'../../public/dioramas/tours/{S_}.json')); R_=lambda q:np.array(q,float).reshape(-1,2)*[1,-1]; bd={b['osm'][4:]:R_(b['ring'])[:-1] for b in d['buildings']}; water=Polygon(R_(next(a['ring'] for a in d['areas'] if a['kind']=='water'))).buffer(0)
    hall=Polygon(Q(-64,64,-34,67)); rear=Polygon(Q(-62,62,-66,-34)); front=Polygon(Q(-66,66,67,300)); mall=Polygon(Q(-34,38,300,470)); far_=Polygon(Q(-46,52,470,640))
    fan=np.array([-187.5,111.5]); FA=140.5; fd=lambda p:((np.degrees(np.arctan2(p[1]-fan[1],p[0]-fan[0]))-FA+180)%360-180,np.hypot(*(np.array(p)-fan))); garden=Polygon([(-203,80),(-160,137),(-128,110),(-122,100),(-168,42)])
    lev={'369700546':11.,'369700545':13.,'369700544':14.,'369700543':14.4,'369700542':13.6,'369700541':11.5,'369520585':8.2,'369520586':10.,'369700547':13.9,'369700548':12.8,'369700549':13.6,'369700550':12.2,'369700592':5.5,'369700593':8.}
    fixed=[(Polygon(bd[k]).buffer(5),z) for k,z in lev.items()]
    def level(p):
        q=Point(p); a,r=fd(p); f=float((np.array(p)-O)@n_); x=float((np.array(p)-O)@h_)
        if hall.contains(q): return 5.2 if f<14 else LV-.6
        if rear.contains(q): return 6.88
        if front.contains(q): return LV
        if mall.contains(q): return LV-2.4*(f-300)/170
        if far_.contains(q): return LV-2.4-.8*(f-470)/170
        if abs(a)<52 and r<43: return 8.0
        if abs(a)<64 and 43<=r<62: return 13.3
        if garden.buffer(3).contains(q): return 8.3
        for g,z in fixed:
            if g.contains(q): return z
        if water.buffer(8).contains(q): return -1.4
        if np.hypot(p[0]+171,p[1]+342)<36 or np.hypot(p[0]+214,p[1]+340)<24: return 10.6
        return None
    campus=Polygon([(-330,40),(-330,215),(-230,262),(-90,240),(20,228),(80,150),(110,100),(170,50),(215,-20),(236,-100),(300,-250),(420,-300),(445,-390),(340,-400),(230,-300),(150,-262),(40,-268),(-60,-236),(-150,-280),(-160,-200),(-120,-130),(-170,-60),(-260,-60)])
    dem=land.Relief(36.783229,127.224117,450,hill=True); ax=np.arange(-450,451,12.); m=len(ax); Z=np.array([[float(dem.at(x,y)) for y in ax] for x in ax]); F=np.zeros((m,m),bool); In=np.zeros((m,m),bool)
    for i,x in enumerate(ax):
        for j,y in enumerate(ax):
            In[i,j]=campus.contains(Point(x,y)); v=level((x,y))
            if v is not None: Z[i,j]=v; F[i,j]=True
    fr=In&~F
    for _ in range(4000): Z[1:-1,1:-1]=np.where(fr[1:-1,1:-1],(Z[:-2,1:-1]+Z[2:,1:-1]+Z[1:-1,:-2]+Z[1:-1,2:])/4,Z[1:-1,1:-1])
    pins=[[float(ax[i]),float(ax[j]),round(float(Z[i,j]),2)] for i in range(m) for j in range(m) if In[i,j] or F[i,j]]
    def z(x,y): i,j=int((x+450)//12),int((y+450)//12); u,v=(x-ax[i])/12,(y-ax[j])/12; return round(float(Z[i,j]*(1-u)*(1-v)+Z[i+1,j]*u*(1-v)+Z[i,j+1]*(1-u)*v+Z[i+1,j+1]*u*v),2)
    rr=lambda q:[[round(float(a),1) for a in v] for v in q]; way=Polygon(Q(-24,27,280,400)); ponds=[rr(p.simplify(.8).exterior.coords[:-1]) for p in sorted(water.difference(way).geoms,key=lambda p:-p.area)[:2]]; ponds=[p if area_(p)>0 else p[::-1] for p in ponds]; wet=unary_union([Polygon(p) for p in ponds])
    works=[]; W_=lambda id,name,make,at_,turn,zz=None,**a:works.append(dict(id='ih-'+id,name=name,make=make,at=[round(float(v),2) for v in at_],turn=turn,z=z(*at_) if zz is None else zz,args=a,**C))
    ex=lambda id,name,keys,mods,o,zz,doors=(),low=():W_(id,name,'exhibition',o,-90,zz,ring=rr(np.array(unary_union([Polygon(bd[k]).buffer(.3) for k in keys]).buffer(-.3).simplify(.3).exterior.coords[:-1])-o),mods=rr(np.array(mods,float)-o),doors=[[round(a-o[0],2),round(b-o[1],2),c,w] for a,b,c,w in doors],low=[rr(bd[k]-np.array(o)) for k in low])
    ex('m1','제1전시관 겨레의뿌리',['369700546'],[(-239.6,-1.7),(-222.5,16.8),(-207.3,33.3)],(-222,16),11.,[(-196.8,49.6,50.5,9.)],['369700550'])
    ex('m2','제2전시관 겨레의시련',['369700545'],[(-289.6,78.4),(-271.4,54.7)],(-280,66),13.,[(-258.,80.8,50.5,9.)])
    ex('m3','제3전시관 나라지키기',['369700544'],[(-287.2,129.7)],(-287,130),14.,[(-266.,122.8,-39.5,7.)],['369700549'])
    ex('m4','제4전시관 겨레의함성',['369700543'],[(-280.4,186)],(-280,186),14.4,[(-262.,172.,-39.5,6.)])
    ex('m5','제5전시관 나라되찾기',['369700542'],[(-225.6,202.6),(-203.3,223.2)],(-214,212),13.6,[(-207.4,187.4,-39.5,9.)],['369700548'])
    ex('m6','제6전시관 새나라세우기',['369700541'],[(-144.9,198.5),(-126,174.8)],(-135,186),11.5,[(-146.4,160.4,-129.5,9.)])
    ex('m7','제7전시관 함께하는독립운동',['369520585'],[(-18.6,181.8),(-25.2,155.8),(-49.8,144.2)],(-32,160),8.2,[(-62.,127.,-129.5,8.)])
    W_('dome','입체영상관','domed_theatre',(-67,194),-90,10.,ring=rr(bd['369520586']-np.array([-67,194])))
    W_('march','3·1문화마당','open_theatre',fan,-90,8.3,F=FA)
    W_('link','','glass_way',(-259,166),FA+90,13.9,l=52.,w=9.)
    W_('stl','','stone_lawn',A(-32.5,115),TH,LV+.02,w=40.,l=58.,n=560,seed=5); W_('str','','stone_lawn',A(44,150),TH,LV+.02,w=26.,l=128.,n=700,seed=6)
    W_('flags','태극기 한마당','flag_field',A(-30.5,185),TH,LV)
    for i,(p,q) in enumerate((((-52,-206),(-25,-172)),((123,7),(153,42)))): p,q=np.array(p,float),np.array(q,float); c=(p+q)/2; W_(f'bridge{i}','','taegeuk_bridge',c,round(float(np.degrees(np.arctan2(*(q-p)[::-1]))),1),-1.4,l=round(float(np.hypot(*(q-p)))+3,1))
    W_('sail0','','sails',(159.5,-127.5),50.5,at=[[0,-6.6],[0,6.6]]); W_('sail1','','sails',(112.5,-184),50.5,at=[[0,-6.6],[0,6.6]])
    W_('gate','','long_gate',(375,-348),TH,z(375,-348))
    W_('plane','','transport',(45,85),-129.5); W_('wing','','office',(29,121),TH,w=50.,d=20.,h=4.4,floors=2,door=-8.,plant=3)
    for k,w,dp,fl,t in(('369700592',35.,22.,2,50.5),('369700593',15.,15.,1,50.5),('369700594',21.,12.,1,50.5),('369700598',29.,12.,1,50.5),('369700599',24.,13.,1,50.5),('369700596',34.,22.,2,50.5),('369700621',10.,9.,1,140.5)): c=Polygon(bd[k]).centroid; W_('s'+k[-3:],'','office',(c.x,c.y),t,w=w,d=dp,h=3.7,floors=fl)
    rz=10.6; W_('ruin','조선총독부 철거부재 전시공원','ruin',(-171,-342),-90,rz); rng=np.random.default_rng(9); W_('ruins','','broken_columns',(-214,-340),-90,10.6)
    # 나무
    tr=[]; no=unary_union([Polygon(bd[k]).buffer(3.5) for k in bd]+[hall.buffer(4),wet.buffer(1.5),Polygon(Q(-12.5,13,60,254)),Polygon(Q(-12.5,13,284,300)),Polygon(Q(-11.5,12.5,280,640)),Polygon(Q(-52,-13,140,232)),Polygon(Q(-54,54,64,96)),LineString([(-52,-206),(-25,-172)]).buffer(7),LineString([(123,7),(153,42)]).buffer(7),Point(315,-298).buffer(24),Polygon(Q(-53,-13,84,146)),Polygon(Q(30,58,84,216)),Polygon([(-165,-85),(-105,-72),(-82,-122),(-120,-158),(-168,-130)]),Point(45,85).buffer(21),Polygon([(4,102),(20,92),(56,136),(40,148)]).buffer(3),Point(*fan).buffer(24),Polygon([(-205,84),(-163,137),(-120,103),(-165,42)])]+[LineString(l).buffer(w/2+1.2) for l,w in WAYS_])
    def grove(n,poly,k0,k1,gap=5.,mix=0.):
        P_=Polygon(poly); x0,y0,x1,y1=P_.bounds; P_=P_.difference(no)
        for _ in range(n*60):
            if n<=0: break
            x,y=rng.uniform(x0,x1),rng.uniform(y0,y1)
            if P_.contains(Point(x,y)) and all(np.hypot(x-a,y-b)>gap for a,b,*_ in tr): tr.append([round(x,1),round(y,1),'needleleaved' if rng.random()<mix else 'broadleaved',round(rng.uniform(k0,k1),2)]); n-=1
    grove(26,Q(16,30,112,250),.75,1.,4.6); grove(24,Q(-68,-55,96,236),.7,.95,5.); grove(30,Q(-62,-14,236,296),.85,1.15,6.,.3); grove(28,Q(17,66,252,300),.85,1.15,6.,.3); grove(6,Q(-6,6,259,277),.6,.75,4.6,.4); grove(12,Q(-90,-60,40,88),.8,1.05,5.5,.3); grove(12,Q(56,86,30,76),.8,1.05,5.5,.3)
    grove(16,Q(13.5,22,302,468),.55,.75,8.); grove(16,Q(-21,-12.5,302,468),.55,.75,8.)
    grove(16,[(-262,160),(-232,150),(-236,112),(-262,124)],.8,1.,5.5); grove(14,[(-238,172),(-200,176),(-170,150),(-160,134),(-178,152),(-202,166)],.8,1.05,5.5); grove(14,[(-240,100),(-206,72),(-214,62),(-250,84)],.8,1.,5.5); grove(12,[(-172,40),(-150,12),(-134,24),(-150,44)],.75,1.,5.); grove(16,[(-172,182),(-134,150),(-116,128),(-96,118),(-104,140),(-150,176)],.8,1.,5.)
    grove(10,[(-108,110),(-92,96),(-122,72),(-138,92)],.75,.95,5.); grove(26,[(-250,-26),(-180,10),(-150,-20),(-120,-60),(-200,-90)],.85,1.15,7.,.4); grove(30,[(-126,-70),(-60,-110),(-20,-150),(-60,-160),(-120,-130)],.85,1.15,7.,.3); grove(30,[(-20,215),(60,190),(70,140),(100,100),(60,110),(10,205)],.85,1.1,7.,.3); grove(20,[(-5,60),(60,60),(100,20),(80,10),(20,38)],.8,1.05,6.,.3)
    ring_=unary_union([Polygon(p) for p in ponds]); grove(70,list(ring_.geoms[0].buffer(15).exterior.coords),.8,1.1,6.5,.2); grove(70,list(ring_.geoms[1].buffer(15).exterior.coords),.8,1.1,6.5,.2); grove(40,[(-330,45),(-310,40),(-262,-20),(-300,-40)],.9,1.2,7.,.5); grove(60,[(-330,215),(-230,262),(-90,240),(-96,212),(-190,248),(-300,212)],.85,1.15,7.,.4); grove(40,Q(20,52,380,590),.75,1.,6.5,.3); grove(40,Q(-46,-18,380,590),.75,1.,6.5,.3)
    bd_=[b for b in bd if b!='124838319' and b not in('126960985',)]
    D_=dict(name='독립기념관',origin=dict(lat=36.783229,lon=127.224117),precinct=[],style='sa',soil=False,face=-90,only=['named'],skip=[W+k for k in bd_]+[W+'126960985',W+'126961002']+[W+k for k in SKIP_],halls={},extra=[],edge='earth',
     zones=[rr(campus.exterior.coords[:-1])],pins=pins,channels=[dict(ring=p,depth=1.1) for p in ponds]+[dict(ring=rr([(-171+15.7*np.cos(t),-342+15.7*np.sin(t)) for t in np.arange(36)/36*2*np.pi]),depth=5.2,dry=True)],lawn=[rr(campus.exterior.coords[:-1])],
     slab=[Q(-64,64,60,84),Q(-11.2,11.7,70,253),Q(-60,60,-46,-30)],woods=[],trees=tr,works=works)
    save('독립기념관','indep',D_)
    beds=[dict(ring=Q(-58,58,-62,-34),mat='blockpaver'),dict(ring=[[-160,-88],[-108,-76],[-86,-120],[-120,-152],[-164,-128]],mat='blockpaver'),dict(ring=rr([(-86,132),(-60,114),(-44,100),(-22,118),(-44,128),(-60,122),(-74,140)]),mat='blockpaver')]
    trails=[dict(line=l,w=w,mat='blockpaver') for l,w in WAYS_]+[dict(line=[A(0,282),A(0,420),A(0,500)],w=20.,mat='redpaver'),dict(line=[A(0,253),A(0,283)],w=21.,mat='redpaver'),dict(line=[A(3,546),A(3,598)],w=22.,mat='redpaver'),dict(line=[A(3,608),A(3,640),A(3,682)],w=30.,mat='slab')]
    c=np.array([-166.5,93.5]); u=np.array([np.cos(np.radians(50.5)),np.sin(np.radians(50.5))]); v=np.array([-u[1],u[0]]); L=lambda a,b,w,mt='redpaver',**k:dict(line=rr([c+u*a[0]+v*a[1],c+u*b[0]+v*b[1]]),w=w,mat=mt,**k)
    trails+=[dict(line=rr([fan+(np.array([np.cos(np.radians(FA)),np.sin(np.radians(FA))]))*q for q in(47,60,72)]),w=13.,mat='slab'),dict(line=rr([fan+(np.array([np.cos(np.radians(FA)),np.sin(np.radians(FA))]))*q for q in(72,96)]),w=9.,mat='redpaver')]
    trails+=[L((-28,20),(34,20),9.),L((0,-26),(0,18),6.),L((-32,0),(32,0),6.),L((-32,24),(-32,-34),8.),L((-28,-30),(30,-30),7.,'slab')]
    trails+=[dict(line=rr([c+np.array([np.cos(t),np.sin(t)])*r for t in np.arange(25)/24*2*np.pi]),w=w,mat=mt,up=up) for r,w,mt,up in((5.6,5.8,'aggregate',.16),(11.,3.4,'redpaver',.14))]
    trails+=[dict(line=rr([np.array([314,-298])+np.array([np.cos(t),np.sin(t)])*20 for t in np.arange(33)/32*2*np.pi]),w=6.,mat='redpaver'),dict(line=rr([np.array([224,-335])+np.array([np.cos(t),np.sin(t)])*5.6 for t in np.arange(17)/16*2*np.pi]),w=11.,mat='slab')]
    site(S_,main='gyeore-hall',view=[*A(-62,205),40.,*A(0,4),15.],dist=250,infill=False,hill=True,pine=.35,beds=beds,trails=trails)
area_=lambda q:.5*sum(a[0]*b[1]-b[0]*a[1] for a,b in zip(q,q[1:]+q[:1]))
WAYS_=[([(-2,40),(-6,52),(-24,66),(-48,86),(-70,108)],7.),([(-70,108),(-92,116),(-116,134),(-140,152),(-160,170),(-186,184),(-212,180),(-238,176),(-254,162),(-258,146),(-250,132),(-246,112),(-240,98),(-222,84),(-204,74),(-186,58),(-166,40),(-150,22),(-140,6)],9.),([(-140,6),(-126,-26),(-104,-50),(-84,-66),(-62,-65)],6.),
 ([(-53,-261),(-50,-279),(-37,-296),(-20,-302),(28,-315),(115,-341),(161,-349),(189,-341),(214,-316),(232,-290)],6.),([(-128,-185),(-55,-99),(-46,-84)],6.),([(-53,-261),(-90,-226),(-128,-185),(-160,-172),(-188,-162)],6.),([(-25,-172),(-10,-153),(20,-128)],5.),([(153,42),(145,76),(131,100),(113,116),(93,134),(76,158),(67,185)],6.),([(98,-22),(123,7)],5.),([(105,97),(43,18),(19,37),(-6,58)],5.),([(150,-262),(146,-242),(142,-250)],2.)]
SKIP_=['128010724','128010726','182466682','182466684','182466686','182466687','182466689','369700567','369700569','369700574','369700575','369700576','369700577','369700578','1369818565','1369818566','1369818567','1369818568','1369818569','1369818570','1369818571','1369818572','1369818573','369700570','369700571','369700572','369700573','1369818575','1369818576','995243514','1369818574','124838320','369700565','369700566','369700560','468230099','369700580','369700579','369700559','369700581','369700564']
HOUSES_=[(77,20,14,9,70,'n',1),(86,17,21,7,70,'W',1),(96,12,14,7,-45,'W',1),(70,-2,15,12,60,'Fg',2),(87,-3,12,11,80,'k',1),(107,26,13,9,-10,'Fy',2),(124,47,20,17,-15,'Fg',3),(131,20,13,7,75,'l',1),(121,11,11,5,-35,'l',1),(100,-27,13,11,70,'n',1),(74,-26,20,9,-76,'k',1),(81,-28,9,5,-80,'w',1),(83,-53,12,8,-62,'l',2),(95,-45,9,5,-70,'n',1),
 (137,-21,16,12,-85,'y',1),(153,-7,12,11,0,'n',1),(152,-20,11,9,0,'o',1),(164,-27,10,8,-20,'K',1),(140,-45,14,13,-70,'Fy',1),(153,-49,14,9,10,'w',1),(170,-45,17,8,0,'k',1),(158,-64,13,10,75,'Fg',1),(173,-61,14,10,-68,'t',1),(170,15,14,10,82,'k',1),(144,15,12,10,-12,'k',1),(176,-3,10,8,80,'K',1),(169,33,12,11,60,'B',1),(172,46,8,8,60,'k',1),(132,79,10,8,-5,'g',1),(141,67,10,8,-80,'n',1),(130,60,8,7,0,'k',1),(192,72,19,13,-50,'k',2),(75,83,14,10,-5,'Fy',1),
 (75,107,17,15,-25,'Fy',4),(93,98,14,13,-25,'Fy',3),(95,121,38,8,-14,'w',2),(89,138,25,10,-8,'g',2),(106,152,15,11,0,'Fg',2),(109,197,16,12,38,'t',2),(103,183,12,12,38,'t',2),(88,204,13,9,52,'y',2),(95,217,13,9,52,'y',2),(101,228,12,9,52,'y',2),(108,236,11,6,-30,'B',1),(123,170,16,10,-82,'d',1),(137,154,15,8,-80,'l',1),(125,150,8,6,-10,'l',1),(137,195,17,8,10,'w',1),(131,187,10,5,0,'l',1),(140,177,12,10,-15,'g',1),(156,176,16,9,-70,'k',1),(169,185,17,11,-82,'Fg',2),(148,162,14,11,-60,'B',1),
 (133,231,17,12,-8,'w',1),(127,209,14,7,10,'W',1),(138,214,13,8,75,'W',1),(155,231,14,9,-70,'g',1),(157,208,17,10,-3,'k',1),(173,207,14,10,-85,'t',1),(195,204,15,8,68,'n',1),(199,177,18,10,-72,'G',1),(184,175,8,7,-10,'l',1),(185,164,6,5,0,'l',1),(195,165,8,8,-10,'o',1),(137,246,13,11,-5,'y',1),(138,257,10,9,-20,'l',1),(148,261,14,10,8,'d',1),(163,262,16,7,-15,'o',1),(153,249,13,11,-68,'k',1),(163,245,9,7,-70,'l',1),(162,235,10,7,-20,'l',1),(178,250,10,7,10,'l',1),(193,254,17,7,-5,'l',1),(183,239,11,10,-80,'Fy',1),(145,275,14,8,35,'k',1),(160,274,12,10,-70,'g',1),(182,274,16,13,-65,'y',1),(173,224,11,6,8,'l',1),(185,218,8,6,-20,'r',1),(133,107,14,13,-20,'Fg',1),(144,98,16,8,-60,'n',1),(167,137,14,11,75,'k',1),(141,125,12,10,-80,'k',1),
 (-177,137,18,12,-35,'k',1),(-117,150,15,8,-52,'l',2),(-104,154,18,8,-55,'w',2),(-93,161,17,12,-55,'Fg',2),(-84,144,10,8,-55,'Fy',3),(-74,180,21,18,38,'Fg',3),(-57,178,15,10,38,'Fg',2),(-140,129,12,9,-52,'l',1),(-148,126,12,7,-52,'n',1),(-131,132,10,9,38,'k',1),(-128,120,14,8,36,'o',1),(-138,112,11,9,38,'t',1),(-126,143,14,10,38,'Fy',2),(-115,127,13,9,-52,'k',1),(-108,132,10,8,-52,'w',2),(-101,131,8,6,-52,'Fy',2),
 (-79,212,15,13,-62,'g',2),(-89,207,16,5,-62,'t',1),(-98,210,14,9,-62,'k',1),(-97,195,13,9,38,'Fy',2),(-106,187,13,8,30,'G',1),(-111,173,13,10,35,'n',2),(-124,190,12,11,35,'n',1),(-119,180,10,7,35,'k',1),(-66,216,11,9,-60,'l',1),(-54,243,13,9,58,'l',1),(-44,256,15,8,58,'l',1),(-37,270,14,7,55,'n',1),(-34,232,17,12,62,'Fy',3),(-23,250,16,12,-20,'l',2),(-13,263,16,13,-20,'d',2),(-9,278,15,11,-22,'B',2),(5,262,16,14,55,'k',1),(7,243,12,9,40,'Fy',2),(-12,221,16,11,45,'l',2),(-20,211,18,5,-28,'l',1),(-40,211,13,9,60,'k',2),(-25,196,13,5,48,'t',1),(-14,236,11,7,40,'n',1),(-73,235,20,12,-8,'Fy',1),(-92,235,9,8,0,'l',1),(-80,247,10,6,-25,'l',1),(2,301,17,14,70,'t',2),(18,291,26,14,62,'g',3),(10,319,24,11,72,'Fy',3),(32,322,28,14,66,'t',3)]
def hwagae():
    import land,zlib
    t=T(); S_='tour-132146'; O_=(35.1879887826811,127.624066167195); r_=land.Relief(*O_,450,hill=True); h_=lambda x,y:float(r_.at(x,y)); rr=lambda q:[[round(float(a),1) for a in p] for p in q]
    u=np.array([.7314,.6820]); v=np.array([.7571,-.6533]); UT,VT=-47,49; at=lambda c,a,b:np.array(c)+u*a+np.array([.6820,-.7314])*b
    OP=dict(steps=0,base=.15,bare=True,stair=0,podium=False,paint='plain',wood='new'); tile=dict(roof='mat',front='O',back='O',side='O',**OP); works=[]
    def hall(k,c,w,d,F,nx,ny,**q): t.new(k,rr([c])[0],w+2.6,d+2.8,F,nx,ny,**{**tile,**q}); t.H[E+k].update(at=rr([c])[0],w=w,d=d,nx=nx,ny=ny); t.H[E+k].pop('bays',None)
    def put(id,make,c,F,z=0.,name='',**a): works.append(dict(id=id,name=name,make=make,at=rr([c])[0],turn=F,z=z,clear=False,args=a))
    # the three open halls side by side, the fourth before them and the long one across their ends
    for i,c in enumerate(((.4,8.3),(7.75,2.),(15.1,-4.3))):
        hall(f'hg-hall{i+1}',c,20.8,6.6,UT,7,2,col=3.0,over=1.5); put(f'hg-goods{i+1}','goods',c,UT,rows=[[-10,-2.7,10,-2.7],[10,2.7,-10,2.7],[9.7,-2.6,9.7,2.6]],seed=3+i,ceiling=[20.4,6.2,2.98],lamps=[[x,y,2.3] for x in(-7.4,-1.5,4.4) for y in(-1.4,1.4)],walls=[[-10,0,8.4,0,1.15]]+[[x,-1.6,x,1.6,1.0] for x in(-7.4,-1.5,4.4)])
    hall('hg-hall4',(21,-14.5),13.8,6.6,UT,5,2,col=3.0,over=1.5); put('hg-goods4','goods',(21,-14.5),UT,rows=[[-6.6,-2.7,6.6,-2.7],[6.6,2.7,-6.6,2.7],[6.3,-2.6,6.3,2.6]],seed=8,ceiling=[13.4,6.2,2.98],lamps=[[x,y,2.3] for x in(-4,1.5) for y in(-1.4,1.4)],walls=[[-6.6,0,5.2,0,1.15]])
    hall('hg-hall5',(-1.,-12.8),38.4,5.8,VT,13,2,col=2.9,over=1.45,back='W'); put('hg-goods5','goods',(-1.,-12.8),VT,rows=[[-18.6,-2.3,18.6,-2.3]],seed=11,ceiling=[38,5.4,2.88],lamps=[[x,-1.,2.2] for x in range(-16,17,4)],walls=[[x,-1.2,x,2.4,1.9] for x in np.arange(-16,17,5.9).round(1).tolist()])
    hall('hg-hall6',(12.5,73),29.6,9.6,UT,10,3,col=3.0,over=1.6,back='W'); put('hg-goods6','goods',(12.5,73),UT,rows=[[-14.2,-4.1,14.2,-4.1]],seed=14,ceiling=[29.2,9.2,2.98],lamps=[[x,-2.4,2.3] for x in range(-12,13,4)],walls=[[x,-3,x,4.6,2.6] for x in(-8.9,-3,3,8.9)])
    hall('hg-hall7',(-22.5,33),29.6,9.6,UT,10,3,col=3.0,over=1.6,back='W'); put('hg-goods7','goods',(-22.5,33),UT,rows=[[-14.2,-4.1,14.2,-4.1]],seed=15,ceiling=[29.2,9.2,2.98],lamps=[[x,-2.4,2.3] for x in range(-12,13,4)],walls=[[x,-3,x,4.6,2.6] for x in(-8.9,-3,3,8.9)])
    # thatched shops: earth brick between new timber
    ch=dict(roof='cho',col=2.7,over=1.25,wall='mud',**OP)
    def cho(k,c,w,d,F,nx,ny,front,back='W',side='W',rows=(),**q): t.new(k,rr([c])[0],w+2.2,d+2.2,F,nx,ny,front=front,back=back,side=side,**{**ch,**q}); t.H[E+k].update(at=rr([c])[0],w=w,d=d,nx=nx,ny=ny); t.H[E+k].pop('bays',None); rows and put(k+'g','goods',c,F,rows=rows,seed=zlib.crc32(k.encode())%99,signs=0)
    cho('hg-cho1',(36.4,19.6),13.0,5.6,-90,5,2,'WOOOW',back='O',rows=[[-3.6,-1.2,3.6,-1.2],[6,2.,-6,2.]]); cho('hg-cho2',(34,29.4),13.6,6.2,90,5,2,'OOOOO',rows=[[-6.4,-2.4,6.4,-2.4]])
    cho('hg-cho3',(19.5,30.5),9.6,5.6,-90+8,3,2,'OOO',back='O',rows=[[-4.4,-2.1,4.4,-2.1],[4.4,2.1,-4.4,2.1]]); cho('hg-cho4',(5.6,33.6),14.6,7.6,UT,5,2,'OOOOO',back='O',rows=[[-7,-3.1,7,-3.1],[7,3.1,-7,3.1]])
    cho('hg-cho5',(21.5,-30.5),12.,7.2,VT,4,2,'OOOO',rows=[[-5.6,-2.9,5.6,-2.9]]); cho('hg-cho6',(43,-39),11.,6.6,-90,4,2,'DDDD'); cho('hg-cho7',(43.4,-3.),10.8,4.8,180,4,1,'OOOO',back='D',rows=[[-5,-1.7,5,-1.7]]); cho('hg-cho8',(43.8,-21),15.,5.4,180,5,2,'DDDDD',back='D')
    # private houses behind the square
    cho('hg-cho9',(33,45.4),15.,12.6,0,5,3,'DDDDD',back='O',side='D',over=1.4,col=2.9); cho('hg-cho10',(18.4,45.6),15.6,5.0,0,5,1,'OOOOO',back='O',over=1.1)
    put('hg-shop1','hipped_shop',(32.6,64),-90,w=15.4,d=24.,h=3.5,rise=3.6,over=1.3); put('hg-shop2','hipped_shop',(0,53),UT,w=11.,d=9.,h=3.6,flat=True,wall='plaster',open_='SE'); put('hg-shop3','hipped_shop',(-20,11.4),UT,w=10.,d=13.,h=3.4,flat=True,wall='plaster',open_='SE'); put('hg-shop4','hipped_shop',(28.6,91),UT,w=13.,d=12.,h=3.4,flat=True,wall='greybrick',tarp=True)
    t.new('hg-octagon',[-6.,26.],8.8,8.8,-47,1,1,name='팔각정',sides=8,floor=3.1,col=5.75,stone_col=2.6,over=1.75,roof='moim',steps=0,front='O',back='O',side='O',below='O',stair=0,base=.3,orn=0); t.H[E+'hg-octagon'].update(at=[-6.,26.],w=5.7,d=5.7)
    p3=lambda q,z:[[*rr([a])[0],z] for a in q]
    works.append(dict(id='hg-shades',name='',make='shades',at=[0,0],turn=-90,z=0.,clear=False,args=dict(cloths=[
     dict(path=p3([(-4,34),(4,26.8),(13,19.6),(26.5,8.6)],3.45),w=4.6,mat='stucco',under='white',post='stucco'),dict(path=p3([(13,19.6),(18.5,24.4)],3.6),w=5.4,mat='stucco',under='white',post='stucco'),dict(path=p3([(26.5,8.6),(33,-1.),(28.4,-9.)],3.3),w=3.8,mat='stucco',under='white',post='stucco'),
     dict(path=p3([(-12,30.5),(-3,40.5)],4.0),w=5.6,mat='blackmetal',under='steel',post='steel',sag=.45),dict(path=p3([(-1,43),(9,52.5),(17,61),(25,70)],4.1),w=6.2,mat='blackmetal',under='steel',post='steel',sag=.45),dict(path=p3([(26.4,73.5),(33.4,81.5)],3.7),w=5.,mat='copper',post='steel'),dict(path=p3([(18,57),(22.4,61.5)],3.9),w=4.,mat='copper',post='steel')])))
    put('hg-parasols','parasols',(0,0),-90,at=[[30.6,-3.4,0],[33.6,-8.2,0],[29.4,3.2,0],[35.4,3.6,0]],cols=['stucco','stucco'],seed=2); works[-1]['r']=9.
    put('hg-stone','name_stone',(39.6,13.4),-76,name='화개장터 표지석'); put('hg-pedlar','pedlar',(29.6,14.6),-70); put('hg-singer','singer',(19.6,18.4),-25)
    B=np.array([-90,-244.]); e=np.array([np.cos(np.radians(16)),np.sin(np.radians(16))]); g_=[round(h_(*(B+e*s)),1) for s in np.linspace(-179,179,37)]
    put('hg-namdo','network_arch',B,-74,z=5.2,name='남도대교',z_end=[-1.2,-4.2],ground=[round(a-5.2,1) for a in g_],floor=-20.5)
    put('hg-bridge19','girder_bridge',(-99.5,40.6),-129.3,z=.35,l=128.,w=14.,deep=1.6,bay=25.,foot=-15.,lamps=6); put('hg-hwagaegyo','girder_bridge',(6.5,138.2),-131.4,z=.1,name='화개교',l=80.,w=7.4,deep=1.3,bay=16.,foot=-14.,walk=1.2,lamps=4)
    plate=[(-43,26),(-19,53),(-6,68),(18,95),(30,102.5),(42,99),(50,60),(51.5,0),(52,-46),(20,-46),(9,-36),(-26,-2),(-36,9)]
    from shapely.geometry import Polygon as Pg,Point as Pt,LineString as Ls; P_=Pg(plate); pins=[]; road=Ls([(-54,3),(7,-47),(25,-69),(38,-89)]); bank=Pg([(38,103),(46,121),(58,152),(76,190),(96,226),(112,250),(150,300),(200,330),(200,110),(56,88)])
    for x in range(-90,91,12):
        for y in range(-66,127,12):
            if road.distance(Pt(x,y))<8.5: pins.append([x,y,0.]); continue
            d=P_.distance(Pt(x,y)); west=x*.68-y*.73<-22 or x<-30
            if d<.1: pins.append([x,y,-.22 if P_.exterior.distance(Pt(x,y))>1 else -.3])
            elif d<13 and not west: pins.append([x,y,round(max(-.4,min(.4,h_(x,y))),2)])
            elif d<11 and west: pins.append([x,y,round(min(h_(x,y),-6.2),1)])
            elif d<24 and west: pins.append([x,y,round(min(h_(x,y),-9.),1)])
    for x in range(-6,211,12):
        for y in range(102,343,12):
            d=bank.distance(Pt(x,y)); z=h_(x,y)
            if any(p[0]==x and p[1]==y for p in pins): continue
            if d<.1 and z<-.4: pins.append([x,y,-.4])
            elif .1<=d<10 and x<150: pins.append([x,y,round(min(z,-6.5),1)])
    # shingle bars of the river, placed by eye
    bars=[[(-167,59),(-133,54),(-88,22),(-93,7),(-105,-15),(-122,-37),(-136,-21),(-142,-2),(-145,19),(-157,37)],[(-66,2),(-63,-18),(-59,-51),(-60,-79),(-52,-118),(-68,-100),(-91,-70),(-94,-33),(-83,-12)],[(-228,-188),(-221,-183),(-214,-192),(-194,-205),(-179,-199),(-171,-211),(-168,-229),(-182,-245),(-206,-253),(-219,-235),(-222,-214)],[(-188,-281),(-151,-278),(-150,-294),(-154,-321),(-167,-339),(-182,-331),(-189,-303)],[(-141,-277),(-129,-275),(-126,-292),(-139,-316),(-144,-300)],[(3,-230),(40,-227),(71,-257),(89,-288),(90,-334),(56,-334),(31,-309),(9,-281),(-21,-260),(-9,-245)]]; 
    def soft(q,g=0.):
        q=np.array(q,float)
        for _ in range(3): n=np.roll(q,-1,0); q=np.stack([q*.75+n*.25,q*.25+n*.75],1).reshape(-1,2)
        return [list(c) for c in Pg(q).buffer(g).simplify(.4).exterior.coords[:-1]]
    for q in bars:
        for x in range(-234,103,12):
            for y in range(-342,67,12):
                d=Pg(q).distance(Pt(x,y))
                if d<7 and P_.distance(Pt(x,y))>30 and road.distance(Pt(x,y))>14: pins.append([x,y,round(float(np.clip(h_(x,y),-13.2,-12.7)),1) if d<.1 else round(min(h_(x,y),-12.9),1)])
    seen=set(); pins=[p for p in pins if not((p[0],p[1]) in seen or seen.add((p[0],p[1])))]
    rng=np.random.default_rng(12); tr=[]
    def line(q,step,off,k0,k1,kind='broadleaved'):
        q=np.array(q,float)
        for a,b in zip(q[:-1],q[1:]):
            L=np.linalg.norm(b-a); d=(b-a)/L; nn=np.array([-d[1],d[0]])
            for s in np.arange(step/2,L,step): c=a+d*(s+rng.uniform(-.25,.25)*step)+nn*(off+rng.uniform(-1.2,1.2)); tr.append([round(float(c[0]),1),round(float(c[1]),1),kind,round(float(rng.uniform(k0,k1)),2)])
    line([(-46,22),(-23,53),(-8,70),(16,97)],6.5,4.6,.75,1.05); line([(-46,22),(-23,53),(-8,70),(16,97)],8.,10.5,.6,.9); line([(-32,-6),(6,-40),(22,-54)],6.5,0,.7,.95); line([(-38,-10),(-4,-42),(12,-58)],9.,-2.,.6,.85); line([(46.8,34),(45.4,62),(43.4,84)],8.5,0,.6,.8)
    tr+=[[33.2,.4,'broadleaved',.55],[27.,83.,'broadleaved',.7],[40.6,31.,'broadleaved',.62],[12.,45.,'broadleaved',.5],[46.,-31.,'broadleaved',.6]]
    mk=dict(k=1,b=0,t=2,n=3,o=4,l=5,B=6,w=7,G=8,y=9,g=10,d=11,K=12,r=13,W=14); more=[]; as_={}; r2=np.random.default_rng(4)
    for i,(x,y,w,d,a,c,f) in enumerate(HOUSES_):
        k=f'way/9{i:03d}'; a=np.radians(a); ca,sa=np.cos(a),np.sin(a); q=np.array([(-w/2,-d/2),(w/2,-d/2),(w/2,d/2),(-w/2,d/2)])@np.array([[ca,sa],[-sa,ca]])+[x,y]; q=np.r_[q,q[:1]]; more.append(dict(ring=[round(float(z),1) for p in q for z in(p[0],-p[1])],osm=k,kind='house')); wl=int(r2.choice([3,4,7,4,13,16,4,3])); as_[k]=[f,(0 if r2.random()<.6 else 1)|(2 if c=='Fg' else 9)<<3|wl<<7 if c[0]=='F' else 2|(3 if c=='W' else mk[c])<<3|wl<<7]
    as_[W+'1433220205']=[2,0|9<<3|4<<7]; as_[W+'1433220201']=[1,2|11<<3|4<<7]
    ringm=rr(plate); D_=dict(name='화개장터',origin=dict(lat=O_[0],lon=O_[1]),precinct=[],style='sa',soil=False,face=-90,only=['named'],halls=t.H,extra=t.X,zones=[ringm],pins=pins,decks=[dict(ring=ringm[::-1],z=0.,wall='none',edges={str(i):'field' for i in range(len(ringm)) if False})],trees=tr,works=works,edge='earth',land=[rr(soft(q)) for q in bars])
    q=ringm[::-1]; ed={}
    for i in range(len(q)):
        m=(np.array(q[i])+q[(i+1)%len(q)])/2; ed[str(i)]='field' if (m[0]*.68-m[1]*.73<-14 or m[0]<-24) else 'none'
    D_['decks'][0]['edges']=ed; save('화개장터','hwagae',D_)
    pad=lambda c,a,b,F:rr([np.array(c)+np.array([np.cos(np.radians(F)),np.sin(np.radians(F))])*x+np.array([-np.sin(np.radians(F)),np.cos(np.radians(F))])*y for x,y in((-a,-b),(a,-b),(a,b),(-a,b))])
    beds=[dict(ring=ringm,mat='aggregate'),dict(ring=pad((7.7,2),11.6,14.2,43),mat='redpaver'),dict(ring=pad((21,-14.5),8.2,4.6,43),mat='redpaver'),dict(ring=pad((-1,-12.8),20,4.2,-41),mat='redpaver'),*[dict(ring=rr(np.array(a['ring'],float).reshape(-1,2)*[1,-1]),mat='sand') for a in json.load(open(f'../../public/dioramas/tours/{S_}.json'))['areas'] if a['osm'] in('way/629151116','way/1293784861')],*[dict(ring=rr(soft(q,2.5)),mat='gravel',cell=3.,up=.2,swell=.3,seed=20+i) for i,q in enumerate(bars)]]
    p='sites/tour-132146.json'; s=json.load(open(p)); [s.pop(k,None) for k in('low','height','main','round','rises')]; json.dump(s,open(p,'w'),ensure_ascii=False,indent=1)
    br=[[*rr([B+e*s])[0],15] for s in list(range(-175,-75,16))+list(range(85,176,16))]
    site(S_,main='extra/hg-hall2',view=[78,74,42,4,3,1.],dist=125,hill=True,beds=beds,clear=br+[[round(float(np.mean([a[0] for a in w]))),round(float(np.mean([a[1] for a in w]))),30] for q in bars for w in(q[:len(q)//2],q[len(q)//2:])]+[[84,60,20],[74,72,14],[98,52,12],[106,72,12]],infill=False,more=dict(buildings=more),hillside=dict(z=[[0,0,700]],near=[[[50,-220],[330,-220],[330,330],[70,330],[44,112],[52,-46]],[[-230,90],[-140,60],[-90,130],[-30,200],[44,330],[-140,330]]],max=2500,walls=[[3,.32],[4,.34],[7,.16],[13,.1],[16,.08]],**{'as':as_}),pine=.3)
def donggui():
    import land; from shapely.geometry import Polygon as Pg,Point as Pt,LineString as Ls
    t=T(); S_='tour-2620990'; O_=(35.438805,127.828698); r_=land.Relief(*O_,500,hill=True); h_=lambda x,y:float(r_.at(x,y)); rr=lambda q:[[round(float(a),1) for a in p] for p in q]; works=[]
    def put(id,make,c,F,z,name='',keep=None,**a): works.append(dict(id=id,name=name,make=make,at=rr([c])[0],turn=F,z=round(float(z),2),clear=False,**({} if keep is None else dict(keep=keep)),args=a))
    pl=dict(steps=0,paint='plain',bare=True,wood='old',stair=1)
    def hall(k,c,w,d,F,nx,ny,**q): t.new(k,rr([c])[0],w,d,F,nx,ny,**{**dict(roof='pal',base=.6,**pl),**q}); o=t.H[E+k].get('over',1.35); t.H[E+k].update(at=rr([c])[0],w=round(w-2*o,2),d=round(d-2*o,2),nx=nx,ny=ny,over=o); t.H[E+k].pop('bays',None)
    # the great hall on its terraces
    F0=10.4; C0=(-228,-143); ah=frame(C0,F0); Z=60.
    t.new('dy-main',list(C0),27.4,20.4,F0,5,4,name='동의전',roof='pal',steps=3,between=True,orn=0,front='DDDDD',back='DDDDD',side='D',col=4.15,base=4.0,podium=False,stair=0,ridge='plaster',flat=False)
    t.H[E+'dy-main'].update(at=list(C0),w=24.1,d=16.8,nx=5,ny=4,along=[4.1,5.3,5.3,5.3,4.1],over=2.75,upper=dict(w=20.1,d=12.8,nx=5,ny=4,along=[3.4,4.4,4.5,4.4,3.4],roof='pal',steps=3,between=True,col=1.9,over=2.75,ridge='plaster',orn=0,front='N',back='N',side='N')); t.H[E+'dy-main'].pop('bays')
    put('dy-terrace','railed_terrace',C0,F0,Z); put('dy-haetae1','haetae',(-158.6,-117.8),0,Z); put('dy-haetae2','haetae',(-158.6,-131.6),0,Z); put('dy-board1','steel_board',ah(-13.4,17.8),F0,Z); put('dy-board2','steel_board',(-205.4,-119.4),-74,Z,w=1.3,h=2.3)
    import place,hanok,copy
    v=copy.deepcopy(t.H[E+'dy-main']); q_=hanok.far(place.fit(v,27.4,20.4,'sa')); V_=np.concatenate([np.concatenate([np.asarray(a).reshape(-1,3) for a in m.v]) for m in q_.m.values() if m.v]); hu=place.fit(copy.deepcopy(t.H[E+'dy-main']),27.4,20.4,'sa').upper; ze=V_[:,2].max(); xg=hu.w/2-float(np.clip(hu.d*.10,.5,1.9)); print('ridge',ze,'half',xg,'plan',V_.min(0),V_.max(0))
    tips=[]
    for lo,hi in((4.,13.5),(14.5,99.)):
        K=V_[(V_[:,2]>lo)&(V_[:,2]<hi)&(np.abs(V_[:,0])>9.)]
        for sx in(-1,1):
            for sy in(-1,1): k_=K[np.argmax(K[:,0]*sx+K[:,1]*sy)]; tips.append([*[round(float(e),2) for e in k_],round(float(np.arctan2(sy,sx)),2)])
    print('tips',tips); put('dy-gilt','gilt_finials',C0,F0,Z,at=[[-round(xg-.1,2),0,round(float(ze)-.25,2)],[round(xg-.1,2),0,round(float(ze)-.25,2)]],tips=tips)
    # houses round the court
    hall('dy-north',(-214,-110),19,13,-74,5,3,front='WGGGW',col=3.3,base=.8); hall('dy-north2',(-191,-105),12,10,-75,3,2,front='WDD'); hall('dy-north3',(-174,-109),10,9,-125,3,2,front='WDW')
    hall('dy-east',(-162,-147),15,12,153,5,3,front='WDDDW'); hall('dy-east2',(-171,-165),12,10,140,3,3,front='DDD'); hall('dy-south',(-193,-184),25,14,107,7,4,front='WDDDDDW',col=3.3,base=.8); hall('dy-southwest',(-222,-190),26,10,10,8,2,front='WDDWDDDW')
    gp=dict(roof='mat',steps=0,side='W',base=.35,stair=0,paint='dan'); ga=frame((-163,-124.6),-3)
    for k_,a_,w_,kw in(('dy-gate',0,4.2,dict(name='기천문',front='G',back='G',col=4.5,over=1.4)),('dy-gatel',-3.6,3.0,dict(front='W',back='W',col=3.3,over=1.2,keep=[-9,1.5])),('dy-gater',3.6,3.0,dict(front='W',back='W',col=3.3,over=1.2,keep=[-1.5,9]))):
        t.new(k_,ga(a_,0),w_+2,6.,-3,1,2,**{**gp,**kw}); t.H[E+k_].update(at=ga(a_,0),w=w_,d=3.8,nx=1,ny=2); t.H[E+k_].pop('bays')
    court=[(-171,-184),(-163,-172),(-156,-160),(-150.5,-147),(-151,-134),(-156.6,-133),(-156.6,-117),(-157,-110),(-167,-102),(-179,-95.5),(-191,-91.5),(-206,-89.5),(-222,-91.5),(-235,-96),(-249,-101),(-251,-118),(-247.6,-134),(-245.2,-150),(-241,-166),(-236.8,-176),(-234.2,-190),(-234,-207),(-214,-208),(-196,-205),(-178,-191)]
    ledge=[(-249,-101),(-257,-98),(-266,-94.5),(-275,-91.5),(-285,-93),(-286,-104),(-270,-108),(-250.3,-110)]
    put('dy-pavilion','gilded_pavilion',(-271,-98),60,61.8); put('dy-steps','stairs',(-156.7,-125),0,Z,w=13.,h=3.5,run=6.4,down=1.6)
    drill=[(-250,-224,68,.06),(-240,-216,62.5,.25),(-233.4,-206,60,.55),(-233.6,-190,60,.75),(-236.2,-176,60,.9),(-240.4,-166,60,1),(-244.6,-150,60,1),(-247,-134,60,1),(-250.4,-118,60,.9),(-251.4,-111.4,60.6,.65),(-256,-108.4,61.6,.42),(-270,-107.4,61.7,.36),(-288,-103,61.7,.16)]
    put('dy-banks','dry_walls',(-242,-158),-90,0.,keep=.1,line=[[round(x+242,1),round(y+158,1),z,k] for x,y,z,k in drill]); works[-1]['r']=60
    put('dy-turtle','turtle_stone',(-245.2,-142.5),F0,Z,name='귀감석',h=6.)
    para=lambda id,q,z:(put(id,'tiled_parapet',q[0],-90,0.,line=[[round(x-q[0][0],1),round(y-q[0][1],1),(z if np.isscalar(z) else z[i])] for i,(x,y) in enumerate(q)]))
    inn=lambda i,j,g=.35:[tuple(np.array(court[k%len(court)])+(np.array([-198,-146])-np.array(court[k%len(court)]))/np.linalg.norm(np.array([-198,-146])-np.array(court[k%len(court)]))*g) for k in range(i,j)]
    para('dy-par1',inn(0,5),Z); para('dy-par2',inn(7,13),Z); para('dy-par3',[(-284.6,-93.4),(-275,-91.9),(-266,-94.9),(-257,-98.4),(-249.4,-101.4),(-242,-99),(-235,-96.4)],[61.8,61.8,61.8,61.6,60.6,60,60]); para('dy-par4',inn(20,25)[1:],Z)
    # stone mirror higher up in the pines
    zm=69.; t.new('dy-mirror',[-262,-196],5.6,5.6,20,1,1,name='석경',roof='moim',steps=0,front='O',back='O',side='O',base=1.1,podium=True,stair=0,wood='old',paint='plain',bare=True,col=3.3); t.H[E+'dy-mirror'].update(at=[-262,-196],w=3.6,d=3.6,nx=1,ny=1,over=1.35); t.H[E+'dy-mirror'].pop('bays'); put('dy-mirrorstone','mirror_stone',(-262,-196),20,zm+1.1)
    # the footbridge
    a,b=np.array([-82,-219.5,55.]),np.array([88,-350,57.]); A_,B_=a,b; put('dy-bridge','hexagon_bridge',(3,-284.7),-90,0.,name='무릉교',keep=.1,a=[-85,65.2,55.],b=[85,-65.3,57.],sag=4.5); works[-1]['r']=112
    Fb=float(np.degrees(np.arctan2(b[1]-a[1],b[0]-a[0]))); ub=np.array([np.cos(np.radians(Fb)),np.sin(np.radians(Fb))]); g0=a[:2]-ub*4.2; put('dy-bridgegate','painted_gate',g0,Fb+180,55.)
    t.new('dy-octagon',[-100.4,-229.6],8.2,8.2,Fb+180,1,1,sides=8,floor=1.5,col=4.4,over=1.5,roof='moim',steps=0,front='R',back='R',side='R',below='O',stone_col=1.45,stair=0,base=.2,orn=0); t.H[E+'dy-octagon'].update(at=[-100.4,-229.6],w=5.2,d=5.2)
    plaza=[(-82.6,-212),(-79.6,-219),(-82,-227.6),(-89,-236),(-99,-240),(-108,-237),(-112.6,-229),(-110,-219),(-101,-211.6),(-91,-209)][::-1]
    # exhibition hall and its garden
    G=-15.4; put('dy-theme','theme_hall',(62,272),0,G,name='엑스포주제관',keep=.1); roofz=G+11.04
    t.new('dy-themehanok',[53.4,228.6],33,17,180,7,4,roof='pal',steps=0,front='WDDDDDW',back='W',side='W',base=.5,col=3.6,flat=False,**{k:v for k,v in pl.items() if k not in('steps','stair')},stair=0); t.H[E+'dy-themehanok'].update(at=[53.4,228.6],w=29.6,d=13.6,nx=7,ny=4,over=1.7); t.H[E+'dy-themehanok'].pop('bays')
    deck2=[(18,224.6),(33,224.6),(33,203.4),(62.4,203.4),(62.4,244.8),(33,244.8),(33,235.6),(18,235.6)]
    zt=.4; put('dy-goldturtle','golden_turtle',(-9,232),0,zt+.1); put('dy-zodiac','zodiac_ring',(-16,201),-90,-1.2); put('dy-star','star_court',(-43,177),-90,1.9); put('dy-bear','bear_head',(-25.6,178.4),20,-1.6)
    arb=[(-54,269),(-40,265.6),(-24,263),(-4,262.4),(13,262)]; put('dy-arbour','rattan_walk',(-20,264),-90,0.,keep=.1,path=[[x+20,round(y-264,1),round(max(h_(x,y),-4.8),1)] for x,y in arb]); works[-1]['r']=36
    put('dy-arch','arch_walk',(-31,281),1,7.6)
    Ls_=lambda q,n=9:[(round(p.x,1),round(p.y,1)) for p in(Ls(q).interpolate(i/n,normalized=True) for i in range(n+1))]
    fl=[]
    for i,x in enumerate(np.arange(-52,-22,3.6)):
        for y0,y1 in((266-.12*(x+54)-4.6,238+max(0,(x+34))*.6),(282.,271.5)):
            if y0-y1>5 or y1>270: fl.append([round(x+37,1),round(y0-258,1),round(h_(x,y0),1),round(x+37,1),round(y1-258,1),round(h_(x,y1),1)])
    put('dy-flowers','flower_rows',(-37,258),-90,0.,keep=.1,rows=fl,mats=['bloomp'],w=2.5); works[-1]['r']=26
    # shops round the lawn, the gate to the car park and the long row beyond it
    shop=dict(base=.35,stair=0,col=2.9); gz=G
    for i,(x,y,w,d,F,nx,ny,f) in enumerate(((72,294,21,9,0,6,2,'DDODDW'),(99,293,24,16,180,7,4,'WDDDDDW'),(117,300,16,10,180,5,2,'WDDDW'),(140,300,20,10,180,6,2,'WDDDDW'),(154.6,297,15,12,180,4,3,'DDDD'),(93,212,18,9,0,5,2,'DDDDW'),(105.6,211,17,9.6,180,5,2,'WDDDD'),(118,210,16.6,12,180,5,3,'WDDDW'),(143,208,18,11,180,5,3,'WDDDW'),(156.4,198,13,12.4,180,4,3,'DDDD'),(170,202,24,12,0,7,3,'WDDDDDW'),(184,201,24,11,0,7,3,'WDDDDDW'),(213,242,30,21,180,8,6,'WDDDDDDW'),(196.6,246,13,10,180,3,2,'DDD'),(202,214,17,11,90,5,3,'WDDDW'))):
        hall(f'dy-shop{i+1}',(x,y),w,d,F,nx,ny,front=f,**{**shop,**(dict(col=3.8,over=1.8) if i==12 else {})})
    hall('dy-shopgate',(82.6,312),15,5.6,90,3,1,roof='mat',front='OOO',back='OOO',side='O',base=.1,stair=0,col=3.6,over=1.1,podium=False)
    for i,(x,y,w,d,nx,ny) in enumerate(((166,411,24,16,7,4),(180,386,20,17,6,4),(192.4,363,18,17,5,4),(203.6,341,20,17,6,4))): hall(f'dy-row{i+1}',(x,y),w,d,-150,nx,ny,front='W'+'D'*(nx-2)+'W',**shop)
    # guest houses round paved courts on the slope below
    gh=dict(base=.5,col=2.8); hall('dy-stay1',(181,-141),21,6.6,-90,7,1,front='WDDDDDW',**gh); hall('dy-stay2',(180,-152.6),20,10.4,-90,6,3,name='동의본가',front='WDDDDW',**gh); hall('dy-stay3',(157.6,-156),21,10,0,6,3,front='WDDDDW',**gh); hall('dy-stay4',(203,-170.6),16.6,8.6,180,5,2,front='DDDDW',**gh); hall('dy-stay5',(202,-155),9,8,180,3,2,front='DDW',**gh); hall('dy-stay6',(169,-179),9.4,7.4,90,3,2,front='DDW',**gh); hall('dy-stay7',(183.6,-181),14,12,90,4,3,front='WDDW',**gh); hall('dy-stay8',(200.4,-187),13,8,180,4,2,front='DDDW',**gh)
    stay=[(149.6,-190),(208.6,-194),(211,-168),(149.6,-168)]; stay2=[(149.6,-168),(211,-168),(209,-137),(150.6,-136.4)]
    hall('dy-herb',(186,-85),29,16,-90,9,4,front='WDDDDDDDW',col=3.8,base=.5,over=1.7,stair=0); hall('dy-lodge',(135,-138),13,9,0,4,2,front='WDDW',**gh)
    hall('dy-yard1',(-291,187),14,6.4,0,4,2,front='WDDW',**gh); hall('dy-yard2',(-264,185),13.6,7,180,4,2,front='WDDW',**gh); hall('dy-yard3',(-333,226),16,8.6,-90,5,2,front='WDDDW',**gh); hall('dy-upper1',(-411,-322),16.6,10.6,30,5,3,front='WDDDW',**gh); hall('dy-upper2',(-400,-342),17.6,13,30,5,3,front='WDDDW',**gh)
    put('dy-mill','tiled_windmill',(-313,116),-60,h_(-313,116),r=5.4,h=10.)
    # the straw-roofed walk along the road
    lane=lambda q,n=4.:[[*p,round(max(h_(*p),k)+.1,1)] for p,k in q]
    def walk(id,q,off=0.):
        L=Ls(q); n=int(L.length/9)+1; P_=[L.interpolate(i/n,normalized=True) for i in range(n+1)]; c=P_[n//2]; put(id,'thatch_walk',(c.x,c.y),-90,0.,keep=.1,path=[[round(p.x-c.x,1),round(p.y-c.y,1),round(road_z(p.x,p.y),2)] for p in P_]); works[-1]['r']=round(L.length*.62,1)
    road=[(-283,-12.2),(-283.4,-52),(-280,-66),(-273.6,-77),(-262,-84.6),(-250,-89.4),(-240,-90),(-229,-86.6),(-215,-82.2),(-201,-80.4),(-188,-81.4),(-173,-87),(-159,-96),(-148.4,-107),(-141.6,-118),(-139.8,-128),(-140,-139),(-143,-152),(-147.6,-164),(-157.4,-177.4),(-172.3,-195.6),(-188.1,-213.8),(-239.4,-258.5)]
    rz=[54,58.4,59.,58.8,57.8,56.6,55.9,55.4,54.9,54.7,54.9,55.2,55.6,56.0,56.5,56.9,57.4,58.,58.6,59.4,59.9,60.8,72.5]; RL=Ls(road); rs_=np.r_[0,np.cumsum(np.linalg.norm(np.diff(np.array(road),axis=0),axis=1))]
    road_z=lambda x,y:float(np.interp(RL.project(Pt(x,y)),rs_,rz))
    walk('dy-straw1',[(-277.4,-60),(-271.6,-72.4),(-261,-79.4),(-249,-83.8),(-240,-84.4),(-230,-81.4),(-215.6,-76.6),(-201,-74.8),(-187,-75.6),(-171.4,-81),(-156,-90.6),(-144,-101),(-131,-111.6)])
    mz=Pg([(-248,68),(-240,118),(-226,121),(-204,114),(-192,98),(-196,84),(-204,66),(-212,54),(-232,50)]); pth=[]
    for i in range(8):
        q=mz.buffer(-1.-2.7*i)
        if q.is_empty or q.geom_type!='Polygon': break
        L=q.exterior; n=max(5,int(L.length/8)); o=.13*i; P_=[L.interpolate((o+u/n*.93)%1,normalized=True) for u in range(n+1)]; pth.append([[round(p.x+220,1),round(p.y-88,1),round(h_(p.x,p.y)-47,1)] for p in P_])
    put('dy-maze','hedge_rows',(-220,88),-90,47.,keep=33,paths=pth,h=1.6); works[-1]['r']=46
    st_=[]
    for k in range(6): q=[(-121+5.2*k,-140-3*k),(-123.6+5.6*k,-160),(-121+5.8*k,-185),(-114+5.6*k,-207+1.5*k),(-104+5*k,-222+4*k)]; st_.append([[round(x+105,1),round(y+180,1),round(h_(x,y)-50,1)] for x,y in Ls_(q,10)])
    put('dy-herbrows','hedge_rows',(-105,-180),-90,50.,keep=.1,paths=st_,w=1.1,h=.75); works[-1]['r']=52
    # ground
    ax=np.linspace(-500,500,84); pins=[]; Cp=Pg(court); Lp=Pg(ledge); Dl=Ls([p[:2] for p in drill]); Dw=Pg([*[p[:2] for p in drill],(-300,-100),(-300,-224)]); Pz=Pg(plaza); sq=Pg([(66,200),(196,200),(226,226),(226,262),(186,316),(66,316)]); th=Pg([(34,203),(66,203),(66,300),(34,300)]); car=Pg([(92,316),(186,316),(206,330),(214,352),(168,424),(150,404),(92,392)]); st=Pg(stay); s2=Pg(stay2); gd=Pg([(-60,170),(14,186),(18,262),(14,300),(-54,300)]); stream=Ls([(-35.7,-288.6),(8.6,-259.8),(24.1,-250.4),(60.4,-233.4)])
    for x in ax:
        for y in ax:
            p=Pt(x,y); n=h_(x,y); z=None; dr=RL.distance(p); dc=Cp.distance(p)
            if np.hypot(x+262,y+196)<11.5: z=zm
            elif np.hypot(x+9,y-232)<20.5: z=.15
            elif np.hypot(x+16,y-201)<17.5: z=-1.5
            elif np.hypot(x+43,y-177)<20: z=1.55
            elif dc<.1: z=min(59.2,road_z(x,y)) if dr<17 else 59.2
            elif x<-279 and .1<=Lp.distance(p)<14 and y>-104: z=min(n,61.2)
            elif Lp.distance(p)<.1: z=min(60.8,road_z(x,y)) if dr<14 else 60.8
            elif dr<8 and -300<x<-130: z=road_z(x,y)-.05
            elif Dw.distance(p)<.1:
                d=Dl.distance(p); k=float(np.interp(Dl.project(p)/Dl.length,np.linspace(0,1,len(drill)),[q[3] for q in drill])); top=60+8*k; z=59. if d<3 else 60+5.4*k if d<13.6 else min(n,top+(d-13)*.95)
            elif -250<x<-200 and -245<y<-207 and dr>=8: z=min(n,60.2+(dc-2)*.35)
            elif Lp.distance(p)<16 and y<-104: z=min(n,61.5+Lp.distance(p)*.5)
            elif Pz.distance(p)<.1: z=min(54.4,n+5.)
            elif Pz.distance(p)<14 and x<-98: z=54.9
            elif th.distance(p)<.1: z=-8. if x<36 else G-.4
            elif sq.distance(p)<.1: z=G
            elif car.distance(p)<.1: z=float(np.clip(n,-19.5,G-.6))
            elif st.distance(p)<.1: z=min(n,-15.6)
            elif s2.distance(p)<.1: z=min(n,-19.)
            elif gd.distance(p)<.1: z=min(n,float(np.interp(x,[-60,-40,-20,0,18],[9.,5.,.6,-.4,-4.6]))) if y>214 else (-1.6 if np.hypot(x+16,y-201)<14 else 1.5 if np.hypot(x+43,y-177)<17 else -2. if np.hypot(x+25.6,y-178)<8 else n)
            elif 16<x<34 and 216<y<244: z=-5.
            elif stream.distance(p)<9: z=n-4.6
            if z is not None: pins.append([round(float(x),1),round(float(y),1),round(float(z),1)])
    zed={}; q=court
    ed={str(i):'field' for i in range(len(court))}; ed.update({str(i):'none' for i in range(14,21)})
    c=lambda x,y,r,n=24:[[round(x+r*np.cos(a),1),round(y+r*np.sin(a),1)] for a in np.linspace(0,2*np.pi,n+1)[:-1]]
    Z_=[rr([(66,192),(200,188),(236,224),(232,268),(196,322),(226,344),(178,430),(146,406),(184,332),(66,324)]),rr([(146,-198),(216,-198),(216,-68),(150,-68),(146,-120),(126,-126),(126,-148),(146,-150)]),c(-262,-196,8),c(-98,-226,17),c(-291,187,12),c(-264,185,12),c(-333,226,14),c(-405,-332,22),rr([(36,205),(64,205),(64,248),(36,248)])]
    W_=[[(-500,0),(-500,-300),(-420,-292),(-335,-246),(-290,-236),(-244,-250),(-206,-222),(-233,-216),(-246,-206),(-248,-168),(-256,-140),(-262,-112),(-288,-108),(-296,-88),(-292,-24),(-330,-14)],[(-272,-30),(-272,-60),(-258,-74),(-243,-79),(-203,-70),(-168,-76),(-140,-94),(-122,-104),(-104,-94),(-60,-62),(-48,-42),(-110,-28),(-160,-14),(-230,-18)],[(20,150),(60,150),(66,190),(36,198),(16,182)],[(-32,310),(8,318),(-8,336),(-30,345)],[(16,334),(38,328),(42,398),(16,406)],[(40,422),(148,408),(158,440),(60,446)],[(-110,20),(-60,30),(-20,60),(10,110),(-30,140),(-90,130),(-120,70)]]
    H_=[dict(line=[[x,y,round(max(h_(x,y),-4.8)+2.72,1)] for x,y in Ls_(arb)],w=3.6,h=.55)]
    lot1=[(-180,-212),(-166,-204),(-132,-260),(-112,-298),(-150,-306),(-170,-275),(-196,-232)]; lot2=[(-156,-184),(-142,-160),(-132,-176),(-122,-205),(-112,-236),(-112,-262),(-122,-262),(-130,-256),(-160,-203)]
    D_=dict(name='동의보감촌',origin=dict(lat=O_[0],lon=O_[1]),precinct=[],style='sa',soil=False,face=-90,only=['named'],halls=t.H,extra=t.X,zones=[rr(court),*Z_],woods=[rr(q) for q in W_],hedges=H_,pins=pins,edge='earth',works=works,yard=[rr(q) for q in(lot1,lot2,[(-218,350),(-172,350),(-162,392),(-200,402),(-224,382)],[(-102,392),(-78,372),(-54,372),(-62,402),(-88,428),(-106,418)],[(-262,140),(-248,158),(-222,152),(-212,120),(-226,112),(-262,128)])],paved=[rr(q) for q in([(66.6,203),(88,203),(88,314),(66.6,314)],[(88,272),(224,266),(224,262),(186,314),(88,314)],[(88,203),(195,203),(224,226),(224,268),(172,268),(172,227),(88,227)])],
     decks=[dict(ring=rr(court),z=Z,wall='field',edges=ed),dict(ring=rr(ledge),z=61.8,wall='field',edges={'5':'none','6':'none'}),dict(ring=rr(plaza),z=55.,wall='field'),dict(ring=rr(deck2),z=round(roofz,2),wall='none',edges={'0':'ashlar','6':'ashlar'}),dict(ring=rr(stay),z=-15.,wall='field',edges={'2':'field'}),dict(ring=rr(stay2),z=-18.2,wall='field')],
     trees=[])
    tr=[[-222.6,-164.6,'needleleaved',.72],[-204,-167.4,'needleleaved',.66],[-189.6,-166.4,'needleleaved',.7],[-173.6,-131,'needleleaved',.7],[-174,-117.4,'broadleaved',.42],[-200.6,-101,'needleleaved',.62],[-201,-113,'broadleaved',.42],[-181,-99.6,'needleleaved',.6],[-222,-98,'needleleaved',.66],[-231,-100.4,'broadleaved',.52],[-212.4,-187,'broadleaved',.42],[-161,-158.6,'broadleaved',.4],[-171.4,-175.4,'needleleaved',.5],[-206.6,-202,'needleleaved',.62],[-199,-203,'needleleaved',.6],[-188.6,-197.6,'broadleaved',.5],[-257,-103,'broadleaved',.5],[-263,-101.6,'broadleaved',.44],[-280,-99.4,'broadleaved',.45]]
    rg=np.random.default_rng(21); W0=Pg([(-248,-212),(-252,-226),(-300,-224),(-300,-108),(-288,-106),(-257,-111),(-253.6,-119),(-250,-134),(-247.6,-150),(-243.6,-166),(-239.6,-176),(-237,-190),(-238,-208)]); got=[]
    for x in np.arange(-300,-234,5.6):
        for y in np.arange(-226,-104,5.6):
            a,b=x+rg.uniform(-2.2,2.2),y+rg.uniform(-2.2,2.2); q_=Pt(a,b)
            if not W0.contains(q_) or np.hypot(a+262,b+196)<9 or (a+262)*.94+(b+196)*.34>0 and abs(-(a+262)*.34+(b+196)*.94)<4.5: continue
            d=Dl.distance(q_); k=float(np.interp(Dl.project(q_)/Dl.length,np.linspace(0,1,len(drill)),[v_[3] for v_ in drill])); f_=float(np.interp(Dl.project(q_)/Dl.length,np.linspace(0,1,len(drill)),[v_[2] for v_ in drill]))
            e=[round(a,1),round(b,1),'needleleaved' if rg.random()<.86 else 'broadleaved',round(float(rg.uniform(.72,1.12)),2)]
            if d<14: e.append(round(f_+k*(6.2+1.8*(d-3)/11)-.1,1))
            tr.append(e)
    W3=Pg([(-296,-26),(-293,-90),(-300,-108),(-300,-226),(-350,-240),(-350,-26)])
    for x in np.arange(-350,-292,7.4):
        for y in np.arange(-236,-26,7.4):
            a,b=x+rg.uniform(-3,3),y+rg.uniform(-3,3)
            if W3.contains(Pt(a,b)): tr.append([round(a,1),round(b,1),'needleleaved' if rg.random()<.8 else 'broadleaved',round(float(rg.uniform(.75,1.2)),2)])
    G1=Pg([(-62,164),(-40,160),(14,176),(17,216),(17,258),(4,257),(-8,250),(-24,246),(-60,232)]); G2=Pg([(-46,288),(-14,284),(14,290),(12,312),(-8,330),(-20,344),(-44,340)]); G3=Pg([(-114,196),(-66,200),(-60,164),(-96,150),(-116,160)]); bad=lambda a,b:np.hypot(a+9,b-232)<18.5 or np.hypot(a+16,b-201)<15 or np.hypot(a+43,b-177)<15 or np.hypot(a+25.6,b-178)<6.5
    for G_,st_,kinds in((G1,6.6,('broadleaved','broadleaved','needleleaved')),(G2,6.4,('needleleaved','broadleaved')),(G3,8.,('needleleaved','needleleaved','broadleaved'))):
        x0,y0,x1,y1=G_.bounds
        for x in np.arange(x0,x1,st_):
            for y in np.arange(y0,y1,st_):
                a,b=x+rg.uniform(-2.6,2.6),y+rg.uniform(-2.6,2.6)
                if G_.contains(Pt(a,b)) and not bad(a,b) and rg.random()<.8: tr.append([round(a,1),round(b,1),str(rg.choice(kinds)),round(float(rg.uniform(.22,.40) if rg.random()<.80 else rg.uniform(.45,.62)),2)])
    G4=Pg([(-292,-24),(-296,-84),(-283,-86),(-262,-90),(-240,-88),(-222,-84),(-205,-82),(-190,-84),(-176,-90),(-160,-99),(-150,-107),(-142,-116),(-128,-116),(-110,-100),(-60,-66),(-48,-42),(-108,-24),(-160,-8),(-230,-12)]); walks_=[Ls([(q[0]+w_['at'][0],q[1]+w_['at'][1]) for q in w_['args']['path']]) for w_ in works if w_['make']=='thatch_walk']
    for x in np.arange(-292,-48,6.4):
        for y in np.arange(-116,-8,6.4):
            a,b=x+rg.uniform(-2.6,2.6),y+rg.uniform(-2.6,2.6); q_=Pt(a,b); dw=min(Ls_d.distance(q_) for Ls_d in walks_)
            if G4.contains(q_) and Cp.distance(q_)>4 and Lp.distance(q_)>3.5 and RL.distance(q_)>5.5 and dw>4.2 and rg.random()<.86: tr.append([round(a,1),round(b,1),'needleleaved' if rg.random()<.5 else 'broadleaved',round(float(rg.uniform(.34,.52) if dw<9 or Cp.distance(q_)<11 or Lp.distance(q_)<10 else rg.uniform(.55,1.0)),2)])
    for y,x0,x1 in((353,104,168),(337,104,176),(320.4,106,184),(372,106,150)): tr+=[[round(float(x+rg.uniform(-.8,.8)),1),y,'broadleaved',round(float(rg.uniform(.42,.58)),2)] for x in np.arange(x0,x1,8.6)]
    tr+=[[x,y,'broadleaved',.5] for x,y in((89.4,206),(89.4,320),(178,226),(178,262),(86,344),(86,362))]
    print('pines',len(tr)); D_['trees']=tr; save('동의보감촌','donggui',D_)
    # plain buildings outside the old-style groups
    box_=[(-209,273,18,38,-8),(-278,273,10,22,-2),(-266,338,14,5,-20),(-341,-372,11,14,-14),(-342,-386,10,9,-14),(-430,-462,14,36,-24),(-321,-394,7,17,-10),(122,-92,14,20,-32),(128,-100,12,10,-32),(143,97,13,5,20)]; more=[]; as_={}
    look=[(1,3|11<<3|1<<7),(1,2|11<<3|3<<7),(1,2|11<<3|3<<7),(2,2|4<<3|4<<7),(2,2|4<<3|4<<7),(3,2|4<<3|7<<7),(1,2|0<<3|4<<7),(3,2|4<<3|4<<7),(3,0|9<<3|4<<7),(1,2|11<<3|4<<7)]
    for i,((x,y,w,d,a),l) in enumerate(zip(box_,look)):
        k=f'way/8{i:03d}'; a=np.radians(a); q=np.array([(-w/2,-d/2),(w/2,-d/2),(w/2,d/2),(-w/2,d/2)])@np.array([[np.cos(a),np.sin(a)],[-np.sin(a),np.cos(a)]])+[x,y]; q=np.r_[q,q[:1]]; more.append(dict(ring=[round(float(z),1) for p in q for z in(p[0],-p[1])],osm=k,kind='house')); as_[k]=list(l)
    for k,l in((W+'1217000576',(5,0|9<<3|4<<7)),(W+'1217000577',(5,0|9<<3|4<<7)),(W+'1217000578',(6,0|9<<3|4<<7)),(W+'1217000598',(2,0|9<<3|4<<7)),(W+'1217000600',(2,2|11<<3|4<<7)),(W+'1217000601',(2,2|11<<3|4<<7)),*((W+'12170005'+k,(1,2|11<<3|3<<7)) for k in('55','56','57','58'))): as_[k]=list(l)
    c=lambda x,y,r,n=24:[[round(x+r*np.cos(a),1),round(y+r*np.sin(a),1)] for a in np.linspace(0,2*np.pi,n+1)[:-1]]
    beds=[dict(ring=[[round(a,1),round(b,1)] for a,b in Pg(court).buffer(-1.7).union(Pg(court).intersection(Pg([(-260,-104),(-226,-104),(-226,-200),(-260,-200)])).buffer(-.22)).buffer(.01).exterior.coords[:-1]],mat='sand',cell=1.5,up=.06),dict(ring=[[round(a,1),round(b,1)] for a,b in Pg(plaza).buffer(-.6).exterior.coords[:-1]],mat='court',cell=1.5,up=.05),dict(ring=rr([(19.4,225.8),(34.4,225.8),(34.4,204.8),(60.8,204.8),(60.8,243.4),(34.4,243.4),(34.4,234.4),(19.4,234.4)]),mat='redpaver',cell=1.5),*[dict(ring=[[round(a,1),round(b,1)] for a,b in Pg(q).buffer(-.9).exterior.coords[:-1]],mat='redpaver',cell=1.6,up=.05) for q in(stay,stay2)],
      dict(ring=rr([(118,108),(146,108),(150,132),(140,142),(118,138)]),mat='sheetroof')]
    road2=[[*p] for p in road]; old=next(p for p in json.load(open(f'../../public/dioramas/tours/{S_}.json'))['paths'] if p['osm']=='way/1077418014'); L0=np.array(old['line'],float).reshape(-1,2)*[1,-1]; i0=int(np.argmin(np.hypot(*(L0-[-283,-12.2]).T))); i1=int(np.argmin(np.hypot(*(L0-[-239.4,-258.5]).T))); nl=np.r_[L0[:i0],np.array(road),L0[i1+1:]]
    np_={**old,'osm':'way/8101','line':[round(float(v),1) for p in nl for v in(p[0],-p[1])]}
    p='sites/tour-2620990.json'; s=json.load(open(p)); [s.pop(k,None) for k in('low','height','main','round','rises')]; json.dump(s,open(p,'w'),ensure_ascii=False,indent=1)
    span=[[round(float(A_[0]+(B_[0]-A_[0])*u)),round(float(A_[1]+(B_[1]-A_[1])*u)),9] for u in np.linspace(.04,.96,14)]
    site(S_,main='extra/dy-main',view=[-171,-133.4,71.6,-227,-143.2,71.4],dist=120,hill=True,infill=False,skip=['way/1077418014','way/1217000552','way/1217000597','way/1217000572','way/1217000573'],beds=beds,more=dict(buildings=more,paths=[np_]),
      clear=[[-200,-135,34],[-200,-165,30],[-170,-140,24],[-225,-120,22],[-228,-190,16],*[[round(x_),round(y_),5] for x_,y_ in Ls_([p_[:2] for p_ in drill],20)],*[[round(x_),round(y_),4] for x_,y_ in Ls_([(-277.4,-60),(-271.6,-72.4),(-261,-79.4),(-249,-83.8),(-240,-84.4),(-230,-81.4),(-215.6,-76.6),(-201,-74.8),(-187,-75.6),(-171.4,-81),(-156,-90.6),(-144,-101),(-131,-111.6)],28)],[-105,-180,16],[-108,-200,16],[-108,-160,16],[-268,-97,13],[-262,-196,7],[-160,-240,24],[-140,-275,24],[-132,-215,20],[-98,-225,16],*span,[48,270,34],[48,225,30],[120,250,60],[190,245,40],[110,300,30],[160,300,26],[-9,232,16],[-16,201,13],[-43,177,15],[-26,178,7],[-30,264,16],[-40,252,16],[-32,281,16],[-80,258,40],[180,-160,36],[186,-85,22],[125,0,46],[122,-94,18],[150,360,50],[190,370,30],[-209,273,26],[-195,372,28],[-82,398,28],[-313,116,10],[-215,95,30],[-410,-332,20]],
      hillside=dict(z=[[0,0,800]],near=[[[900,900],[901,900],[901,901]]],max=4000,walls=[[3,.4],[4,.6]],**{'as':as_}),pine=.62)
if __name__=='__main__': [globals()[n]() for n in sys.argv[1:]]
