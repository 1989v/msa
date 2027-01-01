import sys,os; from PIL import Image,ImageDraw
d,out,a,b=sys.argv[1],sys.argv[2],int(sys.argv[3]),int(sys.argv[4]); F=sorted(f for f in os.listdir(d))[a:b]; w,h,n=300,225,7; I=[]
for f in F:
    try: i=Image.open(d+'/'+f).convert('RGB'); s=i.size; i.thumbnail((w,h)); I.append((f,s,i))
    except Exception as e: pass
c=Image.new('RGB',(w*n,(h+2)*((len(I)+n-1)//n)))
for k,(f,s,i) in enumerate(I): x,y=(k%n)*w,(k//n)*(h+2); c.paste(i,(x,y)); ImageDraw.Draw(c).text((x+4,y+4),f'{f[:-4]} {s[0]}x{s[1]}',fill=(255,255,0),stroke_width=2,stroke_fill=(0,0,0))
c.save(out,quality=85)
