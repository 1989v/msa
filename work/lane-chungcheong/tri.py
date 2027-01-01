import io,os,contextlib,sys; S=os.environ['S']; sys.path.insert(0,S)
with contextlib.redirect_stdout(io.StringIO()): exec(open(S+'/sail.py').read())
from aer import pr,k9,p9 as P9,p1 as P1,p2 as P2
def cam():   # 바닥에서 찍은 사진의 광선
    pass
def tri(q4,curve,guess=(135,5,12)):
    C_=np.array([P9(*v) for v in curve]); t=np.linspace(0,1,len(C_)); g=lambda v:np.array([np.interp(v,t,C_[:,i]) for i in(0,1)])
    f=lambda v:np.r_[(px(v[:3]+np.array([0,0,1.25]))-q4)/3.4,(pr(k9,v[:3])[0]-g(v[3]))*2]
    r=min((LS(f,[*guess,a],bounds=([100,-60,-2,0],[190,70,40,1])) for a in(.2,.5,.8)),key=lambda r:r.cost); return [round(float(v),1) for v in(*r.x,r.cost)]
C1=[(262,150),(255,250),(250,380),(245,500)]; C2=[(275,145),(310,230),(325,330),(340,430),(372,500)]; C3=[(272,138),(340,140),(390,165),(425,205),(455,260)]
if __name__=='__main__':
    for n,c_,L in(('rib1',C1,((605,70),(700,180),(780,320),(805,420),(850,560),(945,665))),('rib2',C2,((680,120),(780,205),(880,335),(940,460),(1010,570),(1130,655))),('crest',C3,((750,75),(850,90),(1010,135),(1140,200)))): [print(n,q,tri(q,c_)) for q in L]
    # 물결 지붕 서쪽 처마
    W1=[(410,325),(490,280),(570,245),(690,238),(780,265),(880,330),(980,385),(1080,412),(1190,425)]
    for q in((1025,310),(1080,250),(1150,190),(1250,90),(1340,0)): print('eave',q,tri(q,W1,(132,-8,15)))
    # 처마가 x=132.5 의 곧은 선이라 두고 공중 사진만으로 읽은 높이
    for q in W1: r=LS(lambda v:pr(k9,(132.5,v[0],v[1]))[0]-P9(*q),[-10,15]); print('air',q,r.x.round(1))
    E1=[(600,185),(700,140),(800,110),(880,108),(960,140),(1050,190),(1130,220),(1240,238),(1350,235)]
    for q in E1:
        r=LS(lambda v:pr(k9,(152.+(-2.4-v[0])*.333,v[0],v[1]))[0]-P9(*q),[-10,15]); print('air E',q,r.x.round(1))
    for n,q,x,y in(('N block top N',(495,375),131,-3),('step',(828,390),131,-22),('step low',(828,500),131,-22),('S top',(1108,518),131,-45),('S foot',(1108,638),131,-45),('N foot',(495,592),131,-3),('box top',(170,345),136,15),('box foot',(170,505),136,15)):
        r=LS(lambda v:pr(k9,(x,v[0],v[1]))[0]-P9(*q),[y,5]); print(n,r.x.round(1))
    for q,x in(((340,140),133),((390,165),140),((425,205),146),((455,260),151),((455,260),148)):
        r=LS(lambda v:pr(k9,(x,v[0],v[1]))[0]-P9(*q),[5,20]); print('crest',x,r.x.round(1),'a01 px',px((x,*(r.x+[0,1.25]))).round())
    for n,q,x in(('awn W',(430,190),152),('awn E',(600,205),152),('wing S low',(190,320),137),('wing S hi',(240,230),142),('wing W',(120,295),134),('wing black',(40,320),131)):
        r=LS(lambda v:pr(k9,(x,v[0],v[1]))[0]-P9(*q),[5,20]); print(n,x,r.x.round(1))
    for n,q,x in(('dcc NW',(285,355),134),('dcc mid',(720,412),134),('dcc SW',(1140,425),134),('dcc wall top N',(285,365),137),('slat bot N',(285,480),137),('slat bot S',(1000,528),137),('foot N',(285,500),138),('foot S',(1130,590),138),('box N',(1000,425),137),('NE',(455,225),200),('far SE',(1080,228),250),('solar a',(462,240),190),('solar b',(405,355),145),('garden a',(712,385),145)):
        r=LS(lambda v:pr(k9,(x,v[0],v[1]))[0]-P2(*q),[-100,10]); print(n,x,r.x.round(1))
    for n,q,x in(('drum L',(740,740),-15),('drum R',(1050,790),-15),('drum base',(745,930),-22),('dome top',(890,700),-8.4),('wing SW',(1320,910),-30),('wing roof',(960,870),-30),('annex',(460,755),0),('redroof',(700,765),5),('esports W eave N',(0,0),0)):
        r=LS(lambda v:pr(k9,(x,v[0],v[1]))[0]-P2(*q),[-180,20]); print(n,x,r.x.round(1))
    for n,q,x in(('shell N eave a',(40,690),-16.4),('shell N eave b',(510,748),-16.4),('shell crown N',(150,582),-.5),('shell S eave a',(625,765),-16.4),('shell S eave b',(1130,805),-16.4),('cut top N',(508,612),0),('cut top S',(770,637),0),('link roof N',(570,640),0),('link roof S',(685,655),0),('hull bot S',(700,790),-10),('W foot',(1130,865),-13)):
        r=LS(lambda v:pr(k9,(x,v[0],v[1]))[0]-P1(*q),[0,10]); print(n,x,r.x.round(1))
    print('--- porch')
    for zz,L in((3.9,((845,675),(945,665),(1130,655),(1300,650))),(0.,((890,785),(965,785),(1100,780),(1265,788),(1410,785),(855,780))),(13.3,((775,455),(1030,400),(1215,420)))):
        for q in L:
            r=LS(lambda v:(px((v[0],v[1],zz+1.25))-q)/10,[136,5]); print(zz,q,(r.x-[140,3]).round(1),round(r.cost,3))
    print('--- chk'); q9=lambda X:((pr(k9,X)[0]-[400,720])*9).round()
    for z_ in(3.,3.9,5.):
        for o,q in(((945,665),(245,500)),((1130,655),(372,500))):
            r=LS(lambda v:(px((v[0],v[1],z_+1.25))-o)/10,[136,5]); X=(*r.x,z_); print(z_,(np.array(X)-[140,3,0]).round(1),q9(X),'want',q)
    for X in((131,-3,0),(131,-6.3,0),(131,-6.3,13.4),(136.8,15.6,13.4),(131.8,-1,14.8)): print(X,q9(X),px(np.array(X)+[0,0,1.25]).round())
