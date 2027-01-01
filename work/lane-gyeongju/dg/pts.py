import sys; sys.argv=[sys.argv[0],sys.argv[1]]
from unproj import at
import numpy as np
Z=59.
def P(X,Y,h): return at(480+X/2,Y/2,Z+h)[:2]
def show(n,*q):
    p=[P(*a) for a in q]; print(f'{n:14s}',' '.join(f'({a:.1f},{b:.1f})' for a,b in p), end='  ')
    if len(p)>1: d=p[1]-p[0]; print('len %.1f ang %.0f'%(np.hypot(*d),np.degrees(np.arctan2(d[1],d[0]))),end='')
    print()
# crop coordinates (2x, x from 480)
show('upper ridge',(625,410,17.6),(943,414,17.6)); show('upper rear eave',(535,607,12.3),(1042,607,12.3)); show('lower rear eave',(515,692,8.2),(1058,692,8.2)); show('lower R eave',(1058,692,8.2),(1022,530,8.6))
show('jeongak rear base',(280,560,0),(405,565,0)); show('jeongak right base',(405,565,0),(500,405,0)); show('jeongak ridge',(345,455,8.2),(405,330,8.2)); show('jeongak eave near',(248,508,4.6),(445,522,4.6)); show('jeongak eave R',(445,522,4.6),(502,345,4.6)); show('chimney base',(220,520,0),(250,500,0))
show('haeuso near wall',(415,328,0),(480,330,0)); show('haeuso ridge',(408,255,5.4),(462,215,5.4)); show('haeuso eave near',(370,303,3.4),(485,310,3.4)); show('haeuso eaveR',(485,310,3.4),(520,225,3.4))
show('bokseok eave',(490,175,4.2),(655,182,4.2)); show('bokseok ridge',(540,155,6.8),(618,133,6.8)); show('bokseok near eave',(540,215,4.1),(655,182,4.1))
show('gate base',(705,184,0),(860,190,0)); show('gate eave near',(690,157,3.9),(862,160,3.9)); show('gate c ridge',(758,97,7.),(828,97,7.))
show('yakcho eave near',(945,150,3.7),(1100,190,3.7),); show('yakcho ridge',(990,112,6.5),(1080,140,6.5)); show('yakcho right eave',(1100,190,3.7),(1140,150,3.7)); show('yakcho base',(970,195,0),(1070,225,0))
show('hyemin base',(1170,262,0),(1250,300,0)); show('hyemin eave',(1145,205,3.7),(1240,262,3.7)); show('hyemin eaveR',(1240,262,3.7),(1340,210,3.7)); show('hyemin ridge',(1212,170,6.5),(1290,205,6.5))
show('yakseon ridge',(1433,270,8),(1510,430,8)); show('yakseon L eave',(1318,290,4.6),(1400,500,4.6)); show('yakseon near eave',(1400,500,4.6),(1735,490,4.6)); show('yakseon L base',(1330,385,0),(1425,545,0)); show('wing ridge',(1530,415,7),(1660,403,7)); show('yakseon far eave',(1318,290,4.6),(1505,290,4.6))
show('dawon near eave',(1545,655,7.6),(1885,650,7.6)); show('dawon ridge',(1560,575,10.4),(1815,565,10.4)); show('dawon stone base',(1515,745,0),(1470,580,0)); show('dawon stone top',(1515,700,3.4),(1475,575,3.4)); show('dawon wing',(1480,545,7.6),(1600,540,7.6)); show('dawon wing ridge',(1525,540,10),(1590,540,10))
show('retaining',(1370,720,0),(1320,590,0)); show('court back',(1075,735,0),(1360,755,0))
show('seokgyeong ridge',(1085,1170,17),(1280,1175,17)); show('seok pave',(890,1150,12),(1390,1100,12))
show('gold pav eave',(-65+30,985,9),(200,870,9)); show('trees',(695,215,0),(895,220,0)); show('t2',(1085,280,0),(1250,390,0)); show('t3',(1300,490,0),(1235,660,0)); show('t4',(595,285,0),(525,380,0))
show('R stair',(1045,620,0),(1100,690,0)); show('terrace RB corner',(1075,765,2.0)); show('L stair',(475,690,0),(520,620,0))
show('road wall front',(660,60,-2),(900,60,-2))
