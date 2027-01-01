"""rule.py image x0 y0 x1 y1 outwidth out [step]: crop with pixel rulers on all sides"""
import sys
from PIL import Image,ImageDraw
f,b,w,o=sys.argv[1],list(map(int,sys.argv[2:6])),int(sys.argv[6]),sys.argv[7]; st=int(sys.argv[8]) if len(sys.argv)>8 else 50
im=Image.open(f).convert('RGB').crop(b); k=w/im.size[0]; c=im.resize((w,int(im.size[1]*k)),3); D=ImageDraw.Draw(c); H=c.size[1]
for x in range(-(-b[0]//st)*st,b[2],st): X=(x-b[0])*k; [D.line([(X,y),(X,y+12)],fill=(255,0,0),width=2) for y in(0,H-12)]; D.text((X+2,12),str(x),fill=(255,0,0)); D.text((X+2,H-24),str(x),fill=(255,0,0))
for y in range(-(-b[1]//st)*st,b[3],st): Y=(y-b[1])*k; [D.line([(x,Y),(x+12,Y)],fill=(255,0,0),width=2) for x in(0,w-12)]; D.text((14,Y-5),str(y),fill=(255,0,0)); D.text((w-44,Y-5),str(y),fill=(255,0,0))
c.save(o,quality=92); print(c.size)
