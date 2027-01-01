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
gz=lambda y:float(np.interp(y,[-181,-135],[-3.34,-1.14]))
pins=[]
for x in np.arange(-6-12*18,60,12.):
    for y in np.arange(-6-12*25,40,12.):
        u,v=L((x,y)); dp=pond.distance(Point(x,y)); low=-3.34
        if -188<v<-1 and abs(u)<66 or (v<-95 and v>-188 and abs(u)<110): z=low
        elif -1<=v<60 and abs(u)<80: z=-2.4
        elif dp<30 and v<-1: w=np.clip((v+96)/40,0,1); z=low+(-1.14-low)*w
        elif -24<=x<=50 and -215<y<-58: z=gz(y)
        elif -212<x<48 and -275<y<=-205: z=low
        else: continue
        pins.append([float(x),float(y),round(float(z),2)])
HEDGE=[{"line":[[x,y] for x,y in l],"w":.9,"h":.75} for l in ([(-16.8,-205.2),(3.2,-205.2),(3.2,-183.2)],[(3.2,-177.3),(3.2,-137.7)],[(3.2,-131.8),(3.2,-108.2)],[(3.2,-101.8),(3.2,-73.7)],[(43,-205.2),(12.3,-205.2),(12.3,-176.8)],[(12.3,-172.3),(12.3,-128.8)],[(12.3,-124.3),(12.3,-64.8)],[(-16.8,-205.2),(-16.8,-183.2)])]; EAST_=[b for b in d["buildings"] if (lambda c:60<c[0]<330 and -330<c[1]<60)(np.array(b["ring"],float).reshape(-1,2).mean(0)*[1,-1])]; print("east",len(EAST_))
json.dump({"name":"전쟁기념관","origin":{"lat":d['origin']['lat'],"lon":d['origin']['lon']} if isinstance(d['origin'],dict) else {"lat":d['origin'][0],"lon":d['origin'][1]},"zones":[ring(gl(box(-80,-131,80,0)))],"only":["-"],"skip":["way/229995724","way/378466667"],"style":"gung","soil":False,"face":-88,"pins":pins,"height":{b["osm"]:7.5 for b in EAST_},"facade":{b["osm"]:["brick",[.13,.27,.41][i%3]] for i,b in enumerate(EAST_)},"channels":[{"ring":ring(pond),"top":-4.0,"depth":.66}]},open(SC+'regions/war-memorial.json','w'),ensure_ascii=False,indent=1)
V=lambda e,t:[round(float(v),1) for v in(*G(e[:2]),e[2]+Z0,*G(t[:2]),t[2]+Z0)]
B=lambda x0,y0,x1,y1:[[x0,y0],[x1,y0],[x1,y1],[x0,y1]]; oval=next(ring(Polygon(np.array(x['ring'],float).reshape(-1,2)*[1,-1])) for x in d['areas'] if x['osm']=='way/363982574')
BEDS=[{"ring":oval,"mat":"plazastone"}]
WEST=[(-178,-137),(-132.5,-107.5),(-102.5,-73)]; BEDS+=[{"ring":B(-17.5,-206,4,-182.5),"mat":"lawn"}]+[{"ring":B(-17.5,a,4,b),"mat":"lawn"} for a,b in WEST]+[{"ring":B(11.5,a,44,b),"mat":"lawn"} for a,b in((-206,-176),(-173,-128),(-125,-64))]
BEDS+=[{"ring":r,"mat":"lawn"} for r in([[-203,-217],[-203,-229],[-160,-227],[-135,-223.5],[-131,-217]],[[-94,-216],[-90,-222.5],[-45,-219.5],[-24,-219],[-24,-213]],[[-38,-262],[-40,-247],[-28,-236],[-10,-224],[42,-222],[42,-259]],[[-216,-231],[-184,-231],[-172,-250],[-190,-271],[-214,-271]])]
def apart(B_):
    out=[]; used=None
    for b in B_[::-1]:
        p=Polygon(b['ring']).buffer(0); q=p if used is None else p.difference(used.buffer(.02,join_style='mitre')); used=p if used is None else used.union(p)
        todo=[x for x in getattr(q,'geoms',[q])]
        while todo:
            x=todo.pop()
            if x.geom_type!='Polygon' or x.area<1.: continue
            if x.interiors: c=Polygon(x.interiors[0]).centroid.x; m=x.bounds; todo+=[g for side_ in(box(m[0]-1,m[1]-1,c,m[3]+1),box(c,m[1]-1,m[2]+1,m[3]+1)) for g in [x.intersection(side_)] for g in getattr(g,'geoms',[g])]
            else: out.append({"ring":ring(x.simplify(.02)),"mat":b['mat']})
    return out[::-1]
