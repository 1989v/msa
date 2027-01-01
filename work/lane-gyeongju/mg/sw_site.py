import json,os,subprocess,sys,numpy as np
from shapely.geometry import LineString
S=os.path.expanduser('~/.cache/msa-diorama/lane-gyeongju'); O=(-3.9,-5.1); f='sites/tour-2784715.json'
v=lambda *q:[[round((x-918)/15.5+O[0],1),round((629-y)/15.5+O[1],1)] for x,y in q]
way=lambda q,w:[[round(a,1),round(b,1)] for a,b in np.array(LineString(v(*q)).buffer(w/2,join_style='round',cap_style='flat',quad_segs=4).simplify(.12).exterior.coords)[:-1]]
ell=lambda x,y,a,b,t,n=26:[[x+a*np.cos(k)*np.cos(t)-b*np.sin(k)*np.sin(t),y+a*np.cos(k)*np.sin(t)+b*np.sin(k)*np.cos(t)] for k in np.linspace(0,2*np.pi,n+1)[:-1]]
rd=lambda q:[[round(float(a),1),round(float(b),1)] for a,b in q]
d=json.load(open(f)); d['flat']=[[-4,-7,24,0.75],[40.6,5.4,15,0.0],[-31,9,16,-1.2],[2,-46,28,-0.3]]
for k in('paved','round'): d.pop(k,None)
K=np.load(S+'/mg/sw_K.npy')[:,:2]+O; C=[[8,-3,25],[-8,-8,20],[-31,9,13],[1,-34,13]]
W=[*K[::2],*[p for q in(LineString(v((850,440),(915,300),(970,258),(1180,250),(1420,315),(1700,490),(1800,560),(2000,650))),LineString(v((720,790),(890,975),(960,1000),(1150,940),(1370,720),(1560,580),(1800,570))),LineString(v((690,690),(560,735),(330,790),(110,800),(130,730),(500,470)))) for p in np.array([q.interpolate(t).coords[0] for t in np.arange(0,q.length,5)])]]
for p in W:
    if all(np.hypot(*(p-c[:2]))>max(c[2]-4.6,3.2) for c in C): C.append([round(float(p[0]),1),round(float(p[1]),1),5.4])
d['clear']=C; d['pine']=.94; d['trees']=12000; d['grass']=[[9,-3,23],[-6,-8,18],[26,5,15],[-31,9,11],[1,-33,12]]; d['skip']=['way/1082235576','way/1572430220']
d['scrub']=[[v((735,390),(850,430),(850,520),(760,570),(690,640),(660,560),(690,470)),60,.36,'broadleaved',2.],[v((900,1030),(1090,1010),(1130,1080),(1000,1150),(890,1110)),46,.34,'broadleaved',2.]]
from shapely.geometry import Polygon,Point,MultiPoint; from shapely.ops import unary_union,split
free=Point(-4,-6).buffer(92,quad_segs=8).difference(unary_union([Point(c[0],c[1]).buffer(c[2]*.93+1.7,quad_segs=6) for c in C]+[LineString([(-6,20),(-14,32),(-23,39),(-33,65),(-38,80)]).buffer(3),LineString([(42,-52),(50,-37),(57,-32),(68,-30),(90,-28)]).buffer(3),Polygon([p for q in d['scrub'] for p in q[0]][:7])]).buffer(1).buffer(-1))
def holeless(q):
    out=[]
    for p in getattr(q,'geoms',[q]):
        if p.geom_type!='Polygon' or p.area<25: continue
        if not p.interiors: out.append(p); continue
        h=np.array(p.interiors[0].coords).mean(0); out+=[x for g in split(p,LineString([(h[0]-300,h[1]-1),(h[0]+300,h[1]+1)])).geoms for x in holeless(g)]
    return out
