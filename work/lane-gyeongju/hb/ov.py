"""ov.py photo x0 y0 x1 y1 scale maxdist minheight: mapped outlines over a photograph with a level view (1920 px wide)"""
import sys,os,json,numpy as np; sys.path[:0]=['.',os.environ['S']+'/hb']; import cam; from PIL import Image,ImageDraw,ImageFont
n=sys.argv[1]; x0,y0,x1,y1=map(int,sys.argv[2:6]); k,md,mh=map(float,sys.argv[6:9]); X,Y,Z,yaw,f,cx,hy,_=json.load(open(os.environ['S']+'/hb/c/cams.json'))[n]; im=Image.open(os.environ['S']+f'/hb/o/L{n}.jpg').convert('RGB').crop((x0,y0,x1,y1)); im=im.resize((int(im.width*k),int(im.height*k)),3); d=ImageDraw.Draw(im); ft=ImageFont.truetype('/System/Library/Fonts/Helvetica.ttc',15); a=np.radians(yaw); F=np.array([np.cos(a),np.sin(a)]); Rr=np.array([np.sin(a),-np.cos(a)]); col=['red','yellow','cyan','lime','magenta','white','orange']; L=[]
for i,(q,h) in cam.load().items():
    q=np.array(q,float)-[X,Y]; dp=q@F
    if dp.min()<20 or dp.min()>md or h<mh: continue
    u=cx+f*(q@Rr)/dp; b=max(cam.ground(np.array(q.mean(0))+[X,Y]),3.7); v=hy-f*(b+h-Z)/dp; L.append((dp.min(),i,u.min(),u.max(),v.min(),h))
for m,(dd,i,a,b,v,h) in enumerate(sorted(L)[::-1]):
    if b<x0 or a>x1: continue
    c=col[m%7]; p=[(a-x0)*k,(v-y0)*k,(b-x0)*k,(hy-y0)*k]; d.rectangle(p,outline=c); d.text((p[0]+2,p[1]-15),f'{i[-6:]} {h:.0f} {dd:.0f}',fill=c,font=ft)
im.save(os.environ['S']+'/hb/c/ov.jpg',quality=90); print(im.size)
