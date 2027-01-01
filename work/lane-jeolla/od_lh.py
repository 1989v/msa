"""fits the eight-sided lighthouse to one photo: camera, turn of the octagon, radii and heights"""
import numpy as np; from scipy.optimize import least_squares
up=lambda x,y:(300+x/2,180+y/2); lo=lambda x,y:(x/1.25,850+y/1.25)
# (name of ring, vertex number, px, py)
O=[('lip',0,*up(405,655)),('lip',1,*up(765,700)),('lip',2,*up(932,858)),('lip',-1,*up(88,765)),
('lipb',0,*up(405,712)),('lipb',1,*up(762,755)),
('roof',0,*up(410,455)),('roof',1,*up(755,500)),('roof',2,*up(889,660)),('roof',-1,*up(120,565)),
('sill',0,*up(413,625)),('sill',1,*up(748,665)),('sill',-1,*up(135,720)),('head',0,*up(413,490)),('head',1,*up(748,530)),
('top',0,*up(452,868)),('top',1,*up(600,886)),
('band',0,*lo(657,428)),('band',1,*lo(790,430)),('band',2,*lo(865,441)),('band',-1,*lo(527,433)),
('base',0,*lo(655,677)),('base',1,*lo(857,676)),('base',2,*lo(932,664)),
('mid',0,*lo(657,0)),('mid',1,*lo(769,0)),('mid',2,*lo(829,0))]
AX=[('gal',558.5,None),]
R=['lip','lipb','roof','sill','head','top','band','base','mid']
def cam(p): return p[0],p[1],p[2],p[3]  # f, pitch, yaw, dist
def proj(p,X,h=1.6):
    f,pi,ya,d=cam(p); x=X-np.array([0,-d,h]); c,s=np.cos(ya),np.sin(ya); x=np.c_[x[:,0]*c-x[:,1]*s,x[:,0]*s+x[:,1]*c,x[:,2]]; c,s=np.cos(pi),np.sin(pi); y=x[:,1]*c+x[:,2]*s; z=-x[:,1]*s+x[:,2]*c; return np.c_[480+f*x[:,0]/y,853-f*z/y]
def pts(p):
    ph=p[4]; r=dict(zip(R,p[5:14])); z=dict(zip(R,p[14:23])); return np.array([[r[n]*np.sin(ph+k*np.pi/4),-r[n]*np.cos(ph+k*np.pi/4),z[n]] for n,k,*_ in O])
UV=np.array([o[2:] for o in O])
def res(p): return np.r_[((proj(p,pts(p))-UV)/3).ravel(),(p[0]-1379)/60,(p[21]-.30)/.05,(p[11]-p[9]*1.02)*0]
p0=np.r_[1379,.33,.05,28,-.35,6.2,6.1,5.5,5.4,5.5,3.3,4.3,5.3,3.7,16.5,15.8,19.5,17.2,19,15.3,3.7,.3,8.]
s=least_squares(res,p0,loss='soft_l1'); p=s.x; print('rms px',np.sqrt(np.mean((proj(p,pts(p))-UV)**2)).round(2)); print('f pitch yaw d turn',p[0].round(),np.degrees(p[1]).round(1),np.degrees(p[2]).round(1),p[3].round(2),np.degrees(p[4]).round(1))
for n,r,z in zip(R,p[5:14],p[14:23]): print(n,'R',r.round(2),'z',z.round(2))
def height(px,py,depth=0.):   # height of a point on the axis plane at a pixel
    from scipy.optimize import brentq; return brentq(lambda z:proj(p,np.array([[0,-depth,z]]))[0,1]-py,0,60)
for n,x,y,dep in(('drum base',*up(470,455),0),('gallery floor',*up(470,330),2.9),('rail top',*up(470,268),2.9),('glass top',*up(470,212),2.2),('dome top',*up(465,178),0),('ball',*up(463,150),0),('finial',*up(467,45),0)): print(n,round(height(x,y,dep),2))
k=p[0]/(p[3]); print('px per m at the axis, level',k.round(1)); q=lambda a,b,z:None
import sys; np.save(sys.argv[1],p) if len(sys.argv)>1 else None
