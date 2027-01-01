import sys; sys.path.insert(0,'.'); import numpy as np, hanok as H
def run(W0,E,**k):
    z=0
    for i,((w,n,ov),e) in enumerate(zip(W0,E)):
        h=H.Hall(w,w,n,n,roof='moim',col=2.,base=0,over=ov,podium=False,**k); t=H.tiers(h)[0]; c=2.+(e-(t.ye+z)); h.col=c; t=H.tiers(h)[0]
        A,B=H.dims(t,0)[2:]; nx=(W0[i+1][0]/2+.3) if i<4 else 0; s=float(H.surf(t,A,B,0,nx))-.12; print(i,'z',round(z,2),'col',round(c,2),'zp',round(t.zp+z,2),'zb',round(t.zb+z,2),'ye',round(t.ye+z,2),'eave',2*B,'next',round(z+s,2)); z+=s
W=((11.9,5,2.15),(9.8,5,2.4),(7.35,3,2.2),(5.25,3,2.2),(3.3,1,2.35))
E=(3.9,6.9,9.9,12.8,15.8)
for k in(dict(steps=1,squat=.75,pitch=.27,drop=.3),dict(steps=2,squat=.62,pitch=.25,drop=.3)): print(k); run(W,E,**k)
