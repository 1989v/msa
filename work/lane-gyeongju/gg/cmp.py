# photographs against the model, same camera, same crop: cmp.py <folder>
import cv2,numpy as np,sys,os
d=os.environ['S']+'/gg/'; o=d+sys.argv[1]+'/'; Q=[]
for n,f,(x0,y0,x1,y1) in(('a','q/01',(150,0,450,345)),('b','q/10',(270,15,530,314))):
    p=cv2.imread(d+f+'.img'); m=cv2.imread(o+n+'.jpg'); h,w=p.shape[:2]; m=cv2.resize(m,(w,h),interpolation=cv2.INTER_AREA) if m.shape[0]<h else m; s=m.shape[0]/h
    P=p[y0:y1,x0:x1]; M=m[int(y0*s):int(y1*s),int(x0*s):int(x1*s)]; W=900; H=int(W*(y1-y0)/(x1-x0)); Q.append(np.hstack([cv2.resize(P,(W,H),interpolation=cv2.INTER_CUBIC),np.full((H,8,3),255,np.uint8),cv2.resize(M,(W,H),interpolation=cv2.INTER_AREA)]))
[cv2.imwrite(o+f'cmp{i+1}.jpg',q,[1,92]) for i,q in enumerate(Q)]
