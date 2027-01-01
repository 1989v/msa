"""positions of photographs 156 and 123 from bearings and heights together; the sea horizon gives the level line"""
import sys,os,json; sys.path[:0]=['.',os.environ['S']+'/hb']; import cam,numpy as np; from scipy.optimize import least_squares
B=cam.load(); C=lambda i:tuple(np.array(B[i][0],float).mean(0)); L=lambda x,y:(x+787.0,y+172.7)
# point, px across, py of its top (None if hidden), height over the sea
E=lambda i,f:(lambda q:tuple(q[f(q)]))(np.array(B[i][0],float))
PH={'156':(823,[(L(-86.4,75.2),988,None,0),(L(0,19.6),1084,None,0),(L(72.3,-81),1207,407,411.6+3.7),(L(-86.4,75.2),988,475,339+3.7),(L(0,19.6),1084,489,333+3.7),(C('992385526'),555,626,121+4),(C('992385527'),718,None,0),(C('627150752'),410,None,0),(C('305381774'),285,None,0)],(-560,-360,30.,1500.,900.)),
'123':(860,[(L(-86.4,75.2),609,None,0),(L(0,19.6),763,None,0),(L(72.3,-81),950,188,415.3),(L(-86.4,75.2),609,268,342.7),(L(0,19.6),763,305,336.7),(C('992385527'),187,None,0),(C('780727744'),805,730,58.4)],(-300,-150,7.,1700.,960.))}
D=json.load(open(os.environ['S']+'/hb/c/cams.json'))
for n,(hy,K,p0) in PH.items():
    def res(p):
        x,y,yaw,f,cx=p; a=np.radians(yaw); F=np.array([np.cos(a),np.sin(a)]); R=np.array([np.sin(a),-np.cos(a)]); r=[]
        for q,u,v,h in K:
            d=np.asarray(q)-[x,y]; w=d@F; r.append(cx+f*(d@R)/w-u); 
            if v: r.append((hy-f*(h-5.)/w-v))
        return np.r_[r,(cx-960)/30]
    best=min((least_squares(res,[p0[0]+a,p0[1]+b,p0[2]+c,p0[3],p0[4]],x_scale=[30,30,3,200,30],loss='soft_l1',f_scale=6) for a in(-120,0,120) for b in(-80,0,80) for c in(-6,0,6)),key=lambda r:r.cost); print(n,best.x.round(1),round(best.cost,1),res(best.x).round(1).tolist()); x=best.x; D[n]=[x[0],x[1],5.,x[2],x[3],x[4],float(hy),600]
json.dump(D,open(os.environ['S']+'/hb/c/cams.json','w'))
