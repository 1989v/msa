import sys,os; sys.path.insert(0,os.path.expanduser('~/.cache/msa-diorama/lane-jeju')); from lib import *; sys.path.insert(0,os.getcwd())
import numpy as np; from shapely.geometry import Polygon,LineString,Point,box; from shapely.ops import unary_union
sid='tour-126658'; Z0=-174.18; SEA=174.18; x=json.load(open(os.path.expanduser(f'~/.cache/msa-diorama/osmx/{sid}.json'))); C={l['osm']:np.array(l['line']) for l in x['lines']}
big=lambda p:p if p.geom_type=='Polygon' else max(p.geoms,key=lambda g:g.area); rel=lambda q,c:[[round(float(v[0]-c[0]),1),round(float(v[1]-c[1]),1),*[round(float(w),2) for w in v[2:]]] for v in q]; ROCKS=[]
ONLY=os.environ.get('ONLY','').split(',') if os.environ.get('ONLY') else None
def rock(id_,name,ring,c,spots,note='',**k):
    p=big(Polygon(ring).buffer(0)); ROCKS.append(p); a=dict(ring=(np.array(p.simplify(.6).exterior.coords)[:-1]-c).round(1).tolist(),spots=rel(spots,c),mat='strata',green='strataturf',surf=.9); a.update(k)
    for q in('horns','pillars'):
        if q in a: a[q]=rel(a[q],c)
    if 'decks' in a: a['decks']=[[rel(q,c),*v] for q,*v in a['decks']]
    put(sid,*c,dict(id=id_,name=name,make='skerry',z=Z0,r=a.pop('r',60),keep=1,clear=False,turn=-90,**(dict(note=note) if note else {}),args=a))
EST='해안선은 지도를 바탕으로 사진에 맞춰 다듬었고, 높이는 사진 여섯 장의 촬영 자리를 맞춰 어림한 추정'
# ---- the headland under the lighthouse
P1=[(168,-128),(180,-122),(188,-110),(200,-99),(212,-96),(222,-95),(234,-87),(238,-75),(234,-65),(240,-61),(252,-62),(268,-62),(282,-55),(295,-43),(299,-28),(293,-16),(300,-6),(318,3),(340,12),(362,19),(375,56),(358,71),(329,72),(309,76),(296,80),(280,80),(262,80),(240,80),(222,74),(212,60),(206,44),(196,36),(178,34),(160,30),(146,14),(140,-14),(140,-50),(146,-90),(152,-118)]
A_=[(229,-44),(232,-51),(246,-54),(262,-55),(276,-52),(287,-44),(291,-32),(287,-18),(291,-8),(286,0),(276,1),(266,-3),(256,-9),(246,-16),(240,-27),(235,-36)]   # the shelf reached by the walk
A2=[(238,-24),(246,-31),(258,-27),(270,-23),(282,-19),(289,-9),(295,4),(300,17),(296,23),(287,16),(277,9),(267,3),(256,-5),(247,-14),(241,-18)]   # the bench above it, along which the walk runs
B_=[(196,-77),(201,-85),(213,-88),(222,-86),(231,-78),(230,-65),(224,-58),(214,-56),(207,-62),(200,-68)]   # the shelf of the standing rock
B2=[(203,-73),(212,-77),(222,-76),(227,-69),(224,-61),(215,-58),(207,-64)]
CW=[(150,-112),(160,-118),(172,-116),(180,-106),(186,-94),(191,-82),(190,-72),(182,-66),(174,-72),(166,-84),(158,-98)]
SP=[(158,-92,43),(150,-104,42),(154,-85,48),(155,-72,51),(163,-60,48),(168,-42,50),(176,-44,47),(184,-42,44),(192,-38,45),(200,-37,45.5),(211,-31,43),(218,-28,42),(225,-28,38.5),(232,-24,44),(236,-28,37),(240,-14,34.5),(245,-6,29),(249,2,31),
 (184,-62,26),(190,-66,24.5),(198,-63,25),(206,-58,25),(214,-53,25.5),(222,-53,25),(230,-48,22),(184,-50,43.5),(190,-53,41),(197,-51,42),(204,-49,42.5),(210,-45,41.5),(216,-43,40),(223,-37,38.5),(231,-34,33),(238,-22,31),
 (160,-22,58),(172,-22,54),(186,-20,53),(200,-18,51),(212,-16,48.5),(222,-14,48),(232,-10,47.5),
 (150,0,70),(152,5,72.6),(162,8,71),(174,9,68.6),(184,8,66),(193,7,63.6),(197,0,62),(207,-3,59.6),(216,-4,57),(224,-3,53),(231,0,50.4),(236,4,49.8),(228,6,50.6),(234,9,49.4),(224,5,54),(239,12,48.6),(243,21,46.),(250,23.4,45.2),(262,25.6,44.5),(268,26.6,41.3),(276,27,41.2),(283,28,41.),
 (284.5,22.6,30),(276,22,35.4),(269,21.6,37.4),(264,22,40.),(257,22.4,42.8),(256,15,37),(247,16,43.6),(262,7,28.5),(254,4,31),(276,12,28),(285,15,26),(286.8,24,27),(287.4,34,32),(283,37.6,37),(262,-1,23),(272,3,22.6),(252,-3,26),
 (288,14,24),(292,10,22.8),(293,20,23.4),(299,26,23.2),(303,34,23.2),(306,44,23.),(299,42,24.6),(292,34,27),(288,29,29),(287,40,33),(296,48,25),
 (300,14,21),(309,24,21),(313,34,20.4),(316,46,17),(326,36,14),(328,22,12.5),(318,12,13.5),(308,4,15),(338,33,11.4),(338,24,10.5),(346,44,10),(354,56,7),(364,44,6),(364,28,5),(350,20,7),(334,52,11),(322,58,12),
 (246,36,46),(262,36,43),(272,38,41.5),(280,38,40),(232,36,57.6),(224,26,60),(234,46,58.6),(241,60,56.5),(248,52,54),(224,40,65),(216,34,71),(262,50,45),(212,14,62),(200,24,70),(184,22,74),(166,22,78),(262,52,41),(276,52,34),(286,60,22),(298,62,13),(308,66,8),(266,64,34),(248,64,42),(230,60,54),(218,46,62)]
