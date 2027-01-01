import os; os.environ['CAMS']='~/.cache/msa-diorama/lane-gyeongju/lo/cams2.json'
from m7 import *
d=json.load(open('~/IdeaProjects/msa-diorama-gyeongju/portal-fe/public/dioramas/tours/tour-126498.json')); B={b['osm']:np.array(b['ring'],float).reshape(-1,2)*[1,-1] for b in d['buildings']}
if __name__=='__main__':
    print('hall',B['way/26281660'].round(1).tolist()); print('store',B['way/606461832'].round(1).tolist())
    k=2.2222; V=lambda x,y:(x*k,y*k)
    a,b=(-83.3,23.8),(65.8,70.7); print('north wall',[up('d3',L(*q),a,b).tolist() for q in((30,97),(100,100),(300,97),(30,150))])
    for n,q in dict(l=(927,366),m=(1050,372),r=(1148,372),far=(1290,366),farlow=(1290,470)).items(): print('store',n,[lv('d3',V(*q),z).tolist()[:2] for z in(45,55,65)])
    s=B['way/606461832']
    for i in range(len(s)-1): print(i,s[i].round(1),[tuple(np.round(proj(CAM['d3'],np.array([[*s[i],z]]),WH['d3'])[0]/k).astype(int).tolist()) for z in(42,50,60,70)])
