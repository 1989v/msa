import cv2,sys,numpy as np
a,b,o,x0,x1,H=sys.argv[1],sys.argv[2],sys.argv[3],float(sys.argv[4]),float(sys.argv[5]),1100
a=cv2.imread(a); b=cv2.imread(b); a=cv2.resize(a,(int(a.shape[1]*H/a.shape[0]),H)); b=cv2.resize(b,(int(b.shape[1]*H/b.shape[0]),H)); w=b.shape[1]; cv2.imwrite(o,np.hstack([a,b[:,int(w*x0):int(w*x1)]]))
