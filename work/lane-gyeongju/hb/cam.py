import json,os,math,numpy as np,sys
sys.path.insert(0,'.')
import land
from scipy.optimize import least_squares
S=os.environ['S']; o=json.load(open('../../public/dioramas/tours/tour-126081.json'))['origin']; k=math.cos(math.radians(o['lat']))*111320; hz=land.Relief(o['lat'],o['lon'],450.)
def load():
    B={}
    for f in(S+'/hb/ovp/west.json',S+'/xs/ovp/tall.json'):
        for e in json.load(open(f))['elements']:
            g=e.get('geometry') or [p for m in e.get('members',[]) if m['role']=='outer' for p in m.get('geometry',[])]
            if not g or 'building' not in e['tags']: continue
            q=np.array([((p['lon']-o['lon'])*k,(p['lat']-o['lat'])*110950) for p in g]); t=e['tags']; h=t.get('height'); l=t.get('building:levels'); h=float(h) if h else (float(l)*2.9+4 if l and l.isdigit() else 12.)
            B[str(e['id'])]=(q,h)
    for b in json.load(open('../../public/dioramas/tours/tour-126081.json'))['buildings']:
        q=np.array(b['ring']).reshape(-1,2)*[1,-1]; h=b.get('height') or ((b.get('levels') or 4)*3.1+3); B[b['osm'][4:]]=(q,float(h))
    return B
def ground(c): a=np.radians(np.arange(0,360,30)); return max(float(np.percentile(hz.raw(c[0]+60*np.cos(a),c[1]+60*np.sin(a)),15)),3.)
def proj(p,P,W,H):
    x,y,z,yaw,pit,f=p; P=np.atleast_2d(P)-[x,y,z]; a,b=math.radians(yaw),math.radians(pit)
    F=np.array([math.cos(a)*math.cos(b),math.sin(a)*math.cos(b),math.sin(b)]); Rr=np.array([math.sin(a),-math.cos(a),0]); U=np.cross(Rr,F); d=P@F; return np.c_[W/2+f*(P@Rr)/d,H/2-f*(P@U)/d],d
_load=load
def load():
    B=_load(); s=json.load(open('../../public/dioramas/tours/tour-2668973.json'))
    for b in s['buildings']:
        i=b['osm'][4:]; q=np.array(b['ring']).reshape(-1,2)*[1,-1]+[787.0,172.7]
        if i not in B: B[i]=(q,float(b.get('height') or ((b.get('levels') or 4)*3.1+3)))
    return B
