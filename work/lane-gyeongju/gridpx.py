"""a picture enlarged with pixel marks of the original: gridpx.py in out k [x0 y0 x1 y1]"""
import cv2,sys
f,o,k,*b=sys.argv[1:]; k=float(k); a=cv2.imread(f); H,W=a.shape[:2]; x0,y0,x1,y1=map(int,b) if b else (0,0,W,H); c=cv2.resize(a[y0:y1,x0:x1],None,fx=k,fy=k,interpolation=cv2.INTER_CUBIC if k>1 else cv2.INTER_AREA); st=next(s for s in(10,20,25,50,100,200) if s*k>=60)
for x in range((x0//st+1)*st,x1,st): X=int((x-x0)*k); cv2.line(c,(X,0),(X,8),(0,0,255),1); cv2.putText(c,str(x),(X+2,12),0,.4,(0,0,255),1)
for y in range((y0//st+1)*st,y1,st): Y=int((y-y0)*k); cv2.line(c,(0,Y),(8,Y),(0,0,255),1); cv2.putText(c,str(y),(0,Y-2),0,.4,(0,0,255),1)
cv2.imwrite(o,c,[1,90])
