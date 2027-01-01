"""crop.py out photo x0 y0 x1 y1 scale: the same piece of photograph and picture side by side (1500 px wide frame)"""
import sys,os; from PIL import Image; H=os.environ['S']+'/hb/'
o,n,x0,y0,x1,y1,k=sys.argv[1:]; x0,y0,x1,y1=[float(v) for v in(x0,y0,x1,y1)]; k=float(k); q=H+f'o/L{n}.jpg'; f=Image.open(q if os.path.exists(q) else H+f'o/{n}.jpg').convert('RGB'); s=f.width/1500
a=f.crop([int(v*s) for v in(x0,y0,x1,y1)]); W,h=int((x1-x0)*k),int((y1-y0)*k); a=a.resize((W,h),3); r=Image.open(f'{H}{o}/cp{n}.jpg'); off=(r.height-8)//2+8; b=r.crop([int(v) for v in(x0,y0+off,x1,y1+off)]).resize((W,h),3); v=W>h*1.3
C=Image.new('RGB',(W,2*h+8) if v else(2*W+8,h),'white'); C.paste(a,(0,0)); C.paste(b,(0,h+8) if v else(W+8,0)); C.save(H+f'{o}/z.jpg',quality=92); print(C.size)
