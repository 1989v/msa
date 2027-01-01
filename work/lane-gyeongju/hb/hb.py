"""region and site files of the beach: python hb.py (run in scripts/diorama)"""
import sys,os,json,math,re,copy,numpy as np; sys.path[:0]=['.',os.environ['S']+'/hb']
import land; from shapely.geometry import Polygon,LineString,Point,box as Box; from shapely.ops import unary_union,substring; from supertall import off
SID='tour-126081'; SS=json.load(open(f'../../public/dioramas/tours/{SID}.json')); o=SS['origin']; R_=450.; ex=json.load(open(os.environ['DIORAMA_OSMX']+f'/{SID}.json')); r2=lambda q:[[round(float(v),2) for v in p] for p in q]
hz=land.Relief(o['lat'],o['lon'],R_); Z0=hz.z0; E=lambda z:round(float(z)-Z0,2); DX,DY,ZL=787.0,172.7,7.81; DECK=3.75
works=[]; EMPTY=[]; SKIP=['way/474963879','way/627350922','way/1359976814','way/1359976815','way/1359976816','way/1359976817','way/1495778540']; PINS=[]; big=lambda p:max(getattr(p,'geoms',[p]),key=lambda g:g.area); mix=lambda a,b,t:a+(b-a)*t
hz.low=[]
def ccw(q): q=np.asarray(q,float); q=q[:-1] if np.allclose(q[0],q[-1]) else q; return q if Polygon(q).exterior.is_ccw else q[::-1]
def P0(id,name,make,x,y,z=0.,turn=0.,r=30.,**k): works.append({a:b for a,b in dict(id=id,name=name,make=make,at=[round(float(x),2),round(float(y),2)],turn=round(turn-90,2),clear=False,z=E(z),r=r,beyond=k.pop('beyond',1500),**k).items() if b is not None})
BL={b['osm'][4:]:np.array(b['ring']).reshape(-1,2)*[1,-1] for b in sorted(SS['buildings'],key=lambda b:Polygon(np.array(b['ring']).reshape(-1,2)).area)}; BI={b['osm'][4:]:b for b in SS['buildings']}
LL=json.load(open('../../public/dioramas/tours/tour-2668973.json')); BE={b['osm'][4:]:np.array(b['ring']).reshape(-1,2)*[1,-1]+[DX,DY] for b in LL['buildings']}; EI={b['osm'][4:]:b for b in LL['buildings']}
out_=lambda i:np.array(Polygon(ccw(BL[i] if i in BL and i not in('842313387','305381724') else BE[i])).simplify(.35).exterior.coords)[:-1]
BEACH=Polygon(next(a['ring'] for a in ex['areas'] if a['kind']=='beach') if np.ndim(next(a['ring'] for a in ex['areas'] if a['kind']=='beach')[0]) else np.array(next(a['ring'] for a in ex['areas'] if a['kind']=='beach')).reshape(-1,2)).buffer(0); SEA=big(unary_union([Polygon(q).buffer(0) for q in land.sea_side(ex['lines'],R_)])); bq=ccw(np.array(BEACH.exterior.coords))
iw,ie=[int(np.argmin(np.hypot(*(bq-p).T))) for p in((-532,-282.6),(875.5,5.0))]
def between(i,j): return bq[np.arange(i,i+((j-i)%len(bq))+1)%len(bq)]
back,front=between(ie,iw)[::-1],between(iw,ie)   # landward and seaward edge, both from west to east
B_,F_=LineString(back),LineString(front); PROM=np.array([p for p in back if p[0]>-462 and p[0]<404]+[tuple(B_.interpolate(B_.project(Point(x,59))).coords[0]) for x in(436.,470.)]); PL=LineString(PROM); print('walk',round(PL.length),PROM[0],PROM[-1])
# the edge of the water as photographs 86 and 156 show it: metres inland of the mapped edge, by distance along that edge from the west
OLD=F_; u_=np.arange(0,OLD.length,4.); a_=np.array([OLD.interpolate(u).coords[0] for u in u_]); inl=np.interp(u_,[100,120,150,168,176,178,181,183,188,193,201,213,236,294,413,550,700,870,1184,1300,1346,1480,1500],[0,-8,-9,-8,-6.5,-3.2,-.6,1.,2.,3.,4.2,3.8,3.,6.5,4.5,13,25,30,33,32,27,14,0]); from scipy.ndimage import gaussian_filter1d as soft
t_=soft(np.gradient(a_,axis=0),3.,axis=0); t_/=np.linalg.norm(t_,axis=1)[:,None]; n_in=np.c_[-t_[:,1],t_[:,0]]; w_=np.clip((u_-96)/20,0,1)[:,None]; front=np.array(a_*(1-w_)+(soft(a_,1.5,axis=0)+n_in*soft(inl,.8)[:,None])*w_); front=np.r_[front,[OLD.coords[-1]]]
F_=LineString(front); was=BEACH; BEACH=big(Polygon(np.r_[front,back[::-1]]).buffer(0)); SEA=big(unary_union([SEA,was.difference(BEACH)]).buffer(.05).difference(BEACH)); ULD=lambda u:F_.project(Point(OLD.interpolate(u).coords[0])); print('beach',round(was.area),'->',round(BEACH.area))
AQ=Polygon(np.array(next(a['ring'] for a in SS['areas'] if a['osm']=='way/593443367')).reshape(-1,2)*[1,-1]).buffer(0)
exec(open(os.environ['S']+'/hb/ground.py').read())
exec(open(os.environ['S']+'/hb/town.py').read())
exec(open(os.environ['S']+'/hb/shore.py').read())
exec(open(os.environ['S']+'/hb/far.py').read())
R=dict(name='해운대해수욕장',datum=True,origin=dict(lat=o['lat'],lon=o['lon']),skip=sorted(set(SKIP)),zones=[r2([(-3,-3),(3,-3),(3,3),(-3,3)])],style='sa',soil=False,face=0,pins=PINS,yard=[],hedges=[],height={'way/1033666300':4.6,'way/1565420131':5.2,'way/1565420132':4.2,'way/457668199':5.},facade={'way/1033666300':['shop',.72],'way/1565420131':['shop',.05],'way/1565420132':['shop',.72],'way/457668199':['shop',.72]},works=works,halls={})
json.dump(R,open('regions/haeundae-beach.json','w'),ensure_ascii=False); print(len(works),'works',len(json.dumps(R))//1000,'KB','pins',len(PINS))
s=dict(coast=True,empty=EMPTY,view=VIEW,**SITE); open(f'sites/{SID}.json','w').write('{\n'+',\n'.join(' '+json.dumps(k)+': '+json.dumps(v,ensure_ascii=False) for k,v in s.items())+'\n}\n')
