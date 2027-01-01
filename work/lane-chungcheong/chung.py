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
    # 등고선에서 읽은 점만 지나게 하면 잔주름이 생긴다: 봉분과 전시관 언덕의 점까지 넣고 5 m 폭으로 고르게 한 면을 쓴다
    H_=lambda *q:[[x,y,round(h-C0,2)] for x,y,h in q]
    top=H_((71,131,102.6),(67,116,100.2),(79,114,98.7),(72,146,103.9),(71,158,104.8),(70,172,106.2),(70,184,107.2),(62,140,101.8),(60,126,99.8),(59,114,98.3),(58,106,96.8),(74,105,98.2),(70,99,96.4),(78,98,96.0),(84,104,95.7),(84,120,96.6),(84,134,98.2),(85,150,101.3),(86,164,103.4),(88,178,105.4),(90,190,107.4),(56,160,103),(60,174,105.6),
      (104,176,105.2),(115.6,177,105.4),(125,178,105.5),(134,178.4,105.5),(148,177,105.2),(110,171.6,103.9),(120,171.4,104.1),(130,171.2,104.1),(142,172,104.2),(118,185,106.6),(132,186,106.8),(146,186,106.8),(126,192,108),(140,192,108.2),(139,206,108.9),(126,206,109.2),(112,196,107.6),(100,190,107))
    hall=H_((3,-12.6,90),(-1,-8,89.7),(8,-17.4,89.3),(14,-4,91),(24,4,91.7),(34,12,91.6),(44,19.6,91.2),(48,16,90.6),(40,26,91.4),(20,14,91.6),(4,4,90.4),(30,34,91.8),(20,-14,87.6),(34,-8,87),(48,4,87.4),(-10,-4,88.4),(-18,-10,87),(-24,-20,85.8),(-10,10,89),(44,44,91.2))
    Q=np.r_[np.c_[G[:,:2],G[:,2]-C0],np.array(top),np.array(hall)]; f=RBFInterpolator(Q[:,:2],Q[:,2],kernel='thin_plate_spline',smoothing=40.)
    from scipy.ndimage import gaussian_filter,map_coordinates
    from shapely import distance,contains_xy,points
    ex=np.arange(-240,261,2.); X,Y=np.meshgrid(ex,ex,indexing='ij'); q=np.c_[X.ravel(),Y.ravel()]; d=distance(hull.exterior,points(q))*np.where(contains_xy(hull,q[:,0],q[:,1]),-1,1); w=np.clip(1-d/38,0,1); w=w*w*(3-2*w); m=w>0; zz=dem.at(q[:,0],q[:,1]).astype(float); zz[m]=zz[m]*(1-w[m])+f(q[m])*w[m]; ZZ=gaussian_filter(zz.reshape(X.shape),2.5)
    def nat(q): q=np.atleast_2d(np.array(q,float))[:,:2]; return map_coordinates(ZZ,[(q[:,0]+240)/2,(q[:,1]+240)/2],order=1,mode='nearest')
    ax=np.arange(-450,451,12.); pins=[]; N={}
    for i,x in enumerate(ax):
        for j,y in enumerate(ax):
            p=Point(x,y); d=0 if hull.contains(p) else hull.exterior.distance(p); z=float(nat([[x,y]])[0]) if d<38 else float(dem.at(x,y)); N[i,j]=z
            if d<38: pins.append([float(x),float(y),round(z,2)])
    # 웅진백제역사관: 앞 광장은 낮고, 옥상 마당은 뒤쪽 땅과 이어진다
    bow=[(-103,-150.5),(-102.8,-162),(-101.3,-174),(-98.2,-181.5),(-92.4,-188),(-82.6,-194.6),(-75.7,-198),(-68.7,-199.8),(-62.8,-199),(-54.8,-195),(-46.4,-189.4)]; bk=[(-46,-181),(-56,-172),(-64,-158),(-78,-150),(-96,-147)]; hb=Polygon(bow+bk); up_=Polygon([(-101,-148),(-78,-150),(-64,-158),(-56,-172),(-45,-182),(-22,-176),(-20,-146),(-40,-126),(-98,-130)]); lo_=Polygon([(-124,-146),(-104,-146),(-103,-176),(-92,-189),(-68,-201),(-45,-191),(-34,-198),(-40,-222),(-90,-222),(-124,-196)])
    PN={(p[0],p[1]):p for p in pins}
    def pin(x,y,v): N[int((x+450)//12),int((y+450)//12)]=v; PN[float(x),float(y)]=[float(x),float(y),v]
    for x in ax:
        for y in ax:
            p=Point(x,y); v=-10. if hb.buffer(-.5).contains(p) else -5.75 if up_.buffer(3).contains(p) else -10. if lo_.buffer(3).contains(p) else None
            if v is not None: pin(x,y,v)
    for (x,y),v in {(-102,-150):-10.,(-114,-150):-10.,(-114,-138):-5.75,(-126,-138):-6.6}.items(): pin(x,y,v)
    pins=list(PN.values())
    def drawn(x,y): i,j=int((x+450)//12),int((y+450)//12); u,v=(x-ax[i])/12,(y-ax[j])/12; return N[i,j]*(1-u)*(1-v)+N[i+1,j]*u*(1-v)+N[i,j+1]*(1-u)*v+N[i+1,j+1]*u*v
    z=lambda x,y:round(float(drawn(x,y)),2); from mounds import Way,grounds
    O=np.array([60.,90.]); rel=lambda q:[[round(float(p[0]-O[0]),2),round(float(p[1]-O[1]),2),*[round(float(v),2) for v in p[2:]]] for p in q]
    court=[5.25,-.009,.02]; cz=lambda x,y:court[0]+court[1]*(x-60)+court[2]*(y-90)   # 앞마당: 완만한 한 면
    def road(p,ends=(None,None),src=nat):   # 길의 높이: 중심선을 따라 땅 높이를 읽어 고른다
        w=Way([[*a,0.] for a in p],1.); h=gaussian_filter(src(w.p),14,mode='nearest'); s=[w.foot(np.array([a],float))[1][0] for a in p]; v=np.interp(s,w.s,h)
        for e,i,sg_ in((ends[0],0,1),(ends[1],-1,-1)):
            if e is not None: c=np.clip(1-np.abs(np.array(s)-s[i])/22,0,1); v=v+(e-v[i])*c*c*(3-2*c)
        return [[*a,round(float(b),2)] for a,b in zip(p,v)]
    d6=(58.6,100.4,-110.); d5=(82.6,95.,-81.); e1,e2=(-3.2,-17.4,-141.4),(51.5,25.6,38.6); fr=lambda d,r:(d[0]+np.cos(np.radians(d[2]))*r,d[1]+np.sin(np.radians(d[2]))*r); z1,z2=[round(float(nat([fr(e,9.4)])[0]),2) for e in(e1,e2)]
    P0=[(-44,7.4),(-36,9.2),(-28,11.8),(-20,17),(-13,24.6),(-4,35.6),(6,47.6),(16,59.2),(24,67.6),(31,73.8),(38,78.8),(46,83.4)]
    P1=[(91.2,92),(91.1,99),(91.3,108),(91.8,116),(93.4,131),(94.1,146),(94.5,157),(97.2,163.6),(104,166.2),(114,166.3),(124,164.7),(136,165.1),(147,166.6),(154.6,173.6),(158.4,183),(156.8,200),(149.6,219),(141,234)]
    P2=[(-43.4,9.4),(-41.6,-4),(-37.4,-20),(-31,-37),(-29,-48),(-24,-73),(-20,-95),(-18,-112),(-17,-128),(-18.6,-141),(-21.5,-152),(-26.5,-162.5),(-33.5,-172),(-41,-180.2)]; P3=[(-32,-36.4),(-22,-33.6),(-14,-31.6),(-6,-31),(4,-33),(8,-33.4),(21,-30),(32,-26.4),(43,-18),(55,-7.6),(59.4,8),(61.2,20),(62.4,31),(61.4,40),(56.6,47.6),(54,56),(54,68),(55.4,81.6)]
    ways=[dict(line=road(P0,(None,cz(46,83.4))),w=4.6,soft=3.6),dict(line=road(P1,(cz(91.2,92),None)),w=4.4,soft=8.5),dict(line=road(P2,src=lambda q:np.array([drawn(*a) for a in q])),w=7.,soft=4.5),dict(line=road(P3,(None,cz(55.4,81.6))),w=3.8,soft=3.6),dict(line=[[*fr(e1,7.9),z1],[*fr(e1,12.),z1],[-16.2,-32,z1]],w=4.2,soft=3.),dict(line=[[*fr(e2,7.9),z2],[*fr(e2,9.6),z2],[62.2,34.6,z2]],w=3.4,soft=3.)]
    W_=[Way(v['line'],v['w']/2) for v in ways]; at_=lambda i,p:float(W_[i].foot(np.array([p],float))[1][0])
    yard=[(44.4,85.4),(49.2,88.6),(53.0,91.9),(55.5,95.0),(56.6,97.0),(58.9,96.3),(60.4,94.6),(62.4,93.3),(65,92.1),(68,91.2),(72,90.6),(76,90.4),(80,90.7),(83,91.2),(85.6,92.0),(87.4,94.0),(88.5,96.6),(88.9,99),(93.3,99),(93.4,94),(92.4,88.6),(89.4,83.8),(85.4,80.2),(81,78.9),(77.4,80.6),(70,82.2),(62,82.0),(55,80.6),(49.4,80.2),(46.8,80.8)]
    YD=Polygon(yard).buffer(1.2).buffer(-2.4).buffer(1.2); YD=YD.union(Polygon(yard).buffer(-.2)); BD=[Polygon(w.band(0,w.long,-w.half,w.half)) for w in W_]; ap=[Polygon([(d[0]+np.cos(np.radians(d[2]))*r_-np.sin(np.radians(d[2]))*u,d[1]+np.sin(np.radians(d[2]))*r_+np.cos(np.radians(d[2]))*u) for r_,u in((L_-.12,-.70),(5.6,-.70),(5.6,.70),(L_-.12,.70))]) for d,L_ in((d6,4.0),(d5,3.9))]; fl=unary_union([YD,*BD,*ap]).buffer(.05).buffer(-.05)
    # 둘레돌: 앞마당에서 1호분까지 봉분 발치를 두른다
    k1=[(58.0,96.6)]+yard[5:12]+[(80,90.7),(82.0,91.0)]; s0,s1=at_(1,(91.1,100)),at_(1,(154.6,173.6)); k2=[(84.4,91.55),(85.5,92.0),(87.4,94.0),(88.5,96.6)]+[tuple(p) for p in W_[1].at(np.arange(s0,s1,2.5),2.2)]
    k3=[tuple(p) for p in W_[0].at(np.linspace(at_(0,(38,78.8)),at_(0,(46,83.4)),4),2.6)]
    ka=[LineString(k1),LineString(k2)]; rim=fl.buffer(.16,join_style=2).boundary.difference(unary_union([k.buffer(.7) for k in ka])).difference(Polygon([(86,103),(200,103),(200,260),(86,260)])).difference(unary_union([Point(fr(d,3.9)).buffer(1.6) for d in(d6,d5)]+[Point(fr(e1,8.6)).buffer(2.9),Point(fr(e2,8.4)).buffer(2.4),Point(-44.2,9.2).buffer(4.4),Point(-41,-180.2).buffer(5)]))
    cut=[l.simplify(.05) for l in getattr(rim,'geoms',[rim]) if l.length>1.2]
    A=Polygon([(57.5,96.6),(76,90.4),(88.8,101),(92.2,160),(104,168.4),(146,168.6),(152.6,175),(155,184),(153.4,200),(147,212),(136,219),(118,217),(100,206),(84,203),(68,203),(54,195),(43,183),(34,169),(27,152),(17,134),(7,114),(-1,96),(-3,78),(-8,60),(-16,44),(-26,30),(-20,20),(6,48),(30,74)]); B=Polygon([(-8.4,-25.4),(2,-28.6),(19,-26.6),(41,-14.6),(57.2,9),(60.8,26.4),(58.4,43),(50,62),(38,62),(24,52),(10,38),(-6,22),(-20,8.6),(-35.6,2),(-32,-18),(-20.4,-28.6)])
    out=unary_union([A,B,YD.buffer(3),*[b.buffer(1.4 if i==2 else 2.8) for i,b in enumerate(BD)]]).buffer(5).buffer(-8).buffer(3); out=Polygon(max(getattr(out,'geoms',[out]),key=lambda p:p.area).exterior); L=out.exterior; n=int(L.length/1.7); R=[L.interpolate(L.length*i/n).coords[0] for i in range(n)]; R=R if Polygon(R).exterior.is_ccw else R[::-1]; ring_=[[x,y,z(x,y)] for x,y in R]
    x0,y0,x1,y1=out.bounds; gx,gy=np.arange(x0-6,x1+10,4.),np.arange(y0-6,y1+10,4.); field=dict(x=round(float(gx[0]-O[0]),2),y=round(float(gy[0]-O[1]),2),step=4.,z=[[int(round(100*v)) for v in nat([[a,b] for b in gy])] for a in gx])
    hump=[[71,131,15.4,3.5],[66.4,115.4,11.,3.0],[78.2,114.2,10.6,2.2],[115.6,177.4,8.8,2.3],[125,178.6,8.,2.2],[134.4,179,7.8,2.1],[148,177.2,7.8,2.0],[139,206,11.4,1.6]]
    p0=at_(0,(-14,22.6))-3.45; pe=p0+7*6.9+6*6.1; print('path',round(W_[0].long,1),'carpet',round(p0,1),round(pe,1),'grid',len(gx),len(gy),'ring',len(ring_),'area',round(out.area))
    D6=[*np.round(np.array(d6[:2])-O,2),round(cz(*fr(d6,3.6)),2),d6[2],1.36,5,.47,.52,4.0,.5,.5]; D5=[*np.round(np.array(d5[:2])-O,2),round(cz(*fr(d5,3.6)),2),d5[2],1.36,4,.5,.5,3.9,.5,.5]
    doors=[[float(v) for v in d] for d in(D6,D5)]+[[round(e[0]-60,2),round(e[1]-90,2),v,e[2],w,8,h,.95,9.,1.1,.48,1] for e,v,w,h in((e1,z1,4.2,.575),(e2,z2,3.4,.5375))]
    for d in doors: d[5]=int(d[5])
    land_=dict(ring=rel(ring_),field=field,humps=[[round(h[0]-60,2),round(h[1]-90,2),*h[2:]] for h in hump],ways=[dict(v,line=rel(v['line'])) for v in ways],pads=[dict(ring=rel(YD.exterior.coords[:-1]),plane=court,soft=3.)],
      floors=[dict(way=2,w=7.,mat='paletile',tile=[.60,.30]),dict(way=3,w=3.8,mat='paletile',tile=[.60,.30]),dict(way=4,w=4.2,mat='paletile',tile=[.60,.30]),dict(way=5,w=3.4,mat='paletile',tile=[.60,.30]),dict(way=0,w=4.6,to=round(p0,2),mat='resingravel',tile=[2.3,2.]),{'way':0,'w':4.6,'from':round(p0,2),'to':round(pe,2),'mat':'whitesett','tile':[.23,.10]},{'way':1,'w':4.4,'from':6.,'mat':'greybrick','tile':[.066,.066]},{'way':0,'w':4.6,'from':round(pe,2),'mat':'resingravel','tile':[2.3,2.]},*[dict(ring=rel(a.exterior.coords[:-1]),mat='resingravel',tile=[3.4,2.5],turn=32.) for a in ap],dict(ring=rel(YD.exterior.coords[:-1]),mat='resingravel',tile=[3.4,2.5],turn=32.,wide=True)],
      carpets=[{'way':0,'from':round(p0,2),'n':7,'half':2.3,'white':6.9,'red':6.1}],kerbs=[dict(line=rel(k1),kind='rough',**{'in':[8.,12.]}),dict(line=rel(k2),kind='rough',**{'in':[14.,40.]})]+[dict(line=rel(l.coords),kind='cut') for l in cut],
      drains=[{'way':0,'u':3.72,'from':round(p0-6,2),'to':round(W_[0].long-3.,2)}],doors=doors,main=[11.,41.])
    from scipy.interpolate import LinearNDInterpolator
    V=grounds(**land_)[0].over['foot']; on_=LinearNDInterpolator(V[:,:2]+O,V[:,2]); zt=lambda x,y:round(float(on_(x,y)),2); print('land verts',len(V)); fb=fl.buffer(1.1)
    WD=[[[-10,104],[14,132],[28,150],[34,170],[46,186],[60,200],[84,210],[104,217],[122,226],[136,226],[130,250],[60,250],[0,220],[-30,150],[-40,100]],[[98,160],[97.6,120],[97,96],[100,70],[116,56],[180,110],[180,220],[162,212],[164,184],[160,172],[150,161.6],[124,160]],[[58,72],[90,76],[100,66],[96,58],[74,62],[60,60]]]
    rng=np.random.default_rng(21); tr=[]
    def grove(kind,n,poly,k0,k1,gap=5.):
        P_=poly if hasattr(poly,'bounds') else Polygon(poly); x0,y0,x1,y1=P_.bounds
        for _ in range(n*40):
            if n<=0: break
            x,y=rng.uniform(x0,x1),rng.uniform(y0,y1)
            if P_.contains(Point(x,y)) and not fb.contains(Point(x,y)) and all(np.hypot(x-a,y-b)>gap for a,b,*_ in tr): tr.append([round(x,1),round(y,1),kind,round(rng.uniform(k0,k1),2)]); n-=1
    # 진입로 오른쪽의 소나무 줄과 왼쪽 잔디밭의 큰 나무: 위성 사진의 수관 자리
    tr+=[[x,y,'needleleaved',k] for x,y,k in((3,15.4,.86),(1.6,27,.92),(12.6,37.4,.9),(17.6,43.4,.84),(23,55,.92),(28.6,61.4,.88),(35.4,60.6,.9),(40.6,67.4,.8),(26,38.6,.9),(31,44,.95),(38,39.6,.9),(44,51,.9),(47.6,57,.86),(4,77.4,1.18),(-23,50.4,1.2),(-12,59.4,.86))]
    grove('needleleaved',8,[(-29,-25),(-22,-24),(-10,-17),(-5,-4),(-12,6),(-24,4),(-33,-2)],.75,1.05,5.)
    for q in WD: edge_=Polygon(q).buffer(0); edge_=edge_.difference(edge_.buffer(-16)); [grove('needleleaved',int(edge_.area/n_),edge_,a,b,g_) for n_,a,b,g_ in((38,.85,1.2,3.4),(60,.42,.62,2.4))]
    F=162; sg=frame([-138.6,62.3],F); sa=dict(steps=0,back='W',side='W',orn=0)
    t.H[W+'1162849668']=dict(name='숭덕전',at=[-95.4,51.2],w=10.8,d=6.2,nx=3,ny=3,roof='mat',front='OOO',core='D',base=.95,col=3.7,stone_col=.8,over=1.7,stair=3,turn=168,flat=False,leaf='jade',**sa)
    G0=(0,-.4); gt=dict(d=3.,nx=1,ny=2,roof='mat',steps=0,orn=0,base=.38,sink=.7,front='O',back='O',stone_col=.5,pung=False)   # 앞기둥 줄이 담장 앞에 서고 문짝은 가운데 기둥 줄에 달린다
    t.new('mr-sammun',sg(*G0),7.6,5.6,F,3,2); t.H[E+'mr-sammun']=dict(flat=False,jade=True,at=sg(*G0),w=2.5,col=4.1,over=1.35,stair=0,turn=F,side='O',**gt,also=[dict(jade=True,at=sg(k*2.375,G0[1]),w=2.25,col=3.1,over=1.25,stair=0,keep=[-1.15,9] if k>0 else [-9,1.15],side='LL|OO' if k>0 else 'OO|LL',**gt) for k in(-1,1)])
    t.new('mr-annex',[-124.8,77.2],9.0,5.2,-108,3,2,roof='pal',front='DGD',flat=False,jade=True,leaf='jade',base=.4,col=2.6,**{k:v for k,v in sa.items()})
    t.new('mr-office',[-45.2,-32.6],8.4,21.4,8,7,3); t.H[E+'mr-office']=dict(at=[-46.2,-29.2],w=14.6,d=5.4,nx=6,ny=2,roof='pal',front='WDWDWD',back='W',side='W',steps=0,base=.35,col=2.7,over=1.3,turn=12,**P,also=[dict(at=[-40.6,-39.6],w=9.6,d=5.0,nx=4,ny=2,roof='pal',front='WDDW',back='W',side='D',steps=0,base=.35,col=2.7,over=1.2,turn=180,**P)])
    t.H[W+'558646582']=dict(name='공주관광안내소',at=[-160.6,-66.6],w=10.2,d=5.0,nx=4,ny=2,roof='pal',front='DDDD',back='W',side='W',steps=0,base=.35,col=2.9,over=1.3,turn=-106)
    wl=[sg(-3.95,.7),[-134.3,83.2],[-117.6,78.6],[-118.4,72.4],[-84.2,60.4],[-89.2,33.6],[-144.2,43.6],sg(3.95,.7)]
    def zg2(x,y):   # 담장 앞 잔디는 사진에서 문 앞마당과 거의 같은 높이로 이어진다
        r=np.array([x,y])-(-138.6,62.3); q=np.radians(F); u,v=r@[-.309,-.951],r@[-.951,.309]; e=lambda t:(lambda c:c*c*(3-2*c))(np.clip(t,0,1)); return round(z(x,y)+.03*float(np.clip(u-1,0,18.5)*e((v+8)/7)*e((5.6-v)/3.4)*e((24.5-u)/5)),2)
    low=[(*sg(u,v),k) for u,v,k in((7.9,2.4,1.05),(11.3,2.7,.74),(14.5,2.6,.70),(17.6,2.5,.66),(-7.0,2.7,.98),(-12.4,2.5,.86))]; c0=(-146.,60.); hg=frame([-95.4,51.2],168)
    PW=['74344371','1162849656','1162849657','1162849658','1162849659','1162849660','1162849674','1162849675']
    # 삼문 앞 잔디 둔덕과 사당 마당: 길가의 낮은 돌 줄, 삼문 계단, 마당 돌길
    zg=-6.1; ho=np.array([-118.,60.]); rh=lambda q:[[round(float(p[0]-ho[0]),2),round(float(p[1]-ho[1]),2),*[round(float(v),2) for v in p[2:]]] for p in q]
    kl=[(-139.4,84.6),(-140.9,77.),(-142.2,70.6),tuple(sg(-4.6,5.35)),tuple(sg(-2.95,5.75))]; kr=[tuple(sg(2.95,5.75)),tuple(sg(5.2,5.35)),tuple(sg(9.,5.1)),tuple(sg(13.,5.)),tuple(sg(17.,5.)),tuple(sg(20.6,5.2)),(-151.2,39.4)]
    bank=Polygon([(-133.0,84.6),*kl,*kr,(-148,36.6),(-144.6,43.2),(-136,57),(-137,66)]).buffer(0).union(Polygon(wl).buffer(.1)).union(Polygon([(-150.2,38.6),(-148.4,36.2),(-126,32.),(-123,39.9),(-144.2,43.8)])).buffer(.05).buffer(-.05); full=bank; notch=lambda e,v:Polygon([sg(-e,4.32),sg(e,4.32),sg(e,v),sg(-e,v)]); bank=bank.difference(notch(2.7,7.)); bl=bank.exterior; nb=int(bl.length/1.6); br=[bl.interpolate(bl.length*i/nb).coords[0] for i in range(nb)]; br=br if Polygon(br).exterior.is_ccw else br[::-1]
    bx0,by0,bx1,by1=bank.bounds; bu,bv=np.arange(bx0-6,bx1+10,4.),np.arange(by0-6,by1+10,4.); lp=[sg(-2.75,.9),sg(2.75,.9),sg(2.75,4.35),sg(-2.75,4.35)]; lp=lp if Polygon(lp).exterior.is_ccw else lp[::-1]; a0,a1=sg(0,-1.5),frame([-95.4,51.2],168)(0,5.2); walk=lambda p,w:[tuple(v) for v in Way([[*a,0.] for a in p],w/2).band(0,Way([[*a,0.] for a in p],w/2).long,-w/2,w/2,2.)]
    yard_=dict(turf='lawn',ring=rh([[x,y,zg2(x,y)] for x,y in br]),field=dict(x=round(float(bu[0]-ho[0]),2),y=round(float(bv[0]-ho[1]),2),step=4.,z=[[int(round(100*zg2(a,b))) for b in bv] for a in bu]),pads=[dict(ring=rh(lp),plane=[zg,0.,0.],soft=2.4)],
      floors=[dict(ring=rh(walk([(-121.6,78.4),(-124.6,60),(-127,42.6)],1.1)),mat='oldgranite',tile=[.9,.62],turn=80.),dict(ring=rh(walk([a0,((a0[0]+a1[0])/2,(a0[1]+a1[1])/2),a1],2.2)),mat='oldgranite',tile=[1.1,.62],turn=-15.)],kerbs=[dict(line=rh(kl),kind='rough',rise=.16,fade=[0],**{'in':[-18.,5.]}),dict(line=rh(kr),kind='rough',rise=.16,fade=[-1],**{'in':[-18.,0.]})])
    sett=Polygon([(-166.4,125.5),(-161,126.2),(-155.5,122.9),(-136.7,97.2),(-133.4,92.8),(-140,66),(-150,38.4),(-155.2,37.6),(-160.8,44.8),(-177.1,60.1)]).difference(full.buffer(.12).union(notch(2.74,5.7))); sett=max(getattr(sett,'geoms',[sett]),key=lambda g:g.area).simplify(.06); print('sett',round(sett.area))
    pz=Polygon([[-120,-150],[-103.4,-150],[-103,-176],[-93,-189],[-69,-200.4],[-46,-190],[-40,-206],[-70,-214],[-100,-206],[-118,-184]]); po=np.array([-90.,-186.]); pr=[pz.exterior.interpolate(v,normalized=True).coords[0] for v in np.linspace(0,1,90)[:-1]]; pr=pr if Polygon(pr).exterior.is_ccw else pr[::-1]; ro=lambda q:[[round(float(p[0]-po[0]),2),round(float(p[1]-po[1]),2)] for p in q]
    plaza=dict(ring=[[*a,-9.94] for a in ro(pr)],field=dict(x=-40.,y=-40.,step=20.,z=[[-994]*6 for _ in range(6)]),floors=[dict(ring=ro(pr),mat='greybrick',tile=[.20,.10],turn=20.,wide=True)],cell=5.)
    D_=dict(name='무령왕릉과 왕릉원',walling='rubble',wall=1.9,origin=dict(lat=36.462111,lon=127.11364),precinct=[],style='sa',soil=False,face=-90,only=['named'],skip=[W+n for n in [*PW,'1162849655']]+[W+'558646581'],halls=t.H,extra=t.X,
     zones=[[[-104,-52],[-54,-96],[-40,-140],[20,-140],[40,-92],[104,-78],[172,-40],[166,-10],[120,-10],[104,60],[170,160],[164,236],[100,250],[20,230],[-40,150],[-150,95],[-154,30],[-104,20]],[[-178,-52],[-146,-52],[-140,-84],[-174,-84]],[[-126,-144],[-34,-130],[-20,-190],[-40,-224],[-92,-224],[-126,-198]]],pins=pins,walls=[],
     woods=WD,lawn=[[[-215,-20],[-150,-30],[-100,-10],[-86,30],[-100,100],[-128,130],[-215,130]],[[-141,65],[-133.6,82],[-118.4,77.6],[-119,71.6],[-99,64.6],[-105.6,42],[-144,43.6]],[[round(float(v),1) for v in p[:2]] for p in Polygon(out.buffer(2)).exterior.coords[:-1]],[[-60,60],[-20,110],[0,112],[-4,80],[-20,40],[-40,16]],[[64,84],[90,84],[100,60],[112,36],[118,10],[112,-14],[96,-40],[70,-36],[46,-22],[60,-8],[64,10],[66,43],[67,54],[60,72]]],
     trees=tr,works=[dict(id='mr-hist',name='웅진백제역사관',make='brick_bow',at=[-80,-175],turn=-90,z=-10.,args=dict(line=[[x+80,y+175] for x,y in bow],back=[[x+80,y+175] for x,y in bk],h=4.6,door=[1.2,4.4],dome=[-1.,3.,10.2,4.4],sign='웅진백제역사관',sign_at=13.),**C),dict(id='mr-stair',name='',make='stairs',at=[-106.4,-138.2],turn=-90,z=-5.4,args=dict(w=4.6,h=4.55,run=11.8),**C),dict(id='mr-doors',name='',make='whorldoors',at=sg(*G0),turn=F,z=round(z(*sg(*G0))+.38,2),args=dict(bays=[[-2.375,1.95,2.32,.56,1.42,2.8],[0,2.2,3.05,.82,1.85,3.8],[2.375,1.95,2.32,.56,1.42,2.8]]),**C),dict(id='mr-wall',name='',make='studwall',at=[-118,60],turn=-90,z=0,args=dict(line=rh([[x,y,zg2(x,y)] for a,b in zip(wl[:-1],wl[1:]) for k in range(max(1,int(np.hypot(b[0]-a[0],b[1]-a[1])/4))) for x,y in [np.array(a)+(np.array(b)-a)*k/max(1,int(np.hypot(b[0]-a[0],b[1]-a[1])/4))]]+[[*wl[-1],zg2(*wl[-1])]])),**C),
      dict(id='mr-in',name='송산리 고분군 전시관',make='cut_entry',at=list(e1[:2]),turn=e1[2],z=z1,args=dict(w=4.2,h=3.5,l=9.8,wall='oldgranite'),**C),dict(id='mr-out',name='',make='cut_entry',at=list(e2[:2]),turn=e2[2],z=z2,args=dict(w=3.4,h=3.2,l=8.1,arch=False,sign='송산리고분군모형전시관',wall='oldgranite'),**C),
      dict(id='mr-board',name='',make='sungdeok',at=hg(0,3.62),turn=168,z=round(z(-95.4,51.2)+4.62,2),args={},**C),
      dict(id='mr-pines',name='',make='umbrellapines',at=list(c0),turn=-90,z=0,args=dict(at=[[round(x-c0[0],2),round(y-c0[1],2),zg2(x,y),30*i,k] for i,(x,y,k) in enumerate(low)]),**C),
      dict(id='mr-signs',name='',make='rust_boards',at=[88,81.6],turn=150,z=round(cz(88,82),2),args=dict(at=[[0,0,1.35,2.75],[1.9,0,.56,2.05],[2.9,0,.56,2.05]]),**C),
      dict(id='mr-notes',name='',make='lecterns',at=[60,90],turn=-90,z=0,args=dict(at=[[round(x-60,2),round(y-90,2),zt(x,y),a] for x,y,a in((64.6,93.4,-14),(79.4,91.7,4))]),**C),dict(id='mr-marks',name='',make='wedges',at=[60,90],turn=-90,z=0,args=dict(at=[[round(x-60,2),round(y-90,2),zt(x,y),a] for x,y,a in((71.6,93.6,0),(87.2,104.6,78))]),**C),
      dict(id='mr-bank',name='',make='grounds',at=[-118,60],turn=-90,z=0,args=yard_,**C),dict(id='mr-steps',name='',make='low_steps',at=sg(0,4.3),turn=F,z=zg,args=dict(w=4.8,h=.83,run=1.45,land=3.3),**C),dict(id='mr-tablet',name='',make='tablet',at=list(c0),turn=-90,z=0,args=dict(at=[[round(x-c0[0],2),round(y-c0[1],2),zg2(x,y),F+96,.62,1.75] for x,y in[sg(3.25,4.6)]],plates=[[round(x-c0[0],2),round(y-c0[1],2),zg2(x,y),F+90,.95,.6] for x,y in[sg(6.1,3.7)]]),**C),
      dict(id='mr-plaza',name='',make='grounds',at=[-90,-186],turn=-90,z=0,args=plaza,**C),
      dict(id='mr-tombs',name='무령왕릉과 왕릉원',make='grounds',at=[60,90],turn=-90,z=0,args=land_,**C)])
    save('무령왕릉과 왕릉원','muryeong',D_); hv=json.loads(os.environ.get('MRVIEW','null')) or [30.5,73.4,61.5,112]; site(S_,main='mr-tombs',view=[hv[0],hv[1],round(zt(hv[0],hv[1])+1.75,2),hv[2],hv[3],round(zt(hv[0],hv[1])+(hv[4] if len(hv)>4 else 5.),2)],pine=1.,hill=True,infill=True,mown=True,beds=[dict(ring=[[round(x,2),round(y,2)] for x,y in sett.exterior.coords[:-1]],mat='turfsett',sharp=1)],clear=[[70,122,26],[72,158,16],[74,184,14],[132,186,24],[104,190,16],[14,10,34],[70,88,16]],low=True)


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
    ke=lambda *P:[[*A(*q),0.] for q in P]; ko=[-80.,-50.]; rel_=lambda l:[[round(a-ko[0],2),round(b-ko[1],2),v] for a,b,v in l]; W_('kerb','','kerbs',ko,-90,LV,lines=[rel_(ke(*q)) for q in(((-11.4,253),(-11.4,84.35),(-64,84.35)),((11.9,253),(11.9,84.35),(64,84.35)))],w=.75,h=.08,unit=1.5)
    W_('flags','태극기 한마당','flag_field',A(-30.5,185),TH,LV)
    for i,(p,q) in enumerate((((-52,-206),(-25,-172)),((123,7),(153,42)))): p,q=np.array(p,float),np.array(q,float); c=(p+q)/2; W_(f'bridge{i}','','taegeuk_bridge',c,round(float(np.degrees(np.arctan2(*(q-p)[::-1]))),1),-1.4,l=round(float(np.hypot(*(q-p)))+3,1))
    W_('sail0','','sails',(159.5,-127.5),50.5,at=[[0,-6.6],[0,6.6]]); W_('sail1','','sails',(112.5,-184),50.5,at=[[0,-6.6],[0,6.6]])
    W_('gate','','long_gate',(375,-348),TH,z(375,-348))
    W_('plane','','transport',(45,85),-129.5); W_('wing','','museum_office',(29,121),TH,w=50.,d=20.,h=4.4,floors=2,door=-8.,plant=3)
    for k,w,dp,fl,t in(('369700592',35.,22.,2,50.5),('369700593',15.,15.,1,50.5),('369700594',21.,12.,1,50.5),('369700598',29.,12.,1,50.5),('369700599',24.,13.,1,50.5),('369700596',34.,22.,2,50.5),('369700621',10.,9.,1,140.5)): c=Polygon(bd[k]).centroid; W_('s'+k[-3:],'','museum_office',(c.x,c.y),t,w=w,d=dp,h=3.7,floors=fl)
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
    site(S_,main='gyeore-hall',view=[*A(-62,205),40.,*A(0,4),15.],dist=250,infill=False,hill=True,pine=.35,beds=beds,trails=trails,mown=True)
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
def expo():
    from shapely.geometry import Polygon,Point,LineString
    from shapely.ops import unary_union
    import land,expo as expo_
    S_='tour-125994'; LA,LO=36.3766,127.3872; C=np.array([76.7,4.2]); G=-1.5
    d=json.load(open(f'../../public/dioramas/tours/{S_}.json')); R_=lambda q:np.array(q,float).reshape(-1,2)*[1,-1]; bd={b['osm']:R_(b['ring'])[:-1] for b in d['buildings']}; rr=lambda q:[[round(float(a),1) for a in v] for v in q]
    dem=land.Relief(LA,LO,450,hill=True); ax=np.arange(-450,451,12.); m=len(ax); Z=np.array([[float(dem.at(x,y)) for y in ax] for x in ax]); F=np.zeros((m,m),bool); In=np.zeros((m,m),bool)
    # 시가지는 고른 땅이고 북쪽 산자락과 남쪽 하천 둔치에서만 높이가 달라진다
    flat_=Polygon([(-450,-262),(450,-262),(450,185),(330,190),(200,205),(95,150),(60,128),(-10,196),(-90,214),(-450,214)])
    for i,x in enumerate(ax):
        for j,y in enumerate(ax):
            r=np.hypot(x-C[0],y-C[1]); q=Point(x,y); In[i,j]=y>-275 and (flat_.buffer(26).contains(q))
            if r<44: Z[i,j]=G-2.05; F[i,j]=True
            elif flat_.contains(q): Z[i,j]=G; F[i,j]=True
    fr=In&~F
    for _ in range(3000): Z[1:-1,1:-1]=np.where(fr[1:-1,1:-1],(Z[:-2,1:-1]+Z[2:,1:-1]+Z[1:-1,:-2]+Z[1:-1,2:])/4,Z[1:-1,1:-1])
    pins=[[float(ax[i]),float(ax[j]),round(float(Z[i,j]),2)] for i in range(m) for j in range(m) if In[i,j] or F[i,j]]
    low=ax<-347; Zr=round(float(np.median(Z[:,low])),2); print('river',Zr,Z[:,low].min(),Z[:,low].max()); pins+=[[float(x),float(y),Zr] for x in ax for y in ax[low]]   # 강물은 한 높이로 고른다
    works=[]; W_=lambda id,name,make,at_,zz=G,turn=-90,far={},**a:works.append(dict(far,id='ex-'+id,name=name,make=make,at=[round(float(v),2) for v in at_],turn=turn,z=zz,args=a,clear=False))
    W_('court','','round_court',C,G-1.25)
    W_('esports','대전이스포츠경기장','glass_ridge_hall',(3.4,7.))
    W_('memorial','대전엑스포기념관','expo_memorial',(140,3)); W_('sail','','glass_sail',(140,3)); W_('wave','통일관','wave_hall',(140,3))
    W_('stripes','물빛광장','stripe_plaza',(75,0)); W_('shade0','','shade_row',(51.5,-165.),lamps=-1); W_('shade1','','shade_row',(95.7,-165.)); W_('kumdori','꿈돌이','kumdori',(75,-111.))
    W_('dcc2','대전컨벤션센터 제2전시장','convention_hall',(195.5,-149.2)); W_('energy','한국에너지공단 대전충남지역본부','energy_drum',(-7.3,-182.8)); W_('annex','','folded_annex',(13.,-150.))
    LOT=[(a,b,y) for y in(-74.5,-92.3,-109.5,-126.3) for a,b in((-113.8,-84.2),(-76.3,-63.4))]+[(-113.8,-63.4,y) for y in(-144.5,-162.4,-180.3)]; mv=lambda c,Q:[[round(a-c[0],1),round(b-c[0],1),round(y-c[1],1)] for a,b,y in Q]
    W_('sunw','','sun_canopies',(-88.,-128.),rows=mv((-88,-128),LOT)); W_('sune','','sun_canopies',(202.,48.),rows=mv((202,48),[(188.,224.8,71.8),(188.,208.4,53.9),(188.,208.4,40.7),(188.,208.4,28.1)]))
    W_('bridge','엑스포다리','expo_bridge',(75.5,-442.),G+.2,far=dict(beyond=20),water=-11.8)
    W='way/'; gone=[W+'28889891',W+'367584485',W+'447332911',W+'469022520',W+'923327003',W+'923327004',W+'1190791842',W+'1190791843',W+'1190791844',W+'1232664187',W+'1232664185']
    core=Polygon([(-52,100),(110,100),(172,64),(172,-60),(130,-62),(130,-232),(-62,-232),(-62,-60),(-52,-60)]); paths=[p for p in d['paths'] if p['kind'] in('footway','steps','path','pedestrian','cycleway') and LineString(R_(p['line'])).intersects(core)]
    # 나무
    rng=np.random.default_rng(1993); tr=[]; at=lambda a,r:C+r*np.array([np.cos(np.radians(a)),np.sin(np.radians(a))])
    no=unary_union([Point(*C).buffer(52.5),Polygon([(-18,-76),(25,-76),(25,91),(-18,91)]).buffer(2),Polygon([(118,-46),(168,-46),(172,56),(118,56)]).buffer(1.5),Polygon([(58,-222),(92,-222),(92,-56),(58,-56)])]+[Polygon(bd[k]).buffer(3) for k in gone[2:3]+gone[4:6]])
    def grove(n,poly,k0,k1,gap=5.,kind='broadleaved'):
        P_=Polygon(poly).difference(no); x0,y0,x1,y1=P_.bounds
        for _ in range(n*60):
            if n<=0: break
            x,y=rng.uniform(x0,x1),rng.uniform(y0,y1)
            if P_.contains(Point(x,y)) and all(np.hypot(x-a,y-b)>gap for a,b,*_ in tr): tr.append([round(x,1),round(y,1),kind,round(float(rng.uniform(k0,k1)),2)]); n-=1
    for a0,a1,r0,r1,n in((118,152,53,70,13),(32,66,53,72,14),(-58,-30,53,66,9),(-148,-120,53,68,10)):
        grove(n,[at(a,r0) for a in np.linspace(a0,a1,6)]+[at(a,r1) for a in np.linspace(a1,a0,6)],.72,.95,3.6,'needleleaved')
    q=lambda x0,x1,y0,y1:[(x0,y0),(x1,y0),(x1,y1),(x0,y1)]
    grove(24,q(34,68,71,110),.85,1.05,5.2); grove(24,q(80,113,71,110),.85,1.05,5.2); grove(8,q(98,118,-98,-58),.9,1.15,6.); grove(13,q(-34,-21,18,86),.75,.98,5.); grove(3,q(-36,-22,-14,14),.5,.62,7.); grove(12,q(-40,30,-150,-112),.9,1.2,7.); grove(12,q(20,42,-226,-184),1.,1.25,6.5); grove(8,q(-45,8,-238,-231),.7,.9,6.)
    for x in(44.,48.,100.5,104.5): tr+=[[x,float(y),'broadleaved',round(float(rng.uniform(.42,.56)),2)] for y in np.arange(-116,-226,-7.5)]
    tr+=[[float(x),-232.+3*(i%2),'broadleaved',.5] for i,x in enumerate(np.arange(44,108,8))]; tr+=[[float(x),y,'broadleaved',.5] for x in(46.,) for y in(-62.,-70.,-79.,-88.,-97.)]
    D_=dict(name='엑스포과학공원',origin=dict(lat=LA,lon=LO),precinct=[],style='sa',soil=False,face=-90,only=['named'],skip=gone+[p['osm'] for p in paths],halls={},extra=[],zones=[rr(core.exterior.coords[:-1])],pins=pins,lawn=[],slab=[],woods=[],trees=tr,works=works)
    D_.update(facade={'relation/12504838':['office',.35],'way/447348953':['office',.7],'way/592716682':['office',.5],'way/938724628':['shop',.6]},hedges=[dict(line=[[57.6,-61.],[57.6,-105.]],w=1.3,h=.7),dict(line=[[43.,-61.],[43.,-105.]],w=1.6,h=.8)],
        channels=[dict(ring=[[60.05,b+.02],[84.95,b+.02],[84.95,t-.02],[60.05,t-.02]],depth=round(l-.17-(G+.17),3)) for (t,b),l in zip(expo_.BAYS,(-3.349,-2.927,-2.735,-2.807,-2.287,-2.602,-3.591,-4.466))]); save('엑스포과학공원','expo',D_)
    Bd=lambda q,m:dict(ring=rr(q),mat=m,sharp=1); beds=[Bd(q(-22,28,-92,96),'greypaver'),Bd(q(28,121,-56,72),'redpave'),Bd(q(121,172,-52,60),'greypaver'),Bd(q(38,112,-232,-56.2),'greypaver'),Bd(q(-48,37.8,-112,-92.2),'concrete'),Bd(q(-28,36.5,-107.5,-100.),'cap'),Bd(q(-4,37.8,-232,-168),'redpave')]; beds[-2]['up']=.22
    site(S_,main='hanbit-tower',view=[62.,-126.,2.4,76.7,4.2,36.],infill=False,hill=True,beds=beds,mown=True)
def jangtae():
    from shapely.geometry import Polygon,Point,LineString
    from shapely.ops import unary_union
    from scipy.ndimage import gaussian_filter1d
    import land
    S_='tour-129438'; LA,LO=36.218172,127.340144; d=json.load(open(f'../../public/dioramas/tours/{S_}.json')); R_=lambda q:np.array(q,float).reshape(-1,2)*[1,-1]; rr=lambda q:[[round(float(a),1) for a in v] for v in q]; W='way/'; way={p['osm']:R_(p['line']) for p in d['paths']}; bd={b['osm']:R_(b['ring'])[:-1] for b in d['buildings']}; pond=next(R_(a['ring']) for a in d['areas'] if a['osm']==W+'1453235508')
    dem=land.Relief(LA,LO,450,hill=True); h0=lambda x,y:float(dem.at(x,y)); ax=np.arange(-450,451,12.); m=len(ax); Z=np.array([[h0(x,y) for y in ax] for x in ax]); D0=Z.copy(); F=np.zeros((m,m),bool)
    TW=np.array([-254.5,-38.5]); PY=np.array([-150.8,-33.]); NE=np.array([-161.,72.]); SE=np.array([-147.5,-66.]); GT=-9.4; PG=-8.3; HALL=(-87.,-19.4)
    walk=[(-63,-14),(-72,-20.5),(-84,-27),(-98,-30),(-120,-31.),(-140,-29.),(-150,-27.6),(-160,-28.),(-179,-31),(-208,-31),(-226,-30),(-240,-28),(-250,-26.4),(-260,-27.4),(-267,-32),(-271,-40),(-279,-65),(-301,-109)]
    # 길과 숲 바닥, 못 둑, 운동장은 고른 땅이고 산비탈은 그 가장자리에서 시작한다
    def lay(line,half,z=None,s=3.):
        q=np.asarray(line,float); L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(q,axis=0),axis=1))]; u=np.arange(0,L[-1],6.); P_=np.c_[np.interp(u,L,q[:,0]),np.interp(u,L,q[:,1])]; zz=gaussian_filter1d([h0(*p) for p in P_],s) if z is None else np.interp(u,L,z)
        for i,x in enumerate(ax):
            for j,y in enumerate(ax):
                k=np.hypot(*(P_-[x,y]).T); a=k.argmin()
                if k[a]<half and not F[i,j]: Z[i,j]=zz[a]; F[i,j]=True
    def flat(q,z):
        P_=Polygon(q)
        for i,x in enumerate(ax):
            for j,y in enumerate(ax):
                if P_.contains(Point(x,y)): Z[i,j]=z; F[i,j]=True
    for x,y,z in((-150,-66,13.2),(-138,-66,8.),(-162,-66,8.5),(-150,-78,16.5),(-138,-54,1.8),(-150,-54,1.2),(-162,78,21.4),(-162,66,20.4),(-150,78,19.),(-174,78,27.)): i,j=int((x+450)//12),int((y+450)//12); Z[i,j]=z; F[i,j]=True
    flat(Polygon(pond).buffer(7),-11.6); flat([(-268,-52),(-240,-50),(-240,-24),(-268,-24)],GT); lay(way[W+'792904090'],8.)
    floor=[(-246,-15),(-200,-13),(-165,-9),(-120,-6),(-80,-2),(-70,-12),(-76,-34),(-100,-41),(-160,-45),(-246,-46)]; FL=Polygon(floor)
    for i,x in enumerate(ax):
        for j,y in enumerate(ax):
            if FL.contains(Point(x,y)) and not F[i,j]: Z[i,j]=float(np.interp(x,[-246,-200,-151,-110,-80],[GT,-8.9,PG,-8.2,-9.6])); F[i,j]=True
    flat([(-96,152),(-52,164),(-44,112),(-86,100)],-19.6); RH=17.4; flat(Polygon(bd[W+'1453235507']).union(Polygon([(100,-268),(100,-240),(120,-206),(132,-208)])).buffer(9),RH)
    near=__import__('scipy.ndimage').ndimage.distance_transform_edt(~F)*12<32; fr=near&~F; fr[[0,-1]]=False; fr[:,[0,-1]]=False
    for _ in range(3000): Z[1:-1,1:-1]=np.where(fr[1:-1,1:-1],(Z[:-2,1:-1]+Z[2:,1:-1]+Z[1:-1,:-2]+Z[1:-1,2:])/4,Z[1:-1,1:-1])
    # 물길을 파낸 칸은 네 귀퉁이를 한 평면에 놓는다. 그래야 잘라 낸 땅과 그 위에 깐 바닥의 높이가 같다
    c_=np.array([1.,-61.]); a_=np.radians(122); e_=np.array([np.cos(a_),np.sin(a_)]); k_=np.array([-e_[1],e_[0]]); cut=unary_union([Polygon(pond).buffer(1),Polygon([c_+e_*p+k_*q for p,q in((14.5,-3.7),(14.5,3.7),(-14.5,3.7),(-14.5,-3.7))]).buffer(1)]); Cc=[(i,j) for i in range(m-1) for j in range(m-1) if cut.intersects(Polygon([(ax[i],ax[j]),(ax[i+1],ax[j]),(ax[i+1],ax[j+1]),(ax[i],ax[j+1])]))]; Nn=sorted({(i+p,j+q) for i,j in Cc for p in(0,1) for q in(0,1)}); ix={k:n for n,k in enumerate(Nn)}; A_=np.zeros((len(Cc),len(Nn)))
    for r_,(i,j) in enumerate(Cc): A_[r_,ix[i,j]]=A_[r_,ix[i+1,j+1]]=1; A_[r_,ix[i+1,j]]=A_[r_,ix[i,j+1]]=-1
    z_=np.array([Z[k] for k in Nn]); w_=np.array([.02 if Polygon(pond).buffer(3).contains(Point(ax[k[0]],ax[k[1]])) else 1. for k in Nn]); dz=w_*(np.linalg.pinv(A_*w_)@-(A_@z_)) ; print('levelled',len(Cc),'cells, most',round(float(abs(dz).max()),2))
    for k,v in zip(Nn,z_+dz): Z[k]=v; near[k]=True
    pins=[[float(ax[i]),float(ax[j]),round(float(Z[i,j]),3)] for i in range(m) for j in range(m) if near[i,j]]
    dr=land.Relief(LA,LO,450,hill=True); dr.settle(pins=[tuple(p) for p in pins]); g=lambda x,y:float(dr.at(x,y))
    works=[]; W_=lambda id,name,make,at_,z,turn=-90,far={},**a:works.append(dict(far,id='jt-'+id,name=name,make=make,at=[round(float(v),2) for v in at_],turn=turn,z=round(float(z),2),args=a,clear=False))
    rl=lambda q:[[round(float(a),2) for a in v] for v in q]
    # 스카이타워와 출렁다리
    LOW=12.3; W_('tower','스카이타워','sky_tower',TW,GT+.05,low=LOW)
    W_('bridge','장태산 출렁다리','sky_span',PY,PG,far=dict(r=70),n_end=rl([(*(NE-PY),21.7-PG)])[0],s_end=rl([(*(SE-PY),13.9-PG)])[0],deck=round(13.4-PG,2))
    # 숲체험스카이웨이
    from skyforest import curl
    head=[(-139.5,-62.5),(-135.6,-59),(-135,-53.6),(-139,-50.6),(-152,-52),(-164,-52.4),(-171.5,-51),(-174,-43),(-174,-28),(-177,-20.6),(-187,-19.8),(-192,-26),(-192.6,-43),(-196.5,-50),(-207,-50.4),(-211.6,-44),(-212,-27),(-216,-20.8),(-227,-20.2),(-236,-28.4),(-247.,-35.6)]
    q=curl(head,3); l=np.r_[0,np.cumsum(np.linalg.norm(np.diff(q,axis=0),axis=1))]; print('skyway',round(l[-1],1)); O_=np.array([-190.,-36.]); G0=-9.2; hz=np.interp(l,[0,14,l[-1]],[g(*q[0])+.12,5.0,GT+.05+LOW]); print('head',round(g(*q[0]),2)); PW=LineString(walk)
    def feet(q,l,hz):
        out=[]; last=-9.
        for u in np.arange(6.,l[-1]-3,1.):
            p=np.array([np.interp(u,l,q[:,i]) for i in(0,1)])
            if u-last>=8.4 and PW.distance(Point(*p))>2.6 and np.hypot(*(p-PY))>4.5: out.append([round(float(u),1),round(g(*p)-G0,2)]); last=u
        return out
    st=curl([(-135.4,-54.4),(-136.2,-44),(-136.8,-34),(-137.2,-26.5)],1); sl=np.r_[0,np.cumsum(np.linalg.norm(np.diff(st,axis=0),axis=1))]
    W_('skyway','숲체험스카이웨이','sky_walk',O_,G0,far=dict(r=52),path=rl(np.c_[q-O_,hz-G0]),feet=feet(q,l,hz),gate=17.,stub=[[rl(np.c_[st-O_,np.full(len(st),5.0-G0)]),feet(st,sl,None)]])
    # 못과 데크
    wz=-11.86; P0=np.array([-50.,2.]); rel_=lambda Q:rl(np.asarray(Q,float)-P0)
    W_('pond','생태연못','pond_deck',P0,wz,path=rel_([(-58.5,31),(-53.5,24.5),(-50,17),(-44.5,11.5),(-34,8)]),plaza=[round(-49.2-P0[0],2),round(16.2-P0[1],2),2.6],water=0.,high=.72,pads=[[*(np.array(c)-P0).round(1).tolist(),r_,n] for c,r_,n in(((-55,12),7,560),((-41,20),6,520),((-48,-2),10,1150),((-41,-12),6,620))],jets=[[*(np.array(c)-P0).round(1).tolist(),.55] for c in((-57,20),(-54.5,16.5),(-52,12.6),(-48.8,9.6),(-45,7.6),(-41,6.2))]+[[4.5,-8.,3.4]])
    dk=[(-58.5,31),(-53.5,24.5),(-50,17),(-44.5,11.5),(-34,8)]; W_('margin','','pond_margin',P0,wz,far=dict(keep=4),ring=rel_(pond[:-1]),deck=[rel_(dk),1.5],marsh=[rel_(q_) for q_ in ([(-64.5,24.5),(-57,25),(-53,20.5),(-56,15),(-62,12)],[(-52,25.5),(-34.6,27),(-34,12),(-38.5,13),(-43,15),(-47.5,20)],[(-38,-25),(-35.4,-10),(-37.4,-9),(-41.5,-20)],[(-36.8,-6),(-35,-6),(-34,6),(-36.4,6)])],shrubs=[rel_(q_) for q_ in ([(-64,1),(-60.3,-5),(-54,-13.5),(-45,-21.5),(-47,-24.5),(-58,-16),(-64,-7),(-66.5,1)],[(-68,13),(-64.5,14),(-66,24),(-69,24)],[(-33.3,-20),(-29.5,-20),(-29,5),(-32.6,5)],[(-52,28),(-35,29.4),(-35,32.5),(-52,31.5)])],stones=[rel_(q_) for q_ in ([(-63,1),(-58,3),(-60,12),(-65,20),(-66,12)],[(-54,-14),(-50,-10),(-58,0),(-62,-2)])],open_=[[round(a-P0[0],1),round(b-P0[1],1),r_] for a,b,r_ in((-59.5,32.5,2.2),(-32,7.4,2.4),(-49.2,16.2,2.8))])
    W_('hall','','white_hall',HALL,-9.2,turn=-76.); W_('kiosk','','snack_bar',(-97,66),g(-97,66)+.1,turn=-20.)
    rh=bd[W+'1453235507']; cc=np.array([129.,-262.]); f=[(128.4,-224.8),(118.9,-262.),(127.8,-292.8),(137.6,-290.6),(134.,-266.),(138.6,-228.)]; W_('lodge','산림문화휴양관','rest_house',cc,RH+.1,far=dict(r=36),ring=rl(np.array(f)-cc))
    # 숲길의 쉼터
    rng=np.random.default_rng(129); tb=[]; lp=[]
    for x in np.arange(-234,-100,6.):
        y=float(np.interp(-x,[-p[0] for p in walk[:14]],[p[1] for p in walk[:14]])); 
        for s in(-1,1):
            if rng.random()<.82: a,b=x+rng.uniform(-2,2),y+s*rng.uniform(5.,9.); (np.hypot(a-PY[0],b-PY[1])>6) and tb.append([round(a+165,1),round(b+31,1),round(g(a,b)+9,2),round(float(rng.uniform(-20,20)),1)])
    for x in np.arange(-236,-95,22.): y=float(np.interp(-x,[-p[0] for p in walk[:14]],[p[1] for p in walk[:14]])); lp.append([round(x+165,1),round(y+2.4+31,1),round(g(x,y+2.4)+9,2)])
    wl=[[x+165,y+31,round(g(x,y)+9-.15,2)] for x,y in((-243,-46.4),(-225,-46.6),(-205,-46.8),(-185,-47),(-167,-47.4),(-158,-47.6))]
    W_('rest','','rest_places',(-165,-31),-9.,far=dict(r=60),tables=tb,lamps=lp,wall=wl,hut=[-60.,9.5,round(g(-225,-21.5)+9,2),180])
    # 물길 계단
    c=np.array([1.,-61.]); t_=np.radians(122); dn=np.array([np.cos(t_),np.sin(t_)]); lo,hi=g(*(c+dn*13)),g(*(c-dn*13)); print('stream',round(lo,2),round(hi,2)); dp=1.0; W_('weirs','','rock_weirs',c,lo-dp+.12,turn=122,fall=round(hi-lo,2),n=6,top=round(dp+.02,2)); nn=np.array([-dn[1],dn[0]])
    chan=[dict(ring=rr([c+dn*a+nn*b for a,b in((14.5,-3.7),(14.5,3.7),(-14.5,3.7),(-14.5,-3.7))]),depth=dp,top=round(lo-dp,2),dry=True),dict(ring=[[round(float(a),2) for a in v] for v in pond[:-1]],depth=.26,top=wz)]
    # 메타세쿼이아: 위성 사진에서 읽은 숲띠마다 줄을 맞춰 심는다
    line=lambda k,o:LineString(way[W+k]).buffer(o); no=unary_union([LineString(walk).buffer(2.5),LineString(q).buffer(2.1),LineString(st).buffer(2.),Point(*TW).buffer(10.6),Point(*PY).buffer(4.6),LineString([NE,SE]).buffer(3.6),line('792904090',4.6),line('37019177',2.6),line('37019175',2.8),line('37019176',2.5),line('112551434',2.5),Polygon(pond).buffer(2.4),Polygon(chan[0]['ring']).buffer(1.2),Point(*HALL).buffer(11),Point(-97,66).buffer(8),Polygon([(-104,-24),(-94,-26),(-94,-14),(-104,-12)]),LineString([(x-165,y-31) for x,y,_ in wl]).buffer(1.2),Point(-225,-21.5).buffer(3.6),Polygon(rh).buffer(7)]+[Point(a-165,b-31).buffer(1.5) for a,b,*_ in tb])
    s1=way[W+'37019177']; s1=s1[(s1[:,1]<-14)&(s1[:,1]>-250)&(s1[:,0]>-62)]; s2=way[W+'37019175']; s2=s2[(s2[:,1]<48)&(s2[:,1]>-190)]
    Zn=[('a',[(-280,-4),(-263,13),(-238,21),(-200,29),(-166,35),(-166,22),(-200,15),(-238,8),(-262,0)],14,.86),('b',[(-284,-40),(-276,-12),(-262,-3),(-238,4),(-200,11),(-168,17),(-168,6),(-200,0),(-238,-7),(-258,-16),(-266,-26),(-269,-44)],14,.84),
        ('c',[(-246,-15.5),(-200,-13),(-165,-9),(-120,-5.5),(-76,-1),(-70,-12),(-76,-20),(-98,-27),(-165,-27),(-246,-26)],4,.98),('d',[(-246,-33),(-160,-31),(-104,-33),(-88,-31),(-100,-42),(-160,-46),(-246,-45.5)],2,.98),
        ('e',[(-157,-3),(-151,13),(-138,21),(-122,25),(-122,14),(-136,9),(-146,0),(-148,-8)],38,.9),('f',[(-157,21),(-150,34),(-138,43),(-118,51),(-118,40),(-135,32)],30,.92),('g',[(-120,-3),(-120,36),(-92,44),(-70,38),(-68,5),(-76,0)],8,.96),('h',[(-100,45),(-100,55),(-40,74),(-20,88),(-12,72),(-40,48),(-70,42)],24,.95),
        ('i',[(-158,-49.5),(-126,-43),(-108,-43),(-118,-52),(-134,-64),(-158,-60)],14,.9),('j',LineString(s1).buffer(9.5,cap_style='flat'),None,.95),('k',LineString(s2).buffer(8.5,cap_style='flat'),None,.95),('l',[(-128,244),(-97,241),(-74,206),(-88,184),(-100,190),(-113,216)],-52,.88),('n',[(-282,-48),(-268,-52),(-276,-74),(-290,-72)],-60,.85)]
    T_=[]
    for name,poly,a,k in Zn:
        P_=(poly if hasattr(poly,'contains') else Polygon(poly)).difference(no); a=np.radians(-55 if a is None else a); e=np.array([np.cos(a),np.sin(a)]); n_=np.array([-e[1],e[0]]); b=np.array([P_.centroid.x,P_.centroid.y]); L=130 if name not in 'jk' else 190; got=[]
        for v in np.arange(-L,L,4.7):
            for u in np.arange(-L,L,4.0):
                p=b+e*(u+(int(round(v/4.7))%2)*2.)+n_*v+rng.normal(size=2)*.32
                if P_.contains(Point(*p)) and rng.random()>.05: got.append([*p,g(*p),k*rng.uniform(.88,1.08)*(.84 if p[0]<-226 else 1.)])
        T_.append((name,got))
    print({k:len(v) for k,v in T_},sum(len(v) for _,v in T_)); i=0
    for name,G_ in T_:
        G_=np.array(G_); n=max(1,int(round(np.ptp(G_[:,0])/40))) if name not in 'jk' else 6; key=G_[:,1] if name in 'jk' else G_[:,0]; o=np.argsort(key)
        for c_ in np.array_split(o,n):
            q_=G_[c_]; rng.shuffle(q_); a=q_[:,:2].mean(0); z=float(q_[:,2].min()); W_(f'wood{i}','메타세쿼이아 숲' if name in 'cd' else '','redwoods',a,z,far=dict(r=11),lift=.22 if name in 'cd' else .10 if name in 'gjk' else .0,at=rl(np.c_[q_[:,:2]-a,q_[:,2]-z,q_[:,3]]),seed=i%2,mark=name=='c' and i%3==0); i+=1
    # 그 밖의 나무
    tr=[]
    def grove(n,poly,k0,k1,gap=5.,kind='broadleaved'):
        P_=Polygon(poly).difference(no); x0,y0,x1,y1=P_.bounds
        for _ in range(n*60):
            if n<=0: break
            x,y=rng.uniform(x0,x1),rng.uniform(y0,y1)
            if P_.contains(Point(x,y)) and all(np.hypot(x-a,y-b)>gap for a,b,*_ in tr): tr.append([round(x,1),round(y,1),kind,round(float(rng.uniform(k0,k1)),2)]); n-=1
    tr.append([-268.,-36.5,'broadleaved',1.05]); grove(16,[(-240,-49),(-165,-50),(-168,-58),(-240,-56)],.6,.9); grove(8,[(-68,-26),(-46,-26),(-40,-34),(-60,-44)],.5,.8,4.); grove(9,[(-32,26),(-30,-20),(-22,-20),(-20,26)],.6,.9); grove(12,[(-104,90),(-98,90),(-98,170),(-106,172)],.5,.62,5.); grove(14,[(-50,100),(-36,100),(-52,165),(-62,165)],.7,1.,6.)
    # 산비탈의 섞인 숲: 첫 화면과 다리에서 보이는 비탈은 빈틈없이 심는다
    zp=[(-300,-60),(-294,0),(-268,26),(-205,42),(-172,52),(-172,84),(-150,84),(-128,72),(-114,100),(-120,180),(-152,262),(-126,268),(-88,250),(-58,200),(-34,150),(-12,100),(-10,50),(10,-15),(50,-85),(98,-160),(142,-205),(150,-300),(95,-300),(75,-215),(30,-150),(-30,-75),(-75,-50),(-116,-56),(-134,-74),(-160,-74),(-172,-56),(-215,-54),(-262,-60),(-285,-85)]
    lots=[]
    def slope(poly,gap,k0,k1,pine,inside=False):
        P_=Polygon(poly).difference(no if inside else unary_union([Polygon(zp).buffer(1.),line('792904090',4.),line('1453235504',1.5),line('1123583387',1.5),LineString([NE,SE]).buffer(4.),Polygon(rh).buffer(8),Point(-166,86).buffer(5)])); x0,y0,x1,y1=P_.bounds
        for y in np.arange(y0,y1,gap*.87):
            for x in np.arange(x0,x1,gap):
                a,b=x+rng.uniform(-.42,.42)*gap,y+rng.uniform(-.42,.42)*gap
                if P_.contains(Point(a,b)): lots.append([round(a,1),round(b,1),'needleleaved' if rng.random()<pine else 'broadleaved',round(float(rng.uniform(k0,k1)),2)])
    slope([(-330,-62),(-300,-120),(-250,-215),(-150,-240),(-40,-215),(20,-150),(-30,-70),(-80,-48),(-330,-20)],6.6,.95,1.45,.42); slope([(-300,30),(-300,95),(-215,62),(-172,56),(-172,40),(-205,40),(-268,24)],5.6,.55,.85,.55); slope([(-300,95),(-300,190),(-120,190),(-108,96),(-125,70),(-150,82),(-152,110),(-200,112),(-215,64)],7.,.9,1.35,.40)
    slope([(-212,42),(-212,84),(-168,84),(-168,42)],4.2,.30,.50,1.); slope([(-243,-48.6),(-162,-49.4),(-160,-60),(-170,-62),(-243,-59)],2.7,.20,.42,.15,True); slope([(-134,-46),(-112,-46),(-122,-58),(-134,-66)],3.,.22,.42,.15,True); slope(np.array(Polygon(pond).buffer(6.5).exterior.coords),2.9,.18,.36,.1,True); slope([(-28,22),(-21,22),(-12,-22),(8,-48),(-4,-58),(-32,-30)],5.,.45,.85,.3,True); slope([(-96,92),(-44,112),(-34,96),(-60,78),(-98,62)],5.5,.5,.9,.3,True); print('slope trees',len(lots)); tr+=lots
    zone=[(-300,-60),(-294,0),(-268,26),(-205,42),(-172,52),(-172,84),(-150,84),(-128,72),(-114,100),(-120,180),(-152,262),(-126,268),(-88,250),(-58,200),(-34,150),(-12,100),(-10,50),(10,-15),(50,-85),(98,-160),(142,-205),(150,-300),(95,-300),(75,-215),(30,-150),(-30,-75),(-75,-50),(-116,-56),(-134,-74),(-160,-74),(-172,-56),(-215,-54),(-262,-60),(-285,-85)]
    D_=dict(name='장태산자연휴양림',origin=dict(lat=LA,lon=LO),precinct=[],style='sa',soil=False,face=-90,only=['named'],skip=[W+'1453235507',W+'37019178',W+'1453235500',W+'1453235508'],halls={},extra=[],zones=[rr(zone)],pins=pins,lawn=[],slab=[],woods=[],trees=tr,works=works,channels=chan)
    D_.update(edge='earth',bank=.26,rubble=[rr([c+dn*a+nn*b for a,b in((17,-6),(17,6),(-17,6),(-17,-6))])],hedges=[dict(line=[[-146+3*i,-9.],[-141.+3*i,4.+1.6*i]],w=.7,h=.35) for i in range(6)]); save('장태산자연휴양림','jangtaesan',D_)
    B=lambda q,m,**k:dict(ring=rr(q),mat=m,**k); woodland=unary_union([(q_ if hasattr(q_,'contains') else Polygon(q_)).buffer(2.5) for n_,q_,*_ in Zn if n_ not in 'l']+[Polygon(floor)]).buffer(4.5).buffer(-4.).difference(unary_union([line('37019177',1.9),line('37019175',1.9),line('37019176',1.9),line('792904090',3.6),line('112551434',1.8),Polygon(pond).buffer(1.),Polygon(chan[0]['ring']).buffer(.3),Point(*HALL).buffer(4)])).simplify(.4)
    pieces=[q_ for q_ in getattr(woodland,'geoms',[woodland]) if q_.area>25]; print('needle floors',len(pieces),sum(len(q_.interiors) for q_ in pieces))
    nz=np.random.default_rng(77)
    def rag(q_,a1=.75,a2=.28,keep=None):   # an outline that wanders the way litter thins out into grass
        from scipy.ndimage import gaussian_filter1d
        c_=np.array(q_.exterior.coords); l_=np.r_[0,np.cumsum(np.linalg.norm(np.diff(c_,axis=0),axis=1))]; n=max(24,int(l_[-1]/.8)); u=np.linspace(0,l_[-1],n,endpoint=False); p=np.c_[np.interp(u,l_,c_[:,0]),np.interp(u,l_,c_[:,1])]; d_=np.roll(p,-1,0)-np.roll(p,1,0); d_/=np.linalg.norm(d_,axis=1)[:,None]+1e-9; w_=lambda s:(lambda e:e/e.std())(gaussian_filter1d(nz.normal(size=n),s,mode='wrap')); return Polygon(p+np.c_[-d_[:,1],d_[:,0]]*(a1*w_(3.2)+a2*w_(.9))[:,None]).buffer(0)
    paths_=unary_union([line('37019177',1.7),line('37019175',1.7),line('37019176',1.7),line('792904090',3.5),line('112551434',1.7)]); big=lambda q_:[p for p in getattr(q_,'geoms',[q_]) if p.geom_type=='Polygon' and p.area>12]
    litter=[p for q_ in pieces for p in big(rag(q_).difference(unary_union([paths_,Polygon(pond).buffer(.8),Polygon(chan[0]['ring']).buffer(.3),Point(*HALL).buffer(4)])))]; chips=big(rag(FL.buffer(-.6)).intersection(unary_union(litter).buffer(-.2)))
    sh=lambda q_:B(np.array(q_.exterior.coords)[:-1],'chipfloor',up=.05,sharp=1,cell=1.5)
    beds=[sh(q_) for q_ in litter]+[B(np.array(r_.exterior.coords)[:-1],'barkmulch',strewn=1) for q_ in litter for r_ in big(q_.buffer(1.7).difference(unary_union([paths_,Polygon(pond).buffer(.5),Polygon(chan[0]['ring']).buffer(.3),Point(*HALL).buffer(4)])).simplify(.25))]+[B(np.array(rag(Polygon([(-149,-11),(-143,3),(-137,8.5),(-123,13),(-122,-7),(-130,-11.5)]),.4,.15).exterior.coords)[:-1],'soil',up=.12,sharp=1),B([(-172,27.5),(-172,42),(-150,47),(-131,57),(-125,49),(-140,38),(-155,30)],'asphalt',sharp=1),B([(-262,16),(-205,31),(-172,36),(-172,42),(-206,37),(-240,28),(-264,18)],'asphalt',sharp=1),B([(-91,148),(-54,152),(-52,122),(-90,118)],'sand',sharp=1)]
    ex=[dict(rect=r_,kind='house',height=h_) for r_,h_ in(([-334,-150,11,8,10],3.6),([-296,-170,6,22,8],3.4),([-326,-238,12,9,60],4.),([-330,-300,9,12,-10],4.),([-360,-308,11,9,-35],4.2),([-66,125.5,22,3.4,8],3.1),([-76,166,8,5,10],3.),([-62,160,7,5,60],3.))]
    def shade():   # 나무가 덮은 비탈의 바닥: 위성 피복의 숲에서 길과 물, 풀밭, 이미 깐 자리를 뺀 곳
        import cv2, land
        cv=land.Cover(S_,LA,LO); g_=np.arange(-441.,442.,3.); X_,Y_=np.meshgrid(g_,g_,indexing='xy'); m=(np.clip(cv.at('tree',X_,Y_),0,1)>.55).astype(np.uint8); m=cv2.morphologyEx(m,cv2.MORPH_OPEN,np.ones((5,5),np.uint8)); cs,hi=cv2.findContours(m,cv2.RETR_CCOMP,cv2.CHAIN_APPROX_NONE); at=lambda c:c.reshape(-1,2)*3.-441.
        P_=unary_union([Polygon(at(c),[at(cs[j]) for j in range(len(cs)) if hi[0][j][3]==i and len(cs[j])>3]).buffer(0) for i,c in enumerate(cs) if hi[0][i][3]<0 and len(c)>8]).buffer(2.5).buffer(-2.).simplify(2.)
        W2=dict(service=2.4,residential=3.2,unclassified=3.4,tertiary=4.,secondary=5.,track=1.9); off=[LineString(R_(p['line'])).buffer(W2.get(p['kind'],1.5)) for p in d['paths'] if len(p['line'])>3]+[Polygon(v).buffer(1.5) for v in bd.values()]+[Polygon(R_(a['ring'])).buffer(1.) for a in d['areas'] if a['kind'] in('water','parking','plaza')]+[Point(x,y).buffer(r_) for x,y,r_ in((-190,72,42),(-160,92,26),(-215,45,26),(-240,40,30))]+[q_.buffer(-1.) for q_ in litter]+[Polygon(zone).buffer(7.),Polygon(pond).buffer(14.)]
        P_=P_.difference(unary_union(off)).simplify(.8); out=[]
        def solid(g):
            for v in getattr(g,'geoms',[g]):
                if v.geom_type!='Polygon' or v.area<60: continue
                hs=[Polygon(h) for h in v.interiors if Polygon(h).area>4]
                if not hs: out.append(Polygon(v.exterior)); continue
                x0,y0,x1,y1=v.bounds; x=hs[0].centroid.x; solid(v.intersection(Polygon([(x0-1,y0-1),(x,y0-1),(x,y1+1),(x0-1,y1+1)]))); solid(v.intersection(Polygon([(x,y0-1),(x1+1,y0-1),(x1+1,y1+1),(x,y1+1)])))
        solid(P_); print('shaded floor',len(out),round(sum(v.area for v in out)),sum(len(v.exterior.coords) for v in out)); return [B(np.array(v.exterior.coords)[:-1],'underwood',up=.10,sharp=1,cell=12.) for v in out]
    beds=shade()+beds
    site(S_,main='jt-bridge',view=[-177.,88.,44.,-206.,-36.,18.],infill=False,hill=True,beds=beds,reeds=[],tufts=[dict(line=rr(np.array(l_.coords)),n=1.7,off=.05,reach=1.5,size=.42,dry=.14) for q_ in litter for l_ in (lambda g:getattr(g,'geoms',[g]))(__import__('shapely').geometry.LineString(q_.simplify(.5).exterior.coords).difference(__import__('shapely').geometry.LineString(walk).buffer(3.2))) if l_.length>3]+[dict(line=rr(way[W+k]),n=1.5,off=1.6,reach=2.2,size=.40,dry=.12) for k in('37019177','37019175','37019176','112551434')],trails=[dict(line=rr(walk),w=3.,mat='concrete',up=.13)],extra=ex,pine=.40,trees=5900,rim=4800,even=True,skip=[],clear=[[-190,72,42],[-160,92,26],[-215,45,26],[-240,40,30]])
def manch():
    from scipy.ndimage import gaussian_filter1d
    import land
    S_='tour-2519536'; LA,LO=36.979704,128.33907; d=json.load(open(f'../../public/dioramas/tours/{S_}.json')); way={p['osm'][4:]:np.array(p['line'],float).reshape(-1,2)*[1,-1] for p in d['paths']}; dem=land.Relief(LA,LO,450,hill=True); h0=lambda x,y:float(dem.at(x,y)); rl=lambda q:[[round(float(v),2) for v in p] for p in q]; TW=np.array([44.6,81.7]); ZT=h0(*TW)
    works=[]; W_=lambda id,name,make,at_,z,turn=-90,far={},**a:works.append(dict(far,id='mc-'+id,name=name,make=make,at=[round(float(v),2) for v in at_],turn=turn,z=round(float(z),2),args=a,clear=False))
    def even(q,step): q=np.asarray(q,float); l=np.r_[0,np.cumsum(np.linalg.norm(np.diff(q,axis=0),axis=1))]; u=np.linspace(0,l[-1],max(2,int(round(l[-1]/step))+1)); return np.c_[np.interp(u,l,q[:,0]),np.interp(u,l,q[:,1])]
    near=lambda x,y:ZT if np.hypot(*(np.array([x,y])-TW))<17 else h0(x,y)
    # 데크길: 땅보다 조금 위로, 꺾인 곳도 계단 없이 고르게
    for i,k in enumerate(('1208474993','1208474994','1208475000')):
        q=way[k].copy()
        if i==0: q[np.hypot(*(q-[36,68]).T).argmin()]=[36,66]
        q=even(q,2.); g=np.array([near(*p) for p in q]); z=gaussian_filter1d(g,2.5,mode='nearest'); z=np.maximum(z,g)+.35; z=gaussian_filter1d(z,1.,mode='nearest'); a=q.mean(0); b=near(*a); W_(f'walk{i}','','timberwalk',a,b,far=dict(r=30),path=rl(np.c_[q-a,z-b]),feet=[round(float(v-b),2) for v in g],w=2.2)
    # 강: 30 m 지표 자료가 벼랑을 강 위까지 번지게 했다. 물과 잔도 아래를 강 높이로 내리고, 잔도는 지도 선 그대로 둔다
    from shapely.geometry import Polygon,LineString; from shapely.ops import unary_union
    RIV=-136.; q=even(way['902519789'],3.)[::-1]; q=q[np.abs(q).max(1)<440]; q=np.c_[gaussian_filter1d(q[:,0],1.6),gaussian_filter1d(q[:,1],1.6)]; q=even(q,3.)
    wet=[Polygon(land.ring(a['ring'])).buffer(0) for a in d['areas'] if a['kind']=='water']; main=unary_union([w.buffer(1.) for w in wet]); far_=LineString([(262,123),(277,141),(294,151),(352,188),(385,204),(450,214)]).buffer(16.); strip=LineString(q).buffer(13.).difference(LineString(q).buffer(60.,single_sided=True,cap_style=2).buffer(.01)) if False else LineString(q).buffer(15.).intersection(main.buffer(20.))
    side=Polygon(np.r_[q,[[-500,-470],[700,-470],[700,330]]]).buffer(0); low=unary_union([main,strip.intersection(side),far_]).buffer(.5).buffer(-.5); low=[g for g in getattr(low,'geoms',[low]) if g.area>200]; floors=[[np.round(np.array(g.simplify(.8).exterior.coords)[:-1],1).tolist(),RIV,3.] for g in low]
    for r_,z_,w_ in floors: dem.strand(np.array(r_),z=z_,reach=w_)
    z=-118.5+gaussian_filter1d(np.random.default_rng(4).normal(size=len(q)),9)*5; g=np.array([h0(*p) for p in q]); print('jando',len(q)*3,'m',z.min().round(1),z.max().round(1)); n=27; names={}
    for c,k in enumerate(range(0,len(q)-4,n)):
        p=q[k:k+n+1]; zz=z[k:k+n+1]; gg=g[k:k+n+1]; a=p.mean(0); b=h0(*a); L=(len(p)-1)*3.; W_(f'jando{c}','단양강 잔도' if c==7 else '','timberwalk',a,b,far=dict(r=44),path=rl(np.c_[p-a,zz-b]),feet=[round(float(max(v,w_-5.5)-b),2) for v,w_ in zip(gg,zz)],w=2.1,brace=True,roof=[[round(L*.12,1),round(L*.72,1)]] if c%3!=2 else [])
    # 철교 두 줄
    for id,make,a,b,o in(('rail','bowtruss',(338.2,222.),(389.1,-242.6),-3.2),('rail2','greentruss',(342.5,222.5),(395.5,-241.8),4.2)):
        a,b=np.array(a),np.array(b); u=(b-a)/np.linalg.norm(b-a); m=(a+b)/2+np.array([-u[1],u[0]])*o; W_(id,'',make,m,-112.,turn=round(float(np.degrees(np.arctan2(u[1],u[0])))-90,2),far=dict(r=240))
    a,b=np.array((389.9,-246.)),np.array((411.,-446.)); u=(b-a)/np.linalg.norm(b-a); m=(a+b)/2+np.array([-u[1],u[0]])*1.; W_('bank','','railbank',m,-112.,turn=round(float(np.degrees(np.arctan2(u[1],u[0])))-90,2),far=dict(r=110),l=round(float(np.linalg.norm(b-a)),1))
    a,b=np.array((531.,250.)),np.array((573.,-112.)); u=(b-a)/np.linalg.norm(b-a); W_('road','','girderbridge',(a+b)/2,-119.,turn=round(float(np.degrees(np.arctan2(u[1],u[0])))-90,2),far=dict(r=200,beyond=160),l=round(float(np.linalg.norm(b-a)),1))
    # 전망대 아래 석회암 벼랑과 물가의 흰 바위
    def contour(ys,lev,x0,x1): return np.array([[next((x for x in np.arange(x0,x1,1.) if h0(x,y)<lev),x1),y] for y in ys],float)
    def rock(id,q,lean,low=-400.,make='limestone',**k):
        from sights import run
        q=np.c_[gaussian_filter1d(q[:,0],1.3),q[:,1]]; a=q.mean(0); b=h0(*a); s,C,_,N=run(np.c_[q,0*q[:,0]],6.); R_=[[round(max(h0(*(C[i,:2]-N[i,:2]*t)),low)-b,2) for t in np.linspace(0,lean,18)] for i in range(len(s))]; W_(id,'',make,a,b,far=dict(keep=1),path=rl(q-a),rows=R_,lean=lean,**k)
    bank=[]; rb=np.random.default_rng(31)
    def shore(id,q,top,c):
        # 잔도 밑의 덤불 비탈과 물가의 낮은 바위턱. 덤불은 실제 나무를 비탈 높이에 심는다
        a=q.mean(0); b=h0(*a); s,C,_,N=__import__('sights').run(np.c_[q,0*q[:,0]],6.); k=np.linspace(0,1,len(s)); tz=np.interp(k,np.linspace(0,1,len(top)),top); lift=5.2+1.5*np.sin(C[:,1]*.021+1.)+.8*np.sin(C[:,1]*.067); L_=s[-1]
        W_(id,'','ledgeshore',a,b,far=dict(keep=1),path=rl(q-a),top=[round(float(v-b),2) for v in tz],rise=[round(float(v),2) for v in lift],foot=[round(RIV-1.6-b,2)]*len(s),seed=c+21,reach=6.5)
        for row,(t0,t1,gap) in enumerate(((3.7,4.5,1.9),(4.6,5.6,2.),(5.7,6.7,2.),(6.6,7.8,1.7))):
            for e in np.arange(gap*.3,L_-.5,gap):
                e+=rb.uniform(-.8,.8); t_=rb.uniform(t0,t1); x,y=(np.interp(e,s,C[:,i]-N[:,i]*t_) for i in(0,1)); u=min(t_/6.5,1.); z_=np.interp(e,s,tz)*(1-u**1.12)+(RIV-1.6+np.interp(e,s,lift)+.25)*u**1.12
                if rb.random()<.9: bank.append([round(float(x),1),round(float(y),1),'broadleaved',round(float(np.clip((np.interp(e,s,tz)+.9-z_)/8.5,.24,.66)*rb.uniform(.72,1.08)*(.62 if row==3 else 1.)),2),round(float(z_-.25),1)])
    rock('face',np.array([(70,-47),(80,-34),(88,-21),(92,-10),(95,0),(101,10),(105,20),(109,30),(118,40)],float),27.,make='greycliff',spots=[[.42,.34,.15,.30],[.55,.50,.14,.34],[.34,.62,.09,.22],[.66,.30,.08,.20],[.50,.84,.10,.16]],stand=2.4,wide=[3.,8.],drop=[7.,16.],shrubs=.05,seed=9,cell=.8)
    for c,k in enumerate(range(0,len(q)-6,24)):
        p=q[k:k+25]; n_=np.gradient(p,axis=0); n_/=np.linalg.norm(n_,axis=1)[:,None]; o=p+np.c_[-n_[:,1],n_[:,0]]*2.5; W_s=np.linalg.norm(np.diff(o,axis=0),axis=1).sum()
        if W_s>24: shore(f'shore{c}',o[::2],np.interp(np.arange(k,k+len(p))[::2],np.arange(len(z)),z)-1.2,c)
    up=np.c_[gaussian_filter1d(q[:,0],6),gaussian_filter1d(q[:,1],6)]; n_=np.gradient(up,axis=0); n_/=np.linalg.norm(n_,axis=1)[:,None]; L_=np.c_[-n_[:,1],n_[:,0]]; s_=(q[:,1]>-330)&(q[:,1]<205); ring=Polygon(np.r_[(up+L_*9)[s_],(up+L_*100)[s_][::-1]]).buffer(0); ring=max(getattr(ring,'geoms',[ring]),key=lambda g:g.area).difference(Polygon([(84,-28),(97,-30),(112,-12),(118,10),(112,22),(96,12)])).difference(Polygon([(2,-22),(30,-26),(66,-14),(104,4),(140,40),(150,132),(84,132),(58,120),(34,114),(20,98),(8,84),(2,66),(6,40),(-2,10)])); rings=[g.simplify(2.) for g in getattr(ring,'geoms',[ring]) if g.area>300]; print('slope',[int(g.area) for g in rings])
    scrub=[[np.round(np.array(g.exterior.coords)[:-1],1).tolist(),int(g.area/32),.86,'broadleaved',99.] for g in rings for _ in range(8)]
    # 꼭대기: 데크길 사이를 메운 키 작은 나무와 마른 흙바닥
    nz=np.random.default_rng(12); lanes=unary_union([LineString(way[k_]).buffer(1.9) for k_ in('1208474993','1208474994','1208475000')]+[Polygon(TW+17.5*np.c_[np.cos(a_:=np.linspace(0,6.283,40)),np.sin(a_)]),Polygon([(-41,50),(12,48),(14,70),(-38,70)])]); from shapely.geometry import Point
    knoll=Polygon([(2,-22),(30,-26),(66,-14),(86,6),(98,30),(104,56),(98,84),(84,106),(58,116),(34,112),(20,98),(8,84),(2,66),(6,40),(-2,10)]); shrubs=[]
    wide=knoll.union(Polygon([(66,-10),(104,6),(136,40),(146,130),(84,130),(58,116)])); sight=lambda p:(lambda d:np.linalg.norm(d)>20 and -6<np.degrees(np.arctan2(d[1],d[0]))<36)(p-[6.,13.]); n_try=0
    while len(shrubs)<1250 and n_try<90000:
        n_try+=1; p=nz.uniform((-5,-28),(147,131)); low_=bool(sight(p)); own=not knoll.contains(Point(p)); k_=float(nz.uniform(.26,.42) if low_ and p[0]<100 else nz.uniform(.40,.62) if low_ else nz.uniform(.42,.74))
        if not wide.contains(Point(p)) or lanes.distance(Point(p))<.2 or np.hypot(*(p-[6,13]))<12 or np.hypot(*(p-TW))<18+k_*4 or h0(*p)<-60 or any(np.hypot(*(p-o[:2]))<1.1+2.3*(k_+o[3])*.5 for o in shrubs): continue
        shrubs.append([round(float(p[0]),1),round(float(p[1]),1),'broadleaved' if nz.random()<.92 else 'needleleaved',round(k_,2)])
    print('hilltop',len(shrubs),n_try)
    def wander(P_,a1,s=5.): c_=even(np.r_[P_,P_[:1]],1.5)[:-1]; n_=np.roll(c_,-1,0)-np.roll(c_,1,0); n_/=np.linalg.norm(n_,axis=1)[:,None]; w_=gaussian_filter1d(nz.normal(size=len(c_)),s,mode='wrap'); return Polygon(c_+np.c_[n_[:,1],-n_[:,0]]*(w_/w_.std()*a1)[:,None]).buffer(0)
    blob=lambda c,r_:wander(np.array(c)+r_*np.c_[np.cos(a_:=np.linspace(0,6.283,24)[:-1]),np.sin(a_)*.7],r_*.16,2.); cs=[nz.uniform((0,-22),(100,112)) for _ in range(70)]; soil_=unary_union([blob(c,nz.uniform(2.2,6.)) for c in cs if knoll.contains(Point(c))]+[wander(TW+19*np.c_[np.cos(a_:=np.linspace(0,6.283,40)[:-1]),np.sin(a_)],.8)]).intersection(knoll).difference(Polygon([(-41,50),(11,49),(13,69),(-38,69)])); soils=[Polygon(g.exterior) for g in getattr(soil_,'geoms',[soil_]) if g.area>6]; co=lambda g:np.round(np.array(g.exterior.coords)[:-1],1).tolist()
    under=wander(np.array(wide.buffer(-1.5).exterior.coords)[:-1],.9).difference(Polygon([(-45,46),(13,46),(15,72),(-45,72)])); under=max(getattr(under,'geoms',[under]),key=lambda g:g.area)   # 나무 밑의 낙엽
    beds=[dict(ring=co(under.simplify(.4)),mat='duff',up=.03,cell=2.6)]+[dict(ring=co(g),mat='chipfloor',up=.05,sharp=1,cell=1.5) for g in soils]+[dict(ring=co(g.buffer(1.3).simplify(.25)),mat='litter',strewn=1) for g in soils]
    L=json.load(open('landmarks.json')); k=111320*np.cos(np.radians(LA))
    for l in L:
        if l['id']=='mancheonha': l.update(make='skywalk_tower',args={},r=36,flat=17,lat=round(LA+TW[1]/111320,7),lon=round(LO+TW[0]/k,7)); l['from']=[S_,*map(float,TW)]
    L=[l for l in L if l['id']!='danyang-jando']; open('landmarks.json','w').write('[\n'+',\n'.join(json.dumps(l,ensure_ascii=False) for l in L)+'\n]\n')
    D_=dict(name='만천하스카이워크',origin=dict(lat=LA,lon=LO),precinct=[],style='sa',soil=False,face=-90,only=['named'],halls={},extra=[],zones=[[[8,-6],[68,-6],[68,100],[8,100]]],skip=['way/1208474993','way/1208474994','way/1208475000','way/902519789'],lawn=[],works=works,trees=[]); save('만천하스카이워크','mancheonha',D_)
    site(S_,main='mancheonha',view=[6.,13.,73.,50.4,51.6,58.2],river=RIV,river_to=1200,bridged=[[533.,232.,572.,-96.,27.]],infill=False,hill=True,still=True,floors=floors,scrub=scrub,plant=shrubs+bank,beds=beds,suburbs=14000,towers=False,low_suburbs=True,pine=.28,trees=14000,rim=9000,clear=[[*map(float,TW),20],[10,32,13],[24,52,13],[36,61,9],[8,15,12],[82,48,20],[90,70,18],[98,92,15],[74,24,14],[112,62,18],[118,84,16],[104,34,16],[122,44,14],[104,112,14]])
def sejong():
    from shapely.geometry import Polygon,Point,LineString
    from shapely.ops import unary_union
    import land
    S_='tour-1946955'; LA,LO=36.4989993515,127.2701992755; d=json.load(open(f'../../public/dioramas/tours/{S_}.json')); R_=lambda q:np.array(q,float).reshape(-1,2)*[1,-1]; rr=lambda q:[[round(float(a),1) for a in v] for v in q]; W='way/'
    bd={b['osm']:R_(b['ring'])[:-1] for b in d['buildings']}; ar={a['osm']:a for a in d['areas']}; full=lambda a:Polygon(R_(a['ring']),[R_(h) for h in a.get('holes',[])]).buffer(0); lake=full(ar['relation/6232253']); isles=[Polygon(h) for h in lake.interiors]; plaza=full(ar['relation/6232316']); pier=full(ar[W+'419371989'])
    dem=land.Relief(LA,LO,450,hill=True); ax=np.arange(-444,445,12.); P0,WAT=-6.35,-7.8; C=np.array([0.,-57.])
    hall=Polygon(bd[W+'468773532']).minimum_rotated_rectangle; q=np.array(hall.exterior.coords)[:-1]; e=q[1]-q[0] if np.linalg.norm(q[1]-q[0])>np.linalg.norm(q[2]-q[1]) else q[2]-q[1]; e=e if e[0]>0 else -e; hall_c=q.mean(0); hall_l=float(np.linalg.norm(e)); hall_w=float(hall.area/hall_l); hall_a=float(np.degrees(np.arctan2(e[1],e[0]))); print('hall',hall_c.round(1),round(hall_l,1),round(hall_w,1),round(hall_a,1))
    press=Polygon(bd[W+'468781835']).minimum_rotated_rectangle; q=np.array(press.exterior.coords)[:-1]; e=q[1]-q[0] if np.linalg.norm(q[1]-q[0])>np.linalg.norm(q[2]-q[1]) else q[2]-q[1]; e=e if e[0]>0 else -e; pr_c=q.mean(0); pr_l=float(np.linalg.norm(e)); pr_w=float(press.area/pr_l); pr_a=float(np.degrees(np.arctan2(e[1],e[0]))); print('press',pr_c.round(1),round(pr_l,1),round(pr_w,1),round(pr_a,1))
    lib=Polygon([(-177.3,33.2),(-122,11.5),(-152.3,-64.8),(-207.6,-43.2)]); arch=unary_union([Polygon(bd[W+k]).buffer(0) for k in('1276161808','1276161809')]); beach=Polygon([(262,-264),(281,-247),(340,-222),(385,-203),(411,-189),(414,-200),(396,-212),(345,-236),(300,-256),(268,-270)]); pins=[]; SH,IS=-6.65,-6.75; from shapely.geometry import box as rect; basin=Polygon(lake.exterior).intersection(rect(-447,-447,447,447)).buffer(-1.5).buffer(3.).buffer(-1.5); basin=max(getattr(basin,'geoms',[basin]),key=lambda v:v.area).simplify(.12); basin=Polygon(basin.exterior); rim=basin.exterior; L0,A0,H0,Q0=4.6,.9,6.2,1.8
    from scipy.interpolate import CubicSpline
    ca_,sa_=np.cos(np.radians(68.6)),np.sin(np.radians(68.6)); book=lambda q:[(ca_*a-sa_*b-164.8,sa_*a+ca_*b-15.8) for a,b in q]; yard_=Polygon(book([(-66,0),(52,0),(54,-52),(20,-60),(-32,-62),(-52,-74),(-74,-74),(-66,-30)])); curvy=lambda q,n=10:(lambda a:Polygon(CubicSpline(np.r_[0,np.cumsum(np.linalg.norm(np.diff(a,axis=0),axis=1))],a,bc_type='periodic')(np.linspace(0,np.linalg.norm(np.diff(a,axis=0),axis=1).sum(),n*len(a))[:-1])).buffer(0))(np.array(list(q)+[q[0]],float))
    pad=curvy([(-154.7,-358),(-152.4,-344.7),(-141.8,-328),(-128,-321),(-110,-322),(-98.5,-319),(-91.6,-326.4),(-85.6,-334),(-87.8,-343),(-91.6,-350.8),(-95.4,-363),(-111.4,-372),(-137,-372.8),(-151,-367.5)]); PADZ=-1.6
    for x in ax:
        for y in ax:
            p=Point(x,y); h=float(dem.at(x,y)); r=np.hypot(x-C[0],y-C[1]); a=np.degrees(np.arctan2(y-C[1],x-C[0]))%360
            e_=rim.distance(p); wet_=basin.contains(p)
            if wet_ and e_>27: continue
            if (wet_ or e_<18) and plaza.distance(p)<22 and y<36: z=P0
            elif plaza.buffer(14).contains(p) and x>20: z=P0 if x>40 else P0+(40-x)*.10
            elif (wet_ or e_<18) and beach.distance(p)<12: z=-6.9
            elif wet_ or e_<16: z=SH
            elif r<64 and 100<a<232: z=-2.5+max(0,(r-28)/7.25)*.55
            elif r<30: z=-2.5
            elif lib.buffer(9).contains(p) or yard_.buffer(7).contains(p): z=L0
            elif pad.buffer(16).contains(p): z=PADZ
            elif arch.buffer(8).contains(p): z=A0
            elif hall.buffer(6).contains(p): z=H0
            elif press.buffer(6).contains(p): z=Q0
            elif e_<75: z=float(np.clip(h,SH+(e_-16)*.01,SH+(e_-16)*.13))
            else: continue
            pins.append([float(x),float(y),round(float(z),2)])
    works=[]; W_=lambda id,name,make,at_,zz,turn=-90,far={},**a:works.append(dict(far,id='sj-'+id,name=name,make=make,at=[round(float(v),2) for v in at_],turn=round(float(turn),2),z=zz,args=a,clear=False))
    def walk(id,q,z,w,zz=-5.3,name='',**k): q=np.array(q,float); c=q.mean(0); W_(id,name,'lake_walk',c,zz,far=dict(r=70),path=[[round(a-c[0],2),round(b-c[1],2),round(float(v),2)] for (a,b),v in zip(q,z)],w=w,**k)
    q=[(180.6,-149.5),(172,-142.5),(160,-134),(148,-126.5),(136,-119.8),(120,-111.5),(106,-104.5),(96,-99.5),(86,-94.5),(80,-92)]; walk('west',q,[0,.25,.7,1.1,1.3,1.1,.55,.05,-.6,-1.02],5.8,bays=[[46.,1]])
    q=[(229.5,-210.6),(234.5,-219),(238.5,-228),(242,-238),(245,-249),(247.5,-260),(249.5,-271),(250.5,-280),(251,-286)]; walk('east',q,[0,.5,1.,1.45,1.6,1.3,.6,-.2,-.9],5.3,bays=[[34.,1]])
    for i,(a,b) in enumerate((((170,33.5),(183,26.5)),((181,54),(195,47)),((192,73),(206,66.5)),((254,-296),(237,-310)),((181.5,-404),(178.5,-388)))): walk(f'foot{i}',[a,tuple((np.array(a)+b)/2),b],[0,.22,0],3.2,zz=-6.45,lamps=99.)
    W_('egg','','little_pebble',(220,25),-6.9)
    raft=lambda id,Q,k='grass',s=2:W_(id,'','water_garden',np.mean(Q,0),WAT,ring=rr(np.array(Q,float)-np.mean(Q,0)),kind=k,seed=s)
    raft('tri','' and [] or [(245,-47),(263,-50),(254,-61)],'deck'); raft('sq',[(222,-154),(236,-155),(235.5,-170),(222,-169.5)]); raft('leaf',[(138,-233),(153.5,-221),(153,-233)],s=3); raft('long',[(112.5,-355),(116,-357.5),(131.5,-335.5),(128,-333)],s=4); raft('dock',[(247,54),(257,54),(257,47),(247,47)],'deck'); raft('pier',[(-38,-404),(15,-401.4),(15,-404.4),(-38,-407)],'deck')
    sh=lambda q:[[round(float(x),1),round(float(y),1),0.,float(i*47%360)] for i,(x,y) in enumerate(q)]; ln=lambda a,b,n:[tuple(np.array(a)+(np.array(b)-a)*t) for t in np.linspace(0,1,n)]
    def shades(id,q,z,**k): c=np.mean(q,0); W_(id,'','sunshades',c,z,far=dict(r=40),spots=sh(np.array(q)-c),**k)
    shades('sh_w',ln((50,-82),(44,-103),6)+ln((41,-108),(33,-117),4),-6.35); shades('sh_n',ln((154,-15),(176,-23),6),P0); shades('sh_e',ln((409,-250),(415,-283),8),-5.9); shades('sh_s',ln((317,-335),(343,-322),6)+ln((363,-316),(389,-303),4)+ln((404,-295),(417,-289),3),-5.7); shades('sh_l',[(292,-311),(304,-308),(298,-319),(303,-326)],-6.1); shades('sh_i',[(213,-317),(179,-372),(197,-385),(206,-381)],-6.7)
    c=np.array((347.5,-232.5)); W_('tents','','marquees',c,-6.7,far=dict(r=70),spots=[[round(x-c[0],1),round(y-c[1],1),0.,25.] for x,y in((306,-251),(334,-239),(362,-227),(389,-215))]); c=np.array((198,-343.)); W_('tents2','','marquees',c,-6.7,far=dict(r=30),spots=[[round(x-c[0],1),round(y-c[1],1),0.,57.] for x,y in((209,-327),(197.5,-344),(186,-361))],l=14.,d=5.,n=2)
    W_('turf','','turf_seats',C,-2.5,far=dict(r=70)); W_('silver','정부세종컨벤션센터','silver_hall',hall_c,H0,turn=hall_a-90,far=dict(r=75),l=round(hall_l,1),w=round(hall_w,1)); W_('press','홍보동','facet_hall',pr_c,Q0,turn=pr_a-90,far=dict(r=60),l=round(pr_l,1),w=round(pr_w,1)); c=np.array((268.5,285.7)); W_('archive','대통령기록관','glass_casket',c,A0,far=dict(r=95),ring=[rr(bd[W+k]-c) for k in('1276161808','1276161809')],base=[0,0])
    # 길과 바닥: 산책로는 밝은 돌, 자전거길은 붉은 벽돌
    lines={k:[p for p in d['paths'] if p['kind']==k] for k in('path','cycleway','footway','steps')}; park=Polygon([(-92,-450),(-92,-60),(-60,0),(20,48),(190,160),(205,300),(160,450),(450,450),(450,-450)]); dry=park.difference(lake.buffer(-.4)); cut=lambda g:[v for v in getattr(g,'geoms',[g]) if v.geom_type=='Polygon' and v.area>8]
    lane=lambda ps,w:unary_union([LineString(R_(p['line'])).buffer(w) for p in ps if p['osm']!=W+'208558254'] or [Point(0,0).buffer(.1)]).intersection(dry); pl=unary_union([Polygon(plaza.exterior).buffer(.3),Polygon([(20,-40),(40,-60),(0,-95),(-8,-88),(12,-60)]),Polygon([(3,24),(24,38),(50,50),(66,58),(72,48),(60,24),(58,8),(40,2),(12,8)])]).intersection(park); boule=Polygon([(251,-277),(262,-268),(268,-270),(300,-257),(345,-237),(396,-213),(414,-201),(420,-212),(408,-219),(345,-247),(302,-267),(290,-279),(282,-296),(300,-330),(318,-352),(288,-362),(284,-340),(268,-312),(252,-295)]).difference(lake.buffer(-.4))
    sw=Polygon([(-210,-450),(80,-450),(80,-132),(52,-132),(30,-122),(-92,-122)]); own=lambda q,w:LineString(q).buffer(w,cap_style=2,join_style=1).difference(lake.buffer(-.2))
    avenue=Polygon([(-98,-179),(-79.5,-193),(-74,-225),(-69.6,-255),(-68,-278),(-68.5,-310),(-76,-332.5),(-85.6,-358),(-98,-378),(-122,-407),(-138,-449),(-132,-449),(-126.6,-439),(-114.5,-411.6),(-98,-390),(-76.4,-369),(-63,-338.6),(-53,-326),(-56.5,-318),(-57.4,-279),(-61,-238),(-67,-202),(-69.6,-180.5),(-72,-166),(-60,-152),(-44,-132),(-50,-126),(-70,-144),(-84,-150)])
    shore=own([(27,-126),(45,-138),(59,-156),(64,-176),(62.6,-202),(60,-232),(56,-270),(48,-296),(43.6,-316)],2.5).union(own([(40.6,-356),(37.5,-369),(27,-381),(7,-390),(-23,-391.6),(-61,-391),(-70,-390),(-84,-399),(-89,-410),(-79.5,-420.6),(-61,-433),(-37,-446)],2.5)).union(own([(26,-124),(10,-116),(-4,-104),(-10,-92)],2.5))
    quayside=Polygon([(-54,-316),(25,-314),(66,-313.5),(66,-370.5),(56,-368),(42,-358),(36,-351),(24,-343),(10,-325),(-49,-322)]).difference(lake.buffer(-.4)); inner=own([(-43,-151),(-38,-146),(-15.7,-141),(15,-142.5),(36,-155),(50,-173),(55,-194),(54,-225),(51,-260),(42,-287),(28,-312)],1.3).union(own([(25,-344),(24.6,-358),(14.7,-375),(0,-384),(-30,-386),(-66,-386.5)],1.3))
    track=own([(-70,-171),(-38.5,-158),(-20,-151),(-2,-147.5),(12,-149.5),(24,-156),(32,-167),(34.5,-186.6),(33.5,-210),(31.5,-232),(30,-252),(27,-270),(22,-282),(13,-293),(2.6,-300.6),(-10,-303),(-23,-303.6),(-52,-303.6)],2.1); strips=unary_union([Polygon(q_) for q_ in([(-56.4,-284),(-51.6,-284),(-51.6,-319),(-56.4,-319)],[(-61,-336),(-56,-335),(-65,-357),(-70,-356)],[(-81,-382),(-86.5,-383),(-106,-405),(-99,-408)],[(-79,-124),(-70,-124),(-60,-137),(-70,-150),(-77,-143)],[(-71,-166),(-55,-150),(-44,-152),(-40,-157),(-68,-172)])])
    meadow=Polygon([(-68,-174),(-38,-160),(-2,-149.8),(23,-157.5),(31,-169),(32.2,-187),(29,-232),(25,-269),(13,-290),(2,-298),(-22,-301),(-51,-301),(-55,-279),(-58,-238),(-64,-202)]); oval=Polygon([(-48,-327),(8,-326),(20,-341),(22.5,-358),(13,-373),(0,-381),(-60,-382),(-57,-366),(-49,-345)]); walk_=oval.exterior.buffer(1.0)
    chequer=Polygon([(-90,-278.6),(-69,-285),(-69.5,-312),(-76,-313),(-103,-309)]); new_=unary_union([avenue,shore,quayside,inner,track,strips,chequer,pad,walk_])
    red=lane(lines['cycleway'],2.5).difference(Polygon([(230,-470),(470,-470),(470,-150),(230,-250)])).difference(unary_union([pl,sw])); pale=lane(lines['path'],2.9).difference(unary_union([pl,boule,red,sw])); isle_way=unary_union([i.buffer(1.).difference(i.buffer(-6.)) for i in isles]); sandy=isles[0] if isles[0].centroid.y<0 else isles[1]; green=isles[1] if sandy is isles[0] else isles[0]
    flat=lambda g,m,**k:[dict(k,ring=rr(v.simplify(.35).exterior.coords[:-1]),mat=m,sharp=1) for v in cut(g)]; split=lambda g:unary_union(cut(g)) if False else g
    def holed(g,m,**k):   # 구멍이 있는 도형은 구멍을 지나는 선에서 잘라 단순한 조각으로 나눈다
        out=[]
        for v in cut(g):
            if not v.interiors: out+=flat(v,m,**k); continue
            x0,y0,x1,y1=v.bounds; xs=sorted({x0-1,x1+1,*[Polygon(h).centroid.x for h in v.interiors]}); from shapely.geometry import box as rect
            for a,b in zip(xs[:-1],xs[1:]):
                for w in cut(v.intersection(rect(a,y0-1,b,y1+1))): out+=flat(w,m,**k) if not w.interiors else holed(w,m,**k)
        return out
    beds=holed(pale,'pavewash')+holed(red,'redpave')+holed(pl,'pavecast',up=.08)+holed(pier,'pavecast',up=.08)+holed(boule,'pavewash',up=.10)+flat(beach,'sand',up=.12)+flat(sandy.buffer(1.),'sand',up=.08)+holed(green.buffer(1.).difference(green.buffer(-5.5)),'pavewash',up=.10)
    white='palegranite'; beds+=holed(meadow,'lawn',up=.06)+holed(oval.buffer(-1.),'lawn',up=.06)+holed(avenue.difference(unary_union([strips,quayside])),'pavewash',up=.09)+holed(track.difference(strips),'redpave',up=.10)+holed(strips,'redpave',up=.11)+holed(inner.difference(unary_union([shore,quayside])),'resingravel',up=.10)+holed(walk_.difference(unary_union([quayside,avenue])),'pavewash',up=.10)+holed(unary_union([shore,quayside]).difference(unary_union([pl,avenue.buffer(.05)])),white,up=.12)+flat(Point(1.8,-346).buffer(7.5),'sand',up=.12)
    for q_,w in(([(-31.5,-187),(-29.8,-255)],2.2),([(-13.4,-182),(-15.8,-258)],3.),([(-46,-205),(-33,-206)],1.6),([(-31,-222),(8,-222)],2.)): beds+=flat(LineString(q_).buffer(w,cap_style=2),'soil',up=.10)   # the cross of an old landing ground in the grass
    beds+=flat(chequer.difference(avenue),'darkgranite',up=.10); e1=np.array([np.cos(np.radians(-21)),np.sin(np.radians(-21))]); e2=np.array([-e1[1],e1[0]])
    for a in range(-6,7):
        for b_ in range(-6,7):
            m=np.array((-83.,-296.))+e1*a*6.7+e2*b_*6.7; beds+=[v for v in flat(Polygon([m+e1*x_*3.05+e2*y_*3.05 for x_,y_ in((-1,-1),(1,-1),(1,1),(-1,1))]).intersection(chequer.difference(avenue)),white,up=.14)]
    deep=curvy([(-152.4,-358),(-150,-346),(-140,-331),(-126.6,-324),(-116,-325),(-110,-329.5),(-107,-338.6),(-98.5,-347),(-96,-353.8),(-98.5,-363),(-111.4,-367.5),(-132.7,-368),(-148,-366)]); isle=curvy([(-126,-327),(-116,-329),(-113,-336),(-117,-342),(-121,-345),(-121,-351),(-127,-351),(-131,-344),(-139,-341),(-138,-335),(-131,-333)]); ring_c=Point(-95.4,-335.6)
    beds+=flat(pad,'tanpave',up=.14)+flat(deep,'rubberblue',up=.18)+holed(isle.buffer(3.),'rubbernavy',up=.20)+flat(isle,'lawn',up=.22)   # play ground of coloured rubber
    for (x,y),r0,r1,m in(((-105.,-354.5),8.,5.2,'lawn'),((-118.,-361.5),6.3,4.3,'hothouse')): beds+=flat(Point(x,y).buffer(r0).intersection(deep.buffer(1)),'rubbernavy',up=.205)+flat(Point(x,y).buffer(r1),m,up=.225)
    for x,y,r0,m in((-145.,-349.,2.6,'sunsetpaint'),(-141.,-352.5,1.7,'orangered'),(-147.,-353.,1.4,'hothouse'),(-112.,-345.,1.5,'hothouse'),(-116.,-351.,2.1,'hothouse'),(-126.,-357.,1.8,'hothouse'),(-137.,-361.,2.2,'sunsetpaint'),(-131.,-364.,1.3,'yellow'),(-108.,-364.,1.2,'yellow')): beds+=flat(Point(x,y).buffer(r0),m,up=.22)
    for n,(r0,m) in enumerate(((12.,'redpave'),(10.9,'tanpave'),(8.9,'redpave'),(8.,white),(6.3,'parkblock'),(5.5,white),(4.1,'parkblock'),(3.3,white),(1.6,'parkblock'),(.9,white))): beds+=flat(ring_c.buffer(r0),m,up=.16+.014*n)   # round floor beside it
    W_('play','','play_yard',(-120.,-345.),PADZ+.16,far=dict(r=40))
    court_=Polygon(book([(-52,30.5),(48,30.5),(50,8),(58,8),(58,50),(-52,50)])); beds+=holed(court_,'pavecast',up=.09)   # paved court of the library's entrance, with darker bands across it
    for x_ in range(-46,58,7): beds+=flat(Polygon(book([(x_,31),(x_+1.5,31),(x_+1.5,50),(x_,50)])).intersection(court_),'pavewash',up=.10)
    for a_,b_ in((52.,36.),(52.,33.6),(52.,31.2)): x_,y_=book([(a_,b_)])[0]; W_(f'flag{int(b_)}','','flag_mast',(round(x_,1),round(y_,1)),L0,far=dict(r=3))
    for o,(ux,uy) in((0,(.86,.51)),(1,(-.51,.86))):   # 광장 바닥의 줄눈
        for s in np.arange(-130,131,6.5): m=np.array((95.,-30.))+np.array([-uy,ux])*s; l=LineString([m-np.array([ux,uy])*150,m+np.array([ux,uy])*150]).buffer(.17,cap_style=2).intersection(pl.buffer(-2.2)); beds+=[v for v in flat(l,'greypaver',up=.10)]
    u=np.array([.914,.407]); n_=np.array([-u[1],u[0]])
    for i in range(20): a=np.array((268.,-277.))+u*i*7.4; s=LineString([a-n_*5,a+n_*7]).buffer(1.1,cap_style=2).intersection(boule); beds+=flat(s,'darkgranite',up=.13)
    for i in range(12): a=np.array((262.,-297.))+np.array([.53,-.85])*i*5.6; m=np.array([.85,.53]); s=LineString([a-m*3,a+m*14]).buffer(.8,cap_style=2).intersection(boule); beds+=flat(s,'darkgranite',up=.13)
    crescent=Polygon([(47,-3),(62,-20),(90,-30),(105,-32),(122,-27),(133,-17),(135,-8),(125,-9),(100,-6),(75,2),(62,11)]); strip=Polygon([(37,-59),(46,-42),(60,-48),(70,-60),(74,-87),(60,-80)]); tri_=Polygon([(144,-27),(178,-39),(177,-44),(146,-56)]); beds+=flat(crescent,'darkgranite',up=.11)+flat(strip,'darkgranite',up=.11)+flat(tri_,'lawn',up=.25)+flat(Point(90,-67).buffer(13.5),'lawn',up=.25)
    grove_=Polygon([(228,-326),(238,-330),(246,-345),(243,-356),(226,-362),(222,-352),(232,-342)]); beds+=flat(grove_,'lawn',up=.2)
    # 나무
    rng=np.random.default_rng(2013); tr=[]; busy=unary_union([new_.buffer(.9),court_.buffer(.5),yard_.buffer(1.),meadow,oval,pale.buffer(.9),red.buffer(.9),boule.buffer(.8),beach.buffer(1),lib.buffer(4),arch.buffer(4),hall.buffer(4),lake.buffer(1.2),press.buffer(4),pl.buffer(1),*[Polygon(b).buffer(3) for b in bd.values()]])
    def put(x,y,kind,k,gap): 
        if all(np.hypot(x-a,y-b)>gap for a,b,*_ in tr): tr.append([round(float(x),1),round(float(y),1),kind,round(float(k*(1.42 if kind=='broadleaved' else 1.2)),2)]); return True
    def grove(n,P_,k0,k1,gap,kind='broadleaved',free=True):
        P_=P_.difference(busy) if free else P_; x0,y0,x1,y1=P_.bounds
        for _ in range(n*50):
            if n<=0: break
            x,y=rng.uniform(x0,x1),rng.uniform(y0,y1)
            if P_.contains(Point(x,y)) and put(x,y,kind,rng.uniform(k0,k1),gap): n-=1
    grove(26,Point(90,-67).buffer(12.),.62,.85,3.6,'needleleaved',False); grove(34,crescent.buffer(-2),.42,.58,5.,free=False); grove(14,strip.buffer(-2),.42,.58,5.,free=False); grove(18,grove_.buffer(-1.),.5,.75,3.4,'needleleaved',False); grove(5,tri_.buffer(-3),.4,.5,5.,free=False)
    for p in lines['path']:   # 산책로 양쪽 가로수
        l=LineString(R_(p['line']))
        if p['osm']==W+'208558254' or not park.contains(l.centroid) or l.length<40: continue
        for o in(-5.,5.):
            g=l.parallel_offset(abs(o),'left' if o>0 else 'right')
            for g in getattr(g,'geoms',[g]):
                for s in np.arange(4,g.length,9.5):
                    c=g.interpolate(s)
                    if park.contains(c) and not busy.contains(c) and not plaza.buffer(1).contains(c): put(c.x,c.y,'broadleaved',rng.uniform(.40,.62),6.)
    grove(60,Polygon([(60,20),(190,118),(205,104),(160,0),(100,0)]),.5,.9,6.); grove(36,Polygon([(-80,-110),(-10,-100),(40,-130),(20,-140),(-60,-140)]),.5,.9,6.,'needleleaved'); grove(26,Polygon([(4,-76),(28,-64),(44,-84),(30,-112),(14,-104)]),.55,.85,4.4); grove(36,green.buffer(-7),.45,.75,5.)
    grove(90,Polygon([(205,160),(330,165),(390,290),(372,400),(330,440),(290,440),(345,330),(330,240),(270,205),(205,190)]),.5,.85,7.); grove(120,Polygon([(330,-345),(440,-300),(448,-448),(230,-448),(300,-385)]),.5,.85,6.,'needleleaved'); grove(40,Polygon([(262,-272),(300,-268),(405,-222),(412,-235),(310,-280),(285,-300)]),.4,.6,5.)
    for g,gap in((shore.boundary,7.5),(track.boundary,11.)):   # young trees on both sides of the white walk
        for l in getattr(g,'geoms',[g]):
            r_=l.buffer(2.6).exterior
            for s in np.arange(3,r_.length,gap):
                c=r_.interpolate(s)
                if not busy.contains(c) and sw.contains(c): put(c.x,c.y,'broadleaved',rng.uniform(.24,.36),5.5)
    for q_,n,k_ in(([(-200,-190),(-122,-196),(-112,-262),(-136,-300),(-162,-330),(-176,-380),(-205,-400)],80,'broadleaved'),([(-128,-262),(-96,-268),(-108,-310),(-128,-314)],16,'needleleaved'),([(-160,-376),(-112,-380),(-134,-420),(-168,-430)],22,'broadleaved')): grove(n,Polygon(q_),.32,.56,5.5,k_)
    for a,b_ in((-50,-29),(-46,-22.5),(-36,-36.6),(-29.5,-35.6),(-27,-33.5),(-28,-46),(-25,-50)): c=book([(a,b_)])[0]; tr.append([round(c[0],1),round(c[1],1),'broadleaved',.25])   # young trees of the library's forecourt
    for x,y in((-62,-346),(-57,-360),(-52,-330),(16,-330),(8,-334),(-12,-341),(14,-366),(2,-372),(-90,-326),(-84,-345),(-88,-356)): tr.append([x,y,'needleleaved' if x<-80 else 'broadleaved',.5])
    for i,(a,b_) in enumerate((a,b_) for a in range(-3,4) for b_ in range(-2,3)):   # pines between the squares of the chequered yard
        c=Point(*(np.array((-83.,-296.))+e1*(a+.5)*6.7+e2*(b_+.5)*6.7))
        if chequer.buffer(-1.).contains(c) and i%5!=2: tr.append([round(c.x,1),round(c.y,1),'needleleaved',round(float(.34+.05*(i%4)),2)])
    for a_,b_ in((54,24),(53,19),(55.5,15),(53,10.5),(56,20.5)): c=book([(a_,b_)])[0]; tr.append([round(c[0],1),round(c[1],1),'needleleaved',.62])
    small=Polygon([(-60,-132),(30,-118),(80,-132),(80,-450),(-96,-450),(-60,-330)]); tr=[[t_[0],t_[1],t_[2],round(t_[3]*.62,2),*t_[4:]] if t_[3]>.4 and small.contains(Point(t_[0],t_[1])) else t_ for t_ in tr]
    hole=Point(C).buffer(63).difference(Point(C).buffer(60)); grove(20,hole.intersection(Polygon([(-80,-100),(-80,20),(0,20),(0,-57)])),.5,.62,6.,'needleleaved'); grove(22,Polygon([(-120,-90),(-95,-60),(-90,0),(-60,20),(-100,40),(-118,0),(-140,-70)]),.36,.52,7.); grove(50,Polygon([(30,-150),(44,-180),(42,-300),(56,-300),(60,-180),(48,-146)]),.45,.7,5.)
    isles_=[i.buffer(1.2).simplify(.12) for i in isles]; decks=[dict(ring=rr(basin.exterior.coords[:-1]),z=WAT,wall='none')]+[dict(ring=rr(i.exterior.coords[:-1]),z=IS,wall='none') for i in isles_]
    def banks(id,ring,top,tell):   # 물가를 종류별로 나누고 150 m 넘지 않게 자른다
        n=int(ring.length/2.5); q=np.array([ring.interpolate(k/n,normalized=True).coords[0] for k in range(n)]); K=[tell(*p) for p in q]; s0=next((k for k in range(n) if K[k]!=K[k-1]),0); q=np.roll(q,-s0,0); K=K[s0:]+K[:s0]; out=[]; k=0
        while k<n:
            j=k
            while j<n and K[j]==K[k] and j-k<60: j+=1
            if K[k] and j-k>2: out.append((K[k],q[np.arange(k,j+1)%n]))
            k=j
        for c,(kind,p) in enumerate(out):
            m=p.mean(0)
            if kind=='steps': W_(f'{id}{c}','','water_steps',m,P0,far=dict(r=75),line=rr(p[::1]-m)); continue
            W_(f'{id}{c}','','meadowbank',m,WAT,far=dict(r=80),path=[[round(float(a_),2),round(float(b_),2)] for a_,b_ in p-m],top=round(top(*m)-WAT,2),kind=kind,seed=c+1,reedy=(.62 if kind=='grass' else 0.))
    edge=lambda x,y:max(abs(x),abs(y))>444; sh_=lambda x,y:P0 if plaza.distance(Point(x,y))<8 else -6.9 if beach.distance(Point(x,y))<8 else SH
    R0=LineString(list(rim.coords)[::-1] if rim.is_ccw else rim.coords); banks('bank',R0,sh_,lambda x,y:None if edge(x,y) else 'steps' if plaza.distance(Point(x,y))<1.6 and y<-19 and x>82 else 'sand' if beach.distance(Point(x,y))<4 else 'quay' if min(boule.distance(Point(x,y)),pier.distance(Point(x,y)),plaza.distance(Point(x,y)))<2 else 'grass')
    for k_,i in enumerate(isles_): e=i.exterior; banks(f'isle{k_}',LineString(e.coords if e.is_ccw else list(e.coords)[::-1]),lambda x,y:IS,(lambda x,y:'sand' if x<216 and y<-300 and y>-385 and x-198<(y+343)*.72+14 else 'quay') if i.centroid.y<0 else lambda x,y:'quay')
    print('banks',[(w['id'],w['args'].get('kind','steps')) for w in works if 'bank' in w['id'] or 'isle' in w['id']]); print('trees',len(tr),'beds',len(beds),'pins',len(pins)); gone=[W+'1193669953']+[W+k for k in('1163409927','468781835','468621723','468773532','468773534','1276161808','1276161809','208558254')]+[p['osm'] for k in lines for p in lines[k] if park.union(sw).contains(LineString(R_(p['line'])).centroid)]
    L=json.load(open('landmarks.json')); k=111320*np.cos(np.radians(LA)); L=[l for l in L if l['id']!='sejong-stage']
    for l in L:
        if l['id']=='sejong-library': l.clear(); l.update({'id':'sejong-library','name':'국립세종도서관','make':'open_book','args':{},'turn':-21.4,'flat':0,'z':L0,'skip':[W+'468621723'],'lat':round(LA-15.8/111320,7),'lon':round(LO-164.8/k,7)})
    L.append({'id':'sejong-stage','name':'수상무대섬','make':'pebble_stage','args':{},'turn':-90,'flat':0,'z':-5.3,'skip':[W+'1163409927'],'lat':round(LA-188/111320,7),'lon':round(LO+200/k,7)}); open('landmarks.json','w').write('[\n'+',\n'.join(json.dumps(l,ensure_ascii=False) for l in L)+'\n]\n')
    D_=dict(name='세종호수공원',decks=decks,origin=dict(lat=LA,lon=LO),precinct=[],style='sa',soil=False,face=-90,only=['named'],skip=gone,halls={},extra=[],zones=[[[172,-212],[230,-212],[230,-152],[172,-152]]],pins=pins,lawn=[],slab=[],woods=[],trees=tr,works=works); save('세종호수공원','sejong-lake',D_)
    site(S_,main='sejong-stage',view=[236.,-252.,2.5,183.,-163.,0.],infill=False,hill=True,still=True,beds=beds,mown=True,reeds=[])
def arboretum():
    from shapely.geometry import Polygon,Point,LineString,box as rect
    from shapely.ops import unary_union
    import land
    S_='tour-2675068'; LA,LO=36.498610856,127.2856916313; d=json.load(open(f'../../public/dioramas/tours/{S_}.json')); R_=lambda q:np.array(q,float).reshape(-1,2)*[1,-1]; rr=lambda q:[[round(float(a),1) for a in v] for v in q]; W='way/'
    bd={b['osm']:R_(b['ring'])[:-1] for b in d['buildings']}; water=[Polygon(R_(a['ring']),[R_(h) for h in a.get('holes',[])]).buffer(0) for a in d['areas'] if a['kind']=='water']; river=unary_union(water); O=np.array([208.6,-108.3]); VC=np.array([13.,-51.]); PG=np.array([-139.9,-257.]); WAT,SH=-1.9,-1.15
    dem=land.Relief(LA,LO,450,hill=True); ax=np.arange(-444,445,12.); pins=[]
    park=Polygon([(-452,-452),(-452,-180),(-380,-95),(-300,60),(-245,112),(-160,72),(-85,42),(0,20),(100,14),(165,8),(240,-22),(310,-62),(452,-170),(452,-452)])
    for x in ax:
        for y in ax:
            p=Point(x,y)
            if not park.buffer(9).contains(p): h=float(dem.at(x,y)); pins.append([float(x),float(y),round(float(np.clip(h,-.4,1.2)) if y<330 and park.distance(p)<120 else h,2)]); continue
            e=river.exterior.distance(p) if river.geom_type=='Polygon' else min(g.exterior.distance(p) for g in river.geoms); wet=river.contains(p)
            z=SH if wet or e<8 else min(0.,SH+(e-8)*.11); q=(np.array([x,y])-PG); a=np.radians(14.9); q=np.array([q[0]*np.cos(a)-q[1]*np.sin(a),q[0]*np.sin(a)+q[1]*np.cos(a)])
            if -58<q[0]<30 and -24<q[1]<26: z=-.45
            elif -72<q[0]<=-44 and abs(q[1])<24: z=-.45
            pins.append([float(x),float(y),round(z,2)])
    works=[]; W_=lambda id,name,make,at_,zz,turn=-90,far={},**a:works.append(dict(far,id='na-'+id,name=name,make=make,at=[round(float(v),2) for v in at_],turn=round(float(turn),2),z=zz,args=a,clear=False))
    for k in('NE','NW','S'): W_('petal'+k.lower(),'','iris_petal',O,.03,far=dict(r=52),which=k)
    W_('centre','방문자센터','crescent_hall',VC,.02,far=dict(r=62)); from gatefit import atx; W_('court','','palace_garden',PG,.02,turn=-90-14.9,far=dict(r=60),wall=[19.,round(float(atx(1062,440,19.)[0]),1),round(float(atx(850,440,19.)[0])+5,1)],clumps=[[n_,x,round(float(atx(u,880,x)[0]),2),k,hh] for n_,x,u,k,hh in(('azalea',-24.6,590,.74,1.18),('azalea',-24.8,690,.5,.95),('azalea',-24.5,870,.70,1.2),('azalea',-24.3,960,.42,.8),('young',-26.6,1290,.62,1.3),('young',-26.9,1430,.66,1.2),('young',-26.7,1570,.66,1.5),('young',-26.5,1740,.7,1.65),('young',-22.8,1050,.5,.62),('young',-22.7,180,.36,.5))]); al=np.radians(-14.9); loc=lambda x,y:PG+np.array([x*np.cos(al)-y*np.sin(al),x*np.sin(al)+y*np.cos(al)]); W_('jeong','','crossed_pavilion',loc(14.9,1.9),.02,turn=-90-14.9,far=dict(r=24),post=.85); W_('mun','','palace_gate',loc(-20.2,2.65),.0,turn=-14.9,far=dict(r=14))
    # 궁궐정원: 사진(w3/06)을 푼 카메라(palcam4)로 읽은 자리. 물풀 무리, 물가의 풀, 누운 소나무, 뒤편의 키 큰 소나무
    from gatefit import atz,atx; pw=lambda u,v:[round(float(s),2) for s in atz(u,v,-.36)]; PD=[]
    for u,v,du,dv,k in((800,590,120,22,9),(780,690,150,45,7),(1010,735,110,28,8),(1130,705,60,14,9),(1370,725,80,22,9),(1400,780,90,16,7),(1670,600,120,14,6),(1750,567,60,8,16),(1640,680,40,10,9),(1560,690,70,40,3),(900,540,110,16,5),(1420,600,60,20,3)): x,y=pw(u,v); PD.append([x,y,round(abs(pw(u,v-dv)[0]-pw(u,v+dv)[0])/2,2),round(abs(pw(u-du,v)[1]-pw(u+du,v)[1])/2,2),k])
    W_('lotus','','floating_leaves',PG,-.345,turn=-90-14.9,far=dict(r=16),patches=PD,stands=[[*pw(1362,776),.34,.62,'limetuft'],[*pw(885,508),.8,1.0,'culm'],[*pw(1560,535),.8,1.1,'culm'],[*pw(1620,540),.6,1.,'culm'],[*pw(800,505),.5,.8,'culm'],[*pw(1100,505),.35,.5,'limetuft']])
    W_('pine','','leaning_pine',loc(1.1,2.9),.5,turn=-90-14.9,far=dict(r=26))
    tall=[]
    for u,x,k in((435,50,1.36),(545,42,1.28),(612,55,1.42),(690,40,1.2),(752,36,1.0),(965,50,1.42),(1040,42,1.4),(1165,48,1.34),(1305,44,1.36),(1440,52,1.42),(1482,37,1.34),(1575,40,1.36),(1645,54,1.42),(1765,46,1.3),(860,60,1.3)): y=float(atx(u,300,x)[0]); tall.append((*loc(x,y),k))
    # 주차장: 태양광 지붕 줄과 세워 둔 차
    c=np.array([-250.,-8.]); s2=np.sqrt(.5); pt=lambda q,p:np.array([(q+p)*s2,(q-p)*s2]); rows=[]; sol=[]
    for p,w,q0,q1 in((-239,8,-273,-232),(-239,8,-227,-177),(-225.5,14,-290,-231),(-225.5,14,-228,-178),(-208.5,14,-305,-231),(-208.5,14,-228,-178),(-187.5,13.5,-310,-231),(-187.5,13.5,-228,-176),(-148,14,-262,-177),(-130,14,-240,-176),(-110.5,13,-222,-177),(-221,9,-162,-120),(-206,14,-162,-118),(-188,13,-162,-114),(-147,13,-162,-101),(-129.5,14,-162,-100),(-111,13,-161,-97),(-94.5,13,-160,-93)):
        a,b=pt(q0,p)-c,pt(q1,p)-c; sol.append([round(float(a[0]),1),round(float(a[1]),1),0.,round(float(b[0]),1),round(float(b[1]),1),0.,w])
        for sd in((1,-1) if w>10 else (1,)): rows.append([round(float(a[0]),1),round(float(a[1]),1),0.,round(float(b[0]),1),round(float(b[1]),1),0.,5.,2.5,.45,'car',sd])
    for a,b,w in(((-180,57),(-136,26),6.),((-233,-86),(-187,-67),7.)): a,b=np.array(a)-c,np.array(b)-c; sol.append([*map(float,a),0.,*map(float,b),0.,w])
    for a,b,dp,sh,k,sd in(((-318,-80),(-246,-8),5.,.5,'car',-1),((-232,6),(-196,42),5.,.5,'car',-1),((-318,-94),(-236,-93),5.,.7,'car',-1),((-316,-126),(-250,-126),11.,.3,'coach',1),((-222,-69),(-196,-56),5.,.9,'car',1),((-160,-56),(-138,-28),5.,.8,'car',1)): a,b=np.array(a,float)-c,np.array(b,float)-c; rows.append([*map(float,a),0.,*map(float,b),0.,dp,2.5 if k=='car' else 3.6,sh,k,sd])
    W_('solar','','solarpark',c,.03,far=dict(r=120),rows=rows,roofs=[[round(float(v),1) for v in(a[0],a[1],a[3],a[4],a[6])] for a in sol])
    # 길과 바닥: 온실과 방문자센터 둘레는 회색 블록, 남쪽 정원 길은 흙빛 포장
    poly=lambda *q:Polygon(q).buffer(0); ln=lambda w,*q:LineString(q).buffer(w/2,cap_style=2,join_style=1); lines={k:[p for p in d['paths'] if p['kind']==k] for k in('path','footway','steps')}
    inside=lambda p:park.contains(LineString(R_(p['line'])).centroid); centre=lambda p:np.array(LineString(R_(p['line'])).centroid.coords[0]); cold=lambda p:(lambda c:(c[1]>-205 and c[0]>60) or c[1]>-98)(centre(p)); allp=[p for k in lines for p in lines[k] if inside(p)]; glass=Point(O).buffer(28).union(unary_union([Polygon(bd[W+'1113226921'])]))
    lane=lambda ps,w:unary_union([LineString(R_(p['line'])).buffer(w) for p in ps] or [Point(0,0).buffer(.1)]); wide={k for k in()}
    grey=unary_union([lane([p for p in allp if cold(p)],1.7),poly((-16,-8),(12,-6),(24,-16),(27,-40),(0,-45),(-35,-43),(-46,-28),(-30,-16)),ln(5.5,(-38,28),(-14,-6)),ln(10,(4,22),(2,-8)),ln(5.,(48,19),(22,-18)),ln(4.6,(98,18),(92,-2),(80,-22),(62,-34)),ln(3.,(-80,4),(-52,-10),(-32,-20)),ln(6.,(-118,-62),(-62,-50),(-32,-42)),
        ln(5.2,(-168,-91.5),(132,-91.5)),poly((-25,-93),(-1,-93),(-1,-76),(-25,-78)),ln(5.6,(-14,-94),(-14,-182)),poly((120,-86),(140,-84),(146,-112),(158,-121),(178,-119),(182,-140),(173,-160),(176,-184),(184,-191),(166,-199),(158,-186),(160,-166),(152,-142),(138,-118),(132,-99)),poly((176,-182),(200,-190),(228,-186),(240,-168),(234,-140),(232,-126),(262,-125),(254,-138),(256,-166),(266,-180),(262,-190),(240,-192),(214,-206),(200,-208),(178,-196)).difference(poly((186,-188),(206,-188),(236,-176),(252,-186),(212,-202))),
        ln(9.,(262,-180),(284,-206)),ln(7.,(184,-44),(192,-41),(228,-41),(240,-47)),ln(5.,(168,-43),(186,-46),(186,-70)),poly((280,-98),(316,-94),(316,-103),(280,-103))]).intersection(park).difference(river.buffer(1.))
    tan=unary_union([lane([p for p in allp if not cold(p)],1.65),poly((-95,-262),(-78,-256),(-62,-262),(-74,-280),(-92,-276)),poly((-135,-292),(-112,-288),(-98,-282),(-92,-292),(-104,-300),(-128,-300)),poly((-16,-314),(0,-312),(4,-322),(16,-322),(18,-334),(2,-338),(0,-358),(-6,-358),(-6,-334),(-16,-334)),poly((-152,-372),(-128,-372),(-128,-400),(-152,-400)),poly((-194,-412),(-130,-412),(-130,-446),(-194,-446)),poly((-240,-142),(-220,-142),(-212,-156),(-238,-152)),poly((-330,-322),(-322,-340),(-300,-330),(-312,-318)),poly((-72,-166),(-50,-180),(-56,-182),(-98,-182))]).intersection(park).difference(river.buffer(.8)).difference(grey.buffer(.1))
    road=unary_union([LineString(R_(p['line'])).buffer(3.2) for p in d['paths'] if p['kind']=='service']); apron=poly((-46,-178),(-6,-184),(22,-180),(44,-196),(64,-212),(40,-206),(14,-194),(-10,-200),(-34,-190)); court=Polygon([loc(*q) for q in((-54,-22),(-54,19),(19,21),(26,12),(26,-6),(19,-20),(-19,-22))]); tan=tan.difference(court.buffer(.1)).difference(road)
    cut=lambda g:[v for v in getattr(g,'geoms',[g]) if v.geom_type=='Polygon' and v.area>6]; flat=lambda g,m,**k:[dict(k,ring=rr(v.simplify(.3).exterior.coords[:-1]),mat=m,sharp=1) for v in cut(g)]
    def holed(g,m,**k):
        out=[]
        for v in cut(g):
            if not v.interiors: out+=flat(v,m,**k); continue
            x0,y0,x1,y1=v.bounds; xs=sorted({x0-1,x1+1,*[Polygon(h).centroid.x for h in v.interiors if Polygon(h).area>3]})
            if len(xs)==2: out+=flat(Polygon(v.exterior),m,**k); continue
            for a,b in zip(xs[:-1],xs[1:]):
                for w in cut(v.intersection(rect(a,y0-1,b,y1+1))): out+=flat(w,m,**k) if not [h for h in w.interiors if Polygon(h).area>3] else holed(w,m,**k)
        return out
    grey=grey.simplify(.35); tan=tan.simplify(.35); great=poly((2,-97),(122,-97),(134,-106),(146,-122),(156,-146),(157,-170),(148,-184),(120,-196),(92,-204),(68,-198),(44,-184),(14,-176),(4,-160)).buffer(-1.5).buffer(1.5)
    beds=flat(great,'lawn',up=.05)+holed(grey.difference(road),'parkblock',up=.07)+flat(unary_union([ln(.45,(-166,-93.2),(-20,-93.2)),ln(.45,(-8,-93.2),(128,-93.2)),ln(.45,(-14,-99),(-14,-180))]),'guideblock',up=.09)+holed(tan,'pavesand',up=.07)+flat(apron.difference(grey),'asphaltgrey' if False else 'greygravel',up=.06)
    # 나무
    rng=np.random.default_rng(2020); tr=[]; busy=unary_union([poly((66,-226),(140,-226),(160,-188),(120,-190),(70,-198)),grey.buffer(1.),tan.buffer(1.),road.buffer(1.2),apron,river.buffer(3.),court.buffer(1.),glass.buffer(5.),great.buffer(-2.),Polygon([(-376,-30),(-300,52),(-243,84),(-118,8),(-160,-62),(-215,-100),(-330,-104)]).buffer(3),*[Polygon(b).buffer(4) for b in bd.values()],Polygon(R_(next(b for b in d['buildings'] if b['osm']==W+'899373339')['ring'])).buffer(9)])
    at_=[]; cT=loc(46,0)
    for i,(x,y,k) in enumerate(tall):
        for d_ in(0,2,-2,4,-4,6,-6,8,-8):
            v=np.array([x,y])+d_*np.array([np.cos(al),np.sin(al)])
            if not busy.contains(Point(v)): at_.append([round(float(v[0]-cT[0]),2),round(float(v[1]-cT[1]),2),0.,i*77.,k]); break
    print('tall pines',len(at_),'of',len(tall)); W_('tallpine','','tallpines',cT,.0,far=dict(r=26),at=at_); busy=unary_union([busy,*[Point(a[0]+cT[0],a[1]+cT[1]).buffer(2.6) for a in at_]])
    def put(x,y,kind,k,gap):
        if all((x-a)**2+(y-b)**2>gap*gap for a,b,*_ in tr): tr.append([round(float(x),1),round(float(y),1),kind,round(float(k*(1.42 if kind=='broadleaved' else 1.2)),2)]); return True
    def grove(n,P_,k0,k1,gap,kind='broadleaved',free=True):
        P_=P_.difference(busy) if free else P_
        if P_.is_empty: return
        x0,y0,x1,y1=P_.bounds
        for _ in range(n*40):
            if n<=0: break
            x,y=rng.uniform(x0,x1),rng.uniform(y0,y1)
            if P_.contains(Point(x,y)) and put(x,y,kind,rng.uniform(k0,k1),gap): n-=1
    c_=lambda x,y,r:Point(x,y).buffer(r); N='needleleaved'
    grove(46,rect(-30,-172,-18,-97),.42,.62,3.6,N); grove(56,rect(-9,-172,9,-97),.42,.66,3.6,N,False); grove(20,c_(-80,-22,13),.5,.72,4.2,N); grove(18,c_(-112,-40,13),.5,.72,4.4,N); grove(7,c_(-20,14,9),.45,.65,4.5,N); grove(14,c_(58,8,14),.42,.6,4.2); grove(14,c_(26,4,9),.4,.55,4.2);
    grove(14,poly((18,-180),(56,-178),(74,-196),(50,-200)),.30,.44,5.,'broadleaved',False); [put(x,y,K_,s_,1.5) for x,y,K_,s_ in((121,-195,'broadleaved',.20),(133,-191,'broadleaved',.30),(146,-190,'broadleaved',.28),(152,-183,N,.30),(84,-199,'broadleaved',.16),(140,-205,N,.28))]; grove(34,poly((60,-215),(190,-198),(260,-190),(262,-206),(200,-240),(120,-262),(70,-236)),.36,.56,5.); grove(16,poly((186,-190),(206,-190),(236,-178),(250,-186),(212,-201)),.26,.4,4.); grove(26,c_(125,-52,30),.28,.44,5.); grove(40,poly((262,-106),(312,-106),(310,-138),(280,-166),(258,-170)),.26,.44,4.5); grove(26,poly((285,-170),(315,-130),(318,-160),(306,-190),(286,-190)),.3,.5,4.,N)
    [put(*loc(*v[:2]),'broadleaved',v[2],1.5) for v in((27.,float(atx(965,300,27.)[0]),.62),(30.,float(atx(1700,300,30.)[0]),.40),(24.,float(atx(1620,300,24.)[0]),.36),(33.,float(atx(820,300,33.)[0]),.5),(31.,float(atx(740,300,31.)[0]),.46))]
    isl=poly((-232,-250),(-215,-212),(-140,-204),(-60,-218),(-40,-245),(-50,-280),(-100,-285),(-130,-292),(-190,-290)); grove(110,isl,.40,.66,5.2,N); grove(70,isl,.36,.58,5.); grove(20,Polygon([loc(*q) for q in((-58,-26),(-58,24),(-54,24),(-54,-26))]),.5,.7,4.5,N)
    grove(150,poly((-30,-250),(20,-252),(110,-320),(190,-330),(235,-290),(235,-350),(180,-420),(80,-370),(10,-365),(-40,-330),(-60,-300)),.36,.6,6.); grove(60,poly((-40,-330),(-20,-300),(60,-340),(100,-350),(10,-362)),.42,.66,5.,N); grove(150,poly((-440,-140),(-340,-150),(-290,-175),(-300,-300),(-440,-330)),.34,.56,6.5); grove(200,poly((-350,-300),(-200,-310),(-150,-350),(-130,-380),(-230,-440),(-360,-440)),.38,.62,5.5); grove(60,poly((-350,-300),(-200,-310),(-210,-400),(-330,-430)),.45,.66,5.5,N); grove(60,poly((230,-215),(340,-250),(300,-330),(410,-420),(300,-440),(260,-360),(250,-260)),.36,.58,6.); grove(40,poly((-60,-330),(-45,-350),(-70,-440),(20,-440),(160,-430),(220,-330),(120,-350),(10,-368)),.34,.55,7.)
    grove(70,poly((-380,-100),(-340,-110),(-240,-136),(-170,-124),(-260,-150),(-360,-190),(-440,-170)),.4,.66,5.5); grove(34,poly((-245,84),(-180,62),(-118,20),(-124,40),(-180,74),(-240,104)),.4,.6,5.)
    for p in d['paths']:   # 차도 안쪽 가로수
        if p['osm']!=W+'899373331': continue
        l=LineString(R_(p['line']))
        for o in(-6.5,6.5):
            g=l.parallel_offset(abs(o),'left' if o>0 else 'right')
            for g in getattr(g,'geoms',[g]):
                for s in np.arange(5,g.length,10.):
                    c=g.interpolate(s)
                    if park.contains(c) and not unary_union([grey,tan,river.buffer(2),apron]).contains(c): put(c.x,c.y,'broadleaved',rng.uniform(.40,.56),6.)
    q=np.array([(128.4,-121),(133,-124),(136,-128),(139,-132),(142,-136),(145,-140),(147.5,-144),(150,-148),(152.5,-152),(130,-128),(133.5,-132.5)]); c=q.mean(0); W_('shade','','sunshades',c,.06,far=dict(r=24),spots=[[round(float(x),1),round(float(y),1),0.,float(i*47%360)] for i,(x,y) in enumerate(q-c)],mat='creampaint')
    fl=[]; c=np.array([95.,-91.])
    for i,x in enumerate(np.arange(60,128,7.)):
        for y0,y1,o in((-96.9,-94.9,0),(-88.1,-86.1,1)):
            if (88<x+3<100 or 108<x+3<118) and o: continue
            fl.append([rr(np.array([(x,y0),(x+6.6,y0),(x+6.6,y1),(x,y1)])-c),('bloomw','bloomv','bloomp')[(i+o)%3]])
    W_('mums','','flowerbeds',c,.0,far=dict(r=40),beds=fl)
    import bedplan as bp; c=np.array([110.,-208.]); loc2=lambda v:[round(float(v[0]-c[0]),2),round(float(v[1]-c[1]),2)]   # 사진에서 읽은 꽃 무리의 자리
    W_('border','','bedding',c,.0,far=dict(r=24),ring=[loc2(v) for v in bp.RING],drifts=[[k,[loc2(bp.ground(u,v)) for u,v in z]] for k,z in bp.DRIFT],spires=[[*loc2(v),*v[2:]] for v in bp.SPIRES],tufts=[[*loc2(v),*v[2:]] for v in bp.TUFTS])
    # 온실과 방문자센터 둘레의 관목 화단, 산책로 가로등
    open_=lambda g:g.difference(unary_union([grey.buffer(.5),tan.buffer(.5),road.buffer(1.5),glass.buffer(2.),river.buffer(4.)]+[Polygon(b).buffer(1.5) for b in bd.values()]))
    for k_,(g,sd) in enumerate(((poly((234,-130),(250,-136),(252,-158),(244,-172),(236,-160),(240,-140)),3),(poly((258,-130),(276,-122),(292,-128),(290,-146),(270,-168),(258,-166)),4),(poly((188,-189),(206,-189),(234,-177),(250,-186),(212,-201)),5),(poly((-96,-86),(-44,-86),(-44,-64),(-96,-60)),6),(poly((26,-84),(70,-84),(74,-64),(60,-48),(40,-62)),8),(poly((104,-84),(118,-84),(140,-60),(130,-40),(104,-44)),9))):
        for j,v in enumerate(cut(open_(g))):
            if v.area<40: continue
            v=Polygon(v.exterior).simplify(.4); c=np.array(v.centroid.coords[0]).round(1); W_(f'shrub{k_}{j}','','mixed_border',c,.0,far=dict(r=34),ring=rr(np.array(v.exterior.coords[:-1])-c),seed=sd,cell=4.6,shrubs=True)
    c=np.array([112.,-101.]); W_('hedge','','mixed_border',c,.0,far=dict(r=22),seed=12,cell=3.,shrubs=True,spires=[[float(x-112),float(y+101),h] for x,y,h in((104.5,-99.6,5.4),(108.2,-100.4,6.2),(109.3,-101.3,5.6),(110.1,-100.2,6.6),(111.2,-101.2,5.2),(118.,-99.8,4.6),(125.,-100.3,5.))],ring=rr(np.array([(97,-97.6),(128,-97.6),(129.5,-101),(122,-103.4),(108,-104.2),(99,-102)],float)-c))
    c=np.array([0.,-91.]); W_('lamps','','lampposts',c,.0,far=dict(r=170),at=[[float(x),y,4.6,0] for x in range(-150,130,28) for y in((-4.3,) if x%56 else (3.4,)) if not -24<x<2]+[[-18.5,float(y),4.6,0] for y in(-22,-48,-74)])
    # 청류지원 물가
    rim=rect(-447,-447,447,447); wet=[g.buffer(1.).buffer(-1.) for g in cut(river.intersection(rim))]; decks=[]; print('water',[(int(g.area),len(g.interiors)) for g in wet])
    decks.append(dict(ring=rr([loc(*q) for q in((-12.4,-12.9),(12.4,-12.9),(12.4,12.9),(-12.4,12.9))]),z=-1.1,wall='none'))
    for k_,g in enumerate(wet):
        g=g.simplify(.15); pieces=[g]
        decks+=[dict(ring=rr(h.exterior.coords[:-1]),z=WAT,wall='none') for h in ([g] if not g.interiors else cut(unary_union([g])))]
        for j,e in enumerate([g.exterior,*g.interiors]):
            l=LineString(e.coords if e.is_ccw==(j>0) else list(e.coords)[::-1]); n=int(l.length/3.); q=np.array([l.interpolate(i/n,normalized=True).coords[0] for i in range(n)]); off=np.abs(q).max(1)>444; s0=int(np.flatnonzero(off)[0]) if off.any() else 0; q=np.roll(q,-s0,0); off=np.roll(off,-s0); i=0; c=0
            while i<n:
                m=i
                while m<n and not off[m] and m-i<52: m+=1
                if m-i>2: p=q[np.arange(i,min(m+1,n+1))%n]; a=p.mean(0); W_(f'bank{k_}{j}{c}','','meadowbank',a,WAT,far=dict(r=85),path=[[round(float(x),2),round(float(y),2)] for x,y in p-a],top=round(SH-WAT,2),kind='grass',seed=c+1,reedy=.30); c+=1
                i=max(m,i+1)
    print('banks',sum('bank' in w['id'] for w in works),'trees',len(tr),'beds',len(beds),'pins',len(pins))
    hall_=lambda id,name,at_,zz,r,**sp:W_(id,name,'hall',at_,zz,turn=-14.9,far=dict(r=r),spec=sp)
    hall_('ru','솔찬루',loc(-41.,2.5),3.24,14,w=16.6,d=8.4,nx=5,ny=3,roof='pal',paint='plain',floor=3.3,below='OWWWO',front='ODDDO',back='ODDDO',side='OOO',col=6.5,base=.7,over=2.6,orn=2,steps=0,stair=1)
    hall_('dang','',(-160.5,-424.4),.1,15,w=21.6,d=7.6,nx=7,ny=2,roof='pal',paint='plain',front='ODDDDDO',back='WWWWWWW',side='W',col=3.0,base=.6,over=1.7,orn=0,steps=0,stair=1); works[-1].update(beyond=10,turn=-90); hall_('haeng','',(-160.6,-444.2),.1,18,w=33.,d=4.6,nx=11,ny=1,roof='pal',paint='plain',front='WDWDDWDDWDW',back='WWWWWWWWWWW',side='W',col=2.7,base=.45,over=1.2,orn=0,steps=0,stair=1); works[-1].update(beyond=10,turn=90)
    W_('dam','','stone_wall',(-160.,-430.),.0,far=dict(r=34,beyond=10),h=1.7,paths=[[[-4.,17.6],[-29.,17.6],[-29.,-17.]],[[3.,17.6],[29.,17.6],[29.,-17.]]])
    gone=[W+k for k in('899373339','1113226921','1204584118','1120298275','1120298276')]+[p['osm'] for p in allp]
    L=json.load(open('landmarks.json')); k=111320*np.cos(np.radians(LA))
    for l in L:
        if l['id']=='four-seasons-glasshouse': l.clear(); l.update({'id':'four-seasons-glasshouse','name':'사계절온실','make':'iris_hall','args':{},'turn':-90,'flat':0,'z':.03,'clear':False,'skip':[W+'1113226921'],'lat':round(LA+O[1]/110574,7),'lon':round(LO+O[0]/k,7)})
    open('landmarks.json','w').write('[\n'+',\n'.join(json.dumps(l,ensure_ascii=False) for l in L)+'\n]\n')
    D_=dict(name='국립세종수목원',decks=decks,origin=dict(lat=LA,lon=LO),precinct=[],style='sa',soil=False,face=-90,only=['named'],skip=gone,halls={},extra=[],zones=[[[200,-116],[216,-116],[216,-100],[200,-100]]],pins=pins,lawn=[],slab=[],woods=[],trees=tr,works=works); save('국립세종수목원','sejong-arboretum',D_)
    site(S_,main='four-seasons-glasshouse',view=[330.,-250.,60.,205.,-112.,8.],infill=False,hill=True,still=True,beds=beds,mown=True,reeds=[],pondtone=[1.3,.95,.55])
def kkotji():
    """꽃지: 썰물 때의 바닥과 두 바위. 자리와 높이는 seastacks.py 에 있다"""
    import seastacks as K, land
    from shapely.geometry import Polygon,Point,LineString
    from shapely.ops import unary_union
    from shapely.geometry.polygon import orient
    from shapely import contains_xy,distance,points
    from skimage import measure
    S_='tour-126695'; LA,LO=36.501137,126.332976; rr=lambda q:[[round(float(a),1) for a in v] for v in q]; W='way/'
    dem=land.Relief(LA,LO,450,hill=True); ax=np.arange(-450,451,12.); X,Y=np.meshgrid(ax,ax,indexing='ij'); q=np.c_[X.ravel(),Y.ravel()]
    wet=Polygon(K.LAND.tolist()+K.OPEN.tolist()).buffer(0); z=K.shape(*q.T)[0]; inside=contains_xy(wet,*q.T); lo=np.min([K.shape(q[:,0]+a,q[:,1]+b)[0] for a in(-9,0,9) for b in(-9,0,9)],0); up=dem.at(*q.T); shore=LineString(K.LAND); d=distance(shore,points(q)); big=Polygon(K.BIG).buffer(0)
    h=np.where(inside,np.maximum(np.minimum(lo,z)-.8,0.),np.maximum(up+2.6,np.where(d<70,7.4,6.6))); land_=~inside&(q[:,0]>-260); h=np.where(~inside&(q[:,0]<K.LAND[0,0]-4),0.,h)
    on=contains_xy(big,*q.T); h=np.where(on,1.2,h); import landmarks, bangpoquay as Q; deck=unary_union([Polygon(v).buffer(0) for v in Q.DECKS]); dd=distance(deck,points(q)); near_shore=~inside&(d<7.5)&(dd<15); h=np.where(dd<.01,np.minimum(h,7.05),h); h=np.where(near_shore,-3.,h); h=np.where(inside&(d<17)&(q[:,0]>-60),-9.,h); pins=[[float(a),float(b),round(float(c),2)] for (a,b),c in zip(q,h)]
    # 바다: 바닥이 수면보다 낮은 곳. 물가의 선은 바닥과 수면이 만나는 데서 저절로 생긴다
    g=np.arange(-510,511,6.); GX,GY=np.meshgrid(g,g,indexing='ij'); gz=K.shape(GX,GY)[0].reshape(GX.shape); far_=~contains_xy(wet.buffer(1),GX.ravel(),GY.ravel()).reshape(GX.shape); gz=np.where(far_,np.where((GX<-330)|(GY<-360)&(GX<10)|(GX<K.LAND[0,0]-9)&(GY>120),-2.,5.),gz); gz=np.pad(gz,1,constant_values=9.); sea=[]
    for c in measure.find_contours(gz,.45):
        p=Polygon(-510+(c-1)*6.).buffer(0)
        if p.area>6000: sea.append(Polygon(max(getattr(p,'geoms',[p]),key=lambda v:v.area).exterior).simplify(1.2))
    print('sea',[int(s.area) for s in sea])
    works=[]; W_=lambda id,name,make,at_,zz,turn=-90,far={},**a:works.append(dict(far,id='kj-'+id,name=name,make=make,at=[round(float(v),2) for v in at_],turn=round(float(turn),2),z=zz,args=a,clear=False))
    for i,(c,r) in enumerate((((-296.,20.),28),((-195.,20.),62),((-86.,20.),70))): W_(f'reef{i}','','tideflat',c,0.,far=dict(r=r),piece=i,at=list(c))
    W_('halmiwood','','halmi',K.SAT[:2],0.,far=dict(r=26),part=1,at=list(K.SAT[:2])); W_('flats','','tideflat',(0.,0.),0.,piece=3); W_('bridge','꽃다리','rustarch',(294.3,273.),0.,turn=42.,far=dict(r=40)); W_('mole','','bangpomole',(-250.,330.),0.,far=dict(r=90,beyond=60),at=[-250.,330.]); 
    # 벽 밑으로 뒤쪽 땅이 비어져 나온 자리: 그곳에 콘크리트 단을 둔다
    H_=h.reshape(X.shape); gx=np.arange(-60,445,1.9); PX,PY=(v.ravel() for v in np.meshgrid(gx,gx,indexing='ij')); ok=contains_xy(wet,PX,PY)&~contains_xy(Polygon(K.DECK).buffer(0),PX,PY)&~contains_xy(deck.buffer(1.),PX,PY)&(distance(shore,points(np.c_[PX,PY]))<22); PX,PY=PX[ok],PY[ok]; i,j=((PX+450)//12).astype(int),((PY+450)//12).astype(int); u,v=(PX+450)/12-i,(PY+450)/12-j
    T1=np.where(u>v,H_[i,j]+u*(H_[i+1,j]-H_[i,j])+v*(H_[i+1,j+1]-H_[i+1,j]),H_[i,j]+v*(H_[i,j+1]-H_[i,j])+u*(H_[i+1,j+1]-H_[i,j+1])); T2=np.where(u+v<1,H_[i,j]+u*(H_[i+1,j]-H_[i,j])+v*(H_[i,j+1]-H_[i,j]),H_[i+1,j+1]+(1-u)*(H_[i,j+1]-H_[i+1,j+1])+(1-v)*(H_[i+1,j]-H_[i+1,j+1])); tz=np.maximum(T1,T2); k=(tz>K.shape(PX,PY)[0]-.3)&(tz<7.6); from scipy.cluster.hierarchy import fcluster,linkage; from shapely.geometry import MultiPoint; Q_=np.c_[PX[k],PY[k]]; cl=fcluster(linkage(Q_,'single'),4.,'distance'); heap=[rr(np.array(orient(MultiPoint(Q_[cl==c]).convex_hull.buffer(1.1,join_style=2).simplify(.6)).exterior.coords)[:-1]) for c in set(cl) if (cl==c).sum()>=5]; print('heap',[(len(q),np.mean(q,0).round().tolist()) for q in heap])
    W_('terrace','','seaside',(160.,130.),0.,far=dict(r=90),at=[160.,130.],heap=heap); W_('port','','bangpo',(230.,340.),0.,far=dict(r=80),at=[230.,340.]); grove=[[round(float(x),1),round(float(y),1),round(float(h[np.hypot(q[:,0]-x,q[:,1]-y).argmin()]),2),round(8.+2.6*((n*37)%10)/10,1)] for n,(x,y) in enumerate(K.scatter(Polygon(Q.at_([(1110,1235),(1222,1200),(1212,1290),(1110,1470),(1076,1600),(1010,1606),(945,1530),(912,1440),(965,1345)])),6.,61))]; W_('quay','','quayside',(290.,285.),0.,far=dict(r=95),at=[290.,285.],grove=grove); W_('inn','','quayinn',Q.at_([760.,622.]),Q.TOP,turn=-125.4,far=dict(r=24)); W_('fish','','fishhall',Q.at_([955.,458.]),Q.TOP,turn=-42.,far=dict(r=30)); W_('tier','','tierhouse',Q.at_([190.,425.]),Q.TOP,turn=-113.,far=dict(r=20)); W_('skerry','','farreef',(-700.,80.),0.,far=dict(r=135,beyond=420))
    B_=[(355,430,5,'orangepaint'),(355,418,4,'bluepaint'),(353,406,8,'cleanwhite'),(347,392,-16,'bluepaint'),(337,374,-34,'mintpaint'),(329,366,-36,'orangepaint')]; W_('boats','','fishingboats',(345.,398.),0.,far=dict(r=30),at=[[x-345.,y-398.,round(float(K.shape(x,y)[0][0])+.35,2),a,10.5,c] for x,y,a,c in B_]); W_('offing','','fishingboats',(-410.,-20.),0.,far=dict(r=60,beyond=60),at=[[15.,-58.,0.,200.,9.,'bluepaint'],[-25.,62.,0.,20.,9.,'cleanwhite']])
    # 물가: 바닥이 수면과 만나는 선을 따라 잔물결
    g2=np.arange(-444,445,4.); AX,AY=np.meshgrid(g2,g2,indexing='ij'); az=K.shape(AX,AY)[0].reshape(AX.shape); az=np.where(contains_xy(wet,AX.ravel(),AY.ravel()).reshape(AX.shape),az,-2.); lines=[]; belts=[]
    for c in measure.find_contours(az,.06):
        p=-444+c*4.; ok=(distance(shore,points(p))>25)&~contains_xy(Polygon(K.REEF).buffer(9),*p.T); k=np.flatnonzero(np.diff(np.r_[0,ok,0])); runs=[p[a:b] for a,b in zip(k[::2],k[1::2]) if b-a>40]
        for p in runs:
            p=np.array(LineString(p).simplify(1.).coords); u=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))]; n=max(8,int(u[-1]/9)); p=np.c_[np.interp(np.linspace(0,u[-1],n),u,p[:,0]),np.interp(np.linspace(0,u[-1],n),u,p[:,1])]; d=np.gradient(p,axis=0); N=np.c_[d[:,1],-d[:,0]]; N/=np.linalg.norm(N,axis=1)[:,None]
            if np.median(K.shape(*(p+N*8).T)[0]-K.shape(*(p-N*8).T)[0])>0: p=p[::-1]; N=-N[::-1]; N=-np.c_[np.gradient(p,axis=0)[:,1],-np.gradient(p,axis=0)[:,0]]*-1; N/=np.linalg.norm(N,axis=1)[:,None]
            onreef=np.mean(contains_xy(Polygon(K.REEF).buffer(14),*p.T)); lines.append(dict(p=rr(p+N*.7),w=2.2,z=.10,bow=1.8)); u=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))][-1]
            turn_=lambda m:abs(np.diff(np.unwrap([np.arctan2(*(p[min(len(p)-1,int((m+e)/u*(len(p)-1))+1)]-p[max(0,int((m+e)/u*(len(p)-1))-1)])[::-1]) for e in(-38,38)]))[0]) if 10<m<u-10 else 9.
            if u>120: r=np.random.default_rng(int(u)); belts.append(dict(line=rr(p),lobes=[[float(m),float(l),float(nr),float(wd),float(kk)] for m,l,nr,wd,kk in zip(np.arange(28,u-14,46.)+r.uniform(-14,14,len(np.arange(28,u-14,46.))),r.uniform(50,105,99),r.uniform(3,9,99),r.uniform(8,15,99),r.uniform(.2,.6,99)) if turn_(m)<.75],z=.13))
    print('surf',[len(l['p']) for l in lines]); W_('surf','','swash',(0.,0.),0.,lines=lines); [W_(f'belt{i}','','surfbelt',(0.,0.),0.,**b) for i,b in enumerate(belts)]; zl=lambda x,y:float(h[np.hypot(q[:,0]-x,q[:,1]-y).argmin()]); cars=[]
    for k in range(0,9,2): a=K.near_([(1216+(k%2)*6,748+13*k)])[0]; b=K.near_([(1395-(k%3)*12,724+13*k)])[0]; cars.append([*map(float,a),*map(float,b),round(max(zl(*a),zl(*b))+.05,2),83.,.40])
    for k,(x0,y0,x1,y1) in enumerate([(1040,610,1052,735),(1052,612,1066,742),(1094,598,1128,690)]): a=K.near_([(x0,y0)])[0]; b=K.near_([(x1,y1)])[0]; cars.append([*map(float,a),*map(float,b),round(zl(*((a+b)/2))+.05,2),8.,.3])
    for a,b,hd,k in(((305,566),(742,748),66.7,.72),((730,1290),(955,1132),125.,.66),((1018,631),(1088,531),145.,.5),((470,470),(640,540),66.7,.35)): a,b=Q.at_(a),Q.at_(b); cars.append([*map(float,a),*map(float,b),Q.TOP+.03,hd,k])
    W_('cars','','parkedcars',(0.,0.),0.,rows=cars)
    print('pins',len(pins))
    L=open('landmarks.json').read().split('\n'); k=111320*np.cos(np.radians(LA))   # 한 줄에 한 항목인 파일이라 두 줄만 바꾼다
    for n,l in enumerate(L):
        for id_,name,c,r_ in(('halmi','할미바위',K.SAT,26),('harabi','할아비바위',K.BAT,38)):
            if l.startswith('{"id": "%s"'%id_): L[n]=json.dumps({'id':id_,'name':name,'make':id_,'args':{},'r':r_,'turn':-90,'flat':0,'z':0.,'clear':False,'lat':round(LA+c[1]/110574,7),'lon':round(LO+c[0]/k,7)},ensure_ascii=False)+(',' if l.endswith(',') else '')
    open('landmarks.json','w').write('\n'.join(L))
    D_=dict(name='꽃지해수욕장',origin=dict(lat=LA,lon=LO),precinct=[],style='sa',soil=False,face=-90,only=['named'],skip=['way/1105004530','way/1105004531','way/1105004532','way/1105004533','way/1105004534','way/1105004540','way/1105019469'],halls={},extra=[],zones=[[[330,-300],[336,-300],[336,-294],[330,-294]]],pins=pins,lawn=[],slab=[],woods=[],trees=[[round(float(x),1),round(float(y),1),'needleleaved',round(.42+.14*((n*37)%10)/10,2)] for n,(x,y) in enumerate(K.near_([(1062,512),(1055,522),(1048,532),(1040,545),(1034,558),(1030,572),(1028,590),(1026,606),(1030,622),(1027,640),(1033,655),(1034,672),(1040,690),(1043,705),(1047,720),(1052,738),(1058,752),(1066,770),(1072,790)]))],works=works); save('꽃지해수욕장','kkotji',D_)
    site(S_,main='halmi',view=[52.,92.,27.,-150.,22.,4.],infill=False,hill=True,ebb=True,silt=.8,low_suburbs=True,lay=[[[[-1500.,452.],[-66.,452.],[-60.,480.],[-44.,500.],[-36.,520.],[-20.,545.],[4.,570.],[10.,620.],[2.,700.],[0.,900.],[-1500.,900.]],-1.,10.]],coast=[rr(s.exterior.coords[:-1]) for s in sea])
