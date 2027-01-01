import sys,os,json,numpy as np
from shapely.geometry import Polygon,box
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import hz
CH,PO,G='chi','poru','po'
tw('북동포루',A,14,17,PO,8.9); tw('북동치',A,34,38,CH,6.8); tw('북동적대',A,38,41,'jeokdae',10.)
tw('북서적대',B,17,20,'jeokdae',9.); tw('북서포루',B,38,42,PO,8.8); tw('북포루',B,55,58,G,6.8); tw('서북공심돈',B,71,74,'gongsim_nw',6.9)
tw('서일치',C,23,26,CH,5.8); tw('서포루',C,39,42,PO,10.); tw('서이치',C,49,52,CH,5.8); tw('서암문',C,70,72,'ammun',.9,gap=True); tw('서포루',C,80,83,G,6.6); tw('서삼치',C,93,96,CH,5.); tw('남포루',C,138,141,PO,9.9); tw('남치',C,151,154,CH,7.2)
tw('동삼치',Dd,23,26,CH,6.3); tw('동이포루',Dd,35,38,G,10.,args={'spec':{'roof':'woo','nx':1,'ny':2}}); tw('봉돈',Dd,46,49,'bongdon',4.8); tw('동이치',Dd,56,59,CH,7.3); tw('동포루',Dd,66,69,PO,10.); tw('동일치',Dd,76,79,CH,6.3); tw('동일포루',Dd,96,99,G,10.,args={'spec':{'roof':'woo','nx':1,'ny':3}})
tw('동북노대',E_,9,12,'nodae_ne',5.4); tw('동암문',E_,79,82,'ammun',.9,gap=True,args={'round_':True}); tw('동북포루',E_,96,99,G,6.4,args={'doors':'mask','spec':{'nx':2,'ny':2,'front':'OO','back':'OO','side':'OO'}}); tw('북암문',E_,110,113,'ammun',.9,gap=True)
for t in T:
    if t['make']!='ammun': t.setdefault('args',{})['d']=t['deep']
FLAGS=[{'at':[-190,620],'r':330,'step':24,'cloth':'blackmetal','sign':'red'},{'at':[-640,-20],'r':370,'step':24,'cloth':'white','sign':'navy'},{'at':[-60,-560],'r':340,'step':24,'cloth':'red','sign':'blackmetal'},{'at':[600,180],'r':520,'step':24,'cloth':'navy','sign':'red'}]
EXTRA={'tall':[[-602,-182,34,-3.3],[60,576,16,-3.2],[96,574,13,-2.6],[121,573,13,-2.2]],
 'slim':[[-222,712,24],[-625,350,13],[742,594,14],[78,566,18]],
 'wide':[[-741,207,11,6.],[253,-446,11,6.],[680,762,14,2.],[-596,-186,24,10.]]}
lines=[way(A,1,42,tail=[[-206.1,726.9],[-211.2,718.8],[-214,714.5]]),way(B,12,74,head=[[-229.5,703.5],[-234.8,705.2],[-242.5,703.9]]),way(B,76,81),way(C,0,103),way(C,103,132,walk=.6,bank=.2,court='soil'),way(C,132,160),way(Dd,0,3),way(Dd,8,123),way(E_,0,125)]
# the stream in four levels, widened at the water gate
q=np.array(next(a for a in json.load(open(os.environ['LANE_ROOT']+'/portal-fe/public/dioramas/tours/tour-125555.json'))['areas'] if a.get('osm')=='way/38321179')['ring'],float).reshape(-1,2)*[1,-1]
S_=Polygon(q).buffer(0).union(Polygon([(65.4,588),(65.4,541),(71,500),(89,500),(92.2,541),(92.2,588)])).union(Polygon([(166.6,-440),(166.6,-475),(196.6,-475),(196.6,-440)]))
def reach(y0,y1,top,depth):
    p=S_.intersection(box(-820,y0,820,y1)); p=max(getattr(p,'geoms',[p]),key=lambda g:g.area).simplify(.4); return {'ring':np.round(np.array(p.exterior.coords)[:-1],2).tolist(),'top':top,'depth':depth}
