import sys,os
from PIL import Image
S=os.environ['S']; out,d=sys.argv[1:3]; f=sys.argv[3:]; o=Image.new('RGB',(2200,660*((len(f)+1)//2)))
for i,n in enumerate(f): o.paste(Image.open(f'{S}/{d}/{n}.jpg').resize((1100,660)),((i%2)*1100,(i//2)*660))
o.save(out,quality=90)
