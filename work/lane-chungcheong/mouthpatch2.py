import os
S=os.environ['S']; p='gwangjang.py'; t=open(p).read()
def sub(a,b,n=None):
    global t
    c=t.count(a); assert c and (n is None or c==n),(c,a[:80]); t=t.replace(a,b)
# banner: letters stay on the cloth
sub("e=.60; p=.635; l=len(text)","e=.56; p=.585; l=len(text)",1); sub("tc=-.10+(i-(l-1)/2)*p","tc=.42+(i-(l-1)/2)*p",1)
# walls beside the mouth
sub("def mouth(a,b,w=8.,h=6.3,rise=2.2,text='광장시장에 오신 것을 환영합니다',shades=(),racks=(),words=()):","def mouth(a,b,w=8.,h=6.3,rise=2.2,text='광장시장에 오신 것을 환영합니다',shades=(),racks=(),words=(),ends=()):",1)
sub("words: [place across the street, height, ground, ink, word] of round signs\"\"\"","words: [place across the street, height, ground, ink, word] of round signs, ends: [from, to, wall, words, ground, ink, tall words] of the narrow walls left and right of the mouth\"\"\"",1)
sub("        for j,(x,y,cols) in enumerate(shades):\n","""        for j,(t0_,t1_,wall,wd,ground,ink,tall) in enumerate(ends):
            W=frame(b+u*.09+n*t0_,n,-u,UP); l=t1_-t0_; bx(g,(l/2,0,1.6),(l,.10,3.2),wall,W,.45); bx(g,(l/2,.01,5.03),(l,.08,1.50),'stainpanel',W,.4); bx(g,(l/2,-.10,3.74),(l+.06,.26,1.08),ground,W); bx(g,(l/2,-.10,4.32),(l+.10,.30,.05),'sootframe',W); bx(g,(l/2,-.02,5.80),(l+.10,.24,.08),'sheetgrey',W)
            if not fine: continue
            e=min(.56,.80*l/len(wd)/1.1); flat(g,W,wd,l/2,3.74,e,ink,y=-.245,t=.15,pitch=1.12); k=np.random.default_rng(j+3); x=l-.42 if j else .42; bx(g,(x,-.10,1.86),(.52,.03,2.1),'limebanner',W,.5); [flat(g,W,c_,x,2.66-.46*i,.38,'mutered',y=-.125,t=.16) for i,c_ in enumerate(tall)]; quad(g,put_(W,[(x-.22,-.122,.86),(x+.22,-.122,.86),(x+.22,-.122,.98),(x-.22,-.122,.98)]),'mutered')
            for x in(np.arange(1.0,l-.25,.56) if l>1.6 else ()):   # sheets of paper pasted on the wall
                for z in(1.35,2.15): v,q_=k.uniform(-.05,.05,2); m_=('mutewhite','packcream','muteyellow','muteblue')[int(k.integers(4))]; bx(g,(x+v,-.058,z+q_),(.42,.012,.60),m_,W); [bx(g,(x+v,-.066,z+q_+.20-.10*i),(.30-.06*(i%2),.006,.05 if i else .10),('mutered','mutenavy','gatebrown')[int(k.integers(3))],W) for i in range(4)]
        for j,(x,y,cols) in enumerate(shades):
""",1)
sub("(.04,.16)],10 if fine else 5,'concrete',c=(x,y,0))","(.04,.16)],10 if fine else 5,'letterdark',c=(x,y,0))",1)
# manholes, lamps and rims in duller metal
sub("lid(g,ring(.37),z+.014,'sheetgrey'); lid(g,ring(.335),z+.018,'postdark')","lid(g,ring(.37),z+.014,'letterdark'); lid(g,ring(.335),z+.018,'postdark')",1); sub("(*P[(i+1)%m],z+.021)],'zincsteel')","(*P[(i+1)%m],z+.021)],'letterdark')",1)
i=t.index('def tyre('); j=t.index('def bikes('); q=t[i:j]; q=q.replace("'signred'","'mutered'").replace("rim=None","").replace("n,I['zincsteel'],cap=False); lathe(m,[(0,-t*.62)","n,I['letterdark' if cast else 'zincsteel'],cap=False); lathe(m,[(0,-t*.62)").replace("(r*1.46,r*.13,t*.34),'zincsteel'","(r*1.46,r*.13,t*.34),'letterdark'").replace("(.30,.36,.018),'zincsteel'","(.30,.36,.018),'letterdark'").replace("s*(.435+.045*","s*(.475+.045*"); t=t[:i]+q+t[j:]
# glazed fronts may take grimy frames and only a part of a side
sub("def glassfront(g,W,L,low,fine,r):","def glassfront(g,W,L,low,fine,r,c='cleanwhite'):",1); i=t.index('def glassfront('); j=t.index('def mast('); q=t[i:j]; h=q.index('\n'); q=q[:h]+q[h:].replace("'cleanwhite'","c"); t=t[:i]+q+t[j:]
sub("if i in b_.get('glass',()): glassfront(g,W,L,low,fine,r)\n","if i in b_.get('glass',()): glassfront(g,W,L,low,fine,r,b_.get('front','cleanwhite'))\n                for i_,x0,x1 in b_.get('glaze',()): i_==i and glassfront(g,W@T((x0,0,0)),(x1 if x1>0 else L+x1)-x0,low,fine,r,b_.get('front','cleanwhite'))\n",1)
sub("i in [v[0] for v in b_.get('stock',())]","i in [v[0] for k_ in('stock','glaze') for v in b_.get(k_,())]",1); sub("glass sides closed by glazed doors, shop sides","glass sides closed by glazed doors, glaze [side, from, to] such doors along a part of a side, front the paint of their frames, shop sides",1)
open(p,'w').write(t)
p='parts.py'; t=open(p).read(); sub("'letterdark','mouthshade']","'letterdark','mouthshade','limebanner']",1); open(p,'w').write(t)
D=os.environ['LANE_ROOT']+'/portal-fe/src/pages/place/tour3d/diorama/'; p=D+'palette.ts'; t=open(p).read()
sub("mouthshade: 24,","mouthshade: 24, limebanner: 24,",1); sub("mouthshade: 79.4,","mouthshade: 79.4, limebanner: 6,",1); sub("mouthshade: [15, 13, 11],","mouthshade: [15, 13, 11], limebanner: [158, 176, 74],",1)
sub("gateasphalt: [52, 53, 56], tarpatch: [37, 38, 41]","gateasphalt: [63, 62, 61], tarpatch: [44, 44, 46]",1); sub("sootbrick: [86, 60, 50], paintbrick: [106, 42, 31], rustblind: [112, 58, 42]","sootbrick: [84, 57, 47], paintbrick: [84, 31, 23], rustblind: [84, 45, 34]",1); open(p,'w').write(t)
p=D+'surface.glsl.ts'; t=open(p).read(); sub("mix(.44,.30,w)*run","mix(.44,.24,w)*run",1); sub("R01(s*.5+texture(uNz,vec2(h*.37,z*.29)).z*.5,.585,.66)*.50,0.,.7)","R01(s*.5+texture(uNz,vec2(h*.37,z*.17)).z*.5,.63,.72)*.30,0.,.6)",1); open(p,'w').write(t)
p=S+'/chung.py'; t=open(p).read()
sub("lanes=[[l_(off(WK,36.,126.)+off(13.2,36.,126.)[::-1]),'cityasphalt'],[l_(gate),'gateasphalt'],[l_(off(WK,180.,191.)+off(13.2,180.,191.)[::-1]),'cityasphalt']]","lanes=[[l_(off(WK,36.,126.)+off(13.2,36.,126.)[::-1]),'gateasphalt'],[l_(gate),'gateasphalt'],[l_(off(WK,180.,191.)+off(13.2,180.,191.)[::-1]),'gateasphalt']]",1)
sub("win=[0,1,3],glass=[0,3],post=[0]","win=[0,1,3],glass=[3],front='sootframe',stock=[[0,.1,-.1,'goods',23]],canopy=[[0,.2,5.5,3.86,1.5,'oldawning']],post=[0]",1)
sub("win=faces(bank,'se')+faces(bank,'w'),glass=sorted(set(bf)),old=True","win=faces(bank,'se')+faces(bank,'w'),glass=sorted(set(bf)-{3}),front='sootframe',stock=[[3,.3,6.4,'goods',27]],glaze=[[3,6.5,20.1]],canopy=[[3,.4,6.3,3.74,1.5,'tanawning'],[3,13.2,16.4,3.5,1.4,'oldawning']],signs=[[3,.168,4.32,5.9,.92,'이불 커튼','mutenavy','signwhite'],[3,.42,4.32,3.9,.88,'수예 단추','mutegreen','signwhite'],[3,.73,4.32,5.,.9,'홍삼 건강','signyellow','mutered']],old=True",1)
sub("pane=2.9,tall=1.7,blind=.40","pane=2.9,tall=1.7,blind=.22",1)
sub("words=[[3.45,4.35,'signyellow','signblack','육회'],[-3.5,4.15,'signwhite','signred','순대']])","words=[[3.45,4.35,'signyellow','signblack','육회'],[-3.5,4.15,'signwhite','signred','순대']],ends=[[-6.40,-4.27,'sootbrick','주단','signnavy','gatecream','빈대떡'],[4.27,5.42,'sootbrick','김밥','signblack','signyellow','칼국수']])",1)
sub("view=[*G(-1.,-16.2),2.35,*G(.3,0.),5.]","view=[*G(-1.,-18.1),2.35,*G(.3,0.),5.1]",1); open(p,'w').write(t)
