import sys,os; sys.path.insert(0,os.path.expanduser('~/.cache/msa-diorama/lane-jeju')); from lib import *; sys.path.insert(0,os.getcwd()); import land,numpy as np
from scipy.ndimage import gaussian_filter1d
from shapely.geometry import Polygon,LineString,Point
sid='tour-128982'; d=json.load(open(f'../../public/dioramas/tours/{sid}.json')); rel=land.Relief(d['origin']['lat'],d['origin']['lon'],450); sea=-rel.z0; print('sea',sea)
x=json.load(open(os.path.expanduser('~/.cache/msa-diorama/osmx/tour-128982.json'))); osm=lambda o:np.array(next(a['line'] for a in x['lines'] if a['osm']==o),float)
C=np.r_[[(104,47),(90,51),(76,50)],osm('way/562260178')[84:144],osm('way/1316359577')[:8],[(100,-299)]]   # the mapped shoreline is the foot of the cliff; its north end stands by the steps to the beach
L=LineString(C); st=2.; f=np.array([L.interpolate(s).coords[0] for s in np.arange(0,L.length,st)]); f=gaussian_filter1d(f,2.5,axis=0,mode='nearest'); t=np.gradient(f,axis=0); t/=np.linalg.norm(t,axis=1)[:,None]; n=np.c_[-t[:,1],t[:,0]]   # the land lies on the left
r=np.random.default_rng(12); w=gaussian_filter1d(r.normal(size=len(f)),7); w/=w.std(); w2=gaussian_filter1d(r.normal(size=len(f)),2.6); w2/=w2.std(); end=np.clip(np.minimum(np.arange(len(f)),np.arange(len(f))[::-1])*st/40,0,1); f=f+n*((.9*w+.5*w2)*end)[:,None]; f=gaussian_filter1d(f,1,axis=0,mode='nearest')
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

import coast
MOLE=osm('way/562260169').round(1).tolist(); SC='chaeseokgang'
def drop(pre):   # earlier pieces of this cliff
    L=open('landmarks.json').read().rstrip('\n').split('\n'); b=[l.rstrip(',') for l in L[1:-1] if not json.loads(l.rstrip(','))['id'].startswith(pre)]; open('landmarks.json','w').write('[\n'+',\n'.join(b)+'\n]\n')
drop(SC)
wid=np.interp(u_,[0,20,40,74,134,194,224,254,304,354,424,474,496,690],[1,3,14,34,44,40,30,36,38,34,28,16,1,1])*(1+.16*w); wid=np.clip(gaussian_filter1d(wid,3),.5,None); wet=np.interp(u_,[464,492],[0,1])
k=slice(None,None,3); path=np.c_[f,top,wet][k].round(2).tolist(); W_=wid[k].round(1).tolist()
ends=[14.,58,104,150,196,236,284,332,380,428,474,524,566,612,664]; n_=len(ends)-1
cuts=[[e,1.0,3.2,.9*float(np.interp(e,u_,top)),0.] for e in ends[1:-1]]+[[250.,3.2,6.,11.,.05]]
slots=[[82.,1.7,4.6,4.5,.10],[171.,3.0,5.0,6.,-.08],[211.,2.8,4.8,6.,.06],[304.,1.6,4.4,4.,.1],[366.,1.9,5.,5.,-.1],[408.,1.5,4.,4.,.08],[488.,1.6,5.0,6.,.1],[502.,1.7,6.2,6.,-.10],[511.,1.35,7.0,6.,-.16],[518.5,1.1,5.4,5.,.06],[533.,1.6,6.,6.,-.1],[546.,1.3,6.6,6.,.1],[580.,1.8,5.2,6.,-.06],[596.,1.3,6.,5.5,.1],[634.,1.6,4.8,5.,-.1]]
note='절벽 선은 지도, 윗면 높이는 30 m 표고 자료에서 읽었다. 층의 두께와 튀어나온 정도, 해식동굴의 자리와 크기는 사진을 보고 정한 추정'
dry=[[*f[int(q/2)].round(1).tolist(),26] for q in range(0,470,36)]
put(sid,0,0,dict(id=SC,name='채석강',make='brow',z=0,r=40,keep=1,clear=False,note=note,args=dict(path=path,back=bk[k].round(1).tolist(),sea=round(sea,2),dry=dry)))
for i in range(n_):
    a,b=ends[i],ends[i+1]; m=np.array([np.interp((a+b)/2,u_,f[:,j]) for j in(0,1)]).round(1)
    near=lambda Q,g=14: [q for q in Q if a-g<q[0]<b+g]
    put(sid,*m,dict(id=f'{SC}-face-{i}',name='',make='strata',z=round(sea,2),r=30,keep=1,clear=False,note='',args=dict(path=path,at=m.tolist(),span=[a,b],cuts=cuts,slots=slots)))
    if b<=482: put(sid,*m,dict(id=f'{SC}-floor-{i}',name='',make='ledges',z=round(sea,2),r=34,keep=1,clear=False,note='썰물 때 드러나는 바위 바닥. 너비와 높이는 사진과 표고 자료의 1 m 선으로 어림했다' if i==0 else '',args=dict(path=path,at=m.tolist(),span=[a,b],width=W_,rock=[cuts,slots])))
R=coast._rock(tuple(map(tuple,path)),tuple(map(tuple,cuts)),tuple(map(tuple,slots)),17,.9); S_=R['s']; P_,N_,zt=R['P'],R['N'],R['zt']; rr=np.random.default_rng(4); hang=[]
def edge(x,z): i=np.array([int(x/R['STEP'])]); b=int(np.clip(np.searchsorted(R['Z'][:,i[0]],z)-1,0,R['m']-1)); return float(R['D'](b,i,np.array([z]))[0][0])
x=24.
while x<S_[-1]-20:   # bushes root in the rim and hang over it, in clumps with bare rock between them
    i=int(x/R['STEP']); g_=np.sin(x/9.3)+np.sin(x/23.+1)+.8*np.sin(x/4.1); gully=abs(x-250)<9
    for _ in range(int(rr.integers(1,4)) if g_>-.5 or gully else 1):
        low=rr.random()**1.6*(5. if g_>.6 else 2.2)*(1 if not gully else 2.2); z=zt[i]-low; d=edge(x,z); q=P_[i]+N_[i]*(d-1.7+.5*rr.random()); hang.append([*q.round(1).tolist(),'needleleaved' if low<1 and rr.random()<.3 else 'broadleaved',round(float(rr.uniform(.20,.42) if low>1 else rr.uniform(.3,.72)),2),round(float(z+sea-.3),1)])
    x+=rr.uniform(.9,2.4)
print('hang',len(hang))
brow=np.r_[(f+n*4)[8:-8],(f+n*np.maximum(bk*.98,5)[:,None])[8:-8][::-1]].round(1)[::3].tolist()
Q_=[[-578,-530]]
mole=MOLE
dump(dict(still=True,coast=[np.r_[(f+n*7)[u_>470],(f-n*30)[u_>470][::-1]].round(1)[::3].tolist()],hour=16,main=dict(at=[-40,-20],r=26,h=16),view=VIEW if (VIEW:=[-96,-14,round(sea+3.5,1),-72,-80,round(sea+7.5,1)]) else None,floors=[[mole,round(sea+2.6,2),4,1]],rise=[list(v) for v in RISE],plant=hang,scrub=[[brow,900,.78,'broadleaved',2.]]),f'sites/{sid}.json')