from rise_tj import RISE2,GR as G0
FLAT=[[-78,-164,34,round(97.6-174.18,2)]]
def land_(x_,y_): 
    z=float(G0.at(x_,y_))+SEA+sum(h*math.exp(-(math.hypot(x_-a,y_-b)/r_)**4) for a,b,r_,h in RISE2)
    for a,b,r_,h in FLAT: f=math.exp(-(math.hypot(x_-a,y_-b)/r_)**4); z=z*(1-f)+(h+SEA)*f
    return z
P1_=Polygon(P1); IN_=LineString([(152,-118),(146,-90),(140,-50),(140,-14),(146,14),(160,30),(178,34),(196,36),(206,44),(212,60),(222,74),(240,80),(262,80),(280,80),(296,80)])
AUTO=[]
for t in np.arange(4,IN_.length-3,8.):
    a=np.array(IN_.interpolate(t-1).coords[0]); b=np.array(IN_.interpolate(t+1).coords[0]); d=(b-a)/np.linalg.norm(b-a); n=np.array([d[1],-d[0]]); m=(a+b)/2
    for o in(9.,19.):
        q=m+n*o
        if P1_.buffer(-4).contains(Point(q)) and min(math.hypot(q[0]-u[0],q[1]-u[1]) for u in SP)>9.: AUTO.append((*q.round(1),round(land_(*q)+(.6 if o<10 else 1.2),1)))
