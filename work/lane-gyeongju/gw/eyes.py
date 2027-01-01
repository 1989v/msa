"""eyes.py <before> <after>: pictures of two bakes in pairs, and the extra views of the second"""
from PIL import Image; import os,sys
d=os.environ['S']+'/gw/'; a,b=sys.argv[1:3]; R=[]
def row(*p,w=900):
    p=[q for q in p if os.path.exists(d+q)]; I=[Image.open(d+q).convert('RGB') for q in p]; I=[i.resize((w,int(i.height*w/i.width)),3) for i in I]; h=min(i.height for i in I); x=Image.new('RGB',(1806,h+6),'white'); [x.paste(i,(k*(w+6),0)) for k,i in enumerate(I)]; R.append(x)
row('g0/hom.jpg',b+'/hom.jpg')
for n in('walk','climb','south','board'): row(f'{a}/{n}.jpg',f'{b}/{n}.jpg')
row(b+'/above.jpg',b+'/slope.jpg'); W=Image.new('RGB',(1806,sum(i.height for i in R)),'white'); y=0
for i in R: W.paste(i,(0,y)); y+=i.height
W.save(d+b+'/eyes.jpg',quality=90)
