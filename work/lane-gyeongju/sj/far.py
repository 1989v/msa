# ---- the expressway and the railway on piers behind the town, blocks of flats outside the square
zg=lambda p:G(*p) if max(abs(p[0]),abs(p[1]))<R_ else float(land.edge_z(hz,R_,np.array([float(p[0])]),np.array([float(p[1])]))[0])+Z0
for n,i,z,kw in(('a','452442206',41.,dict(w=10.5)),('b','452442208',41.,dict(w=10.5)),('c','452442230',15.5,dict(w=5.6,deep=2.,pier=26.,screen=1.1,girder='concrete',panels=['cleanwhite','mintpaint'])),('d','452442235',15.5,dict(w=5.6,deep=2.,pier=26.,screen=1.1,girder='concrete',panels=['cleanwhite','mintpaint']))):
    Q=dens(OS['l'][i]['q'],14.); m=max(1,round(len(Q)/16))
    for k in range(m): g=Q[(len(Q)-1)*k//m:(len(Q)-1)*(k+1)//m+1]; c=g.mean(0); P0(f'sj-viaduct-{n}{k+1}','','screenviaduct',*c,r=5.,beyond=2600,args=dict(line=[[round(float(p[0]-c[0]),2),round(float(p[1]-c[1]),2),round(z,2)] for p in g],foot=round(min(zg(p) for p in g)-3,1),**kw))
W_=[]; 
for i,b in OS['b'].items():
    q=ccw(b['q']); P=Polygon(q).buffer(0); c=np.array(P.centroid.coords[0])
    if i in DONE or i=='154253036' or P.area<60 or max(abs(c))<452: continue
    n=int(b['lv'] or 10); W_.append((c,dict(q=np.array(big(P.simplify(.6)).exterior.coords)[:-1],z=zg(c)-1,h=n*2.95+2,m='facade_white',cap='wallwhite')))
# flats beyond the hill at the left end of the photograph from the hotel
from cams import a18 as a18_
cam=np.array([-198.9,192.8]); 
for u0,u1,hh in((60,96,70),(102,146,76),(152,188,72),(212,248,82)):
    d0,d1=[(lambda p:(p-cam)/np.linalg.norm(p-cam))(np.array(a18_(u,420,30.))) for u in(u0,u1)]; a,b=cam+d0*2350,cam+d1*2350; n=(d0+d1)/2; q=ccw([a,b,b+n*16,a+n*16]); W_.append((q.mean(0),dict(q=q,z=40.,h=hh,m='facade_white',cap='wallwhite')))
print('far blocks',len(W_))
c=np.mean([a[0] for a in W_],0); P0('sj-far','','bayblocks',*c,r=200.,beyond=3200,args=dict(blocks=[dict(d,q=r2(d['q']-c),z=round(float(d['z']),1),h=round(d['h'],1)) for _,d in W_]))
