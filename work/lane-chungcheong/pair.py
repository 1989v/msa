"""python pair.py out.jpg photo=model ... : photo on the left, model on the right, a row each. photo may carry |m to turn a mirrored print over"""
import sys; from PIL import Image,ImageOps,ImageDraw
o,*P=sys.argv[1:]; W,H=900,540; S=Image.new('RGB',(2*W,H*len(P)))
def cell(f):
    f,*k=f.split('|'); i=Image.open(f).convert('RGB'); i=ImageOps.mirror(i) if k else i; return ImageOps.fit(i,(W,H),Image.LANCZOS)
for n,p in enumerate(P):
    for k,f in enumerate(p.split('=')): S.paste(cell(f),(k*W,n*H)); ImageDraw.Draw(S).text((k*W+8,n*H+6),('photo','model')[k],fill='white')
S.save(o,quality=88)
