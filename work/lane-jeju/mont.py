import sys,os; from PIL import Image,ImageOps,ImageDraw
c=int(sys.argv[1]); o=sys.argv[2]; f=sys.argv[3:]; w=1500//c; h=int(w*.72); r=(len(f)+c-1)//c; S=Image.new('RGB',(w*c,h*r)); D=ImageDraw.Draw(S)
for k,x in enumerate(f):
    i=ImageOps.contain(Image.open(x).convert('RGB'),(w,h)); S.paste(i,((k%c)*w,(k//c)*h)); D.text(((k%c)*w+6,(k//c)*h+4),os.path.basename(x)[:-4],fill=(255,0,0),stroke_width=2,stroke_fill=(255,255,255))
S.save(o,quality=88)
