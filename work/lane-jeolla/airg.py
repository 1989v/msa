# air.py <out.jpg> <site> <lat0> <lon0> <e0> <n0> <cx> <cy> <half m> <zoom> <osm> : look-only aerial view with the map outlines drawn on it
import math,sys,io,json,urllib.request as U,time
from PIL import Image,ImageDraw
o,site=sys.argv[1:3]; la0,lo0,ex,ny,cx,cy,h=map(float,sys.argv[3:10]); z=int(sys.argv[10]); w=sys.argv[11]
mx=111320*math.cos(math.radians(la0)); my=110990; n=2**z*256
def px(x,y): la,lo=la0+(y-ny)/my,lo0+(x-ex)/mx; s=math.sin(math.radians(la)); return (lo+180)/360*n,(.5-math.log((1+s)/(1-s))/(4*math.pi))*n
a,b=px(cx-h,cy+h),px(cx+h,cy-h); x0,y0,x1,y1=int(a[0]//256),int(a[1]//256),int(b[0]//256),int(b[1]//256); im=Image.new('RGB',((x1-x0+1)*256,(y1-y0+1)*256))
for x in range(x0,x1+1):
    for y in range(y0,y1+1):
        for t in range(3):
            try: im.paste(Image.open(io.BytesIO(U.urlopen(U.Request(f'https://services.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}',headers={'User-Agent':'diorama-survey/1.0'}),timeout=40).read())),((x-x0)*256,(y-y0)*256)); break
            except Exception as e: time.sleep(2); t==2 and print(e)
k=1300/(b[0]-a[0]); im=im.crop((a[0]-x0*256,a[1]-y0*256,b[0]-x0*256,b[1]-y0*256)).resize((1300,int(1300*(b[1]-a[1])/(b[0]-a[0])))); im.save(o.replace('.jpg','_p.jpg')); g=ImageDraw.Draw(im)
d=json.load(open(f'~/IdeaProjects/msa-diorama-jeolla/portal-fe/public/dioramas/tours/{site}.json'))
for q in d['buildings']:
    r=q['ring']; P=[(lambda p:((p[0]-a[0])*k,(p[1]-a[1])*k))(px(r[i],-r[i+1])) for i in range(0,len(r),2)]
    if any(0<p[0]<1300 and 0<p[1]<1300 for p in P): g.line(P+[P[0]],fill=(255,60,0) if q['osm']==w else (0,220,255),width=2)
for q in d['paths']:
    r=q.get('line') or q.get('points'); P=[(lambda p:((p[0]-a[0])*k,(p[1]-a[1])*k))(px(r[i],-r[i+1])) for i in range(0,len(r),2)]
    g.line(P,fill=(255,220,0),width=1)
step=20
for gx in range(int((cx-h)//step)*step,int(cx+h)+1,step):
    p=px(gx,cy); g.line([((p[0]-a[0])*k,0),((p[0]-a[0])*k,1300)],fill=(255,255,255) if gx%100==0 else (120,120,120),width=1); g.text(((p[0]-a[0])*k+2,2),str(gx),fill=(255,255,255))
for gy in range(int((cy-h)//step)*step,int(cy+h)+1,step):
    p=px(cx,gy); g.line([(0,(p[1]-a[1])*k),(1300,(p[1]-a[1])*k)],fill=(255,255,255) if gy%100==0 else (120,120,120),width=1); g.text((2,(p[1]-a[1])*k+2),str(gy),fill=(255,255,255))
im.save(o)
