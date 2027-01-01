import numpy as np
e=np.array([-236,-590,112.]); hd,pt,fov=np.radians(25.5),np.radians(22),73.7; W,H=960,539; fl=W/2/np.tan(np.radians(fov)/2)
F=np.array([np.sin(hd)*np.cos(pt),np.cos(hd)*np.cos(pt),-np.sin(pt)]); R=np.array([np.cos(hd),-np.sin(hd),0]); U=np.cross(R,F)
def at(x,y,z=0.):
    d=F+R*(x-W/2)/fl-U*(y-H/2)/fl; t=(z-e[2])/d[2]; return (e+d*t)[:2].round().tolist()
if __name__=='__main__':
    for n,p in dict(mound_left=(625,290),m2=(650,322),m3=(725,345),m4=(770,395),m5=(850,440),m6=(925,466),wedge_tip=(695,408),wedge_mid=(640,385),wedge_base=(570,367),mid_left=(415,395),mid_left2=(440,362),roofL=(610,285),lb_back=(325,290),lb_left=(262,400)).items(): print(n,at(*p))
    for h in(10,20,30): print('mound top',h,at(700,190,h),'roof apex',h+25,at(700,150,h+25.))
