"""d3 with its lens centre free (the picture had its verticals straightened), held by the tower's axis and the gold twins"""
from cam3 import *
T_=[[(-219.,212.),(-193.,186.),(-181.,181.),(-168.,188.),(-169.,214.),(-174.,236.),(-184.,252.),(-216.,237.)],[(-128.,217.),(-132.,196.),(-127.,172.),(-116.,166.),(-79.,180.),(-90.,217.),(-112.,227.)]]
off=np.array([392.,136.]); k=5200/2340; FAR=[(np.array(T_[0])+off,1302*k,1440*k),(np.array(T_[1])+off,1535*k,1668*k)]; TW=np.array([29.73,1.88])+off
def res(p,X,Y,w,full=False):
    a=((proj(p,X,WH['d3'])-Y)/w[:,None]).ravel(); b=[]
    for P,l,r in FAR: q=proj(p,np.c_[P,np.full(len(P),80.)],WH['d3'])[:,0]; b+=[(q.min()-l)/10,(q.max()-r)/10]
    for z in(60.,250.): t=proj(p,np.array([[*TW,z]]),WH['d3'])[0]; b.append((t[0]-(2089+(550-t[1]/k)*11/500)*k)/10)
    return np.r_[a,b] if full else np.r_[a,b,(p[6]-4160)/150,p[5]/.5,p[7]/400,p[8]/900]
K_=[q for q in Q if q in PT]; X=np.array([PT[q] for q in K_]); Y=np.array([Q[q] for q in K_]); w=np.array([10. if q in 'ABCDE' else 3. for q in K_]); best=None
for x in(150,220,300):
    for y in(-480,-600):
        for cy in(0,-800):
            r=least_squares(res,[x,y,90,95,-10 if cy==0 else 0,0,4200,0,cy],args=(X,Y,w),x_scale=[50,50,30,5,3,1,300,200,300],loss='soft_l1',max_nfev=3000); best=r if best is None or r.cost<best.cost else best
p=best.x; e=proj(p,X,WH['d3'])-Y; print(round(best.cost,1),p.round(2)); print({q:tuple(a.round(1).tolist()) for q,a in zip(K_,e)}); print('far',(res(p,X,Y,w,True)[-6:]*10).round(1))
if __name__=='__main__': D['c']['d3']=p.tolist(); json.dump(D,open(J,'w'))
