import sys,os; S=os.environ['S']; sys.path[:0]=['.',S+'/dg']
import look,cv2,numpy as np,cape as c
D=[]
def add(sc,*v): P,C=look.tris(sc[0]); print(len(P),end=' '); D.append(look.shot(P,C,*v))
W=sys.argv[1:]
if 'light' in W: t=c.capelight(); add(t,-8,4,30,(0,0,9)); add(t,20,12,11,(0,0,14.5)); add(t,30,-25,14,(0,0,13)); add(t,20,10,11,(0,-2,2))
if 'post' in W: t=c.postbox(); add(t,-28,4,11,(0,0,2.6)); add(t,150,10,11,(0,0,2.6))
if 'arch' in W: add(c.ringarch(),10,2,9,(0,0,1.3)); add(c.deckstairs(),30,10,22,(0,-6,-2))
if 'hall' in W: t=c.lighthall(); add(t,-15,6,36,(-6,0,4)); add(t,60,8,30,(0,0,4))
if 'lens' in W: t=c.lensroom(); add(t,-20,4,16,(0,0,3.4)); add(t,150,14,16,(0,0,3))
if 'mast' in W: add(c.radartower(),20,4,28,(0,0,8)); add(c.ringmast(),20,-10,20,(0,0,17))
if 'drum' in W: add(c.drumhall(),20,8,36,(0,0,5))
if 'stele' in W: add(c.dragonstele(),-30,5,12,(0,0,2.5)); add(c.dragonstele(),0,8,4.5,(0,0,4.2)); add(c.stonemound(),10,14,16,(0,0,.4)); add(c.hoops([[0,0,0,0],[4,0,0,0]]),10,10,10,(2,0,0))
if 'stone' in W: add(c.capestone(),-10,6,9,(0,0,1.2)); add(c.crags([[0,0,0,3.6,2.8,3.3,20],[3,1,0,2.4,2.,2.,80]]),10,8,12,(1,0,1.2))
if 'pine' in W: add(c.windpines([[0,0,0,0,6.],[7,0,0,40,6.5]]),10,4,20,(3,0,3))
if 'mill' in W: t=c.whitemill(); add(t,-25,4,24,(0,0,5)); add(t,60,12,24,(0,0,5))
if 'walk' in W: add(c.flagpaving([[(0,0),(12,0),(12,8),(0,8)]]),0,30,18,(6,4,0)); add(c.ropefence([[(0,0),(8,0),(12,4)]]),0,10,14,(6,2,0)); add(c.barsfence([[(0,0),(8,0),(12,4)]]),0,10,14,(6,2,0)); add(c.hoops([[0,0,0,0],[4,0,0,0]]),10,10,10,(2,0,0)); add(c.winglamps([[0,0,0,0]]),0,2,12,(0,0,3.5)); add(c.flowerbank([[[(0,0),(10,0),(10,3),(0,3)],'bloomy'],[[(0,3),(10,3),(10,6),(0,6)],'bloomp']]),0,30,16,(5,3,0))
D=[cv2.resize(np.asarray(d),(900,640)) for d in D]; D+= [np.zeros_like(D[0])]*(len(D)%2); cv2.imwrite(S+'/gg/pv.jpg',np.vstack([np.hstack(D[i:i+2]) for i in range(0,len(D),2)]))
