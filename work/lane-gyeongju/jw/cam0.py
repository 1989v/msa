import sys,os,numpy as np,json; sys.path.insert(0,os.environ['S']+'/jw'); from ba3 import axes,proj; import sky; from scipy.optimize import least_squares
W=(800,534); SKL=[(80,72),(120,76),(180,84),(240,98),(270,112),(300,113),(330,118),(360,126),(645,163),(680,158),(720,152),(770,142),(798,136)]
def azel(p,uv):
    F,R,U=axes(*p[3:6]); uv=np.array(uv,float); d=F+(uv[:,:1]-400)/p[6]*R-(uv[:,1:]-267)/p[6]*U; return np.degrees(np.arctan2(d[:,1],d[:,0])),np.degrees(np.arctan2(d[:,2],np.hypot(d[:,0],d[:,1])))
def sk(x,y,z,az):
    d=np.r_[np.arange(300,1000,10),np.arange(1000,4200,25)]; a=np.radians(az)[:,None]; X=x+d*np.cos(a); Y=y+d*np.sin(a); E=np.degrees(np.arctan2(sky.r.raw(X,Y)-sky.z0-z-d**2/1.27e7,d)); i=E.argmax(1); return E[np.arange(len(az)),i],d[i]
def res(p): az,el=azel(p,SKL); e,_=sk(p[0],p[1],p[2],az); return np.r_[(el-e)*2,(p[0]+190)/80,(p[1]-790)/80,(p[2]-float(sky.r.raw(np.array([p[0]]),np.array([p[1]]))[0]-sky.z0)-5)/12,p[5]*.7]
out=[]
for f in(600,750,900,1100):
    for yaw in(-65,-55,-45,-35):
        for a,b in((-190,790),(-120,760),(-230,720)):
            r=least_squares(res,[a,b,300,yaw,-3,0,f],x_scale=[30,30,20,5,5,2,200],loss='soft_l1',f_scale=1.5,max_nfev=150); out.append((r.cost,r.x))
out.sort(key=lambda t:t[0])
for c,x in out[:6]: print(round(c,2),x.round(1),(res(x)[:13]/2).round(1).tolist())
p=out[0][1]; json.dump(p.tolist(),open(os.environ['S']+'/jw/cam0.json','w'))
for n,uv in dict(endR=(664,290),top6=(628,148),top5=(585,142),top4=(478,143),top3=(415,128),top2=(360,145),foot2=(365,300),foot3=(435,300),foot4=(525,297)).items():
    az,el=azel(p,[uv]); print(n,az.round(1),el.round(1),[(d,(p[:2]+d*np.array([np.cos(np.radians(az[0])),np.sin(np.radians(az[0]))])).round().astype(int).tolist(),round(p[2]+d*np.tan(np.radians(el[0])))) for d in(500,600,700)])
