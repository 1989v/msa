import sys; from PIL import Image
out,*q=sys.argv[1:]; I=[Image.open(f).convert('RGB') for f in q]; w=960; I=[i.resize((w,round(i.height*w/i.width)),Image.LANCZOS) for i in I]; n=len(I)//2; H=[max(I[2*k].height,I[2*k+1].height) for k in range(n)]; c=Image.new('RGB',(w*2,sum(H))); y=0
for k in range(n): c.paste(I[2*k],(0,y)); c.paste(I[2*k+1],(w,y)); y+=H[k]
c.save(out,quality=88)
