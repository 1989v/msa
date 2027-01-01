import os
p='lotteworld.py'; t=open(p).read()
def r(a,b,n=1):
    global t
    assert t.count(a)>=1,a[:90]; t=t.replace(a,b) if n==0 else t.replace(a,b,n)
r("(4.9,18.4,27.9)","(4.9,18.1,27.8)"); r("(5.7,16.9,28.,39.)","(4.9,15.7,26.6,37.4)"); r("(5.4,16.1,26.8,37.3)","(4.6,14.7,24.9,35.2)"); r("(5.3,16.1,26.6,37.6)","(4.6,14.7,24.9,35.)"); r("(3.,13.4,23.9,34.6)","(2.6,12.6,22.8,33.)")
r("for x,y,w,d in((-.95,0,.55,3.6),(.95,0,.55,3.6),(0,0,1.5,.55)): box(g,(x,y,-.02),(d if w!=1.5 else .55,w if w!=1.5 else 1.5,.06),0,I['cleanwhite'],.5,T=fr@frame((0,0,0),(1,0,0),(0,1,0),(0,0,1)))","for x,w,d in((-.95,.55,3.6),(.95,.55,3.6),(0,1.5,.55)): box(g,(x,0,-.02),(w,d,.06),0,I['cleanwhite'],.5,T=fr)")
r("def mass(P,z1,roof='sheetgrey'","def mass(P,z1,roof='slatealu'")
# an arch through the landward end of the lower bridge for the path along the water
a=t.index("    u=np.linspace(0,1,13 if fine else 7); a,b=np.array((141.6,-187.6))"); e=t.index("band(C,9.,z,np.minimum(arch,z-.7),ST,'sandpaver',cap=1.15)",a)
t=t[:a]+"""    u=np.unique(np.r_[np.linspace(0,1,13 if fine else 7),[.0,.022,.034,.05,.07,.09,.106,.118] if fine else [.022,.07,.118]]); a,b=np.array((141.6,-187.6)),np.array((175.3,-246.2)); C=a+(b-a)*u[:,None]; z=.6-2.6*np.clip((u-.42)/.58,0,1)**1.5; arch=np.where(u>.42,-2.6-3.6*np.abs((u-.71)/.29)**2.2,-7.); arch=np.where(np.abs(u-.07)<.049,-4.4+3.2*np.sqrt(np.clip(1-((u-.07)/.048)**2,0,1)),arch); """+t[e:]
r("u=np.linspace(0,1,13 if fine else 7)","u=np.linspace(0,1,13 if fine else 7)") if "u=np.linspace(0,1,13 if fine else 7)" in t else None
r("    # the two smaller bridges east and west of it\n","    # the two smaller bridges east and west of it\n    u=np.linspace(0,1,13 if fine else 7)\n")
open(p,'w').write(t)
p=os.environ['S']+'/lo/mats2.py'; m=open(p).read(); m=m.replace("(174,154,136)","(174,155,131)").replace("arenared=(24,80.2,(190,62,60))","arenared=(24,80.2,(184,78,74))"); open(p,'w').write(m)
p=os.environ['S']+'/lo/storybook.glsl'; m=open(p).read(); m=m.replace("vec3(40.,106.,172.)","vec3(38.,92.,148.)").replace("vec3(62.,136.,194.)","vec3(54.,116.,170.)").replace("vec3(86.,160.,210.)","vec3(78.,142.,188.)").replace("vec3(122.,186.,224.)","vec3(114.,172.,208.)"); open(p,'w').write(m)
p=os.environ['S']+'/lo/lw.py'; m=open(p).read()
m=m.replace("n4=grow(park","n3+=grow(unary_union([Polygon(q).buffer(0) for k,w,q in WALKS if k=='area']).buffer(-3.5),18,8.5,.1,(.7,1.05),TOP)\nn4=grow(park",1)
open(p,'w').write(m)
