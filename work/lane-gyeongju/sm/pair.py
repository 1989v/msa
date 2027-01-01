# pair.py <folder> <tag> : photographs on the left, the model on the right; <tag>1.jpg, <tag>2.jpg, <tag>3.jpg
import sys,cv2,numpy as np
d,tag=sys.argv[1:3]; W,H=980,600
def pic(a):
    h,w=a.shape[:2]; k=max(W/w,H/h); a=cv2.resize(a,(round(w*k),round(h*k)),interpolation=cv2.INTER_AREA if k<1 else cv2.INTER_CUBIC); y,x=(a.shape[0]-H)//2,(a.shape[1]-W)//2; return a[y:y+H,x:x+W]
def im(f): a=cv2.imdecode(np.fromfile(f,np.uint8),1); assert a is not None,f; return a
p2,p3=im('p2.jpg'),im('p3.jpg')
L=[(im('over.jpg'),'top'),(im('w2/055.img'),'p055'),(im('w2/059.img'),'corner'),(im('w2/015.img'),'side'),(im('w2/072.img'),'long'),
   (im('w/034.img'),'canopy'),(p2[700:1029,950:1900],'stage'),(im('w/091.img'),'road'),(p2[0:700,0:718],'gate2'),(im('w3/036.img'),'stn'),
   (p3[1280:1920,0:853],'gate'),(im('w/062.img'),'night')]
def name(n):
    import glob
    g=[f for f in glob.glob(f'{d}/*{n}*') if f.rsplit('/',1)[1].split('.')[0].split('-')[-1]==n]; assert g,(n,glob.glob(d+'/*')[:3]); return g[0]
for k in range(3): cv2.imwrite(f'{tag}{k+1}.jpg',np.vstack([np.hstack([pic(a),np.zeros((H,8,3),np.uint8),pic(im(name(n)))]) for a,n in L[k*4:k*4+4]]),[1,88])
