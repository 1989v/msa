"""cameras of the temple photographs and the places of the cliff's corners, solved together: known are the outlines of the halls on the map, unknown the heights, the cameras and the corners of the rock"""
import sys,os,numpy as np,json; sys.path.insert(0,os.environ['S']); from solve import axes; from scipy.optimize import least_squares
WH={'064':(940,627),'065':(940,627),'017':(800,600),'040':(580,388),'002':(1280,843),'023':(860,573),'016':(800,604)}
O={
'064':dict(KL=(92,314),KR=(808,324),KrL=(303,264),KrR=(632,270),KcL=(247,545),KcR=(675,545),BrL=(885,153),L1=(5,118),L2l=(72,80),L2r=(115,87),Al=(150,50),N=(196,42),Bl=(197,27),Br=(238,36),M=(262,70),Cr=(303,75),Dn=(342,165),Dt=(358,154),Dr=(376,172),Af=(121,168)),
'065':dict(BL=(302,352),BR=(619,330),BrL=(368,301),BrR=(629,271),KL=(112,391),KR=(297,364),KrL=(208,353),PT=(372,382),L1=(345,199),L2l=(374,167),L2r=(398,167),Al=(417,143),N=(440,132),Bl=(441,121),Br=(470,120),M=(481,140),Cr=(515,138),Dn=(540,190),Dt=(550,181),Dr=(565,196),Af=(398,222)),
'017':dict(BL=(241,267),BR=(704,228),BrL=(331,207),BrR=(678,165),KL=(32,327),KR=(258,306),KrL=(146,284),PT=(340,287),PB=(337,474),L1=(306,151),L2l=(338,120),L2r=(362,120),Al=(382,90),N=(405,85),Bl=(407,75),Br=(434,76),M=(444,92),Cr=(483,91),Af=(360,172)),
'040':dict(BL=(316,222),BrL=(377,174),PT=(347,245),PB=(346,352),L1=(402,113),L2l=(424,87),L2r=(440,84),Al=(455,60),N=(474,55),Bl=(477,45),Br=(500,42),M=(510,54),Cr=(543,49),Dn=(566,92),Af=(442,125)),
'002':dict(BL=(788,603),BR=(1144,598),BrL=(811,537),BrR=(1115,533),KL=(497,624),KrL=(575,583),PT=(954,638),PB=(955,738),L1=(362,271),L2l=(425,219),L2r=(474,222),Al=(510,178),N=(555,170),Bl=(558,153),Br=(610,162),M=(622,190),Cr=(687,190),Dn=(722,286),Dt=(742,274),Dr=(767,300),Af=(478,325)),
'023':dict(KL=(606,416),KrL=(650,390),KrR=(741,381),BL=(785,387),BrL=(793,347),YR=(369,417),YrR=(311,382),L1=(560,242),L2l=(583,218),L2r=(610,215),Al=(622,187),N=(640,180),Bl=(643,172),Br=(668,170),M=(682,180),Cr=(718,175),Dn=(744,220),Dt=(757,209),Dr=(770,224),Af=(612,260)),
}
G=['L1','L2l','L2r','Al','N','Bl','Br','M','Cr','Dn','Dt','Dr','Af']
H0=dict(heb=6.6,hrb=10.2,hek=5.2,hrk=7.8,s=3.8,px=42.5,py=-19.4,pt=5.0,pb=.4,hey=4.4,hry=7.4,ya=3.,w=4.4,f=2.6,hk=1.6); HK=list(H0)
SG=dict(heb=.8,hrb=1.2,hek=.8,hrk=1.,s=1.2,px=4,py=4,pt=.5,pb=.3,hey=.7,hry=1.,ya=1.5,w=.5,f=.5,hk=.4)
def pts(h,g):
    c=np.array([63.5,9.8]); d=np.array([.289,-.957]); n=np.array([-.956,-.292]); y=np.array([.973,.231])
    P=dict(BL=(44.9,-6.1,h['heb']),BR=(54.5,-20.,h['heb']),BrL=(49.9,-2.75,h['hrb']),BrR=(59.45,-16.65,h['hrb']),KL=(57.9,14.4,h['hek']),KR=(61.4,2.8,h['hek']),KrL=(*(c-d*h['s']),h['hrk']),KrR=(*(c+d*h['s']),h['hrk']),PT=(h['px'],h['py'],h['pt']),PB=(h['px'],h['py'],h['pb']),YR=(15.8,-3.5,h['hey']),YrR=(*(np.array([14.15,3.5])-y*h['ya']),h['hry']),KcL=(*(c+n*h['f']-d*h['w']),h['hk']),KcR=(*(c+n*h['f']+d*h['w']),h['hk']))
    P.update({k:tuple(g[i]) for i,k in enumerate(G)}); return P
