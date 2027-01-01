import sys,os,json; sys.path.insert(0,os.path.expanduser('~/.cache/msa-diorama/lane-jeju')); import dem,numpy as np,land
from shapely.geometry import LineString,Polygon
s,d,x=dem.place('tour-126435'); rel=land.Relief(d['origin']['lat'],d['origin']['lon'],450,hill=True); z0=99.9
q=np.array([a for a in x['areas'] if a['osm']=='way/351324682'][0]['ring']); q=q[(q[:,0]>-400)]; E=Polygon(q).exterior; c=np.array([70.,20.]); out=[]
own={127.5:335,135:330,142.5:325,150:335,157.5:385,165:430}
from scipy.ndimage import gaussian_filter1d
RR=[]
def calc(k,rr=None):
    A=k*7.5; e=np.array([np.cos(np.radians(A)),np.sin(np.radians(A))]); r=np.arange(150,420,5.); h=rel.raw(c[0]+e[0]*r,c[1]+e[1]*r)
    if A in own: rf=own[A]
    else: g=LineString([c+e*150,c+e*600]).intersection(E); pts=[p for p in getattr(g,'geoms',[g])]; rf=min(np.hypot(p.x-c[0],p.y-c[1]) for p in pts); 
    if A in(112.5,120): rf=365
    sea=A not in own; zf=0. if sea else float(rel.raw(*(c+e*rf)))
    i=int(h.argmax()); top=float(h[i]); z=top+max(0,top-85)*.25+4; rr=(r[i] if A in own or 170<A<212 else rf-22-.30*z) if rr is None else rr
    if len(RR)<48: RR.append(rr); return
    west=120<A<175; st=.95 if sea and not 170<A<215 else (.62 if A<155 else .45) if not sea else .66 if A<240 else .8
    w=np.interp(A,[0,40,75,100,200,240,280,320,360],[.35,.5,.8,1,1,.7,.45,.4,.35]); ri=rr-np.interp(w,[.35,1],[24,40]); zi=min(float(rel.raw(*(c+e*ri)))-np.interp(w,[.35,1],[2,9]),z-6)
    out.append([*(c+e*rr).round(1),round(z-z0,1),*(c+e*rf).round(1),round(zf-z0,1),st,*(c+e*ri).round(1),round(zi-z0,1),round(float(np.interp(w,[.35,1],[.35,.8])),2),round(float(w)*(.35 if A==150 else 1),2)]); print(A,round(rr),round(rf),round(top),round(z),round(zf),round(ri),round(zi))
[calc(k) for k in range(48)]; sm=gaussian_filter1d(np.array(RR),1.,mode='wrap'); sm[18:23]=[256,263,266,262,258]; sm[17]=258; sm[23]=254; [calc(k,sm[k]) for k in range(48)]
json.dump([[float(v) for v in r] for r in out],open(os.path.expanduser('~/.cache/msa-diorama/lane-jeju/ilch-ring.json'),'w'))

from shapely.geometry import box
from shapely.ops import unary_union
F=Polygon([[r[3],r[4]] for r in out]).buffer(1.5); sea=unary_union([Polygon(q).buffer(0) for q in land.sea_side(x['lines'],450)]); L=box(-448,-448,448,448).difference(sea).difference(F)
bare=unary_union([Polygon(a['ring']).buffer(0) for a in x['areas'] if a['kind']=='bare_rock']); L=L.intersection(box(-345,-400,400,60)).difference(bare).buffer(-1.5).buffer(1.5)
R=[np.array(p.simplify(1.5).exterior.coords).round(1).tolist()[:-1] for p in getattr(L,'geoms',[L]) if p.area>250]; json.dump(R,open(os.path.expanduser('~/.cache/msa-diorama/lane-jeju/ilch-reef.json'),'w')); print([len(r) for r in R],[round(p.area) for p in getattr(L,'geoms',[L])])
