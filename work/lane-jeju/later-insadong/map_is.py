# map_is.py out.png x0 y0 x1 y1 : outlines with their numbers, the street with its metres
import sys,os,json; sys.path.insert(0,os.path.expandvars('$S'))
import numpy as np,cv2,is_lib as L
out=sys.argv[1]; x0,y0,x1,y1=map(float,sys.argv[2:6]); s=1500/max(x1-x0,y1-y0); px=lambda q:np.round((np.asarray(q,float).reshape(-1,2)-(x0,y0))*(s,-s)+(0,(y1-y0)*s)).astype(np.int32); im=np.full((int((y1-y0)*s),int((x1-x0)*s),3),255,np.uint8)
for a in L.D['areas']: q=np.array(a['ring'],float).reshape(-1,2)*[1,-1]; cv2.fillPoly(im,[px(q)],(225,240,225))
for p in L.D['paths']: cv2.polylines(im,[px(np.array(p['line'],float).reshape(-1,2)*[1,-1])],False,(120,160,230),2)
for o,q in L.B.items():
    if (q.max(0)<(x0,y0)).any() or (q.min(0)>(x1,y1)).any(): continue
    cv2.fillPoly(im,[px(q)],(215,215,215)); cv2.polylines(im,[px(q)],True,(60,60,60),1); c=px([q.mean(0)])[0]; cv2.putText(im,o[-5:],(int(c[0])-20,int(c[1])),0,.38,(0,0,160),1)
for v in range(0,640,10): a=px([L.at(v)])[0]; cv2.circle(im,tuple(int(k) for k in a),2,(200,0,0),-1); v%20==0 and cv2.putText(im,str(v),tuple(int(k)+3 for k in a),0,.42,(200,0,0),1)
for p in json.load(open(os.path.expandvars('$S/osm_is.json'))).get('points',[]) if os.path.exists(os.path.expandvars('$S/osm_is.json')) else []:
    c=p.get('p') or p.get('at'); k=p.get('kind') or ''
    if c and x0<c[0]<x1 and y0<c[1]<y1: cv2.circle(im,tuple(int(v) for v in px([c])[0]),3,(0,150,0),-1)
cv2.imwrite(out,im)
