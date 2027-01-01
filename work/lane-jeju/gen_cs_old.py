import sys,os; sys.path.insert(0,os.path.expanduser('~/.cache/msa-diorama/lane-jeju')); from lib import *; sys.path.insert(0,os.getcwd()); import land,numpy as np
from scipy.ndimage import gaussian_filter1d
from shapely.geometry import Polygon,LineString,Point
sid='tour-128982'; d=json.load(open(f'../../public/dioramas/tours/{sid}.json')); rel=land.Relief(d['origin']['lat'],d['origin']['lon'],450); sea=-rel.z0; print('sea',sea)
C=np.array([(104,52),(92,55),(78,59),(62,55),(40,38),(20,20),(-8,7),(-36,-9),(-50,-22),(-62,-40),(-66,-64),(-70,-90),(-92,-134),(-116,-172),(-121,-182),(-112,-220),(-84,-262),(-62,-298),(-34,-311),(-8,-322),(48,-321),(100,-299)],float)
L=LineString(C); st=2.; f=np.array([L.interpolate(s).coords[0] for s in np.arange(0,L.length,st)]); f=gaussian_filter1d(f,5,axis=0,mode='nearest'); t=np.gradient(f,axis=0); t/=np.linalg.norm(t,axis=1)[:,None]; n=np.c_[-t[:,1],t[:,0]]   # the land lies on the left
r=np.random.default_rng(12); w=gaussian_filter1d(r.normal(size=len(f)),7); w/=w.std(); w2=gaussian_filter1d(r.normal(size=len(f)),2.6); w2/=w2.std(); end=np.clip(np.minimum(np.arange(len(f)),np.arange(len(f))[::-1])*st/40,0,1); f=f+n*((2.6*w+.9*w2)*end)[:,None]; f=gaussian_filter1d(f,1,axis=0,mode='nearest')
t=np.gradient(f,axis=0); t/=np.linalg.norm(t,axis=1)[:,None]; n=np.c_[-t[:,1],t[:,0]]; fo=1.6+.5*w2.clip(-1,1); c=f+n*fo[:,None]
RISE=[(2,-24,30,6),(-34,-46,28,6),(-50,-84,24,6),(106,-302,34,-16)]; rel=land.Relief(d['origin']['lat'],d['origin']['lon'],450,rise=RISE); bk=np.full(len(f),26.); FL=LineString(f)
for _ in range(80):   # where the shore turns the back of the strip would cross itself
    q_=f+n*(fo+bk)[:,None]; tight=(np.gradient(q_,axis=0)*t).sum(1)<.4*st; tight=np.convolve(tight,np.ones(9),'same')>0
    if not tight.any(): break
    bk=gaussian_filter1d(np.where(tight,np.maximum(bk*.92,5),bk),1.5)
h=np.array([rel.at(*(f+n*(fo+bk*k)[:,None]).T) for k in(.6,1.)])-sea; top=gaussian_filter1d(np.clip(np.maximum(h[0]*1.1,h[1]),12.,32),6)+1.*np.sin(np.arange(len(f))*st/23.)
for i_ in range(len(f)):   # on a headland the two strips meet half way
    while bk[i_]>6 and FL.distance(Point(f[i_]+n[i_]*(fo[i_]+bk[i_])))<.985*(fo[i_]+bk[i_]): bk[i_]-=1.
bk=np.min([np.roll(bk,q_) for q_ in range(-2,3)],0); bk=np.where(end<1,np.minimum(bk,8+30*end),bk); u_=np.arange(len(f))*st; g0=np.array(rel.at(*(f-n*3).T)); foot=np.full(len(f),sea+.2); g1=np.array(rel.at(*(c+n*2).T))-sea; e_=np.minimum(u_,u_[-1]-u_); top=np.where(e_<44,np.interp(e_,[0,12,44],[0,.25,1])*(top-g1)+g1+.4,top); top=gaussian_filter1d(top,2); print('crest',top[::20].round(1),'back',bk[::20].round(1),LineString(c).is_simple)
cv=[]; x=22.
while x<len(f)*st-40: i=int(x/st); cv.append([*f[i].round(1).tolist(),round(float(r.uniform(2.6,6.)),1),round(float(r.uniform(2.8,6.2)),1),round(float(r.uniform(3.4,5.6)),1)]); x+=r.uniform(11,46)
k=slice(None,None,3); P=np.c_[c,top+sea,foot,0*top+.05,fo,0*top][k].round(2); bks=bk[k]
O=dict(face=-90,from_=None)
put(sid,0,0,dict(id='chaeseokgang',name='채석강',make='bluff',z=0,r=40,keep=1,clear=False,note='절벽 선은 지도, 윗면 높이는 30 m 표고 자료에서 읽었다. 층의 두께와 튀어나온 정도, 해식동굴의 자리와 크기는 사진을 보고 정한 추정',args=dict(path=P.tolist(),cell=2.,back=bks.round(1).tolist(),hold=True,seed=17,rough=1.25,dip=.02,ashore=[32.,round(float(u_[-1]-u_[np.argmax((f[:,0]>-40)&(f[:,1]<-290))]),1)],leaf=[.2,.88],mat='shale',caves=cv)))
wid=np.interp(u_,[0,30,46,74,134,194,284,354,424,544,664],[1,3,16,34,46,52,40,34,30,20,10])*(1+.16*w); wid=gaussian_filter1d(wid,3); out=f-n*wid[:,None]; m_=(u_>24)&~((f[:,0]>-10)&(f[:,1]<-250)); ring=np.r_[(f+n*6.5)[m_],out[m_][::-1]]; pol=Polygon(ring).buffer(0); pol=pol if pol.geom_type=='Polygon' else max(pol.geoms,key=lambda g:g.area); ring=np.array(pol.buffer(1.5).buffer(-1.5).exterior.coords)[::2].round(1).tolist()[:-1]; print('floor',round(pol.area),len(ring))
put(sid,0,0,dict(id='chaeseokgang-floor',name='',make='pavement',z=0,r=10,keep=1,clear=False,note='썰물 때 드러나는 바위 바닥. 너비와 높이는 사진과 표고 자료의 1 m 선으로 어림했다',args=dict(ring=ring,shore=f[::4].round(1).tolist(),sea=round(sea,2),seed=9,cell=[2.6,1.05])))
brow=np.r_[(c+n*4)[8:-8],(c+n*np.maximum(bk*.98,5)[:,None])[8:-8][::-1]].round(1)[::3].tolist(); edge=np.r_[(c+n*1.3)[8:-8],(c+n*6)[8:-8][::-1]].round(1)[::3].tolist()
dump(dict(still=True,main=dict(at=[-40,-20],r=26,h=16),view=[-132,-62,round(sea+6.6,1),-78,-90,round(sea+9,1)],floors=[[ring,round(sea-1.6,2),9],[[[62,64],[74,74],[80,88],[70,104],[40,110],[20,90],[30,60]],round(sea-.3,2),6]],rise=[list(v) for v in RISE],dry=[np.r_[f+n*2,(f+n*55)[::-1]].round(1)[::4].tolist(),np.r_[(f+n*3)[u_<30],(f-n*15)[u_<30][::-1]].round(1)[::2].tolist()],stones=[[np.r_[(f+n*.5)[u_>34],(f-n*6)[u_>34][::-1]].round(1)[::4].tolist(),150,.35,1.5,'shale']],scrub=[[brow,900,.78,'broadleaved',2.],[edge,520,.4,'broadleaved',.8],[edge,900,.2,'broadleaved',.3]]),f'sites/{sid}.json')
