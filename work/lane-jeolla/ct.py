"""writes regions/chinatown.json and the site files that show it. run from scripts/diorama with PYTHONPATH=."""
import json,os,numpy as np,land
from sayuwon import ccw,area
S=os.environ['S']; D=json.load(open(S+'/ct/osm.json')); WY={w['id']:w for w in D['ways']}; A=lambda v:np.asarray(v,float)
REL=land.Relief(37.4757,126.6188,520,hill=True); z_=lambda x,y:float(REL.at(x,y))-float(REL.at(0,0))
W=[]; SKIP=set()
def put(id,make,at,turn,name='',z=None,r=12,keep=.5,**a): W.append(dict(id=id,name=name,make=make,at=[round(float(v),2) for v in at],turn=turn,clear=False,keep=keep,r=r,**({} if z is None else dict(z=round(z,2))),**({'args':a} if a else {})))
def way(tail):
    k=[i for i in WY if str(i).endswith(str(tail)) and WY[i]['t'].get('building')]; k.sort(key=lambda i:np.linalg.norm(A(WY[i]['q']).mean(0)-[-30,-20])); SKIP.add(f'way/{k[0]}'); q=A(WY[k[0]]['q']); q=q[:-1] if np.allclose(q[0],q[-1]) else q; return ccw(q)
def thin(q):
    """drop corners that hardly turn and very short sides"""
    q=list(q); i=0
    while i<len(q) and len(q)>4:
        a,b,c=q[i-1],q[i],q[(i+1)%len(q)]; u,v=b-a,c-b
        if np.linalg.norm(u)<1.3 or abs(u[0]*v[1]-u[1]*v[0])/(np.linalg.norm(u)*np.linalg.norm(v)+1e-9)<.12: q.pop(i); i=0
        else: i+=1
    return A(q)
ROADS={n:A(WY[n]['q']) for n in(79500437,79500438,1363993551,234905659,234905660,37401471,231020812,37400413,234905627,231020799,231020805)}
def dist(p,l): a,b=l[:-1],l[1:]; d=b-a; t=np.clip(((p-a)*d).sum(1)/(d*d).sum(1),0,1); return float(np.linalg.norm(a+d*t[:,None]-p,axis=1).min())
def fronts(q,reach=10.5,least=3.):
    o=[]
    for i in range(len(q)):
        a,b=q[i],q[(i+1)%len(q)]; u=(b-a)/np.linalg.norm(b-a); n=A([u[1],-u[0]]); m=(a+b)/2
        if np.linalg.norm(b-a)>=least and min(dist(m+n*3.5,l) for l in ROADS.values())<reach and min(dist(m+n*3.5,l) for l in ROADS.values())<min(dist(m,l) for l in ROADS.values())-1.5: o.append(i)
    return o
def block(id,rows,seed,name=''):
    """rows: [outline or way, height, storeys, ground, upper, wall, roof, name, sides (found from the roads when left out)]"""
    Q=[thin(way(r[0]) if isinstance(r[0],int) else ccw(A(r[0]))) for r in rows]; c=np.mean([q.mean(0) for q in Q],0); z0=z_(*c); R=[]
    for q,r in zip(Q,rows):
        f=r[8] if len(r)>8 else fronts(q); e=[(q[i]+q[(i+1)%len(q)])/2 for i in f] or [q.mean(0)]; z=min(z_(*p) for p in e); R.append([[[round(float(v),2) for v in p-c] for p in q],round(z-z0,2),*r[1:5],r[5],r[6],f,r[7]])
        if not f: print('no street side',id,r[0],r[7])
    put(id,'chinahouses',c,-90,name,r=max(float(np.linalg.norm(q-c,axis=1).max()) for q in Q)+1,rows=R,seed=seed)
sl=['slate','concrete']; fl=['flat','greenroof']; gy=['flat','concrete']
put('ct-gate','street_gate',(-114.0,-9.8),180.,'인천 차이나타운 제1패루',r=11)
put('ct-hillgate','hill_gate',(148.0,6.2),180.,'선린문',r=8)
put('ct-dragongate','dragon_gate',(-26.,-262.),-120.,'인화문',r=8)
# the corner where the street meets the square
q=way(6325); m=(q[np.argmin(q[:,0])]+q[np.argmax(q[:,1])])/2; put('ct-gonghwachun','gonghwachun',m,-90+180-47.,'공화춘',r=16)
put('ct-chunggwan','chunggwan',(74.2,-15.6),180+20.,'청관',r=14)
way(1965); put('ct-yanjing','yanjing',(74.6,-4.6),180-1.7,'연경대반점',r=26)
block('ct-n1',[(4294,7.2,2,'paint','paint','blushpaint',gy,'中華料理'),(4293,10.2,3,'slate','lattice','gatered',sl,'大昌'),(4291,7.,2,'paint','brick','charbrick',fl,'福聚'),(4276,10.4,3,'paint','paint','orange',fl,'神力')],11)
block('ct-n2',[(2093,10.6,3,'paint','paint','postred',fl,'太和'),(2095,7.4,2,'yellow','boards','agedwood',gy,'風味'),(2097,10.2,3,'slate','lattice','gatered',sl,'中華園')],12)
block('ct-n3',[(2100,7.2,2,'paint','brick','charbrick',gy,'香園'),(2102,10.4,3,'paint','paint','blushpaint',gy,'福祿壽'),([(-14,-11.5),(-7.2,-12),(-6.6,1.5),(-13.4,2)],7.,2,'slate','stone','ashbrick',sl,'東門'),([(-5.6,-12.2),(3.4,-12.8),(4.4,2.5),(-4.6,3)],10.2,3,'paint','paint','leafred',fl,'新東海')],13)
block('ct-n4',[(3288,10.4,3,'yellow','boards','agedwood',fl,'美食王'),(3287,7.2,2,'stone','stone','greypaver',gy,'北京'),(3289,7.4,2,'paint','paint','edgewhite',gy,'餃茶'),(3290,10.4,3,'slate','lattice','gatered',fl,'香滿園'),([(49.2,-16.6),(60.6,-17.4),(61.4,-4.2),(50.2,-3.4)],10.6,3,'paint','boards','agedwood',gy,'月餅')],14)
block('ct-s1',[(924,6.8,2,'paint','paint','discream',gy,'天津'),(927,10.2,3,'yellow','brick','charbrick',gy,'新勝'),(936,10.6,3,'paint','paint','orange',gy,'料理王'),([(-62.4,-18.),(-53.4,-18.8),(-52.6,-32.4),(-61.6,-32.6)],7.2,2,'slate','stone','ashbrick',gy,'茶館')],15)
block('ct-s2',[(938,7.2,2,'paint','brick','charbrick',fl,'山東'),(939,10.4,3,'yellow','boards','agedwood',gy,'中國館')],16)
R=dict(name='인천 차이나타운',origin=dict(lat=37.4757,lon=126.6188),datum=True,zones=[[[-60,-20],[-20,-22],[-20,-60],[-60,-60]]],style='sa',soil=False,face=0,skip=sorted(SKIP),works=W)
json.dump(R,open('regions/chinatown.json','w'),ensure_ascii=False,indent=1)
json.dump(dict(main='ct-gate',dist=70,hill=True,hour=10),open('sites/tour-264512.json','w'),ensure_ascii=False,indent=1); print(len(W),'works',len(SKIP),'skipped',os.path.getsize('regions/chinatown.json'))
