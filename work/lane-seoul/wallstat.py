import numpy as np,sys,os
from PIL import Image,ImageFilter
S=os.environ['S']+'/'
Q={'ref b':('ref/hi/b.jpg',[(.185,.601,.394,.697),(.518,.584,.694,.688)]),'ref e':('ref/hi/e.jpg',[(.404,.576,.579,.708)]),'b1 sun':('{d}/b1.jpg',[(.257,.553,.432,.678),(.539,.522,.70,.668)]),'b2 shade':('{d}/b2.jpg',[(.257,.553,.432,.678),(.539,.522,.70,.668)]),'e1 sun':('{d}/e1.jpg',[(.27,.543,.42,.678)]),
 'ref c out':('ref/hi/c.jpg',[(.09,.75,.36,.83)]),'o1 out':('{d}/o1.jpg',[(.33,.56,.90,.66)])}
for n,(f,B) in Q.items():
    im=Image.open(S+f.format(d=sys.argv[1])).convert('RGB'); w,h=im.size; im=im.resize((1000,int(1000*h/w)),Image.LANCZOS).filter(ImageFilter.GaussianBlur(1.2)); A=np.asarray(im,float); H,W=A.shape[:2]
    P=np.concatenate([A[int(b*H):int(d*H),int(a*W):int(c*W)].reshape(-1,3) for a,b,c,d in B]); L=P@[.2126,.7152,.0722]; q=np.percentile(L,[10,50,90]); m=np.median(P,0); sat=np.percentile(P[:,2]/P[:,1],[10,50,90])
    print(f'{n:10} L p10/50/90 {q.round().astype(int)}  p10/med {q[0]/q[1]:.2f} p90/med {q[2]/q[1]:.2f}  R/G {m[0]/m[1]:.3f} B/G {m[2]/m[1]:.3f}  B/G p10..p90 {sat[0]:.2f}-{sat[2]:.2f}')
