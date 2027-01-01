"""writes the Juknokwon pieces: landmarks.json (jn-*), regions/juknokwon.json, sites/tour-128834.json"""
import sys,os; sys.path.insert(0,os.path.expanduser('~/.cache/msa-diorama/lane-jeju')); from lib import *; sys.path.insert(0,os.getcwd()); import numpy as np; import hill_jn as HJ
from scipy.ndimage import gaussian_filter1d
from shapely.geometry import Polygon,LineString,Point,MultiPolygon,box as rect
from shapely.ops import unary_union
sid=HJ.sid; d=HJ.d; rel=HJ.rel; ax,ZG=rel.drawn; fl=lambda q:np.array(q,float).reshape(-1,2)*[1,-1]
way=lambda o:next(fl(p['line']) for p in d['paths'] if p['osm']=='way/'+str(o)); B={b['osm'][4:]:fl(b['ring']) for b in d['buildings'] if b.get('ring') and b['osm'].startswith('way/')}
geoms=lambda P,a=0.:[g for g in getattr(P,'geoms',[P]) if g.geom_type=='Polygon' and g.area>a]; Z=lambda p:np.asarray(rel.at(np.asarray(p)[:,0],np.asarray(p)[:,1]),float)
def smooth(q,st=1.5,s=2.): L=LineString(q); u=np.linspace(0,L.length,int(L.length/st)+1); p=np.array([L.interpolate(a).coords[0] for a in u]); return gaussian_filter1d(p,s,axis=0,mode='nearest')
def drop(pre):
    L=open('landmarks.json').read().rstrip('\n').split('\n'); b=[l.rstrip(',') for l in L[1:-1] if not json.loads(l.rstrip(','))['id'].startswith(pre)]; open('landmarks.json','w').write('[\n'+',\n'.join(b)+'\n]\n')
ID='jn-'; drop(ID)
def node(k,c,make,args,name='',r=40,note='',turn=-90,z=0,**kw): put(sid,*c,dict(id=ID+k,name=name,make=make,z=z,r=r,keep=1,clear=False,turn=turn,note=note,args=args,**kw))
loc=lambda q,c:np.round(np.c_[np.asarray(q)[:,:2]-c,Z(q) if np.asarray(q).shape[1]<3 else np.asarray(q)[:,2]],2).tolist(); ring_=lambda P,c:np.round(np.array(P.exterior.coords)[:-1]-c,1).tolist()
def net(P,c,pad=14.):
    x0,y0,x1,y1=P.bounds; i0,i1=[int(np.clip(f,0,len(ax)-1)) for f in(np.searchsorted(ax,x0-pad)-1,np.searchsorted(ax,x1+pad))]; j0,j1=[int(np.clip(f,0,len(ax)-1)) for f in(np.searchsorted(ax,y0-pad)-1,np.searchsorted(ax,y1+pad))]; return [round(float(ax[i0]-c[0]),2),round(float(ax[j0]-c[1]),2),12.,np.round(ZG[i0:i1+1,j0:j1+1],2).tolist()]
