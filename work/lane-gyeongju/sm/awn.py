import cv2,os,sys,numpy as np
S=os.environ['S']+'/sm/'
def blue(im):   # cloth of the long awnings: the blue part of the lower right of the view from the street
    h,w=im.shape[:2]; a=im[int(.62*h):int(.80*h),int(.5*w):].reshape(-1,3).astype(float); m=(a[:,0]>a[:,2]*2)&(a[:,0]>a[:,1]*1.35)&(a[:,0]>70); return np.median(a[m],0)[::-1].round(),int(m.sum())
t=cv2.imread(S+'gf1.jpg'); H=t.shape[0]//4; W=t.shape[1]//2; print('photo',blue(t[H:2*H,:W])); print('model',blue(t[H:2*H,W:]))
for f in sys.argv[1:]: print(f,blue(cv2.imread(S+f)))
