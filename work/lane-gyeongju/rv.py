import json,numpy as np
q=np.array([[470,184],[450,174],[385,148],[352,123],[321,63],[293,-11],[265,-43],[247,-53],[227,-54],[203,-51],[143,-33],[16,-5],[-89,3],[-161,-2],[-245,-20],[-318,-49],[-350,-66],[-450,-132],[-520,-178]],float)
L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(q,axis=0),axis=1))]; a=np.arange(0,L[-1],22.); c=np.c_[np.interp(a,L,q[:,0]),np.interp(a,L,q[:,1])]
import sys; sys.path.insert(0,'.'); import land; from shapely.geometry import LineString,Polygon; from shapely.ops import unary_union
d=json.load(open('../../public/dioramas/tours/tour-2603509.json')); W=unary_union([Polygon(land.ring(a['ring'])).buffer(0) for a in d['areas'] if a['kind']=='water']); river=[]
for i in range(len(c)):
    t=c[min(i+1,len(c)-1)]-c[max(i-1,0)]; t/=np.linalg.norm(t); n=np.array([-t[1],t[0]]); k=LineString([c[i]-n*60,c[i]+n*60]).intersection(W)
    if k.is_empty: continue
    k=max(k.geoms,key=lambda g:g.length) if hasattr(k,'geoms') else k; m=k.interpolate(.5,normalized=True); river.append([round(m.x,1),round(m.y,1),round(max(19.,k.length*.72),1),-5.2])
gate=[[3.5,62,24,2.05],[3.5,-68,24,2.05],[-22,58,16,2.0],[28,58,16,2.0],[-22,-64,16,2.0],[28,-64,16,2.0]]
json.dump(dict(main='woljeonggyo',dist=128,sides=[180,195,165,205,155],rises=[.12,.18,.26],infill=False,suburbs=3200,towers=False,paved=[[[-13,54],[20,54],[21,92],[-14,92]],[[-13,-96],[20,-96],[20,-60],[-13,-60]]],flat=river+gate),open('sites/tour-2603509.json','w'),indent=1)
