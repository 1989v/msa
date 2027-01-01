import sys,os; sys.path.insert(0,'.')
from regionkit import *
import numpy as np, land
t=T(); F=10; C=np.array([13.4,-58.7]); at=frame(C.tolist(),F); O=(37.7955136762197,128.896483966593)
LV=[[x,y,10,-.4] for x,y in((51,-14),(48,-30),(45,-46),(42,-62),(38.5,-78),(35,-94),(31.5,-110),(28,-126))]+[[12,-78,6,9.4],[13.4,-59,15,10.9]]
z=land.Relief(*O,450,LV,hill=True)
road=np.array([(28,-126),(31.5,-110),(35,-94),(38.5,-78),(42,-62),(45,-46),(48,-30),(51,-14),(53,0)])
def contour(h,a0,a1,n=22):
    """the line at one height on the lakeside, ended where the road is met first"""
    o=[]
    for a in np.radians(np.linspace(a0,a1,n)):
        r=np.linspace(15.5,60,300); x,y=C[0]+r*np.cos(a),C[1]+r*np.sin(a); free=x<np.interp(y,road[:,1],road[:,0])-5.2; i=np.argmax(z.at(x,y)<h)
        if z.at(x,y)[i]<h and free[i]: o.append((float(x[i]),float(y[i])))
    q=np.array(o); q[1:-1]=(q[:-2]+q[1:-1]*2+q[2:])/4; return q.round(2)
A=(-50,52); c=[contour(h,*A) for h in(8.4,8.2,6.6,5.0,4.2)]
hed=[dict(line=contour(9.3,*A).tolist(),w=2.4,h=1.1),dict(line=contour(4.0,-48,50).tolist(),w=2.4,h=1.1),dict(line=contour(.9,-45,45).tolist(),w=1.4,h=.8)]
a=[np.radians(x) for x in range(-34,54,4)]; near=lambda q,t:q[np.argmin(abs(np.arctan2(q[:,1]-C[1],q[:,0]-C[0])-t))].tolist()
rib=[dict(line=q.tolist()) for q in(c[1],c[2],c[3])]+[dict(line=[near(q,t) for q in(c[1],c[2],c[3])]) for t in a]; print([len(q) for q in c])
t.H['경포대']=dict(w=12.6,d=12.2,nx=5,ny=5,at=C.tolist(),turn=F,roof='pal',steps=0,orn=3,front='RRRRR',back='GRRRG',side='RRRRG',floor=.75,below='O',col=4.0,base=.45,over=2.3,stair=0,paint='dan',flat=False)
D=dict(name='경포대',origin=dict(lat=O[0],lon=O[1]),around=[[37.7953,128.8966,40]],style='sa',soil=False,face=0,
 level=LV,decks=[dict(ring=ring(at,-9.0,9.0,-8.6,8.8),z=11.2,wall='field')],
 works=[dict(id='gpd-st1',name='경포대 돌계단',make='stairs',at=[13.0,-68.0],turn=-80,args=dict(w=5.6,h=1.5,run=4.6),z=11.2)],
 paved=[ring(at,-8.6,8.6,-8.2,8.4)],rails=[dict(line=[list(at(-8.6,8.5)),list(at(8.6,8.5))],h=1.1,step=1.5,mat='greendk')],hedges=hed,ribs=rib,
 trees=[[-3,-44,'needleleaved',1.5],[-8,-56,'needleleaved',1.7],[-9,-70,'needleleaved',1.6],[-1,-80,'needleleaved',1.4],[5,-38,'needleleaved',1.5],[17,-34,'needleleaved',1.35],[-16,-48,'needleleaved',1.6],[-18,-64,'needleleaved',1.6],
  [27,-96,'broadleaved',0.55],[31,-84,'broadleaved',0.6],[34,-73,'broadleaved',0.55],[36.5,-61,'broadleaved',0.6],[39,-49,'broadleaved',0.55],[41,-37,'broadleaved',0.6]],halls=t.H)
save('경포대','gyeongpodae',D); import json
W=[np.array(x['ring'],float).reshape(-1,2)*[1,-1] for x in json.load(open('../../public/dioramas/tours/tour-125790.json'))['areas'] if x['kind']=='water']
q=max(W,key=lambda r:np.ptp(r[:,1])); s=np.array([(68,-419),(51,-394),(45,-376),(21,-288),(29,-213),(46,-126),(100,113),(119,166),(165,234)],float)
Y=np.arange(-330,231,14.); sx=np.interp(Y,s[3:,1],s[3:,0]); sx=np.where(Y<-288,np.interp(Y,s[:4,1],s[:4,0]),sx)
strip=[[float(x)-17,float(y)] for x,y in zip(sx,Y)]+[[float(x)+3,float(y)] for x,y in zip(sx[::-1],Y[::-1])]
reed=[[float(x)-3.2,float(y)] for x,y in zip(sx,Y)]+[[float(x)+.2,float(y)] for x,y in zip(sx[::-1],Y[::-1])]
site('tour-125790',grass=[strip],reeds=[reed],reed=.6,main='경포대',hill=True,view=[57,-87,8.5,17,-59,8.6],clear=[[13,-59,17],[36,-58,22],[32,-84,18],[38,-34,18],[50,-80,16],[14,-80,9]])
