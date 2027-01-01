"""camera jobs of the photographs in scene axes"""
import numpy as np,os,sys; sys.path.insert(0,os.environ['S']+'/ga'); from ray import C,P
A=np.array([336.1,-270.5]); e=np.array([.6215,.7834]); f=np.array([-.7834,.6215])
for k in C:
    v=C[k]; x,y,z,az,el,ro,F=v; d=np.array([np.cos(el)*np.cos(az),np.cos(el)*np.sin(az),np.sin(el)]); q=np.array([x,y,z]); t=q+d*(900 if k=='p03' else 1200); W=lambda p:(*(A+e*p[0]+f*p[1]),p[2]); w,h=P[k][0]; print(k,round(np.degrees(2*np.arctan(h/2/F)),2),w,h,','.join(f'{c:.1f}' for c in (*W(q),*W(t))))
