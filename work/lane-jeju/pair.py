"""pair.py out.jpg photo render [x0 y0 x1 y1 as shares of the photo]...: photo on the left, the render on the right, the photo cut to the same field"""
import cv2,sys,numpy as np
o,*a=sys.argv[1:]; W=900; rows=[]; i=0
while i<len(a):
    p,q=cv2.imread(a[i]),cv2.imread(a[i+1]); i+=2; h=int(W*.6); p=cv2.resize(p,(W,int(p.shape[0]*W/p.shape[1])),interpolation=cv2.INTER_AREA); q=cv2.resize(q,(W,int(q.shape[0]*W/q.shape[1])),interpolation=cv2.INTER_AREA)
    H=max(p.shape[0],q.shape[0]); pad=lambda m:cv2.copyMakeBorder(m,(H-m.shape[0])//2,H-m.shape[0]-(H-m.shape[0])//2+6,0,6,cv2.BORDER_CONSTANT); rows.append(np.hstack([pad(p),pad(q)]))
cv2.imwrite(o,np.vstack(rows))
