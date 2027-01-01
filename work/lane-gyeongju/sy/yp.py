import numpy as np; from px import *
Z=37.2; c,s=np.cos(np.radians(16.)),np.sin(np.radians(16.)); L=lambda x,y,z:(158.7+c*x-s*y,416.3+s*x+c*y,Z+z)
P=[L(4.73,0,6.7),L(7.1,4.2,4.9),L(7.1,-4.2,4.9),L(-7.1,4.2,4.9),L(6.35,3.35,.5),L(6.35,-3.35,1.6),(-94,-396,36.5)]; q=np.array([(1047,510),(1030,692),(905,598),(1595,660),(1052,795),(958,680),(1300,305)],float)
best=None
for f in(1100,1400,1800):
    for yaw in(230,250,265):
        x,e=fit(P,q,1900,1267,[170,445,50,np.radians(yaw),.25,f])
        if best is None or e.sum()<best[1].sum(): best=(x,e)
x,e=best; C=cam(x,1900,1267)
b=lambda q,z:np.round(back(C,np.asarray(q,float),z),1).tolist()
if __name__=='__main__':
    print('cam',np.round(x[:3],1),'yaw',round(np.degrees(x[3]),1),'pitch',round(np.degrees(x[4]),1),'f',round(x[5]),'err',np.round(e,1))
    for n,z,Q in(('bigpine foot',37.5,[(370,1005)]),('pine2 foot propped',37.,[(1550,850)]),('small pine N of numaru',36.5,[(1185,925)]),('pine left staked',37.,[(270,885)]),('tree W',36.8,[(1615,765)]),('maple front foot',38.5,[(870,1250),(1410,1010),(50,1240)]),('red maples',36.,[(170,800),(300,680),(160,660)]),('boulders',38.,[(735,1210),(1360,1170),(1440,1220),(1290,1240),(60,1200)]),('boulders2',36.7,[(1125,955),(1310,835),(1050,1050),(1140,1120),(1000,880)]),('water',35.3,[(830,800),(900,820),(870,745),(800,770),(930,760)]),('stones S',35.5,[(850,680),(900,725),(880,690)]),('pines E',36.5,[(330,660),(55,740),(225,520),(85,390),(480,470),(545,520),(605,490),(320,470),(400,420)]),('yard wall',36.8,[(1665,750),(1725,760)]),('bed flowers',37.5,[(550,1090)]),('bare trees S',35.5,[(770,650),(690,580)])): print(n,b(Q,z))
