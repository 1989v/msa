"""the cliff of 장군봉 behind the long hall, measured off photo w/023: outlines in pixels of the crop drawn by jg.py (x/2.25, y/2.25+100), depths along the axis of that view from the height model"""
import sys,os,json,numpy as np; sys.path[:0]=[os.environ['S'],os.environ['S']+'/jw']; from solve import ray; import rock
CAM=np.array(rock.J['cam']['023']); WH=rock.J['wh']['023']; TURN=102.; E_=np.array([np.cos(np.radians(TURN)),np.sin(np.radians(TURN))]); S_=np.array([E_[1],-E_[0]]); AT=CAM[:2]
def px(X,Y,D):
    o,d=ray(CAM,(X/2.25,Y/2.25+100),WH); t=D/(d[:2]@E_); return float(d[:2]@S_*t),float(o[2]+d[2]*t)
# name, depth of the outline, front [depth low, depth high], thickness at the top, rounding, roughness, outline
W=[('dome',552,(520,566),60,15,.55,[(296,600),(310,450),(328,385),(352,352),(390,346),(428,327),(466,331),(502,357),(528,386),(545,414),(560,470),(572,600)]),
 ('rib',528,(512,534),40,9,.8,[(372,600),(392,470),(420,420),(462,395),(505,420),(522,470),(530,600)]),
 ('butt',548,(520,560),46,10,.8,[(500,640),(520,500),(538,436),(558,425),(584,447),(608,480),(622,512),(642,534),(664,560),(676,640)]),
 ('mid',592,(556,612),50,11,.6,[(196,600),(212,440),(246,398),(296,384),(338,390),(362,420),(372,600)]),
 ('slab',640,(590,684),40,12,.5,[(2,600),(20,470),(48,428),(90,410),(140,405),(182,411),(216,424),(244,450),(268,500),(282,600)]),
 ('slab2',622,(584,656),30,8,.8,[(96,600),(112,500),(140,455),(190,446),(226,470),(248,520),(256,600)])]
T=[]
for n,D,(f0,f1),b,r,k,q in W:
    L=[[round(v,1) for v in px(x,y,D)] for x,y in q]; z=[p[1] for p in L]; lo,hi=min(z),max(z); T.append(dict(line=L,front=[[round(lo),f0],[round(hi),f1]],back=[[round(lo),f1+b+25],[round(hi),f1+b]],round=r,rough=k))
WARM=[]
def wrm(X,Y,D,rx,rz,k): s,z=px(X,Y,D); WARM.append([round(s,1),round(z,1),rx,rz,k])
wrm(425,470,520,10,10,.8); wrm(415,350,545,22,9,.5); wrm(520,400,540,9,14,.4); wrm(200,460,600,14,12,.5); wrm(60,430,620,18,10,.4)
GX=np.arange(-345,76,15.); GY=np.arange(405,826,15.); R2=rock.land.Relief(36.396866,129.145445,1500)
def args(**k):
    X,Y=np.meshgrid(GX,GY,indexing='ij'); G=R2.raw(X.ravel(),Y.ravel())-rock.zc
    return dict(towers=T,at=[round(float(v),2) for v in AT],turn=TURN,ground=[float(GX[0]),float(GY[0]),15.,len(GX),len(GY),[round(float(v),1) for v in G]],hollows=[],warm=WARM,cell=2.1,coarse=4.6,seed=23,**k)
if __name__=='__main__':
    import juwang,prev,cv2,time; t=time.time(); F,N,_=juwang.tuffwall(**args(shrubs=.012,grow=2.2)); g=N.m['b']; V=np.concatenate(g.v); Q=np.array(g.f); print('faces',len(Q),'far',len(F.m['b'].f),'bushes',sum(map(len,N.inst.values())),round(time.time()-t,1),'s','box',V.min(0).round(),V.max(0).round())
    warm=np.zeros(len(V)); warm[Q.ravel()]=np.array(g.uv)[...,0].ravel(); X,Y=np.meshgrid(np.arange(-500,300,15.),np.arange(200,1200,15.),indexing='ij'); gz=R2.raw(X.ravel(),Y.ravel())-rock.zc; n=X.shape; i=np.arange(n[0]*n[1]).reshape(n); q=np.stack([i[:-1,:-1],i[1:,:-1],i[1:,1:],i[:-1,1:]],-1).reshape(-1,4); Q=np.r_[Q,q+len(V)]; V=np.r_[V,np.c_[X.ravel(),Y.ravel(),gz]]; warm=np.r_[warm,np.full(X.size,-9.)]; sun=np.array([-.45,-.75,.5]); S=os.environ['S']+'/jw/'
    out=[]
    for n_,f,b in(('023','w/023.img',(0,160,330,360)),('040','w/040.img',(0,70,240,215)),('012','f/w/012.img',(380,40,1180,500))):
        cam=list(rock.J['cam'].get(n_) or json.load(open(S+'cams.json'))[n_]); import jobs; wh=jobs.WH[n_]
        if n_=='012': cam[4]=4.9; cam[2]=1.6
        im=prev.shade(V,Q,warm,np.array(cam),wh,sun/np.linalg.norm(sun)); a=cv2.imread(S+f); x0,y0,x1,y1=b; out.append(np.hstack([cv2.resize(c[y0:y1,x0:x1],(900,int((y1-y0)*900/(x1-x0))),interpolation=cv2.INTER_CUBIC) for c in(a,im)]))
    cv2.imwrite(S+'v14.jpg',np.vstack(out))
