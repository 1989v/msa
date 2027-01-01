"""the photographs that show the whole site, from cameras solved with the tower's own size and faces: python views.py jobs | sheet <folder>"""
import numpy as np,sys,cv2,os
S=os.environ['S']+'/gg/'
# file, eye x y z, axis bearing, pitch, focal length and picture size (1400 wide), hour
V=dict(p11=('p/11.img',95.6,42.5,-3.1,220.4,3.2,1361,938,11),p18=('p/18.img',40.3,22.1,-.4,215.9,8.8,1010,710,10),q07=('q/07.img',41.3,28.3,-5.6,245.7,18.,933,933,16),q24=('q/24.img',23.3,-44.4,-5.4,126.8,23.5,1089,933,10),q05=('q/05.img',-36.5,-41.5,1.9,23.9,8.4,1089,933,17),q33=('q/33.img',-18.4,-37.2,1.7,37.,2.2,933,933,12))
if sys.argv[1]=='jobs':
    for n,(f,x,y,z,a,p,F,h,t) in V.items(): a,p=np.radians([a,p]); print(h,round(float(np.degrees(2*np.arctan(h/2/F))),2),f'{n}={x},{y},{z},{x+60*np.cos(a):.2f},{y+60*np.sin(a):.2f},{z+60*np.tan(p):.2f}:1:{t}')
else:
    o=S+sys.argv[2]+'/'; R=[]
    for n,(f,*_,h,t) in V.items():
        if not os.path.exists(o+n+'.jpg'): continue
        a,b=cv2.imread(S+f),cv2.imread(o+n+'.jpg'); k=900; H=int(k*h/1400); R.append(np.hstack([cv2.resize(a,(k,H)),np.full((H,8,3),255,np.uint8),cv2.resize(b,(k,H))]))
    for i in range(0,len(R),2): cv2.imwrite(o+f'site{i//2+1}.jpg',np.vstack(R[i:i+2]),[1,88])