SP=SP+AUTO; print('auto',len(AUTO))
PIN=(262.,-10.)
rock('taejongdae-head','',P1,PIN,SP,EST,cell=.85,size=1.45,edge=[5.,9.],lean=.10,bed=1.0,thick=[1.1,3.4],dip=[.07,-.02],ribs=.75,turf=[.70,26],courses=[4.2,.95,.8],decks=[[A_,19.4,.022,.0],[A2,22.4,.012,.0],[B_,21.4,.0,.0],[B2,22.9,.0,.0],[CW,22.4,-.03,.0]],cap=['rustbed',4.2],zones=[[15.5,'tuff']],horns=[(178,-80,13,8),(184,-74,8,6),(171,-86,6,5)],seed=81,r=150,tufts=260)
0 and rock('mangbuseok','망부석',[(3.*math.cos(a),2.7*math.sin(a)) for a in np.arange(14)*math.pi/7],(0.,0.),[(0,0,.5)],cell=.3,size=.42,edge=[.2,.5],lean=0.,pillars=[(0,0,6.6,1.7,.95)],bed=.22,thick=[.35,1.],ribs=.25,turf=[9,99],seed=82,surf=0.,deep=1.2,dip=[0,0]) if 0 else None
put(sid,218,-66,dict(id='mangbuseok',name='망부석',make='stacked_stone',z=round(Z0+22.6,2),r=4,keep=1,clear=False,turn=-90,note='높이와 굵기는 사진 비례로 어림한 추정',args=dict(ring=[[-1.6,-1.1],[.2,-1.45],[1.45,-.9],[1.6,.5],[.7,1.3],[-.9,1.25],[-1.7,.3]],h=6.2,seed=4)))
# ---- the lighthouse and its buildings; heights are above the sea
g_=lambda q,c:[[round(a-c[0],2),round(b-c[1],2),*w] for a,b,*w in q]
put(sid,270,34.7,dict(id='yeongdo-light',name='영도등대',make='saucer_tower',z=round(Z0+42.4,2),r=10,keep=1,clear=False,turn=-90,note='높이 35 m 는 기사에 나온 값, 나머지 치수는 사진 비례',args=dict(h=35.,ports=[10.7,14.4,18.1,21.8])))
H=(260.,33.); px=lambda *q:[[round(a-H[0],2),b] for a,b in q]; op=lambda *q:[[s,round(u0-H[s%2],2),z0,round(u1-H[s%2],2),z1,m] for s,u0,z0,u1,z1,m in q]; yy=lambda a,b:[round(a-H[1],2),round(b-H[1],2)]
parts=[dict(profile=px((248,45.4),(248,57),(255.4,57),(277.4,46.4),(277.7,45.1),(271.6,44.7),(271.6,41.8),(262,41.8),(262,45.4)),y=yy(28.6,33.4),clad=.46,roof='concrete',kerb=.0,open=op((0,251.7,54.8,252.3,55.4,'dark'),(0,252.6,54.8,253.2,55.4,'dark'),(0,253.5,54.8,254.1,55.4,'dark'),(0,250.4,51.9,258.,52.8,'glass'),(0,258.1,50.5,260.2,52.8,'glass'),(0,253.9,50.9,254.5,51.9,'glass'),(0,253.9,48.0,257.8,49.2,'glass'),(0,258.3,46.2,260.2,49.1,'dark'),(0,261.5,48.6,262.0,49.2,'dark'),(0,262.3,48.6,262.8,49.2,'dark'),(0,263.1,48.6,263.6,49.2,'dark'),(0,264.6,42.3,271.2,44.6,'glass'),(1,29.6,42.3,32.,44.6,'dark'))),
 dict(profile=px((243.4,44),(243.4,57),(256.4,57),(256.4,44)),y=yy(33.4,39.4),roof='blockpaver'),
 dict(profile=px((243.2,58.8),(243.2,65.2),(257.4,65.2),(257.4,58.8)),y=yy(37.6,39.5),roof='concrete',open=op((0,243.4,59.1,257.2,64.7,'louvre'),(3,37.9,59.2,39.3,64.6,'louvre'))),
 dict(profile=px((237,46),(237,64.6),(257.4,64.6),(257.4,46)),y=yy(39.4,47.4),roof='roof_green',kerb=.75,open=op((0,244.6,57.1,246.,58.7,'dark'),(0,247.4,57.1,255.4,58.7,'glass'),(3,44.4,61.4,45.2,62.2,'dark'),(1,41.4,58.4,45.6,60.6,'glass'),(2,247,58.4,254,60.6,'glass'),(2,247,53.6,254,55.8,'glass'))),
 dict(profile=px((238.4,50),(238.4,64.6),(244.6,64.6),(244.6,50)),y=yy(47.4,57.),roof='roof_green',kerb=.35,open=op((3,53.2,61.,54.,62.,'dark'),(3,54.6,61.3,55.1,61.9,'dark'),(1,50,59.4,54.6,61.4,'glass'),(2,240.,59.4,243.,61.4,'glass'))),
 dict(profile=px((257,52.0),(257,52.7),(268.2,52.7),(268.2,52.0)),y=yy(33.8,35.6),roof='concrete')]
