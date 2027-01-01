import cv2,numpy as np,os,sys; S=os.environ['S']+'/sy/'; W,H=980,588; D=sys.argv[1]
def pic(a,box=None):
    if box: h,w=a.shape[:2]; a=a[int(h*box[1]):int(h*box[3]),int(w*box[0]):int(w*box[2])]
    k=max(W/a.shape[1],H/a.shape[0]); a=cv2.resize(a,None,fx=k,fy=k,interpolation=cv2.INTER_AREA if k<1 else cv2.INTER_CUBIC); y=(a.shape[0]-H)//2; x=(a.shape[1]-W)//2; return a[y:y+H,x:x+W]
R=[('c/w/space5_1_1',None,D+'/yw',None),('c/w/space8_1_2',(.3,.15,1,.85),D+'s/cd',(.3,.12,.95,.82)),('c/w/space8_1_1',None,D+'s/cd2',(.15,.05,.95,.95)),('b/w/064',None,D+'s/ggair',None),('b/w/070',None,D+'s/far',None),('b/w/174',(0,0,1,.62),D+'s/nlr',None),('b/w/171',(0,0,1,.8),D+'s/my',None)]
Q=[]
for a,b,c,e in R:
    try: p=cv2.imread(S+a+'.img'); m=cv2.imread(S+c+'.jpg'); Q.append(np.hstack([pic(p,b),np.full((H,8,3),255,np.uint8),pic(m,e)]))
    except Exception as x: print('no',a,c,x)
cv2.imwrite(f'{S}{D}/cmpA.jpg',np.vstack(Q[:3]),[1,90]); cv2.imwrite(f'{S}{D}/cmpB.jpg',np.vstack(Q[3:]),[1,90])
