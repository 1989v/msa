import io,contextlib
with contextlib.redirect_stdout(io.StringIO()): exec(open('pm_pose.py').read())
for hz in (None,700,760,820,880,940): print('hz',hz); p=level(i,(1920,1280),[(17,-64,.5),(17,-70,.5),(17,-60,.5)],hz=hz)
import math
W,H=1920,1280; p=level(i,(W,H),[(17,-70,.5)]); y=-65.3; f=p[4]*(y+43)/(p[1]+43); h=max(p[5],H-p[5]); o=open('pm_jobs.txt').read().split(); o=[x for x in o if not x.startswith('south')]
o.append(f"south={p[0]:.3f},{y},{p[2]:.3f},{p[0]:.3f},{y+20},{p[2]:.3f}:1:10:{math.degrees(2*math.atan(h/f)):.2f}"); open('pm_jobs2.txt','w').write(' '.join(o)); print(o,'frame H for W1500',round(1500*2*h/W),'rows',(h-p[5])/(2*h),(h-p[5]+H)/(2*h))