low=[(264,24.6),(284.,26.4),(285.4,37),(277.6,40.6),(268,41),(264,34)]; path=[(243.2,22.6),(250,24.4),(264.6,24.6),(264.6,28.8),(248,28.8),(242.6,27)]
decks=[dict(ring=g_(low,H),z=42.2,t=.6,mat='timber'),dict(ring=g_(path,H),z=45.9,t=.5,mat='timber')]
E3=lambda *q:[[round(a-H[0],2),round(b-H[1],2),z] for a,b,z in q]
rails=[E3((270.6,25.4,42.2),(283.7,26.7,42.2),(285.1,36.8,42.2),(277.4,40.3,42.2)),E3((243.8,23.1,45.9),(250,24.7,45.9),(264.2,24.9,45.9)),E3((248.2,28.9,57),(255.6,28.9,57),(277,28.9,46.8)),E3((255.4,33.1,57),(277,33.1,46.8)),E3((248.2,28.9,57),(248.2,33.2,57)),E3((257,34.,52.7),(267.4,34.,52.7)),E3((238.6,47.6,64.95),(238.6,56.8,64.95),(244.4,56.8,64.95),(244.4,47.4,64.95)),E3((257.2,33.6,57),(257.2,37.4,57))]
walls=[E3((263.4,24.3,42.1),(284.3,26.1,42.1),(285.8,37.2,42.1),(281,40,42.1),(270,42,42.1))]; ft=[37.,32.6,31.6,35.,39.]; walls=[[[*p,f] for p,f in zip(walls[0],ft)],[[*p,f] for p,f in zip(E3((242.8,22.3,45.8),(250,24.1,45.8),(264.4,24.3,45.8)),(43.,42.6,40.6))]]
walls=[w[::1] for w in walls]
put(sid,*H,dict(id='yeongdo-light-hall',name='영도 항로표지 관리소',make='cliffhouse',z=Z0,r=30,keep=1,clear=False,turn=-90,skip=['way/268369754'],note='평면은 지도, 높이와 창 자리는 사진 비례',args=dict(parts=parts,decks=decks,rails=rails,walls=walls,posts=E3() or [[round(a-H[0],2),round(b-H[1],2),41.9,z,r_] for a,b,z,r_ in((273.6,29.2,45.2,.3),(276.,29.2,45.4,.3),(276.,32.8,45.4,.3))])))
BT=[(289.4,25.2),(291.4,23.4),(294.2,23.6),(297.2,25.4),(299.8,28.6),(302.2,32.4),(304.2,36.4),(305.6,40.8),(306.2,45.2),(303,43.4),(299.6,40.4),(296,36.8),(293,33.2),(290.6,29.2)]; c=(297.5,33.8)
put(sid,*c,dict(id='yeongdo-light-prow',name='',make='prowhouse',z=round(Z0+23.2,2),r=12,keep=1,clear=False,turn=-90,skip=['way/268369639'],note='평면은 지도, 높이는 사진 비례',args=dict(ring=g_(BT,c),base=2.4,h=10.4,drum=[-1.2,-2.2,1.6,2.5],radar=[2.2,2.4,3.4,5.])))
from prev import load; import trimesh; from trimesh.ray.ray_pyembree import RayMeshIntersector; os.environ['SID']=sid
V,F,_=load(['taejongdae-head']); RM=RayMeshIntersector(trimesh.Trimesh(V,F,process=False))
def hz(p,r=.8):
    p=np.asarray(p,float)[:,:2]; q=np.concatenate([p+d for d in np.array([(0,0),(r,0),(-r,0),(0,r),(0,-r)])]); z=np.full(len(q),-9.); l,i,_=RM.intersects_location(np.c_[q,np.full(len(q),400.)],np.repeat([[0,0,-1.]],len(q),0),multiple_hits=False); z[i]=l[:,2]; return z.reshape(5,-1)
def lay(q,c,step=1.6,lift=.2,ends=(None,None)):
    L=LineString([v[:2] for v in q]); t=np.linspace(0,L.length,max(2,int(L.length/step)+1)); P=np.array([L.interpolate(v).coords[0] for v in t]); z=hz(P).max(0)+lift; z=np.pad(z,4,'edge'); z=np.array([z[i:i+5].max() for i in range(len(z)-4)]); z=np.convolve(z,np.ones(5)/5,'valid')
    for e,(v,o) in enumerate(zip(ends,(t,t[-1]-t))): z=z if v is None else z+(v-z)*np.clip(1-o/7,0,1)
    return [[round(float(a-c[0]),1),round(float(b-c[1]),1),round(float(h),2)] for (a,b),h in zip(P,z)]
