import sys,os; sys.path.insert(0,'.'); sys.path.insert(0,os.environ['T'])
from regionkit import *
import numpy as np
sys.path.insert(0,os.environ['S']); import ij_ground as gr
O=(37.889898,126.740186); t=T()
def between(a,b): a,b=np.array(a,float),np.array(b,float); d=b-a; return ((a+b)/2).round(2).tolist(),round(float(np.degrees(np.arctan2(d[1],d[0]))),2),round(float(np.hypot(*d)),2)
LOCO=(-123.5,37.5); LT=-105.5; bed=-3.55
works=[dict(id='ij-loco',name='경의선 장단역 증기기관차',make='jangdan',at=list(LOCO),turn=LT,z=bed,r=9),
 dict(id='ij-shed',name='기관차 보호각',make='engineshed',at=list(LOCO),turn=LT,z=bed,r=14)]
def line(id,name,make,a,b,z,args=None,r=None,**k): c,an,l=between(a,b); works.append(dict(id=id,name=name,make=make,at=c,turn=an,z=z,args=dict(l=l,**(args or {})),r=r or l/2,clear=False,**k))
line('ij-freedom','자유의 다리','freedombridge',(-155.5,-22.5),(-95.5,23.5),-2.6,dict(ground=[[-38,-1.6],[-33,-4.4],[-29,-6.0],[26,-6.0],[32,-3.0],[38,-.6]]))
line('ij-sky','독개다리 스카이워크','skywalk',(-157,45),(-262,77),-1.6,dict(low=-2.0))
line('ij-viaduct','경의선 철교 접속 교량','railviaduct',(-180,-27),(-355,28),-2.8,dict(drop=5.6))
line('ij-truss','경의선 임진강 철교','railtruss',(-355,28),(-850,166),-2.8,dict(drop=11.),beyond=420,keep=8)
works+=[dict(id='ij-piers',name='끊어진 경의선 철교 교각',make='brokenpiers',at=[-292,86],turn=163,z=-1.4,args=dict(at=[[-20.3,0],[0,0],[20.3,0]],foot=-9.0,falls=[0,2.6,.4]),r=30,clear=False),
 dict(id='ij-piers2',name='강 속의 옛 교각',make='brokenpiers',at=[-462,136],turn=163,z=-1.4,args=dict(at=[[-20.3,0],[0,0],[20.3,0],[40.6,0],[60.9,0]],foot=-13.0,falls=[.4,.2,.9,.3,1.4]),r=60,clear=False,beyond=120)]
F=[(-168,60),(-150,57.5),(-130,53),(-110,47.5),(-97,43.5)]
c=np.mean(F,0).round(2); works.append(dict(id='ij-wire',name='민간인 통제선 철책',make='ribbonfence',at=c.tolist(),turn=0,z=-4.6,args=dict(line=[[round(x-c[0],2),round(y-c[1],2),0] for x,y in F],cloth=.75),r=36,clear=False))
HALL=(4,-31); HT=-104.3
def spot(o,an,x,y): a=np.radians(an); c,s=np.cos(a),np.sin(a); return [round(float(o[0]+x*c-y*s),2),round(float(o[1]+x*s+y*c),2)]   # a point given on a building's own axes
works+=[dict(id='ij-hall',name='임진각',make='riverhall',at=list(HALL),turn=HT,z=-.5,r=34),
 dict(id='ij-bell',name='평화의 종각',make='peacebell',at=[-46,75],turn=-18,z=-1.8,r=11),
 dict(id='ij-altar',name='망배단',make='altar',at=[-59.6,-23.5],turn=75.7,z=-1.5,r=14)]
pond=[(-99.5,18),(-106,15),(-114,13.8),(-122,12),(-126.5,10.5),(-128.5,8.8),(-133,9),(-136,11.8),(-139,14),(-144,14),(-147,12.6),(-153,13.4),(-155,9.5),(-158,6.5),(-160,1),(-158,-7),(-154,-12),(-150,-17.5),(-146,-20),(-140,-16),(-132,-13.5),(-122,-15.5),(-115,-19),(-107,-22),(-98,-23.5),(-95,-17),(-94,-8),(-95,0),(-98.5,5),(-96,11)]
isle=[[(-144,5.5),(-141.8,9),(-138.8,8.6),(-135.8,3),(-139,.8),(-142.4,2.4)],[(-115,-9.5),(-111.5,-13.3),(-107.8,-10),(-109,-6.4),(-112,-8.6)]]
level=[[*LOCO,16,-4.15],[-139,41,13,-4.2],[-90,30,13,-2.7],[-125,2,38,-6.6],[-100,0,15,-6.55],[-60,5,22,-1.6],[-46,75,20,-1.75],[-61,-24,15,-1.5],[4,-31,36,-.5],[-32,-28,30,-.5],[74,-57,21,.15],[137,-26,27,-.72],[292,77,15,-3.6],[377,-121,24,-2.4]]
D=dict(name='임진각',origin=dict(lat=O[0],lon=O[1]),around=[[O[0],O[1],40]],style='im',soil=False,datum=True,level=level,works=works,only=['-'],edge='earth',
 channels=[dict(ring=[list(p) for p in pond],top=-7.35,depth=.9),dict(ring=[list(p) for p in gr.NURI_POND],top=gr.POND2,depth=.9,holes=[[list(p) for p in gr.NURI_DECK]])],
 lotus=[[-151,-6,"lily"],[-128,0,"off",13],[-108,-2,"off",17],[-140,5,"off",6]],
 skip=['way/785176715','way/181444731','way/181444732','way/785176716','way/865506261','way/243544885','way/1191591307','way/785176724','way/785176751'])
works+=gr.built(); gr.plant(); D.update(trees=gr.trees,slab=[[list(map(float,p)) for p in q] for q in gr.slab])
for w in works: w['turn']=round((w['turn']-90+180)%360-180,2)   # a turn of -90 leaves the maker's axes on the map's
save('임진각','imjingak',D)
site('tour-127548',main='ij-loco',dist=34,hill=True,more=gr.more)
