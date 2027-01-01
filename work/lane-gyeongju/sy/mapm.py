# the published guide map on a metre grid of the new origin: mapm.py file x0 x1 y0 y1 px-per-m out
import sys,cv2,numpy as np
f=sys.argv[1]; x0,x1,y0,y1,k=map(float,sys.argv[2:7]); o=sys.argv[7]; M=cv2.imread(f); OX,OY=643.2,358.9; W,H=int((x1-x0)*k),int((y1-y0)*k)
A=np.array([[.7*k,0,(19-OX-x0)*k],[0,.7*k,(y1-(1046-OY))*k]]); m=cv2.warpAffine(M,A,(W,H),flags=cv2.INTER_CUBIC,borderValue=(255,255,255)); g=m.min(2).astype(float); m=np.clip(255-(255-m.astype(float))*1.6,0,255).astype(np.uint8)
s=20 if k>1.5 else 50
for x in range(int(np.ceil(x0/s)*s),int(x1),s): X=int((x-x0)*k); cv2.line(m,(X,0),(X,H),(255,190,90) if x%100 else (0,120,255),1); cv2.putText(m,str(x),(X+2,12),0,.42,(0,0,255),1)
for y in range(int(np.ceil(y0/s)*s),int(y1),s): Y=int((y1-y)*k); cv2.line(m,(0,Y),(W,Y),(255,190,90) if y%100 else (0,120,255),1); cv2.putText(m,str(y),(2,Y-2),0,.42,(0,0,255),1)
cv2.imwrite(o,m)
