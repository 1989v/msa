import numpy as np,sys,os
from PIL import Image,ImageFilter
S=os.environ['S']+'/'
Q=[('b sun','ref/am/b.jpg',(.72,.68,.98,.80)),('b upper','ref/am/b.jpg',(.80,.40,.92,.52)),('d left','ref/am/d.jpg',(.05,.40,.25,.62)),('d right','ref/am/d.jpg',(.80,.35,.98,.60)),('i mid(recent)','ref/am/i.jpg',(.27,.55,.33,.60)),('i right(recent)','ref/am/i.jpg',(.72,.55,.85,.62))]+[(a.split('=')[0],a.split('=')[1],tuple(map(float,a.split('=')[2].split(',')))) for a in sys.argv[1:]]
for n,f,(a,b,c,d) in Q:
    im=Image.open(S+f).convert('RGB'); w,h=im.size; A=np.asarray(im.crop((int(a*w),int(b*h),int(c*w),int(d*h))),float).reshape(-1,3); L=A@[.2126,.7152,.0722]; m=np.median(A,0); q=np.percentile(L,[10,50,90])
    print(f'{n:16} rgb {m.astype(int)} L {q.round().astype(int)} R/G {m[0]/m[1]:.3f} B/G {m[2]/m[1]:.3f}')
