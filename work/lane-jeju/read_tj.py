import json,os,numpy as np
from shapely.geometry import LineString,Point
x=json.load(open(os.path.expanduser('~/.cache/msa-diorama/osmx/tour-126658.json'))); L=[l for l in x['lines'] if l['osm']=='way/299826742'][0]['line']; C=LineString(L)
isl=[l for l in x['lines'] if l['osm']=='way/707535671'][0]['line']
c=np.array([206.5,-188.]); h=.0863; f=1387; eye=2.; hor=1160
near=[p for p in L if abs(p[0])<450 and -330<p[1]<420]; print('coast',[(round(a),round(b)) for a,b in near]); print('islet',[(round(a),round(b)) for a,b in isl])
def ray(px): a=np.arctan((px-960)/f)+h; return np.array([np.sin(a),np.cos(a)]),np.cos(a-h)
def Z(px,row,d): return eye+(hor-row)*d*ray(px)[1]/f
if __name__=='__main__':
    for px,rows in((0,(660,860,1172)),(60,(650,905)),(180,(660,905)),(320,(715,925)),(400,(745,935)),(480,(780,945)),(520,(780,935)),(600,(790,935)),(700,(780,930)),(770,(790,895,930)),(850,(800,935)),(900,(810,1000)),(960,(815,985)),(1050,(870,975)),(1150,(880,972)),(1250,(890,985)),(1325,(890,985)),(1400,(930,995)),(1480,(930,1000)),(1600,(1010,)),(1700,(1085,))):
        u,k=ray(px); g=LineString([c,c+u*600]).intersection(C); D=sorted(Point(c).distance(p) for p in getattr(g,'geoms',[g]) if not p.is_empty); D=[v for v in D if v>10]
        if D: p=c+u*D[0]; print(px,'coast hit',round(D[0]),p.round(),'all',[round(v) for v in D[:4]],'z at coast',[round(Z(px,r,D[0]),1) for r in rows],'z +25m',[round(Z(px,r,D[0]+25),1) for r in rows])
