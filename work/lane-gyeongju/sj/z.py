"""z.py photo x0 y0 x1 y1 k [out]: enlarged cut with pixel ticks of the full photograph"""
import sys,os; from PIL import Image,ImageDraw,ImageFont
S=os.path.dirname(os.path.abspath(__file__)); p,x0,y0,x1,y1=sys.argv[1],*map(int,sys.argv[2:6]); k=float(sys.argv[6]); o=sys.argv[7] if len(sys.argv)>7 else 'z'
im=Image.open(f'{S}/m/{p}.jpg').convert('RGB').crop((x0,y0,x1,y1)); im=im.resize((int(im.width*k),int(im.height*k)),3); d=ImageDraw.Draw(im); f=ImageFont.truetype('/System/Library/Fonts/Helvetica.ttc',13); s=20 if k>=3 else 50 if k>=1.4 else 100
for x in range(x0-x0%s+s,x1,s): d.line([((x-x0)*k,0),((x-x0)*k,im.height)],fill=(255,255,0) if x%100==0 else (120,120,120),width=1); d.text(((x-x0)*k+2,1),str(x),fill=(255,0,0),font=f)
for y in range(y0-y0%s+s,y1,s): d.line([(0,(y-y0)*k),(im.width,(y-y0)*k)],fill=(255,255,0) if y%100==0 else (120,120,120),width=1); d.text((1,(y-y0)*k+1),str(y),fill=(255,0,0),font=f)
im.save(f'{S}/{o}.jpg',quality=90); print(im.size)
