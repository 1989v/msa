import os; os.environ['CAMS']='~/.cache/msa-diorama/lane-gyeongju/lo/cams2.json'
from m7 import *
def stad(c,th,a,r,n=24,e=1.):
    t=np.linspace(-np.pi/2,np.pi/2,n); P=np.r_[np.c_[a+np.cos(t)*r*e,np.sin(t)*r],np.c_[-a-np.cos(t)*r*e,-np.sin(t)*r]]; u=np.array([np.cos(th),np.sin(th)]); v=np.array([-u[1],u[0]]); return np.array(c)+P[:,:1]*u+P[:,1:]*v
def ed(P,p): d=np.linalg.norm(np.roll(P,-1,0)-P,axis=1); A=P; B=np.roll(P,-1,0); t=np.clip(((p-A)*(B-A)).sum(1)/np.maximum(d**2,1e-9),0,1); return np.linalg.norm(A+(B-A)*t[:,None]-p,axis=1).min()
def res(x):
    c,th,a,r,z,e=x[:2],x[2],x[3],x[4],x[5],x[6]; P=stad(c,th,a,r,e=e); o=[ed(P,lv('t1',T(*q),z)[:2]) for q in ring.values()]; q=np.array([P3((*p,z)) for p in P]); o+=[(q[:,0].max()-418)/10,(q[:,0].min()-128)/10,(q[np.argmax(q[:,0]),1]-112)/10,(q[:,1].max()-155)/10]; return o
if __name__=='__main__':
    b=None
    for r in(8,11,14):
        s=least_squares(res,[170,9,np.radians(108),25,r,131,1.],x_scale=[3,3,.05,3,2,3,.2],bounds=([150,-10,1.5,10,4,110,.4],[190,30,2.3,40,20,145,1.6])); b=s if b is None or s.cost<b.cost else b
    print(b.cost.round(3),b.x.round(3),np.degrees(b.x[2]).round(1)); print(np.round(b.fun,2)); Hx=b.x
    c,th=Hx[:2],Hx[2]; u=np.array([np.cos(th),np.sin(th)]); v=np.array([-u[1],u[0]]); S_=c-u*(Hx[3]+Hx[4]*Hx[6]); print('south end',S_)
    for nm,q in dict(wtop=(343,165),wbot=(333,1185),crown=(330,50),win1=(205,290),win2=(205,352),winlo=(195,990)).items(): print(nm,up('d3',H(*q),S_,S_+v))
    e=c-v*Hx[4]      # east face
    for nm,q in dict(dark0T=(945,355),dark0B=(945,405),dark1R=(1540,535),slot=(945,420),slot2=(945,440),w1=(940,455),w2=(940,488),w3=(938,512),last=(900,990),lastR=(1405,1165),colL=(932,600),colR=(1490,690),colLb=(898,960)).items(): print(nm,up('t1',T(*q),e,e+u),((up('t1',T(*q),e,e+u)[:2]-c)@u).round(1))