def round_(q,n=2):
    q=np.array(q,float)
    for _ in range(n): q=np.r_[q[:1],np.stack([q[:-1]*.75+q[1:]*.25,q[:-1]*.25+q[1:]*.75],1).reshape(-1,q.shape[1])[1:-1],q[-1:]]
    return q.round(2).tolist()
c=(200.,5.); W=[(89,-52,108),(98,-47,104),(106,-37,98),(112,-27,92.2),(121,-17,86.4),(128,-9,83.4),(134,-3,81),(142,1,77),(152,5,73.6),(164,9,71.8),(175,10,69.4),(184,8.4,67),(193,8,64.6),(196.4,-1,62.8),(207,-3.4,60.4),(216,-5,57.8),(222,-4,54.6),(227,-2.4,51.6),(231.4,2,51.2),(234.4,7,50.6),(238.6,15,48.6),(242.4,21.4,46.2),(246,23.8,45.9)]
put(sid,*c,dict(id='taejongdae-walk',name='',make='climb',z=Z0,r=8,keep=1,clear=False,turn=-90,note='자리는 지도, 높이는 사진으로 어림한 추정',args=dict(paths=[g_(round_(W),c)],w=2.6,skirt=2.2,rail='timber',mat='concrete',tread='blockpaver')))
c=(276.,5.); put(sid,*c,dict(id='sinseon-walk',name='',make='climb',z=Z0,r=8,keep=1,clear=False,turn=-90,note='자리는 지도, 높이는 만든 바위를 따랐다',args=dict(paths=[lay([(284.6,37.6),(287.4,34.4),(287.8,28),(287.2,20),(284.4,14)],c,ends=(42.2,None)),[[round(a-276.,1),round(b-5.,1),z] for a,b,z in((264.4,26.2,45.9),(270.6,26.6,42.3))]],w=1.5,rail='white')))
c=(262.,-6.); put(sid,*c,dict(id='sinseon-rope',name='신선바위',make='ropewalk',z=Z0,r=8,keep=1,clear=False,turn=-90,note='밧줄 난간의 자리는 지도의 길, 기둥 간격은 추정',args=dict(paths=[lay([(286,12),(276,10.5),(268,8),(262,1),(255,-6),(250,-15),(246,-30)],c,2.6,.05)])))
put(sid,231.2,-.6,dict(id='taejongdae-ring',name='',make='split_ring',z=round(Z0+52.1,2),turn=65,r=6,keep=1,clear=False,note='크기와 방향은 사진 비례로 어림한 추정',args=dict()))
# ---- the shore on either side: cliffs that stand in front of the wooded slope
def strip(id_,line,inn,out,curve,seed,cell=2.1,size=3.8,edge=(4.,9.),**k):
    L=LineString(line); P=big(unary_union([L.buffer(inn,single_sided=True,cap_style=2,join_style=1),L.buffer(-out,single_sided=True,cap_style=2,join_style=1),L.buffer(1.)])); P=big(P.difference(P1_.buffer(-6.))); c=tuple(np.round(np.array(P.centroid.coords[0]))); sp=[]; r=np.random.default_rng(seed)
    for t in np.arange(5,L.length-3,11.):
        p=np.array(L.interpolate(t).coords[0]); q=np.array(L.interpolate(min(t+2,L.length)).coords[0])-np.array(L.interpolate(t-2).coords[0]); n=np.array([-q[1],q[0]])/np.linalg.norm(q)
        for d in np.arange(6.,inn-2,9.):
            v=p+n*(d+r.uniform(-1.5,1.5)); u=d/inn
            if P.buffer(-3).contains(Point(v)): sp.append((*v,max(2.,land_(*v)+(1.4 if u<.75 else .4),(np.interp(d,*zip(*curve))*r.uniform(.88,1.12)) if u<.75 else 0.)))
    rock(id_,'',P,c,sp,'해안선은 지도, 절벽 높이는 땅 높이 자료와 사진으로 어림한 추정',**{**dict(cell=cell,size=size,edge=list(edge),lean=.1,bed=1.0,thick=[1.4,4.2],dip=[.07,-.02],ribs=.9,turf=[.72,30],courses=[6.,1.5,1.],zones=[[15.,'tuff'],[21.,'rustbed'],[35.,'strata'],[39.5,'rustbed']],seed=seed,r=150,tufts=60),**k})
