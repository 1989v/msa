import sys,os; sys.path.insert(0,os.path.expanduser('~/.cache/msa-diorama/lane-jeju')); from lib import *; from udo_coast import *
from shapely.geometry import Polygon,Point,box; from shapely.ops import unary_union,substring
sid='tour-127336'; RISE=[[190,-215,120,13],[-308,-342,46,24]]; rb=np.random.default_rng(3)
for _ in range(900):   # knolls and hollows a 30 m surface model has lost
    x_,y_=rb.uniform(-420,360),rb.uniform(-560,170)
    if len(RISE)<150 and np.hypot(x_-192,y_+156)>34 and np.hypot(x_+60,y_-150)>120: RISE.append([round(float(x_)),round(float(y_)),round(float(rb.uniform(13,34))),round(float(rb.uniform(.8,2.6)*rb.choice([1,1,-1])),1)])
rel=land.Relief(d['origin']['lat'],d['origin']['lon'],500,rise=[tuple(r) for r in RISE],hill=True); z0=rel.z0; sea=-z0
E0=Polygon(np.r_[q,[[380,700],[-700,700],[-700,-179]]]).buffer(0); O=E0.buffer(-23).buffer(23); O=O if O.geom_type=='Polygon' else max(O.geoms,key=lambda g:g.area)
beach=Polygon([(246,205),(262,222),(262,268),(284,300),(300,312),(330,330),(262,332),(228,300),(218,240),(232,210)]); land_=O.difference(beach).buffer(-9).buffer(9)
b=np.array((land_ if land_.geom_type=='Polygon' else max(land_.geoms,key=lambda g:g.area)).exterior.coords); b=b if Polygon(b).exterior.is_ccw else b[::-1]
a=np.hypot(b[:,0]+392,b[:,1]+182).argmin(); b=np.roll(b[:-1],-a,0); e=np.hypot(b[:,0]-372,b[:,1]-302).argmin(); foot=LineString(b[:e+1]); L=foot.length; print('len',round(L))
st=3.; f=np.array([foot.interpolate(s).coords[0] for s in np.arange(0,L,st)]); f=gaussian_filter1d(f,9/st,axis=0,mode='nearest'); t=np.gradient(f,axis=0); t/=np.linalg.norm(t,axis=1)[:,None]; n=np.c_[-t[:,1],t[:,0]]
cave=lambda x,y,r,h:h*np.exp(-(np.hypot(f[:,0]-x,f[:,1]-y)/r)**4); hol=np.max([cave(-222,-322,22,30),cave(-62,-385,34,30),cave(268,296,12,7),cave(290,95,14,6),cave(285,-70,18,8),cave(300,-285,16,6),cave(200,-460,16,5)],0)
mt=np.where(f[:,1]<-250,.52,np.where(f[:,0]>200,np.interp(f[:,1],[-250,-60,60,260],[.5,.42,.30,.12]),.4)); mt=mt*(1-.62*np.clip(hol/14,0,1)); mt=gaussian_filter1d(mt,5)
h0=np.array(rel.at(*(f+n*26).T))-sea; fo=np.clip(6+.62*mt*h0,7,21)+2.5*np.sin(np.arange(len(f))*st/47.); fo=gaussian_filter1d(fo,4)
for _ in range(60):   # where the shore turns sharply the crest would cross itself
    c_=f+n*fo[:,None]; tight=(np.gradient(c_,axis=0)*t).sum(1)<.45*st; tight=np.convolve(tight,np.ones(9),'same')>0
    if not tight.any(): break
    fo=gaussian_filter1d(np.where(tight,np.maximum(fo*.9,4),fo),1.5)
print('crest',round(fo.min(),1),round(fo.max(),1),LineString(f+n*fo[:,None]).is_simple)
h=np.array([rel.at(*(f.T+n.T*(fo+k))) for k in(5,13,22)]); top=gaussian_filter1d(np.minimum(np.maximum(h[0],sea+.9*(h[1]-sea)),np.minimum(h[1],h[2]))+.5,7/st); top=np.maximum(top,sea+7); fade=np.clip(np.minimum(np.arange(len(f)),np.arange(len(f))[::-1])*st/50,0.25,1); top=sea+(top-sea)*fade
bk=18+22*np.clip(hol/12,0,1); bk=np.where((f[:,1]<-455)&(f[:,0]>-60),70,bk); FL=LineString(f)
for i_ in range(len(f)):   # on a headland the two strips meet half way
    while bk[i_]>4 and FL.distance(Point(f[i_]+n[i_]*(fo[i_]+bk[i_])))<.9*(fo[i_]+bk[i_]): bk[i_]-=1.
