import sys,numpy as np; sys.path.insert(0,'.'); sys.path.insert(0,'~/.cache/msa-diorama/lane-gyeongju/dg'); import land; from unproj import at,pr,x,y,z
rel=land.Relief(35.438805,127.828698,450,[],hill=True); H=lambda a,b:float(rel.at(a,b))
def hit(u,v,up=0):
    p0=np.array([x,y,z]); d=at(u,v,0)-p0
    for t in np.linspace(.02,1.3,2600):
        p=p0+d*t
        if p[2]<H(*p[:2])+up: return p.round(1)
for n,L in {'pavement':[(960,520),(1160,520),(1060,560),(1000,440),(1150,520)],'path':[(960,430),(1010,470),(1050,420)],'seok eave (up 3.2)':[(985,548,3.2),(1150,560,3.2)],'gold foot':[(250,500),(310,505)],'gold eave up 3':[(224,494,3),(306,495,3),(340,436,3),(260,434,3)],'cheong base':[(1700,450),(1760,500),(1810,490)],'cheong eave':[(1735,470,3),(1867,455,3),(1775,410,3)],'hedge':[(950,520),(1120,515)],'slope edge':[(1010,370),(1240,390),(1130,375)]}.items(): print(n,[tuple(map(float,hit(*p))) for p in L])
for x_ in(-236,-240,-245,-250,-255,-260,-265,-270,-275,-280,-290): print(x_,[round(H(x_,y_),1) for y_ in range(-100,-240,-10)])
