# plan.py <out> x0 x1 y0 y1 px/m : map outlines round Lotte World in metres from its own origin, with ids
import json,sys,cv2,numpy as np
out=sys.argv[1]; x0,x1,y0,y1,k=map(float,sys.argv[2:7]); d=json.load(open('../../public/dioramas/tours/tour-126498.json'))
W,H=int((x1-x0)*k),int((y1-y0)*k); im=np.full((H,W,3),250,np.uint8); P=lambda r:np.array([[(a-x0)*k,(y1+b)*k] for a,b in zip(r[::2],r[1::2])]).round().astype(np.int32)
for a in d['areas']: cv2.fillPoly(im,[P(a['ring'])],dict(water=(235,200,150),grass=(190,230,190),forest=(160,210,160)).get(a['kind'],(225,225,215)))
for b in d['buildings']: cv2.fillPoly(im,[P(b['ring'])],(205,205,225)); cv2.polylines(im,[P(b['ring'])],True,(60,60,160),1,cv2.LINE_AA)
for p in d['paths']: cv2.polylines(im,[P(p['line'])],False,(150,110,40),1,cv2.LINE_AA)
for b in d['buildings']+d['areas']:
    c=P(b['ring']).mean(0).astype(int); cv2.putText(im,b['osm'].split('/')[1][-6:],tuple(int(v) for v in c-[18,0]),0,.38,(0,0,0),1,cv2.LINE_AA)
for g in range(int(x0//50*50),int(x1),50): cv2.line(im,(int((g-x0)*k),0),(int((g-x0)*k),6),(0,0,255),1); cv2.putText(im,str(g),(int((g-x0)*k)+2,14),0,.38,(0,0,255),1)
for g in range(int(y0//50*50),int(y1),50): cv2.line(im,(0,int((y1-g)*k)),(6,int((y1-g)*k)),(0,0,255),1); cv2.putText(im,str(g),(8,int((y1-g)*k)+4),0,.38,(0,0,255),1)
cv2.imwrite(out,im)
