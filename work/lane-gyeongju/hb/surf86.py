"""breakers of photograph 86 measured against the edge of the beach: front and seaward end of each lobe, in pixels of c3/surf.jpg"""
import json,os,sys,numpy as np; sys.path[:0]=['.']
exec(open(os.environ['S']+'/hb/hb.py').read().split("AQ=Polygon")[0])
x0,y0,z0,yaw,f,cx,hy,_=json.load(open(os.environ['S']+'/hb/c/cams.json'))['86']; a=np.radians(yaw); F=np.array([np.cos(a),np.sin(a)]); Rt=np.array([np.sin(a),-np.cos(a)])
def at(x,y): u,v=560+x/3,500+y/3; d=f*z0/(v-hy); return np.array([x0,y0])+F*d+Rt*(u-cx)/f*d
def me(x,y): p=at(x,y); q=Point(*p); n=F_.interpolate(F_.project(q)); return round(F_.project(q)),round(F_.distance(q),1),[round(float(v)) for v in p]
for n,P in dict(waterline=[(1000,250),(1180,310),(1250,420),(1330,520),(1430,600),(1500,700),(1600,820),(1690,960),(1750,1000),(1640,1210)],
  front=[(770,215),(860,255),(960,275),(1025,345),(990,405),(1080,440),(1150,500),(1190,580),(1100,580),(1020,690),(1200,615),(1300,650),(1340,700),(1330,770),(1250,850),(1255,920),(1225,1000),(1155,1040),(1020,1100),(1400,1120),(1485,1190)],
  back=[(590,260),(790,270),(840,415),(680,500),(960,600),(1000,640),(810,820),(840,980),(850,1060),(960,1105),(600,1200),(1000,1190)],far=[(440,90),(540,140),(630,205),(720,190),(200,45),(330,65)]).items():
    print(n); [print('  ',p,me(*p)) for p in P]
