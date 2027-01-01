import json,numpy as np,sys; sys.path[:0]=['.']
import land
S=json.load(open('../../public/dioramas/tours/tour-126737.json')); o=S['origin']; R=1100
h=land.Relief(o['lat'],o['lon'],R,hill=bool(json.load(open('sites/tour-126737.json')).get('hill'))); s=json.load(open('sites/tour-126737.json')); reg=json.load(open('regions/upo.json'))
for q,z,*w in s['floors']: h.strand(np.array(q,float),z=z,reach=(*w,7.)[0],fill=len(w)>1)
h.settle(pins=reg['pins'])
th=np.radians(np.linspace(-180,180,241)); sq=lambda a:R/np.maximum(np.abs(np.sin(a)),np.abs(np.cos(a))); X=sq(th)*np.sin(th); Y=sq(th)*np.cos(th)
z1=h.at(X,Y); z0=np.minimum(z1-.6,h.at(X*.985,Y*.985)-.6)
worst=[]
for k in(.2,.4,.6,.8,.95):
    f=1-.015*(1-k); g=h.at(X*f,Y*f); worst.append((z0+(z1-z0)*k)-g)
w=np.max(worst,0); i=np.argsort(-w)[:14]; print([(round(float(X[j])),round(float(Y[j])),round(float(w[j]),2),round(float(z1[j]),1),round(float(z0[j]),1)) for j in i]); print('over',(w>0).sum())
