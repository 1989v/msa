import sys,os; S=os.environ['S']; sys.path[:0]=['.',S+'/dg',S+'/gj']
import look,cv2,numpy as np,garden as c; import cam4 as C4
D=[]; V=lambda q:[[round(float(a),2),round(float(b),2)] for a,b in q]
def add(sc,*v): P,C=look.tris(sc); print(len(P),end=' '); D.append(look.shot(P,C,*v))
W=sys.argv[1:] or ['dome','gate','palm','bridge','tower','ball','hall','loft']
if 'dome' in W: f=c.glassdome(V(C4.D))[0]; add(f,60,14,125,(0,5,12)); add(f,90,4,40,(20,0,8))
if 'gate' in W: g=c.rockgate()[0]; add(g,-25,6,17,(0,0,3)); add(g,30,20,17,(0,0,3))
if 'palm' in W: add(c.palms([[0,0,1,1],[3,0,1,0],[6,0,1,1],[10,0,1,2],[15,0,1,2]])[0],10,8,24,(7,0,3)); add(c.waterplants([[0,0,2],[4,1,1.5],[-4,0,1.6]],[[2,4,1.5]],[[1,-2,.8]],[[-3,3,1.4]])[0],10,25,16,(0,0,0))
if 'bridge' in W: b=c.archbridge()[0]; add(b,10,8,34,(0,0,1)); add(b,60,20,14,(-4,0,1.5))
if 'tower' in W: t=c.slidetower()[0]; add(t,-14,3,45,(-1,-2,8)); add(t,30,18,48,(2,-2,6))
if 'ball' in W: add(c.starball()[0],10,6,16,(0,0,2.5)); add(c.flowerbeds([[[(0,0),(6,0),(6,3),(0,3)],'bloomw'],[[(7,0),(12,0),(12,3)],'bloomv']])[0],0,30,14,(5,1,0))
if 'hall' in W: add(c.seamhall(text='진틀리움')[0],-30,16,48,(0,0,3)); add(c.planthouse()[0],25,18,36,(0,0,2))
if 'loft' in W: add(c.lofthouse()[0],60,10,36,(0,0,5)); add(c.zigtent()[0],25,25,40,(0,0,2))
if 'rows' in W: add(c.glassrows([[0,0],[40,0],[40,12],[30,12],[30,24],[0,24]],0)[0],30,22,60,(18,10,2)); add(c.glassrows([[0,0],[40,0],[40,24],[0,24]],0,8,3,2.4,True)[0],30,22,60,(18,10,2))
D=[cv2.resize(np.asarray(d),(900,600)) for d in D]; cv2.imwrite(S+'/gj/pv.jpg',np.vstack([np.hstack(D[i:i+2]) for i in range(0,len(D),2)]))
