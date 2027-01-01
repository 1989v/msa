import cv2,numpy as np,sys
D=sys.argv[1]; a=cv2.imread(D+'/yw.jpg'); p=cv2.imread('c/w/space5_1_1.img')
h,w=p.shape[:2]; P=cv2.resize(p[int(h*.45):,int(w*.2):int(w*.75)],(1500,900)); h,w=a.shape[:2]; A=cv2.resize(a[int(h*.45):,int(w*.2):int(w*.75)],(1500,900)); cv2.imwrite(D+'/t1.jpg',np.vstack([P,A]),[1,88])