BEDS=apart(BEDS); print('beds',len(BEDS))
R_=lambda a,b,w:(lambda a,b:(lambda q:[list(a+q),list(b+q),list(b-q),list(a-q)])(np.array([a[1]-b[1],b[0]-a[0]])/np.linalg.norm(b-a)*w))(np.array(a,float),np.array(b,float))
LINES=[((-16,-209.),(46,-207.3)),((7.7,-206),(7.7,-62))]+[((-18.9,y),(-17.7,y)) for y in(-200,-180,-160,-140,-120,-100,-80)]+[((4.2,y),(7.2,y)) for y in(-195,-180,-165,-150,-135,-120,-105,-90,-75)]+[((8.2,y),(11.3,y)) for y in(-195,-180,-165,-150,-135,-120,-105,-90,-75)]
OV=Polygon(oval).buffer(1.5); ST=[OV.intersection(Polygon(R_((x,-225),(x+1.1,-262),.24))) for x in np.arange(-116-3.75*9,-64,3.75)]; BEDS+=[{"ring":ring(q),"mat":"darkgranite","sharp":1,"up":.165} for q in ST if q.geom_type=='Polygon' and q.area>.5]
BEDS+=[{"ring":R_(a,b,.28),"mat":"darkgranite","sharp":1} for a,b in LINES]
INNER=[p["osm"] for p in d["paths"] if (lambda q:((q[:,0]>-216)&(q[:,0]<49)&(q[:,1]<-58)&(q[:,1]>-262)).mean()>.3)(np.array(p["line"],float).reshape(-1,2)*[1,-1]) and p.get("osm")]; print("inner",len(INNER))
PINE=[G(q) for s in(-1,1) for q in((s*51.,-70.),(s*48.5,-76.),(s*45.,-83.),(s*39.,-90.))]; r_=np.random.default_rng(5)
PLANT=[[round(float(x),1),round(float(y),1),"pine",.55] for x,y in PINE]+[[round(x+r_.uniform(-1,1),1),round(-226+abs(x+108)*-.01+r_.uniform(0,4),1),"pine",round(r_.uniform(.75,1.05),2)] for x in(-199,-193,-186,-180,-173,-166,-160,-60,-54,-47,-41,-34)]
PLANT+=[[x,y,"broadleaved" if i%3 else "pine",round(z*.095,2)] for i,(x,y,z) in enumerate(((-213,-262,8),(-206,-269,7),(-213,-237,8),(-186,-268,7),(-214,-249,9),(-33,-256,8),(-25,-243,7),(0,-250,9),(15,-241,8),(30,-230,8),(36,-252,9),(10,-227,7),(-18,-257,8),(24,-257,8)))]
site={"main":"war-memorial","skip":["way/229995726","way/229995728","way/229995732","way/229891122","way/229995740","way/229995737",*INNER],"empty":[ring(gl(box(-62,-129,62,0))),[[-206,-64],[-206,-214],[-232,-216],[-222,-262],[-222,-286],[46,-276],[47,-60],[47,50],[-36,50],[-36,-64]]],"view":V((-34,-160,17),(2,-50,7)),"hour":10.6,"beds":BEDS,"plant":PLANT}
old=json.load(open(SC+'sites/tour-130431.json')) if os.path.exists(SC+'sites/tour-130431.json') else {}
site.update({k:v for k,v in old.items() if k in('hour')}); json.dump(site,open(SC+'sites/tour-130431.json','w'),ensure_ascii=False,indent=1)
def e(id,name,make,args={},at=(0,0),clear=None,r=None,turn=0,z=0.,**k):
    p=G(at); o={"id":id,"name":name,"make":make,"from":["tour-130431",round(float(p[0]),2),round(float(p[1]),2)],"face":round(-87.8+turn,1),"args":args,"z":round(Z0+z,2)}; clear is False and o.update(clear=False); r and o.update(r=r); o.update(k); return o
