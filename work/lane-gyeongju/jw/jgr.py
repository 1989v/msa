"""the cliff of 장군봉 behind the long hall, measured off photo w/023: outlines in pixels of the crop drawn by jg.py (x/2.25, y/2.25+100), depths along the axis of that view from the height model"""
import sys,os,json,numpy as np; sys.path[:0]=[os.environ['S'],os.environ['S']+'/jw']; from solve import ray; import rock
CAM=np.array(rock.J['cam']['023']); WH=rock.J['wh']['023']; TURN=102.; E_=np.array([np.cos(np.radians(TURN)),np.sin(np.radians(TURN))]); S_=np.array([E_[1],-E_[0]]); AT=CAM[:2]
def px(X,Y,D):
    o,d=ray(CAM,(X/2.25,Y/2.25+100),WH); t=D/(d[:2]@E_); return float(d[:2]@S_*t),float(o[2]+d[2]*t)
# name, depth of the outline, front [depth low, depth high], thickness at the top, rounding, roughness, outline
W=[('dome',540,(500,552),70,13,.55,[(290,600),(304,440),(322,372),(348,334),(390,328),(428,309),(468,313),(508,342),(534,374),(552,406),(566,470),(576,600)]),
 ('rib',516,(498,520),40,8,.85,[(372,600),(390,462),(418,410),(462,385),(508,412),(526,470),(534,600)]),
 ('butt',536,(506,548),50,9,.8,[(500,640),(520,490),(538,424),(560,412),(588,436),(612,468),(628,502),(650,526),(672,556),(684,640)]),
 ('mid',560,(506,580),60,10,.6,[(190,600),(206,432),(242,386),(296,370),(340,376),(366,410),(376,600)]),
 ('slab',605,(540,636),60,11,.5,[(-4,600),(14,460),(44,414),(90,396),(140,391),(184,397),(220,412),(250,440),(274,495),(288,600)]),
 ('slab2',588,(534,606),50,8,.8,[(92,600),(108,490),(140,443),(190,434),(228,460),(252,512),(260,600)])]
T=[]
for n,D,(f0,f1),b,r,k,q in W:
    L=[[round(v,1) for v in px(x,y,D)] for x,y in q]; z=[p[1] for p in L]; lo,hi=min(z),max(z); T.append(dict(line=L,front=[[round(lo),f0],[round(hi),f1]],back=[[round(lo),f1+b+25],[round(hi),f1+b]],round=r,rough=k))
WARM=[]
def wrm(X,Y,D,rx,rz,k): s,z=px(X,Y,D); WARM.append([round(s,1),round(z,1),rx,rz,k])
wrm(425,470,520,10,10,.8); wrm(415,350,545,22,9,.5); wrm(520,400,540,9,14,.4); wrm(200,460,600,14,12,.5); wrm(60,430,620,18,10,.4)
GX=np.arange(-345,76,15.); GY=np.arange(405,826,15.); R2=rock.land.Relief(36.396866,129.145445,1500)
def args(**k):
    X,Y=np.meshgrid(GX,GY,indexing='ij'); G=R2.raw(X.ravel(),Y.ravel())-rock.zc
    return dict(towers=T,at=[round(float(v),2) for v in AT],turn=TURN,ground=[float(GX[0]),float(GY[0]),15.,len(GX),len(GY),[round(float(v),1) for v in G]],hollows=[],warm=WARM,marks=[['weldtuff',*[round(v,1) for v in(px(430,400,525)[0],522,px(430,400,525)[1])]]],cell=2.1,coarse=4.6,seed=23,**k)
if __name__=='__main__':
    import juwang,prev,cv2,time; t=time.time(); F,N,_=juwang.tuffwall(**args(shrubs=.012,grow=2.2)); g=N.m['b']; V=np.concatenate(g.v); Q=np.array(g.f); print('faces',len(Q),'far',len(F.m['b'].f),'bushes',sum(map(len,N.inst.values())),round(time.time()-t,1),'s','box',V.min(0).round(),V.max(0).round())
    warm=np.zeros(len(V)); warm[Q.ravel()]=np.array(g.uv)[...,0].ravel(); X,Y=np.meshgrid(np.arange(-500,300,15.),np.arange(200,1200,15.),indexing='ij'); gz=R2.raw(X.ravel(),Y.ravel())-rock.zc; n=X.shape; i=np.arange(n[0]*n[1]).reshape(n); q=np.stack([i[:-1,:-1],i[1:,:-1],i[1:,1:],i[:-1,1:]],-1).reshape(-1,4); Q=np.r_[Q,q+len(V)]; V=np.r_[V,np.c_[X.ravel(),Y.ravel(),gz]]; warm=np.r_[warm,np.full(X.size,-9.)]; sun=np.array([-.45,-.75,.5]); S=os.environ['S']+'/jw/'
    out=[]
    for n_,f,b in(('023','w/023.img',(0,160,330,360)),('040','w/040.img',(0,70,240,215)),('012','f/w/012.img',(380,40,1180,500))):
        cam=list(rock.J['cam'].get(n_) or json.load(open(S+'cams.json'))[n_]); import jobs; wh=jobs.WH[n_]
        if n_=='012': cam[4]=4.9; cam[2]=1.6
        im=prev.shade(V,Q,warm,np.array(cam),wh,sun/np.linalg.norm(sun)); a=cv2.imread(S+f); x0,y0,x1,y1=b; out.append(np.hstack([cv2.resize(c[y0:y1,x0:x1],(900,int((y1-y0)*900/(x1-x0))),interpolation=cv2.INTER_CUBIC) for c in(a,im)]))
    cv2.imwrite(S+'v14.jpg',np.vstack(out))