def proj(p,X,wh): F,R,U=axes(*p[3:6]); d=X-p[:3]; z=max(d@F,.5); return np.array([wh[0]/2+p[6]*(d@R)/z,wh[1]/2-p[6]*(d@U)/z])
K=list(O)
def res(v,K=K,only=None):
    h=dict(zip(HK,v[:len(HK)])); g=v[len(HK):len(HK)+39].reshape(-1,3); P=pts(h,g); r=[(h[k]-H0[k])/SG[k]*2 for k in HK]; r+=list(((g-[330,440,110])/[150,150,80]).ravel()*.3)
    for i,k in enumerate(K):
        p=v[len(HK)+39+7*i:][:7]; W=WH[k]; r+=[(p[2]-2.)/.8*2,p[5]*1.5,(p[6]/W[0]-.95)/.4]
        for n,u in O[k].items():
            if only and n not in only: continue
            r+=list((proj(p,np.array(P[n]),W)-u)/W[0]*1000*(.6 if n in('KR','PB','YR') else 1))
    return np.array(r)
if __name__=='__main__':
    GU={'064':(45,4,2,18,5),'065':(12,-45,2,45,5),'017':(25,-30,2,40,5),'040':(22,-32,2,55,5),'002':(-10,-60,2,45,6),'023':(5,-40,2,60,6)}
    g0=np.array([[330,440,110.]]*13); g0[:,0]+=np.linspace(-50,50,13); g0[:,1]-=np.linspace(-50,50,13); B=('BL','BR','BrL','BrR','KL','KR','KrL','KrR','PT','PB','YR','YrR','KcL','KcR'); cam=[]
    for k in K:
        best=None
        for dx in(-15,0,15):
            for dy in(-15,0,15):
                for fk in(.7,1.1):
                    q=GU[k]; v0=np.r_[list(H0.values()),g0.ravel(),q[0]+dx,q[1]+dy,q[2],q[3],q[4],0,WH[k][0]*fk]; fix=len(HK)+39
                    f=lambda c:res(np.r_[v0[:fix],c],[k],B)
                    r=least_squares(f,v0[fix:],x_scale=[10,10,1,10,10,2,300],loss='soft_l1',f_scale=5,max_nfev=300)
                    if best is None or r.cost<best.cost: best=r
        print(k,best.x.round(1),round(best.cost,1)); cam.append(best.x)
    # first places of the corners from the two widest apart cameras
    v=np.r_[list(H0.values()),g0.ravel(),np.concatenate(cam)]
    r=least_squares(res,v,x_scale=np.r_[np.ones(len(HK)),np.full(39,50),np.tile([10,10,1,10,10,2,300],len(K))],loss='soft_l1',f_scale=4,max_nfev=4000); v=r.x
    print('cost',r.cost); h=dict(zip(HK,v[:len(HK)].round(2))); print(h); g=v[len(HK):len(HK)+39].reshape(-1,3); [print(k,x.round(1),'dist',round(float(np.hypot(x[0]-20,x[1]+30)))) for k,x in zip(G,g)]
    P=pts(dict(zip(HK,v[:len(HK)])),g)
    for i,k in enumerate(K): p=v[len(HK)+39+7*i:][:7]; print(k,p.round(1),{n:tuple((proj(p,np.array(P[n]),WH[k])-u).round().astype(int).tolist()) for n,u in O[k].items()})
    json.dump(dict(h={k:float(x) for k,x in zip(HK,v)},g={k:x.tolist() for k,x in zip(G,g)},cam={k:v[len(HK)+39+7*i:][:7].tolist() for i,k in enumerate(K)}),open(os.environ['S']+'/jw/ba.json','w'))
