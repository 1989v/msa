"""shoot-free jobs for the solved photographs: python ph.py 18 21"""
import os,sys,json,numpy as np; sys.path[:0]=['.']; import land
o=json.load(open('../../public/dioramas/tours/tour-126080.json'))['origin']; hz=land.Relief(o['lat'],o['lon'],450.); Z0=hz.z0; r=json.load(open('regions/songjeong.json')); hz.settle(pins=[tuple(p) for p in r['pins']])
C={'18':(-198.9,192.8,56.46,6.86,-12.73,1504.4,1920,1440,200),'21':(360.4,188.9,3.5,151.86,1.,1399.6,1920,1440,200),'22a':(-196.6,190.,55.07,0,0,0,0,0,0)}
for n in sys.argv[1:]:
    x,y,z,yaw,p,f,W,H,d=C[n]; a,b=np.radians(yaw),np.radians(p); t=np.array([x+d*np.cos(a)*np.cos(b),y+d*np.sin(a)*np.cos(b),z+d*np.sin(b)]); g=float(hz.at(t[0],t[1]))+Z0
    print(f"1400 1050 {2*np.degrees(np.arctan(H/2/f)):.3f} p{n}={x:.1f},{y:.1f},{z-g:.2f},{t[0]:.1f},{t[1]:.1f},{t[2]-g:.2f}")
