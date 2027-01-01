"""stack images to one sheet: OUT WIDTH files..."""
import sys; from PIL import Image
w=int(sys.argv[2]); a=[Image.open(f).convert('RGB') for f in sys.argv[3:]]; a=[i.resize((w,int(i.size[1]*w/i.size[0]))) for i in a]; o=Image.new('RGB',(w,sum(i.size[1] for i in a))); y=0
for i in a: o.paste(i,(0,y)); y+=i.size[1]
o.save(sys.argv[1],quality=90)