bk=np.minimum(bk,np.min([np.roll(bk,q_) for q_ in range(-2,3)],0)+4); print('back',bk.min(),np.median(bk),bk.max())
c=f+n*fo[:,None]; k=slice(None,None,7); P=np.c_[c,top,np.full(len(f),sea-.8),.12+0*top,fo,hol][k].round(1); print(len(P),P[:,2].min(),P[:,2].max())
put(sid,0,0,dict(id='udo-cliff',name='우도봉 절벽',make='bluff',z=0,r=60,keep=1,clear=False,note='발치는 지도의 해안선, 윗면 높이는 30 m 표고 자료. 해식동굴 자리는 사진과 해안선의 만입으로 잡았고 파인 깊이와 층의 두께는 추정',args=dict(path=P.tolist(),cell=2.6,rows=20,back=bk[k].round(1).tolist(),hold=True,seed=31,rough=1.5,bed=1.7,dip=.035,mat='basalt',mantle=mt[k].round(2).tolist(),surf=1.1)))
put(sid,192,-156,dict(id='udo-light',name='우도등대',make='harbour',r=10,flat=14,turn=-90,note='높이 16 m 는 확인하지 못한 값',args=dict(h=16.,sides=20,r=2.2,house=False)))
put(sid,181,-178,dict(id='udo-light-old',name='',make='harbour',r=7,turn=-90,clear=False,note='1906년에 불을 켠 옛 등탑. 자리와 크기 추정',args=dict(h=7.5,sides=16,r=1.6,house=False)))
hull=Polygon(np.r_[f,[[380,700],[-700,700]]]).buffer(1.); rocks=[np.array(p.buffer(4.5).simplify(1.5).exterior.coords).round(1).tolist()[:-1] for p in getattr(E0.difference(hull).difference(beach.buffer(3)).buffer(-.8).buffer(1.6),'geoms',[]) if p.area>30 and p.centroid.x>-470]; print('reefs',len(rocks))
B=E0.intersection(beach.buffer(8)).difference(hull.buffer(.5)).buffer(-.6); B=B if B.geom_type=='Polygon' else max(B.geoms,key=lambda g:g.area); B=np.array(B.exterior.coords).round(1).tolist()[:-1]
POND=land.ring(next(a['ring'] for a in d['areas'] if a['osm'].endswith('7193'))).round(1).tolist(); PZ=float(np.median(rel.raw(*np.array(POND).T)))-z0; print('pond',PZ+z0)
band=lambda a0,a1,x0,x1:(np.r_[(f+n*a0)[(f[:,0]>x0)&(f[:,0]<x1)],(f+n*a1)[(f[:,0]>x0)&(f[:,0]<x1)][::-1]]).round(1)[::4].tolist()
rg=np.random.default_rng(8); LAND=Polygon(c).buffer(0) if False else hull.buffer(-22); clr=unary_union([Point(192,-156).buffer(26),Point(181,-178).buffer(12),Polygon(POND).buffer(8)])
def pat(x,y,a,b,t): u=np.arange(20)/20*2*np.pi; return np.c_[x+a*np.cos(u)*(1+.2*np.sin(3*u+t))*np.cos(t)-b*np.sin(u)*np.sin(t),y+a*np.cos(u)*(1+.2*np.sin(3*u+t))*np.sin(t)+b*np.sin(u)*np.cos(t)].round(1).tolist()
def clumps(m,size,num,scale):   # thickets in the hollows of the hill
    o=[]
    while len(o)<m:
        x,y=rg.uniform(-400,340),rg.uniform(-560,140); k=rg.uniform(*size)
        if not LAND.contains(Point(x,y)) or clr.distance(Point(x,y))<k+4: continue
        o.append([pat(x,y,k*1.6,k,rg.uniform(0,3)),int(num*(k/np.mean(size))**1.4)+2,round(scale*rg.uniform(.8,1.25),2),'needleleaved' if rg.random()<.35 else 'broadleaved',1.6])
    return o
TUS=[(150,-215,42,20,.6),(228,-120,34,16,1.2),(214,-30,40,14,1.5),(120,-150,30,16,.2),(-40,-330,46,18,.2),(-200,-255,40,18,2.6),(60,-330,44,20,.9),(236,-220,34,18,.7)]
dump(dict(main=dict(at=[245,-70],r=120,h=60),view=[-150,-660,sea+185,-60,-300,sea+45],front=44,dist=400,rises=[.09,.16,.25],coast=True,hill=True,rise=RISE,infill=False,towers=False,low=True,pine=.6,height={'way/1300180850':4},
 grass=[[190,-150,125],[205,20,110],[190,150,90],[120,-330,120],[60,-420,120],[-120,-330,90],[250,-330,90],[170,-470,80],[-250,-330,90],[60,-80,60],[300,-255,80],[20,-545,75],[-235,-190,70],[-75,-520,60],[320,-120,60]],
 floors=[[POND,round(PZ,1),24,1]],
 reef=rocks,reefs=dict(cell=2.4,mat='basalt'),beds=[dict(ring=B,mat='blacksand',low=True,cell=2.4,up=.5,swell=.25)],
 stones=[[B,60,.6,2.2,'basalt']]+[[r,int(min(50,Polygon(r).area/25)),.8,3.,'basalt'] for r in rocks[:14]],
 reeds=[pat(*v) for v in TUS],reed=.7,
 scrub=clumps(44,(8,21),70,.33)+clumps(60,(3,8),16,.2)+[[band(1,16,-420,400),5200,.26,'broadleaved',9],[[[120,-260],[215,-120],[205,40],[190,200],[150,200],[165,0],[110,-160]],420,.2,'broadleaved',1.5]],
 trails=[dict(line='way/242803892',w=2.,mat='bark',rail=1.05,rails='bark'),dict(line='way/242803898',w=2.,mat='bark',rail=1.05,rails='bark')]),f'sites/{sid}.json')
