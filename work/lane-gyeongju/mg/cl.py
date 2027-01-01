import pickle,os,sys,numpy as np,cv2; sys.path.insert(0,'.'); import village; from shapely.geometry import *; from shapely.ops import unary_union
D=pickle.load(open(os.environ['S']+'/mg/hh.pkl','rb')); W=[l for l in D['lines'] if l['kind']=='wall' and len(l['line'])>1 and l['osm'] not in D['skip']|{'way/790651325'} and '-plot-' not in l['osm']]
W.append(dict(osm='x-wall-9',line=[[-422.9,-408.8],[-420.7,-397.7]],kind='wall')); R=D['regions'][:2]; G=[]; P=[]
where=lambda c:next((r for r in D['regions'] if any(Polygon(z).contains(Point(c)) for z in r['z'])),None)
for r in R:
    l,g,t=village.plots([q for q,o in zip(r['quads'],r['old']) if o],D['paths'],r['z'],{},drawn=[np.asarray(w['line'],float) for w in W if where(np.asarray(w['line'],float).mean(0)) is r]); P+=l; G+=g
Q=[q for _,q in D['all']]; lines=[np.asarray(w['line'],float) for w in W if any(where(np.asarray(w["line"],float).mean(0)) is r for r in R)]+P; print('in',len(lines),'gates',len(G),sum(LineString(l).length for l in lines))
L,N,g=village.closed(lines,Q,D['paths'],G,keep=[]); K=[l for l in L if l is not None]; print('out',len(K),len(N),'gates',len(g),sum(l.length for l in K+N),'gone',len(L)-len(K))
x0,y0,x1,y1=[float(v) for v in sys.argv[2:6]] if len(sys.argv)>5 else(-575,-655,20,-190); f=1800/max(x1-x0,y1-y0); im=np.full((int((y1-y0)*f),int((x1-x0)*f),3),235,np.uint8); px=lambda a:np.round(np.c_[(np.asarray(a)[:,0]-x0)*f,(y1-np.asarray(a)[:,1])*f]).astype(np.int32)
for p in D['paths']:
    q=np.asarray(p['line'],float).reshape(-1,2)*[1,-1]; k=p['kind']; cv2.polylines(im,[px(q)],False,(200,215,170) if k in village.W_ else (170,220,235),max(1,int((village.W_.get(k,2))*f)))
for q in Q: cv2.fillPoly(im,[px(q)],(120,120,130))
for l in lines: cv2.polylines(im,[px(l)],False,(90,90,255),2)
for l in K+N: cv2.polylines(im,[px(np.array(l.coords))],False,(30,30,30),2)
for a,c in((g,(0,160,0)),):
    for v in a: cv2.circle(im,tuple(int(k) for k in px([v[:2]])[0]),5,c,-1)
cv2.imwrite(sys.argv[1],im)
