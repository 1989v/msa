import numpy as np,io,contextlib
with contextlib.redirect_stdout(io.StringIO()): exec(open('sh_gnd.py').read())
pa,pb=v[0:6],v[6:12]; A=(pa,1600,1067); J=(pj,1800,1200)
for n,q,a_ in(('strip L',(470,1020),(1090,650)),('strip R',(1270,1000),(1255,660)),('ramp top L',(488,753),(1040,438)),('ramp top R',(1040,754),(1395,447)),('hedge1 wall corner',(212,790),(1000,522))): print(n,*meet([ray(pa,*q,1600,1067),ray(pj,330+a_[0]/2,740+a_[1]/2,1800,1200)]))
