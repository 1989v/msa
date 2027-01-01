import sys,os; S=os.environ['S']; sys.path[:0]=['.',S+'/dg']
import look,cv2,numpy as np,clinic as c
D=[]
def add(sc,*v): P,C=look.tris(sc); print(len(P)); D.append(look.shot(P,C,*v))
f,n,_=c.expo_hall(); add(n,38,6,80,(2,14,6)); add(n,175,28,95,(0,25,6)); 
add(c.white_house(34,10,6.6,2.9,3.6)[0],35,18,52,(0,0,3)); add(c.star_plaza()[0],0,40,40,(0,0,0))
add(c.slat_walk([[0,0,0],[20,2,1],[40,0,2],[66,4,5]])[0],20,20,75,(33,0,3)); add(c.lift_bridge((-13,0,0),(13,0,-.8))[0],20,10,48,(3,0,0))
D=[cv2.resize(np.asarray(d),(900,600)) for d in D]; cv2.imwrite(S+'/dg/pv.jpg',np.vstack([np.hstack(D[i:i+2]) for i in range(0,6,2)]))
