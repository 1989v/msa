"""front row from south-west to north-east with a plan to read styles from"""
import json,os,numpy as np
from PIL import Image,ImageDraw
from shapely.geometry import Polygon,Point,LineString
S=os.environ['S']+'/ga/'; m=json.load(open(S+'more.json')); ex=json.load(open(os.environ['DIORAMA_OSMX']+'/tour-126078.json'))
BEACH=Polygon([(x,-y) for x,y in next(a['ring'] for a in ex['areas'] if a['osm']=='way/107642460')]) if False else Polygon(next(a['ring'] for a in ex['areas'] if a['osm']=='way/107642460')).buffer(0)
C=np.array([-200.,250.]); out=[]
for b in m['buildings']:
    q=Polygon([(x,-y) for x,y in b['ring']]).buffer(0); d=q.distance(BEACH)
    if q.area<40 or d>95: continue
    c=q.centroid; r=q.minimum_rotated_rectangle.exterior.coords; e=sorted((np.hypot(r[1][0]-r[0][0],r[1][1]-r[0][1]),np.hypot(r[2][0]-r[1][0],r[2][1]-r[1][1])))
    sight=LineString([c,BEACH.exterior.interpolate(BEACH.exterior.project(c))]); hid=sum(Polygon([(x,-y) for x,y in o['ring']]).buffer(0).buffer(-1).intersects(sight) for o in m['buildings'] if o is not b)
    if hid: continue
    out.append((np.arctan2(c.y-C[1],c.x-C[0]),b['osm'][4:],round(c.x),round(c.y),round(e[1]),round(e[0]),b.get('building:levels',''),b['kind'],round(d)))
out.sort(key=lambda t:-(t[0]%(2*np.pi)))
print(len(out)); [print(k,*t[1:]) for k,t in enumerate(out)]
