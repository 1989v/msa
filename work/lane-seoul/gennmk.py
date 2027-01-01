"""region, site and landmark entries of the National Museum of Korea, from the frame of its front wall"""
import json,os,sys,numpy as np
from shapely.geometry import Polygon,box,Point,LineString
from shapely.affinity import affine_transform
from shapely.ops import unary_union
D='~/IdeaProjects/msa-diorama-seoul/portal-fe/'; SC=D+'scripts/diorama/'; sys.path.insert(0,SC)
import land
SID='tour-129703'; O=np.array([12.23,283.65]); X_=np.array([271.63-12.23,266.42-283.65]); X_/=np.linalg.norm(X_); Y_=np.array([-X_[1],X_[0]]); A=float(np.degrees(np.arctan2(X_[1],X_[0])))
U=5.2; LOW=.7; PROM=0.; WATER=-.72
G=lambda q:O+X_*q[0]+Y_*q[1]; L=lambda p:np.array([(np.asarray(p)-O)@X_,(np.asarray(p)-O)@Y_]); gl=lambda P:affine_transform(P,[X_[0],Y_[0],X_[1],Y_[1],*O])
r2=lambda P:[[round(float(x),2),round(float(y),2)] for x,y in P]; ring=lambda P:r2(np.array(P.exterior.coords)[:-1])
d=json.load(open(D+f'public/dioramas/tours/{SID}.json')); xy=lambda r:np.array(r,float).reshape(-1,2)*[1,-1]
AREA={a['osm']:Polygon(xy(a['ring'])).buffer(0) for a in d['areas'] if len(a['ring'])>6}; BLD={b['osm']:Polygon(xy(b['ring'])).buffer(0) for b in d['buildings']}
pond=AREA['relation/5685380']; pond=Polygon(pond.exterior).buffer(2).buffer(-2); isle=AREA['way/382079364'].buffer(3,join_style='round').buffer(-3).buffer(.6)
# the upper plaza, in the frame of the wall: ivy wall and steps on its south side, terrace front of the west wing
EDGE=np.array([(6.3,-52.4),(68.,-46.2),(72.,-48.3),(152.,-40.8)]); PL=[(-96.,-29.),(0.,-29.),(-1.5,-40.5),*map(tuple,EDGE),(156.,-33.),(290.,-20.),(297.,-2.),(297.,112.),(-112.,112.),(-112.,16.),(-96.,16.)]
up=gl(Polygon(PL)); cliff=gl(LineString([(-96.,16.),(-96.,-29.),(0.,-29.),(-1.5,-40.5),*map(tuple,EDGE)]))
rel=land.Relief(d['origin']['lat'] if isinstance(d['origin'],dict) else d['origin'][0],d['origin']['lon'] if isinstance(d['origin'],dict) else d['origin'][1],450.)
pins=[]
for x in np.arange(-150-12*3,420,12.):
    for y in np.arange(30,450,12.):
        p=Point(x,y); u,v=L((x,y)); n=float(rel.at(x,y)); dp=pond.distance(p); dc=cliff.distance(p); inside=up.contains(p)
        if inside: z=LOW-.05 if dc<17 else U-.06
        else:
            z=n
            if u<66 and v<-20 and y>95 and x>-150: w=np.clip((x+150)/30,0,1)*np.clip((y-60)/40,0,1); z=n*(1-w)+LOW*w
            if u>=66 and v<0 and v>-60: w=np.clip((u-118)/40,0,1); z=LOW+(U-.06-LOW)*w
            elif u>=66 and v<=-60: w=np.clip((dp-16)/55,0,1); w=w*w*(3-2*w); z=PROM+(max(n,1.)-PROM)*w
            if dp<14: z=PROM+(.35 if v>-90 and dp>7 and u<60 else 0)
            if not inside and up.distance(p)<26 and (v>0 or u>200): w=np.clip((up.distance(p)-13)/13,0,1); z=(U-.06)*(1-w)+n*w
        if isle.contains(p) or isle.distance(p)<9 and pond.contains(p): z=.15
        if abs(z-n)>.04: pins.append([float(x),float(y),round(float(z),2)])
print('pins',len(pins))
inner=unary_union([gl(box(-114,-130,300,114)),box(-140,95,110,260)])
PATHS=[p['osm'] for p in d['paths'] if p.get('osm') and (lambda q:LineString(q).intersection(inner).length>.45*LineString(q).length)(xy(p['line']))]; print('paths',len(PATHS))
region={"name":"국립중앙박물관","origin":{"lat":rel.lat,"lon":rel.lon},"zones":[ring(gl(box(-112,-50,296,112)))],"only":["-"],"skip":["relation/5685380","way/382079364","way/168364800","way/382079395","way/382079397","way/382079399","way/1591327876","way/1591327875","way/1591327878","way/1136701068","way/1214947852"],"style":"gung","soil":False,"face":-94,"pins":pins,"height":{"way/306203111":4.2,"way/307680462":17.,"way/680353177":9.},"facade":{"way/307680462":["glass",.35],"way/680353177":["glass",.2]},"decks":[{"ring":ring(up),"z":U-.02,"wall":"none"}],"channels":[{"ring":ring(pond.simplify(.12)),"holes":[ring(isle.simplify(.1))],"top":WATER,"depth":.7}]}
json.dump(region,open(SC+'regions/museum-yongsan.json','w'),ensure_ascii=False,indent=1)
B=lambda x0,y0,x1,y1:r2([G(q) for q in((x0,y0),(x1,y0),(x1,y1),(x0,y1))])
BEDS=[]; PLANT=[]
V=lambda e,t:[round(float(v),1) for v in(*G(e[:2]),e[2]+U,*G(t[:2]),t[2]+U)]
site={"main":"nmk","skip":PATHS,"empty":[ring(gl(box(-112,-62,298,112)))],"view":V((-22,-176,6.),(62,-10,8)),"hour":10.6,"beds":BEDS,"plant":PLANT}
json.dump(site,open(SC+f'sites/{SID}.json','w'),ensure_ascii=False,indent=1)
def e(id,name,make,args={},p=(0,0),z=0.,turn=0.,**k): q=G(p); return {"id":id,"name":name,"make":make,"from":[SID,round(float(q[0]),2),round(float(q[1]),2)],"face":round(-90+A+turn,2),"args":args,"z":round(U+z,2),**k}
ENT=[e("nmk","국립중앙박물관","museumyard",skip=["way/168364800"],r=170,note="벽과 통창, 계단, 유리 벽의 자리와 높이는 방문객 사진 열세 장의 시점을 함께 풀어 읽었다. 지붕과 북쪽 면은 지도의 윤곽에서 추정했다"),e("nmk-west","국립중앙박물관 서관","museumwest",clear=False,r=60),e("nmk-east","국립중앙박물관 동관","museumeast",clear=False,r=110)]
try: import genextra; ENT+=genextra.entries(globals())
except ImportError: pass
def write():
    f=SC+'landmarks.json'; T=open(f).read().split('\n'); i=next(i for i,l in enumerate(T) if '"id": "nmk"' in l); T=[l for l in T if '"id": "nmk' not in l]; T[i:i]=[json.dumps(x,ensure_ascii=False)+',' for x in ENT]; json.loads('\n'.join(T)); open(f,'w').write('\n'.join(T))
write()
