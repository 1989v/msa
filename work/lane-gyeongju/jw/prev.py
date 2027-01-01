"""quick shaded drawing of the rock alone, from the solved cameras: prev.py out.jpg cell view..."""
import sys,os,numpy as np,cv2; sys.path[:0]=[os.environ['S']+'/jw',os.getcwd()]; import rock,juwang; from solve import axes,proj
import pickle,time
def shade(V,Q,warm,p,wh,sun,k=1.):
    F,R,U=axes(*p[3:6]); d=V-p[:3]; z=d@F; u=wh[0]/2+p[6]*(d@R)/z; v=wh[1]/2-p[6]*(d@U)/z; n=np.cross(V[Q[:,2]]-V[Q[:,0]],V[Q[:,3]]-V[Q[:,1]]); n/=np.linalg.norm(n,axis=1)[:,None]+1e-9; c=V[Q].mean(1); see=((p[:3]-c)*n).sum(1)>0; l=.35+.25*n[:,2]+.55*np.clip(n@sun,0,1); im=np.full((wh[1],wh[0],3),235,np.uint8); i=np.nonzero(see&(z[Q].min(1)>5))[0]; i=i[np.argsort(-z[Q[i]].mean(1))]; w=warm[Q].mean(1)
    base=np.stack([118-16*w,122+2*w,128+34*w],1); base[w<-2]=(60,92,70)
    pts=np.stack([u,v],1)[Q[i]]; pts=np.round(pts*16).astype(np.int32)
    for q,j in zip(pts,i): cv2.fillConvexPoly(im,q,tuple(float(x) for x in np.clip(base[j]*l[j]*1.25,0,255)),cv2.LINE_8,4)
    return im
if __name__=='__main__':
    out,cell,*views=sys.argv[1:]; t=time.time(); F,N,_=juwang.tuffwall(**rock.args(),cell=float(cell)); g=N.m['b']; print('faces',len(g.f),'far',len(F.m['b'].f),'bushes',sum(len(x) for x in N.inst.values()),round(time.time()-t,1),'s')
    V=np.concatenate(g.v); Q=np.array(g.f); warm=np.zeros(len(V)); warm[Q.ravel()]=np.array(g.uv)[...,0].ravel(); pickle.dump((V,Q,warm),open(os.environ['S']+'/jw/mesh.pkl','wb')); sun=np.array([-.45,-.75,.5]); sun/=np.linalg.norm(sun); J=rock.J; ims=[]
    X,Y,Z,G,m=rock.ground(); n=len(rock.ax); i=np.arange(n*n).reshape(n,n); gq=np.stack([i[:-1,:-1],i[1:,:-1],i[1:,1:],i[:-1,1:]],-1).reshape(-1,4); gv=np.c_[X.ravel(),Y.ravel(),G.ravel()+float(os.environ.get('WOOD','7'))]; gq=gq[gv[gq].max(1)[:,0]>120]; gq=gq[gv[gq].max(1)[:,1]>60]; gv[:,2]-=np.where(G.ravel()>Z.ravel()+9,7,0); Q=np.r_[Q,gq+len(V)]; V=np.r_[V,gv]; warm=np.r_[warm,np.full(len(gv),-3.)]
    for v in views:
        if v in J['cam']: p=np.array(J['cam'][v]); wh=J['wh'][v]
        else: x=[float(a) for a in v.split(',')]; c=np.array(x[:3]); d=np.array(x[3:6])-c; p=np.array([*c,np.degrees(np.arctan2(d[1],d[0])),np.degrees(np.arctan2(d[2],np.hypot(*d[:2]))),0,x[6]]); wh=[1280,843]
        ims.append(shade(V,Q,warm,p,wh,sun))
    for i,im in enumerate(ims): cv2.imwrite(out.replace('.jpg',f'{i}.jpg'),im)
