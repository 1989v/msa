import sys; from PIL import Image
Image.MAX_IMAGE_PIXELS=None; d=sys.argv[1]; p=Image.open('n/p1.jpg'); r=Image.open(d+'/p1.jpg'); W=Image.new('RGB',(2100,1660),'white'); b=(205,110,400,280); W.paste(p.crop(b).resize((1040,907),3),(0,0)); W.paste(r.crop(b).resize((1040,907),3),(1050,0))
o=Image.open('o/26.jpg'); q=Image.open(d+'/p26.jpg'); x=0
for b in((2719+30,1104+130,2719+650,1104+870),(2719+680,1104+60,2719+1133,1104+800)): i=o.crop(b); j=q.crop([v//2 for v in b]).resize(i.size,3); W.paste(i,(x,912)); W.paste(j,(x+i.width+2,912)); x+=2*i.width+6
W.save(d+'/zoom.jpg',quality=92)
