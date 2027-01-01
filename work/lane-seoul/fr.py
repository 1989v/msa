import sys,os; sys.path.insert(0,os.environ['S']); sys.path.insert(0,os.environ['T'])
from regionkit import frame
F=float(sys.argv[1]); C=[float(x) for x in sys.argv[2].split(',')]; f=frame(C,F); o=[]
for j in sys.argv[3:]:
    if '=' not in j or '@' in j or j.endswith('home') : o.append(j); continue
    n,r=j.split('=',1); s,*x=r.split(':'); v=[float(q) for q in s.split(',')]; o.append(f"{n}="+','.join(str(round(q,1)) for q in(*f(v[0],v[1]),v[2],*f(v[3],v[4]),v[5]))+''.join(':'+q for q in x))
print(' '.join(o))
