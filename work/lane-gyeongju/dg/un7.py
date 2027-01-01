import sys,os,json,numpy as np; sys.path[:0]=['.','~/.cache/msa-diorama/lane-gyeongju/dg']
from cam7 import r,gz
c=[-94.042, 224.262, 56.225, -0.014, 0.897, -0.04, -0.021]
def at(u,v,h=None,up=0.):
    x,y,z,yaw,k,cv,sl=c; k*=1000; a=(u-960)/k; t=(v-cv*1000-sl*1000*a)/k; d=np.array([np.cos(yaw-a),np.sin(yaw-a)])
    for D in np.arange(8,420,.5):
        p=np.array([x,y])+d*D; Zr=z-t*D
        if Zr<=(gz(*p)+up if h is None else h): return round(float(p[0]),1),round(float(p[1]),1),round(float(Zr),1)
    return None
if __name__=='__main__':
    F=dict(pool=[(806,520),(1080,520),(943,464),(943,590)],turtle_head=[(945,450)],turtle=[(890,540),(1000,540)],fount=[(1150,520),(1390,520),(1270,467),(1270,578)],fount_in=[(1225,520),(1318,520)],star=[(1505,560),(1870,560),(1690,482),(1690,640)],tower=[(440,527),(493,527),(468,390)],bridge=[(235,585),(300,600),(495,520),(440,470)],arch=[(235,580),(495,525)],pergola=[(740,410),(690,470),(640,540),(560,610),(470,640)],perg_w=[(700,440),(770,440),(610,500),(690,520)],forecourt=[(908,420),(988,420),(855,345),(1125,345)],flat=[(520,395),(1060,425)],stairs=[(515,515),(660,425)],shelter=[(1160,430),(1278,418)],canopy=[(1160,455),(1280,440)],plinth_road=[(420,400),(750,425),(1110,430)],museum=[(0,560),(110,640)],curvedpergola=[(1545,470),(1690,440),(1820,470)],bear=[(1880,520)])
    for k,v in F.items(): print(k,[at(*p) for p in v])
    S=dict(N=[(560,290),(640,278),(690,262),(610,240),(660,225),(690,205)],S_=[(1030,190),(1030,230),(1030,245),(1030,275)],E=[(905,185)],far=[(378,190),(440,190),(545,185)])
    for k,v in S.items(): print(k,[at(*p,up=5) for p in v])
F0=np.array([35.35,245.3]); fa=np.radians(174.5); fr=np.array([np.cos(fa),np.sin(fa)]); lt=np.array([-fr[1],fr[0]])  # west face middle; lt = left normal = south
def onface(u,v,b=0.):
    """height and place along the west face (moved back by b) of a pixel; s: metres to the right as seen from the west (south)"""
    x,y,z,yaw,k,cv,sl=c; k*=1000; a=(u-960)/k; t=(v-cv*1000-sl*1000*a)/k; d=np.array([np.cos(yaw-a),np.sin(yaw-a)]); n=fr; q=F0-fr*b; D=((q-[x,y])@n)/(d@n); p=np.array([x,y])+d*D; return round(float((p-F0)@lt),1),round(float(z-t*D),1)
def loc(p): d=np.array(p[:2])-F0; return round(float(d@lt),1),round(float(-d@fr),1)
