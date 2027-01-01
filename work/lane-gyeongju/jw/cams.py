"""cameras of the other photographs against the solved cliff, halls and skyline"""
import sys,os,json,numpy as np; sys.path.insert(0,os.environ['S']+'/jw'); from ba3 import axes,proj; import sky; from solve import ray,at_z; from scipy.optimize import least_squares
D=json.load(open(os.environ['S']+'/jw/ba.json')); P={k:np.array(v) for k,v in D['P'].items()}
yc,ya=np.array([-.4,.1]),np.radians(-77+90)   # long hall: outline of the map, 30 x 14.4
ax=np.array([np.cos(ya),np.sin(ya)]); fr=np.array([np.cos(np.radians(-77)),np.sin(np.radians(-77))])
YO=dict(yEL=(yc-ax*15+fr*7.2),yER=(yc+ax*15+fr*7.2),yRL=(yc-ax*10.3),yRR=(yc+ax*10.3))
PH={
'009':((720,497),dict(L1=(314,150),L2l=(351,118),L2r=(382,118),Al=(403,86),N=(424,76),Bl=(427,68),Br=(455,68),M=(464,82),Cr=(505,79),Dn=(536,131),Dt=(550,125),Dr=(565,138),BrL=(587,296),BL=(577,331),KrL=(455,329),KrR=(535,322)),[(600,140),(650,133),(715,145)]),
'006':((720,497),dict(L1=(265,161),L2l=(277,147),L2r=(292,148),Al=(307,127),N=(317,126),Bl=(320,120),Br=(334,122),M=(340,135),Cr=(356,135),Dn=(369,167),Dt=(376,161),Dr=(383,170)),[(3,158),(12,170),(25,185),(50,200),(80,226)]),
'005':((720,453),dict(L1=(600,18)),[(5,14),(20,22),(40,33),(63,42),(80,74),(100,88),(112,110),(130,128),(150,155),(172,170),(420,135),(450,115),(500,95),(540,78),(565,69)]),
'012':((1280,853),{},[(210,148),(300,160),(430,128),(500,135),(560,115),(620,92),(720,69),(780,90),(850,58),(880,60),(940,82),(960,120),(1000,140),(1020,180),(1060,200),(1100,240)]),
'030':((640,426),dict(L1=(224,133),L2l=(245,114),L2r=(268,113),Al=(283,97),N=(300,92),Bl=(303,83),Br=(330,86),M=(337,97),Cr=(366,97),Dn=(385,140),Dt=(392,134),Dr=(408,145)),[(10,210),(60,196),(120,181),(200,162),(430,148),(470,153),(500,157)]),
'000':((699,466),{},[(350,262),(480,242),(495,243)]),
}
def skyres(p,wh,uv):
    F,R,U=axes(*p[3:6]); uv=np.array(uv,float); d=F+(uv[:,:1]-wh[0]/2)/p[6]*R-(uv[:,1:]-wh[1]/2)/p[6]*U; az=np.degrees(np.arctan2(d[:,1],d[:,0])); el=np.degrees(np.arctan2(d[:,2],np.hypot(d[:,0],d[:,1]))); i=np.argsort(az); a,e,_=sky.sky(p[0],p[1],2.,az[i],3500,500); return el-np.interp(az,a,e)
def fit(k,starts,f0,ztol=1.5,extra={},fs=.25,zoff=1.6,show=True):
    wh,O,SK=PH[k]; O={**O,**extra}; best=None
    def res(p):
        z=float(sky.r.raw(np.array([p[0]]),np.array([p[1]]))[0]-sky.z0)+zoff; r=[(p[2]-z)/ztol,p[5]*.7,(p[6]/wh[0]-f0)/fs*2]
        for a,u in O.items():
            q=P[a] if a in P else extra3[a]; r+=list((proj(p,q,wh)-u)/wh[0]*(700 if a in('L1','L2l','L2r','Al','N','Bl','Br','M','Cr','Dn','Dt','Dr') else 300))
        if len(SK)>3 or not O: r+=list(skyres(p,wh,SK)*1.5)
        return np.array(r)
    for s in starts:
        for f in(f0*.8,f0*1.2): 
            r=least_squares(res,np.r_[s[0],s[1],1.6,s[2],8,0,f*wh[0]],x_scale=[20,20,1,10,8,2,200],loss='soft_l1',f_scale=2,max_nfev=300)
            if best is None or r.cost<best.cost: best=r
    p=best.x
    if show: print(k,'cost',round(best.cost,1),p.round(1),'f/W',round(p[6]/wh[0],2),{a:tuple((proj(p,P[a] if a in P else extra3[a],wh)-u).round().astype(int).tolist()) for a,u in O.items()},'sky',skyres(p,wh,SK).round(1).tolist())
    return p
extra3={}
if __name__=='__main__':
    for h,(e,r_) in dict(a=(4.6,7.6)).items(): extra3.update(yEL=np.r_[YO['yEL'],e],yER=np.r_[YO['yER'],e],yRL=np.r_[YO['yRL'],r_],yRR=np.r_[YO['yRR'],r_])
    out={}
    out['009']=fit('009',[(-30,-90,50),(-60,-120,50),(0,-80,60)],.8,3.)
    out['006']=fit('006',[(-60,-200,55),(0,-180,60),(20,-250,65)],.75,3.)
    out['030']=fit('030',[(-20,-70,52),(-60,-120,52),(-100,-160,50)],1.,3.)
    out['012']=fit('012',[(0,-40,95),(-10,-60,100)],.8,2.,dict(yEL=(165,492),yER=(1205,490),yRL=(330,350),yRR=(1043,350)))
    out['005']=fit('005',[(10,-50,80),(0,-60,80),(-10,-40,80)],.9,2.,dict(yER=(233,272),yRR=(147,217)))
    json.dump({k:v.tolist() for k,v in out.items()},open(os.environ['S']+'/jw/cams.json','w'))
