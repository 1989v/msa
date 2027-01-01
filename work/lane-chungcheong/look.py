"""look.py out.jpg cols w h files... : contact sheet"""
import sys; from PIL import Image
o,c,w,h,*f=sys.argv[1:]; c,w,h=int(c),int(w),int(h); S=Image.new('RGB',(w*c,h*((len(f)+c-1)//c)))
for k,x in enumerate(f):
    try: i=Image.open(x).convert('RGB')
    except Exception as e: print(x,e); continue
    s=min(w/i.width,h/i.height); i=i.resize((int(i.width*s),int(i.height*s)),Image.LANCZOS); S.paste(i,((k%c)*w,(k//c)*h))
S.save(o,quality=88)
