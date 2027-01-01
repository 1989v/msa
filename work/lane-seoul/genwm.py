"""region, site and landmark entries of the war memorial, from one local frame"""
import json,os,numpy as np
from shapely.geometry import Polygon,box,Point
from shapely.affinity import affine_transform
from shapely.ops import unary_union
D='~/IdeaProjects/msa-diorama-seoul/portal-fe/'; SC=D+'scripts/diorama/'
a=np.radians(2.2); O=np.array([-113.5,-85.]); X_=np.array([np.cos(a),np.sin(a)]); Y_=np.array([-np.sin(a),np.cos(a)]); G=lambda q:O+X_*q[0]+Y_*q[1]; L=lambda p:np.array([(np.asarray(p)-O)@X_,(np.asarray(p)-O)@Y_]); Z0=-3.2
gl=lambda P:affine_transform(P,[X_[0],Y_[0],X_[1],Y_[1],*O]); r1=lambda P:[[round(float(x),2),round(float(y),2)] for x,y in P]; ring=lambda P:r1(np.array(P.exterior.coords)[:-1])
d=json.load(open(D+'public/dioramas/tours/tour-130431.json')); A={x['osm']:Polygon(np.array(x['ring'],float).reshape(-1,2)*[1,-1]).buffer(0) for x in d['areas'] if len(x['ring'])>2}
C=Point(0,-53.5); under=gl(box(-72,-124,72,-72).difference(C.buffer(52,64))); pond=unary_union([A['way/229995724'],A['way/378466667'],under]).buffer(.6,join_style='mitre').buffer(-.6,join_style='mitre').simplify(.15); pond=max(getattr(pond,'geoms',[pond]),key=lambda p:p.area); print('pond',pond.area,len(pond.interiors),len(pond.exterior.coords))
pins=[]
for x in np.arange(-6-12*18,60,12.):
    for y in np.arange(-6-12*25,40,12.):
        u,v=L((x,y)); dp=pond.distance(Point(x,y)); low=-3.34
        if -188<v<-1 and abs(u)<66 or (v<-95 and v>-188 and abs(u)<110): z=low
        elif -1<=v<60 and abs(u)<80: z=-2.4
        elif dp<30 and v<-1: w=np.clip((v+96)/40,0,1); z=low+(-1.14-low)*w
        else: continue
        pins.append([float(x),float(y),round(float(z),2)])
json.dump({"name":"전쟁기념관","origin":{"lat":d['origin']['lat'],"lon":d['origin']['lon']} if isinstance(d['origin'],dict) else {"lat":d['origin'][0],"lon":d['origin'][1]},"zones":[ring(gl(box(-80,-131,80,0)))],"only":["-"],"skip":["way/229995724","way/378466667"],"style":"gung","soil":False,"face":-88,"pins":pins,"channels":[{"ring":ring(pond),"top":-4.0,"depth":.66}]},open(SC+'regions/war-memorial.json','w'),ensure_ascii=False,indent=1)
V=lambda e,t:[round(float(v),1) for v in(*G(e[:2]),e[2]+Z0,*G(t[:2]),t[2]+Z0)]
site={"main":"war-memorial","skip":["way/229995726","way/229995728"],"empty":[ring(gl(box(-62,-129,62,0)))],"view":V((-34,-160,17),(2,-50,7)),"hour":10.6,"beds":[{"ring":ring(gl(box(-62,-153,62,-125.4))),"mat":"whitesett"},{"ring":ring(gl(box(-62,-186,62,-153))),"mat":"plazastone"}]}
old=json.load(open(SC+'sites/tour-130431.json')) if os.path.exists(SC+'sites/tour-130431.json') else {}
site.update({k:v for k,v in old.items() if k in('plant','hour')}); json.dump(site,open(SC+'sites/tour-130431.json','w'),ensure_ascii=False,indent=1)
def e(id,name,make,args={},at=(0,0),clear=None,r=None,turn=0,z=0.,**k):
    p=G(at); o={"id":id,"name":name,"make":make,"from":["tour-130431",round(float(p[0]),2),round(float(p[1]),2)],"face":round(-87.8+turn,1),"args":args,"z":round(Z0+z,2)}; clear is False and o.update(clear=False); r and o.update(r=r); o.update(k); return o
ENT=[e("war-memorial","전쟁기념관","hall625",skip=["way/229891120"],note="정면의 너비와 높이, 창과 차양의 자리는 방문객 사진 세 장의 시점을 풀어 읽었다. 지붕과 뒤쪽은 지도의 윤곽에서 추정했다"),
 e("war-memorial-gallery-east","전사자명비","namesgallery",{"s":1},clear=False),e("war-memorial-gallery-west","전사자명비","namesgallery",{"s":-1},clear=False),
 e("war-memorial-plaza","평화광장","warplaza",clear=False)]
def write(extra=()):
    f=SC+'landmarks.json'; T=open(f).read().split('\n'); i=next(i for i,l in enumerate(T) if '"id": "war-memorial"' in l); T=[l for l in T if '"id": "war-memorial' not in l]; S_=[json.dumps(x,ensure_ascii=False)+',' for x in [*ENT,*extra]]; T[i:i]=['  '+s if T[1].startswith('  ') else s for s in S_]; json.loads('\n'.join(T)); open(f,'w').write('\n'.join(T))
if __name__=='__main__': write()
