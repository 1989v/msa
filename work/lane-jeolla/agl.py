import sys,numpy as np
from PIL import Image,ImageDraw,ImageFont
# agl.py in out cx cy half  : brighten shade, draw a grid of metres
f,o=sys.argv[1:3]; cx,cy,h=map(float,sys.argv[3:6]); m=np.asarray(Image.open(f).convert('RGB')).astype(float)/255
Y=m.mean(2,keepdims=True); g=(Y+.02)**.42; m=np.clip(m/(Y+1e-3)*g*1.0,0,1); im=Image.fromarray((m*255).astype('uint8')).resize((1700,1700)); d=ImageDraw.Draw(im); k=1700/(2*h)
st=float(sys.argv[6]) if len(sys.argv)>6 else 10
for v in np.arange(np.ceil((cx-h)/st)*st,cx+h,st): x=(v-cx+h)*k; d.line([(x,0),(x,1700)],fill=(255,255,0) if v%50==0 else (120,160,60),width=1); d.text((x+2,2),str(int(v)),fill=(255,0,0))
for v in np.arange(np.ceil((cy-h)/st)*st,cy+h,st): y=(cy+h-v)*k; d.line([(0,y),(1700,y)],fill=(255,255,0) if v%50==0 else (120,160,60),width=1); d.text((2,y+2),str(int(v)),fill=(255,0,0))
im.save(o)
