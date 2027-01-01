"""ticks.py out.jpg photo…: photos one above the other at their own size with a pixel ruler"""
import sys,cv2,numpy as np
I=[]
for f in sys.argv[2:]:
    im=cv2.imread(f); h,w=im.shape[:2]
    for x in range(0,w,20): cv2.line(im,(x,0),(x,12 if x%100 else 24),(0,0,255),1); x%100 or cv2.putText(im,str(x),(x+2,22),0,.45,(0,0,255),1)
    for y in range(0,h,20): cv2.line(im,(0,y),(8 if y%100 else 20,y),(0,0,255),1); y%100 or cv2.putText(im,str(y),(10,y+14),0,.45,(0,0,255),1)
    cv2.putText(im,f.split('/')[-1],(w-110,40),0,.6,(0,0,255),2); I.append(im)
W=max(i.shape[1] for i in I); cv2.imwrite(sys.argv[1],np.vstack([cv2.copyMakeBorder(i,0,4,0,W-i.shape[1],cv2.BORDER_CONSTANT) for i in I]))
