import json,sys,cv2,numpy as np
D=sys.argv[1]; c=json.load(open(D+'/cam.json')); x,y,z,yaw,pit,f=c['cam']; f*=1000; CY=c['cy']
cy,sy=np.cos(yaw),np.sin(yaw); cp,sp=np.cos(pit),np.sin(pit); fw=np.array([cy*cp,sy*cp,-sp]); rt=np.array([sy,-cy,0]); up=np.cross(rt,fw)
def pr(P): d=np.asarray(P,float)-[x,y,z]; w=d@fw; return np.stack([960+f*(d@rt)/w,CY-f*(d@up)/w],-1)
Z=59.
exec(open(D+'/layout.py').read())
im=cv2.imread(D+'/off/vpr2.jpg'); s=2; im=cv2.resize(im,None,fx=s,fy=s,interpolation=cv2.INTER_CUBIC)
def poly(P,col,closed=True): cv2.polylines(im,[np.int32(pr(P)*s)],closed,col,1,cv2.LINE_AA)
for n,(cx,cy_,w,d,turn,ov,hb,he,hr,rl) in L.items():
    F=np.radians(turn); fv=np.array([np.cos(F),np.sin(F)]); u=np.array([-fv[1],fv[0]]); C=np.array([cx,cy_])
    R=lambda a,b,h:np.r_[C+u*a+fv*b,Z+h]
    poly([R(a*w/2,b*d/2,hb) for a,b in((-1,-1),(1,-1),(1,1),(-1,1))],(0,255,255))
    poly([R(a*(w/2+ov),b*(d/2+ov),he) for a,b in((-1,-1),(1,-1),(1,1),(-1,1))],(0,0,255))
    poly([R(-rl/2,0,hr),R(rl/2,0,hr)],(255,0,255),False); q=pr(R(0,0,hr))*s; cv2.putText(im,n,(int(q[0]),int(q[1])),0,.5,(255,255,255),1)
for p in WALL: poly(np.c_[np.array(p),np.full(len(p),Z)],(0,255,0),False)
for r in DECK: poly(np.c_[np.array(r[0]),np.full(len(r[0]),Z+r[1])],(255,160,0))
x0,x1,y0=int(sys.argv[3]),int(sys.argv[4]),int(sys.argv[5]); cv2.imwrite(D+'/'+sys.argv[2],im[y0*s:,x0*s:x1*s])