for p in holeless(free)*2: d['scrub'].append([rd(np.array(p.simplify(.8).exterior.coords)[:-1]),int(p.area/14),.74,'needleleaved',2.])
print('woods',[(len(q[0]),q[1]) for q in d['scrub']])
d['view']=[44.5,9.0,3.2,-3,-6,11.2]
open(f,'w').write('{\n'+',\n'.join(f' {json.dumps(k)}: {json.dumps(v_,ensure_ascii=False)}' for k,v_ in d.items())+'\n}\n')
subprocess.run([sys.executable,S+'/mg/lattice.py','tour-2784715'],env=dict(os.environ,OUT=S+'/sw/lat.npz',DIORAMA_FORCE='1'),stdout=subprocess.DEVNULL,check=True)
z=np.load(S+'/sw/lat.npz'); m=np.abs(z['ax'])<=78; G=z['Z'][np.ix_(m,m)].round(2); c=12.; assert z['ax'][m][0]==-78
def at(x,y): p=(np.array([x,y])+78)/c; i,j=p.astype(int); u,w=p-[i,j]; a,b,e,h=G[i,j],G[i+1,j],G[i+1,j+1],G[i,j+1]; return a+u*(b-a)+w*(e-b) if u>=w else a+u*(e-h)+w*(h-a)
P=[(8,21.4,0),(20.9,9.9,0),(22.9,5.3,0),(25.6,2.5,0),(22.5,-7.4,0),(13,-.3,0),(8.8,-1.3,1),(.9,1.2,-1),(2.7,-5,0),(-6.5,3,0),(5.1,6.6,0),(.6,7,0),(11.2,-10.9,0),(12,-14.4,0),(-.2,-12.3,0),(14.3,-27.7,0),(4.2,-31.8,0),(-4.5,-20.2,0),(-4.1,11.6,0),(-17,19,0),(-26,26.2,0),(-31.6,15.8,0),(-22.6,4.8,0),(19.9,13.9,0)]
plaza=v((800,470),(860,425),(910,405),(945,455),(938,520),(945,640),(965,730),(1000,820),(1040,880),(1120,900),(1100,930),(955,965),(690,720),(680,690),(760,600),(800,540))
paths=[plaza,way([(850,440),(880,360),(915,300),(970,258),(1080,248),(1180,250),(1290,268),(1420,315),(1560,395),(1700,490),(1800,560)],5.),way([(790,500),(700,600),(650,690),(720,790),(890,975),(960,1000),(1060,985),(1150,940),(1290,850),(1370,720),(1430,640),(1560,580),(1660,540),(1800,570),(2000,650)],5.2),way([(860,440),(780,540),(690,650)],7.),way([(690,690),(560,735),(330,790),(160,820)],5.),way([(160,820),(110,800),(100,770),(130,730),(260,650),(420,560),(500,470)],4.2),v((440,470),(520,450),(600,390),(625,320),(600,260),(560,240),(530,250),(520,290),(480,400),(445,440)),rd(ell(*v((1470,495))[0],5.4,3.8,-.12))]
seats=[([(1085,420),(1080,520),(1105,640),(1145,730),(1160,840)],.30),([(1165,395),(1145,500),(1155,640),(1190,720),(1215,790)],.30),([(1260,390),(1220,470),(1215,560),(1235,660),(1255,710)],.32),([(1322,402),(1275,470),(1255,540),(1265,600),(1285,650)],.34),([(1392,420),(1360,455),(1325,500)],.32)]
mound=v((872,645))[0]; hole=rd(ell(*mound,3.0,3.3,0)); shrubs=[[*q,s] for q,s in zip(v((773,672),(838,700),(851,570),(775,765),(910,751),(826,815),(953,932)),(1,.9,1.05,.95,1.,.9,1.))]
gar=dict(ground=G.tolist(),paths=paths,holes=[hole],seats=[[v(*q)[::-1],h] for q,h in seats],mound=[*mound,6.2,6.8,0,.7],shrubs=shrubs,shelter=[*v((490,345))[0],8.6,4.0,62,2.9])
L=[l for l in open('landmarks.json').read().split('\n') if '"skygarden"' not in l]; i=next(k for k,l in enumerate(L) if '"spacewalk"' in l); o=json.loads(L[i].rstrip().rstrip(','))
o['args']=dict(posts=[[x,y,round(float(at(x+O[0],y+O[1])),2),s] for x,y,s in P]); L[i]=json.dumps(o,ensure_ascii=False)+','
g=dict(id='spacewalk-garden',name='',make='skygarden',**{'from':['tour-2784715',0,0]},face=-90,args=gar,r=60,turn=-90,lat=36.06511,lon=129.390444,z=0,clear=False); L.insert(i+1,json.dumps(g,ensure_ascii=False)+',')
open('landmarks.json','w').write('\n'.join(L)); json.load(open('landmarks.json')); print([p[2] for p in o['args']['posts']],G[3:11,3:11].T[::-1])
