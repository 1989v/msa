from nmk_more import *
T=lambda nm,*a:print(nm,*[x.tolist() if hasattr(x,'tolist') else x for x in two(*a)])
for y in(0,1.2,2.48): print('base at blade y',y,'e',at('e',(333,912),y=y),'k',at('k',(305,833),y=y),'x',at('x',(322,385),y=y))
T('glass r bottom','e',(333,908),'x',(311,384)); T('glass r top','e',(337,735),'x',(311,302)); T('upper glass r top','e',(339,682),'x',(311,260)); T('upper','e',(339,682),'k',(318,627)); T('low glass top','e',(337,735),'k',(314,701))
T('parapet corner','k',(181,597),'x',(197,240))
for n,px in(('b',(72,492)),('b',(72,500)),('b',(28,492)),('b',(28,540)),('b',(72,553)),('b',(132,470)),('b',(185,490)),('b',(403,489))): print(n,px,at(n,px,y=12))
print('lamps in o on y=-28',[at('o',p,y=-28).tolist() for p in((1252,364),(1557,425),(1656,440),(1735,455))],'b',[at('b',p,y=-28).tolist() for p in((1083,551),(1334,582))])
T('lamp g','g',(813,120),'o',(1252,364)); print('lamp g on',at('g',(813,120),y=-28),at('g',(738,925),y=-28),at('g',(813,120),y=-20),at('g',(738,925),y=-20))
# cafe and retaining walls
for px in((1557,527),(1557,500),(1912,527),(1685,565),(1562,565),(1912,565),(1670,615),(1650,490),(1880,500)): print('cafe o',px,at('o',px,y=-68.).tolist(),end=' ')
print(); print('glob->loc cafe',[loc(p).round(1).tolist() for p in((81,222),(160,224.5),(105,202),(95,196),(77,218))])
print('water level: pond north shore b',[at('b',(600,703),y=loc((20,207))[1]).tolist(),at('o',(1100,655),y=loc((50,205))[1]).tolist(),at('d',(1000,880),y=loc((20,125))[1]).tolist()])
print('retaining wall top o',[at('o',p,y=v).tolist() for p,v in(((700,470),-45),((700,470),-50),((500,455),-50),((300,455),-50),((700,560),-50),((560,565),-60),((900,560),-60))])
# east end
p='p'
for nm,px in(('blade back top',(967,100)),('glass far corner top',(1215,352)),('glass near top',(962,274)),('glass2 corner',(1022,355)),('glass2 r',(1500,470)),('low roof l',(1235,657)),('low roof lower',(1225,745))): print(nm,[at(p,px,x=v).tolist() for v in(u['xR']-4,u['xR']-2,u['xR'],u['xR']+4)])
