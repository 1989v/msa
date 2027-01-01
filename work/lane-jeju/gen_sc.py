"""site settings and landmarks of the Suncheon bay marsh. Run from scripts/diorama"""
import sys,os; S_=os.path.expanduser('~/.cache/msa-diorama/lane-jeju'); sys.path[:0]=[os.getcwd(),S_]
from lib import *; import numpy as np; from isl_sc import ell,bp,I as ISL
from shapely.geometry import Polygon,LineString,Point,box,MultiPolygon; from shapely.ops import unary_union,polygonize
SID='tour-126730'; R=1100.; A=json.load(open(S_+'/osm_sc.json')); W={w['id']:(np.array(w['line'],float)+[50,600]) for w in A['ways']}
d=json.load(open(f'../../public/dioramas/tours/{SID}.json')); way=lambda i:np.array(next(p['line'] for p in d['paths'] if p['osm']==f'way/{i}'),float).reshape(-1,2)*[1,-1]
r1=lambda q,n=1:[[round(float(v),n) for v in p] for p in q]
# --- tidal basin: whatever the mapped shoreline keeps open to the sea
C=[LineString(W[i]) for i in(568185460,1265521088,1265521089)]; far=box(-2050,-2750,1400,1180); G=[g for g in polygonize(unary_union([far.exterior]+[c.intersection(far) for c in C]))]; B=max((g for g in G if g.contains(Point(300,-600))),key=lambda g:g.area)
if not B.contains(Point(100,900)): B=unary_union([B]+[g for g in G if g.contains(Point(100,900))])
B=B.buffer(0); print('basin',round(B.area/1e6,2),B.bounds,B.contains(Point(75,690)),B.contains(Point(140,1050)))
beds_=[W[539542785],W[568185500],W[568209855],W[1539087625]]; main=Polygon(W[539542786]).buffer(0)
lv=np.r_[way(1235344284),way(554798887)[-1:] if 0 else [(2,808),(15,866),(33,935),(50,1018),(68,1100),(86,1184)]]; B=B.difference(Polygon([*lv,(-2100,1184),(-2100,-130)]).buffer(0)); B=max(getattr(B,'geoms',[B]),key=lambda g:g.area); print('basin',round(B.area/1e6,2))
# --- the front of the main bed as the photograph shows it, and the strip west of it
front=[(-820,-239),(-800,-322),(-700,-300),(-590,-232),(-420,-212),(-250,-198),(-170,-222),(-90,-268),(0,-250),(95,-228),(150,-243),(165,-300),(178,-262),(210,-196),(270,-214),(300,-204),(318,-162),(400,-150)]
cutline=Polygon([*front,(400,-900),(-900,-900),(-900,-239)]).buffer(0); main=main.difference(cutline)
basin2=unary_union([B]+[Polygon(q).buffer(0) for q in beds_]).buffer(1.5).buffer(-1.)
if basin2.geom_type!='Polygon': basin2=max(basin2.geoms,key=lambda g:g.area)
basin=Polygon(basin2.exterior).simplify(.6)
# --- river: middle line of the map, width by eye
cl=W[74300502]; cl=cl[(cl[:,1]<1400)]; s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(cl,axis=0),axis=1))]
i0=int(np.argmin(np.hypot(*(cl-[75,690]).T))); hw=np.interp(s-s[i0],[-500,0,500,1100,1700,2500,3300],[36,34,31,33,44,58,80]); river=np.c_[cl,hw]; river=river[(river[:,1]>-2760)]
sec=way(1061949888); sec=np.c_[sec,np.full(len(sec),6.)]   # the gully behind the reed island under the hill
# --- the shore south of the hill, read by eye from a second photograph taken at the lookout (yaw, focal length, horizon and eye height fitted to the banks of the river)
YA,FA,VA,HA=np.load(S_+'/fit_a.npy'); EYE=np.array([715.6,-382.3])
def ba(q): q=np.array(q,float); d_=FA*HA/(q[:,1]-VA); l=(q[:,0]-480)/FA*d_; f=np.array([np.cos(YA),np.sin(YA)]); return EYE+np.outer(d_,f)+np.outer(l,[f[1],-f[0]])
south=Polygon(ba([(959,568),(860,530),(782,490),(735,466),(700,440),(668,408),(648,384),(645,362),(630,356),(585,352),(560,347),(505,346),(440,344),(425,349),(415,356),(360,365),(300,370),(225,372),(208,378),(255,382),(330,380),(392,379),(425,384),(395,391),(350,397),(305,401),(365,404),(425,402),(412,411),(440,421),(400,424),(330,418),(250,410),(190,404),(120,398),(75,390),(100,397),(170,409),(225,419),(235,428),(232,450),(300,450),(372,512),(475,575),(600,639),(959,639)])).buffer(0)
pools=[ba(q) for q in([(412,404),(440,396),(470,390),(500,387),(520,392),(548,401),(560,408),(552,418),(530,422),(500,422),(470,423),(440,421),(420,414)],[(446,366),(470,362),(476,368),(455,375),(443,373)],[(538,382),(575,379),(592,384),(612,392),(605,396),(565,391),(543,389)],[(582,422),(620,427),(657,434),(640,440),(600,438),(580,433)],[(588,352),(610,350),(636,356),(612,362),(590,361)])]
salt=[ba(q) for q in([(-60,354),(90,352),(200,356),(300,352),(390,343),(428,342),(440,350),(420,372),(430,392),(400,402),(440,425),(330,422),(250,412),(190,405),(120,397),(60,391),(-60,390)],[(412,404),(440,396),(470,390),(500,387),(520,392),(548,401),(560,408),(552,418),(530,422),(500,422),(470,423),(440,421),(420,414)],[(-60,392),(60,394),(130,402),(170,412),(120,420),(-60,424)])]
beds=[main]+[Polygon(q).buffer(0) for q in beds_]+[south.intersection(basin.buffer(-1))]; rv=Polygon(np.r_[river[:,:2],river[::-1,:2]]).buffer(0); rw=unary_union([LineString(river[i:i+2,:2]).buffer(river[i,2]+5) for i in range(len(river)-1)]+[LineString(sec[:,:2]).buffer(7.)])
beds=[b.difference(rw).intersection(box(-1096,-1900,1096,1096)) for b in beds]; rings=[np.array(p.exterior.coords)[:-1] for b in beds for p in getattr(b,'geoms',[b]) if p.area>200]
# narrow fringe of reeds between the river and its banks north of the bend
isl=[ell(*i) for i in ISL]
creeks=[[2.6,(262,-615),(205,-560),(150,-500),(137,-430),(168,-355),(192,-300)],[2.4,(20,-742),(-40,-660),(-108,-600),(-135,-500),(-120,-400),(-112,-300)],[3.0,(-330,-800),(-345,-690),(-300,-590),(-345,-480),(-385,-330),(-400,-250)],[3.2,(-620,-790),(-650,-660),(-610,-540),(-640,-420),(-620,-310)],[2.6,(-905,-930),(-900,-800),(-850,-660),(-860,-500),(-820,-380)],[1.8,(405,-420),(385,-395),(330,-400),(262,-395),(245,-330)],[1.8,(430,-330),(405,-300),(330,-310),(262,-300),(232,-255)],[2.4,(-950,-1120),(-1040,-1000),(-1150,-900),(-1230,-760)],[2.4,(-880,-1180),(-760,-1120),(-640,-1130),(-500,-1060),(-330,-1080)],[2.2,(-250,-880),(-180,-980),(-60,-1020),(60,-1100)],[2.2,(160,-740),(200,-850),(300,-930),(330,-1050)]]
# gullies from their mouth on the river to their head under the trees, with the width at the mouth, a little way in and at the head. The bends of the first three are read from the photograph, the rest from the second one; where the third leaves the picture its way to the river is a guess
fork_=r1(bp(*zip(*[(598,492),(640,500),(700,508),(760,520),(806,536)])))
gullies=[[[[512,-346],[517,-360],[515,-375],[509,-388],[504,-400],[511,-408],[528,-411],[547,-417],[562,-424],[577,-431]],[7.5,3.6,1.5]],
         [[[516,-366],*fork_],[3.0,2.2,1.1]],
         [[[413,-490],[428,-497],[444,-503],[458,-511],[474,-517],[487,-510],[491,-494],[488,-478],[494,-466],[499,-456],[500,-440],[504,-432],[514,-434],[530,-436],[548,-435],[563,-439],[578,-447]],[7.0,3.8,1.7]],
         [[[499,-454],[509,-459],[519,-470],[527,-476]],[2.2,1.7,1.0]],
         [[[458,-512],[462,-530],[472,-550],[484,-571],[501,-595],[520,-615],[538,-636],[551,-644],[563,-650]],[3.0,2.6,1.4]],
         [[[529,-625],[545,-604],[548,-583],[555,-553],[566,-540]],[2.0,1.7,1.0]],
         [[[387,-531],[400,-540],[413,-546],[421,-558],[425,-574],[425,-587],[446,-590],[472,-601],[479,-613],[484,-626],[472,-648],[479,-654],[492,-651],[499,-664],[498,-687],[493,-705],[490,-728],[478,-765],[470,-800]],[7.5,4.2,2.6]],
         [[[424,-568],[435,-560],[451,-546],[463,-540]],[2.4,1.9,1.0]],
         [[[410,-545],[399,-565],[394,-577],[397,-600],[394,-640],[391,-667],[400,-682],[408,-702]],[3.2,2.6,1.9]]]
