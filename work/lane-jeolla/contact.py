import sys,glob
from PIL import Image,ImageDraw
Image.MAX_IMAGE_PIXELS=None
o=sys.argv[1]; F=sys.argv[2:]; T=[]
for f in F:
    try: m=Image.open(f); s=m.size; m.draft('RGB',(400,400)); m=m.convert('RGB'); m.thumbnail((230,170)); T.append((f.split('-')[-1][:-4]+f' {s[0]}',m))
    except Exception as e: pass
n=8; W=Image.new('RGB',(n*236,((len(T)+n-1)//n)*190),'white'); d=ImageDraw.Draw(W)
for i,(t,m) in enumerate(T): x,y=i%n*236,i//n*190; W.paste(m,(x,y+14)); d.text((x+2,y+1),t,fill='red')
W.save(o); print(len(T),W.size)