ENT=[e("war-memorial","전쟁기념관","hall625",skip=["way/229891120"],note="정면의 너비와 높이, 창과 차양의 자리는 방문객 사진 세 장의 시점을 풀어 읽었다. 지붕과 뒤쪽은 지도의 윤곽에서 추정했다"),
 e("war-memorial-gallery-east","전사자명비","namesgallery",{"s":1},clear=False),e("war-memorial-gallery-west","전사자명비","namesgallery",{"s":-1},clear=False),
 e("war-memorial-plaza","평화광장","warplaza",clear=False)]
def f(id,name,make,x,y,turn,z=None,args={},**k):
    """a piece at a point of the map, its front turned to `turn` degrees (0 east, -90 south)"""
    return {"id":"war-memorial-"+id,"name":name,"make":make,"from":["tour-130431",x,y],"face":turn,"args":args,"z":round((gz(y) if z is None else z)+.14,2),"clear":False,**k}
dense=lambda l:[(a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t) for a,b in zip(l[:-1],l[1:]) for t in np.linspace(0,1,5)[:-1]]+[tuple(l[-1])]
K=['tank','heavy','light','carrier']; PARK=[]
for row,(a,b) in enumerate(WEST):
    n=int((b-a-4)/6.6)+1
    for i in range(n):
        for c,x in enumerate((-12.2,-1.2)): y=a+4.6+i*6.6; PARK.append([(['howitzer','fieldgun','howitzer','mortar'][(i+c)%4] if (row+i)%3==2 else K[(i*3+c+row)%4]),x,round(y,1),round(gz(y)+.14+Z0*0,2),round(-90+90,0)])
PARK=[[k,round(x+6.7,2),round(y+120,2),round(z-(gz(-120)+.14),2),a] for k,x,y,z,a in PARK]
ENT+=[f("tower","6·25탑","splitsword",-107.9,-242.5,-88,-3.34),f("brothers","형제의 상","brothers",-199.8,-250,-60,-3.34,r=12),f("sign","","warpylon",-187,-273.2,-112,-3.52),f("boat","참수리 357호정","boat357",-28.9,-182.2,-92,-4.14),
 f("commando","","commando",27,-191,180,r=18),f("bomber","","stratofortress",27.5,-154,222,r=32),f("provider","","provider",28,-110,180,r=18),f("skymaster","","skymaster",29,-82,180,r=20),f("tweet","","tweet",-7,-199,-90,r=7),f("freedom","","freedomjet",-7,-188.5,180,r=9),
 f("armour","","armourpark",-6.7,-120,-90,args={"at":PARK,"hedges":[[[round(x+6.7,2),round(y+120,2),round(float(gz(y)-gz(-120)),2)] for x,y in dense(h["line"])] for h in HEDGE]},r=60)]
def write(extra=()):
    f=SC+'landmarks.json'; T=open(f).read().split('\n'); i=next(i for i,l in enumerate(T) if '"id": "war-memorial"' in l); T=[l for l in T if '"id": "war-memorial' not in l]; S_=[json.dumps(x,ensure_ascii=False)+',' for x in [*ENT,*extra]]; T[i:i]=['  '+s if T[1].startswith('  ') else s for s in S_]; json.loads('\n'.join(T)); open(f,'w').write('\n'.join(T))
if __name__=='__main__': write()
