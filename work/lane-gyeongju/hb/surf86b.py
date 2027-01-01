exec(open(__import__('os').environ['S']+'/hb/surf86.py').read().split("for n,P in dict(")[0])
for p in [(330,35),(500,62),(640,90),(720,112),(810,155),(910,182),(975,225),(1000,250),(1090,285),(1180,310)]: print(p,me(*p))
x0,y0,z0,yaw,f,cx,hy,_=json.load(open(os.environ['S']+'/hb/c/cams.json'))['156']; a=np.radians(yaw); F=np.array([np.cos(a),np.sin(a)]); Rt=np.array([np.sin(a),-np.cos(a)])
def at(u,v): d=f*z0/(v-hy); return np.array([x0,y0])+F*d+Rt*(u-cx)/f*d
print('156')
for x,y in((400,105),(330,113),(250,125),(190,140),(150,200),(120,262),(104,320),(190,395),(300,478),(440,536),(600,592),(760,640),(960,690),(1100,722),(1250,748),(1400,772),(1830,800)): print((x,y),me(700+x/1.5,780+y/1.5))
