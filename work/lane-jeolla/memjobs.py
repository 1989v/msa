"""camera jobs of the two solved photographs of the presidents' hall. Heights are written over the pinned ground under the hall"""
import runpy,sys,os,io,contextlib,numpy as np,math
f=os.path.expanduser('~/.cache/msa-diorama/lane-jeolla/mem_fit.py'); b=io.StringIO()
with contextlib.redirect_stdout(b): g=runpy.run_path(f)
v=g['s'].x; n0=len(g['K']); C=np.array([-375.1,-41.15]); a=math.radians(-114.3); n=np.array([math.cos(a),math.sin(a)]); u=np.array([-n[1],n[0]]); out=[]
for name,c in(('m1',v[n0:n0+6]),('m2',v[n0+6:n0+12])):
    x,r,z,yaw,pit,rol=c; d=np.array([math.sin(yaw)*math.cos(pit),math.cos(yaw)*math.cos(pit),math.sin(pit)]); t=(55-r)/d[1]; e=(x,r,z); q=(x+d[0]*t,55.,z+d[2]*t); h=lambda k:k-10+5.35
    P=[C+u*p[0]+n*(60.8-p[1]) for p in(e,q)]; out.append(f"{name}={P[0][0]:.2f},{P[0][1]:.2f},{h(e[2]):.2f},{P[1][0]:.2f},{P[1][1]:.2f},{h(q[2]):.2f}:2")
print(' '.join(out))