CO=[tuple(map(float,p)) for p in C['way/299826742']]; ix=lambda a,b:min(range(len(CO)),key=lambda i:math.hypot(CO[i][0]-a,CO[i][1]-b)); cut=lambda a,b:CO[ix(*a):ix(*b)+1]
HIGH=[(4,13),(14,28),(24,40),(40,50)]; MID=[(4,10),(14,20),(24,30),(40,40)]; LOW=[(3,4.5),(10,8.),(20,12.)]
strip('taejongdae-cliff',cut((-134,-289),(-4,-213)),54,3,HIGH,84); strip('taejongdae-cliff-2',cut((-4,-213),(152,-149))+[(164.,-132.)],50,3,HIGH,85); strip('taejongdae-cliff-4',cut((-60,-234),(41,-178)),66,2,[(4,11),(14,25),(24,37),(40,50),(60,62)],90); strip('taejongdae-cliff-3',cut((-329,-220),(-134,-289)),44,3,MID,86,cell=2.6,size=4.8)
strip('taejongdae-shore',cut((309,76),(279,182)),22,3,LOW,87,cell=1.5,size=2.7,edge=(1.5,4.),courses=[4.,.9,.7],thick=[.8,2.4]); strip('taejongdae-shore-2',cut((279,182),(391,387)),24,3,LOW,88,cell=2.2,size=4.,edge=(1.5,4.),courses=[5.,1.,.7],thick=[1.,2.8])
JU=[(164,-148),(146,-158),(132,-160),(116,-175),(129,-190),(143,-172),(154,-171),(169,-154)]; rock('taejongdae-skerry','',Polygon(JU).buffer(1.),(142.,-168.),[(142,-166,6),(132,-174,7),(156,-158,5),(124,-180,4),(150,-164,5)],'윤곽은 지도, 높이는 추정',cell=1.1,size=2.,edge=[1.,3.],mat='tuff',green='tuff',turf=[9,99],courses=[4.,.8,.7],seed=89,r=30)
for i,(p,h,w) in enumerate([((246,-72),3.4,6.),((262,-70),2.4,4.),((290,-62),2.8,5.),((306,-38),2.6,4.5),((238,-92),3.,5.),((196,-112),2.6,4.5),((318,-8),2.2,4.),((372,20),2.6,5.),((384,48),2.2,4.),((330,86),2.6,4.),((318,118),2.4,4.),((288,152),2.6,4.)]):
    r=np.random.default_rng(i+40); a=np.sort(r.random(11))*2*np.pi; R_=r.uniform(.6,1.2,11)*w; q=Polygon(np.c_[p[0]+np.cos(a)*R_*1.2,p[1]+np.sin(a)*R_*.85]).buffer(1.); rock(f'taejongdae-skerry-{i+2}','',q,p,[(*p,h)],'크기와 자리는 사진을 보고 정한 추정',cell=.8,size=1.6,mat='tuff',green='tuff',turf=[9,99],edge=[.9,1.8],courses=[2.6,.5,.4],thick=[.7,1.6],seed=170+i,r=10)
# ---- the viewing hall on the western cliff
OB=(-80.,-171.); put(sid,*OB,dict(id='taejongdae-lounge',name='태종대 전망대',make='disc_lounge',z=round(98.15-174.18,2),r=34,keep=1,clear=True,turn=round(-90+4),skip=['way/268369683','way/463036364'],note='자리와 길이는 지도, 높이와 모양은 사진 비례로 어림한 추정',args=dict(court=[[-27,-4],[-20,-13],[0,-15],[18,-13],[25,-6],[24,6],[14,12],[3,14],[-10,9],[-22,5],[-28,3]])))
c=(306.,52.); put(sid,*c,dict(id='sinseon-stair',name='',make='climb',z=Z0,r=8,keep=1,clear=False,turn=-90,note='자리와 높이는 사진으로 어림한 추정',args=dict(paths=[lay([(286,39),(292,43),(296,49),(302,52),(308,51),(314,55),(320,57),(327,55),(332,60)],c,ends=(38.,None))],w=1.5,rail='white')))
from land import sea_side
SEA_=[[[float(a),float(b)] for a,b in Polygon(q).buffer(0).simplify(1.5).exterior.coords] for q in sea_side(x['lines'],1100) if Polygon(q).area>2e5]; print('sea',[len(q) for q in SEA_])
sea_=unary_union([Polygon(q).buffer(0) for q in SEA_])
GAP=big(Polygon([(160,-126),(170,-150),(200,-140),(228,-120),(266,-88),(250,-58),(300,-66),(310,-20),(300,-14),(290,-20)]+P1[17:0:-1]).buffer(0).difference(P1_.buffer(-2.)).buffer(0))
INN=P1_.buffer(15.).difference(IN_.buffer(25.)); INN=big(INN); core=[INN]
for r_ in ROCKS[1:]:
    q=r_.difference(P1_); a_=q.intersection(sea_.buffer(9.)); core.append(a_.buffer(.1))
