import sys
from PIL import Image
d,out,W,w=sys.argv[1],sys.argv[2],int(sys.argv[3]),int(sys.argv[4]); L=sys.argv[5:]; M=[]
for f in L: m=Image.open(f if '/' in f else f'{d}/{f}.jpg').convert('RGB'); M.append(m.resize((w,int(m.height*w/m.width)),Image.LANCZOS))
h=max(m.height for m in M)+6; im=Image.new('RGB',(W*(w+6),-(-len(M)//W)*h),'white'); [im.paste(m,(i%W*(w+6),i//W*h)) for i,m in enumerate(M)]; im.save(f'{d}/{out}.jpg',quality=88)