def gwangjang():
    """광장시장: 비스듬한 먹거리 골목과 동쪽 골목, 문 셋, 벽돌 본관과 둥근 마당. 자리는 위성 사진과 외곽선에서 읽었다 (동, 북 미터)"""
    S_='tour-132183'; LA,LO=37.5701653166,126.9997217621; W='way/'; A=np.array; d=json.load(open(f'../../public/dioramas/tours/{S_}.json')); O={b['osm'][4:]:(A(b['ring'],float).reshape(-1,2)*[1,-1])[:-1] for b in d['buildings']}; rr=lambda q:[[round(float(a),2) for a in v] for v in q]
    works=[]; W_=lambda id,name,make,at_,zz=.0,turn=-90,far={},**a:works.append(dict(far,id='gwj-'+id,name=name,make=make,at=[round(float(v),2) for v in at_],turn=round(float(turn),2),z=zz,args=a,clear=False))
    lo=lambda c:(lambda q:rr(A(q,float)-A(c,float)))
    # 골목: 비스듬한 축 a-b, 동쪽 축 c-e
    a,b=A([70.5,61.5]),A([151.4,-42.3]); u=(b-a)/np.linalg.norm(b-a); P=lambda s,t=0.:a+u*s+A([-u[1],u[0]])*t; s_=lambda p:float((A(p)-a)@u); L=float(np.linalg.norm(b-a)); mid=62.
    c,e=A([103.5,20.0]),A([181.5,26.0]); g=lambda p,q:[round(s_(p),1),round(s_(q),1)]
    # 열린 자리: 왼쪽(북동)은 동쪽 골목, 오른쪽(남서)은 북쪽 골목과 남쪽 골목
    far=dict(r=24)
    for i,(s0,s1,left,right,dark) in enumerate(((0.,mid,[[g((100,25),(107,15))[0],mid]],[g((90,24),(97.5,12.6))],[4]),(mid,L,[[0.,5.]],[[g((117,-10),(121,-18))[0]-mid,g((117,-10),(122,-20))[1]-mid]],[5]))):
        q=lo(P((s0+s1)/2)); W_(f'arc{i+1}','광장시장' if i else '','greenarcade',P((s0+s1)/2),far=far,ways=[dict(a=q([P(s0)])[0],b=q([P(s1)])[0],w=8.,gaps=[left,right],dark=dark,seed=3+i,out=[1.2,2.2],flags=(2.6,0)[i])])
    m=(c+e)/2; q=lo(m); W_('arc3','','greenarcade',m,far=far,ways=[dict(a=q([c+(e-c)*.045])[0],b=q([e])[0],w=7.4,h=5.5,rise=1.9,low=2.75,gaps=[[],[]],dark=[1],seed=7,out=[1.2,1.2],flags=2.2)])
    def rows(s0,s1,t,seed,skip=.06): return [P(s0,t),P(s1,t),skip,seed]
    R1=[rows(5,mid-13.,0.,1),rows(mid+3,L-7,0.,2)]; k=(e-c)/np.linalg.norm(e-c); R1+= [[c+k*12,e-k*7,.08,4]]
    for i,r_ in enumerate(R1): m=(r_[0]+r_[1])/2; q=lo(m); W_(f'food{i+1}','','foodrow',m,far=dict(r=20),mark=i==1,rows=[[q([r_[0]])[0],q([r_[1]])[0],r_[2],r_[3]]])
    c_=A([152.4,-44.6]); G=lambda s,d:(round(float(c_[0]+.961*s-.276*d),2),round(float(c_[1]+.276*s+.961*d),2)); W_('south','남1문','southgate',c_,turn=-74,far=dict(r=14)); W_('east','동문','eastgate',(183.6,26.2),turn=0,far=dict(r=12))
    F=[(-135.,16.6),(-139.6,13.2),(-145.6,3.9),(-146.9,-3.2)]; m=A([-139.,7.]); W_('west','서문','westgate',m,far=dict(r=16),pts=lo(m)(F),back=lo(m)([(-128.5,-2.0),(-128.5,16.4)]))
    # 본관
    ring=[(-32.9,-.9),(-31.1,-27.7),(9.5,-25.9),(17.7,-25.2),(45.2,-23.8),(63.,-21.2),(93.2,-17.2),(115.7,-14.3),(117.2,-8.6),(103.6,8.6),(101.4,10.2),(93.9,12.3),(58.8,9.7),(11.2,6.2),(-29.8,3.1)]; m=A([42.,-7.]); q=lo(m); dr=q([(60.,-6.1)])[0]+[8.9]
    U=np.random.default_rng(5); clutter=[(x,y) for x,y in U.uniform((-29,-24),(40,3),(46,2)) if not(20<x<47)]+[(x,y) for x,y in U.uniform((76,-15),(97,-1),(10,2))]+[(106,-9),(108,-6),(112,-10)]
    W_('hall','광장시장 본관','courthall',m,far=dict(r=42),ring=q(ring),drum=dr,shops_=[1,2,3,4,5,6,11,12,13],plain=[7,8,9],deck=q([(47.,-19.),(73.,-15.6),(73.,9.6),(47.,7.8)]),pots=[[*q([(x,y)])[0],s] for x,y,s in((49.,5.6,1.5),(50.8,6.2,1.1),(52.5,6.4,1.4),(71.,4.,1.3),(71.4,.5,1.1),(71.2,-8.,1.4),(49.2,-15.,1.2),(51.,-16.4,1.4))],screen=[q([(61.5,8.8)])[0],q([(73.,9.5)])[0],2.1],units=q(clutter),
       boxes=[[*q([(x,y)])[0],w,dd,h,t,sh,wl] for x,y,w,dd,h,t,sh,wl in((-26.,-2.,9.,10.,2.2,3,3,'creampaint'),(-15.,-6.,7.,5.,1.8,3,0,'creampaint'),(-4.,-3.,8.,6.,2.,3,3,'creampaint'),(15.,-10.,8.,11.,2.4,3,3,'brickred'),(3.,-14.,10.,6.,2.,3,9,'creampaint'),(-14.,-16.,8.,7.,2.2,3,9,'brickred'),(30.,2.,8.,5.,2.,3,0,'creampaint'),(82.,7.,13.,5.5,1.6,5,15,'creampaint'),(82.,.5,13.,7.5,1.7,5,3,'creampaint'),(68.,-16.5,12.,5.5,1.5,7,15,'creampaint'),(99.5,7.,4.,8.,1.4,5,20,'creampaint'),(99.2,-6.,4.4,13.,1.4,5,0,'creampaint'))],
       ells=[[q([(42.5,5.2),(42.5,-16.2),(25.,-17.4)]),3.9,2.6,1.5,5]])
    # 골목 위 지붕들
    sheds=[(3.,9.9,20.,8.,10.6,1.2,4,9,'creampaint'),(17.6,11.6,7.4,9.,10.6,1.7,4,0,'creampaint'),(31.,12.8,18.,8.,10.6,1.5,4,20,'agedpanel'),(44.6,13.6,8.4,7.8,10.6,1.9,4,20,'agedpanel'),(56.4,14.8,13.,8.2,4.4,9.6,4,-1,'brickred'),(69.6,15.7,12.,8.,10.6,2.2,4,20,'agedpanel'),(83.2,16.6,13.6,8.,10.6,1.7,5,20,'agedpanel'),(-12.,-30.8,42.,5.4,6.4,.6,2,12,'agedpanel'),(30.,-28.9,42.,5.4,6.4,.6,3,12,'agedpanel'),(71.,-24.6,40.,5.4,6.4,.6,7.5,12,'agedpanel'),(105.,-20.,28.,5.2,6.4,.6,7.5,12,'agedpanel'),(50.6,-47.,6.2,32.,5.8,.5,3.5,7,'agedpanel'),(-32.2,-56.,6.,42.,5.8,.5,4,7,'agedpanel')]
    m=A([40.,-8.]); W_('roofs','','lanesheds',m,far=dict(r=40),rows=[[*lo(m)([(x,y)])[0],*k_] for x,y,*k_ in sheds],letters=[*lo(m)([(55.6,11.3)])[0],14.3,2.0,'광장시장',-86])
    west=[(-113.,3.,9.6,24.,10.6,1.3,-2,5,'creampaint'),(-121.6,7.,6.6,11.,10.6,1.,2,9,'creampaint'),(-105.6,7.6,4.6,13.,10.6,.7,2,3,'creampaint'),(-98.8,1.,8.,25.,10.6,1.2,2,3,'creampaint'),(-90.,6.,8.6,16.,10.6,.8,2,9,'agedpanel'),(-81.6,8.,6.6,10.6,10.6,1.,2,3,'creampaint'),(-68.4,9.,10.,13.,10.6,1.3,3,9,'creampaint'),(-68.,-5.,12.6,14.,10.6,1.9,3,-1,'creampaint'),(-49.5,-6.2,13.6,13.,10.6,1.5,3,5,'creampaint'),(-36.6,-10.,7.,26.,10.2,.9,3,12,'agedpanel'),(-36.,7.3,50.,8.4,10.2,1.1,4,3,'agedpanel')]
    m=A([-80.,0.]); W_('roofsw','','lanesheds',m,far=dict(r=34),rows=[[*lo(m)([(x,y)])[0],*k_] for x,y,*k_ in west])
    # 둘레 건물: [외곽선, 높이, 층, 벽, 지붕, 가게가 있는 변]
    from sayuwon import ccw
    def faces(q_,h):
        q_=ccw(q_); out=[]
        for i in range(len(q_)):
            v=q_[(i+1)%len(q_)]-q_[i]; n_=np.degrees(np.arctan2(-v[0],v[1]))
            if np.hypot(*v)>3 and any(abs((n_-{'e':0,'n':90,'w':180,'s':-90}[k_]+180)%360-180)<50 for k_ in h): out.append(i)
        return out
    def blocks(id,rows,seed,r=24):
        rows=[[*r_[:5],faces(r_[0],r_[5]) if isinstance(r_[5],str) else r_[5]] for r_ in rows]
        m=np.mean([np.mean(A(r_[0],float),0) for r_ in rows],0); W_(id,'','marketshops',m,far=dict(r=r),rows=[[lo(m)(r_[0]),*r_[1:]] for r_ in rows],seed=seed)
    o=lambda k_:O[k_].tolist(); bx_=lambda x0,x1,y0,y1:[(x0,y0),(x1,y0),(x1,y1),(x0,y1)]; fl=lambda m_:['flat',m_]; sh=lambda i,r_=1.:['shed',i,r_]; gb=lambda i,r_=1.3:['gable',i,r_]
    blocks('blk1',[[o('1124654274'),11.2,3,'brickred',fl('roof_grey'),[]],[o('1011328233'),12.6,4,'creampaint',fl('roofpaint'),[]],[o('1011328234'),7.5,2,'wallpale',fl('roof_grey'),[]],[o('1011328232'),11.,3,'wallwhite',fl('roof_grey'),[]],[o('1011328230'),12.,3,'brownbrick',fl('sheetgrey'),[]],[o('1011328231'),10.,3,'brickred',fl('roof_grey'),[]]],11)
    blocks('blk2',[[o('1125230920'),11.6,3,'rosebrick',fl('roof_green'),[]],[o('1125230921'),15.,4,'wallpale',fl('roof_grey'),[]],[o('1125230922'),9.,3,'creampaint',fl('roof_grey'),[]],[o('1125230923'),10.,3,'brickred',fl('roof_green'),[]],[o('1125230924'),9.4,3,'wallwhite',fl('cleanwhite'),[]],[o('1125230925'),7.5,2,'creampaint',fl('roof_grey'),[]],[o('1125230926'),9.,3,'wallpale',fl('roof_green'),[]],[o('1125230928'),8.2,2,'creampaint',fl('roof_grey'),[]],[o('1126192708'),8.6,2,'wallpale',fl('roof_green'),[]],[[(141,27.6),(167,29.6),(166,43.5),(141,42)],11.4,3,'stonepanel',fl('roof_grey'),[]],[[(167.4,30.6),(182,31.3),(181.4,44),(166.6,43.5)],14.,4,'stonepanel',fl('roofpaint'),'e']],12)
    blocks('blk3',[[[(117.6,10),(126,12),(134.8,6),(126.4,-1)],9.8,3,'creampaint',fl('roof_grey'),[]],[[(120.5,11.6),(135,11.2),(135,16.9),(120.5,15.8)],8.8,2,'wallwhite',gb(0),[]],[[(135.2,7.6),(146,8.2),(146,17.8),(135.2,17)],9.2,3,'rosebrick',fl('roof_grey'),[]],[[(126.8,-1.4),(135.5,5.5),(142.3,-3.),(133.6,-9.8)],8.6,2,'brickred',gb(8,1.1),[]],[[(146.4,2.6),(155,3),(155,18.4),(146.4,17.8)],7.6,2,'wallwhite',fl('cleanwhite'),[]],[[(155.4,2),(167,2.6),(167,19.4),(155.4,18.5)],12.4,4,'wallpale',fl('roof_grey'),[]],[[(167.4,2.6),(182,3.4),(181,20.2),(167.4,19.)],9.6,3,'postdark',fl('sheetgrey'),'e'],[[(133.9,-10.4),(141.6,-4),(149.4,-12),(148.4,-14.4),(140.9,-19.4)],10.4,3,'creampaint',fl('roof_grey'),[]],[[(141.2,-19.9),(148.8,-14.8),(154.4,-21),(152.2,-32.4),(150.6,-32.8)],9.8,3,'wallwhite',fl('roof_grey'),[]]],13)
    blocks('blk4',[[[(121.9,-34),(129.4,-34),(129.4,-48.2),(121.9,-50.)],8.4,2,'sootbrick',fl('roofpaint'),[]],[[(113.,-41),(121.6,-41),(121.6,-50.),(113.,-52.)],8.2,2,'paintbrick',fl('cleanwhite'),[]],[[(120,-24),(128.6,-24),(135,-32.3),(120,-33.)],9.4,3,'creampaint',fl('roof_grey'),[]],[[(118,-20.4),(125.6,-19.6),(128.3,-23.4),(118,-23.6)],7.6,2,'wallwhite',gb(0,.9),[]]],14)
    blocks('blk5',[[bx_(107.2,119.6,-37,-23.9),14.,4,'creampaint',fl('roof_green'),[]],[[(103.2,-45.2),(112.6,-43.2),(112.6,-52.2),(103.2,-54.4)],8.,2,'sootbrick',sh(5,1.),[]],[[(92.2,-48),(103,-45.4),(103,-54.4),(92.2,-57)],8.,2,'paintbrick',fl('roof_grey'),[]],[[(76.4,-51),(92,-48),(92,-57),(76.4,-60.6)],8.2,2,'sootbrick',sh(5,1.1),'s'],[[(95,-37.4),(106.8,-36.4),(106.8,-46.2),(95,-46.2)],9.6,3,'wallpale',fl('roof_grey'),[]],[bx_(88.4,101.,-36.6,-25.8),14.2,4,'creampaint',fl('roof_green'),[]],[bx_(88.4,94.6,-47.4,-37),11.,3,'wallpale',fl('roof_green'),[]],[bx_(74.6,87.8,-50.4,-34.6),9.,2,'wallwhite',gb(11,1.6),[]],[bx_(74.6,87.8,-34.2,-27.6),10.,3,'wallpale',fl('roof_grey'),[]],[bx_(101.4,106.6,-31,-23.6),8.8,2,'wallwhite',sh(0,.8),[]]],15)
    blocks('blk6',[[bx_(61.6,74.2,-36,-29.2),9.,2,'wallwhite',sh(0,.9),[]],[bx_(61.6,74.2,-45.4,-36.4),8.4,2,'wallwhite',sh(5,1.),[]],[[(60.6,-45.8),(75.8,-45.8),(75.8,-60.8),(60.6,-64.2)],10.4,3,'creampaint',fl('roof_grey'),'s'],[bx_(54.6,60.4,-50,-30.4),9.,2,'brickred',fl('roof_grey'),[]],[[(54.6,-50.4),(60.2,-50.4),(60.2,-64.4),(54.6,-66.)],8.4,2,'sootbrick',gb(8),'s']],16)
    o2=lambda k_,h,n,w,t,f=[]:[o(k_),h,n,w,t,f]
    blocks('blk7',[o2('1124654271',10.8,3,'brickred',fl('roof_grey')),o2('1125472123',10.8,3,'brickred',fl('roof_grey')),o2('1124654272',9.,3,'creampaint',fl('roof_grey')),o2('1125472127',9.4,3,'wallpale',fl('roof_grey')),o2('1125472128',9.,3,'brickred',fl('roof_grey')),o2('1125472129',10.,3,'creampaint',fl('roofpaint')),o2('1125472130',9.6,3,'wallpale',fl('roof_grey')),o2('1125472131',10.4,3,'brickred',fl('roof_grey')),o2('1125472132',9.8,3,'creampaint',fl('roof_green'),'w')],17,r=36)
    blocks('blk8',[o2('892929348',11.4,3,'wallwhite',fl('roofpaint')),o2('892929349',7.4,2,'creampaint',fl('roofpaint')),o2('892929350',14.,4,'creampaint',fl('roof_grey')),o2('1011328227',12.,4,'stonepanel',fl('roof_grey')),o2('1011328228',10.6,3,'creampaint',fl('roof_green')),o2('1011328229',12.6,4,'wallpale',fl('roof_grey')),o2('1125784534',15.,4,'stonepanel',fl('roof_grey')),o2('1125784536',10.4,3,'creampaint',fl('roof_grey')),o2('1125784537',9.,3,'wallwhite',fl('roof_green')),o2('1125784535',9.6,3,'brickred',fl('roof_grey'))],18,r=36)
    # 남1문 둘레: 오른쪽 벽돌 사무소 건물과 그 앞 작은 가게, 왼쪽 두 층 벽돌집, 뒤의 은행 건물 (높이는 문과 함께 찍힌 사진에서 잰 값)
    mg=lo(c_); bank=ccw(o('1011328242')); bf=faces(bank,'s')+faces(bank,'e')
    house=[dict(q=mg([G(7.6,7.),G(13.4,7.),G(13.4,12.2),P(L-9.2,5.3)]),h=18.,n=5,wall='sootbrick',low=3.9,win=[0,1,3],glass=[3],front='sootframe',stock=[[0,.1,-.1,'goods',23]],canopy=[[0,.2,5.5,3.86,1.5,'oldawning']],post=[0],pier='stainpanel',old=True,pane=2.5,tall=1.45,blind=.72,trim='sootframe',bands=False,signs=[[0,.44,7.35,4.2,1.05,'한복 주단','yellow','navy'],[3,.72,7.35,3.6,1.05,'혼수 이불','yellow','postred']],hang=[[0,.87,4.75,2],[0,.50,10.45,1],[3,.47,7.95,1],[1,.4,8.2,2]],pipes=[[0,.02],[3,.03]],mast=[[*mg([G(11.8,7.8)])[0],0.],[*mg([G(8.4,7.9)])[0],2.4],[*mg([G(4.2,10.9)])[0],2.4]]),
      dict(q=mg([P(L-1.,5.3),G(7.2,5.5),G(7.5,6.95),P(L-9.,5.35)]),h=5.3,n=1,wall='postdark',low=3.1,stock=[[0,.1,-.1,'goods',21]],bands=False,trim='sootframe',signs=[[0,.60,4.2,2.3,1.15,'찹쌀 도넛','signblack','signwhite']]),
      dict(q=mg([G(-20.4,2.4),P(L-1.6,-6.4),P(L-12,-6.4),(129.7,-36.)]),h=7.4,n=2,wall='paintbrick',low=3.5,win=[0,1],old=True,pane=1.9,tall=1.5,blind=.18,trim='gatebrown',bands=False,hat=1.7,stock=[[0,.1,-4.3,'goods',31],[0,-4.2,-.1,'shutter',0]],canopy=[[0,.4,4.7,3.46,1.6,'oldawning'],[0,4.9,9.1,3.42,1.45,'tanawning']],signs=[[0,.845,4.02,3.9,.92,'주단 포목','navy','gatecream'],[0,.34,4.02,8.6,.86,'건어물 도매','skypaint','cleanwhite']],hang=[[0,.66,4.62,1],[1,.4,4.6,1]]),
      dict(q=mg(bank),h=16.,n=5,wall='stainpanel',low=3.8,win=faces(bank,'se')+faces(bank,'w'),glass=sorted(set(bf)-{3}),front='sootframe',stock=[[3,.3,6.4,'goods',27]],glaze=[[3,6.5,20.1]],canopy=[[3,.4,6.3,3.74,1.5,'tanawning'],[3,13.2,16.4,3.5,1.4,'oldawning']],signs=[[3,.168,4.32,5.9,.92,'이불 커튼','mutenavy','signwhite'],[3,.42,4.32,3.9,.88,'단추 리본','mutegreen','signwhite'],[3,.73,4.32,5.,.9,'홍삼 건강','signyellow','mutered']],old=True,pane=2.9,tall=1.7,blind=.22,bands=False,trim='sootframe',hang=[[3,f,z,w] for f,z,w in((.105,6.55,1),(.30,9.5,1),(.50,6.55,2),(.70,12.4,1),(.895,6.55,1),(.105,12.4,1),(.50,9.5,1))]+[[2,f,z,w] for f,z,w in((.5,6.55,1),(.5,9.5,2),(.06,12.4,1))],pipes=[[3,.015],[3,.40],[3,.80],[2,.97],[2,.50]])]
    W_('house','','officeblock',c_,far=dict(r=24),rows=house)
    bk=[('k','postred',5.5,.1,32),('m','blackmetal',2.7,-.7,163),('m','blackmetal',3.85,-.45,170),('s','cleanwhite',8.0,-.1,60),('m','blackmetal',-2.7,1.0,-118),('m','blackmetal',10.9,2.3,24),('s','postred',12.1,2.5,18)]; W_('bikes','','bikes',c_,far=dict(r=9),at=[[*mg([G(s,d)])[0],round(16-90+h_,1),k_,p_] for k_,p_,s,d,h_ in bk])
    # 바닥, 청계천, 길 위의 차와 파라솔
    lane=[[P(-3,5.8),P(L-5,5.8),P(L-5,-6.6),P(-3,-6.6)],[c+(1,-5.),e+(2.2,-5.),e+(2.2,5.2),c+(1,5.2)],[(-139,-3),(-128,-7),(-108,-4),(-63,-3.5),(-63,2.),(-30,3.),(11,6.2),(58.8,9.7),(93.9,12.3),(97,26.),(37,20.5),(-63,14.),(-128,16.4)],[(-40.5,3),(-32.5,2),(-31.,-27.7),(9.5,-25.9),(45.2,-23.8),(93.2,-17.2),(122.,-13.),(122.,-21.),(93,-25.2),(45,-31.),(9,-33.5),(-40.,-35.)]]
    W_('floor','','streetfloor',(20.,0.),.0,far=dict(r=170),rings=[[lo((20.,0.))(z_),[],'marketfloor'] for z_ in lane])
    import gwangjang as GJ
    mid0=mid; mid=GJ._stream().MID; M_=lambda x:round(float(mid(x)),2); far=dict(beyond=10,keep=.5)
    W_('reach','','streamreach',(114.5,M_(114.5)),far=dict(far,r=78),x0=37.,x1=192.,bridge=0,stones=[128.],seed=8,detail=0); W_('deck1','','streamdeck',(205.5,M_(205.5)),far=dict(far,r=16),x0=192.,x1=219.); W_('deck2','','streamdeck',(-165.,M_(-165.)),far=dict(far,r=16),x0=-178.,x1=-152.); W_('tent','새벽다리','tentbridge',(42.5,M_(42.5)),turn=-90+13,far=dict(far,r=16))
    [W_(f'cut{i}','','streamplain',((x0+x1)/2,M_((x0+x1)/2)),far=dict(far,r=(x1-x0)/2),x0=x0,x1=x1) for i,(x0,x1) in enumerate(((-300.,-178.),(-152.,37.),(219.,345.)))]
    X=np.arange(-300.,346.,7.5); cut=[[round(float(x),2),round(M_(x)+13.05,2)] for x in X]+[[round(float(x),2),round(M_(x)-13.05,2)] for x in X[::-1]]
    rd=A([(-148,-130),(-54,-103),(2,-89),(56,-75),(117,-61),(160,-51),(203,-44)],float); ry=lambda x:float(np.interp(x,rd[:,0],rd[:,1])); cars=[[x,round(ry(x)+1.7,2),.1,round(float(np.degrees(np.arctan2(ry(x+2)-ry(x-2),4)))+180,1),k_] for x,k_ in((178.,'c'),(122.,'t'),(104.,'c'),(74.,'v'),(40.,'c'),(8.,'t'),(-40.,'c'))]+[[x,round(ry(x)+4.9,2),.1,round(float(np.degrees(np.arctan2(ry(x+2)-ry(x-2),4)))+180,1),k_] for x,k_ in((96.,'v'),(89.6,'c'),(70.,'c'),(63.,'t'))]+[[x,y,16.1,h_,k_] for x,y,h_,k_ in((171.,-19.,95.,'c'),(174.6,-18.6,95.,'c'),(178.,-9.,92.,'v'))]+[[203.5,y_,.25,h_,k_] for y_,h_,k_ in((-20.,90.,'c'),(8.,90.,'v'),(30.,90.,'c'))]
    W_('cars','','roadcars',(60.,-60.),far=dict(r=150),at=[[round(v[0]-60,2),round(v[1]+60,2),*v[2:]] for v in cars])
    parked=[[x,round(ry(x)+o_,2),.05,round(float(np.degrees(np.arctan2(ry(x+2)-ry(x-2),4)))+180+h_,1),k_] for x,o_,h_,k_ in((142.4,4.1,2.,'c'),(135.6,4.7,0.,'v'),(129.2,4.9,0.,'c'),(122.6,4.9,0.,'c'),(116.,4.9,0.,'v'),(109.,4.9,0.,'c'))]; m=A([126.,-53.]); W_('parked','','streetcars',m,far=dict(r=2),at=[[*lo(m)([v[:2]])[0],*v[2:]] for v in parked]); W_('wheels','','parkedwheels',m,far=dict(r=2),at=[[*lo(m)([v[:2]])[0],*v[2:]] for v in parked])
    # 남1문 앞: 천변 보도와 노란 선, 때운 아스팔트, 현수막과 파라솔, 겨울 가로수, 전선
    m=A([120.,-56.]); l_=lo(m); Ex=np.arange(36.,192.,3.); E_=A([[x,mid(x)+13.05] for x in Ex],float); d_=np.gradient(E_,axis=0); d_/=np.linalg.norm(d_,axis=1)[:,None]; off=lambda k_,x0,x1:[tuple(v) for v,x in zip(E_+np.c_[-d_[:,1],d_[:,0]]*k_,Ex) if x0<=x<=x1]; WK=2.9
    gate=off(WK,126.,180.)+[(178.,-41.6),(172.,-40.4),(171.,-32.6),(164.4,-33.2),tuple(P(L-5,5.5)),tuple(P(L-5,-6.5)),G(-14,2.6),(131.,-48.6)]+off(13.2,126.,126.)
    W_('road','','roadside',m,far=dict(r=2),E=l_(E_),walk=WK,lanes=[[l_(off(WK,36.,126.)+off(13.2,36.,126.)[::-1]),'gateasphalt'],[l_(gate),'gateasphalt'],[l_(off(WK,180.,191.)+off(13.2,180.,191.)[::-1]),'gateasphalt']],fronts=[l_(off(13.2,40.,84.)+off(17.2,40.,84.)[::-1]),l_(off(13.2,84.,129.)+off(17.,84.,129.)[::-1])],
       patches=[[l_([G(-6.9,-5.6),G(-2.1,-5.2),G(-2.3,-3.3),G(-7.1,-3.7)]),'tarpatch'],[l_([G(4.1,-4.9),G(9.3,-4.4),G(9.1,-2.7),G(6.0,-3.0),G(6.1,-3.9),G(4.0,-4.0)]),'tarpatch'],[l_([(137.,-58.4),(143.,-57.),(142.6,-55.2),(136.6,-56.6)]),'tarpatch'],[l_([(160.,-52.6),(166.4,-51.2),(166.,-49.6),(159.6,-51.)]),'tarpatch']],trench=[[l_([G(-13.5,-1.9)])[0],l_([G(15.5,-1.3)])[0],.5],[l_([G(.6,-11.)])[0],l_([G(-.2,2.2)])[0],.42]],lids=l_([G(2.1,-3.1),G(-5.0,-8.2),(150.,-54.4),(127.,-60.4)]))
    W_('mouth','','mouth',c_,far=dict(r=12),a=mg([P(mid0)])[0],b=mg([P(L)])[0],shades=[[*mg([G(-7.1,-.1)])[0],['mutegreen']],[*mg([G(-4.7,-1.3)])[0],['mutegreen','muteyellow','mutered','mutewhite','muteblue']]],racks=[[*mg([G(-11.4,1.0)])[0],20.]],words=[[3.45,4.35,'signyellow','signblack','육회'],[-3.5,4.15,'signwhite','signred','순대']],ends=[[-6.40,-4.27,'sootbrick','주단','gatebrown','gatecream','빈대떡'],[4.27,5.42,'sootbrick','김밥','signblack','signyellow','칼국수']])
    m=A([111.,-53.]); W_('shops','','roadshops',m,far=dict(r=20),rows=[dict(a=lo(m)([p_])[0],b=lo(m)([q_])[0],seed=sd,words=wd,awn=aw) for p_,q_,sd,wd,aw in(((121.9,-50.),(129.4,-48.2),43,['건어물','홍삼','반찬'],[[.2,3.6,'oldawning']]),((113.,-52.),(121.6,-50.),41,['한복','주단','이불'],[[.3,4.1,'tanawning'],[4.4,8.4,'oldawning']]),((103.2,-54.4),(112.6,-52.2),45,['커튼','원단','침구'],[[3.2,6.4,'oldawning']]),((92.2,-57.),(103.,-54.4),47,['모자','가방','포목'],[[.3,3.6,'tanawning'],[7.,10.4,'oldawning']]))])
    m=A([94.,-58.]); tr=off(13.85,36.,192.); ty=lambda x:float(np.interp(x,[v[0] for v in tr],[v[1] for v in tr])); W_('trees','','winterrow',m,far=dict(r=40),at=[[*lo(m)([(x,ty(x))])[0],.1,h_,w_] for x,h_,w_ in((126.,7.4,5.8),(118.4,6.8,5.4),(110.6,7.8,6.2),(102.6,7.,5.6),(94.8,7.6,6.),(87.,6.9,5.4),(79.,7.5,6.),(71.,7.1,5.6),(63.,7.6,6.))])
    m=A([130.,-52.]); W_('lamps','','citylamps',m,far=dict(r=2),at=[[*lo(m)([(x,y)])[0],.1,-76.] for x,y in((130.6,-50.9),(98.8,round(ty(98.8),2)),(172.6,-41.2))])
    PE,PW=G(14.3,3.1),(131.8,-49.3); w3=lambda p_,z_:[*mg([p_])[0],z_]; W_('wires','','mouthwires',c_,far=dict(r=24),poles=[[*mg([PE])[0],9.2,16.],[*mg([PW])[0],8.8,16.]],signs_=[[*mg([(149.5,round(float(mid(149.5))+13.6,2))])[0],90.,'자전거']],
       lines=[[w3(PE,8.9),w3(G(9.6,6.9),8.0),.35,.012],[w3(PE,8.1),w3(G(4.6,5.3),5.5),.7,.011],[w3(PE,8.0),w3(G(9.0,.2),6.2),.45,.010],[w3(PE,8.9),w3(PW,8.5),1.0,.012],[w3(PE,8.1),w3(PW,7.7),1.25,.012],[w3(PW,8.5),w3((121.4,-50.3),7.9),.4,.012],[w3(PW,7.7),w3(G(-12,2.1),6.5),.35,.011],[w3(PE,8.9),w3(G(20.,7.6),10.2),.4,.012],[w3(PE,8.1),w3(G(15.6,8.6),6.4),.3,.011],[w3(G(14.9,8.6),12.8),w3(G(13.3,7.2),14.2),.3,.011],[w3((121.4,-50.3),7.9),w3((103.,-54.8),7.6),.8,.012]])
    sp=[('c',-148.6,1.,),('U',-148.8,-.6),('c',-142.5,12.4)]; m=A([-146.,6.]); W_('ones2','','stallrows',m,far=dict(r=10),ones=[[k_,*lo(m)([(x,y)])[0],.06,-164.] for k_,x,y in sp])
    gone=['way/1014306689','relation/10718843',*[W+k_ for k_ in('1011328242','1124654273','1124654274','1011328233','1011328234','1011328232','1011328230','1011328231','1125230920','1125230921','1125230922','1125230923','1125230924','1125230925','1125230926','1125230928','1125230929','1126192708','1125784544','1124654271','1125472123','1125472124','1124654272','1125472127','1125472128','1125472129','1125472130','1125472131','1125472132','892929348','892929349','892929350','1011328227','1011328228','1011328229','1125784534','1125784536','1125784537','1125784535','1268929924','1125230931')]]
    D_=dict(name='광장시장',origin=dict(lat=LA,lon=LO),precinct=[],style='sa',soil=False,face=-90,skip=gone,halls={},extra=[],zones=[[[140,-54],[160,-50],[160,-38],[140,-42]]],lawn=[],slab=[],woods=[],trees=[],level=[[0,0,1300,.0]],bank=.0,channels=[dict(ring=cut,top=-4.3,depth=4.3,floor=-3.7)],works=works); save('광장시장','gwangjang',D_)
    site(S_,main='gwj-south',view=[*G(-1.,-18.1),2.35,*G(.3,0.),5.1],hour=13,thin=['milkroof','marketroof','agedroof','courtglass'],clear=[[-152.,8.,16.],[-142.,-10.,10.],[152.,-50.,16.],[134.,-54.,9.],[170.,-46.,9.],[190.,26.,11.]],infill=True)
