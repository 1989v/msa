"""writes regions/chinatown.json and the site files that show it. run from scripts/diorama with PYTHONPATH=."""
import json,os
W=[]
def put(id,make,at,turn,name='',z=None,r=12,**a): W.append(dict(id=id,name=name,make=make,at=list(at),turn=turn,clear=False,keep=.5,r=r,**({} if z is None else dict(z=z)),**({'args':a} if a else {})))
# turn: -90 leaves the front to the south; the front of the street gate looks west
put('ct-gate','street_gate',(-114.0,-9.8),180.,'인천 차이나타운 제1패루',r=11)
put('ct-hillgate','hill_gate',(148.0,6.2),180.,'선린문',r=8)
put('ct-dragongate','dragon_gate',(-26.,-262.),-120.,'인화문',r=8)
R=dict(name='인천 차이나타운',origin=dict(lat=37.4757,lon=126.6188),zones=[[[-60,-20],[-20,-22],[-20,-60],[-60,-60]]],style='sa',soil=False,face=0,works=W)
json.dump(R,open('regions/chinatown.json','w'),ensure_ascii=False,indent=1)
L=json.load(open('landmarks.json')); L2=[l for l in L if l['id']!='chinatown-gate']
if len(L2)<len(L): json.dump(L2,open('landmarks.json','w'),ensure_ascii=False,indent=1)
json.dump(dict(main='ct-gate',dist=70,hill=True,hour=10),open('sites/tour-264512.json','w'),ensure_ascii=False,indent=1)
