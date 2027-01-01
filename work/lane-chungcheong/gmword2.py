import os
p=os.environ['LANE_ROOT']+'/portal-fe/scripts/diorama/gwangjang.py'; t=open(p).read()
def s(a,b,n=1):
    global t; assert t.count(a)==n,(t.count(a),a[:100]); t=t.replace(a,b)
i=t.index("def card(m,W,x,z,w,h,rnd"); j=t.index("def steeltop("); t=t[:i]+'''def card(m,W,x,z,w,h,rnd,y=0.,mat='laneprint',word=0):
    """printed sheet on the plane y of W, its middle at x, z. Its texture coordinates carry how wide it is for its height, in sixteenths, so that the words fit it; rnd picks colours and layout. word: on a carton, which of GOODS in lettering.py stands on it, from 1; 0 leaves it to chance"""
    a=min(126,max(1,round(16*w/h))); o=8*word; u=a/16; quad(m,put_(W,[(x-w/2,y,z-h/2),(x+w/2,y,z-h/2),(x+w/2,y,z+h/2),(x-w/2,y,z+h/2)]),mat,[(o,a+.01),(o+u,a+.01),(o+u,a+.99),(o,a+.99)],rnd)
'''+t[j:]
s("def carton(m,x,y,z,w,d,h,rnd=.5,mat='lanecard'): bx(m,(x,y,z+h/2),(w,d,h),mat,None,rnd)",'''def carton(m,x,y,z,w,d,h,rnd=.5,mat='lanecard',W=E4,word=0):
    """box standing at x, y, z with a word on each of its four sides"""
    X=W@T((x,y,z)); [card(m,X@T(rz=q*np.pi/2),0,h/2,(w,d)[q%2],h,rnd,-(d,w)[q%2]/2,mat,word) for q in range(4)]; quad(m,put_(X,[(-w/2,-d/2,h),(w/2,-d/2,h),(w/2,d/2,h),(-w/2,d/2,h)]),mat,[(0,0),(w,0),(w,d),(0,d)],rnd)''')
s("bx(m,(-.12,0,.17),(.22,.22,.34),'lanepack',None,.50)","carton(m,-.12,0,0,.22,.22,.34,.50,'lanepack',word=5)")
s("bx(m,(-.05,.0,.455),(.28,.20,.05),'lanepack',None,.8)","carton(m,-.05,.0,.43,.28,.20,.07,.8,'lanepack',word=1)")
s("[bx(m,(u+k.uniform(-.006,.006),0,.035+.07*s),(w*.96,.13,.066),'lanestock',None,(rr+.23*(s%2))%1) for s in range(3)]","[carton(m,u+k.uniform(-.006,.006),0,.07*s,w*.96,.13,.066,(rr+.23*(s%2))%1,'lanestock') for s in range(3)]")
s("else: bx(m,(u,0,.115),(w*.95,.12,.23),'lanestock',None,rr)","else: carton(m,u,0,0,w*.95,.12,.23,rr,'lanestock')")
s("bx(g,(x+h*.33+k.uniform(-.05,.05),-.34+k.uniform(-.04,.04),z+d/2),(h*.30,.46,d-.006),'lanecard',W@T((0,0,0)),float(k.random()))","carton(g,x+h*.33+k.uniform(-.05,.05),-.34+k.uniform(-.04,.04),z,h*.30,.46,d-.006,float(k.random()),W=W)")
s("[pane(g,W,x0,x0+h,z,z+.2,'lanepack',y=deep-.1,rnd=float(k.random())) for z in(.95,1.4,1.85)]","[pane(g,W,x0,x0+h,z,z+.2,'lanepack',y=deep-.1,rnd=float(k.random()),cell=(1,4)) for z in(.95,1.4,1.85)]")
a=t.index("quad(m,[(x-w/2,y+d/2,z+e),(x+w/2,y+d/2,z)"); b=t.index("\n",a); print(t[a:b])
t=t[:a]+"a=round(16*w/d); quad(m,[(x-w/2,y+d/2,z+e),(x+w/2,y+d/2,z),(x+w/2,y-d/2,z-e),(x-w/2,y-d/2,z)],'lanecard',[(0,a+.01),(a/16,a+.01),(a/16,a+.99),(0,a+.99)],r.random())"+t[b:]
open(p,'w').write(t)
