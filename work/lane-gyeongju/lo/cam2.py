from cam1 import *
h1=lambda u,v:(1180+u*.19436,1790+v*.19436); h2=lambda u,v:(2180+u/3.4,1150+v/3.4); h3=lambda u,v:(2180+u/2.9,1600+v/2.9)
K.update(NW=(175.8,-259.2,'isle'),SWb=(180.2,-278.45,'isle'))
S['t1'].update(top=h1(407,212),east=h1(411,556),north=h1(628,393),west=h1(735,508),look=h1(1018,590),grif=h1(815,1275),tall=h1(302,1135),octa=h1(120,1215),lant=h1(385,1575),stack=h1(345,905),
  bwi=g1(405,418),bei=g1(372,518),bwo=g1(655,395),beo=g1(622,490),NW=(*h1(1525,1655),.3))
S['d1'].update(top=(2451.9,1147.7),east=h2(1271,340),north=h2(812,308),west=h2(697,650),look=h2(402,928),grif=h2(1418,1390),tall=h2(1588,1592),octa=h3(1445,415),lant=h3(1705,332),stack=h3(1020,92),
  bwi=(1916,1492),bei=(2117.3,1472),bwo=(1810.7,1299),beo=(2001.3,1283),SWb=(*h3(245,1612),.3))
S['n7']=dict(grif=(378,220),look=(572,115),east=(447,30),lant=(326,312),bei=(90,198),bwi=(935,195))
GU=dict(top=(185,-270,35),bwi=(145,-205,12),bei=(155,-200,12),bwo=(130,-175,12),beo=(140,-170,12))
guess=lambda n:np.array(GU.get(n,(185,-268,22)),float)
G=dict(roof=(40,6),deck=(-2,3),isle=(-3,3))
C=dict(t1=[400,136,490,221,-45,0,6483],d1=[226,-515,70,96.5,-5,0,7355],n7=[148,-198,12,-61,3,0,900])
WH=dict(t1=(5525,3674),d1=(5120,3420),n7=(1024,768)); FP=dict(t1=(6483,60),d1=(7355,150),n7=(1000,250)); POS=dict(t1=((396,136,490),(12,12,8)))
if __name__=='__main__':
    for f in(7355,6035):
        c,p,g=run(K,G,S,C,WH,guess,dict(FP,d1=(f,150)),shift=('d1',),pos=POS)
        for n in('top','east','north','west','look','grif','tall','octa','lant','stack','bwi','bei','bwo','beo'): print(n,p[n].round(1),end='; ')
        print()
