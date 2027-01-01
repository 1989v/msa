import cv2; from fitna2 import *
x=np.load(S+'/fitna2.npz')['x']; T,C,h,s,zh,zb,g=res2(x,True); X='/private/tmp/claude-501/s/530539955265/scratchpad/'; R=S+'/ref/na/'
F={'a':'w4/03.jpg','b':'w4/27.jpg','c':'w3/04.jpg','d':'w5/03.jpg'}
def roof(v,w,m,sat=False):
    a=frame(w,g[w][0]); n=np.array([-a[1],a[0]]); U=np.arange(12,76,1/m); Vv=np.arange(34,-34,-1/m); uu,vv=np.meshgrid(U,Vv); P=HUB+uu[...,None]*a+vv[...,None]*n; z=H2(w,h[w],P.reshape(-1,2)).reshape(uu.shape)
    if sat: im=cv2.imread(R+'satA.jpg'); Q=P+z[...,None]*s; u=np.stack([(Q[...,0]-115)*8.331,(-25-Q[...,1])*8.388],-1).astype(np.float32)
    else: im=cv2.imread(R+F[v]); u=proj(C[v],np.c_[P.reshape(-1,2),z.ravel()],V[v]['wh']).reshape(*uu.shape,2).astype(np.float32)
    return cv2.remap(im,u[...,0],u[...,1],cv2.INTER_CUBIC)
def mark(o,m):
    o=cv2.convertScaleAbs(o,alpha=1.2,beta=0)
    for t in range(15,76,5): cv2.putText(o,str(t),(int((t-12)*m),12),0,.45,(0,255,255),1); cv2.line(o,(int((t-12)*m),0),(int((t-12)*m),6),(0,255,255),2)
    for t in range(-30,34,5): cv2.putText(o,str(t),(0,int((34-t)*m)),0,.45,(0,255,255),1); cv2.line(o,(0,int((34-t)*m)),(8,int((34-t)*m)),(0,255,255),2)
    return o
m=13
def per(o,ax,nm,lo=.8,hi=6,m=m):
    o=cv2.cvtColor(o,6).astype(float); o-=cv2.GaussianBlur(o,(0,0),m*1.5); q=o.mean(ax)*np.hanning(o.shape[1-ax]); f=np.abs(np.fft.rfft(q,len(q)*8)); fr=np.fft.rfftfreq(len(q)*8,1/m); k=(fr>1/hi)&(fr<1/lo); pk=[]
    for j in np.argsort(f[k])[::-1]:
        pr=1/fr[k][j]
        if all(abs(pr-a)>.06*a for a,_ in pk): pk.append((pr,f[k][j]))
        if len(pk)>5: break
    print(nm,[(round(float(a),2),int(b)) for a,b in pk])
if __name__=='__main__':
    A={('b','NW'):0,('a','NE'):0,('b','S'):0}; O=[]
    for v,w in A: o=roof(v,w,m); O.append(mark(o.copy(),m)); c=o[int(18*m):int(44*m),int(20*m):int(52*m)]; per(c,0,f'{w} {v} along axis'); per(c,1,f'{w} {v} across')
    for w in W: o=roof(0,w,m,True); O.append(mark(o.copy(),m)); c=o[int(18*m):int(44*m),int(20*m):int(52*m)]; per(c,0,f'{w} sat along axis'); per(c,1,f'{w} sat across')
    cv2.imwrite(X+'r1.jpg',np.hstack([np.vstack(O[:2]),np.vstack([O[2],O[4]])]))
