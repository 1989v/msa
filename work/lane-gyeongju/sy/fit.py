# lays the published guide map over the map lines: fit.py scale deg x y [x0 x1 y0 y1 out] ; the map point (330,1740) goes to x,y
import sys,cv2,numpy as np,os
S=os.environ['S']+'/sy/'; k,d,x,y=map(float,sys.argv[1:5]); b=list(map(float,sys.argv[5:9])) or [-100,1300,-300,1250]; out=sys.argv[9] if len(sys.argv)>9 else 'fit.png'
P=cv2.imread(S+'plot.png'); M=cv2.imread(S+'tour1_map.png'); K=1.2; X0,Y1=-700,1750; Q=2. # plot px per output px
c,s=np.cos(np.radians(d)),np.sin(np.radians(d))
# map px -> metres
A=np.array([[k*c,k*s,x-k*c*330-k*s*1740],[k*s,-k*c,y-k*s*330+k*c*1740]])
o=(b[1]-b[0])/1500.; W,H=1500,int((b[3]-b[2])/o); T=np.array([[1/o,0,-b[0]/o],[0,-1/o,b[3]/o],[0,0,1]]); B=(T@np.vstack([A,[0,0,1]]))[:2]; m=cv2.warpAffine(M,B,(W,H),flags=cv2.INTER_AREA,borderValue=(255,255,255))
C=(T@np.array([[K,0,X0],[0,-K,Y1],[0,0,1.]]))[:2]; p=cv2.warpAffine(P,C,(W,H),borderValue=(255,255,255)); g=m.min(2).astype(float); g=np.clip(255-(255-g)*3.2,0,255)[...,None]
im=(p.astype(float)*.999*(g/255*.75+.25)); cv2.imwrite(S+out,im.astype(np.uint8)); print(A.round(4).tolist())
