import sys,cv2,glob,numpy as np
D,o,a,b=sys.argv[1],sys.argv[2],int(sys.argv[3]),int(sys.argv[4]); T=[]
for f in sorted(glob.glob(D+'/*.img'))[a:b]:
    i=cv2.imread(f)
    if i is None or min(i.shape[:2])<220: continue
    h,w=i.shape[:2]; k=min(380/w,260/h); c=cv2.resize(i,(int(w*k),int(h*k)),interpolation=cv2.INTER_AREA); q=np.zeros((280,380,3),np.uint8); q[:c.shape[0],:c.shape[1]]=c; cv2.putText(q,f[-7:-4]+f' {w}x{h}',(4,275),0,.5,(255,255,255),1); T.append(q)
T+=[np.zeros_like(T[0])]*(-len(T)%5); cv2.imwrite(o,np.vstack([np.hstack(T[i:i+5]) for i in range(0,len(T),5)]),[1,85]); print(len(T))
