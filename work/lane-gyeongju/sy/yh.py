from yr import *
raw=land.Relief(36.0954,128.6872,600.,hill=True)
def atd(q,d): o,F,R,U,f,W_,H_=C; v=F+((q[0]-950)*R-(q[1]-633.5)*U)/f; v=v/np.linalg.norm(v); return o+v*d
for n,q,w,W in(('a',(85,390),105,5.5),('b',(225,520),130,6),('c',(330,660),270,7.5),('d',(55,740),200,7),('e',(480,470),90,5.5),('f',(605,490),80,5),('g',(320,470),105,5.5),('h',(400,420),100,5.5),('i',(545,520),100,5),('path',(440,430),1,0),('red',(170,800),85,3.),('bare',(770,650),130,5),('pink',(760,500),90,5.5)):
    if W: d=W/w*1454; P=atd(q,d); print(n,np.round(P,1),'d',round(d),'model',round(float(hz.at(*P[:2])),1),'raw',round(float(raw.at(*P[:2])),1))
print('raw grid (x 140..260, y 440..300)'); print('      ',list(range(140,261,15)))
for y in range(440,299,-15): print(y,[round(float(raw.at(float(x),float(y))),1) for x in range(140,261,15)])
