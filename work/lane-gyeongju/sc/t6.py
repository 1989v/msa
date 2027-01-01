import sys,os; S=os.environ['S']; sys.path[:0]=[S+'/sc',S]; from ov import *
R=way('97801343'); R=np.r_[R[:1]-(R[1]-R[0])*1.,R]
def onroad(uv,R=R):
    out=[]
    for a,b in zip(R[:-1],R[1:]):
        L=np.hypot(*(b-a)); t,z,q=on_line(p,uv,a,(b-a)/L,WH)
        if -2<t<L+2 and (np.array(q)-p[:3])@axes(*p[3:6])[0]>0: out.append((round(t,1),round(z,1),q[:2]))
    return out
for uv in((300,1512),(400,1452),(530,1362),(760,1120),(860,1040),(960,960),(900,880)): print(uv,onroad(uv))
print('deck north', [(z,proj(p,(-301.7,-443.4,z),WH).round().tolist()) for z in(16,18,20,22)]); print('deck south',[(z,proj(p,(-286.3,-483,z),WH).round().tolist()) for z in(16,18,20,22)])
for n,uv in dict(wheelplaza=(3300,930),pergola=(3550,870)).items(): print(n,[at_z(p,uv,z,WH).round(1)[:2].tolist() for z in(24,27,30)])
C0=np.array([-297.5,-413.]); th=np.radians(138.2); U=np.array([np.cos(th),np.sin(th)]); N=np.array([U[1],-U[0]]); loc=lambda q:[round(float((np.asarray(q)[:2]-C0)@U),1),round(float((np.asarray(q)[:2]-C0)@N),1)]
sh=lambda n,uv,zs:print(n,[(z,at_z(p,uv,z,WH).round(1)[:2].tolist(),loc(at_z(p,uv,z,WH))) for z in zs])
for n,uv,zs in(('deck corner low',(640,1980),(8,10,12)),('deck corner r',(1010,1940),(8,10,12)),('stair foot',(560,1850),(9,11,12)),('stair top',(480,1590),(14,16,18)),('walk top at bridge',(830,1290),(18,20)),('rail1 l',(720,1725),(13,15,17)),('rail1 r',(1200,1640),(13,15,17)),('terrace2 l',(800,1560),(16,18,20)),('terrace2 r',(1230,1500),(16,18,20)),('terrace3 l',(860,1390),(19,21,23)),('terrace3 r',(1110,1330),(19,21,23)),('stairs top',(1060,1105),(22,24)),('stairs mid',(1130,1230),(21,23)),('stairs foot',(1115,1350),(18,20)),('stairB top',(1240,1610),(14,16)),('stairB foot',(1265,1730),(11,12)),('wall l end',(620,2050),(5,7)),('orange path l',(1100,1030),(22,24)),('plaza top',(1180,1080),(22,24)),('deckwalk l',(200,1850),(8,10,12)),('road r edge',(270,1620),(12,13)),('whitepatch',(980,1445),(18,20)))  : sh(n,uv,zs)
SSb={b['osm']:np.array(b['ring']).reshape(-1,2)*[1,-1] for b in SS['buildings']}; EX=json.load(open(os.environ['DIORAMA_OSMX']+'/tour-2606216.json'))
for k in EX: 
    if isinstance(EX[k],list): [print(k,str(e)[:600]) for e in EX[k] if '1249909670' in str(e) or '1249909663' in str(e)]
import re; o_=json.load(open(S+'/sc/osm.json')); 
for w in o_['ways']:
    if str(w['id']) in('1249909670','1249909663','1249909665'): print(w['id'],w['t'],(np.array(w['q'] if 'q' in w else w)+[230,-8]).round(1).tolist())
