import sys,os
from PIL import Image
S=os.environ['S']; o=sys.argv[1]; H=520; rows=[]
for a in sys.argv[3:]:
    n,p=a.split(':'); f=[x for x in(f'{S}/ref-hs/deep/{p}.jpg',f'{S}/ref-hs/img/{p}.jpg') if os.path.exists(x)][0]
    im=[Image.open(f).convert('RGB'),Image.open(f'{S}/{o}/{n}.jpg').convert('RGB')]; im=[i.resize((int(i.width*H/i.height),H)) for i in im]; r=Image.new('RGB',(sum(i.width for i in im)+6,H)); r.paste(im[0],(0,0)); r.paste(im[1],(im[0].width+6,0)); rows.append(r)
w=max(r.width for r in rows); s=Image.new('RGB',(w,(H+6)*len(rows))); [s.paste(r,(0,i*(H+6))) for i,r in enumerate(rows)]; s.save(sys.argv[2],quality=90)
