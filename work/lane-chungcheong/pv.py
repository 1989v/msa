import cv2,numpy as np,os
S=os.environ['S']; g=cv2.imread(S+'/pk/g1.jpg'); r=lambda n:cv2.imread(S+f'/q/mrg/{n}.jpg')
def cell(im,w=900,h=560): s=max(w/im.shape[1],h/im.shape[0]); q=cv2.resize(im,None,fx=s,fy=s,interpolation=cv2.INTER_AREA if s<1 else cv2.INTER_CUBIC); y=(q.shape[0]-h)//2; x=(q.shape[1]-w)//2; return q[y:y+h,x:x+w].copy()
def lab(im,t): cv2.rectangle(im,(0,0),(110,30),(0,0,0),-1); cv2.putText(im,t,(8,22),0,.7,(255,255,255),2); return im
rows=[(g[0:720,60:1220],r('ph')[170:740,60:980]),(g[0:460,380:1060],r('g2')),(g[380:610,90:700],r('st')[250:800,350:1300]),(g[0:300,560:1050],r('gb'))]
o=np.vstack([np.hstack([lab(cell(a),'photo'),lab(cell(b),'model')]) for a,b in rows]); cv2.imwrite(S+'/q/mrg/photo_vs_model.jpg',o,[1,88])
