import sys,os; S=os.environ['S']; sys.path[:0]=['.',S+'/dg']
import look,cv2,numpy as np,importlib,lakepark as c
D=[]
def add(sc,*v): P,C=look.tris(sc[1] or sc[0]); print(len(P),end=' '); D.append(look.shot(P,C,*v))
W=sys.argv[1:]
if 'swan' in W: t=c.swanboats([[0,0,0,0],[0,3,40,2]]); add(t,-60,12,9,(0,1,1.)); add(t,20,10,9,(0,1,1.)); add(t,150,16,9,(0,1,1.))
if 'stage' in W: t=c.boatstage(); add(t,0,12,70,(0,4,2)); add(t,35,20,44,(8,4,2)); add(t,170,14,60,(0,4,3))
if 'plane' in W: t=c.airliner(); add(t,-40,14,62,(0,0,5)); add(t,60,20,62,(0,0,5)); add(t,160,16,62,(0,4,5))
if 'deck' in W: t=c.deckway([[[[0,0],[10,3],[20,4]],2.4]],[[[9,0],[13,0],[13,7],[9,7]]],gaps=[[0,0,2]]); add(t,0,20,22,(10,3,1)); add(t,20,8,12,(10,3,1))
if 'fount' in W: t=c.lakefountain([[-41,0],[-18,3],[0,6],[30,-1],[41,-2]],[[-41,0,5,6],[41,-2,5,6]],[0,6,0,[[-10,7.5],[-6,11],[-2,13],[2,13],[6,11],[10,8]]],[[2,-4,3.6,10]]); add(t,0,3,70,(0,5,6)); add(t,40,25,80,(0,5,4))
D=[cv2.resize(np.asarray(d),(900,640)) for d in D]; D+= [np.zeros_like(D[0])]*(len(D)%2); cv2.imwrite(S+'/ss/pv.jpg',np.vstack([np.hstack(D[i:i+2]) for i in range(0,len(D),2)]))
