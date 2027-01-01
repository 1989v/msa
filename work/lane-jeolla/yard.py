import json,numpy as np
from jd_solve3 import cams; s=json.load(open('jd_sizes3.json')); A,B,C=cams(s); np.set_printoptions(suppress=True,precision=2)
def gd(c,p,z=0.):
    k={'A':1.6566,'C':1.6587}[c]; o,d=dict(A=A,C=C)[c].ray(p[0]*k,p[1]*k); t=(z-o[2])/d[2]; return (o+d*t)[:2].round(2)
for n,p in dict(top0=(0,1460),top1=(1160,1467),top2=(2310,1450)).items(): print('A',n,gd('A',p))
for n,p in dict(low0=(0,1535),low1=(1160,1549),low2=(2310,1528)).items(): print('A',n,gd('A',p,-.45))
for n,p in dict(sl0=(735,1400),sl1=(590,1465),sr0=(1530,1400),sr1=(1830,1458),tree=(2050,1362),f0=(1636,1365),f1=(2050,1390),f2=(2310,1397),p1=(80,1405),p2=(170,1398),p3=(268,1392),p4=(335,1388),p5=(395,1385),p6=(440,1382),lf0=(495,1376),lf1=(700,1370),lamp=(1893,1357),corner=(700,1388)).items(): print('A',n,gd('A',p))
for n,p in dict(st0=(672,1452),st1=(1500,1412),st2=(2310,1371)).items(): print('C',n,gd('C',p))
for n,p in dict(lo0=(670,1522),lo1=(1500,1463),lo2=(2310,1403),tr0=(330,1550),tr1=(668,1525)).items(): print('C',n,gd('C',p,-.45))
for n,p in dict(f0=(1585,1358),f1=(1820,1360),f2=(2310,1364),tree=(1785,1336),mary=(2120,1338),hedge=(615,1356),cone=(207,1400)).items(): print('C',n,gd('C',p))
# statue: the church camera C and the rectory photo, brought into one frame
import runpy; r=np.load('rect_cam.npy'); W,H=1920,1279
f,yaw,pit,rol,cx,cy,cz=r[:7]; f*=1000; fw=np.array([np.sin(yaw)*np.cos(pit),np.cos(yaw)*np.cos(pit),np.sin(pit)]); R=np.cross(fw,(0,0,1)); R/=np.linalg.norm(R); u=np.cross(R,fw); r2=R*np.cos(rol)+u*np.sin(rol); u2=u*np.cos(rol)-R*np.sin(rol)
t=np.radians(99.9); F=np.array([np.cos(t),np.sin(t)]); X=np.array([-F[1],F[0]]); c0=np.array([-72.9,-91.05]); rc=np.array([-41.4,-103.8]); d=rc-c0; q=np.array([d@X,-d@F]); print('rectory centre in church frame',q)
o1=np.array([cx+q[0],cy-6.7+q[1],cz]); print('rect camera in church frame',o1)
def ray2(p): v=(p[0]-W/2)/f*r2-(p[1]-H/2)/f*u2+fw; return v
def tri(pc,pr):
    o,dd=C.ray(pc[0]*1.6587,pc[1]*1.6587); d2=ray2(pr); T=np.linalg.lstsq(np.stack([dd,-d2],1),o1-o,rcond=None)[0]; a,b=o+dd*T[0],o1+d2*T[1]; return ((a+b)/2).round(2),round(float(np.linalg.norm(a-b)),2)
print('hand',tri((407,990),(1815,68)),tri((410,1000),(1822,80)))
def at(p,y): o,dd=C.ray(p[0]*1.6587,p[1]*1.6587); return (o+dd*(y-o[1])/dd[1]).round(2)
for y in(-31,-29,-27,-25): print(y,'pedestal',at((420,1175),y),at((540,1175),y),'head',at((498,968),y),'hands',at((407,992),y),at((592,1010),y),'foot',at((400,1365),y))
print('---')
def pj(cam_,P,k): 
    q=cam_(np.array(P,float)); return (np.asarray(q)/k).round(0)
print('C sees tree foot',pj(C,(20.2,-12.7,-.1),1.6587),'fence',pj(C,(10.6,-13.1,0),1.6587),'steps w end',pj(C,(15.5,-30.5,-.4),1.6587),'E end',pj(C,(-17,-30.5,-.4),1.6587),pj(C,(-17,-31.6,-1.),1.6587))
print('A sees steps',pj(A,(-10,-30.5,-.4),1.6566),pj(A,(0,-30.5,-.4),1.6566),pj(A,(0,-31.5,-.95),1.6566))
for y in(-34,-31,-28,-25,-22): v=ray2((1815,68)); k=(y-o1[1])/v[1]; w=ray2((1920,140)); m=(y-o1[1])/w[1]; print(y,'hand from rectory photo',(o1+v*k).round(2),'elbow',(o1+w*m).round(2))
for y in(-20,-16,-12,-8,0): print(y,'mary',at((2078,1340),y),at((2165,1240),y),'top',at((2098,1150),y),'tree',at((1785,1336),y))
from PIL import Image
def mean(f,b): a=np.asarray(Image.open(f).convert('RGB').crop(b)).reshape(-1,3); return a.mean(0).round().astype(int).tolist()
k=1.6587; print('photo red sun',mean('ref-jdc/big/f5.jpg',[int(v*k) for v in(1100,1080,1190,1110)]),mean('ref-jdc/big/f5.jpg',[int(v*k) for v in(1290,1055,1420,1075)]),'grey sun',mean('ref-jdc/big/f5.jpg',[int(v*k) for v in(1205,1150,1275,1300)]),'j13 red',mean('ref-jdc/j13.jpg',(455,680,520,900)),'j13 roof',mean('ref-jdc/j13.jpg',(600,260,850,360)))
print('render red',mean('jc1/obl.jpg',(420,660,480,690)),mean('jc1/obl.jpg',(620,330,640,380)),'grey',mean('jc1/obl.jpg',(360,560,390,700)),'rect red',mean('jc1/rect.jpg',(860,420,1010,435)),'roof',mean('jc1/rect.jpg',(560,215,680,235)))
