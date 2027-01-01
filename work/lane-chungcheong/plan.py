import numpy as np,json,sys,os
from PIL import Image,ImageDraw
import land
K=3840/2000; TH,SC,A,B=34.,3.1,np.array([1545.,672.]),np.array([115.6,176.])
if len(sys.argv)>4: TH,SC,B=float(sys.argv[1]),float(sys.argv[2]),np.array([float(sys.argv[3]),float(sys.argv[4])])
a=np.radians(90-TH); R=np.array([[np.cos(a),-np.sin(a)],[np.sin(a),np.cos(a)]])
def to(p): return B+((np.atleast_2d(p)-A)*[1,-1]/SC)@R.T
def inv(q): return A+((np.atleast_2d(q)-B)@R)*[1,-1]*SC
if __name__=='__main__':
    x0,y0,x1,y1,k=[float(v) for v in os.environ.get('BOX','-110,-140,190,270,4.6').split(',')]
    im=np.array(Image.open(os.path.expandvars('$S/ref/mr/plan.jpg')).convert('L')); W,H=int((x1-x0)*k),int((y1-y0)*k); X,Y=np.meshgrid(x0+np.arange(W)/k,y1-np.arange(H)/k); q=inv(np.c_[X.ravel(),Y.ravel()])*K
    import cv2; o=cv2.remap(im,q[:,0].reshape(H,W).astype(np.float32),q[:,1].reshape(H,W).astype(np.float32),cv2.INTER_AREA,borderValue=255); i=Image.fromarray(o).convert('RGB'); d=ImageDraw.Draw(i); P=lambda p:((p[0]-x0)*k,(y1-p[1])*k)
    D=json.load(open('../../public/dioramas/tours/tour-126681.json'))
    for p in D['paths']: d.line([P(v) for v in land.ring(p['line'])],fill=(255,40,40),width=2)
    for p in D['buildings']: d.line([P(v) for v in land.ring(p['ring'])],fill=(30,80,255),width=2)
    for v in range(-200,300,20): d.text((P((v,0))[0],2),str(v),fill=(0,140,0)); d.text((2,P((0,v))[1]),str(v),fill=(0,140,0)); d.line([(P((v,0))[0],0),(P((v,0))[0],H)],fill=(200,235,200)); d.line([(0,P((0,v))[1]),(W,P((0,v))[1])],fill=(200,235,200))
    i.save(os.path.expandvars('$S/ref/mr/ov.png')); print(i.size)
