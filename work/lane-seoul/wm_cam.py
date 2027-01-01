# War Memorial: one frame for three photos. local x along the front, y into the building, z over the lower forecourt
import numpy as np
from scipy.optimize import least_squares
W={'o':(1600,1200),'j':(1920,1440),'i':(800,533)}
cj=lambda x,y:(x*1920/1900,540+y*1920/1900)          # the crops the numbers were read from
co=lambda x,y:(440+x/3,480+y/3); cl=lambda x,y:(x/3,560+y/3); cr=lambda x,y:(1000+x/3,560+y/3); cs=lambda x,y:(x*1600/1900,830+(y-500)*1600/1900)
ci=lambda x,y:(x*800/1100,150+(y-945)*383/527)
# parameters of the building
P=dict(hB=22.8,wA=12.5,wB=23.,yW=11.,wW=70.,hW=22.,hA=24.,hF=6.,wO=9.5,yb=-131.,yt=-111.,rb=2.,zt=2.,rt=2.,sb=6.,st=6.,ww=13.)
K=list(P)
def pts(p): return {
 'Btl':(-p['wB'],0,p['hB']),'Btr':(p['wB'],0,p['hB']),'Atl':(-p['wA'],-.5,p['hA']),'Atr':(p['wA'],-.5,p['hA']),'Ofl':(-p['wO'],0,p['hF']),'Ofr':(p['wO'],0,p['hF']),
 'Wtl':(-p['wW'],p['yW'],p['hW']),'Wtr':(p['wW'],p['yW'],p['hW']),'rbl':(-p['rb'],p['yb'],0),'rbr':(p['rb'],p['yb'],0),'rtl':(-p['rt'],p['yt'],p['zt']),'rtr':(p['rt'],p['yt'],p['zt']),
 'sbl':(-p['sb'],p['yb'],0),'sbr':(p['sb'],p['yb'],0),'stl':(-p['st'],p['yt'],p['zt']),'str':(p['st'],p['yt'],p['zt']),'al':(-61.7,0,p['hF']),'ar':(61.7,0,p['hF']),'wbl':(-p['ww'],p['yb'],0),'wbr':(p['ww'],p['yb'],0),'wtl':(-p['ww'],p['yt'],p['zt']),'wtr':(p['ww'],p['yt'],p['zt']),'eb':(-9.5,-12.,p['zt']+.15)}
O={'j':dict(wbl=cj(313,452),wbr=cj(1803,451),al=cj(347,290),ar=cj(1600,290),eb=cj(850,319),Btl=cj(731,91),Btr=cj(1215,91),Atl=cj(834,90),Atr=cj(1112,90),Ofl=cj(873,283),Ofr=cj(1073,283),Wtl=cj(305,108),Wtr=cj(1640,108),rbl=cj(900,451),rbr=cj(1197,451),rtl=cj(925,320),rtr=cj(1077,320),sbl=cj(607,449),sbr=cj(1480,449),stl=cj(783,320),str=cj(1218,320)),
   'o':dict(al=cl(25,872),ar=cr(1612,845),eb=co(530,1196),Btl=co(113,365),Btr=cr(224,112),Atl=co(515,345),Atr=co(1502,342),Ofl=co(640,1080),Ofr=co(1390,1076),Wtr=cr(1732,178),rbl=cs(720,768),rbr=cs(1207,768),rtl=cs(832,559),rtr=cs(1043,559),sbl=cs(237,757),sbr=cs(1655,746),stl=cs(620,560),str=cs(1258,557)),
   'i':dict(Btl=ci(378,1030),Btr=ci(712,1030),Atl=ci(450,1029),Atr=ci(638,1029),Ofl=ci(480,1158),Ofr=ci(608,1158),Wtl=ci(99,1046),Wtr=ci(991,1046),rtl=ci(478,1180),rtr=ci(608,1180),stl=ci(330,1180),str=ci(745,1180))}
def proj(c,q,wh):   # c: x,y,z, yaw, pitch, roll, log f
    x,y,z,a,b,r,lf=c; q=np.asarray(q,float)-[x,y,z]; ca,sa,cb,sb=np.cos(a),np.sin(a),np.cos(b),np.sin(b)
    R=np.array([ca,-sa,0]); F=np.array([sa*cb,ca*cb,sb]); U=np.cross(R,F); u,v,d=q@R,q@U,q@F; cr_,sr=np.cos(r),np.sin(r); f=np.exp(lf); u,v=u*cr_+v*sr,-u*sr+v*cr_
    return np.stack([wh[0]/2+f*u/d,wh[1]/2-f*v/d],-1)
names=list(O); c0={'j':[0,-152,1.6,0,.0,0,np.log(1640)],'o':[0,-146,1.6,0,.0,0,np.log(1900)],'i':[0,-130,2.5,0,.0,0,np.log(800)]}
fix={'yW':11.5}; free=[k for k in K if k not in fix]
v0=np.r_[[P[k] for k in free],*[c0[n] for n in names]]
def unpack(v): p=dict(P,**fix); p.update(zip(free,v)); return p,{n:v[len(free)+7*i:len(free)+7*i+7] for i,n in enumerate(names)}
def res(v):
    p,c=unpack(v); q=pts(p); out=[]
    for n in names:
        k=list(O[n]); d=(proj(c[n],[q[a] for a in k],W[n])-np.array([O[n][a] for a in k]))*(1600/W[n][0]); out.append(d.ravel()/3); 
        out.append([(c[n][2]-(1.6 if n!='i' else 2.2))/.5*(n!='i'),c[n][5]/.01,(np.exp(c[n][6])/W[n][0]-.95)/.25])
    out+=[[(p['yb']+129)/3,(p['yt']+98)/2,(p['ww']-13)/.7,(p['wW']-70.7)/1.,(p['rb']-p['rt'])/.05,(p['sb']-p['st'])/.05]]; return np.concatenate(out)
if __name__=='__main__':
    s=least_squares(res,v0,loss='soft_l1',x_scale='jac',max_nfev=4000); p,c=unpack(s.x); print('cost',s.cost); print({k:round(float(a),2) for k,a in p.items()})
    for n in names:
        k=list(O[n]); q=pts(p); d=proj(c[n],[q[a] for a in k],W[n])-np.array([O[n][a] for a in k]); print(n,np.round(c[n][:6],3),'f',round(float(np.exp(c[n][6]))),'hfov',round(float(2*np.degrees(np.arctan(W[n][0]/2/np.exp(c[n][6])))),1)); print('   ',{a:tuple(np.round(b).astype(int).tolist()) for a,b in zip(k,d)})
    np.save('~/.cache/msa-diorama/lane-seoul/wm_cam.npy',s.x)