# ------------------------------------------------------------------ paths: [line, half width, detailed]
main=way(444511455); w0=main[6:]; east=way(554724560)
PATHS=[('a',smooth(w0),1.9),('b',smooth(way(444511456)),1.8),('c',smooth(way(1263684294)),1.7),('d',smooth(way(1263684287)),1.7),('e',smooth(east),1.7),('f',smooth(way(1263684293)),1.4),('g',smooth(way(1263684288)),1.5),('h',smooth(way(1263684289)),1.4)]
wood=Polygon(fl(next(a for a in d['areas'] if a['osm']=='way/513330739')['ring'])).buffer(0)
yards=[Polygon(q) for _,q in HJ.YARDS]; houses=unary_union([Polygon(q).buffer(0) for k,q in B.items()]); PHQ=Polygon([(HJ.PH+HJ.e1*a+HJ.e2*b) for a,b in((-15,-9.5),(12,-9.5),(12,6),(-15,6))]); STEPS=LineString([HJ.FOOT,HJ.HEAD]).buffer(8.6,cap_style=2)
bamboo=wood.intersection(Polygon([(-130,-330),(310,-330),(310,120),(200,150),(130,205),(60,190),(20,160),(-60,128),(-120,70),(-150,10)])).difference(houses.buffer(4.5)).difference(unary_union([y.buffer(1.2) for y in yards])).difference(PHQ).difference(STEPS.buffer(1.)).buffer(-.8).buffer(.8)
bamboo=max(geoms(bamboo),key=lambda g:g.area); print('bamboo m2',round(bamboo.area))
DEEP=10.; taken=[]; used=Polygon(); k=0; pieces=[]
for n,q,half in PATHS:
    S_=np.r_[0,np.cumsum(np.linalg.norm(np.diff(q,axis=0),axis=1))]; inside=np.array([bamboo.buffer(.5).contains(Point(p)) for p in q]); i=0
    while i<len(q):
        if not inside[i]: i+=1; continue
        j=i
        while j+1<len(q) and inside[j+1]: j+=1
        L=S_[j]-S_[i]
        if L>12:
            m=max(1,int(round(L/52)))
            for t in range(m):
                a,b=S_[i]+L*t/m,S_[i]+L*(t+1)/m; pieces.append((n,q,S_,half,a,b))
        i=j+1
print('pieces',len(pieces),'length',round(sum(p[5]-p[4] for p in pieces)))
done=[]; VU=dict(path='b',u=70.,ahead=-24.,up=1.65,to=2.3); VU.update(json.load(open(os.path.expandvars('$S/jn_view.json'))) if os.path.exists(os.path.expandvars('$S/jn_view.json')) else {}); LAB=next(x for x,p in enumerate(pieces) if p[0]==VU['path'] and p[4]<=VU['u']+VU['ahead']*.6<=p[5])
for x,(n,q,S_,half,a,b) in enumerate(pieces):
    at=lambda u:np.array([np.interp(u,S_,q[:,k_]) for k_ in(0,1)]); mid=LineString([at(u) for u in np.linspace(a,b,40)]); R_=mid.buffer(half+DEEP,cap_style=2).buffer(0).intersection(bamboo).difference(used); G=geoms(R_,60)
    if not G: print('no room',n,round(a)); continue
    P=max(G,key=lambda g:g.distance(mid)*-1e6+g.area).simplify(.3); P=Polygon(P.exterior); used=used.union(P); c=at((a+b)/2).round(1); w=(S_>a-18)&(S_<b+18); l=q[w]; near=[[np.round(r_-c,1).tolist(),h_] for m_,r,h_ in PATHS if m_!=n for r_ in [r[np.linalg.norm(r-c,axis=1)<(b-a)/2+26]] if len(r_)>1]; done.append(P)
    node(f'path-{x}',c,'bamboohillpath',dict(line=np.round(np.c_[l-c,np.zeros(len(l))],2)[::2].tolist(),net=net(LineString(l).buffer(DEEP+3),c),u0=round(float(a-S_[w][0]),1),u1=round(float(b-S_[w][0]),1),half=half,deep=DEEP,at=c.tolist(),avoid=near,ring=ring_(P,c),seed=5+x,label=x==LAB),name='죽녹원 대숲길' if x==LAB else '',r=36,note='길의 선은 지도, 비탈을 깎은 모양과 줄기 간격은 사진을 보고 정했다' if x==LAB else '')
