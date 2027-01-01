import sys; sys.path[:0]=['.']
import land,numpy as np,cv2,os
hz=land.Relief(36.0954,128.6872,600.,hill=True); G=lambda x,y:float(hz.at(float(x),float(y)))
for n,x,y in(('soyo far',5,-360),('soyo mid',11,-335),('soyo entry',19,-306),('soyo arm end',-10,-335),('forecourt',25,-280),('library',14,-283),('sodae',-94,-396),('hyeonam head',-5,-58),('hyeonam back',18,-38),('geumo',33,0),('wasa s',-126,6),('wasa n',-90,47),('pond lo',-132,0),('pond up',-80,55),('wall',160,-1),('pond',157,25),('sadam',214,273),('sadam pond',235,265),('josa',260,287),('cheomdan',-14,430),('naesim',43,416),('yuwon',157,413),('jeonghyang',252,374),('gaga',90,502),('namm',100,528),('myeong',209,508),('palgong',223,147),('gate',-380,-520),('park',-345,-460),('wood',260,200)): print(n,(x,y),round(G(x,y),1))
a=np.linspace(-600,600,301); X,Y=np.meshgrid(a,a); Z=hz.at(X.ravel(),Y.ravel()).reshape(X.shape); im=np.full((1200,1200,3),255,np.uint8); Z2=cv2.resize(Z.astype(np.float32),(1200,1200))[::-1]
for lv in range(-120,160,5):
    m=(Z2>lv).astype(np.uint8); c,_=cv2.findContours(m,cv2.RETR_LIST,cv2.CHAIN_APPROX_NONE); cv2.drawContours(im,c,-1,(60,60,220) if lv%25==0 else (150,150,150),1)
    for q in c[:3]:
        if lv%25==0 and len(q)>60: p=q[len(q)//2][0]; cv2.putText(im,str(lv),tuple(int(v) for v in p),0,.5,(200,0,0),1)
cv2.imwrite(os.environ['S']+'/sy/dem.png',im); print(Z.min(),Z.max())
