# sheetn.py out cols w h file... : pictures of any shape side by side, whole, with names
import sys,cv2,numpy as np
o,c,w,h=sys.argv[1],*map(int,sys.argv[2:5]); R=[]
for f in sys.argv[5:]:
    a=cv2.imread(f); k=min(w/a.shape[1],h/a.shape[0]); b=cv2.resize(a,None,fx=k,fy=k,interpolation=3 if k<1 else 2); t=np.zeros((h+4,w+4,3),np.uint8); t[:b.shape[0],:b.shape[1]]=b; cv2.putText(t,f.split('/')[-1][:-4],(6,22),0,.7,(0,0,255),2); R.append(t)
while len(R)%c: R.append(np.zeros_like(R[0]))
cv2.imwrite(o,np.vstack([np.hstack(R[i:i+c]) for i in range(0,len(R),c)]),[1,88])
