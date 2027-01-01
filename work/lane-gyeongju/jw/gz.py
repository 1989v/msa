# view-only crops with a pixel grid: gz.py out.jpg file:x0,y0,x1,y1:step ...   (each crop scaled to 950 wide)
import cv2,sys
R=[]
for a in sys.argv[2:]:
    f,b,s=a.split(':'); i=cv2.imread(f); x0,y0,x1,y1=map(int,b.split(',')) if b else (0,0,i.shape[1],i.shape[0]); s=int(s); k=950/(x1-x0); c=cv2.resize(i[y0:y1,x0:x1],None,fx=k,fy=k,interpolation=cv2.INTER_CUBIC)
    for v in range((x0//s+1)*s,x1,s): u=int((v-x0)*k); cv2.line(c,(u,0),(u,c.shape[0]),(0,255,255) if v%(5*s)==0 else (200,200,200),1); cv2.putText(c,str(v),(u+2,12),0,.42,(0,0,255),1)
    for v in range((y0//s+1)*s,y1,s): u=int((v-y0)*k); cv2.line(c,(0,u),(950,u),(0,255,255) if v%(5*s)==0 else (200,200,200),1); cv2.putText(c,str(v),(2,u-2),0,.42,(0,0,255),1)
    cv2.putText(c,f.split('/')[-1],(700,30),0,.8,(255,0,255),2); R.append(cv2.copyMakeBorder(c,0,0,0,950,cv2.BORDER_CONSTANT)[:,:950])
h=max(c.shape[0] for c in R); R=[cv2.copyMakeBorder(c,0,h-c.shape[0],0,0,0) for c in R]
if len(R)%2: R.append(R[0]*0)
cv2.imwrite(sys.argv[1],cv2.vconcat([cv2.hconcat(R[i:i+2]) for i in range(0,len(R),2)]))
