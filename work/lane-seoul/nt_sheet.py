from PIL import Image
import sys
S='~/.cache/msa-diorama/lane-seoul/'; ks=sys.argv[2:]; w=1200; h=int(w*930/1400); o=Image.new('RGB',(2*w,(len(ks)+1)//2*h))
for i,k in enumerate(ks): o.paste(Image.open(S+f'after/nst/b/{k}.jpg').convert('RGB').resize((w,h),Image.LANCZOS),(i%2*w,i//2*h))
o.save(S+'after/nst/b/'+sys.argv[1],quality=88)
a=Image.open(S+'ref/ntb/D052.jpg').convert('RGB'); b=Image.open(S+'after/nst/c/d52.jpg').convert('RGB'); o=Image.new('RGB',(a.width+b.width,1024)); o.paste(a,(0,0)); o.paste(b,(a.width,0)); o.save(S+'after/nst/h4.jpg')
