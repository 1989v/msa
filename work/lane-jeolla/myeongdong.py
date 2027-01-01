import json,numpy as np
C=np.array([211.1,127.7]); X=np.array([-.8660,-.5]); Y=np.array([.5,-.8660]); O=[211.1,127.7]
def P(x,y): return [round(float(v),1) for v in C+X*x+Y*y]          # church axes: x to the right seen from the front, y toward the apse
def Q(e,n): d=np.array([e,n])-C; return [round(float(d@X),2),round(float(d@Y),2)]
Z=1.9; k=lambda e,n:Q(e,n)
yard=[k(205,166.5),k(200,176),k(190,181.5),k(177,180),k(171.4,171.2),k(162.6,158.8),k(158,151),k(161.2,137),k(171,120.6),k(175.2,122.6),k(178,117.4),k(174.4,115),k(187,94.6),k(194,90.5),k(205,98),(17.5,12.),(-24.3,12.),(-24.3,-17.),(-15.2,-37.)]
bands=[]
for y in(-54.4,-46.2,-38.0): bands.append([[[-30,y-.45],[45,y-.45],[45,y+.45],[-30,y+.45]],'greypave'])
for y in(-29.6,-21.4,-13.2,-5.,3.2): bands.append([[[15.4,y-.45],[45,y-.45],[45,y+.45],[15.4,y+.45]],'greypave'])
for x in(24.5,): bands.append([[[x-.45,-62],[x+.45,-62],[x+.45,14],[x-.45,14]],'greypave'])
import sys; sys.path.insert(0,'.'); from parts import I
dk=next(m for m in('slate',) if m in I); bands=[[a,dk] for a,_ in bands]
lawn=[[[11.6,-23.4],[14.9,-23.4],[14.9,1.0],[11.6,1.0]],[[-14.9,-23.4],[-11.6,-23.4],[-11.6,1.0],[-14.9,1.0]]]
u=np.array([-.809,.588]); s0=np.array([167.2,165.2]); s1=s0+u*7.4; s2=s1+u*4.4; s3=s2+u*7.4; r=lambda v:[round(float(a),1) for a in v]; w=np.array([.588,.809])
D={"name":"명동대성당","origin":{"lat":37.562152093+127.7/110574,"lon":126.984915005+211.1/(111320*np.cos(np.radians(37.562152093)))},"around":[[37.5633,126.98731,70],[37.56345,126.98682,40]],"only":["-"],"style":"gung","soil":False,"face":120,
 "level":[[*(np.array(P(0,0))-O).round(1).tolist(),46,0.],[-42,-14,36,0.],[-22,36,26,0.],[31,12,30,0.],[-30,24,20,0.],[17.5,-30.3,12,-.95],[24,-41,9,-1.2]],
 "pins":[],
 "works":[
  {"id":"myeongdong-yard","name":"성당 앞마당","make":"forecourt","at":[0,0],"turn":120,"args":{"ring":[list(map(float,q)) for q in yard],"fall":[[80,0],[-80,0]],"lay":bands+[[l,'lawn'] for l in lawn],"mat":"blockpaver","joints":4.1},"z":.06,"clear":False},
  {"id":"myeongdong-steps-a","name":"성당 오르는 계단","make":"stairs","at":r(s0-O),"turn":144,"args":{"w":9.0,"h":2.35,"run":7.4},"z":.06,"clear":False},
  {"id":"myeongdong-steps-b","name":"성당 오르는 계단","make":"stairs","at":r(s2-O),"turn":144,"args":{"w":9.0,"h":2.35,"run":7.4},"z":-2.29,"clear":False},
  {"id":"myeongdong-landing","name":"계단참","make":"forecourt","at":r(s1-O),"turn":144,"args":{"ring":[[-4.9,-4.5],[4.9,-4.5],[4.9,.35],[-4.9,.35]],"fall":[[10,0],[-10,0]],"mat":"granite","joints":1.5},"z":-2.30,"clear":False},
  {"id":"myeongdong-notice","name":"게시판","make":"noticeboard","at":r(np.array(P(35.4,2.))-O),"turn":30,"args":{"n":6},"z":.06,"clear":False},
  {"id":"myeongdong-lamps","name":"앞마당 등과 의자","make":"furnish","at":[0,0],"turn":120,"args":{"lamps":[[-22.5,-24.5,0,0],[-14,-42,0,0],[21,-50,0,0],[31.5,-29,0,90],[29.5,-6,0,90],[17,8,0,90]],"benches":[[-22.6,-20.2,0,90],[-17.4,-20.2,0,-90],[34.6,-20,0,90]]},"z":.06,"clear":False},
  {"id":"myeongdong-pine-bed","name":"소나무 화단","make":"roundel","at":r(np.array(P(9.2,-30.4))-O),"turn":0,"args":{"bands":[[0,1.35,"lawn"]],"z":.24},"z":.06,"clear":False},
  {"id":"myeongdong-tree-bed","name":"나무 화단","make":"roundel","at":r(np.array(P(-20,-22))-O),"turn":0,"args":{"bands":[[0,1.35,"soil"]],"z":.2},"z":.06,"clear":False},
 ],
 "trees":[[*(np.array(P(9.2,-30.4))-O).round(1).tolist(),"needleleaved",.95],[*(np.array(P(16.5,5.5))-O).round(1).tolist(),"broadleaved",.42],[*(np.array(P(17.5,17))-O).round(1).tolist(),"broadleaved",1.15],[*(np.array(P(22,24))-O).round(1).tolist(),"broadleaved",1.05],[*(np.array(P(-20,-22))-O).round(1).tolist(),"broadleaved",1.0],[*(np.array(P(31,16))-O).round(1).tolist(),"broadleaved",1.1]]}
