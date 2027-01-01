import sys,json,os,numpy as np; sys.path[:0]=['.',os.environ['S']+'/gw']
import land,terr
o=terr._s; h=land.Relief(o['lat'],o['lon'],450,hill=True); R=json.load(open('regions/ganwoljae.json')); h.settle(pins=R['pins']); H=lambda x,y:float(h.at(float(x),float(y)))
if __name__=='__main__':
    for p in((-42,62.6),(14.5,-65.9),(-18.9,28.4),(3,-48.6),(-34.2,106.6),(-8.7,-41.2),(-46,66)): print(p,round(H(*p),2),round(float(terr.T(*p)),2))
    a=np.array([-42.1,62.7,25.7]); b=np.array([-9.,-13.5,-11.3])
    for t in np.linspace(0,1,17): q=a+(b-a)*t; print(np.round(q,1),'ground',round(H(q[0],q[1]),1),'gap',round(q[2]-H(q[0],q[1]),1),'T',round(float(terr.T(q[0],q[1])),1))
