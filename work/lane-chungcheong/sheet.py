"""python sheet.py out.jpg folder name… : model pictures two to a row"""
import sys; from PIL import Image,ImageDraw
o,f,*N=sys.argv[1:]; W,H=900,540; S=Image.new('RGB',(2*W,H*((len(N)+1)//2)))
for i,n in enumerate(N): im=Image.open(f'{f}/{n}.jpg').convert('RGB'); im.thumbnail((W,H)); S.paste(im,(i%2*W,i//2*H)); ImageDraw.Draw(S).text((i%2*W+6,i//2*H+4),n,fill='white')
S.save(o,quality=88)
