from m6 import *
T=lambda u,v:(2450+u/.9,2280+v/.9); H=lambda u,v:(2450+u/1.2,180+v/1.2); iH=lambda p:((p[0]-2450)*1.2,(p[1]-180)*1.2)
P3=lambda p:iH(proj(CAM['d3'],np.array([p],float),WH['d3'])[0])
ring=dict(S=(817,180),SE0=(850,262),SE=(940,290),E1=(1200,372),E2=(1500,465),NE=(1640,500),NE2=(1735,495),N=(1770,425),N2=(1740,365))
if __name__=='__main__':
    for z in(110,118,126,134):
        print(z,{k:(lv('t1',T(*p),z)[:2].round(1).tolist(),tuple(round(float(t)) for t in P3(lv('t1',T(*p),z)))) for k,p in ring.items()})
