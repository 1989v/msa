import math,urllib.request,io,sys,land,json,numpy as np,time
from PIL import Image,ImageDraw
out,x0,y0,x1,y1=sys.argv[1],*map(float,sys.argv[2:6]); la,lo=[float(v) for v in sys.argv[6].split(',')]; site=sys.argv[7]; z=int(sys.argv[8]) if len(sys.argv)>8 else 18; n=2**z; ml=111320*math.cos(math.radians(la))
tx=lambda x:(lo+x/ml+180)/360*n; ty=lambda y:(1-math.asinh(math.tan(math.radians(la+y/110574)))/math.pi)/2*n
X0,X1,Y0,Y1=int(tx(x0)),int(tx(x1)),int(ty(y1)),int(ty(y0)); im=Image.new('RGB',((X1-X0+1)*256,(Y1-Y0+1)*256))
for i in range(X0,X1+1):
    for j in range(Y0,Y1+1): im.paste(Image.open(io.BytesIO(urllib.request.urlopen(urllib.request.Request(f'https://services.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{j}/{i}',headers={'User-Agent':'diorama-survey'}),timeout=30).read())).convert('RGB'),((i-X0)*256,(j-Y0)*256)); time.sleep(.15)
k=4 if z<19 else 2; im=im.resize((im.width*k,im.height*k),3); d=ImageDraw.Draw(im); P=lambda x,y:((tx(x)-X0)*256*k,(ty(y)-Y0)*256*k); D=json.load(open(f'../../public/dioramas/tours/{site}.json'))
for b in D['buildings']: d.line([P(*v) for v in land.ring(b['ring'])],fill=(255,60,60),width=2)
s=10 if x1-x0<150 else 20
for v in range(-600,601,s):
    if x0<v<x1: a=P(v,y1); d.line([a,(a[0],a[1]+12)],fill=(255,255,0),width=2); d.text((a[0]+3,a[1]+2),str(v),fill=(255,255,0))
    if y0<v<y1: a=P(x0,v); d.line([a,(a[0]+12,a[1])],fill=(255,255,0),width=2); d.text((a[0]+3,a[1]+2),str(v),fill=(255,255,0))
a,b=P(x0,y1),P(x1,y0); im=im.crop((int(a[0]),int(a[1]),int(b[0]),int(b[1]))); im.thumbnail((1500,1500)); im.save(out); print(im.size)
