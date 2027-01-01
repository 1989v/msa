import sys,cv2,glob,os
# contact sheet of every photo with its number
o=os.environ['S']+'/gg/'; import numpy as np
F=sorted(glob.glob(o+'p/*.img'))+sorted(glob.glob(o+'q/*.img'))+sorted(glob.glob(o+'r/*.img')); T=[]
for f in F:
    a=cv2.imread(f)
    if a is None: continue
    h,w=a.shape[:2]; k=min(300/w,220/h); b=np.zeros((240,300,3),np.uint8); c=cv2.resize(a,(int(w*k),int(h*k))); b[:c.shape[0],:c.shape[1]]=c; cv2.putText(b,f[-8:-4]+f' {w}x{h}',(4,235),0,.5,(255,255,255),1); T.append(b)
T+=[np.zeros_like(T[0])]*(-len(T)%7); cv2.imwrite(o+'all.jpg',np.vstack([np.hstack(T[i:i+7]) for i in range(0,len(T),7)]))
