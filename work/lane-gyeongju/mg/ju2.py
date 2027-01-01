import json
c=(-27.,46.)
A=[(-27,46,1.18,200),(-53,45,1.05,10),(-43,52,.88,120),(-38,38,1.08,300),(-62,51,.92,60),(-15,41,.95,150),(-12,53,1.02,20),(0,47,.86,240),(9,54,.98,90),(22,51,.90,330),
(70,47,.95,40),(81,41,1.08,170),(90,36,.92,280),(84,28,1.0,100),(99,33,.88,10),(102,21,1.05,220),(110,29,.92,320),(113,13,1.0,70),(121,20,.86,180),(122,3,.95,250),(119,-8,.88,30),(53,-20,.92,130),(8,-24,1.0,210),(-58,-31,.95,350)]
K=[(-23.6,43.5,1.0,-30),(-47,41,.8,100),(-33,31,1.1,200),(-6,38,.75,50),(14,46,.9,300),(76,36,1.0,20),(94,25,.8,150),(107,6,1.1,250)]
D=[(-60,55,26,2.2),(-48,56,34,2.6),(-20,57.5,40,3.2),(-4,58,36,3.),(14,58.5,34,3.),(34,61,36,3.),(-30,51,12,2.4),(66,55,26,2.5),(108,37,30,2.4),(125,25,40,3.),(128,5,44,3.2),(134,-8,40,3.),(-75,43,26,2.4)]
r=lambda L:[[round(x-c[0],1),round(y-c[1],1),*q] for x,y,*q in L]
W=dict(id='jusanji-willows',name='왕버들',make='drowned',turn=-90,r=12,up=-0.9,clear=False,note='주산지 왕버들 20여 그루. 나무 자리는 기록이 없어 물가를 따라 어림했고, 생김새는 사진에서 본 밑동과 부러진 줄기, 굽은 가지의 특징을 따랐다')
W['args']=dict(trees=r(A),stumps=r(K),reeds=r(D))
o=json.load(open('../../public/dioramas/tours/tour-126223.json'))['origin']; print(o)
import numpy as np
k=111320*np.cos(np.radians(o['lat']))
def ll(l,x,y): l['lat'],l['lon']=round(o['lat']+y/110574,7),round(o['lon']+x/k,7); return l
W=ll(W,*c)
a=dict(id='jusanji-deck1',name='',make='shoredeck',turn=-90,r=8,clear=False,note='물가 전망 자리. 위치와 크기는 추정',args=dict(ring=[[-6,5.5],[-6,-3.2],[6,-3.2],[6,5.5]],open_=[3],z=.35)); a=ll(a,-33,61.5)
b=dict(id='jusanji-deck2',name='',make='shoredeck',turn=-90,r=8,clear=False,note='길 끝 전망 자리. 위치와 크기는 추정',args=dict(ring=[[-9,3],[-5.5,-6.5],[6.5,-9.5],[8,1.5]],open_=[3],z=.35)); b=ll(b,98,52)
p='landmarks.json'; L=open(p).read().split('\n'); i=[n for n,l in enumerate(L) if '"jusanji-willows"' in l]; assert len(i)==1; i=i[0]
L=[l for n,l in enumerate(L) if '"jusanji-deck' not in l or n==i]; i=[n for n,l in enumerate(L) if '"jusanji-willows"' in l][0]
t=',' if L[i].rstrip().endswith(',') else ''
L[i]=',\n'.join(json.dumps(x,ensure_ascii=False) for x in(W,a,b))+t; open(p,'w').write('\n'.join(L)); json.load(open(p))
R=dict(name='주산지',origin=dict(lat=o['lat'],lon=o['lon']),precinct=[],zones=[[[-200,-110],[190,-110],[190,120],[-200,120]]],style='sa',soil=False,only=['named'],face=-90,halls={},edge='earth',bank=.9)
open('regions/jusanji.json','w').write('{\n'+',\n'.join(f' {json.dumps(k)}: {json.dumps(v,ensure_ascii=False)}' for k,v in R.items())+'\n}\n')
s=dict(main=dict(at=[-27,46],r=14,h=9),infill=False,hill=True,dirt=True,dist=150,round=True,rises=[.2,.3])
json.dump(s,open('sites/tour-126223.json','w'),ensure_ascii=False,indent=1)
