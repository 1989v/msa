import os; exec(open(os.environ['S']+'/xs/cam4.py').read())
for n_,x,y,z in(('NW strip end W',640,400,405),('NW strip end corner',612,385,405),('E strip end',333,640,405),('E strip end b',425,690,400),('NW wing roof SW',700,620,298),('NW wing roof N',752,612,298),('NW wing roof S',757,685,298),('NW wing roof inner',655,690,298),('LMT pad',388,425,405),('V corner',470,500,403),('core box R',560,565,366),('core box L',485,625,360),('ledge SE a',180,350,391),('ledge SE b',240,390,391),('ledge SE c',330,520,391),('W ledge a',378,225,391),('W ledge b',440,330,391),('B pad',1110,455,334),('A pad',1513,230,334),('groyne tip',200,615,3),('groyne mid',100,730,3),('groyne root',30,880,3),('ring garden',840,493,5),('disc1',808,465,5),('disc2',797,483,5),('disc3',800,507,5),('shell',790,425,4),('shell2',710,557,4),('drum',848,597,24),('solar',790,710,22),('pool W',800,590,21),('stripe garden',815,780,34),('dome hut',820,820,8),('round dark',828,873,6),('E box',597,895,37),('roundabout N',1078,797,8),('fountain pool',1222,700,8),('plaza disc',1187,745,8),('canopy a',950,850,14),('canopy b',1030,770,14),('canopy c',1130,745,14),('canopy d',1210,670,14),('palais 1',985,220,64),('palais 2',910,350,64),('boat1',230,815,1),('jetty',255,870,2)): print(n_,z,gr(x,y,z),end=' | ')
print(); from PIL import Image,ImageDraw; im=Image.open(os.environ['S']+'/xs/n/q4.jpg').convert('RGB'); d=ImageDraw.Draw(im)
def poly(P3,c): u=cam(p4,np.array(P3,float),W4,H4)/r; d.line([tuple(map(float,v)) for v in [*u,u[0]]],fill=c,width=2)
for k,z in(('1',405),('1',298),('2',322),('3',322)): poly([[*p,z] for p in L[k]],(255,0,0) if z>300 else (255,220,0))
q_=json.load(open('../../public/dioramas/tours/tour-2668973.json'))
for b in q_['buildings']:
    v=np.array(b['ring']).reshape(-1,2)*[1,-1]
    if b['osm'] in('way/1467804490','way/780727744','way/780727743'): poly([[*p,(21 if '1467' in b['osm'] else 60)] for p in v],(0,120,255))
im.save(os.environ['S']+'/xs/n/q4o.jpg',quality=90)
