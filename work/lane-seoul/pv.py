"""pv: photos side by side at one height. args: height out file[:x0,y0,x1,y1] ..."""
import sys; from PIL import Image
h=int(sys.argv[1]); im=[]
for a in sys.argv[3:]:
    f,_,c=a.partition(':'); i=Image.open(f).convert('RGB'); i=i.crop(tuple(map(int,c.split(',')))) if c else i; print(f,i.size); im.append(i.resize((round(i.size[0]*h/i.size[1]),h),3))
o=Image.new('RGB',(sum(i.size[0] for i in im)+6*len(im),h),'white'); x=0
for i in im: o.paste(i,(x,0)); x+=i.size[0]+6
o.save(sys.argv[2],quality=92); print(o.size)
