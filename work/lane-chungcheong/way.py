"""python way.py <out folder> x0 y0 x1 y1 lat,lon z : earlier satellite pictures of the same ground, one file for each that differs"""
import sys,json,math,io,hashlib,urllib.request,time
from PIL import Image,ImageDraw
out,x0,y0,x1,y1=sys.argv[1],*map(float,sys.argv[2:6]); la,lo=[float(v) for v in sys.argv[6].split(',')]; z=int(sys.argv[7]); n=2**z; ml=111320*math.cos(math.radians(la)); H={'User-Agent':'diorama-survey'}
go=lambda u:urllib.request.urlopen(urllib.request.Request(u,headers=H),timeout=30).read()
tx=lambda x:(lo+x/ml+180)/360*n; ty=lambda y:(1-math.asinh(math.tan(math.radians(la+y/110574)))/math.pi)/2*n
X0,X1,Y0,Y1=int(tx(x0)),int(tx(x1)),int(ty(y1)),int(ty(y0)); C=json.loads(go('https://s3-us-west-2.amazonaws.com/config.maptiles.arcgis.com/waybackconfig.json')); seen={}
for r,v in sorted(C.items(),key=lambda a:a[1]['itemTitle']):
    u=v['itemURL'].replace('{level}',str(z)); t=lambda i,j:go(u.replace('{row}',str(j)).replace('{col}',str(i)))
    try: b=t((X0+X1)//2,(Y0+Y1)//2)
    except Exception as e: continue
    h=hashlib.md5(b).hexdigest(); 
    if h in seen: continue
    seen[h]=r; d=v['itemTitle'].split('Wayback ')[-1].strip(')'); im=Image.new('RGB',((X1-X0+1)*256,(Y1-Y0+1)*256))
    for i in range(X0,X1+1):
        for j in range(Y0,Y1+1):
            try: im.paste(Image.open(io.BytesIO(t(i,j))).convert('RGB'),((i-X0)*256,(j-Y0)*256))
            except Exception as e: pass
    k=3; im=im.resize((im.width*k,im.height*k),3); P=lambda x,y:((tx(x)-X0)*256*k,(ty(y)-Y0)*256*k); D=ImageDraw.Draw(im)
    for q in range(-600,601,20):
        if x0<q<x1: a=P(q,y1); D.line([a,(a[0],a[1]+12)],fill=(255,255,0),width=2); D.text((a[0]+3,a[1]+2),str(q),fill=(255,255,0))
        if y0<q<y1: a=P(x0,q); D.line([a,(a[0]+12,a[1])],fill=(255,255,0),width=2); D.text((a[0]+3,a[1]+2),str(q),fill=(255,255,0))
    a,b=P(x0,y1),P(x1,y0); im=im.crop((int(a[0]),int(a[1]),int(b[0]),int(b[1]))); im.thumbnail((1500,1500)); im.save(f'{out}/{d}.jpg',quality=88); print(d,im.size); time.sleep(.2)