CHAN=[reach(640,820,2.5,3.4),reach(558.6,640,2.,3.4),reach(470,558.6,-1.32,5.8),reach(300,470,-1.7,4.6),reach(60,300,-3.4,3.8),reach(-150,60,-5.2,3.4),reach(-400,-150,-6.7,3.2),reach(-471.5,-400,-7.2,2.9),reach(-513,-471.5,-8.4,2.7)]
W=[]
def put(name,id_,make,at,z,turn=-90,args={},**k): W.append({'id':id_,'name':name,'make':make,'at':list(at),'turn':turn,'args':args,'z':round(z,2),**k})
def rel_(P,c): return [[round(x-c[0],2),round(y-c[1],2)] for x,y in P]
big=dict(w=20.6,d=7.4,nx=5,ny=2,along=[3.6,4.,5.4,4.,3.6],roof='woo',steps=2,between=True,col=2.3,base=.25,over=3.3,drop=.5,squat=.85,lift=1.2,orn=5,crest='yongdu',front='OOOOO',back='OOOOO',side='OO',podium=False,ridge='plaster',upper=dict(w=19.,d=5.8,nx=5,ny=2,along=[2.8,4.,5.4,4.,2.8],roof='woo',steps=2,between=True,col=1.8,over=3.4,drop=.2,squat=.88,lift=1.2,ridge='plaster',orn=5,crest='yongdu',front='TTTTT',back='TTTTT',side='TT'))
gate=dict(hall=big,w=26.4,d=12.1,h=7.4,front=[2.5,2.65],rear=[2.8,2.6],land=.4,tier=0.,door=.8)
c1=(-221.8,709.); z1=7.9; put('장안문','janganmun','sungmun',c1,z1,122.6,dict(gate,name='長安門',sign=[6.05,14.75,3.0,1.25],run=8.6),flat=30)
put('장안문 옹성','jangan-ong-w','ongseong',c1,z1,-90,dict(ph=1.95,gap=.85,outer=rel_([(-242.6,729.4),(-244.,727.5),(-245.6,725.3),(-246.9,723.2),(-247.7,719.8),(-248,716.3),(-248,712.2),(-247.4,709.1),(-245.9,705.3),(-244.6,702.6)],c1),inner=rel_([(-239.7,725.9),(-240.2,724.9),(-242,721.9),(-242.2,719),(-242.4,716.2),(-242.3,713.6),(-242,711.3),(-240.4,708.2),(-239.2,705.4)],c1),flags=[(.2,'blackmetal','red'),(.7,'blackmetal','red')]))
put('','jangan-ong-e','ongseong',c1,z1,-90,dict(ph=1.95,gap=.85,outer=rel_([(-208.6,725.2),(-210.7,727.3),(-212.2,729.4),(-213.8,731),(-215.8,732.4),(-218.2,733.8),(-220.6,735),(-222.3,735.6),(-224.1,735.9),(-226.6,736.1),(-228.4,736.1),(-230,735.9),(-233.4,734.9)],c1),inner=rel_([(-212.6,721.8),(-215.2,725.5),(-217.1,727.7),(-219.2,729.6),(-221.1,730.5),(-223.5,731.3),(-225.6,731.7),(-227.7,731.8),(-229.4,731.6),(-231.4,731.2)],c1),flags=[(.3,'blackmetal','red'),(.8,'blackmetal','red')]))
put('북옹성문','jangan-ongmun','ongmun',(-237.,730.8),z1,122.6)
c2=(3.4,-533.); z2=-1.55; put('팔달문','paldalmun','sungmun',c2,z2,-90,dict(gate,name='八達門',sign=[6.05,14.75,3.0,1.25],run=12.4),flat=34)
put('팔달문 옹성','paldal-ong-w','ongseong',c2,z2,-90,dict(ph=1.95,gap=.85,outer=rel_([(-16.4,-537.),(-16.3,-539.3),(-16.2,-543.3),(-15.5,-547.8),(-13.7,-551.5),(-11.5,-554.7),(-8.3,-557.8),(-4.2,-560.3),(-.3,-561.4)],c2),inner=rel_([(-12.5,-537.),(-12.5,-539.2),(-12.5,-543.1),(-11.9,-546.4),(-10.4,-549.5),(-8.4,-552),(-6.6,-553.9),(-3.7,-555.8),(-.4,-557)],c2),flags=[(.25,'red','blackmetal'),(.75,'red','blackmetal')]))
put('','paldal-ong-e','ongseong',c2,z2,-90,dict(ph=1.95,gap=.85,outer=rel_([(8.9,-561.4),(11.3,-560.5),(15.2,-558.3),(18,-555.9),(20.2,-552.8),(22.1,-548.4),(22.6,-545),(22.9,-541.6),(22.9,-537.)],c2),inner=rel_([(9.,-556.8),(11,-556.2),(13.5,-554.6),(15.5,-552.9),(17.1,-551),(18.5,-547.8),(19,-544.7),(19.3,-541.5),(19.2,-537.)],c2),flags=[(.25,'red','blackmetal'),(.75,'red','blackmetal')]))
put('','paldal-stub','stub',(-28.,-535.6),z2,-90,dict(w=8.)); put('','paldal-stub-2','stub',(35.,-535.6),z2,-90,dict(w=8.))
put('남옹성문','paldal-ongmun','ongmun',(4.2,-559.),z2,-90)
small=dict(crest='yongdu',w=11.1,d=5.4,nx=3,ny=2,along=[3.4,4.3,3.4],roof='pal',col=2.6,over=2.05,base=.25,front='OOO',back='OOO',side='OO',podium=False,ridge='plaster',orn=0)
c3=(-624.8,349.5); z3=4.6; put('화서문','hwaseomun','sungmun',c3,z3,180,dict(hall=small,name='華西門',sign=[3.95,8.0,2.3,.85],w=13.9,d=8.8,h=5.5,front=[1.86,2.2],rear=[2.15,2.1],room=2.5,ceil=4.45,deep=[2.6,2.4],run=5.6,stair=[-.6,3.9],tier=0.,door=.6),flat=22)
short=dict(h=3.7,ph=1.2,slits=0,inside='seongdol',ends=[False,True],unit=99.,gap=.01,rail=.95,lean=.05,floor='soil')
put('화서문 옹성','hwaseo-ong','ongseong',c3,z3,-90,dict(short,outer=rel_([(-628.6,359.6),(-631.8,359.7),(-636.6,359.2),(-640.5,357.2),(-643.2,354.3),(-644.6,351),(-644.8,348.1),(-644.1,345.3),(-642.3,342.4),(-640,340.4),(-638.5,340.1)],c3),inner=rel_([(-628.6,356.9),(-631.9,357.1),(-635.9,356.7),(-638.4,355.4),(-640.6,353.5),(-641.8,350.8),(-642,348.4),(-641.8,346.6),(-640.9,344.8),(-639.4,343.1),(-638.4,343)],c3),flags=[(.15,'white','navy'),(.5,'white','navy')]))
east=dict(small,w=12.3,d=6.4,along=[3.7,4.9,3.7],over=2.25,col=2.7)
c4=(742.3,593.7); z4=24.; put('창룡문','changnyongmun','sungmun',c4,z4,0,dict(hall=east,name='蒼龍門',sign=[4.4,8.2,2.4,.9],w=14.7,d=9.6,h=5.6,front=[2.05,2.1],rear=[2.3,2.05],room=2.65,ceil=4.6,deep=[2.8,2.6],run=6.2,stair=[-.4,4.3],tier=0.,door=.7),flat=24)
put('창룡문 옹성','changnyong-ong','ongseong',c4,z4,-90,dict(short,outer=rel_([(746.6,582.6),(750.2,582.8),(752.3,583.2),(754.1,584.5),(755.7,586.2),(756.8,587.6),(757.6,589.4),(758,592),(758.1,595),(757.2,597.7),(755.6,599.7),(754.1,600.9),(752,601.7)],c4),inner=rel_([(746.6,585.3),(750.2,585.5),(751.8,586.4),(752.9,587.6),(754.2,588.9),(754.9,590.8),(755.2,592.7),(755.1,594.5),(754,597.1),(752,598.4)],c4),flags=[(.15,'navy','red'),(.5,'navy','red')]))
put('화홍문','hwahongmun','hwahong',(78.8,563.8),5.35,-90,{})
put('화홍문 물막이','hwahong-weir','weirs',(78.8,558.7),2.,-90,dict(w=26.2))
zb=9.25; put('방화수류정','banghwasuryujeong','banghwa',(121.9,566.),zb,-90,{},keep=9)
put('남수문','namsumun','namsu',(181.6,-456.8),-3.4,-88,{})
put('남수문 물막이','namsu-weir','weirs',(181.4,-463.),-7.2,-88,dict(w=29.6,drops=[[3.4,.5,1.15,1]],end=9.,slabs=False))
put('서장대','seojangdae','jangdae',(-575.6,-185.2),83.35,-3.4,dict(spec=dict(w=6.9,d=6.6,nx=3,ny=3,roof='moim',col=2.9,stone_col=1.0,over=2.0,front='OOO',back='OOO',side='OOO',orn=0,upper=dict(w=3.,d=2.9,nx=1,ny=1,roof='moim',col=1.25,over=1.75,front='N',back='N',side='N',orn=0,ridge='plaster')),tiers=[[1.0,.38],[2.0,.34]],board_y=1.78,board_z=6.62,bw=1.9,bh=.62,finial=9.75),flat=20)
put('서노대','seonodae','nodae_w',(-594.5,-181.9),83.35,-3.4,{})
put('서북각루','seobuk-gangnu','gakru',(-742.2,208.),hz.top(-742,214),126.,dict(spec=dict(w=6.2,d=5.2,nx=3,ny=2,roof='pal',col=2.35,over=1.3,front='RRR',back='RRR',side='RR',orn=0),lift=1.55,tall=1.),keep=8)
put('화양루','hwayangnu','gakru',(-395.2,-777.2),hz.top(-404,-776),0.,dict(spec=dict(w=7.4,d=3.9,nx=3,ny=2,roof='pal',col=2.45,over=1.25,front='RRR',back='RRR',side='RR',orn=0),lift=.8,wall=None,stone=.62,socle=.3),keep=8)
put('동남각루','dongnam-gangnu','gakru',(252.8,-445.4),hz.top(256,-450),-90.,dict(spec=dict(w=4.6,d=4.4,nx=2,ny=2,roof='pal',col=2.35,over=1.25,front='RR',back='RR',side='RR',orn=0),lift=1.5,tall=1.),keep=8)
put('동북공심돈','dongbuk-gongsimdon','gongsim_ne',(679.6,757.),hz.top(676,764)-.03,-115.,{},keep=10)
put('서남암문','seonam-ammun','ammun',(-433.,-588.2),hz.top(-436,-593)-.02,-86.,dict(site=dict(w=11.6,lo=0.,li=0.,za=0,zb=0),floor=0.,top=4.7,aw=1.9,ah=2.5,deep=4.6,roof=dict(w=4.4,d=2.9,nx=2,ny=1,roof='pal',col=2.1,over=1.1,front='OO',back='OO',side='O',orn=0)),keep=8)
# drill hall: three courts that step down to the south-east inside a stepped wall
o=np.array((551.6,660.)); f=np.array((np.cos(np.radians(-57.6)),np.sin(np.radians(-57.6)))); r=np.array((-f[1],f[0])); at=lambda s,t:(o+f*s+r*t).round(2).tolist(); zz=(21.6,20.4,19.7)
put('동장대','dongjangdae','jangdae',tuple(o),zz[0],-57.6,dict(spec=dict(w=14.2,d=11.,nx=5,ny=4,roof='pal',col=3.0,over=1.95,front='OOOOO',back='OOOOO',side='OOOO',orn=0),name='鍊武臺',tiers=[[1.25,.45]],bw=2.1,bh=.8,board_z=3.15,board_y=6.6))
DECK=[{'ring':[at(-14,-20),at(17,-20),at(17,20),at(-14,20)],'z':zz[0],'wall':'ashlar'},{'ring':[at(17,-20),at(36,-20),at(36,20),at(17,20)],'z':zz[1],'wall':'ashlar'}]
line=[(*at(-14.4,0),zz[0]),(*at(-14.4,20.4),zz[0]),(*at(17,20.4),zz[0]),(*at(17.2,20.4),zz[1]),(*at(36,20.4),zz[1]),(*at(36.2,20.4),zz[2]),(*at(49.,20.4),zz[2]),(*at(49.,3.),zz[2])]; mir=[(*at(49,-3),zz[2]),(*at(49.,-20.4),zz[2]),(*at(36.2,-20.4),zz[2]),(*at(36,-20.4),zz[1]),(*at(17.2,-20.4),zz[1]),(*at(17,-20.4),zz[0]),(*at(-14.4,-20.4),zz[0]),(*at(-14.4,0),zz[0])]
for i,l in enumerate((line,mir)): put('',f'yeonmudae-wall-{i}','fence',tuple(o),zz[0],-90,dict(line=[[round(x-o[0],2),round(y-o[1],2),round(z-zz[0],2)] for x,y,z in l]),clear=False)
put('','yeonmudae-steps','treads',at(17,0),zz[1],-57.6,dict(w=8.6,h=round(zz[0]-zz[1],2)),clear=False); put('','yeonmudae-steps-2','treads',at(36,0),zz[2],-57.6,dict(w=5.,h=round(zz[1]-zz[2],2),n=4,cheeks=[-1.,1.]),clear=False)
for i,l in enumerate(([(-17.5,-11.5,-1.5),(-9,-13.2,-.75),(-3.3,-13.9,-.45)],[(3.2,-13.9,-.45),(9.5,-13.4,-.45),(15.5,-11.6,-.5)])): put('',f'banghwa-wall-{i}','fence',(121.9,566.),zb,-90,dict(line=l,h=1.8,step=6.,t=.62,mat='jeondol',foot=.42),clear=False)
put('','yongyeon-pines','windpines',(147.,608.),5.5,-90,dict(at=[[-1.6,-.6,0,20,6.8],[1.7,-2.6,0,140,5.6],[-3.4,3.2,0,250,5.9],[2.8,3.6,0,310,5.0]]),clear=False,r=9.)
SKIP=['way/1026075987','way/1026075990','way/1026075993','way/1026075996','way/1026075999','way/1024546134','way/1024546138','way/1024560868','way/1026075980','way/1184806094','way/38321179','way/1184619460','way/1026076005','way/1024546133','relation/15611203','relation/15618779','way/1026076007','way/38141806','way/1026076002','way/1026076003','way/1026076004','way/1137849746','way/1151414887','way/1152324542',*[f'way/{k}' for k in range(1024560873,1024560889)],*[f'way/{k}' for k in(1024546127,1024546128,1024546129)]]
def strip(c,turn,a,b,w): f=np.array([np.cos(np.radians(turn)),np.sin(np.radians(turn))]); r=np.array([-f[1],f[0]]); return [(np.array(c)+f*x+r*y).round(2).tolist() for x,y in((a,-w),(b,-w),(b,w),(a,w))]
disc=lambda x,y,r:[[round(x+r*np.cos(t),1),round(y+r*np.sin(t),1)] for t in np.linspace(0,2*np.pi,25)[:-1]]
YARD=[d['ring'] for d in DECK]+[[[111,538],[133,538],[135,562],[109,562]],[at(36,-20),at(49,-20),at(49,20),at(36,20)],disc(-580,-186,19)]
PAVED=[strip(c1,122.6,-46,40,4.),strip(c2,-90,-26,40,4.),strip(c3,180,-30,14,3.2),strip(c4,0,-34,14,3.2)]
REGION={'skip':SKIP,'edge':'pond','soil':False,'yard':YARD,'paved':PAVED,'rubble':[[[83,300],[220,300],[220,640],[83,640]]],'pins':[*[[x,y,z] for y,z,X in((757.8,30.3,(661.6,673.6,685.6)),(745.8,30.2,(661.6,673.6,685.6)),(745.8,29.4,(649.6,697.6)),(733.8,28.7,(661.6,673.6,685.6))) for x in X],[120.3,565.4,9.2],[120.3,553.3,8.75],[132.3,553.3,8.8],[132.3,565.4,5.6],[108.3,565.4,8.1],[108.3,553.3,7.4],[120.3,577.4,4.7],[108.3,577.4,4.8],[132.3,577.4,4.7],[120.3,541.3,7.6],[132.3,541.3,8.2],[144.3,541.3,8.5],[144.3,553.3,5.6]],'works':W,'channels':CHAN,'decks':DECK,'rise':[[255,-441,24,4.5]],'level':[[*c1,34,z1],[*c2,36,z2],[*c3,24,z3],[*c4,26,z4],[-582,-185,24,83.3],[*at(18,0),44,zz[2]],[78.8,563.8,26,5.3]],'bank':.8,'willows':[[176,585,1.],[185,602,1.1],[170,634,1.],[150,647,1.05],[124,633,1.],[104,612,1.]],'trees':[]}
SITE={"main":{"at":[100,566],"r":45,"h":16},"dist":150,"front":-110,"turf":True,"towers":420,"scrub":[[[[100,579],[116,576],[123,579],[131,573],[140,559],[152,546],[165,541],[168,552],[150,575],[135,588],[110,590]],34,0.32,"broadleaved",1.2]],"clear":[[121,564,22],[78,550,34],[-222,712,64],[4,-540,50],[4,-598,46],[-262,765,40],[-627,352,34],[748,593,34]]}
