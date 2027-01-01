import io,contextlib,numpy as np
with contextlib.redirect_stdout(io.StringIO()): exec(open('sh_ba.py').read().split('best=None')[0])
S1=np.load('sh_ba.npy')[12:18]; S2=np.load('sh_ba2.npy')[12:18]
PP=[((783.5,881),(783.5,904)),((829,857),(829,877)),((466,1002),(466,1028)),((410,1034),(410,1068)),((419,1082),(419,1117))]
for n,p in(('one',S1),('two',S2)):
    o=[]
    for (x0_,y0),(x1,y1) in PP:
        for z in(-.6,-2.2):
            a,d1=ray(p,x1,y1,1800,1200); F=a+d1*((z-a[2])/d1[2]); b_,d2=ray(p,x0_,y0,1800,1200); h=np.hypot(*(F-a)[:2])/np.hypot(*d2[:2]); o.append((z,F[:2].round(1).tolist(),round(float(a[2]+d2[2]*h-z),2)))
    print(n,o)
