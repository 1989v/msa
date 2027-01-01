"""under.py: every place in the whole square where a sheet lies under the drawn ground"""
import sys,os,numpy as np; sys.path.insert(0,os.environ['S']+'/gw'); from lie import mesh,height
x,y=[a.ravel() for a in np.meshgrid(np.arange(-449.5,450,1.),np.arange(-449.5,450,1.))]; g=np.max([height(*m[:2],x,y) for m in mesh('ground')],0); z=np.max([height(*m[:2],x,y) for m in mesh('beds')],0); on=z>-1e8; d=z-g; bad=on&(d<0)&(d>-5); print('ground missing',int((g<-1e8).sum()),'| sheet over',int(on.sum()),'of',len(x),'| under the ground',int(bad.sum()),'worst',round(float(d[bad].min()),2) if bad.any() else 0)
k=np.nonzero(bad)[0]; k=k[np.argsort(d[k])][:400:25]; print([(x[i],y[i],round(float(d[i]),2)) for i in k])
