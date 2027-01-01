import sys,os; sys.path.insert(0,os.environ['S']+'/hb'); from cam import *; from PIL import Image,ImageDraw
W,H=1920,904; B=load(); top=lambda i:[*B[i][0].mean(0),ground(B[i][0].mean(0))+B[i][1]]
FAR=[(top('469893059'),(814,272)),(top('469893060'),(760,297)),(top('469893061'),(855,290))]
R744={'a':(600.5,87.9),'b':(625.6,87.0),'c':(635.9,155.7)}; L743={'a':(518.5,91.2),'b':(544.1,90.7)}
def pts(v):
    h1,h2,hw=v; P=[c[0] for c in FAR]+[(-540,-386,hw),(-540,-292,hw)]; Q=[c[1] for c in FAR]+[(582,470),(688,470)]
    for q,x,y in(('a',1582,475),('b',1629,476),('c',1897,477.5)): P.append((*R744[q],h1)); Q.append((x,y))
    for q,x,y in(('a',1582,740),('b',1629,765),('c',1897,775)): P.append((*R744[q],h2)); Q.append((x,y))
    for q,x,y in(('a',1456,466),('b',1484,465)): P.append((*L743[q],h1)); Q.append((x,y))
    P.append((*L743['b'],h2)); Q.append((1484,677)); P.append((661,93.7,5.5)); Q.append((1807,880)); return np.array(P,float),np.array(Q,float)
best=None
for x0 in(680,720,780):
    for f0 in(1100,1500):
        r=least_squares(lambda p:(proj(p[:6],pts(p[6:])[0],W,H)[0]-pts(p[6:])[1]).ravel(),[x0,20,65,188,0,f0,64,18,42],loss='soft_l1',f_scale=5,x_scale=[50,50,20,2,2,200,10,10,10])
        if best is None or r.cost<best.cost: best=r
print(best.x.round(2),best.cost); P,Q=pts(best.x[6:]); print((proj(best.x[:6],P,W,H)[0]-Q).round(1).tolist())
np.save(os.environ['S']+'/hb/c/s86.npy',best.x[:6])
im=Image.open(os.environ['S']+'/hb/o/L86.jpg').convert('RGB'); d=ImageDraw.Draw(im)
for i,(q,h) in B.items():
    c=q.mean(0); g=ground(c)
    if h<30: continue
    pp,dd=proj(best.x[:6],np.c_[q,np.full(len(q),g+h)],W,H)
    if (dd>20).all() and (pp[:,0]>-50).all() and (pp[:,0]<W+50).all(): d.line([tuple(p) for p in pp],fill=(255,0,0) if h>90 else (255,220,0),width=2); m=pp.mean(0); d.text((m[0]-14,m[1]-12),i[-5:],fill=(255,255,255))
for x in range(-500,700,50):   # ground line of the walk
    pass
im.save(os.environ['S']+'/hb/c/s86.jpg')
