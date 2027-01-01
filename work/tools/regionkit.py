import sys,json,numpy as np; sys.path.insert(0,__file__.rsplit('/',1)[0])
from cdg import dump
def frame(C,F):
    f=np.array([np.cos(np.radians(F)),np.sin(np.radians(F))]); u=np.array([-f[1],f[0]]); return lambda a,b:[round(float(v),2) for v in np.array(C)+u*a+f*b]
def ring(at,a0,a1,b0,b1): return [at(a0,b1),at(a1,b1),at(a1,b0),at(a0,b0)]
def save(name,file,D):
    D=D if isinstance(D,list) else [D]; open(f'regions/{file}.json','w').write(dump(D[0]) if len(D)==1 else json.dumps(D,ensure_ascii=False,indent=1)); json.load(open(f'regions/{file}.json'))
    r=json.load(open('regions/heritage.json')); r=[x for x in r if x['name']!=name]; open('regions/heritage.json','w').write(json.dumps(r,ensure_ascii=False,indent=1))
def cut(site,osm,parts):
    """pieces of a footprint as extra rects: shares of its long axis and of its depth. The axis points east (or north), the depth runs to its left"""
    import cv2; d=json.load(open(f'../../public/dioramas/tours/{site}.json')); q=np.array(next(b['ring'] for b in d['buildings'] if b['osm']==osm),float).reshape(-1,2)*[1,-1]
    c,(w,h),a=cv2.minAreaRect(q.astype(np.float32)); w,h,a=(w,h,a) if w>=h else (h,w,a+90); a=(a+90)%180-90; a=a+180 if a<=-89.9 else a; u=np.array([np.cos(np.radians(a)),np.sin(np.radians(a))]); v=np.array([-u[1],u[0]]); o=np.array(c)-u*w/2-v*h/2
    return [[*(o+u*w*(a0+a1)/2+v*h*(b0+b1)/2).round(2).tolist(),round(w*(a1-a0),2),round(h*(b1-b0),2),round(a,2)] for a0,a1,b0,b1 in parts]
def opened_wall(site,osm,at,gap=9.,h=2.3):
    """a mapped wall drawn again as region walls with an opening at a point"""
    import os; from shapely.geometry import LineString,Point
    l=np.array(next(x['line'] for x in json.load(open(f"{os.environ['DIORAMA_OSMX']}/{site}.json"))['lines'] if x['osm']==osm),float); L=LineString(l); s=L.project(Point(at)); from shapely.ops import substring
    return [dict(line=[[round(a,1),round(b,1)] for a,b in p.coords],h=h) for p in(substring(L,0,s-gap/2),substring(L,s+gap/2,L.length)) if p.length>1]
W,E='way/','extra/'; P=dict(paint='plain'); B=dict(tile='blue')
class T:
    def __init__(s): s.H={}; s.X=[]
    def h(s,k,*b,**v): s.H[W+k]=dict(bays=list(b),**{**dict(front='D'*b[0],back='W',side='W'),**v})
    def new(s,k,p,w,d,turn,*b,**v): s.X.append(dict(id=E+k,rect=[*p,w,d,round((turn+90+90)%180-90,2)])); s.H[E+k]=dict(bays=list(b),turn=turn,**{**dict(front='D'*b[0],back='W',side='W'),**v})
    def split(s,site,osm,k,parts,**v):
        for i,(q,b,t) in enumerate(parts): s.X.append(dict(id=f'{E}{k}{i}',rect=cut(site,osm,[q])[0])); s.H[f'{E}{k}{i}']=dict(bays=b,turn=t,**{**dict(front='D'*b[0],back='W',side='W',roof='pal',steps=0,base=.6),**v})
def site(id,**k):
    p=f'sites/{id}.json'; s=json.load(open(p)); s.update(k); json.dump(s,open(p,'w'),ensure_ascii=False,indent=1)
def pag(id,name,at,turn,**k): return dict(id=id,name=name,make='pagoda',at=at,turn=turn,**k)