TL=[box(a,b,a+45.3,b+45.3) for a in np.arange(-450,450,45.) for b in np.arange(-450,450,45.)]; core_=unary_union(core).difference(sea_.buffer(-3.)); RIM=[[[round(float(a),1),round(float(b),1)] for a,b in g.simplify(.8).exterior.coords] for q in TL for k in[core_.intersection(q)] for g in(getattr(k,'geoms',[k])) if g.geom_type=='Polygon' and g.area>6]; print('rim',len(RIM))
RM2=RM; rg=np.random.default_rng(9); PL=[]; WL=LineString([w[:2] for w in W]); BLD=box(236,25,286,58)
CA=[(float(a),float(b)) for a,b in zip(rg.uniform(140,300,2600),rg.uniform(-20,78,2600))]; CZ=np.median(hz(CA,.6),0)
for (a,b),zz in zip(CA,CZ):
    q=Point(a,b)
    if not P1_.buffer(-2).contains(q) or BLD.buffer(2.5).contains(q) or WL.distance(q)<4.2 or min([9]+[math.hypot(a-u[0],b-u[1]) for u in PL])<4.4: continue
    side=b-np.interp(a,[134,152,175,196,216,231,243],[-3,5,10,6,-5,2,22])
    if a>246 and b<58 or a<=246 and side<3: continue
    if zz<16 or zz<0: continue
    PL.append([round(float(a),1),round(float(b),1),'needleleaved' if rg.random()<.8 else 'broadleaved',round(float(rg.uniform(.45,.8)),2),round(zz+Z0-.4,2)])
for (a,b),zz in zip([(float(a),float(b)) for a,b in zip(rg.uniform(142,244,900),rg.uniform(-105,4,900))],[None]*900):
    q=Point(a,b)
    if len(PL)>250 or not P1_.buffer(-3).contains(q) or WL.distance(q)<3.4 or math.hypot(a-231,b+1)<7 or min(math.hypot(a-u[0],b-u[1]) for u in PL)<3.6: continue
    zz=hz([(a,b)],1.2)[:,0]
    if np.median(zz)>38 and np.ptp(zz)<2.6: PL.append([round(a,1),round(b,1),'needleleaved' if rg.random()<.6 else 'broadleaved',round(float(rg.uniform(.22,.5)),2),round(float(np.median(zz))+Z0-.4,2)])
SEAB=sea_.union(GAP).buffer(5.); AL=unary_union([p.buffer(-7.) for p in ROCKS[1:]]+[P1_.buffer(-9.)]); nt=0
for a,b in zip(rg.uniform(70,330,15000),rg.uniform(-140,170,15000)):
    q=Point(a,b); h_=land_(a,b)
    if nt>1400 or h_<18 or P1_.contains(q) and IN_.distance(q)>10 or AL.contains(q) or SEAB.contains(q) or BLD.buffer(4).contains(q) or WL.distance(q)<4.6 or min(math.hypot(a-u[0],b-u[1]) for u in PL)<3.7: continue
    if math.hypot(land_(a+4,b)-land_(a-4,b),land_(a,b+4)-land_(a,b-4))/8<.62: continue
    nt+=1; PL.append([round(float(a),1),round(float(b),1),'needleleaved' if rg.random()<.7 else 'broadleaved',round(float(rg.uniform(.75,1.1)),2)])
print('trees',len(PL),nt)
site=dict(main=dict(at=[255,0],r=75,h=78),radius=430,dist=260,coast=SEA_+[[[round(float(a),1),round(float(b),1)] for a,b in GAP.exterior.coords]]+RIM,hill=True,infill=False,towers=False,low=True,pine=.8,trees=11000,rise=RISE2,flat=FLAT,plant=PL,clear=[[270,35,20],[245,42,18],[-80,-168,27],[297,34,14]],view=[338,-146,-120,254,0,-139])
dump(site,f'sites/{sid}.json')
print('ok')
