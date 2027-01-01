import sys,os; sys.path.insert(0,os.environ['S']+'/hb'); from cam import *; from PIL import Image,ImageDraw
B=load(); C=lambda i:tuple(B[i][0].mean(0)); L=lambda x,y:(x+787.0,y+172.7)
PH={'123':(1222,[(L(-86.4,75.2),609),(L(0,19.6),763),(L(72.3,-81),950),(C('992385527'),187),(C('780727744'),805)],(-300,-200),(20,1500)),
'156':(1440,[(L(-86.4,75.2),988),(L(0,19.6),1084),(L(72.3,-81),1207),(C('992385526'),555),(C('992385527'),718),(C('627150752'),410),(C('305381774'),285)],(-480,-260),(25,1400)),
'116':(1280,[(L(-86.4,75.2),692),(L(0,19.6),763),(L(72.3,-81),847),(C('992385526'),322),(C('992385527'),457),(C('627150752'),150),(C('305381774'),40)],(-560,-400),(25,1400)),
'145':(1279,[((-1297,-243),978),((-1357,-337),810),((-1401,-209),1120),((-540,-292),262),(C('780727749'),1473),(C('780727747'),1273)],(100,0),(190,1500))}
def az(p,q): x,y,yaw,f,cx=p; d=np.asarray(q,float)-[x,y]; a=np.radians(yaw); F=np.array([np.cos(a),np.sin(a)]); R=np.array([np.sin(a),-np.cos(a)]); return cx+f*(d@R)/(d@F),d@F
for n in sys.argv[1:] or PH:
    H,K,(x0,y0),(yaw0,f0)=PH[n]; best=None
    for dx in(-150,0,150):
        for dy in(-100,0,60):
            for dw in(-8,0,8):
                r=least_squares(lambda p:[*(az(p,q)[0]-u for q,u in K),(p[4]-960)/25],[x0+dx,y0+dy,yaw0+dw,f0,960],x_scale=[30,30,3,200,30],loss='soft_l1',f_scale=6)
                if best is None or r.cost<best.cost: best=r
    p=best.x; print(n,p.round(1),round(best.cost,1),[round(float(az(p,q)[0]-u),1) for q,u in K]); np.save(os.environ['S']+f'/hb/c/az{n}.npy',p)
    im=Image.open(os.environ['S']+f'/hb/o/L{n}.jpg').convert('RGB'); d=ImageDraw.Draw(im); rows=[]
    for i,(q,h) in B.items():
        if h<20: continue
        u,w=zip(*[az(p,v) for v in q]); 
        if min(w)<20 or max(u)<0 or min(u)>1920: continue
        rows.append((min(w),i,min(u),max(u),h))
    zc=4.; hy=None
    rows.sort(); 
    occ=np.full(1920,0.)
    for w,i,a,b,h in rows:
        s=slice(max(0,int(a)),min(1920,int(b)+1)); t=(h+3-5)/w
        if (occ[s]<t).mean()>.25 and b-a>12: print(f'  {i} dist {w:.0f} px {a:.0f}-{b:.0f} top {t*p[3]:.0f}px h {h:.0f} c {np.round(C(i)).tolist()}')
        occ[s]=np.maximum(occ[s],t)
