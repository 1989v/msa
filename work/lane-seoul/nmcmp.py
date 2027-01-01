# nmcmp.py <folder of pictures> <out.jpg> name=photo …   photo above, model below, same height
import sys
from PIL import Image
D,o=sys.argv[1:3]; S='~/.cache/msa-diorama/lane-seoul/ref/'; R=[]
for a in sys.argv[3:]:
    n,p=a.split('='); x=Image.open(S+p).convert('RGB'); y=Image.open(f'{D}/{n}.jpg').convert('RGB'); w=1000; x=x.resize((w,int(x.height*w/x.width)),Image.LANCZOS); y=y.resize((int(y.width*x.height/y.height),x.height),Image.LANCZOS); R.append((x,y))
W=2030; O=Image.new('RGB',(W,sum(x.height+10 for x,_ in R)),'#222'); h=0
for x,y in R: O.paste(x,(0,h)); O.paste(y.crop(((y.width-min(y.width,1020))//2,0,(y.width+min(y.width,1020))//2,y.height)),(1010,h)); h+=x.height+10
O.save(o,quality=90); print(O.size)
