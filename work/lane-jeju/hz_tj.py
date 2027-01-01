import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from tr_tj import *
def ony(k,a,b,y): o,d=ray(k,a,b); t=(y-o[1])/d[1]; return (o+d*t).round(1).tolist()
def onx(k,a,b,x): o,d=ray(k,a,b); t=(x-o[0])/d[0]; return (o+d*t).round(1).tolist()
def onl(k,a,b,p,q): # vertical plane through p,q
    o,d=ray(k,a,b); n=np.array([q[1]-p[1],-(q[0]-p[0]),0.]); t=(n@(np.r_[p,0]-o))/(n@d); return (o+d*t).round(1).tolist()
if __name__=='__main__':
    print('upper cliff top (y -20,-35,-50)'); [print(c,r,ony('B4',c,r,-20),ony('B4',c,r,-35),ony('B4',c,r,-50)) for c,r in((0,655),(130,640),(230,665),(330,715),(450,740),(560,785),(700,780),(800,810),(900,850),(960,815),(1000,860),(1080,880),(1200,890))]
    print('foot of upper cliff (y -60 -75 -90)'); [print(c,r,ony('B4',c,r,-60),ony('B4',c,r,-75),ony('B4',c,r,-90)) for c,r in((0,850),(100,875),(200,905),(300,920),(400,935),(480,950),(490,935),(600,935),(700,933),(860,945),(905,1000),(1000,985),(1100,975),(1260,985),(1370,990))]
    print('walk (y 0)'); [print(c,r,ony('B4',c,r,0),ony('B4',c,r,8)) for c,r in((495,680),(620,695),(740,720),(760,730),(850,755),(930,775))]
    a,b=(250,27),(278,25); print('building C5 south face'); 
    for nm,k,u,v in(('roof upper L',"C5",0,967),('roof corner',"C5",210,972),('step1',"C5",490,1195),('tip top',"C5",1022,1520),('tip bottom',"C5",1023,1560),('front low L',"C5",0,1770),('door base',"C5",410,1650),('door top',"C5",410,1485),('wall foot R',"C5",730,1630),('e roof corner',"e",180,240),('e roof2',"e",415,298),('e tip top',"e",940,632),('e tip bottom',"e",905,680),('e foot L',"e",140,388),('e door foot',"e",455,550),('e upper box top L',"e",68,150),('e box top R',"e",422,232),('e box base R',"e",415,290)): print(nm,k,onl(k,u,v,a,b),'upper plane y33',onl(k,u,v,(237,34),(282,32)))
    print('deck path C5 z guess'); [print(u,v,[onz('C5',u,v,z).round(1).tolist() for z in(41.7,43,44.5,46)]) for u,v in((0,1755),(220,1790),(430,1735),(730,1640),(960,1760),(1145,1690))]
    print('boat e'); [print(nm,ony('e',u,v,22)) for nm,u,v in(('glass bottom L',1310,1070),('base bottom',1330,1140),('top L',1265,885),('top R',1410,905),('deck rail',1300,865),('glass bottom R',1425,1080))]
    print('near terrace from e'); [print(u,v,[onz('e',u,v,z).round(1).tolist() for z in(18,19.5,20.5)]) for u,v in((330,1230),(700,1200),(1100,1150),(1260,1130),(1490,1130),(1560,1280))]
    print('wall corner e',[onl('e',u,v,(284,24),(284,40)) for u,v in((1018,725),(1058,905))]); print('high rock left e',[ony('e',u,v,y) for u,v in((200,430),(330,700),(20,330)) for y in(5,10)])
