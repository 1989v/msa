"""where the trees and stones of the house photograph stand on the ground of the model: viewing only"""
import sys,os,json; sys.path[:0]=['.',os.path.dirname(os.path.abspath(__file__))]
import land,numpy as np; from yo import *
hz=land.Relief(36.0954,128.6872,600.,hill=True); hz.settle(pins=json.load(open('regions/sayuwon.json'))['pins'])
h,t=tier(W_=13.2,drop=1.1,pitch=.7,gab=-.1,over=1.6); p,c,e=solve(lines(h,t)); C=cam(p[:6],1900,1267)
def hit(q):
    o,F,R,U,f,W_,H_=C; d=F+((q[0]-950)*R-(q[1]-633.5)*U)/f
    for k in np.arange(3,160,.1):
        P=o+d*k
        if P[2]<hz.at(P[0],P[1]): return [round(float(v),1) for v in P],round(k*float(np.linalg.norm(d)),1)
if __name__=='__main__':
    print('eye',np.round(p[:3],2),'ground',round(float(hz.at(*p[:2])),1))
    for n,Q in(('bigpine foot',[(370,1005)]),('pine2',[(1550,850)]),('small N',[(1185,925)]),('left staked',[(270,885)]),('tree W',[(1615,765)]),('maples',[(870,1250),(1410,1010),(50,1240)]),('red',[(170,800),(300,680),(160,660)]),('boulders',[(735,1210),(1360,1170),(1440,1220),(1290,1240),(60,1200),(1125,955),(1310,835),(1050,1050),(1140,1120),(1000,880),(1470,800)]),('water',[(830,800),(900,820),(870,745),(800,770),(930,760)]),('stones S',[(850,680),(900,725),(880,690)]),('pines E',[(330,660),(55,740),(225,520),(85,390),(480,470),(545,520),(605,490),(320,470),(400,420)]),('flowers',[(550,1090)]),('bare S',[(770,650),(690,580),(750,480),(860,490)]),('grass',[(950,800)]),('right pines',[(1750,1000),(1850,800),(1800,1150)])): print(n,[hit(q) for q in Q])
