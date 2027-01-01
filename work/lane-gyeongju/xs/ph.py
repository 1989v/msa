"""prints shoot-free jobs for the solved positions of the photographs; the target lies nearer than the farthest the viewer allows"""
import os,sys,json,numpy as np; sys.path[:0]=['.']; import land
o=json.load(open('../../public/dioramas/tours/tour-2668973.json'))['origin']; hz=land.Relief(o['lat'],o['lon'],450.); Z0=hz.z0; r=json.load(open('regions/haeundae.json')); hz.settle(pins=[tuple(p) for p in r['pins']])
for n,e,yaw,pit,d in(('p1',(-604.7,-377.1,235.1),21.24,-5.06,700),('p26',(-1404+230*.8918,-562+230*.4524,21.),26.9,4.16-.0,1000),('p18',(-917,-249,4.),-5+0,5.73,850)):
    y,p=np.radians([yaw,pit]); F=np.array([np.cos(y)*np.cos(p),np.sin(y)*np.cos(p),np.sin(p)]); t=np.array(e)+F*d; g=float(hz.at(t[0],t[1]))+Z0; print(f"{n}={e[0]},{e[1]},{e[2]-g:.2f},{t[0]:.1f},{t[1]:.1f},{t[2]-g:.2f}")
