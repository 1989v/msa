import sys,os; S=os.environ['S']; sys.path[:0]=['.',S+'/dg']
import look,cv2,numpy as np,sealift as c
def show(out,sc,views,near=True,w=900,h=640):
    P,C=look.tris(sc[1] if near else sc[0]); n0=len(look.tris(sc[0])[0]); print(out,'near',len(P),'far',n0); P,C=look.fine(P,C); D=[look.shot(P,C,*v,w=w,h=h) for v in views]; D+=[np.zeros_like(D[0])]*(len(D)%2); cv2.imwrite(f'{S}/sc/{out}.jpg',np.vstack([np.hstack(D[i:i+2]) for i in range(0,len(D),2)]))
if __name__=='__main__':
    W=sys.argv[1:]
    if 'p1' in W: show('pv_p1',c.liftpylon(),[(0,8,75,(0,0,22)),(58,10,75,(0,0,24)),(40,6,34,(0,0,38)),(8,20,30,(0,0,36))])
    if 'p2' in W: show('pv_p2',c.liftpylon(81.,(9.6,9.),(.13,.30,.46,.62,.76),.90,(10.,11.,.145,.18),5.3,(.72,.5),((.855,1),),False,True),[(0,4,140,(0,0,42)),(40,6,40,(0,0,76))])
    if 'cab' in W:
        import hanok as H; S_=H.Scene(); g=S_.g('b'); c.seacabin(g,'postred',False); show('pv_cab',(S_,S_),[(0,4,12,(0,0,-3)),(50,10,12,(0,0,-3))])
    if 'st' in W: show('pv_st',c.shorestation(),[(-4,14,78,(0,8,15)),(-50,16,90,(0,16,14)),(40,20,90,(0,16,14)),(165,26,100,(0,26,16))])
    if 'is' in W: show('pv_is',c.islestation(),[(20,14,80,(4,0,5)),(70,14,80,(4,4,3)),(178,8,70,(4,10,3)),(-60,20,80,(4,0,5))])
    if 'aq' in W: show('pv_aq',c.oceanhall(),[(8,18,95,(32,4,6)),(-25,30,95,(30,14,6)),(0,8,48,(20,0,6)),(14,10,48,(52,0,5))])
    if 'dk' in W: show('pv_dk',c.darkhall(),[(0,24,80,(34,8,3)),(-40,30,80,(34,8,3))])
    if 'sb' in W: show('pv_sb',c.straitbridge(),[(-25,8,420,(0,0,42)),(-60,10,110,(-115,0,45)),(20,-4,60,(-95,0,30)),(-75,12,60,(-215,0,26))])
    if 'ra' in W: show('pv_ra',c.redarch(),[(20,6,220,(0,0,25)),(65,14,120,(40,0,25)),(-20,-6,60,(-80,0,14)),(88,4,120,(60,0,30))])
    if 'aw' in W: show('pv_aw',c.archwalk(),[(15,10,50,(21,0,2)),(70,14,40,(21,0,2))])
    if 'gw' in W: show('pv_gw',c.giantwheel(),[(-25,4,130,(0,0,34)),(-18,6,45,(-2,-6,6)),(70,8,110,(0,0,34)),(-30,-10,40,(-18,0,58))])
    if 'sd' in W: show('pv_sd',c.shipdeck(),[(-20,8,60,(0,0,3)),(40,14,55,(0,0,3)),(80,-6,50,(0,0,0)),(-10,50,60,(0,0,2))])
    if 'sh' in W:
        show('pv_a',c.signtower(),[(-25,6,40,(0,0,9)),(20,6,30,(0,0,12))]); show('pv_b',c.lacefence([[[0,0],[15,0]]]),[(0,6,16,(6,0,.8)),(20,10,9,(3,0,.8))]); show('pv_c',c.pylonpad(),[(20,25,70,(0,0,2)),(20,25,70,(0,0,2))]); show('pv_d',c.floatdock(),[(-20,20,50,(0,3,2)),(170,20,50,(0,3,2))]); show('pv_e',c.seastage([[0,0],[36,0],[38,2],[38,36],[36,38],[2,38],[0,36]],[[9,9],[29,9],[29,27],[9,27]]),[(20,35,90,(18,18,2)),(60,10,70,(18,18,2))])
    if 'wc' in W:
        import hanok as H; F,N,_=c.giantwheel(); S_=H.Scene(); g=S_.g('b'); g.merge(N.lib['wheelcab'][1],np.eye(4)); show('pv_wc',(S_,S_),[(-30,4,12,(0,0,-1.3)),(60,-20,12,(0,0,-1.3))])
    if 'bl' in W:
        D=[('a',c.artmuseum(),[(-20,16,50,(0,0,6)),(40,20,50,(0,0,6))]),('b',c.orangeroof(),[(-20,24,40,(0,0,2)),(60,20,40,(0,0,2))]),('c',c.cafeblock(),[(-20,18,45,(0,0,5)),(45,20,45,(0,0,5))]),('d',c.glasshouses([[[[0,0],[30,0],[30,12],[18,12],[18,16],[0,16]],0,2,4.4,'cleanwall','greenglass','mintpaint',.5,.8,1]]),[(-20,26,60,(14,6,3)),(40,20,60,(14,6,3))]),('e',c.terraceshop(),[(-20,16,60,(4,0,6)),(40,20,60,(4,0,6))]),('f',c.citysign(),[(0,6,22,(0,0,2)),(30,6,22,(0,0,2))]),('g',c.brickbank([[0,0],[10,-3],[20,-4],[30,-3],[40,0]],[6,6,6,5.5,5],[0,0,0,1,2]),[(0,10,50,(20,0,3)),(30,10,50,(20,0,3))]),('h',c.bluewalk([[0,0,8],[30,0,8],[50,8,1]],3.,[[15,0],[30,0]]),[(0,20,60,(25,0,4)),(50,10,60,(25,0,4))]),('i',c.whitestone(),[(0,10,30,(0,0,4)),(40,20,30,(0,0,4))])]
        for n,sc_,v in D: show('pv_'+n,sc_,v)
        im=[cv2.resize(cv2.imread(f'{S}/sc/pv_{n}.jpg'),(1000,356)) for n,*_ in D]; cv2.imwrite(S+'/sc/pv_bl.jpg',np.vstack([np.hstack(im[i:i+2]+[np.zeros_like(im[0])]*(2-len(im[i:i+2]))) for i in range(0,len(im),2)]))
