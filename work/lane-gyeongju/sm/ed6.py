import os
def edit(f,E):
    s=open(f).read()
    for a,b,*n in E: n=n[0] if n else 1; assert s.count(a)==n,(f,s.count(a),a[:90]); s=s.replace(a,b)
    open(f,'w').write(s)
edit('seomun.py',[("('떡','약','실','옷')","('솜','약','실','옷')"),("'떡 만두'","'만두 국수'"),
 ("hu=min(h,under) if f and under else 0.","hu=min(h,under) if f and under and i not in tiled else 0.")])
edit('../../src/pages/place/tour3d/diorama/surface.glsl.ts',[("float k=vB.y<42.5?1.25:","float k=vB.y<42.2?1.25:vB.y<42.5?.45:")])
edit(os.environ['S']+'/sm/sm.py',[
 ("LOT=ccw([Z2(238,182),Z2(1332,186),Z2(1334,1000),Z2(242,1000)]);","LOT=ccw([Z2(238,182),Z2(1332,186)-[1.4,0],Z2(1334,1000),Z2(242,1000)]);"),
 ("dict(seed=1,spans=[.5])","dict(seed=1,spans=[.3,.72],eave=[2.05,1.1])"),("dict(seed=2))]","dict(seed=2,spans=[.5],eave=[1.25,1.1]))]"),
 ("dict(seed=3,rise=2.5,spans=[.35])","dict(seed=3,rise=2.5,spans=[.2,.62],eave=[1.1,2.95])"),("dict(seed=4,spans=[.25,.8])","dict(seed=4,spans=[.25,.8],eave=[1.1,.8])"),
 ("def block(id,rows,name=''):","def block(id,rows,name='',**k):"),("for q,(_,h,n,w,t,f) in zip(Q,rows)],seed=len(rows)))","for q,(_,h,n,w,t,f) in zip(Q,rows)],seed=len(rows),**k))"),
 ("(z(164,984,322,1046),7.,2,cr,f_('stucco'),(0,1))])","(z(164,984,322,1046),7.,2,cr,f_('stucco'),(0,1))],under=7.6)"),
 ("(z(668,880,752,1046),10.,3,cr,f_('stucco'),(0,))])","(z(668,880,752,1046),10.,3,cr,f_('stucco'),(0,))],under=7.6)"),
 ("(z(758,880,1000,1046),11.4,3,'ivorypaint',f_('roofpaint'),(0,1))])","(z(758,880,1000,1046),11.4,3,'ivorypaint',f_('roofpaint'),(0,1))],under=7.6,tiled=[[i,1] for i in range(1,8)])"),
 ("(o(1636,34,1820,166),13.4,4,cr,f_('roofpaint'),(1,2))])","(o(1636,34,1820,166),13.4,4,cr,f_('roofpaint'),(1,2))],under=7.6)"),
 ("(o(1042,10,1214,98),21.,6,sl,f_('roof_grey'),(1,2))])","(o(1042,10,1214,98),21.,6,sl,f_('roof_grey'),(1,2))],under=7.6)"),
 ("def side_(l,k,s,e,t0=.03,t1=.97):","def side_(l,k,s,e,t0=0.,t1=1.):"),
 ("side_(north_,'ccccccs',.02,1,.01,.99)","side_(north_,'CCcCC',0.,1)"),("side_(south,'cccccb',.02,2,.01,.99)","side_(south,'CCcCc',0.,2)"),("side_(west,'cccccs',.02,3,.01,.99)","side_(west,'CcCcC',0.,3)"),("side_(east,'cccccb',.02,4,.01,.99)","side_(east,'CCcCc',0.,4)"),
 ("fronts(E,3.0,'bcsj',.2,29)])","fronts(E,3.0,'bcsj',.2,29)],[('K',*(LOT[i]+v*.98),float(np.degrees(np.arctan2(v[1],v[0])))) for i in range(4) for v in [(lambda e:e/np.linalg.norm(e))((LOT[i]-LOT[i-1])/np.linalg.norm(LOT[i]-LOT[i-1])+(LOT[i]-LOT[(i+1)%4])/np.linalg.norm(LOT[i]-LOT[(i+1)%4]))]])"),
 ("'tarmac'),(ST.difference(RB),'concrete')","'arcroad'),(ST.difference(RB),'arcfloor')"),
 ("W('sm-lanes',","PL=[y for y in range(-184,-24,32)]+[128,160]; W('sm-posts','','roadposts',(0,0),0.,0.,r=10.,args=dict(lamps=[[round(xa(WEST,y)-6.4,2),y,round(Hh(xa(WEST,y)-6.4,y),2),0] for y in PL]+[[round(xa(EAST,y+12)+6.4,2),y+12,round(Hh(xa(EAST,y+12)+6.4,y+12),2),180] for y in PL],arms=[[round(xa(EAST,46)+6.3,2),46,round(Hh(xa(EAST,46)+6.3,46),2),180,12.6]]))\nW('sm-lanes',"),
 ("thin=['milkroof','shadenet']","thin=['milkroof','shadenet','arcsail','nightsail']"),("view=[34.,-152.,112.,-8.,18.,4.]","view=[40.,-112.,100.,-4.,26.,0.]")])
