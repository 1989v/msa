import cv2,numpy as np,os; S=os.environ['S']+'/sy/'; W,H=980,588
def pic(a,box=None):
    if box: h,w=a.shape[:2]; a=a[int(h*box[1]):int(h*box[3]),int(w*box[0]):int(w*box[2])]
    k=max(W/a.shape[1],H/a.shape[0]); a=cv2.resize(a,None,fx=k,fy=k,interpolation=cv2.INTER_AREA if k<1 else cv2.INTER_CUBIC); y=(a.shape[0]-H)//2; x=(a.shape[1]-W)//2; return a[y:y+H,x:x+W]
find=lambda n:next(S+d+f for d in('c/w/','b/w/') for f in sorted(os.listdir(S+d)) if f.rsplit('.',1)[0].endswith(n))
R=[('b/w/070',None,'farq',None),('b/w/061',(.38,.33,.92,.90),'hyq',None),('c/w/space10_1_2',None,'myin',None),('c/w/space10_4_7',None,'my7',None),('b/w/171',(0,0,1,.8),'sd',None),('w/020',None,'w20',None),
 ('w/105',None,'w105',None),('b/w/174',(0,0,1,.7),'nl',None),('c/w/space8_1_2',None,'cd',None),('b/w/064',None,'ggair',None),('c/w/space18_4_2',None,'nm3',None),('c/w/space5_1_1',None,'yw',None)]
find=lambda n:S+n+'.img'
Q=[]
for a,b,c,e in R:
    try: Q.append(np.hstack([pic(cv2.imread(find(a)),b),np.full((H,8,3),255,np.uint8),pic(cv2.imread(f'{S}c3/{c}.jpg'),e)]))
    except StopIteration: print('no',a)
cv2.imwrite(S+'c3/cmp1.jpg',np.vstack(Q[:6]),[cv2.IMWRITE_JPEG_QUALITY,90]); cv2.imwrite(S+'c3/cmp2.jpg',np.vstack(Q[6:]),[cv2.IMWRITE_JPEG_QUALITY,90])
