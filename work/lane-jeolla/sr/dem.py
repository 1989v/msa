import numpy as np, land, cv2, sys
rel=land.Relief(38.1745,128.488,450,hill=True); print('z0',rel.z0)
def sheet(cx,cy,half,name,iso=50):
    ax=np.linspace(-half,half,1000); X,Y=np.meshgrid(cx+ax,cy-ax); Z=rel.raw(X,Y); gy,gx=np.gradient(Z,2*half/1000); sh=np.clip(.55+(-gx*.5+gy*.6)*.6,0,1); im=np.dstack([sh*255]*3).astype(np.uint8)
    k=(Z//iso).astype(int); e=(k[1:,1:]!=k[:-1,1:])|(k[1:,1:]!=k[1:,:-1]); im[1:,1:][e]=(0,0,200); im=im.copy()
    st=half/5
    for i in range(-5,6):
        p=int(500+i*100); cv2.line(im,(p,0),(p,999),(0,160,0),1); cv2.line(im,(0,p),(999,p),(0,160,0),1); cv2.putText(im,str(int(cx+i*st)),(p+2,12),0,.4,(255,0,0),1); cv2.putText(im,str(int(cy-i*st)),(2,p+12),0,.4,(255,0,0),1)
    for i in range(25,1000,60):
        for j in range(25,1000,60): cv2.putText(im,str(int(Z[i,j]-rel.z0)),(j,i),0,.3,(200,0,200),1)
    cv2.imwrite(name,im)
sheet(-1400,2400,900,sys.argv[1]+'/d_ul.png'); sheet(-50,-1150,900,sys.argv[1]+'/d_gw.png')
