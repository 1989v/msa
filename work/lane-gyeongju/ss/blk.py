"""houses along the lake road: outline at the foot, storeys and walls, as read off the aerial photograph"""
import json,os,sys,numpy as np; sys.path.insert(0,os.environ['S']+'/ss'); from cam import proj,back
C=np.load(os.environ['S']+'/ss/cam3.npy')
G=json.load(open(os.environ['LANE_ROOT']+'/portal-fe/scripts/diorama/regions/suseong.json'))['pins']; G=np.array(G,float)
low=lambda q:min(float(G[np.hypot(*(G[:,:2]-p[:2]).T).argmin(),2]) for p in q)
def roof(px,h):   # corners of the roof as they lie in the picture: bring them down onto ground that is `h` below the roof
    z=10.+h
    for _ in range(12): q=[back(C,np.array(p,float),z)[:2] for p in px]; z=max(low(q),0.)+h
    return [[round(float(v),2) for v in p] for p in q],round(z,2)
w=['grid','wallwhite','smokeglass']; B=[
 dict(id='wing',px=[(820,825),(835,839),(854,824),(839,811)],n=3,fh=3.6,all=['ribbon','wallwhite','smokeglass'],roof='roof_grey',face=95.,blank='wallwhite'),
 dict(id='flat',px=[(811,851),(833,859),(815,886),(790,873)],n=1,fh=4.5,all=['blind','sheetgrey','smokeglass'],roof='roof_grey',face=95.),
 dict(id='darkroof',px=[(798,837),(812,850),(795,868),(786,862)],n=1,fh=4.6,all=['curtain','blackmetal','smokeglass'],roof='asphalt',face=95.),
 dict(id='grey',px=[(826,741),(844,749),(830,771),(808,762)],n=3,fh=3.3,up=3.6,shop=[0,3],all=['frame','sheetgrey','smokeglass'],roof='brownsteel',face=90.,top=''),
 dict(id='dark',px=[(873,731),(886,740),(876,753),(862,744)],n=1,fh=4.2,all=['punch','wallwhite','smokeglass'],roof='asphalt',face=90.),
 dict(id='yellow',px=[(861,711),(877,721),(864,730),(846,721)],n=3,fh=3.1,all=['punch','creampaint','smokeglass'],roof='roof_grey',face=85.,top=''),
 dict(id='block',q=[[24,-163],[48,-169],[44,-183],[20,-177]],n=4,fh=3.3,up=4.2,shop=[2],all=['grid','sheetgrey','smokeglass'],roof='roof_grey',face=80.,top='tank'),
 dict(id='low',q=[[70,-174],[92,-180.5],[88,-192],[67,-186]],n=2,fh=3.6,all=w,roof='milkroof',face=75.),
 dict(id='white5',q=[[108,-185],[138,-194.5],[132,-212],[102,-202]],n=5,fh=3.6,all=['bigframe','wallwhite','smokeglass'],roof='milkroof',face=75.,add=[[3,-2,18,12,8,3,-17,'wallwhite']]),
 dict(id='low2',q=[[166,-204.5],[186,-212],[182,-223],[162,-216]],n=2,fh=3.6,all=w,roof='milkroof',face=70.),
 dict(id='cafe',q=[[-259,-127.5],[-243,-126.5],[-242.5,-134],[-258.5,-135]],n=2,fh=3.4,all=['curtain','wallwhite','smokeglass'],roof='milkroof',face=90.,dz=.4)]
for b in B:
    if 'px' in b: b['q'],z=roof(b.pop('px'),b.get('up',0)+b['n']*b['fh']); print(b['id'],b['q'],'roof',z)
from shapely.geometry import Polygon   # the dark roof ends where the long hall begins
t=np.radians(4.9); e=np.array([np.cos(t),np.sin(t)]); v=np.array([-e[1],e[0]]); c=np.array([-202.5,-175.2]); D=next(b for b in B if b['id']=='darkroof'); D['q']=[[round(float(x),2) for x in p] for p in Polygon(D['q']).difference(Polygon([c-e*32,c+e*31.6,c+e*31.6-v*11,c-e*32-v*11])).simplify(.3).exterior.coords[:-1]]
W=next(b for b in B if b['id']=='wing'); q=np.array(W['q']); z=low(q)+W['n']*W['fh']; u=lambda P,z:[[round(float(v),2) for v in back(C,np.array(p,float),z)[:2]] for p in P]
a=q[1]-q[0]; W['sides']={str(i):['blank','wallwhite'] for i in range(4) if abs(np.dot((q[(i+1)%4]-q[i])/np.linalg.norm(q[(i+1)%4]-q[i]),a/np.linalg.norm(a)))>.9 and np.dot((q[i]+q[(i+1)%4])/2-q.mean(0),q[0]-q[3])>0}; W.pop('blank')
# set-back top storey under a seamed roof, and the blank tower at the other end
W['more']=[dict(q=u([(826.3,824.2),(836,831.3),(851.7,818),(842,811)],z+3.1),z=round(z,2),n=1,fh=3.1,all=['frame','wallwhite','smokeglass'],roof='zincsteel',face=95.),dict(q=u([(829.3,801.7),(842.5,810.8),(848.5,806),(835.4,797.1)],z+4.2),z=round(low(q),2),n=1,fh=W['n']*W['fh']+3.3,all=['blank','wallwhite'],roof='roof_grey',face=95.)]
json.dump(B,open(os.environ['S']+'/ss/blocks.json','w'))
