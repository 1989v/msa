# grid.py in out x0 x1 y0 y1 width step : enlarges a part of a picture and writes pixel numbers on it, for reading points by eye
import cv2,sys
f,o=sys.argv[1:3]; x0,x1,y0,y1,W,s=map(int,sys.argv[3:9]); a=cv2.imread(f); print(a.shape); a=a[y0:y1,x0:x1]; k=W/a.shape[1]; a=cv2.resize(a,None,fx=k,fy=k,interpolation=cv2.INTER_CUBIC)
for x in range((x0//s+1)*s,x1,s): X=int((x-x0)*k); cv2.line(a,(X,0),(X,a.shape[0]),(255,200,0),1); cv2.putText(a,str(x),(X+2,12),0,.45,(0,0,255),1)
for y in range((y0//s+1)*s,y1,s): Y=int((y-y0)*k); cv2.line(a,(0,Y),(a.shape[1],Y),(255,200,0),1); cv2.putText(a,str(y),(2,Y-2),0,.45,(0,0,255),1)
cv2.imwrite(o,a)
