"""장군봉: the height model drawn from the cameras of three photos beside the photos, to find how far the cliff stands"""
import sys,os,json,numpy as np,cv2; sys.path[:0]=[os.environ['S'],os.environ['S']+'/jw']; import rock,jobs; from solve import axes,ray
R=rock.land.Relief(36.396866,129.145445,1500); zc=float(rock.land.Relief(36.396866,129.145445,450).raw(np.array([20.]),np.array([-30.]))[0]); S=os.environ['S']+'/jw/'
def hit(cam,uv,wh,lo=120,hi=1900):
    """where a line of sight meets the height model: depth along the ground, place, height"""
    F,Rr,U=axes(*cam[3:6]); d=F+Rr*((uv[:,0:1]-wh[0]/2)/cam[6])-U*((uv[:,1:2]-wh[1]/2)/cam[6]); d/=np.hypot(d[:,0],d[:,1])[:,None]; t=np.arange(lo,hi,5.); out=np.full((len(uv),4),np.nan)
    for i,v in enumerate(d):
        p=np.array(cam[:3])+t[:,None]*v; g=R.raw(p[:,0],p[:,1])-zc; k=np.nonzero(p[:,2]<g)[0]
        if len(k): out[i]=[t[k[0]],*p[k[0]]]
    return out
if __name__=='__main__':
    row=[]
    for n,f,box in(('023','w/023.img',(0,100,400,420)),('040','w/040.img',(0,60,330,260)),('012','f/w/012.img',(380,0,1180,420))):
        cam=(jobs.J['cam'].get(n) or jobs.C[n]); cam=list(cam); wh=jobs.WH[n]
        if n=='012': cam[4]=4.9; cam[2]=1.6
        im=cv2.imread(S+f); x0,y0,x1,y1=box; k=900/(x1-x0); st=max(1,(x1-x0)//130); U,V=np.meshgrid(np.arange(x0,x1,st),np.arange(y0,y1,st)); h=hit(cam,np.c_[U.ravel(),V.ravel()].astype(float),wh); D=h[:,0].reshape(U.shape)
        pic=np.zeros((*D.shape,3),np.uint8); q=np.nan_to_num((D-200)/1400,nan=1.05).clip(0,1); pic=cv2.applyColorMap((q*255).astype(np.uint8),cv2.COLORMAP_TURBO); pic[np.isnan(D)]=255; pic=cv2.resize(pic,(900,int((y1-y0)*k)),interpolation=cv2.INTER_NEAREST); a=cv2.resize(im[y0:y1,x0:x1],(900,int((y1-y0)*k)),interpolation=cv2.INTER_CUBIC)
        e=cv2.resize((np.isnan(D)).astype(np.uint8),(900,a.shape[0]),interpolation=cv2.INTER_NEAREST); a[cv2.morphologyEx(e,cv2.MORPH_GRADIENT,np.ones((3,3)))>0]=(0,0,255)
        for c in(a,pic):
            for x in range(0,900,100): cv2.putText(c,str(round(x0+x/k)),(x,12),0,.4,(255,0,255),1)
            for y in range(100,c.shape[0],100): cv2.putText(c,str(round(y0+y/k)),(0,y),0,.4,(255,0,255),1)
        for u in np.linspace(x0,x1,7)[1:-1].astype(int): i=(u-x0)//st; print(n,'x',u,[None if np.isnan(v) else int(v) for v in D[::max(1,len(D)//12),i]])
        row.append(np.hstack([a,pic]))
    cv2.imwrite(S+'v13.jpg',np.vstack(row))
