import sys,os; from PIL import Image
out,*q=sys.argv[1:]; I=[Image.open(f).convert('RGB') for f in q]; w=1500; I=[i.resize((w,round(i.height*w/i.width))) for i in I]; c=Image.new('RGB',(w,sum(i.height for i in I))); y=0
for i in I: c.paste(i,(0,y)); y+=i.height
c.save(out,quality=88)
