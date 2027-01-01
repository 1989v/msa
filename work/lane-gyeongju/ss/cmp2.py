"""photograph beside the picture from the same place: python cmp2.py <folder>"""
import sys,cv2,numpy as np,os; S=os.environ['S']+'/ss/'; d=sys.argv[1]; W=1000
def pic(f,h,box=None):
    a=cv2.imread(f); y,x=a.shape[:2]
    if box: a=a[int(y*box[1]):int(y*box[3]),int(x*box[0]):int(x*box[2])]
    k=max(W/a.shape[1],h/a.shape[0]); a=cv2.resize(a,None,fx=k,fy=k,interpolation=cv2.INTER_AREA if k<1 else cv2.INTER_CUBIC); y=(a.shape[0]-h)//2; x=(a.shape[1]-W)//2; return a[y:y+h,x:x+W]
R=[('p/10.jpg','fjet',486,(0,.14,1,.90)),('p/10.jpg','fjet',520,(.33,.38,.70,.80)),('w/003.img','stage',562,None),('w/031.img','walkN',562,None),('w/030.img','south',562,None)]
cv2.imwrite(f'{S}{d}/compare.jpg',np.vstack([np.vstack([np.hstack([pic(S+a,h,e),np.full((h,8,3),255,np.uint8),pic(f'{S}{d}/{b}.jpg',h,e)]),np.full((8,2*W+8,3),255,np.uint8)]) for a,b,h,e in R]),[cv2.IMWRITE_JPEG_QUALITY,90])
