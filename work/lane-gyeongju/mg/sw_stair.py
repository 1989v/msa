import numpy as np,sys,os
sys.argv=['x','15.5']; S=os.path.expanduser('~/.cache/msa-diorama/lane-gyeongju')
src=open(S+'/mg/sw_fit.py').read().split('K=np.array')[0]; exec(src)
L=np.array([(648,664),(655,640),(664,612),(677,590),(688,570),(700,552),(720,530),(740,512),(760,496),(780,484),(790,478)],float); R=np.array([(688,660),(690,640),(698,612),(706,596),(716,578),(726,560),(746,540),(766,522),(786,506),(812,489)],float)
A=np.array([1.7,9.6]); B=np.array([19.,14.2]); d=(B-A)/np.linalg.norm(B-A); n=np.array([-d[1],d[0]])
for side,E in((-1,L),(1,R)):
  for w0,w1 in((1.3,.8),):
    for s in np.linspace(0,17.9,10):
        w=w0+(w1-w0)*s/17.9; P=A+d*s+n*w*side; g=N+P*[q,-q]; u=[proj(p,g[None],np.array([z]))[:2] for z in(0.,10.)]; u0,v0,u1,v1=float(u[0][0][0]),float(u[0][1][0]),float(u[1][0][0]),float(u[1][1][0]); v=np.interp(u0,E[:,0],E[:,1]); print('LR'[side>0],round(s,1),P.round(1),'u%.0f'%u0,'v%.0f'%v,'z %.1f'%((v-v0)/(v1-v0)*10) if E[0,0]<=u0<=E[-1,0] else 'off')