# ------------------------------------------------------------------ the rest of the wood
u=HJ.u_; e=np.array([u[1],-u[0]]); wl=np.array([HJ.FOOT+e*8.9+u*.6,[104,-303.4],[130,-286.4],[155,-269.9]]); o_=np.array([.548,-.836]); wl[1:]+=o_*2.2; wl=smooth(wl,2.,2.); WT=Z(wl)
H_=1.55; PH,e1,e2=HJ.PH,HJ.e1,HJ.e2; EYE=np.array([129.7,-320.7,-43.9]); field=Polygon([PH+e1*-30-e2*9,PH+e1*9.5-e2*9,PH+e1*9.5-e2*60,PH+e1*-30-e2*60])
def stature(P):
    """height of the culms behind the road wall: low at the wall, tall further up, and under the line of sight to the pavilion in front of it"""
    P=np.asarray(P,float); d=np.array([LineString(wl).distance(Point(p)) for p in P]); h=5.4+(11.5-5.4)*np.clip((d-3)/20,0,1); r=np.linalg.norm(P-EYE[:2],axis=1); l=(P-PH)@e1; end=-34.9+np.clip(-(l+8)/14,0,1)*5.; f=np.linalg.norm(PH-e2*9-EYE[:2]); cap=EYE[2]+(end-EYE[2])*np.minimum(r/f,1.)-np.maximum(Z(P),np.where(d<4,-43.2,-99)); s=np.array([field.exterior.distance(Point(p))*(1 if field.contains(Point(p)) else -1) for p in P]); k=np.clip(s/5+.6,0,1); return np.clip(np.where(k>0,np.minimum(h,np.maximum(cap,1.6)*k+h*(1-k)),h),1.6,13)
front=Polygon(np.r_[wl,(wl-o_*18)[::-1]]).buffer(0).union(field.intersection(Polygon(np.r_[wl,(wl-o_*60)[::-1]]).buffer(0))); roadside=front.intersection(bamboo.union(wood.buffer(3).difference(STEPS.buffer(.6)).difference(PHQ))).difference(unary_union([y.buffer(1.) for y in yards])).difference(used); roadside=max(geoms(roadside),key=lambda g:g.area); print('roadside',round(roadside.area))
c=np.array(roadside.representative_point().coords[0]).round(1); x0,y0,x1,y1=roadside.bounds; gx,gy=np.arange(x0-4,x1+8,4.),np.arange(y0-4,y1+8,4.); tall=[round(float(gx[0]-c[0]),2),round(float(gy[0]-c[1]),2),4.,[np.round(stature(np.c_[np.full(len(gy),a),gy]),2).tolist() for a in gx]]
edge=np.c_[wl-o_*.5,WT+H_-.1]; node('wood-road',c,'roadgrove',dict(ring=ring_(roadside.simplify(.3),c),net=net(roadside,c),tall=tall,at=c.tolist(),edge=np.round(np.c_[edge[:,:2]-c,edge[:,2]],2).tolist()),r=60)
rest=bamboo.difference(roadside.buffer(.3)); hol=[g for g in geoms(used.buffer(.6).buffer(-.6),30)]
def split(P,m):
    x0,y0,x1,y1=P.bounds
    if max(x1-x0,y1-y0)<m: return [P]
    k=(x0+x1)/2 if x1-x0>y1-y0 else (y0+y1)/2; A=(rect(x0,y0,k,y1),rect(k,y0,x1,y1)) if x1-x0>y1-y0 else (rect(x0,y0,x1,k),rect(x0,k,x1,y1)); return [g for a in A for g in geoms(P.intersection(a),60) for g in split(g,m)]
free=[h for g in split(rest.difference(used),150) for h in [Polygon(g.exterior)]]; print('woods',len(free),[round(g.area) for g in free])
for i,g in enumerate(free):
    g=g.simplify(.4); c=np.array(g.representative_point().coords[0]).round(1); hs=geoms(g.difference(rest).union(g.intersection(used)).buffer(.3).buffer(-.3),12)
    node(f'wood-{i}',c,'bamboohillwood',dict(ring=ring_(g,c),net=net(g,c),at=c.tolist(),holes=[ring_(Polygon(h.exterior).simplify(.5),c) for h in hs],step=2.95,seed=50+i,h=1.12),r=90)
