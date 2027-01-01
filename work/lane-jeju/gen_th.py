import sys,os; sys.path.insert(0,os.path.expanduser('~/.cache/msa-diorama/lane-jeju')); from lib import *; sys.path.insert(0,os.getcwd()); import land,numpy as np
from scipy.ndimage import gaussian_filter1d
from shapely.geometry import Polygon,LineString,Point,MultiPolygon
from shapely.ops import unary_union
sid='tour-128202'; d=json.load(open(f'../../public/dioramas/tours/{sid}.json')); fl=lambda q:np.array(q,float).reshape(-1,2)*[1,-1]
way=lambda o:next(fl(p['line']) for p in d['paths'] if p['osm']=='way/'+str(o)); area=lambda o:next(Polygon(fl(a['ring'])).buffer(0) for a in d['areas'] if a['osm']==str(o))
def smooth(q,st=2.,s=3.): L=LineString(q); u=np.linspace(0,L.length,int(L.length/st)+1); p=np.array([L.interpolate(a).coords[0] for a in u]); return gaussian_filter1d(p,s,axis=0,mode='nearest')
bike=smooth(way(285603922)); lane=smooth(way(288568653),2.,2.2); wood=area('way/1414018513'); river=area('relation/18080660'); stream=area('way/886645692'); pond=area('way/886645691')
# the flood plain is level; the surface model carries the river bank far inland
PLAIN=-.9; off=lambda q,a:np.array(LineString(q).offset_curve(a).coords)
south=off(bike,-4.5); south=south if south[0][0]<south[-1][0] else south[::-1]
plain=Polygon(np.r_[south,[(450,-190),(330,-172),(250,-158),(160,-140),(95,-104),(58,-84),(28,-32),(-20,-4),(-60,8),(-84,8)]]).buffer(0); plain=max(plain.geoms,key=lambda g:g.area) if isinstance(plain,MultiPolygon) else plain
FL=[[np.round(np.array(plain.exterior.coords),1)[:-1].tolist(),PLAIN,26,1]]
rel=land.Relief(d['origin']['lat'],d['origin']['lon'],450); [rel.strand(np.array(q,float),z=z,reach=w[0],fill=True) for q,z,*w in FL]; rel.settle(pins=[]); Z=lambda p:np.asarray(rel.at(np.asarray(p)[:,0],np.asarray(p)[:,1]),float)
def drop(pre):
    L=open('landmarks.json').read().rstrip('\n').split('\n'); b=[l.rstrip(',') for l in L[1:-1] if not json.loads(l.rstrip(','))['id'].startswith(pre)]; open('landmarks.json','w').write('[\n'+',\n'.join(b)+'\n]\n')
ID='taehwa-'; drop(ID)
def node(k,c,make,args,name='',r=40,note='',turn=-90,**kw): put(sid,*c,dict(id=ID+k,name=name,make=make,z=0,r=r,keep=1,clear=False,turn=turn,note=note,args=args,**kw))
EYE=np.array([63.7,-152.2])   # where the opening view stands
loc=lambda q,c:np.round(np.c_[np.asarray(q)[:,:2]-c,Z(q) if np.asarray(q).shape[1]<3 else np.asarray(q)[:,2]],2).tolist()
# the walk through the grove, in stretches
S_=np.r_[0,np.cumsum(np.linalg.norm(np.diff(lane,axis=0),axis=1))]; at=lambda u:np.array([np.interp(u,S_,lane[:,k]) for k in(0,1)]); EN=next(u for u in np.arange(0,40,.25) if wood.buffer(-.6).contains(Point(at(u)))); print('enters',EN); cutlane=[EN,70,140,210,280,350]
edge=wood.buffer(-.4); ring_=lambda P,c:np.round(np.array(P.exterior.coords)[:-1]-c,1).tolist()
for i,(a,b) in enumerate(zip(cutlane[:-1],cutlane[1:])):
    c=at((a+b)/2).round(1); w=(S_>a-16)&(S_<b+16); q=lane[w]; u0=a-S_[w][0]; u1=b-S_[w][0]; part=edge.intersection(Point(c).buffer((b-a)/2+30)); part=(max(part.geoms,key=lambda g:g.area) if isinstance(part,MultiPolygon) else part).simplify(.35)
    node(f'lane-{i}',c,'bamboolane',dict(line=loc(q,c),u0=round(float(u0),1),u1=round(float(u1),1),ring=ring_(part,c),seed=5+i,ends=[int(i==0),0],avoid=[[loc(bike,c),3.4]],label=i==2,**(dict(eye=(EYE-c).round(1).tolist()) if i==2 else {})),name='십리대숲' if i==2 else '',r=8.5,note='줄기의 간격과 기울기는 사진을 보고 정했다' if i==0 else '')
