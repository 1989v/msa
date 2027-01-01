import cv2,os,sys,numpy as np
S=os.environ['S']; O=sys.argv[1]; rows=[]; w=1000
for f,n,cut in(('cm/s11','s11',.3),('cm/s07','s07',.25),('cm/s13','s13',.38),('lib/b','libb',0),('lib/a','libnw',0),('h5/04','air',0),('h2/01','archv',0)):   # solved cameras share the picture height, so scale by it
    a=cv2.imread(f'{S}/ref/sj/{f}.jpg'); b=cv2.imread(f'{O}/{n}.jpg'); H=b.shape[0]; a=cv2.resize(a,(int(a.shape[1]*H/a.shape[0]),H),interpolation=cv2.INTER_CUBIC); c=min(a.shape[1],b.shape[1]); a,b=[m[int(cut*H):,(m.shape[1]-c)//2:(m.shape[1]-c)//2+c] for m in(a,b)]; rows.append(np.hstack([cv2.resize(m,(w,int(m.shape[0]*w/c)),interpolation=cv2.INTER_AREA) for m in(a,b)]))
cv2.imwrite(O+'/photo_vs_model.jpg',np.vstack(rows),[cv2.IMWRITE_JPEG_QUALITY,88]); print(np.vstack(rows).shape)
