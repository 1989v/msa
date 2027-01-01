"""python -I tile.py out.jpg cols w h file...: contact sheet with numbers, for looking only"""
import sys
from PIL import Image,ImageDraw
out,c,w,h,*F=sys.argv[1:]; c,w,h=int(c),int(w),int(h); r=-(-len(F)//c); S=Image.new('RGB',(c*w,r*h),'#222'); d=ImageDraw.Draw(S)
for i,f in enumerate(F):
    im=Image.open(f).convert('RGB'); im.thumbnail((w-4,h-4)); S.paste(im,(i%c*w,i//c*h)); d.rectangle((i%c*w,i//c*h,i%c*w+90,i//c*h+16),fill='#000'); d.text((i%c*w+3,i//c*h+2),'/'.join(f.split('/')[-2:]),fill='#fff')
S.save(out,quality=86)
