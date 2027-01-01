"""sat.py lat lon half_m out.jpg F : look at an aerial map screen, north up, with a metre grid in the turned frame (for viewing only)"""
import sys,math,io,urllib.request,time
from PIL import Image,ImageDraw
import numpy as np; sys.path.insert(0,__import__('os').environ['T']); from regionkit import frame
la,lo,h=map(float,sys.argv[1:4]); out=sys.argv[4]; F=float(sys.argv[5]) if len(sys.argv)>5 else -90; z=int(sys.argv[6]) if len(sys.argv)>6 else 19; n=2**z
X=(lo+180)/360*n; Y=(1-math.asinh(math.tan(math.radians(la)))/math.pi)/2*n; mpt=40075016.686*math.cos(math.radians(la))/n; r=h/mpt
x0,x1,y0,y1=int(X-r),int(X+r),int(Y-r),int(Y+r); I=Image.new('RGB',((x1-x0+1)*256,(y1-y0+1)*256))
for x in range(x0,x1+1):
    for y in range(y0,y1+1):
        q=urllib.request.Request(f'https://services.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}',headers={'User-Agent':'diorama-survey'})
        try: I.paste(Image.open(io.BytesIO(urllib.request.urlopen(q,timeout=20).read())),((x-x0)*256,(y-y0)*256))
        except Exception as e: print(x,y,e)
        time.sleep(.15)
k=256/mpt; cx,cy=(X-x0)*256,(Y-y0)*256; c=I.crop((int(cx-h*k),int(cy-h*k),int(cx+h*k),int(cy+h*k))); s=max(1,1500/c.size[0]); c=c.resize((int(c.size[0]*s),)*2,3); d=ImageDraw.Draw(c); f=frame([0,0],F); w=c.size[0]; g=lambda p:((p[0]+h)/(2*h)*w,(h-p[1])/(2*h)*w); st=20 if h>60 else 10
for a in range(-400,401,st):
    d.line([g(f(a,-400)),g(f(a,400))],fill=(255,255,0) if a==0 else (90,200,255),width=1); d.line([g(f(-400,a)),g(f(400,a))],fill=(255,255,0) if a==0 else (90,200,255),width=1)
    for q,t in((g(f(a,0)),f'a{a}'),(g(f(0,a)),f'b{a}')):
        if 0<q[0]<w-30 and 0<q[1]<w-12: d.text((q[0]+2,q[1]+1),t,fill=(255,60,60))
c.save(out,quality=88); print(c.size)
