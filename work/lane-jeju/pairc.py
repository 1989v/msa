"""pairc.py out.jpg photo render ...: photo and render at one scale: the render is cut to the shape of the photo, both keep their full height"""
import cv2,sys,numpy as np
o,*a=sys.argv[1:]; H=640; rows=[]
for p,q in zip(a[::2],a[1::2]):
    p,q=cv2.imread(p),cv2.imread(q); s=lambda m,w:cv2.resize(m,(w,H),interpolation=cv2.INTER_AREA); w=int(H*p.shape[1]/p.shape[0]); k=min(q.shape[1],int(q.shape[0]*p.shape[1]/p.shape[0])); x=(q.shape[1]-k)//2; rows.append(np.hstack([s(p,w),np.zeros((H,6,3),np.uint8),s(q[:,x:x+k],int(H*k/q.shape[0]))]))
W=max(r.shape[1] for r in rows); cv2.imwrite(o,np.vstack([cv2.copyMakeBorder(r,0,6,0,W-r.shape[1],cv2.BORDER_CONSTANT) for r in rows]))
