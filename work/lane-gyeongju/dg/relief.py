import sys,json,cv2,numpy as np; sys.path.insert(0,'.'); import land
o={'lat':35.438805,'lon':127.828698}; z=land.Relief(o['lat'],o['lon'],450,[],hill=True)
x0,y0,x1,y1=-360,-340,-60,20; s=4
xs=np.arange(x0,x1+1,1.); ys=np.arange(y0,y1+1,1.); X,Y=np.meshgrid(xs,ys); Z=np.vectorize(lambda a,b:float(z.at(a,b)))(X,Y) 
print(Z.min(),Z.max()); np.save(sys.argv[1]+'.npy',Z)
im=np.full(((y1-y0)*s,(x1-x0)*s,3),255,np.uint8)
P=lambda p:np.int32([[(q[0]-x0)*s,(y1-q[1])*s] for q in p])
import skimage.measure as sk
for l in range(int(Z.min()//2*2),int(Z.max())+1,2):
    for c in sk.find_contours(Z,l): 
        p=np.stack([c[:,1]+x0,c[:,0]+y0],1); cv2.polylines(im,[P(p)],False,(150,190,230) if l%10 else (60,110,200),1)
        if l%4==0 and len(p)>30: m=P(p)[len(p)//2]; cv2.putText(im,str(l),(int(m[0]),int(m[1])),0,.5,(40,60,160),1)
for i,t,p in json.load(open(sys.argv[2])):
    if i[0]=='w' and ('highway' in t or 'building' in t): cv2.polylines(im,[P(p)],False,(90,90,90) if 'highway' in t else (0,0,0),2)
for g in range(-350,-60,50): cv2.putText(im,str(g),(int((g-x0)*s),14),0,.5,(0,0,0),1); cv2.line(im,(int((g-x0)*s),0),(int((g-x0)*s),im.shape[0]),(230,230,230),1)
for g in range(-300,20,50): cv2.putText(im,str(g),(2,int((y1-g)*s)),0,.5,(0,0,0),1); cv2.line(im,(0,int((y1-g)*s)),(im.shape[1],int((y1-g)*s)),(230,230,230),1)
cv2.imwrite(sys.argv[1],im)
