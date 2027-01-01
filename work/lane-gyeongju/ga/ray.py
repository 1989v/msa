import sys; sys.argv=['x']; sys.path.insert(0,__import__('os').environ['S']+'/ga'); import cam; from cam import *
P['p04'][1].pop(6); P['p03'][1].pop(7); C={}
def solve(k):
    wh,pt,_=P[k]; X=[p[0] for p in pt]; uv=np.array([p[1:] for p in pt],float); v0=dict(p03=(915,-348,213,np.radians(153.3),np.radians(-10.4),-.007,1418),p04=(1575,-401,11,np.radians(164.3),.0386,0,5552),p10=(1720,-1082,5,np.radians(147.35),.030,.009,3552))[k]; r=least_squares(lambda v:(proj(v,X,wh)-uv).ravel(),v0,x_scale=(100,100,30,.1,.1,.02,500),loss='soft_l1',f_scale=2); return r.x
for k in P: C[k]=solve(k); v=C[k]; print(k,v[:3].round(1),np.degrees(v[3:6]).round(2),v[6].round(0),np.abs(proj(v,[p[0] for p in P[k][1]],P[k][0])-np.array([p[1:] for p in P[k][1]])).max(0).round(1))
def ray(k,u,w,Y=None,Z=None,X=None):
    v=C[k]; wh=P[k][0]; x,y,z,az,el,ro,f=v; F=np.array([np.cos(el)*np.cos(az),np.cos(el)*np.sin(az),np.sin(el)]); R=np.array([np.sin(az),-np.cos(az),0]); U=np.cross(R,F); a,b=u-wh[0]/2,w-wh[1]/2; a,b=a*np.cos(ro)+b*np.sin(ro),-a*np.sin(ro)+b*np.cos(ro); d=F*f+R*a-U*b; e=np.array([x,y,z]); i,q=(1,Y) if Y is not None else (2,Z) if Z is not None else (0,X); return (e+d*(q-e[i])/d[i]).round(1)
if __name__=='__main__':
    z=lambda x,y:(1360+x/3.42857,380+y/3.42778)
    print('--- p10 truss plane Y=-12'); 
    for n,p in dict(topPier=(980,168),haunch=(980,290),midBottom=(640,240),midTop=(640,166),deckTop=(980,150),colBase=(980,460),topPier2=(1680,185),haunch2=(1680,312),bot=(1330,250),haunchStartL=(790,246),haunchEndR=(1230,254),portalTop=(352,160),portalBase=(362,450),portalR=(382,450),capBottom=(480,275)).items(): print(n,ray('p10',*z(*p),Y=-12))
    print('--- anchor outer face Y=-20')
    for n,p in dict(baseL=(75,445),topL=(103,125),topR=(165,125),baseR=(345,447)).items(): print(n,ray('p10',*z(*p),Y=-20))
    for n,p in dict(baseR=(545,447)).items(): print(n,ray('p10',*z(*p),Y=20))
    print('--- pier caisson z=0'); [print(ray('p10',*z(*p),Z=0)) for p in((898,488),(990,500),(1177,496),(1590,503),(1698,512),(1888,508),(733,492))]
    print('--- p04'); 
    for n,p,Y in(('topL',(1238,650),-20),('topR',(1262,649),-20),('baseL',(1230,857),-20),('baseR',(1310,857),-20),('slopeTopFar',(1318,650),-12),('slopeBaseIn',(1345,857),-8),('trussTop',(1580,652),-12),('haunch',(1568,745),-12),('mid',(1450,712),-12),('towerDeckTop',(1023,668),-12),('towerTrussBottom',(1023,735),-12),('cableEnd',(1245,648),-12),('col',(1571,858),-12),('haunch2',(1843,745),-12),('trussTop2',(1843,640),-12)): print(n,ray('p04',*p,Y=Y))
    print('--- p03')
    for n,p,Y in(('topL',(1148,675),-20),('topR',(1187,678),-20),('baseL',(1141,765),-20),('baseR',(1213,808),-20),('haunch',(1457,848),-12),('deck',(1470,800),-12),('portal',(1230,712),-12),('portalB',(1230,800),-12)): print(n,ray('p03',*p,Y=Y))
    [print('pier z5',ray('p03',*p,Z=5)) for p in((1417,920),(1455,937),(1525,913))]
