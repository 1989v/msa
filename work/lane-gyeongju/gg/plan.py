import json,os,sys,numpy as np,cv2; sys.path.insert(0,os.environ['LANE_ROOT']+'/portal-fe/scripts/diorama')
import land
SID='tour-128022'; s=json.load(open(f'{os.environ["LANE_ROOT"]}/portal-fe/public/dioramas/tours/{SID}.json')); R=450; r=land.Relief(s['origin']['lat'],s['origin']['lon'],R,hill=True)
x0,x1,y0,y1=map(float,sys.argv[2:6]); K=float(sys.argv[6]); W,H=int((x1-x0)*K),int((y1-y0)*K); im=np.full((H,W,3),255,np.uint8); P=lambda q:np.c_[(np.asarray(q,float)[:,0]-x0)*K,(y1-np.asarray(q,float)[:,1])*K].astype(np.int32)
X,Y=np.meshgrid(x0+np.arange(W)/K,y1-np.arange(H)/K); Z=r.raw(X,Y); step=2 if K<3 else 1
im[:]=(np.clip(255-(Z[...,None]%step<step*.12)*90,0,255)).astype(np.uint8); im[Z<.6]=(250,235,215)
ex=json.load(open(f"{os.environ['DIORAMA_OSMX']}/{SID}.json"))
for l in ex['lines']: cv2.polylines(im,[P(l['line'])],False,(200,90,0),2)
for a in s['areas']: q=np.array(a['ring']).reshape(-1,2)*[1,-1]; cv2.polylines(im,[P(q)],True,(60,170,60),1)
for p in s['paths']: q=np.array(p['line']).reshape(-1,2)*[1,-1]; cv2.polylines(im,[P(q)],False,(0,0,200) if p['kind']!='footway' else (0,140,255),2)
g=100 if K<3 else 20
for v in np.arange(np.ceil(x0/g)*g,x1,g): cv2.line(im,(int((v-x0)*K),0),(int((v-x0)*K),H),(225,225,225),1); cv2.putText(im,str(int(v)),(int((v-x0)*K)+2,12),0,.42,(120,0,120),1)
for v in np.arange(np.ceil(y0/g)*g,y1,g): cv2.line(im,(0,int((y1-v)*K)),(W,int((y1-v)*K)),(225,225,225),1); cv2.putText(im,str(int(v)),(2,int((y1-v)*K)-2),0,.42,(120,0,120),1)
G=g/2 if K<3 else 10
for a in np.arange(np.ceil(x0/G)*G,x1,G):
    for b in np.arange(np.ceil(y0/G)*G,y1,G):
        z=float(r.raw(np.array([a]),np.array([b]))[0]); 
        if z>.6: cv2.putText(im,f'{z:.0f}',(int((a-x0)*K)-6,int((y1-b)*K)+4),0,.36,(110,110,110),1)
cv2.imwrite(sys.argv[1],im)
