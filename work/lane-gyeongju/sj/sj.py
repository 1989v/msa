"""region and site files of the beach: python sj.py (run in scripts/diorama)"""
import sys,os,json,math,re,copy,numpy as np; H_=os.environ['S']+'/sj'; sys.path[:0]=['.',H_]
import land; from shapely.geometry import Polygon,LineString,Point,box as Box; from shapely.ops import unary_union,substring; from supertall import off
SID='tour-126080'; SS=json.load(open(f'../../public/dioramas/tours/{SID}.json')); o=SS['origin']; R_=450.; ex=json.load(open(os.environ['DIORAMA_OSMX']+f'/{SID}.json')); r2=lambda q:[[round(float(v),2) for v in p] for p in q]
hz=land.Relief(o['lat'],o['lon'],R_); Z0=hz.z0; E=lambda z:round(float(z)-Z0,2); DECK=3.75
works=[]; EMPTY=[]; SKIP=[]; PINS=[]; PLANT=[]; PINE=[]; big=lambda p:max(getattr(p,'geoms',[p]),key=lambda g:g.area); mix=lambda a,b,t:a+(b-a)*t
hz.low=[]
def ccw(q): q=np.asarray(q,float); q=q[:-1] if np.allclose(q[0],q[-1]) else q; return q if Polygon(q).exterior.is_ccw else q[::-1]
def P0(id,name,make,x,y,z=0.,turn=0.,r=30.,**k): works.append({a:b for a,b in dict(id=id,name=name,make=make,at=[round(float(x),2),round(float(y),2)],turn=round(turn-90,2),clear=False,z=E(z),r=r,beyond=k.pop('beyond',1500),**k).items() if b is not None})
BL={b['osm'][4:]:np.array(b['ring']).reshape(-1,2)*[1,-1] for b in sorted(SS['buildings'],key=lambda b:Polygon(np.array(b['ring']).reshape(-1,2)).area)}; BI={b['osm'][4:]:b for b in SS['buildings']}
WY={l['osm'][4:]:np.array(l['line']).reshape(-1,2)*[1,-1] for l in SS['paths']}; AR={a['osm']:Polygon(np.array(a['ring']).reshape(-1,2)*[1,-1]).buffer(0) for a in SS['areas']}
SEA=big(unary_union([Polygon(q).buffer(0) for q in land.sea_side(ex['lines'],R_)])); BEACH=Polygon(np.array(next(a['ring'] for a in ex['areas'] if a['kind']=='beach')).reshape(-1,2)).buffer(0); bq=ccw(np.array(BEACH.exterior.coords))
iw,ie=[int(np.argmin(np.hypot(*(bq-p).T))) for p in((-318,-390),(355,219))]
def between(i,j): return bq[np.arange(i,i+((j-i)%len(bq))+1)%len(bq)]
back,front=between(ie,iw)[::-1],between(iw,ie)   # landward and seaward edge, both from the south-west to the headland
B_,F_=LineString(back),LineString(front); PROM=np.array([p for p in back if p[1]>-300]); PL=LineString(PROM); print('walk',round(PL.length),PROM[0].round(),PROM[-1].round(),'shore',round(F_.length))
RD=np.r_[WY['1304768771'],WY['154253034'][1:]]; RW=LineString([p for p in RD]).simplify(.2)   # coast road from the south-west to the roundabout
CO=np.array(next(l['line'] for l in ex['lines'] if l['kind']=='coastline' and np.abs(np.array(l['line']).reshape(-1,2)-[444,73]).sum(1).min()<3)).reshape(-1,2)
rg=np.random.default_rng(7)
def off_(l,u,d): a=np.array(l.interpolate(u).coords[0]); b=np.array(l.interpolate(min(u+1.,l.length)).coords[0]) if u<l.length-1 else a+(a-np.array(l.interpolate(u-1.).coords[0])); t=(b-a)/np.linalg.norm(b-a); return a+np.array([-t[1],t[0]])*d,float(np.degrees(np.arctan2(t[1],t[0])))
def many(id,mk,A,key='at',cut=4,r=None,**kw):
    A=sorted(A,key=lambda a:a[0]+a[1]); m=max(1,min(cut,len(A)//3))
    for k in range(m): g=A[len(A)*k//m:len(A)*(k+1)//m]; c=np.mean([a[:2] for a in g],0); P0(f'{id}-{k+1}','',mk,*c,r=r or 6.,args={key:[[round(float(a[0]-c[0]),2),round(float(a[1]-c[1]),2),*[v if isinstance(v,str) else round(float(v),2) for v in a[2:]]] for a in g],**kw})
for f in ('ground','island','shore',*(x for x in ('rail','town','grounds','far') if os.path.exists(f'{H_}/{x}.py'))): exec(open(f'{H_}/{f}.py').read())
R=dict(name='송정해수욕장',datum=True,origin=dict(lat=o['lat'],lon=o['lon']),skip=sorted(set(SKIP)),zones=[r2([(-3,-3),(3,-3),(3,3),(-3,3)])],style='sa',soil=False,face=0,pins=PINS,yard=[],hedges=[],works=works,halls={})
json.dump(R,open('regions/songjeong.json','w'),ensure_ascii=False); print(len(works),'works',len(json.dumps(R))//1000,'KB','pins',len(PINS))
s=dict(coast=True,empty=EMPTY,view=VIEW,**SITE); open(f'sites/{SID}.json','w').write('{\n'+',\n'.join(' '+json.dumps(k)+': '+json.dumps(v,ensure_ascii=False) for k,v in s.items())+'\n}\n')
