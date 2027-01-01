import sys,os; sys.path.insert(0,os.environ['S']+'/hb'); from cam import *; from PIL import Image,ImageDraw
W,H=1920,904; B=load(); 
def pj(p,P): x,y,z,yaw,f,cx,hy=p; d=np.atleast_2d(np.asarray(P,float))-[x,y,z]; a=np.radians(yaw); F=np.array([np.cos(a),np.sin(a),0]); R=np.array([np.sin(a),-np.cos(a),0]); w=d@F; return np.c_[cx+f*(d@R)/w,hy-f*d[:,2]/w],w
G5=lambda i:ground(B[i][0].mean(0)); q744={'a':(600.5,87.9),'b':(625.6,87.0)}; q743={'a':(518.5,91.2),'b':(544.1,90.7)}
def pts(v):
    h1,h2,hw=v; P=[(-1297,-243,303),(-1357,-337,271),(-1401,-209,287),(-540,-388,hw),(-540,-292,hw),(*q744['a'],h1),(*q744['b'],h1),(*q744['a'],h2),(*q744['b'],h2),(*q743['a'],h1),(*q743['b'],h1),(*q743['b'],h2),(661,93.7,6.2),(625.6,87.0,3.8),(-700,-470,0)]
    Q=[(814,271),(760,298),(855,290),(582,470),(688,470),(1582,475),(1629,476),(1582,740),(1629,765),(1456,466),(1484,465),(1484,677),(1807,880),(1640,836),(560,511)]; return np.array(P,float),np.array(Q,float)
def res(p):
    P,Q=pts(p[7:]); e=(pj(p[:7],P)[0]-Q); e[-1,0]=0; return np.r_[e.ravel(),(p[5]-960)/40,(p[6]-452)/30]
best=None
for z0 in(50,70,100):
    r=least_squares(res,[875,-18,z0,183,1520,880,455,64,16,42],x_scale=[30,30,20,3,200,50,20,10,10,10],loss='soft_l1',f_scale=5)
    if best is None or r.cost<best.cost: best=r
P,Q=pts(best.x[7:]); print(best.x.round(1),round(best.cost,1),(pj(best.x[:7],P)[0]-Q).round(1).tolist()); np.save(os.environ['S']+'/hb/c/s86.npy',best.x[:7])
im=Image.open(os.environ['S']+'/hb/o/L86.jpg').convert('RGB'); d=ImageDraw.Draw(im)
def line(P,c,w=2):
    pp,ww=pj(best.x[:7],P)
    for a,b,u,v in zip(pp[:-1],pp[1:],ww[:-1],ww[1:]):
        if u>15 and v>15: d.line([tuple(a),tuple(b)],fill=c,width=w)
for i,(q,h) in B.items():
    c=q.mean(0); g=ground(c)
    if h<30: continue
    pp,ww=pj(best.x[:7],np.c_[q,np.full(len(q),g+h)])
    if (ww>20).all() and (pp[:,0]>-50).all() and (pp[:,0]<W+50).all(): line(np.c_[q,np.full(len(q),g+h)],(255,0,0) if h>90 else (255,220,0)); m=pp.mean(0); d.text((m[0]-14,m[1]-12),i[-5:],fill=(255,255,255))
SS=json.load(open('../../public/dioramas/tours/tour-126081.json'))
for a in SS['areas']:
    if a['kind']=='beach': q=np.array(a['ring']).reshape(-1,2)*[1,-1]; line(np.c_[q,np.full(len(q),1.5)],(255,0,255))
im.save(os.environ['S']+'/hb/c/s86.jpg')
