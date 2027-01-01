import sys,os
from PIL import Image,ImageDraw
o,h,*fs=sys.argv[1:]; h=int(h); x=y=0; W=1900; P=[]
for f in fs:
    try: i=Image.open(f).convert('RGB')
    except Exception: continue
    i=i.resize((max(1,int(i.width*h/i.height)),h)); ImageDraw.Draw(i).text((4,4),os.path.basename(os.path.dirname(f))+'/'+os.path.basename(f)[:-4],fill=(255,0,0))
    if x+i.width>W: x=0; y+=h+2
    P.append((i,x,y)); x+=i.width+2
r=Image.new('RGB',(W,y+h)); [r.paste(i,(a,b)) for i,a,b in P]; r.save(o,quality=85); print(len(P),r.size)
