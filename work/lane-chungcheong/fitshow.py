import numpy as np, cv2, os, lakeside as L, fitpebble as F
S=os.environ['S']; X='/private/tmp/claude-501/s/530539955265/scratchpad'; v=np.load(S+'/fitpebble.npy')
def prof(p,name):
    P=F.body(p); s=[(round(float(x),2),) for x in []]; u=(np.meshgrid(F.a,np.arange(48))[0].ravel()+1)/2
    print(name,'top',' '.join(f'{k:.2f}:{P[np.abs(u-k)<.02][:,2].max():.1f}' for k in(.03,.1,.2,.3,.4,.5,.6,.7,.8,.9,.95,.98)))
    print(name,'wid',' '.join(f'{k:.2f}:{np.ptp(P[np.abs(u-k)<.009][:,:2],axis=0).max():.1f}' for k in(.1,.3,.5,.7,.9)))
p0=F.P0[:25]; prof(p0,'old'); prof(v[:25],'fit')
o=[]
for f,c,cut,pts,box in(('s11',v[25:31],0.,F.s11,(370,200,590,430)),('s13',v[31:37],v[37],F.s13,(440,400,280,120))):
    a=cv2.imread(f'{S}/ref/sj/cm/{f}.jpg').astype(np.uint8); k=4; a=cv2.resize(a,None,fx=k,fy=k); 
    for p,col in((v[:25],(0,0,255)),(p0,(0,220,255))):
        h=F.hull(c,p,cut); cv2.polylines(a,[(h*k).astype(np.int32)],True,col,2)
    for E,col in((F.D,(0,255,0)),(F.TL*[1,1,v[37]/L.T_],(255,0,255))): cv2.polylines(a,[(F.proj(c,E)*k).astype(np.int32)],False,col,2)
    x,y,w,hh=[q*k for q in box]; a=a[y:y+hh,x:x+w]; o.append(cv2.resize(a,(1600,int(1600*hh/w))))
cv2.imwrite(X+'/fit.jpg',np.vstack(o))