deck=[way(i) for i in(474835200,474835201,474835202,629127641,1061451569,1061451573,1061439497,1061451574)]; walks=[r1(q) for q in deck[:4]]
print('south',round(south.area),[round(x) for x in south.bounds],'salt',[round(Polygon(q).buffer(0).area) for q in salt],'pools',[round(Polygon(q).buffer(0).area) for q in pools]); print('beds',[round(Polygon(q).area) for q in rings],'sizes',len(json.dumps(r1(np.array(basin.exterior.coords)))))
if __name__=='__main__':
    bl=r1(np.array(basin.exterior.coords)[:-1]); args=dict(basin=bl,river=r1(river),beds=[r1(Polygon(q).simplify(.4).exterior.coords[:-1]) for q in rings],islands=[r1(q) for q in isl],creeks=[[c[0],*[list(p) for p in c[1:]]] for c in creeks],gullies=gullies,eye=[715.,-382.],walks=walks,open_=[[r1(sec[:,:2]),7.]],label=[[300,690],[120,-560],[470,-420],[215,-430],r1(ba([(300,361)]))[0]],pools=[r1(q) for q in pools],salt=[r1(q) for q in salt])
    put(SID,0,0,dict(id='suncheon-marsh',name='순천만 갈대 군락',make='estuary',z=0,r=60,keep=1,clear=False,turn=-90,note='물가와 물길은 지도, 둥근 갈대 군락의 자리는 용산전망대에서 본 사진을 눈으로 읽어 옮겼다. 물골의 가지와 물길의 너비는 추정',args=args))
    # ------------------------------------------------ boardwalk
    Z,HW=.45,1.35; w0=deck[0]; cut=next(i for i,p in enumerate(w0) if np.hypot(*(p-[381,582]))<3); loop=np.r_[w0[:cut+1],way(1061439497)[1:],way(1061451574)[1:]]; spur=np.array([(213,641),(208,638),(195,647)],float); net=[loop,way(474835201),way(474835202),way(629127641),spur]
    sq=lambda c,w,h,a:np.array([(c[0]+x*w/2*np.cos(a)-y*h/2*np.sin(a),c[1]+x*w/2*np.sin(a)+y*h/2*np.cos(a)) for x,y in((-1,-1),(1,-1),(1,1),(-1,1))])
    plates=[(sq((303.5,586.5),10.5,9.,-.97),-55.,[[300.8,583.6,35],[306.5,588.6,35],[303.2,581.4,-55]]),(sq((191.5,649.6),5.2,5.2,-.64),-37.,[[190.2,650.6,53]])]
    beds_u=unary_union([Polygon(q).buffer(0) for q in rings]); U=unary_union([LineString(l).buffer(HW,cap_style=2,join_style=1,resolution=3) for l in net]+[Polygon(p[0]) for p in plates]).buffer(.02).buffer(-.02)
    opened=unary_union([Point(183,814).buffer(2.1),Point(769,628).buffer(1.9)]); E=[g for p in getattr(U,'geoms',[U]) for g in(p.exterior,*p.interiors)]; edge=[]
    for l in E:
        q=np.array(l.coords); k=LineString(q).simplify(.05).difference(opened)
        for g_ in getattr(k,'geoms',[k]):
            g_=np.array(g_.coords); n_=max(1,int(round(LineString(g_).length/18.))); L=LineString(g_)
            for i in range(n_):
                a,b=L.length*i/n_,L.length*(i+1)/n_; u=[a,*[L.project(Point(v)) for v in g_ if a+.3<L.project(Point(v))<b-.3],b]; s_=np.array([L.interpolate(v).coords[0] for v in u]); m=(s_[0]+s_[-1])/2; m=np.array(LineString(s_).interpolate(.5,True).coords[0]); t=s_[1]-s_[0]; t/=np.hypot(*t)+1e-9; p0=(s_[0]+s_[1])/2
                if not U.contains(Point(p0+np.array([-t[1],t[0]])*.25)): s_=s_[::-1]
                edge.append(s_)
    chunks=[]
    for j,l in enumerate(net):
        L=LineString(l); n_=max(1,int(round(L.length/62.)))
        for i in range(n_): a,b=L.length*i/n_,L.length*(i+1)/n_; u=[a,*sorted(L.project(Point(v)) for v in l if a+.2<L.project(Point(v))<b-.2),b]; chunks.append((j,np.array([L.interpolate(v).coords[0] for v in u])))
    own=[min(range(len(chunks)),key=lambda c:LineString(chunks[c][1]).distance(Point(LineString(s_).interpolate(.5,True)))) for s_ in edge]; band=U.buffer(2.3).difference(U.buffer(.52)).intersection(beds_u); left=band; nn=0
    import land; rl=land.Relief(d['origin']['lat'],d['origin']['lon'],R); up=lambda p:max(Z,float(rl.at(*p))+.30) if p[0]>690 else Z
    for c,(j,l) in enumerate(chunks):
        m=np.array(LineString(l).interpolate(.5,True).coords[0]); cell=left.intersection(LineString(l).buffer(4.4)); left=left.difference(cell.buffer(.01)); rd=[r1((np.array(p.simplify(.12).exterior.coords)[:-1]-m)) for p in getattr(cell,'geoms',[cell]) if p.geom_type=='Polygon' and p.area>1.5]
        holes=[1 for p in getattr(cell,'geoms',[cell]) if p.geom_type=='Polygon' and p.interiors]; assert not holes,c
        z_=lambda q:[[round(float(a-m[0]),2),round(float(b-m[1]),2),round(up((a,b))-Z,2)] for a,b in q]
        put(SID,*m,dict(id=f'suncheon-walk-{c}',name='갈대숲 탐방로' if c==1 else '',make='reedwalk',z=0,r=40,keep=1,clear=False,turn=-90,note='널과 난간의 크기는 사진을 보고 정했다' if c==0 else '',args=dict(lines=[z_(l)],rails=[z_(s_) for s_,o in zip(edge,own) if o==c],reeds=rd,seed=3+c,**({'label':[[round(float(l[len(l)//2][0]-m[0]),1),round(float(l[len(l)//2][1]-m[1]),1)],[round(float(rd[0][0][0]),1),round(float(rd[0][0][1]),1)]]} if c==1 else {})))); nn+=1
    print('chunks',nn,'rails',round(sum(LineString(e).length for e in edge)),'band',round(band.area),'left',round(left.area))
    for i,(q,a,s_) in enumerate(plates): m=q.mean(0); put(SID,*m,dict(id=f'suncheon-plate-{i}',name='',make='deckplate',z=0,r=16,keep=1,clear=False,turn=-90,note='',args=dict(ring=r1(q-m,2),along=a,seats=[[round(x-m[0],2),round(y-m[1],2),b] for x,y,b in s_])))
    # ------------------------------------------------ bridge, sea wall, lookout, boats
    put(SID,104,842,dict(id='suncheon-bridge',name='무진교',make='marshbridge',z=0,r=90,keep=1,clear=False,turn=-90,note='양 끝과 길이는 지도, 가운데가 솟은 아치 모양은 기사에서 확인했다. 솟은 높이, 너비, 다리발은 추정',args=dict(a=[-78,28.5],b=[79,-28],za=1.35,zb=Z)))
    L=LineString(np.r_[way(1235344284),[(2,808),(15,862)]]).simplify(.5); n_=5
    for i in range(n_):
        a,b=L.length*i/n_,L.length*(i+1)/n_; u=[max(0,a-1),*[L.project(Point(v)) for v in L.coords if a<L.project(Point(v))<b],b]; s_=np.array([L.interpolate(v).coords[0] for v in u]); m=s_.mean(0); put(SID,*m,dict(id=f'suncheon-levee-{i}',name='',make='levee',z=0,r=60,keep=1,clear=False,turn=-90,note='둑의 높이는 추정' if i==0 else '',args=dict(line=r1(s_-m,2),top=1.5)))
    b=next(b for b in d['buildings'] if b['osm']=='way/1558605771'); q=np.array(b['ring'],float).reshape(-1,2)[:-1]*[1,-1]; m=np.array(Polygon(q).centroid.coords[0]); zg=float(rl.at(*m)); print('lookout',m,zg)
    put(SID,*m,dict(id='suncheon-lookout',name='용산전망대',make='lookout2',r=22,keep=1,flat=17,turn=-90,skip=['way/1558605771'],note='자리와 바깥선은 지도, 2층 목조는 시 보도자료. 기둥 간격, 층 높이, 난간은 추정',args=dict(ring=r1(q-m,2))))
    put(SID,718.6,-361.5,dict(id='suncheon-stair',name='',make='timberstairs',z=round(zg,2),r=10,keep=1,clear=False,turn=-90,note='',args=dict(a=[0.,6.6],b=[-.6,-5.1],z0=.1,z1=4.1)))
    for i,(x,y,a) in enumerate(((455,-392,-118),(150,742,-95))): put(SID,x,y,dict(id=f'suncheon-boat-{i}',name='생태체험선' if i==0 else '',make='tourboat',z=-1.45,r=12,keep=1,clear=False,turn=a-90,note='배의 모양은 사진, 크기는 추정' if i==0 else '',args={}))
    # ------------------------------------------------ site
    near_=lambda c,r_:[round(float(c[0]),1),round(float(c[1]),1),r_]; eye=m+[-8.0,-4.6]
    F=Polygon(basin.exterior).intersection(box(-R-420,-R-420,R+420,R+420)).simplify(3.); F=max(getattr(F,'geoms',[F]),key=lambda g:g.area)
    # ------------------------------------------------ rice fields behind the sea wall and north of the hill
    wood=unary_union([Polygon(np.array(a['ring']).reshape(-1,2)*[1,-1]).buffer(0) for a in d['areas'] if a['kind'] in('forest','grass','parking','water')]+[Polygon(np.array(b_['ring']).reshape(-1,2)*[1,-1]).buffer(6) for b_ in d['buildings']]).buffer(4); tracks=unary_union([LineString(np.array(p_['line']).reshape(-1,2)*[1,-1]).buffer(3.4) for p_ in d['paths']])
    gx=np.arange(-1092,1096,12.); hi=unary_union([box(x-6.2,y-6.2,x+6.2,y+6.2) for x in gx for y in gx if (x<300 or y>300) and abs(float(rl.at(x,y)))>(1.25 if x<0 else .9)])
    west=unary_union([box(-1094,-240,90,1094),box(80,-240,310,700)]); east=box(395,395,1094,1094); F2=unary_union([west,east]).difference(unary_union([basin.buffer(9),Polygon(basin.exterior).buffer(9),wood,tracks,hi.buffer(3),LineString(lv).buffer(11)])).buffer(-2).buffer(2); blk=[g_.simplify(1.2) for g_ in getattr(F2,'geoms',[F2]) if g_.area>1500]; print('fields',len(blk),round(sum(b_.area for b_ in blk)/1e4),'ha')
    put(SID,0,0,dict(id='suncheon-fields',name='',make='paddies',z=0,r=60,keep=1,clear=False,turn=-90,note='논의 구획은 농로 사이를 나눈 추정',args=dict(blocks=[r1(np.array(b_.exterior.coords)[:-1]) for b_ in blk])))
    hb=next(b_ for b_ in d['buildings'] if b_['osm']=='way/478976930'); hq=np.array(hb['ring'],float).reshape(-1,2)*[1,-1]; oc=np.array([-199.6,1029.6]); body=Polygon(hq).buffer(0).difference(Point(oc).buffer(11.6)).buffer(-1.5,join_style=2).buffer(1.5,join_style=2).simplify(1.4); body=max(getattr(body,'geoms',[body]),key=lambda g_:g_.area); zo=float(rl.at(*oc))
    put(SID,*oc,dict(id='suncheon-observatory',name='순천만천문대',make='wetlandtower',z=round(zo,2),r=40,keep=14,flat=24,turn=-90,skip=['way/478976930'],note='자리와 바깥선은 지도. 층과 띠, 돔, 계단, 전시관의 흰 틀은 잔디밭에서 찍은 사진. 사진에 안 보이는 뒤쪽 벽과 창은 추정',args=dict(body=r1(np.array(body.exterior.coords)[:-1]-oc,1))))
    near0=dict(z=round(zo,2),keep=1,clear=False,turn=-90)
    put(SID,*oc,dict(id='suncheon-obs-trees',name='',make='treerow',r=30,note='',args=dict(seed=6,at=[[7.6,-26.6,0,5.6,5.4,0],[5.2,-23.6,0,4.2,4.4,0],[13.9,-33.2,0,4.0,5.6,2],[10.6,-30.2,0,4.4,4.6,0],[-11.4,25.5,0,7.4,7.6,0],[-9.,32.6,0,7.,7.6,0],[47.,-54.,0,6.3,5.6,0],[21.3,-32.2,0,9.8,2.0,0]]),**near0))
    for i_,(x_,y_,a_) in enumerate(((.4,-17.9,dict(h=10.8,w=11.2,girth=.30,fork=1.1,n=6,seed=4,low=.10)),(-15.,16.6,dict(h=8.8,w=11.,girth=.30,fork=1.,n=7,seed=9,low=.08)))): put(SID,oc[0]+x_,oc[1]+y_,dict(id=f'suncheon-obs-tree-{i_}',name='',make='fantree',r=22,note='나무의 자리와 크기는 사진' if i_==0 else '',args=a_,**near0))
    put(SID,*oc,dict(id='suncheon-obs-pines',name='',make='redpines',r=30,note='',args=dict(at=[[12.6,-46.7,0,40,1.34],[17.9,-53.8,0,160,1.36],[27.,-60.,0,250,1.25],[36.,-64.,0,310,1.3]]),**near0))
    put(SID,*oc,dict(id='suncheon-obs-hedge',name='',make='clipped',r=14,note='',args=dict(lines=[[[3.6,-16.2,0],[5.2,-23.,0]],[[5.2,-23.,0],[6.4,-30.,0]]],w=1.3,h=.9,mats=['boxsprig']),**near0))
    lakes=[np.array(next(a_['ring'] for a_ in d['areas'] if a_['osm']==o_),float).reshape(-1,2)*[1,-1] for o_ in('way/559769288','way/559769290')]; lc=np.array([610.,-820.]); put(SID,*lc,dict(id='suncheon-saltpond',name='',make='saltpond',z=-.08,r=60,keep=1,clear=False,turn=-90,note='못의 자리는 지도, 둘레 갈대의 너비는 사진 비례로 어림',args=dict(rings=[r1(Polygon(q_).simplify(.6).exterior.coords[:-1]-lc) for q_ in lakes],skip=[r1(np.array(F0_.exterior.coords)[:-1]-lc) for F0_ in[basin.buffer(2).simplify(2).intersection(box(300,-1100,900,-400))] if F0_.geom_type=='Polygon'])))
    foot=Polygon([(520,-640),(650,-640),(655,-300),(610,-262),(560,-330),(480,-430),(470,-500)])
    site=dict(thin=['clearpane'],infill=False,still=True,hour=10,main='suncheon-marsh',view=[round(float(eye[0]),1),round(float(eye[1]),1),round(zg+4.1+2.1,1),330.0,-430.0,-1.0],floors=[[r1(np.array(F.exterior.coords)[:-1]),-2.7,-5.,1],*[[r1(np.array(b_.simplify(6).exterior.coords)[:-1]),-.32,0.,1] for b_ in blk]],dry=[r1(np.array(F.exterior.coords)[:-1])],grass=[r1(np.array(F.exterior.coords)[:-1]),r1(np.array(foot.exterior.coords)[:-1]),[[-1099,-240],[310,-240],[310,560],[90,560],[90,1099],[-1099,1099]],[[395,395],[660,395],[690,560],[740,640],[880,625],[1099,560],[1099,1099],[395,1099]]],skip=['way/74300502','way/1061949888'],trees=15000,pine=.93,rim=1500,ridges='farwood',low_suburbs=True,dirt='paths',
        clear=[near_(q_,9) for l in (loop,way(629127641)) for q_ in np.array([LineString(l).interpolate(v).coords[0] for v in np.arange(0,LineString(l).length,14)])]+[near_(q_,9) for q_ in np.array([L.interpolate(v).coords[0] for v in np.arange(0,L.length,15)])]+[near_(m,17),near_(m+np.array([13,-26]),17),near_(m+np.array([16,8]),11)]+[near_(eye+r_*np.array([np.cos(a_),np.sin(a_)]),11) for r_ in(10,24,38) for a_ in np.radians([150,167,184,201,218])]+[near_(eye+r_*np.array([np.cos(a_),np.sin(a_)]),12) for r_,s_ in((12,24),(27,17),(43,12),(60,9),(78,7),(96,6)) for a_ in np.radians(np.arange(226,264,s_))])
    # young pines down the slope in front of the eye, kept low enough to leave the gullies and the river in sight
    rp=np.random.default_rng(5); pines=[]; trod=unary_union([LineString(np.array(p_['line']).reshape(-1,2)*[1,-1]).buffer(1.9) for p_ in d['paths'] if Point(eye).distance(LineString(np.array(p_['line']).reshape(-1,2)))<1e9]+[Polygon(q).buffer(1.2)]); young=[]; low=[]
    def slope(step,r0,r1_,a0,a1):
        out=[]
        for x in np.arange(-r1_,r1_,step):
            for y in np.arange(-r1_,r1_,step):
                v=np.array([x,y])+rp.uniform(-.42,.42,2)*step; r_=np.hypot(*v); a_=np.degrees(np.arctan2(v[1],v[0]))%360
                if r0<r_<r1_ and a0<a_<a1 and not trod.contains(Point(eye+v)): out.append((v,r_))
        return out
    for v,r_ in slope(1.95,7.5,21.,138,262)+slope(3.1,21.,50.,138,262):
        gq=float(rl.at(*(eye+v))); tall=rp.random()<.13; h_=zg+6.2-r_*np.tan(np.radians(rp.uniform(24.6,26.4) if tall else rp.uniform(27.,32.)))-gq; h_=min(h_,rp.uniform(4.6,5.6) if tall else rp.uniform(3.4,4.8))
        if h_>1.7: young.append([round(float(v[0]),1),round(float(v[1]),1),round(gq-zg-.05,2),int(rp.integers(360)),round(float(h_),2)])
    for v,r_ in slope(2.3,7.,24.,138,262):
        gq=float(rl.at(*(eye+v))); e_=min(rp.uniform(.9,1.6),(zg+6.2-r_*np.tan(np.radians(30.))-gq)/1.7)
        if e_>.5: low.append([round(float(v[0]),1),round(float(v[1]),1),round(gq-zg-.05,2),int(rp.integers(360)),round(float(e_),2)])
    put(SID,*eye,dict(id='suncheon-regrowth',name='',make='regrowth',z=round(zg,2),r=52,keep=1,clear=False,turn=-90,note='나무의 모양은 전망대에서 찍은 사진, 자리는 추정',args=dict(pines=young,shrubs=low,fine=17.))); print('young',len(young),sum(np.hypot(*p_[:2])<17 for p_ in young),'low',len(low),'rise',min(p_[4] for p_ in young),max(p_[4] for p_ in young))
    for v,r_ in slope(7.5,52.,136.,140,224):
        gq=float(rl.at(*(eye+v))); size=min((zg+6.2-r_*np.tan(np.radians(rp.uniform(27.6,29.)))-gq)/12.,rp.uniform(.55,.8))
        if size>.22 and not basin.buffer(3).contains(Point(eye+v)) : pines.append([round(float(eye[0]+v[0]),1),round(float(eye[1]+v[1]),1),'needleleaved',round(float(size),2)])
    print('foot',len(pines))
    print('ground SW',[(a_,[round(float(rl.at(*(eye+r_*np.array([np.cos(np.radians(a_)),np.sin(np.radians(a_))]))))-zg,1) for r_ in(15,30,50,70,90,110)]) for a_ in(228,240,252,262)])
    for a_ in np.radians(np.linspace(225,266,13)):
        for r_ in(58,78,98):
            r_=r_+rp.uniform(-7,7); q_=eye+r_*np.array([np.cos(a_+rp.uniform(-.03,.03)),np.sin(a_)]); top=zg+6.2-r_*np.tan(np.radians(rp.uniform(13.,19.))); gq=float(rl.at(*q_)); size=min((top-gq)/12.,1.)
            if size>.22: pines.append([round(float(q_[0]),1),round(float(q_[1]),1),'needleleaved',round(float(size),2)])
    print('pines',[p_[3] for p_ in pines]); site['plant']=pines; site['clear']+=[near_(oc+np.array(p_),r_) for p_,r_ in(((-45,-4),38),((0,0),26),((10,-40),24),((45,-58),20))]+[near_(q_,15) for l_ in lakes for q_ in np.array([LineString(np.r_[l_,l_[:1]]).interpolate(v).coords[0] for v in np.arange(0,LineString(l_).length,18)])]
    json.dump({k:v for k,v in site.items()},open(f'sites/{SID}.json','w'),ensure_ascii=False); dump(site,f'sites/{SID}.json'); print('site',os.path.getsize(f'sites/{SID}.json'))
