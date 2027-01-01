# crop of the full aerial with a grid in the 3840 frame: oz.py out.jpg x0,y0,x1,y1 scale step
import sys,os
from PIL import Image,ImageDraw
S=os.path.dirname(os.path.abspath(__file__)); im=Image.open(S+'/ref/ntb/B005.jpg').convert('RGB'); k=im.width/3840
x0,y0,x1,y1=map(float,sys.argv[2].split(',')); s=float(sys.argv[3]); st=int(sys.argv[4])
o=im.crop([int(v*k) for v in(x0,y0,x1,y1)]).resize((int((x1-x0)*s),int((y1-y0)*s)),Image.LANCZOS); d=ImageDraw.Draw(o,'RGBA')
for v in range(int(x0//st+1)*st,int(x1)+1,st): X=(v-x0)*s; d.line([(X,0),(X,o.height)],fill=(255,60,60,90)); d.text((X+2,2),str(v),fill=(255,0,0,255))
for v in range(int(y0//st+1)*st,int(y1)+1,st): Y=(v-y0)*s; d.line([(0,Y),(o.width,Y)],fill=(60,60,255,110)); d.text((2,Y+1),str(v),fill=(0,0,255,255))
o.save(sys.argv[1],quality=93); print(o.size)
