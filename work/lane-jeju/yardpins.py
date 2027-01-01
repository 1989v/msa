"""corners of the drawn ground under each garden house, held at one height so that no base hangs in the air. Prints them for the region file"""
import pickle,os,json,numpy as np
S=os.path.expandvars('$S/'); d=pickle.load(open(os.path.expandvars('$B/work-jeju/tour-128834/site.pkl'),'rb')); p=d['o']['mesh']['ground']['p']; G={(round(float(x)),round(float(y))):float(z) for x,y,z in p if abs((x-6)%12)<.01 and abs((y-6)%12)<.01}
L=json.load(open('landmarks.json')); L=L['tour-128834'] if isinstance(L,dict) else L; L={l['id']:l for l in L if str(l.get('id','')).startswith('jn-') and l.get('make') in('gardenhouse','retreat','deckpavilion')}
H={}; M=[]
for n in d['nodes']:
    if n['id'] not in L: continue
    l=L[n['id']]; a=l.get('args',l); w=sum(a['along'])/2+1.4; h=sum(a['across'])/2+1.6; t=n['a']; c=np.array(n['c'][:2]); u,v=np.meshgrid(np.linspace(-w,w,15),np.linspace(-h,h,11)); x=c[0]+np.cos(t)*u-np.sin(t)*v; y=c[1]+np.sin(t)*u+np.cos(t)*v
    K={(int(np.floor((X-6)/12))*12+6+i*12,int(np.floor((Y-6)/12))*12+6+j*12) for X,Y in zip(x.ravel(),y.ravel()) for i in(0,1) for j in(0,1)}; M.append((n['id'],K)); z=[G.get(k,np.nan) for k in K]; print(n['id'],len(K),'node',round(n['c'][2],2),'corners',round(np.nanmin(z),2),round(np.nanmax(z),2),sorted(K)[:1])
# houses that share a corner stand on one level
groups=[]
for i,K in M:
    hit=[g for g in groups if g[1]&K]; g=([i]+[x for q in hit for x in q[0]],K|set().union(*[q[1] for q in hit])) ; groups=[q for q in groups if q not in hit]+[g]
out=[]
for i,K in groups: z=round(float(np.nanmedian([G.get(k,np.nan) for k in K])),2); print(i,z); out+=[[x,y,z] for x,y in sorted(K)]
json.dump(out,open(S+'jn_yardpins.json','w')); print(len(out))
