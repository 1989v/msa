from fitna2 import *
x=np.load(S+'/fitna2.npz')['x']; T,C,h,s,zh,zb,g=res2(x,True); O=HUB-s*zh
def ray(v,px,py):
    c=C[v]; o,R,f=cam(c[:6]); t=c[6]; wh=V[v]['wh']; a,b=px-wh[0]/2,py-wh[1]/2; X,Y=a*np.cos(-t)-b*np.sin(-t),a*np.sin(-t)+b*np.cos(-t); d=R[2]*f+R[0]*X-R[1]*Y; return o,d/np.linalg.norm(d)
def wall(v,px,py,w):
    """where the line of sight meets the wall of a wing: metres along it, height, point"""
    o,d=ray(v,px,py); p=T[w][0][:,:2]; L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))]; r=[]
    for i in range(len(p)-1):
        e=p[i+1]-p[i]; A=np.array([[d[0],-e[0]],[d[1],-e[1]]]); k,t=np.linalg.solve(A,p[i]-o[:2])
        if 0<=t<=1 and k>0: r.append((k,L[i]+t*(L[i+1]-L[i]),o[2]+k*d[2],*(o[:2]+k*d[:2]-O)))
    return [tuple(np.round(a[1:],1).tolist()) for a in sorted(r)[:2]]
def level(v,px,py,z): o,d=ray(v,px,py); return np.round((o+d*((z-o[2])/d[2]))[:2]-O,1).tolist()
d1=lambda X,Y:(225+X/3,450+Y/3); d2=lambda X,Y:(440+X/2.5,410+Y/2.5); d3=lambda X,Y:(50+X/1.6,150+Y/1.6); d4=lambda X,Y:(X*.42857,(Y-944)*.42857); sat=lambda X,Y,z:np.round(G([(X,Y)])[0]-s*z-O,1).tolist()
if __name__=='__main__':
    print('O',O.round(2),'s',s)
    print('E canopy on S wall',wall('b',*d2(600,520),'S'),wall('b',*d2(615,535),'S'),'on NE',wall('b',*d2(835,558),'NE'),wall('b',*d2(838,575),'NE'))
    print('E canopy top at hub',[level('b',*d2(X,Y),5.5) for X,Y in((735,490),(790,490),(700,515),(740,520),(790,535))],'door',[level('b',*d2(X,Y),0) for X,Y in((692,588),(798,600),(655,590),(805,605))])
    print('sat E canopy',[sat(X,Y,5) for X,Y in((915,840),(930,840),(995,850),(965,885),(945,930),(935,905))])
    print('sat W canopy',[sat(X,Y,5.5) for X,Y in((545,737),(575,775),(585,820),(600,845),(568,737),(610,790),(625,830))])
    print('block',[sat(X,Y,6.1) for X,Y in((638,221),(928,221),(930,335),(845,470),(815,540),(712,522),(636,375))])
    print('deck c',[wall('c',*d3(X,Y),'NW') for X,Y in((32,120),(32,155),(75,115),(75,133))],'deck d',[wall('d',*d4(X,Y),'NW') for X,Y in((420,1340),(755,1310),(430,1320),(590,1345),(590,1310),(590,1275),(755,1280))],'sat',sat(142,540,20),sat(165,510,20),sat(184,585,20),sat(222,445,20))
    print('NW gate a',[wall('a',*d1(X,Y),'NW') for X,Y in((1545,600),(1585,600),(1545,705),(1585,705))])
    print('NE awning b',[wall('b',*d2(X,Y),'NE') for X,Y in((1330,840),(1570,795),(1330,860),(1420,860))],'S awning',[wall('b',*d2(X,Y),'S') for X,Y in((70,590),(140,600),(630,580),(650,595),(520,590))])
    print('W canopy c',[wall('c',*d3(X,Y),'NW') for X,Y in((620,350),(620,362),(722,275),(700,350))],[wall('c',*d3(X,Y),'S') for X,Y in((990,350),(1040,350),(1120,350))],'level',[level('c',*d3(X,Y),5.3) for X,Y in((620,350),(700,352),(800,352),(900,352),(1000,352))])
    print('skylight',[(level('b',735+X/8,420+Y/8,9),level('b',735+X/8,420+Y/8,7.5)) for X,Y in((300,870),(325,970),(960,935),(830,1030),(620,880),(590,980))])
    for w in W: p=T[w][0]; print(w,'corners',(p[0,:2]-O).round(1),(p[-1,:2]-O).round(1),p[[0,-1],2].round(1))
