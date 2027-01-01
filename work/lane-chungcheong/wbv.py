"""wbv.py <folder> x0 y0 x1 y1 lat,lon site z : every different picture that past satellite releases hold for a place, for looking at only"""
import sys,json,math,urllib.request,io,os,hashlib,time; from PIL import Image,ImageDraw
out=sys.argv[1]; x0,y0,x1,y1=map(float,sys.argv[2:6]); la,lo=map(float,sys.argv[6].split(',')); z=int(sys.argv[8]); os.makedirs(out,exist_ok=True); n=2**z; ml=111320*math.cos(math.radians(la)); H={'User-Agent':'diorama-survey'}
tx=lambda x:(lo+x/ml+180)/360*n; ty=lambda y:(1-math.asinh(math.tan(math.radians(la+y/110574)))/math.pi)/2*n
C=json.loads(urllib.request.urlopen('https://s3-us-west-2.amazonaws.com/config.maptiles.arcgis.com/waybackconfig.json').read()); R=sorted(((v['itemTitle'][-11:-1],k) for k,v in C.items()))
def tile(r,i,j):
    for _ in range(3):
        try: return urllib.request.urlopen(urllib.request.Request(f'https://wayback.maptiles.arcgis.com/arcgis/rest/services/World_Imagery/WMTS/1.0.0/default028mm/MapServer/tile/{r}/{z}/{j}/{i}',headers=H),timeout=30).read()
        except Exception as e: time.sleep(1)
ci,cj=int(tx((x0+x1)/2)),int(ty((y0+y1)/2)); seen={}
for d,r in R[::3]+[R[-1]]:
    b=tile(r,ci,cj); time.sleep(.1)
    if b and len(b)>3000: seen.setdefault(hashlib.md5(b).hexdigest(),(d,r))
print(seen.values())
X0,X1,Y0,Y1=int(tx(x0)),int(tx(x1)),int(ty(y1)),int(ty(y0))
for d,r in seen.values():
    im=Image.new('RGB',((X1-X0+1)*256,(Y1-Y0+1)*256))
    for i in range(X0,X1+1):
        for j in range(Y0,Y1+1):
            b=tile(r,i,j); time.sleep(.05)
            if b:
                try: im.paste(Image.open(io.BytesIO(b)).convert('RGB'),((i-X0)*256,(j-Y0)*256))
                except Exception: pass
    P=lambda x,y:((tx(x)-X0)*256,(ty(y)-Y0)*256); a,b=P(x0,y1),P(x1,y0); im=im.crop((int(a[0]),int(a[1]),int(b[0]),int(b[1]))); im.save(f'{out}/{d}.jpg',quality=93); print(d,im.size)
