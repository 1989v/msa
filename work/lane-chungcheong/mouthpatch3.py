import os
S=os.environ['S']; p='gwangjang.py'; t=open(p).read()
def sub(a,b,n=1):
    global t
    c=t.count(a); assert c==n,(c,a[:80]); t=t.replace(a,b)
sub("def guard(m,u,r,w,a0,a1,mat,rnd,fine,z=None):","""def parkedwheels(at):
    \"\"\"black tyres on five-spoked rims for cars that stand close to the eye. at: [x, y, z, heading, kind] of the cars, c saloon or v estate\"\"\"
    S=H.Scene(); S.g('b'); m=M(); R=.345; lathe(m,[(R,-.13),(R,.055),(R*.95,.088),(R*.76,.094),(R*.71,.070),(R*.71,.058),(0,.058)],20,I['blackmetal'],cap=False,smooth=False,rnd=.25); lathe(m,[(R*.72,.060),(R*.70,.080),(R*.64,.066)],20,I['zincsteel'],cap=False); lathe(m,[(R*.20,.060),(R*.18,.084),(0,.088)],10,I['zincsteel'],cap=False)
    for i in range(5):
        a=2*np.pi*i/5+.3
        for s in(-.11,.11): p,q=(R*.15*np.cos(a),R*.15*np.sin(a),.074),(R*.67*np.cos(a+s*1.5),R*.67*np.sin(a+s*1.5),.070); beam(m,p,q,.022,.020,'zincsteel')
    S.lib['pwheel']=('m',m); W=[]
    for x,y,z,h,k in at:
        e,w,u=(2.34,.915,0.) if k=='c' else (2.30,.94,.03); V=T((x,y,z),rz=np.radians(h)); W+=[V@T((f*e,s*w*o,.325+u),rx=-np.pi/2*s) for f,o in((-.60,.955),(.63,.935)) for s in(-1,1)]
    S.put('pwheel',W); return S,None,[]
def guard(m,u,r,w,a0,a1,mat,rnd,fine,z=None):""")
sub("roadside=roadside,winterrow=winterrow)","roadside=roadside,winterrow=winterrow,parkedwheels=parkedwheels)"); open(p,'w').write(t)
p=S+'/chung.py'; t=open(p).read()
sub("G(-14,2.6),(131.,-48.6)]\n","G(-14,2.6),(131.,-48.6)]+off(13.2,126.,126.)\n")
sub("at=[[*lo(m)([v[:2]])[0],*v[2:]] for v in parked])","at=[[*lo(m)([v[:2]])[0],*v[2:]] for v in parked]); W_('wheels','','parkedwheels',m,far=dict(r=24),at=[[*lo(m)([v[:2]])[0],*v[2:]] for v in parked])")
sub("'주단','signnavy','gatecream','빈대떡'","'주단','gatebrown','gatecream','빈대떡'"); sub("signs=[[0,.5,4.2,2.9,1.15,'찹쌀 도넛'","signs=[[0,.60,4.2,2.3,1.15,'찹쌀 도넛'"); open(p,'w').write(t)