# the slope below the forecourt: two flights with a landing between them
pin=[]
for t in np.linspace(0,1,4)[1:]: pin+= [(s0+u*7.4*t+w*k_,-2.35*t-.12) for k_ in(-5,0,5)]
pin+=[(s1+u*2.2+w*k_,-2.36) for k_ in(-5,0,5)]
for t in np.linspace(0,1,4): pin+=[(s2+u*7.4*t+w*k_,-2.35-2.35*t-.12) for k_ in(-5,0,5)]
pin+=[(s3+u*3+w*k_,-4.7) for k_ in(-6,0,6)]
D["pins"]=[[*r(p-O),round(z,2)] for p,z in pin]
b=lambda *q:[r(np.array(p,float)-O) for p in q]
q0,q1=s1-w*4.7,s1+w*4.7
D["slab"]=[b(s1-w*4.6-u*.2,s1+w*4.6-u*.2,s2+w*4.6+u*.2,s2-w*4.6+u*.2),b(s3-w*7,s3+w*7,s3+w*7+u*6,s3-w*7+u*6)]
D["walls"]=[{"line":b(s0-w*5.1,s1-w*5.1,s2-w*5.1,s3-w*5.1),"h":1.0,"style":"brick"},{"line":b(s0+w*5.1,s1+w*5.1,s2+w*5.1,s3+w*5.1),"h":1.0,"style":"brick"},{"line":b((162,159),(158,151),(161,137)),"h":1.0,"style":"brick"},{"line":b((171.8,171.6),(177,180.4),(190,182),(200,176.4)),"h":1.0,"style":"brick"}]
D["lawn"]=[b((171.5,172.5),(177,181),(190,183),(186,192),(170,194),(158,184)),b((161,158),(157,151),(159,139),(150,136),(146,150),(148,166)),b(P(12,14),P(28,12),P(34,20),P(28,36),P(16,38),P(16,24)),b(P(-12,16),P(-23,14),P(-24,24),P(-17,34),P(-16,24))]
D["hedges"]=[{"line":b((172.6,172.8),(177.4,180.8)),"w":1.2,"h":.8},{"line":b((180,182.2),(190,183.4),(199.5,178)),"w":1.4,"h":.9},{"line":b((160.2,157.4),(156.6,151),(159.4,140)),"w":1.2,"h":.8}]
T=[((175.5,186),.8),((183,188),.9),((166,186),.8),((154,160),.75),((152,147),.8),((196,182),.7)]
D["trees"]+=[[*r(np.array(p,float)-O),"broadleaved",s] for p,s in T]
D["facade"]={"way/404201558":["house",.2],"way/355630940":["glass",.35],"way/404201559":["house",.12],"way/404201561":["brick",.27],"way/574634963":["brick",.41],"way/574634965":["brick",.13],"way/574634956":["house",.2],"way/574634959":["house",.2],"way/574634958":["house",.2],"way/1011007030":["house",.2]}
D["height"]={"way/404201558":13.2,"way/355630940":32.,"way/404201559":13.2,"way/404201561":13.2,"way/574634963":9.9,"way/574634965":9.9,"way/574634956":4.2,"way/574634959":7.2,"way/574634958":7.2,"way/1011007030":3.6}
for q in D["level"]: q[3]=round(q[3]+Z,2)
for q in D["pins"]: q[2]=round(q[2]+Z,2)
for q in D["works"]: q["z"]=round(q["z"]+Z,2)
json.dump(D,open('regions/myeongdong.json','w'),ensure_ascii=False,indent=1)
v=lambda x,y,z:[*P(x,y),z]
json.dump({"main":"myeongdong-church","view":[*v(44,-96,15),*v(4,-10,20.5)],"low":True},open('sites/tour-264311.json','w'),ensure_ascii=False,indent=1)
print(v(27,-70,3.7),v(3.5,-22,20))
