import sys,os; sys.path.insert(0,os.environ['S']+'/hb'); from cam import *; from PIL import Image,ImageDraw
W,H=1920,904; B=load(); top=lambda i:[*B[i][0].mean(0),ground(B[i][0].mean(0))+B[i][1]]
C=[(top('469893059'),(814,272)),(top('469893060'),(760,297)),(top('469893061'),(855,290)),([-1627,-426,206+4],(706,350)),([-2255+0,-1000,0],None)]
C=[c for c in C if c[1]]+[([-557+17,-341-45,3+36],(582,470)),([-557+17,-341+45,3+36],(688,470)),([0,0,0],None)]; C=[c for c in C if c[1]]
P=np.array([c[0] for c in C],float); Q=np.array([c[1] for c in C],float)
best=None
for x0 in(500,650,800):
    for f0 in(900,1300,1700):
        r=least_squares(lambda p:(proj(p,P,W,H)[0]-Q).ravel(),[x0,0,110,186,-2,f0],loss='soft_l1',f_scale=4,x_scale=[50,50,20,2,2,200])
        if best is None or r.cost<best.cost: best=r
print(best.x.round(2),best.cost,(proj(best.x,P,W,H)[0]-Q).round(1).tolist())
im=Image.open(os.environ['S']+'/hb/o/L86.jpg').convert('RGB'); d=ImageDraw.Draw(im)
for i,(q,h) in B.items():
    c=q.mean(0); 
    if h<30 and i!='382463595': continue
    g=ground(c); pts,dd=proj(best.x,np.c_[q,np.full(len(q),g+h)],W,H)
    if (dd>20).all() and (pts[:,0]>-50).all() and (pts[:,0]<W+50).all(): d.line([tuple(p) for p in pts],fill=(255,0,0) if h>90 else (255,220,0),width=2)
im.save(os.environ['S']+'/hb/c/s86.jpg')
