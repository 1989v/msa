# ct_air.py <out> <cx> <cy> <half m> <zoom> [grid m] : look-only aerial, with building outlines, ids' last 4 digits and a metre grid
import math,sys,io,json,urllib.request as U,time
from PIL import Image,ImageDraw
o=sys.argv[1]; cx,cy,h=map(float,sys.argv[2:5]); z=int(sys.argv[5]); gd=float(sys.argv[6]) if len(sys.argv)>6 else 50
la0,lo0=37.4757,126.6188; mx=111320*math.cos(math.radians(la0)); my=110990; n=2**z*256
def px(x,y): la,lo=la0+y/my,lo0+x/mx; s=math.sin(math.radians(la)); return (lo+180)/360*n,(.5-math.log((1+s)/(1-s))/(4*math.pi))*n
a,b=px(cx-h,cy+h),px(cx+h,cy-h); x0,y0,x1,y1=int(a[0]//256),int(a[1]//256),int(b[0]//256),int(b[1]//256); im=Image.new('RGB',((x1-x0+1)*256,(y1-y0+1)*256))
for x in range(x0,x1+1):
    for y in range(y0,y1+1):
        for t in range(3):
            try: im.paste(Image.open(io.BytesIO(U.urlopen(U.Request(f'https://services.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}',headers={'User-Agent':'diorama-survey/1.0'}),timeout=40).read())),((x-x0)*256,(y-y0)*256)); break
            except Exception as e: time.sleep(2); t==2 and print(e)
im=im.crop((int(a[0]-x0*256),int(a[1]-y0*256),int(b[0]-x0*256),int(b[1]-y0*256))); k=max(1,1500/im.size[0]); im=im.resize((int(im.size[0]*k),int(im.size[1]*k))); d=ImageDraw.Draw(im)
P=lambda x,y:((px(x,y)[0]-a[0])*k,(px(x,y)[1]-a[1])*k)
if '-n' not in sys.argv:
    for w in json.load(open('ct/osm.json'))['ways']:
        if 'building' in w['t']: q=[P(*p) for p in w['q']]; d.line(q,fill=(255,230,0),width=1); m=[sum(p[i] for p in q)/len(q) for i in(0,1)]; d.text((m[0]-10,m[1]-5),str(w['id'])[-4:],fill=(0,255,255))
g=math.ceil((cx-h)/gd)*gd
while g<cx+h: d.line([P(g,cy-h),P(g,cy+h)],fill=(255,80,80),width=1); d.text((P(g,cy+h)[0]+2,2),f'{g:.0f}',fill=(255,80,80)); g+=gd
g=math.ceil((cy-h)/gd)*gd
while g<cy+h: d.line([P(cx-h,g),P(cx+h,g)],fill=(255,80,80),width=1); d.text((2,P(cx-h,g)[1]+1),f'{g:.0f}',fill=(255,80,80)); g+=gd
im.save(o,quality=88); print(im.size)
