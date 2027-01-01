from nmk_cam import *
u,C=un(np.load('~/.cache/msa-diorama/lane-seoul/nmk_cam.npy'))
RG=dict(c=[(148,768),(475,756),(752,762),(300,757)],i=[(917,795),(1010,784),(1139,773),(1304,766),(1381,764)],f=[(1460,1025),(1550,1003),(1707,985)])
TR=dict(c=(129,777),i=(846,813),f=(1387,1055),n=(1160,545)); TM=dict(c=(163,545),i=(849,627),f=(1362,818),n=(1149,401)) # left tips of the handrail ring and of the rim under the soffit
SR=dict(n=(1756,222),b=(1109,511),d=(1231,612)); ST=dict(n=(1467,177),b=(1030,492),d=(1103,577))
def circ(cx,cy,r,z,n,rb=None): a=np.linspace(0,2*np.pi,361); return proj(C[n],np.stack([cx+r*np.cos(a),cy+(rb or r)*np.sin(a),0*a+z],1),W[n])
def f(v,full=False):
    cx,cy,rr,zr,rm,zm,rs,zs,e=v; out=[]
    for n,P in RG.items():
        q=circ(cx,cy,rr,zr,n,rr*e)
        for p in P: out.append(np.hypot(*(q-np.array(p)).T).min())
    for T,r,z,s in((TR,rr,zr,-1),(TM,rm,zm,-1),(SR,rs,zs,1)):
        for n,p in T.items(): q=circ(cx,cy,r,z,n,r*e); j=np.argmax(s*q[:,0]); out.append(q[j,0]-p[0]); out.append((q[j,1]-p[1])*.5)
    for n,p in ST.items(): q=circ(cx,cy,rs,zs,n,rs*e); out.append(q[:,1].min()-p[1])
    out=np.array(out); return out if full else np.r_[out/3,(zm-20)/1,(e-1)/.15]
if __name__=="__main__": best=min((least_squares(f,[x,y,15,8,16,20,19,31,1],loss='soft_l1',x_scale='jac') for x in(55,62,70) for y in(12,20,28)),key=lambda s:s.cost)
if __name__=="__main__": print(round(best.cost,2),dict(zip('cx cy rr zr rm zm rs zs e'.split(),best.x.round(2)))); print(f(best.x,True).round(1))

# points on the ground or at known height
def at(n,px,z=None,y=None):
    c=C[n]; d=ray(c,px,W[n]); k=(z-c[2])/d[2] if z is not None else (y-c[1])/d[1]; return (np.array(c[:3])+d*k).round(2)
if __name__=="__main__":
  for lab,n,px,kw in [('box right base c','c',(487,954),dict(z=0)),('box right base i','i',(1142,957),dict(z=0)),('box left base i','i',(822,965),dict(z=0)),('steps foot l i','i',(205,972),dict(z=0)),('steps foot r i','i',(800,968),dict(z=0)),('wall back jamb b0 i','i',(1400,950),dict(z=0)),('jamb b0 c','c',(753,957),dict(z=0)),('jamb a0 f','f',(152,1232),dict(z=0)),('glass w corner f','f',(290,1232),dict(z=0)),('steps foot f','f',(1060,1237),dict(z=0)),('lamp c','c',(1535,970),dict(z=0)),('lamp g','g',(738,925),dict(z=0))]: print(lab,at(n,px,**kw),'map',glob(at(n,px,**kw)[:2]).round(1))
