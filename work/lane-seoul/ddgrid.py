# enlarge part of a drawing with a metre grid: ddgrid.py out.png file x0,y0,x1,y1 zoom pxPerM originX,originY stepM   (origin in drawing pixels, y up)
import sys,math
from PIL import Image,ImageDraw,ImageFont
o,f=sys.argv[1:3]; x0,y0,x1,y1=map(float,sys.argv[3].split(',')); z=float(sys.argv[4]); k=float(sys.argv[5]); ox,oy=map(float,sys.argv[6].split(',')); st=float(sys.argv[7]); S='~/.cache/msa-diorama/lane-seoul/ref/ddp/'
im=Image.open(S+f+'.jpg').convert('RGB').crop((int(x0),int(y0),int(x1),int(y1))).resize((int((x1-x0)*z),int((y1-y0)*z)),Image.LANCZOS); d=ImageDraw.Draw(im,'RGBA'); ft=ImageFont.truetype('/System/Library/Fonts/Helvetica.ttc',13)
i=math.ceil((x0-ox)/k/st)
while ox+i*st*k<x1: X=(ox+i*st*k-x0)*z; d.line([(X,0),(X,im.height)],fill=(230,40,40,150 if i%5==0 else 60)); d.text((X+2,1),f'{i*st:g}',fill=(210,0,0,255),font=ft); i+=1
i=math.ceil((oy-y1)/k/st)
while oy-i*st*k>y0: Y=(oy-i*st*k-y0)*z; d.line([(0,Y),(im.width,Y)],fill=(40,40,230,150 if i%5==0 else 60)); d.text((2,Y+1),f'{i*st:g}',fill=(0,0,210,255),font=ft); i+=1
im.save(o); print(im.size)
