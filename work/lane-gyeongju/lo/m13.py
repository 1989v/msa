from m12 import *
import sys
A,B=np.array((117.,-154.5)),np.array((110.3,-102.4)); dr=(B-A)/np.hypot(*(B-A)); n=np.array([-dr[1],dr[0]]); L=np.hypot(*(B-A))
def arch(x,hw,zs,ri,legs=None):
    r=(hw*hw+ri*ri)/(2*ri); t=np.linspace(-np.arcsin(min(hw/r,1)),np.arcsin(min(hw/r,1)),25); P=[(*(A+dr*x+n*np.sin(a)*r),zs+ri-r+np.cos(a)*r) for a in t]
    if legs is not None: P=[(*(A+dr*x+n*(-hw)),legs)]+P+[(*(A+dr*x+n*hw),legs)]
    return P
ln=[(arch(0,6.1,18.9,3.7,10.35),(0,0,255)),(arch(L,6.1,18.9,3.7,10.35),(0,160,255))]+[([(*(A+n*k*6.1),z),(*(B+n*k*6.1),z)],(255,0,255)) for k in(-1,1) for z in(18.9,10.35)]+[([(*A,22.6),(*B,22.6)],(0,255,255))]
def box(nm,pts,pad):
    q=proj(CAM[nm],np.array(pts,float),WH[nm]); return [int(v) for v in(max(0,q[:,0].min()-pad),max(0,q[:,1].min()-pad),q[:,0].max()+pad,q[:,1].max()+pad)]
if __name__=='__main__':
    K=[(*(p+n*k*7),z) for p in(A,B) for k in(-1,1) for z in(8,24)]
    for nm,pad,s in(('t1',120,1.6),('d1',250,1.),('d3',150,2.)):
        b=box(nm,K if nm!='d1' else K[:4],pad); b=[b[0],b[1],min(b[2],WH[nm][0]),min(b[3],WH[nm][1])]; ov(nm,f'o/{nm}.jpg',ln,b,s,f'w7/o_{nm}.jpg'); ov(nm,f'o/{nm}.jpg',[],b,s,f'w7/r_{nm}.jpg'); print(nm,b)