def seongsu():
    """성수동: 대림창고 줄, 성수연방, 연무장길 네거리, 성수역 고가, 어니언, 디올. 자리는 2025년 위성 사진을 길 격자(u 동남동, v 남남서)로 돌려 읽었다"""
    from shapely.geometry import LineString,Polygon,box as bx0
    from shapely.ops import unary_union
    from shapely import Point as ShP,points as shp_points
    from sayuwon import ccw
    S_='tour-2930901'; LA,LO=37.5431984051,127.0565978295; A=np.array; d=json.load(open(f'../../public/dioramas/tours/{S_}.json')); ca,sa=np.cos(np.radians(18.4)),np.sin(np.radians(18.4))
    XY=lambda u,v:(round(float(10+ca*u-sa*v),2),round(float(-170-sa*u-ca*v),2)); UV=lambda p:np.c_[(p[:,0]-10)*ca-(p[:,1]+170)*sa,-((p[:,0]-10)*sa+(p[:,1]+170)*ca)]
    O={b['osm'][-4:]:(b['osm'],UV((A(b['ring'],float).reshape(-1,2)*[1,-1])[:-1])) for b in d['buildings'] if np.hypot(*(A(b['ring'],float).reshape(-1,2).mean(0)))<440}
    works=[]; W_=lambda id,name,make,uv,zz=.0,turn=-108.4,far={},**a:works.append(dict(far,id='ssu-'+id,name=name,make=make,at=list(XY(*uv)),turn=round(float(turn),2),z=zz,args=a,clear=False))
    L_=lambda c:(lambda q:[[round(float(u-c[0]),2),round(float(c[1]-v),2)] for u,v in q])   # 격자 좌표를 그 작업물의 자리로
    R=lambda u0,u1,v0,v1:[(u0,v0),(u1,v0),(u1,v1),(u0,v1)]
    W_('row','대림창고','warehouserow',(-20.,8.),far=dict(r=46)); W_('box','','archbox',(-34.,-58.),far=dict(r=18)); W_('court','성수연방','courtcomplex',(28.,7.),far=dict(r=26))
    c=(78.,-15.); q=L_(c)(O['9190'][1]); W_('tower','','glasstower',c,far=dict(r=40),rows=[dict(q=L_(c)(R(52.,76.5,-33.5,4.)),h=39.,floor=3.5,foot=5.,gap=[],plant=[[-14.,4.,10.,9.,3.4]],panels=[[-14.,-9.,18.,12.]]),dict(q=L_(c)(R(78.5,104.,-31.5,4.)),h=39.,floor=3.5,foot=5.,plant=[[14.,6.,9.,7.,3.]],panels=[[13.,-7.,18.,12.]]),dict(q=L_(c)(R(76.5,78.5,-31.,2.)),h=40.5,stone=[0,1,2,3],clad='postdark')])
    # 2호선 고가와 역
    cv=lambda u:-290.1+(u+154.)*.0332; U=8.3; tn=-108.4-1.9
    W_('stn','성수역','stationviaduct',(-154.,cv(-154.)),turn=tn,far=dict(r=100,beyond=10),n=25,station=True,shops_=[[18,22,-1]],mark=True); x=-154.+25*U/2
    for i,n in enumerate((16,16,16)): W_(f'via{i+1}','','stationviaduct',(x+n*U/2,cv(x+n*U/2)),turn=tn,far=dict(r=66,beyond=10),n=n,station=False); x+=n*U
    x=-154.-25*U/2; W_('via4','','stationviaduct',(x-9*U,cv(x-9*U)),turn=tn,far=dict(r=74,beyond=10),n=18,station=False)
    W_('onion','어니언 성수','cornercafe',(19.5,-363.),far=dict(r=16))
    oct_=[(-455.2,-124.4),(-444.2,-117.5),(-445.2,-101.5),(-448.,-97.2),(-462.2,-89.5),(-473.,-97.),(-472.8,-105.9),(-463.,-120.9)]; c=(-458.,-107.); px=lambda *P:[(-400.+(x/3-835.)/11,-170.+(y/3+470.)/11) for x,y in P]
    W_('dior','디올 성수','starhouse',c,far=dict(r=18,beyond=10),ring=L_(c)(oct_),door=4,roof=[[L_(c)(px((560,225),(945,455),(600,1055),(175,800))),'mintglass'],[L_(c)(px((575,215),(675,165),(940,330),(940,440))),'ivorypaint']])
    # 디올 정원: 연무장5길 쪽은 잔디와 산울타리, 나머지 둘레는 좁은 화단
    gs=lambda g:[x for x in (g.geoms if hasattr(g,'geoms') else [g]) if not x.is_empty]; O8=Polygon(oct_); r5=LineString([(-465,-56),(-456,-73),(-417,-128),(-414,-132)]).buffer(4.3,cap_style=2); yard=Polygon([(-444.2,-117.5),(-438.,-113.),(-435.,-106.),(-441.4,-95.),(-447.7,-88.),(-453.,-79.6),(-464.,-84.),(-462.2,-89.5)]); gate=Polygon([(-445.2,-101.5),(-448.,-97.2),(-442.,-92.6),(-438.4,-98.2)])
    out=unary_union([O8.buffer(2.4,join_style=2),yard,O8]).buffer(.6,join_style=2).buffer(-.6,join_style=2).difference(r5); G_=out.difference(O8.buffer(.2,join_style=2)).difference(gate); l=L_(c); half=[g for k in(bx0(-500,-200,-459.5,0),bx0(-459.5,-200,-400,0)) for g in gs(G_.intersection(k)) if g.area>3]
    W_('garden','','hedgedlawn',c,far=dict(r=18,beyond=10),rings=[l(list(x.coords)) for x in gs(out.buffer(-.35,join_style=2).exterior.difference(gate.buffer(.3)))],lawn=[l(list(g.exterior.coords)[:-1]) for g in half],path=[l(list(g.exterior.coords)[:-1]) for g in gs(gate.difference(r5))],beds=[l(list(x.coords)) for x in gs(O8.buffer(1.1,join_style=2).exterior.difference(gate.buffer(.3)))])
    # 길
    yl=LineString([(-245,-45),(-160,-43.6),(-114,-43),(-90,-42.5),(-56,-40.5),(-20,-40),(6,-40.5),(40,-41),(110,-39),(250,-33)]); l14=LineString([(5,-266),(5,-212),(5,-124),(5.4,-38),(5.4,48),(6,84)]); l20=LineString([(-116,-220),(-56,-215),(5,-212),(119,-208)]); l7=LineString([(-117,187),(-115.5,45),(-115,-40),(-116,-131),(-116,-216)]); l16=LineString([(-44,55.5),(6,56),(77,54),(110,55)])
    main=bx0(-62.5,-268,-48.5,246); lanes=unary_union([yl.buffer(4.,cap_style=2),l14.buffer(3.6,cap_style=2),l20.buffer(3.4,cap_style=2),l7.buffer(3.4,cap_style=2),l16.buffer(3.,cap_style=2)]); road=unary_union([main,lanes]); pol=lambda g:[p for p in (g.geoms if hasattr(g,'geoms') else [g]) if p.area>1]
    c=(-20.,-20.); l=L_(c); ring=lambda p:l([(round(x,2),round(y,2)) for x,y in p.exterior.coords][:-1])
    walk=unary_union([bx0(-48.5,-268,-44.7,246),bx0(-66.2,-268,-62.5,246)]).difference(lanes.buffer(.3,join_style=2)); octa=[(-62.2,-43.5),(-58.8,-47.4),(-52.,-47.4),(-48.7,-44.),(-48.7,-37.6),(-52.4,-33.6),(-58.6,-33.6),(-62.2,-37.)]
    cut=[main.difference(yl.buffer(4.,cap_style=2))]; lines=[[l([(-55.4,a)])[0],l([(-55.4,b)])[0],'paintochre',.14,0] for a,b in((-268,-222),(-208,-54.5),(-27.,246))]+[[l([(-59.9,v)])[0],l([(-62.4,v)])[0],'paintwhite',.12,0] for v in np.arange(-10.,60.,6.)]+[[l([(-59.9,-10.)])[0],l([(-59.9,56.)])[0],'paintwhite',.12,0],[l([(-62.,-27.)])[0],l([(-56.,-27.)])[0],'paintwhite',.4,0],[l([(-55.,-54.6)])[0],l([(-49.,-54.6)])[0],'paintwhite',.4,0]]
    z=lambda a,b,w,m='paintwhite',m2=None:[l([a])[0],l([b])[0],w,m,m2]
    flat_=[p for g in(main,lanes.difference(main)) for p in pol(g)]; holes=[p for p in flat_ if len(p.interiors)]
    asp=[ring(p) for p in flat_ if not len(p.interiors)]
    for p in holes:   # 고리로 이어진 길은 반으로 잘라 구멍을 없앤다
        for u0,u1 in((-400,-85),(-85,-30),(-30,40),(40,400)): asp+=[ring(q) for q in pol(p.intersection(bx0(u0,-400,u1,400)))]
    W_('floor','','lanefloor',c,far=dict(r=250,beyond=10),asphalt=asp,walks=[ring(p) for p in pol(walk)],paint=[[l(octa),'crossred'],[l([(-3.5,-44.),(10.,-44.4),(9.,-36.9),(-1.6,-36.4)]),'crossred'],[l([(-125.,-47.),(-118.,-50.),(-112.,-48.6),(-106.,-46.6),(-106.5,-39.6),(-112.,-36.),(-118.6,-36.),(-124.6,-40.)]),'crossred']],
       zebra=[z((-62.3,-50.6),(-48.7,-50.6),4.),z((-62.3,-30.4),(-48.7,-30.4),4.),z((-64.4,-47.),(-64.4,-34.6),3.),z((-46.4,-44.4),(-46.4,-36.4),3.),z((-62.3,-18.4),(-48.7,-18.4),4.2,'paintochre','paintwhite'),z((-36.2,-44.),(-36.2,-36.2),4.,'paintochre','paintwhite'),z((-78.8,-46.),(-78.8,-38.6),4.,'paintochre','paintwhite'),z((-62.3,-212.),(-48.7,-212.),4.),z((2.,-50.),(8.8,-50.),3.)],
       lines=lines,guide=[[l([(-46.7,a)])[0],l([(-46.7,b)])[0],.6] for a,b in((-35.,52.),(-205.,-46.))]+[[l([(-64.3,a)])[0],l([(-64.3,b)])[0],.6] for a,b in((-35.,240.),(-205.,-48.))],words=[[*l([(-27.,-40.4)])[0],180,2.6,.9,'일방통행'],[*l([(-58.4,-24.2)])[0],0,3.4,1.5,'33']][:1])
    c=(-20.,-38.); l=L_(c); pole=lambda *q:[[*l([(u,v)])[0],a,k] for u,v,a,k in q]
    W_('wires','','streetwires',c,far=dict(r=90),lines=[pole((-157.,-47.4,92,0),(-127.,-47.8,92,1),(-97.,-46.4,92,0),(-67.,-45.9,90,1),(-47.2,-36.1,110,0),(-17.,-36.3,90,1),(9.9,-36.7,90,0),(40.,-37.2,90,1),(70.,-36.6,90,0),(100.,-35.7,90,1),(130.,-34.6,90,0)),pole((9.9,-36.7,0,0),(9.3,-9.,0,0),(9.4,20.,0,1),(9.4,48.,0,0)),pole((1.,-45.2,0,0),(1.,-74.,0,1),(1.,-103.,0,0),(1.,-134.,0,0))],
       drops=[[0,5,*l([(-20.,-30.)])[0],5.],[0,5,*l([(-12.,-47.)])[0],5.5],[0,4,*l([(-45.,-31.)])[0],5.6],[0,3,*l([(-70.,-36.)])[0],9.],[0,6,*l([(16.,-34.)])[0],10.],[1,1,*l([(1.,-4.)])[0],5.],[1,1,*l([(14.,-9.)])[0],9.],[1,2,*l([(1.,24.)])[0],5.]])
    c=(-55.,-10.); l=L_(c); W_('lamps','','streetlamps',c,far=dict(r=60),lamps=[[*l([(-48.1,v)])[0],-90] for v in(11.4,43.,-62.,-92.,-122.,-152.)]+[[*l([(-62.9,v)])[0],90] for v in(-8.,26.,58.,-78.,-108.,-138.)],signals=[[*l([(-47.9,-34.)])[0],-90,6.],[*l([(-63.1,-31.2)])[0],90,6.]],boards=[[*l([(-47.6,-34.9)])[0],8,'연무장길'],[*l([(-63.6,-33.8)])[0],98,'성수이로']])
    # 가로수: 줄기가 하나인 어린 나무와 받침목
    r=np.random.default_rng(12); E_=[(-47.7,v) for v in(-27.,-16.8,-7.4,1.0,13.4,35.,43.8,53.)]+[(-47.7,v) for v in np.arange(-56.,-262.,-8.6) if abs(v+215)>7]+[(-47.7,v) for v in np.arange(64.,240.,8.6)]; Wt=[(-63.2,v) for v in(-25.,-13.,-4.,13.,24.,37.,48.,58.)]+[(-63.2,v) for v in np.arange(-56.,-262.,-8.6) if abs(v+218)>7]+[(-63.2,v) for v in np.arange(68.,240.,8.6)]
    for id,T_ in(('tr1',[t for t in E_+Wt if -75<t[1]<70]),('tr2',[t for t in E_+Wt if t[1]<=-75]),('tr3',[t for t in E_+Wt if t[1]>=70])):
        m=(-55.5,float(np.mean([t[1] for t in T_]))); l=L_(m); W_(id,'','roadtrees',m,far=dict(r=60 if id=='tr1' else 90),at=[[*l([t])[0],.15,int(r.integers(360)),round(float(r.uniform(1.0,1.32)),2),'sprig'] for t in T_])
    m=(28.,7.); l=L_(m); W_('ctrees','','roadtrees',m,far=dict(r=18),poles=False,at=[[*l([(u,v)])[0],.05,int(r.integers(360)),k,n] for u,v,k,n in((18.6,2.6,.98,'maplesprig'),(22.6,11.5,.9,'sprig'),(24.6,2.2,.86,'sprig'),(31.2,2.7,1.0,'maplesprig'),(34.,11.4,.95,'sprig'),(38.4,2.4,.85,'maplesprig'),(39.4,11.4,.9,'sprig'),(19.,12.2,.8,'maplesprig'))])
    # 세운 차, 가는 차, 자전거와 오토바이
    m=(-40.,0.); l=L_(m); car=lambda u,v,h,k:[*l([(u,v)])[0],.07,h,k]
    at=[car(-61.1,v,90+(i%3-1),k) for i,(v,k) in enumerate(((-7.,'c'),(-1.,'c'),(5.,'v'),(17.,'c'),(23.,'c'),(35.,'c'),(47.,'t'),(53.,'c'),(66.,'c'),(74.,'c'),(-62.,'c'),(-69.,'v'),(-83.,'c'),(-96.,'c'),(-118.,'c'),(-140.,'v')))]+[car(-51.9,v,-90,k) for v,k in((-24.,'t'),(4.,'c'),(41.,'c'),(-72.,'c'),(-128.,'c'),(88.,'c'))]+[car(-57.6,v,90,k) for v,k in((27.,'c'),(70.,'v'),(-88.,'c'),(-160.,'c'))]+[car(1.9,v,90,k) for v,k in((9.,'c'),(36.,'v'),(-60.,'c'),(-84.,'c'))]+[car(-26.,-52.,8,'c'),car(56.,-52.,90,'c'),car(61.,-52.,90,'v'),car(8.2,-44.6,150,'c'),car(18.,45.,90,'v'),car(23.,45.,90,'c'),car(29.,45.,90,'c'),car(-88.,-40.2,2,'c')]
    W_('cars','','roadcars',m,far=dict(r=120),at=at)
    m=(-48.,-36.); l=L_(m); W_('bikes','','bikes',m,far=dict(r=9),at=[[*l([(u,v)])[0],h,k,p] for u,v,h,k,p in((-47.3,-32.3,80,'s','postred'),(-45.9,-9.4,95,'s','paleaqua'),(-65.4,-50.8,20,'m','blackmetal'),(-45.6,1.,100,'s','cleanwhite'),(-38.6,-46.2,12,'s','navy'))])
    # 둘레 건물
    def faces(q_,h):
        q_=ccw(q_); out=[]
        for i in range(len(q_)):
            v=q_[(i+1)%len(q_)]-q_[i]; n_=np.degrees(np.arctan2(-v[0],v[1]))
            if np.hypot(*v)>3 and any(abs((n_-{'e':0,'n':90,'w':180,'s':-90}[k_]+180)%360-180)<50 for k_ in h): out.append(i)
        return out
    fl=lambda m_:['flat',m_]; gb=lambda i,r_=1.3:['gable',i,r_]; sh=lambda i,r_=.9:['shed',i,r_]; gy,gn,wh,pt_=fl('roof_grey'),fl('roof_green'),fl('cleanwhite'),fl('roofpaint')
    def blocks(id,rows,seed,r=24):
        m=np.mean([np.mean(A(q,float),0) for q,*_ in rows],0); l=L_(m); out=[]
        for q,h,n,w,t,f in rows: q=l(q); out.append([q,h,n,w,t,faces(q,f)])
        W_(id,'','lanehouses',m,far=dict(r=r),rows=out,seed=seed)
    blocks('w1',[[R(-82.,-66.4,-38.4,-30.),10.2,3,'stonepanel',wh,'ne'],[R(-73.,-66.4,-29.6,-9.4),15.6,5,'greybrick',gy,'e'],[R(-73.6,-66.4,-4.4,9.4),6.4,2,'wallwhite',gy,'e'],[R(-83.,-66.4,10.,24.),6.2,1,'brickred',gb(7,2.2),'e'],[R(-84.,-74.,25.,38.),4.6,1,'wallwhite',gb(7,1.),'e'],[R(-77.,-66.8,34.,45.),4.4,1,'postdark',fl('sheetgrey'),'e'],[R(-85.,-66.6,46.6,65.),9.6,3,'rosebrick',gn,'e']],41,30)
    blocks('w2',[[[(-111.,-34.),(-107.,-39.),(-103.8,-39.),(-103.8,-28.),(-111.,-28.)],10.4,3,'creampaint',gn,'nw'],[R(-103.4,-95.4,-38.4,-29.),7.2,2,'brickred',fl('sheetgrey'),'n'],[R(-95.,-82.4,-38.4,-29.),7.,2,'wallpale',wh,'n'],[R(-111.,-103.2,-27.,-16.),10.,3,'rosebrick',gy,'w'],[R(-102.8,-95.4,-26.4,-15.6),10.,3,'wallpale',gy,''],[R(-95.,-88.4,-25.4,-16.),7.2,2,'brickred',pt_,''],[R(-87.6,-79.,-26.,-14.4),9.2,3,'oldbrick',pt_,''],[R(-111.,-100.,-12.4,-6.4),9.2,3,'creampaint',gy,'w'],[R(-99.,-91.,-12.,-3.4),9.,3,'brickred',gy,''],[R(-87.6,-78.,-13.6,-4.4),9.4,3,'rosebrick',gn,'']],42,26)
    blocks('w3',[[R(-109.6,-99.8,-5.,6.4),10.,3,'brickred',gn,'w'],[R(-99.4,-90.2,-2.,6.4),9.,3,'greybrick',pt_,''],[R(-88.6,-78.6,-2.,7.),8.2,2,'brickred',pt_,''],[R(-102.4,-92.,7.,21.6),12.4,4,'creampaint',gn,'w'],[R(-102.,-91.,22.,33.6),12.,4,'stonepanel',gy,'w'],[R(-102.4,-92.,34.,41.),9.4,3,'wallpale',gy,'w'],[R(-103.,-91.4,42.,53.6),10.2,3,'creampaint',gn,'w'],[R(-102.6,-91.,54.,66.),9.8,3,'rosebrick',gn,'w'],[R(-87.,-67.,70.,90.),13.,4,'creampaint',gy,'e']],43,34)
    blocks('n1',[[R(-74.,-66.6,-52.4,-45.8),4.6,1,'wallpale',gy,'se'],[R(-74.,-66.6,-63.,-52.8),5.2,1,'brickred',gb(11,1.2),'e'],[R(-82.6,-74.4,-66.,-53.6),5.4,1,'wallwhite',gb(0,1.1),''],[R(-93.,-74.4,-53.,-47.2),4.4,1,'wallwhite',sh(0,.8),'s'],[[(-111.,-55.6),(-97.6,-55.6),(-97.6,-47.),(-106.6,-47.),(-111.,-51.)],7.4,2,'stonepanel',wh,'s'],[R(-111.,-100.,-66.,-56.),5.2,1,'brickred',gb(5,1.),'w'],[R(-90.,-67.,-84.,-68.),9.4,3,'creampaint',gy,'e']],44,26)
    blocks('m1',[[R(-7.6,1.2,-34.6,-26.4),7.6,2,'brickred',gn,'ne'],[R(-6.6,1.2,-21.4,-2.4),7.2,2,'wallwhite',wh,'e'],[R(-24.,-10.6,-34.4,-24.),4.6,1,'brickred',sh(9,.7),'n'],[R(-26.,1.4,35.4,45.8),6.,1,'brickred',gb(11,2.),'e'],[R(-29.6,1.,51.,62.),6.2,1,'wallpale',gb(11,2.),'e'],[R(-10.,1.2,-60.,-47.4),6.8,2,'wallpale',gb(11,1.5),'e'],[R(-21.,1.,-46.8,-44.4),3.8,1,'wallwhite',sh(7,.5),'s'],[R(-20.6,-9.,-75.,-66.),8.,2,'creampaint',gy,'']],45,34)
    blocks('m2',[[R(11.4,37.6,-36.4,-25.6),11.6,3,'greybrick',fl('sheetgrey'),'nw'],[R(11.4,31.,-25.4,-14.4),10.4,3,'wallwhite',gy,'w'],[R(10.,47.,27.,37.),6.4,2,'brickred',gb(13,2.),'w'],[R(36.,47.,37.4,46.),6.4,2,'brickred',gb(13,1.7),'s'],[R(7.8,15.6,-64.,-50.6),4.6,1,'wallpale',gb(5,1.),'w'],[R(9.,16.,-50.,-45.4),3.6,1,'wallwhite',sh(7,.5),'s'],[R(49.,70.,2.6,15.),12.,3,'creampaint',gy,''],[R(50.,70.,17.,37.),14.,4,'brickred',wh,'s'],[R(66.6,76.,-72.,-44.4),8.6,2,'wallwhite',wh,'s'],[R(50.,65.6,-78.,-60.),10.4,3,'wallpale',wh,'s'],[R(34.,47.,-66.,-45.6),7.2,2,'creampaint',gn,'s'],[R(10.,32.,-84.,-67.),5.,1,'brickred',pt_,'w']],46,40)
    gone=['way/1208474993'][:0]+[O[k][0] for k in('1837','9175','9176','9177','9178','9179','9180','9181','9182','9183','9188','9189','9190','9191','9192','9193','7344','7347','7348','6021','4156') if k in O]
    # 지도에 윤곽이 없는 집: 길과 기존 건물 사이의 빈 땅을 길 방향에 맞춘 낮은 집으로 채운다. 위성 사진에서 이 동네는 빈터 없이 이어진다
    import land
    N_=lambda r_:Polygon(A(r_,float).reshape(-1,2)*[1,-1]).buffer(0); ways=unary_union([LineString(A(p['line'],float).reshape(-1,2)*[1,-1]).buffer(land.W_.get(p['kind'],2.4)/2+1.4,cap_style=2) for p in d['paths'] if p['kind'] not in('footway','cycleway','stream','river') and len(p['line'])>3])
    V=lambda g:Polygon([XY(*q) for q in g]); mine=[V(R(-66.8,-44.,-300,246))]+[V(R(-116.,-64.,-88.,92.)),V(R(-46.,110.,-82.,64.)),V(R(-420.,420.,-308.,-268.)),V(R(8.,48.,-378.,-348.)),V(list(out.exterior.coords)).buffer(3)]+[V(q_.exterior.coords) for q_ in pol(lanes.buffer(1.5,join_style=2))]
    taken=unary_union([N_(b['ring']).buffer(1.1,join_style=2) for b in d['buildings']]+[N_(a['ring']) for a in d['areas']]+[ways]+mine); free=bx0(-436,-436,436,436).difference(taken); more=[]; r=np.random.default_rng(31); homes=[N_(b['ring']) for b in d['buildings']]
    from shapely import STRtree,prepare,contains
    from shapely.affinity import rotate,translate
    tr=STRtree(homes); near_=STRtree([LineString(A(p['line'],float).reshape(-1,2)*[1,-1]) for p in d['paths'] if p['kind'] not in('footway','cycleway') and len(p['line'])>3]); lin=near_.geometries
    for size in((11.,15.,10.,14.),(8.5,11.,8.,10.5),(6.2,8.,6.,7.6)):
        C=r.uniform(-430,430,(26000,2)); D=A([near_.query_nearest(ShP(p),return_distance=True)[1][0] for p in C]); C=C[np.argsort(D//7+r.random(len(D))*.4)]
        prepare(free); ok=free.contains(shp_points(C))
        for p in C[ok]:
            g=lin[near_.nearest(ShP(p))]; s_=g.project(ShP(p)); q0,q1=(A(g.interpolate(max(0,s_+k)).coords[0]) for k in(-2.,2.)); an=float(np.degrees(np.arctan2(*(q1-q0)[::-1]))); w,h_=r.uniform(*size[:2]),r.uniform(*size[2:]); bx=translate(rotate(bx0(-w/2,-h_/2,w/2,h_/2),an,origin=(0,0)),*p)
            if not free.contains(bx): continue
            more.append(dict(rect=[round(float(p[0]),1),round(float(p[1]),1),round(w,1),round(h_,1),round(an,1)],kind='yes' if w>11 and r.random()<.5 else 'house',height=round(float(r.choice([6.8,9.6,12.8,16.],p=[.2,.4,.3,.1] if w>8 else [.4,.45,.15,0]))+float(r.uniform(-.4,.5)),1))); free=free.difference(bx.buffer(.9,join_style=2)); prepare(free)
    print('fill',len(more))
    D_=dict(height={O['2312'][0]:40.},facade={O['2312'][0]:['glass',.35]},name='성수동 카페거리',origin=dict(lat=LA,lon=LO),precinct=[],style='sa',soil=False,face=-90,skip=gone,halls={},extra=more,zones=[[list(XY(*p)) for p in R(-46.,-40.,-34.,-28.)]],lawn=[],slab=[],woods=[],trees=[],level=[[0,0,1300,.0]],bank=.0,channels=[],works=works); save('성수동카페거리','seongsu',D_)
    e,t=XY(-59.5,29.),XY(-42.,0.); site(S_,main='ssu-row',view=[*e,8.2,*t,4.7],hour=15,thin=['milkroof','whiteglass'],clear=[[*XY(-55.5,v),11.] for v in(-52.,-36.,-18.,0.,18.,36.)]+[[*XY(28.,7.),16.]],infill=True)
if __name__=='__main__': [globals()[n]() for n in sys.argv[1:]]
