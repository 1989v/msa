"""gal.py OUT COLS WIDTH files... : labelled contact sheet"""
import sys,os; from PIL import Image,ImageDraw
o,c,w=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); fs=sys.argv[4:]; h=int(w*.67); r=(len(fs)+c-1)//c; O=Image.new('RGB',(c*w,r*h),'white'); d=ImageDraw.Draw(O)
for k,f in enumerate(fs): i=Image.open(f).convert('RGB'); s=i.size; i.thumbnail((w-4,h-4)); O.paste(i,((k%c)*w,(k//c)*h)); d.text(((k%c)*w+6,(k//c)*h+6),f"{os.path.basename(f)} {s[0]}x{s[1]}",fill=(255,0,0))
O.save(o,quality=88)
