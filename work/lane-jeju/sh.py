import cv2,sys
h=int(sys.argv[2]); I=[]
for n in sys.argv[3:]: i=cv2.imread(f'ref/is/{n}.jpg'); i=cv2.resize(i,(int(i.shape[1]*h/i.shape[0]),h)); cv2.putText(i,n,(6,26),0,.8,(0,0,255),2); I.append(i)
cv2.imwrite(sys.argv[1],cv2.hconcat(I))
