# photo points -> podium frame: origin tower axis, u along the south edge (15.3 deg), v north of it
import sys,os,numpy as np; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from nt_read import *
A=np.arctan2(16,58.4); E=np.array([np.cos(A),np.sin(A)]); N=np.array([-E[1],E[0]])
uv=lambda q:(float((np.asarray(q)-T)@E),float((np.asarray(q)-T)@N)); xy=lambda u,v:T+u*E+v*N
def at(px,py,z): return uv(ground(px,py,z))
def top(px,py,z0,py1):  # height of a point straight above the ground point (px,py,z0) seen at row py1
    g=ground(px,py,z0); z=np.linspace(-20,60,4001); Y=proj(C,np.c_[np.tile(g,(4001,1)),z])[:,1]; return float(np.interp(-py1,-Y,z))
def px(u,v,z): return proj(C,(*xy(u,v),z))[0].round(1)
if __name__=='__main__':
    print('tower',T,'angle',np.degrees(A))
    osm=[(4.1,17.9),(3.4,20.5),(10.6,22.6),(7.2,35.7),(2.8,50.1),(6.6,51.1),(35.6,58.8),(41.7,60.4),(45.5,46.4),(49.5,47.3),(53.0,33.9),(51.2,33.4),(53.2,24.9),(62.2,27.0),(65.7,6.9),(60.7,5.6),(61.4,1.2),(3.0,-14.8),(-6.1,15.4)]
    print('osm uv',[tuple(np.round(uv(q),1)) for q in osm])
    for z in(-6,-4,-2,0): print('elev foot z',z,'uv',np.round(at(1905,1922,z),1),'top z',round(top(1905,1922,z,1840),1))
    L=dict(Ldeck=(18.2,[(2054,1752),(2083,1752),(2160,1803),(2192,1783),(2165,1764),(2090,1718),(2108,1672),(2037,1626),(2035,1663),(2062,1700),(2080,1728)]),
     Lfascia=(14.2,[(2075,1760),(2155,1808)]),
     main=(14.2,[(1856,1819),(1878,1800),(1889,1788),(1874,1775),(1895,1833),(1923,1818),(2000,1853),(2028,1857),(2080,1860),(2102,1855),(2105,1880),(2148,1828),(2130,1802)]),
     canopy=(17.5,[(1818,1774),(1843,1787),(1856,1774),(1895,1740),(1888,1780)]),
     grey=(14.2,[(1923,1820),(1971,1850),(2035,1903),(2050,1893),(1925,1812)]),
     cyl=(14.2,[(2069,1841),(2069,1862)]),white=(12,[(2035,1871),(2095,1910),(2096,1902),(2046,1862)]),heart=(14.2,[(2081,1824),(2081,1803)]))
    for k,(z,P) in L.items(): print(k,z,[tuple(np.round(at(*q,z),1)) for q in P])
