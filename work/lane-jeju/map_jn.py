import sys,os; sys.path[:0]=[os.getcwd(),os.path.expanduser('~/.cache/msa-diorama/lane-jeju')]
import json,numpy as np,cv2
import land
SID='tour-128834'; d=json.load(open(f'../../public/dioramas/tours/{SID}.json')); S_=os.path.expanduser('~/.cache/msa-diorama/lane-jeju')
rl=land.Relief(d['origin']['lat'],d['origin']['lon'],d['radius'])
x0,y0,x1,y1=map(float,sys.argv[1:5]); k=1500/max(x1-x0,y1-y0); P=lambda q:np.round(np.c_[(np.asarray(q)[:,0]-x0)*k,(y1-np.asarray(q)[:,1])*k]).astype(np.int32); R=lambda a:np.array(a).reshape(-1,2)*[1,-1]
im=np.full((int((y1-y0)*k),int((x1-x0)*k),3),245,np.uint8)
for a in d['areas']: cv2.fillPoly(im,[P(R(a['ring']))],{'water':(230,190,140),'grass':(170,235,190),'forest':(150,205,150)}.get(a['kind'],(205,205,205)))
if rl:
    X,Y=np.meshgrid(np.linspace(x0,x1,301),np.linspace(y1,y0,int(301*(y1-y0)/(x1-x0)))); Z=np.array(rl.at(X.ravel(),Y.ravel())).reshape(X.shape); print('height',Z.min(),Z.max()); big=cv2.resize(Z.astype(np.float32),(im.shape[1],im.shape[0]),interpolation=cv2.INTER_CUBIC)
    for lv in np.arange(np.floor(Z.min()/2)*2,Z.max(),2.): c,_=cv2.findContours((big>lv).astype(np.uint8),cv2.RETR_LIST,cv2.CHAIN_APPROX_NONE); cv2.drawContours(im,c,-1,(120,150,190) if lv%10 else (40,80,160),1)
for p in d['paths']: cv2.polylines(im,[P(R(p['line']))],False,(0,0,200) if p['kind'] in('path','footway','steps','track') else (200,60,160),2)
for b in d['buildings']: cv2.fillPoly(im,[P(R(b['ring']))],(40,40,40))
L=json.load(open(os.path.expanduser(f'~/.cache/msa-diorama/osmx/{SID}.json')))
g=50
for v in np.arange(np.ceil(x0/g)*g,x1,g): cv2.line(im,(int((v-x0)*k),0),(int((v-x0)*k),im.shape[0]),(225,225,225),1); cv2.putText(im,str(int(v)),(int((v-x0)*k)+2,12),0,.45,(0,0,0),1)
for v in np.arange(np.ceil(y0/g)*g,y1,g): cv2.line(im,(0,int((y1-v)*k)),(im.shape[1],int((y1-v)*k)),(225,225,225),1); cv2.putText(im,str(int(v)),(2,int((y1-v)*k)),0,.45,(0,0,0),1)
if rl:
    for x in np.arange(np.ceil(x0/50)*50,x1,50):
        for y in np.arange(np.ceil(y0/50)*50,y1,50): cv2.putText(im,f'{float(rl.at(x,y)):.0f}',(int((x-x0)*k)+3,int((y1-y)*k)-4),0,.4,(150,0,0),1)
cv2.imwrite(sys.argv[5],im)
