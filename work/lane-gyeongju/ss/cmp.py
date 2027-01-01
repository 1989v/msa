import sys,cv2,numpy as np,os; S=os.environ['S']+'/ss/'; d=sys.argv[1]; W,H=980,588
def pic(a,box=None):
    if box: h,w=a.shape[:2]; a=a[int(h*box[1]):int(h*box[3]),int(w*box[0]):int(w*box[2])]
    k=max(W/a.shape[1],H/a.shape[0]); a=cv2.resize(a,None,fx=k,fy=k,interpolation=cv2.INTER_AREA if k<1 else cv2.INTER_CUBIC); y=(a.shape[0]-H)//2; x=(a.shape[1]-W)//2; return a[y:y+H,x:x+W]
R=[('p/25.jpg',None,'p25',None),('w/030.img',None,'a30',None),('p/10.jpg',(.40,.34,.92,.90),'fjet',(.30,.10,1.,.80)),('w/003.img',None,'stage',(.12,.05,.95,.82)),('w/005.img',None,'hotel',None),('w/031.img',None,'walk',None),('p/21.jpg',None,'prom',None)]
cv2.imwrite(f'{S}{d}/cmp.jpg',np.vstack([np.hstack([pic(cv2.imread(S+a),b),np.full((H,8,3),255,np.uint8),pic(cv2.imread(f'{S}{d}/{c}.jpg'),e)]) for a,b,c,e in R]),[cv2.IMWRITE_JPEG_QUALITY,90])
