import sys,os; sys.path.insert(0,os.environ['S']+'/gw'); from ray import *
r1=lambda P:np.round(P,1).tolist(); D=lambda y:-11.7-2.0*(abs(y)-51)/101
print('junction',float(h.at(-2,-31.6)),'road E',[round(float(h.at(x,y)),1) for x,y in((16,-29),(37,-31),(64,-41),(68,-68),(69,-88))],'road W',[round(float(h.at(x,y)),1) for x,y in((-23,-33),(-44,-33.6),(-69,-34.4),(-98,-15.6))])
print('E deck',[r1(level('088',q,-13.2)) for q in((225,1112),(117,1105),(160,942),(215,938))])
for ph,b,t,w in(('088',(262,668),(255,588),(222,302)),('092',(422,612),(419,545),(388,455)),('086',(276,746),(274,699),(252,299))):
    c=level(ph,b,-10.6); o,d=ray(ph,t); n=np.r_[(c-o)[:2]/np.linalg.norm((c-o)[:2])]; T_=wall(ph,t,c[:2],n); wd=np.linalg.norm(level(ph,(w[0],b[1]),-10.6)-level(ph,(w[1],b[1]),-10.6)); print('cairn',ph,r1(c),'top',r1(T_),'width',round(wd,1),'dem',float(h.at(*c[:2])))
print('tables E',[r1(level('088',q,-11.9)) for q in((440,725),(447,705),(455,690),(470,675),(485,658))]); print('tables W',[r1(level('088',q,-11.9)) for q in((520,710),(533,690),(540,680),(548,665))])
print('boards',[r1(level('088',q,-12.6)) for q in((645,868),(693,872),(570,840),(357,785))])
from fitlib import back
import cv2
# draw the map lines and a 10 m net of heights over the photographs
s=json.load(open('../../public/dioramas/tours/tour-2723688.json'))
for ph,f in(('088','p/088'),('086','p/086')):
    im=cv2.imread(S_+f+'.img')
    for p in s['paths']:
        q=np.array(p['line'],float).reshape(-1,2)*[1,-1]; n=np.r_[0,np.cumsum(np.linalg.norm(np.diff(q,axis=0),axis=1))]; t=np.arange(0,n[-1],1.); q=np.c_[np.interp(t,n,q[:,0]),np.interp(t,n,q[:,1])]; I_,Dp=back(ph,np.c_[q,h.at(q[:,0],q[:,1])],k=1.)
        for a,b,d0 in zip(I_[:-1],I_[1:],Dp): d0>4 and np.abs(a).max()<5000 and np.abs(b).max()<5000 and cv2.line(im,tuple(int(v) for v in a),tuple(int(v) for v in b),(0,0,255),2)
    for x in range(-200,201,20):
        for y in range(-400,60,20):
            I_,Dp=back(ph,np.array([[x,y,float(h.at(x,y))]]),k=1.); a=I_[0]
            if Dp[0]>4 and 0<a[0]<1200 and 0<a[1]<1598: cv2.circle(im,(int(a[0]),int(a[1])),2,(255,0,0),-1); (x%40==0 and y%40==0) and cv2.putText(im,f'{x},{y}',(int(a[0])+2,int(a[1])),0,.36,(255,0,0),1)
    cv2.imwrite(S_+'o'+ph+'.jpg',im)
cv2.imwrite(S_+'o.jpg',np.hstack([cv2.imread(S_+'o088.jpg'),cv2.imread(S_+'o086.jpg')]),[1,88])
