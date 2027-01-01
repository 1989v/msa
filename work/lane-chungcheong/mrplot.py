import json,works,numpy as np,os,cv2
from scipy.interpolate import LinearNDInterpolator
D=json.load(open('regions/muryeong.json')); out=[]
for w in [w for w in D['works'] if w['make']=='sod']:
    S,_,p=works.MAKE['sod'](**w['args']); V=S.m['b'].v[0]+[*w['at'],0]; k=9; x0,y0=V[:,:2].min(0)-2; x1,y1=V[:,:2].max(0)+2; X,Y=np.meshgrid(np.arange(x0,x1,1/k),np.arange(y1,y0,-1/k)); Z=LinearNDInterpolator(V[:,:2],V[:,2])(X,Y)+88.6
    gy,gx=np.gradient(Z,1/k); n=np.dstack([-gx,gy,np.ones_like(Z)]); n/=np.linalg.norm(n,axis=2)[...,None]; s=np.nan_to_num((n@np.array([-.5,-.55,.67])).clip(0,1)); im=np.dstack([s*90,s*200,s*150]).astype(np.uint8); f=np.floor(Z); e=(f!=np.roll(f,1,0))|(f!=np.roll(f,1,1)); im[e&~np.isnan(Z)]=(40,40,40); b=np.floor(Z/5); e=(b!=np.roll(b,1,0))|(b!=np.roll(b,1,1)); im[e&~np.isnan(Z)]=(0,0,255)
    for v in range(-60,240,20):
        if x0<v<x1: cv2.putText(im,str(v),(int((v-x0)*k),12),0,.45,(255,255,255)); im[:,int((v-x0)*k)]=im[:,int((v-x0)*k)]//2+60
        if y0<v<y1: cv2.putText(im,str(v),(2,int((y1-v)*k)),0,.45,(255,255,255)); im[int((y1-v)*k)]=im[int((y1-v)*k)]//2+60
    for q in w['args']['humps']+w['args']['doors']: x,y=q[0]+w['at'][0],q[1]+w['at'][1]; z=Z[int((y1-y)*k),int((x-x0)*k)]; cv2.putText(im,f'{z:.1f}',(int((x-x0)*k),int((y1-y)*k)),0,.5,(255,255,255),1)
    out.append(im)
h=max(i.shape[0] for i in out); cv2.imwrite(os.path.expandvars('$S/ref/mr/plot.png'),np.hstack([np.pad(i,((0,h-i.shape[0]),(0,8),(0,0))) for i in out]))
