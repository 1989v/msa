from m14 import *
TT=lambda u,v:np.array((2580+u/4,2120+v/4)); TD=lambda u,v:np.array((1730+u/6,1310+v/6))
d=np.array((-.305,.952)); d/=np.hypot(*d); e=np.array((d[1],-d[0])); M0=np.array((123.45,-148.2)); at=lambda s,v,z:(*(M0+d*s+e*v),z)
def fitz(n,F_,uv,s,v):      # height on the vertical through (s,v) that lands nearest to the picture point, and how far off sideways
    z=np.linspace(0,30,3001); q=proj(CAM[n],np.array([at(s,v,a) for a in z]),WH[n]); k=np.hypot(*(q-F_(*uv)).T); i=int(k.argmin()); return round(float(z[i]),2),round(float(k[i]),1)
def fits(n,F_,uv,v,z):      # place along the axis for a line at (v,z)
    s=np.linspace(-60,60,6001); q=proj(CAM[n],np.array([at(a,v,z) for a in s]),WH[n]); k=np.hypot(*(q-F_(*uv)).T); i=int(k.argmin()); return round(float(s[i]),2),round(float(k[i]),1)
if __name__=='__main__':
    print('SE top',fitz('t1',TT,(110,460),0,6.65),'post foot',fitz('t1',TT,(140,578),.6,5.6),'beam under',fitz('t1',TT,(190,650),1.5,5.6),'far eave',fitz('t1',TT,(320,75),0,-6.65))
    print('wall end near',fits('t1',TT,(1783,975),6.65,18.4),'far',fits('t1',TT,(1930,550),-6.65,18.4)); print('hoops',[fits('t1',TT,(x,y),4.76,18.35) for x,y in((145,410),(445,515),(760,610),(1075,705),(1395,800),(1710,905))])
    print('posts foot z',[fitz('t1',TT,(x,y),s,5.6) for (x,y),s in(((455,712),8.9),((765,810),17.1),((1078,895),25.2),((1390,995),33.3),((1708,1088),41.5))])
    print('apex front',fitz('d3',TD,(680,735),0,0),fitz('d1',D1,(504,289),0,0)); print('foot arch',fitz('d3',TD,(1075,1180),0,5.35),fitz('d3',TD,(285,1060),0,-5.35)); print('blue panel',fitz('d3',TD,(665,1065),.3,0),fitz('d3',TD,(665,1205),.3,0)); print('deck at mouth',fitz('d3',TD,(430,1330),4,-3.),fitz('d3',TD,(430,1330),0,-3.)); print('apex back',fitz('d3',TD,(650,200),43,0),fitz('d3',TD,(650,250),43,0))
    # upper walk: near and far parapet tops read from the aerial view
    for z in(9.5,10.5,11.5): print(z,[lv('t1',TT(*q),z)[:2].round(1).tolist() for q in((0,215),(100,245),(0,545),(130,590))])
