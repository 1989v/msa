"""grid.py in out x0 y0 x1 y1 scale step : crop with a pixel grid in the coordinates of the whole picture"""
import sys; from PIL import Image,ImageDraw
i,o=sys.argv[1:3]; x0,y0,x1,y1=map(int,sys.argv[3:7]); s=float(sys.argv[7]); st=int(sys.argv[8]); im=Image.open(i).convert('RGB').crop((x0,y0,x1,y1)); im=im.resize((int(im.width*s),int(im.height*s)),3); d=ImageDraw.Draw(im)
for x in range((x0//st+1)*st,x1,st): d.line([((x-x0)*s,0),((x-x0)*s,im.height)],fill=(255,255,0) if x%(5*st)==0 else (90,200,255),width=1); d.text(((x-x0)*s+2,2),str(x),fill=(255,0,0))
for y in range((y0//st+1)*st,y1,st): d.line([(0,(y-y0)*s),(im.width,(y-y0)*s)],fill=(255,255,0) if y%(5*st)==0 else (90,200,255),width=1); d.text((2,(y-y0)*s+2),str(y),fill=(255,0,0))
im.save(o,quality=90); print(im.size)
