"""pk.py out.jpg photo x0 y0 x1 y1 scale : crop with a pixel grid in the photo's own coordinates"""
import sys,cv2,numpy as np
o,p,*b=sys.argv[1:]; x0,y0,x1,y1=[int(v) for v in b[:4]]; k=float(b[4]); i=cv2.imread(p); q=cv2.resize(i[y0:y1,x0:x1],None,fx=k,fy=k,interpolation=cv2.INTER_CUBIC)
for v in range((x0//20+1)*20,x1,20): X=int((v-x0)*k); cv2.line(q,(X,0),(X,q.shape[0]),(255,255,0) if v%100 else (0,255,255),1); v%100 or cv2.putText(q,str(v),(X+2,12),0,.45,(0,0,255),1)
for v in range((y0//20+1)*20,y1,20): Y=int((v-y0)*k); cv2.line(q,(0,Y),(q.shape[1],Y),(255,255,0) if v%100 else (0,255,255),1); v%100 or cv2.putText(q,str(v),(2,Y-2),0,.45,(0,0,255),1)
cv2.imwrite(o,q); print(i.shape,q.shape)
