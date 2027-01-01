# contact sheet of photos: ddsheet.py out.jpg cols cellw cellh files…
import sys
from PIL import Image,ImageDraw,ImageFont
o,c,w,h=sys.argv[1],*map(int,sys.argv[2:5]); F=sys.argv[5:]; f=ImageFont.truetype('/System/Library/Fonts/Helvetica.ttc',20); n=(len(F)+c-1)//c; S=Image.new('RGB',(c*w,n*h),'#222')
for i,p in enumerate(F):
    a=Image.open(p).convert('RGB'); a.thumbnail((w-4,h-4),Image.LANCZOS); S.paste(a,(i%c*w,i//c*h)); ImageDraw.Draw(S).text((i%c*w+4,i//c*h+4),p.split('/')[-1][:-4],fill='#ff0',font=f,stroke_width=2,stroke_fill='#000')
S.save(o,quality=88); print(S.size)
