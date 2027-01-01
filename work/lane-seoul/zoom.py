"""zoom.py out.jpg cols width file:x0,y0,x1,y1 … : enlarged pieces with pixel ticks of the original"""
import sys
from PIL import Image,ImageDraw,ImageFont
out,cols,W=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); F=ImageFont.truetype('/System/Library/Fonts/Helvetica.ttc',12); L=[]
for a in sys.argv[4:]:
    f,b=a.rsplit(':',1); x0,y0,x1,y1=map(int,b.split(',')); im=Image.open(f).convert('RGB').crop((x0,y0,x1,y1)); k=W/im.width; im=im.resize((W,round(im.height*k)),Image.LANCZOS); D=ImageDraw.Draw(im)
    st=next(s for s in(5,10,20,50,100,200) if s*k>=45)
    for x in range(-(-x0//st)*st,x1,st): X=(x-x0)*k; D.line([(X,0),(X,im.height)],fill=(255,0,0) if x%(st*5)==0 else (255,150,150),width=1); D.text((X+2,1),str(x),fill='red',font=F)
    for y in range(-(-y0//st)*st,y1,st): Y=(y-y0)*k; D.line([(0,Y),(W,Y)],fill=(0,0,255) if y%(st*5)==0 else (150,150,255),width=1); D.text((2,Y+1),str(y),fill='blue',font=F)
    D.text((W-150,im.height-16),f.split('ref/')[-1],fill='magenta',font=F); L.append(im)
rows=[L[i:i+cols] for i in range(0,len(L),cols)]; H=sum(max(i.height for i in r)+4 for r in rows); o=Image.new('RGB',(cols*(W+4),H),'white'); y=0
for r in rows:
    for j,i in enumerate(r): o.paste(i,(j*(W+4),y))
    y+=max(i.height for i in r)+4
o.save(out,quality=90); print(o.size)
