import sys,os,json,numpy as np; from PIL import Image,ImageDraw
X=os.environ['S']+'/xs/'; e=np.array([-604.7,-377.1,235.1]); yaw,pit=np.radians(21.24),np.radians(-5.06); W,H=1024,592; f=H/2/np.tan(np.radians(46.54/2))
F=np.array([np.cos(yaw)*np.cos(pit),np.sin(yaw)*np.cos(pit),np.sin(pit)]); R=np.cross(F,[0,0,1]); R/=np.linalg.norm(R); V=np.cross(R,F)
def pr(Q): q=np.atleast_2d(np.asarray(Q,float))-e; d=q@F; return np.c_[W/2+f*(q@R)/d,H/2-f*(q@V)/d]
z0=float(sys.argv[1]); x0,y0,x1,y1,k=map(float,sys.argv[2:7]); im=Image.open(X+(sys.argv[8] if len(sys.argv)>8 else 'n/p1.jpg')).crop((x0,y0,x1,y1)).resize((int((x1-x0)*k),int((y1-y0)*k)),3); d=ImageDraw.Draw(im); m=lambda Q:[tuple((p-[x0,y0])*k) for p in pr(Q)]
st=25
for a in range(-500,500,st):
    for o in(0,1):
        L=[(a,b,z0) if o==0 else (b,a,z0) for b in range(-500,300,10)]; P=m(L); d.line(P,fill=(255,60,60) if a%100==0 else (255,210,60),width=1)
for a in range(-300,400,50):
    for b in range(-450,100,50): p=m([(a,b,z0)])[0]; 0<p[0]<im.width and 0<p[1]<im.height and d.text(p,f'{a},{b}',fill=(255,255,255))
SS=json.load(open('../../public/dioramas/tours/tour-2668973.json')); ex=json.load(open(os.environ['DIORAMA_OSMX']+'/tour-2668973.json'))
for l in ex['lines']:
    if l['kind'] in('coastline','breakwater','groyne','pier','quay'): d.line(m([(*p,z0) for p in l['line']]),fill=(60,255,255),width=2)
for b in SS['areas']+ex['areas']:
    if b['kind']=='beach': q=np.array(b['ring']).reshape(-1,2); d.line(m([(*p,z0) for p in q]),fill=(255,60,255),width=1)
im.save(X+sys.argv[7],quality=92)