# the rest of the grove, seen from outside
ways=[[way(o),1.9] for o in(886645705,886645706,886645707,1184902332)]+[[lane[(S_>EN-1)&(S_<350)],13.],[lane[S_>=349],1.9],[bike,3.2]]
def grove(k,P,lanes=(),name=None,beyond=None,**kw):
    c=np.array(P.representative_point().coords[0]).round(1); x0,y0,x1,y1=P.bounds; gx,gy=np.meshgrid(np.arange(x0,x1+14,14),np.arange(y0,y1+14,14)); z=np.c_[gx.ravel(),gy.ravel()]; z=z[[P.distance(Point(q))<20 for q in z]]
    node(k,c,'bamboogrove',dict(ring=ring_(P.simplify(.4),c),z=loc(z,c),lanes=[[np.round(np.asarray(l)-c,1).tolist(),a] for l,a in lanes],**(dict(eye=(EYE-c).round(1).tolist()) if k=='grove-0' else {}),**kw),r=60,**({} if beyond is None else dict(beyond=beyond)))
grove('grove-0',wood,ways,seed=20,thin=.3)
west=area('way/1414018516')
grove('grove-1',west,[],seed=21,thin=.3)
q=np.array(bike)[1:-1]; c=q[len(q)//2].round(1); node('bikeway',c,'bikeway',dict(path=loc(q[::2],c)),r=60)
# first rows of the wood along the river road, which runs close under it
side=lambda u:1 if wood.distance(Point(BL.interpolate(u).coords[0]+np.array([-(t:=np.array(BL.interpolate(u+.5).coords[0])-np.array(BL.interpolate(u-.5).coords[0]))[1],t[0]])/np.linalg.norm(t)*6))<.5 else -1 if wood.distance(Point(BL.interpolate(u).coords[0]-np.array([-t[1],t[0]])/np.linalg.norm(t)*6))<.5 else 0
BL=LineString(bike); U_=np.arange(2,BL.length-2,2.); sd=np.array([side(u) for u in U_]); runs=[]
for u,v in zip(U_,sd):
    if v and runs and runs[-1][2]==v and u-runs[-1][1]<4.1 and runs[-1][1]-runs[-1][0]<46: runs[-1][1]=u
    elif v: runs.append([u,u,v])
print('road under the wood',runs)
for k_,(a,b,v) in enumerate(r for r in runs if r[1]-r[0]>10): q=np.array([BL.interpolate(u).coords[0] for u in np.arange(a,b+2.1,2.)]); c=q[len(q)//2].round(1); node(f'row-{k_}',c,'pathrow',dict(line=loc(q,c),side=int(v),seed=40+k_),r=9)
from shapely.geometry import box as rect
bank_s=rect(60,-449,449,-395).difference(river.buffer(7)).difference(unary_union([LineString(way(p['osm'][4:])).buffer(3.2) for p in d['paths'] if p['osm'].startswith('way/') and len(p['line'])>2])).difference(Point(239,-410).buffer(19)); parts_=[g.buffer(-1.2).buffer(1.2) for g in getattr(bank_s,'geoms',[bank_s]) if g.area>160]; parts_=[h for g in parts_ for h in getattr(g,'geoms',[g]) if h.area>160]; print('south bank',[round(g.area) for g in parts_])
for i_,g in enumerate(sorted(parts_,key=lambda g:-g.area)[:4]): grove(f'grove-s{i_}',g,[],seed=30+i_,beyond=0,litter=False)
# chrysanthemums between the grove and the stream
b0,b1=np.array([268,-180.]),np.array([372,-184.]); u=(b1-b0)/np.linalg.norm(b1-b0); v=np.array([u[1],-u[0]]); side=LineString(way(285603397)); field=Polygon([b0,b1,b1+v*62,b0+v*62]).difference(side.buffer(5)).difference(wood.buffer(5)); field=max(field.geoms,key=lambda g:g.area) if hasattr(field,'geoms') else field
rows=[]; R=np.random.default_rng(5); k=0
for s in np.arange(1.2,60,1.72):
    l=LineString([b0+v*s-u*2,b1+v*s+u*2]).intersection(field)
    for g in(l.geoms if hasattr(l,'geoms') else [l]):
        if g.is_empty or g.length<6: continue
        a,b=np.array(g.coords[0]),np.array(g.coords[-1]); L=np.linalg.norm(b-a); t=0.
        for e in [*np.arange(24,L-8,26.),L]:   # gaps to walk through
            p,q=a+(b-a)*t/L,a+(b-a)*(e-(1.3 if e<L else 0))/L; rows.append(['y' if R.random()<.84 else 'wp'[R.integers(2)],p,q]); t=e
    k+=1
for j in range(2):
    w_=[r for r in rows if ((r[1]+r[2])[0]/2<322)==(j==0)]; c=np.mean([(r[1]+r[2])/2 for r in w_],0).round(1)
    node(f'mums-{j}',c,'mumfield',dict(rows=[[r[0],*loc([r[1]],c)[0],*loc([r[2]],c)[0]] for r in w_],label=j==0,bars=True),name='국화밭' if j==0 else '',r=18,note='꽃밭의 자리와 크기는 안내도에 없어 길과 물길 사이의 빈터에 맞춘 추정' if j==0 else '')
# poppies north of the stream
pf=Polygon([(196,-70),(238,-69),(262,-101),(300,-103),(330,-99),(330,-121),(262,-120),(222,-112)]); pf=pf.difference(stream.buffer(5)); pf=max(pf.geoms,key=lambda g:g.area) if hasattr(pf,'geoms') else pf
c=np.array(pf.representative_point().coords[0]).round(1); x0,y0,x1,y1=pf.bounds; z=np.array([(x,y) for x in np.arange(x0,x1+9,9) for y in np.arange(y0,y1+9,9)]); node('poppy',c,'poppyfield',dict(ring=ring_(pf.simplify(.3),c),z=loc(z,c),wide=1.8),name='양귀비 꽃밭',r=13,note='자리는 추정')
# stepping stones over the stream
l=LineString([(150,-60),(128,-150)]); k=l.intersection(stream); k=max(k.geoms,key=lambda g:g.length) if hasattr(k,'geoms') else k; a,b=map(np.array,(k.coords[0],k.coords[-1])); e=(b-a)/np.linalg.norm(b-a); a,b=a-e*3.2,b+e*3.2; water=float(min(Z([a+(b-a)*t])[0] for t in np.linspace(0,1,9))); c=((a+b)/2).round(1); print('stones',a,b,water,Z([a,b]))
STONES=np.round([a-e*7,b+e*7],1).tolist(); node('stones',c,'streamstones',dict(path=np.round(np.c_[np.array([a+(b-a)*t for t in np.linspace(0,1,9)])-c,np.full(9,water-.05)],2).tolist(),shore=[[*np.round(p-c,2).tolist(),round(float(Z([p])[0]),2),round(float(np.arctan2(e[1],e[0])),2)] for m_ in range(1,6) for p in (a-e*(1.15*m_-.3)+np.array([-e[1],e[0]])*(.5*(m_%2)-.25),b+e*(1.15*m_-.3)+np.array([-e[1],e[0]])*(.25-.5*(m_%2)))]),name='징검다리',r=14)
# sign arch, pavilion, tower
p0=at(max(EN-1.6,.3)); t0=at(EN+3)-at(max(EN-1.6,.3)); rim=np.array(wood.buffer(1.0).exterior.coords); rimL=LineString(rim); pu=rimL.project(Point(p0)); n_t=-t0/np.linalg.norm(t0)
for k_,(a,b) in enumerate(((pu-34,pu-2.6),(pu+2.6,pu+34))): q=np.array([rimL.interpolate(v%rimL.length).coords[0] for v in np.arange(a,b+.1,1.5)]); c=q[len(q)//2].round(1); node(f'fence-{k_}',c,'fenceline',dict(line=loc(q,c)),r=20)
s_=np.array([n_t[1],-n_t[0]]); yard=Polygon([p0+s_*26-n_t*6,p0+s_*30+n_t*10,p0+s_*16+n_t*24,p0-s_*8+n_t*27,p0-s_*24+n_t*18,p0-s_*26-n_t*4]).difference(wood.buffer(.8)).difference(river.buffer(6)).difference(LineString(bike).buffer(4)).buffer(-5).buffer(5,quad_segs=12).union(Polygon([p0+s_*9+n_t*.2,p0+s_*9+n_t*9,p0-s_*9+n_t*9,p0-s_*9+n_t*.2]).difference(wood.buffer(.8))).buffer(1.5).buffer(-1.5); yard=max(yard.geoms,key=lambda g:g.area) if hasattr(yard,'geoms') else yard
def sheet(k,P,mat):
    c=np.array(P.representative_point().coords[0]).round(1); x0,y0,x1,y1=P.bounds; gx,gy=np.meshgrid(np.arange(x0-4,x1+8,4),np.arange(y0-4,y1+8,4)); z=np.c_[gx.ravel(),gy.ravel()]; z=z[[P.distance(Point(q))<6 for q in z]]; node(k,c,'groundsheet',dict(ring=ring_(P.simplify(.25),c),z=loc(z,c),mat=mat),r=40)
sheet('yard',yard,'grovepath'); sheet('mumsoil',field.buffer(1.6).buffer(-.3),'soil')
node('sign',p0.round(1),'signarch',{},name='은하수길 입구',r=6,turn=round(float(np.degrees(np.arctan2(-t0[1],-t0[0]))),1)); put(sid,-70.8,-4.9,dict(id=ID+'pavilion',name='만회정',make='riverpavilion',face=50,turn=50,flat=9,note='칸 수와 크기는 사진에서 어림한 추정',args=dict(spec=dict(w=8.4,d=5.4,nx=3,ny=2,roof='pal',paint='plain',col=2.9,base=.62,stair=0,over=1.35,front='ROR',back='RRR',side='RR'))))
wz=float(rel.at(200,-330)); print('river',wz); node('tower',(239.,-410.),'intaketower',{},name='태화강전망대',r=22,turn=18,note='층의 높이와 폭은 강 건너에서 찍은 사진의 비례로 쟀고 전체 높이는 안내 자료의 값에 맞췄다',skip=['way/827162211'],beyond=40)
L=open('landmarks.json').read(); L=L.replace('"id": "taehwa-tower", "name": "태화강전망대", "make": "intaketower", "z": 0',f'"id": "taehwa-tower", "name": "태화강전망대", "make": "intaketower", "z": {wz:.2f}'); open('landmarks.json','w').write(L)
def split(P,m):
    from shapely.geometry import box as B; x0,y0,x1,y1=P.bounds
    if max(x1-x0,y1-y0)<m: return [P]
    k=(x0+x1)/2 if x1-x0>y1-y0 else (y0+y1)/2; A=(B(x0,y0,k,y1),B(k,y0,x1,y1)) if x1-x0>y1-y0 else (B(x0,y0,x1,k),B(x0,k,x1,y1)); return [g for a in A for q in [P.intersection(a)] for g in(q.geoms if hasattr(q,'geoms') else [q]) if g.area>40 for g in split(g,m)]
hexes=[(round(float(x+(j%2)*9),1),round(float(y),1),12) for j,y in enumerate(np.arange(-360,80,15.5)) for x in np.arange(-450,450,18) if unary_union([wood,west,field,pf,yard,*parts_]).buffer(3).contains(Point(x+(j%2)*9,y))]+[(round(float(q[0]),1),round(float(q[1]),1),9) for q in off(bike,-9)[::5] if 120<q[0]<352]+[(round(-70.8+a,1),round(-4.9+b,1),8) for a,b in((0,0),(6,6),(10,-2))]
bank=off(bike,-6.5); reedy=stream.union(pond).buffer(7).difference(stream.union(pond).buffer(.4)); reedy=[np.round(np.array(g.exterior.coords)[:-1],1).tolist() for g in split(Polygon(reedy.exterior).buffer(0) if not hasattr(reedy,'geoms') else unary_union([Polygon(g.exterior) for g in reedy.geoms]),90)]
verge=split(Polygon(np.r_[off(bike,-7.4),off(bike,-12.)[::-1]]).buffer(0).difference(river.buffer(.6)).difference(unary_union([rect(a,-500,b,0) for a,b in((262,310),(346,372))])),90); verge=[np.round(np.array(g.exterior.coords)[:-1],1).tolist() for g in verge]; V=at(150); W=at(170); view=[*at(146).round(1).tolist(),round(float(Z([V])[0])+1.9,1),*at(163).round(1).tolist(),round(float(Z([W])[0])+3.2,1)]
dump(dict(infill=False,still=True,hour=10,main=dict(at=at(165).round(1).tolist(),r=26,h=12),view=view,floors=FL,skip=['way/1414018513','way/1414018516','way/827162211'],clear=[list(h) for h in hexes],ridges='farwood',autumn=.12,moor=dict(near=[reedy[:1]+verge,1.9],far=[reedy[1:],8.],paths=[[STONES,2.4]]),trees=1900,rim=3200,pine=.25,dirt='paths',tufts=[dict(line=np.round(off(bike,4.1)[::4],1).tolist(),n=2,off=.2,reach=.9,size=.44,dry=.3)],
 plant=[[*(bank[i]+R.normal(size=2)*.8).round(1).tolist(),'broadleaved',round(float(R.uniform(.55,.95)),2)] for i in range(14,len(bank)-8,13) if not 120<bank[i][0]<350]),f'sites/{sid}.json')
for u in (420,470,505): a,b=np.array(BL.interpolate(u).coords[0]),np.array(BL.interpolate(u-30).coords[0]); print('road view',u,a.round(1),b.round(1))