# ------------------------------------------------------------------ entrance
deg=lambda v:round(float(np.degrees(np.arctan2(v[1],v[0]))),1)
node('gate',HJ.GATE.round(1),'gardengate',{},name='죽녹원 정문',r=22,z=-41.,turn=deg(-u),note='높이와 기둥 간격은 사진 속 사람 키로 어림했다')
c=((HJ.FOOT+HJ.HEAD)/2).round(1); node('steps',c,'planksteps',dict(path=[[*np.round(HJ.FOOT-c,2).tolist(),-45.55],[*np.round(HJ.HEAD-c,2).tolist(),-41.]],w=16.,n=30),r=12)
for i,(z,q) in enumerate(HJ.YARDS): c=np.mean(q,0).round(1); node(f'yard-{i}',c,'bambooyard',dict(ring=np.round(np.array(q)-c,1).tolist(),z=z),r=18)
c=wl[len(wl)//2].round(1); node('roadwall',c,'bambooroadwall',dict(line=np.round(np.c_[wl-c,WT-.05],2).tolist(),h=H_,seats=[6.5,10.4,14.,17.2,20.4]),r=45)
node('bonghwangru',HJ.PH,'phoenixhall',{},name='봉황루',r=17,z=-33.,turn=-63.8,skip=['way/597198283'],note='칸 수와 층의 모양은 사진에서 세었고, 칸 너비와 앉은 높이는 사진의 비례로 어림했다')
node('ticket',(59.1,-275.3),'ticketoffice',dict(w=12.4,d=5.4),name='매표소',r=9,z=-41.,turn=-56.3,skip=['way/1217231028'],note='칸 수와 벽의 모양은 사진에서 세었다')
node('dome',(66.3,-147.5),'artdome',{},name='이이남 아트센터',r=11,z=round(float(rel.at(66.3,-147.5)),2),turn=round(deg(np.array([78.5,-165])-np.array([66.3,-147.5])),1),skip=['way/1217231027'],note='유리 돔의 높이는 사진에서 어림했다')
# ------------------------------------------------------------------ the northern garden
def rc(o): import cv2; q=B[str(o)]; (x,y),(a,b),t=cv2.minAreaRect(q.astype(np.float32)); return (x,y),max(a,b),min(a,b),(t if a>=b else t+90)
def face(o,near): (x,y),a,b,t=rc(o); n=t-90; n=min((n,n+180),key=lambda v:abs((v-near+180)%360-180)); return round((n+180)%360-180,1)
def hall(o,name,bays,near,**k): (x,y),a,b,t=rc(o); ov=k.get('over',1.15); return dict(name=name,bays=list(bays),turn=face(o,near),w=round(a-2*ov*.82,1),d=round(b-2*ov*.82,1),paint='plain',steps=0,base=.45,**k)
HALLS={'way/513277977':hall(513277977,'식영정',(2,2),-105,roof='pal',front='OO',back='OD',side='OD',col=2.5),'way/513277983':hall(513277983,'송강정',(3,2),-76,roof='pal',front='OOO',back='DDD',side='OD',col=2.5,wood='old'),
 'way/513277985':hall(513277985,'광풍각',(3,3),-22,roof='pal',front='OOO',back='OOO',side='OOO',core='D',col=2.5,wood='old'),'way/513277993':hall(513277993,'명옥헌',(3,2),-43,roof='pal',front='RRR',back='RDR',side='RR',col=2.6),
 'way/513277979':hall(513277979,'우송당',(5,3),33,roof='pal',front='WDDDN',back='WNNNW',side='WNW',col=2.7,wood='old'),'way/513277980':hall(513277980,'죽로차 체험장',(6,2),123,roof='mat',front='DDDDDW',back='W',side='W',col=2.5,wood='old'),
 'way/513277984':hall(513277984,'한옥체험장',(5,3),-63,roof='pal',front='NDDDR',back='WNNNW',side='NWW',col=2.6,wood='old'),'way/513277975':hall(513277975,'죽로차 제다실',(5,3),-10,roof='pal',front='NDDDN',back='W',side='NWN',col=2.6),'way/513277976':hall(513277976,'죽로차 제다실',(5,3),-21,roof='pal',front='NDDDN',back='W',side='NWN',col=2.6),
 'way/513277992':hall(513277992,'청죽헌',(5,3),-92,roof='pal',front='NDDDN',back='W',side='NWN',col=2.6),'way/1263684291':hall(1263684291,'정자',(3,2),-70,roof='pal',front='OOO',back='RRR',side='RR',col=2.6,wood='fresh'),'way/1263684292':hall(1263684292,'정자',(3,2),-62,roof='pal',front='OOO',back='RRR',side='RR',col=2.6,wood='fresh')}
north=[[-178,85],[-160,190],[-150,240],[-90,300],[-98,355],[-60,372],[0,372],[6,420],[60,448],[190,449],[196,385],[130,300],[100,250],[40,215],[10,215],[-40,160],[-70,110],[-120,70]]
lawn=[[[-165,100],[-170,175],[-150,225],[-120,252],[-50,285],[20,285],[45,262],[0,230],[-30,190],[-62,150],[-80,110],[-120,82]],[[-90,300],[-95,345],[-60,366],[0,360],[8,412],[60,440],[150,446],[186,440],[150,350],[115,330],[95,300],[60,312],[0,300]]]
dump(dict(name='죽녹원',origin=dict(lat=d['origin']['lat'],lon=d['origin']['lon']),zones=[north],precinct=['way/513330739'],style='minga',soil=False,face=-63,modern=['죽녹원 화장실','죽향문화체험마을 화장실','way/1217455099'],height={'way/1217455099':4.2},halls=HALLS,lawn=lawn,swept=4.5,pins=HJ.pins),'regions/juknokwon.json')
allw=unary_union([bamboo.buffer(3),roadside.buffer(2),PHQ.buffer(3),*[y.buffer(3) for y in yards],STEPS.buffer(3)]); hexes=[(round(float(x+(j%2)*9),1),round(float(y),1),12) for j,y in enumerate(np.arange(-340,230,15.5)) for x in np.arange(-200,320,18) if allw.contains(Point(x+(j%2)*9,y))]
q,S_=next((q,np.r_[0,np.cumsum(np.linalg.norm(np.diff(q,axis=0),axis=1))]) for n,q,_ in PATHS if n==VU['path']); at=lambda u:np.array([np.interp(u,S_,q[:,k_]) for k_ in(0,1)]); V,W_=at(VU['u']),at(VU['u']+VU['ahead'])
import bamboohill as BH; c_=V.round(1); l_=q[np.linalg.norm(q-c_,axis=1)<60]-c_; cut_=BH.Cut(np.c_[l_,np.zeros(len(l_))],net(LineString(l_+c_).buffer(14),c_),1.8,c_); lev=lambda p:float(cut_.level(cut_.uv(*(p-c_)[:,None])[0])[0]); view=[*V.round(1).tolist(),round(lev(V)+VU['up'],1),*W_.round(1).tolist(),round(lev(W_)+VU['to'],1)]; print('view',view)
R_=np.random.default_rng(11); ways=unary_union([LineString(fl(p['line'])).buffer(3.4) for p in d['paths'] if len(p['line'])>2]); water=unary_union([Polygon(fl(a['ring'])).buffer(3) for a in d['areas'] if a.get('kind') in('water','pond') or a['osm'] in('way/708514864','way/708514865')]); green=unary_union([Polygon(q).buffer(0) for q in lawn]).difference(ways).difference(water).difference(houses.buffer(6.5)).difference(bamboo.buffer(4)); plant=[]
for _ in range(4000):
    x,y=R_.uniform(-180,200),R_.uniform(70,450)
    if len(plant)<74 and green.contains(Point(x,y)) and all((x-a)**2+(y-b)**2>7.5**2 for a,b,*_ in plant): plant.append([round(x,1),round(y,1),'needleleaved' if R_.random()<.42 else 'broadleaved',round(R_.uniform(.55,1.15),2)])
print('plant',len(plant)); dump(dict(plant=plant,infill=False,still=True,hour=15,main=dict(at=W_.round(1).tolist(),r=26,h=13),view=view,clear=[list(h) for h in hexes],ridges='farwood',trees=2600,rim=3200,pine=.35,dirt='paths'),f'sites/{sid}.json')
