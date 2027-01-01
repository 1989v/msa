import sys,os,numpy as np; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from nt_uv import *
def solve_z(p,u):  # height at which a photo point lies on the plane u=const
    z=np.linspace(-15,30,901); U=np.array([at(*p,q)[0] for q in z]); i=np.argmin(abs(U-u)); return round(float(z[i]),1),round(at(*p,z[i])[1],1)
S_=lambda n,ps,u:print(n,'u',u,[(p,*solve_z(p,u)) for p in ps])
S_('c parapet top',[(1855,1820),(1894,1843)],30.2)
S_('strip roof corner',[(1818,1775),(1843,1788)],30.2)
S_('band1 (1818,1802)',[(1818,1802),(1842,1818)],30.2)
S_('d edge',[(1828,1825),(1860,1847),(1892,1870)],30.2)
S_('d2 edge (under c)',[(1856,1831),(1893,1858)],30.2)
S_('e edge',[(1828,1858),(1860,1882),(1895,1907)],30.2)
S_('lift',[(1893,1830),(1905,1836),(1917,1824),(1893,1908),(1905,1922),(1917,1915)],30.2)
S_('g roof beam',[(1920,1843),(1952,1867),(1970,1850)],30.2)
S_('g bands',[(1925,1855),(1943,1872),(1925,1877),(1940,1887),(1950,1883),(1983,1908),(1925,1905),(1942,1915)],30.2)
S_('grey roof edge',[(1923,1822),(1970,1852),(2035,1905)],23.)
S_('white canopy',[(2035,1872),(2095,1911)],20.)
P=[(1700,1990),(1820,1868),(1828,1862),(1890,1915),(1755,1955)]
for z in(-6,-4): print('plaza',z,[tuple(np.round(at(*p,z),1)) for p in P])
print('osm east',{n:[tuple(np.round(uv(q),1)) for q in r] for n,r in dict(stairs=[(61.4,1.2),(60.7,5.6),(65.7,6.9),(86.7,12),(86.4,12.8),(107.6,18.8),(109.1,11.5),(85.3,4.4),(84.7,1.3),(45.2,-9.3)],plaza=[(81.2,34.3),(83.1,26.5),(86.4,12.8),(65.7,6.9),(62.2,27),(61.7,29.7)],low=[(104.6,32.3),(107.6,18.8),(86.4,12.8),(83.1,26.5)]).items()})
