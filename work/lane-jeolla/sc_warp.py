import numpy as np,cv2,os,sys,json
S=os.environ['S']; im=cv2.imread(S+'/sc/doc/top.jpg'); H=np.load(S+'/sc/topH.npy'); o,x0,x1,y0,y1,f=sys.argv[1],*map(float,sys.argv[2:7]); W,Hh=int((x1-x0)*f),int((y1-y0)*f); OX,OY=2,3.3
M=np.array([[f,0,(OX-x0)*f],[0,-f,(y1-OY)*f],[0,0,1]])@H; g=cv2.warpPerspective(im,M,(W,Hh),flags=cv2.INTER_CUBIC)
if len(sys.argv)>7:
    d=json.load(open('~/IdeaProjects/msa-diorama-jeolla/portal-fe/public/dioramas/tours/tour-1919548.json'))
    for a in d['areas']:
        for r in [a['ring']]+a.get('holes',[]): cv2.polylines(g,[np.int32([((r[i]-x0)*f,(y1+r[i+1])*f) for i in range(0,len(r),2)])],True,(0,220,255),1)
st=10
for gx in range(int(np.ceil(x0/st))*st,int(x1)+1,st): cv2.line(g,(int((gx-x0)*f),0),(int((gx-x0)*f),Hh),(255,255,255) if gx%50==0 else (150,150,150),1); cv2.putText(g,str(gx),(int((gx-x0)*f)+2,10),0,.35,(0,255,255),1)
for gy in range(int(np.ceil(y0/st))*st,int(y1)+1,st): cv2.line(g,(0,int((y1-gy)*f)),(W,int((y1-gy)*f)),(255,255,255) if gy%50==0 else (150,150,150),1); cv2.putText(g,str(gy),(2,int((y1-gy)*f)-2),0,.35,(0,255,255),1)
cv2.imwrite(o,g)
