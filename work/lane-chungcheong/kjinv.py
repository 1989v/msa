import numpy as np, os
x,y,z,a,b,f=np.load(os.environ['S']+'/kjdusk.npy'); cy,sy,cp,sp=np.cos(a),np.sin(a),np.cos(b),np.sin(b)
def ground(u,v,h=7.5):
    r=(u-700)/f; w=(466.5-v)/f; fw=cp-w*sp; up=sp+w*cp; d=np.array([fw*cy+r*sy,fw*sy-r*cy,up]); t=(h-z)/d[2]; return np.array([x,y,z])+d*t,t
def crop(p): return ((p[0]-81.5)/.2013,(450-p[1])/.2)
def height(u,v,v2,h=7.5): p,t=ground(u,v,h); return t*(v-v2)/f
if __name__=='__main__':
    for n,u,v in(('motel S corner',1207,643),('motel E edge base',1285,655),('annex near corner',1310,704),('annex left corner',1241,672),('maroon shed left',1310,702),('maroon right',1400,692),('container',1110,645),('pallet box',1085,717),('yellow bar',1090,686),('van',1308,760),('small car',1143,713),('pine A',1052,655),('pine B',1108,650),('lamp',1186,596),('mound end L',945,690),('mound',985,720),('quay edge',1130,735),('quay edge2',1240,770),('quay edge3',1400,828),('bench ring',85,815),('lamp1',172,612),('lamp2',155,740),('lamp3',352,685),('wall a',455,800),('wall near',462,930),('concrete top',400,870),('road near edge',0,780),('road edge b',170,672),('road far edge',0,722),('road far b',170,625),('dark wood edge',160,520),('bank grass',230,540),('car strip',445,565),('car strip2',470,520),('tree clump',250,720),('tree clump2',330,790),('tree3',240,860)):
        p,t=ground(u,v); c=crop(p); print('%-18s world %6.1f %6.1f  crop %5.0f %5.0f  dist %4.0f'%(n,p[0],p[1],*c,t))
    print('motel h',height(1207,643,520),height(1285,655,530),'annex h',height(1310,704,603),'pineA',height(1052,655,572),'pineB',height(1108,650,577),'clump',height(250,720,560),'lamp1',height(172,612,500))
