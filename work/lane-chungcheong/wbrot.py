"""wbrot.py <release> <out> cx cy w h k : a satellite release turned so that Seongsui-ro runs straight down the page, with footprints, for looking at only. u to the right (east-south-east), v down (south-south-west), from Daelim's reference point (10,-170)"""
import sys,json,math,urllib.request,io,os,time; from PIL import Image,ImageDraw
rel,out=sys.argv[1:3]; cu,cv,w,h,k=map(float,sys.argv[3:8]); la,lo=37.5431984051,127.0565978295; z=19; n=2**z; ml=111320*math.cos(math.radians(la)); C=os.environ['S']+'/ref/ss/tiles'; os.makedirs(C,exist_ok=True)
tx=lambda x:(lo+x/ml+180)/360*n*256; ty=lambda y:(1-math.asinh(math.tan(math.radians(la+y/110574)))/math.pi)/2*n*256
a=math.radians(18.4); ux,uy,vx,vy=math.cos(a),-math.sin(a),-math.sin(a),-math.cos(a); XY=lambda u,v:(10+ux*u+vx*v,-170+uy*u+vy*v)
q=[XY(cu+i*w/2,cv+j*h/2) for i in(-1,1) for j in(-1,1)]; X0,X1=int(min(tx(p[0]) for p in q)//256),int(max(tx(p[0]) for p in q)//256); Y0,Y1=int(min(ty(p[1]) for p in q)//256),int(max(ty(p[1]) for p in q)//256)
im=Image.new('RGB',((X1-X0+1)*256,(Y1-Y0+1)*256))
for i in range(X0,X1+1):
    for j in range(Y0,Y1+1):
        f=f'{C}/{rel}_{i}_{j}.jpg'
        if not os.path.exists(f):
            for _ in range(3):
                try: open(f,'wb').write(urllib.request.urlopen(urllib.request.Request(f'https://wayback.maptiles.arcgis.com/arcgis/rest/services/World_Imagery/WMTS/1.0.0/default028mm/MapServer/tile/{rel}/{z}/{j}/{i}',headers={'User-Agent':'diorama-survey'}),timeout=30).read()); break
                except Exception: time.sleep(1)
            time.sleep(.06)
        try: im.paste(Image.open(f).convert('RGB'),((i-X0)*256,(j-Y0)*256))
        except Exception: pass
pp=lambda u,v:(lambda p:(tx(p[0])-X0*256,ty(p[1])-Y0*256))(XY(u,v)); W,H=int(w*k),int(h*k); o=pp(cu-w/2,cv-h/2); pu=pp(cu-w/2+1,cv-h/2); pv=pp(cu-w/2,cv-h/2+1)
im=im.transform((W,H),Image.AFFINE,((pu[0]-o[0])/k,(pv[0]-o[0])/k,o[0],(pu[1]-o[1])/k,(pv[1]-o[1])/k,o[1]),Image.BICUBIC); d=ImageDraw.Draw(im)
if len(sys.argv)>8:
    for b in json.load(open('~/IdeaProjects/msa-diorama-chungcheong/portal-fe/public/dioramas/tours/tour-2930901.json'))['buildings']:
        r=b['ring']; P=[(x-10,-y+170) for x,y in zip(r[0::2],r[1::2])]; P=[((ux*x+uy*y-cu+w/2)*k,(vx*x+vy*y-cv+h/2)*k) for x,y in P]
        if any(0<x<W and 0<y<H for x,y in P): d.line(P+P[:1],fill=(255,70,70)); d.text((sum(p[0] for p in P)/len(P)-12,sum(p[1] for p in P)/len(P)-5),b['osm'][-4:]+(f" {b['height']:.0f}" if b.get('height') else ''),fill=(255,255,0),stroke_width=1,stroke_fill=(0,0,0))
t=10 if k>5 else 20
for s in range(-400,401,t):
    x,y=(s-cu+w/2)*k,(s-cv+h/2)*k
    if 0<x<W: d.line([(x,0),(x,8)],fill=(0,255,255)); d.text((x+2,8),str(s),fill=(0,255,255),stroke_width=1,stroke_fill=(0,0,0))
    if 0<y<H: d.line([(0,y),(8,y)],fill=(0,255,255)); d.text((10,y-5),str(s),fill=(0,255,255),stroke_width=1,stroke_fill=(0,0,0))
im.save(out,quality=92); print(im.size)
