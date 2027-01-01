import json,works,numpy as np,os,cv2
D=json.load(open('regions/muryeong.json')); W={w['id']:w for w in D['works']}; k=60; x0,y0,x1,y1=-16,-30,4,-12; im=np.zeros((int((y1-y0)*k),int((x1-x0)*k),3),np.uint8); P=lambda V:np.c_[(V[:,0]-x0)*k,(y1-V[:,1])*k].astype(np.int32)
S,_,_=works.MAKE['sod'](**W['mr-hall']['args']); m=S.m['b']; V=m.v[0]+[*W['mr-hall']['at'],0]
for f in m.f:
    if len(f)==3 and max(f)<len(V): cv2.fillPoly(im,[P(V[f])],(40,120,60)); cv2.polylines(im,[P(V[f])],True,(20,60,30)); 
for f in m.f:
    if len(f)==3 and max(f)<len(V): c=P(V[f].mean(0)[None])[0]; cv2.putText(im,f'{V[f][:,2].mean():.1f}',tuple(int(v) for v in c-8),0,.35,(255,255,255))
S,_,_=works.MAKE['cut_entry'](**W['mr-in']['args']); m=S.m['b']; V=np.concatenate(m.v); a=np.radians(W['mr-in']['turn']+90); R=np.array([[np.cos(a),-np.sin(a)],[np.sin(a),np.cos(a)]]); Q=V[:,:2]@R.T+W['mr-in']['at']
for f in m.f: cv2.polylines(im,[P(Q[f])],True,(0,160,255))
r=np.array(json.load(open(os.path.expandvars('$S/mr-rings.json')))['B']); cv2.polylines(im,[P(r)],True,(0,0,255),2); cv2.imwrite(os.path.expandvars('$S/ref/mr/hole.png'),im)
