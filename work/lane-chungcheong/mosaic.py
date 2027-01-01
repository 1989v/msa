"""mosaic.py out.jpg cols cellw cellh photo...: photographs on one sheet, for looking only"""
import sys
from PIL import Image
out,c,w,h,*L=sys.argv[1:]; c,w,h=int(c),int(w),int(h); o=Image.new('RGB',(c*w,-(-len(L)//c)*h))
for k,f in enumerate(L):
    i=Image.open(f).convert('RGB'); r=min(w/i.width,h/i.height); i=i.resize((int(i.width*r),int(i.height*r)),Image.LANCZOS); o.paste(i,(k%c*w,k//c*h))
o.save(out,quality=88)
