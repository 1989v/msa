import sys,os; sys.path[:0]=[os.getcwd(),os.path.expanduser('~/.cache/msa-diorama/lane-jeju')]
from gen_sc import *; import cv2
x0,y0,x1,y1=map(float,sys.argv[1:5]); k=1200/max(x1-x0,y1-y0); P=lambda q:np.round(np.c_[(np.asarray(q)[:,0]-x0)*k,(y1-np.asarray(q)[:,1])*k]).astype(np.int32)
im=np.full((int((y1-y0)*k),int((x1-x0)*k),3),245,np.uint8)
cv2.fillPoly(im,[P(basin.exterior.coords)],(215,222,230))
for q in rings: cv2.fillPoly(im,[P(q)],(150,215,170))
for a in d['areas']: cv2.fillPoly(im,[P(np.array(a['ring']).reshape(-1,2)*[1,-1])],{'water':(230,190,140),'grass':(170,235,190),'forest':(120,180,120)}.get(a['kind'],(200,200,200)))
for i in(568185460,1265521088,1265521089): cv2.polylines(im,[P(W[i])],False,(0,0,220),2)
for p in d['paths']: cv2.polylines(im,[P(np.array(p['line']).reshape(-1,2)*[1,-1])],False,(60,60,60) if p['kind'] in('path','footway') else (200,60,160),1)
for i in(1235344284,554798887): cv2.polylines(im,[P(way(i))],False,(255,0,0),2)
cv2.polylines(im,[P(river[:,:2])],False,(200,120,0),1)
for b in d['buildings']: cv2.fillPoly(im,[P(np.array(b['ring']).reshape(-1,2)*[1,-1])],(40,40,40))
g=100 if x1-x0<1300 else 200
for v in np.arange(np.ceil(x0/g)*g,x1,g): cv2.line(im,tuple(P([(v,y0)])[0].tolist()),tuple(P([(v,y1)])[0].tolist()),(225,225,225),1); cv2.putText(im,str(int(v)),(int((v-x0)*k)+2,12),0,.4,(0,0,0),1)
for v in np.arange(np.ceil(y0/g)*g,y1,g): cv2.putText(im,str(int(v)),(2,int((y1-v)*k)),0,.4,(0,0,0),1); cv2.line(im,(0,int((y1-v)*k)),(im.shape[1],int((y1-v)*k)),(225,225,225),1)
cv2.imwrite(sys.argv[5],im)
