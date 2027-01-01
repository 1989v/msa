import sys; from PIL import Image; Image.MAX_IMAGE_PIXELS=None
d=sys.argv[1]; a=Image.open('n/p1.jpg'); b=Image.open(d+'/p1.jpg'); r=Image.open(d+'/p26.jpg'); k=r.width/5664; box=(2719,1104,2719+1133,1104+1443); c=r.crop([int(v*k) for v in box]).resize((600,764),3); e=Image.open('o/26.jpg').crop(box).resize((600,764),3)
W=Image.new('RGB',(2250,764+0),'white'); W=Image.new('RGB',(1024+1024+10,592+10+764),'white'); W.paste(a,(0,0)); W.paste(b.resize((1024,592)),(1034,0)); W.paste(e,(200,602)); W.paste(c,(1234,602)); W.save(d+'/cmp.jpg',quality=92)
