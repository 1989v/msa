import sys,os
from PIL import Image
S=os.environ['S']; d=sys.argv[1]; f=sys.argv[2:]; o=Image.new('RGB',(2200,660*((len(f)+1)//2)))
for i,n in enumerate(f): o.paste(Image.open(f'{S}/{d}/{n}.jpg').resize((1100,660)),((i%2)*1100,(i//2)*660))
o.save(S+'/ck.jpg',quality=90)
