import sys,os; S=os.environ['S']; sys.path[:0]=[S+'/sc',S]; from ov import *; from shapely.geometry import LineString,Point
R=LineString(np.r_[way('97801343'),way('97801347')[1:]])
def side(q): s=R.project(Point(q)); a=np.array(R.interpolate(max(s-1,0)).coords[0]); b=np.array(R.interpolate(s+1).coords[0]); t=(b-a)/np.hypot(*(b-a)); c=np.array(R.interpolate(s).coords[0]); return round(s,0),round(float(np.cross(t,np.asarray(q)-c)),1)
for n,l,r in(('v1650',(0,1660),(230,1643)),('v1455',(240,1468),(560,1437)),('v1378',(470,1385),(645,1352)),('gantry',(855,935),(1035,935)),('v985 red',(905,985),(1030,975)),('bridge far',(700,760),(800,735))):
    for z in(13,15,17,20): print(n,z,'left edge',side(at_z(p,l,z,WH)[:2]),'right edge',side(at_z(p,r,z,WH)[:2]))
