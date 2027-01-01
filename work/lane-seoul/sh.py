import sys; from PIL import Image,ImageOps
c,W,o,*f=sys.argv[1:]; c,W=int(c),int(W); h=int(W*.72); S=Image.new('RGB',(W*c,h*((len(f)+c-1)//c)))
for k,x in enumerate(f): i=ImageOps.contain(Image.open(x).convert('RGB'),(W,h)); S.paste(i,((k%c)*W,(k//c)*h))
S.save(o,quality=88)
