"""draws map rings over the straight-down picture: python site2px.py out x0 x1 y0 y1 pixels-per-metre : rectified picture of the ground level z"""
import sys; from meas import *
import cv2
out,x0,x1,y0,y1,k,z=sys.argv[1],*map(float,sys.argv[2:8]); im=cv2.imread('o/t1.jpg'); P=np.array([(x0,y1),(x1,y1),(x1,y0),(x0,y0)]); q=proj(CAM['t1'],np.c_[P,np.full(4,z)],WH['t1']).astype(np.float32); W,H=int((x1-x0)*k),int((y1-y0)*k); print(q)
M_=cv2.getPerspectiveTransform(q,np.float32([(0,0),(W,0),(W,H),(0,H)])); o=cv2.warpPerspective(im,M_,(W,H),flags=cv2.INTER_AREA)
for v in np.arange(np.ceil(x0/20)*20,x1,20): cv2.line(o,(int((v-x0)*k),0),(int((v-x0)*k),H),(255,255,255) if v%100 else (0,255,255),1); cv2.putText(o,str(int(v)),(int((v-x0)*k)+2,12),0,.42,(0,0,255),1)
for v in np.arange(np.ceil(y0/20)*20,y1,20): cv2.line(o,(0,int((y1-v)*k)),(W,int((y1-v)*k)),(255,255,255) if v%100 else (0,255,255),1); cv2.putText(o,str(int(v)),(2,int((y1-v)*k)-2),0,.42,(0,0,255),1)
d=json.load(open('~/IdeaProjects/msa-diorama-gyeongju/portal-fe/public/dioramas/tours/tour-126498.json'))
for a in d['areas']:
    if a['kind']=='water':
        for r in [a['ring']]+(a.get('holes') or []): p=np.array(r,float).reshape(-1,2)*[1,-1]; cv2.polylines(o,[np.int32(np.c_[(p[:,0]-x0)*k,(y1-p[:,1])*k])],True,(0,200,255),2)
cv2.imwrite(out,o,[1,88])
