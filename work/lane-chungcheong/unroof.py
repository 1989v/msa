from unroll import *
def roof(v,w,m,out,sat=False):
    a=AX[w]; n=np.array([-a[1],a[0]]); U=np.arange(8,80,1/m); Vv=np.arange(36,-36,-1/m); uu,vv=np.meshgrid(U,Vv); P=HUB+uu[...,None]*a+vv[...,None]*n
    z=H(w,h[w],P.reshape(-1,2)).reshape(uu.shape)
    if sat: im=cv2.imread(R+'satA.jpg'); Q=P+z[...,None]*s; u=np.stack([(Q[...,0]-115)*8.331,(-25-Q[...,1])*8.388],-1).astype(np.float32)
    else: im=cv2.imread(R+F[v]); u=proj(C[v],np.c_[P.reshape(-1,2),z.ravel()],V[v]['wh']).reshape(*uu.shape,2).astype(np.float32)
    o=cv2.remap(im,u[...,0],u[...,1],cv2.INTER_CUBIC); o=cv2.convertScaleAbs(o,alpha=1.2,beta=0)
    for t in range(10,80,5): cv2.putText(o,str(t),(int((t-8)*m),12),0,.45,(0,255,255),1); cv2.line(o,(int((t-8)*m),0),(int((t-8)*m),6),(0,255,255),2)
    for t in range(-35,36,5): cv2.putText(o,str(t),(0,int((36-t)*m)),0,.45,(0,255,255),1); cv2.line(o,(0,int((36-t)*m)),(8,int((36-t)*m)),(0,255,255),2)
    return o
m=12; cv2.imwrite(X+'r1.jpg',np.vstack([np.hstack([roof('a','NE',m,0),roof(0,'NE',m,0,True)]),np.hstack([roof('b','NW',m,0),roof('a','NW',m,0)])])); cv2.imwrite(X+'r2.jpg',np.vstack([np.hstack([roof('b','S',m,0),roof(0,'S',m,0,True)])]))
def per(v,w,s0,s1,z0,z1):
    m=40; im=cv2.imread(R+F[v],0).astype(float); p=T[w][0][:,:2]; L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))]; n=int((s1-s0)*m); ss=np.linspace(s0,s1,n); q=np.c_[np.interp(ss,L,p[:,0]),np.interp(ss,L,p[:,1])]; zz=np.linspace(z0,z1,int((z1-z0)*m)); P=np.concatenate([np.repeat(q[None],len(zz),0),np.repeat(zz[:,None,None],n,1)],2).reshape(-1,3); u=proj(C[v],P,V[v]['wh']).reshape(len(zz),n,2).astype(np.float32); o=cv2.remap(im.astype(np.float32),u[...,0],u[...,1],cv2.INTER_LINEAR); o=o-cv2.GaussianBlur(o,(0,0),m*1.2)
    for ax,nm in((0,'cols'),(1,'rows')):
        g=o.mean(ax); g=g*np.hanning(len(g)); f=np.abs(np.fft.rfft(g,len(g)*8)); fr=np.fft.rfftfreq(len(g)*8,1/m); k=(fr>.25)&(fr<2); i=np.argsort(f[k])[::-1]; pk=[]; 
        for j in i:
            pr=1/fr[k][j]
            if all(abs(pr-a)>.08 for a,_ in pk): pk.append((pr,f[k][j]))
            if len(pk)>4: break
        print(v,w,nm,[(round(a,2),int(b)) for a,b in pk])
per('b','NE',46,58,9,24); per('b','NE',62,80,9,25); per('c','NW',112,142,1,8); per('c','NW',104,122,8,16); per('d','NW',90,102,1,16); per('b','S',106,128,3,12); per('a','NE',60,100,5,20)
