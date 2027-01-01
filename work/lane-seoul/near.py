import json,sys,numpy as np,glob,os
sid=sys.argv[1]; x0,x1,y0,y1=map(float,sys.argv[2:6]); import place
p=['../../public/dioramas/tours/'+sid+'.json']; d=json.load(open(p[0])); print(list(d))
for k in('buildings','paths','areas'):
    for b in d.get(k,[]):
        r=b.get('ring') or b.get('line')
        if not r: continue
        q=np.array(r,float).reshape(-1,2)*[1,-1]; c=q.mean(0)
        if x0<c[0]<x1 and y0<c[1]<y1: print(k[:5],b.get('osm'),b.get('name'),b.get('kind'),b.get('height') or b.get('h'),b.get('levels'),c.round(0),np.ptp(q,0).round(0))
