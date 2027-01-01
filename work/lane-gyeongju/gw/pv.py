import sys,os; S=os.environ['S']; sys.path[:0]=['.',S+'/dg']
import look,cv2,numpy as np,moor as c
D=[]
def add(sc,*v,far=0): P,C=look.tris(sc[0] if far or sc[1] is None else sc[1]); print(len(P),end=' '); D.append(look.shot(P,C,*v))
W=sys.argv[1:]
if 'rest' in W: t=c.alpinerest(); add(t,-14,6,24,(0,0,3)); add(t,18,8,22,(1,0,2.6)); add(t,165,14,26,(0,0,2.5)); add(t,120,10,26,(1,0,2)); add(t,-14,6,24,(0,0,3),far=1); add(t,-4,5,11,(-1.5,-5,2.5))
if 'deck' in W: t=c.restdeck(); add(t,-10,14,28,(4,-3,0)); add(t,60,16,28,(6,-2,0))
if 'tab' in W: add(c.round_tables([[0,0,0,0]]),20,18,6,(0,0,.4)); add(c.benches([[0,0,0,0]]),20,14,6,(0,0,.3))
if 'plaza' in W: t=c.plaza([(-4.5,-12),(4.5,-12),(4.5,12),(-4.5,12)],(0,0,.02),0.,[[(4.5,-12),(4.5,12)],[(-4.5,12),(-4.5,-12)]],[[4.4,12,-4.4,12,4,.4,.16]]); add(t,20,14,26,(0,0,0)); add(t,160,12,22,(0,4,0))
if 'walk' in W: t=c.boardwalk([[(0,0),(8,0),(12,6),(20,8)]]); add(t,-20,16,18,(8,3,0)); add(t,160,16,18,(8,3,0))
if 'sleep' in W:
    import numpy as np; G=[-20.,-20.,5.,[[.35*(-20+5*j)+.03*i for j in range(10)] for i in range(10)]]; t=c.sleepers([[(0,-10),(2,-4),(-1,2),(3,8)]],G); add(t,20,20,20,(0,0,0)); add(t,200,20,20,(0,0,0))
if 'cairn' in W: t=c.stonecairn(); add(t,10,4,13,(0,0,3)); add(t,60,20,13,(0,0,3)); add(t,4,4,5,(0.3,-3,1.)); add(t,10,4,13,(0,0,3),far=1)
if 'rock' in W: t=c.pillars([[0,0,0,9,5,6,0],[8,1,0,5,4,4,20]]); add(t,10,6,22,(3,0,2)); add(t,60,20,22,(3,0,2))
if 'sign' in W: t=c.noticeboards([[0,0,0,-90,2.6,1.7,0],[4,0,0,-90,1.8,1.2,1],[7,0,0,-90,1.,.7,2]]); add(t,10,4,11,(3,0,1.4)); add(c.windarch(),10,4,8,(0,0,1.3))
if 'shel' in W: t=c.shelter(); add(t,35,6,28,(0,0,3)); add(t,-30,10,28,(0,0,3)); add(t,150,10,28,(0,0,3))
D=[cv2.resize(np.asarray(d),(900,640)) for d in D]; D+= [np.zeros_like(D[0])]*(len(D)%2); cv2.imwrite(S+'/gw/pv.jpg',np.vstack([np.hstack(D[i:i+2]) for i in range(0,len(D),2)]))
