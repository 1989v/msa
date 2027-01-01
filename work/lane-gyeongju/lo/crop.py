"""crop.py pic out x0 y0 x1 y1 scale [step] : part of an original picture with its own pixel numbers along the edges"""
import cv2,sys
pic,out=sys.argv[1:3]; x0,y0,x1,y1=map(int,sys.argv[3:7]); s=float(sys.argv[7]); st=int(sys.argv[8]) if len(sys.argv)>8 else 100; im=cv2.imread(pic if '/' in pic else f'o/{pic}.jpg'); b=cv2.resize(im[y0:y1,x0:x1],None,fx=s,fy=s,interpolation=cv2.INTER_AREA if s<1 else cv2.INTER_CUBIC)
for v in range((x0//st+1)*st,x1,st): x=int((v-x0)*s); cv2.line(b,(x,0),(x,10),(0,0,255),1); cv2.putText(b,str(v),(x+2,22),0,.45,(0,0,255),1,cv2.LINE_AA)
for v in range((y0//st+1)*st,y1,st): y=int((v-y0)*s); cv2.line(b,(0,y),(10,y),(0,0,255),1); cv2.putText(b,str(v),(12,y+5),0,.45,(0,0,255),1,cv2.LINE_AA)
cv2.imwrite(out,b,[1,90]); print(b.shape)
