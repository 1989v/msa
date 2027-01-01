# tile.py out cols cellw files...: contact sheet that keeps proportions
import sys; from PIL import Image,ImageDraw
o,c,w=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); I=[]
for f in sys.argv[4:]:
    try: im=Image.open(f).convert('RGB')
    except Exception: continue
    h=int(w*.667); im.thumbnail((w,h)); b=Image.new('RGB',(w,h)); b.paste(im,((w-im.width)//2,(h-im.height)//2)); ImageDraw.Draw(b).text((6,6),f.split('/')[-1],fill=(255,0,0)); I.append(b)
r=(len(I)+c-1)//c; S=Image.new('RGB',(w*c,int(w*.667)*r)); [S.paste(b,(k%c*w,k//c*int(w*.667))) for k,b in enumerate(I)]; S.save(o,quality=88)
