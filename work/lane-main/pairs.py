"""pairs.py OUT HEIGHT ours[:crop]=photo[:crop] ... : rows of model | photo"""
import sys; from PIL import Image
def op(a):
    f,_,c=a.partition(':'); im=Image.open(f).convert('RGB'); return im.crop(tuple(map(int,c.split(',')))) if c else im
H=int(sys.argv[2]); R=[]
for a in sys.argv[3:]:
    p=[im.resize((int(im.size[0]*H/im.size[1]),H)) for im in map(op,a.split('='))]; w=sum(i.size[0] for i in p)+8; r=Image.new('RGB',(w,H),'white'); x=0
    for i in p: r.paste(i,(x,0)); x+=i.size[0]+8
    R.append(r)
W=max(r.size[0] for r in R); o=Image.new('RGB',(W,(H+8)*len(R)),'white')
for i,r in enumerate(R): o.paste(r,(0,i*(H+8)))
o.save(sys.argv[1],quality=90); print(o.size)
