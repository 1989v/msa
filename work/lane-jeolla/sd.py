import sys,os,json,math; S_=os.environ['S']; sys.path.insert(0,os.path.expanduser('~/.cache/msa-diorama/lane-jeju')); from lib import *; sys.path.insert(0,os.getcwd())
import numpy as np; from shapely.geometry import Polygon,LineString,Point,box; from shapely.ops import unary_union
sid='tour-2465107'; LAT,LON=37.3929,126.6383; R=620.; EST='윤곽은 지도와 항공 사진, 높이는 지도와 사진 비례'
T0=json.load(open(f'../../public/dioramas/tours/{sid}.json')); LAT,LON=T0['origin']['lat'],T0['origin']['lon']
O=json.load(open(S_+'/sd/osm.json')); W={w['id']:w for w in O['ways']}; W.update({int(k):dict(id=int(k),t={},q=v) for k,v in O['bare'].items()}); Q=lambda i:[tuple(p) for p in W[i]['q'][:-1]]; way=lambda *i:[f'way/{k}' for k in i]
rel=lambda P,c:[[round(float(a[0]-c[0]),2),round(float(a[1]-c[1]),2),*[round(float(v),2) for v in a[2:]]] for a in P]; mean=lambda q:tuple(np.mean(np.asarray(q,float)[:,:2],0))
def it(id_,c,make,r,args=None,turn=-90,name='',note=EST,z=0,**k): put(sid,*c,dict(id=id_,name=name,make=make,z=z,r=r,keep=1,clear=False,turn=turn,note=note,**({'args':args} if args else {}),**k))
def boxed(q,k):
    """middle, width, depth and facing of a four-cornered outline whose front is the side from corner k to the next"""
    q=np.asarray(q,float); a,b,c=q[k],q[(k+1)%4],q[(k+2)%4]; m=q.mean(0); f=(a+b)/2-m; return tuple(m),float(np.linalg.norm(b-a)),float(np.linalg.norm(c-b)),math.degrees(math.atan2(f[1],f[0]))
# ---- towers
SHAPE=dict(a=dict(name='CENTRAL PARK II'),b=dict(left=[[0,0],[.37,.8],[.72,.3],[1,3.2]],right=[[0,0],[.37,-.6],[.72,.8],[1,2.]]),c=dict(left=[[0,0],[.37,.6],[.72,2.2],[1,-.6]],right=[[0,0],[.40,.8],[.72,-1.8],[1,-3.]]))
for n,i,k,h in(('a',314950390,2,175.),('b',314950392,0,153.),('c',314950389,0,153.)):
    c,w,d,f=boxed(Q(i),k); it(f'sd-park-{n}',c,'parktower',30,dict(w=round(w,1),d=round(d,1),h=h,**SHAPE[n]),turn=round(f,1),name='더샵 센트럴파크 II',skip=way(i))
for n,i,low in(('a',314997447,1),('b',314997449,0),('c',314997451,0)):
    q=Q(i); c=mean(q); a=dict(ring=rel(q if not low else [(-54,369),(-32,352),(-12,377),(-34,394)],c),h=163. if n=='c' else 161.)
    if low: a['low']=dict(ring=rel([(-73,384),(-54,369),(-47,378),(-66,394)],c),h=146.)
    it(f'sd-wave-{n}',c,'wavetower',34,a,name='더샵 센트럴파크 I',skip=way(i))
it('sd-posco',(524.,-404.),'tritower',42,turn=140.5,name='포스코타워-송도',note='높이 305 m 는 지도, 모양은 사진과 지도 윤곽',skip=way(312895052))
# ---- the canal
CANAL=Polygon([tuple(p) for p in W[313791150]['q']]); HOLES=[Polygon(W[i]['q']) for i in(1035290548,1035290550,1035290551,1035290549,1035290547)]; WATER=CANAL.buffer(0).intersection(box(-R+8,-R+8,R-8,R-8)); WATER=max(getattr(WATER,'geoms',[WATER]),key=lambda g:g.area); print('canal',round(WATER.area))
CH=[dict(ring=[[round(x,2),round(y,2)] for x,y in WATER.simplify(.15).exterior.coords[:-1]],holes=[[[round(x,2),round(y,2)] for x,y in h.simplify(.1).exterior.coords[:-1]] for h in HOLES if h.area>6],depth=1.15)]
# ---- the town beyond what the map record holds
have={b['osm'] for b in T0['buildings']}|{p['osm'] for p in T0['paths']}; more=dict(buildings=[],paths=[],areas=[]); BOX=box(-R,-R,R,R); CORE=box(-450,-450,450,450); flat=lambda q:[round(float(v),2) for x,y in q for v in(x,-y)]
num=lambda v:float(''.join(ch for ch in str(v) if ch.isdigit() or ch=='.') or 0)
for w in O['ways']:
    t=w['t']; o=f"way/{w['id']}"
    if 'building' in t and len(w['q'])>3:
        p=Polygon(w['q']).buffer(0)
        if p.is_empty or not BOX.contains(p.centroid) or CORE.covers(p): continue
        q=max(getattr(p,'geoms',[p]),key=lambda g:g.area); e=dict(ring=flat(q.exterior.coords),osm=o,kind=t['building']); h=num(t.get('height','')); l=num(t.get('building:levels','')); h and e.update(height=h); l and e.update(levels=l); t.get('name') and e.update(name=t['name']); more['buildings'].append(e)
    elif 'highway' in t and t['highway'] not in('construction','proposed','platform','corridor'):
        g=LineString(w['q']).intersection(BOX).difference(CORE)
        for s in getattr(g,'geoms',[g]):
            if s.geom_type=='LineString' and s.length>3: more['paths'].append(dict(line=flat(s.coords),kind=t['highway'],osm=o,**({'name':t['name']} if 'name' in t else {})))
drop={e['osm'] for e in more['buildings']}; print({k:len(v) for k,v in more.items()})
REG=dict(name='송도 센트럴파크',origin=dict(lat=LAT,lon=LON),zones=[[[-3.,-3.],[3.,-3.],[3.,3.],[-3.,3.]]],style='sa',soil=False,face=0,channels=CH,bank=0.,skip=['relation/18142289']); dump(REG,'regions/songdo.json')
VIEW=[-330.,334.,128.,-46.,57.,46.]
site=dict(main='sd-park-a',dist=560,view=VIEW,radius=R,more=more,infill=False,fresh=True,turf=True,pine=.35)
dump(site,f'sites/{sid}.json'); print('ok')
