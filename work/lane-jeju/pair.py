"""pair.py out.jpg photo model [cx 0-1] ... : each photo beside the model from the same side, the model cropped to the shape of the photo"""
import sys
from PIL import Image
o,*a=sys.argv[1:]; R=[]; H=560
while a:
    p,m=a[:2]; a=a[2:]; c=.5
    if a and a[0].replace('.','').isdigit(): c=float(a.pop(0))
    p,m=Image.open(p).convert('RGB'),Image.open(m).convert('RGB'); w=int(p.width*H/p.height); k=min(m.width/w,m.height/H); cw,ch=int(w*k),int(H*k); x=int((m.width-cw)*c); y=(m.height-ch)//2; R.append((p.resize((w,H)),m.crop((x,y,x+cw,y+ch)).resize((w,H))))
W=max(p.width*2+8 for p,_ in R); S=Image.new('RGB',(W,(H+8)*len(R)),'white')
for i,(p,m) in enumerate(R): S.paste(p,(0,i*(H+8))); S.paste(m,(p.width+8,i*(H+8)))
S.save(o,quality=90); print(o,S.size)
