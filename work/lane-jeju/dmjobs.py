"""dmjobs.py name...: camera lines for shoot-free; fields of view are horizontal and turned into the vertical one of the frame"""
import sys,math
V=dict(a4=('69.7,52.9,1.9',51,55.9,-1.5,2,14),a3=('69.6,51.6,1.9',63,73.2,4,2,14),a5=('76.5,94.8,2.2',106,51.7,2.3,2,14),c14=('93.2,98.4,1.9',181,71.6,2.9,1,8),c15=('70.1,83.6,1.9',108,71.6,10.8,1,8),c1=('65,62.4,1.9',112.5,71.6,11.4,1,8),e4=('88.5,109.5,1.9',168,62,5.8,1,9),c8=('145.8,70.6,1.7',253,30.1,2.6,1,8),d9=('49.2,49,1.9',214,62,0.8,1,8),d10=('8,9.5,1.55',67,62,0.3,1,8),c10=('139,62,1.5',0,45,8,1,9),d15=('146,79,1.6',None,0,0,1,11))
for n in sys.argv[1:]:
    n,_,o=n.partition('='); k,*q=(o or n).split(':'); e,b,h,up,se,hr=V[k]; se=q[0] if q else se; hr=q[1] if len(q)>1 else hr; x,y,z=map(float,e.split(',')); asp=1500/900
    print(f"{n}=!{e},{x+60*math.sin(math.radians(b)):.1f},{y+60*math.cos(math.radians(b)):.1f},{z+60*math.tan(math.radians(up)):.1f}:{se}:{hr}:{2*math.degrees(math.atan(math.tan(math.radians(h/2))/asp)):.1f}")
