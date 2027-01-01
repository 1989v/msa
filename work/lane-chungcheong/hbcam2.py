"""앞의 풀이에 눈높이 조건을 더한다: 카메라 높이, 지평선 화소, 위성에서 잰 고리 반지름. 잘린 사진은 중심점도 푼다"""
import sys,os; sys.argv=['x']; S=os.environ['S']; src=open(S+'/hbcam.py').read().split("if __name__")[0]; exec(src)
HP={'c1':(1.,3.),'a1':(3.,1.5),'b1':(3.,1.5)}; CY={'c1':3.,'a1':45.,'b1':6.}; HOR={'b1':(488,5),'a1':(537,6)}; CY0={k:P[k][3] for k in K}
def proj(k,c,X):
    f,D,h,pi,ro,x0=c; cx=P[k][2]; cy=CC[k]; X=np.asarray(X,float); x,y,z=X[...,0]-x0,X[...,1]+D,X[...,2]-h
    zc=y*np.cos(pi)+z*np.sin(pi); yc=-(z*np.cos(pi)-y*np.sin(pi)); u,v=f*x/zc,f*yc/zc; return np.stack([cx+u*np.cos(ro)-v*np.sin(ro),cy+u*np.sin(ro)+v*np.cos(ro)],-1)
CC={}; N0=2*n+6*len(K)
def R2(p,full=False,W=(1,1)):
    for i,k in enumerate(K): CC[k]=p[N0+i]
    a=res(p[:N0],full); o,nm=a if full else (a,None); z,r,c=unpack(p[:N0]); e=[]
    for i,k in enumerate(K): e+=[(c[k][2]-HP[k][0])/HP[k][1],(CC[k]-CY0[k])/CY[k]]
    for k,(y,s) in HOR.items(): e.append((CC[k]+c[k][0]*np.tan(c[k][3])-y)/s)
    e+=[(r['ring']-15.75)/.35,(r['foot']-9.8)/.4]; return (np.r_[o,e],nm,e) if full else np.r_[o,e]
RING=0
z0=dict(tip=93,bA=84,bB=75,bC=67,bD=58,bE=50,ring=42.6,gtop=37,s1=29,s2=19.5,s3=10,foot=0,win=57); r0=dict(tip=0,bA=1.5,bB=2.4,bC=3.3,bD=4.2,bE=5.2,ring=15.6,gtop=7.2,s1=8,s2=9,s3=9.6,foot=10,win=4)
cam={'c1':[9516,771,1,.0,0,70],'a1':[600,80,3,.3,0,0],'b1':[500,90,3,.33,0,0]}; p0=[z0[f] for f in F]+[r0[f] for f in F]+sum((cam[k] for k in K),[])+[CY0[k] for k in K]
xs=[10]*n+[3]*n+[500,50,3,.1,.01,5]+[100,10,2,.1,.01,2]*2+[5,30,5]
s=least_squares(R2,p0,x_scale=xs,loss='soft_l1',max_nfev=40000); z,r,c=unpack(s.x[:N0]); o,names,e=R2(s.x,True); print('cost',round(s.cost,1),'cy',s.x[N0:].round(1)); print(' z',{k:round(float(v),1) for k,v in z.items()}); print(' r',{k:round(float(abs(v)),2) for k,v in r.items()})
for k in K: print(' ',k,dict(zip(('f','D','h','pitch','roll','x0'),[round(float(q),3) for q in c[k]])))
print(np.round(e,2)); [print('  ',*x) for x in names]
def zray(k,y,r,X=0.):
    """축에서 r 떨어진 앞면 점의 높이"""
    from scipy.optimize import brentq
    return brentq(lambda q:proj(k,c[k],(X,-r,q))[1]-y,-20,100)
def solvez(k,y,rf):
    q=20.
    for _ in range(40): q=zray(k,y,rf(q))
    return q
body=lambda q:10.19-.0787*q; cone=lambda q:.108*(93-q)
print('front slab a1'); [print('  ',y,round(solvez('a1',y,body),2)) for y in(262,290,318,352,385,423,463,508,517,555)]
print('front slab b1'); [print('  ',y,round(solvez('b1',y,body),2)) for y in(306,325,348,371,396,424,452,480,487,510)]
print('cone a1'); [print('  ',y,round(solvez('a1',y,cone),2)) for y in(47,76,147,156,160)]
print('cone b1'); [print('  ',y,round(solvez('b1',y,cone),2)) for y in(131,156,213,222,234)]
print('ring a1/b1: z at r'); 
for k,ys in(('a1',(168,188,200,207,219,226)),('b1',(241,257,266,270,276,284))):
    for y in ys: print('  ',k,y,{r_:round(zray(k,y,r_),1) for r_ in(9.5,11,12.5,14,15,16)})
ppm=lambda k,z_,r_:(proj(k,c[k],(1.,-r_,z_))-proj(k,c[k],(0.,-r_,z_)))[0]
print('px/m a1',{q:round(float(ppm('a1',q,body(q))),2) for q in(0,8,16,25,34)})
from scipy.optimize import brentq
def hz(k,yim,x,y_): return round(float(brentq(lambda q:proj(k,c[k],(x,y_,q))[1]-yim,-10,120)),1),round(float(proj(k,c[k],(x,y_,brentq(lambda q:proj(k,c[k],(x,y_,q))[1]-yim,-10,120)))[0]),0)
print('BLD')
# 서쪽 건물: p3 의 점을 원래 사진 화소로 (x=px/3.4, y=360+py/3.4). 탑 기준 좌표
for n,px,py,x,yy in(('N ridge S end',457,85,-81.5,21),('N ridge N end',1255,320,-81.5,88),('gap roof top',330,215,-81.5,12),('E vault crown',800,205,-73,24),('window band top',770,385,-57,24),('hull bottom',690,520,-60,24)): print(n,(round(px/3.4),round(360+py/3.4)),hz('a1',360+py/3.4,x,yy))
for n,px,py,x,yy in(('N roof tip',38,372,35,57),('sail tip',605,72,43,10),('S roof W tip',1025,308,54,-2),('N wall NW top',360,545,45,50),('N wall SW top',765,455,52,18),('canopy',1130,655,56,2),('N wall foot',860,780,52,16)): print(n,(round(780+px/3.4),round(300+py/3.4)),hz('a1',300+py/3.4,x,yy))
print('BLD2'); lean=lambda px,py,h_:(px/2.661-260+.316*h_-76.7,260-py/2.679-.356*h_-4.2)
for n,ix,iy,sx,sy,h0 in(('W ridge S end N hall',134,385,680,615,26),('W ridge N end',369,454,680,440,25),('N roof tip',791,409,990,533,18),('N roof SE',1005,413,1088,650,18),('sail tip',958,321,1013,660,30),('S roof NW',1081,391,1036,706,18)):
    h_=h0
    for _ in range(8): x,yy=lean(sx,sy,h_); h_,xi=hz('a1',iy,x,yy)
    print(n,'at',round(x,1),round(yy,1),'h',h_,'img x',ix,xi)
