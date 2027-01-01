"""d3 again, held by far buildings too: the tower and the gold twins (left and right edge only)"""
from cam3 import *
T_=[[(-219.,212.),(-193.,186.),(-181.,181.),(-168.,188.),(-169.,214.),(-174.,236.),(-184.,252.),(-216.,237.)],[(-128.,217.),(-132.,196.),(-127.,172.),(-116.,166.),(-79.,180.),(-90.,217.),(-112.,227.)]]
off=np.array([392.,136.]); k=5200/2340
FAR=[(np.array(T_[0])+off,1302*k,1440*k),(np.array(T_[1])+off,1535*k,1668*k)]
TW=np.array([29.73,1.88])+off
def edges(p,P,z): q=proj(p,np.c_[P,np.full(len(P),z)],WH['d3'])[:,0]; return q.min(),q.max()
def res(p,X,Y,w):
    c=np.r_[p,0,0]; a=((proj(c,X,WH['d3'])-Y)/w[:,None]).ravel(); b=[]
    for P,l,r in FAR: e=edges(c,P,80.); b+=[(e[0]-l)/12,(e[1]-r)/12]
    t=proj(c,np.array([[*TW,200.]]),WH['d3'])[0,0]; b.append((t-2094*k)/12); return np.r_[a,b]
K_=[q for q in Q if q in PT]; X=np.array([PT[q] for q in K_]); Y=np.array([Q[q] for q in K_]); w=np.array([10. if q in 'ABCDE' else 3. for q in K_]); best=None
for x in(150,220,300):
    for y in(-500,-650):
        for f in(4200,5200): 
            r=least_squares(res,[x,y,90,92,-10,0,f],args=(X,Y,w),x_scale=[50,50,30,5,3,1,800],loss='soft_l1'); best=r if best is None or r.cost<best.cost else best
p=best.x; e=proj(np.r_[p,0,0],X,WH['d3'])-Y; print(round(best.cost,1),p.round(2)); print({q:tuple(a.round(1).tolist()) for q,a in zip(K_,e)}); print('far',(res(p,X,Y,w)[-5:]*12).round(1))
if __name__=='__main__': D['c']['d3']=[*p,0,0]; json.dump(D,open(J,'w'))
