"""thcmp.py <before> <after> : sheets of both folders side by side and how far the opening views differ"""
import numpy as np,os,sys
from PIL import Image,ImageDraw
S=os.path.expanduser('~/.cache/msa-diorama/lane-jeju/'); a,b=sys.argv[1:3]; im=lambda d,k:Image.open(S+f'{d}/{k}.jpg').convert('RGB')
A,B=[np.asarray(im(d,'home'),float) for d in(a,b)]; d=np.abs(A-B).max(2); print('opening view: mean difference %.2f of 255, pixels over 8: %.2f %%, over 24: %.2f %%, over 60: %.3f %%'%(d.mean(),(d>8).mean()*100,(d>24).mean()*100,(d>60).mean()*100)); print('mean colour',A.mean((0,1)).round(1),B.mean((0,1)).round(1))
Image.fromarray(np.clip(d*4,0,255).astype('uint8')).save(S+b+'/home-diff.jpg')
def sheet(keys,out,W=900):
    h=int(W*A.shape[0]/A.shape[1]); s=Image.new('RGB',(W*2+8,(h+8)*len(keys)))
    for i,k in enumerate(keys):
        for j,x in enumerate((a,b)): s.paste(im(x,k).resize((W,h),Image.LANCZOS),(j*(W+8),i*(h+8))); ImageDraw.Draw(s).text((j*(W+8)+10,i*(h+8)+8),f'{k}  {"before" if j==0 else "after"}',fill=(255,255,255),stroke_width=2,stroke_fill=(0,0,0),font_size=22)
    s.save(S+b+'/'+out,quality=90)
sheet(['home'],'home-pair.jpg',1200); sheet(['hi','stones','poppy'],'s1.jpg'); sheet(['mums','mums2','river'],'s2.jpg'); sheet(['towerp','sign','pav'],'s3.jpg')
