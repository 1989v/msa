"""shoot-free jobs for the solved positions of the photographs: python ph.py 86 123 ..."""
import os,sys,json,numpy as np; sys.path[:0]=['.']; import land; H_=os.environ['S']+'/hb'; from PIL import Image
o=json.load(open('../../public/dioramas/tours/tour-126081.json'))['origin']; hz=land.Relief(o['lat'],o['lon'],450.); Z0=hz.z0; r=json.load(open('regions/haeundae-beach.json')); hz.settle(pins=[tuple(p) for p in r['pins']]); D=json.load(open(H_+'/c/cams.json'))
for n in sys.argv[1:]:
    x,y,z,yaw,f,cx,hy,d=D[n]; W,H=Image.open(f'{H_}/o/L{n}.jpg').size if os.path.exists(f'{H_}/o/L{n}.jpg') else Image.open(f'{H_}/o/{n}.jpg').size
    w=2*max(cx,W-cx); h=2*max(hy,H-hy); a=np.radians(yaw); t=np.array([x+np.cos(a)*d,y+np.sin(a)*d,z]); g=float(hz.at(t[0],t[1]))+Z0; k=1500/W
    print(f"{round(w*k)} {round(h*k)} {2*np.degrees(np.arctan(h/2/f)):.3f} {round((w/2-cx)*k)} {round((h/2-hy)*k)} {round(W*k)} {round(H*k)} p{n}={x:.1f},{y:.1f},{z-g:.2f},{t[0]:.1f},{t[1]:.1f},{t[2]-g:.2f}")
