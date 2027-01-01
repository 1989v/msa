"""plan of the near reed bed with the gullies read off the photograph: python plan_sc.py out.png x0 y0 x1 y1 scale"""
import sys,os,json; S_=os.path.expanduser('~/.cache/msa-diorama/lane-jeju'); sys.path[:0]=[os.getcwd(),S_]
import numpy as np,cv2; from isl_sc import bp,EYE
a=next(l for l in json.load(open('landmarks.json')) if l['id']=='suncheon-marsh')['args']; out,x0,y0,x1,y1,k=sys.argv[1],*map(float,sys.argv[2:7])
im=np.full((int((y1-y0)*k),int((x1-x0)*k),3),(190,200,215),np.uint8); p=lambda q:np.round(np.c_[(np.array(q,float)[:,0]-x0)*k,(y1-np.array(q,float)[:,1])*k]).astype(int)
for q in a['beds']: cv2.fillPoly(im,[p(q)],(120,190,130)); cv2.polylines(im,[p(q)],True,(40,110,40),1)
for q in a['pools']: cv2.fillPoly(im,[p(q)],(190,200,215))
r=np.array(a['river']); cv2.polylines(im,[p(r[:,:2])],False,(200,120,40),3)
for w in a['walks']: cv2.polylines(im,[p(np.array(w)[:,:2])],False,(0,80,160),2)
for i,s in enumerate(a.get('seams',[])): cv2.polylines(im,[p(s)],False,(20,20,20),2); cv2.putText(im,str(i),tuple(map(int,p(s)[0])),0,.6,(0,0,200),2)
for i,c in enumerate({'line':g[0]} for g in a.get('gullies',[])): cv2.polylines(im,[p(c['line'])],False,(200,0,160),2); cv2.putText(im,f'c{i}',tuple(map(int,p(c['line'])[0])),0,.6,(160,0,160),2)
for u in(0,240,480,720,960): cv2.polylines(im,[p(np.array([bp(u,v) for v in range(600,300,-20)]))],False,(0,0,255) if u in(0,960) else (150,150,255),1)
for v in(600,560,520,480,440,400): q=np.array([bp(u,v) for u in range(0,961,60)]); cv2.polylines(im,[p(q)],False,(255,160,160),1); cv2.putText(im,str(v),tuple(map(int,p(q)[8])),0,.5,(200,60,60),1)
for x in range(int(x0//100*100),int(x1),100): cv2.putText(im,str(x),(int((x-x0)*k),14),0,.45,(0,0,0),1); cv2.line(im,(int((x-x0)*k),0),(int((x-x0)*k),im.shape[0]),(170,170,170),1)
for y in range(int(y0//100*100),int(y1),100): cv2.putText(im,str(y),(2,int((y1-y)*k)),0,.45,(0,0,0),1); cv2.line(im,(0,int((y1-y)*k)),(im.shape[1],int((y1-y)*k)),(170,170,170),1)
cv2.imwrite(out,im)
