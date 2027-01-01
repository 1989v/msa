from PIL import Image,ImageOps; import os
S=os.environ['S']; F=[S+'/ref/hb/c1.jpg',S+'/ref/hbw/z1.jpg',S+'/q/hc4/home.jpg',S+'/q/hc4/up.jpg',S+'/q/hc4/ring.jpg',S+'/q/hc4/base.jpg']
o=Image.new('RGB',(2100,1700))
for i,f in enumerate(F):
    im=Image.open(f).convert('RGB'); w,h=im.size
    if i>1: im=im.crop((int(w*.25),0,int(w*.75),h))
    im=ImageOps.contain(im,(700,850)); o.paste(im,(700*(i%3),850*(i//3)))
o.save('/private/tmp/claude-501/s/530539955265/scratchpad/h4.jpg')
