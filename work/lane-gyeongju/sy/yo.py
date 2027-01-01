"""overlay of the roof's lines on the photograph, to settle its measures: viewing only"""
import sys,os,cv2,numpy as np; sys.path[:0]=['.',os.path.dirname(os.path.abspath(__file__))]
import hanok as H; from px import *; from scipy.optimize import least_squares
F0=1267.; Z=37.2
def tier(W_=13.,D=5.9,col=2.75,pitch=.54,lift=.5,drop=.3,over=1.5,gab=.45):
    h=H.Hall(w=W_,d=D,nx=5,ny=2,roof='pal',col=col,base=0,over=over,paint='plain',along=(W_/5,)*5,across=(D/2,)*2,head='beam',pitch=pitch,lift=lift,drop=drop); t=H.tier(h,0.); t.XG=W_/2+gab; t.up=False; t.lower0=True; return h,t
def lines(h,t,fl=.42,up=.33,ov=.62):
    L={}; 
    for k in range(4):
        cu,co,A,Bc=H.dims(t,k); R=H.rz(t,k)[:3,:3].T; u=np.linspace(-A,A,41); o,z=H.lip(t,A,Bc)(u); L[f'eave{k}']=np.c_[u,-o,z]@R
    A,Bc=H.dims(t,0)[2:]; X=t.XG-.35; xs=np.linspace(-X,X,21); L['ridge']=np.c_[xs,xs*0,H.surf(t,A,Bc,0,0)-.1+(.16+.012*X)*(np.abs(xs)/X)**2.3+.45]
    xx=t.XG-.16; oe=Bc-(A-t.XG)-.25
    for s in(-1,1): o=np.linspace(0,oe,9); L[f'gab{s}']=np.r_[np.c_[np.full(9,s*xx),o[::-1],H.surf(t,A,Bc,xx,o[::-1])+.3],np.c_[np.full(9,s*xx),-o,H.surf(t,A,Bc,xx,o)+.3]]
    hw,hd=h.w/2,h.d/2; B=h.w/5; z=fl+up; L['rail']=np.array([(hw-B,hd+ov,z),(hw+ov,hd+ov,z),(hw+ov,-hd-ov,z),(hw-B,-hd-ov,z)]); L['rail2']=L['rail']+[0,0,.8]
    for i in range(6): L[f'n{i}']=np.array([(-hw+i*B,hd,0.),(-hw+i*B,hd,h.col)])
    for y in(0,-hd): L[f'e{y}']=np.array([(hw,y,0.),(hw,y,h.col)])
    L['m5']=np.array([(hw,hd,z)]*2); L['m0']=np.array([(hw,0,z)]*2); L['m1']=np.array([(hw,-hd,z)]*2)
    L['foot']=np.array([(-hw-.9,hd+.9,0),(hw-B+.3,hd+.9,0)]); return L
K=[('ridge',-1,(1047,510)),('eave2',0,(1030,692)),('eave1',0,(905,598)),('rail',1,(1052,795)),('rail',2,(960,712)),('rail2',2,(958,680)),('m5',0,(1070,762)),('m0',0,(1027,746)),('m1',0,(989,728)),('n4',0,(1183,790)),('n0',0,(1555,768)),('n3',0,(1275,780)),('n1',0,(1470,775)),('gab1',0,(1085,612)),('eave2',10,(1160,697)),('eave2',20,(1300,690))]
def W(p,A): a=np.radians(p[6]); c,s=np.cos(a),np.sin(a); A=np.atleast_2d(A); return np.c_[p[7]+c*A[:,0]-s*A[:,1],p[8]+s*A[:,0]+c*A[:,1],Z+A[:,2]+p[9]]
def solve(L,F0=F0):
    A=np.array([L[n][i] for n,i,_ in K]); q=np.array([b for *_,b in K],float)
    def res(p): r=(proj(cam(p[:6],1900,1267),np.r_[W(p,A),[(-94,-396,36.5)]])-np.r_[q,[(1300,305)]]).ravel()/6.; return np.r_[r,(p[5]-F0)/60.,(p[6:]-[16,158.7,416.3,0])/[6,2.,2.,.5]]
    r=min((least_squares(res,[168,y,49,np.radians(268),.28,F0,16,158.7,416.3,0.],loss='soft_l1') for y in(440,450)),key=lambda r:r.cost); p=r.x; return p,r.cost,proj(cam(p[:6],1900,1267),W(p,A))-q
if __name__=='__main__':
    kw=eval('dict('+(sys.argv[1] if len(sys.argv)>1 else '')+')'); h,t=tier(**kw); L=lines(h,t); p,c,e=solve(L); print('cost',round(c,1),'cam',np.round(p[:3],1),np.degrees(p[3:5]).round(1),round(p[5]),'house',np.round(p[6:],2)); print([(n,i,*np.round(x).astype(int)) for (n,i,_),x in zip(K,e)])
    a=cv2.resize(cv2.imread(os.path.dirname(os.path.abspath(__file__))+'/c/w/space5_1_1.img'),(1900,1268)); C=cam(p[:6],1900,1267)
    for n,P in L.items(): cv2.polylines(a,[np.round(proj(C,W(p,P))).astype(np.int32)],False,(0,0,255) if n[0]!='n' else (0,255,255),1,cv2.LINE_AA)
    cv2.imwrite(os.path.dirname(os.path.abspath(__file__))+'/yo.jpg',cv2.resize(a[440:860,860:1660],None,fx=2.2,fy=2.2),[1,90])
