"""lie.py: where the drawn ground stands above the sheet that should cover it, from the baked buffers"""
import json,os,numpy as np
from scipy.interpolate import LinearNDInterpolator
W=os.environ['DIORAMA_WORK']+'/tour-2723688/'; H=json.load(open(W+'base.json')); B=open(W+'base.bin','rb').read()
def mesh(n):
    o=[]
    for m in H['meshes']:
        if m['name']!=n or m.get('node') is not None: continue
        v=m['v']; w=np.frombuffer(B,np.uint8,v['n']*16,v['o']).reshape(-1,16); i=np.frombuffer(B,'<u4',m['i']['n'],m['i']['o']).reshape(-1,3); o.append((w[:,:6].copy().view('<u2').astype(float)/65535*m['s']+np.array(m['lo']),i,w[:,6].astype(int)))
    return o
def height(X,I,x,y):
    """highest surface over each point, by triangles"""
    P=X[I]; z=np.full(len(x),-1e9); lo=P[:,:,:2].min(1); hi=P[:,:,:2].max(1)
    for t in np.nonzero((hi[:,0]>x.min())&(lo[:,0]<x.max())&(hi[:,1]>y.min())&(lo[:,1]<y.max()))[0]:
        a,b,c=P[t]; k=np.nonzero((x>=lo[t,0])&(x<=hi[t,0])&(y>=lo[t,1])&(y<=hi[t,1]))[0]; D=(b[0]-a[0])*(c[1]-a[1])-(c[0]-a[0])*(b[1]-a[1])
        if not len(k) or abs(D)<1e-9: continue
        u=((x[k]-a[0])*(c[1]-a[1])-(c[0]-a[0])*(y[k]-a[1]))/D; v=((b[0]-a[0])*(y[k]-a[1])-(x[k]-a[0])*(b[1]-a[1]))/D; s=(u>=-1e-6)&(v>=-1e-6)&(u+v<=1+1e-6); q=k[s]; z[q]=np.maximum(z[q],a[2]+u[s]*(b[2]-a[2])+v[s]*(c[2]-a[2]))
    return z
if __name__=='__main__':
    print([m['name'] for m in H['meshes'] if m.get('node') is None][:12]); import sys; x0,y0,x1,y1=map(float,sys.argv[1:5]); x,y=[a.ravel() for a in np.meshgrid(np.arange(x0,x1,.5),np.arange(y0,y1,.5))]; G=[height(*m[:2],x,y) for m in mesh('ground')]; b=mesh('beds')[0]; z=height(b[0],b[1],x,y); g=np.max(G,0); d=z-g; d[z<-1e8]=-99
    k=np.argsort(d)[:14]; print('sheet below ground at',[(round(x[i],1),round(y[i],1),round(d[i],2)) for i in k]); print('share below',round(float((d<0).mean()),4),'least',round(float(d.min()),2))
