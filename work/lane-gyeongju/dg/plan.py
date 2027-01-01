import json,sys,cv2,numpy as np
sys.path.insert(0,'.')
R=json.load(open(sys.argv[1])); x0,y0,x1,y1=map(float,sys.argv[3:7]); s=float(sys.argv[7])
im=np.full((int((y1-y0)*s),int((x1-x0)*s),3),255,np.uint8)
def P(p): return np.int32([[(q[0]-x0)*s,(y1-q[1])*s] for q in p])
import subprocess
try:
    import land
except Exception as e: print(e)
for g in range(int(x0//50*50),int(x1),50): cv2.line(im,tuple(P([[g,y0]])[0]),tuple(P([[g,y1]])[0]),(225,225,225),1); cv2.putText(im,str(g),tuple(P([[g,y0]])[0]+[2,-4]),0,.45,(150,150,150),1)
for g in range(int(y0//50*50),int(y1),50): cv2.line(im,tuple(P([[x0,g]])[0]),tuple(P([[x1,g]])[0]),(225,225,225),1); cv2.putText(im,str(g),tuple(P([[x0,g]])[0]+[2,-4]),0,.45,(150,150,150),1)
for i,t,p in R:
    if i[0]=='n': 
        cv2.circle(im,tuple(int(v) for v in P(p)[0]),4,(0,0,200),-1); continue
    c=(60,60,60) if 'building' in t or 'amenity' in t else {'footway':(0,140,0),'path':(0,180,120),'service':(200,80,0),'residential':(200,0,120)}.get(t.get('highway'),(180,180,0))
    cv2.polylines(im,[P(p)],False,c,3 if t.get('bridge') else 2)
    m=P(p)[len(p)//2]; 
    if x0<p[len(p)//2][0]<x1 and y0<p[len(p)//2][1]<y1: cv2.putText(im,i[-5:]+(' '+t.get('highway','') if 'highway' in t else ' b'),(int(m[0])+3,int(m[1])-3),0,.42,c,1)
cv2.imwrite(sys.argv[2],im)
